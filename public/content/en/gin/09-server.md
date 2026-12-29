Until now we have started the server with `r.Run(":8080")`. That is fine for learning. For production three things are missing: **timeouts** (so a slow client cannot hold a connection forever), **graceful shutdown** (so running requests are not cut off during a deploy), and **health checks** (so the load balancer knows when the server is ready).

Everything in this chapter was run with Gin v1.12.0 and Go 1.25 or newer.

## r.Run vs http.Server

**What it is for:** setting connection timeouts, shutting the server down cleanly, and handing an `*http.Server` to other libraries. None of that is possible through `r.Run`.

`r.Run(addr)` is only a shortcut. In the Gin v1.12.0 source, it does roughly this:

```go
server := &http.Server{
	Addr:    address,
	Handler: engine.Handler(),
}
err = server.ListenAndServe()
```

There are no timeouts at all, and we have no `server` variable to call `Shutdown` on. That is why production code builds its own `http.Server` and puts the Gin router in `Handler` (`*gin.Engine` implements `http.Handler`):

```go
srv := &http.Server{
	Addr:              ":8080",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
	ReadTimeout:       10 * time.Second,
	WriteTimeout:      15 * time.Second,
	IdleTimeout:       60 * time.Second,
}
```

| Field | Meaning |
| --- | --- |
| `ReadHeaderTimeout` | time limit for reading the request headers. The most important one: it defends against clients that send headers very slowly (Slowloris attack) |
| `ReadTimeout` | time limit for reading the **whole** request, body included |
| `WriteTimeout` | time limit from the end of reading the request to the end of writing the response |
| `IdleTimeout` | how long a keep-alive connection may sit idle waiting for the next request |

The numbers above are only examples. Adjust them to your API. Two notes:

