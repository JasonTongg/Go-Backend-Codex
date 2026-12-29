Real results from trying this project with `curl`, step by step. How to run it is in [README.md](#gin-project--readme-md).

How it was tried:

- The server ran with `config.yaml` as it is. Only the PostgreSQL 16 and Redis addresses were set through `APP_DATABASE_DSN` and `APP_REDIS_ADDR`. The database was empty at the start.
- Every output below is real. From the `curl -i` outputs, the `Date` and `Content-Length` headers were removed to keep them short.
- Go writes header names in their canonical form: `X-RateLimit-Remaining` becomes `X-Ratelimit-Remaining`, `X-Request-ID` becomes `X-Request-Id`. The values are the same.
- `-w ' [%{http_code}]\n'` adds the status code at the end of the line, for example `[201]`.

## 1. Register

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 59
X-Request-Id: 66d60f8c8fe1c8ec

{"id":1,"email":"budi@example.com"}
```

The password hash is not in the response because of the `json:"-"` tag in `model.User`. In the database, what is stored is a 60-character bcrypt hash starting with `$2a$10$` (checked with `psql`).

## 2. The same email: 409

```bash
curl -i -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 58
X-Request-Id: cacdbe49c3c18036

{"error":{"code":"email_taken","message":"email already registered"}}
```

## 3. Invalid input: 400 per field, in English or Indonesian

Without an `Accept-Language` header, the messages are in English:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register -H 'Content-Type: application/json' -H 'Accept-Language: id' \
  -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

With `Accept-Language: id`, the sentences in `fields` are in Indonesian. The field names (`email`, `password`) come from the `json` tag.

## 4. Failed login: the same 401

A wrong password, then an email that is not registered:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salah1234"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

The answers are exactly the same, so an outsider cannot guess which emails are registered.

## 5. Login

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NTIwNDU0LCJpYXQiOjE3OTg1MTk1NTR9.8c5sYuwzEybnem6GDJxJd06ZUjZVxlmlvSkEKQg5cLw"} [200]
```

The middle part of the token (the payload) holds `{"sub":"1","exp":1798520454,"iat":1798519554}`: user ID 1, and `exp` exactly 900 seconds (15 minutes) after `iat`. Keep the token in a variable so the next commands stay short:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .token)
```

## 6. Creating a product without a token: 401

```bash
curl -i -X POST localhost:8080/products -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 401 Unauthorized
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 51
X-Request-Id: 5dbd23abbc79bdb4

{"error":{"code":"unauthorized","message":"login required"}}
```

## 7. A bad body: validation and broken JSON

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{bad'
```

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

Broken JSON is not a validation error, so the answer is `bad_request` without `fields`.

## 8. Creating products

```bash
curl -i -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 48
X-Request-Id: 26f2b91065e1fc42

{"id":1,"name":"Kopi","price":20000}
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"  Teh  ","price":15000}'
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi Susu","price":25000}'
```

```text
{"id":2,"name":"Teh","price":15000} [201]
{"id":3,"name":"Kopi Susu","price":25000} [201]
```

The spaces around `"  Teh  "` are removed by the service (`strings.TrimSpace`).

## 9. Listing products

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"Kopi Susu","price":25000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=kopi&limit=1'
```

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit must be 1 or greater"},"message":"input is not valid"}} [400]
```

`q=kopi` matches "Kopi" and "Kopi Susu" (`ILIKE`, ignoring upper/lower case), and `limit=1` keeps only the first.

## 10. One product: a MISS, then a HIT

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 42
X-Request-Id: edac2a62436de5de

{"id":1,"name":"Kopi","price":20000}
```

```bash
curl -i localhost:8080/products/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Remaining: 41
X-Request-Id: ae6425fd356f83e7

{"id":1,"name":"Kopi","price":20000}
```

The first is read from the database (`MISS`) and then stored in Redis; the second comes straight from Redis (`HIT`). What Redis held at that moment (Redis ran on port 16390):

```bash
redis-cli -p 16390 keys '*'
redis-cli -p 16390 get product:1
redis-cli -p 16390 ttl product:1
```

```text
rate:::1
product:1
{"id":1,"name":"Kopi","price":20000}
60
```

`product:1` is the product cache with a 60-second TTL (`cache.ttl`). `rate:::1` is the rate limit count for the IP `::1` (IPv6 localhost).

## 11. Updating a product: the cache is deleted

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/1 -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Kopi Gayo","price":45000}'
curl -s -D - localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi Gayo","price":45000} [200]
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 39
X-Request-Id: f4e458dc40b5fb33

{"id":1,"name":"Kopi Gayo","price":45000}
```

After the `PUT`, the key `product:1` is deleted, so the next `GET` is a `MISS` again and reads the new data, not the old data from the cache.

## 12. Deleting a product

```bash
curl -i -X DELETE localhost:8080/products/2 -H "Authorization: Bearer $TOKEN"
```

```text
HTTP/1.1 204 No Content
X-Ratelimit-Remaining: 38
X-Request-Id: f83c1a9a53ed9014
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/2
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2 -H "Authorization: Bearer $TOKEN"
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

204 means success with no body. After the delete, the same `GET` and `DELETE` answer 404. An `id` that is not a number answers 400.

## 13. Uploading one image

`kopi.png` is a real 99-byte PNG:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/f98bb118e294a195.png"} [201]
```

