Real results from trying this project with `curl`, step by step. How to run it is in [README.md](#gin-project--readme-md).

How it was tried:

- The server ran from a copy of the project with `config.yaml` as it is. Only the PostgreSQL 16 and Redis addresses were set through `APP_DATABASE_DSN` and `APP_REDIS_ADDR`, and `APP_AUTH_SECRET` was set to random text. The database and Redis were empty at the start.
- Every output below is real. From the `curl -i` outputs, the `Date` and `Content-Length` headers were removed to keep them short.
- Go writes header names in their canonical form: `X-RateLimit-Remaining` becomes `X-Ratelimit-Remaining`, `X-Request-ID` becomes `X-Request-Id`. The values are the same.
- `-w ' [%{http_code}]\n'` adds the status code at the end of the line, for example `[201]`.
- On this computer `localhost` answers over IPv6, so the client IP the server sees is `::1`.

## 1. Start: migrations run automatically

```bash
go run ./cmd/api
```

```text
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00001_create_products.sql (14.03ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00002_add_product_timestamps.sql (7.68ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00003_create_users.sql (19.53ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (5.8ms)"
time=2026-12-29T16:02:38.100+07:00 level=INFO msg="migrate: OK    up 00005_add_product_image.sql (11.46ms)"
time=2026-12-29T16:02:38.160+07:00 level=INFO msg=listening addr=:8080
```

The database is still empty, so all five migration files run in order. On the next start, files already recorded in the `goose_db_version` table are skipped. Between these lines, Gin's debug mode also prints a warning and the list of routes.

## 2. Register

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 9e802126384f4532

{"id":1,"email":"budi@example.com","role":"customer"}
```

Every new user gets the `customer` role. The password hash is not in the response because of the `json:"-"` tag in `model.User`. A second account, `ani@example.com`, is created the same way and gets id 2.

## 3. Same email: 409

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"email_taken","message":"email already registered"}} [409]
```

## 4. Invalid input: one object per field, in the client's language

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}} [400]
```

The same request with `Accept-Language: id`:

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -H 'Accept-Language: id' -d '{"email":"budi","password":"123"}'
```

```text
HTTP/1.1 400 Bad Request
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55
X-Request-Id: a316a4a666645c28

{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
```

`field`, `rule` and `param` are the same in every language, so a client program can read them without understanding sentences. Only `message` changes. `Content-Language: id` tells which language the answer is in.

## 5. Failed login: the same 401

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"tidakada@example.com","password":"salahsalah"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

A wrong password and an unregistered email get exactly the same answer. They also take about as long, because for an unregistered email bcrypt still runs against a fake hash.

## 6. Login

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTM1ODU4LCJpYXQiOjE3OTg1MzQ5NTh9.vjNx6RboLQfMWCppLhE4XHzzKX2ChipB07sJTvlE3p0","refresh_token":"TQMPVRPPFT5IBJJ6BN67DW3RK3","token_type":"Bearer","expires_in":900}
```

The middle part of the access token (the payload), decoded with `base64 -d`:

```text
{"role":"customer","sub":"1","exp":1798535858,"iat":1798534958}
```

The access token is valid for 900 seconds (15 minutes). The refresh token is 26 random letters, used in section 15. In the next commands, the access token is kept in a terminal variable: `TOK` for budi, `CT` for ani.

## 7. A customer may not write products: 403

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Kopi","price":20000}'
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

The first admin is made directly in the database, then budi logs in again so the new token carries the new role:

```bash
psql -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'"
psql -c 'SELECT id, email, role FROM users ORDER BY id'
```

```text
UPDATE 1
 id |      email       |   role   
----+------------------+----------
  1 | budi@example.com | admin
  2 | ani@example.com  | customer
(2 rows)
```

Payload of budi's token after logging in again:

```text
{"role":"admin","sub":"1","exp":1798535858,"iat":1798534958}
```

## 8. No token, or a fake token: 401

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer abc' -d '{"name":"Kopi","price":20000}'
```

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

