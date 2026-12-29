Until now we have started the server with `app.Listen(":8080")`. That is fine for learning. For production three things need attention: **timeouts** (so a slow client cannot hold a connection forever), **graceful shutdown** (so running requests are not cut off during a deploy), and **health checks** (so the load balancer knows when the server is ready).

Everything in this chapter was run with Fiber v2.52.9 and Go 1.25 or newer. Fiber runs on top of fasthttp, so a few things differ from `net/http` (for example there is no `http.Server` that we hold ourselves). The differences are covered in each section.

## app.Listen and fiber.Config

**What it is for:** setting connection timeouts, stopping the server cleanly, and changing server behaviour without touching handlers. All of it goes through one place: `fiber.Config` in `fiber.New`.

In Fiber there is no `http.Server` that we build ourselves. The `*fiber.App` already wraps the fasthttp server, and its settings are passed through `fiber.Config`. So `app.Listen(addr)` is not a "shortcut without timeouts" like `r.Run` in other frameworks: timeouts can still be set, just through the config.

`app.Listen(addr)` does four things in order: opens a TCP listener, runs the `OnListen` hooks, prints the banner (unless `DisableStartupMessage: true`), then serves connections. It **blocks** until the server is shut down. So when `main` needs to wait for a signal, `Listen` runs in a goroutine.

The important defaults, read from `fiber.New().Config()`:

| Field | Default | Meaning |
| --- | --- | --- |
| `ReadTimeout` | `0` (no limit) | time to read the whole request |
| `WriteTimeout` | `0` (no limit) | time to write the response |
| `IdleTimeout` | `0` (no limit) | how long a keep-alive connection may sit idle |
| `ReadBufferSize` | `4096` | per-connection buffer, also the header size limit |
| `BodyLimit` | `4194304` (4 MB) | maximum body size |
| `Prefork` | `false` | a single process |
| `ProxyHeader` | empty | `c.IP()` does not read proxy headers |
| `EnableTrustedProxyCheck` | `false` | every connection counts as a trusted proxy (when `ProxyHeader` is set) |

Important: **Fiber's defaults have no timeouts at all**. A server exposed straight to the internet with the default config can be held hostage by a client that is deliberately slow. Set at least `ReadTimeout` and `IdleTimeout`.

## Timeouts

**What it is for:** dropping connections from slow or stuck clients, so the server's connections and memory are not exhausted by them.

```go
app := fiber.New(fiber.Config{
	ReadTimeout:  10 * time.Second,
	WriteTimeout: 15 * time.Second,
	IdleTimeout:  60 * time.Second,
})
```

| Field | What it limits |
| --- | --- |
| `ReadTimeout` | time to read the request (headers and body) until complete. Defends against clients sending data very slowly (Slowloris attacks) |
| `WriteTimeout` | time to **write** the response to the client |
| `IdleTimeout` | how long a keep-alive connection may sit idle waiting for the next request. When 0, Fiber uses the `ReadTimeout` value |

The numbers above are just examples. A real experiment with `ReadTimeout: 1s` and `IdleTimeout: 2s`, using raw TCP connections:

| Experiment | Result |
| --- | --- |
| send half of the request headers, then stay silent | the server answers `408 Request Timeout` and closes the connection after 1.0 seconds |
| send one complete request, then stay silent (keep-alive) | the server closes the connection after 2.0 seconds |

`WriteTimeout` is often misunderstood. It does **not** limit how long the handler runs. Experiment with `WriteTimeout: 1s`:

| Endpoint | Behaviour | Result |
| --- | --- | --- |
| handler sleeps 2 seconds then `c.SendString("done")` | a slow handler, but a fast response write | `200`, body `done`, finished in 2.0 seconds |
| `c.Send` of 50 MB to a client limited to 10 MB/second | a long response write | truncated: the client receives only about 20 MB, then the connection closes (curl exit 18) |

