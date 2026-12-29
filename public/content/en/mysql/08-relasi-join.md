In a relational database, data is deliberately **split** across several linked tables. For example, merchant data is stored once in the `merchants` table, and the `payments` table only stores `merchant_id`. That way, the merchant name does not need to be repeated in every payment.

When reading data, those pieces need to be put back together. For example: "show the payments together with the merchant's **name**". That is what `JOIN` is for.

## Types of relationships

A **relationship** is a link between tables. There are three kinds:

| Relationship | Example | How to build it |
| --- | --- | --- |
| **One-to-one** | one customer has one wallet | FK in the child table + `UNIQUE` on the FK column |
| **One-to-many** | one category has many products | FK in the "many" table (`products.category_id`) |
| **Many-to-many** | a user likes many products, a product is liked by many users | junction table with two FKs |

To tell them apart, ask in both directions. "How many products does one category have?" Many. "How many categories is one product in?" One. So it is one-to-many. If both answers are "many", it is many-to-many.

Example tables for a one-to-one and a many-to-many relationship:

```sql
-- one-to-one: UNIQUE makes sure one customer has at most one wallet
CREATE TABLE wallet (
    id          INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    id_customer INT NOT NULL,
    balance     INT NOT NULL DEFAULT 0,
    UNIQUE KEY uq_wallet_customer (id_customer),
    CONSTRAINT fk_wallet_customer FOREIGN KEY (id_customer) REFERENCES customers (id)
);

-- many-to-many: junction table with a composite primary key
CREATE TABLE user_like_product (
    user_id    VARCHAR(100) NOT NULL,
    product_id VARCHAR(100) NOT NULL,
    PRIMARY KEY (user_id, product_id),    -- a user cannot like the same product twice
    FOREIGN KEY (user_id)    REFERENCES users (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);
```

- **One-to-one**: without `UNIQUE`, one customer could have many wallets (making it one-to-many). `UNIQUE` on `id_customer` limits it to at most one.
- **Many-to-many**: cannot be built directly with one FK column. You need a **junction table** (`user_like_product`) where each row means "user X likes product Y".

A junction table can also carry its own data. `order_details (order_id, product_id, price_at_purchase, quantity)` is a many-to-many between orders and products, plus the price and quantity.

## Types of `JOIN`

`JOIN` sticks rows from two tables together based on a connecting column. The difference between the types is what happens to rows that **have no match**.

| Type | Rows in the result |
| --- | --- |
| `A INNER JOIN B` | only rows that have a match in both tables |
| `A LEFT JOIN B` | all rows of A, B's columns filled with `NULL` when there is no match |
| `A RIGHT JOIN B` | the reverse of `LEFT JOIN` (rarely used, just swap the table order) |
| `A CROSS JOIN B` | every combination (rows of A × rows of B) |

An example with small data:

The `merchants` table:

| id | name |
| --- | --- |
| 1 | Toko A |
| 2 | Toko B |
| 3 | Toko C |

The `payments` table:

| id | merchant_id | amount |
| --- | --- | --- |
| 10 | 1 | 1000 |
| 11 | 1 | 2000 |
| 12 | 2 | 1500 |

Result of `merchants INNER JOIN payments` (Toko C is missing because it has no payment):

| name | amount |
| --- | --- |
| Toko A | 1000 |
| Toko A | 2000 |
| Toko B | 1500 |

Result of `merchants LEFT JOIN payments` (Toko C still shows up, with `amount` as `NULL`):

| name | amount |
| --- | --- |
| Toko A | 1000 |
| Toko A | 2000 |
| Toko B | 1500 |
| Toko C | NULL |

Toko C has no payments yet. In the `INNER JOIN` it disappears, in the `LEFT JOIN` it still shows up, with the `payments` columns set to `NULL`.

Notice too: Toko A shows up **twice** because it has two payments. A JOIN produces one row for every matching pair.

