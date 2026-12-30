Hasil asli saat project ini dicoba dengan `curl`, langkah demi langkah. Cara menjalankannya ada di [README.md](#booking-project--readme-md).

Cara mencobanya:

- Server dijalankan dari salinan project dengan `config.yaml` apa adanya. Alamat PostgreSQL 16 dan Redis diisi lewat `APP_DATABASE_DSN` dan `APP_REDIS_ADDR`, dan kedua secret (`APP_AUTH_SECRET`, `APP_PAYMENT_WEBHOOK_SECRET`) diisi teks acak. Database dan Redis kosong di awal.
- Percobaannya dijalankan di server terpisah dengan port 18080. Supaya mudah ditiru, perintah di bawah ditulis dengan port bawaan `localhost:8080`; hanya baris log `addr=:18080` yang masih memperlihatkan port aslinya.
- Semua output adalah hasil asli. Dari output `curl -i`, header `Date` dan `Content-Length` dihilangkan supaya singkat.
- `-w ' [%{http_code}]\n'` menambahkan status code di akhir baris, misalnya `[201]`.
- `$ADMIN` dan `$ANI` berisi token dari `POST /auth/login` milik budi (admin) dan ani (customer).
- Go menulis nama header dalam bentuk baku: `X-RateLimit-Remaining` menjadi `X-Ratelimit-Remaining`. Isinya sama.

## 1. Start: migration jalan otomatis

```bash
go run ./cmd/api
```

```text
time=2026-12-30T09:14:56.367+07:00 level=INFO msg="migrate: OK    up 00001_create_events.sql (14.23ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00002_create_bookings.sql (14.29ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00003_add_event_version.sql (3.74ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00004_add_event_sold_check.sql (3.95ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00005_create_seats.sql (14.54ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00006_add_booking_hold.sql (10.87ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00007_create_payments.sql (8.45ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00008_create_idempotency_keys.sql (11.07ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00009_add_status_checks.sql (3.7ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00010_one_active_payment.sql (8.79ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00011_create_users.sql (19.4ms)"
time=2026-12-30T09:14:56.368+07:00 level=INFO msg="migrate: OK    up 00012_add_user_role.sql (3.41ms)"
time=2026-12-30T09:14:56.429+07:00 level=INFO msg=listening addr=:18080
```

Database masih kosong, jadi kedua belas file migration dijalankan berurutan. Saat start berikutnya, file yang sudah tercatat di tabel `goose_db_version` dilewati. Di antara baris-baris ini, mode debug Gin juga mencetak peringatan dan daftar route.

## 2. Register

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"id":1,"email":"budi@example.com","role":"customer","created_at":"2026-12-30T09:14:57.781167431+07:00"} [201]
```

Setiap user baru mendapat role `customer`. Hash password tidak ada di response karena tag `json:"-"` di `model.User`.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"email_taken","message":"email is already registered"}} [409]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"bukan-email","password":"pendek"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

Email yang sama ditolak `UNIQUE` di database (409). Input yang salah dijawab 400 dengan aturan yang gagal per field. Akun kedua, ani, mendapat id 3, bukan 2: register budi yang ditolak tadi sudah memakai nomor 2 dari sequence PostgreSQL, dan nomor itu tidak dikembalikan.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"ani@example.com","password":"rahasiaani"}'
```

```text
{"id":3,"email":"ani@example.com","role":"customer","created_at":"2026-12-30T09:14:57.928149334+07:00"} [201]
```

## 3. Admin pertama dan login

```bash
psql "$APP_DATABASE_DSN" -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
```

```text
UPDATE 1
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah-sekali"}'
```

```text
{"error":{"code":"bad_login","message":"wrong email or password"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTk3Nzk4LCJpYXQiOjE3OTg1OTY4OTh9.FDXbPAWESJ_PSP4p7tExtfjScmWIr81P81S3L5TdB1o"} [200]
```

Password salah dijawab 401 `bad_login`, dengan pesan yang sama seperti email yang tidak terdaftar, supaya orang tidak bisa menebak email mana yang punya akun. Token budi dibuat setelah role-nya diubah, jadi klaim `role` di dalamnya sudah `admin`.

## 4. Membuat event: hanya admin

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0,"version":1} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"name":"","price":-1,"quota":0}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}} [400]
```

Tanpa token: 401. Dengan token ani (`customer`): 403. Event baru mulai dengan `version` 1.

## 5. Cache detail event

```bash
curl -s -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: TQCC5TKSGGPBBEQ3FOD4NVJ5NV

{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0,"version":1}
```

```bash
curl -s -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Request-Id: 6LKT3R4YOLM2BR4WRRPPNB3JWJ

{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0,"version":1}
```

Request pertama membaca database dan menyimpan salinannya di Redis (`MISS`); yang kedua dijawab dari Redis (`HIT`). Salinan itu hanya hidup 5 detik (`cache.event_ttl`), karena jumlah tiket terjual terus berubah.

## 6. Mengedit event dengan version

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/events/1 -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"version":1}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":0,"version":2} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/events/1 -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"version":1}'
```

