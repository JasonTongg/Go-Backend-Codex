**Middleware** is a function that runs before the handler, for every incoming request. A rate limiter is usually installed here, so handlers don't have to call it themselves.

The example below uses Fiber and the `redis_rate` library from [Library redis_rate](#rate-limit--library). Install it first:

```bash
go get github.com/go-redis/redis_rate/v10
```

## Middleware

```go
// RateLimit limits requests per IP with redis_rate.
func RateLimit(limiter *redis_rate.Limiter, name string, limit redis_rate.Limit) fiber.Handler {
	return func(c *fiber.Ctx) error {
		key := name + ":ip:" + c.IP() // stored in Redis as rate:login:ip:10.0.0.7

		res, err := limiter.Allow(c.UserContext(), key, limit)
		if err != nil {
			return c.Next() // Redis error: let it through (fail open)
		}

		c.Set("X-RateLimit-Remaining", strconv.Itoa(res.Remaining)) // quota left
		if res.Allowed == 0 {
			c.Set(fiber.HeaderRetryAfter, strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			return fiber.ErrTooManyRequests // 429
		}
		return c.Next()
	}
}
```

What happens for each request:

1. Build the key: limit name + IP, for example `login:ip:10.0.0.7`. The library adds the `rate:` prefix itself, so in Redis the key is `rate:login:ip:10.0.0.7`.
2. `limiter.Allow` records 1 request and answers whether it may pass.
3. If Redis errors: let the request through (fail open).
4. Set the `X-RateLimit-Remaining` header from `res.Remaining`.
5. If rejected (`res.Allowed == 0`): set `Retry-After` (seconds, rounded up), then `return fiber.ErrTooManyRequests`, Fiber's built-in error with status `429`.
6. If allowed: `c.Next()` passes it on to the handler.

```anim
{
  "title": "Rate limiting in middleware: every request is checked before the handler",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "limiter", "sub": "middleware"},
    {"id": "redis", "label": "Redis"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "request"},
    {"id": "key", "from": "mw", "to": "mw", "label": "key `login:ip:10.0.0.7`"},
    {"from": "mw", "to": "redis", "label": "`limiter.Allow`"},
    {"from": "redis", "to": "mw", "label": "`res`", "dashed": true},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"id": "deny", "from": "mw", "to": "client", "label": "429 + `Retry-After`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "The request reaches the middleware before the handler."},
    {"nodes": ["mw"], "edges": ["key"], "text": "The middleware builds a key from the limit name + IP, for example `login:ip:10.0.0.7`."},
    {"nodes": ["redis"], "edges": ["mw>redis"], "token": {"edge": "mw>redis", "label": "Allow"}, "text": "`limiter.Allow` records 1 request in Redis and answers whether it may pass."},
    {"nodes": ["mw"], "edges": ["redis>mw"], "token": {"edge": "redis>mw", "label": "res"}, "text": "If Redis errors, the request is let through (fail open); otherwise the `X-RateLimit-Remaining` header is set from `res.Remaining`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Allowed: `c.Next()` passes the request on to the handler."},
    {"nodes": ["client"], "edges": ["deny"], "token": {"edge": "deny", "label": "429"}, "text": "Rejected (`res.Allowed == 0`): the answer is `429` with `Retry-After`, for example 20 seconds for `PerMinute(3)`."}
  ]
}
```

Wiring it up, with a different limit per endpoint:

```go
limiter := redis_rate.NewLimiter(rdb) // create it once, when the app starts

app.Post("/api/users/_login", RateLimit(limiter, "login", redis_rate.PerMinute(5)), userController.Login)
app.Get("/api/categories", RateLimit(limiter, "api", redis_rate.PerMinute(100)), categoryController.List)
```

Login is limited to 5 per minute, the category list to 100 per minute. Each limit name has its own quota.

For endpoints after login, count per user instead of per IP. In this project the user id is in `middleware.GetUser(c).ID`:

```go
key := name + ":user:" + middleware.GetUser(c).ID
```

Want to use your own `FixedWindow` from [Fixed Window Counter](#rate-limit--fixed-window)? Replace the `limiter.Allow(...)` line with `FixedWindow(...)`. Everything else stays the same.

## The response when a request is rejected (429)

The results of 4 requests to `/api/users/_login` with `PerMinute(3)`:

| Request | Status | `X-RateLimit-Remaining` | `Retry-After` | Body |
| --- | --- | --- | --- | --- |
| 1 | 200 | 2 | | from the handler |
| 2 | 200 | 1 | | from the handler |
| 3 | 200 | 0 | | from the handler |
| 4 | **429** | 0 | 20 | `{"errors":"Too Many Requests"}` |

The full response to the 4th request:

```http
HTTP/1.1 429 Too Many Requests
Content-Type: application/json
Retry-After: 20
X-RateLimit-Remaining: 0

{"errors":"Too Many Requests"}
```

| Part | Purpose |
| --- | --- |
| `429 Too Many Requests` | the standard HTTP code for "too many requests" |
| `Retry-After: 20` | the client knows when to retry, without guessing. At 3 per minute, one slot comes back every 60 ÷ 3 = 20 seconds |
| `X-RateLimit-Remaining` | quota left, so the client can slow down before it hits 429 |
| body `{"errors": ...}` | produced by the project's error handler (`NewErrorHandler` in `internal/config/fiber.go`), which turns every `*fiber.Error` into JSON. So the format matches every other API error. With Fiber's default error handler, the body is the plain text `Too Many Requests` |

`X-RateLimit-*` isn't an official standard, but it is widely used. The IETF (the body that writes internet standards) is also defining `RateLimit` and `RateLimit-Policy` headers. Pick one style, then use it consistently.

## When Redis fails: fail open or fail closed

The rate limiter depends on Redis. So you have to decide: if Redis errors, is the request let through or rejected?

|  | Fail open | Fail closed |
| --- | --- | --- |
| When Redis errors | the request is let through | the request is rejected (`503`) |
| Risk | no protection for a while | the application goes down even though only Redis has a problem |
| Good for | general APIs, read pages | login, OTP, password reset, payments |

The middleware above fails open. To fail closed (for example on login), replace `return c.Next()` in the Redis-error branch with:

```go
return fiber.ErrServiceUnavailable // 503
```

The results with Redis unreachable: fail open → `200`, fail closed → `503`.

**Don't reply 429 when Redis fails.** 429 means "you sent too much", but the problem is on the server. As a result, the client waits and retries for nothing, and monitoring records an attack that never happened.

Also give the Redis client used by the limiter **short timeouts**. The go-redis v9.24 defaults are 5 seconds to dial (open a connection) and 5 seconds to read (wait for an answer). When the Redis host does not answer at all (server down or network cut), go-redis also tries to dial up to 5 times (`DialerRetries`), with a 100 ms pause in between. As a result, every request hangs for about **25 seconds** (measured: 25.4 seconds) before the fail-open or fail-closed decision is even reached. With only `DialTimeout: 200 * time.Millisecond` it drops to 1.4 seconds (5 times 200 ms). Add `DialerRetries: 1` to bring it down to about 200 ms.

## Where to put it

- **As early as possible**, before expensive work such as database queries or calls to other APIs. Rejected requests should be cheap.
- **Public endpoints** (login, sign-up, forgot password): per IP, before authentication.
- **Endpoints after login**: per user, after the token is verified, since the user id is needed. Try to keep token verification cheap too, for example [a JWT verified without the database](#jwt--verifikasi).
- **Different limits per endpoint**: use different limit names.

## IPs behind a load balancer

Many applications don't receive requests straight from users. There is a **reverse proxy** or **load balancer** in front, a server that receives requests and forwards them to the application.

The problem is that `c.IP()` then returns the proxy's IP, not the user's. Every user seems to come from the same IP, shares one counter, and they all get 429 together.

The real IP is in the `X-Forwarded-For` header. But clients can put anything in that header. So the rules are:

- Read that header **only** when the request really comes from a proxy you trust.
- Take the **rightmost IP that isn't one of your proxies**, not the leftmost.

Frameworks usually have a *trusted proxy* setting for this. In Fiber, see the `ProxyHeader`, `EnableTrustedProxyCheck`, and `TrustedProxies` options in `fiber.Config`.

**Be careful with `c.IP()` in Fiber v2.52.** When `ProxyHeader` is set to `X-Forwarded-For` and the request comes from a trusted proxy (or `EnableTrustedProxyCheck` is off), `c.IP()` returns **the raw header value**, for example `"1.2.3.4, 203.0.113.7"`, or even arbitrary text such as `"hello-world"`. With `EnableIPValidation` on, `c.IP()` returns the **leftmost** valid IP, which the client can fake. So don't use `c.IP()` directly as a rate limit key. Read `c.IPs()` from the right and skip your own proxies' IPs, as in the [Cheat Sheet](#rate-limit--cheat-sheet) section on the real IP behind a proxy.

```text
X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2
                 │         │            └─ your proxy
                 │         └─ the IP to use: the rightmost one that isn't your proxy
                 └─ can be forged by the client
```

Why not the leftmost? Because the left part can be written by the client itself before the request reaches your proxy. The right part is added by the proxy, so it is more trustworthy.
