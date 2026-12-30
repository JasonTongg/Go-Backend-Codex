**What it is for:** creates the `users` table for accounts that can register and log in, then gives every booking an owner (`bookings.user_id`).

- `email ... UNIQUE`: the database rejects two accounts with the same email. [repository/user.go](#booking-project--internal-repository-user-go) turns this rejection into `model.ErrEmailTaken`, answered with `409 email_taken`.
- `password_hash`: only the bcrypt hash is stored, never the password itself.
- `bookings.user_id` may be `NULL`, for old bookings made before login existed. That's why `UserID` in [model/booking.go](#booking-project--internal-model-booking-go) is a pointer.
- `Down` runs in reverse: the `user_id` column is dropped first (it points at `users`), then the `users` table.
- The `role` column isn't here yet. It is added by `00012`.

Real result in step 20: registering `budi@example.com` a second time got `409` `{"error":{"code":"email_taken",...}}`, and the next user got id 3, not 2: an `INSERT` rejected by UNIQUE still uses up a number from `BIGSERIAL`.

**In the slides:** created in step 20 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- booking owner; NULL for old bookings made before login existed
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
DROP TABLE users;
```
