**What it is for:** defaults that are safe to keep in Git: port, timeouts, cache TTL, rate limits. **Secrets are not written here.** `database.dsn` and `jwt.secret` are left empty on purpose and must come from environment variables (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Empty keys are still written in the file so that Viper knows them during `Unmarshal` (see [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # required, set it with APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # required, set it with APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```
