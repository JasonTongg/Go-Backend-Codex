package server

import "net/http"

// App: yang dibutuhkan main.go, dirakit oleh Wire
type App struct {
	HTTP   *http.Server
	Health *Health
}

func NewApp(srv *http.Server, health *Health) *App {
	return &App{HTTP: srv, Health: health}
}
