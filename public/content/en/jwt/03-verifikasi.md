**Verification** means checking that the token a client sent is genuine, has not been changed, and has not expired. It is the most important part of JWT.

Why does it matter? Anyone can read what is inside a token. If the server only reads the contents (decodes them) without checking the signature, anyone can forge a token, for example by writing `"sub": "another-user"` themselves.

The function below is the right way to verify a token. It returns the claims if the token is valid, or an error if it is not:

```go
func ParseAccessToken(tokenString string, secret []byte) (*Claims, error) {
	claims := &Claims{}
	_, err := jwt.ParseWithClaims(tokenString, claims,
		func(t *jwt.Token) (any, error) {
			return secret, nil
		},
		jwt.WithValidMethods([]string{jwt.SigningMethodHS256.Alg()}),
		jwt.WithIssuer("auth.example.com"),
		jwt.WithAudience("api.example.com"),
		jwt.WithExpirationRequired(),
		jwt.WithLeeway(30*time.Second),
	)
	if err != nil {
		return nil, err
	}
	return claims, nil
}
```

In v5, `ParseWithClaims` always returns an `error` when the token is invalid, so checking `err` is enough. If `err == nil`, the token is safe to use.

## ParseWithClaims parameters

`ParseWithClaims` takes four things. The numbers in this code comment are explained in the table:

```go
jwt.ParseWithClaims(tokenString, claims, keyFunc, options...)
//                  ①            ②       ③        ④
```

| No | Parameter | What it holds |
| --- | --- | --- |
| ① | `tokenString` | the token from the header, **without** the `Bearer ` prefix |
| ② | `claims` | a pointer to your claims struct, filled in by the parser |
| ③ | `keyFunc` | a function that returns the key to verify with. It can read `t.Header["kid"]` to pick a key |
| ④ | `options` | extra rules, see the table below |

`keyFunc` may look odd: why is the key given through a function instead of directly? Because sometimes a server has more than one key, and the right key depends on the token's header. If there is only one key, the function is just `return secret, nil`, as in the example above.

## Options you should always set

By default, the library only checks the basics. Options add rules so the check is stricter.

| Option | What it does | Without it |
| --- | --- | --- |
| `WithValidMethods([]string{"HS256"})` | accepts only the listed algorithms | open to *algorithm confusion* attacks |
| `WithExpirationRequired()` | rejects tokens with no `exp` | a token without `exp` is valid forever |
| `WithIssuer("...")` | `iss` must match | tokens from another system with the same secret are accepted |
| `WithAudience("...")` | `aud` must contain this value | tokens meant for another service are accepted |
| `WithLeeway(30*time.Second)` | tolerates clock differences between servers | tokens can be rejected because clocks differ by a few seconds |
| `WithIssuedAt()` | rejects tokens whose `iat` is in the future | – |

An example that sets all six options from the table:

```go
claims := &Claims{}
_, err := jwt.ParseWithClaims(tokenString, claims,
	func(t *jwt.Token) (any, error) { return secret, nil },
	jwt.WithValidMethods([]string{"HS256"}), // accept HS256 only
	jwt.WithExpirationRequired(),            // the token must have exp
	jwt.WithIssuer("auth.example.com"),      // iss must match exactly
	jwt.WithAudience("api.example.com"),     // aud must contain this API
	jwt.WithLeeway(30*time.Second),          // allow 30s of clock difference
	jwt.WithIssuedAt(),                      // reject an iat in the future
)
```

What is **checked automatically**, without any option:

- the signature
- `exp` (if present)
- `nbf` (if present)

Note the words "if present". A token with no `exp` still passes, unless you set `WithExpirationRequired()`.

### Why `WithValidMethods` is required

The problem: the algorithm is written in the token's header, and that header is written by **whoever sends the token**, not by the server. So an attacker can put anything there.

Two examples of the attack:

- The attacker changes `alg` to `none`, which means "this token needs no signature".
- Your server uses RS256 (which has a public key, a key anyone is allowed to see). The attacker changes `alg` to `HS256` and signs a fake token using that public key as the secret. This is called *algorithm confusion*.

With `WithValidMethods`, the server **does not trust** the `alg` in the token. It only accepts the algorithms it chose itself.

## Telling errors apart

When verification fails, you sometimes need to know why. The most important question: did the token just expire (the client only needs to refresh), or is it fake? Check with `errors.Is`:

```go
claims, err := ParseAccessToken(tokenString, secret)
switch {
case err == nil:
	// valid token, use claims.Subject
case errors.Is(err, jwt.ErrTokenExpired):
	// expired: the client should use its refresh token
case errors.Is(err, jwt.ErrTokenSignatureInvalid):
	// bad signature: the token was forged or the key is different
case errors.Is(err, jwt.ErrTokenMalformed):
	// not a JWT at all
case errors.Is(err, jwt.ErrTokenNotValidYet):
	// nbf is still in the future
default:
	// iss, aud, or another rule did not match
}

// two more errors from the table, checked the same way
if errors.Is(err, jwt.ErrTokenUnverifiable) {
	// keyFunc failed, e.g. the kid is unknown
}
if errors.Is(err, jwt.ErrTokenInvalidClaims) {
	// a claim did not pass: iss, aud, exp, nbf, etc.
}
```

| Error | Common cause |
| --- | --- |
| `jwt.ErrTokenMalformed` | empty string, the `Bearer ` prefix was sent along, truncated token |
| `jwt.ErrTokenSignatureInvalid` | the token was changed, or the server's secret is different |
| `jwt.ErrTokenExpired` | `exp` has passed |
| `jwt.ErrTokenNotValidYet` | `nbf` has not been reached |
| `jwt.ErrTokenUnverifiable` | `keyFunc` returned an error, e.g. an unknown `kid` |
| `jwt.ErrTokenInvalidClaims` | `iss`, `aud`, or a required claim did not match |

What do you send to the client?

- Send the client a plain `401 Unauthorized`. Don't tell it the details of why it failed.
- Write the details to the server log only.
- The one thing worth telling the client: that the token **expired**, so it knows to refresh.

## Never use ParseUnverified for authentication

`jwt.NewParser().ParseUnverified(...)` reads a token **without checking the signature**. It exists for debugging only, for example to look inside a token while hunting a bug.

Used for login, it lets anyone craft a fake token with another user's `sub`, and the server will believe it.

**In short:** for authentication, always use `ParseWithClaims` with `WithValidMethods`. Never `ParseUnverified`.
