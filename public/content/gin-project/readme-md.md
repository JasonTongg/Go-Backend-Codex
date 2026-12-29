Ini adalah **kode akhir slide [API Toko Online: Dari Nol](#dari-nol--slides)**, persis hasil langkah 33, ditampilkan file demi file. Tidak ada kode tambahan dan tidak ada yang dikurangi: kalau Anda mengikuti slide sampai selesai, hasilnya adalah project ini.

Aplikasinya adalah API toko online:

- **Produk**: CRUD lengkap (lihat daftar, lihat satu, buat, ubah, hapus). Membaca boleh siapa saja, menulis harus login.
- **Akun user**: register dan login. Password disimpan sebagai hash **bcrypt**, dan login memberi token **JWT** yang berlaku 15 menit.
- **Upload gambar produk**: satu file, atau sampai 5 file sekaligus. Hanya PNG dan JPEG, maksimal 2 MiB per file. Gambar bisa dibuka lagi di `/uploads/<nama>`.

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
    {"from": "svc", "to": "redis", "label": "cache produk", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true},
    {"from": "h", "to": "mw", "label": "`c.Error`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "Client mengirim request ke router Gin."},
    {"nodes": ["mw"], "text": "Middleware berjalan berurutan: RequestID, Logger, ErrorHandler, Recovery, CORS, RateLimit, Timeout, lalu Auth (hanya route tulis)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Handler membaca input dan memvalidasinya dengan tag `binding`."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "panggil"}, "text": "Handler memanggil service, tempat aturan bisnis: bcrypt, JWT, cache, dan pemeriksaan upload."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "cek"}, "text": "Untuk satu produk, service mengecek cache Redis dulu."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "panggil"}, "text": "Untuk data dari database, service memanggil repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "Repository menjalankan query GORM ke PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Kalau berhasil, handler menulis response JSON ke client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "Kalau ada error, handler hanya memanggil `c.Error(err)`, dan middleware `ErrorHandler` mengubahnya menjadi status code dan JSON."}
  ]
}
```

| Kebutuhan | Library | Ada di |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Validasi + pesan bahasa Inggris/Indonesia | tag `binding` (validator v10), `universal-translator`, `locales` | `model/`, `validation/validation.go`, `middleware/errors.go` |
| Konfigurasi | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Cache dan rate limit | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1 | `service/product.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto`), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| CORS | `gin-contrib/cors` v1.7.9 | `server/router.go` |
| Merakit semua objek | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |

## Endpoint

| Method | Path | Akses | Keterangan |
|---|---|---|---|
| `GET` | `/products` | publik | daftar produk, `?q=` mencari nama, `?limit=` 1 sampai 100 (bawaan 10) |
| `GET` | `/products/:id` | publik | satu produk, di-cache Redis (header `X-Cache: HIT` atau `MISS`) |
| `POST` | `/products` | **login** | buat produk |
| `PUT` | `/products/:id` | **login** | ubah produk |
| `DELETE` | `/products/:id` | **login** | hapus produk (204 tanpa body) |
| `POST` | `/auth/register` | publik | buat akun |
| `POST` | `/auth/login` | publik | mengembalikan token |
| `POST` | `/images` | **login** | upload satu gambar, field form `image` |
| `POST` | `/images/many` | **login** | upload sampai 5 gambar, field form `images` |
| `GET` | `/uploads/<nama>` | publik | gambar yang sudah di-upload |

- **Login** artinya request membawa header `Authorization: Bearer <token>` dari `/auth/login`.
- Semua route dibatasi **60 request per menit per IP** dan **5 detik per request**.
- Semua error punya bentuk yang sama: `{"error": {"code": "...", "message": "..."}}`.

## Struktur folder

```text
toko/
├── cmd/api/main.go                    ← memuat config, merakit lewat Wire, graceful shutdown
├── config.yaml                        ← semua pengaturan (bisa ditimpa env APP_...)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: error yang membawa status dan kode
    ├── config/config.go               ← Viper: config.yaml + env → struct Config
    ├── di/
    │   ├── wire.go                    ← daftar bahan untuk Wire
    │   └── wire_gen.go                ← hasil perintah wire
    ├── handler/
    │   ├── auth.go                    ← /auth/register, /auth/login
    │   ├── product.go                 ← /products
    │   ├── upload.go                  ← /images, /images/many
    │   └── response.go                ← paramID, panic, 404, 405
    ├── middleware/
    │   ├── requestid.go               ← ID per request
    │   ├── logger.go                  ← satu baris log per request
    │   ├── errors.go                  ← c.Errors → response JSON
    │   ├── errors_test.go
    │   ├── ratelimit.go               ← batas request per IP
    │   ├── timeout.go                 ← batas waktu per request
    │   └── auth.go                    ← wajib login (JWT)
    ├── model/
    │   ├── product.go                 ← Product, ProductInput, ListQuery
    │   └── user.go                    ← User, AuthInput
    ├── platform/platform.go           ← membuka PostgreSQL, Redis, limiter, logger
    ├── repository/
    │   ├── product.go                 ← interface ProductRepository
    │   ├── gorm.go                    ← produk di PostgreSQL
    │   ├── memory.go                  ← produk di memori (dipakai test)
    │   └── user.go                    ← user di PostgreSQL
    ├── server/
    │   ├── router.go                  ← middleware dan semua route
    │   ├── router_test.go
    │   └── http.go                    ← http.Server dengan batas waktu
    ├── service/
    │   ├── product.go                 ← aturan produk + cache-aside
    │   ├── auth.go                    ← bcrypt dan JWT
    │   └── upload.go                  ← pemeriksaan dan penyimpanan gambar
    └── validation/
        ├── validation.go              ← pesan validasi bahasa Inggris dan Indonesia
        └── validation_test.go
