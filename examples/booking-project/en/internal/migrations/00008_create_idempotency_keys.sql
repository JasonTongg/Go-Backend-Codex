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
