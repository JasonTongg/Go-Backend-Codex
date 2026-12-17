A quick-lookup summary of JWT syntax with golang-jwt v5. Each section shows several syntax versions or approaches for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every result on this page was run with golang-jwt v5.4.0 (Go 1.26), Gin v1.12.0, and go-redis v9.24 against Redis 7.0.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Creating tokens",
      "hint": "NewWithClaims · SignedString · SigningMethod",
      "q": "Which part do you want to set up?",
      "options": [
        {
          "label": "The token content (claims)",
          "hint": "RegisteredClaims · MapClaims · Validate",
          "q": "What should the content look like?",
          "options": [
            {
              "label": "Fixed fields that I define",
              "hint": "struct + jwt.RegisteredClaims",
              "cards": [
                "Claims types / Struct + RegisteredClaims ★"
              ]
            },
            {
              "label": "Free-form fields that can vary",
              "hint": "jwt.MapClaims",
              "cards": [
                "Claims types / MapClaims"
              ]
            },
            {
              "label": "Only the standard fields (exp, sub and the like)",
              "hint": "jwt.RegisteredClaims",
              "cards": [
                "Claims types / RegisteredClaims only"
              ]
            },
            {
              "label": "My own validation rules",
              "hint": "func (c Claims) Validate() error",
              "cards": [
                "Claims types / Struct + Validate method"
              ]
            }
          ]
        },
        {
          "label": "Signing key and algorithm",
          "hint": "SigningMethodHS256 · RS256 · ES256 · EdDSA",
          "q": "Which key do you use?",
          "options": [
            {
              "label": "One shared secret",
              "hint": "SigningMethodHS256 + SignedString",
              "cards": [
                "Creating tokens: algorithms and keys / HS256 with a secret ★"
              ]
            },
            {
              "label": "An RSA key pair from a PEM file",
              "hint": "ParseRSAPrivateKeyFromPEM · RS256",
              "cards": [
                "Creating tokens: algorithms and keys / RS256 from a PEM file"
              ]
            },
            {
              "label": "An elliptic curve key (ECDSA)",
              "hint": "ParseECPrivateKeyFromPEM · ES256",
              "cards": [
                "Creating tokens: algorithms and keys / ES256 (ECDSA P-256)"
              ]
            },
            {
              "label": "An Ed25519 key",
              "hint": "ParseEdPrivateKeyFromPEM · EdDSA",
              "cards": [
                "Creating tokens: algorithms and keys / EdDSA (Ed25519)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Checking incoming tokens",
      "hint": "ParseWithClaims · NewParser · WithValidMethods",
      "q": "How do you want to check?",
      "options": [
        {
          "label": "Full check (signature and claims)",
          "hint": "ParseWithClaims · NewParser",
          "q": "How often is it used?",
          "options": [
            {
              "label": "One call with options",
              "hint": "ParseWithClaims + jwt.With...",
              "cards": [
                "Verifying tokens / ParseWithClaims + options ★"
              ]
            },
            {
              "label": "Often, build the parser once and reuse it",
              "hint": "jwt.NewParser · parser.ParseWithClaims",
              "cards": [
                "Verifying tokens / Reusing NewParser"
              ]
            }
          ]
        },
        {
          "label": "Only reading the token",
          "hint": "WithoutClaimsValidation · ParseUnverified",
          "q": "What for?",
          "options": [
            {
              "label": "Check the signature only, skip the claims",
              "hint": "WithoutClaimsValidation",
              "cards": [
                "Verifying tokens / Without claim checks"
              ]
            },
            {
              "label": "Peek inside without verifying, debug only",
              "hint": "ParseUnverified",
              "cards": [
                "Verifying tokens / ParseUnverified (debug only)"
              ]
            }
          ]
        },
        {
          "label": "Rejecting unwanted algorithms",
          "hint": "WithValidMethods · t.Method.(*SigningMethodHMAC)",
          "q": "Which approach?",
          "options": [
            {
              "label": "List the allowed algorithms",
              "hint": "WithValidMethods",
              "cards": [
                "Restricting the algorithm / WithValidMethods ★"
              ]
            },
            {
              "label": "Check the method type in keyFunc",
              "hint": "t.Method.(*jwt.SigningMethodHMAC)",
              "cards": [
                "Restricting the algorithm / Type check in keyFunc"
              ]
            },
            {
              "label": "See what happens with no restriction",
              "hint": "alg none · keyFunc tanpa cek",
              "cards": [
                "Restricting the algorithm / No restriction (dangerous)",
                "Restricting the algorithm / alg none tokens"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Time rules, issuer and audience",
      "hint": "WithLeeway · WithIssuer · WithAudience",
      "q": "What do you want to check?",
      "options": [
        {
          "label": "Time (expiry and start)",
          "hint": "WithExpirationRequired · WithLeeway · NotBefore",
          "q": "What is the time problem?",
          "options": [
            {
              "label": "Tokens must have an expiry",
              "hint": "WithExpirationRequired",
              "cards": [
                "Time rules: exp, nbf, iat / WithExpirationRequired ★"
              ]
            },
            {
              "label": "Server clocks differ slightly",
              "hint": "WithLeeway",
              "cards": [
                "Time rules: exp, nbf, iat / WithLeeway"
              ]
            },
            {
              "label": "The token only becomes valid later",
              "hint": "NotBefore (nbf)",
              "cards": [
                "Time rules: exp, nbf, iat / Valid from later (nbf)"
              ]
            },
            {
              "label": "Check when the token was issued",
              "hint": "WithIssuedAt",
              "cards": [
                "Time rules: exp, nbf, iat / WithIssuedAt"
              ]
            },
            {
              "label": "Fake the clock in tests",
              "hint": "WithTimeFunc",
              "cards": [
                "Time rules: exp, nbf, iat / WithTimeFunc (for tests)"
              ]
            }
          ]
        },
        {
          "label": "Who issued or receives the token",
          "hint": "WithIssuer · WithAudience · WithAllAudiences",
          "q": "Which one do you check?",
          "options": [
            {
              "label": "The issuer must match",
              "hint": "WithIssuer",
              "cards": [
                "Issuer and audience / WithIssuer"
              ]
            },
            {
              "label": "The token must be meant for my service",
              "hint": "WithAudience",
              "cards": [
                "Issuer and audience / WithAudience ★"
              ]
            },
            {
              "label": "The token must name every audience listed",
              "hint": "WithAllAudiences",
              "cards": [
                "Issuer and audience / WithAllAudiences"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Handling token errors",
      "hint": "errors.Is · ErrTokenExpired · ErrTokenMalformed",
      "q": "What do you want to do with the error?",
      "options": [
        {
          "label": "Tell the causes apart for the client response",
          "hint": "errors.Is · ErrTokenExpired",
          "cards": [
            "Reading errors / Switch with errors.Is ★"
          ]
        },
        {
          "label": "Understand why a token counts as malformed",
          "hint": "ErrTokenMalformed",
          "cards": [
            "Reading errors / Causes of ErrTokenMalformed"
          ]
        },
        {
          "label": "Log the full message",
          "hint": "log.Printf · %v · err",
          "cards": [
            "Reading errors / Full message for the log"
          ]
        }
      ]
    },
    {
      "label": "Wiring it into the server (middleware)",
      "hint": "gin.HandlerFunc · Authorization · c.Set",
      "q": "Which part are you building?",
      "options": [
        {
          "label": "Reading the token from the request",
          "hint": "c.GetHeader · c.Cookie",
          "q": "How is the token sent?",
          "options": [
            {
              "label": "Authorization: Bearer header",
              "hint": "c.GetHeader(\"Authorization\") · CutPrefix",
              "cards": [
                "Middleware / Authorization: Bearer header ★"
              ]
            },
            {
              "label": "A cookie",
              "hint": "c.Cookie · c.Set",
              "cards": [
                "Middleware / From a cookie"
              ]
            }
          ]
        },
        {
          "label": "Using the result",
          "hint": "c.Get · RequireRole",
          "q": "What for?",
          "options": [
            {
              "label": "Read the user data in a handler",
              "hint": "c.Get(\"claims\")",
              "cards": [
                "Middleware / Getting the claims in a handler"
              ]
            },
            {
              "label": "Restrict access by role",
              "hint": "RequireRole · AbortWithStatus",
              "cards": [
                "Middleware / Role check (RequireRole)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Storing tokens on the client",
      "hint": "c.SetCookie · httpOnly · localStorage",
      "q": "Which token are you storing?",
      "options": [
        {
          "label": "The refresh token (long-lived)",
          "hint": "c.SetSameSite · c.SetCookie · Strict",
          "cards": [
            "Storing tokens on the client / Refresh token in an HttpOnly cookie ★"
          ]
        },
        {
          "label": "The access token (short-lived)",
          "hint": "c.JSON · c.SetCookie · localStorage",
          "q": "Where should it live?",
          "options": [
            {
              "label": "In memory, sent in a header",
              "hint": "c.JSON · access_token · Bearer",
              "cards": [
                "Storing tokens on the client / Access token in memory + header"
              ]
            },
            {
              "label": "In a cookie",
              "hint": "c.SetSameSite · c.SetCookie · Lax",
              "cards": [
                "Storing tokens on the client / Access token in a cookie"
              ]
            },
            {
              "label": "In localStorage",
              "hint": "localStorage.setItem · getItem",
              "cards": [
                "Storing tokens on the client / localStorage"
              ]
            }
          ]
        },
        {
          "label": "Delete the cookie at logout",
          "hint": "c.SetCookie · maxAge -1 · Value \"\"",
          "cards": [
            "Storing tokens on the client / Deleting the cookie at logout"
          ]
        }
      ]
    },
    {
      "label": "Refresh tokens",
      "hint": "rdb.Set · rdb.GetDel · crypto/rand",
      "q": "Which problem is it?",
      "options": [
        {
          "label": "No refresh token yet",
          "hint": "crypto/rand · rdb.Set",
          "q": "Where do you start?",
          "options": [
            {
              "label": "One long access token, no refresh",
              "hint": "ExpiresAt · NumericDate",
              "cards": [
                "Refresh tokens / One long access token"
              ]
            },
            {
              "label": "Create a random refresh token",
              "hint": "rand.Read + rdb.Set",
              "cards": [
                "Refresh tokens / Creating a random refresh token"
              ]
            }
          ]
        },
        {
          "label": "Exchanging a refresh token for a new access token",
          "hint": "rdb.Get · rdb.GetDel · rdb.SMembers",
          "q": "How safe do you want it?",
          "options": [
            {
              "label": "Simple, the refresh token is not replaced",
              "hint": "rdb.Get",
              "cards": [
                "Refresh tokens / Refresh without rotation"
              ]
            },
            {
              "label": "Replace the refresh token on every use",
              "hint": "rdb.GetDel",
              "cards": [
                "Refresh tokens / Rotation with GetDel ★"
              ]
            },
            {
              "label": "Rotation, plus detecting reuse of an old token",
              "hint": "rdb.GetDel · rdb.Set · SMembers",
              "cards": [
                "Refresh tokens / Rotation + reuse detection"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Logging out and revoking tokens",
      "hint": "rdb.Del · rdb.Set + TTL · rdb.Incr",
      "q": "What do you want to revoke?",
      "options": [
        {
          "label": "One session, let the access token expire on its own",
          "hint": "rdb.Del",
          "cards": [
            "Logout and revoking tokens / Short access + delete the refresh token ★"
          ]
        },
        {
          "label": "One specific access token before it expires",
          "hint": "rdb.Set + TTL · rdb.Exists",
          "cards": [
            "Logout and revoking tokens / jti denylist"
          ]
        },
        {
          "label": "All tokens of one user at once",
          "hint": "rdb.Incr · rdb.SMembers + rdb.Del",
          "cards": [
            "Logout and revoking tokens / Per-user token version",
            "Logout and revoking tokens / Delete all of a user's refresh tokens"
          ]
        }
      ]
    },
    {
      "label": "Replacing the key (key rotation)",
      "hint": "kid · VerificationKeySet · keyFunc",
      "q": "How do you want to replace it?",
      "options": [
        {
          "label": "Several active keys, chosen by kid",
          "hint": "HeaderKeyID + map[string][]byte",
          "cards": [
            "Key rotation / kid + key map ★"
          ]
        },
        {
          "label": "Several keys at once, without kid",
          "hint": "jwt.VerificationKeySet",
          "cards": [
            "Key rotation / VerificationKeySet"
          ]
        },
        {
          "label": "Switch at once, old tokens become invalid",
          "hint": "secret = newSecret",
          "cards": [
            "Key rotation / Replace the key at once"
          ]
        }
      ]
    }
  ]
}
```

## Setup used

```go
import (
	"errors"
	"fmt"
	"net/http"
	"os"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/golang-jwt/jwt/v5"
	"github.com/google/uuid"
	"github.com/redis/go-redis/v9"
)

// the app's claims: standard claims + role
type Claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// HS256 secret: at least 32 random bytes from an environment variable.
// At startup, refuse to run if len(secret) < 32.
var secret = []byte(os.Getenv("JWT_SECRET"))

// the simplest keyFunc: one secret for every token
var keyFunc = func(t *jwt.Token) (any, error) { return secret, nil }

var now = time.Now()

// the claims signed in the "creating tokens" examples
var claims = Claims{
	Role: "admin",
	RegisteredClaims: jwt.RegisteredClaims{
		Subject:   "user-123",
		Issuer:    "auth.example.com",
		Audience:  jwt.ClaimStrings{"api.example.com"},
		IssuedAt:  jwt.NewNumericDate(now),
		NotBefore: jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(15 * time.Minute)),
		ID:        uuid.NewString(), // jti, used to revoke the token
	},
}
```

`tokenString` in the examples is the token from the client **without** the `Bearer ` prefix. `ctx` and `rdb` (a go-redis client) are used in the refresh and logout sections. In a Gin handler, `ctx` is `c.Request.Context()`. The `// ...` comments under each command show its result.

## Claims types

**What it is for:** deciding what data goes inside the token, such as the user ID, role, token version, and standard claims like `exp`. The same type is used when creating and when reading tokens.

**Input:** `tokenString` = token from the client, `keyFunc` and `secret` from the setup.

<div class="versions">

#### Struct + RegisteredClaims ★

Your own struct that embeds `jwt.RegisteredClaims`.

- `RegisteredClaims` holds every standard claim: `Subject` (`sub`), `ExpiresAt` (`exp`), `ID` (`jti`), and more. Because it is embedded, you just write `c.Subject`.
- Your own fields (`Role`) have a clear type. The `json:"role"` tag sets the name in the payload.
- Empty standard claims are left out of the payload. A struct holding only `Role: "x"` produces `{"role":"x"}`.
- `ExpiresAt` is a `*jwt.NumericDate`. The time itself is in `c.ExpiresAt.Time`.

**Use it when:** almost always. This is the form used in every chapter.

**Watch out:** pass a **pointer** (`&Claims{}`) to `ParseWithClaims`. Passing `Claims{}` (not a pointer) gives the error `token is malformed: could not JSON decode claim: json: cannot unmarshal object into Go value of type jwt.Claims`.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// c.Role = "admin", c.Subject = "user-123"
// c.ExpiresAt.Time = expiry time
// (time.Time)
```

#### MapClaims

`jwt.MapClaims` is a plain `map[string]any`, no struct.

- Every JSON number becomes a `float64`. `"tv": 3` is read as `float64(3)`, and `exp` is a `float64` too.
- Each claim needs a type assertion. `c["scope"].(string)` when the claim is missing **panics** straight away: `interface conversion: interface {} is nil, not string`. `c["tv"].(int)` panics too: `... is float64, not int`.
- The safe form uses `, ok`: `role, ok := c["role"].(string)`.
- Standard claims can be read with methods: `c.GetSubject()`, `c.GetExpirationTime()`.

**Use it when:** reading tokens from another party whose contents are not fixed, or while debugging.

**Watch out:** if the token is broken (not a JWT), `jwt.Parse` returns `tok = nil`. Check `err` before touching `tok.Claims`, or the program panics.

```go
tok, err := jwt.Parse(
	tokenString,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// check err first: tok can be nil
c := tok.Claims.(jwt.MapClaims)
// "admin", true
role, ok := c["role"].(string)
// numbers are always float64
tv := int64(c["tv"].(float64))
sub, err := c.GetSubject()     // "user-123"
```

#### RegisteredClaims only

Only the standard claims, no extra fields.

- The payload is short, for example `{"sub":"user-123","exp":1797391468}`.
- If the token carries extra claims (say `role`) and you read it into `RegisteredClaims`, they are ignored. No error.

**Use it when:** tokens that need no other data: password reset links, email verification links, service-to-service tokens.

**Watch out:** role and scope are not read, so do not use it for permission checks.

```go
rc := jwt.RegisteredClaims{
	Subject:   "user-123",
	ExpiresAt: jwt.NewNumericDate(
		time.Now().Add(30 * time.Minute),
	),
}
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	rc,
).SignedString(secret)
// payload:
// {"sub":"user-123","exp":1797391468}
```

#### Struct + Validate method

If the claims type has a `Validate() error` method, the library calls it **automatically** during verification.

- It runs after the built-in checks (`exp`, `nbf`, `iss`, `aud`).
- The error from `Validate` is wrapped: `token has invalid claims: unknown role: "superuser"`. `errors.Is(err, jwt.ErrTokenInvalidClaims)` is `true`.

**Use it when:** an app-specific rule must always be checked, for example the role must be one of a fixed list.

**Watch out:** `Validate` is not called when the parser uses `jwt.WithoutClaimsValidation()`.

```go
func (c Claims) Validate() error {
	if c.Role != "admin" &&
		c.Role != "user" {
		return fmt.Errorf(
			"unknown role: %q",
			c.Role,
		)
	}
	return nil
}
// token with role "superuser" → err:
// token has invalid claims: unknown role:
// "superuser"
```

</div>

**Recommendation:** struct + `jwt.RegisteredClaims`. Use `MapClaims` only when the token contents really are unknown. Details in [Setup & Creating Tokens](#jwt--membuat-token).

## Creating tokens: algorithms and keys

**What it is for:** signing a token at login or refresh. The algorithm decides who needs to hold the key.

**Input:** `claims` from the setup, `privPEM`/`pubPEM` = PEM file contents (`os.ReadFile`).

<div class="versions">

#### HS256 with a secret ★

`jwt.NewWithClaims` creates the token, `SignedString` signs it.

- The key **must** be `[]byte`. `SignedString("rahasia")` (a `string`) fails with `key is of invalid type: HMAC sign expects []byte`.
- The same secret is used for verification (returned by `keyFunc`).
- Header: `{"alg":"HS256","typ":"JWT"}`. The signature is 43 characters; the example token is 321 characters long.

**Use it when:** only one service creates and checks tokens.

**Watch out:** the library does **not** check the secret's length. `SignedString([]byte{})` (an empty secret) still succeeds. Check `len(secret) >= 32` yourself at startup.

```go
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	claims,
).SignedString(secret)
// eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4i...
// SignedString("rahasia") → key is of
//   invalid type: HMAC sign expects []byte
```

#### RS256 from a PEM file

A key pair: the **private key** signs, the **public key** verifies.

- `ParseRSAPrivateKeyFromPEM` accepts PKCS#1 (`BEGIN RSA PRIVATE KEY`) and PKCS#8 (`BEGIN PRIVATE KEY`).
- `ParseRSAPublicKeyFromPEM` accepts `BEGIN PUBLIC KEY` and `BEGIN RSA PUBLIC KEY`.
- The signature is 342 characters, so the token is almost twice as long as HS256 (620 vs 321 characters).
- Verifying with the private key fails: `key is of invalid type: RSA verify expects *rsa.PublicKey`.

**Use it when:** many services verify tokens, or an outside party must verify without being able to create tokens.

**Watch out:** the library still signs with a 1024-bit key. Create keys of at least 2048 bits (`openssl genrsa -out private.pem 2048`). `SigningMethodPS256` uses the same keys.

```go
// contents of private.pem
privateKey, err :=
	jwt.ParseRSAPrivateKeyFromPEM(
		privPEM,
	)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodRS256,
	claims,
).SignedString(privateKey)

// contents of public.pem
publicKey, err :=
	jwt.ParseRSAPublicKeyFromPEM(
		pubPEM,
	)
// verification keyFunc: return publicKey,
//   nil +
//   WithValidMethods([]string{"RS256"})
```

#### ES256 (ECDSA P-256)

Asymmetric like RS256, but the keys and signature are much smaller.

- The key is an `*ecdsa.PrivateKey` on curve P-256. Keys on another curve (P-384, say) are rejected: `key is invalid`.
- `ParseECPrivateKeyFromPEM` accepts `BEGIN EC PRIVATE KEY` and PKCS#8.
- The signature is 86 characters; the example token is 364 characters.

**Use it when:** you need asymmetric keys with a shorter token, for example in a mobile app.

**Watch out:** create the key with `-noout`. Without it, the file starts with an `EC PARAMETERS` block and `ParseECPrivateKeyFromPEM` fails with an `asn1: structure error`.

```go
// openssl ecparam -name prime256v1 -genkey
// -noout -out ec_private.pem
ecKey, err := jwt.ParseECPrivateKeyFromPEM(
	ecPrivPEM,
)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodES256,
	claims,
).SignedString(ecKey)

// for keyFunc
ecPub, err := jwt.ParseECPublicKeyFromPEM(
	ecPubPEM,
)
```

#### EdDSA (Ed25519)

A modern asymmetric algorithm: small keys and fast.

- `ParseEdPrivateKeyFromPEM` accepts only PKCS#8 (`BEGIN PRIVATE KEY`, made by `openssl genpkey -algorithm ed25519`). It returns a `crypto.PrivateKey` holding an `ed25519.PrivateKey`, which can go straight into `SignedString`.
- The signature is 86 characters; the example token is 364 characters.
- Verification needs an `ed25519.PublicKey` (not a pointer). With the private key it fails: `Ed25519 verify expects ed25519.PublicKey`.

**Use it when:** a new system needs asymmetric keys, and everyone who verifies supports EdDSA.

**Watch out:** some older libraries and services do not support EdDSA yet. Check before choosing it.

```go
// openssl genpkey -algorithm ed25519 -out
// ed_private.pem
edKey, err := jwt.ParseEdPrivateKeyFromPEM(
	edPrivPEM,
)
signed, err := jwt.NewWithClaims(
	jwt.SigningMethodEdDSA,
	claims,
).SignedString(edKey)

// for keyFunc
edPub, err := jwt.ParseEdPublicKeyFromPEM(
	edPubPEM,
)
```

</div>

**Recommendation:** HS256 when there is only one service. RS256 or EdDSA when other services also verify, so they only need the public key. Details in [Algorithms & Keys](#jwt--algoritma-kunci).

## Verifying tokens

**What it is for:** checking a token from the client before trusting its contents: the signature, the time, who made it, and who it is for.

**Input:** `tokenString` = the token without the `Bearer ` prefix.

<div class="versions">

#### ParseWithClaims + options ★

One call that checks everything.

- The order is: token format, algorithm, signature, then claims (`exp` and `nbf` if present, plus the rules from the options).
- In v5 an invalid token **always** returns an `err`. So `err == nil` means the token is valid.
- The claims are still filled in when there is an error. For an expired token, `err` is set but `c.Role` is filled too.

**Use it when:** every verification for login and permissions.

**Watch out:** do not use the contents of `c` when `err != nil`. They may be forged or no longer valid.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithIssuer("auth.example.com"),
	jwt.WithAudience("api.example.com"),
	jwt.WithExpirationRequired(),
	jwt.WithLeeway(30*time.Second),
)
// err = nil → c.Subject = "user-123"
```

#### Reusing NewParser

`jwt.NewParser` keeps all the options in one parser.

- Create it once at startup, then call `parser.ParseWithClaims` on every request. The result is the same as the card next to it.
- The rules live in one place, so no handler forgets one of the options.
- Tested with 50 concurrent goroutines and `-race`: no problems.

**Use it when:** tokens are verified in many places, such as HTTP middleware, gRPC, and websockets.

**Watch out:** if you need different rules (another audience, say), create a separate parser. Do not add options to a parser that is shared.

```go
var parser = jwt.NewParser(
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithIssuer("auth.example.com"),
	jwt.WithAudience("api.example.com"),
	jwt.WithExpirationRequired(),
	jwt.WithLeeway(30*time.Second),
)

c := &Claims{}
_, err := parser.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
)
```

#### Without claim checks

`jwt.WithoutClaimsValidation()` still checks the signature but **skips** every claim check.

- An expired token with a genuine signature: `err = nil`.
- `exp`, `nbf`, `iss`, `aud`, and the `Validate` method are not checked at all.

**Use it when:** you need to read an expired token whose signature is genuine, for example to get its `jti` or `sub` at logout.

**Watch out:** never use it in authentication middleware. Expired tokens would be accepted.

```go
c := &Claims{}
_, err := jwt.ParseWithClaims(
	tokenString,
	c,
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
	jwt.WithoutClaimsValidation(),
)
// token expired 2 minutes ago → err = nil,
//   c.ID is still readable
```

#### ParseUnverified (debug only)

Reads the token's contents **without** checking the signature.

- A forged token with payload `{"sub":"user-lain"}` and a junk signature (`abc`) gives `err = nil` and `Subject = "user-lain"`. Only `tok.Valid` is `false`.

**Use it when:** debugging, for example looking inside a token while hunting a bug.

**Watch out:** never use it for authentication. Anyone can create a token with another user's `sub`.

```go
tok, _, err := jwt.NewParser().
	ParseUnverified(tokenString, &Claims{})
// forged token: err = nil, Subject =
// "user-lain", tok.Valid = false
```

</div>

**Recommendation:** `ParseWithClaims` with `WithValidMethods`, `WithExpirationRequired`, `WithIssuer`, and `WithAudience`. Keep it in one function (`ParseAccessToken`) or one `NewParser`. Details in [Verifying Tokens](#jwt--verifikasi).

## Restricting the algorithm

**What it is for:** stopping an attacker from choosing the algorithm through the `alg` header, for example `alg: none` (no signature) or *algorithm confusion* (an HS256 token signed with the public key).

**Input:** `pubPEM` = contents of `public.pem` (`[]byte`), `forged` and `noneToken` = fake tokens made by an attacker.

<div class="versions">

#### WithValidMethods ★

The server decides which algorithms it accepts.

- A token with any other `alg` is rejected **before** the signature is checked: `token signature is invalid: signing method HS384 is invalid`.
- `errors.Is(err, jwt.ErrTokenSignatureInvalid)` is `true`.
- An `alg: none` token is rejected too: `signing method none is invalid`.

**Use it when:** always, on every verification.

**Watch out:** write the names exactly: `"HS256"`, `"RS256"`, `"ES256"`, `"EdDSA"`. Or use `jwt.SigningMethodHS256.Alg()` to avoid typos.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithValidMethods([]string{"HS256"}),
)
// HS384 token → token signature is invalid:
//   signing method HS384 is invalid
// "none" token → token signature is
//   invalid: signing method none is invalid
```

#### Type check in keyFunc

`keyFunc` checks `t.Method` before returning the key.

- When rejected, the error is `token is unverifiable: error while executing keyfunc: algorithm not allowed: HS256`. `errors.Is(err, jwt.ErrTokenUnverifiable)` is `true`.
- It checks the algorithm **family**. `HS384` and `HS512` also pass the `*jwt.SigningMethodHMAC` check. On the other hand, `PS256` is **not** a `*jwt.SigningMethodRSA` (its type is `*jwt.SigningMethodRSAPSS`).

**Use it when:** older code that does not use `WithValidMethods` yet, or as an extra layer.

**Watch out:** looser than `WithValidMethods`, because the whole family passes.

```go
keyFunc := func(t *jwt.Token) (any, error) {
	if _, ok :=
		t.Method.(*jwt.SigningMethodHMAC);
		!ok {
		return nil, fmt.Errorf(
			"algorithm not allowed: %v",
			t.Header["alg"],
		)
	}
	// HS384 and HS512 still pass this check
	return secret, nil
}
```

#### No restriction (dangerous)

No `WithValidMethods` and no type check in `keyFunc`.

- Algorithm confusion test: the attacker makes an HS256 token signed with the contents of `public.pem` as the secret.
- If `keyFunc` returns an `*rsa.PublicKey`, that token happens to be rejected anyway: `key is of invalid type: HMAC verify expects []byte`.
- But if `keyFunc` returns `[]byte` (PEM contents kept in config, for example), the forged token is **accepted**.

**Use it when:** never.

**Watch out:** without a restriction, security depends on whatever key type `keyFunc` happens to return. One small change to `keyFunc` can open the hole.

```go
// server uses RS256, but keyFunc returns
// the contents of public.pem ([]byte)
_, err := jwt.ParseWithClaims(
	forged,
	&Claims{},
	func(t *jwt.Token) (any, error) {
		return pubPEM, nil
	},
)
// err = nil → forged token accepted!
// + WithValidMethods([]string{"RS256"}) →
//   signing method HS256 is invalid
```

#### alg none tokens

A token with header `{"alg":"none"}` and an empty signature part.

- Rejected by default as long as `keyFunc` returns a normal key: `token signature is invalid: token is unverifiable: 'none' signature type is not allowed`.
- Accepted only if `keyFunc` returns `jwt.UnsafeAllowNoneSignatureType`. The name starts with `Unsafe` on purpose, so it stands out in code review.
- With `WithValidMethods`, `none` is still rejected even if `keyFunc` returns that constant.

**Use it when:** never in production.

**Watch out:** search the project for `UnsafeAllowNoneSignatureType`. If it appears outside tests, it is a security hole.

```go
// header {"alg":"none"}, empty signature
// part
_, err := jwt.ParseWithClaims(
	noneToken,
	&Claims{},
	keyFunc,
)
// token signature is invalid: token is
// unverifiable: 'none' signature type is
// not allowed

// passes only if keyFunc returns
// jwt.UnsafeAllowNoneSignatureType
// and WithValidMethods is not set
```

</div>

**Recommendation:** always set `WithValidMethods` with the algorithms you actually use, usually just one. Details in [Verifying Tokens](#jwt--verifikasi).

## Time rules: exp, nbf, iat

**What it is for:** limiting a token's lifetime, rejecting tokens that may not be used yet, and allowing for server clocks that differ by a few seconds.

**Input:** `noExpToken` = a token without an `exp` claim.

<div class="versions">

#### WithExpirationRequired ★

Requires the token to have an `exp`.

- By default, `exp` is checked only **if present**. A token without `exp` passes with `err = nil`, which means it is valid forever.
- With this option: `token has invalid claims: token is missing required claim: exp claim is required`.
- `errors.Is` is `true` for both `jwt.ErrTokenRequiredClaimMissing` and `jwt.ErrTokenInvalidClaims`.

**Use it when:** always.

**Watch out:** `exp` must be in Unix **seconds**. A token whose `exp` is in milliseconds (`UnixMilli`) from one hour ago is still **accepted**, because it reads as the year 58926. Always fill it with `jwt.NewNumericDate`.

```go
_, err := jwt.ParseWithClaims(
	noExpToken,
	&Claims{},
	keyFunc,
)
// err = nil → the token is valid forever

_, err = jwt.ParseWithClaims(
	noExpToken,
	&Claims{},
	keyFunc,
	jwt.WithExpirationRequired(),
)
// token has invalid claims: token is
// missing required claim: exp claim is
// required
```

#### WithLeeway

A time tolerance for `exp`, `nbf`, and `iat`.

- Without leeway, a token that expired 10 seconds ago is rejected: `token has invalid claims: token is expired by 10s`.
- With a 30-second leeway that token passes. A token that expired 2 minutes ago is still rejected: `token is expired by 2m0s`.

**Use it when:** tokens are created and checked on different servers, because their clocks can be a few seconds apart.

**Watch out:** leeway extends the token's life. 30–60 seconds is enough.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithLeeway(30*time.Second),
)
// exp passed 10 seconds ago → err = nil
// exp passed 2 minutes ago → token has
//   invalid claims: token is expired by
//   2m0s
```

#### Valid from later (nbf)

The `nbf` (*not before*) claim: the token may not be used before this time.

- Checked automatically when present, with no option needed.
- `nbf` 5 minutes in the future: `token has invalid claims: token is not valid yet`. `errors.Is(err, jwt.ErrTokenNotValidYet)` is `true`.
- Leeway applies here too: `nbf` 10 seconds in the future with a 30-second leeway still passes.

**Use it when:** a token may only be used from a certain time. For normal tokens, set `nbf` to now.

**Watch out:** if the issuing server's clock runs fast, fresh tokens can be rejected on other servers. Set `WithLeeway`.

```go
claims.NotBefore = jwt.NewNumericDate(
	time.Now().Add(5 * time.Minute),
)
// verified now → token has invalid claims:
//   token is not valid yet
```

#### WithIssuedAt

Rejects tokens whose `iat` (issue time) is in the future.

- By default `iat` is **not** checked. A token with `iat` 10 minutes in the future passes.
- With this option: `token has invalid claims: token used before issued`. `errors.Is(err, jwt.ErrTokenUsedBeforeIssued)` is `true`.

**Use it when:** you want to reject tokens from a server whose clock is wrong.

**Watch out:** `iat` does not limit the token's lifetime. You still need `exp`.

```go
// token with iat 10 minutes in the future
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
)
// err = nil (iat is not checked)

_, err = jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithIssuedAt(),
)
// token has invalid claims: token used
// before issued
```

#### WithTimeFunc (for tests)

Replaces the "current time" the parser uses.

- A 15-minute token with the clock moved forward 14 minutes: passes. Moved 16 minutes: `token is expired by 1m0s`.

**Use it when:** unit tests for expired tokens, without `time.Sleep`.

**Watch out:** do not set it in production code.

```go
later := func() time.Time {
	return time.Now().Add(16 * time.Minute)
}
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithTimeFunc(later),
)
// 15-minute token → token has invalid
//   claims: token is expired by 1m0s
```

</div>

**Recommendation:** `WithExpirationRequired` + `WithLeeway(30*time.Second)`. Fill `exp`, `nbf`, and `iat` with `jwt.NewNumericDate`.

## Issuer and audience

**What it is for:** making sure the token was created by the right auth service (`iss`) and is meant for this API (`aud`), not for another service that uses the same key.

<div class="versions">

#### WithIssuer

The token's `iss` must match this value exactly.

- A different `iss`: `token has invalid claims: token has invalid issuer` (`jwt.ErrTokenInvalidIssuer`).
- No `iss`: `token is missing required claim: iss claim is required`.

**Use it when:** the same key is used in more than one system or environment.

**Watch out:** compared as an exact string. `"https://auth.example.com"` is not the same as `"auth.example.com"`.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithIssuer("auth.example.com"),
)
// other iss → token has invalid claims:
//   token has invalid issuer
// no iss → token has invalid claims: token
//   is missing required claim: iss claim is
//   required
```

#### WithAudience ★

The token's `aud` must contain **one of** the given values.

- `WithAudience("billing.example.com", "api.example.com")` passes when the token only has `api.example.com`.
- In the token, `aud` may be a string or an array. Both are accepted; a string is read as `jwt.ClaimStrings{"api.example.com"}`.
- When creating a token, a one-element `ClaimStrings` is written as an array: `"aud":["api.example.com"]`.
- No `aud`: `aud claim is required`.

**Use it when:** one auth service creates tokens for several APIs.

**Watch out:** if the receiver only accepts `aud` as a string, there is `jwt.MarshalSingleStringAsArray = false`. It is a global variable, so it applies to the whole app.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithAudience("api.example.com"),
)
// aud "api.example.com" or
//   ["api.example.com","admin.example.com"]
//   → passes
// other aud → token has invalid claims:
//   token has invalid audience
```

#### WithAllAudiences

The token's `aud` must contain **all** the given values.

- A token with `aud: ["api.example.com"]` and `WithAllAudiences("api.example.com", "billing.example.com")`: `token has invalid audience`.
- A token containing both: passes.

**Use it when:** rarely. An endpoint that needs a token meant for two purposes at once.

**Watch out:** do not confuse it with `WithAudience(a, b)`, where one is enough.

```go
_, err := jwt.ParseWithClaims(
	tokenString,
	&Claims{},
	keyFunc,
	jwt.WithAllAudiences(
		"api.example.com",
		"billing.example.com",
	),
)
// aud ["api.example.com"] → token has
//   invalid claims: token has invalid
//   audience
// aud
// ["api.example.com","billing.example.com"]
//   → passes
```

</div>

**Recommendation:** set `WithIssuer` + `WithAudience` on every API. Details in [Verifying Tokens](#jwt--verifikasi).

## Reading errors

**What it is for:** telling an expired token (the client just refreshes) apart from a forged or broken one, and logging a clear reason.

**Input:** `err` = the result of `ParseWithClaims`.

<div class="versions">

#### Switch with errors.Is ★

Errors in v5 are wrapped, so the kind is checked with `errors.Is`.

- An expired token: `ErrTokenExpired` **and** `ErrTokenInvalidClaims` are both `true`. That is why `ErrTokenExpired` is checked first.
- `ErrTokenSignatureInvalid` also appears when `WithValidMethods` rejects the algorithm, not only when the signature is wrong.

**Use it when:** middleware that needs to tell the client "expired" so it calls refresh.

**Watch out:** the order of the `case`s matters. `ErrTokenInvalidClaims` above `ErrTokenExpired` also catches expired tokens.

```go
switch {
case err == nil:
	// token is valid
case errors.Is(err, jwt.ErrTokenExpired):
	// expired → client uses the refresh
	//   token
case errors.Is(
	err,
	jwt.ErrTokenSignatureInvalid,
):
	// forged, different key, or algorithm
	// rejected
case errors.Is(err, jwt.ErrTokenMalformed):
	// not a JWT
default:
	// iss, aud, nbf, keyFunc failed, and so
	// on
}
```

#### Causes of ErrTokenMalformed

The token is not a proper `header.payload.signature`.

- An empty string or no dots: `token is malformed: token contains an invalid number of segments`.
- The `Bearer ` prefix was sent along: `could not base64 decode header: illegal base64 data at input byte 6`.
- A cut-off token: `could not base64 decode signature: ...`.

**Use it when:** finding the cause of a 401 from a client or a test.

**Watch out:** the "input byte 6" error almost always means the `Bearer ` prefix was not removed.

```go
_, err := jwt.ParseWithClaims(
	"Bearer "+tokenString,
	&Claims{},
	keyFunc,
)
// token is malformed: could not base64
// decode header: illegal base64 data at
// input byte 6

_, err = jwt.ParseWithClaims(
	"",
	&Claims{},
	keyFunc,
)
// token is malformed: token contains an
// invalid number of segments
```

#### Full message for the log

`err.Error()` holds every reason, joined with commas.

- Expired and wrong `iss` at once: `token has invalid claims: token is expired by 1h0m0s, token has invalid issuer`.
- `keyFunc` returned an error (an unknown `kid`, say): `token is unverifiable: error while executing keyfunc: unknown kid: "2025-01"` (`jwt.ErrTokenUnverifiable`).

**Use it when:** writing the rejection reason to the server log.

**Watch out:** the client only gets a `401`. Do not send error details, and do not log the full token. The `jti` or `sub` is enough.

```go
log.Printf("jwt rejected: %v", err)
// token has invalid claims: token is
// expired by 1h0m0s, token has invalid
// issuer
// the client only gets 401
c.AbortWithStatus(http.StatusUnauthorized)
return
```

</div>

**Recommendation:** a switch with `errors.Is`, `ErrTokenExpired` first. Details in the log, `401` to the client. Details in [Verifying Tokens](#jwt--verifikasi).

## Middleware

**What it is for:** checking the token once before the handler runs, then passing the claims to the handler. Routes that need login do not check the token themselves.

**Input:** `api` = the Gin `/api` group (`router.Group("/api", JWTMiddleware(secret))`), `ParseAccessToken` from [Verifying Tokens](#jwt--verifikasi).

<div class="versions">

#### Authorization: Bearer header ★

The token is read from the `Authorization: Bearer <token>` header with `c.GetHeader`.

- `strings.CutPrefix` removes the `"Bearer "` prefix. No prefix: `401` with the header `WWW-Authenticate: Bearer`.
- Test results: valid token → `200 Hello user-123`. No header, token without the prefix, or lowercase `bearer` → `401`.
- `c.AbortWithStatus` stops the **next** handlers, not the function that is running. That is why a `return` must follow it. The `401` body is empty. Use `c.AbortWithStatusJSON` if the client needs a message.

**Use it when:** APIs for mobile apps, SPAs, or other services.

**Watch out:** the prefix is matched exactly, so `bearer ` (lowercase) is rejected. If some client sends lowercase, compare the scheme name with `strings.EqualFold`.

```go
func JWTMiddleware(
	secret []byte,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		h := c.GetHeader("Authorization")
		tokenString, ok :=
			strings.CutPrefix(h, "Bearer ")
		if !ok || tokenString == "" {
			c.Header(
				"WWW-Authenticate",
				"Bearer",
			)
			c.AbortWithStatus(
				http.StatusUnauthorized,
			)
			return
		}
		claims, err := ParseAccessToken(
			tokenString,
			secret,
		)
		if err != nil {
			c.AbortWithStatus(
				http.StatusUnauthorized,
			)
			return
		}
		c.Set("claims", claims)
		c.Next()
	}
}
```

#### From a cookie

The token is read from the `access_token` cookie with `c.Cookie`. The browser sends it automatically.

- `c.Cookie` returns the error `http.ErrNoCookie` when the cookie is missing.
- Test results: valid cookie → `200`, no cookie → `401`.

**Use it when:** a web app on the same domain that keeps the access token in an `HttpOnly` cookie.

**Watch out:** because it is sent automatically, requests from other sites can carry the cookie too. You need `SameSite` and CSRF protection for POST, PUT, and DELETE.

```go
tokenString, err := c.Cookie(
	"access_token",
)
if err != nil || tokenString == "" {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
claims, err := ParseAccessToken(
	tokenString,
	secret,
)
if err != nil {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
c.Set("claims", claims)
c.Next()
```

#### Getting the claims in a handler

The handler takes the claims the middleware stored with `c.Set`, using `c.Get`. `c.Get` returns `any`, so a type assertion is needed.

- The `, ok` version returns `nil, false` when the middleware is not attached.
- The version without `, ok` **panics** on a route without the middleware. `v.(*Claims)`: `interface conversion: interface {} is nil, not *main.Claims`. `c.MustGet("claims")`: `key claims does not exist`.
- Unlike Fiber, the panic does not stop the server. With `gin.New()` and no Recovery, `net/http` catches the panic and closes the connection: the client gets no response (`EOF`), other routes keep working. With `gin.Default()` (which already has `gin.Recovery()`): `500` with an empty body.

**Use it when:** every handler that needs the user ID or role.

**Watch out:** if you use `gin.New()`, add `router.Use(gin.Recovery())`. Still use the `, ok` version below so the result is `401`, not `500`.

```go
func GetClaims(
	c *gin.Context,
) (*Claims, bool) {
	v, _ := c.Get("claims")
	claims, ok := v.(*Claims)
	return claims, ok
}

api.GET("/me", func(c *gin.Context) {
	claims, ok := GetClaims(c)
	if !ok {
		c.AbortWithStatus(
			http.StatusUnauthorized,
		)
		return
	}
	c.String(
		http.StatusOK,
		"Hello "+claims.Subject,
	)
})
```

#### Role check (RequireRole)

A second middleware attached **after** the JWT middleware.

- Test results: a token with role `user` → `403` (empty body), role `admin` → the handler runs (`204`).
- `401` = not logged in or bad token, `403` = logged in but not allowed.

**Use it when:** routes that only certain roles may use.

**Watch out:** the role in the token can be stale until the token expires. For sensitive actions, also check the database.

```go
func RequireRole(
	role string,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		claims, ok := GetClaims(c)
		if !ok || claims.Role != role {
			c.AbortWithStatus(
				http.StatusForbidden,
			)
			return
		}
		c.Next()
	}
}

api.DELETE(
	"/users/:id",
	RequireRole("admin"),
	deleteUser,
)
```

</div>

**Recommendation:** the Bearer header for APIs. Attach the middleware to the `/api` group (`router.Group`), not to the whole `router` with `router.Use`, so the login route does not need a token. Details in [Middleware](#jwt--middleware).

## Storing tokens on the client

**What it is for:** choosing where the browser keeps the token so a malicious script (XSS) cannot easily steal it and other sites cannot send it (CSRF).

**Input:** `access`, `refresh` = tokens from login, `refreshTTL` = 30 days.

<div class="versions">

#### Refresh token in an HttpOnly cookie ★

The refresh token is kept in a cookie that JavaScript cannot read.

- `httpOnly` (the last argument): scripts cannot read it, so XSS cannot steal it.
- `secure`: sent only over HTTPS. `SameSite=Strict`: not sent from other sites.
- Path `"/auth"`: sent only to `/auth/...`, not with every API request.
- `c.SetCookie` has no SameSite parameter. Call `c.SetSameSite` **before** `c.SetCookie`. Without it, the header has no `SameSite` at all.
- The resulting header: `refresh_token=...; Path=/auth; Max-Age=2592000; HttpOnly; Secure; SameSite=Strict`.

**Use it when:** web apps. This is the recommended pattern.

**Watch out:** if the frontend and the API are on different domains, `Strict` can stop the cookie from being sent. Use `Lax` or `None` (which requires `Secure`) and add CSRF protection. Need another attribute such as `Partitioned`? Use `http.SetCookie(c.Writer, &http.Cookie{...})`.

```go
c.SetSameSite(http.SameSiteStrictMode)
c.SetCookie(
	"refresh_token",
	refresh,
	// maxAge: 2592000 seconds
	int(refreshTTL.Seconds()),
	"/auth", // path
	"",      // domain
	true,    // secure
	true,    // httpOnly
)
```

#### Access token in memory + header

The server sends the access token in the JSON body. The client keeps it in a JavaScript variable and sends it in the `Authorization` header.

- It is lost when the page reloads. The app then calls `/auth/refresh`, and the browser sends the refresh token cookie automatically.
- `gin.H` is a `map[string]any`, so the JSON keys come out in alphabetical order.
- Result: `{"access_token":"eyJ...","expires_in":900,"token_type":"Bearer"}`.

**Use it when:** SPAs or mobile apps. Paired with the refresh token in a cookie.

**Watch out:** XSS can still send requests while the page is open. Prevent XSS with output escaping and a Content Security Policy.

```go
c.JSON(http.StatusOK, gin.H{
	"access_token": access,
	"token_type":   "Bearer",
	"expires_in":   900, // seconds
})
// {"access_token":"eyJ...",
//  "expires_in":900,
//  "token_type":"Bearer"}
```

#### localStorage

The token is kept in the browser's `localStorage`.

- The easiest option, and it survives a page reload.
- Every script on the page can read it, including a malicious XSS script.
- Safe from CSRF, because it is not sent automatically.

**Use it when:** better not. The riskiest option for long-lived tokens.

**Watch out:** never store the refresh token here.

```js
localStorage.setItem(
	"access_token",
	data.access_token,
)
// any script on the page, including XSS,
// can read it:
localStorage.getItem("access_token")
```

#### Access token in a cookie

The access token is also kept in an `HttpOnly` cookie and sent with every request.

- The resulting header: `access_token=...; Path=/; Max-Age=900; HttpOnly; Secure; SameSite=Lax`.
- Read with the cookie middleware (see the Middleware section).

**Use it when:** server-rendered web apps on the same domain, with no JavaScript holding the token.

**Watch out:** `SameSite=Lax` still sends the cookie when the user follows a link from another site (GET navigation). Never change data through GET, and add a CSRF token to forms.

```go
c.SetSameSite(http.SameSiteLaxMode)
c.SetCookie(
	"access_token",
	access,
	900,  // maxAge (seconds)
	"/",  // path
	"",   // domain
	true, // secure
	true, // httpOnly
)
```

#### Deleting the cookie at logout

A cookie is deleted by sending the same cookie with a negative `maxAge`.

- `Path` must match the one used when the cookie was created (`/auth`). If it differs, the browser treats it as another cookie.
- In Gin, `maxAge: -1` **does** delete the cookie. Gin passes it to `net/http`, which writes `Max-Age=0`.
- `maxAge: 0` does **not** delete it. The header becomes `refresh_token=; Path=/auth; HttpOnly; Secure` with no `Max-Age`, so the browser only empties its value.
- Gin has no `ClearCookie`. Gin writes an empty path as `/`, so still pass `"/auth"`.

**Use it when:** logout, or when the refresh token is rejected.

**Watch out:** deleting the cookie only cleans the browser. The refresh token in Redis must be deleted too.

```go
c.SetSameSite(http.SameSiteStrictMode)
c.SetCookie(
	"refresh_token",
	"",
	-1, // maxAge < 0 = delete
	// must match the one used at creation
	"/auth",
	"",
	true,
	true,
)
// refresh_token=; Path=/auth; Max-Age=0;
// HttpOnly; Secure; SameSite=Strict
```

</div>

**Recommendation:** the access token in memory + header, the refresh token in an `HttpOnly; Secure; SameSite=Strict; Path=/auth` cookie. Details in [Storing Tokens on the Client](#jwt--penyimpanan-client).

## Refresh tokens

**What it is for:** keeping users logged in for days without handing out long-lived access tokens.

**Input:** `rdb` = go-redis client, `oldToken` = refresh token from the cookie, `hashToken` = SHA-256 in hex (as in the Refresh Token chapter), `refreshTTL` = 30 days.

<div class="versions">

#### One long access token

There is only one token, valid for 30 days.

- No refresh endpoint or Redis needed.
- A leaked token can be used for 30 days, and the old role inside it stays in effect that long.

**Use it when:** prototypes or internal tools that are not sensitive.

**Watch out:** it cannot be revoked without a denylist. For real apps, use access + refresh tokens.

```go
claims.ExpiresAt = jwt.NewNumericDate(
	time.Now().Add(30 * 24 * time.Hour),
)
// leaked token = usable for 30 days; the
// old role stays in effect for 30 days
```

#### Creating a random refresh token

The refresh token is a random (*opaque*) string, not a JWT.

- 32 bytes from `crypto/rand`, base64url-encoded: 43 characters.
- Redis stores its SHA-256 **hash** (64 hex characters), not the token itself. If Redis leaks, the hash cannot be used to log in.
- The key is deleted automatically when its TTL runs out.

**Use it when:** on every login and every rotation.

**Watch out:** use `crypto/rand`, not `math/rand`, because `math/rand` output can be guessed.

```go
b := make([]byte, 32)
_, err := rand.Read(b) // crypto/rand
// 43 characters
refresh := base64.RawURLEncoding.
	EncodeToString(b)

err = rdb.Set(
	ctx,
	"refresh:"+hashToken(refresh),
	userID,
	refreshTTL,
).Err()
```

#### Refresh without rotation

The refresh token is read with `Get` and not deleted.

- The same token can be used again and again until its TTL runs out.
- Simpler, and several tabs refreshing at once do not get in each other's way.

**Use it when:** rarely. Only when rotation is truly not possible.

**Watch out:** a stolen token can be used alongside its owner without anyone noticing, for 30 days.

```go
userID, err := rdb.Get(
	ctx,
	"refresh:"+hashToken(oldToken),
).Result()
// the same token can be used again and
// again until the TTL runs out
```

#### Rotation with GetDel ★

Each refresh token can be used only **once**. After use it is replaced with a new one.

- `GetDel` reads and deletes the key in one step (atomic). Two simultaneous requests cannot use the same token.
- Test results: first use → `"user-123"`, second use → `err = redis.Nil`.

**Use it when:** the default for real apps.

**Watch out:** `GetDel` needs Redis 6.2 or newer. If several requests call refresh at once, the second one fails. The client must make sure only one refresh runs at a time.

```go
userID, err := rdb.GetDel(
	ctx,
	"refresh:"+hashToken(oldToken),
).Result()
if errors.Is(err, redis.Nil) {
	// already used, revoked, or expired
	return ErrInvalidRefreshToken
}
// then: create and store a new refresh
// token, and create a new access token
```

#### Rotation + reuse detection

Rotation plus a check: does a token that was already used show up again?

- Each login has a `familyID`. The set `family:<id>` holds the hashes of every refresh token from that login.
- After a rotation, the old hash is recorded in `refresh:used:<hash>`.
- If an old token shows up again, it was most likely stolen. Every token in its family is deleted.
- Test results: rotating `t1` → succeeds. `t1` used again → reuse detected, 2 keys deleted. The new token `t2` stops working too.

**Use it when:** sensitive apps (finance, admin panels) that need to know when a refresh token is stolen.

**Watch out:** it needs more keys in Redis. The value of `refresh:<hash>` must also store the `familyID`, so the new token can join the same family.

```go
// after a successful rotation: record that
// the old hash has been used
rdb.Set(
	ctx,
	"refresh:used:"+oldHash,
	familyID,
	refreshTTL,
)

// GetDel returned redis.Nil → was this
//   token used before?
familyID, err := rdb.Get(
	ctx,
	"refresh:used:"+oldHash,
).Result()
if err == nil {
	// reused → delete every token in this
	//   family
	hashes, _ := rdb.SMembers(
		ctx,
		"family:"+familyID,
	).Result()
	keys := []string{"family:" + familyID}
	for _, h := range hashes {
		keys = append(keys, "refresh:"+h)
	}
	rdb.Del(ctx, keys...)
}
```

</div>

**Recommendation:** a 15-minute access token + a refresh token rotated with `GetDel`. Add reuse detection for sensitive apps. Details in [Access Tokens & Refresh Tokens](#jwt--refresh-token).

## Logout and revoking tokens

**What it is for:** making a token that has not expired yet unusable, for example at logout, after a password change, or when an account is blocked.

**Input:** `claims` = verified access token claims, `refreshToken` = from the cookie, `userID` = the user's ID.

<div class="versions">

#### Short access + delete the refresh token ★

At logout, just delete the refresh token from Redis.

- The access token in use stays valid until `exp`, at most 15 minutes.
- No extra check on each request.

**Use it when:** the default for most apps.

**Watch out:** if the access token was stolen, the thief can still use it until it expires.

```go
err := rdb.Del(
	ctx,
	"refresh:"+hashToken(refreshToken),
).Err()
// the access token stays valid until exp
// (15 minutes at most)
```

#### jti denylist

The access token's `jti` goes on a deny list in Redis until the token expires.

- Key TTL = the token's remaining lifetime. Test results: `Exists` → `1`, `TTL` → `14m59s`. When the TTL runs out, the key disappears by itself.
- The middleware checks `Exists` after the token passes verification.

**Use it when:** logout must take effect immediately, for example in banking apps or admin panels.

**Watch out:** skip it when `ttl <= 0`. go-redis `Set` with a negative or `0` duration stores the key **without** a TTL, so it never goes away. If Redis is down, `Exists` returns `0` along with an error. Do not ignore that error (fail closed).

```go
ttl := time.Until(claims.ExpiresAt.Time)
if ttl > 0 {
	err = rdb.Set(
		ctx,
		"jwt:deny:"+claims.ID,
		"1",
		ttl,
	).Err()
}

// in the middleware, after the token is
// valid:
// 1 = revoked
denied, err := rdb.Exists(
	ctx,
	"jwt:deny:"+claims.ID,
).Result()
```

#### Per-user token version

The `tv` claim holds a version number. Raise the number to reject every old token of that user.

- `Incr` on a key that does not exist yet: `0 → 1`. Every token with `tv: 0` is rejected at once.
- Missing key: `Get(...).Int64()` → `0` with `redis.Nil`.

**Use it when:** "log out of all devices", password changes, or blocked accounts.

**Watch out:** when Redis is down, `Get(...).Int64()` also returns `0` (with a dial error). If the error is ignored, tokens with `tv: 0` get through. Tell `redis.Nil` apart from other errors, as below. In a Gin middleware, `ctx` = `c.Request.Context()`.

```go
// extra claim in the Claims struct:
// TokenVersion int64 `json:"tv"`

// log out of all devices: 0 → 1
rdb.Incr(ctx, "user:"+userID+":tv")

// in the middleware:
current, err := rdb.Get(
	ctx,
	"user:"+claims.Subject+":tv",
).Int64()
if err != nil &&
	!errors.Is(err, redis.Nil) {
	// Redis problem: reject
	c.AbortWithStatus(
		http.StatusServiceUnavailable,
	)
	return
}
if claims.TokenVersion != current {
	c.AbortWithStatus(
		http.StatusUnauthorized,
	)
	return
}
```

#### Delete all of a user's refresh tokens

All of a user's refresh token hashes are kept in one Redis Set, then deleted together.

- Each login adds its hash to `user:<id>:refresh` with `SAdd`.
- Test results: 2 refresh tokens + 1 Set → `Del` returns `3`.

**Use it when:** paired with the token version. The token version rejects old access tokens; this revokes their refresh tokens.

**Watch out:** on rotation, the new hash must also be added to this Set. If you forget, rotated tokens are not deleted.

```go
hashes, err := rdb.SMembers(
	ctx,
	"user:"+userID+":refresh",
).Result()
keys := []string{
	"user:" + userID + ":refresh",
}
for _, h := range hashes {
	keys = append(keys, "refresh:"+h)
}
// 2 tokens + 1 Set → 3
n, err := rdb.Del(ctx, keys...).Result()
```

</div>

**Recommendation:** start with short access tokens + deleting the refresh token. Add a denylist when logout must take effect immediately, and a token version for "log out of all devices". Details in [Logout & Revoking Tokens](#jwt--logout-revoke).

## Key rotation

**What it is for:** replacing the secret or key regularly, or when it leaks, without logging every user out.

**Input:** `oldSecret`, `newSecret` = the old and new secrets (`[]byte`).

<div class="versions">

#### kid + key map ★

Each token gets a key ID label (`kid`) in its header. `keyFunc` picks the key by that label.

- The resulting header: `{"alg":"HS256","kid":"2026-12","typ":"JWT"}`. The constant `jwt.HeaderKeyID` holds `"kid"`.
- An unknown or missing `kid`, or one whose key was removed: `token is unverifiable: error while executing keyfunc: unknown kid: "2026-11"`.
- A new `kid` but signed with the old key: `token signature is invalid: signature is invalid`.

**Use it when:** regular rotation. The old key is still accepted until its last token expires.

**Watch out:** the rotation order: add the new key to the map, start signing with it, wait for old tokens to expire, then remove the old key.

```go
keys := map[string][]byte{
	// still accepted until old tokens
	// expire
	"2026-11": oldSecret,
	// used for new tokens
	"2026-12": newSecret,
}

token := jwt.NewWithClaims(
	jwt.SigningMethodHS256,
	claims,
)
token.Header[jwt.HeaderKeyID] = "2026-12"
signed, err := token.SignedString(
	keys["2026-12"],
)

keyFunc := func(t *jwt.Token) (any, error) {
	kid, _ := t.Header["kid"].(string)
	key, ok := keys[kid]
	if !ok {
		return nil, fmt.Errorf(
			"unknown kid: %q",
			kid,
		)
	}
	return key, nil
}
```

#### VerificationKeySet

`keyFunc` returns several keys at once. The library tries them one by one and stops at the one that matches.

- A token without a `kid` signed with the old key: passes.
- No key matches: `token signature is invalid: signature is invalid`.
- An empty set: `token is unverifiable: keyfunc returned empty verification key set`.
- Works with public keys too (`*rsa.PublicKey`).

**Use it when:** old tokens have no `kid` yet (during a migration), or the issuer does not set `kid`.

**Watch out:** a token that does not match is tried against every key, so verification is slower (noticeable with RSA). Put the newest key first.

```go
keyFunc := func(t *jwt.Token) (any, error) {
	return jwt.VerificationKeySet{
		// tried in order
		Keys: []jwt.VerificationKey{
			newSecret,
			oldSecret,
		},
	}, nil
}
```

#### Replace the key at once

The old secret is replaced with the new one immediately.

- Every old token is rejected at once: `token signature is invalid: signature is invalid`.
- Every user must log in again.

**Use it when:** the key has leaked. Fake tokens made with the old key are rejected at once too.

**Watch out:** refresh tokens in Redis are not affected, because they are not JWTs. If the key leaked because the server was breached, revoke every refresh token too.

```go
secret = newSecret
// every old token → token signature is
//   invalid: signature is invalid
```

</div>

**Recommendation:** `kid` + a key map for regular rotation. `VerificationKeySet` only while migrating tokens that have no `kid`. Replace the key at once only when it has leaked. Details in [Algorithms & Keys](#jwt--algoritma-kunci).
