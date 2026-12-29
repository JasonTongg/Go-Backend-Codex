The tricks on this page are about picking the right rows: finding data without a match, searching text with `LIKE`, and sorting data that contains `NULL`. Some of them behave differently in MySQL and PostgreSQL, so a query that is correct in one database can be wrong in the other.

## 13. Finding rows without a match: `NOT EXISTS`, not `NOT IN`

**The problem:** show the customers who have **never** had a payment. Then, as a second task, show the customers who have **at least one** successful payment.

**Data:**

`customers`

| id | name |
| --- | --- |
| 1 | Ani |
| 2 | Beni |
| 3 | Caca |
| 4 | Dodi |

`payments` (other columns not shown)

| id | customer_id | status |
| --- | --- | --- |
| 1 | 1 | success |
| 2 | 2 | failed |
| 3 | 1 | success |
| 4 | 2 | success |
| 5 | 4 | failed |
| 6 | 1 | success |
| 7 | 2 | pending |
| 8 | NULL | success |

Caca (id 3) has never had a payment. Dodi's only payment (id 4) failed. Payment id 8 was paid by a guest without an account, so its `customer_id` is `NULL`.

**MySQL:**

```sql
-- customers who have never had a payment
SELECT c.* FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id);

-- TRAP: the NOT IN version looks the same, but the result is empty
SELECT c.* FROM customers c
WHERE c.id NOT IN (SELECT customer_id FROM payments);

-- second task: customers with at least one successful payment
SELECT c.name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p WHERE p.customer_id = c.id AND p.status = 'success');
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// customers who have never had a payment
var customers []Customer
err := db.Where("NOT EXISTS (?)",
	db.Table("payments p").
		Select("1").
		Where("p.customer_id = customers.id"), // the main table has no alias: customers
).Find(&customers).Error

// second task: names of customers with at least one successful payment
var names []string
err = db.Model(&Customer{}).
	Where("EXISTS (?)",
		db.Table("payments p").
			Select("1").
			Where("p.customer_id = customers.id AND p.status = ?", PaymentSuccess), // PaymentSuccess = "success"
	).
	Pluck("name", &names).Error
```

A GORM query passed into `?` without `Find` or `Scan` at the end becomes a subquery (a query inside a query). `Find(&customers)` writes `FROM "customers"` without an alias, so the subquery refers to `customers.id`, not `c.id`. The `NOT IN` trap exists in GORM too: `db.Where("id NOT IN (?)", db.Model(&Payment{}).Select("customer_id"))` produces `NOT IN (SELECT "customer_id" FROM "payments")` and is empty as well.

**Result:**

| id | name |
| --- | --- |
| 3 | Caca |

The `NOT EXISTS` query returns Caca. The `NOT IN` query returns **0 rows** with no error. The second task returns Ani and Beni. Dodi does not show up because his payment failed, and Caca has never paid. The guest payment (id 8) does not count for anyone.

Why is `NOT IN` empty? Take Caca (id 3) as an example:

1. The subquery returns the list `1, 2, 1, 2, 4, 1, 2, NULL`.
2. `3 NOT IN (...)` means the same as `3 <> 1 AND 3 <> 2 AND ... AND 3 <> NULL`.
3. Every comparison is true, except `3 <> NULL`. `NULL` means "unknown", so the database cannot be sure the guest's id is not 3. The result of that comparison is also `NULL`.
4. `true AND NULL` gives `NULL`. `WHERE` only keeps rows whose result is true, so Caca is dropped.

