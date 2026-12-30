**Kegunaan:** tiga fungsi kecil yang dipakai bersama oleh semua handler.

| Fungsi | Tugas | Kalau gagal |
|---|---|---|
| `JSONFieldNames` | membuat error validasi memakai nama field JSON (`starts_at`), bukan nama Go (`StartsAt`). Dipanggil sekali di `NewRouter` | |
| `badInput` | menandai error dari `ShouldBindJSON` sebagai `gin.ErrorTypeBind` | 400 `validation_failed` (dengan `fields`) atau `bad_request` |
| `parseID` | membaca `:id` dari path sebagai angka positif | 400 `bad_request` |

- Tanpa `JSONFieldNames`, client menerima `{"StartsAt":"required"}`, padahal field yang ia kirim bernama `starts_at`. `RegisterTagNameFunc` mengambil nama dari tag `json`, dan `SplitN(..., ",", 2)[0]` membuang opsi seperti `,omitempty`.
- `badInput` memberi tipe `ErrorTypeBind`, supaya `ErrorHandler` tahu ini kesalahan input (400), bukan error server (500).
- `parseID` menolak `abc`, `0`, dan angka negatif sebelum service dipanggil. Ia mengembalikan `false`, dan handler cukup `return`.
- Semuanya hanya memanggil `c.Error(...)`. Response tetap ditulis di satu tempat: [middleware/errors.go](#booking-project--internal-middleware-errors-go).

Hasil asli dari slide:

| Langkah | Request | Status | Response |
|---|---|---|---|
| 2 | `POST /events` `{"price":-1}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}` |
| 2 | `POST /events` body `{rusak` | 400 | `{"error":{"code":"bad_request","message":"invalid JSON body"}}` |
| 24 | `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

`starts_at` di baris pertama adalah hasil `JSONFieldNames`. Lihat [Golang Gin Validation: Aturan Bawaan](#gin-validation--tag-bawaan) untuk arti `required` dan `gte`.

**Di slide:** dibuat di langkah 2 dengan `writeError`, `failBind`, dan `fail`; setiap error baru mendapat satu `case` di `fail` (`sold_out` di langkah 5, `version_conflict` 8, `quota_below_sold` 9, `seat_taken` dan `invalid_seat` 10, `not_payable` 16, `idempotency_key_reused` 17, `invalid_transition` 22, `payment_exists` 23, `email_taken` dan `bad_login` 24); di langkah 32 `fail` dan `failBind` pindah ke `middleware/errors.go`, dan yang tersisa hanya `JSONFieldNames`, `badInput`, dan `parseID` ([API Booking Tiket: Dari Nol](#booking--slides)).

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

// JSONFieldNames: error validasi memakai nama field di JSON ("starts_at"), bukan nama di Go ("StartsAt")
func JSONFieldNames() {
	if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
		v.RegisterTagNameFunc(func(f reflect.StructField) string {
			return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		})
	}
}

// badInput: JSON rusak atau gagal validasi; ErrorHandler menjawabnya dengan 400
func badInput(c *gin.Context, err error) {
	_ = c.Error(err).SetType(gin.ErrorTypeBind)
}

// parseID membaca :id dari path. Kalau bukan angka positif, false (dan ErrorHandler menjawab 400).
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		_ = c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a positive number", err))
		return 0, false
	}
	return id, true
}
```
