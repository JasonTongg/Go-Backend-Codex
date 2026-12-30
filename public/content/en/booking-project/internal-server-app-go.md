```go
package server

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"sync"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/config"
	"booking/internal/worker"
)

// NewHTTPServer: an http.Server with timeouts, so slow
// or malicious clients cannot hold a connection forever.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}

// App: everything that keeps running while the app is alive: the HTTP server and the worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}

// Run runs the server and worker until ctx is canceled (Ctrl+C / SIGTERM), then shuts down cleanly:
// stop accepting new requests, wait for running requests, wait for the worker to finish.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // so the worker can also be stopped when the server fails to run
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // the worker stops by itself when ctx is canceled

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // example: the port is already in use
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // stop signal
	case err = <-errc: // server failed to start
	}
	slog.Info("shutting down")
	stop() // the worker stops too, whatever the reason
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // wait for the worker
	return err
}
```

**What it is for:** starts, and cleanly stops, everything that keeps running while the app is alive: the HTTP server and the `Expirer` worker that releases unpaid seats. `main.go` only has to call `app.Run(ctx)`.

`NewHTTPServer` builds an `http.Server` with time limits. Without them, a slow or misbehaving client (for example one that sends its headers very slowly) can hold a connection forever, until the server runs out of connections:

| Limit | Value | For |
|---|---|---|
| `ReadHeaderTimeout` | 5 seconds | reading the request headers |
| `ReadTimeout` | 10 seconds | reading the whole request |
| `WriteTimeout` | 15 seconds | writing the response |
| `IdleTimeout` | 60 seconds | an idle keep-alive connection |

`App` only holds `HTTP` and `Expirer`. A Wire injector returns one value, so both are wrapped in one struct. The flow of `Run`:

1. `context.WithCancel` makes a child `ctx` of the one from `main.go`, with a `stop` function to cancel it ourselves; the worker runs in a goroutine through `wg.Go` with that `ctx`;
2. `ListenAndServe` runs in another goroutine. `http.ErrServerClosed` is not an error (it means `Shutdown` was called); any other error, for example the port already being in use, is sent to `errc`;
3. `select` waits for whichever comes first: `ctx` cancelled (Ctrl+C or SIGTERM), or the server failing to run;
4. `stop()` cancels `ctx`, whatever the reason for stopping. This matters when the server fails to run: without `stop()`, `ctx` is never cancelled, the worker never stops, and `wg.Wait()` waits forever;
5. `Shutdown` stops accepting new connections and waits for the requests still running, at most 10 seconds;
6. `wg.Wait()` waits for the worker to exit. The worker stops by itself when `ctx` is cancelled (see `Run` in [worker/expirer.go](#booking-project--internal-worker-expirer-go)), and `App.Run` only returns once the worker has really exited.

- `Shutdown` uses a new context from `context.Background()`, not `ctx`. `ctx` is already cancelled, so with it `Shutdown` would give up at once without waiting for unfinished requests.
- `errc` has a buffer of 1, so the server goroutine doesn't get stuck sending its error even when nobody is waiting.
- `Run` returns the server error (or `nil` when it stopped because of a signal), and `main.go` exits with exit code 1 when there is an error.

```anim
{
  "title": "App.Run: running, then stopping cleanly",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "main.go"},
    {"id": "app", "label": "App"},
    {"id": "http", "label": "server"},
    {"id": "worker", "label": "worker"}
  ],
  "edges": [
    {"from": "main", "to": "app", "id": "run", "label": "`app.Run(ctx)`"},
    {"from": "app", "to": "worker", "id": "go", "label": "`wg.Go`"},
    {"from": "app", "to": "http", "id": "listen", "label": "`ListenAndServe`"},
    {"from": "main", "to": "app", "id": "sig", "label": "Ctrl+C: ctx done"},
    {"from": "app", "to": "http", "id": "shut", "label": "`Shutdown`, 10 s"},
    {"from": "http", "to": "app", "id": "done", "label": "requests done", "dashed": true},
    {"from": "worker", "to": "app", "id": "exit", "label": "exits", "dashed": true},
    {"from": "app", "to": "main", "id": "ret", "label": "`return nil`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main", "app"], "edges": ["run"], "token": {"edge": "run", "label": "ctx"}, "text": "`main.go` creates a `ctx` that is cancelled on Ctrl+C or SIGTERM, then calls `app.Run(ctx)`."},
    {"nodes": ["app", "worker"], "edges": ["go"], "token": {"edge": "go", "label": "ctx"}, "text": "The `Expirer` worker runs in a goroutine with the same `ctx`, and is recorded in the `WaitGroup`."},
    {"nodes": ["app", "http"], "edges": ["listen"], "token": {"edge": "listen", "label": ":8080"}, "text": "The HTTP server starts serving requests in another goroutine, while `Run` waits in `select`."},
    {"nodes": ["main", "app"], "edges": ["sig"], "token": {"edge": "sig", "label": "SIGINT"}, "text": "Ctrl+C cancels `ctx`. `select` stops waiting, and the log says `shutting down`."},
    {"nodes": ["app", "http"], "edges": ["shut"], "token": {"edge": "shut", "label": "stop"}, "text": "`Shutdown` closes the door to new connections, but running requests may finish, for at most 10 seconds."},
    {"nodes": ["http", "app"], "edges": ["done"], "token": {"edge": "done", "label": "ok"}, "text": "Once the last request has been answered, `Shutdown` returns."},
    {"nodes": ["worker", "app"], "edges": ["exit"], "token": {"edge": "exit", "label": "ok"}, "text": "The worker sees `ctx` cancelled, logs `expirer stopped`, and exits. `wg.Wait()` returns."},
    {"nodes": ["app", "main"], "edges": ["ret"], "token": {"edge": "ret", "label": "nil"}, "text": "`Run` returns without an error, `main.go` logs `stopped`, then `cleanup` closes Redis and the database."}
  ]
}
```

Real result in the slides (step 34): the server serves one request, then is stopped with Ctrl+C. The order matches the diagram: it stops accepting requests, the worker stops, and only then does the program end:

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
time=2026-12-29T15:53:14.157+07:00 level=INFO msg=request request_id=OIOTYTS3AJLEZRTDAMZBKOVSHG method=GET path=/events/1 status=200 latency=2.458289ms
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="expirer stopped"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg=stopped
```

See [Server, Graceful Shutdown & Configuration](#gin--server).

Real result when port `:18080` is already used by another program: `level=INFO msg="shutting down"`, `level=INFO msg="expirer stopped"`, then `level=ERROR msg=server error="listen tcp :18080: bind: address already in use"` and the program exits with `exit=1`.

**In the slides:** created in step 33: the graceful shutdown of the server and the worker, which had lived in `main.go` since step 14, moved into `App.Run`, and `http.Server` got time limits ([Ticket Booking API: From Zero](#booking--slides)).
