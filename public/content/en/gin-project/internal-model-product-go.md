**What it is for:** the shape of product data, and the rules for input from the client.

| Struct | Used for | Key tags |
|---|---|---|
| `Product` | the data in the `products` table, and what is sent to the client | `gorm` (table columns), `json` |
| `ProductInput` | the body of `POST` and `PUT /products` | `binding:"required,min=2,max=100"`, `gt=0` |
| `ListQuery` | the query string of `GET /products?q=...&limit=...` | `form:"limit,default=10"`, `min=1,max=100` |

- `ProductInput` has no `ID` on purpose: the client may not choose its own ID.
- `ErrNotFound` is one error value that every layer uses for "the product does not exist". `ErrorHandler` turns it into a 404.

Hover over each part of a tag to see what it means. See [Models & Tags](#gorm--model-tag) and [The binding Tag & Data Sources](#gin-validation--binding-sumber).

**In the slides:** created in step 6 (splitting `main.go`), the `gorm` tags added in step 9 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package model

import "errors"

// Product: the product data that is stored and sent to the client.
// AutoMigrate uses the gorm tags to create the products table columns.
type Product struct {
	ID    int64  `json:"id" gorm:"primaryKey"`
	Name  string `json:"name" gorm:"size:100;not null"`
	Price int64  `json:"price" gorm:"not null"`
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound is used by every layer for "no such product"
var ErrNotFound = errors.New("product not found")
```
