**Kegunaan:** aturan "`sold` tidak boleh minus dan tidak boleh melebihi `quota`" ditulis langsung di tabel sebagai **CHECK constraint**. PostgreSQL memeriksanya setiap kali baris ditulis, siapa pun penulisnya: kode kita, kode lain, atau admin lewat `psql`.

- Ini penjaga terakhir. Kode booking sudah mengecek kuota, tapi kode edit event dulu tidak, sehingga admin bisa menurunkan kuota di bawah tiket yang terjual.
- GORM mengubah error PostgreSQL ini (kode `23514`) menjadi `gorm.ErrCheckConstraintViolated`, karena `TranslateError: true`. [repository/event.go](#booking-project--internal-repository-event-go) lalu mengubahnya menjadi `model.ErrQuotaBelowSold`, dijawab `409 quota_below_sold`.
- Constraint diberi nama sendiri (`events_sold_check`) supaya mudah dikenali di pesan error, dan supaya `Down` bisa menghapusnya dengan nama itu.
- PostgreSQL menolak memasang CHECK selama masih ada baris yang melanggarnya. Data rusak harus dibereskan dulu.

Hasil asli di langkah 9: start pertama gagal dengan `migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" of relation "events" is violated by some row (SQLSTATE 23514)`, karena event 18 terjual 10 dari kuota 5. Setelah `UPDATE events SET quota = sold WHERE sold > quota;`, migration berhasil. Lalu dari `psql`, `UPDATE events SET sold = sold + 1 WHERE id = 18;` ditolak dengan `violates check constraint "events_sold_check"`.

**Di slide:** dibuat di langkah 9 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
-- penjaga terakhir: apa pun kodenya, sold tidak boleh minus atau melebihi quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
```
