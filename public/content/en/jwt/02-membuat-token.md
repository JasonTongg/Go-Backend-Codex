This chapter shows how to create a JWT in Go, from installing the library to a finished token.

The library used here is `github.com/golang-jwt/jwt/v5`. Install it first:

```bash
go get github.com/golang-jwt/jwt/v5
```

**Note the `/v5` at the end.** There are two similar names you should not use:

- `github.com/golang-jwt/jwt` without `/v5` is the old v3, which is no longer maintained.
- `github.com/dgrijalva/jwt-go` has been abandoned.

## Prepare the secret

A token has to be signed, and signing needs a key. With the HS256 algorithm (the most common one), the key is called the **secret**: one private string used to sign **and** to check tokens.

That means anyone who knows the secret can create a token for any user. So the secret must be guarded carefully.

How to generate a random 32-byte secret:

```bash
# generate a random 32-byte secret
openssl rand -base64 32
```

In code, read the secret from an environment variable and refuse to start if it is too short:

```go
secret := []byte(os.Getenv("JWT_SECRET"))
if len(secret) < 32 {
	log.Fatal("JWT_SECRET is empty or shorter than 32 bytes")
}
```

The rules:

- Read it from an environment variable or a secret manager. **Never write it in code** or commit it to git.
- Use a different secret for development, staging, and production.
- At least 32 random bytes. A short secret such as `"rahasia"` can be guessed by brute force (trying every possibility until one works).

## Define the claims

Claims are the data you put inside the token. To keep things tidy and safe, write your own struct that embeds `jwt.RegisteredClaims`.

`jwt.RegisteredClaims` already holds all the standard claims (`sub`, `exp`, and the rest). You only add your own fields, such as `Role`:

```go
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}
```

Why a struct and not `jwt.MapClaims`? Because `MapClaims` is a plain map, so:

- every number becomes a `float64`
- every field has to be read with a type assertion such as `claims["role"].(string)`, which can **panic** (crash) if the claim is missing

With a struct, each field already has a clear type, so these problems do not happen.

## Create a token

Now everything is ready. The function below creates an access token that lasts 15 minutes:

```go
func CreateAccessToken(userID, role string, secret []byte) (string, error) {
	now := time.Now()
	claims := Claims{
		Role: role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   userID,
			Issuer:    "auth.example.com",
			Audience:  jwt.ClaimStrings{"api.example.com"},
			IssuedAt:  jwt.NewNumericDate(now),
			NotBefore: jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(15 * time.Minute)),
			ID:        uuid.NewString(), // jti, used to revoke the token
		},
	}

	token := jwt.NewWithClaims(jwt.SigningMethodHS256, claims)
	return token.SignedString(secret)
}
```

There are two main steps: build the token with `jwt.NewWithClaims`, then sign it with `SignedString`. What the functions do:

| Function | Parameters | Result |
| --- | --- | --- |
| `jwt.NewWithClaims(method, claims)` | signing algorithm and claims | a `*jwt.Token` (not signed yet) |
| `token.SignedString(key)` | the key: `[]byte` for HS256 | the token as a `string`, and an `error` |
| `jwt.NewNumericDate(t)` | a `time.Time` | Unix seconds for `exp`, `iat`, `nbf` |

The key type you pass to `SignedString` depends on the algorithm:

| Algorithm | Key type for `SignedString` |
| --- | --- |
| `HS256`, `HS384`, `HS512` | `[]byte` |
| `RS256`, `PS256` | `*rsa.PrivateKey` |
| `ES256` | `*ecdsa.PrivateKey` |
| `EdDSA` | `ed25519.PrivateKey` |

Examples of the items in the table above (`claims` and `secret` come from the earlier example):

```go
// HS256, HS384, HS512: the key is a []byte
signed, err := jwt.NewWithClaims(jwt.SigningMethodHS384, claims).SignedString(secret)
signed, err = jwt.NewWithClaims(jwt.SigningMethodHS512, claims).SignedString(secret)

// RS256 and PS256: the key is an *rsa.PrivateKey (at least 2048 bits)
rsaKey, err := rsa.GenerateKey(rand.Reader, 2048)
signed, err = jwt.NewWithClaims(jwt.SigningMethodRS256, claims).SignedString(rsaKey)
signed, err = jwt.NewWithClaims(jwt.SigningMethodPS256, claims).SignedString(rsaKey)

// ES256: the key is an *ecdsa.PrivateKey on the P-256 curve
ecKey, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodES256, claims).SignedString(ecKey)

// EdDSA: the key is an ed25519.PrivateKey
_, edKey, err := ed25519.GenerateKey(rand.Reader)
signed, err = jwt.NewWithClaims(jwt.SigningMethodEdDSA, claims).SignedString(edKey)
```

**Gotcha:** the wrong type, for example `SignedString("rahasia")` with a plain `string`, returns the error `key is of invalid type`. For HS256 it must be `[]byte`.

## Only put in what you need

Remember, anyone can read what is inside a token. So only include what is needed.

| Include | Leave out |
| --- | --- |
| the user ID (`sub`) | the password or its hash |
| role or scope | personal data: address, ID number, phone number |
| `jti`, `exp`, `iat`, `iss`, `aud` | data that changes often, such as a balance |

A payload with just enough, as created by `CreateAccessToken` above:

```json
{
  "role": "admin",                     // the user's role (our own claim)
  "iss": "auth.example.com",           // who created the token
  "sub": "user-123",                   // the user ID
  "aud": ["api.example.com"],          // the API the token is for
  "exp": 1796112900,                   // expiry time (Unix seconds)
  "nbf": 1796112000,                   // valid from this time
  "iat": 1796112000,                   // when the token was created
  "jti": "9f1c2e7a-4b3d-4c8e-a1f0-2d6b5e8c7a91" // unique token ID
}
```

One more thing people often forget. The token **does not change** when the database does. For example, a user's admin role is removed in the database. Their old token still says `"role": "admin"` until it expires. That is one more reason to keep tokens short-lived.

## Typical token lifetimes

How long should a token stay valid? These are the usual numbers:

| Token | Lifetime |
| --- | --- |
| Access token | 5–15 minutes |
| Refresh token | 7–30 days |
| Password reset link | 15–60 minutes, single use |
| Email verification link | up to 24 hours |