```anim
{
  "title": "How a JOIN pairs merchants with payments",
  "layout": "sequence",
  "nodes": [
    {"id": "m", "label": "merchants"},
    {"id": "p", "label": "payments"},
    {"id": "h", "label": "JOIN result"}
  ],
  "edges": [
    {"from": "m", "to": "p", "label": "Toko A (id 1)", "id": "ma"},
    {"from": "p", "to": "p", "label": "match: 10, 11", "id": "pa"},
    {"from": "p", "to": "h", "label": "Toko A · 1000, Toko A · 2000", "id": "ha"},
    {"from": "m", "to": "p", "label": "Toko B (id 2)", "id": "mb"},
    {"from": "p", "to": "p", "label": "match: 12", "id": "pb"},
    {"from": "p", "to": "h", "label": "Toko B · 1500", "id": "hb"},
    {"from": "m", "to": "p", "label": "Toko C (id 3)", "id": "mc"},
    {"from": "p", "to": "p", "label": "no match", "id": "pc"},
    {"from": "m", "to": "h", "label": "LEFT JOIN: Toko C · NULL", "dashed": true, "id": "hc"}
  ],
  "steps": [
    {"edges": ["ma"], "token": {"edge": "ma", "label": "id 1"}, "text": "Toko A (id 1) looks for partners in `payments`: the ones with `merchant_id` 1 (`ON m.id = p.merchant_id`)."},
    {"nodes": ["p"], "edges": ["pa"], "text": "Two match: payments 10 and 11."},
    {"nodes": ["h"], "edges": ["ha"], "token": {"edge": "ha", "label": "2 rows"}, "text": "A JOIN produces one row for every matching pair, so Toko A shows up twice."},
    {"edges": ["mb", "pb"], "token": {"edge": "mb", "label": "id 2"}, "text": "Toko B (id 2) matches payment 12."},
    {"nodes": ["h"], "edges": ["hb"], "token": {"edge": "hb", "label": "1 row"}, "text": "One pair, one row: Toko B · 1500."},
    {"edges": ["mc", "pc"], "token": {"edge": "mc", "label": "id 3"}, "text": "Toko C (id 3) has no payments yet, so there is no match."},
    {"nodes": ["m", "h"], "text": "In the `INNER JOIN`, Toko C disappears from the result."},
    {"nodes": ["h"], "edges": ["hc"], "token": {"edge": "hc", "label": "NULL"}, "text": "In the `LEFT JOIN`, Toko C still shows up, with the `payments` columns set to `NULL`."}
  ]
}
```

### `INNER JOIN` (`JOIN`)

Shows only rows that have a match in both tables. Writing just `JOIN` is the same as `INNER JOIN`.

`ON` holds the matching condition: a `payments` row is paired with the `merchants` row whose `id` equals `merchant_id`.

```sql
-- show payments together with their merchant's name
SELECT p.reference, p.amount, p.status, m.name AS merchant
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;
```

### Joining many tables

JOINs can be chained. Each extra `JOIN` attaches one more table to the result so far. The example below: order → the user who owns it → order details → the product in each detail.

```sql
-- full contents of order 1: buyer, products, price, quantity, subtotal
SELECT
    o.id                    AS order_id,
    u.name                  AS customer,
    pr.name                 AS product,
    od.price_at_purchase,
    od.quantity,
    od.price_at_purchase * od.quantity AS subtotal
FROM orders o
JOIN users u          ON u.id = o.user_id          -- the user who owns the order
JOIN order_details od ON od.order_id = o.id        -- the items in the order
JOIN products pr      ON pr.id = od.product_id     -- the product of each item
WHERE o.id = 1;
```

### `LEFT JOIN`

Used when you want to show **every** row from the left table, whether it has a match or not. For example "every merchant with its number of payments, including those with 0".

```sql
-- all merchants, including those without any payment yet
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id, m.name;
```

Key points about `LEFT JOIN`:

- Count with `COUNT(p.id)`, not `COUNT(*)`. A merchant without payments still has one row in the join result (with every `p.*` column NULL). `COUNT(*)` counts that row, so the result is 1, not 0. `COUNT(p.id)` skips NULL, so the result is 0 (chapter 6).
- The "main" table (the one whose rows you all want to show) must be on the **left**, right after `FROM`.

### Conditions in `ON` vs in `WHERE` with `LEFT JOIN`

