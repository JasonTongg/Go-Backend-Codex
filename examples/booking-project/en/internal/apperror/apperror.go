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
