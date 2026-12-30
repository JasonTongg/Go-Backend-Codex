Real results from trying this project with `curl`, step by step. How to run it is in [README.md](#booking-project--readme-md).

How it was tried:

- The server ran from a copy of the project with `config.yaml` as it is. The PostgreSQL 16 and Redis addresses came from `APP_DATABASE_DSN` and `APP_REDIS_ADDR`, and both secrets (`APP_AUTH_SECRET`, `APP_PAYMENT_WEBHOOK_SECRET`) were random text. The database and Redis were empty at the start.
- The test ran on a separate server on port 18080. To make it easy to repeat, the commands below use the default port `localhost:8080`; only the log line `addr=:18080` still shows the real port.
- Every output is real. From `curl -i` output, the `Date` and `Content-Length` headers were removed to keep it short.
- `-w ' [%{http_code}]\n'` adds the status code at the end of the line, e.g. `[201]`.
- `$ADMIN` and `$ANI` hold the tokens from `POST /auth/login` for budi (admin) and ani (customer).
- Go writes header names in canonical form: `X-RateLimit-Remaining` becomes `X-Ratelimit-Remaining`. Same header.

## 1. Start: migrations run by themselves

```bash
go run ./cmd/api
```

```text
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00001_create_events.sql (10.19ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00002_create_bookings.sql (7.04ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00003_add_event_version.sql (2.24ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00004_add_event_sold_check.sql (1.94ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00005_create_seats.sql (9.64ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00006_add_booking_hold.sql (5.11ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00007_create_payments.sql (8.05ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00008_create_idempotency_keys.sql (9.69ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00009_add_status_checks.sql (2.96ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00010_one_active_payment.sql (5.18ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00011_create_users.sql (10.14ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00012_add_booking_owner.sql (2.61ms)"
time=2026-12-30T13:50:25.476+07:00 level=INFO msg="migrate: OK    up 00013_add_user_role.sql (2.17ms)"
time=2026-12-30T13:50:25.527+07:00 level=INFO msg=listening addr=:18080
```

The database is still empty, so all thirteen migration files run in order. On the next start, files already recorded in the `goose_db_version` table are skipped. Between these lines, Gin's debug mode also prints a warning and the route list.

## 2. Register

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"id":1,"email":"budi@example.com","role":"customer","created_at":"2026-12-30T13:50:26.146676012+07:00"} [201]
```

Every new user gets the `customer` role. The password hash is not in the response because of the `json:"-"` tag in `model.User`.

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

The same email is rejected by `UNIQUE` in the database (409). Bad input gets 400 with the failed rule per field. The second account, ani, gets id 3, not 2: budi's rejected register above already used number 2 from the PostgreSQL sequence, and that number is not given back.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -d '{"email":"ani@example.com","password":"rahasiaani"}'
```

```text
{"id":3,"email":"ani@example.com","role":"customer","created_at":"2026-12-30T13:50:26.291528379+07:00"} [201]
```

## 3. The first admin and login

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
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE0MzI2LCJpYXQiOjE3OTg2MTM0MjZ9.v2IQoTfRZc93hlO-6Ys0hSaS3Di6Rhow44mhXvPy6T0"} [200]
```

A wrong password gets 401 `bad_login`, with the same message as an unknown email, so nobody can guess which emails have an account. budi's token was made after his role changed, so the `role` claim inside it is already `admin`.

## 4. Creating an event: admin only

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

No token: 401. With ani's token (`customer`): 403. A new event starts at `version` 1.

## 5. Caching event details

```bash
curl -s -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 2SX2UVAMTBXN3E3S2FCZ4LWHPI

{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0,"version":1}
```

```bash
curl -s -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Request-Id: KVBURY4RL72ELUDNIPA2RE2A7J

{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0,"version":1}
```

The first request reads the database and stores a copy in Redis (`MISS`); the second is answered from Redis (`HIT`). The copy only lives 5 seconds (`cache.event_ttl`), because the tickets-sold number keeps changing.

## 6. Editing an event with a version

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

The first edit sends `version` 1 and succeeds; the version goes up to 2. The second edit still sends `version` 1 (as if another admin had read the event before the first edit), so it is rejected with 409. Without this column, the second edit would silently overwrite the new price.

## 7. Booking seats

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
{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"pending","expires_at":"2026-12-30T14:00:26.640050336+07:00","created_at":"2026-12-30T13:50:26.64125805+07:00"} [201]
```

The booking is created with status `pending` and `expires_at` 10 minutes from now (`booking.hold_ttl`). Seats 3 and 4 are now held for ani.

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

- Seat 4 already belongs to ani, so the `[4,5]` order is rejected with 409 and cancelled **entirely**: seat 5 is not saved either (see the seat list).
- `[7,7]` is rejected by the `unique` tag before it reaches the database.
- Seat 101 does not exist in an event with a quota of 100.

In the server log, GORM records the seat clash as `level=ERROR`, because the database really returns an error. That is what the repository turns into `seat_taken`:

```text
time=2026-12-30T13:50:26.654+07:00 level=ERROR msg="SQL executed" trace.duration=0.398ms trace.sql="INSERT INTO \"seats\" (\"event_id\",\"seat_no\",\"booking_id\") VALUES (1,4,2),(1,5,2) RETURNING \"id\"" trace.rows=0 trace.error="duplicated key not allowed: ERROR: duplicate key value violates unique constraint \"seats_event_id_seat_no_key\" (SQLSTATE 23505)"
```

