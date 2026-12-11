The basic part of this chapter is **exactly the same** as in MySQL (see MySQL chapter 8):

- the relationship concepts: one-to-one, one-to-many, many-to-many
- the kinds of joins
- the gotcha of putting a condition in `ON` vs `WHERE` when using `LEFT JOIN`

So this chapter only sums up the syntax, plus table design patterns from case studies. PostgreSQL's extra features for relations and joins are covered in chapter 16 (PostgreSQL-Only Features):

- `FULL OUTER JOIN`: take every row from two tables
- `LATERAL`: run a subquery for each row
- arrays as a replacement for a junction table for simple data

## Relationships

The basics are the same as in MySQL. Read it in [MySQL chapter 8, Relations, Joins & Table Design](#mysql--relasi-join), section *Types of relationships*.

What is different in PostgreSQL:

- **How the tables are written:** the id uses `GENERATED ALWAYS AS IDENTITY` (not `AUTO_INCREMENT`), and an FK can be written right on the column line with `REFERENCES`.
- **PostgreSQL does not create an index for a foreign key automatically.** In MySQL, this index is created automatically. In PostgreSQL, you **must create it yourself**, like `idx_products_category` below.
- **An index for the second column of a junction table.** The primary key `(user_id, product_id)` already has an index automatically. That index can be used to search by `user_id` (the first column), but not by `product_id` (the second column). So create your own index for `product_id`, which is `idx_ulp_product`.

```sql
-- one-to-many: one category has many products
CREATE TABLE products (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_id BIGINT NOT NULL REFERENCES categories (id),   -- each product points to one category
    name        TEXT NOT NULL
);
CREATE INDEX idx_products_category ON products (category_id);   -- FK index, you MUST create this yourself

-- many-to-many: a user can like many products, and the reverse
CREATE TABLE user_like_product (
    user_id    BIGINT NOT NULL REFERENCES users (id),
    product_id BIGINT NOT NULL REFERENCES products (id),
    PRIMARY KEY (user_id, product_id)   -- a user + product pair cannot appear twice
);
CREATE INDEX idx_ulp_product ON user_like_product (product_id);  -- the PK already indexes user_id as its leading column
```

## Joins

Same as in MySQL. Read it in [MySQL chapter 8, Relations, Joins & Table Design](#mysql--relasi-join), section *Types of `JOIN`*.

## Design patterns from the case studies

The basics are the same as in MySQL. Read it in [MySQL chapter 8, Relations, Joins & Table Design](#mysql--relasi-join), section *Table design patterns from case studies*.

What is different in PostgreSQL:

- **Names without quotes automatically become lowercase.** The table name `CategoriesTranslations` becomes `categoriestranslations`, which is hard to read. Make a habit of `snake_case`: `category_translations`.
- **Text comparison is case-sensitive.** `t.language = 'id_id'` does **not** match the data `'id_ID'`.
- **Foreign keys are case-sensitive too.** If the parent table holds `'food'`, an insert with the value `'FOOD'` is rejected by the FK.
