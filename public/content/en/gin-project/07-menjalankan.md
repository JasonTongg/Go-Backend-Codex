This chapter shows how to run the project, the real results of trying it with `curl`, and what to change before using it in production.

## How to run

You need: Go 1.26, a **PostgreSQL 16** and a **Redis** that you can reach from your machine, and an empty database named `shop`.

**1. Set up the module.**

```bash
go mod init example.com/shop
go get github.com/gin-gonic/gin@v1.12.0 \
       github.com/spf13/viper@v1.21.0 \
       github.com/google/wire@v0.7.0 \
       gorm.io/gorm@v1.31.2 \
       gorm.io/driver/postgres@v1.6.3 \
       github.com/redis/go-redis/v9@v9.24.1 \
       github.com/go-redis/redis_rate/v10@v10.0.1 \
       github.com/golang-jwt/jwt/v5@v5.3.1 \
       golang.org/x/crypto
go mod tidy
```

**2. Generate `wire_gen.go`** (once, and again whenever a provider changes). If you do not have the `wire` command yet: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
cd internal/di && wire && cd ../..
```

**3. Set the environment variables.** Only two are required. The rest already have values in `config.yaml`.

| Variable | Required | Example |
|---|---|---|
| `APP_DATABASE_DSN` | yes | `host=localhost port=5432 user=shop password=secret dbname=shop sslmode=disable` |
| `APP_JWT_SECRET` | yes, at least 32 characters | the output of `openssl rand -hex 32` |
| `APP_REDIS_ADDR` | no | `localhost:6379` (default) |
| `APP_SERVER_ADDR` | no | `:8080` (default) |

```bash
export APP_DATABASE_DSN="host=localhost port=5432 user=shop password=secret dbname=shop sslmode=disable"
export APP_JWT_SECRET="$(openssl rand -hex 32)"
```

**4. Run it** from the folder that contains `config.yaml`, because `main.go` reads `config.yaml` from the working directory.

```bash
go run ./cmd/api
```

```text
INFO listening addr=:8080
```

If the secret is empty, the app stops right away with a clear message:

```text
ERROR fatal err="jwt.secret (APP_JWT_SECRET) must be at least 32 characters"
```

## Trying it with curl

All output below comes from the real running binary, starting with an empty database. The `Date`, `Content-Length`, and `Content-Type` headers are left out to keep it short. Go writes the `X-RateLimit-*` headers as `X-Ratelimit-*` because header names are normalised. The JWT is shortened to `eyJ...`.

**1. Register**

```bash
curl -i -X POST localhost:8080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
HTTP/1.1 201 Created
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59

{"data":{"id":1,"email":"ann@example.com","created_at":"2026-12-18T15:31:09.511552215+07:00"}}
```

The password hash is not in the response because of the `json:"-"` tag.

**2. Login**

```bash
curl -s -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
{"data":{"access_token":"eyJ...","token_type":"Bearer"}}
```

Keep the token in a variable so the next steps stay short: `TOKEN=eyJ...`

**3. Creating a product without a token: 401**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 401 Unauthorized
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57

{"error":{"code":"unauthorized","message":"token is missing or invalid"}}
```

**4. Invalid body: 422 per field**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"ab","price":-5,"stock":1}'
```

```text
HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56

{"error":{"code":"validation_failed","fields":{"name":"min 3","price":"gt 0"},"message":"invalid data"}}
```

The field names in `fields` (`name`, `price`) are the JSON names, thanks to `UseJSONFieldNames`.

**5. Creating a product with a token: 201**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 201 Created
Location: /api/v1/products/1
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821047+07:00","updated_at":"2026-12-18T15:31:09.594821047+07:00"}}
```

**6. Get the product twice: MISS then HIT**

```bash
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 52

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 51

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}
```

The first request reads PostgreSQL and fills Redis. The second is served by Redis. The time in `created_at` loses its last digits because PostgreSQL stores microseconds, while the `POST` response still carries Go's nanoseconds.

**7. An update invalidates the cache**

```bash
curl -i -X PUT localhost:8080/api/v1/products/1 \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":50000,"stock":18}'
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 50

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698145+07:00"}}

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 49

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 48

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}
```