```

Arah ketergantungan hanya satu arah: `handler` memakai `service`, `service` memakai `repository`, dan hanya `di` yang mengenal semuanya.

Klik file di panel **Explorer** untuk melihat kodenya, lalu buka **Penjelasan** untuk keterangan file itu dan langkah slide yang membuatnya. Arahkan kursor ke nama apa pun di kode untuk melihat artinya. Urutan membaca yang disarankan: `config.yaml` dan `model/`, lalu `repository/`, `service/`, `middleware/`, `handler/`, `server/`, `di/`, dan terakhir `cmd/api/main.go`.

## Cara menjalankan

Yang dibutuhkan: Go 1.26, **PostgreSQL**, dan **Redis**.

**1. Siapkan database.** Jalankan sebagai superuser PostgreSQL (misalnya user `postgres`), sama seperti langkah 9:

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Tabel `products` dan `users` dibuat otomatis oleh `AutoMigrate` saat aplikasi start.

**2. Jalankan** dari folder yang berisi `config.yaml`, karena `main.go` membaca `config.yaml` dari folder kerja. Library diunduh otomatis karena `go.mod` dan `go.sum` sudah ada.

```bash
go run ./cmd/api
```

Baris terakhir output saat start:

```text
2026/12/29 11:45:38 listening on :8080
```

Sebelum baris itu, mode debug Gin mencetak peringatan dan daftar semua route.

**3. Kalau PostgreSQL atau Redis tidak di alamat bawaan**, timpa lewat environment variable, tanpa mengubah file. Saat project ini dicoba untuk [docs/curl.md](#gin-project--docs-curl-md), PostgreSQL berjalan di port 15433 dan Redis di port 16390:

```bash
APP_DATABASE_DSN="postgres://toko:toko@localhost:15433/toko?sslmode=disable" \
APP_REDIS_ADDR="localhost:16390" \
go run ./cmd/api
```

Setiap key di `config.yaml` bisa ditimpa dengan cara yang sama: `server.mode` menjadi `APP_SERVER_MODE`, `auth.secret` menjadi `APP_AUTH_SECRET`, dan seterusnya.

**4. Jalankan test.** Test tidak butuh PostgreSQL dan Redis:

```bash
go test ./...
```

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
ok  	toko/internal/middleware	0.008s
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	0.032s
?   	toko/internal/service	[no test files]
ok  	toko/internal/validation	0.004s
```

**5. Setelah mengubah `internal/di/wire.go`**, buat ulang `wire_gen.go`. Jika belum punya perintah `wire`: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
wire ./internal/di
```

Gambar yang di-upload disimpan di folder `uploads/` di folder tempat aplikasi dijalankan.

## Yang perlu diubah untuk production

- **Mode release**: `APP_SERVER_MODE=release`, supaya Gin tidak mencetak daftar route (langkah 29).
- **Secret dari environment**: isi `APP_AUTH_SECRET` dengan teks acak yang panjang, jangan memakai nilai di `config.yaml`.
- **Di belakang proxy** (Nginx, load balancer): ganti `SetTrustedProxies(nil)` dengan IP proxy Anda, supaya rate limit melihat IP client yang benar (langkah 29).
- **Migration, bukan `AutoMigrate`**: skema database dikelola dengan file migration ([Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks)).
- **Health check** untuk load balancer, Docker, atau Kubernetes ([Server, Graceful Shutdown & Konfigurasi](#gin--server)).
- **Refresh token dan logout** kalau token 15 menit terasa terlalu pendek ([Apa itu JWT](#jwt--pengantar)).
- **Object storage** (misalnya S3) untuk gambar kalau server lebih dari satu (langkah 26).
