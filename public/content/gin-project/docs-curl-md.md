Hasil asli saat project ini dicoba dengan `curl`, langkah demi langkah. Cara menjalankannya ada di [README.md](#gin-project--readme-md).

Cara mencobanya:

- Server dijalankan dari salinan project dengan `config.yaml` apa adanya. Hanya alamat PostgreSQL 16 dan Redis yang diisi lewat `APP_DATABASE_DSN` dan `APP_REDIS_ADDR`, dan `APP_AUTH_SECRET` diisi teks acak. Database dan Redis kosong di awal.
- Semua output di bawah adalah hasil asli. Dari output `curl -i`, header `Date` dan `Content-Length` dihilangkan supaya singkat.
- Go menulis nama header dalam bentuk baku: `X-RateLimit-Remaining` menjadi `X-Ratelimit-Remaining`, `X-Request-ID` menjadi `X-Request-Id`. Isinya sama.
- `-w ' [%{http_code}]\n'` menambahkan status code di akhir baris, misalnya `[201]`.
- `localhost` di komputer ini menjawab lewat IPv6, jadi IP client yang terlihat server adalah `::1`.

## 1. Start: migration jalan otomatis

```bash
go run ./cmd/api
```

```text
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00001_create_products.sql (14.03ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00002_add_product_timestamps.sql (7.68ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00003_create_users.sql (19.53ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (5.8ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00005_add_product_image.sql (11.46ms)"
time=2026-12-29T16:02:38.160+07:00 level=INFO msg=listening addr=:8080
```

Database masih kosong, jadi kelima file migration dijalankan berurutan. Saat start berikutnya, file yang sudah tercatat di tabel `goose_db_version` dilewati. Di antara baris-baris ini, mode debug Gin juga mencetak peringatan dan daftar route.

## 2. Register

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 9e802126384f4532

{"id":1,"email":"budi@example.com","role":"customer"}
```

Setiap user baru mendapat role `customer`. Hash password tidak ada di response karena tag `json:"-"` di `model.User`. Akun kedua, `ani@example.com`, dibuat dengan cara yang sama dan mendapat id 2.

## 3. Email yang sama: 409

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"email_taken","message":"email already registered"}} [409]
```

## 4. Input tidak valid: satu objek per field, dalam bahasa client

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}} [400]
```

Request yang sama dengan `Accept-Language: id`:

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -H 'Accept-Language: id' -d '{"email":"budi","password":"123"}'
```

```text
HTTP/1.1 400 Bad Request
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55
X-Request-Id: a316a4a666645c28

{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
```

`field`, `rule`, dan `param` sama di semua bahasa, jadi program client bisa membacanya tanpa memahami kalimat. Hanya `message` yang berubah. `Content-Language: id` memberi tahu bahasa jawabannya.

## 5. Login gagal: 401 yang sama

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"tidakada@example.com","password":"salahsalah"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

Password salah dan email yang tidak terdaftar dijawab sama persis. Lamanya juga mirip, karena untuk email yang tidak terdaftar bcrypt tetap dijalankan dengan hash palsu.

## 6. Login

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTM1ODU4LCJpYXQiOjE3OTg1MzQ5NTh9.vjNx6RboLQfMWCppLhE4XHzzKX2ChipB07sJTvlE3p0","refresh_token":"TQMPVRPPFT5IBJJ6BN67DW3RK3","token_type":"Bearer","expires_in":900}
```

Bagian tengah access token (payload), di-decode dengan `base64 -d`:

```text
{"role":"customer","sub":"1","exp":1798535858,"iat":1798534958}
```

Access token berlaku 900 detik (15 menit). Refresh token adalah 26 huruf acak yang dipakai di bagian 15. Di perintah berikutnya, access token disimpan di variabel terminal: `TOK` untuk budi, `CT` untuk ani.

## 7. Customer tidak boleh menulis produk: 403

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Kopi","price":20000}'
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Admin pertama dibuat langsung di database, lalu budi login lagi supaya token barunya membawa role baru:

```bash
psql -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
psql -c 'SELECT id, email, role FROM users ORDER BY id'
```

```text
UPDATE 1
 id |      email       |   role   
----+------------------+----------
  1 | budi@example.com | admin
  2 | ani@example.com  | customer
