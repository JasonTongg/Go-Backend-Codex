**Kegunaan:** membuat tabel `payments`: satu baris = satu pembayaran untuk satu booking.

- `REFERENCES bookings (id)`: pembayaran hanya bisa untuk booking yang ada.
- `amount BIGINT`: total dalam rupiah (harga tiket x jumlah kursi). Nilainya dihitung server dari database, tidak pernah diambil dari request.
- `status TEXT`: `pending`, `succeeded`, `failed`, atau `refund_needed`. Daftar ini baru dijaga database di `00009`.
- `booking_id` sengaja tidak `UNIQUE`: satu booking boleh punya beberapa pembayaran, misalnya yang pertama `failed` lalu pembeli mencoba lagi. Aturan "hanya satu yang aktif" ditambah di `00010`.

Hasil asli di langkah 16 menunjukkan kenapa tabel ini saja belum cukup: tombol "Bayar" ditekan dua kali, dan tabelnya berisi dua baris `succeeded` untuk booking 2 (pembayaran 2 dan 3). Itu diperbaiki dengan `Idempotency-Key` di `00008`.

**Di slide:** dibuat di langkah 16 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE payments (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    amount     BIGINT      NOT NULL,
    status     TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE payments;
```
