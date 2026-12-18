package di

import "net/http"

// App adalah hasil akhir yang dirakit Wire: cukup server HTTP-nya.
type App struct {
	Server *http.Server
}
