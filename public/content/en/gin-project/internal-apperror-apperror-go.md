**What it is for:** a single error type, `AppError`, that already knows its answer for the client: the HTTP status, a code, and a message. A handler, middleware, or service makes one with `apperror.New(...)`, then just calls `c.Error(err)` or returns it. The `ErrorHandler` middleware writes the response from its contents, in the client's language.

| Field | Example | For whom |
|---|---|---|
| `Status` | `409` | the HTTP status |
| `Code` | `"email_taken"` | the client program, the same in every language |
| `Message` | `"email already registered"` | humans. Written in English, then translated by `ErrorHandler` through `validation/messages.go` |
| `Params` | `[]string{"virus.png"}` | the values for `{0}`, `{1}` in `Message`, for example `"{0}: only PNG and JPEG images are allowed"` |
| `Err` | the original error from the database | only for the log, never sent to the client |

- `Error()` makes `*AppError` satisfy the `error` interface.
- `Unwrap()` lets `errors.Is` and `errors.As` see the original error.
- `New` doesn't fill `Params`. A message that needs values fills them after `New` (see `service/upload.go`).

Real result for the file `virus.png`: without a language header, `message` is `virus.png: only PNG and JPEG images are allowed`, and with `Accept-Language: id` it is `virus.png: hanya gambar PNG dan JPEG yang boleh`. `code` stays `unsupported_type`.

Used in `handler/response.go` (400, 404, 405), `handler/upload.go` (413, 400), `middleware/auth.go` (401, 403), `middleware/ratelimit.go` (429), `service/auth.go` (401, 409, 429), and `service/upload.go` (400, 413, 415).

**In the slides:** created in step 26, `Params` added in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package apperror

// AppError: an error that already knows its answer for the client.
// Made in a handler or service when a special status is needed, e.g. 400 or 409.
type AppError struct {
	Status  int      // HTTP status, e.g. 400
	Code    string   // for client programs to read, e.g. "bad_request"
	Message string   // for humans to read, in English
	Params  []string // values for {0}, {1} in Message, e.g. a file name
	Err     error    // the original cause (may be nil), only for the log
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
