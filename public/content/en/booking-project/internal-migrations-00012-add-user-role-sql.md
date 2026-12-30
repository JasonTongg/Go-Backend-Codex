**What it is for:** gives every user a `role`: `customer` (buyer) or `admin` (may create and change events).

- `NOT NULL DEFAULT 'customer'`: every existing user, and every new user, becomes a `customer`. There's no way to become admin through the API; admins are made directly in the database.
- `CONSTRAINT users_role_check CHECK (...)` is written in the same `ADD COLUMN` statement: any role other than `customer` and `admin` is rejected by the database.
- `Down` only needs to drop the column; its constraint goes with it.

Real result in step 21: after the migration every user was a `customer`. Budi was made admin in `psql` (`UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'`), but `POST /events` with his old token still got `403`: the role is stored in the token, so it only takes effect after he logs in again.

**In the slides:** created in step 21 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
    CONSTRAINT users_role_check CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```
