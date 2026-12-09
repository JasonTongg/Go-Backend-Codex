The basic part of this chapter is **exactly the same** as in MySQL (see MySQL chapter 8):

- the relationship concepts: one-to-one, one-to-many, many-to-many
- the kinds of joins
- the gotcha of putting a condition in `ON` vs `WHERE` when using `LEFT JOIN`

So this chapter only sums up the syntax, then focuses on PostgreSQL's extra features:

- `FULL OUTER JOIN`: take every row from two tables
- `LATERAL`: run a subquery for each row
- arrays as a replacement for a junction table for simple data

## Relationships

The three kinds of relationships, with example tables:

```sql
-- one-to-many: one category has many products
CREATE TABLE products (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES categories (id),   -- each product points to one category
    name        TEXT NOT NULL
);
CREATE INDEX idx_products_category ON products (category_id);   -- FK index, you MUST create this yourself

-- one-to-one: one customer has one wallet
CREATE TABLE wallets (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    -- UNIQUE: a customer cannot have two wallets
    customer_id BIGINT NOT NULL UNIQUE REFERENCES customers (id),
    balance     NUMERIC(15,2) NOT NULL DEFAULT 0 CHECK (balance >= 0)
);

-- many-to-many: a user can like many products, and the reverse
CREATE TABLE user_like_product (
    user_id    BIGINT NOT NULL REFERENCES users (id),
    product_id BIGINT NOT NULL REFERENCES products (id),
    PRIMARY KEY (user_id, product_id)   -- a user + product pair cannot appear twice
);
CREATE INDEX idx_ulp_product ON user_like_product (product_id);  -- the PK already indexes user_id as its leading column
```

- **One-to-many:** one category has many products. Each product stores a `category_id`.
- **One-to-one:** one customer has one wallet. `UNIQUE` on `customer_id` makes sure a customer cannot have two wallets.
- **Many-to-many:** one user can like many products, and one product can be liked by many users. The link is stored in the junction table `user_like_product`.

**Gotcha (unlike MySQL):** PostgreSQL does not create an index for a foreign key automatically. That is why `idx_products_category` in the example **must be created yourself**.

In the junction table, the primary key `(user_id, product_id)` already has an index automatically. That index can be used to search by `user_id` (the first column). But searching by `product_id` (the second column) needs its own index, which is `idx_ulp_product`.

## Joins

Joins are written the same as in MySQL. A summary of common patterns:

```sql
-- show payments together with their merchant name
SELECT p.reference, p.amount, m.name AS merchant
FROM payments p
JOIN merchants m ON m.id = p.merchant_id;

-- all merchants, including those with no payments yet
SELECT m.name, COUNT(p.id) AS total_payment
FROM merchants m
LEFT JOIN payments p ON p.merchant_id = m.id
GROUP BY m.id;

-- filter the right table in ON so the LEFT JOIN does not turn into an INNER JOIN
SELECT u.name, COUNT(o.id) AS paid_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status = 'PAID'
GROUP BY u.id;

-- anti-join: customers who have never paid
SELECT c.* FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE p.id IS NULL;   -- keep only rows with no matching payment

-- USING, CROSS JOIN, self join: same as MySQL
SELECT * FROM order_details JOIN order_items_log USING (order_id);  -- both tables have an order_id column
SELECT s.name, c.name FROM sizes s CROSS JOIN colors c;   -- every size x colour combination
-- self join: each employee with their manager name
SELECT e.name, m.name AS manager FROM employees e LEFT JOIN employees m ON m.id = e.manager_id;
```

What each pattern does:

