**Kegunaan:** memberi setiap booking pemilik: kolom `bookings.user_id` yang menunjuk ke `users`.

- `REFERENCES users (id)`: `user_id` hanya bisa berisi id user yang benar-benar ada.
- Kolomnya boleh `NULL`, untuk booking lama yang dibuat sebelum ada login. Karena itu `UserID` di [model/booking.go](#booking-project--internal-model-booking-go) berupa pointer. Booking tanpa pemilik tidak bisa dibuka siapa pun lewat API (lihat [service/booking.go](#booking-project--internal-service-booking-go)).
- `Down` cukup menghapus kolomnya.

Hasil asli di langkah 25: saat start, log menulis `migrate: OK    up 00012_add_booking_owner.sql (3.62ms)`, dan empat booking yang dibuat sebelumnya punya `user_id` kosong (`NULL`). Booking baru dari budi tersimpan dengan `"user_id":1`.

**Di slide:** dibuat di langkah 25 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
-- pemilik booking; NULL untuk booking lama yang dibuat sebelum ada login
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
```
