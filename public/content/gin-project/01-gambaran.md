Koleksi ini menggabungkan hampir semua materi di Go Backend Codex menjadi **satu project kecil yang bisa dijalankan**: API toko dengan satu resource, **products**, ditambah register dan login. Project sengaja dibuat sederhana: satu resource, satu jenis token, tanpa role, tanpa refresh token.

Yang dipakai, dan semuanya benar-benar dijalankan:

- **Gin** untuk HTTP, **binding tag Gin** (validator v10) untuk validasi;
- **Viper** untuk konfigurasi (`config.yaml` + environment variable);
- **Wire** untuk merakit semua objek, dengan `wire_gen.go` hasil generate asli;
- **GORM + PostgreSQL** untuk data;
- **Redis** untuk cache-aside produk, dan **redis_rate** untuk rate limit per IP;
- **JWT** (HS256) untuk login, dan **bcrypt** untuk password.

Semua kode di koleksi ini sudah dibangun dan dijalankan dengan Go 1.26, `gofmt` dan `go vet` bersih, dan `wire` menghasilkan file yang sama persis saat dijalankan ulang. Status code, header, dan JSON di bab [Menjalankan & Mencoba](#gin-project--menjalankan) adalah hasil asli `curl` ke binary yang sedang berjalan dengan PostgreSQL 16 dan Redis sungguhan.

## Gambaran besar

Satu request melewati lapisan yang sama setiap kali:

```text
client
  |
  v
Gin router --> middleware: Recovery -> ErrorHandler -> RateLimit -> Auth (hanya route tulis)
  |
  v
handler        baca + validasi input (binding), panggil service, tulis response
  |
  v
service        aturan bisnis: bcrypt, JWT, cache-aside
  |
  +--> Redis        cache produk, hitungan rate limit
  |
  v
repository     query GORM
  |
  v
PostgreSQL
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

Semua file ditampilkan **utuh** di bab-bab berikutnya, dalam urutan dari yang paling bawah (config) ke yang paling atas (main).