So `WriteTimeout` cuts off slow **writes**. If an endpoint serves big downloads or an SSE stream (see [the Response chapter](#fiber--response)), this limit must be generous. The time limit for **handler logic** (slow queries, calling other APIs) is set with a context, see [the Context, Goroutines & Timeouts chapter](#fiber--context).

## Graceful shutdown

**What it is for:** deploying a new version, restarting a container, or Kubernetes sending `SIGTERM`. Without graceful shutdown the process dies instantly and running requests (a payment only half processed, say) are cut off.

The steps:

1. Create a context that is cancelled when the process receives `SIGINT` (Ctrl+C) or `SIGTERM`, with `signal.NotifyContext`.
2. Run `app.Listen` in a goroutine.
3. Wait until the context is cancelled (`<-ctx.Done()`).
4. Call `app.ShutdownWithTimeout(...)`. It closes the listener (no new connections), closes idle connections, then waits for running requests to finish.

```go
package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gofiber/fiber/v2"
)

func main() {
	app := fiber.New(fiber.Config{
		ReadTimeout:  10 * time.Second,
		WriteTimeout: 15 * time.Second,
		IdleTimeout:  60 * time.Second,
	})

	app.Get("/slow", func(c *fiber.Ctx) error {
		time.Sleep(3 * time.Second)
		return c.SendString("done")
	})

	app.Hooks().OnListen(func(d fiber.ListenData) error {
		log.Printf("hook: listening on %s:%s tls=%v",
			d.Host, d.Port, d.TLS)
		return nil
	})
	app.Hooks().OnShutdown(func() error {
		log.Println("hook: OnShutdown ran")
		return nil
	})

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM,
	)
	defer stop()

	go func() {
		if err := app.Listen(":18921"); err != nil {
			log.Fatalf("server: %v", err)
		}
		log.Println("Listen returned")
	}()

	<-ctx.Done()
	stop()
	log.Println("shutdown started")

	err := app.ShutdownWithTimeout(10 * time.Second)
	if err != nil {
		log.Printf("forced shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

Things to note:

- Unlike `http.Server`, `app.Listen` returns **`nil`** (not `ErrServerClosed`) after shutdown. So `if err != nil` is enough, no `errors.Is` needed.
- `Listen` returns **immediately** when shutdown begins, while `ShutdownWithTimeout` is still waiting for running requests. So `main` must wait for `ShutdownWithTimeout` to finish, not for `Listen`. In the program above that happens automatically, because `main` calls it directly.
- `stop()` is called after the first signal. After that, a second Ctrl+C kills the process immediately (Go's default behaviour), useful if shutdown gets stuck.
- When the time limit runs out, `ShutdownWithTimeout` cuts the connections that are still active and returns an error.
- Alternatives: `app.Shutdown()` (waits forever) and `app.ShutdownWithContext(ctx)` (the limit comes from a context).

Experiment result: the program is started, then `GET /slow` is sent (it takes 3 seconds). One second later the process receives `SIGTERM`.

| Event | Result |
| --- | --- |
| the `GET /slow` running when `SIGTERM` arrives | still finishes: status `200`, body `done` |
| a new request after `SIGTERM` | not served (curl waits until its 1 second timeout, with no response) |
| an idle keep-alive connection when `SIGTERM` arrives | closed immediately, the process finishes in about 1 second |
| log order | `hook: listening on 0.0.0.0:18921 tls=false`, `shutdown started`, `Listen returned`, then after that request finishes `hook: OnShutdown ran` and `server stopped` |

```anim
{
  "title": "Graceful shutdown: SIGTERM arrives while GET /slow is still running",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "srv", "label": "server", "sub": "`app`"},
    {"id": "main", "label": "main"},
    {"id": "os", "label": "OS"}
  ],
  "edges": [
    {"id": "notify", "from": "main", "to": "main", "label": "`signal.NotifyContext`"},
    {"from": "main", "to": "srv", "label": "`go app.Listen(...)`"},
    {"from": "client", "to": "srv", "label": "GET /slow (3 s)"},
    {"id": "wait", "from": "main", "to": "main", "label": "`<-ctx.Done()`"},
    {"from": "os", "to": "main", "label": "`SIGTERM`"},
    {"id": "shutdown", "from": "main", "to": "srv", "label": "`ShutdownWithTimeout`"},
    {"id": "new", "from": "client", "to": "srv", "label": "new request", "dashed": true},
    {"from": "srv", "to": "client", "label": "200 done"},
    {"from": "srv", "to": "main", "label": "returns", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["notify"], "text": "1. `main` creates a context that is cancelled when the process receives `SIGINT` or `SIGTERM`, with `signal.NotifyContext`."},
    {"nodes": ["srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "go"}, "text": "2. `app.Listen` runs in a goroutine."},
    {"nodes": ["client", "srv"], "edges": ["client>srv"], "token": {"edge": "client>srv", "label": "request"}, "text": "The client sends `GET /slow`, which takes 3 seconds."},
    {"nodes": ["main"], "edges": ["wait"], "text": "3. `main` waits until the context is cancelled (`<-ctx.Done()`)."},
    {"nodes": ["os", "main"], "edges": ["os>main"], "token": {"edge": "os>main", "label": "SIGTERM"}, "text": "One second later the process receives `SIGTERM`; the context is cancelled and the log prints `shutdown started`."},
    {"nodes": ["srv"], "edges": ["shutdown"], "token": {"edge": "shutdown", "label": "Shutdown"}, "text": "4. `app.ShutdownWithTimeout(10 * time.Second)` closes the listener and the idle connections; `Listen` returns right away."},
    {"nodes": ["client"], "edges": ["new"], "text": "A new request after `SIGTERM` is not served: curl waits until its timeout, with no response."},
    {"nodes": ["srv", "client"], "edges": ["srv>client"], "token": {"edge": "srv>client", "label": "200"}, "text": "`ShutdownWithTimeout` waits for running requests: `GET /slow` still finishes with status `200`, body `done`."},
    {"nodes": ["main"], "edges": ["srv>main"], "token": {"edge": "srv>main", "label": "done"}, "text": "After that request finishes, the log prints `hook: OnShutdown ran` and `server stopped`."}
  ]
}
```

Fiber's documentation says shutdown "does not close keep-alive connections". In this experiment idle connections were closed immediately. What can hold up shutdown is a connection that is in the middle of **reading** a request that never completes. Experiment: a client sends half the headers, then the process gets `SIGTERM` with `ShutdownWithTimeout(3 * time.Second)`.

| Event | Result |
| --- | --- |
| the process stops | after 3 seconds, not immediately |
| `ShutdownWithTimeout` | returns `context deadline exceeded` and cuts that connection |

So the time limit in `ShutdownWithTimeout` is a real safety net: without it (`app.Shutdown()`), a stuck client like that can hold up a deploy until `ReadTimeout` runs out, or forever if `ReadTimeout` is empty.

## Hooks

**What it is for:** running code at specific moments of the server lifecycle: opening a database connection before the server is ready, or closing it after the server has stopped.

The two most common hooks are already in the program above:

| Hook | When it runs | What it receives |
| --- | --- | --- |
| `OnListen` | after the listener is open, before requests are accepted | `fiber.ListenData` with `Host`, `Port`, `TLS` |
| `OnShutdown` | **after** `Shutdown` finishes (the last request is done) | nothing |

Because `OnShutdown` runs at the very end, it is the safe place to close resources that handlers still use (database, cache client). Other hooks: `OnRoute`, `OnName`, `OnGroup`, `OnMount`, and `OnFork` (for Prefork).

## Health and readiness

**What it is for:** Kubernetes, Docker, and load balancers need to ask the application "are you alive?" and "are you ready to take traffic?". These are two different questions, so there are usually two endpoints.

| Endpoint | Question | Contents | If it fails |
| --- | --- | --- | --- |
| `/healthz` (liveness) | is the process alive? | checks nothing, just answers `200` | the process is restarted |
| `/readyz` (readiness) | ready to serve traffic? | checks dependencies (database, cache), and whether shutdown has begun | traffic is redirected to other instances, the process is not restarted |

Do not put a database check in liveness. If the database goes down, every instance would be restarted over and over although a restart fixes nothing.

Fiber has a `healthcheck` middleware in `github.com/gofiber/fiber/v2/middleware/healthcheck`. It installs two `GET` endpoints driven by probe functions of type `func(*fiber.Ctx) bool`. The default paths are `/livez` and `/readyz`; this example renames `/livez` to `/healthz`.

An important trick for error-free deploys: on `SIGTERM`, first flip readiness to `503`, wait a moment so the load balancer stops sending traffic, **then** call `ShutdownWithTimeout`.

```go
package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/healthcheck"
)

type Pinger interface {
	PingContext(ctx context.Context) error
}

type fakeDB struct{}

func (fakeDB) PingContext(ctx context.Context) error {
	return nil
}

func newApp(db Pinger, ready *atomic.Bool) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
	})

	app.Use(healthcheck.New(healthcheck.Config{
		LivenessEndpoint:  "/healthz",
		ReadinessEndpoint: "/readyz",
		ReadinessProbe: func(c *fiber.Ctx) bool {
			if !ready.Load() {
				return false
			}
			ctx, cancel := context.WithTimeout(
				c.UserContext(), time.Second)
			defer cancel()
			return db.PingContext(ctx) == nil
		},
	}))

	return app
}

