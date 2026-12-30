**What it is for:** adds the `created_at` and `updated_at` columns to the existing `products` table, without deleting its data. With these two columns we know when a product was created and when it was last changed.

- A new file, not an edit of `00001`: a database that has already run `00001` will never run it again, so an edit there would never arrive.
- `DEFAULT now()`: old rows are filled with the time this migration ran, new rows with the time they are created.
- `TIMESTAMPTZ`: a full time, with its time zone.
- On `Update`, GORM also changes `updated_at`, and the `RETURNING` in `repository/gorm.go` brings the latest value back into the struct.

Real result: `migrate: OK    up 00002_add_product_timestamps.sql (4.23ms)`. Only file `00002` ran, because `00001` was already recorded.

**In the slides:** created in step 11 ([Online Shop API: From Zero](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE products
    ADD COLUMN created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();

-- +goose Down
ALTER TABLE products
    DROP COLUMN created_at,
    DROP COLUMN updated_at;
```