```anim
{
  "title": "Why NOT IN drops Caca",
  "layout": "flow",
  "nodes": [
    {"id": "sub", "label": "subquery", "sub": "`1, 2, 1, 2, 4, 1, 2, NULL`"},
    {"id": "exp", "label": "`3 NOT IN (...)`"},
    {"id": "cmp", "label": "comparisons", "sub": "`3 <> NULL` → `NULL`"},
    {"id": "and", "label": "`true AND NULL`", "sub": "→ `NULL`"},
    {"id": "where", "label": "WHERE", "sub": "Caca is dropped"}
  ],
  "edges": [
    {"from": "sub", "to": "exp"},
    {"from": "exp", "to": "cmp"},
    {"from": "cmp", "to": "and"},
    {"from": "and", "to": "where"}
  ],
  "steps": [
    {"nodes": ["sub"], "text": "The subquery returns the list `1, 2, 1, 2, 4, 1, 2, NULL`."},
    {"nodes": ["exp"], "edges": ["sub>exp"], "token": {"edge": "sub>exp", "label": "Caca (id 3)"}, "text": "For Caca (id 3), `3 NOT IN (...)` means `3 <> 1 AND 3 <> 2 AND ... AND 3 <> NULL`."},
    {"nodes": ["cmp"], "edges": ["exp>cmp"], "token": {"edge": "exp>cmp", "label": "Caca (id 3)"}, "text": "Every comparison is true except `3 <> NULL`: it gives `NULL`, because `NULL` means \"unknown\"."},
    {"nodes": ["and"], "edges": ["cmp>and"], "token": {"edge": "cmp>and", "label": "NULL"}, "text": "`true AND NULL` gives `NULL`."},
    {"nodes": ["where"], "edges": ["and>where"], "token": {"edge": "and>where", "label": "NULL"}, "text": "`WHERE` only keeps rows whose result is true, so Caca is dropped."},
    {"nodes": ["where"], "text": "Ani, Beni, and Dodi are dropped because their ids are in the list, so the `NOT IN` result is empty."}
  ]
}
```