This is the difference that most often produces wrong results. The two queries below look alike, but give different results:

```sql
-- (A) filter in ON: ALL users still appear, only PAID orders are counted
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'
GROUP BY u.id, u.name;

-- (B) filter in WHERE: users without PAID orders DISAPPEAR from the result
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.status = 'PAID'
GROUP BY u.id, u.name;
```

Why is (B) wrong? Follow the steps:

1. The `LEFT JOIN` runs first. Users without orders still show up, with `o.status = NULL`.
2. Then `WHERE o.status = 'PAID'` runs. For those users, `NULL = 'PAID'` is not "true" (chapter 4), so the row is thrown away.
3. As a result, every user without a PAID order disappears. The `LEFT JOIN` ends up the same as an `INNER JOIN`.

```anim
{
  "title": "Query (B): why users without a PAID order disappear",
  "layout": "flow",
  "nodes": [
    {"id": "u", "label": "users", "sub": "left table"},
    {"id": "lj", "label": "LEFT JOIN", "sub": "`orders`"},
    {"id": "w", "label": "WHERE", "sub": "`o.status = 'PAID'`"},
    {"id": "r", "label": "result"}
  ],
  "edges": [
    {"from": "u", "to": "lj"},
    {"from": "lj", "to": "w"},
    {"from": "w", "to": "r"}
  ],
  "steps": [
    {"nodes": ["lj"], "edges": ["u>lj"], "token": {"edge": "u>lj", "label": "user, no orders"}, "text": "The `LEFT JOIN` runs first: a user without orders still shows up, with `o.status = NULL`."},
    {"nodes": ["w"], "edges": ["lj>w"], "token": {"edge": "lj>w", "label": "o.status NULL"}, "text": "Then `WHERE o.status = 'PAID'` runs: `NULL = 'PAID'` is not \"true\", so the row is thrown away."},
    {"nodes": ["r"], "edges": ["w>r"], "text": "Every user without a PAID order disappears; the `LEFT JOIN` ends up the same as an `INNER JOIN`."},
    {"nodes": ["lj"], "text": "In (A), `o.status = 'PAID'` is in `ON`, so it only decides the match; the user still shows up with `paid_orders = 0`."}
  ]
}
```

In (A), the condition `o.status = 'PAID'` helps decide the **match** during the join, rather than filtering the final result. Users without a PAID order still show up, they just have no match (so `paid_orders = 0`).

Rule of thumb: **conditions on the right table go in `ON`**, conditions on the left table go in `WHERE`.

### Anti-join: rows without a match

An anti-join finds rows that have **no** match. For example "customers who have never paid".

How: `LEFT JOIN`, then keep only rows where the right-hand column is `NULL`. A row with `p.id` NULL definitely has no match, because `p.id` is a primary key that cannot be NULL when a match exists.

```sql
-- customers who have never paid
SELECT c.*
FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;    -- keep only those with no matching payment
```

Another way, with `NOT EXISTS`, is in chapter 9.

### `CROSS JOIN` (rarely used)

Pairs **every** left row with **every** right row, with no condition. With 3 sizes and 4 colors, the result is 3 × 4 = 12 rows.

```sql
-- every size × color combination
SELECT s.name AS size, c.name AS color FROM sizes s CROSS JOIN colors c;
```

### Self join

A self join joins a table with **itself**. For example an `employees` table whose `manager_id` column points to another employee in the same table. Because the table is used twice, aliases are required so MySQL knows which one is the "employee" (`e`) and which is the "manager" (`m`).

```sql
-- employees and their managers
SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON m.id = e.manager_id;
```

`LEFT JOIN` is used so employees without a manager (such as the director) still show up, with `manager` set to NULL.

### `USING`

A short way to write `ON` when the connecting column has exactly the same name in both tables:

```sql
-- join orders with their details through the order_id column
SELECT * FROM orders JOIN order_details USING (order_id); -- same as ON orders.order_id = order_details.order_id
```

## Table design patterns from case studies

This section has a few patterns that come up often when designing tables for real applications.

### Notifications for one user or all users

