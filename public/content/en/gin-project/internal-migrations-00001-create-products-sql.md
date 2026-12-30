**What it is for:** creates the `products` table. This is the first migration file: goose runs it once, when the server starts for the first time, then records it in the `goose_db_version` table so it never runs again.

- `-- +goose Up`: the SQL that makes the change. `-- +goose Down`: the SQL that undoes it.
- `BIGSERIAL PRIMARY KEY`: the id is filled automatically with 1, 2, 3, and so on.
- `CHECK (price > 0)`: the database itself also refuses a zero or negative price, even if some code forgets to check.
- A file that has already run is never changed again. Later changes always come as a new file with a higher number, like `00002` and `00005` for this table.

Real result when the server started for the first time on an empty database: `migrate: OK    up 00001_create_products.sql (6.2ms)`. On a restart there is no `migrate:` line any more, because this file is already recorded.

**In the slides:** created in step 10, replacing the `AutoMigrate` of step 9 ([Online Shop API: From Zero](#dari-nol--slides)).

```sql
-- +goose Up
CREATE TABLE products (
    id    BIGSERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    price BIGINT NOT NULL CHECK (price > 0)
);

-- +goose Down
DROP TABLE products;
```
