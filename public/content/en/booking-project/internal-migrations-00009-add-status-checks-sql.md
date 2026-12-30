**What it is for:** limits the values of the `status` column in `bookings` and `payments` with a **CHECK constraint**. A misspelled or unknown status is rejected by the database, wherever it comes from.

- The lists must match the constants in [model/booking.go](#booking-project--internal-model-booking-go) (`StatusPending`, ...) and [model/payment.go](#booking-project--internal-model-payment-go) (`PaymentPending`, ...).
- Adding a new status later means two changes: the constant in Go, and a new migration that replaces this constraint.
- CHECK only guards the **names** of statuses. Which moves are allowed (for example `paid` may not become `cancelled`) is guarded by `CanMove` and `CanMovePayment` in Go.
- `Down` drops both constraints in reverse order.

Real result in step 18: from `psql`, `UPDATE bookings SET status = 'refunded' WHERE id = 10;` was rejected with `violates check constraint "bookings_status_check"`.

**In the slides:** created in step 18 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- last line of defense: status may only be one of this list
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
```
