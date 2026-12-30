**What it is for:** small functions shared by the handlers and the router.

| Function | Job | Answer |
|---|---|---|
| `paramID` | reads `:id` as a number | `/products/abc` → 400 `id must be a number` |
| `Panic` | called by `gin.CustomRecovery` on a panic, recorded as a normal error | 500 through `ErrorHandler` |
| `NoRoute` | an address with no route | 404 `route_not_found` |
| `NoMethod` | the address exists, the method is wrong (for example `PATCH /products`) | 405 `method_not_allowed` |

- They all just call `c.Error(...)`. The response is still written in one place: `ErrorHandler` (`middleware/errors.go`).
- The sentences are written in English. `ErrorHandler` translates them according to the `Accept-Language` header. Real result with `Accept-Language: id`: `{"error":{"code":"bad_request","message":"id harus berupa angka"}}` and `{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}}`.

**In the slides:** created in step 8, `Panic`, `NoRoute`, and `NoMethod` added in step 24, switched to `c.Error` in step 25, then to `AppError` in step 26 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package handler

import (
	"fmt"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// paramID reads :id. If it is not a number, the error is already recorded with c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic is called by gin.CustomRecovery on a panic. The panic is recorded as a
// normal error, then the ErrorHandler middleware answers 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // stop the rest of the chain
}

// NoRoute: a path with no route at all
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: the path exists, but the method is wrong (e.g. PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
```
