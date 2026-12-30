**What it is for:** one place that turns errors into a JSON response. Handlers and other middleware just call `c.Error(err)` then `return` (or `c.Abort()`); this middleware picks the status, the `code`, and the message. Before, every handler called `fail(...)` itself, and one handler that forgot lost its error.

`ErrorHandler` runs the handler first (`c.Next()`), then checks the last error in `c.Errors` from top to bottom. The first match wins:

```anim
{
  "title": "ErrorHandler: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`", "sub": "after `c.Next()`"},
    {"id": "app", "label": "`AppError`?", "kind": "decision"},
    {"id": "appS", "label": "status and code", "sub": "of that error", "kind": "end"},
    {"id": "ve", "label": "`binding` rule broken?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "broken JSON?", "sub": "`ErrorTypeBind`", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "known", "label": "in the `known` table?", "kind": "decision"},
    {"id": "sk", "label": "404, 409, 401, ...", "sub": "from the table", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, details to log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "yes", "beside": true},
    {"from": "app", "to": "ve", "label": "no"},
    {"from": "ve", "to": "s400v", "label": "yes", "beside": true},
    {"from": "ve", "to": "bind", "label": "no"},
    {"from": "bind", "to": "s400b", "label": "yes", "beside": true},
    {"from": "bind", "to": "known", "label": "no"},
    {"from": "known", "to": "sk", "label": "yes", "beside": true},
    {"from": "known", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "With no error, or with a response already written, this middleware stays quiet. Otherwise the last error in `c.Errors` is checked from the top."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: an error from the HTTP side (token, header, id, signature, rate limit) carries its own `Status`, `Code`, and `Message`."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "A `binding` rule was broken: 400 `validation_failed`, with `fields` holding each field name and its rule, for example `{\"seats\":\"min=1\"}`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "Any other error marked by `badInput` (broken JSON, wrong type, empty body): 400 `bad_request`."},
    {"nodes": ["known", "sk"], "edges": ["bind>known", "known>sk"], "token": {"edge": "bind>known", "label": "err"}, "text": "Errors from `model` are looked up in the `known` table with `errors.Is`, for example `ErrSeatTaken` becomes 409 `seat_taken`."},
    {"nodes": ["s500"], "edges": ["known>s500"], "token": {"edge": "known>s500", "label": "500"}, "text": "Nothing matched: the client only gets 500 `internal` with a general message. The error details go to the log together with the `request_id`."}
  ]
}
```

| Error from `model` | Status | `code` |
|---|---|---|
| `ErrNotFound` | 404 | `not_found` |
| `ErrEmailTaken` | 409 | `email_taken` |
| `ErrBadLogin` | 401 | `bad_login` |
| `ErrConflict` | 409 | `version_conflict` |
| `ErrQuotaBelowSold` | 409 | `quota_below_sold` |
| `ErrSoldOut` | 409 | `sold_out` |
| `ErrSeatTaken` | 409 | `seat_taken` |
| `ErrNotPayable` | 409 | `not_payable` |
| `ErrPaymentExists` | 409 | `payment_exists` |
| `ErrKeyReused` | 422 | `idempotency_key_reused` |
| `ErrInvalidTransition` | 409 | `invalid_transition` |
| `ErrInvalidSeat` | 400 | `invalid_seat` |

- `known` is a table, not a long `switch`: adding a new error = adding one row. `errors.Is` also matches errors wrapped with `%w`.
- Why so many 409 Conflicts: the request is valid, but it collides with the current state of the data (the seat is already taken, the version has changed). `ErrKeyReused` gets 422 because the request itself makes no sense: that key belongs to another booking.
- Unknown errors (database down, a bug) get a general message. The original error text can contain the database address or the query, so it is only written to the log through `logging.From`, together with the `request_id`.
- `c.Writer.Written()`: if the response has already been written (for example by `Recovery`), this middleware stays quiet, so one response never holds two JSON bodies.
- `fieldErrors` uses the JSON field names (`starts_at`, not `StartsAt`) thanks to `JSONFieldNames` in [handler/response.go](#booking-project--internal-handler-response-go).
- `Recovery`: a panic in a handler is still answered with a JSON 500, not a dropped connection, and the panic is logged with the `request_id`. In the router it is installed after `ErrorHandler`, so it runs inside it.
- `NotFound` is installed with `r.NoRoute`: an address that doesn't exist is answered in the same JSON shape too.

Real result in step 32:

| Request | Status | Response |
|---|---|---|
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},"message":"input is not valid"}}` |
| `GET /events` with PostgreSQL down | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

The cause of that 500 is only in the server log: `level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"`. See [Golang Gin: Error Handling](#gin--error-handling).

**In the slides:** created in step 32, from `fail` and `failBind`, which had lived in `handler/response.go` since step 2; each `case` of `fail` is now one row of `known` ([Ticket Booking API: From Zero](#booking--slides)).

```go
package middleware

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"booking/internal/apperror"
	"booking/internal/logging"
	"booking/internal/model"
)

// known: model errors and their responses for the client. The first match is used.
var known = []struct {
	err     error
	status  int
	code    string
	message string
}{
	{model.ErrNotFound, http.StatusNotFound, "not_found", "not found"},
	{model.ErrEmailTaken, http.StatusConflict, "email_taken", "email is already registered"},
	{model.ErrBadLogin, http.StatusUnauthorized, "bad_login", "wrong email or password"},
	{model.ErrConflict, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry"},
	{model.ErrQuotaBelowSold, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold"},
	{model.ErrSoldOut, http.StatusConflict, "sold_out", "not enough tickets left"},
	{model.ErrSeatTaken, http.StatusConflict, "seat_taken", "seat is already taken"},
	{model.ErrNotPayable, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired"},
	{model.ErrPaymentExists, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid"},
	{model.ErrKeyReused, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking"},
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
}

// ErrorHandler: the one place that turns errors into responses.
// Other handlers and middleware just call c.Error(err) and then return (or c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the response is already written
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the response from the last error
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
			return
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
			return
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, empty body
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. other errors: details go only to the log (request_id is added automatically), the client gets a generic message
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: every error uses the same shape {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"seats": "min=1", "quota": "gt=0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // example: "required", or "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	return fields
}

// Recovery: if there is a panic, the client still gets a JSON 500 (not a dropped connection)
func Recovery() gin.HandlerFunc {
	return gin.CustomRecovery(func(c *gin.Context, err any) {
		logging.From(c.Request.Context()).Error("panic", "error", err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		c.Abort()
	})
}

// NotFound: unknown routes are answered with JSON too
func NotFound(c *gin.Context) {
	writeError(c, http.StatusNotFound, "not_found", "route not found")
}
```
