**What it is for:** creates the `payments` table: one row = one payment for one booking.

- `REFERENCES bookings (id)`: a payment can only be for a booking that exists.
- `amount BIGINT`: the total in rupiah (ticket price x number of seats). The server computes it from the database, never from the request.
- `status TEXT`: `pending`, `succeeded`, `failed`, or `refund_needed`. The database only guards this list from `00009`.
- `booking_id` is deliberately not `UNIQUE`: one booking may have several payments, for example the first one `failed` and then the buyer tries again. The "only one active" rule is added in `00010`.

The real result in step 16 shows why this table alone isn't enough: the "Pay" button is pressed twice, and the table holds two `succeeded` rows for booking 2 (payments 2 and 3). That is fixed with `Idempotency-Key` in `00008`.

**In the slides:** created in step 16 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE payments (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    amount     BIGINT      NOT NULL,
    status     TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE payments;
```
