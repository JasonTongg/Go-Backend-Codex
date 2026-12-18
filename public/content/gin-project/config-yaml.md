**Kegunaan:** nilai bawaan yang aman disimpan di Git: port, timeout, TTL cache, batas rate limit. **Rahasia tidak ditulis di sini.** `database.dsn` dan `jwt.secret` sengaja dikosongkan dan harus datang dari environment variable (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Kunci yang kosong tetap ditulis di file supaya Viper mengenalnya saat `Unmarshal` (lihat [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # wajib, isi lewat APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # wajib, isi lewat APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```
