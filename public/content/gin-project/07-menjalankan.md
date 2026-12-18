Bab ini menunjukkan cara menjalankan project, hasil asli saat dicoba dengan `curl`, dan apa yang perlu diubah sebelum dipakai di production.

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

## Mencoba dengan curl

Semua output di bawah adalah hasil asli dari binary yang berjalan, dengan database kosong di awal. Header `Date`, `Content-Length`, dan `Content-Type` dihilangkan supaya singkat. Header `X-RateLimit-*` ditulis `X-Ratelimit-*` oleh Go karena nama header dinormalkan. Token JWT dipendekkan menjadi `eyJ...`.

**1. Register**

```bash
curl -i -X POST localhost:8080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
HTTP/1.1 201 Created
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59

{"data":{"id":1,"email":"ann@example.com","created_at":"2026-12-18T15:31:09.511552215+07:00"}}
```

Hash password tidak ada di response karena tag `json:"-"`.

**2. Login**

```bash
curl -s -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
{"data":{"access_token":"eyJ...","token_type":"Bearer"}}
```

Simpan token ke variabel supaya langkah berikutnya singkat: `TOKEN=eyJ...`

**3. Membuat produk tanpa token: 401**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 401 Unauthorized
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57

{"error":{"code":"unauthorized","message":"token tidak ada atau tidak valid"}}
```

**4. Body tidak valid: 422 per field**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"ab","price":-5,"stock":1}'
```

```text
HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56

{"error":{"code":"validation_failed","fields":{"name":"min 3","price":"gt 0"},"message":"data tidak valid"}}
```

Nama field di `fields` (`name`, `price`) adalah nama JSON, berkat `UseJSONFieldNames`.

**5. Membuat produk dengan token: 201**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 201 Created
Location: /api/v1/products/1
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821047+07:00","updated_at":"2026-12-18T15:31:09.594821047+07:00"}}
```

**6. Ambil produk dua kali: MISS lalu HIT**

```bash
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 52

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 51

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}
```

Request pertama membaca PostgreSQL dan mengisi Redis. Request kedua dilayani Redis. Waktu di `created_at` kehilangan digit terakhir karena PostgreSQL menyimpan mikrodetik, sedangkan response `POST` masih membawa nanodetik dari Go.

**7. Update membatalkan cache**

```bash
curl -i -X PUT localhost:8080/api/v1/products/1 \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":50000,"stock":18}'
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 50

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698145+07:00"}}

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 49

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 48

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}
```

GET setelah `PUT` adalah `MISS` dengan **harga baru** (`50000`), lalu `HIT`. Tidak ada data lama yang tersisa.

**8. Daftar dengan pagination** (di database ada 3 produk: dua lagi dibuat dengan cara yang sama, `Teh Tarik` dan `Gula Aren`)

```bash
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=2&per_page=2"
curl -i "localhost:8080/api/v1/products?page=0"
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 47

{"data":{"items":[{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"},{"id":2,"name":"Teh Tarik","price":15000,"stock":50,"created_at":"2026-12-18T15:31:09.60322+07:00","updated_at":"2026-12-18T15:31:09.60322+07:00"}],"page":1,"per_page":2,"total":3}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 46

(body sama dengan di atas)

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45

{"data":{"items":[{"id":3,"name":"Gula Aren","price":20000,"stock":30,"created_at":"2026-12-18T15:31:09.610957+07:00","updated_at":"2026-12-18T15:31:09.610957+07:00"}],"page":2,"per_page":2,"total":3}}

HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44

{"error":{"code":"validation_failed","fields":{"page":"gte 1"},"message":"data tidak valid"}}
```

Setiap halaman punya cache sendiri (`page1`, `page2`). Error validasi query string memakai nama dari tag `form` (`page`).

**9. Login berulang sampai 429**

```bash
curl -i -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"wrong-password"}'
```

Dijalankan 6 kali. Satu login berhasil sudah terjadi di langkah 2, jadi jatah 5 habis di percobaan kelima:

```text
HTTP/1.1 401 Unauthorized                (percobaan 1)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 3

{"error":{"code":"invalid_credentials","message":"email atau password salah"}}

HTTP/1.1 401 Unauthorized                (percobaan 2: Remaining 2, percobaan 3: Remaining 1)

HTTP/1.1 401 Unauthorized                (percobaan 4)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"invalid_credentials","message":"email atau password salah"}}

HTTP/1.1 429 Too Many Requests           (percobaan 5, dan 6 sama)
Retry-After: 12
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"rate_limited","message":"terlalu banyak request"}}
```

`PerMinute(5)` berarti boleh 5 request sekaligus, lalu jatah kembali satu per 12 detik. Itu sebabnya `Retry-After` bernilai `12` (detik).

**10. Health check**

```bash
curl -i localhost:8080/healthz
```

```text
HTTP/1.1 200 OK

{"database":"ok","redis":"ok"}
```

Jika PostgreSQL atau Redis tidak bisa dijangkau, statusnya `503` dan bagian yang bermasalah berisi `"down"`. Server juga berhenti dengan bersih saat menerima `SIGTERM`:

```text
INFO shutting down
```

### Hal yang bisa dilihat dari output

- Satu bentuk error untuk semua kegagalan: `{"error": {"code", "message", "fields"?}}`. Client cukup satu parser.
- `404` untuk data yang tidak ada dan `409` untuk email kembar datang dari error domain, bukan dari handler.
- Redis menyimpan hitungan rate limit dengan awalan `rate:` (key `rate:shop:rl:login:::1`, karena `curl` ke `localhost` memakai IPv6). Key cache ada di bawah `shop:product...`, dan setelah ada tulisan, versi daftar naik (`shop:products:list:v4:...` menjadi `v5`).
- GORM secara bawaan mencetak `record not found` sebagai error di log untuk setiap `First` yang tidak menemukan data. Padahal itu `404` biasa, jadi `platform.go` mematikan logger GORM dan membiarkan `ErrorHandler` yang mencatat error sungguhan.

## Yang perlu diubah untuk production

- **Migration, bukan `AutoMigrate`.** Skema database dikelola dengan file migration yang punya versi ([PostgreSQL: Tabel](#postgresql--tabel), [Koneksi GORM](#gorm--koneksi)).
- **Rahasia dari secret manager.** `APP_JWT_SECRET` dan password database jangan ditulis di file atau di riwayat shell ([Env](#viper--env)).
- **Token lebih pendek + refresh token, dan cara mencabut token.** Access token berlaku 15 menit dan tidak bisa dicabut sebelum habis. Tambahkan refresh token dan daftar cabut jika dibutuhkan ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy dan IP client.** Rate limit per IP hanya benar jika `ClientIP()` benar. Isi `SetTrustedProxies` dengan proxy Anda ([Server](#gin--server), [Kesalahan Umum Rate Limit](#rate-limit--kesalahan-umum)).
- **TLS.** Jalankan lewat HTTPS, langsung atau di balik proxy ([Server](#gin--server)).
- **Cache yang lebih rapi.** Pertimbangkan perlindungan cache stampede pada data yang sangat sering dibaca ([Masalah Klasik Caching](#caching--masalah-klasik)).
- **Tes.** Tambahkan tes handler dengan `httptest` dan repository palsu ([Testing](#gin--testing)).
- **Log dan monitoring.** Tambahkan log request dan metrik. Bab ini sengaja tidak memuatnya agar tetap pendek.
