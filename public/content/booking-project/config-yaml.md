**Kegunaan:** semua pengaturan yang boleh berbeda di setiap komputer atau server, tanpa mengubah kode: alamat server, database, Redis, lama kursi ditahan, secret, dan batas-batas. [config/config.go](#booking-project--internal-config-config-go) membacanya saat start, dan setiap nilai bisa ditimpa env `APP_...`.

| Bagian | Isi | Dipakai oleh | Ditambah di langkah |
|---|---|---|---|
| `server` | `addr`, `mode` | `server/app.go`, `platform.NewLogger` | 4 (`mode` di 25) |
| `database` | `dsn`, `max_open_conns` | `platform.NewDB` | 4 |
| `booking` | `hold_ttl`, `expire_every` | `service/booking.go`, `worker/expirer.go` | 12, 13 |
| `payment` | `webhook_secret`, `webhook_tolerance` | `handler/payment.go` (cek tanda tangan webhook) | 17 |
| `auth` | `secret`, `token_ttl` | `service/auth.go` | 20 |
| `redis` | `addr` | `platform.NewRedis` | 22 |
| `cache` | `event_ttl` | `service/cache.go` | 22 |
| `rate` | `book_per_minute` | `server/router.go` | 23 |

- Nama env = `APP_` + nama key, dengan titik diganti `_`. Contoh: `booking.hold_ttl` menjadi `APP_BOOKING_HOLD_TTL`. Jadi saat mencoba atau di production, nilai bisa diganti tanpa mengedit file.
- Durasi ditulis sebagai teks (`10m`, `30s`, `5s`). Viper mengubahnya menjadi `time.Duration`.
- Dua secret di file ini hanya **contoh**. File ini masuk git, jadi semua orang bisa membacanya. Server menolak jalan selama secret masih contoh ini. Secret asli diisi lewat `APP_PAYMENT_WEBHOOK_SECRET` dan `APP_AUTH_SECRET`, misalnya dibuat dengan `openssl rand -hex 32`.
- `event_ttl: 5s` sengaja pendek, karena `sold` berubah setiap ada booking. Cache hanya untuk menampilkan; keputusan "masih ada kursi?" tetap diambil database.
- `hold_ttl: 10m`: makin pendek, makin cepat kursi yang tidak dibayar kembali dijual, tapi pembeli punya waktu bayar lebih sedikit.

Hasil asli di slide: env dipakai untuk mencoba tanpa mengubah file, misalnya `APP_BOOKING_HOLD_TTL=20s` (langkah 12) dan `APP_BOOKING_HOLD_TTL=10s APP_BOOKING_EXPIRE_EVERY=2s` (langkah 14). Tanpa secret asli, server berhenti dengan `payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET` (langkah 20).

**Di slide:** dibuat di langkah 4 (`server.addr` dan `database`), `booking.hold_ttl` ditambah di langkah 12, `booking.expire_every` di langkah 13, `payment` di langkah 19 (`tolerance` di langkah 20), `auth` di langkah 24, `redis` dan `cache` di langkah 28, `rate` di langkah 30, `server.mode` di langkah 33 ([API Booking Tiket: Dari Nol](#booking--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug: log mudah dibaca; release: log JSON untuk production
database:
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # paling banyak 20 koneksi ke PostgreSQL sekaligus
booking:
  hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
  expire_every: 30s # seberapa sering worker mencari booking yang kedaluwarsa
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # di production isi lewat env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhook yang lebih tua dari ini ditolak
auth:
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # di production isi lewat env APP_AUTH_SECRET
  token_ttl: 15m # token berlaku 15 menit
redis:
  addr: "localhost:6379"
cache:
  event_ttl: 5s # pendek, karena jumlah tiket terjual terus berubah
rate:
  book_per_minute: 10 # satu user paling banyak 10 request booking per menit
```
