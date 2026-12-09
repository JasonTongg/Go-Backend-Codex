This chapter covers two things attached to a table:

- **Constraints**: rules that keep data correct. For example an email cannot repeat, an order cannot point to a user that does not exist ("orphan" data), and a payment amount cannot be negative. If some data breaks a rule, MySQL rejects it right away.
- **Indexes**: extra structures that make lookups fast.

## Primary key

A **primary key** is the column (or set of columns) that uniquely identifies each row. Like an ID card number: everyone has one, and no two people share the same number.

```sql
-- single column: an auto-increasing number that identifies the row
id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY

-- composite primary key: the combination of columns must be unique
CREATE TABLE order_details (
    order_id   INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
```

- A table has only one primary key. Its values are unique and cannot be NULL.
- A **composite primary key** is a primary key made of several columns. What must be unique is the **combination**. In the `order_details` example, order 1 may have product 5 and product 7, but there cannot be two rows of (order 1, product 5). It suits junction tables (many-to-many, chapter 8) and order details.
- In InnoDB, table data is **stored in primary key order**. This is called a **clustered index**. As a result, a short, always-increasing primary key (`AUTO_INCREMENT`) makes inserts fast, because new rows just go at the end. A random UUID as the primary key makes inserts slower on large tables, because new rows have to be squeezed in somewhere in the middle.

## `UNIQUE`

`UNIQUE` makes sure values in a column don't repeat. The difference from a primary key: a table can have many `UNIQUE` columns, and they may be NULL. The most common example: a user's email.

```sql
-- a customers table where an email cannot repeat
CREATE TABLE customers (
    id    INT NOT NULL AUTO_INCREMENT,
    email VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY email_unique (email)    -- reject an email that is already registered
);

email VARCHAR(150) NOT NULL UNIQUE              -- short form: UNIQUE right on the column
-- add a unique rule to an existing table
ALTER TABLE customers ADD CONSTRAINT email_unique UNIQUE (email);
-- category names cannot repeat (through a unique index)
CREATE UNIQUE INDEX idx_categories_name_unique ON categories(name);
```

- A `UNIQUE` column can hold many NULLs. The reason: NULL means "unknown", and two unknown things are not considered equal (see chapter 4).
- Unique across several columns: `UNIQUE (user_id, product_id)` means the **combination** is unique. For example one user cannot add the same product to their wishlist twice, but can still add other products.
- `UNIQUE` automatically creates an index too, so lookups by that column are fast.

## `CHECK`

`CHECK` is a free-form rule that every row must satisfy. For example `amount > 0` so there are no zero or negative payments.

```sql
-- reject payments with a zero/negative amount or a negative fee
CREATE TABLE payments (
    amount DECIMAL(15,2) NOT NULL,
    fee    DECIMAL(15,2) NOT NULL DEFAULT 0,
    CONSTRAINT chk_payment_amount CHECK (amount > 0),    -- amount must be more than 0
    CONSTRAINT chk_payment_fee    CHECK (fee >= 0)       -- fee cannot be negative
);

-- add a rule: product price must be at least 1000
ALTER TABLE products ADD CONSTRAINT price_check CHECK (price >= 1000);
ALTER TABLE products DROP CHECK price_check;    -- remove the price_check rule
```

> **Watch the version:** `CHECK` has only really been enforced since **MySQL 8.0.16**. In older versions, you can write `CHECK` but it is **silently ignored**, so bad data still gets in.

## Foreign key

A **foreign key** (FK) is a column that points to a row in another table. A foreign key makes sure a value in the child table actually exists in the parent table.

Example: the `wishlist` table has a `customer_id` column that points to `customers.id`. Here `customers` is the **parent**, `wishlist` is the **child**. With a foreign key, you cannot insert a wishlist for `customer_id = 99` if customer 99 does not exist.

