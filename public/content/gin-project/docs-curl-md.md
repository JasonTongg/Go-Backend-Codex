Hasil asli saat project ini dicoba dengan `curl`, langkah demi langkah. Cara menjalankannya ada di [README.md](#gin-project--readme-md).

Cara mencobanya:

- Server dijalankan dengan `config.yaml` apa adanya. Hanya alamat PostgreSQL 16 dan Redis yang diisi lewat `APP_DATABASE_DSN` dan `APP_REDIS_ADDR`. Database kosong di awal.
- Semua output di bawah adalah hasil asli. Dari output `curl -i`, header `Date` dan `Content-Length` dihilangkan supaya singkat.
- Go menulis nama header dalam bentuk baku: `X-RateLimit-Remaining` menjadi `X-Ratelimit-Remaining`, `X-Request-ID` menjadi `X-Request-Id`. Isinya sama.
- `-w ' [%{http_code}]\n'` menambahkan status code di akhir baris, misalnya `[201]`.

## 1. Register

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 59
X-Request-Id: 66d60f8c8fe1c8ec

{"id":1,"email":"budi@example.com"}
```

Hash password tidak ada di response karena tag `json:"-"` di `model.User`. Di database, yang tersimpan adalah hash bcrypt 60 karakter yang diawali `$2a$10$` (dicek dengan `psql`).

## 2. Email yang sama: 409

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 58
X-Request-Id: cacdbe49c3c18036

{"error":{"code":"email_taken","message":"email already registered"}}
```

## 3. Input tidak valid: 400 per field, bahasa Inggris atau Indonesia

Tanpa header `Accept-Language`, pesannya bahasa Inggris:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -H 'Accept-Language: id' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

Dengan `Accept-Language: id`, kalimat di `fields` menjadi bahasa Indonesia. Nama field (`email`, `password`) diambil dari tag `json`.

## 4. Login gagal: 401 yang sama

Password salah, lalu email yang tidak terdaftar:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salah1234"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

Jawabannya sama persis, jadi orang luar tidak bisa menebak email mana yang terdaftar.

## 5. Login

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NTIwNDU0LCJpYXQiOjE3OTg1MTk1NTR9.8c5sYuwzEybnem6GDJxJd06ZUjZVxlmlvSkEKQg5cLw"} [200]
```

Bagian tengah token (payload) berisi `{"sub":"1","exp":1798520454,"iat":1798519554}`: ID user 1, dan `exp` tepat 900 detik (15 menit) setelah `iat`. Simpan token ke variabel supaya perintah berikutnya singkat:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .token)
```

## 6. Membuat produk tanpa token: 401

```bash
curl -i -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 401 Unauthorized
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 51
X-Request-Id: 5dbd23abbc79bdb4

{"error":{"code":"unauthorized","message":"login required"}}
```

## 7. Body salah: validasi dan JSON rusak

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{bad'
```

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

JSON yang rusak bukan error validasi, jadi jawabannya `bad_request` tanpa `fields`.

## 8. Membuat produk

```bash
curl -i -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 48
X-Request-Id: 26f2b91065e1fc42

{"id":1,"name":"Kopi","price":20000}
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"  Teh  ","price":15000}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi Susu","price":25000}'
```

```text
{"id":2,"name":"Teh","price":15000} [201]
{"id":3,"name":"Kopi Susu","price":25000} [201]
```

Spasi di awal dan akhir `"  Teh  "` dibuang oleh service (`strings.TrimSpace`).

## 9. Daftar produk

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"Kopi Susu","price":25000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=kopi&limit=1'
```

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit must be 1 or greater"},"message":"input is not valid"}} [400]
```

`q=kopi` cocok dengan "Kopi" dan "Kopi Susu" (`ILIKE`, tidak peduli huruf besar/kecil), lalu `limit=1` hanya mengambil yang pertama.

## 10. Satu produk: MISS lalu HIT

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 42
X-Request-Id: edac2a62436de5de

{"id":1,"name":"Kopi","price":20000}
```

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Remaining: 41
X-Request-Id: ae6425fd356f83e7

{"id":1,"name":"Kopi","price":20000}
```

Yang pertama dibaca dari database (`MISS`) lalu disimpan ke Redis; yang kedua langsung dari Redis (`HIT`). Isi Redis saat itu (Redis berjalan di port 16390):

```bash
redis-cli -p 16390 keys '*'
redis-cli -p 16390 get product:1
redis-cli -p 16390 ttl product:1
```

```text
rate:::1
product:1
{"id":1,"name":"Kopi","price":20000}
60
```

`product:1` adalah cache produk dengan TTL 60 detik (`cache.ttl`). `rate:::1` adalah hitungan rate limit untuk IP `::1` (localhost IPv6).

## 11. Mengubah produk: cache dihapus

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/1 -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi Gayo","price":45000}'
curl -s -D - localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi Gayo","price":45000} [200]
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 39
X-Request-Id: f4e458dc40b5fb33

{"id":1,"name":"Kopi Gayo","price":45000}
```

Setelah `PUT`, key `product:1` dihapus, jadi `GET` berikutnya kembali `MISS` dan membaca data baru, bukan data lama dari cache.

## 12. Menghapus produk

```bash
curl -i -X DELETE localhost:8080/products/2 -H "Authorization: Bearer $TOKEN"
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Remaining: 38
X-Request-Id: f83c1a9a53ed9014
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/2
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2 -H "Authorization: Bearer $TOKEN"
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

204 berarti berhasil tanpa body. Setelah dihapus, `GET` dan `DELETE` yang sama menjawab 404. `id` yang bukan angka menjawab 400.

## 13. Upload satu gambar

`kopi.png` adalah PNG asli berukuran 99 byte:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/f98bb118e294a195.png"} [201]
```

```bash
curl -s -D - -o got.png localhost:8080/uploads/f98bb118e294a195.png
```

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 99
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 04:45:55 GMT
X-Ratelimit-Remaining: 31
X-Request-Id: f6019fb69a7253df
```

Nama file baru acak, bukan `kopi.png`. File yang diunduh lagi sama persis byte demi byte dengan aslinya (dicek dengan `cmp`). Di sini `Content-Length` sengaja tidak dihilangkan: 99 byte, sama dengan ukuran `kopi.png`.

## 14. Upload yang ditolak, dan upload banyak file

Setiap baris dikirim dengan `curl -s -w ' [%{http_code}]\n'` ke `localhost:8080`, dengan token kecuali baris pertama. `virus.png` berisi teks `echo hacked`, `besar.png` berukuran 3.000.008 byte (diawali tanda PNG).

| Yang dikirim | Status | Response |
|---|---|---|
| `-F image=@kopi.png` ke `/images`, **tanpa** token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `-F image=@virus.png` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `-F image=@besar.png` | 413 | `{"error":{"code":"file_too_large","message":"besar.png: each file must be at most 2097152 bytes"}}` |
| `-F title=kopi` (form tanpa file) | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| body JSON `{}` | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| `-F images=@kopi.png -F images=@teh.png` ke `/images/many` | 201 | `{"urls":["/uploads/65d7ac2895b314f5.png","/uploads/bfbef12cc6ab4f3f.png"]}` |
| 6 × `-F images=@kopi.png` ke `/images/many` | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| `-F images=@kopi.png -F images=@virus.png` ke `/images/many` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |

Isi folder `uploads/` setelah semua percobaan di atas:

```bash
ls uploads
```

```text
65d7ac2895b314f5.png
bfbef12cc6ab4f3f.png
f98bb118e294a195.png
```

Hanya tiga file dari upload yang berhasil. Baris terakhir tabel (`kopi.png` + `virus.png`) tidak menyimpan apa pun, walaupun `kopi.png` sendiri valid: semua file diperiksa dulu, baru disimpan.

## 15. Route tidak ada dan method salah

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
curl -s -w ' [%{http_code}]\n' -X PATCH localhost:8080/products
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
{"error":{"code":"method_not_allowed","message":"method not allowed"}} [405]
```

## 16. CORS: preflight dari browser

Browser bertanya dulu dengan `OPTIONS` sebelum memanggil API dari website lain. Dari origin yang ada di `cors.origins`:

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: Content-Type, Authorization'
```

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Headers: Content-Type,Authorization
Access-Control-Allow-Methods: GET,POST,PUT,DELETE
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Max-Age: 600
Allow: GET, POST
Vary: Origin
Vary: Access-Control-Request-Method
Vary: Access-Control-Request-Headers
X-Request-Id: fab58b74626c7851
```

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://jahat.example' \
  -H 'Access-Control-Request-Method: POST'
```

```text
HTTP/1.1 403 Forbidden
Allow: GET, POST
X-Request-Id: 64653f7c8f375f9c
```

Origin lain ditolak 403 tanpa header `Access-Control-Allow-Origin`, jadi browser tidak akan mengirim request sebenarnya. `Access-Control-Max-Age: 600` berasal dari `MaxAge: 10 * time.Minute`.

## 17. Request ID dari client

```bash
curl -s -D - -o /dev/null -H 'X-Request-ID: coba-123' localhost:8080/products/3
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 23
X-Request-Id: coba-123
```

ID dari client dipakai dan dikirim balik. Baris log server untuk request ini:

```text
time=2026-12-29T11:45:55.120+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=2.530231ms request_id=coba-123
```

## 18. Rate limit: 429

70 request beruntun dari IP yang sama. Jatah 60 per menit sudah terpakai sebagian oleh percobaan sebelumnya:

```bash
for i in $(seq 1 70); do curl -s -o /dev/null -w '%{http_code} ' localhost:8080/products; done
```

```text
200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429
```

```bash
curl -i localhost:8080/products
```

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 1
X-Ratelimit-Remaining: 0
X-Request-Id: b387d44b6a0213bc

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`Retry-After: 1`: 60 per menit berarti satu jatah baru setiap detik.

## 19. Log server

Middleware `Logger` menulis satu baris per request. Beberapa baris asli dari percobaan di atas:

```text
time=2026-12-29T11:45:54.591+07:00 level=INFO msg=request method=POST path=/auth/register route=/auth/register status=201 latency=68.096581ms request_id=66d60f8c8fe1c8ec
time=2026-12-29T11:45:54.656+07:00 level=WARN msg=request method=POST path=/auth/register route=/auth/register status=409 latency=57.997857ms request_id=cacdbe49c3c18036
time=2026-12-29T11:45:54.948+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.97306ms request_id=edac2a62436de5de
time=2026-12-29T11:45:54.955+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.017355ms request_id=ae6425fd356f83e7
time=2026-12-29T11:45:55.091+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=461.761µs request_id=3b3076dcc5b16770
time=2026-12-29T11:46:04.032+07:00 level=WARN msg=request method=GET path=/products route=/products status=429 latency=405.595µs request_id=b387d44b6a0213bc
```

Status 4xx ditulis `WARN`. Register lama (sekitar 60 ms) karena bcrypt memang sengaja lambat. Request kedua ke `/products/1` (HIT) lebih cepat dari yang pertama (MISS). Alamat tanpa route punya `route=""`.

## 20. Graceful shutdown

Server dihentikan dengan `kill -TERM <pid>`. Dua baris terakhir log:

```text
2026/12/29 11:46:23 shutting down...
2026/12/29 11:46:23 server stopped
```