(2 rows)
```

Payload token budi setelah login lagi:

```text
{"role":"admin","sub":"1","exp":1798535858,"iat":1798534958}
```

## 8. Tanpa token, atau token palsu: 401

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer abc' -d '{"name":"Kopi","price":20000}'
```

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

## 9. Body salah: validasi dan JSON rusak

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"","price":-5}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{bad'
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}} [400]
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

JSON yang rusak bukan error validasi, jadi jawabannya `bad_request` tanpa `fields`.

## 10. Membuat produk

```bash
curl -i -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56
X-Request-Id: b1662c4fdf87a14c

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.03829+07:00"}
```

Dengan cara yang sama dibuat Teh (id 2), Susu (3), Roti (4), dan Teh Tarik (5). `created_at` dan `updated_at` diisi otomatis. `image_url` tidak ikut dikirim selama masih kosong (`omitempty`).

## 11. Daftar produk: halaman demi halaman

```bash
curl -s 'localhost:8080/products?limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?after_id=2&limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?after_id=5&limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?q=teh' | jq -c 'map(.name)'
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
[1,2]
[3,4]
[]
["Teh","Teh Tarik"]
{"error":{"code":"validation_failed","fields":[{"field":"limit","rule":"min","param":"1","message":"limit must be 1 or greater"}],"message":"input is not valid"}} [400]
```

Halaman berikutnya diminta dengan `after_id` = id terakhir yang sudah diterima. Daftar kosong `[]` berarti sudah habis. `jq` hanya dipakai untuk meringkas output: response aslinya berisi produk lengkap.

## 12. Satu produk: MISS lalu HIT

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 42
X-Request-Id: 692c81ae636068f5

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.03829+07:00"}
```

Request kedua untuk produk yang sama menjawab `X-Cache: HIT`: datanya diambil dari Redis, bukan dari PostgreSQL. Isi Redis saat itu:

```bash
redis-cli --scan --pattern 'toko:*'
redis-cli ttl toko:product:v2:1
```

```text
toko:refresh:265ba4b55c4a8be8c85a80c5e819cd9290fe920fde5a25dc216be722eda636b3
toko:product:v2:1
toko:refresh:fbc023f5f89789234d6c204c0831edab16d190c8cd205d27fae52a6f99c50a80
toko:refresh:6168419dc4106fcbaa1738cb2b1070fec658feba794a37b3226d8998fc791422
62
```

- `toko:product:v2:1`: awalan aplikasi, versi bentuk data, lalu id produk.
- TTL-nya 62 detik: 60 detik dari `cache.ttl` ditambah sedikit acak (kurang dari 10%), supaya key yang dibuat bersamaan tidak habis bersamaan.
- Tiga key `toko:refresh:...` adalah refresh token dari tiga login tadi. Yang disimpan hash SHA-256-nya, bukan token-nya.

## 13. Produk yang tidak ada juga diingat sebentar

```bash
curl -s -D - -o /dev/null localhost:8080/products/99 | grep -i x-cache
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
curl -s -D - -o /dev/null localhost:8080/products/99 | grep -i x-cache
redis-cli get toko:product:v2:99
```

```text
X-Cache: MISS
{"error":{"code":"not_found","message":"product not found"}} [404]
X-Cache: HIT
-
```

Isi `-` artinya "produk ini tidak ada". Selama 10 detik (`cache.negative_ttl`), request untuk id 99 dijawab 404 dari Redis tanpa ke database.

## 14. Mengubah dan menghapus produk

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Susu Coklat","price":21000}'
curl -s -D - -o /dev/null localhost:8080/products/3 | grep -i x-cache
```

```text
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-29T16:02:39.068599+07:00","updated_at":"2026-12-29T16:02:39.261856+07:00"} [200]
X-Cache: MISS
```

`updated_at` berubah, dan cache produk 3 langsung dihapus, jadi GET berikutnya `MISS` dan membaca data baru.

