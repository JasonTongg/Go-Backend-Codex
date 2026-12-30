**Kegunaan:** membuat tabel `events`: satu baris = satu acara dengan harga tiket dan jumlah tiket yang dijual (`quota`). Ini file migration pertama: goose menjalankannya sekali, lalu mencatatnya di tabel `goose_db_version` supaya tidak dijalankan lagi.

- `-- +goose Up`: SQL untuk menjalankan perubahan. `-- +goose Down`: SQL untuk membatalkannya lagi.
- `BIGSERIAL PRIMARY KEY`: id diisi otomatis 1, 2, 3, dan seterusnya. `TIMESTAMPTZ` menyimpan waktu beserta zona waktunya.
- `price BIGINT`: harga dalam rupiah sebagai bilangan bulat, jadi tidak ada pembulatan seperti di angka desimal.
- Kolom `sold`, `version`, dan aturan `CHECK` belum ada di sini. File yang sudah pernah jalan tidak diubah lagi, jadi semuanya ditambah file baru: `00002`, `00003`, dan `00004`.

Hasil asli saat server pertama kali start (langkah 3): `migrate: OK    up 00001_create_events.sql (13.09ms)`.

**Di slide:** dibuat di langkah 3 ([API Booking Tiket: Dari Nol](#booking--slides)).

```sql
-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
```
