**Kegunaan:** menambah kolom `version` di `events`, untuk menolak perubahan event yang dibuat dari data basi (**optimistic locking**).

- `DEFAULT 1`: event yang sudah ada mulai dari versi 1.
- `Update` di [repository/event.go](#booking-project--internal-repository-event-go) hanya mengubah baris kalau `version` masih sama dengan yang dikirim client, lalu menaikkannya dengan `version + 1`. Kalau sudah berubah, jawabannya `409 version_conflict` dan client harus membaca ulang.
- Kolom ini hanya dipakai untuk **mengedit event**, tidak untuk memesan tiket. Saat banyak orang memesan, setiap booking yang berhasil mengubah versi, dan semua yang lain ditolak.

Hasil asli di langkah 8: admin B mengirim `PUT /events/1` dengan `"version":1` setelah admin A menyimpan, dan mendapat `409` `{"error":{"code":"version_conflict",...}}`. Percobaan `try-optimistic` (booking dengan version): dari 100 request bersamaan untuk kuota 50, hanya 10 yang berhasil, padahal masih ada 40 kursi.

**Di slide:** dibuat di langkah 8 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- +goose Down
ALTER TABLE events DROP COLUMN version;
```
