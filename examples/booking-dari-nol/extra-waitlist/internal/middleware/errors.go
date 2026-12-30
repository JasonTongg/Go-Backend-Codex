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

// known: error dari model, dan jawabannya untuk client. Yang cocok pertama dipakai.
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
	{model.ErrAlreadyWaiting, http.StatusConflict, "already_waiting", "you are already on the waiting list"},
	{model.ErrTicketsLeft, http.StatusConflict, "tickets_left", "tickets are still available, book instead"},
}

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler dan middleware lain cukup memanggil c.Error(err) lalu return (atau c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau response sudah ditulis
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir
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
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, body kosong
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. error lain: detailnya hanya ke log (request_id ikut otomatis), client menerima pesan umum
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"seats": "min=1", "quota": "gt=0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	return fields
}

// Recovery: kalau ada panic, client tetap menerima JSON 500 (bukan koneksi terputus)
func Recovery() gin.HandlerFunc {
	return gin.CustomRecovery(func(c *gin.Context, err any) {
		logging.From(c.Request.Context()).Error("panic", "error", err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		c.Abort()
	})
}

// NotFound: route yang tidak ada dijawab JSON juga
func NotFound(c *gin.Context) {
	writeError(c, http.StatusNotFound, "not_found", "route not found")
}
