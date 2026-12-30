**Kegunaan:** fungsi kecil yang dipakai bersama oleh handler dan router.

| Fungsi | Tugas | Jawaban |
|---|---|---|
| `paramID` | membaca `:id` sebagai angka | `/products/abc` → 400 `id must be a number` |
| `Panic` | dipanggil `gin.CustomRecovery` saat panic, dicatat sebagai error biasa | 500 lewat `ErrorHandler` |
| `NoRoute` | alamat yang tidak punya route | 404 `route_not_found` |
| `NoMethod` | alamatnya ada, method-nya salah (misalnya `PATCH /products`) | 405 `method_not_allowed` |

- Semuanya hanya memanggil `c.Error(...)`. Response tetap ditulis di satu tempat: `ErrorHandler` (`middleware/errors.go`).
- Kalimatnya ditulis dalam bahasa Inggris. `ErrorHandler` menerjemahkannya sesuai header `Accept-Language`. Hasil asli dengan `Accept-Language: id`: `{"error":{"code":"bad_request","message":"id harus berupa angka"}}` dan `{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}}`.

**Di slide:** dibuat di langkah 8, `Panic`, `NoRoute`, dan `NoMethod` ditambah di langkah 24, diubah ke `c.Error` di langkah 25, lalu memakai `AppError` di langkah 26 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package handler

import (
	"fmt"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// paramID membaca :id. Kalau bukan angka, error sudah dicatat dengan c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic dipanggil gin.CustomRecovery saat ada panic. Panic dicatat sebagai
// error biasa, lalu middleware ErrorHandler yang menjawab 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // hentikan sisa rantai
}

// NoRoute: alamat yang tidak punya route sama sekali
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: alamatnya ada, tapi method-nya salah (misalnya PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
```
