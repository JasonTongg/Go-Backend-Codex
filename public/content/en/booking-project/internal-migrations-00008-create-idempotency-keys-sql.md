**What it is for:** records every `Idempotency-Key` header ever used, together with the payment it created. A repeated click or retry with the same key gets a copy of the first answer, not a new payment.

- `key TEXT PRIMARY KEY`: a key can only be stored once. If two transactions insert the same key at the same time, PostgreSQL makes the second one **wait** until the first finishes. This is what protects against a double click.
- `payment_id` may be `NULL`: in [repository/payment.go](#booking-project--internal-repository-payment-go), the key is stored first, then the payment, then `payment_id` is filled in. All three happen in one transaction, so no key is ever left without a payment.
- `booking_id`: one key is for one booking only. A key reused for another booking gets `422 idempotency_key_reused`.

Real result in step 16: two simultaneous clicks with the key `7f3a9c1e-klik` both got payment number 4. This table holds one row: `7f3a9c1e-klik | 3 | 4` (key, booking, payment).

See [service/payment.go](#booking-project--internal-service-payment-go) for the flow.

**In the slides:** created in step 16 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- one row = one Idempotency-Key that was used, and the payment it created
CREATE TABLE idempotency_keys (
    key        TEXT PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    payment_id BIGINT      REFERENCES payments (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE idempotency_keys;
```
