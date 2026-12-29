Most routes in an API need a login, such as `/api/me` or `/api/orders`. Instead of checking the token in every handler one by one, we use **middleware**: code that runs **before** the handler.

This middleware is like a security guard at the door. It checks the token once. If it is valid, the request goes through and the user's data (the claims) is passed on to the handler. If it is not valid, the request is rejected right away and the handler never runs.

The client sends the token in the `Authorization` header with the `Bearer ` prefix (with a space):

```http
GET /api/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Middleware

The pattern is the same for other frameworks. The steps:

1. Read the token from the header and drop the `Bearer ` prefix.
2. If there is no token, reject with `401`.
3. Verify the token with `ParseAccessToken` (from the Verifying Tokens chapter). If it fails, reject with `401`.
4. If it passes, store the claims with `c.Set`, then continue to the handler with `c.Next()`.

```go
// JWTMiddleware checks the access token in the "Authorization: Bearer <token>" header.
func JWTMiddleware(secret []byte) gin.HandlerFunc {
	return func(c *gin.Context) {
		tokenString, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Header("WWW-Authenticate", "Bearer")
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"}) // 401: no token
			return
		}

		claims, err := ParseAccessToken(tokenString, secret)
		if err != nil {
			c.Header("WWW-Authenticate", `Bearer error="invalid_token"`)
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"}) // 401: invalid token
			return
		}

		c.Set("claims", claims) // hand it to the handler
		c.Next()
	}
}

// GetClaims returns the claims stored by JWTMiddleware.
func GetClaims(c *gin.Context) *Claims {
	return c.MustGet("claims").(*Claims)
}
```

**In short:**

- `strings.CutPrefix` drops the `"Bearer "` prefix. If the prefix isn't there, `ok` is `false`. (Needs Go 1.20 or later.)
- The `WWW-Authenticate` header tells the client that the server expects a `Bearer` token. In Gin, response headers are set with `c.Header`, and request headers are read with `c.GetHeader`.
- Gin handlers don't return an `error`. The response is written in place with `c.AbortWithStatusJSON`, and the function ends with `return`.
- `c.Set` is Gin's place to attach data that travels with the request. Handlers read the claims from it through `GetClaims`.
- `c.MustGet` **panics** if the `"claims"` key is missing, for example when a route forgot `JWTMiddleware`. With the `gin.Recovery()` middleware (already part of `gin.Default()`), that panic becomes a `500`. To avoid the panic, use `v, ok := c.Get("claims")` and check `ok`.

**You must `Abort`, not just `return`.** In Gin, a middleware that only writes a response and returns does **not** stop the chain. Gin still calls the next handler:

```go
// WRONG: Abort is never called
if c.GetHeader("Authorization") == "" {
	c.JSON(http.StatusUnauthorized, gin.H{"error": "unauthorized"})
	return // the handler still runs!
}
```

Test result: the status stays `401`, but the handler still runs and the body holds two JSON values at once: `{"error":"unauthorized"}{"secret":"data"}`. The secret data goes out too. On the other side, `c.Abort()` only stops the **next** handlers, not the function that is running. So the pair is always `c.AbortWithStatusJSON(...)` and then `return`.

**Names from outside this snippet:**

- `ParseAccessToken`, `Claims`: from [Verifying Tokens](#/jwt/verifikasi) and [Setup & Creating Tokens](#/jwt/membuat-token).

How to attach it to routes. The login route gets no middleware, because the user has no token yet when logging in:

```go
router.POST("/auth/login", login) // no middleware
api := router.Group("/api", JWTMiddleware(secret))
api.GET("/me", func(c *gin.Context) {
	c.String(http.StatusOK, "Hello "+GetClaims(c).Subject)
})
```

Attach the middleware to a **group** (`/api`), not to the whole `router` with `router.Use`. If it is on the whole `router`, the login and register routes need a token too, but the user does not have one yet at that point.

In Gin, group middleware only runs for routes that are actually registered. A request to a path that doesn't exist, such as `GET /api/nope` without a token, gets `404 page not found` right away without passing through `JWTMiddleware`.

## Checking roles

Sometimes being logged in is not enough. For example, only an admin may delete users. For that, add a **second middleware** after the JWT one. It reads the role from the claims and rejects the request if the role does not match:

```go
// RequireRole goes after JWTMiddleware. It rejects the request if the role doesn't match.
func RequireRole(role string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if GetClaims(c).Role != role {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": "forbidden"}) // 403: logged in, but not allowed
			return
		}
		c.Next()
	}
}
```

To use it, put it before the handler:

```go
api.DELETE("/users/:id", RequireRole("admin"), deleteUser)
```

The order: `JWTMiddleware` runs first (who are you?), then `RequireRole` (are you allowed?), and only then the handler.

```anim
{
  "title": "Two guards in a row: JWTMiddleware, then RequireRole",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "jwt", "label": "1. JWTMiddleware", "sub": "check token"},
    {"id": "role", "label": "2. RequireRole", "sub": "`\"admin\"`"},
    {"id": "h", "label": "`deleteUser`"}
  ],
  "edges": [
    {"from": "req", "to": "jwt"},
    {"from": "jwt", "to": "role"},
    {"from": "role", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>jwt"], "token": {"edge": "req>jwt", "label": "request"}, "text": "The request comes in and meets the first guard, `JWTMiddleware`."},
    {"nodes": ["jwt"], "text": "`JWTMiddleware` takes the token from the header and verifies it; if it's missing or invalid, the answer is `401`."},
    {"nodes": ["jwt"], "edges": ["jwt>role"], "token": {"edge": "jwt>role", "label": "claims"}, "text": "Valid token: the claims are stored with `c.Set`, then `c.Next()` passes the request on to `RequireRole(\"admin\")`."},
    {"nodes": ["role"], "text": "`RequireRole` reads the role from the claims; if it isn't `admin`, the answer is `403`."},
    {"nodes": ["h"], "edges": ["role>h"], "token": {"edge": "role>h", "label": "request"}, "text": "Past both guards, the request reaches the `deleteUser` handler."}
  ]
}
```

Test results with `httptest`:

| Request | Status | Body |
| --- | --- | --- |
| `DELETE /api/users/7` without a token | `401` | `{"error":"unauthorized"}` |
| `DELETE /api/users/7` with a `user` role token | `403` | `{"error":"forbidden"}` |
| `DELETE /api/users/7` with an `admin` role token | `200` | `deleted 7` |

These two statuses are often mixed up:

| Status | When | Example |
| --- | --- | --- |
| `401 Unauthorized` | the server does not know who you are: token missing, wrong, or expired | log in or refresh the token |
| `403 Forbidden` | the server knows who you are, but you are not allowed | a regular user opening an admin page |

**In short:** 401 = "who are you?", 403 = "I know who you are, but you can't come in".

## Tips

- **Claims can go stale.** Claims are only as fresh as the moment the token was issued. So on sensitive endpoints, important state (such as a blocked account) still needs a database check.
- **Never log the full token.** Anyone reading the log could use it. Log the `jti` or `sub` instead.
- **Don't read the token from the query string.** If there is no `Authorization` header, do not look for the token in the URL like `?token=...`. URLs end up in server logs, browser history, and the `Referer` header, so the token leaks easily.
- **Claims in goroutines.** If a handler starts a goroutine that needs request data, read the claims first (`claims := GetClaims(c)`) or use `c.Copy()`. Don't pass the original `c` to the goroutine, because Gin reuses `*gin.Context` once the request is done.
