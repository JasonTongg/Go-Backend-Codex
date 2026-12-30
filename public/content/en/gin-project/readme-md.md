This is **the final code of the [Online Shop API: From Zero](#dari-nol--slides) slides**, exactly the result of step 53, shown file by file. Nothing is added and nothing is left out: if you follow the slides to the end, this project is what you get.

The app is an online shop API:

- **Products**: full CRUD, a product list page by page (`after_id`), name search, and product images. Anyone may read; only an **admin** may write.
- **User accounts**: register, login, refresh token, and logout. Passwords are stored as **bcrypt** hashes. Login returns a JWT **access token** valid for 15 minutes and a **refresh token** valid for 30 days.
- **Image uploads**: one file, or up to 5 files at once. PNG and JPEG only, at most 2 MiB per file. Images can be opened again at `/uploads/<name>`.
- **Ready for production**: the database schema through migrations, a Redis cache, rate limits, logs with a request ID, health checks, and graceful shutdown.

All code was built and run with Go 1.26. `go vet` is clean and every test passes. The status codes, headers, and JSON in [docs/curl.md](#gin-project--docs-curl-md) are real `curl` results against the running server with real PostgreSQL 16 and Redis.

## The big picture

Every request passes through the same layers:

```anim
{
  "title": "Every request passes through the same layers",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "Gin router", "sub": "middleware"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"},
    {"id": "pg", "label": "PostgreSQL"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "request"},
    {"from": "mw", "to": "h"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "pg", "label": "GORM query"},
    {"from": "svc", "to": "redis", "label": "cache, tokens", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true},
    {"from": "h", "to": "mw", "label": "`c.Error`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "The client sends a request to the Gin router. `/healthz` and `/readyz` are answered right away, without middleware."},
    {"nodes": ["mw"], "text": "Other routes pass through the middleware in order: RequestID, Logger, ErrorHandler, Recovery, CORS, Authenticate, RateLimit (per user, or per IP for guests), then Timeout."},
    {"nodes": ["mw"], "text": "Write routes add RequireLogin and RequireAdmin. `POST /auth/login` adds a login limit per IP."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The handler reads the input and validates it with `binding` tags."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "call"}, "text": "The handler calls the service, where the business rules live: bcrypt, JWT, refresh tokens, the cache, and upload checks."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "check"}, "text": "For a single product, the service checks the Redis cache first. Refresh tokens and login attempt counts are stored in Redis too."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "call"}, "text": "For data from the database, the service calls the repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "The repository runs a GORM query against PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "On success, the handler writes the JSON response to the client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "On an error, the handler only calls `c.Error(err)`. The `ErrorHandler` middleware turns it into a status code and JSON, in the language from the `Accept-Language` header."}
  ]
}
```

| Need | Library | Where |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Validation + English/Indonesian messages | `validator/v10` v10.30.3 (`binding` tags), `universal-translator`, `locales` | `model/`, `validation/`, `middleware/errors.go` |
| Configuration | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Migrations | `goose/v3` v3.30.2 | `migrations/` |
| Cache, tokens, rate limits | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1, `singleflight` (`x/sync`) | `service/product.go`, `service/auth.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto`), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| CORS | `gin-contrib/cors` v1.7.9 | `server/router.go` |
| Wiring all objects | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |
| Fake Redis for tests | `miniredis/v2` v2.41.0 | `service/*_test.go` |

## Endpoints

| Method | Path | Access | Notes |
|---|---|---|---|
| `GET` | `/products` | public | product list: `?q=` searches names, `?limit=` 1 to 100 (default 10), `?after_id=` next page |
| `GET` | `/products/:id` | public | one product, cached in Redis (header `X-Cache: HIT` or `MISS`) |
| `POST` | `/products` | **admin** | create a product |
| `PUT` | `/products/:id` | **admin** | update a product |
| `DELETE` | `/products/:id` | **admin** | delete a product (204, no body) |
| `POST` | `/products/:id/image` | **admin** | attach an image to a product, form field `image` |
| `POST` | `/auth/register` | public | create an account, role `customer` |
| `POST` | `/auth/login` | public | access token + refresh token |
| `POST` | `/auth/refresh` | public | exchange a refresh token for a new token pair |
| `POST` | `/auth/logout` | public | the refresh token stops working (204) |
| `POST` | `/images` | **admin** | upload one image, form field `image` |
| `POST` | `/images/many` | **admin** | upload up to 5 images, form field `images` |
| `GET` | `/uploads/<name>` | public | an uploaded image |
| `GET` | `/healthz` | public | is the process alive? |
| `GET` | `/readyz` | public | ready for requests? (checks PostgreSQL and Redis, 503 while the server is stopping) |

- **Admin** means the request carries an `Authorization: Bearer <access_token>` header belonging to a user with the `admin` role. No token: 401. A regular user's token (`customer`): 403.
- **Rate limit**: 60 requests per minute per logged-in user, or per IP for guests. Login is also limited to 10 per minute per IP and 5 per minute per email.
- Every request is limited to **5 seconds**.
- Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`. Validation errors add `fields`: one object per wrong field, for example `{"field": "price", "rule": "gt", "param": "0", "message": "..."}`.
- Every `message` follows the `Accept-Language` header (English or Indonesian, English by default). The response carries `Content-Language: en` or `id`. `code`, `field`, `rule`, and `param` are never translated.

## Folder structure

```text
toko/
├── cmd/api/main.go                    ← loads config, wires through Wire, drain then graceful shutdown
├── config.yaml                        ← all settings (can be overridden by APP_... env)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: an error carrying a status, a code, and message values
    ├── config/config.go               ← Viper: config.yaml + env → Config struct, then checked
    ├── di/
    │   ├── wire.go                    ← the ingredient list for Wire
    │   └── wire_gen.go                ← output of the wire command
    ├── handler/
    │   ├── auth.go                    ← /auth/register, login, refresh, logout
    │   ├── product.go                 ← /products, including product images
    │   ├── upload.go                  ← /images, /images/many
    │   └── response.go                ← paramID, panic, 404, 405
    ├── logging/logging.go             ← per-request logger through the context
    ├── middleware/
    │   ├── requestid.go               ← an ID per request
    │   ├── logger.go                  ← one log line per request
    │   ├── errors.go                  ← c.Errors → JSON response in the client's language
    │   ├── errors_test.go
    │   ├── auth.go                    ← Authenticate, RequireLogin, RequireAdmin
    │   ├── ratelimit.go               ← request limit per user or per IP
    │   └── timeout.go                 ← time limit per request
    ├── migrations/
    │   ├── 00001_create_products.sql … 00005_add_product_image.sql
    │   └── migrations.go              ← runs migrations at start (goose)
    ├── model/
    │   ├── product.go                 ← Product, ProductInput, ListQuery
    │   └── user.go                    ← User, roles, AuthInput, Tokens
    ├── platform/platform.go           ← opens PostgreSQL, Redis, limiter, logger
    ├── repository/
    │   ├── product.go                 ← ProductRepository interface
    │   ├── gorm.go                    ← products in PostgreSQL
    │   ├── memory.go                  ← products in memory (used by tests)
    │   └── user.go                    ← users in PostgreSQL
    ├── server/
    │   ├── app.go                     ← App: http.Server + Health
    │   ├── health.go                  ← /healthz and /readyz
    │   ├── http.go                    ← http.Server with time limits
    │   ├── router.go                  ← middleware and every route
    │   └── router_test.go
    ├── service/
    │   ├── product.go                 ← product rules + cache-aside + singleflight
    │   ├── product_test.go
    │   ├── auth.go                    ← bcrypt, JWT, refresh tokens, login limit per email
    │   ├── auth_test.go
    │   └── upload.go                  ← image checks and storage
    └── validation/
        ├── validation.go              ← validator translators (English and Indonesian)
        ├── messages.go                ← translations of our own error messages
        └── validation_test.go
```

Dependencies point one way only: `handler` uses `service`, `service` uses `repository`, and only `di` knows them all.

Click a file in the **Explorer** panel to see its code, then open **Explanation** for notes on that file and the slide steps that built or changed it. Hover over any name in the code to see what it means. A suggested reading order: `config.yaml`, `migrations/`, and `model/`, then `repository/`, `service/`, `middleware/`, `handler/`, `server/`, `di/`, and finally `cmd/api/main.go`.

## How to run it

You need: Go 1.26, **PostgreSQL**, and **Redis**.

**1. Prepare the database.** Run as a PostgreSQL superuser (for example the `postgres` user), same as step 9:

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

You do not create the tables yourself: at start, the app runs every migration file that has not run yet (step 10).

**2. Set the token secret.** The `auth.secret` value in `config.yaml` is only an example, and the server refuses to start with it (step 32):

```text
2026/12/29 16:11:33 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
```

Make a random secret of at least 32 characters, for example with `openssl`:

```bash
export APP_AUTH_SECRET="$(openssl rand -hex 32)"
```

**3. Run it** from the folder that contains `config.yaml`, because `main.go` reads `config.yaml` from the working folder. Libraries download automatically because `go.mod` and `go.sum` are already there.

```bash
go run ./cmd/api
```

With an empty database, the start output has five migration lines and then:

```text
time=2026-12-29T16:02:38.160+07:00 level=INFO msg=listening addr=:8080
```

Before that line, Gin's debug mode also prints a warning and the list of all routes.

**4. If PostgreSQL or Redis is not at the default address**, override it through environment variables, without changing any file. When this project was tried for [docs/curl.md](#gin-project--docs-curl-md), PostgreSQL ran on port 15433 and Redis on port 16390:

```bash
APP_DATABASE_DSN="postgres://toko:toko@localhost:15433/toko?sslmode=disable" \
APP_REDIS_ADDR="localhost:16390" \
go run ./cmd/api
```

Every key in `config.yaml` can be overridden the same way: `server.mode` becomes `APP_SERVER_MODE`, `auth.secret` becomes `APP_AUTH_SECRET`, and so on.

**5. Make the first admin.** Every new account is a `customer`. After registering, turn one account into an admin directly in the database (step 33), then log in again so the new token carries the `admin` role:

```bash
psql -U toko -d toko -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
```

**6. Run the tests.** The tests need neither PostgreSQL nor Redis (Redis is replaced by `miniredis`):

```bash
go test ./...
```

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	0.176s
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	1.806s
ok  	toko/internal/service	1.000s
ok  	toko/internal/validation	0.009s
```

**7. After changing `internal/di/wire.go`**, regenerate `wire_gen.go`. If you do not have the `wire` command yet: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
wire ./internal/di
```

Uploaded images are saved in the `uploads/` folder inside the folder the app runs from (`upload.dir`).

## What to change for production

- **Release mode**: `APP_SERVER_MODE=release`, so Gin does not print the route list and logs are written as JSON (step 45).
- **Secret from the environment**: keep `APP_AUTH_SECRET` somewhere safe (for example a secret manager), never in Git. Anyone who knows the secret can make fake tokens.
- **Behind a proxy** (Nginx, a load balancer): replace `SetTrustedProxies(nil)` with your proxy's IP, so the rate limit sees the real client IP (step 45).
- **Object storage** (for example S3) for images when there is more than one server (step 41).
- **Revoking access tokens immediately** (a denylist), if a 15-minute lifetime is not enough: [Golang JWT: Logout & Revoking Tokens](#jwt--logout-revoke).
- **Testing the repository with a real database**: [Golang Gin: Testing](#gin--testing).
