**Kegunaan:** satu booking hanya boleh punya **satu** pembayaran yang sedang berjalan (`pending`) atau sudah berhasil (`succeeded`). Ini menutup kasus dua tab: setiap tab membuat `Idempotency-Key` sendiri, jadi key saja tidak bisa mencegah pembayaran kedua.

- **Partial unique index**: aturan UNIQUE yang hanya berlaku untuk sebagian baris (`WHERE status IN ('pending', 'succeeded')`). Pembayaran `failed` tidak dihitung, jadi pembeli tetap bisa mencoba lagi setelah gagal.
- Bagian pertama membereskan data lama dulu: index tidak bisa dibuat selama ada data yang melanggarnya (pelajaran dari `00004`). Untuk setiap booking, pembayaran aktif dengan id terkecil dibiarkan, sisanya ditandai `refund_needed`.
- Pembayaran kedua ditolak dengan `gorm.ErrDuplicatedKey`, lalu [repository/payment.go](#booking-project--internal-repository-payment-go) menjawabnya `ErrPaymentExists` (`409 payment_exists`). Transaksinya ROLLBACK, jadi key yang dipakai juga ikut batal.
- `Down` hanya menghapus index. Status yang sudah diubah menjadi `refund_needed` tidak dikembalikan, karena tidak tercatat status aslinya.

Hasil asli di langkah 19: saat start, pembayaran 3 milik booking 2 (dobel dari langkah 15) berubah menjadi `refund_needed`. Lalu untuk booking 14, tab kedua (key `tab-b`) mendapat `409 payment_exists`. Setelah pembayaran pertama `failed`, `tab-b` dicoba lagi dan berhasil.

Lihat [Constraint, Index & Fulltext](#postgresql--constraint-index).

**Di slide:** dibuat di langkah 19 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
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
```
