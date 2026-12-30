**What it is for:** one place that turns errors into a JSON response, in the client's language. A handler just calls `c.Error(err)` and `return`s. This middleware runs the handler first (`c.Next()`), picks the language from the `Accept-Language` header, then picks the answer from the last error:

```anim
{
  "title": "ErrorHandler: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`", "sub": "language from `Accept-Language`"},
    {"id": "app", "label": "an `AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status` and `Code`", "kind": "end"},
    {"id": "ve", "label": "a `binding` rule broken?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "another binding error?", "sub": "broken JSON, wrong type", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "product doesn't exist?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "to", "label": "time ran out?", "sub": "`DeadlineExceeded`", "kind": "decision"},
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
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "The language is picked once from `Accept-Language` and written in the `Content-Language` header. Then the last error in `c.Errors` is checked from the top; the first match wins."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: if it's an `AppError`, the client gets that error's `Status` and `Code`, with its `Message` (and `Params` values) translated."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "A `binding` rule broken → 400 `validation_failed`, with one object per field in `fields`: `field`, `rule`, `param`, and `message`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Another binding error (broken JSON, wrong type) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: the product doesn't exist → 404 `not_found`."},
    {"nodes": ["to", "s504"], "edges": ["nf>to", "to>s504"], "token": {"edge": "nf>to", "label": "err"}, "text": "`errors.Is(last.Err, context.DeadlineExceeded)`: the time limit from `Timeout` ran out → 504 `timeout`."},
    {"nodes": ["s500"], "edges": ["to>s500"], "token": {"edge": "to>s500", "label": "500"}, "text": "None of the above: 500 `internal` with a general message. The error details go only to the log, with the `request_id`."}
  ]
}
```

- Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`. Validation errors add `fields`.
- `code` is always English and never changes, so client programs read `code`. `message` is for humans, and its language follows the client.
- The `fields` for the body `{"email":"budi","password":"123"}` contain `{"field":"password","rule":"min","param":"8","message":"..."}`. `field` is the full path from the `json` tags (`fieldPath`), so nested input becomes, for example, `items[2].qty`.
- `writeError` uses `validation.Message`: the English sentence in the code is looked up in `validation/messages.go`. If there is no translation, the English sentence is used.
- `Vary: Accept-Language` tells caches along the way that the response body differs per language.
- The original text of an unknown error is never sent to the client. `c.Writer.Written()`: if the handler already wrote a response itself, this middleware stays quiet.

Test: `errors_test.go`. See [Error Handling](#gin--error-handling) and [Error Messages & Translation](#gin-validation--terjemahan).

**In the slides:** created in step 25, `AppError` in step 26, the timeout (504) in step 36, then the validation sentences in steps 49 to 51, `fields` as objects in step 52, and every message in the client's language in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package middleware

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. the client's language from Accept-Language, used for ALL messages
		trans := validation.Translator(uni, c.GetHeader("Accept-Language"))
		c.Header("Content-Language", trans.Locale())     // "en" or "id"
		c.Writer.Header().Add("Vary", "Accept-Language") // the response body differs per language

		// 4. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, trans, appErr.Status, appErr.Code, appErr.Message, appErr.Params...)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code":    "validation_failed",
				"message": validation.Message(trans, "input is not valid"),
				"fields":  fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, trans, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, trans, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, trans, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 5. any other error: details go only to the log, the client gets a general message
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id is included automatically
			writeError(c, trans, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: every error has the same shape {"error": {"code", "message"}}.
// message is written in English, then translated into the client's language.
func writeError(c *gin.Context, trans ut.Translator, status int, code, message string, params ...string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": validation.Message(trans, message, params...)}})
}

// fieldError: one mistake for one field.
type fieldError struct {
	Field   string `json:"field"`           // full path, e.g. "items[1].qty"
	Rule    string `json:"rule"`            // the rule that failed, e.g. "min" (the same in every language)
	Param   string `json:"param,omitempty"` // the rule's value, e.g. "8"
	Message string `json:"message"`         // a sentence for humans, in the client's language
}

// fieldErrors: [{"field":"password","rule":"min","param":"8","message":"..."}, ...]
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) []fieldError {
	fields := make([]fieldError, 0, len(ve))
	for _, fe := range ve {
		fields = append(fields, fieldError{
			Field:   fieldPath(fe),
			Rule:    fe.Tag(),
			Param:   fe.Param(),
			Message: fe.Translate(trans),
		})
	}
	return fields
}

// fieldPath: "orderInput.items[1].qty" -> "items[1].qty" (drop the struct name in front).
func fieldPath(fe validator.FieldError) string {
	_, path, ok := strings.Cut(fe.Namespace(), ".")
	if !ok {
		return fe.Field()
	}
	return path
}
```