The case: there are personal notifications (for one user) and general ones like promos (for all users). The solution is a single table. If `user_id` is set, the notification is for that user. If `user_id` is NULL, it is for everyone.

```sql
-- notifications for eko, newest first (user_id NULL = for all users)
SELECT n.*
FROM notification n
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)
ORDER BY n.create_at DESC;
```

The "read" status is stored per user in a separate table. The reason: one general notification is read by many users, so a single `is_read` column in the `notification` table cannot work.

```sql
-- record which user has read which notification
CREATE TABLE notification_read (
    notification_id INT NOT NULL,
    user_id         VARCHAR(100) NOT NULL,
    read_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (notification_id, user_id)    -- one read record per user
);

-- number of notifications eko has NOT read yet
SELECT COUNT(*)
FROM notification n
LEFT JOIN notification_read r
       ON r.notification_id = n.id AND r.user_id = 'eko'   -- user filter in ON
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)
  AND r.notification_id IS NULL;    -- no read record = not read yet
```

The last query is an anti-join: a notification with no matching row in eko's `notification_read` means eko has not read it.

The `r.user_id = 'eko'` filter **must** be in `ON`. If it is put in `WHERE` as `(r.user_id = 'eko' OR r.user_id IS NULL)`, there is a case that goes wrong: a general notification already read by **another** user (say budi) gets matched with budi's row. That row matches neither `r.user_id = 'eko'` nor `r.user_id IS NULL`, so it is thrown away. As a result, that notification disappears from eko's list, even though eko has not read it.

### Multiple languages

The case: category names and descriptions must be available in several languages.

```sql
-- category data that does not depend on language
CREATE TABLE categories (
    id       VARCHAR(100) PRIMARY KEY,
    position INT NOT NULL
);

-- category text, one row per language
CREATE TABLE category_translations (
    category_id VARCHAR(100) NOT NULL,
    language    VARCHAR(10)  NOT NULL,   -- language code, e.g. 'id_ID', 'en_US'
    name        VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    PRIMARY KEY (category_id, language),    -- one translation per language
    FOREIGN KEY (category_id) REFERENCES categories (id)
);

-- list categories in Indonesian, in display order
SELECT c.id, t.name, t.description
FROM categories c
JOIN category_translations t ON t.category_id = c.id AND t.language = 'id_ID'
ORDER BY c.position;
```

How to split it:

- Data that does **not** depend on language (order, price, status) goes in the main table.
- Translated text goes in a `*_translations` table, one row per language, with the primary key `(id, language)`.

When reading, join to the translations table and choose the language in `ON`.

### Order history: store a snapshot

The case: product prices and names can change after an order is created. If the order only stores `product_id`, old order history will show the **new** price, which is wrong.

```sql
-- order details that also store the name and price at purchase time
CREATE TABLE order_details (
    order_id          INT NOT NULL,
    product_id        INT NOT NULL,
    product_name      VARCHAR(250) NOT NULL,   -- copy taken when the order is created
    price_at_purchase DECIMAL(12,2) NOT NULL,  -- price when the order is created
    quantity          INT NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
```

The solution is to copy the values **at the time of the transaction** into the order table (called a **snapshot**, like a photo taken at one moment). This is an example of deliberate **denormalization**, storing the same data in two places. It is usually avoided, but here it is needed because historical data must not change along with the source.

## Normalization (briefly)

**Normalization** is a set of rules for designing tables so data is not duplicated. Duplicated data is dangerous because it can get out of sync. For example, a user's email is stored in `users` and also in `orders`. When the user changes their email, one place is updated and the other is forgotten.

| Form | Rule | Example violation |
| --- | --- | --- |
| 1NF | one value per cell, no repeating columns | a column `phones = '0811,0812'` or `phone1, phone2, phone3` |
| 2NF | columns depend on the **whole** primary key | `order_details(order_id, product_id, product_category)`: the category depends only on the product, not on the order |
| 3NF | columns do not depend on other non-key columns | `orders(user_id, user_email)`: the email depends on the user, not on the order |

In short: store each fact **in one place only**. Denormalization (like the order snapshot) can be done on purpose for history or performance.
