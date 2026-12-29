**What it is for:** every setting of the app in one file. `config/config.go` reads it with Viper, and every key can be overridden by an environment variable starting with `APP_`.

| Section | Holds | Example env to override |
|---|---|---|
| `server` | address, Gin mode (`debug` or `release`), time limit per request | `APP_SERVER_ADDR`, `APP_SERVER_MODE` |
| `database` | the PostgreSQL address (DSN) | `APP_DATABASE_DSN` |
| `redis` | the Redis address | `APP_REDIS_ADDR` |
| `cache` | how long one product stays in Redis | `APP_CACHE_TTL` |
| `cors` | the websites allowed to call the API from a browser | |
| `rate` | the request limit per IP per minute | `APP_RATE_PER_MINUTE` |
| `auth` | the secret that signs tokens, and how long a token is valid | `APP_AUTH_SECRET` |
| `upload` | the image folder, the size limit per file, the number of files per request | `APP_UPLOAD_DIR` |

- Durations such as `5s`, `60s`, and `15m` become `time.Duration` automatically when read.
- `auth.secret` in this file is for learning only. In production, set it through `APP_AUTH_SECRET`.

**In the slides:** created in step 10, then given the `redis` and `cache` sections (step 11), `cors` (17), `rate` (18), `auth` (20), `request_timeout` (21), and `upload` (25) ([Online Shop API: From Zero](#dari-nol--slides)).

```yaml
server:
  addr: ":8080"
  mode: debug # debug or release
  request_timeout: 5s # time limit for one request
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
redis:
  addr: "localhost:6379"
cache:
  ttl: 60s # how long one product stays in Redis
cors:
  origins: # websites (frontends) allowed to call this API from a browser
    - "http://localhost:3000"
rate:
  per_minute: 60 # request limit per IP per minute
auth:
  secret: "ganti-dengan-rahasia-panjang" # in production set it with the APP_AUTH_SECRET env var
  token_ttl: 15m # the token is valid for 15 minutes
upload:
  dir: uploads # target folder for image files
  max_file_size: 2097152 # limit for one file in bytes (2 MiB)
  max_files: 5 # most files per request
```
