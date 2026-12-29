Koleksi ini menggabungkan hampir semua materi di Go Backend Codex menjadi **satu project kecil yang bisa dijalankan**: API toko online dengan satu resource, **products**, ditambah register dan login. Project sengaja dibuat sederhana: satu resource, satu jenis token, tanpa role, tanpa refresh token.

Yang dipakai, dan semuanya benar-benar dijalankan:

- **Gin** untuk HTTP, **binding tag Gin** (validator v10) untuk validasi;
- **Viper** untuk konfigurasi (`config.yaml` + environment variable);
- **Wire** untuk merakit semua objek, dengan `wire_gen.go` hasil generate asli;
- **GORM + PostgreSQL** untuk data;
- **Redis** untuk cache-aside produk, dan **redis_rate** untuk rate limit per IP;
- **JWT** (HS256) untuk login, dan **bcrypt** untuk password.

Semua kode di koleksi ini sudah dibangun dan dijalankan dengan Go 1.26, `gofmt` dan `go vet` bersih, dan `wire` menghasilkan file yang sama persis saat dijalankan ulang. Status code, header, dan JSON di [docs/curl.md](#gin-project--docs-curl-md) adalah hasil asli `curl` ke binary yang sedang berjalan dengan PostgreSQL 16 dan Redis sungguhan.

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
    {"nodes": ["mw"], "text": "Middleware berjalan berurutan: Recovery, ErrorHandler, RateLimit, lalu Auth (hanya route tulis)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Handler membaca dan memvalidasi input dengan binding."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "panggil"}, "text": "Handler memanggil service, tempat aturan bisnis: bcrypt, JWT, dan cache-aside."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "cek"}, "text": "Untuk produk, service memakai Redis sebagai cache."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "panggil"}, "text": "Untuk data dari database, service memanggil repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "Repository menjalankan query GORM ke PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Handler menulis response ke client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "Kalau ada error, handler hanya memanggil `c.Error(err)`, dan middleware `ErrorHandler` mengubahnya menjadi status code dan JSON."}
  ]
}
```

Error tidak ditulis di handler. Handler hanya memanggil `c.Error(err)`, dan satu middleware `ErrorHandler` mengubahnya menjadi status code dan JSON.

| Kebutuhan | Library | Ada di | Bab yang menjelaskan |
|---|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server.go`, `middleware.go`, `handler.go` | [Pengantar](#gin--pengantar), [Middleware](#gin--middleware), [Server](#gin--server) |
| Validasi | tag `binding` Gin (validator v10) | `handler.go`, `middleware.go` | [Pengantar](#gin-validation--pengantar), [Binding Sumber](#gin-validation--binding-sumber), [Error Handling](#gin-validation--error-handling) |
| Konfigurasi | `viper` v1.21.0 | `config.go`, `config.yaml` | [Pengantar](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal) |
| Dependency injection | `wire` v0.7.0 | `internal/di/` | [Pengantar](#wire--pengantar), [Provider Set](#wire--provider-set), [Binding Interface](#wire--binding-interface), [Error & Cleanup](#wire--error-cleanup) |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform.go`, `repository.go`, `model.go` | [Koneksi](#gorm--koneksi), [Model & Tag](#gorm--model-tag), [PostgreSQL](#postgresql--pengantar) |
| Cache | `go-redis/v9` v9.24.1 | `service.go` | [Cache-Aside](#caching--cache-aside), [Invalidasi](#caching--invalidasi), [Key & TTL](#caching--key-ttl), [Redis String](#redis--string) |
| Rate limit | `redis_rate/v10` v10.0.1 | `middleware.go` | [Middleware](#rate-limit--middleware), [Library](#rate-limit--library) |
| Autentikasi | `jwt/v5` v5.3.1 + `x/crypto` bcrypt | `service.go`, `middleware.go` | [Membuat Token](#jwt--membuat-token), [Verifikasi](#jwt--verifikasi), [Middleware](#jwt--middleware) |

Endpoint yang dibuat:

| Method | Path | Akses | Keterangan |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | publik | buat user |
| `POST` | `/api/v1/auth/login` | publik, **5 per menit per IP** | mengembalikan access token |
| `GET` | `/api/v1/products` | publik, di-cache | daftar, `?page=&per_page=` |
| `GET` | `/api/v1/products/:id` | publik, di-cache | satu produk |
| `POST` | `/api/v1/products` | **JWT** | buat produk |
| `PUT` | `/api/v1/products/:id` | **JWT** | ubah produk |
| `DELETE` | `/api/v1/products/:id` | **JWT** | hapus produk |
| `GET` | `/healthz` | publik | cek PostgreSQL dan Redis |

Semua route di bawah `/api/v1` dibatasi **60 request per menit per IP**.

## Struktur folder

```text
shop/
├── cmd/api/main.go                   ← memuat config, membuat app lewat Wire, graceful shutdown
├── config.yaml                       ← nilai bawaan (rahasia datang dari environment)
├── go.mod
└── internal/
    ├── config/config.go              ← Viper: file + env, Unmarshal, cek nilai wajib
    ├── model/model.go                ← User, Product (tag GORM) dan error domain
    ├── repository/repository.go      ← interface + implementasi GORM
    ├── platform/platform.go          ← koneksi PostgreSQL dan Redis (+ cleanup)
    ├── service/service.go            ← AuthService (bcrypt, JWT) dan ProductService (cache-aside)
    ├── middleware/middleware.go      ← ErrorHandler, Auth (JWT), RateLimit
    ├── handler/handler.go            ← handler auth, products, health
    ├── server/server.go              ← router dan http.Server
    └── di/
        ├── app.go                    ← struct App
        ├── wire.go                   ← daftar provider (build tag wireinject)
        └── wire_gen.go               ← dihasilkan oleh perintah wire
```

Arah ketergantungan satu arah: `handler` memakai `service`, `service` memakai `repository`, dan hanya `di` yang tahu semuanya. Cara membagi project seperti ini dibahas di [Struktur Proyek](#gin--struktur-proyek).

Klik file di panel **Explorer** untuk melihat kodenya. Penjelasan setiap file ada di panel **Penjelasan** di bawah kode. Urutan membaca yang disarankan: dari yang paling bawah (`config.yaml`, `config.go`) ke yang paling atas (`cmd/api/main.go`).

## Cara menjalankan

Yang dibutuhkan: Go 1.26, **PostgreSQL 16** dan **Redis** yang bisa dijangkau dari mesin Anda, dan database kosong bernama `shop`.

**1. Siapkan module.**

```bash
go mod init example.com/shop
go get github.com/gin-gonic/gin@v1.12.0 \
       github.com/spf13/viper@v1.21.0 \
       github.com/google/wire@v0.7.0 \
       gorm.io/gorm@v1.31.2 \
       gorm.io/driver/postgres@v1.6.3 \
       github.com/redis/go-redis/v9@v9.24.1 \
       github.com/go-redis/redis_rate/v10@v10.0.1 \
       github.com/golang-jwt/jwt/v5@v5.3.1 \
       golang.org/x/crypto
go mod tidy
```

**2. Buat `wire_gen.go`** (sekali, dan ulangi setiap provider berubah). Jika belum punya perintah `wire`: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
cd internal/di && wire && cd ../..
```

**3. Isi environment variable.** Hanya dua yang wajib. Sisanya sudah punya nilai di `config.yaml`.

| Variable | Wajib | Contoh |
|---|---|---|
| `APP_DATABASE_DSN` | ya | `host=localhost port=5432 user=shop password=rahasia dbname=shop sslmode=disable` |
| `APP_JWT_SECRET` | ya, minimal 32 karakter | hasil `openssl rand -hex 32` |
| `APP_REDIS_ADDR` | tidak | `localhost:6379` (bawaan) |
| `APP_SERVER_ADDR` | tidak | `:8080` (bawaan) |

```bash
export APP_DATABASE_DSN="host=localhost port=5432 user=shop password=rahasia dbname=shop sslmode=disable"
export APP_JWT_SECRET="$(openssl rand -hex 32)"
```

**4. Jalankan** dari folder yang berisi `config.yaml`, karena `main.go` membaca `config.yaml` dari folder kerja.

```bash
go run ./cmd/api
```

```text
INFO listening addr=:8080
```

Jika secret kosong, aplikasi langsung berhenti dengan pesan yang jelas:

```text
ERROR fatal err="jwt.secret (APP_JWT_SECRET) must be at least 32 characters"
```

## Yang perlu diubah untuk production

- **Migration, bukan `AutoMigrate`.** Skema database dikelola dengan file migration yang punya versi ([PostgreSQL: Tabel](#postgresql--tabel), [Koneksi GORM](#gorm--koneksi)).
- **Rahasia dari secret manager.** `APP_JWT_SECRET` dan password database jangan ditulis di file atau di riwayat shell ([Env](#viper--env)).
- **Token lebih pendek + refresh token, dan cara mencabut token.** Access token berlaku 15 menit dan tidak bisa dicabut sebelum habis. Tambahkan refresh token dan daftar cabut jika dibutuhkan ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy dan IP client.** Rate limit per IP hanya benar jika `ClientIP()` benar. Isi `SetTrustedProxies` dengan proxy Anda ([Server](#gin--server), [Kesalahan Umum Rate Limit](#rate-limit--kesalahan-umum)).
- **TLS.** Jalankan lewat HTTPS, langsung atau di balik proxy ([Server](#gin--server)).
- **Cache yang lebih rapi.** Pertimbangkan perlindungan cache stampede pada data yang sangat sering dibaca ([Masalah Klasik Caching](#caching--masalah-klasik)).
- **Tes.** Tambahkan tes handler dengan `httptest` dan repository palsu ([Testing](#gin--testing)).
- **Log dan monitoring.** Tambahkan log request dan metrik. Bab ini sengaja tidak memuatnya agar tetap pendek.