```text
{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}} [409]
```

Edit pertama mengirim `version` 1 dan berhasil; versinya naik menjadi 2. Edit kedua masih mengirim `version` 1 (seolah-olah admin lain yang membaca event sebelum edit pertama), jadi ditolak 409. Tanpa kolom ini, edit kedua diam-diam menimpa harga yang baru.

## 7. Memesan kursi

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"seats":[3,4]}'
```

```text
{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[3,4]}'
```

```text
{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"pending","expires_at":"2026-12-30T09:24:58.283216551+07:00","created_at":"2026-12-30T09:14:58.284408168+07:00"} [201]
```

Booking dibuat dengan status `pending` dan `expires_at` 10 menit dari sekarang (`booking.hold_ttl`). Kursi 3 dan 4 sudah ditahan untuk ani.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"seats":[4,5]}'
```

```text
{"error":{"code":"seat_taken","message":"seat is already taken"}} [409]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"seats":[7,7]}'
```

```text
{"error":{"code":"validation_failed","fields":{"seats":"unique"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"seats":[101]}'
```

```text
{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/events/1/seats
```

```text
{"event_id":1,"taken":[3,4]} [200]
```

- Kursi 4 sudah milik ani, jadi pesanan `[4,5]` ditolak 409 dan **seluruhnya** batal: kursi 5 juga tidak tersimpan (lihat daftar kursi).
- `[7,7]` ditolak tag `unique` sebelum menyentuh database.
- Kursi 101 tidak ada di event berkuota 100.

Di log server, bentrokan kursi tercatat oleh GORM sebagai `level=ERROR`, karena database memang mengembalikan error. Itu yang diubah repository menjadi `seat_taken`:

```text
time=2026-12-30T09:14:58.303+07:00 level=ERROR msg="SQL executed" trace.duration=0.537ms trace.sql="INSERT INTO \"seats\" (\"event_id\",\"seat_no\",\"booking_id\") VALUES (1,4,2),(1,5,2) RETURNING \"id\"" trace.rows=0 trace.error="duplicated key not allowed: ERROR: duplicate key value violates unique constraint \"seats_event_id_seat_no_key\" (SQLSTATE 23505)"
```

## 8. Booking hanya untuk pemiliknya

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings/1 -H "Authorization: Bearer $ADMIN"
```

```text
{"error":{"code":"not_found","message":"not found"}} [404]
```

Booking 1 milik ani. Untuk orang lain, bahkan admin, jawabannya 404, bukan 403, jadi tidak ada yang bisa menebak id booking mana yang ada.

## 9. Membayar dengan Idempotency-Key

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI"
```

```text
{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}} [400]
```

```bash
curl -s -i -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: 7f3a9c1e-klik'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Request-Id: NNH4J37WGPYBWUKTXQIKL7BJLQ

{"id":1,"booking_id":1,"amount":350000,"status":"pending","created_at":"2026-12-30T09:14:58.378257664+07:00"}
```

```bash
curl -s -i -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: 7f3a9c1e-klik'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
X-Request-Id: VBB7GTPULHAZN5UXCLEPJNRFN6

{"id":1,"booking_id":1,"amount":350000,"status":"pending","created_at":"2026-12-30T09:14:58.378257+07:00"}
```

Tanpa header key: 400. Request pertama membuat pembayaran (harga 175000 x 2 kursi = 350000). Request kedua dengan key yang sama tidak membuat pembayaran baru: jawabannya pembayaran yang sama, dengan header `Idempotent-Replayed: true`. Inilah yang terjadi kalau tombol bayar terklik dua kali atau koneksi putus lalu client mencoba lagi.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: key-baru'
```

```text
{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}} [409]
```

Key yang berbeda untuk booking yang sama ditolak oleh partial unique index `payments_one_active_per_booking`: satu booking hanya boleh punya satu pembayaran yang sedang berjalan atau sudah berhasil.

## 10. Webhook dari payment gateway

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' -H "X-Webhook-Timestamp: $(date +%s)" -H 'X-Webhook-Signature: tebakan' -d '{"payment_id":1,"status":"succeeded"}'
```

```text
{"error":{"code":"bad_signature","message":"invalid webhook signature"}} [401]
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status succeeded -age 10m
```

```text
sent {"payment_id":1,"status":"succeeded"} -> 401 {"error":{"code":"bad_signature","message":"invalid webhook signature"}}
```

Tanda tangan tebakan ditolak 401. Webhook bertanda tangan benar tapi dibuat 10 menit lalu (`-age 10m`) juga ditolak, karena batasnya 5 menit (`payment.webhook_tolerance`). Alasannya hanya ditulis di log server, tidak dikirim ke pengirim:

```text
time=2026-12-30T09:14:58.672+07:00 level=WARN msg="webhook rejected" request_id=P3EGCBWP2TMTC6SGAC5UJDN7W4 error="invalid webhook signature: timestamp too old or in the future"
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status succeeded
```

```text
sent {"payment_id":1,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T09:14:58.378257+07:00"}}
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status succeeded
```

```text
sent {"payment_id":1,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T09:14:58.378257+07:00"}}
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status failed
```

```text
sent {"payment_id":1,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T09:14:58.378257+07:00"}}
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings/1 -H "Authorization: Bearer $ANI"
```

```text
{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"paid","expires_at":"2026-12-30T09:24:58.283216+07:00","created_at":"2026-12-30T09:14:58.284408+07:00"} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/1/cancel -H "Authorization: Bearer $ANI"
```

```text
{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}} [409]
```

- Webhook pertama mengubah pembayaran menjadi `succeeded` dan booking menjadi `paid` (`result: updated`).
- Webhook yang sama dikirim ulang, atau webhook `failed` yang datang terlambat, dijawab `ignored`. Gateway sungguhan memang sering mengirim ulang webhook, dan jawaban 200 membuatnya berhenti.
- Booking yang sudah `paid` tidak bisa dibatalkan: state machine hanya mengizinkan `pending` menjadi `cancelled`.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings -H "Authorization: Bearer $ANI"
```

```text
[{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"paid","expires_at":"2026-12-30T09:24:58.283216+07:00","created_at":"2026-12-30T09:14:58.284408+07:00"}] [200]
```

## 11. Rate limit booking per user

```bash
for i in $(seq 12); do curl -s -o /dev/null -w '%{http_code} ' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d "{\"seats\":[$((20+i))]}"; done; echo
```

```text
201 201 201 201 201 201 201 429 429 429 429 429 
```

```bash
curl -s -i -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ADMIN" -H 'Content-Type: application/json' -d '{"seats":[40]}'
```

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Remaining: 0
X-Request-Id: XXNFLWDRJQC7UE556RDGH7O5S3

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

Batasnya 10 request booking per menit per user (`rate.book_per_minute`). budi sudah memakai 3 di bagian 7 (`[4,5]`, `[7,7]`, `[101]`, walaupun semuanya ditolak), jadi hanya 7 yang lolos. `Retry-After` memberi tahu berapa detik lagi boleh mencoba.

## 12. Kursi yang tidak dibayar dilepas

Server dijalankan ulang dengan batas waktu pendek, supaya tidak perlu menunggu 10 menit: `APP_BOOKING_HOLD_TTL=3s APP_BOOKING_EXPIRE_EVERY=1s go run ./cmd/api`. Database yang sama, token ani yang baru.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[8,9]}'
```

```text
{"id":10,"event_id":1,"user_id":3,"quantity":2,"seats":[8,9],"status":"pending","expires_at":"2026-12-30T09:15:26.161784828+07:00","created_at":"2026-12-30T09:15:23.163576073+07:00"} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/events/1/seats
```

```text
{"event_id":1,"taken":[3,4,8,9,21,22,23,24,25,26,27]} [200]
```

```bash
sleep 5
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings/10 -H "Authorization: Bearer $ANI"
```

```text
{"id":10,"event_id":1,"user_id":3,"quantity":2,"seats":[],"status":"expired","expires_at":"2026-12-30T09:15:26.161784+07:00","created_at":"2026-12-30T09:15:23.163576+07:00"} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/10/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: telat-1'
```

```text
{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}} [409]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/events/1/seats
```

```text
{"event_id":1,"taken":[3,4,21,22,23,24,25,26,27]} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":9,"version":2} [200]
```

Di log server, worker melepasnya tepat setelah batas waktu lewat:

```text
time=2026-12-30T09:15:26.666+07:00 level=INFO msg="expired bookings released" count=1
```

Booking menjadi `expired`, kursi 8 dan 9 kosong lagi, `sold` kembali 9 (2 kursi ani yang lunas + 7 kursi budi dari bagian 11), dan membayar booking itu ditolak 409.

## 13. Health check dan route yang tidak ada

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

```text
{"status":"ok"} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
```

```text
{"checks":{"database":"ok","redis":"ok"},"status":"ok"} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/tidak-ada
```

```text
{"error":{"code":"not_found","message":"route not found"}} [404]
```

Bagaimana `/readyz` menjawab saat PostgreSQL atau Redis mati ada di slide langkah 26 dan di [handler/health.go](#booking-project--internal-handler-health-go).

## 14. Berhenti dengan rapi

Setelah Ctrl+C (SIGTERM):

```text
time=2026-12-30T09:15:28.229+07:00 level=INFO msg="shutting down"
time=2026-12-30T09:15:28.229+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T09:15:28.229+07:00 level=INFO msg=stopped
```

Server berhenti menerima request baru, menunggu request yang sedang berjalan, worker berhenti, lalu program selesai. Lihat [server/app.go](#booking-project--internal-server-app-go).