```bash
curl -s -D - -o got.png localhost:8080/uploads/f98bb118e294a195.png
```

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 99
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 04:45:55 GMT
X-Ratelimit-Remaining: 31
X-Request-Id: f6019fb69a7253df
```

The new file name is random, not `kopi.png`. The downloaded file is byte-for-byte the same as the original (checked with `cmp`). Here `Content-Length` is kept on purpose: 99 bytes, the size of `kopi.png`.

## 14. Rejected uploads, and uploading many files

Each row was sent with `curl -s -w ' [%{http_code}]\n'` to `localhost:8080`, with the token except in the first row. `virus.png` holds the text `echo hacked`, `besar.png` is 3,000,008 bytes (starting with the PNG signature).

| What was sent | Status | Response |
|---|---|---|
| `-F image=@kopi.png` to `/images`, **without** a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `-F image=@virus.png` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `-F image=@besar.png` | 413 | `{"error":{"code":"file_too_large","message":"besar.png: each file must be at most 2097152 bytes"}}` |
| `-F title=kopi` (a form without a file) | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| a JSON body `{}` | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| `-F images=@kopi.png -F images=@teh.png` to `/images/many` | 201 | `{"urls":["/uploads/65d7ac2895b314f5.png","/uploads/bfbef12cc6ab4f3f.png"]}` |
| 6 × `-F images=@kopi.png` to `/images/many` | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| `-F images=@kopi.png -F images=@virus.png` to `/images/many` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |

The contents of the `uploads/` folder after all the tries above:

```bash
ls uploads
```

```text
65d7ac2895b314f5.png
bfbef12cc6ab4f3f.png
f98bb118e294a195.png
```

Only the three files from the successful uploads. The last row of the table (`kopi.png` + `virus.png`) stored nothing, even though `kopi.png` on its own is valid: every file is checked first, and only then stored.

## 15. A missing route and a wrong method

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
curl -s -w ' [%{http_code}]\n' -X PATCH localhost:8080/products
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
{"error":{"code":"method_not_allowed","message":"method not allowed"}} [405]
```

## 16. CORS: a preflight from the browser

A browser asks first with `OPTIONS` before calling the API from another website. From an origin listed in `cors.origins`:

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: Content-Type, Authorization'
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
X-Request-Id: fab58b74626c7851
```

```bash
curl -i -X OPTIONS localhost:8080/products -H 'Origin: http://jahat.example' \
  -H 'Access-Control-Request-Method: POST'
```

```text
HTTP/1.1 403 Forbidden
Allow: GET, POST
X-Request-Id: 64653f7c8f375f9c
```

Another origin is refused with 403 and no `Access-Control-Allow-Origin` header, so the browser will not send the real request. `Access-Control-Max-Age: 600` comes from `MaxAge: 10 * time.Minute`.

## 17. A request ID from the client

```bash
curl -s -D - -o /dev/null -H 'X-Request-ID: coba-123' localhost:8080/products/3
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Remaining: 23
X-Request-Id: coba-123
```

The client's ID is used and sent back. The server log line for this request:

```text
time=2026-12-29T11:45:55.120+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=2.530231ms request_id=coba-123
```

## 18. Rate limit: 429

70 requests in a row from the same IP. Part of the 60-per-minute budget was already used by the tries before:

```bash
for i in $(seq 1 70); do curl -s -o /dev/null -w '%{http_code} ' localhost:8080/products; done
```

```text
200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 200 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429 429
```

```bash
curl -i localhost:8080/products
```

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 1
X-Ratelimit-Remaining: 0
X-Request-Id: b387d44b6a0213bc

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`Retry-After: 1`: 60 per minute means one new request allowed every second.

## 19. The server log

The `Logger` middleware writes one line per request. A few real lines from the tries above:

```text
time=2026-12-29T11:45:54.591+07:00 level=INFO msg=request method=POST path=/auth/register route=/auth/register status=201 latency=68.096581ms request_id=66d60f8c8fe1c8ec
time=2026-12-29T11:45:54.656+07:00 level=WARN msg=request method=POST path=/auth/register route=/auth/register status=409 latency=57.997857ms request_id=cacdbe49c3c18036
time=2026-12-29T11:45:54.948+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.97306ms request_id=edac2a62436de5de
time=2026-12-29T11:45:54.955+07:00 level=INFO msg=request method=GET path=/products/1 route=/products/:id status=200 latency=1.017355ms request_id=ae6425fd356f83e7
time=2026-12-29T11:45:55.091+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=461.761µs request_id=3b3076dcc5b16770
time=2026-12-29T11:46:04.032+07:00 level=WARN msg=request method=GET path=/products route=/products status=429 latency=405.595µs request_id=b387d44b6a0213bc
```

A 4xx status is written as `WARN`. Register is slow (about 60 ms) because bcrypt is slow on purpose. The second request to `/products/1` (HIT) is faster than the first (MISS). An address with no route has `route=""`.

## 20. Graceful shutdown

The server was stopped with `kill -TERM <pid>`. The last two log lines:

```text
2026/12/29 11:46:23 shutting down...
2026/12/29 11:46:23 server stopped
```
