**What it is for:** one error type, `AppError`, that already knows its answer for the client: the HTTP status, a code, and a message. A handler or service creates it with `apperror.New(...)` and then just calls `c.Error(err)`. The `ErrorHandler` middleware writes the response from its fields.

| Field | Example | For whom |
|---|---|---|
| `Status` | `409` | the HTTP status |
| `Code` | `"email_taken"` | the client program |
| `Message` | `"email already registered"` | people |
| `Err` | the original error from the database | never sent to the client |

- `Error()` makes `*AppError` satisfy the `error` interface.
- `Unwrap()` lets `errors.Is` and `errors.As` see the original error.

Used in `handler/response.go` (400, 404, 405), `handler/upload.go` (413, 400), `service/auth.go` (401, 409), and `service/upload.go` (400, 413, 415).

**In the slides:** created in step 16 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package apperror

// AppError: an error that already knows its answer for the client.
// Made in a handler or service when a special status is needed, e.g. 400 or 409.
type AppError struct {
	Status  int    // HTTP status, e.g. 400
	Code    string // for client programs to read, e.g. "bad_request"
	Message string // for humans to read
	Err     error  // the original cause (may be nil), only for the log
}

// Error makes *AppError satisfy the error interface
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap lets errors.Is and errors.As see the original cause
func (e *AppError) Unwrap() error { return e.Err }

// New: a short way to make an AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```