```sql
-- a wishlist can only point to products and customers that really exist
CREATE TABLE wishlist (
    id          INT NOT NULL AUTO_INCREMENT,
    id_product  VARCHAR(10) NOT NULL,
    customer_id INT NOT NULL,
    PRIMARY KEY (id),
    -- id_product must exist in products, customer_id must exist in customers
    CONSTRAINT fk_wishlist_product  FOREIGN KEY (id_product)  REFERENCES products (id),
    CONSTRAINT fk_wishlist_customer FOREIGN KEY (customer_id) REFERENCES customers (id)
) ENGINE = InnoDB;

-- add an FK: deleting/changing a product deletes/changes its wishlists too
ALTER TABLE wishlist
ADD CONSTRAINT fk_wishlist_product FOREIGN KEY (id_product) REFERENCES products (id)
    ON DELETE CASCADE ON UPDATE CASCADE;

-- remove the foreign key (MySQL 8.0.19+: DROP CONSTRAINT also works)
ALTER TABLE wishlist DROP FOREIGN KEY fk_wishlist_product;
```

Requirements for creating a foreign key:

- The FK column type must match the referenced column. For numbers, the size and `UNSIGNED` must be the same: an `INT` referencing a `BIGINT UNSIGNED` causes an error. For text, the charset and collation must be the same, but the length can differ.
- The referenced column must be a primary key or have a unique index.
- MySQL automatically creates an index on the FK column if none exists.
- Only InnoDB supports foreign keys.

### Actions when parent data is deleted or changed

The question is: when a parent row is deleted, what happens to the child rows pointing to it? You decide the answer with `ON DELETE` and `ON UPDATE`.

| Action | When the parent row is deleted/changed | Example use |
| --- | --- | --- |
| `RESTRICT` / `NO ACTION` (default) | **refused** while children still exist | a product that has been purchased cannot be deleted |
| `CASCADE` | children are deleted / changed too | deleting an order → its order details are deleted too |
| `SET NULL` | the FK column in the child becomes NULL (the column must allow NULL) | deleting a payment method → the payment stays, `payment_method_id` becomes NULL |

The three actions written inside a `CREATE TABLE`:

```sql
-- deleting an order deletes its order details too
CONSTRAINT fk_order_details_orders   FOREIGN KEY (order_id)   REFERENCES orders(id)   ON DELETE CASCADE,
-- a product still used in order details cannot be deleted
CONSTRAINT fk_order_details_products FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
-- a merchant that still has payments cannot be deleted (= RESTRICT)
CONSTRAINT fk_payment_merchant FOREIGN KEY (merchant_id) REFERENCES merchants(id) ON DELETE NO ACTION,
-- deleting a payment method sets payment_method_id to NULL
CONSTRAINT fk_payment_method FOREIGN KEY (payment_method_id) REFERENCES payment_methods(id) ON DELETE SET NULL
```

> **Be careful with chained `CASCADE`.** Deleting one user can also delete their orders, then those orders' details, their reviews, and so on, without any warning. For financial data, `RESTRICT` plus soft delete (`deleted_at`, chapter 2) is safer.

Common errors, and what they mean:

```text
Cannot add or update a child row: a foreign key constraint fails   -- the parent id does not exist
Cannot delete or update a parent row: a foreign key constraint fails -- children still exist (RESTRICT)
```

- The first error: you inserted/updated a child with a parent id that does not exist.
- The second error: you deleted/changed a parent that still has children, and the action is `RESTRICT`.

## Indexes

Without an index, MySQL has to read the **whole** table row by row to find what you are looking for. For a table with millions of rows, that is slow.

An **index** is like the index at the back of a book: instead of reading the book from page one, you look up the index and jump straight to the right page. In MySQL, indexes are stored in a structure called a B-Tree (a tree of data that is always kept sorted). Indexes help `WHERE`, `JOIN`, and `ORDER BY`.

The trade-off: every insert/update gets slightly slower (the index has to be updated too), and indexes take disk space.

How to create, list, and drop an index:

