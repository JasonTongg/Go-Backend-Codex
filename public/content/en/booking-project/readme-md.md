This is the **final code of the [Ticket Booking API: From Zero](#booking--slides) slides**, exactly the result of step 37, shown file by file. Nothing added and nothing left out: if you follow the slides to the end, you get this project.

The app is an event ticket booking API (concerts, theatre, seminars):

- **Events**: an admin creates and edits events with a limited number of tickets (`quota`). Anyone may see the list of events and the seats already taken.
- **Bookings**: a logged-in buyer books 1 to 10 seat numbers. The seats are **held** for 10 minutes while waiting for payment. Unpaid ones are released automatically by a worker.
- **Payments**: a simulated payment gateway. The buyer creates a payment with an `Idempotency-Key` header, then the gateway reports the result through an HMAC-signed **webhook**.
- **Safe under load**: two people booking the last seat in the same second cannot both succeed. This is the core of the project, and the slides build it step by step.

All code was built and run with Go 1.26. `go vet` is clean and all tests pass, including a test of 100 concurrent bookings against a real PostgreSQL. The status codes, headers and JSON in [docs/curl.md](#booking-project--docs-curl-md) are real `curl` results against a running server with a real PostgreSQL 16 and Redis.

## The big picture

```anim
{
  "title": "One booking from request to paid",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "Gin router", "sub": "middleware"},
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
    {"from": "repo", "to": "pg", "label": "transaction"},
    {"from": "svc", "to": "redis", "label": "cache", "dashed": true},
    {"from": "gw", "to": "mw", "label": "webhook"},
    {"from": "worker", "to": "repo", "label": "every 30 s", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "POST"}, "text": "The client sends `POST /events/1/bookings` with a JWT. Middleware gives the request an ID, logs it, checks the login, and allows 10 bookings per minute per user."},
    {"nodes": ["h", "svc"], "edges": ["mw>h", "h>svc"], "token": {"edge": "h>svc", "label": "seats"}, "text": "The handler validates `seats` (1 to 10 numbers, no duplicates), then the service creates a `pending` booking with a 10 minute payment deadline."},
    {"nodes": ["repo", "pg"], "edges": ["svc>repo", "repo>pg"], "token": {"edge": "repo>pg", "label": "TX"}, "text": "One transaction: a conditional `UPDATE` adds to `sold` only if enough tickets are left, then the booking and its seats are saved. A taken seat is rejected by `UNIQUE`, and everything is rolled back."},
    {"nodes": ["svc", "redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "forget"}, "text": "On success, the copy of the event in Redis is deleted, so the tickets-sold number other people read is not stale for long."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "201"}, "text": "The client gets 201 with status `pending` and `expires_at`. Then it pays with `POST /bookings/1/pay` and an `Idempotency-Key` header."},
    {"nodes": ["gw", "mw"], "edges": ["gw>mw"], "token": {"edge": "gw>mw", "label": "HMAC"}, "text": "The payment gateway sends a signed webhook. The signature and the webhook's age are checked first; if they pass, the payment becomes `succeeded` and the booking `paid`."},
    {"nodes": ["worker", "repo"], "edges": ["worker>repo"], "token": {"edge": "worker>repo", "label": "expire"}, "text": "If it is not paid, the worker that runs every 30 seconds turns the booking into `expired` and releases its seats. `SKIP LOCKED` keeps several servers from fighting over the same booking."}
  ]
}
```

| Need | Library | Lives in |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Input validation (`binding` tag) | `validator/v10` v10.30.1 | `model/`, `middleware/errors.go` |
| Configuration | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Migrations | `goose/v3` v3.30.2 | `migrations/` |
| Cache and rate limit | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1 | `service/cache.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto` v0.62.0), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| Webhook signature | `crypto/hmac` + `crypto/sha256` (standard library) | `payment/signature.go` |
| Wiring every object | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |
| Logs | `log/slog` (standard library) | `logging/`, `middleware/logger.go` |

## Endpoints

| Method | Path | Access | Notes |
|---|---|---|---|
| `POST` | `/auth/register` | public | create an account, role `customer` |
| `POST` | `/auth/login` | public | a JWT, valid for 15 minutes |
| `GET` | `/events` | public | list of events |
| `GET` | `/events/:id` | public | one event, cached in Redis for 5 seconds (header `X-Cache: HIT` or `MISS`) |
| `POST` | `/events` | **admin** | create an event |
| `PUT` | `/events/:id` | **admin** | edit an event; must send the last `version` it read |
| `GET` | `/events/:id/seats` | public | the seat numbers already taken |
| `POST` | `/events/:id/bookings` | login | book seats `{"seats": [3, 4]}`, at most 10 requests per minute per user |
| `GET` | `/bookings` | login | your own bookings |
| `GET` | `/bookings/:id` | owner | one booking |
| `POST` | `/bookings/:id/cancel` | owner | cancel a booking that is still `pending` |
| `POST` | `/bookings/:id/pay` | owner | create a payment, `Idempotency-Key` header required |
| `POST` | `/webhooks/payments` | gateway | payment result, `X-Webhook-Timestamp` and `X-Webhook-Signature` headers required |
| `GET` | `/healthz` | public | is the process alive? |
| `GET` | `/readyz` | public | ready for requests? PostgreSQL down: 503; Redis down: still 200 with status `degraded` |

- **Login** means an `Authorization: Bearer <token>` header. No token: 401. An **admin** route with a `customer` token: 403.
- **Owner**: someone else's booking is answered with 404, not 403, so people cannot guess which booking ids exist. Even an admin cannot see other people's bookings.
- Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`. Validation errors add `fields`, e.g. `{"seats": "unique"}`.

| Status | `code` | When |
|---|---|---|
| 400 | `validation_failed`, `bad_request`, `invalid_seat`, `idempotency_key_required` | bad input, a seat number outside 1 to quota, no key header |
| 401 | `unauthorized`, `bad_login`, `bad_signature` | missing or wrong token, wrong password, wrong or too old webhook signature |
| 403 | `forbidden` | an admin route with a `customer` token |
| 404 | `not_found` | no such data, or someone else's booking |
| 409 | `sold_out`, `seat_taken`, `version_conflict`, `quota_below_sold`, `not_payable`, `payment_exists`, `invalid_transition`, `email_taken` | a business rule says no |
| 422 | `idempotency_key_reused` | the same key used for another booking |
| 429 | `rate_limited` | more than 10 bookings per minute, with a `Retry-After` header |

## Folder structure

```text
booking/
├── cmd/
│   ├── api/main.go                    ← loads config, wires with Wire, runs the App
│   └── fakepay/main.go                ← fake payment gateway: sends signed webhooks
├── config.yaml                        ← every setting (env APP_... can override)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: an error carrying a status, code and message
    ├── config/config.go               ← Viper: config.yaml + env → Config struct, then checked
    ├── di/                            ← wire.go (ingredients) and wire_gen.go (output of wire)
    ├── handler/                       ← auth, event, booking, payment, health, response
    ├── logging/logging.go             ← the per-request logger through the context
    ├── middleware/                    ← requestid, logger, errors, auth, ratelimit
    ├── migrations/                    ← 13 SQL files + migrations.go (goose)
    ├── model/                         ← Event, Booking, Payment, User, statuses, errors
    ├── payment/signature.go           ← Sign and Verify: HMAC-SHA256
    ├── platform/platform.go           ← PostgreSQL and Redis connections, logger, rate limiter
    ├── repository/                    ← GORM queries: transactions, locks, idempotency
    ├── server/                        ← router.go, app.go (server + worker + shutdown)
    ├── service/                       ← business rules: auth, event, booking, payment, cache
    └── worker/expirer.go              ← releases the seats of unpaid bookings
```

## Design decisions

Each row is a problem that really happened in the slides (with real output), and how this project solves it:

| Problem | Solution | Step |
|---|---|---|
| Two requests read "1 ticket left" at the same time, both succeed | one `UPDATE ... SET sold = sold + n WHERE sold + n <= quota` inside a transaction; 0 rows changed means sold out | 5 to 7 |
| Other code forgets to check the quota | `CHECK (sold <= quota)` in the database as the last guard | 9 |
| Two admins edit the same event, one change is lost | a `version` column: `UPDATE ... WHERE version = ?`, 0 rows means `version_conflict` | 8 |
| One seat booked by two people | `UNIQUE (event_id, seat_no)` on the `seats` table | 10 |
| Several seats at once: half saved, or a deadlock | everything in one transaction; the event row is locked first by the `UPDATE`, so bookings for one event always queue on the same row | 11 |
| Seats held forever by people who don't pay | `expires_at` + the `Expirer` worker; `FOR UPDATE SKIP LOCKED` so several servers don't process the same booking | 12 to 15 |
| The pay button clicked twice, charged twice | `Idempotency-Key` header: `INSERT ... ON CONFLICT DO NOTHING` into the `idempotency_keys` table in the same transaction as the payment; the same key answers with a copy of the first | 17 |
| Anyone can call the webhook and mark a payment paid | HMAC-SHA256 of `timestamp.body` with a shared secret, checked with `hmac.Equal`, webhooks older than 5 minutes rejected | 18 to 20 |
| Statuses jump (`paid` to `cancelled`), repeated webhooks | a `CanMove` state machine + `FOR UPDATE` + a status `CHECK` in the database; repeated webhooks are answered `ignored` | 21, 22 |
| Two different keys, two active payments for one booking | a partial unique index: one `pending` or `succeeded` payment per booking | 23 |
| Event details read over and over | a 5 second Redis cache, deleted after a booking changes; Redis down = straight to the database | 28, 29 |
| One user floods the bookings | a per-user rate limit in Redis (10 per minute); Redis down = the request is still served | 30 |

## How to run it

**1. Set up PostgreSQL and Redis** (Redis at the default `localhost:6379`). Create the user and database from `database.dsn` in `config.yaml`:

```sql
CREATE USER booking WITH PASSWORD 'booking';
CREATE DATABASE booking OWNER booking;
```

No need to create tables yourself: on start, the app runs the migration files that have not run yet.

**2. Set both secrets.** The values in `config.yaml` are only examples, and the server refuses to run with them. Real result:

```text
2026/12/30 13:51:17 ERROR config error="invalid config:\npayment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET\nauth.secret is still the example from config.yaml: set APP_AUTH_SECRET"
```

```bash
export APP_PAYMENT_WEBHOOK_SECRET="$(openssl rand -hex 32)"
export APP_AUTH_SECRET="$(openssl rand -hex 32)"
```

**3. Run it** from the folder that holds `config.yaml`:

```bash
go run ./cmd/api
```

With an empty database, the output has 13 `migrate: OK` lines, then `level=INFO msg=listening addr=:8080`. If PostgreSQL or Redis live somewhere else, override them with env vars instead of editing the file: `APP_DATABASE_DSN=...` and `APP_REDIS_ADDR=...`. Every key can be overridden the same way (`booking.hold_ttl` becomes `APP_BOOKING_HOLD_TTL`).

**4. Create the first admin.** Every new account is a `customer`. After registering, make one account admin directly in the database, then log in again so the token carries the `admin` role:

```bash
psql -U booking -d booking -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
```

**5. Send a payment webhook** with the fake gateway, from another terminal with the same `APP_PAYMENT_WEBHOOK_SECRET`:

```bash
go run ./cmd/fakepay -payment 1 -status succeeded
```

**6. Run the tests.** Unit tests need nothing. The repository test needs a database **just for tests**; without `APP_TEST_DATABASE_DSN` that test is skipped (`SKIP`):

```bash
go test ./...
createdb booking_test
APP_TEST_DATABASE_DSN="postgres://booking:booking@localhost:5432/booking_test?sslmode=disable" go test -count=1 ./...
```

Real result of the second one (the `[no test files]` lines removed):

```text
ok  	booking/internal/model	0.002s
ok  	booking/internal/payment	0.002s
ok  	booking/internal/repository	0.269s
ok  	booking/internal/service	0.004s
```

**7. After changing `internal/di/wire.go`**, regenerate `wire_gen.go`:

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

## What to change for production

- **Release mode**: `APP_SERVER_MODE=release`, so Gin doesn't print the route list and logs are written as JSON.
- **Secrets from the environment**: keep both secrets somewhere safe (e.g. a secret manager), never in Git. Whoever knows `auth.secret` can forge tokens; whoever knows `payment.webhook_secret` can mark payments as paid.
- **A real payment gateway**: `cmd/fakepay` is only a stand-in. A real gateway has its own signature format; replace `payment.Verify` to match its documentation, but the rules stay the same: check the signature with the secret, check the age, ignore repeated webhooks.
- **Refunds**: payments with status `refund_needed` (money that arrived after the booking expired or was cancelled) must be handled, e.g. by another worker or an admin.
- **More tests**: the handlers have no `httptest` tests yet; see [Golang Gin: Testing](#gin--testing).
