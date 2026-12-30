**What it is for:** one error type, `AppError`, for mistakes that are born on the HTTP side: a bad token, a missing `Idempotency-Key` header, an id that is not a number, a wrong webhook signature, or too many requests. The error already carries its answer for the client, so `ErrorHandler` only has to write it.

| Field | Example | For whom |
|---|---|---|
| `Status` | `401` | the HTTP status |
| `Code` | `"unauthorized"` | the client program, never changes |
| `Message` | `"login required: send a valid Bearer token"` | the person reading the response |
| `Err` | the error from `ParseToken` or `payment.Verify` | the log only, never sent to the client |

- `Error()` makes `*AppError` satisfy the `error` interface, so it can be passed to `c.Error(err)` like any other error. When `Err` is set, the text uses the real cause, so the log shows the actual reason.
- `Unwrap()` lets `errors.Is` and `errors.As` see the real cause. [middleware/errors.go](#booking-project--internal-middleware-errors-go) uses `errors.As` to recognise an `AppError`.
- Business rule errors (`ErrSoldOut`, `ErrSeatTaken`, ...) do **not** use `AppError`. Services keep returning plain errors from `model`, and the `known` table in `middleware/errors.go` gives them a status. So services know nothing about HTTP.

| Used in | Status and `code` |
|---|---|
| `handler/response.go` (`parseID`) | 400 `bad_request` |
| `handler/payment.go` | 400 `idempotency_key_required`, 400 `bad_request`, 401 `bad_signature` |
| `middleware/auth.go` | 401 `unauthorized`, 403 `forbidden` |
| `middleware/ratelimit.go` | 429 `rate_limited` |

Real result in step 32: `GET /events/abc` is answered `400` with `{"error":{"code":"bad_request","message":"id must be a positive number"}}`.

**In the slides:** created in step 32, when every error started being answered in one middleware ([Ticket Booking API: From Zero](#booking--slides)).

```go
package apperror

// AppError: an error that already knows its response for the client, e.g. 400 or 401.
// Used by handlers and middleware for HTTP-side mistakes (header, id, signature).
type AppError struct {
	Status  int    // HTTP status, e.g. 400
	Code    string // for client programs to read, e.g. "bad_request"
	Message string // for humans to read
	Err     error  // the original cause (may be nil), only for the log
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap lets errors.Is and errors.As see the original cause
func (e *AppError) Unwrap() error { return e.Err }

func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```
