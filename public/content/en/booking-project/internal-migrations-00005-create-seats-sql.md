**What it is for:** creates the `seats` table: one row = one numbered seat that has been booked. This table makes sure a seat is never sold twice.

- `UNIQUE (event_id, seat_no)`: PostgreSQL rejects a second row with the same event and seat number. The database keeps this rule, so it holds even when dozens of requests arrive at once.
- GORM turns this rejection (code `23505`) into `gorm.ErrDuplicatedKey`, then [repository/booking.go](#booking-project--internal-repository-booking-go) answers it with `ErrSeatTaken` (409). All seats of one booking are saved in one `INSERT`, so one clashing seat rolls back the whole transaction.
- When a booking becomes `expired` or `cancelled`, its rows here are deleted, so those seat numbers can be booked again.
- `ON DELETE CASCADE`: if the booking is deleted, its seats are deleted with it.
- The seat number range (1 to `quota`) isn't checked here, but in `WHERE ... ? <= quota` when booking.
- The constraint name is written by hand (`seats_event_id_seat_no_key`), so it's easy to spot in error messages.

Real result in step 10: 50 people book seat 12 at once, giving `1 201` and `49 409`, then `GET /events/20/seats` answers `{"event_id":20,"taken":[7,12]}`.

See [Constraints, Indexes & Full-Text Search](#postgresql--constraint-index).

**In the slides:** created in step 10 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- one row = one booked seat
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- a seat in an event may appear only once
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
```
