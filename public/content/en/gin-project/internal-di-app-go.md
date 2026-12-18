**What it is for:** `App` is the final result that Wire assembles. This project needs just one thing from it: the HTTP server.

```go
package di

import "net/http"

// App is the final result Wire assembles: just the HTTP server.
type App struct {
	Server *http.Server
}
```
