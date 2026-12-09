**In short:** aggregation turns many rows into a single number. For example: the total balance of all wallets, or the number of addresses each user has.

## Aggregate functions

Suppose the `wallets` table has these three rows:

| id | user\_id | balance |
| --- | --- | --- |
| 1 | 1 | 100000 |
| 2 | 2 | 300000 |
| 3 | 3 | 500000 |

Each aggregate function reads the `balance` column from those three rows and produces **one number**:

| SQL function | Meaning | Result |
| --- | --- | --- |
| `count(*)` | Number of rows | 3 |
| `sum(balance)` | Total | 900000 |
| `min(balance)` | Smallest | 100000 |
| `max(balance)` | Largest | 500000 |
| `avg(balance)` | Average | 300000 |

Examples of the items in the table above, on that `wallets` table:

```sql
SELECT count(*)     FROM wallets; -- 3 (number of rows)
SELECT sum(balance) FROM wallets; -- 900000 (total)
SELECT min(balance) FROM wallets; -- 100000 (smallest)
SELECT max(balance) FROM wallets; -- 500000 (largest)
SELECT avg(balance) FROM wallets; -- 300000 (average)
```

## Count

```go
var count int64
db.Model(&Wallet{}).Count(&count)                              // all wallets
db.Model(&Wallet{}).Where("balance > ?", 200000).Count(&count) // with a condition
```

## Sum, Min, Max, Avg

**Step 1:** create a struct to hold the result. The field names must match the names after `as` in `Select`:

```go
type AggregationResult struct {
	TotalBalance int64   // filled from "as total_balance"
	MinBalance   int64   // filled from "as min_balance"
	MaxBalance   int64   // filled from "as max_balance"
	AvgBalance   float64 // filled from "as avg_balance"; float because an average can be fractional
}
```

GORM matches `TotalBalance` with `total_balance`: each uppercase letter becomes `_` + the lowercase letter.

**Step 2:** run the query:

```go
var result AggregationResult
db.Model(&Wallet{}).
	Select("sum(balance) as total_balance", "min(balance) as min_balance",
		"max(balance) as max_balance", "avg(balance) as avg_balance").
	Take(&result)
```

`Model(&Wallet{})` is required, because `AggregationResult` isn't a model (see [Models & Tags](#/gorm/model-tag)).

## Group By: aggregate per group

Without `Group`, you get one number for all rows. With `Group("user_id")`, you get one number **per user**.

Example: count the addresses of each user.

```go
type UserAddressCount struct {
	UserId string // filled from the user_id column
	Total  int64  // filled from "as total"
}

var results []UserAddressCount
db.Model(&Address{}).Select("user_id, count(*) as total").Group("user_id").Find(&results)
// SELECT user_id, count(*) as total FROM addresses GROUP BY user_id
```

Sample result: `[{UserId: "50", Total: 2}, {UserId: "51", Total: 2}]`.

### Do you have to Group By first?

**No.** Aggregate functions can be used without `Group`, and the result is one number for all rows. The Count and Sum/Min/Max/Avg examples above don't use `Group` at all.

Two terms first:

- **Aggregate function**: `count()`, `sum()`, `min()`, `max()`, `avg()`. These summarize many rows into **one number**.
- **Plain column**: just a column name, like `user_id` or `address`. Each row has **its own value**.

`Group` is required when `Select` contains **both at once**, e.g. `"user_id, count(*)"`. The plain column (`user_id`) must also be written in `Group("user_id")`.

| Select contains | Need Group? |
| --- | --- |
| `sum(balance)`, `min(balance)`, ... | No. The result is one number for all rows |
| `count(*)` + `Where(...)` | No. The result is one number for the rows that match the condition |
| `user_id, count(*)` | **Yes**, `Group("user_id")` |

Examples of the first two rows of the table above, both without `Group`:

```go
// aggregate functions only: one number for all wallets
var result AggregationResult
db.Model(&Wallet{}).Select("sum(balance) as total_balance", "min(balance) as min_balance").Take(&result)

// count(*) + Where: one number for the rows that pass the filter
var count int64
db.Model(&Address{}).Where("user_id = ?", "50").Count(&count) // 2
```

**Why?** The `user_id` values in the `addresses` table are 50, 50, 51, 51. `count(*)` wants to summarize those four rows into one row containing the number 4. But `user_id` has two different values. So what should go next to the 4?

| user\_id | count(\*) |
| --- | --- |
| 50 or 51? | 4 |

MySQL won't guess, so you get an error. With `Group("user_id")`, the rows are split by `user_id` first. Each group has only one `user_id`, so nothing is ambiguous:

| user\_id | count(\*) |
| --- | --- |
| 50 | 2 |
| 51 | 2 |

If you forget `Group`:

```go
db.Model(&Address{}).Select("user_id, count(*) as total").Find(&results) // without Group
// Error 1140: In aggregated query without GROUP BY, expression #1 of SELECT list
// contains nonaggregated column 'addresses.user_id'
```

**Simple rule:** every plain column in `Select` must also be in `Group`.

## Having: filter results per group

```go
db.Model(&Address{}).Select("user_id, count(*) as total").
	Group("user_id").
	Having("count(*) > ?", 1).
	Find(&results)
// only users with more than 1 address

// Where and Having in one query
db.Model(&Address{}).Select("user_id, count(*) as total").
	Where("address LIKE ?", "Jalan%"). // 1. filter rows first
	Group("user_id").                  // 2. group per user
	Having("count(*) > ?", 1).         // 3. filter the counted results
	Find(&results)
```

|  | What it filters | Example |
| --- | --- | --- |
| `Where` | Rows, **before** aggregating | `Where("balance > ?", 0)` |
| `Having` | Aggregated results, **after** aggregating | `Having("count(*) > ?", 1)` |
