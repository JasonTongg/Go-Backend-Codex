package middleware

import (
	"log"
	"time"

	"github.com/gin-gonic/gin"
)

// Logger mencatat satu baris untuk setiap request: method, path, status, dan lamanya.
func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now() // 1. jalan SEBELUM handler

		c.Next() // 2. jalankan handler

		// 3. jalan SESUDAH handler: status dan lama proses sudah diketahui
		log.Printf("%s %s -> %d (%v)", c.Request.Method, c.Request.URL.Path, c.Writer.Status(), time.Since(start))
	}
}
