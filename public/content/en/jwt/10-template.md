A copy-ready template for JWT with `github.com/golang-jwt/jwt/v5` and Fiber. It sums up [Setup & Creating Tokens](#/jwt/membuat-token), [Verifying Tokens](#/jwt/verifikasi), and [Middleware](#/jwt/middleware) in three files you just copy.

| What you need | Template part |
| --- | --- |
| Set up the secret and token settings | 1. Secret and settings |
| Decide what goes inside the token | 2. Claims |
| Create a token at login | 3. Creating a token |
| Check the token a client sends | 4. Verifying a token |
| Protect routes that need a login | 5. Middleware |
| Limit a route to a certain role | 6. Role check |

Where the files go:

```text
internal/
  auth/
    jwt.go                    ← parts 1–4
  config/
    jwt.go                    ← builds *auth.JWT from the config
  delivery/http/middleware/
    jwt_middleware.go         ← parts 5–6
```

The flow:

```anim
{
  "title": "The JWT template flow: make a token at login, check it on every request",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "login", "label": "login"},
    {"id": "mw", "label": "`NewJWT`"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "login", "label": "login"},
    {"id": "create", "from": "login", "to": "login", "label": "`jwt.Create(userID, role)`"},
    {"id": "tok", "from": "login", "to": "client", "label": "token", "dashed": true},
    {"from": "client", "to": "mw", "label": "`Bearer <token>`"},
    {"from": "mw", "to": "h", "label": "valid"},
    {"id": "r401", "from": "mw", "to": "client", "label": "401 Unauthorized", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "login"], "edges": ["client>login"], "token": {"edge": "client>login", "label": "login"}, "text": "Login succeeds: the user's password checked out."},
    {"nodes": ["login"], "edges": ["create"], "text": "Login makes a token with `jwt.Create(userID, role)`."},
    {"nodes": ["client"], "edges": ["tok"], "token": {"edge": "tok", "label": "token"}, "text": "The token is sent to the client."},
    {"nodes": ["mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "token"}, "text": "The next request carries the `Authorization: Bearer <token>` header and goes through `NewJWT`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "claims"}, "text": "Valid token: the claims are stored in `c.Locals`, then the handler gets the user with `GetClaims`."},
    {"nodes": ["client"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "Token missing or invalid: the answer is `401 Unauthorized`."}
  ]
}
```

## How to use the template

1. Install the library: `go get github.com/golang-jwt/jwt/v5`.
2. Create a secret and keep it in an environment variable (part 1).
3. Copy the three files from **Full code**.
4. At login, create a token with `Create` (see **Usage**).
5. Put `NewJWT` on the route group that needs a login, then get the user in handlers with `GetClaims`.

## 1. Secret and settings

Create a random secret and keep it in an environment variable:

```bash
openssl rand -base64 32                 # create a random 32-byte secret
export JWT_SECRET='output-of-the-command-above'
```

The other settings go in `config.json`:

```json
"jwt": {
  "issuer": "golang-clean-architecture",
  "audience": "golang-clean-architecture-api",
  "ttl": "15m"
}
```

All of it is read once at startup, through `auth.New`:

```go
func New(secret, issuer, audience string, ttl time.Duration) (*JWT, error) {
	if len(secret) < 32 {
		return nil, errors.New("jwt secret is empty or shorter than 32 bytes")
	}
	return &JWT{secret: []byte(secret), issuer: issuer, audience: audience, ttl: ttl}, nil
}
```

**In short:**

- The secret does **not** go in `config.json`, because that file is committed to git. Anyone who knows the secret can create a token for any user.
- A secret shorter than 32 bytes is rejected. It's better for the app to fail at startup than to run with a weak secret.
- `issuer` and `audience` are checked again during verification, so tokens from other systems aren't accepted.
- `ttl` is the token's lifetime. `"15m"` = 15 minutes.

**Names from outside this snippet:**

- `JWT`: the struct in `auth/jwt.go` that holds the secret, issuer, audience, and ttl.

## 2. Claims

```go
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}
```

- `jwt.RegisteredClaims` already has the standard claims: `sub`, `exp`, `iat`, `jti`, and more.
- `Role` is your own addition. Add other fields if needed, but remember: **anyone can read what's inside a token**, so never put passwords or personal data in it.

## 3. Creating a token

```go
func (j *JWT) Create(userID, role string) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,
			Issuer:    j.issuer,
			Audience:  jwt.ClaimStrings{j.audience},
			IssuedAt:  jwt.NewNumericDate(now),
			NotBefore: jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(j.ttl)),
			ID:        uuid.NewString(),
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(j.secret)
}
```

**In short:**

- `Subject` holds the user ID. That's what handlers read later to know who is logged in.
- `ExpiresAt` = now + `ttl`. After that the token is rejected.
- `ID` (`jti`) is the token's unique ID. It's used if you later need logout with a denylist ([Logout & Revoking Tokens](#/jwt/logout-revoke)).
- `jwt.NewWithClaims(...)` builds the token, `SignedString(j.secret)` signs it. The secret must be `[]byte`, not `string`.

**Names from outside this snippet:**

- `uuid.NewString()`: from `github.com/google/uuid` (already in the project), creates a random ID.
- `j.issuer`, `j.audience`, `j.ttl`, `j.secret`: the fields of the `JWT` struct from part 1.

## 4. Verifying a token

```go
func (j *JWT) Parse(tokenString string) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(*jwt.Token) (any, error) { return j.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}),
		jwt.WithIssuer(j.issuer),
		jwt.WithAudience(j.audience),
		jwt.WithExpirationRequired(),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

**In short:**

- If `err == nil`, the token is genuine, unchanged, and not expired. Its content is already in `claims`.
- `func(*jwt.Token) (any, error)` hands over the key used to check the signature. With only one key, `return j.secret, nil` is enough.
- `WithValidMethods` is **required**: it only accepts HS256, so tokens with `alg: none` or any other algorithm are rejected.
- `WithExpirationRequired` rejects tokens without `exp`, which would otherwise be valid forever.
- `WithLeeway` allows 30 seconds of difference between server clocks.

How to tell error types apart (for example expired vs forged) is in [Verifying Tokens](#/jwt/verifikasi).

## 5. Middleware

```go
func NewJWT(j *auth.JWT) fiber.Handler {
	return func(c *fiber.Ctx) error {
		tokenString, ok := strings.CutPrefix(c.Get("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Set(fiber.HeaderWWWAuthenticate, "Bearer")
			return fiber.ErrUnauthorized
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Set(fiber.HeaderWWWAuthenticate, `Bearer error="invalid_token"`)
			return fiber.ErrUnauthorized
		}

		c.Locals("claims", claims)
		return c.Next()
	}
}

func GetClaims(c *fiber.Ctx) *auth.Claims {
	return c.Locals("claims").(*auth.Claims)
}
```

**In short:**

- `strings.CutPrefix` drops the `"Bearer "` prefix. If the prefix isn't there, `ok` is `false`.
- No token or an invalid one → `401 Unauthorized`. The `WWW-Authenticate` header tells the client the server expects a `Bearer` token.
- A valid token → the claims are stored in `c.Locals`, then `c.Next()` passes the request to the handler.
- In a handler, `GetClaims(c).Subject` is the logged-in user's ID.

## 6. Role check

```go
func RequireRole(role string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if GetClaims(c).Role != role {
			return fiber.ErrForbidden
		}
		return c.Next()
	}
}
```

- It goes **after** `NewJWT`, because it needs the stored claims.
- Wrong role → `403 Forbidden`: the user is logged in, but not allowed.

## Usage

**Build `*auth.JWT` from the config** (`internal/config/jwt.go`, in Full code), then wire it up in `internal/config/app.go`:

```go
jwtAuth := NewJWT(config.Config)
authMiddleware := middleware.NewJWT(jwtAuth) // replaces middleware.NewAuth(userUseCase)
```

`UserUseCase` needs `jwtAuth` too, for example as a `JWT *auth.JWT` field.

**Login: create a token** after the password has been checked:

```go
token, err := c.JWT.Create(user.ID, "user") // role: take it from the user's data if you have one
if err != nil {
	c.Log.Warnf("Failed create token : %+v", err)
	return nil, fiber.ErrInternalServerError
}
return &model.UserResponse{ID: user.ID, Name: user.Name, Token: token}, nil
```

**Routes:** login without the middleware, everything else in the protected group:

```go
app.Post("/api/users/_login", userController.Login) // no token yet
api := app.Group("/api", authMiddleware)
api.Get("/users/_current", userController.Current)
api.Delete("/admin/users/:id", middleware.RequireRole("admin"), adminController.Delete)
```

**Handler: get the logged-in user.** In this project, handlers that now use `middleware.GetUser(ctx).ID` become:

```go
claims := middleware.GetClaims(ctx)
userID := claims.Subject
```

## Full code

### `internal/auth/jwt.go`

```go
// Claims is the data stored inside the token.
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// JWT holds the token settings. Create it once when the app starts.
type JWT struct {
	secret   []byte
	issuer   string
	audience string
	ttl      time.Duration
}

// New creates a JWT. The secret must be at least 32 bytes.
func New(secret, issuer, audience string, ttl time.Duration) (*JWT, error) {
	if len(secret) < 32 {
		return nil, errors.New("jwt secret is empty or shorter than 32 bytes")
	}
	return &JWT{secret: []byte(secret), issuer: issuer, audience: audience, ttl: ttl}, nil
}

// Create makes an access token for one user.
func (j *JWT) Create(userID, role string) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,                             // sub: who the token belongs to
			Issuer:    j.issuer,                           // iss: who created the token
			Audience:  jwt.ClaimStrings{j.audience},       // aud: who the token is for
			IssuedAt:  jwt.NewNumericDate(now),            // iat: when it was created
			NotBefore: jwt.NewNumericDate(now),            // nbf: when it starts being valid
			ExpiresAt: jwt.NewNumericDate(now.Add(j.ttl)), // exp: when it expires
			ID:        uuid.NewString(),                   // jti: a unique ID, used for logout
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(j.secret)
}

// Parse verifies the token. If valid it returns the claims; otherwise an error.
func (j *JWT) Parse(tokenString string) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(*jwt.Token) (any, error) { return j.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), // reject other algorithms, including "none"
		jwt.WithIssuer(j.issuer),
		jwt.WithAudience(j.audience),
		jwt.WithExpirationRequired(),   // reject tokens without exp
		jwt.WithLeeway(30*time.Second), // tolerate small clock differences between servers
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

### `internal/delivery/http/middleware/jwt_middleware.go`

```go
// NewJWT checks the access token in the "Authorization: Bearer <token>" header.
func NewJWT(j *auth.JWT) fiber.Handler {
	return func(c *fiber.Ctx) error {
		tokenString, ok := strings.CutPrefix(c.Get("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Set(fiber.HeaderWWWAuthenticate, "Bearer")
			return fiber.ErrUnauthorized // 401: no token
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Set(fiber.HeaderWWWAuthenticate, `Bearer error="invalid_token"`)
			return fiber.ErrUnauthorized // 401: forged, broken, or expired token
		}

		c.Locals("claims", claims) // hand it to the next handlers
		return c.Next()
	}
}

// GetClaims returns the claims stored by NewJWT.
func GetClaims(c *fiber.Ctx) *auth.Claims {
	return c.Locals("claims").(*auth.Claims)
}

// RequireRole goes after NewJWT. It rejects the request if the role doesn't match.
func RequireRole(role string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if GetClaims(c).Role != role {
			return fiber.ErrForbidden // 403: logged in, but not allowed
		}
		return c.Next()
	}
}
```

### `internal/config/jwt.go`

```go
func NewJWT(viper *viper.Viper) *auth.JWT {
	j, err := auth.New(
		os.Getenv("JWT_SECRET"), // the secret comes from the environment, not config.json
		viper.GetString("jwt.issuer"),
		viper.GetString("jwt.audience"),
		viper.GetDuration("jwt.ttl"),
	)
	if err != nil {
		panic(err) // better to fail at startup than to run without a secret
	}
	return j
}
```

## Test results

Tested with Fiber and the project's error handler (`{"errors": ...}`), golang-jwt v5.4.0:

| Test | Status | Body |
| --- | --- | --- |
| login (route without the middleware) | 200 | from the handler |
| no `Authorization` header | **401** | `{"errors":"Unauthorized"}` |
| token without the `Bearer ` prefix | **401** | `{"errors":"Unauthorized"}` |
| valid token | 200 | `Hello user-1` |
| expired token | **401** | `{"errors":"Unauthorized"}` |
| payload changed (`role` user → admin) | **401** | `{"errors":"Unauthorized"}` |
| token with `alg: none` | **401** | `{"errors":"Unauthorized"}` |
| regular user on an admin route | **403** | `{"errors":"Forbidden"}` |
| admin on an admin route | 200 | from the handler |
| secret shorter than 32 bytes | the app fails to start | `jwt secret is empty or shorter than 32 bytes` |

Tokens from other systems (a different secret or a different `audience`) are rejected by `Parse` too.

## Checking with curl

```bash
# 1. log in, take the token from the response
curl -s -X POST localhost:3000/api/users/_login \
  -H 'Content-Type: application/json' -d '{"id":"budi","password":"rahasia"}'

# 2. use the token
TOKEN='eyJhbGciOiJIUzI1NiIs...'
curl -s localhost:3000/api/users/_current -H "Authorization: Bearer $TOKEN"

# 3. without a token: must be 401
curl -s -i localhost:3000/api/users/_current
```

To see what's inside a token, decode its middle part in your own terminal:

```bash
echo "$TOKEN" | cut -d. -f2 | tr '_-' '/+' | base64 -d 2>/dev/null; echo
# {"role":"user","iss":"golang-clean-architecture","sub":"budi","aud":["golang-clean-architecture-api"],"exp":...,"jti":"..."}
```

Anyone can read it; what nobody can do without the secret is **change** it. Don't paste production tokens into online decoder sites: a token is as good as a login key.

## If you need more

| Need | Covered in |
| --- | --- |
| Users shouldn't have to log in again every 15 minutes | [Access Tokens & Refresh Tokens](#/jwt/refresh-token) |
| Logout that takes effect immediately | [Logout & Revoking Tokens](#/jwt/logout-revoke) |
| Many services verifying tokens (RS256), rotating keys | [Algorithms & Keys](#/jwt/algoritma-kunci) |
| Storing tokens safely in the browser | [Storing Tokens on the Client](#/jwt/penyimpanan-client) |

## Checklist

- Does `JWT_SECRET` come from the environment, at least 32 bytes, and stay out of git?
- Is the access token short-lived (5–15 minutes)?
- Does `Parse` use `WithValidMethods`, `WithIssuer`, `WithAudience`, and `WithExpirationRequired`?
- Are the login and sign-up routes left **without** `NewJWT`?
- Is the token free of passwords and personal data?
- Is the token never logged in full, and never sent in a query string?