## 9. Bad body: validation and broken JSON

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"","price":-5}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{bad'
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}} [400]
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

Broken JSON is not a validation error, so the answer is `bad_request` without `fields`.

## 10. Creating products

```bash
curl -i -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56
X-Request-Id: b1662c4fdf87a14c

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.03829+07:00"}
```

Teh (id 2), Susu (3), Roti (4) and Teh Tarik (5) are created the same way. `created_at` and `updated_at` are filled in automatically. `image_url` is left out while it is still empty (`omitempty`).

## 11. Product list: page by page

```bash
curl -s 'localhost:8080/products?limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?after_id=2&limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?after_id=5&limit=2' | jq -c 'map(.id)'
curl -s 'localhost:8080/products?q=teh' | jq -c 'map(.name)'
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
[1,2]
[3,4]
[]
["Teh","Teh Tarik"]
{"error":{"code":"validation_failed","fields":[{"field":"limit","rule":"min","param":"1","message":"limit must be 1 or greater"}],"message":"input is not valid"}} [400]
```

The next page is requested with `after_id` = the last id already received. An empty list `[]` means there is nothing more. `jq` is only used to shorten the output: the real response contains the full products.

## 12. One product: MISS then HIT

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 42
X-Request-Id: 692c81ae636068f5

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.03829+07:00"}
```

A second request for the same product answers `X-Cache: HIT`: the data comes from Redis, not from PostgreSQL. What Redis held at that moment:

```bash
redis-cli --scan --pattern 'toko:*'
redis-cli ttl toko:product:v2:1
```

```text
toko:refresh:265ba4b55c4a8be8c85a80c5e819cd9290fe920fde5a25dc216be722eda636b3
toko:product:v2:1
toko:refresh:fbc023f5f89789234d6c204c0831edab16d190c8cd205d27fae52a6f99c50a80
toko:refresh:6168419dc4106fcbaa1738cb2b1070fec658feba794a37b3226d8998fc791422
62
```

- `toko:product:v2:1`: the app prefix, the version of the data shape, then the product id.
- Its TTL is 62 seconds: 60 seconds from `cache.ttl` plus a little randomness (less than 10%), so keys created together do not expire together.
- The three `toko:refresh:...` keys are the refresh tokens from the three logins so far. What is stored is their SHA-256 hash, not the token.

## 13. A missing product is remembered for a while too

```bash
curl -s -D - -o /dev/null localhost:8080/products/99 | grep -i x-cache
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
curl -s -D - -o /dev/null localhost:8080/products/99 | grep -i x-cache
redis-cli get toko:product:v2:99
```

```text
X-Cache: MISS
{"error":{"code":"not_found","message":"product not found"}} [404]
X-Cache: HIT
-
```

The value `-` means "this product does not exist". For 10 seconds (`cache.negative_ttl`), requests for id 99 get a 404 from Redis without touching the database.

## 14. Updating and deleting products

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 -H 'Content-Type: application/json' \
  -H "Authorization: Bearer $TOK" -d '{"name":"Susu Coklat","price":21000}'
curl -s -D - -o /dev/null localhost:8080/products/3 | grep -i x-cache
```

```text
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-29T16:02:39.068599+07:00","updated_at":"2026-12-29T16:02:39.261856+07:00"} [200]
X-Cache: MISS
```

`updated_at` changes, and the cache for product 3 is deleted right away, so the next GET is a `MISS` and reads the new data.

