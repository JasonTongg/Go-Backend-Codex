This chapter sums up all the earlier chapters in three forms: a checklist, a list of common mistakes, and a cheat sheet (a quick reference of functions). Use the checklist before your app goes to production, and open the cheat sheet when you forget a function name.

## Secure JWT checklist

Tick the items one by one. If something is missing, go back to the related chapter.

**Creating tokens**

- [ ] Use `github.com/golang-jwt/jwt/v5`.
- [ ] A secret of at least 32 random bytes, read from an environment variable or a secret manager.
- [ ] Claims use a struct with `jwt.RegisteredClaims`, not `MapClaims`.
- [ ] Set `sub`, `exp`, `iat`, `iss`, `aud`, and `jti`.
- [ ] Times are created with `jwt.NewNumericDate` (Unix seconds).
- [ ] Access tokens live 5–15 minutes.
- [ ] No secrets or personal data in the payload.

**Verifying tokens**

- [ ] Always use `ParseWithClaims` with `WithValidMethods`.
- [ ] `WithExpirationRequired`, `WithIssuer`, and `WithAudience` are set.
- [ ] Clients only get a `401`; the details go to the log.
- [ ] Never use `ParseUnverified` for authentication.

**Sessions and logout**

- [ ] Refresh tokens are random strings, stored as hashes in Redis or a database.
- [ ] Refresh tokens are rotated (replaced with a new one) on every use (`GetDel`).
- [ ] Logout deletes the refresh token, and denylists the `jti` when needed.
- [ ] Password changes and account blocks revoke all of the user's tokens.

**Client and transport**

- [ ] Everything goes over HTTPS.
- [ ] Refresh tokens are stored in an `HttpOnly; Secure; SameSite` cookie.
- [ ] Tokens never appear in URLs or logs.

## Common mistakes

The mistakes that happen most often, what they cause, and how to fix them:

| Mistake | Result | Fix |
| --- | --- | --- |
| Not restricting the algorithm | attackers can use `alg: none` or algorithm confusion | `jwt.WithValidMethods` |
| No `exp`, or `exp` not required | the token is valid forever | set `ExpiresAt` and use `WithExpirationRequired` |
| `exp` in milliseconds (`UnixMilli`) | the token won't expire for thousands of years | `jwt.NewNumericDate(t)` |
| A home-made time claim such as `"expire"` | the library does not check it automatically | use the standard `exp` claim |
| A short secret, or one written in code | it can be guessed or leak through git | 32 random bytes from an environment variable |
| `SignedString("secret")` with a `string` | error `key is of invalid type` | `[]byte("...")` for HS256 |
| `MapClaims` with unchecked type assertions | panics when a claim is missing | a claims struct |
| Access tokens that live 30 days | a leaked token works for 30 days | 5–15 minutes plus a refresh token |
| Logout only deletes the token on the client | a stolen token stays valid | delete the refresh token and denylist the `jti` |
| A password or personal data in the payload | anyone can read it | only the ID and role |
| An old library (`jwt` v3, `dgrijalva/jwt-go`) | no security fixes | `golang-jwt/jwt/v5` |

## Cheat sheet

Functions from the `golang-jwt/jwt/v5` library used in the earlier chapters:

| Function | Purpose |
| --- | --- |
| `jwt.NewWithClaims(method, claims)` | create an unsigned token |
| `token.SignedString(key)` | sign it, returns a `string` |
| `token.Header["kid"] = "..."` | set a key ID for rotation |
| `jwt.ParseWithClaims(s, &Claims{}, keyFunc, opts...)` | verify and fill in the claims |
| `jwt.RegisteredClaims` | standard claims: `Issuer`, `Subject`, `Audience`, `ExpiresAt`, `NotBefore`, `IssuedAt`, `ID` |
| `jwt.NewNumericDate(t)` | `time.Time` to Unix seconds |
| `jwt.ClaimStrings{"..."}` | the value for `Audience` |
| `jwt.WithValidMethods`, `WithExpirationRequired`, `WithIssuer`, `WithAudience`, `WithLeeway`, `WithIssuedAt` | verification rules |
| `jwt.ErrTokenExpired`, `ErrTokenSignatureInvalid`, `ErrTokenMalformed`, `ErrTokenNotValidYet` | checked with `errors.Is` |
| `jwt.SigningMethodHS256`, `SigningMethodRS256`, `SigningMethodES256`, `SigningMethodEdDSA` | signing algorithms |
| `jwt.ParseRSAPrivateKeyFromPEM`, `ParseRSAPublicKeyFromPEM`, `ParseEdPrivateKeyFromPEM`, `ParseEdPublicKeyFromPEM` | load keys from PEM files |

Redis commands (through the go-redis library) used for refresh tokens and logout:

| Redis command | Purpose |
| --- | --- |
| `Set(ctx, "refresh:"+hash, userID, ttl)` | store a refresh token |
| `GetDel(ctx, "refresh:"+hash)` | use a refresh token once (rotation) |
| `Del(ctx, "refresh:"+hash)` | revoke a refresh token on logout |
| `Set(ctx, "jwt:deny:"+jti, "1", remaining)` | put an access token on the denylist |
| `Exists(ctx, "jwt:deny:"+jti)` | check the denylist in middleware |
| `Incr(ctx, "user:"+id+":tv")` | log out of all devices |
