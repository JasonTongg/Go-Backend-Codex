**What it is for:** creates the `users` table for accounts that can register and log in.

- `email ... UNIQUE`: the database refuses two accounts with the same email. `repository/user.go` turns this refusal into `model.ErrEmailTaken`, then `AuthService` answers 409 `email_taken`.
- `password_hash TEXT`: only the bcrypt hash is stored, never the real password.
- There is no `role` column here yet. It is added by file `00004`.

Real result: `migrate: OK    up 00003_create_users.sql (46.74ms)`.

**In the slides:** created in step 29 ([Online Shop API: From Zero](#dari-nol--slides)).

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```
