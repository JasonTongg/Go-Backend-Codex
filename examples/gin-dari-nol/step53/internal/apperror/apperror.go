package apperror

// AppError: error yang sudah tahu jawabannya untuk client.
// Dibuat di handler atau service kalau butuh status khusus, misalnya 400 atau 409.
type AppError struct {
	Status  int      // status HTTP, contoh 400
	Code    string   // untuk dibaca program client, contoh "bad_request"
	Message string   // untuk dibaca manusia, dalam bahasa Inggris
	Params  []string // isian untuk {0}, {1} di Message, misalnya nama file
	Err     error    // penyebab asli (boleh nil), hanya untuk log
}

// Error membuat *AppError memenuhi interface error
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap membuat errors.Is dan errors.As bisa melihat penyebab aslinya
func (e *AppError) Unwrap() error { return e.Err }

// New: cara singkat membuat AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
