package middleware

import (
	"crypto/rand"
	"encoding/hex"

	"github.com/gin-gonic/gin"
)

// RequestID memberi setiap request sebuah ID. Kalau client sudah mengirim
// header X-Request-ID, ID itu yang dipakai; kalau tidak, dibuat ID acak.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // ID dari client tidak dipercaya: batasi panjangnya
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 karakter hex
		}
		c.Set("request_id", id)      // untuk logger dan handler
		c.Header("X-Request-ID", id) // untuk client, dipasang SEBELUM c.Next()
		c.Next()
	}
}
