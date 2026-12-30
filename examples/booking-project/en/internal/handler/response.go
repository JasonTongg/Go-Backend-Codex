package handler

import (
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"

	"booking/internal/apperror"
)

// JSONFieldNames: validation errors use the JSON field name ("starts_at"), not the Go name ("StartsAt")
func JSONFieldNames() {
	if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
		v.RegisterTagNameFunc(func(f reflect.StructField) string {
			return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		})
	}
}

// badInput: broken JSON or failed validation; ErrorHandler answers it with 400
func badInput(c *gin.Context, err error) {
	_ = c.Error(err).SetType(gin.ErrorTypeBind)
}

// parseID reads :id from the path. If it is not a positive number, false (and ErrorHandler answers 400).
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		_ = c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a positive number", err))
		return 0, false
	}
	return id, true
}
