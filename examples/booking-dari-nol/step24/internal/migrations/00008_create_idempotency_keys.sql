-- +goose Up
-- satu baris = satu Idempotency-Key yang pernah dipakai, dan pembayaran yang dibuatnya
CREATE TABLE idempotency_keys (
    key        TEXT PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    payment_id BIGINT      REFERENCES payments (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE idempotency_keys;
