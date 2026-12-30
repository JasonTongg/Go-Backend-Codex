**What it is for:** a small test for `fieldName`: field names must come from the tags, including two-word names like `min_price`.

| Field | Tag | Expected result |
|---|---|---|
| `Name` | `json:"name"` | `name` |
| `Limit` | `form:"limit,default=10"` | `limit` |
| `MinPrice` | `json:"min_price"` | `min_price` |
| `Secret` | `json:"-"` | `""` (use the Go name) |
| `Note` | no tag | `""` (use the Go name) |

- This file uses `package validation` (not `validation_test`), so it may call the unexported (lower-case) `fieldName`.
- Run just this test, with no database and no Redis: `go test ./internal/validation`.

**In the slides:** created in step 51 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package validation

import (
	"reflect"
	"testing"
)

// fieldName must pick the name from the tag, including two-word names like min_price.
func TestFieldName(t *testing.T) {
	type sample struct {
		Name     string `json:"name"`
		Limit    int    `form:"limit,default=10"`
		MinPrice int64  `json:"min_price"` // strings.ToLower would give "minprice"
		Secret   string `json:"-"`
		Note     string // no tag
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
