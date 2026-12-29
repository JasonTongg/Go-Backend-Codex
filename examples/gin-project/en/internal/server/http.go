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
