**What it is for:** every setting that may differ per computer or server, without changing code: server address, database, Redis, how long seats are held, secrets, and limits. [config/config.go](#booking-project--internal-config-config-go) reads it at start, and every value can be overridden with an `APP_...` env var.

| Section | Holds | Used by | Added in step |
|---|---|---|---|
| `server` | `addr`, `mode` | `server/app.go`, `platform.NewLogger` | 4 (`mode` in 25) |
| `database` | `dsn`, `max_open_conns` | `platform.NewDB` | 4 |
| `booking` | `hold_ttl`, `expire_every` | `service/booking.go`, `worker/expirer.go` | 12, 13 |
| `payment` | `webhook_secret`, `webhook_tolerance` | `handler/payment.go` (checks the webhook signature) | 17 |
| `auth` | `secret`, `token_ttl` | `service/auth.go` | 20 |
| `redis` | `addr` | `platform.NewRedis` | 22 |
| `cache` | `event_ttl` | `service/cache.go` | 22 |
| `rate` | `book_per_minute` | `server/router.go` | 23 |

- Env var name = `APP_` + the key name, with dots replaced by `_`. Example: `booking.hold_ttl` becomes `APP_BOOKING_HOLD_TTL`. So when trying things out or in production, a value can change without editing the file.
- Durations are written as text (`10m`, `30s`, `5s`). Viper turns them into a `time.Duration`.
- The two secrets in this file are only **examples**. This file is in git, so anyone can read it. The server refuses to start while a secret is still the example. The real secrets come from `APP_PAYMENT_WEBHOOK_SECRET` and `APP_AUTH_SECRET`, made for example with `openssl rand -hex 32`.
- `event_ttl: 5s` is short on purpose, because `sold` changes with every booking. The cache is only for display; the "any seats left?" decision is still made by the database.
- `hold_ttl: 10m`: the shorter it is, the sooner unpaid seats go back on sale, but the buyer has less time to pay.

Real result in the slides: env vars are used to try things without changing the file, for example `APP_BOOKING_HOLD_TTL=20s` (step 12) and `APP_BOOKING_HOLD_TTL=10s APP_BOOKING_EXPIRE_EVERY=2s` (step 14). Without a real secret, the server stops with `payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET` (step 20).

**In the slides:** created in step 4 (`server.addr` and `database`), `booking.hold_ttl` added in step 12, `booking.expire_every` in step 13, `payment` in step 19 (`tolerance` in step 20), `auth` in step 24, `redis` and `cache` in step 28, `rate` in step 30, `server.mode` in step 33 ([Ticket Booking API: From Zero](#booking--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug: easy-to-read logs; release: JSON logs for production
database:
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # at most 20 connections to PostgreSQL at once
booking:
  hold_ttl: 10m # seats are held for 10 minutes; after that the booking expires
  expire_every: 30s # how often the worker looks for expired bookings
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # in production set it via the env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhooks older than this are rejected
auth:
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # in production set it via the env APP_AUTH_SECRET
  token_ttl: 15m # tokens are valid for 15 minutes
redis:
  addr: "localhost:6379"
cache:
  event_ttl: 5s # short, because the number of tickets sold keeps changing
rate:
  book_per_minute: 10 # one user gets at most 10 booking requests per minute
```