```bash
curl -i -X DELETE localhost:8080/products/4 -H "Authorization: Bearer $TOK"
curl -s -w ' [%{http_code}]\n' localhost:8080/products/4
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/4 -H "Authorization: Bearer $CT"
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 50
X-Request-Id: 032b5e23db60b213

{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

204 berarti berhasil tanpa body. Ani (customer) ditolak 403 sebelum produknya dicari.

## 15. Refresh token dan logout

Refresh token dari login budi (`$RT`) ditukar dengan pasangan token baru, lalu dicoba sekali lagi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT\"}"
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTM1ODU5LCJpYXQiOjE3OTg1MzQ5NTl9.vQr9y0vTydBIqhAAZauffjNOoqdmLnS8cDOMEQwLLis","refresh_token":"ORGMOLU3MBZ5TVH37KBRZNGBAM","token_type":"Bearer","expires_in":900} [200]
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

- Setiap refresh token hanya bisa dipakai sekali. Yang kedua kali ditolak.
- Role di access token baru dibaca ulang dari database, jadi selalu role terbaru (payload `eyJyb2xlIjoiYWRtaW4i...` = `{"role":"admin",...`).

Logout dengan refresh token yang baru (`$RT2`):

```bash
curl -i -X POST localhost:8080/auth/logout -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT2\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT2\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -H 'Accept-Language: id' -d '{}'
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 32
X-Request-Id: a6e735bfe6c7b7ac

{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
{"error":{"code":"validation_failed","fields":[{"field":"refresh_token","rule":"required","message":"refresh_token wajib diisi"}],"message":"input tidak valid"}} [400]
```

Setelah logout, refresh token itu tidak bisa dipakai lagi. Access token yang sudah ada tetap berlaku sampai habis (paling lama 15 menit).

## 16. Upload gambar

Dijalankan dari folder yang berisi `kopi.png`, `teh.png`, `virus.png` (file teks yang diberi nama `.png`), dan `besar.jpg` (3 MB):

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $CT" -F image=@kopi.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -H 'Accept-Language: id' -F image=@besar.jpg localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" \
  $(for i in 1 2 3 4 5 6; do echo -F images=@kopi.png; done) localhost:8080/images/many
ls uploads | wc -l
```

```text
{"url":"/uploads/7ef0503c9c666c22.png"} [201]
{"urls":["/uploads/2bc5f19e7fb002b2.png","/uploads/5fcca6a535392eb5.png"]} [201]
{"error":{"code":"forbidden","message":"admin only"}} [403]
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
3
```

- Setiap file mendapat nama acak, jadi nama dari client tidak pernah dipakai.
- `virus.png` ditolak karena isinya yang dicek, bukan nama file-nya.
- Pesan yang punya isian (nama file, batas ukuran) juga diterjemahkan.
- Di folder `uploads` hanya ada 3 file: dari request yang ditolak tidak ada yang tersimpan.

## 17. Gambar dipasang ke produk

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/products/1/image
curl -I localhost:8080/uploads/93bdfd0b6202a61c.png
curl -s localhost:8080/products/1 | jq -c '{id, name, image_url}'
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/products/99/image
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/93bdfd0b6202a61c.png","created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.412833+07:00"} [200]
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 09:02:39 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 36
X-Request-Id: 790e698f5003091c

{"id":1,"name":"Kopi","image_url":"/uploads/93bdfd0b6202a61c.png"}
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Produk 1 sekarang punya `image_url`, dan gambarnya bisa dibuka lewat URL itu. GET produk 1 langsung menampilkan gambar baru karena cache-nya ikut dihapus. Untuk produk yang tidak ada, produknya dicek dulu sebelum ada file yang disimpan.

## 18. Route tidak ada, method salah, id bukan angka

```bash
curl -i localhost:8080/nope -H 'Accept-Language: id'
curl -i -X PATCH localhost:8080/products
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 29
X-Request-Id: 9924cafaaee850aa

{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}}
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Language: en
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 28
X-Request-Id: a9402ff74b7253bd

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

Tanpa `Accept-Language`, jawabannya bahasa Inggris dengan `Content-Language: en`. Header `Allow` memberi tahu method yang boleh.

## 19. CORS: preflight dari browser

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: Content-Type, Authorization'
curl -s -w ' [%{http_code}]\n' -X OPTIONS localhost:8080/products -H 'Origin: http://evil.example' \
  -H 'Access-Control-Request-Method: POST'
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
X-Request-Id: a1b492ef8c753f45

 [403]
```

Origin yang ada di `cors.origins` mendapat izin. Origin lain ditolak dengan 403 tanpa body, jadi browser tidak akan mengirim request sebenarnya.

## 20. Request ID dari client

```bash
curl -i localhost:8080/products/2 -H 'X-Request-ID: coba-123'
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 26
X-Request-Id: coba-123

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-29T16:02:39.053664+07:00","updated_at":"2026-12-29T16:02:39.053664+07:00"}
```

Baris log server untuk request ini membawa ID yang sama:

```text
time=2026-12-29T16:02:39.583+07:00 level=INFO msg=request request_id=coba-123 method=GET path=/products/2 route=/products/:id status=200 latency=2.023049ms
```

## 21. Health check

```bash
curl -i localhost:8080/healthz
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"status":"ok"}
{"database":"ok","redis":"ok","status":"ok"} [200]
```

Response health check tidak punya `X-Request-Id` dan header rate limit, karena route-nya dipasang sebelum semua middleware. `/healthz` hanya menjawab "proses hidup", `/readyz` juga mengecek PostgreSQL dan Redis.

## 22. Batas percobaan login per email

Lima kali password salah untuk ani, lalu sekali lagi, lalu password yang benar:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
    -d '{"email":"ani@example.com","password":"salahsalah"}'
done
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

Setelah 5 percobaan dalam satu menit (`rate.login_email_per_minute`), email ini dikunci sementara, bahkan untuk password yang benar. Batas ini dihitung per email, jadi berganti IP tidak membantu penyerang. Selain itu ada batas 10 login per menit per IP (`rate.login_per_minute`).

## 23. Rate limit: 429

70 request tanpa token, secepatnya:

```bash
for i in $(seq 70); do curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2; done | sort | uniq -c
curl -i localhost:8080/products/2
curl -s -D - -o /dev/null localhost:8080/products/2 -H "Authorization: Bearer $TOK" | grep -i ratelimit
redis-cli --scan --pattern 'rate:*'
```

```text
     47 200
     23 429
HTTP/1.1 429 Too Many Requests
Content-Language: en
Content-Type: application/json; charset=utf-8
Retry-After: 1
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 0
X-Request-Id: 1e4eb6128af87146

{"error":{"code":"rate_limited","message":"too many requests"}}
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
rate:api:user:1
rate:login:email:ani@example.com
rate:login:email:budi@example.com
rate:login:ip:::1
rate:api:ip:::1
```

- Hanya 47 yang lolos karena jatah 60 per menit untuk IP ini sudah terpakai sebagian oleh request tanpa token sebelumnya.
- `Retry-After: 1`: 60 per menit berarti satu jatah baru setiap detik.
- Request dengan token budi masih punya jatah 59: user yang login dihitung per user (`rate:api:user:1`), tamu per IP (`rate:api:ip:::1`). Jadi banyak user di belakang satu IP kantor tidak saling menghabiskan jatah.

## 24. Log server

Mode debug menulis log dalam bentuk `key=value`. Status 4xx ditulis sebagai `WARN`:

```text
time=2026-12-29T16:03:08.002+07:00 level=WARN msg=request request_id=1e4eb6128af87146 method=GET path=/products/2 route=/products/:id status=429 latency=764.936µs
time=2026-12-29T16:03:08.014+07:00 level=INFO msg=request request_id=f8b4fc5793a48324 method=GET path=/products/2 route=/products/:id status=200 latency=1.400501ms
```

Dengan `APP_SERVER_MODE=release`, isi yang sama ditulis sebagai JSON.

## 25. Graceful shutdown

Server dihentikan dengan `kill -TERM` (sama seperti Ctrl+C):

```text
time=2026-12-29T16:03:08.027+07:00 level=INFO msg=draining delay=5s
time=2026-12-29T16:03:12.535+07:00 level=INFO msg="shutting down"
time=2026-12-29T16:03:12.535+07:00 level=INFO msg="server stopped"
```

- Selama `server.drain_delay` (5 detik), `/readyz` menjawab 503 supaya load balancer berhenti mengirim request baru, tapi request yang masih datang tetap dilayani.
- Setelah itu `Shutdown` menunggu request yang sedang berjalan selesai, lalu koneksi database dan Redis ditutup.
