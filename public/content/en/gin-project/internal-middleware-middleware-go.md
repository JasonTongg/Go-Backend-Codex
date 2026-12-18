**What it is for:** the things that apply to many routes at once.

- **`ErrorHandler`**: a handler only calls `c.Error(err)`. Here `errors.Is` / `errors.As` map errors to status codes. Validation errors become **422 with a list per field**, broken JSON becomes 400, and an unknown error becomes **500 with no detail** (the detail only goes to the log). See [Validation Error Handling](#gin-validation--error-handling).
- **`UseJSONFieldNames`**: makes field names in validation messages match what the client sends (`price`, not `Price`).
- **`Auth`**: reads `Authorization: Bearer <token>`, calls `Verify`, and stops the request with 401 if it fails. It only depends on the one-method `TokenVerifier` interface, so it knows nothing about JWT. See [JWT Middleware](#jwt--middleware).
- **`RateLimit`**: one middleware, used twice with different names (`api` and `login`), so the counters are separate. The key is per IP. If Redis has a problem, the request is let through (*fail open*). The `X-RateLimit-*` and `Retry-After` headers are written from the result of `Allow`. See [Rate Limit Middleware](#rate-limit--middleware) and [Library](#rate-limit--library).

```go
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

// UseJSONFieldNames makes validation messages use the names the client knows
// ("price" from the json tag, "page" from the form tag), not the Go field name.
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

// ErrorHandler: handlers only call c.Error(err). Here every error
// becomes a status code and one uniform JSON shape.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 {
			return
		}
		err := c.Errors.Last().Err
		status, code, msg := http.StatusInternalServerError, "internal_error", "something went wrong on the server"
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
			status, code, msg = http.StatusUnprocessableEntity, "validation_failed", "invalid data"
			body["fields"] = fields
		case errors.As(err, &synErr), errors.Is(err, io.EOF), errors.As(err, &numErr):
			status, code, msg = http.StatusBadRequest, "bad_request", "request could not be read"
		case errors.Is(err, model.ErrNotFound):
			status, code, msg = http.StatusNotFound, "not_found", "data not found"
		case errors.Is(err, model.ErrEmailTaken):
			status, code, msg = http.StatusConflict, "email_taken", "email is already registered"
		case errors.Is(err, model.ErrInvalidCredentials):
			status, code, msg = http.StatusUnauthorized, "invalid_credentials", "wrong email or password"
		case errors.Is(err, model.ErrUnauthorized):
			status, code, msg = http.StatusUnauthorized, "unauthorized", "token is missing or invalid"
		case errors.Is(err, model.ErrTooManyRequests):
			status, code, msg = http.StatusTooManyRequests, "rate_limited", "too many requests"
		default:
			// The error detail only goes to the log, never to the client.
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

// RateLimit limits requests per IP. A different name means a different
// counter, so login gets its own allowance.
func RateLimit(l *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := l.Allow(c.Request.Context(), "shop:rl:"+name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: let the request through (fail open).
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
```
