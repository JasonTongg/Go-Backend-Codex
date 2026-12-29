**Kegunaan:** semua pengaturan aplikasi di satu file. `config/config.go` membacanya dengan Viper, dan setiap key bisa ditimpa environment variable berawalan `APP_`.

| Bagian | Isi | Contoh env untuk menimpa |
|---|---|---|
| `server` | alamat, mode Gin (`debug` atau `release`), batas waktu per request | `APP_SERVER_ADDR`, `APP_SERVER_MODE` |
| `database` | alamat PostgreSQL (DSN) | `APP_DATABASE_DSN` |
| `redis` | alamat Redis | `APP_REDIS_ADDR` |
| `cache` | berapa lama satu produk disimpan di Redis | `APP_CACHE_TTL` |
| `cors` | website yang boleh memanggil API dari browser | |
| `rate` | batas request per IP per menit | `APP_RATE_PER_MINUTE` |
| `auth` | secret untuk menandatangani token, dan masa berlaku token | `APP_AUTH_SECRET` |
| `upload` | folder gambar, batas ukuran per file, jumlah file per request | `APP_UPLOAD_DIR` |

- Waktu seperti `5s`, `60s`, dan `15m` otomatis menjadi `time.Duration` saat dibaca.
- `auth.secret` di file ini hanya untuk belajar. Di production isi lewat `APP_AUTH_SECRET`.

**Di slide:** dibuat di langkah 10, lalu ditambah bagian `redis` dan `cache` (langkah 11), `cors` (17), `rate` (18), `auth` (20), `request_timeout` (21), dan `upload` (25) ([API Toko Online: Dari Nol](#dari-nol--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug atau release
  request_timeout: 5s # batas waktu satu request
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
redis:
  addr: "localhost:6379"
cache:
  ttl: 60s # berapa lama satu produk disimpan di Redis
cors:
  origins: # website (frontend) yang boleh memanggil API ini dari browser
    - "http://localhost:3000"
rate:
  per_minute: 60 # batas request per IP per menit
auth:
  secret: "ganti-dengan-rahasia-panjang" # di production isi lewat env APP_AUTH_SECRET
  token_ttl: 15m # token berlaku 15 menit
upload:
  dir: uploads # folder tujuan file gambar
  max_file_size: 2097152 # batas satu file dalam byte (2 MiB)
  max_files: 5 # paling banyak file per request
```