```bash
curl -i -X DELETE localhost:8080/products/4 -H "Authorization: Bearer $TOK"
curl -s -w ' [%{http_code}]\n' localhost:8080/products/4
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/4 -H "Authorization: Bearer $CT"
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 50
X-Request-Id: 032b5e23db60b213

{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

204 means success without a body. Ani (a customer) is rejected with 403 before the product is even looked up.

## 15. Refresh token and logout

Budi's refresh token from the login (`$RT`) is exchanged for a new token pair, then tried once more:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT\"}"
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTM1ODU5LCJpYXQiOjE3OTg1MzQ5NTl9.vQr9y0vTydBIqhAAZauffjNOoqdmLnS8cDOMEQwLLis","refresh_token":"ORGMOLU3MBZ5TVH37KBRZNGBAM","token_type":"Bearer","expires_in":900} [200]
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

- Each refresh token can be used only once. The second try is rejected.
- The role in the new access token is read again from the database, so it is always the latest role (payload `eyJyb2xlIjoiYWRtaW4i...` = `{"role":"admin",...`).

Logout with the new refresh token (`$RT2`):

```bash
curl -i -X POST localhost:8080/auth/logout -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT2\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$RT2\"}"
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh -H 'Content-Type: application/json' \
  -H 'Accept-Language: id' -d '{}'
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 32
X-Request-Id: a6e735bfe6c7b7ac

{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
{"error":{"code":"validation_failed","fields":[{"field":"refresh_token","rule":"required","message":"refresh_token wajib diisi"}],"message":"input tidak valid"}} [400]
```

After logout, that refresh token can no longer be used. An access token already handed out stays valid until it expires (at most 15 minutes).

## 16. Image upload

Run from a folder containing `kopi.png`, `teh.png`, `virus.png` (a text file named `.png`) and `besar.jpg` (3 MB):

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $CT" -F image=@kopi.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -H 'Accept-Language: id' -F image=@besar.jpg localhost:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" \
  $(for i in 1 2 3 4 5 6; do echo -F images=@kopi.png; done) localhost:8080/images/many
ls uploads | wc -l
```

```text
{"url":"/uploads/7ef0503c9c666c22.png"} [201]
{"urls":["/uploads/2bc5f19e7fb002b2.png","/uploads/5fcca6a535392eb5.png"]} [201]
{"error":{"code":"forbidden","message":"admin only"}} [403]
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
3
```

- Every file gets a random name, so the client's file name is never used.
- `virus.png` is rejected because its content is checked, not its name.
- Messages with values in them (file name, size limit) are translated too.
- The `uploads` folder holds only 3 files: nothing from the rejected requests was saved.

## 17. Attaching an image to a product

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/products/1/image
curl -I localhost:8080/uploads/93bdfd0b6202a61c.png
curl -s localhost:8080/products/1 | jq -c '{id, name, image_url}'
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOK" -F image=@kopi.png localhost:8080/products/99/image
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/93bdfd0b6202a61c.png","created_at":"2026-12-29T16:02:39.03829+07:00","updated_at":"2026-12-29T16:02:39.412833+07:00"} [200]
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 09:02:39 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 36
X-Request-Id: 790e698f5003091c

{"id":1,"name":"Kopi","image_url":"/uploads/93bdfd0b6202a61c.png"}
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Product 1 now has an `image_url`, and the image can be opened at that URL. A GET for product 1 shows the new image right away because its cache was deleted too. For a product that does not exist, the product is checked before any file is saved.

## 18. Missing route, wrong method, id that is not a number

```bash
curl -i localhost:8080/nope -H 'Accept-Language: id'
curl -i -X PATCH localhost:8080/products
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 29
X-Request-Id: 9924cafaaee850aa

{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}}
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Language: en
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 28
X-Request-Id: a9402ff74b7253bd

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

Without `Accept-Language`, the answer is in English with `Content-Language: en`. The `Allow` header tells which methods are allowed.

## 19. CORS: a preflight from the browser

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: Content-Type, Authorization'
curl -s -w ' [%{http_code}]\n' -X OPTIONS localhost:8080/products -H 'Origin: http://evil.example' \
  -H 'Access-Control-Request-Method: POST'
```

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Headers: Content-Type,Authorization
Access-Control-Allow-Methods: GET,POST,PUT,DELETE
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Max-Age: 600
Allow: GET, POST
Vary: Origin
Vary: Access-Control-Request-Method
Vary: Access-Control-Request-Headers
X-Request-Id: a1b492ef8c753f45

 [403]
```

An origin listed in `cors.origins` gets permission. Any other origin is rejected with 403 and no body, so the browser will not send the real request.

## 20. Request ID from the client

```bash
curl -i localhost:8080/products/2 -H 'X-Request-ID: coba-123'
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 26
X-Request-Id: coba-123

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-29T16:02:39.053664+07:00","updated_at":"2026-12-29T16:02:39.053664+07:00"}
```

The server's log line for this request carries the same ID:

```text
time=2026-12-29T16:02:39.583+07:00 level=INFO msg=request request_id=coba-123 method=GET path=/products/2 route=/products/:id status=200 latency=2.023049ms
```

## 21. Health checks

```bash
curl -i localhost:8080/healthz
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8

{"status":"ok"}
{"database":"ok","redis":"ok","status":"ok"} [200]
```

The health responses have no `X-Request-Id` and no rate limit headers, because these routes are registered before all middleware. `/healthz` only answers "the process is alive", `/readyz` also checks PostgreSQL and Redis.

## 22. Login attempt limit per email

Five wrong passwords for ani, then one more, then the correct password:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
    -d '{"email":"ani@example.com","password":"salahsalah"}'
done
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

After 5 attempts in one minute (`rate.login_email_per_minute`), this email is locked for a while, even for the correct password. The limit is counted per email, so switching IPs does not help an attacker. On top of that there is a limit of 10 logins per minute per IP (`rate.login_per_minute`).

## 23. Rate limit: 429

70 requests without a token, as fast as possible:

```bash
for i in $(seq 70); do curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2; done | sort | uniq -c
curl -i localhost:8080/products/2
curl -s -D - -o /dev/null localhost:8080/products/2 -H "Authorization: Bearer $TOK" | grep -i ratelimit
redis-cli --scan --pattern 'rate:*'
```

```text
     47 200
     23 429
HTTP/1.1 429 Too Many Requests
Content-Language: en
Content-Type: application/json; charset=utf-8
Retry-After: 1
Vary: Accept-Language
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 0
X-Request-Id: 1e4eb6128af87146

{"error":{"code":"rate_limited","message":"too many requests"}}
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
rate:api:user:1
rate:login:email:ani@example.com
rate:login:email:budi@example.com
rate:login:ip:::1
rate:api:ip:::1
```

- Only 47 got through because part of this IP's 60-per-minute allowance was already used by earlier requests without a token.
- `Retry-After: 1`: 60 per minute means one new slot every second.
- A request with budi's token still has 59 left: logged-in users are counted per user (`rate:api:user:1`), guests per IP (`rate:api:ip:::1`). So many users behind one office IP do not use up each other's allowance.

## 24. Server log

Debug mode writes the log as `key=value`. 4xx statuses are written as `WARN`:

```text
time=2026-12-29T16:03:08.002+07:00 level=WARN msg=request request_id=1e4eb6128af87146 method=GET path=/products/2 route=/products/:id status=429 latency=764.936µs
time=2026-12-29T16:03:08.014+07:00 level=INFO msg=request request_id=f8b4fc5793a48324 method=GET path=/products/2 route=/products/:id status=200 latency=1.400501ms
```

With `APP_SERVER_MODE=release`, the same content is written as JSON.

## 25. Graceful shutdown

The server is stopped with `kill -TERM` (the same as Ctrl+C):

```text
time=2026-12-29T16:03:08.027+07:00 level=INFO msg=draining delay=5s
time=2026-12-29T16:03:12.535+07:00 level=INFO msg="shutting down"
time=2026-12-29T16:03:12.535+07:00 level=INFO msg="server stopped"
```

- During `server.drain_delay` (5 seconds), `/readyz` answers 503 so the load balancer stops sending new requests, but requests that still arrive are served.
- After that `Shutdown` waits for running requests to finish, then the database and Redis connections are closed.