The GET after the `PUT` is a `MISS` with the **new price** (`50000`), then a `HIT`. No old data is left.

**8. List with pagination** (the database holds 3 products: two more were created the same way, `Teh Tarik` and `Gula Aren`)

```bash
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=2&per_page=2"
curl -i "localhost:8080/api/v1/products?page=0"
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 47

{"data":{"items":[{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"},{"id":2,"name":"Teh Tarik","price":15000,"stock":50,"created_at":"2026-12-18T15:31:09.60322+07:00","updated_at":"2026-12-18T15:31:09.60322+07:00"}],"page":1,"per_page":2,"total":3}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 46

(same body as above)

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45

{"data":{"items":[{"id":3,"name":"Gula Aren","price":20000,"stock":30,"created_at":"2026-12-18T15:31:09.610957+07:00","updated_at":"2026-12-18T15:31:09.610957+07:00"}],"page":2,"per_page":2,"total":3}}

HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44

{"error":{"code":"validation_failed","fields":{"page":"gte 1"},"message":"invalid data"}}
```

Each page has its own cache (`page1`, `page2`). The validation error for the query string uses the name from the `form` tag (`page`).

**9. Repeated logins until 429**

```bash
curl -i -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"wrong-password"}'
```

Run 6 times. One successful login already happened in step 2, so the allowance of 5 runs out on the fifth attempt:

```text
HTTP/1.1 401 Unauthorized                (attempt 1)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 3

{"error":{"code":"invalid_credentials","message":"wrong email or password"}}

HTTP/1.1 401 Unauthorized                (attempt 2: Remaining 2, attempt 3: Remaining 1)

HTTP/1.1 401 Unauthorized                (attempt 4)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"invalid_credentials","message":"wrong email or password"}}

HTTP/1.1 429 Too Many Requests           (attempt 5, and 6 is the same)
Retry-After: 12
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`PerMinute(5)` allows 5 requests at once, then the allowance comes back one per 12 seconds. That is why `Retry-After` is `12` (seconds).

**10. Health check**

```bash
curl -i localhost:8080/healthz
```

```text
HTTP/1.1 200 OK

{"database":"ok","redis":"ok"}
```

If PostgreSQL or Redis cannot be reached, the status is `503` and the broken part says `"down"`. The server also stops cleanly on `SIGTERM`:

```text
INFO shutting down
```

### What the output shows

- One error shape for every failure: `{"error": {"code", "message", "fields"?}}`. The client needs only one parser.
- `404` for missing data and `409` for a duplicate email come from domain errors, not from handlers.
- Redis stores the rate limit counters with the prefix `rate:` (the key `rate:shop:rl:login:::1`, because `curl` to `localhost` used IPv6). Cache keys live under `shop:product...`, and after a write the list version goes up (`shop:products:list:v4:...` becomes `v5`).
- By default GORM prints `record not found` as an error in the log for every `First` that finds nothing. That is a normal `404`, so `platform.go` silences the GORM logger and lets `ErrorHandler` log the real errors.

## What to change for production

- **Migrations, not `AutoMigrate`.** Manage the database schema with versioned migration files ([PostgreSQL: Tables](#postgresql--tabel), [GORM Connection](#gorm--koneksi)).
- **Secrets from a secret manager.** Do not write `APP_JWT_SECRET` or the database password in a file or in your shell history ([Env](#viper--env)).
- **Shorter tokens + refresh tokens, and a way to revoke.** The access token lasts 15 minutes and cannot be revoked before it expires. Add refresh tokens and a revoke list if you need them ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy and the client IP.** A per-IP rate limit is only right if `ClientIP()` is right. Fill `SetTrustedProxies` with your proxies ([Server](#gin--server), [Common Rate Limit Mistakes](#rate-limit--kesalahan-umum)).
- **TLS.** Serve over HTTPS, directly or behind a proxy ([Server](#gin--server)).
- **A more careful cache.** Consider cache stampede protection for data that is read very often ([Classic Caching Problems](#caching--masalah-klasik)).
- **Tests.** Add handler tests with `httptest` and a fake repository ([Testing](#gin--testing)).
- **Logs and monitoring.** Add request logs and metrics. This chapter leaves them out on purpose to stay short.
