-- +goose Up
-- old bookings (made before holds existed) count as already paid
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- new bookings start as pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- payment deadline; NULL for old bookings
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
