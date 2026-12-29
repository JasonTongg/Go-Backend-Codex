package middleware

import (
	"context"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(log *slog.Logger, uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // the client's language
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
			log.Error("request failed", "error", last.Err, "request_id", c.GetString("request_id"))
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: every error has the same shape {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		fields[fe.Field()] = fe.Translate(trans) // Field() is already the name from the json/form tag
	}
	return fields
}