Ani, Beni, and Dodi are dropped because their ids really are in the list. The final result is empty. **One** `NULL` in the subquery result is enough to make the whole `NOT IN` empty. The full explanation of `NULL` in subqueries is in the [MySQL Subqueries, Union & CTEs chapter](#mysql--subquery-union-cte).

`NOT EXISTS` does not have this problem. For each customer, it only asks "is there a payment whose `customer_id` equals this id?". For payment id 8, `NULL = 3` is not true, so that payment does not match anyone. Caca has no matching payment, so she passes. `LEFT JOIN payments p ON p.customer_id = c.id WHERE p.id IS NULL` is also safe. So, for "rows without a match", always choose `NOT EXISTS`, not `NOT IN (SELECT ...)`.

For "at least one", `EXISTS` fits better than a join + `GROUP BY` + `HAVING COUNT(...) >= 1`. `EXISTS` stops searching as soon as it finds one matching row, and it does not duplicate customer rows the way a join does. Ani has three successful payments, but she still shows up only once.

## 14. `LIKE` and `NOT LIKE`

**The problem:** there are three text searches. Find menus whose name contains the word "ayam". Find products whose name contains any of several words ("Wireless" or "Mechanical"). Find menus whose name does **not** contain the word "ayam".

First, remember: in `LIKE`, `%` means "any text, possibly empty". So `'%ayam%'` means "contains ayam anywhere", `'ayam%'` means "starts with ayam", and `'%ayam'` means "ends with ayam".

**Data:**

`menus`

| id | name |
| --- | --- |
| 1 | ayam goreng |
| 2 | nasi ayam |
| 3 | soto ayam kampung |
| 4 | es teh manis |

`products` (other columns not shown)

| id | name |
| --- | --- |
| 1 | Wireless Mouse |
| 2 | Mechanical Keyboard |
| 3 | Mouse Pad |

**MySQL:**

```sql
-- 1. menus that contain the word ayam
--    '%ayam%' already covers 'ayam%' and '%ayam'
SELECT * FROM menus WHERE name LIKE '%ayam%';

-- 2. products that contain any of the words: one pattern per word is enough
SELECT * FROM products WHERE name LIKE '%Wireless%' OR name LIKE '%Mechanical%';

-- 3. TRAP: NOT LIKE with OR is almost always true
SELECT * FROM menus WHERE name NOT LIKE 'ayam%' OR name NOT LIKE '%ayam';
--    what "does not contain ayam" actually means:
SELECT * FROM menus WHERE name NOT LIKE '%ayam%';
```

**PostgreSQL:**

Same as MySQL.

**GORM (PostgreSQL):**

```go
// input: keyword (e.g. "ayam"), words = list of words, at least one (e.g. "Wireless", "Mechanical")

// 1. menu names that contain the keyword
var menus []Menu
// put the % signs in the argument value, not in the query string
err := db.Where("name LIKE ?", "%"+keyword+"%").Find(&menus).Error

// 2. product names that contain any of the words
cond := db.Where("name LIKE ?", "%"+words[0]+"%")
for _, w := range words[1:] {
	cond = cond.Or("name LIKE ?", "%"+w+"%") // one pattern per word
}
var products []Product
err = db.Where(cond).Find(&products).Error

// 3. menu names that do not contain the keyword
var menusWithout []Menu
err = db.Where("name NOT LIKE ?", "%"+keyword+"%").Find(&menusWithout).Error
```

GORM query 2 builds one `LIKE` per word in `words` and joins them with `OR`. If `cond` is the only condition, GORM writes it as it is, the same as SQL query 2. If there is another condition, for example `db.Where("stock > ?", 0).Where(cond)`, GORM wraps `cond` in parentheses: `WHERE stock > 0 AND (name LIKE '%Wireless%' OR name LIKE '%Mechanical%')`. So the `OR` does not mess up the other conditions. Do not glue user input directly into the query string (`"name LIKE '%" + keyword + "%'"`). Use `?` so the query is safe from SQL injection.

**Result:** (query 1)

| id | name |
| --- | --- |
| 1 | ayam goreng |
| 2 | nasi ayam |
| 3 | soto ayam kampung |

Query 2 returns Wireless Mouse and Mechanical Keyboard. The trap version of query 3 lets **all four** menus through, including the three that clearly contain "ayam". The correct version of query 3 returns only es teh manis.

Why is the trap version wrong? Try it with the name "ayam goreng":

- `name NOT LIKE 'ayam%'` is false, because the name does start with "ayam".
- `name NOT LIKE '%ayam'` is true, because the name does not end with "ayam".
- With `OR`, one true is enough, so "ayam goreng" **passes**, even though it contains "ayam".

The only names the trap version drops are names that start **and** end with "ayam", for example "ayam". Almost every name passes.

This is De Morgan's law: the opposite of `A OR B` is `NOT A AND NOT B`. Swapping `OR` for `AND` is still not enough. `name NOT LIKE 'ayam%' AND name NOT LIKE '%ayam'` means "does not start and does not end with ayam", so "soto ayam kampung" still passes. For "does not contain ayam", one pattern is enough: `NOT LIKE '%ayam%'`.

Difference between MySQL and PostgreSQL:

- In MySQL (default collation), `LIKE` ignores upper/lower case, so `'%wireless%'` still finds "Wireless Mouse". In PostgreSQL, `LIKE` is case-sensitive, so `'%wireless%'` finds nothing. The examples above use exactly the same case as the data, so the results are the same in both databases. See trick 15 for case-insensitive search.

## 15. Case-insensitive search

**The problem:** a user types "mouse" in the search box and expects to find "Mouse" and "Mouse Pad". A user who signed up with the email `Jason@Mail.com` logs in by typing `jason@mail.com`, and the login must succeed. Upper/lower case must be ignored.

**Data:**

`products` (other columns not shown)

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |
| 3 | Keyboard |

`users` (other columns not shown)

| id | email |
| --- | --- |
| 1 | Jason@Mail.com |

**MySQL:**

```sql
-- the MySQL 8 default collation (utf8mb4_0900_ai_ci) ignores upper/lower case,
-- so a plain LIKE and = are enough
SELECT * FROM products WHERE name LIKE '%mouse%';
SELECT * FROM users WHERE email = 'jason@mail.com';
```

**PostgreSQL:**

```sql
-- ILIKE = a LIKE that ignores upper/lower case
SELECT * FROM products WHERE name ILIKE '%mouse%';

-- turn both sides into lowercase before comparing
SELECT * FROM users WHERE lower(email) = lower('jason@mail.com');

-- expression index so lower(email) stays fast
CREATE INDEX idx_users_lower_email ON users (lower(email));

-- WRONG in PostgreSQL: both are case-sensitive, the result is 0 rows
SELECT * FROM products WHERE name LIKE '%mouse%';
SELECT * FROM users WHERE email = 'jason@mail.com';
```

**GORM (PostgreSQL):**

```go
// input: keyword (e.g. "mouse"), email (e.g. "jason@mail.com")

// products whose name contains the keyword, ignoring upper/lower case
var products []Product
err := db.Where("name ILIKE ?", "%"+keyword+"%").Find(&products).Error

// find the user at login, ignoring the case of the email
var user User
err = db.Where("lower(email) = lower(?)", email).Take(&user).Error
```

`Take` adds `LIMIT 1` because we only need one user. If nothing matches, `err` is `gorm.ErrRecordNotFound`.

**Result:** (product search)

| id | name |
| --- | --- |
| 1 | Mouse |
| 2 | Mouse Pad |

The email lookup finds user 1 (`Jason@Mail.com`). The result is the same for the MySQL queries and the PostgreSQL queries above. The queries marked "WRONG" in PostgreSQL return 0 rows.

Why does MySQL ignore upper/lower case? Because of the **collation**, the set of rules for comparing and sorting text. The MySQL 8 default collation is `utf8mb4_0900_ai_ci`. The `ci` suffix means *case-insensitive* (upper and lower case count as equal), and `ai` means *accent-insensitive* (accented letters count as equal, for example `'cafe' = 'café'`). So `=` and `LIKE` in MySQL already ignore upper/lower case with no extra effort.

In PostgreSQL, plain text comparison is case-sensitive. There are two ways to handle it:

- `ILIKE` is a `LIKE` that ignores upper/lower case. It fits a search box.
- `lower(email) = lower(...)` turns both sides into lowercase before comparing. It fits matching an exact value, like an email at login.

A normal index on `email` is not used for `lower(email)`, because the search is on the result of a function, not on the column's content. That is why we create an **expression index**, an index that stores the result of `lower(email)`. The query must write `lower(email)` exactly the same way for this index to be used.

**A common bug after moving from MySQL to PostgreSQL:** a user signs up with `Jason@Mail.com`, then logs in with `jason@mail.com`. In MySQL the login works. After the app moves to PostgreSQL, the same `WHERE email = ?` query does not find the user, and the login fails. A second problem: a `UNIQUE` on email in MySQL rejects `jason@mail.com` when `Jason@Mail.com` already exists, while in PostgreSQL both can be saved as two different accounts. The fix: always store emails in lowercase (for example with `strings.ToLower` in Go before saving), or use a unique index on `lower(email)`: `CREATE UNIQUE INDEX ... ON users (lower(email))`.

Difference between MySQL and PostgreSQL:

- MySQL: with the default collation, `=` and `LIKE` ignore upper/lower case (and accents). To make them case-sensitive, add another collation, for example `WHERE name = 'mouse' COLLATE utf8mb4_0900_as_cs`.
- PostgreSQL: `=` and `LIKE` are case-sensitive. Use `ILIKE` or `lower(...)` to ignore case.
- MySQL has no `ILIKE`. On the other hand, `lower(column) = lower(?)` works in both databases.

## 16. Double quotes are not strings

**The problem:** show the orders whose status is `PAID`. An old query from a MySQL project writes `status = "PAID"` with double quotes. After moving to PostgreSQL, that query fails.

**Data:**

`orders` (other columns not shown)

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 2 | 2 | PENDING | 80000 |
| 3 | 1 | PAID | 45000 |
| 4 | 3 | CANCELLED | 60000 |

**MySQL:**

```sql
-- correct, and works in both databases
SELECT * FROM orders WHERE status = 'PAID';

-- in MySQL this works too: "PAID" is read as text (with the default sql_mode)
SELECT * FROM orders WHERE status = "PAID";

-- table and column names are quoted with backticks
SELECT `id`, `status` FROM `orders` WHERE `status` = 'PAID';
```

**PostgreSQL:**

```sql
-- correct
SELECT * FROM orders WHERE status = 'PAID';

-- WRONG: "PAID" is read as a column name
SELECT * FROM orders WHERE status = "PAID";
-- ERROR:  column "PAID" does not exist

-- table and column names are quoted with double quotes
SELECT "id", "status" FROM "orders" WHERE "status" = 'PAID';
```

**GORM (PostgreSQL):**

```go
// input: status (e.g. OrderPaid = "PAID")

// orders with a given status
var orders []Order
// the value goes through ?, so you never have to think about quotes
err := db.Where("status = ?", status).Find(&orders).Error
```

Pass values with `?`, do not write them into the string. GORM sends them as values, separate from the query, so this quote problem cannot happen. Writing `db.Where("status = \"PAID\"")` still fails with `column "PAID" does not exist`. Notice also that GORM itself writes the table name to match the dialect: `FROM "orders"` for PostgreSQL, and `` FROM `orders` `` for MySQL.

**Result:** (other columns not shown)

| id | user_id | status | total_amount |
| --- | --- | --- | --- |
| 1 | 1 | PAID | 150000 |
| 3 | 1 | PAID | 45000 |

In PostgreSQL, the query with `"PAID"` fails with the error above. The query with `'PAID'` returns these two rows in both databases.

SQL has two kinds of quotes with different meanings. A **string** (text) is written with single quotes: `'PAID'`. An **identifier** (a table or column name) can be quoted, for example when the name is the same as an SQL keyword. PostgreSQL uses double quotes for identifiers, following the SQL standard. So `"PAID"` is read as "a column named PAID", and PostgreSQL gets confused because that column doesn't exist. MySQL uses backticks for identifiers, and by default treats double quotes as a string. The safest rule: text **always** uses single quotes, because that works in both databases.

A related trap in PostgreSQL: don't create tables with uppercase names inside double quotes, like `CREATE TABLE "Categories"`. PostgreSQL turns unquoted names into lowercase. So afterwards `SELECT * FROM Categories` is read as `categories` and isn't found. Every query must write `"Categories"` exactly, quotes included. Just use lowercase names, like `categories`.

Difference between MySQL and PostgreSQL:

- MySQL: `"..."` is a string, unless `sql_mode` contains `ANSI_QUOTES`. Identifiers are quoted with backticks: `` `orders` ``.
- PostgreSQL: `"..."` is an identifier. Backticks are not recognized and cause a syntax error.
- Both: `'...'` is a string.

## 17. Where NULL goes when sorting

**The problem:** show products from the most expensive. Products whose price has not been filled in (`NULL`) must always be at the very bottom, whether sorted from most expensive or from cheapest.

**Data:**

`products` (other columns not shown)

| id | name | price |
| --- | --- | --- |
| 1 | Keripik | 15000.00 |
| 2 | Mouse | 120000.00 |
| 3 | Teh Botol | NULL |
| 4 | Roti | 8000.00 |

**MySQL:**

```sql
-- most expensive first, NULL prices at the bottom
SELECT * FROM products ORDER BY price IS NULL, price DESC;

-- cheapest first, NULL prices still at the bottom
SELECT * FROM products ORDER BY price IS NULL, price ASC;
```

**PostgreSQL:**

```sql
-- most expensive first, NULL prices at the bottom
SELECT * FROM products ORDER BY price DESC NULLS LAST;

-- cheapest first, NULL prices still at the bottom
SELECT * FROM products ORDER BY price ASC NULLS LAST;
```

**GORM (PostgreSQL):**

```go
// most expensive first, NULL prices at the bottom
var products []Product
err := db.Order("price DESC NULLS LAST").Find(&products).Error

// cheapest first, NULL prices still at the bottom
err = db.Order("price ASC NULLS LAST").Find(&products).Error
```

**Result:** (most expensive first)

| name | price |
| --- | --- |
| Mouse | 120000.00 |
| Keripik | 15000.00 |
| Roti | 8000.00 |
| Teh Botol | NULL |

The cheapest-first order is Roti, Keripik, Mouse, then Teh Botol at the bottom.

Without `NULLS LAST`, PostgreSQL puts Teh Botol in the **top** row, and the product with no price suddenly looks like the "most expensive". The reason: PostgreSQL treats `NULL` as **larger** than every value. `NULLS LAST` forces `NULL` to the bottom, and `NULLS FIRST` does the opposite. MySQL instead treats `NULL` as the **smallest**. So `ORDER BY price DESC` in MySQL already puts Teh Botol at the bottom, but `ORDER BY price ASC` puts it at the top.

MySQL has no `NULLS LAST`. The replacement is `ORDER BY price IS NULL, ...`. The expression `price IS NULL` is 0 (false) for products that have a price and 1 (true) for Teh Botol. The database sorts by this value first, so every product with a price is on top and Teh Botol is at the bottom. After that, the products with a price are sorted by `price DESC` or `price ASC`. For the most-expensive order in MySQL, `price IS NULL` is not strictly needed, but writing it makes the query's intent clear and keeps it correct if the order is later changed to `ASC`.

Difference between MySQL and PostgreSQL:

- PostgreSQL: `NULL` is the largest. `ASC` puts `NULL` at the bottom, `DESC` puts it at the top.
- MySQL: `NULL` is the smallest. `ASC` puts `NULL` at the top, `DESC` puts it at the bottom.
- `NULLS FIRST` and `NULLS LAST` exist only in PostgreSQL. The `ORDER BY price IS NULL, price DESC` approach works in both databases, because PostgreSQL also sorts false before true.
