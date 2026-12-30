# Gin slides: Dari Nol sampai API Proper

`build.py` writes `public/content/dari-nol/01-slides.md` and `public/content/en/dari-nol/01-slides.md` from
`slides.id.md` / `slides.en.md`. Code is pulled in from `examples/gin-dari-nol/stepNN/` (each step is its
own Go module, `module toko`) with `@@code ...@@` and `@@diff ...@@` lines; see the docstring in `build.py`.
English comments come from `comments.en.json`; a missing translation stops the build. SQL migration files
are shown as they are (they have no comments, so there is nothing to translate).

After changing a step's code:

1. Run the step for real (Go 1.26, gin v1.12.0, gorm v1.31.2, go-redis v9.24.1, viper v1.21.0,
   redis_rate v10.0.1, wire v0.7.0). Steps 9+ need PostgreSQL, steps 16+ also Redis. Set `DATABASE_URL`
   (steps 9-13) or `APP_DATABASE_DSN` / `APP_REDIS_ADDR` (step 14+) if they are not on the default ports.
   Per step:
   - 10-13: goose v3.30.2 migrations embedded from `internal/migrations` and run at start (10), timestamps
     migration (11), connection pool (12), keyset pagination `after_id` (13).
   - 14-15: Viper config (pool values included), `Validate` at start (15; later steps add their own rules).
   - 16-20: Redis cache, short Redis timeouts (17), `toko:product:v1:<id>` keys + TTL jitter (18),
     negative caching (19), `golang.org/x/sync/singleflight` v0.25.0 (20).
   - 21-23: logger middleware, request ID + `slog`, logger in the context (`internal/logging`).
   - 24-28: JSON 404/405/panic, `ErrorHandler`, `AppError`, CORS (gin-contrib/cors v1.7.9), rate limit.
   - 29-36: users (migration 00003) + bcrypt, equal login time, login limits per IP and per email,
     golang-jwt/jwt v5.4.0, admin role (migration 00004), per-user rate limit, refresh token + logout,
     per-request timeout.
   - 37-42: image uploads (37 one file, 38 many files, 39 simple checks, 40 the complete version with
     `UploadService`, 41 `r.Static`, 42 the image linked to a product, migration 00005). They write to
     `uploads/` in the folder you run from, so run them from a copy, not inside `examples/`.
   - 43-46: wiring by hand (`internal/di/di.go`), Wire (after editing `internal/di/wire.go`, run
     `wire ./internal/di`), `http.Server` + graceful shutdown, health checks `/healthz` + `/readyz`.
   - 47-53 have tests: `go test ./...` needs no database and no Redis (48 adds alicebob/miniredis v2.41.0).
     49-53 turn validation errors into sentences: 49 its own `message` switch (English only), 50 the
     validator's translations for `en` and `id` picked from `Accept-Language` (new package
     `internal/validation`, universal-translator v0.18.1, locales v0.14.1), 51 field names from the
     `json`/`form` tag, 52 field errors as `{field, rule, param, message}` with the full path, 53 every error
     message translated (`validation/messages.go`) + `Content-Language`.
   `extra-category/` is step 53 plus a category feature (an exercise shown in the wrap-up slides, not a step);
   after editing its `internal/di/wire.go`, run `wire ./internal/di` there too.
2. Update the responses written in the slide templates with the real output.
3. `python3 scripts/dari-nol/build.py && node scripts/bundle.mjs && npm test`
   (`tests/dari-nol.test.ts` checks every code block against `examples/` and ID against EN).
