**Middleware** is a function that runs before the handler, for every incoming request. A rate limiter is usually installed here, so handlers don't have to call it themselves.

The example below uses Gin v1.12.0 and the `redis_rate` library from [Library redis_rate](#rate-limit--library). Install them first:

```bash
go get github.com/gin-gonic/gin@v1.12.0
go get github.com/go-redis/redis_rate/v10
```

## Middleware

```go
// RateLimit limits requests per IP with redis_rate.
func RateLimit(limiter *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := name + ":ip:" + c.ClientIP() // stored in Redis as rate:login:ip:10.0.0.7

		res, err := limiter.Allow(c.Request.Context(), key, limit)
		if err != nil {
			c.Next() // Redis error: let it through (fail open)
			return
		}

		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining)) // quota left
		if res.Allowed == 0 {
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"errors": "Too Many Requests"}) // 429
			return
		}
		c.Next()
	}
}
```

What happens for each request:

1. Build the key: limit name + IP, for example `login:ip:10.0.0.7`. The library adds the `rate:` prefix itself, so in Redis the key is `rate:login:ip:10.0.0.7`.
2. `limiter.Allow` records 1 request and answers whether it may pass. `c.Request.Context()` is used as the `ctx`, so the Redis command also stops if the client drops the connection.
3. If Redis errors: let the request through (fail open).
4. Set the `X-RateLimit-Remaining` header from `res.Remaining` with `c.Header`.
5. If rejected (`res.Allowed == 0`): set `Retry-After` (seconds, rounded up), then `c.AbortWithStatusJSON` writes status `429` and a JSON body, and stops the handlers that come after.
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

Two things to remember in Gin:

- **Gin handlers don't return an error.** The response is written right in the middleware.
- **You still need `return` after `c.Abort*`.** `c.AbortWithStatusJSON` only stops the **next** handlers from running. The current function keeps going to its end. Without `return`, the lines below it still run, so another header or a second response may be written. Measured: code after `c.AbortWithStatus(429)` still ran, while the next handler did not.

Wiring it up, with a different limit per endpoint:

```go
router := gin.New()
router.SetTrustedProxies(nil) // no proxy: ClientIP() = the connection's IP (see the IP section below)

limiter := redis_rate.NewLimiter(rdb) // create it once, when the app starts

router.POST("/api/users/_login", RateLimit(limiter, "login", redis_rate.PerMinute(5)), userController.Login)
router.GET("/api/categories", RateLimit(limiter, "api", redis_rate.PerMinute(100)), categoryController.List)
```

Login is limited to 5 per minute, the category list to 100 per minute. Each limit name has its own quota.

**Don't skip `router.SetTrustedProxies`.** By default Gin trusts **every** proxy, so `c.ClientIP()` reads the `X-Forwarded-For` header, which clients can fill with anything. The explanation is in the **IPs behind a load balancer** section below.

For endpoints after login, count per user instead of per IP. The auth middleware stores the user id with `c.Set("user_id", ...)`, and the limiter reads it with `c.GetString`:

```go
key := name + ":user:" + c.GetString("user_id")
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
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Remaining: 0

{"errors":"Too Many Requests"}
```

The header shows up as `X-Ratelimit-Remaining` because `net/http` (which Gin uses) writes header names in their canonical form. HTTP header names are case-insensitive, so clients can still read it as `X-RateLimit-Remaining`.

| Part | Purpose |
| --- | --- |
| `429 Too Many Requests` | the standard HTTP code for "too many requests" |
| `Retry-After: 20` | the client knows when to retry, without guessing. At 3 per minute, one slot comes back every 60 ÷ 3 = 20 seconds |
| `X-RateLimit-Remaining` | quota left, so the client can slow down before it hits 429 |
| body `{"errors": ...}` | written directly by `c.AbortWithStatusJSON` in the middleware. Gin has no built-in central error handler, so use the same `gin.H{"errors": ...}` shape in every handler to keep API errors in one format. With just `c.AbortWithStatus(429)`, the body is **empty** and there is no `Content-Type` |

Want one place that turns every error into JSON? In Gin that is a middleware that reads `c.Errors` **after** `c.Next()`:

```go
// ErrorHandler turns the errors in c.Errors into JSON, in one place.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // run the handlers first
		if len(c.Errors) > 0 && !c.Writer.Written() {
			c.JSON(c.Writer.Status(), gin.H{"errors": c.Errors.Last().Error()})
		}
	}
}

var ErrTooManyRequests = errors.New("Too Many Requests")

// in RateLimit, replace c.AbortWithStatusJSON(...) with:
c.Status(http.StatusTooManyRequests)
_ = c.Error(ErrTooManyRequests)
c.Abort()
return
```

Install it with `router.Use(ErrorHandler())` before the other routes. The result is the same: `429` with the body `{"errors":"Too Many Requests"}`. Use `c.Status` + `c.Abort`, not `c.AbortWithError`, because `AbortWithError` sends the status to the client right away, so `ErrorHandler` can no longer write a body (`c.Writer.Written()` is already `true`).

`X-RateLimit-*` isn't an official standard, but it is widely used. The IETF (the body that writes internet standards) is also defining `RateLimit` and `RateLimit-Policy` headers. Pick one style, then use it consistently.

## When Redis fails: fail open or fail closed

The rate limiter depends on Redis. So you have to decide: if Redis errors, is the request let through or rejected?

|  | Fail open | Fail closed |
| --- | --- | --- |
| When Redis errors | the request is let through | the request is rejected (`503`) |
| Risk | no protection for a while | the application goes down even though only Redis has a problem |
| Good for | general APIs, read pages | login, OTP, password reset, payments |

The middleware above fails open. To fail closed (for example on login), replace `c.Next()` in the Redis-error branch with:

```go
c.AbortWithStatusJSON(http.StatusServiceUnavailable, gin.H{"errors": "Service Unavailable"}) // 503
return
```

The results with Redis unreachable: fail open → `200`, fail closed → `503` with the body `{"errors":"Service Unavailable"}`.

**Don't reply 429 when Redis fails.** 429 means "you sent too much", but the problem is on the server. As a result, the client waits and retries for nothing, and monitoring records an attack that never happened.

Also give the Redis client used by the limiter **short timeouts**. The go-redis v9.24 defaults are 5 seconds to dial (open a connection) and 5 seconds to read (wait for an answer). When the Redis host does not answer at all (server down or network cut), go-redis also tries to dial up to 5 times (`DialerRetries`), with a 100 ms pause in between. As a result, every request hangs for about **25 seconds** (measured: 25.4 seconds) before the fail-open or fail-closed decision is even reached. With only `DialTimeout: 200 * time.Millisecond` it drops to 1.4 seconds (5 times 200 ms). Add `DialerRetries: 1` to bring it down to about 200 ms.

## Where to put it

- **As early as possible**, before expensive work such as database queries or calls to other APIs. Rejected requests should be cheap.
- **Public endpoints** (login, sign-up, forgot password): per IP, before authentication.
- **Endpoints after login**: per user, after the token is verified, since the user id is needed. Try to keep token verification cheap too, for example [a JWT verified without the database](#jwt--verifikasi).
- **Different limits per endpoint**: use different limit names.
- **`router.Use` before the routes.** In Gin, middleware from `router.Use` only applies to routes registered **after** the `Use` line. Measured: a route registered before `router.Use(RateLimit(...))` was never limited.

## IPs behind a load balancer

Many applications don't receive requests straight from users. There is a **reverse proxy** or **load balancer** in front, a server that receives requests and forwards them to the application.

The user's real IP is in the `X-Forwarded-For` header, which the proxy adds. But clients can also put anything in that header. So the rules are:

- Read that header **only** when the request really comes from a proxy you trust.
- Take the **rightmost IP that isn't one of your proxies**, not the leftmost.

**Gin's dangerous default: every proxy is trusted.** Gin's `c.ClientIP()` **already reads** `X-Forwarded-For` and `X-Real-IP` with no setup at all. Because every address counts as a trusted proxy, Gin walks the header all the way to the **leftmost** IP, which is the part the client wrote. Results measured on Gin v1.12.0 with a plain `gin.New()`:

| Connection from | Header | `c.ClientIP()` |
| --- | --- | --- |
| `10.0.0.9` (direct, no proxy) | `X-Forwarded-For: 6.6.6.6` | `6.6.6.6` (fake) |
| `10.0.0.9` | `X-Real-IP: 6.6.6.6` | `6.6.6.6` (fake) |
| `10.0.0.2` (proxy) | `X-Forwarded-For: 1.2.3.4, 203.0.113.7` | `1.2.3.4` (fake) |

An attacker sending 20 login requests with a random fake IP in the header passed **20 of 20** with `PerMinute(5)`, because every request got a fresh counter.

In debug mode, Gin prints a warning on `router.Run()`:

```text
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
```

That warning doesn't appear in release mode (`GIN_MODE=release`), and it doesn't appear when the server is started with `http.Server{Handler: router}`, because only `router.Run*` prints it. So don't rely on the warning; always set it in code.

The fix, depending on how the app is run:

```go
// 1. No proxy: ignore every header, ClientIP() = the connection's IP
router.SetTrustedProxies(nil)

// 2. Behind your own proxy: list the proxy IPs or CIDRs
router.SetTrustedProxies([]string{"10.0.0.2"}) // or "10.0.0.0/8"
router.RemoteIPHeaders = []string{"X-Forwarded-For"} // only the header your proxy writes

// 3. Behind Cloudflare: read the CF-Connecting-IP header
router.TrustedPlatform = gin.PlatformCloudflare
```

`SetTrustedProxies` returns an error when an IP or CIDR is invalid. Check that error when the app starts.

With the right proxy list, Gin already applies the "rightmost that isn't a proxy" rule itself: it walks the header from the right, skips trusted proxy IPs, and uses the first IP that isn't a proxy. No hand-written loop is needed. Results measured with `SetTrustedProxies([]string{"10.0.0.2"})`:

| Connection from | Header | `c.ClientIP()` |
| --- | --- | --- |
| `10.0.0.2` (proxy) | `X-Forwarded-For: 1.2.3.4, 203.0.113.7` | `203.0.113.7` |
| `10.0.0.2` | `X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2` | `203.0.113.7` |
| `198.51.100.5` (not a proxy) | `X-Forwarded-For: 6.6.6.6` | `198.51.100.5` (header ignored) |
| `10.0.0.2` | `X-Forwarded-For: hello-world` | `10.0.0.2` (not an IP, falls back to the connection IP) |

The same attacker now passes only **5 of 20**, both through the proxy and directly.

Things to watch:

- **`X-Real-IP` is read too.** The default `RemoteIPHeaders` is `X-Forwarded-For`, then `X-Real-IP`. When `X-Forwarded-For` is empty or not a valid IP, Gin tries `X-Real-IP`. Measured: a request from the trusted proxy with no `X-Forwarded-For` but with `X-Real-IP: 6.6.6.6` gave `6.6.6.6`. If your proxy doesn't overwrite `X-Real-IP`, set `router.RemoteIPHeaders` to only the header your proxy really writes. With `[]string{"X-Forwarded-For"}`, the same request gave `10.0.0.2`.
- **`TrustedPlatform` doesn't check where the connection comes from.** The platform header is read first, before the proxy list. Measured: a direct request from `198.51.100.5` with `CF-Connecting-IP: 6.6.6.6` gave `6.6.6.6`, even with `SetTrustedProxies(nil)`. Use it only when the app can't be reached except through Cloudflare (for example, a firewall that only accepts Cloudflare IPs).
- **No proxy but forgot `SetTrustedProxies(nil)`** = fake headers are trusted right away (the first row of the default table above).
- **Behind a proxy but `SetTrustedProxies(nil)`** = every user appears to come from the proxy's IP and shares one counter. Measured: after the first user used 5 requests, a second user through the same proxy got **429** right away.

`c.RemoteIP()` always returns the connection's IP (from `Request.RemoteAddr`) without reading any header. Use it when you need the address that is actually connected, for example for logs.

```text
X-Forwarded-For: 1.2.3.4, 203.0.113.7, 10.0.0.2
                 │         │            └─ your proxy (listed in SetTrustedProxies)
                 │         └─ the IP ClientIP() uses: the rightmost one that isn't your proxy
                 └─ can be forged by the client (used by ClientIP() when every proxy is trusted)
```

Why not the leftmost? Because the left part can be written by the client itself before the request reaches your proxy. The right part is added by the proxy, so it is more trustworthy.
