A copy-ready template for JWT with `github.com/golang-jwt/jwt/v5` and Gin. It sums up [Setup & Creating Tokens](#/jwt/membuat-token), [Verifying Tokens](#/jwt/verifikasi), and [Middleware](#/jwt/middleware) in three files you just copy.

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
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "claims"}, "text": "Valid token: the claims are stored with `c.Set(\"claims\", claims)`, then the handler gets the user with `GetClaims`."},
    {"nodes": ["client"], "edges": ["r401"], "token": {"edge": "r401", "label": "401"}, "text": "Token missing or invalid: the answer is `401 Unauthorized`."}
  ]
}
```

## How to use the template

1. Install the library: `go get github.com/golang-jwt/jwt/v5`.
2. Create a secret and keep it in an environment variable (part 1).
3. Copy the three files from **Full code**.
4. At login, create a token with `Create` (see **Usage**).
5. Put `NewJWT` on the `router.Group(...)` that needs a login, then get the user in handlers with `GetClaims`.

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
func NewJWT(j *auth.JWT) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"})
			return
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"})
			return
		}

		c.Set("claims", claims)
		c.Next()
	}
}

func GetClaims(c *gin.Context) *auth.Claims {
	return c.MustGet("claims").(*auth.Claims)
}
```

**In short:**

- `c.GetHeader("Authorization")` reads the header. `strings.CutPrefix` drops the `"Bearer "` prefix. If the prefix isn't there, `ok` is `false`.
- No token or an invalid one → `401 Unauthorized`. The `WWW-Authenticate` header tells the client the server expects a `Bearer` token. `c.Header(...)` is called **before** `AbortWithStatusJSON`, because `AbortWithStatusJSON` writes the response right away.
- Gin handlers don't return an error. The middleware writes the response itself with `c.AbortWithStatusJSON(...)`, with the body `{"errors":"Unauthorized"}`, the same error format as the rest of the API.
- The `return` after `Abort...` is **required**. `c.Abort()` only stops the handlers that come after, not the function that is running. Without `return`, the rest of the function still runs (for example `j.Parse` is called with an empty token).
- A valid token → the claims are stored with `c.Set("claims", claims)`, then `c.Next()` passes the request to the handler.
- In a handler, `GetClaims(c).Subject` is the logged-in user's ID. `c.MustGet` panics if the `"claims"` key is missing, so use `GetClaims` only on routes that have `NewJWT`.

## 6. Role check

```go
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"errors": "Forbidden"})
			return
		}
		c.Next()
	}
}
```

- It goes **after** `NewJWT`, because it needs the stored claims. If you forget `NewJWT`, `MustGet` panics with `key claims does not exist`; `gin.Recovery()` catches it and answers `500` with an empty body.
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
	return nil, model.ErrInternalServerError
}
return &model.UserResponse{ID: user.ID, Name: user.Name, Token: token}, nil
```

**Errors from the use case.** Gin has no ready-made HTTP errors (such as "401 Unauthorized" as an error value) and no central error handler setting. If your Gin project doesn't have one yet, create an error that carries an HTTP status (`internal/model/error.go`):

```go
// HTTPError carries an HTTP status from the use case to the error handler.
type HTTPError struct {
	Code    int
	Message string
}

func (e *HTTPError) Error() string { return e.Message }

var (
	ErrBadRequest          = &HTTPError{http.StatusBadRequest, http.StatusText(http.StatusBadRequest)}
	ErrUnauthorized        = &HTTPError{http.StatusUnauthorized, http.StatusText(http.StatusUnauthorized)}
	ErrInternalServerError = &HTTPError{http.StatusInternalServerError, http.StatusText(http.StatusInternalServerError)}
)
```

Then the error handler, as a middleware. It runs the handlers first with `c.Next()`, then reads `c.Errors`:

```go
// NewErrorHandler answers the error a handler recorded with c.Error(err).
func NewErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // run the handlers first
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
		err := c.Errors.Last().Err
		code := http.StatusInternalServerError
		var httpErr *model.HTTPError
		if errors.As(err, &httpErr) {
			code = httpErr.Code
		}
		c.JSON(code, gin.H{"errors": err.Error()})
	}
}
```

The controller only records the error with `ctx.Error(err)` and returns:

```go
func (c *UserController) Login(ctx *gin.Context) {
	request := new(model.LoginUserRequest)
	if err := ctx.ShouldBindJSON(request); err != nil {
		_ = ctx.Error(model.ErrBadRequest)
		return
	}
	response, err := c.UseCase.Login(ctx.Request.Context(), request)
	if err != nil {
		_ = ctx.Error(err) // NewErrorHandler writes the response
		return
	}
	ctx.JSON(http.StatusOK, model.WebResponse[*model.UserResponse]{Data: response})
}
```

- `ctx.Request.Context()` is the request's own context, so the database query is cancelled too when the client drops the connection.
- `ShouldBindJSON` also runs the validation from the `binding:"..."` tags (not `validate:"..."`).
- The result: a wrong password → `401 {"errors":"Unauthorized"}`, an incomplete body → `400 {"errors":"Bad Request"}`.

**Routes:** login without the middleware, everything else in the protected group:

```go
router := gin.New()
router.Use(gin.Recovery(), middleware.NewErrorHandler())

router.POST("/api/users/_login", userController.Login) // no token yet
api := router.Group("/api", authMiddleware)
api.GET("/users/_current", userController.Current)
api.DELETE("/admin/users/:id", middleware.RequireRole("admin"), adminController.Delete)
```

`router.Group("/api", authMiddleware)` puts `NewJWT` on every route registered through `api`. The login route is registered directly on `router`, so it isn't covered.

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
func NewJWT(j *auth.JWT) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"}) // 401: no token
			return
		}

		claims, err := j.Parse(tokenString)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"errors": "Unauthorized"}) // 401: forged, broken, or expired token
			return
		}

		c.Set("claims", claims) // hand it to the next handlers
		c.Next()
	}
}

// GetClaims returns the claims stored by NewJWT.
func GetClaims(c *gin.Context) *auth.Claims {
	return c.MustGet("claims").(*auth.Claims)
}

// RequireRole goes after NewJWT. It rejects the request if the role doesn't match.
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"errors": "Forbidden"}) // 403: logged in, but not allowed
			return
		}
		c.Next()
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

Tested with Gin v1.12.0 and golang-jwt v5.4.0 through `httptest` (`router.ServeHTTP`). The middleware writes `{"errors": ...}` itself; login goes through `NewErrorHandler`:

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
| `RequireRole` without `NewJWT` | **500** | empty (the `MustGet` panic is caught by `gin.Recovery()`) |
| secret shorter than 32 bytes | the app fails to start | `jwt secret is empty or shorter than 32 bytes` |

Tokens from other systems (a different secret or a different `audience`) and tokens without `exp` are rejected by `Parse` too. Every `401` from `NewJWT` carries a `WWW-Authenticate` header: `Bearer` when the token is missing, `Bearer error="invalid_token"` when the token is rejected.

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