```sql
CREATE INDEX idx_orders_status ON orders(status);      -- speed up finding orders by status
ALTER TABLE products ADD INDEX name_index (name);      -- another way: index to find products by name

-- inside CREATE TABLE: index for filtering/sorting by date
INDEX idx_payment_created_at (created_at)

SHOW INDEX FROM orders;                    -- list the indexes on the orders table
DROP INDEX idx_orders_status ON orders;    -- remove an index you no longer need
```

### Composite indexes and the leftmost prefix rule

A **composite index** is one index that holds several columns at once, in a specific order.

```sql
-- one index for filtering by merchant + status + a date range
CREATE INDEX idx_payments_merchant_status_created
ON payments (merchant_id, status, created_at);
```

Think of a phone book sorted by **last name**, then **first name**. Finding "everyone with last name Tan" is easy. Finding "Tan with first name Budi" is also easy. But finding "everyone with first name Budi" gets no help at all, because the book is not sorted by first name. That is the **leftmost prefix** rule: an index can only be used starting from its leftmost column.

An index on `(a, b, c)` can be used for these filters:

| Filter | Index used? |
| --- | --- |
| `a = ?` | yes |
| `a = ? AND b = ?` | yes |
| `a = ? AND b = ? AND c > ?` | yes, fully |
| `a = ? AND c > ?` | partially (only `a`) |
| `b = ?` or `c > ?` alone | **no**, because the leftmost column is not used |
| `a > ? AND b = ?` | `a` only. After a column filtered by a range, the following columns are not used for filtering |

With the example index above `(merchant_id, status, created_at)`: the query `WHERE merchant_id = 1 AND status = 'success' AND created_at > '2026-01-01'` uses the full index. The query `WHERE status = 'success'` alone cannot use this index.

Guideline for column order: columns filtered with `=` go first. Columns filtered with a range (`>`, `<`, `BETWEEN`) or used in `ORDER BY` go last.

### When to create an index

- Columns that often appear in `WHERE`, `JOIN ... ON`, and `ORDER BY`.
- Foreign key columns (created automatically in MySQL).
- **Not needed** for columns that are almost never searched, or for very small tables.
- A single-column index on a column with little variety (for example `status` with only 3 values) rarely helps on its own, because each value matches a huge number of rows. It is more useful as part of a composite index.
- An index on a column that is already the primary key is useless, because the primary key is already an index.

How to confirm an index is really used: `EXPLAIN` (chapter 15).

## Fulltext index

A fulltext index is for searching **words** in long text, such as product names and descriptions. Faster and smarter than `LIKE '%word%'` (which cannot use a normal index, see chapter 4).

```sql
-- create a word-search index on product name and description
ALTER TABLE products ADD FULLTEXT product_search (name, description);

-- natural language: sorted by relevance
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('sayuran' IN NATURAL LANGUAGE MODE);

-- boolean mode: + must be present, - must not be present, * wildcard at the end of a word
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('+mie -bakso' IN BOOLEAN MODE);

-- find words starting with 'ayam' (ayam, ayamnya, ...)
SELECT * FROM products
WHERE MATCH(name, description) AGAINST('ayam*' IN BOOLEAN MODE);

-- show the relevance score
SELECT name, MATCH(name, description) AGAINST('ayam goreng') AS score
FROM products ORDER BY score DESC;
```

Two search modes:

- **Natural language mode**: type words like in a search engine, and results are sorted from most relevant.
- **Boolean mode**: use special signs. `+` = the word must be there, `-` = the word must not be there, `*` at the end of a word = word prefix (`ayam*` matches "ayam", "ayamnya", and so on).

Notes:

- The columns in `MATCH(...)` must exactly match the columns in the fulltext index.
- Words that are too short (InnoDB default: fewer than 3 characters) and English *stopwords* (common words like `the`, `and`, …) are ignored.
- For very complex search (typos, synonyms, Indonesian language), a separate search engine such as Elasticsearch or Meilisearch is usually used.
