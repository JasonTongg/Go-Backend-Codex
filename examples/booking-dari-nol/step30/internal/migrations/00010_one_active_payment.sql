-- +goose Up
-- data lama: kalau satu booking punya lebih dari satu pembayaran aktif, yang pertama dibiarkan,
-- sisanya ditandai refund_needed (uangnya harus dikembalikan)
UPDATE payments p
SET status = 'refund_needed'
WHERE p.status IN ('pending', 'succeeded')
  AND EXISTS (
    SELECT 1 FROM payments q
    WHERE q.booking_id = p.booking_id AND q.status IN ('pending', 'succeeded') AND q.id < p.id
  );

-- satu booking hanya boleh punya satu pembayaran yang sedang berjalan atau sudah berhasil
CREATE UNIQUE INDEX payments_one_active_per_booking
    ON payments (booking_id) WHERE status IN ('pending', 'succeeded');

-- +goose Down
DROP INDEX payments_one_active_per_booking;
