# Booking slides: Dari Nol sampai API Proper (collection `booking`)

`build.py` writes `public/content/booking/01-slides.md` and `public/content/en/booking/01-slides.md` from
`slides.id.md` / `slides.en.md` (line-for-line mirrors). Code is pulled in from
`examples/booking-dari-nol/stepNN/` (each step is its own Go module, `module booking`) with `@@code ...@@`
and `@@diff ... hunks=A-B@@` lines; see the docstring in `build.py`. English comments (Go `//`, YAML `#`,
SQL `--`) come from `comments.en.json`; a missing translation stops the build, and
`python3 scripts/booking-dari-nol/build.py --missing` lists every untranslated comment in the examples.

Versions: Go 1.26, gin v1.12.0, validator v10.30.1, gorm v1.31.2 + driver/postgres v1.6.3, goose v3.30.2,
viper v1.21.0, go-redis v9.24.1, redis_rate v10.0.1, golang-jwt v5.4.0, x/crypto v0.62.0, wire v0.7.0.
Every step passes `go build ./... && go vet ./...`.

## Steps

| Steps | What they add |
|---|---|
| 1-4 | events in memory, then handler/service/repository + validation, PostgreSQL + GORM + goose, Viper config |
| 5-11 | bookings and the race for the last seat: read-check-write (5), transaction + `FOR UPDATE` (6), one conditional `UPDATE` (7), `version` for editing events (8), `CHECK` (9), seat numbers with `UNIQUE` (10), several seats in one transaction (11) |
| 12-14 | seat holds with `expires_at` (12), the `Expirer` worker (13), `FOR UPDATE SKIP LOCKED` with two servers (14) |
| 15-19 | payments (15), `Idempotency-Key` (16), HMAC-signed webhooks + `cmd/fakepay` (17), state machine (18), one active payment per booking, partial unique index (19) |
| 20-23 | register/login + JWT (20), admin role and booking owner (21), Redis cache for event details (22), per-user rate limit (23) |
| 24-26 | request ID + slog + central `ErrorHandler`/`AppError` (24), Wire + `App` (25), `/healthz` + `/readyz` (26) |
| 27-28 | integration test with a real PostgreSQL, 100 concurrent bookings (27), unit tests with fake repositories (28) |

`try-*` folders are copies used only for comparisons on the slides, not steps: `try-optimistic` (step 8
idea applied to booking), `try-deadlock` (seats locked before the event row, step 11), `try-race-test`
(step 27 with the naive read-check-write `Book`, the test must fail), `try-pay-bug` (step 27 without the
hold-expiry check in `Pay`, the repository test still passes).

## After changing a step's code

1. Run the step for real. Steps 3+ need PostgreSQL, 22+ also Redis; set `APP_DATABASE_DSN` and
   `APP_REDIS_ADDR` if they are not on the default ports, plus `APP_PAYMENT_WEBHOOK_SECRET` (17+) and
   `APP_AUTH_SECRET` (20+) with at least 32 characters. After editing `internal/di/wire.go` (25+), run
   `go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di`. Step 27's repository test needs
   `APP_TEST_DATABASE_DSN` pointing at a database just for tests; without it it is skipped.
   The outputs on the slides were captured on ports 18080 (API), 15434 (PostgreSQL) and 16391 (Redis);
   the slides say so in the intro.
2. Update the responses written in the slide templates with the real output, in both languages.
3. `python3 scripts/booking-dari-nol/build.py && node scripts/bundle.mjs && npm test`
   (`tests/booking.test.ts` checks every code block against `examples/` and ID against EN;
   `tests/anim.test.ts` checks the diagrams).
4. If the last step changed, re-sync the finished project: `scripts/booking-project/README.md`.
