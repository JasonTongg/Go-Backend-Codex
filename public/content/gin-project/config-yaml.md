**Kegunaan:** semua pengaturan aplikasi di satu file. `config/config.go` membacanya dengan Viper, setiap key bisa ditimpa environment variable berawalan `APP_`, lalu semua nilainya diperiksa sebelum server jalan.

| Bagian | Isi | Contoh env untuk menimpa |
|---|---|---|
| `server` | alamat, mode Gin (`debug`, `release`, atau `test`), batas waktu per request, jeda sebelum shutdown (`drain_delay`) | `APP_SERVER_ADDR`, `APP_SERVER_MODE` |
| `database` | alamat PostgreSQL (DSN) dan connection pool | `APP_DATABASE_DSN`, `APP_DATABASE_MAX_OPEN_CONNS` |
| `redis` | alamat Redis dan batas waktunya | `APP_REDIS_ADDR` |
| `cache` | umur produk di Redis (`ttl`) dan umur tanda "produk tidak ada" (`negative_ttl`) | `APP_CACHE_TTL` |
| `cors` | website yang boleh memanggil API dari browser | |
| `rate` | batas request per menit: umum, login per IP, dan login per email | `APP_RATE_PER_MINUTE` |
| `auth` | secret untuk menandatangani token, umur access token dan refresh token | `APP_AUTH_SECRET` |
| `upload` | folder gambar, batas ukuran per file, jumlah file per request | `APP_UPLOAD_DIR` |

- Waktu seperti `200ms`, `5s`, `15m`, dan `720h` otomatis menjadi `time.Duration` saat dibaca.
- `rate.per_minute` dihitung per user untuk yang sudah login, dan per IP untuk tamu (lihat `middleware/ratelimit.go`).
- `auth.secret` di file ini hanya contoh, dan `Validate` sengaja menolaknya: server tidak mau jalan sampai `APP_AUTH_SECRET` diisi dengan secret minimal 32 karakter.

**Di slide:** dibuat di langkah 14 (termasuk connection pool), lalu ditambah bagian `redis` dan `cache` (langkah 16), batas waktu Redis (17), `negative_ttl` (19), `cors` (27), `rate` (28, batas login di 31), `auth` (32, `refresh_ttl` di 35), `request_timeout` (36), `upload` (40), dan `drain_delay` (46) ([API Toko Online: Dari Nol](#dari-nol--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug atau release
  request_timeout: 5s # batas waktu satu request
  drain_delay: 5s # saat berhenti: /readyz 503 dulu selama ini, baru Shutdown
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
  max_open_conns: 20 # paling banyak 20 koneksi terbuka
  max_idle_conns: 10 # koneksi menganggur yang disimpan untuk dipakai lagi
  conn_max_lifetime: 30m # koneksi diganti baru setelah 30 menit
redis:
  addr: "localhost:6379"
  dial_timeout: 1s # batas waktu membuka koneksi
  read_timeout: 200ms # batas waktu menunggu jawaban Redis
  write_timeout: 200ms # batas waktu mengirim perintah
cache:
  ttl: 60s # berapa lama satu produk disimpan di Redis
  negative_ttl: 10s # berapa lama "produk tidak ada" diingat
cors:
  origins: # website (frontend) yang boleh memanggil API ini dari browser
    - "http://localhost:3000"
rate:
  per_minute: 60 # batas request per user per menit (per IP untuk tamu)
  login_per_minute: 10 # POST /auth/login, per IP
  login_email_per_minute: 5 # POST /auth/login, per email
auth:
  secret: "ganti-dengan-rahasia-panjang" # contoh saja: isi lewat env APP_AUTH_SECRET
  token_ttl: 15m # access token berlaku 15 menit
  refresh_ttl: 720h # refresh token berlaku 30 hari
upload:
  dir: uploads # folder tujuan file gambar
  max_file_size: 2097152 # batas satu file dalam byte (2 MiB)
  max_files: 5 # paling banyak file per request
```