- `WriteTimeout` cuts off responses that take longer than the limit. For big uploads, big downloads, or SSE streams (see the [Response chapter](#gin--response)), this limit must be looser, or those endpoints need their own server.
- Timeouts on `http.Server` control the **connection**. The time limit for **handler logic** (a slow database query, a call to another API) is controlled through context, see the [Context, Goroutines & Timeouts chapter](#gin--context).

## Graceful shutdown

**What it is for:** deploying a new version, restarting a container, or Kubernetes sending `SIGTERM`. Without graceful shutdown the process dies instantly and running requests (for example a payment that is half processed) are cut off.

The steps:

1. Create a context that is cancelled when the process receives `SIGINT` (Ctrl+C) or `SIGTERM`, with `signal.NotifyContext`.
2. Run `srv.ListenAndServe()` in a goroutine.
3. Wait until the context is cancelled (`<-ctx.Done()`).
4. Call `srv.Shutdown(ctx)` with a time limit. `Shutdown` closes the listener (no new connections), then waits for running requests to finish.

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
)

func main() {
	if os.Getenv("GIN_MODE") == "" {
		gin.SetMode(gin.ReleaseMode)
	}
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())
	if err := r.SetTrustedProxies(nil); err != nil {
		log.Fatal(err)
	}

	r.GET("/slow", func(c *gin.Context) {
		time.Sleep(3 * time.Second)
		c.String(http.StatusOK, "done")
	})

	srv := &http.Server{
		Addr:              ":18901",
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
		IdleTimeout:       60 * time.Second,
	}

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM,
	)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("server: %v", err)
		}
	}()
	log.Println("server running on :18901")

	<-ctx.Done()
	stop()
	log.Println("shutdown started")

	sctx, cancel := context.WithTimeout(
		context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(sctx); err != nil {
		log.Printf("forced shutdown: %v", err)
	}
	log.Println("server stopped")
}
```

Things to notice:

- `ListenAndServe` always returns `http.ErrServerClosed` after `Shutdown` is called. That is not an error, so filter it with `errors.Is`.
- `stop()` is called after the first signal. After that, a second Ctrl+C kills the process immediately (Go's default behaviour), which helps when shutdown hangs.
- The context for `Shutdown` is built from `context.Background()`, **not** from the already cancelled `ctx`. Otherwise `Shutdown` gives up immediately.
- If the time limit runs out, `Shutdown` returns a `context deadline exceeded` error and the requests still running are no longer waited for.

Test result: the program was started, `GET /slow` was sent (it takes 3 seconds), and one second later the process received `SIGTERM`.

| What happened | Result |
| --- | --- |
| `GET /slow` running when `SIGTERM` arrived | still finished: status `200`, body `done` |
| Log | `shutdown started`, then `server stopped` after that request finished |
| New requests after `SIGTERM` | no longer served |
| Process | exits by itself after the last request finishes |

```anim
{
  "title": "Graceful shutdown: SIGTERM arrives while GET /slow is still running",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "srv", "label": "server", "sub": "`srv`"},
    {"id": "main", "label": "main"},
    {"id": "os", "label": "OS"}
  ],
  "edges": [
    {"id": "notify", "from": "main", "to": "main", "label": "`signal.NotifyContext`"},
    {"from": "main", "to": "srv", "label": "`go srv.ListenAndServe()`"},
    {"from": "client", "to": "srv", "label": "GET /slow (3 s)"},
    {"id": "wait", "from": "main", "to": "main", "label": "`<-ctx.Done()`"},
    {"from": "os", "to": "main", "label": "`SIGTERM`"},
    {"id": "shutdown", "from": "main", "to": "srv", "label": "`srv.Shutdown(sctx)`"},
    {"id": "new", "from": "client", "to": "srv", "label": "new request", "dashed": true},
    {"from": "srv", "to": "client", "label": "200 done"},
    {"from": "srv", "to": "main", "label": "Shutdown returns", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["notify"], "text": "1. `main` creates a context that is cancelled when the process receives `SIGINT` or `SIGTERM`, with `signal.NotifyContext`."},
    {"nodes": ["srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "go"}, "text": "2. `srv.ListenAndServe()` runs in a goroutine."},
    {"nodes": ["client", "srv"], "edges": ["client>srv"], "token": {"edge": "client>srv", "label": "request"}, "text": "The client sends `GET /slow`, which takes 3 seconds."},
    {"nodes": ["main"], "edges": ["wait"], "text": "3. `main` waits until the context is cancelled (`<-ctx.Done()`)."},
    {"nodes": ["os", "main"], "edges": ["os>main"], "token": {"edge": "os>main", "label": "SIGTERM"}, "text": "One second later the process receives `SIGTERM`; the context is cancelled and the log prints `shutdown started`."},
    {"nodes": ["srv"], "edges": ["shutdown"], "token": {"edge": "shutdown", "label": "Shutdown"}, "text": "4. `srv.Shutdown(sctx)` is called with a time limit built from `context.Background()`; the listener is closed, so no new connections."},
    {"nodes": ["client"], "edges": ["new"], "text": "New requests after `SIGTERM` are no longer served."},
    {"nodes": ["srv", "client"], "edges": ["srv>client"], "token": {"edge": "srv>client", "label": "200"}, "text": "`Shutdown` waits for running requests: `GET /slow` still finishes with status `200`, body `done`."},
    {"nodes": ["main"], "edges": ["srv>main"], "token": {"edge": "srv>main", "label": "done"}, "text": "After the last request finishes, `Shutdown` returns, the log prints `server stopped`, and the process exits by itself."}
  ]
}
```

## Health and readiness

**What it is for:** Kubernetes, Docker, and load balancers need to ask the application "are you alive?" and "are you ready to receive traffic?". These are different questions, so there are usually two endpoints.

| Endpoint | Question | Content | If it fails |
| --- | --- | --- | --- |
| `/healthz` (liveness) | is the process alive? | checks nothing, just replies `200` | the process is restarted |
| `/readyz` (readiness) | ready to serve traffic? | checks dependencies (database, cache) and whether shutdown has begun | traffic goes to another instance, the process is not restarted |

Do not put a database check in liveness. If the database goes down, every instance would be restarted over and over, even though restarting fixes nothing.

An important trick for deploys without errors: when `SIGTERM` arrives, first switch readiness to `503`, wait a moment so the load balancer stops sending traffic, and **only then** call `Shutdown`.

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
)

type Pinger interface {
	PingContext(ctx context.Context) error
}

type fakeDB struct{}

func (fakeDB) PingContext(ctx context.Context) error {
	return nil
}

func registerHealth(r *gin.Engine, db Pinger, ready *atomic.Bool) {
	r.GET("/healthz", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"status": "ok"})
	})
	r.GET("/readyz", func(c *gin.Context) {
		if !ready.Load() {
			c.JSON(http.StatusServiceUnavailable,
				gin.H{"status": "shutting down"})
			return
		}
		ctx, cancel := context.WithTimeout(
			c.Request.Context(), time.Second)
		defer cancel()
		if err := db.PingContext(ctx); err != nil {
			c.JSON(http.StatusServiceUnavailable,
				gin.H{"status": "db down"})
			return
		}
		c.JSON(http.StatusOK, gin.H{"status": "ready"})
	})
}

func main() {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.Use(gin.Recovery())
	r.TrustedPlatform = gin.PlatformCloudflare
	if err := r.SetTrustedProxies(nil); err != nil {
		log.Fatal(err)
	}

	var ready atomic.Bool
	ready.Store(true)
	registerHealth(r, fakeDB{}, &ready)
	r.GET("/ip", func(c *gin.Context) {
		c.String(http.StatusOK, c.ClientIP())
	})
	r.GET("/slow", func(c *gin.Context) {
		time.Sleep(3 * time.Second)
		c.String(http.StatusOK, "done")
	})

	srv := &http.Server{
		Addr:              ":18902",
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,
	}
	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	stop()
	ready.Store(false)
	log.Println("not ready, wait for load balancer")
	time.Sleep(2 * time.Second)

	sctx, cancel := context.WithTimeout(
		context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(sctx); err != nil {
		log.Printf("forced shutdown: %v", err)
	}
	log.Println("stopped")
}
```

`Pinger` is a small interface, so `*sql.DB` or a Redis client can be used directly, and in tests it is simply replaced by a fake (see the [Testing chapter](#gin--testing)). Here `fakeDB` is always healthy. The `time.Sleep(2 * time.Second)` pause above is only an example. On Kubernetes it is usually matched to the readiness probe's `periodSeconds`.

Test result:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `GET /readyz` | 200 | `{"status":"ready"}` |
| `GET /readyz` after `SIGTERM` | 503 | `{"status":"shutting down"}` |

## Trusted proxies and TrustedPlatform

**What it is for:** `c.ClientIP()` is used for per-IP rate limits, audit logs, and IP blocking. If its value can be forged, all of those can be bypassed.

Applications usually sit behind a proxy (Nginx, a load balancer, Cloudflare). The connection address Go sees is the proxy's address, while the real client IP is sent by the proxy in headers such as `X-Forwarded-For`. Gin reads those headers only when the connection comes from a **trusted** proxy.

**Gin's default: all proxies are trusted.** As a result, any client can send `X-Forwarded-For: 9.9.9.9` and `c.ClientIP()` will return `9.9.9.9`. That is why `r.Run` prints the warning `You trusted all proxies, this is NOT safe` in debug mode. There are two ways to fix it.

**Way 1: list the trusted proxies.** Use this when your proxy has a fixed address.

```go
// no proxy: ignore all forwarded headers
r.SetTrustedProxies(nil)

// behind Nginx on the internal network
r.SetTrustedProxies([]string{"10.0.0.0/8", "127.0.0.1"})
```

`SetTrustedProxies` returns an `error` (for example a mistyped CIDR), so check the result. Call it before the server accepts requests.

**Way 2: `TrustedPlatform`.** Use this when you run on a platform that always sends its own IP header.

| Constant | Trusted header |
| --- | --- |
| `gin.PlatformCloudflare` | `CF-Connecting-IP` |
| `gin.PlatformGoogleAppEngine` | `X-Appengine-Remote-Addr` |
| `gin.PlatformFlyIO` | `Fly-Client-IP` |

Or set your own header name, for example `r.TrustedPlatform = "X-Client-IP"`. Keep in mind: that header is trusted **without checking** where the connection came from, so make sure the server can only be reached through that platform.

Test result with the program from the previous section (`SetTrustedProxies(nil)` and `TrustedPlatform = gin.PlatformCloudflare`), connecting from `localhost`:

| Request to `/ip` | Body |
| --- | --- |
| no header | `::1` |
| `CF-Connecting-IP: 1.2.3.4` | `1.2.3.4` |
| `X-Forwarded-For: 9.9.9.9` | `::1` |

The forged `X-Forwarded-For` is ignored, while the platform header is used. More about `ClientIP` is in the [Reading the Request chapter](#gin--request).

## Release mode in production

**What it is for:** removing debug logs (route list, warnings) that do not belong in production logs. Mode details are in the [Introduction chapter](#gin--pengantar).

There are two ways to choose the mode:

```bash
GIN_MODE=release ./api
```

```go
gin.SetMode(gin.ReleaseMode)
```

`SetMode` must be called **before** `gin.New()` or `gin.Default()`, because some logs are printed as soon as the router is created. A practical pattern: the code uses `release` by default, but `GIN_MODE=debug` on a local machine still wins. That is what the graceful shutdown program above does:

```go
if os.Getenv("GIN_MODE") == "" {
	gin.SetMode(gin.ReleaseMode)
}
```

## HTTPS

**What it is for:** serving HTTPS directly from the application, for example on a small server without Nginx or on an internal network. If a load balancer already handles TLS, skip this part.

```go
// Gin shortcut
err := r.RunTLS(":8443", "cert.pem", "key.pem")

// with your own http.Server (recommended, can use timeouts)
srv := &http.Server{
	Addr:              ":8443",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
}
err := srv.ListenAndServeTLS("cert.pem", "key.pem")
```

For local experiments, a certificate can be created with `openssl`:

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem \
  -days 2 -subj /CN=localhost
```

Test result with `r.RunTLS` and a handler that prints `c.Request.Proto`:

| Command | Body |
| --- | --- |
| `curl -k --http1.1 https://localhost:18903/` | `HTTP/1.1` |
| `curl -k https://localhost:18903/` | `HTTP/2.0` |

So over TLS, Go automatically serves HTTP/2 when the client supports it. A self-signed certificate needs `-k` in curl. In production use a certificate from a CA, for example Let's Encrypt.

## H2C (HTTP/2 without TLS)

**What it is for:** HTTP/2 without TLS is used behind a proxy that speaks HTTP/2 to the application, for example a gRPC gateway or a service mesh. Most APIs do not need it.

Gin has a `UseH2C` field, but it is **only read by `r.Handler()`**. If you put `r` directly in `Handler`, H2C is not enabled:

```go
r.UseH2C = true
srv := &http.Server{
	Addr:    ":8080",
	Handler: r.Handler(),
}
```

Test result with `curl --http2-prior-knowledge`:

| `Handler` in `http.Server` | Result |
| --- | --- |
| `r` | fails (curl exit 56) |
| `r.Handler()` (with `UseH2C = true`) | works, `c.Request.Proto` is `HTTP/2.0` |

## Configuration from the environment

**What it is for:** the address, mode, and timeouts differ between local, staging, and production. Do not hard-code them.

One struct, read once in `main`, then passed to whatever needs it:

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

How to arrange this in the project folders is in the [Project Structure chapter](#gin--struktur-proyek).

## Summary

| Topic | Production choice |
| --- | --- |
| Running the server | `http.Server{Handler: r}` with at least `ReadHeaderTimeout` |
| Stopping the server | `signal.NotifyContext` + `srv.Shutdown` with a time limit |
| Health checks | separate `/healthz` (liveness) and `/readyz` (readiness) |
| Deploy without errors | readiness to `503` first, wait, then `Shutdown` |
| Client IP | `SetTrustedProxies` or `TrustedPlatform`, never leave the default |
| Mode | `GIN_MODE=release` |
| HTTPS | `ListenAndServeTLS`, or leave it to the load balancer |
| Per-IP rate limit | [Rate Limit Middleware](#rate-limit--middleware), once `ClientIP` is safe |

**In short:** build your own `http.Server` with `ReadHeaderTimeout`, stop it with `signal.NotifyContext` and `srv.Shutdown`, provide `/healthz` and `/readyz`, and never let `ClientIP` trust every proxy.
