**What it is for:** adds the `role` column to the `users` table: `customer` (a normal buyer) or `admin`. Only admins may add, change, and delete products, and upload images.

- `DEFAULT 'customer'`: old users and every new user automatically become normal buyers. There is no way to become an admin through the API.
- `CHECK (role IN ('customer', 'admin'))`: any other value is refused by the database. Real result when trying `superadmin`: `new row for relation "users" violates check constraint "users_role_check"`.
- The first admin is made directly in the database, for example `UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';`. Then that user logs in again, so the new token carries the `admin` role.

**In the slides:** created in step 33 ([Online Shop API: From Zero](#dari-nol--slides)).

```sql
-- +goose Up
ALTER TABLE users
    ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'customer'
    CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```
