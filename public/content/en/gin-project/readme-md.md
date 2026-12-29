This is **the final code of the [Online Shop API: From Zero](#dari-nol--slides) slides**, exactly the result of step 33, shown file by file. Nothing is added and nothing is left out: if you follow the slides to the end, this project is what you get.

The app is an online shop API:

- **Products**: full CRUD (list, get one, create, update, delete). Anyone may read; writing requires login.
- **User accounts**: register and login. Passwords are stored as **bcrypt** hashes, and login returns a **JWT** that is valid for 15 minutes.
- **Product image uploads**: one file, or up to 5 files at once. PNG and JPEG only, at most 2 MiB per file. Images can be opened again at `/uploads/<name>`.

All code was built and run with Go 1.26. `go vet` is clean and every test passes. The status codes, headers, and JSON in [docs/curl.md](#gin-project--docs-curl-md) are real `curl` results against the running server with real PostgreSQL 16 and Redis.

## The big picture

Every request goes through the same layers:

```anim
{
  "title": "Every request goes through the same layers",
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
    {"from": "svc", "to": "redis", "label": "product cache", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true},
    {"from": "h", "to": "mw", "label": "`c.Error`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "The client sends a request to the Gin router."},
    {"nodes": ["mw"], "text": "The middleware runs in order: RequestID, Logger, ErrorHandler, Recovery, CORS, RateLimit, Timeout, then Auth (write routes only)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The handler reads the input and validates it with `binding` tags."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "call"}, "text": "The handler calls the service, where the business rules live: bcrypt, JWT, the cache, and the upload checks."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "check"}, "text": "For a single product, the service checks the Redis cache first."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "call"}, "text": "For data from the database, the service calls the repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "The repository runs a GORM query against PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "On success, the handler writes a JSON response to the client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "On error, the handler only calls `c.Error(err)`, and the `ErrorHandler` middleware turns it into a status code and JSON."}
  ]
}
```

| Need | Library | Found in |
|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server/router.go`, `middleware/`, `handler/` |
| Validation + English/Indonesian messages | `binding` tags (validator v10), `universal-translator`, `locales` | `model/`, `validation/validation.go`, `middleware/errors.go` |
| Configuration | `viper` v1.21.0 | `config.yaml`, `config/config.go` |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform/platform.go`, `repository/` |
| Cache and rate limiting | `go-redis/v9` v9.24.1, `redis_rate/v10` v10.0.1 | `service/product.go`, `middleware/ratelimit.go` |
| Login | bcrypt (`x/crypto`), `jwt/v5` v5.4.0 | `service/auth.go`, `middleware/auth.go` |
| CORS | `gin-contrib/cors` v1.7.9 | `server/router.go` |
| Wiring every object | `wire` v0.7.0 | `di/wire.go`, `di/wire_gen.go` |

## Endpoints

| Method | Path | Access | Notes |
|---|---|---|---|
| `GET` | `/products` | public | list products, `?q=` searches names, `?limit=` 1 to 100 (default 10) |
| `GET` | `/products/:id` | public | one product, cached in Redis (header `X-Cache: HIT` or `MISS`) |
| `POST` | `/products` | **login** | create a product |
| `PUT` | `/products/:id` | **login** | update a product |
| `DELETE` | `/products/:id` | **login** | delete a product (204 with no body) |
| `POST` | `/auth/register` | public | create an account |
| `POST` | `/auth/login` | public | returns a token |
| `POST` | `/images` | **login** | upload one image, form field `image` |
| `POST` | `/images/many` | **login** | upload up to 5 images, form field `images` |
| `GET` | `/uploads/<name>` | public | an uploaded image |

- **Login** means the request carries the header `Authorization: Bearer <token>` from `/auth/login`.
- Every route is limited to **60 requests per minute per IP** and **5 seconds per request**.
- Every error has the same shape: `{"error": {"code": "...", "message": "..."}}`.

## Folder structure

```text
toko/
├── cmd/api/main.go                    ← loads config, wires with Wire, graceful shutdown
├── config.yaml                        ← every setting (env APP_... can override it)
├── go.mod, go.sum
└── internal/
    ├── apperror/apperror.go           ← AppError: an error that carries a status and a code
    ├── config/config.go               ← Viper: config.yaml + env → the Config struct
    ├── di/
    │   ├── wire.go                    ← the ingredient list for Wire
    │   └── wire_gen.go                ← output of the wire command
    ├── handler/
    │   ├── auth.go                    ← /auth/register, /auth/login
    │   ├── product.go                 ← /products
    │   ├── upload.go                  ← /images, /images/many
    │   └── response.go                ← paramID, panic, 404, 405
    ├── middleware/
    │   ├── requestid.go               ← an ID per request
    │   ├── logger.go                  ← one log line per request
    │   ├── errors.go                  ← c.Errors → JSON response
    │   ├── errors_test.go
    │   ├── ratelimit.go               ← request limit per IP
    │   ├── timeout.go                 ← time limit per request
    │   └── auth.go                    ← login required (JWT)
    ├── model/
    │   ├── product.go                 ← Product, ProductInput, ListQuery
    │   └── user.go                    ← User, AuthInput
    ├── platform/platform.go           ← opens PostgreSQL, Redis, the limiter, the logger
    ├── repository/
    │   ├── product.go                 ← the ProductRepository interface
    │   ├── gorm.go                    ← products in PostgreSQL
    │   ├── memory.go                  ← products in memory (used by tests)
    │   └── user.go                    ← users in PostgreSQL
    ├── server/
    │   ├── router.go                  ← middleware and every route
    │   ├── router_test.go
    │   └── http.go                    ← http.Server with time limits
    ├── service/
    │   ├── product.go                 ← product rules + cache-aside
    │   ├── auth.go                    ← bcrypt and JWT
    │   └── upload.go                  ← checking and storing images
    └── validation/
        ├── validation.go              ← validation messages in English and Indonesian
        └── validation_test.go
```

Dependencies point one way only: `handler` uses `service`, `service` uses `repository`, and only `di` knows them all.

Click a file in the **Explorer** panel to see its code, then open **Explanation** for notes on that file and the slide step that built it. Hover over any name in the code to see what it means. A suggested reading order: `config.yaml` and `model/`, then `repository/`, `service/`, `middleware/`, `handler/`, `server/`, `di/`, and finally `cmd/api/main.go`.

## How to run it

You need Go 1.26, **PostgreSQL**, and **Redis**.

**1. Prepare the database.** Run this as a PostgreSQL superuser (for example the `postgres` user), just like step 9:

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

The `products` and `users` tables are created automatically by `AutoMigrate` when the app starts.

**2. Run it** from the folder that holds `config.yaml`, because `main.go` reads `config.yaml` from the working directory. Libraries are downloaded automatically because `go.mod` and `go.sum` are already there.

```bash
go run ./cmd/api
```

The last line of output at start:

```text
2026/12/29 11:45:38 listening on :8080
```

Before that line, Gin's debug mode prints a warning and the list of every route.

**3. If PostgreSQL or Redis are not at the default address**, override them with environment variables, without changing any file. When this project was tried for [docs/curl.md](#gin-project--docs-curl-md), PostgreSQL ran on port 15433 and Redis on port 16390:

```bash
APP_DATABASE_DSN="postgres://toko:toko@localhost:15433/toko?sslmode=disable" \
APP_REDIS_ADDR="localhost:16390" \
go run ./cmd/api
```

Every key in `config.yaml` can be overridden the same way: `server.mode` becomes `APP_SERVER_MODE`, `auth.secret` becomes `APP_AUTH_SECRET`, and so on.

**4. Run the tests.** The tests need neither PostgreSQL nor Redis:

```bash
go test ./...
```

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
ok  	toko/internal/middleware	0.008s
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	0.032s
?   	toko/internal/service	[no test files]
ok  	toko/internal/validation	0.004s
```

**5. After changing `internal/di/wire.go`**, regenerate `wire_gen.go`. If you don't have the `wire` command yet: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
wire ./internal/di
```

Uploaded images are stored in the `uploads/` folder inside the folder the app runs from.

## What to change for production

- **Release mode**: `APP_SERVER_MODE=release`, so Gin stops printing the route list (step 29).
- **The secret from the environment**: set `APP_AUTH_SECRET` to a long random text; don't use the value in `config.yaml`.
- **Behind a proxy** (Nginx, a load balancer): replace `SetTrustedProxies(nil)` with your proxy's IP, so the rate limit sees the real client IP (step 29).
- **Migrations instead of `AutoMigrate`**: manage the database schema with migration files ([Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks)).
- **A health check** for load balancers, Docker, or Kubernetes ([Server, Graceful Shutdown & Config](#gin--server)).
- **Refresh tokens and logout** if a 15-minute token feels too short ([What Is a JWT](#jwt--pengantar)).
- **Object storage** (for example S3) for images when there is more than one server (step 26).
