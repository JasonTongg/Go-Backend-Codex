The basic part of this chapter is **exactly the same** as in MySQL (see MySQL chapter 8):

- the relationship concepts: one-to-one, one-to-many, many-to-many
- the kinds of joins
- the gotcha of putting a condition in `ON` vs `WHERE` when using `LEFT JOIN`

So this chapter only sums up the syntax, plus table design patterns from case studies. PostgreSQL's extra features for relations and joins are covered in chapter 16 (PostgreSQL-Only Features):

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
