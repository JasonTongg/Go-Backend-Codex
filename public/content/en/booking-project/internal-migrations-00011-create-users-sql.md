**What it is for:** creates the `users` table for accounts that can register and log in.

- `email ... UNIQUE`: the database rejects two accounts with the same email. [repository/user.go](#booking-project--internal-repository-user-go) turns this rejection into `model.ErrEmailTaken`, answered with `409 email_taken`.
- `password_hash`: only the bcrypt hash is stored, never the password itself.
- Bookings have no owner here yet. The `bookings.user_id` column is added by `00012`, and the `role` column by `00013`.

Real result in step 24: registering `Budi@Example.com` (budi's email in capitals) got `409` `{"error":{"code":"email_taken","message":"email is already registered"}}`, and the next user (ani) got id 3, not 2: an `INSERT` rejected by UNIQUE still uses up a number from `BIGSERIAL`.

**In the slides:** created in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```
