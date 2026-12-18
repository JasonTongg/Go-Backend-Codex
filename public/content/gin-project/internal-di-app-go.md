**Kegunaan:** `App` adalah hasil akhir yang dirakit Wire. Project ini hanya butuh satu hal darinya: server HTTP.

```go
package di

import "net/http"

// App adalah hasil akhir yang dirakit Wire: cukup server HTTP-nya.
type App struct {
	Server *http.Server
}
```
