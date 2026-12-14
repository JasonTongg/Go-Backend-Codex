This collection gathers query tricks that came up while doing exercises. Many of them are **traps**: the query runs without errors and the result looks right, but it is wrong.

Every trick has three solutions:

- **MySQL** (version 8).
- **PostgreSQL** (version 16 and up).
- **GORM** connected to **PostgreSQL**.

## How to read each trick

Every trick follows the same order:

1. **The problem**: the question we want to answer.
2. **Data**: the sample table contents, kept small so they are easy to picture.
3. **MySQL**: the query for MySQL.
4. **PostgreSQL**: the query for PostgreSQL. If it is exactly the same as the MySQL one, it just says "Same as MySQL".
5. **GORM (PostgreSQL)**: Go code with GORM.
6. **Result**: the query result for the data above. It is the same for all three solutions unless stated otherwise.
7. An explanation, then **the difference between MySQL and PostgreSQL** if there is one.

The examples use the `merchants`, `customers`, `payments`, `users`, `orders`, `order_details`, `products`, and `categories` tables, plus a few small tables (`menus`, `product_views`, `guestbooks`, `email_queue`) in some tricks.

## List of tricks

- **Joins & Aggregates**: tricks 1–7. `LEFT JOIN` + `COUNT`, filtering in `ON`, conditional counts, integer division, percentages, `GROUP BY` id, and `COALESCE`.
- **Ranking & Top-N**: tricks 8–12. The N-th highest value, ties, top-N per group, one row per group, and running totals.
- **Filtering & Searching**: tricks 13–17. `NOT EXISTS`, `LIKE`, upper and lower case, quotes, and where `NULL` goes when sorting.
- **Date-Based Reports**: tricks 18–20. Monthly totals, dates without gaps, and date filters that use an index.
- **Indexes & Performance**: tricks 21–24. Composite indexes, foreign key indexes, keyset pagination, and checking whether something exists.
- **Changing Data Safely**: tricks 25–29. Atomic updates, `RETURNING`, upserts, deleting duplicates, and checking the result before committing.
- **Small Habits**: a list of habits that prevent big problems.

## GORM models (PostgreSQL)