- **`JOIN`** (inner join): only rows that have a match in both tables.
- **`LEFT JOIN`**: every row from the left table, even without a match. For example, a merchant with no payments still appears with a total of 0.
- **Right-table condition in `ON`:** if `o.status = 'PAID'` goes in `WHERE`, users with no PAID orders disappear from the result, and the `LEFT JOIN` becomes the same as an `INNER JOIN`. Put it in `ON` so every user still appears.
- **Anti-join:** find rows that have **no** match. For example customers who have never paid: `LEFT JOIN`, then take the rows where the right side is NULL.
- **`USING (order_id)`**: short for `ON a.order_id = b.order_id`, when the column has the same name in both tables.
- **`CROSS JOIN`**: every combination. Example: 3 sizes × 4 colours = 12 rows.
- **Self join:** a table joined with itself. Example: employees and their managers are in the same table.

## `FULL OUTER JOIN`

`FULL OUTER JOIN` shows every row from **both** tables. If a row has no match, the columns from the other table are filled with NULL.

- **In MySQL**, this does not exist. You have to build the same result with `LEFT JOIN UNION RIGHT JOIN`.
- **In PostgreSQL**, just write `FULL OUTER JOIN`.

A real example: comparing the stock in the system with the result of a stock count (a physical count in the warehouse). Some products exist only in the system, some are found only during the count, and some are in both but with different numbers.

```sql
-- compare system stock with the stock-take results
SELECT COALESCE(s.product_id, o.product_id) AS product_id,
       s.stock AS recorded_stock,
       o.counted AS counted_stock
FROM system_stock s
FULL OUTER JOIN opname o ON o.product_id = s.product_id   -- take products from both sides, matched or not
WHERE s.stock IS DISTINCT FROM o.counted;   -- only mismatches (including rows that exist on one side only)
```

- `COALESCE(s.product_id, o.product_id)`: take the product id from whichever side is not NULL.
- `WHERE s.stock IS DISTINCT FROM o.counted`: show only the mismatches. This also catches products that exist on only one side, because NULL compared with a number counts as "different" (with a plain `<>`, those rows would be missed).

## `LATERAL`: a subquery per row

A common problem: "get the 3 biggest payments for **each** merchant". `GROUP BY` cannot do this, because `GROUP BY` only gives one row per group.

`LATERAL` solves it. Normally a subquery in `FROM` cannot use columns from other tables in the same query. With `LATERAL`, the subquery may use columns from the tables to its left. It works like a loop: "for each merchant, run this query".

```sql
-- the 3 largest payments for EACH merchant
SELECT m.name, top.reference, top.amount
FROM merchants m
CROSS JOIN LATERAL (   -- run this subquery for every merchant
    SELECT p.reference, p.amount
    FROM payments p
    WHERE p.merchant_id = m.id   -- use the merchant from the outer row
    ORDER BY p.amount DESC
    LIMIT 3   -- keep only the top 3
) AS top;

-- LEFT JOIN LATERAL ... ON true: merchants without payments still appear
SELECT m.name, last_p.created_at AS last_payment
FROM merchants m
LEFT JOIN LATERAL (   -- get each merchant's latest payment time
    SELECT created_at FROM payments p
    WHERE p.merchant_id = m.id
    ORDER BY created_at DESC LIMIT 1
) last_p ON true;   -- no extra join condition
```

How to read the first example:

1. Take each merchant `m`.
2. For that merchant, run the subquery: payments belonging to `m.id`, sorted from largest, take 3.
3. Combine the results.

Two versions:

- **`CROSS JOIN LATERAL`**: merchants with no payments **do not appear**.
- **`LEFT JOIN LATERAL ... ON true`**: merchants with no payments **still appear**, with NULL values. `ON true` means there is no extra join condition, because the condition is already inside the subquery.

With an index on `payments (merchant_id, amount DESC)`, this `LATERAL` + `LIMIT` pattern is very fast for "top-N per group". For each merchant, the database only reads the first few rows of the index.

MySQL 8.0.14+ also supports `LATERAL`, but in PostgreSQL this pattern is used much more often.

## Arrays as an alternative to a junction table

For simple data like product tags ("promo", "pedas", "baru"), creating a junction table feels like too much. PostgreSQL can store an **array** (a list of values) directly in one column:

