# Gin slides: Dari Nol sampai API Proper

`build.py` writes `public/content/gin/14-dari-nol.md` and `public/content/en/gin/14-dari-nol.md` from
`slides.id.md` / `slides.en.md`. Code is pulled in from `examples/gin-dari-nol/stepNN/` (each step is its
own Go module, `module toko`) with `@@code ...@@` and `@@diff ...@@` lines; see the docstring in `build.py`.
English comments come from `comments.en.json`; a missing translation stops the build.

After changing a step's code:

1. Run the step for real (Go 1.26, gin v1.12.0, gorm v1.31.2, go-redis v9.24.1, viper v1.21.0,
   redis_rate v10.0.1, wire v0.7.0). Steps 9+ need PostgreSQL, steps 11+ also Redis (step 17 adds gin-contrib/cors v1.7.9, step 19 bcrypt, step 20 golang-jwt/jwt v5.4.0); set
   `DATABASE_URL` (step 9) or `APP_DATABASE_DSN` / `APP_REDIS_ADDR` (step 10+) if they are not on the
   default ports. Step 22 wires by hand (`internal/di/di.go`); after editing `internal/di/wire.go` (steps 23-25), run `wire ./internal/di`.
   Step 25 has tests: `go test ./...` needs no database and no Redis.
2. Update the responses written in the slide templates with the real output.
3. `python3 scripts/dari-nol/build.py && node scripts/bundle.mjs && npm test`
   (`tests/dari-nol.test.ts` checks every code block against `examples/` and ID against EN).
