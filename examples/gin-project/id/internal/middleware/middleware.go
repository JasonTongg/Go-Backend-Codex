package middleware

import (
	"encoding/json"
	"errors"
	"io"
	"log/slog"
	"math"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"example.com/shop/internal/model"
	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
	"github.com/go-redis/redis_rate/v10"
)

// ---- error handler ----

// UseJSONFieldNames membuat pesan validasi memakai nama yang dikenal client
// ("price" dari tag json, "page" dari tag form), bukan nama field Go.
func UseJSONFieldNames() {
	v := binding.Validator.Engine().(*validator.Validate)
	v.RegisterTagNameFunc(func(f reflect.StructField) string {
		for _, tag := range []string{"json", "form", "uri"} {
			if name, _, _ := strings.Cut(f.Tag.Get(tag), ","); name != "" {
				return name
			}
		}
		return f.Name
	})
}

// ErrorHandler: handler cukup memanggil c.Error(err). Di sini semua error
// diubah menjadi status code dan JSON yang seragam.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 {
			return
		}
		err := c.Errors.Last().Err
		status, code, msg := http.StatusInternalServerError, "internal_error", "terjadi kesalahan di server"
		body := gin.H{}

		var (
			verrs  validator.ValidationErrors
			synErr *json.SyntaxError
			numErr *strconv.NumError
		)
		switch {
		case errors.As(err, &verrs):
			fields := map[string]string{}
			for _, fe := range verrs {
				fields[fe.Field()] = strings.TrimSpace(fe.Tag() + " " + fe.Param())
			}
			status, code, msg = http.StatusUnprocessableEntity, "validation_failed", "data tidak valid"
			body["fields"] = fields
		case errors.As(err, &synErr), errors.Is(err, io.EOF), errors.As(err, &numErr):
			status, code, msg = http.StatusBadRequest, "bad_request", "request tidak bisa dibaca"
		case errors.Is(err, model.ErrNotFound):
			status, code, msg = http.StatusNotFound, "not_found", "data tidak ditemukan"
		case errors.Is(err, model.ErrEmailTaken):
			status, code, msg = http.StatusConflict, "email_taken", "email sudah terdaftar"
		case errors.Is(err, model.ErrInvalidCredentials):
			status, code, msg = http.StatusUnauthorized, "invalid_credentials", "email atau password salah"
		case errors.Is(err, model.ErrUnauthorized):
			status, code, msg = http.StatusUnauthorized, "unauthorized", "token tidak ada atau tidak valid"
		case errors.Is(err, model.ErrTooManyRequests):
			status, code, msg = http.StatusTooManyRequests, "rate_limited", "terlalu banyak request"
		default:
			// Detail error hanya masuk log, tidak pernah dikirim ke client.
			slog.Error("unhandled error", "err", err)
		}
		body["code"], body["message"] = code, msg
		c.AbortWithStatusJSON(status, gin.H{"error": body})
	}
}

// ---- auth ----

type TokenVerifier interface {
	Verify(token string) error
}

func Auth(v TokenVerifier) gin.HandlerFunc {
	return func(c *gin.Context) {
		scheme, token, _ := strings.Cut(c.GetHeader("Authorization"), " ")
		if !strings.EqualFold(scheme, "Bearer") {
			_ = c.Error(model.ErrUnauthorized)
			c.Abort()
			return
		}
		if err := v.Verify(token); err != nil {
			_ = c.Error(err)
			c.Abort()
			return
		}
		c.Next()
	}
}

// ---- rate limit ----

// RateLimit membatasi request per IP. Nama yang berbeda berarti hitungan
// yang berbeda, jadi login punya jatah sendiri.
func RateLimit(l *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := l.Allow(c.Request.Context(), "shop:rl:"+name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis bermasalah: biarkan request lewat (fail open).
			slog.Warn("rate limit", "err", err)
			c.Next()
			return
		}
		h := c.Writer.Header()
		h.Set("X-RateLimit-Limit", strconv.Itoa(limit.Rate))
		h.Set("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			h.Set("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			_ = c.Error(model.ErrTooManyRequests)
			c.Abort()
			return
		}
		c.Next()
	}
}
