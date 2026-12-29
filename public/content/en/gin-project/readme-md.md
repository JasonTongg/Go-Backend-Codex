This collection combines almost everything in Go Backend Codex into **one small project you can run**: an online shop API with a single resource, **products**, plus register and login. It is deliberately simple: one resource, one kind of token, no roles, no refresh tokens.

What it uses, all of it really run:

- **Gin** for HTTP and **Gin binding tags** (validator v10) for validation;
- **Viper** for configuration (`config.yaml` + environment variables);
- **Wire** to assemble every object, with a real generated `wire_gen.go`;
- **GORM + PostgreSQL** for data;
- **Redis** for cache-aside on products and **redis_rate** for per-IP rate limiting;
- **JWT** (HS256) for login and **bcrypt** for passwords.

All code in this collection was built and run with Go 1.26, `gofmt` and `go vet` are clean, and `wire` produces exactly the same file when run again. The status codes, headers, and JSON in [docs/curl.md](#gin-project--docs-curl-md) are real results from `curl` against the running binary with a real PostgreSQL 16 and Redis.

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
    {"nodes": ["mw"], "text": "The middleware runs in order: Recovery, ErrorHandler, RateLimit, then Auth (write routes only)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "The handler reads and validates the input with binding."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "call"}, "text": "The handler calls the service, where the business rules live: bcrypt, JWT, and cache-aside."},
    {"nodes": ["redis"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "check"}, "text": "For products, the service uses Redis as a cache."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "call"}, "text": "For data from the database, the service calls the repository."},
    {"nodes": ["pg"], "edges": ["repo>pg"], "token": {"edge": "repo>pg", "label": "query"}, "text": "The repository runs a GORM query against PostgreSQL."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "The handler writes the response to the client."},
    {"nodes": ["h", "mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "err"}, "text": "On an error, the handler only calls `c.Error(err)`, and the `ErrorHandler` middleware turns it into a status code and JSON."}
  ]
}
```

Errors are not written in handlers. A handler only calls `c.Error(err)`, and one `ErrorHandler` middleware turns it into a status code and JSON.

| Concern | Library | Where | Chapters that explain it |
|---|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server.go`, `middleware.go`, `handler.go` | [Introduction](#gin--pengantar), [Middleware](#gin--middleware), [Server](#gin--server) |
| Validation | Gin `binding` tags (validator v10) | `handler.go`, `middleware.go` | [Introduction](#gin-validation--pengantar), [Binding Sources](#gin-validation--binding-sumber), [Error Handling](#gin-validation--error-handling) |
| Configuration | `viper` v1.21.0 | `config.go`, `config.yaml` | [Introduction](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal) |
| Dependency injection | `wire` v0.7.0 | `internal/di/` | [Introduction](#wire--pengantar), [Provider Set](#wire--provider-set), [Binding Interface](#wire--binding-interface), [Error & Cleanup](#wire--error-cleanup) |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform.go`, `repository.go`, `model.go` | [Connection](#gorm--koneksi), [Model & Tags](#gorm--model-tag), [PostgreSQL](#postgresql--pengantar) |
| Cache | `go-redis/v9` v9.24.1 | `service.go` | [Cache-Aside](#caching--cache-aside), [Invalidation](#caching--invalidasi), [Key & TTL](#caching--key-ttl), [Redis String](#redis--string) |
| Rate limit | `redis_rate/v10` v10.0.1 | `middleware.go` | [Middleware](#rate-limit--middleware), [Library](#rate-limit--library) |
| Authentication | `jwt/v5` v5.3.1 + `x/crypto` bcrypt | `service.go`, `middleware.go` | [Creating Tokens](#jwt--membuat-token), [Verification](#jwt--verifikasi), [Middleware](#jwt--middleware) |

The endpoints:

| Method | Path | Access | Notes |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | public | create a user |
| `POST` | `/api/v1/auth/login` | public, **5 per minute per IP** | returns an access token |
| `GET` | `/api/v1/products` | public, cached | list, `?page=&per_page=` |
| `GET` | `/api/v1/products/:id` | public, cached | one product |
| `POST` | `/api/v1/products` | **JWT** | create a product |
| `PUT` | `/api/v1/products/:id` | **JWT** | update a product |
| `DELETE` | `/api/v1/products/:id` | **JWT** | delete a product |
| `GET` | `/healthz` | public | checks PostgreSQL and Redis |

Every route under `/api/v1` is limited to **60 requests per minute per IP**.

## Folder structure

```text
shop/
├── cmd/api/main.go                   ← loads config, builds the app with Wire, graceful shutdown
├── config.yaml                       ← defaults (secrets come from the environment)
├── go.mod
└── internal/
    ├── config/config.go              ← Viper: file + env, Unmarshal, check required values
    ├── model/model.go                ← User, Product (GORM tags) and domain errors
    ├── repository/repository.go      ← interfaces + GORM implementations
    ├── platform/platform.go          ← PostgreSQL and Redis connections (+ cleanup)
    ├── service/service.go            ← AuthService (bcrypt, JWT) and ProductService (cache-aside)
    ├── middleware/middleware.go      ← ErrorHandler, Auth (JWT), RateLimit
    ├── handler/handler.go            ← auth, products, health handlers
    ├── server/server.go              ← router and http.Server
    └── di/
        ├── app.go                    ← the App struct
        ├── wire.go                   ← provider list (wireinject build tag)
        └── wire_gen.go               ← produced by the wire command
```

Dependencies point one way: `handler` uses `service`, `service` uses `repository`, and only `di` knows everything. How to split a project like this is covered in [Project Structure](#gin--struktur-proyek).

Click a file in the **Explorer** panel to see its code. Each file's explanation is in the **Explanation** panel under the code. Suggested reading order: from the lowest level (`config.yaml`, `config.go`) up to the top (`cmd/api/main.go`).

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

## What to change for production

- **Migrations, not `AutoMigrate`.** Manage the database schema with versioned migration files ([PostgreSQL: Tables](#postgresql--tabel), [GORM Connection](#gorm--koneksi)).
- **Secrets from a secret manager.** Do not write `APP_JWT_SECRET` or the database password in a file or in your shell history ([Env](#viper--env)).
- **Shorter tokens + refresh tokens, and a way to revoke.** The access token lasts 15 minutes and cannot be revoked before it expires. Add refresh tokens and a revoke list if you need them ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy and the client IP.** A per-IP rate limit is only right if `ClientIP()` is right. Fill `SetTrustedProxies` with your proxies ([Server](#gin--server), [Common Rate Limit Mistakes](#rate-limit--kesalahan-umum)).
- **TLS.** Serve over HTTPS, directly or behind a proxy ([Server](#gin--server)).
- **A more careful cache.** Consider cache stampede protection for data that is read very often ([Classic Caching Problems](#caching--masalah-klasik)).
- **Tests.** Add handler tests with `httptest` and a fake repository ([Testing](#gin--testing)).
- **Logs and monitoring.** Add request logs and metrics. This chapter leaves them out on purpose to stay short.
