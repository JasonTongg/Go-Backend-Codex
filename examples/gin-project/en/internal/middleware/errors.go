package middleware

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"

	"toko/internal/apperror"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/validation"
)

// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler(uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. the client's language from Accept-Language, used for ALL messages
		trans := validation.Translator(uni, c.GetHeader("Accept-Language"))
		c.Header("Content-Language", trans.Locale())     // "en" or "id"
		c.Writer.Header().Add("Vary", "Accept-Language") // the response body differs per language

		// 4. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, trans, appErr.Status, appErr.Code, appErr.Message, appErr.Params...)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code":    "validation_failed",
				"message": validation.Message(trans, "input is not valid"),
				"fields":  fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, trans, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, trans, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, trans, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 5. any other error: details go only to the log, the client gets a general message
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id is included automatically
			writeError(c, trans, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}

// writeError: every error has the same shape {"error": {"code", "message"}}.
// message is written in English, then translated into the client's language.
func writeError(c *gin.Context, trans ut.Translator, status int, code, message string, params ...string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": validation.Message(trans, message, params...)}})
}

// fieldError: one mistake for one field.
type fieldError struct {
	Field   string `json:"field"`           // full path, e.g. "items[1].qty"
	Rule    string `json:"rule"`            // the rule that failed, e.g. "min" (the same in every language)
	Param   string `json:"param,omitempty"` // the rule's value, e.g. "8"
	Message string `json:"message"`         // a sentence for humans, in the client's language
}

// fieldErrors: [{"field":"password","rule":"min","param":"8","message":"..."}, ...]
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) []fieldError {
	fields := make([]fieldError, 0, len(ve))
	for _, fe := range ve {
		fields = append(fields, fieldError{
			Field:   fieldPath(fe),
			Rule:    fe.Tag(),
			Param:   fe.Param(),
			Message: fe.Translate(trans),
		})
	}
	return fields
}

// fieldPath: "orderInput.items[1].qty" -> "items[1].qty" (drop the struct name in front).
func fieldPath(fe validator.FieldError) string {
	_, path, ok := strings.Cut(fe.Namespace(), ".")
	if !ok {
		return fe.Field()
	}
	return path
}
