-- +goose Up
-- booking lama (dibuat sebelum ada hold) dianggap sudah lunas
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- booking baru mulai sebagai pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- batas waktu bayar; NULL untuk booking lama
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
