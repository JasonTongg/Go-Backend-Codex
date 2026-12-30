Ini adalah **kode akhir slide [API Booking Tiket: Dari Nol](#booking--slides)**, persis hasil langkah 37, ditampilkan file demi file. Tidak ada kode tambahan dan tidak ada yang dikurangi: kalau kamu mengikuti slide sampai selesai, hasilnya adalah project ini.

Aplikasinya adalah API booking tiket acara (konser, teater, seminar):

- **Event**: admin membuat dan mengubah acara dengan jumlah tiket terbatas (`quota`). Siapa saja boleh melihat daftar acara dan kursi yang sudah terisi.
- **Booking**: pembeli yang login memesan 1 sampai 10 nomor kursi. Kursinya **ditahan** 10 menit sambil menunggu dibayar. Yang tidak dibayar dilepas otomatis oleh worker.
- **Pembayaran**: simulasi payment gateway. Pembeli membuat pembayaran dengan header `Idempotency-Key`, lalu gateway mengabarkan hasilnya lewat **webhook** yang ditandatangani HMAC.
- **Aman saat ramai**: dua orang yang memesan kursi terakhir di detik yang sama tidak bisa sama-sama berhasil. Inilah inti project ini, dan slide membangunnya selangkah demi selangkah.

Semua kode sudah dibangun dan dijalankan dengan Go 1.26. `go vet` bersih dan semua test lulus, termasuk test 100 booking bersamaan ke PostgreSQL sungguhan. Status code, header, dan JSON di [docs/curl.md](#booking-project--docs-curl-md) adalah hasil asli `curl` ke server yang sedang berjalan dengan PostgreSQL 16 dan Redis sungguhan.

## Gambaran besar

```anim
{
  "title": "Satu booking dari request sampai lunas",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "router Gin", "sub": "middleware"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"},
    {"id": "pg", "label": "PostgreSQL"},
    {"id": "redis", "label": "Redis"},
    {"id": "gw", "label": "gateway", "sub": "cmd/fakepay"},
    {"id": "worker", "label": "worker"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "request"},
    {"from": "mw", "to": "h"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "pg", "label": "transaksi"},
    {"from": "svc", "to": "redis", "label": "cache", "dashed": true},
    {"from": "gw", "to": "mw", "label": "webhook"},
    {"from": "worker", "to": "repo", "label": "tiap 30 dtk", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "POST"}, "text": "Client mengirim `POST /events/1/bookings` dengan token JWT. Middleware memberi request ID, mencatat log, mengecek login, dan membatasi 10 booking per menit per user."},
    {"nodes": ["h", "svc"], "edges": ["mw>h", "h>svc"], "token": {"edge": "h>svc", "label": "seats"}, "text": "Handler memvalidasi `seats` (1 sampai 10 nomor, tidak boleh dobel), lalu service membuat booking `pending` dengan batas bayar 10 menit."},
    {"nodes": ["repo", "pg"], "edges": ["svc>repo", "repo>pg"], "token": {"edge": "repo>pg", "label": "TX"}, "text": "Satu transaksi: `UPDATE` bersyarat menambah `sold` hanya kalau tiket masih cukup, lalu booking dan kursinya disimpan. Kursi yang sudah dipesan ditolak `UNIQUE`, dan semuanya dibatalkan."},
    {"nodes": ["svc", "redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "forget"}, "text": "Setelah berhasil, salinan event di Redis dihapus, jadi jumlah tiket terjual yang dibaca orang lain tidak basi lama."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "201"}, "text": "Client menerima 201 dengan status `pending` dan `expires_at`. Lalu ia membayar dengan `POST /bookings/1/pay` dan header `Idempotency-Key`."},
    {"nodes": ["gw", "mw"], "edges": ["gw>mw"], "token": {"edge": "gw>mw", "label": "HMAC"}, "text": "Payment gateway mengirim webhook bertanda tangan. Tanda tangan dan umur webhook dicek dulu; kalau lolos, pembayaran menjadi `succeeded` dan booking menjadi `paid`."},
    {"nodes": ["worker", "repo"], "edges": ["worker>repo"], "token": {"edge": "worker>repo", "label": "expire"}, "text": "Kalau tidak dibayar, worker yang jalan setiap 30 detik mengubah booking itu menjadi `expired` dan melepas kursinya. `SKIP LOCKED` membuat beberapa server tidak berebut booking yang sama."}
  ]
}
```

| Kebutuhan | Library | Ada di |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Validasi input (tag `binding`) | `validator/v10` v10.30.1 | `model/`, `middleware/errors.go` |
| Konfigurasi | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Migration | `goose/v3` v3.30.2 | `migrations/` |
| Cache dan rate limit | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1 | `service/cache.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto` v0.62.0), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| Tanda tangan webhook | `crypto/hmac` + `crypto/sha256` (library standar) | `payment/signature.go` |
| Merakit semua objek | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |
| Log | `log/slog` (library standar) | `logging/`, `middleware/logger.go` |

## Endpoint

| Method | Path | Akses | Keterangan |
|---|---|---|---|
| `POST` | `/auth/register` | publik | buat akun, role `customer` |
| `POST` | `/auth/login` | publik | token JWT, berlaku 15 menit |
| `GET` | `/events` | publik | daftar event |
| `GET` | `/events/:id` | publik | satu event, di-cache Redis 5 detik (header `X-Cache: HIT` atau `MISS`) |
| `POST` | `/events` | **admin** | buat event |
| `PUT` | `/events/:id` | **admin** | ubah event; wajib mengirim `version` terakhir yang dibaca |
| `GET` | `/events/:id/seats` | publik | nomor kursi yang sudah terisi |
| `POST` | `/events/:id/bookings` | login | pesan kursi `{"seats": [3, 4]}`, paling banyak 10 request per menit per user |
| `GET` | `/bookings` | login | booking milik sendiri |
| `GET` | `/bookings/:id` | pemilik | satu booking |
| `POST` | `/bookings/:id/cancel` | pemilik | batalkan booking yang masih `pending` |
| `POST` | `/bookings/:id/pay` | pemilik | buat pembayaran, wajib header `Idempotency-Key` |
| `POST` | `/webhooks/payments` | gateway | hasil pembayaran, wajib header `X-Webhook-Timestamp` dan `X-Webhook-Signature` |
| `GET` | `/healthz` | publik | proses hidup? |
| `GET` | `/readyz` | publik | siap menerima request? PostgreSQL mati: 503; Redis mati: tetap 200 dengan status `degraded` |

- **Login** artinya header `Authorization: Bearer <token>`. Tanpa token: 401. Route **admin** dengan token `customer`: 403.
- **Pemilik**: booking orang lain dijawab 404, bukan 403, jadi orang tidak bisa menebak id booking mana yang ada. Admin pun tidak bisa melihat booking orang lain.
- Semua error punya bentuk yang sama: `{"error": {"code": "...", "message": "..."}}`. Error validasi menambah `fields`, misalnya `{"seats": "unique"}`.

| Status | `code` | Kapan |
|---|---|---|
| 400 | `validation_failed`, `bad_request`, `invalid_seat`, `idempotency_key_required` | input salah, nomor kursi di luar 1 sampai quota, header key tidak ada |
| 401 | `unauthorized`, `bad_login`, `bad_signature` | token tidak ada atau salah, password salah, tanda tangan webhook salah atau terlalu lama |
| 403 | `forbidden` | route admin dengan token `customer` |
| 404 | `not_found` | data tidak ada, atau booking milik orang lain |
| 409 | `sold_out`, `seat_taken`, `version_conflict`, `quota_below_sold`, `not_payable`, `payment_exists`, `invalid_transition`, `email_taken` | aturan bisnis yang menolak |
| 422 | `idempotency_key_reused` | key yang sama dipakai untuk booking lain |
| 429 | `rate_limited` | lebih dari 10 booking per menit, dengan header `Retry-After` |

## Struktur folder

```text
booking/
├── cmd/
│   ├── api/main.go                    ← memuat config, merakit lewat Wire, menjalankan App
│   └── fakepay/main.go                ← payment gateway tiruan: mengirim webhook bertanda tangan
├── config.yaml                        ← semua pengaturan (bisa ditimpa env APP_...)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: error yang membawa status, code, dan pesan
    ├── config/config.go               ← Viper: config.yaml + env → struct Config, lalu dicek
    ├── di/                            ← wire.go (bahan) dan wire_gen.go (hasil perintah wire)
    ├── handler/                       ← auth, event, booking, payment, health, response
    ├── logging/logging.go             ← logger per request lewat context
    ├── middleware/                    ← requestid, logger, errors, auth, ratelimit
    ├── migrations/                    ← 13 file SQL + migrations.go (goose)
    ├── model/                         ← Event, Booking, Payment, User, status, error
    ├── payment/signature.go           ← Sign dan Verify: HMAC-SHA256
    ├── platform/platform.go           ← koneksi PostgreSQL dan Redis, logger, rate limiter
    ├── repository/                    ← query GORM: transaksi, lock, idempotency
    ├── server/                        ← router.go, app.go (server + worker + shutdown)
    ├── service/                       ← aturan bisnis: auth, event, booking, payment, cache
    └── worker/expirer.go              ← melepas kursi dari booking yang tidak dibayar
```

## Keputusan desain

Setiap baris adalah satu masalah yang benar-benar terjadi di slide (dengan hasil asli), dan cara project ini menyelesaikannya:

| Masalah | Penyelesaian | Langkah |
|---|---|---|
| Dua request membaca "sisa 1 tiket" bersamaan, keduanya berhasil | satu `UPDATE ... SET sold = sold + n WHERE sold + n <= quota` di dalam transaksi; 0 baris berubah berarti habis | 5 sampai 7 |
| Kode lain lupa mengecek kuota | `CHECK (sold <= quota)` di database sebagai penjaga terakhir | 9 |
| Dua admin mengubah event yang sama, satu perubahan hilang | kolom `version`: `UPDATE ... WHERE version = ?`, 0 baris berarti `version_conflict` | 8 |
| Satu kursi dipesan dua orang | `UNIQUE (event_id, seat_no)` di tabel `seats` | 10 |
| Beberapa kursi sekaligus: setengah tersimpan, atau deadlock | semua dalam satu transaksi; baris event dikunci lebih dulu oleh `UPDATE`, jadi booking untuk satu event selalu antre di baris yang sama | 11 |
| Kursi ditahan selamanya oleh yang tidak membayar | `expires_at` + worker `Expirer`; `FOR UPDATE SKIP LOCKED` supaya beberapa server tidak memproses booking yang sama | 12 sampai 15 |
| Tombol bayar diklik dua kali, uang terpotong dua kali | header `Idempotency-Key`: `INSERT ... ON CONFLICT DO NOTHING` ke tabel `idempotency_keys` di transaksi yang sama dengan pembayarannya; key yang sama menjawab salinan pertama | 17 |
| Siapa pun bisa memanggil webhook dan menandai lunas | HMAC-SHA256 dari `timestamp.body` dengan secret bersama, dicek dengan `hmac.Equal`, webhook lebih tua dari 5 menit ditolak | 18 sampai 20 |
| Status melompat (`paid` menjadi `cancelled`), webhook ulangan | state machine `CanMove` + `FOR UPDATE` + `CHECK` status di database; webhook ulangan dijawab `ignored` | 21, 22 |
| Dua key berbeda, dua pembayaran aktif untuk satu booking | partial unique index: satu pembayaran `pending` atau `succeeded` per booking | 23 |
| Detail event dibaca terus-menerus | cache Redis 5 detik, dihapus setelah booking berubah; Redis mati = langsung ke database | 28, 29 |
| Satu user membanjiri booking | rate limit per user di Redis (10 per menit); Redis mati = request tetap dilayani | 30 |

## Cara menjalankan

**1. Siapkan PostgreSQL dan Redis** (Redis di alamat bawaan `localhost:6379`). Buat user dan database sesuai `database.dsn` di `config.yaml`:

```sql
CREATE USER booking WITH PASSWORD 'booking';
CREATE DATABASE booking OWNER booking;
```

Tabel tidak perlu dibuat sendiri: saat start, aplikasi menjalankan file migration yang belum pernah dijalankan.

**2. Isi kedua secret.** Nilai di `config.yaml` hanya contoh, dan server menolak jalan dengan nilai itu. Hasil asli:

```text
2026/12/30 13:51:17 ERROR config error="invalid config:\npayment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET\nauth.secret is still the example from config.yaml: set APP_AUTH_SECRET"
```

```bash
export APP_PAYMENT_WEBHOOK_SECRET="$(openssl rand -hex 32)"
export APP_AUTH_SECRET="$(openssl rand -hex 32)"
```

**3. Jalankan** dari folder yang berisi `config.yaml`:

```bash
go run ./cmd/api
```

Saat database masih kosong, output berisi 13 baris `migrate: OK` lalu `level=INFO msg=listening addr=:8080`. Kalau PostgreSQL atau Redis ada di alamat lain, timpa lewat env tanpa mengubah file: `APP_DATABASE_DSN=...` dan `APP_REDIS_ADDR=...`. Setiap key bisa ditimpa dengan cara yang sama (`booking.hold_ttl` menjadi `APP_BOOKING_HOLD_TTL`).

**4. Buat admin pertama.** Setiap akun baru adalah `customer`. Setelah register, jadikan satu akun admin langsung di database, lalu login lagi supaya tokennya membawa role `admin`:

```bash
psql -U booking -d booking -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
```

**5. Kirim webhook pembayaran** dengan gateway tiruan, dari terminal lain dengan `APP_PAYMENT_WEBHOOK_SECRET` yang sama:

```bash
go run ./cmd/fakepay -payment 1 -status succeeded
```

**6. Jalankan test.** Unit test tidak butuh apa pun. Test repository butuh database **khusus test**; tanpa `APP_TEST_DATABASE_DSN` test itu dilewati (`SKIP`):

```bash
go test ./...
createdb booking_test
APP_TEST_DATABASE_DSN="postgres://booking:booking@localhost:5432/booking_test?sslmode=disable" go test -count=1 ./...
```

Hasil asli yang kedua (baris `[no test files]` dihilangkan):

```text
ok  	booking/internal/model	0.002s
ok  	booking/internal/payment	0.002s
ok  	booking/internal/repository	0.269s
ok  	booking/internal/service	0.004s
```

**7. Setelah mengubah `internal/di/wire.go`**, buat ulang `wire_gen.go`:

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

## Yang perlu diubah untuk production

- **Mode release**: `APP_SERVER_MODE=release`, supaya Gin tidak mencetak daftar route dan log ditulis dalam JSON.
- **Secret dari environment**: simpan kedua secret di tempat aman (misalnya secret manager), jangan di Git. Yang tahu `auth.secret` bisa membuat token palsu; yang tahu `payment.webhook_secret` bisa menandai pembayaran lunas.
- **Payment gateway sungguhan**: `cmd/fakepay` hanya tiruan. Gateway asli punya format tanda tangan sendiri; `payment.Verify` diganti sesuai dokumentasinya, tapi aturannya sama: cek tanda tangan dengan secret, cek umur, abaikan webhook ulangan.
- **Refund**: pembayaran berstatus `refund_needed` (uang masuk setelah booking kedaluwarsa atau dibatalkan) harus diproses, misalnya oleh worker lain atau admin.
- **Lebih banyak test**: handler belum punya test `httptest`; lihat [Golang Gin: Testing](#gin--testing).
