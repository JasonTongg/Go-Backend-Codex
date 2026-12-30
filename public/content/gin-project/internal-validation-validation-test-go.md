**Kegunaan:** test kecil untuk `fieldName`: nama field harus diambil dari tag, termasuk nama dua kata seperti `min_price`.

| Field | Tag | Hasil yang diharapkan |
|---|---|---|
| `Name` | `json:"name"` | `name` |
| `Limit` | `form:"limit,default=10"` | `limit` |
| `MinPrice` | `json:"min_price"` | `min_price` |
| `Secret` | `json:"-"` | `""` (pakai nama Go) |
| `Note` | tanpa tag | `""` (pakai nama Go) |

- File ini memakai `package validation` (bukan `validation_test`), jadi boleh memanggil `fieldName` yang tidak diekspor (huruf kecil).
- Jalankan saja test ini, tanpa database dan tanpa Redis: `go test ./internal/validation`.

**Di slide:** dibuat di langkah 51 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package validation

import (
	"reflect"
	"testing"
)

// fieldName harus memilih nama dari tag, termasuk nama dua kata seperti min_price.
func TestFieldName(t *testing.T) {
	type sample struct {
		Name     string `json:"name"`
		Limit    int    `form:"limit,default=10"`
		MinPrice int64  `json:"min_price"` // strings.ToLower akan menghasilkan "minprice"
		Secret   string `json:"-"`
		Note     string // tanpa tag
	}
	want := []string{"name", "limit", "min_price", "", ""}
	typ := reflect.TypeOf(sample{})
	for i, w := range want {
		f := typ.Field(i)
		if got := fieldName(f); got != w {
			t.Errorf("%s: got %q, want %q", f.Name, got, w)
		}
	}
}
```
