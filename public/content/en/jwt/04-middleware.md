Most routes in an API need a login, such as `/api/me` or `/api/orders`. Instead of checking the token in every handler one by one, we use **middleware**: code that runs **before** the handler.

This middleware is like a security guard at the door. It checks the token once. If it is valid, the request goes through and the user's data (the claims) is passed on to the handler. If it is not valid, the request is rejected right away and the handler never runs.

The client sends the token in the `Authorization` header with the `Bearer ` prefix (with a space):

```http
GET /api/me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Middleware

The examples in this chapter use Fiber, like this project. The pattern is the same for other frameworks. The steps:

1. Read the token from the header and drop the `Bearer ` prefix.
2. If there is no token, reject with `401`.
3. Verify the token with `ParseAccessToken` (from the Verifying Tokens chapter). If it fails, reject with `401`.
4. If it passes, store the claims in `c.Locals`, then continue to the handler.

```go
// JWTMiddleware checks the access token in the "Authorization: Bearer <token>" header.
func JWTMiddleware(secret []byte) fiber.Handler {
	return func(c *fiber.Ctx) error {
		tokenString, ok := strings.CutPrefix(c.Get("Authorization"), "Bearer ")
		if !ok || tokenString == "" {
			c.Set(fiber.HeaderWWWAuthenticate, "Bearer")
			return fiber.ErrUnauthorized // 401: no token
		}

		claims, err := ParseAccessToken(tokenString, secret)
		if err != nil {
			c.Set(fiber.HeaderWWWAuthenticate, `Bearer error="invalid_token"`)
			return fiber.ErrUnauthorized // 401: invalid token
		}

		c.Locals("claims", claims) // hand it to the handler
		return c.Next()
	}
}

// GetClaims returns the claims stored by JWTMiddleware.
func GetClaims(c *fiber.Ctx) *Claims {
	return c.Locals("claims").(*Claims)
}
```

**In short:**

- `strings.CutPrefix` drops the `"Bearer "` prefix. If the prefix isn't there, `ok` is `false`. (Needs Go 1.20 or later.)
- The `WWW-Authenticate` header tells the client that the server expects a `Bearer` token.
- `c.Locals` is Fiber's place to attach data that travels with the request. Handlers read the claims from it through `GetClaims`.

**Names from outside this snippet:**

- `ParseAccessToken`, `Claims`: from [Verifying Tokens](#/jwt/verifikasi) and [Setup & Creating Tokens](#/jwt/membuat-token).

How to attach it to routes. The login route gets no middleware, because the user has no token yet when logging in:

```go
app.Post("/auth/login", login) // no middleware
api := app.Group("/api", JWTMiddleware(secret))
api.Get("/me", func(c *fiber.Ctx) error {
	return c.SendString("Hello " + GetClaims(c).Subject)
})
```

Attach the middleware to a **group** (`/api`), not to the whole `app`. If it is on the whole `app`, the login and register routes need a token too, but the user does not have one yet at that point.

## Checking roles

Sometimes being logged in is not enough. For example, only an admin may delete users. For that, add a **second middleware** after the JWT one. It reads the role from the claims and rejects the request if the role does not match:

```go
// RequireRole goes after JWTMiddleware. It rejects the request if the role doesn't match.
func RequireRole(role string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if GetClaims(c).Role != role {
			return fiber.ErrForbidden // 403: logged in, but not allowed
		}
		return c.Next()
	}
}
```

To use it, put it before the handler:

```go
api.Delete("/users/:id", RequireRole("admin"), deleteUser)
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
    {"nodes": ["jwt"], "edges": ["jwt>role"], "token": {"edge": "jwt>role", "label": "claims"}, "text": "Valid token: the claims are stored in `c.Locals`, then the request moves on to `RequireRole(\"admin\")`."},
    {"nodes": ["role"], "text": "`RequireRole` reads the role from the claims; if it isn't `admin`, the answer is `403`."},
    {"nodes": ["h"], "edges": ["role>h"], "token": {"edge": "role>h", "label": "request"}, "text": "Past both guards, the request reaches the `deleteUser` handler."}
  ]
}
```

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
