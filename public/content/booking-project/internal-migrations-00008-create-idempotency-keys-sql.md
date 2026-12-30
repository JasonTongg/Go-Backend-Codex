**Kegunaan:** mencatat setiap header `Idempotency-Key` yang pernah dipakai, beserta pembayaran yang dibuatnya. Klik ulang atau retry dengan key yang sama mendapat salinan jawaban pertama, bukan pembayaran baru.

- `key TEXT PRIMARY KEY`: satu key hanya bisa disimpan sekali. Kalau dua transaksi memasukkan key yang sama bersamaan, PostgreSQL membuat yang kedua **menunggu** sampai yang pertama selesai. Inilah yang menjaga dari klik dua kali.
- `payment_id` boleh `NULL`: di [repository/payment.go](#booking-project--internal-repository-payment-go), key disimpan dulu, baru pembayarannya, lalu `payment_id` diisi. Ketiganya dalam satu transaksi, jadi tidak ada key tanpa pembayaran yang tertinggal.
- `booking_id`: satu key hanya untuk satu booking. Key yang dipakai lagi untuk booking lain dijawab `422 idempotency_key_reused`.

Hasil asli di langkah 17: dua klik bersamaan dengan key `7f3a9c1e-klik` sama-sama mendapat pembayaran nomor 4. Tabel ini berisi satu baris: `7f3a9c1e-klik | 3 | 4` (key, booking, pembayaran).

Lihat [service/payment.go](#booking-project--internal-service-payment-go) untuk alurnya.

**Di slide:** dibuat di langkah 17 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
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
```
