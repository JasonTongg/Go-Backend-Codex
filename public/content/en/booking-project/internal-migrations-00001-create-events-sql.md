**What it is for:** creates the `events` table: one row = one event with a ticket price and the number of tickets on sale (`quota`). This is the first migration file: goose runs it once, then records it in the `goose_db_version` table so it doesn't run again.

- `-- +goose Up`: the SQL that applies the change. `-- +goose Down`: the SQL that undoes it.
- `BIGSERIAL PRIMARY KEY`: the id is filled automatically with 1, 2, 3, and so on. `TIMESTAMPTZ` stores a time together with its time zone.
- `price BIGINT`: the price in rupiah as a whole number, so there's no rounding like with decimal numbers.
- The `sold` and `version` columns and the `CHECK` rule aren't here yet. A file that has already run is never changed, so each of them is added by a new file: `00002`, `00003`, and `00004`.

Real result when the server starts for the first time (step 3): `migrate: OK    up 00001_create_events.sql (13.09ms)`.

**In the slides:** created in step 3 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
```