All GORM examples use the structs below, and `db` is a `*gorm.DB` already connected to PostgreSQL (how to connect is in the GORM "Connection" chapter). GORM guesses the table name from the struct name, for example `Payment` → `payments`. Examples that use `clause` need the import `gorm.io/gorm/clause`. Every `clause` keyword used here (`OnConflict`, `Returning`, `Locking`, and others) is explained in the [GORM Clause chapter](#gorm--clause).

```go
type Merchant struct {
	ID      int64
	Name    string
	Balance int64
}

type Customer struct {
	ID   int64
	Name string
}

type Payment struct {
	ID         int64
	MerchantID int64
	CustomerID *int64 // pointer because it can be NULL (a guest without an account)
	Amount     int64
	Status     string // success, failed, pending
	CreatedAt  time.Time
}

type User struct {
	ID    int64
	Name  string
	Email string
}

type Order struct {
	ID          int64
	UserID      int64
	Status      string `gorm:"default:PENDING"` // empty = PENDING
	TotalAmount int64
	OrderedAt   time.Time
}

type OrderDetail struct {
	OrderID   int64
	ProductID int64
	Quantity  int
}

type Category struct {
	ID   int64
	Name string // unique
}

type Product struct {
	ID         int64
	Name       string
	CategoryID int64
	Price      *float64 // NUMERIC(12,2); pointer because it can be NULL
	Stock      int
}

type Menu struct {
	ID   int64
	Name string
}

type ProductView struct {
	ProductID int64     `gorm:"primaryKey"`
	ViewDate  time.Time `gorm:"primaryKey;type:date"` // DATE column
	Views     int
}

type Guestbook struct {
	ID    int64
	Email string
}

type EmailQueue struct {
	ID      int64
	ToEmail string
}

// the table is called email_queue, not email_queues
func (EmailQueue) TableName() string { return "email_queue" }

// status values used in the examples, so they are not mistyped in many places
const (
	PaymentSuccess = "success"
	OrderPaid      = "PAID"
)
```

Queries that use `JOIN`, `GROUP BY`, or window functions are written with `Table(...)`, `Select(...)`, `Joins(...)`, and the result is read with `Scan` into a small struct whose fields match the result column names (`total_payment` → `TotalPayment`). Queries that are too long for the query builder are written with `db.Raw`.

## Query result structs

The GORM example in each trick contains only the query. The small structs that hold the query results are collected here, marked with their trick number:

```go
// Joins & Aggregates
type MerchantCount struct { // trick 1
	Name         string
	TotalPayment int64
}

type UserPaid struct { // trick 2
	Name       string
	PaidOrders int64
}

type ProductSold struct { // trick 2
	Name string
	Sold int64
}

type MerchantSummary struct { // trick 3
	ID             int64
	Name           string
	Total          int64
	SuccessCount   int64
	FailedCount    int64
	SuccessAmount  int64
	SuccessRatePct *float64 // pointer: NULL when the merchant has no payments yet
}

type StatusShare struct { // trick 5
	Status     string
	Total      int64
	Percentage float64
}

type MerchantPaymentCount struct { // trick 6
	ID           int64
	Name         string
	TotalPayment int64
}

type CategoryStock struct { // trick 7
	Name       string
	TotalStock int64
}

// Ranking & Top-N
type RankedPayment struct { // trick 8
	Payment     // every payments column
	Rnk     int // extra column from DENSE_RANK
}

type MerchantTotal struct { // trick 9
	ID    int64
	Name  string
	Total int64
}

type RankedRow struct { // trick 10
	Payment     // every payments column
	Rn      int // row number from ROW_NUMBER
}

type OrderRunning struct { // trick 12
	ID           int64
	UserID       int64
	OrderedAt    time.Time
	TotalAmount  int64
	RunningTotal int64
	DiffPrev     *int64   // pointer: each user's first order has no previous order (NULL)
	GrowthPct    *float64 // pointer: also NULL on the first order
}

// Date-Based Reports
type MonthTotal struct { // trick 18
	Month time.Time
	Total int64
}

type DayRevenue struct { // trick 19
	Day     time.Time
	Revenue int64
}
```

## Inputs in the GORM examples

Examples that take input (an id, an amount, a keyword, a page) use plain variables, for example `merchantID` or `n`. The input variables are listed in a comment at the top, for example `// input: n = the rank to find`. The values go in through `?`. For PostgreSQL, GORM turns each `?` into `$1`, `$2`, and so on, and sends the values separately from the query, so it is safe from SQL injection. Do not glue values directly into the query string.

## When GORM is automatic, and when you write SQL pieces

GORM can build a query by itself when its shape can be guessed from the struct:

- `db.Find(&merchants)` → `SELECT * FROM "merchants"`
- `db.First(&m, id)` → `SELECT * FROM "merchants" WHERE "merchants"."id" = $1 ORDER BY "merchants"."id" LIMIT 1`
- `db.Where(&Order{UserID: userID, Status: OrderPaid}).Find(&orders)` → `SELECT * FROM "orders" WHERE "orders"."user_id" = $1 AND "orders"."status" = $2`. Fields with a zero value (`0`, `""`) are not used as conditions.
- `db.Create(&o)` → `INSERT INTO "orders" (...) VALUES (...) RETURNING "id"`. On PostgreSQL, the new id is filled into `o.ID` right away.
- `db.Save(&p)` and `db.Delete(&p)` to update and delete one row.
- `db.Preload("Payments").Find(&merchants)` → two queries: get the merchants, then get every payment of those merchants.

The tricks in this collection use `COUNT` after a `LEFT JOIN`, `FILTER`, window functions, `EXISTS`, and `ON CONFLICT`. GORM has no method for all of these, so those parts are written as strings in `Select`, `Joins`, `Where`, or `Raw`. GORM still does the rest: it puts the SQL in order, fills in `?` safely, and puts the result into the struct.

The automatic version sometimes looks easier, but it is slower. For example, for trick 1 (the number of payments per merchant):

```go
type Merchant struct {
	ID       int64
	Name     string
	Balance  int64
	Payments []Payment // has many relation: payments.merchant_id → merchants.id
}

var merchants []Merchant
err := db.Preload("Payments").Find(&merchants).Error
for _, m := range merchants {
	fmt.Println(m.Name, len(m.Payments)) // the payment count is computed in Go
}
```

The result is correct, but every payment row is pulled into the application just to be counted. If one merchant has 100,000 payments, all 100,000 rows are read. With `COUNT(p.id)`, the database sends only one number per merchant.

If you want to write columns as Go fields (not strings), there is the `gorm.io/gen` library, which generates query code from your structs. It needs a code generation step, and it is not covered here.

## `Model` vs `Table`

The GORM examples in this collection use `db.Model(&Payment{})` to choose the table. `db.Table("payments")` builds the same SQL, because the models here have no soft delete (`DeletedAt`) and no hooks. On a table with soft delete they differ: `Model` adds `deleted_at IS NULL` by itself, fills `updated_at` on update, and runs hooks, while `Table` does none of that. The full explanation and examples are in [GORM: Model & Tags](#gorm--model-tag).
