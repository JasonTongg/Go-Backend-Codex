**What it is for:** one booking may have only **one** payment that is in progress (`pending`) or has succeeded (`succeeded`). This closes the two-tab case: each tab makes its own `Idempotency-Key`, so the key alone can't stop a second payment.

- **Partial unique index**: a UNIQUE rule that only applies to some rows (`WHERE status IN ('pending', 'succeeded')`). `failed` payments don't count, so a buyer can still try again after a failure.
- The first part cleans up old data first: the index can't be created while some data breaks it (the lesson from `00004`). For each booking, the active payment with the lowest id is kept, the rest are marked `refund_needed`.
- A second payment is rejected with `gorm.ErrDuplicatedKey`, then [repository/payment.go](#booking-project--internal-repository-payment-go) answers it with `ErrPaymentExists` (`409 payment_exists`). The transaction rolls back, so the key used is cancelled too.
- `Down` only drops the index. Statuses already changed to `refund_needed` aren't restored, because their original status wasn't recorded.

Real result in step 23: at start, payment 3 of booking 2 (the double from step 16) became `refund_needed`. Then for booking 14, the second tab (key `tab-b`) got `409 payment_exists`. After the first payment `failed`, `tab-b` was tried again and succeeded.

See [Constraints, Indexes & Full-Text Search](#postgresql--constraint-index).

**In the slides:** created in step 23 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- old data: if a booking has more than one active payment, the first one is kept,
-- the rest are marked refund_needed (the money must be returned)
UPDATE payments p
SET status = 'refund_needed'
WHERE p.status IN ('pending', 'succeeded')
  AND EXISTS (
    SELECT 1 FROM payments q
    WHERE q.booking_id = p.booking_id AND q.status IN ('pending', 'succeeded') AND q.id < p.id
  );

-- a booking may have only one payment that is in progress or has succeeded
CREATE UNIQUE INDEX payments_one_active_per_booking
    ON payments (booking_id) WHERE status IN ('pending', 'succeeded');

-- +goose Down
DROP INDEX payments_one_active_per_booking;
```
