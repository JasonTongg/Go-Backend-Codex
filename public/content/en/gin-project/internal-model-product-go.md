**What it is for:** the shape of product data, and the rules for input from the client.

| Struct | Used for | Important tags |
|---|---|---|
| `Product` | a row of the `products` table, and what is sent to the client | only `json`: the table comes from migration files, not from the struct |
| `ProductInput` | the body of `POST` and `PUT /products` | `binding:"required,min=2,max=100"`, `gt=0` |
| `ListQuery` | the query string of `GET /products?q=...&after_id=...&limit=...` | `form:"limit,default=10"`, `min=1,max=100`, `after_id` with `min=0` |

- `ProductInput` has no `ID`, `ImageURL`, or times on purpose: the client may not fill them in. An image is attached through `POST /products/:id/image`.
- `ImageURL` uses `omitempty`, `CreatedAt` and `UpdatedAt` use `omitzero`: empty values are not sent. A `time.Time` needs `omitzero`, because `omitempty` doesn't treat a zero time as empty.
- `AfterID` is for pagination: the next page asks for products with `id > after_id`, so no product is skipped even if one is deleted in between.
- `ErrNotFound` is the single error value every layer uses for "the product does not exist". `ErrorHandler` turns it into a 404.

Hover over each part of a tag to see what it means. See [binding Tags & Data Sources](#gin-validation--binding-sumber).

**In the slides:** created in step 6 (splitting `main.go`), `gorm` tags added in step 9 and removed again in step 10 (the table comes from a migration), `CreatedAt` and `UpdatedAt` in step 11, `AfterID` in step 13, `ImageURL` in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package model

import (
	"errors"
	"time"
)

// Product: the product data that is stored and sent to the client.
// The table is created by the migration files in internal/migrations.
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
	// set through POST /products/:id/image; omitempty: left out when empty
	ImageURL string `json:"image_url,omitempty"`
	// filled automatically by GORM; omitzero: left out when empty
	CreatedAt time.Time `json:"created_at,omitzero"`
	UpdatedAt time.Time `json:"updated_at,omitzero"`
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&after_id=...&limit=...
type ListQuery struct {
	Q       string `form:"q"`
	AfterID int64  `form:"after_id" binding:"min=0"` // next page: products with id > after_id
	Limit   int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound is used by every layer for "no such product"
var ErrNotFound = errors.New("product not found")
```