## 8. A booking is for its owner only

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings/1 -H "Authorization: Bearer $ADMIN"
```

```text
{"error":{"code":"not_found","message":"not found"}} [404]
```

Booking 1 belongs to ani. For anyone else, even an admin, the answer is 404, not 403, so nobody can guess which booking ids exist.

## 9. Paying with an Idempotency-Key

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
X-Request-Id: IYZGG5WSZHA7M7NEKDAUIU2VAO

{"id":1,"booking_id":1,"amount":350000,"status":"pending","created_at":"2026-12-30T13:50:26.710149707+07:00"}
```

```bash
curl -s -i -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: 7f3a9c1e-klik'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
X-Request-Id: 3YKJHI7MW5GAMAOLQHT2FGCQPQ

{"id":1,"booking_id":1,"amount":350000,"status":"pending","created_at":"2026-12-30T13:50:26.710149+07:00"}
```

No key header: 400. The first request creates the payment (price 175000 x 2 seats = 350000). The second request with the same key does not create a new payment: the answer is the same payment, with the header `Idempotent-Replayed: true`. This is what happens when the pay button is clicked twice, or the connection drops and the client retries.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/1/pay -H "Authorization: Bearer $ANI" -H 'Idempotency-Key: key-baru'
```

```text
{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}} [409]
```

A different key for the same booking is rejected by the partial unique index `payments_one_active_per_booking`: one booking may only have one payment that is in progress or has succeeded.

## 10. Webhooks from the payment gateway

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

A guessed signature is rejected with 401. A correctly signed webhook made 10 minutes ago (`-age 10m`) is rejected too, because the limit is 5 minutes (`payment.webhook_tolerance`). The reason is only written to the server log, not sent back to the sender:

```text
time=2026-12-30T13:50:26.984+07:00 level=WARN msg="webhook rejected" request_id=RN5DCXRGL2ETBUVX7B3F7Q7M6I error="invalid webhook signature: timestamp too old or in the future"
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status succeeded
```

```text
sent {"payment_id":1,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T13:50:26.710149+07:00"}}
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status succeeded
```

```text
sent {"payment_id":1,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T13:50:26.710149+07:00"}}
```

```bash
go run ./cmd/fakepay -url http://localhost:8080/webhooks/payments -payment 1 -status failed
```

```text
sent {"payment_id":1,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":1,"booking_id":1,"amount":350000,"status":"succeeded","created_at":"2026-12-30T13:50:26.710149+07:00"}}
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings/1 -H "Authorization: Bearer $ANI"
```

```text
{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"paid","expires_at":"2026-12-30T14:00:26.64005+07:00","created_at":"2026-12-30T13:50:26.641258+07:00"} [200]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/bookings/1/cancel -H "Authorization: Bearer $ANI"
```

```text
{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}} [409]
```

- The first webhook turns the payment into `succeeded` and the booking into `paid` (`result: updated`).
- The same webhook sent again, or a `failed` webhook that arrives late, is answered `ignored`. Real gateways often resend webhooks, and a 200 answer makes them stop.
- A booking that is already `paid` cannot be cancelled: the state machine only allows `pending` to become `cancelled`.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/bookings -H "Authorization: Bearer $ANI"
```

```text
[{"id":1,"event_id":1,"user_id":3,"quantity":2,"seats":[3,4],"status":"paid","expires_at":"2026-12-30T14:00:26.64005+07:00","created_at":"2026-12-30T13:50:26.641258+07:00"}] [200]
```

## 11. Per-user booking rate limit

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
X-Request-Id: H3SWLCFECXCWH5SKPDCBKKQIGG

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

The limit is 10 booking requests per minute per user (`rate.book_per_minute`). budi already used 3 in part 7 (`[4,5]`, `[7,7]`, `[101]`, even though all were rejected), so only 7 get through. `Retry-After` says how many seconds until trying again.

## 12. Unpaid seats are released

The server was restarted with a short time limit, so there was no need to wait 10 minutes: `APP_BOOKING_HOLD_TTL=3s APP_BOOKING_EXPIRE_EVERY=1s go run ./cmd/api`. Same database, a new token for ani.

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[8,9]}'
```

```text
{"id":10,"event_id":1,"user_id":3,"quantity":2,"seats":[8,9],"status":"pending","expires_at":"2026-12-30T13:50:33.135205748+07:00","created_at":"2026-12-30T13:50:30.136756314+07:00"} [201]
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
{"id":10,"event_id":1,"user_id":3,"quantity":2,"seats":[],"status":"expired","expires_at":"2026-12-30T13:50:33.135205+07:00","created_at":"2026-12-30T13:50:30.136756+07:00"} [200]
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

In the server log, the worker releases it right after the time limit passes:

```text
time=2026-12-30T13:50:33.529+07:00 level=INFO msg="expired bookings released" count=1
```

The booking becomes `expired`, seats 8 and 9 are free again, `sold` is back to 9 (ani's 2 paid seats + budi's 7 seats from part 11), and paying for that booking is rejected with 409.

## 13. Health checks and a route that does not exist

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

How `/readyz` answers when PostgreSQL or Redis is down is in step 35 of the slides and in [handler/health.go](#booking-project--internal-handler-health-go).

## 14. Stopping cleanly

After Ctrl+C (SIGTERM):

```text
time=2026-12-30T13:50:35.200+07:00 level=INFO msg="shutting down"
time=2026-12-30T13:50:35.200+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T13:50:35.200+07:00 level=INFO msg=stopped
```

The server stops accepting new requests, waits for the requests still running, the worker stops, and then the program ends. See [server/app.go](#booking-project--internal-server-app-go).
