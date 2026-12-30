**What it is for:** three small functions shared by every handler.

| Function | Job | On failure |
|---|---|---|
| `JSONFieldNames` | makes validation errors use the JSON field name (`starts_at`), not the Go name (`StartsAt`). Called once in `NewRouter` | |
| `badInput` | marks an error from `ShouldBindJSON` as `gin.ErrorTypeBind` | 400 `validation_failed` (with `fields`) or `bad_request` |
| `parseID` | reads `:id` from the path as a positive number | 400 `bad_request` |

- Without `JSONFieldNames`, the client would get `{"StartsAt":"required"}`, while the field it sent is called `starts_at`. `RegisterTagNameFunc` takes the name from the `json` tag, and `SplitN(..., ",", 2)[0]` drops options such as `,omitempty`.
- `badInput` sets the type `ErrorTypeBind`, so `ErrorHandler` knows this is an input mistake (400), not a server error (500).
- `parseID` rejects `abc`, `0`, and negative numbers before the service is called. It returns `false`, and the handler just does `return`.
- They all just call `c.Error(...)`. The response is still written in one place: [middleware/errors.go](#booking-project--internal-middleware-errors-go).

Real results from the slides:

| Step | Request | Status | Response |
|---|---|---|---|
| 2 | `POST /events` `{"price":-1}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}` |
| 2 | `POST /events` body `{rusak` | 400 | `{"error":{"code":"bad_request","message":"invalid JSON body"}}` |
| 24 | `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

`starts_at` in the first row is the work of `JSONFieldNames`. See [Golang Gin Validation: Built-in Rules](#gin-validation--tag-bawaan) for what `required` and `gte` mean.

**In the slides:** created in step 2 with `writeError`, `failBind`, and `fail`; every new error got one `case` in `fail` (`sold_out` in step 5, `version_conflict` 8, `quota_below_sold` 9, `seat_taken` and `invalid_seat` 10, `not_payable` 16, `idempotency_key_reused` 17, `invalid_transition` 22, `payment_exists` 23, `email_taken` and `bad_login` 24); in step 32 `fail` and `failBind` moved to `middleware/errors.go`, leaving only `JSONFieldNames`, `badInput`, and `parseID` ([Ticket Booking API: From Zero](#booking--slides)).

```go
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
```