```sql
ALTER TABLE products ADD COLUMN tags TEXT[] NOT NULL DEFAULT '{}';   -- add a tag list column, empty at first

UPDATE products SET tags = ARRAY['promo', 'pedas'] WHERE id = 5;       -- set the tags of product 5
UPDATE products SET tags = array_append(tags, 'baru') WHERE id = 5;    -- add the tag 'baru'
UPDATE products SET tags = array_remove(tags, 'promo') WHERE id = 5;   -- remove the tag 'promo'

SELECT * FROM products WHERE 'promo' = ANY(tags);        -- has the promo tag
SELECT * FROM products WHERE tags @> ARRAY['promo','pedas'];  -- has ALL of these tags
SELECT * FROM products WHERE tags && ARRAY['promo','baru'];   -- has ANY of them

CREATE INDEX idx_products_tags ON products USING gin (tags);  -- speeds up @> and && searches

-- split an array into rows
SELECT id, unnest(tags) AS tag FROM products;   -- one row per tag
-- count products per tag
SELECT tag, COUNT(*) FROM products, unnest(tags) AS tag GROUP BY tag;
```

Explanation:

- `TEXT[]`: a column holding a list of texts. `'{}'` is an empty array.
- `array_append` / `array_remove`: add / remove one tag.
- `'promo' = ANY(tags)`: products that have the `promo` tag.
- `tags @> ARRAY[...]`: products that have **all** the listed tags (`@>` means "contains").
- `tags && ARRAY[...]`: products that have **any** of the listed tags (`&&` means "has something in common").
- The GIN index makes searches with `@>` and `&&` fast.
- `unnest(tags)`: splits the array into rows, one row per tag. Useful for counting how many products have each tag.

**When to use an array, when to use a junction table:**

| Use an array | Use a junction table |
| --- | --- |
| simple values with no extra data (tags, roles) | the relationship has its own data (`price_at_purchase`, `created_at`) |
| no foreign key needed | needs an FK to another table |
| always read together with the parent row | often searched from the other direction |

**Gotchas:**

- Array items cannot have a foreign key. So the database cannot make sure the tags are valid.
- Array positions in PostgreSQL start at **1**, not 0. The first item is `tags[1]`.

## Design patterns from the case studies

The patterns from the case studies in the MySQL notes work the same in PostgreSQL:

- **Notifications:** for a specific user, or `user_id IS NULL` for every user.
- **Translation tables:** for multilingual text.
- **Price snapshots:** the price at purchase time is stored in the order history, so it does not change when the product price changes.

There are small differences in how they are written:

```sql
-- eko's unread notifications, using NOT EXISTS
SELECT n.*
FROM notification n
WHERE (n.user_id = 'eko' OR n.user_id IS NULL)   -- notifications for eko or for all users
  AND NOT EXISTS (   -- that eko has not marked as read yet
      SELECT 1 FROM notification_read r
      WHERE r.notification_id = n.id AND r.user_id = 'eko'
  )
ORDER BY n.created_at DESC;

-- translations: the table name CategoriesTranslations without quotes automatically becomes categoriestranslations.
-- Make snake_case a habit: category_translations
-- category names in id_ID, sorted by position
SELECT c.id, t.name
FROM categories c
JOIN category_translations t ON t.category_id = c.id AND t.language = 'id_ID'
ORDER BY c.position;
```

- **Unread notifications:** use `NOT EXISTS`, meaning "take the notifications that have **no** read record by `eko`".
- **Table names:** `CategoriesTranslations` without quotes automatically becomes `categoriestranslations` (all lowercase, hard to read). Make a habit of `snake_case`: `category_translations`.

**Gotcha:** text comparison in PostgreSQL is case-sensitive.

- `t.language = 'id_id'` does **not** match the data `'id_ID'`.
- Foreign keys work the same way. If the parent table holds `'food'`, an insert with the value `'FOOD'` is rejected by the FK.
