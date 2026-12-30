-- +goose Up
-- last line of defense: status may only be one of this list
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
