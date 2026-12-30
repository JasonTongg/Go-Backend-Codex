**What it is for:** one struct with everything `main.go` needs from Wire: the `http.Server` (for `ListenAndServe` and `Shutdown`) and `Health` (for `Drain` when the server starts stopping).

- A Wire injector returns only one value (plus the cleanup function and an error). Since `main.go` needs two things, both are wrapped in `App`.
- `NewApp` is a normal provider, listed in `wire.Build` in `di/wire.go`.

**In the slides:** created in step 46. Before that, in step 45, the injector returned only an `*http.Server` ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package server

import "net/http"

// App: what main.go needs, assembled by Wire
type App struct {
	HTTP   *http.Server
	Health *Health
}

func NewApp(srv *http.Server, health *Health) *App {
	return &App{HTTP: srv, Health: health}
}
```
