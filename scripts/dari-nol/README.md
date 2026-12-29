# Gin slides: Dari Nol sampai API Proper

`build.py` writes `public/content/dari-nol/01-slides.md` and `public/content/en/dari-nol/01-slides.md` from
`slides.id.md` / `slides.en.md`. Code is pulled in from `examples/gin-dari-nol/stepNN/` (each step is its
own Go module, `module toko`) with `@@code ...@@` and `@@diff ...@@` lines; see the docstring in `build.py`.
English comments come from `comments.en.json`; a missing translation stops the build.

After changing a step's code:

1. Run the step for real (Go 1.26, gin v1.12.0, gorm v1.31.2, go-redis v9.24.1, viper v1.21.0,
   redis_rate v10.0.1, wire v0.7.0). Steps 9+ need PostgreSQL, steps 11+ also Redis (step 17 adds gin-contrib/cors v1.7.9, step 19 bcrypt, step 20 golang-jwt/jwt v5.4.0); set
   `DATABASE_URL` (step 9) or `APP_DATABASE_DSN` / `APP_REDIS_ADDR` (step 10+) if they are not on the
   default ports. Steps 22-26 add image uploads (22 one file, 23 many files, 24 simple checks, 25 the complete
   version with `UploadService`, 26 `r.Static`); they write to `uploads/` in the folder you run from, so run them
   from a copy, not inside `examples/`. Step 27 wires by hand (`internal/di/di.go`); after editing
   `internal/di/wire.go` (steps 28-33), run `wire ./internal/di`.
   Steps 30-33 have tests: `go test ./...` needs no database and no Redis.
   Steps 31-33 turn validation errors into sentences: 31 its own `message` switch (English only), 32 the
   validator's translations for `en` and `id` picked from `Accept-Language` (new package `internal/validation`,
   universal-translator v0.18.1, locales v0.14.1), 33 field names from the `json`/`form` tag
   (`RegisterTagNameFunc`).
   `extra-category/` is step 33 plus a category feature (an exercise shown in the wrap-up slides, not a step);
   after editing its `internal/di/wire.go`, run `wire ./internal/di` there too.
2. Update the responses written in the slide templates with the real output.
3. `python3 scripts/dari-nol/build.py && node scripts/bundle.mjs && npm test`
   (`tests/dari-nol.test.ts` checks every code block against `examples/` and ID against EN).
