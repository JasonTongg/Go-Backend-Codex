This collection combines almost everything in Go Backend Codex into **one small project you can run**: a shop API with a single resource, **products**, plus register and login. It is deliberately simple: one resource, one kind of token, no roles, no refresh tokens.

What it uses, all of it really run:

- **Gin** for HTTP and **Gin binding tags** (validator v10) for validation;
- **Viper** for configuration (`config.yaml` + environment variables);
- **Wire** to assemble every object, with a real generated `wire_gen.go`;
- **GORM + PostgreSQL** for data;
- **Redis** for cache-aside on products and **redis_rate** for per-IP rate limiting;
- **JWT** (HS256) for login and **bcrypt** for passwords.

All code in this collection was built and run with Go 1.26, `gofmt` and `go vet` are clean, and `wire` produces exactly the same file when run again. The status codes, headers, and JSON in the [Running & Trying It](#gin-project--menjalankan) chapter are real results from `curl` against the running binary with a real PostgreSQL 16 and Redis.

## The big picture

Every request goes through the same layers:

```text
client
  |
  v
Gin router --> middleware: Recovery -> ErrorHandler -> RateLimit -> Auth (write routes only)
  |
  v
handler        read + validate input (binding), call the service, write the response
  |
  v
service        business rules: bcrypt, JWT, cache-aside
  |
  +--> Redis        product cache, rate limit counters
  |
  v
repository     GORM queries
  |
  v
PostgreSQL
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

Every file is shown **in full** in the following chapters, from the lowest level (config) to the top (main).
