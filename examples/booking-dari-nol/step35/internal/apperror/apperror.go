package apperror

// AppError: error yang sudah tahu jawabannya untuk client, misalnya 400 atau 401.
// Dipakai handler dan middleware untuk kesalahan di sisi HTTP (header, id, tanda tangan).
type AppError struct {
	Status  int    // status HTTP, contoh 400
	Code    string // untuk dibaca program client, contoh "bad_request"
	Message string // untuk dibaca manusia
	Err     error  // penyebab asli (boleh nil), hanya untuk log
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap membuat errors.Is dan errors.As bisa melihat penyebab aslinya
func (e *AppError) Unwrap() error { return e.Err }

func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
