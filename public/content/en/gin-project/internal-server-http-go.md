**What it is for:** builds an `http.Server` with time limits, so a slow or misbehaving client can't hold a connection forever.

| Field | Value | Limit for |
|---|---|---|
| `ReadHeaderTimeout` | 5 seconds | reading the request headers |
| `ReadTimeout` | 10 seconds | reading the whole request |
| `WriteTimeout` | 15 seconds | writing the response |
| `IdleTimeout` | 60 seconds | an idle keep-alive connection |

- Gin's `r.Run()` uses a server without these limits. That's why the server is built by hand.
- Real result: a client that sent its headers very slowly was cut off by the server after `ReadHeaderTimeout`.
- This server is wrapped in `App` (`server/app.go`), then Wire returns it to `main.go`, which runs `ListenAndServe` and `Shutdown`.

See [Server, Graceful Shutdown & Configuration](#gin--server).

**In the slides:** created in step 45 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package server

import (
	"net/http"
	"time"

	"github.com/gin-gonic/gin"

	"toko/internal/config"
)

// NewHTTPServer: an http.Server with time limits, so a slow
// or malicious client can't hold a connection forever.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}
```
