Ini adalah **kode akhir slide [API Toko Online: Dari Nol](#dari-nol--slides)**, persis hasil langkah 53, ditampilkan file demi file. Tidak ada kode tambahan dan tidak ada yang dikurangi: kalau Anda mengikuti slide sampai selesai, hasilnya adalah project ini.

Aplikasinya adalah API toko online:

- **Produk**: CRUD lengkap, daftar produk per halaman (`after_id`), pencarian nama, dan gambar produk. Membaca boleh siapa saja, menulis hanya **admin**.
- **Akun user**: register, login, refresh token, dan logout. Password disimpan sebagai hash **bcrypt**. Login memberi **access token** JWT yang berlaku 15 menit dan **refresh token** yang berlaku 30 hari.
- **Upload gambar**: satu file, atau sampai 5 file sekaligus. Hanya PNG dan JPEG, maksimal 2 MiB per file. Gambar bisa dibuka lagi di `/uploads/<nama>`.
- **Siap production**: skema database lewat migration, cache Redis, rate limit, log dengan request ID, health check, dan graceful shutdown.

Semua kode sudah dibangun dan dijalankan dengan Go 1.26. `go vet` bersih dan semua test lulus. Status code, header, dan JSON di [docs/curl.md](#gin-project--docs-curl-md) adalah hasil asli `curl` ke server yang sedang berjalan dengan PostgreSQL 16 dan Redis sungguhan.

## Gambaran besar

Satu request melewati lapisan yang sama setiap kali:

```anim
{
  "title": "Satu request melewati lapisan yang sama setiap kali",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "router Gin", "sub": "middleware"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"},
    {"id": "pg", "label": "PostgreSQL"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "request"},
    {"from": "mw", "to": "h"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "pg", "label": "query GORM"},
    {"from": "svc", "to": "redis", "label": "cache, token", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true},
    {"from": "h", "to": "mw", "label": "`c.Error`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "Client mengirim request ke router Gin. `/healthz` dan `/readyz` langsung dijawab, tanpa middleware."},
    {"nodes": ["mw"], "text": "Route lain melewati middleware berurutan: RequestID, Logger, ErrorHandler, Recovery, CORS, Authenticate, RateLimit (per user, atau per IP untuk tamu), lalu Timeout."},
    {"nodes": ["mw"], "text": "Route tulis menambah RequireLogin dan RequireAdmin. `POST /auth/login` menambah batas login per IP."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Handler membaca input dan memvalidasinya dengan tag `binding`."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "panggil"}, "text": "Handler memanggil service, tempat aturan bisnis: bcrypt, JWT, refresh token, cache, dan pemeriksaan upload."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "cek"}, "text": "Untuk satu produk, service mengecek cache Redis dulu. Refresh token dan hitungan batas login juga disimpan di Redis."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "panggil"}, "text": "Untuk data dari database, service memanggil repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "Repository menjalankan query GORM ke PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Kalau berhasil, handler menulis response JSON ke client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "Kalau ada error, handler hanya memanggil `c.Error(err)`. Middleware `ErrorHandler` mengubahnya menjadi status code dan JSON, dalam bahasa dari header `Accept-Language`."}
  ]
}
```

| Kebutuhan | Library | Ada di |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Validasi + pesan bahasa Inggris/Indonesia | `validator/v10` v10.30.3 (tag `binding`), `universal-translator`, `locales` | `model/`, `validation/`, `middleware/errors.go` |
| Konfigurasi | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Migration | `goose/v3` v3.30.2 | `migrations/` |
| Cache, token, rate limit | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1, `singleflight` (`x/sync`) | `service/product.go`, `service/auth.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto`), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| CORS | `gin-contrib/cors` v1.7.9 | `server/router.go` |
| Merakit semua objek | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |
| Redis palsu untuk test | `miniredis/v2` v2.41.0 | `service/*_test.go` |

## Endpoint

| Method | Path | Akses | Keterangan |
|---|---|---|---|
| `GET` | `/products` | publik | daftar produk: `?q=` mencari nama, `?limit=` 1 sampai 100 (bawaan 10), `?after_id=` halaman berikutnya |
| `GET` | `/products/:id` | publik | satu produk, di-cache Redis (header `X-Cache: HIT` atau `MISS`) |
| `POST` | `/products` | **admin** | buat produk |
| `PUT` | `/products/:id` | **admin** | ubah produk |
| `DELETE` | `/products/:id` | **admin** | hapus produk (204 tanpa body) |
| `POST` | `/products/:id/image` | **admin** | pasang gambar ke produk, field form `image` |
| `POST` | `/auth/register` | publik | buat akun, role `customer` |
| `POST` | `/auth/login` | publik | access token + refresh token |
| `POST` | `/auth/refresh` | publik | tukar refresh token dengan pasangan token baru |
| `POST` | `/auth/logout` | publik | refresh token tidak berlaku lagi (204) |
| `POST` | `/images` | **admin** | upload satu gambar, field form `image` |
| `POST` | `/images/many` | **admin** | upload sampai 5 gambar, field form `images` |
| `GET` | `/uploads/<nama>` | publik | gambar yang sudah di-upload |
| `GET` | `/healthz` | publik | proses hidup? |
| `GET` | `/readyz` | publik | siap menerima request? (cek PostgreSQL dan Redis, 503 saat server berhenti) |

- **Admin** artinya request membawa header `Authorization: Bearer <access_token>` milik user dengan role `admin`. Tanpa token: 401. Dengan token user biasa (`customer`): 403.
- **Rate limit**: 60 request per menit per user yang login, atau per IP untuk tamu. Login juga dibatasi 10 kali per menit per IP dan 5 kali per menit per email.
- Setiap request dibatasi **5 detik**.
- Semua error punya bentuk yang sama: `{"error": {"code": "...", "message": "..."}}`. Error validasi menambah `fields`: satu objek per field yang salah, misalnya `{"field": "price", "rule": "gt", "param": "0", "message": "..."}`.
- Semua `message` mengikuti header `Accept-Language` (bahasa Inggris atau Indonesia, bawaan Inggris). Response membawa `Content-Language: en` atau `id`. `code`, `field`, `rule`, dan `param` tidak pernah diterjemahkan.

## Struktur folder

```text
toko/
├── cmd/api/main.go                    ← memuat config, merakit lewat Wire, drain lalu graceful shutdown
├── config.yaml                        ← semua pengaturan (bisa ditimpa env APP_...)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: error yang membawa status, kode, dan isian pesan
    ├── config/config.go               ← Viper: config.yaml + env → struct Config, lalu dicek
    ├── di/
    │   ├── wire.go                    ← daftar bahan untuk Wire
    │   └── wire_gen.go                ← hasil perintah wire
    ├── handler/
    │   ├── auth.go                    ← /auth/register, login, refresh, logout
    │   ├── product.go                 ← /products, termasuk gambar produk
    │   ├── upload.go                  ← /images, /images/many
    │   └── response.go                ← paramID, panic, 404, 405
    ├── logging/logging.go             ← logger per request lewat context
    ├── middleware/
    │   ├── requestid.go               ← ID per request
    │   ├── logger.go                  ← satu baris log per request
    │   ├── errors.go                  ← c.Errors → response JSON dalam bahasa client
    │   ├── errors_test.go
    │   ├── auth.go                    ← Authenticate, RequireLogin, RequireAdmin
    │   ├── ratelimit.go               ← batas request per user atau per IP
    │   └── timeout.go                 ← batas waktu per request
    ├── migrations/
    │   ├── 00001_create_products.sql … 00005_add_product_image.sql
    │   └── migrations.go              ← menjalankan migration saat start (goose)
    ├── model/
    │   ├── product.go                 ← Product, ProductInput, ListQuery
    │   └── user.go                    ← User, role, AuthInput, Tokens
    ├── platform/platform.go           ← membuka PostgreSQL, Redis, limiter, logger
    ├── repository/
    │   ├── product.go                 ← interface ProductRepository
    │   ├── gorm.go                    ← produk di PostgreSQL
    │   ├── memory.go                  ← produk di memori (dipakai test)
    │   └── user.go                    ← user di PostgreSQL
    ├── server/
    │   ├── app.go                     ← App: http.Server + Health
    │   ├── health.go                  ← /healthz dan /readyz
    │   ├── http.go                    ← http.Server dengan batas waktu
    │   ├── router.go                  ← middleware dan semua route
    │   └── router_test.go
    ├── service/
    │   ├── product.go                 ← aturan produk + cache-aside + singleflight
    │   ├── product_test.go
    │   ├── auth.go                    ← bcrypt, JWT, refresh token, batas login per email
    │   ├── auth_test.go
    │   └── upload.go                  ← pemeriksaan dan penyimpanan gambar
    └── validation/
        ├── validation.go              ← penerjemah validator (Inggris dan Indonesia)
        ├── messages.go                ← terjemahan pesan error buatan kita
        └── validation_test.go
```

Arah ketergantungan hanya satu arah: `handler` memakai `service`, `service` memakai `repository`, dan hanya `di` yang mengenal semuanya.

Klik file di panel **Explorer** untuk melihat kodenya, lalu buka **Penjelasan** untuk keterangan file itu dan langkah slide yang membuat atau mengubahnya. Arahkan kursor ke nama apa pun di kode untuk melihat artinya. Urutan membaca yang disarankan: `config.yaml`, `migrations/`, dan `model/`, lalu `repository/`, `service/`, `middleware/`, `handler/`, `server/`, `di/`, dan terakhir `cmd/api/main.go`.

## Cara menjalankan

Yang dibutuhkan: Go 1.26, **PostgreSQL**, dan **Redis**.

**1. Siapkan database.** Jalankan sebagai superuser PostgreSQL (misalnya user `postgres`), sama seperti langkah 9:

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Tabel tidak perlu dibuat sendiri: saat start, aplikasi menjalankan file migration yang belum pernah dijalankan (langkah 10).

**2. Isi secret token.** Nilai `auth.secret` di `config.yaml` hanya contoh, dan server menolak jalan dengan nilai itu (langkah 32):

```text
2026/12/29 16:11:33 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
```

Buat secret acak minimal 32 karakter, misalnya dengan `openssl`:

```bash
export APP_AUTH_SECRET="$(openssl rand -hex 32)"
```

**3. Jalankan** dari folder yang berisi `config.yaml`, karena `main.go` membaca `config.yaml` dari folder kerja. Library diunduh otomatis karena `go.mod` dan `go.sum` sudah ada.

```bash
go run ./cmd/api
```

Saat database masih kosong, output start berisi lima baris migration lalu:

```text
time=2026-12-29T16:02:38.160+07:00 level=INFO msg=listening addr=:8080
```

Sebelum baris itu, mode debug Gin juga mencetak peringatan dan daftar semua route.

**4. Kalau PostgreSQL atau Redis tidak di alamat bawaan**, timpa lewat environment variable, tanpa mengubah file. Saat project ini dicoba untuk [docs/curl.md](#gin-project--docs-curl-md), PostgreSQL berjalan di port 15433 dan Redis di port 16390:

```bash
APP_DATABASE_DSN="postgres://toko:toko@localhost:15433/toko?sslmode=disable" \
APP_REDIS_ADDR="localhost:16390" \
go run ./cmd/api
```

Setiap key di `config.yaml` bisa ditimpa dengan cara yang sama: `server.mode` menjadi `APP_SERVER_MODE`, `auth.secret` menjadi `APP_AUTH_SECRET`, dan seterusnya.

**5. Buat admin pertama.** Setiap akun baru adalah `customer`. Setelah register, jadikan satu akun admin langsung di database (langkah 33), lalu login lagi supaya token barunya membawa role `admin`:

```bash
psql -U toko -d toko -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
```

**6. Jalankan test.** Test tidak butuh PostgreSQL dan Redis (Redis diganti `miniredis`):

```bash
go test ./...
```

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	0.176s
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	1.806s
ok  	toko/internal/service	1.000s
ok  	toko/internal/validation	0.009s
```

**7. Setelah mengubah `internal/di/wire.go`**, buat ulang `wire_gen.go`. Jika belum punya perintah `wire`: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
wire ./internal/di
```

Gambar yang di-upload disimpan di folder `uploads/` di folder tempat aplikasi dijalankan (`upload.dir`).

## Yang perlu diubah untuk production

- **Mode release**: `APP_SERVER_MODE=release`, supaya Gin tidak mencetak daftar route dan log ditulis dalam JSON (langkah 45).
- **Secret dari environment**: simpan `APP_AUTH_SECRET` di tempat aman (misalnya secret manager), jangan di Git. Siapa pun yang tahu secret bisa membuat token palsu.
- **Di belakang proxy** (Nginx, load balancer): ganti `SetTrustedProxies(nil)` dengan IP proxy Anda, supaya rate limit melihat IP client yang benar (langkah 45).
- **Object storage** (misalnya S3) untuk gambar kalau server lebih dari satu (langkah 41).
- **Mencabut access token seketika** (denylist), kalau umur 15 menit belum cukup: [Golang JWT: Logout & Mencabut Token](#jwt--logout-revoke).
- **Test repository dengan database sungguhan**: [Golang Gin: Testing](#gin--testing).
