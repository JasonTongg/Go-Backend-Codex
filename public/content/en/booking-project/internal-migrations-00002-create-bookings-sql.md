**What it is for:** adds the `sold` column (tickets already booked) to the `events` table, and creates the `bookings` table: one row = one order.

- `sold ... DEFAULT 0`: existing events start at 0 automatically. A `NOT NULL` column without a `DEFAULT` can't be added to a table that already has rows.
- `REFERENCES events (id)` is a **foreign key**: a booking can only point at an event that really exists.
- `created_at ... DEFAULT now()`: the database fills in the time.
- The `sold` column is what everyone fights over when many people book at once. Now [repository/booking.go](#booking-project--internal-repository-booking-go) increases it with a single `UPDATE ... WHERE sold + ? <= quota`, so checking and adding happen in one statement.
- `Down` runs in reverse: the `bookings` table is dropped first, then the `sold` column.

Real result in step 5, before transactions: 100 simultaneous requests for an event with a quota of 10 all got `201`, and the database held 100 bookings with `sold` at only `2`. The table is fine; the code that read and then wrote `sold` was wrong, and that is fixed in steps 6 and 7.

**In the slides:** created in step 5 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0;

CREATE TABLE bookings (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT      NOT NULL REFERENCES events (id),
    quantity   INTEGER     NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE bookings;
ALTER TABLE events DROP COLUMN sold;
```
