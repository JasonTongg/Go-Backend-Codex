package di

import "net/http"

// App is the final result Wire assembles: just the HTTP server.
type App struct {
	Server *http.Server
}
