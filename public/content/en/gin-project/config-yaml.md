**What it is for:** all of the app's settings in one file. `config/config.go` reads it with Viper, every key can be overridden by an environment variable starting with `APP_`, and then every value is checked before the server runs.

| Section | Contents | Example env to override it |
|---|---|---|
| `server` | address, Gin mode (`debug`, `release`, or `test`), time limit per request, pause before shutdown (`drain_delay`) | `APP_SERVER_ADDR`, `APP_SERVER_MODE` |
| `database` | the PostgreSQL address (DSN) and the connection pool | `APP_DATABASE_DSN`, `APP_DATABASE_MAX_OPEN_CONNS` |
| `redis` | the Redis address and its time limits | `APP_REDIS_ADDR` |
| `cache` | how long a product stays in Redis (`ttl`) and how long a "product does not exist" mark lives (`negative_ttl`) | `APP_CACHE_TTL` |
| `cors` | websites allowed to call the API from a browser | |
| `rate` | request limits per minute: general, login per IP, and login per email | `APP_RATE_PER_MINUTE` |
| `auth` | the secret for signing tokens, the lifetime of access and refresh tokens | `APP_AUTH_SECRET` |
| `upload` | the image folder, the size limit per file, the number of files per request | `APP_UPLOAD_DIR` |

- Durations such as `200ms`, `5s`, `15m`, and `720h` automatically become a `time.Duration` when read.
- `rate.per_minute` is counted per user for logged-in users, and per IP for guests (see `middleware/ratelimit.go`).
- `auth.secret` in this file is only an example, and `Validate` refuses it on purpose: the server won't run until `APP_AUTH_SECRET` holds a secret of at least 32 characters.

**In the slides:** created in step 14 (including the connection pool), then given the `redis` and `cache` sections (step 16), Redis time limits (17), `negative_ttl` (19), `cors` (27), `rate` (28, the login limits in 31), `auth` (32, `refresh_ttl` in 35), `request_timeout` (36), `upload` (40), and `drain_delay` (46) ([Online Shop API: From Zero](#dari-nol--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug or release
  request_timeout: 5s # time limit for one request
  drain_delay: 5s # on stop: /readyz returns 503 for this long first, then Shutdown
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
  max_open_conns: 20 # at most 20 open connections
  max_idle_conns: 10 # idle connections kept for reuse
  conn_max_lifetime: 30m # a connection is replaced after 30 minutes
redis:
  addr: "localhost:6379"
  dial_timeout: 1s # time limit for opening a connection
  read_timeout: 200ms # time limit for waiting for Redis to answer
  write_timeout: 200ms # time limit for sending a command
cache:
  ttl: 60s # how long one product stays in Redis
  negative_ttl: 10s # how long "product does not exist" is remembered
cors:
  origins: # websites (frontends) allowed to call this API from a browser
    - "http://localhost:3000"
rate:
  per_minute: 60 # request limit per user per minute (per IP for guests)
  login_per_minute: 10 # POST /auth/login, per IP
  login_email_per_minute: 5 # POST /auth/login, per email
auth:
  secret: "ganti-dengan-rahasia-panjang" # example only: set it through the env APP_AUTH_SECRET
  token_ttl: 15m # an access token is valid for 15 minutes
  refresh_ttl: 720h # a refresh token is valid for 30 days
upload:
  dir: uploads # target folder for image files
  max_file_size: 2097152 # limit for one file in bytes (2 MiB)
  max_files: 5 # most files per request
```
