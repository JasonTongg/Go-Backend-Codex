**What it is for:** the one place that turns errors into a JSON response. A handler just calls `c.Error(err)` and `return`s. This middleware runs the handler first (`c.Next()`), then picks the answer from the last error:

```anim
{
  "title": "ErrorHandler: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`"},
    {"id": "app", "label": "an `AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status` and `Code`", "kind": "end"},
    {"id": "ve", "label": "a `binding` rule broken?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "another binding error?", "sub": "broken JSON, wrong type", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "the product is missing?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "to", "label": "out of time?", "sub": "`DeadlineExceeded`", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, details only in the log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "yes", "beside": true},
    {"from": "app", "to": "ve", "label": "no"},
    {"from": "ve", "to": "s400v", "label": "yes", "beside": true},
    {"from": "ve", "to": "bind", "label": "no"},
    {"from": "bind", "to": "s400b", "label": "yes", "beside": true},
    {"from": "bind", "to": "nf", "label": "no"},
    {"from": "nf", "to": "s404", "label": "yes", "beside": true},
    {"from": "nf", "to": "to", "label": "no"},
    {"from": "to", "to": "s504", "label": "yes", "beside": true},
    {"from": "to", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "The last error in `c.Errors` is used. The questions are read from the top, and the first match wins."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: if it is an `AppError`, the client gets that error's `Status`, `Code`, and `Message`."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "A `binding` rule is broken → 400 `validation_failed`, with one sentence per field in the language from `Accept-Language`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Another binding error (broken JSON, wrong type) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: the product is missing → 404 `not_found`."},
    {"nodes": ["to", "s504"], "edges": ["nf>to", "to>s504"], "token": {"edge": "nf>to", "label": "err"}, "text": "`errors.Is(last.Err, context.DeadlineExceeded)`: the `Timeout` limit ran out → 504 `timeout`."},
    {"nodes": ["s500"], "edges": ["to>s500"], "token": {"edge": "to>s500", "label": "500"}, "text": "None of the above: 500 `internal` with a general message. The error details only go to the log, with the `request_id`."}
  ]
}
```

- Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`. Validation errors add `fields`.
- The original text of an unknown error is never sent to the client.
- `c.Writer.Written()`: if the handler already wrote its own response, this middleware stays quiet.

Tests: `errors_test.go`. See [Error Handling](#gin--error-handling).

**In the slides:** created in step 15, `AppError` in step 16, the timeout (504) in step 21, then the validation sentences in steps 31 to 33 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(log *slog.Logger, uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // the client's language
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
			log.Error("request failed", "error", last.Err, "request_id", c.GetString("request_id"))
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: every error has the same shape {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		fields[fe.Field()] = fe.Translate(trans) // Field() is already the name from the json/form tag
	}
	return fields
}
```