func main() {
	var ready atomic.Bool
	ready.Store(true)
	app := newApp(fakeDB{}, &ready)

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		if err := app.Listen(":18923"); err != nil {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	stop()
	ready.Store(false)
	log.Println("not ready, waiting for the load balancer")
	time.Sleep(2 * time.Second)

	err := app.ShutdownWithTimeout(10 * time.Second)
	if err != nil {
		log.Printf("forced shutdown: %v", err)
	}
	log.Println("stopped")
}
```

`Pinger` is a small interface, so `*sql.DB` or a Redis client can be used directly, and in tests it is simply replaced by a fake (see [the Testing chapter](#fiber--testing)). In this example `fakeDB` is always healthy. The `time.Sleep(2 * time.Second)` pause is just an example. In Kubernetes it is usually matched to the readiness probe's `periodSeconds`.

Experiment result:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `OK` |
| `GET /readyz` | 200 | `OK` |
| `GET /readyz` after `SIGTERM` | 503 | `Service Unavailable` |
| `GET /healthz` after `SIGTERM` | 200 | `OK` |

The body is only the standard status text, not JSON. That is enough for Kubernetes, which looks only at the status code. If you need a JSON body with dependency details, write your own handler with `app.Get("/readyz", ...)` as usual. Also note that liveness stays `200` during shutdown: the process is indeed still alive.

## Trusted proxies

**What it is for:** `c.IP()` is used for per-IP rate limits, audit logs, and IP blocking. If its value can be forged, all of those features can be bypassed.

Applications usually sit behind a proxy (Nginx, a load balancer, Cloudflare). The connection address the server sees is the proxy's address, while the real client IP is sent by the proxy in a header such as `X-Forwarded-For`. Four `fiber.Config` fields control this:

| Field | Purpose |
| --- | --- |
| `ProxyHeader` | the header name `c.IP()` reads, for example `fiber.HeaderXForwardedFor` |
| `EnableTrustedProxyCheck` | when `true`, the header is read only if the connection comes from a proxy listed in `TrustedProxies` |
| `TrustedProxies` | list of IPs or CIDRs of trusted proxies |
| `EnableIPValidation` | when `true`, the header value is checked as an IP, and only the first IP is used |

Experiment results with a real binary and curl from `localhost` (connection address `127.0.0.1`). Each row is one configuration. The result column is `c.IP()`.

| Configuration | No header | With `X-Forwarded-For: 9.9.9.9, 8.8.8.8` |
| --- | --- | --- |
| default (no `ProxyHeader`) | `127.0.0.1` | `127.0.0.1` |
| `ProxyHeader: X-Forwarded-For` | `""` (empty string) | `9.9.9.9, 8.8.8.8` (the whole header value) |
| plus `EnableTrustedProxyCheck` and `TrustedProxies: 10.0.0.1` | `127.0.0.1` | `127.0.0.1` |
| `EnableTrustedProxyCheck` and `TrustedProxies: 127.0.0.1` | `""` | `9.9.9.9, 8.8.8.8` |
| `EnableTrustedProxyCheck` without `TrustedProxies` | `127.0.0.1` | `127.0.0.1` |
| `ProxyHeader` and `EnableIPValidation: true` | `127.0.0.1` | `9.9.9.9` |

Lessons from the table:

- Fiber's default is safe for `c.IP()`: proxy headers are ignored. But as soon as `ProxyHeader` is set **without** `EnableTrustedProxyCheck`, any client can forge its IP just by sending the header.
- When `ProxyHeader` is set and the header is missing, `c.IP()` returns an empty string, not the connection address. A handler that uses the IP as a key must be ready for an empty value.
- Without `EnableIPValidation`, `c.IP()` returns the **whole header value**, including the list `9.9.9.9, 8.8.8.8`. Turn validation on so the result is one valid IP, falling back to the connection address when the header is not an IP.
- `EnableTrustedProxyCheck` with an empty `TrustedProxies` is the same as trusting nobody: the result is always the connection address.
- `c.IPs()` **always** reads `X-Forwarded-For`, whatever the config says. With the default configuration, `c.IPs()` returns `["9.9.9.9","8.8.8.8"]` for the forged header above. Do not use `c.IPs()` for security decisions.

The recommended configuration behind a proxy with a fixed address:

```go
app := fiber.New(fiber.Config{
	ProxyHeader:             fiber.HeaderXForwardedFor,
	EnableTrustedProxyCheck: true,
	TrustedProxies:          []string{"10.0.0.0/8", "127.0.0.1"},
	EnableIPValidation:      true,
})
```

Behind Cloudflare, set `ProxyHeader` to `CF-Connecting-IP`. Make sure the server can only be reached through that proxy. Reading about `c.IP()` is in [the Reading the Request chapter](#fiber--request), and its use for rate limiting is in [Rate Limit Middleware](#rate-limit--middleware).

## Prefork

**What it is for:** using every CPU core for a very busy server, by running several processes that share one port.

```go
app := fiber.New(fiber.Config{Prefork: true})
```

With `Prefork: true`, the main process creates many child processes (as many as `runtime.GOMAXPROCS`), and all of them listen on the same port through `SO_REUSEPORT`. The kernel spreads connections across those processes. On the test machine (12 cores) the banner showed `Processes ... 12` and 12 `Child PIDs`.

What people often forget: child processes are **separate processes with their own memory**. Experiment: a handler increments a global `counter` and returns the `pid` and its value. 12 requests in a row:

| What was observed | Result |
| --- | --- |
| 12 consecutive requests | served by 8 different PIDs, each PID has its own `counter`, and the highest value was only 2 |

Not a single PID had a `counter` above 2, although there were 12 requests. This means:

- In-memory state (a `map` cache, counters, in-memory sessions, in-memory rate limiters) is **not shared** between processes. Keep it in Redis or a database.
- Do not use Prefork in a container with a small CPU limit, or when Kubernetes already runs many replicas. Replicas already give the same parallelism, and Go already uses every core inside one process.
- Things that must run only once (cron, migrations) must be guarded with `fiber.IsChild()`: its value is `false` in the main process.
- Graceful shutdown and debugging get more complicated. Use Prefork only after a benchmark shows it helps.

The right default for almost every API: **no Prefork**.

## HTTPS

**What it is for:** serving HTTPS straight from the application, for example on a small server without Nginx or on an internal network. If a load balancer already handles TLS, skip this section.

```go
err := app.ListenTLS(":8443", "cert.pem", "key.pem")
```

For local experiments, a certificate can be made with `openssl`:

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem \
  -days 2 -subj /CN=localhost
```

Experiment result with a handler returning `c.Protocol()`, `c.Secure()`, and the request's HTTP version:

| Command | Result |
| --- | --- |
| `curl -k https://localhost:18926/` | `{"http_ver":"HTTP/1.1","proto":"https","secure":true}` |
| `curl -k --http2 https://localhost:18926/` | the same: curl reports version `1.1` |

Fiber (fasthttp) **does not serve HTTP/2**. Even when the client offers HTTP/2, the connection falls back to HTTP/1.1. If clients need HTTP/2, put Nginx or a load balancer in front, speaking HTTP/2 to clients and HTTP/1.1 to Fiber. A self-signed certificate needs `-k` in curl. In production use a certificate from a CA, such as Let's Encrypt. Other variants: `ListenTLSWithCertificate` (certificate from memory) and `ListenMutualTLS` (clients also present certificates).

## Configuration from the environment

**What it is for:** addresses and timeouts differ between local, staging, and production. Do not hard-code them.

One struct is enough, read once in `main`, then passed to whoever needs it:

```go
type Config struct {
	Addr            string
	ShutdownTimeout time.Duration
}

func Load() Config {
	return Config{
		Addr:            getenv("ADDR", ":8080"),
		ShutdownTimeout: 10 * time.Second,
	}
}

func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}
```

Fiber has no "debug/release mode" like some other frameworks, so there is no special environment variable to set. For logs, use the logger middleware (see [the Middleware chapter](#fiber--middleware)). How to place config in the project folders is in [the Project Structure chapter](#fiber--struktur-proyek).

## Summary

| Topic | Production choice |
| --- | --- |
| Timeouts | set `ReadTimeout` and `IdleTimeout` in `fiber.Config` (default: no limit) |
| Starting the server | `app.Listen` in a goroutine |
| Stopping the server | `signal.NotifyContext` + `app.ShutdownWithTimeout` |
| After shutdown | `Listen` returns `nil`, `OnShutdown` runs at the end |
| Health checks | `healthcheck` middleware: separate liveness and readiness |
| Error-free deploys | readiness to `503` first, wait, then shut down |
| Client IP | `ProxyHeader` + `EnableTrustedProxyCheck` + `TrustedProxies`, plus `EnableIPValidation` |
| Prefork | no, unless the benefit was measured and no state is shared in memory |
| HTTPS | `ListenTLS` (HTTP/1.1 only), or leave it to the load balancer |
| Per-IP rate limit | [Rate Limit Middleware](#rate-limit--middleware), once `c.IP()` is safe |

**In short:** set `ReadTimeout` and `IdleTimeout`, stop with `signal.NotifyContext` and `app.ShutdownWithTimeout`, provide `/healthz` and `/readyz`, and never set `ProxyHeader` without `EnableTrustedProxyCheck`.
