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
