**What it is for:** adds the `image_url` column to the `products` table: the product's image address, for example `/uploads/ca52c431b0b14400.png`. It is filled through `POST /products/:id/image`.

- `NOT NULL DEFAULT ''`: a product without an image holds empty text, not `NULL`, so the Go struct can simply use a `string`. The `ImageURL` field in `model/product.go` has `omitempty`, so a product without an image doesn't send `image_url` at all.
- The shape of `Product` changed, which is why the cache key in `service/product.go` went from `v1` to `toko:product:v2:<id>`: the old cache entries (without `image_url`) are no longer read.

Real result: `migrate: OK    up 00005_add_product_image.sql (15.46ms)`.

**In the slides:** created in step 42 ([Online Shop API: From Zero](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT '';

-- +goose Down
ALTER TABLE products DROP COLUMN image_url;
```
