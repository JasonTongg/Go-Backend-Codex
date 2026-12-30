package handler

import (
	"errors"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"

	"booking/internal/logging"
	"booking/internal/model"
)

// JSONFieldNames: error validasi memakai nama field di JSON ("starts_at"), bukan nama di Go ("StartsAt")
func JSONFieldNames() {
	if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
		v.RegisterTagNameFunc(func(f reflect.StructField) string {
			return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		})
	}
}

// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: JSON rusak atau input gagal validasi -> 400
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) {
		writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// fail: error dari service -> status HTTP. Satu tempat untuk semua handler.
func fail(c *gin.Context, err error) {
	switch {
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	case errors.Is(err, model.ErrEmailTaken):
		writeError(c, http.StatusConflict, "email_taken", "email is already registered")
	case errors.Is(err, model.ErrBadLogin):
		writeError(c, http.StatusUnauthorized, "bad_login", "wrong email or password")
	case errors.Is(err, model.ErrConflict):
		writeError(c, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry")
	case errors.Is(err, model.ErrQuotaBelowSold):
		writeError(c, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold")
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
	case errors.Is(err, model.ErrSeatTaken):
		writeError(c, http.StatusConflict, "seat_taken", "seat is already taken")
	case errors.Is(err, model.ErrNotPayable):
		writeError(c, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired")
	case errors.Is(err, model.ErrPaymentExists):
		writeError(c, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid")
	case errors.Is(err, model.ErrKeyReused):
		writeError(c, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking")
	case errors.Is(err, model.ErrInvalidTransition):
		writeError(c, http.StatusConflict, "invalid_transition", "this booking cannot change to that status")
	case errors.Is(err, model.ErrInvalidSeat):
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		logging.From(c.Request.Context()).Error("request failed", "error", err) // detail hanya untuk log, client menerima pesan umum
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// parseID membaca :id dari path. Kalau bukan angka, langsung menjawab 400.
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		writeError(c, http.StatusBadRequest, "bad_request", "id must be a positive number")
		return 0, false
	}
	return id, true
}
