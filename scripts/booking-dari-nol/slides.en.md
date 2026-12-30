In these slides we build a **Ticket Booking API** from zero to a proper API. Our example: a concert called "Konser Senja" with 100 seats and a ticket price of 150000. A buyer picks seat numbers, the seats are held for 10 minutes, and then they are paid for through a payment gateway. We start with a very simple version, then improve it bit by bit.

How is this different from the [Online Shop API](#dari-nol--slides)? In a booking system, **the items are limited and people fight over them**. A hundred people can press the "book" button in the same second for the last 10 seats. An API that looks correct when you test it alone can sell more tickets than there are seats. Most of these slides are about preventing that.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **Change:** the new code, or a `diff`. In a `diff`, lines starting with `+` are added, and lines starting with `-` are removed.
3. **Run and try it:** the commands to check it, their real result, and which part of that result proves the code works.
4. **But something is still missing:** we try what isn't handled yet, look at the result, then decide what the next step adds.
5. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every result shown is a real result. The full code of each step is in `examples/booking-dari-nol/step01` to `step28` in this docs repo.

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

> **When to read these slides?** After the [Online Shop API](#dari-nol--slides) slides. The basics covered there (Gin, the handler/service/repository layers, GORM, goose, Viper, JWT, middleware, Wire) are only repeated briefly here. The new topics, explained slowly: transactions, row locks, seats that must never be sold twice, hold times, workers, payments that are safe to retry, webhooks, and state machines.

## Words you will see a lot

| Term | Meaning | Example in these slides |
| --- | --- | --- |
| **event** | a show whose tickets are sold | Konser Senja, quota 100 |
| **quota** | the number of tickets sold for one event | `"quota":100` |
| **sold** | the number of tickets already sold | `"sold":13` |
| **booking** | one order: the event, the seat numbers, the status | booking 7, seats `[11, 12]` |
| **race condition** | two requests run at the same time and overwrite each other, so the result is wrong | 100 tickets sold from a quota of 10 |
| **transaction** | several database commands that all succeed or are all cancelled | save the booking + the seats |
| **lock** | a mark in the database: "this row is in use, wait" | `SELECT ... FOR UPDATE` |
| **idempotent** | sending it twice gives the same result as sending it once | the pay button clicked twice |
| **webhook** | a request from another service to our API to tell us something | "payment 3 succeeded" |

`curl` is a terminal program for sending requests. We use it as our client throughout these slides.

## The road ahead

| Step | What is added | Why |
| --- | --- | --- |
| 1 | A list of events in memory | the zero point: the simplest Gin API |
| 2 | Layers + validation | tidy like the Online Shop API, wrong input is rejected |
| 3 | PostgreSQL + GORM + goose | data isn't lost when the server stops |
| 4 | Viper + config checks | the database address and port are not written in the code |
| 5 | The first booking | buyers can book tickets |
| 6 | Transaction + `FOR UPDATE` | tickets are never sold beyond the quota |
| 7 | One conditional `UPDATE` | just as safe, less waiting |
| 8 | A `version` column | two admins don't overwrite each other when editing an event |
| 9 | `CHECK` in the database | the database itself guards the quota rule |
| 10 | Seat numbers + `UNIQUE` | one seat can't be sold twice |
| 11 | Several seats at once | you get all the seats, or none at all |
| 12 | `pending` status + a time limit | seats are held while the buyer pays |
| 13 | Worker + graceful shutdown | unpaid seats are released automatically |
| 14 | `FOR UPDATE SKIP LOCKED` | two servers don't release the same seats |
| 15 | Paying (simulated) | a booking can become `paid` |
| 16 | `Idempotency-Key` | clicking twice doesn't pay twice |
| 17 | Webhook + HMAC signature | the payment result comes from the payment gateway and can't be faked |
| 18 | State machine | a duplicate or late webhook doesn't break the status |
| 19 | One active payment | two tabs don't create two payments |
| 20 | Register, login, JWT | every booking has an owner |
| 21 | Admin role + owner | only the owner sees their bookings, only admins change events |
| 22 | Redis cache | event details are fast, the database does less work |
| 23 | Rate limit per user | one user can't grab all the seats with a script |
| 24 | Request ID + `slog` + central errors | every error can be traced in the log |
| 25 | Wire + `App` | a short `main.go`, all components are wired automatically |
| 26 | `/healthz` and `/readyz` | the load balancer knows when the server is ready |
| 27 | Tests with a real database | the fight for seats is checked automatically |
| 28 | Service tests with a fake repository | business rules are checked automatically, fast, no database |

What you need: Go 1.26 or later, curl, PostgreSQL (from step 3), and Redis (from step 22). Note: the outputs in these slides use ports 18080 (API), 15434 (PostgreSQL), and 16391 (Redis), because the experiments ran on a separate server. On your computer, use the default ports 8080, 5432, and 6379 as in `config.yaml`.

## Step 1: a list of events in memory

In this step you will build an API that lists events and adds new ones.

**What it is for:** the simplest starting point. Everything is in one `main.go` file, and the data lives in memory. If Gin is still new to you, first read steps 1 to 4 of the [Online Shop API](#dari-nol--slides) or [Golang Gin: Introduction](#gin--pengantar).

```bash
mkdir booking && cd booking
go mod init booking
go get github.com/gin-gonic/gin
```

@@code step01/main.go 1-28@@

- `Event` is the data for one show. The tag `json:"starts_at"` sets the field name in the JSON.
- `Quota` is the number of tickets for sale. This is the number people will fight over later.
- `mu` (a mutex) guards the `events` slice so two requests don't write to it at the same time.

## Step 1: routes

@@code step01/main.go 30-67@@

- `GET /events` sends all events. `GET /events/:id` looks for one event, or answers 404.
- `POST /events` reads JSON from the body with `c.ShouldBindJSON`, gives it an id, then saves it.

## Step 1: run and try it

```bash
go run .
curl -i localhost:8080/events/2
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 92

{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /events` | 200 | `[{"id":1,"name":"Konser Senja",...},{"id":2,"name":"Stand Up Malam",...}]` |
| `GET /events/9` | 404 | `{"error":"event not found"}` |

`200 OK` and the JSON for event 2 prove that the route and the lookup work.

## Step 1: but something is still missing

Let's send events that are clearly wrong: a negative quota, then an event that is almost empty.

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` `{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}` | 201 | `{"id":3,"name":"Teater Anak",...,"quota":-5}` |
| `POST /events` `{"price":-1}` | 201 | `{"id":4,"name":"","starts_at":"0001-01-01T00:00:00Z","price":-1,"quota":0}` |

Both are **accepted** with `201`. Now there is an event with a quota of `-5`, and an event with no name and a price of `-1`. Nothing checks the input.

The second problem: all the code is in one file. Once bookings and payments are added, `main.go` will get very long.

In step 2 we add validation and split the code into layers, like in the Online Shop API.

**Now our API can** list events and add new ones.

## Step 2: layers and validation

In this step you will split `main.go` into layers, and reject wrong input.

**Problem:** an event with a quota of `-5` is accepted, and all the code piles up in one file.

The folder layout is the same as in the [Online Shop API](#dari-nol--slides) (steps 5 to 8 there):

```text
booking/
├── cmd/api/main.go            wires everything, then starts the server
└── internal/
    ├── model/event.go         data shape + input rules
    ├── repository/            stores and reads data
    ├── service/event.go       business rules
    └── handler/               HTTP: reads requests, writes responses
```

@@code step02/internal/model/event.go@@

- `Event` is the stored data. `EventInput` holds only the fields the client may send, with their rules in the `binding` tag.
- `required` means it must be filled in, `gt=0` more than 0, `gte=0` 0 or more, `lte=100000` at most 100000, `max=100` at most 100 letters. The full list is in [Gin Validation: Built-in Tags](#gin-validation--tag-bawaan).

## Step 2: repository and service

@@code step02/internal/repository/event.go@@

The `EventRepository` interface is a list of what the storage can do. For now, `Memory` fills it (a slice in memory, in the file `memory.go`). In step 3 we replace it with PostgreSQL without changing the service.

@@code step02/internal/service/event.go 11-38@@

The service tidies the name with `strings.TrimSpace` and knows nothing about HTTP.

## Step 2: one error shape

@@code step02/internal/handler/response.go 27-71@@

- Every error is sent in the same shape: `{"error":{"code":"...","message":"..."}}`. The client only needs to read `code`.
- `failBind` turns a validation error into a list of the wrong fields, for example `{"quota":"gt=0"}`.
- `fail` translates an error from the service into an HTTP status. An unknown error becomes 500, and its details are only written to the log.

The handler (`internal/handler/event.go`) only reads the input, calls the service, then calls `c.JSON`, `failBind`, or `fail`.

## Step 2: run and try it

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` quota `-5` | 400 | `{"error":{"code":"validation_failed","fields":{"quota":"gt=0"},"message":"input is not valid"}}` |
| `POST /events` `{"price":-1}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}` |
| `POST /events` body `{rusak` | 400 | `{"error":{"code":"bad_request","message":"invalid JSON body"}}` |
| `POST /events` Teater Anak, quota 40 | 201 | `{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}` |
| `PUT /events/3` price 60000 | 200 | `{"id":3,...,"price":60000,"quota":40}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |
| `GET /events/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

The first two rows are the proof: wrong events are now rejected with `400`, and `fields` names every wrong field along with its rule.

## Step 2: but something is still missing

Stop the server with Ctrl+C, start it again, then look for the "Teater Anak" event you just created:

```bash
curl localhost:8080/events/3
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

**Event 3 is gone.** The data only lives in memory, so it disappears when the server stops. For a booking system this is fatal: buyers' bookings would disappear too.

In step 3 we store the data in **PostgreSQL**.

**Now our API can** reject wrong input with a clear message, and the code is organized in layers.

## Step 3: PostgreSQL, GORM, and goose

In this step you will store events in PostgreSQL.

**Problem:** the data is lost every time the server stops.

The tools are the same as in the Online Shop API (steps 9 and 10 there): **GORM** to read and write tables from Go, and **goose** to create tables with migration files. The full explanation is in [GORM: Connection](#gorm--koneksi).

```bash
go get gorm.io/gorm gorm.io/driver/postgres github.com/pressly/goose/v3
```

The first migration, `internal/migrations/00001_create_events.sql`:

@@code step03/internal/migrations/00001_create_events.sql@@

- `-- +goose Up` holds the commands that create the table. `-- +goose Down` undoes them.
- `BIGSERIAL` creates automatic ids 1, 2, 3, and so on. `TIMESTAMPTZ` stores a time along with its time zone.

## Step 3: the GORM repository

`memory.go` is deleted. `internal/repository/event.go` now holds the same interface, plus `EventGorm`:

@@code step03/internal/repository/event.go 21-59@@

- `First(&e, id)` looks for one row. If there is none, GORM returns `gorm.ErrRecordNotFound`, which we turn into `model.ErrNotFound` (the service doesn't need to know about GORM).
- `Select(...).Updates(e)` changes only those four columns. `RowsAffected == 0` means the id doesn't exist.

## Step 3: running migrations at start

@@code step03/internal/migrations/migrations.go 13-33@@

- `//go:embed *.sql` puts all the `.sql` files inside the program, so the server doesn't need the migrations folder when it runs.
- `NewPostgresSessionLocker` locks the migration: if two servers start at the same time, only one of them runs it.

## Step 3: main.go

@@code step03/cmd/api/main.go 18-44@@

- `TranslateError: true` lets us check PostgreSQL errors with `errors.Is`, for example `gorm.ErrDuplicatedKey`. This matters from step 10.
- `SetMaxOpenConns(20)`: at most 20 connections to PostgreSQL. It is explained in step 12 of the Online Shop API.

## Step 3: run and try it

```bash
export DATABASE_URL="postgres://booking:booking@127.0.0.1:15434/booking?sslmode=disable"
go run ./cmd/api
```

The first line in the log shows the migration ran:

```text
2026/12/29 15:12:34 migrate: OK    up 00001_create_events.sql (13.09ms)
```

After creating two events, we stopped the server and started it again. `GET /events` still answers:

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

The data survives a restart. (About the `+07:00` time: the PostgreSQL in this experiment uses the Asia/Jakarta time zone.)

## Step 3: but something is still missing

The database address is still written in the code (`localhost:5432` as a fallback), and so is the port `:8080`. Now try starting a second server while the first one is still running:

```text
[GIN-debug] Listening and serving HTTP on :18080
[GIN-debug] [ERROR] listen tcp :18080: bind: address already in use
```

The second server fails, but the program **ends with exit code 0**, the code for "success". The cause: the error from `r.Run(...)` is never checked. A deploy script would think the server is running.

In step 4 we move the settings to a config file, check them at start, and check the error from `r.Run`.

**Now our API can** store events in PostgreSQL, and the table is created automatically by a migration.

## Step 4: config with Viper

In this step you will read the server and database addresses from `config.yaml`, which environment variables can override.

**Problem:** the settings are written in the code, and a server that fails to start gives no sign.

It works the same way as steps 14 and 15 of the Online Shop API. The full explanation of Viper is in [Viper: Introduction](#viper--pengantar).

@@code step04/config.yaml@@

@@code step04/internal/config/config.go 27-61@@

- `SetEnvPrefix("APP")` + `AutomaticEnv()`: the env `APP_SERVER_ADDR` overrides `server.addr`, and `APP_DATABASE_DSN` overrides `database.dsn`.
- `Validate` collects **all** the mistakes with `errors.Join`, so you can fix them all at once.

## Step 4: main.go

@@diff step03/cmd/api/main.go step04/cmd/api/main.go hunks=3-5@@

`r.Run` is now checked. If it fails, `log.Fatalf` writes the error and exits with exit code 1.

## Step 4: run and try it

A second server on a port that is already in use:

```text
2026/12/29 15:13:37 listen: listen tcp :18080: bind: address already in use
exit=1
```

A wrong config (`addr: ""` in `config.yaml`, and `APP_DATABASE_MAX_OPEN_CONNS=0`):

```text
2026/12/29 15:13:37 config: invalid config:
server.addr is required
database.max_open_conns must be at least 1 (got 0)
exit=1
```

Both mistakes show up together, and the server refuses to run. With `APP_SERVER_ADDR=:19090`, the server runs on port 19090 without changing the file:

```text
[GIN-debug] Listening and serving HTTP on :19090
```

## Step 4: but something is still missing

Our API is tidy now, but it can't do its main job yet. Try booking a ticket:

```bash
curl -i -X POST localhost:8080/events/1/bookings
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 18

404 page not found
```

There is no route for booking yet. In step 5 we create the first booking.

**Now our API can** read its settings from `config.yaml` and env, and refuse to run if the config is wrong.

## Step 5: the first booking

In this step you will build `POST /events/:id/bookings`: booking several tickets for one event.

**Problem:** events exist, but nobody can book them yet.

**What it is for:** this is the heart of a booking system. We start with the way that is easiest to think about: read the tickets left, check, then save.

A new migration, `00002_create_bookings.sql`. Events get a `sold` column (tickets sold), and there is a `bookings` table:

@@code step05/internal/migrations/00002_create_bookings.sql@@

`REFERENCES events (id)` is a **foreign key**: a booking can only point to an event that really exists.

@@code step05/internal/model/booking.go@@

One booking holds at most 10 tickets (`lte=10`).

## Step 5: the Book service

@@code step05/internal/service/booking.go 20-41@@

Four steps that make sense: read the event, check the tickets left, save the booking, write the new `sold`. `SetSold` is a new method in `EventRepository` (one `UPDATE events SET sold = ?`), and `BookingRepository.Create` saves one booking row.

The handler (`internal/handler/booking.go`) is like the event handler: `parseID`, `ShouldBindJSON`, call the service, then `201`. In `fail`, the new errors get a status:

@@diff step04/internal/handler/response.go step05/internal/handler/response.go@@

**409 Conflict** means the request is valid, but it clashes with the current state of the data (the tickets are sold out).

## Step 5: run and try it

The event "Promo Kilat" has a quota of 10. We book 8, then 3, then 2, then 1:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/3/bookings` `{"quantity":8}` | 201 | `{"id":3,"event_id":3,"quantity":8,...}` |
| `POST /events/3/bookings` `{"quantity":3}` | 409 | `{"error":{"code":"sold_out","message":"not enough tickets left"}}` |
| `POST /events/3/bookings` `{"quantity":2}` | 201 | `{"id":4,"event_id":3,"quantity":2,...}` |
| `POST /events/3/bookings` `{"quantity":1}` | 409 | `{"error":{"code":"sold_out",...}}` |
| `GET /events/3` | 200 | `{"id":3,"name":"Promo Kilat",...,"quota":10,"sold":10}` |
| `POST /events/2/bookings` `{"quantity":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"quantity":"required"},...}}` |
| `POST /events/2/bookings` `{"quantity":49}` | 400 | `{"error":{"code":"validation_failed","fields":{"quantity":"lte=10"},...}}` |
| `POST /events/9/bookings` `{"quantity":1}` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

8 + 2 = 10 tickets sold, and the rest are rejected. `{"quantity":0}` gets `required`, not `gt=0`: to the validator, the number 0 is the same as "not filled in". When we try them one at a time, everything is correct.

## Step 5: but something is still missing

In the real world, buyers don't come one at a time. We create an event "Flash Sale" with a quota of 10 (id 4), then send **100 requests at the same time**, each booking 1 ticket. The `&` runs curl in the background, so a hundred curls run at once:

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

```text
    100 201
```

**A hundred requests got `201`.** Check the database:

```text
 bookings | tickets
----------+---------
      100 |     100

 quota | sold
-------+------
    10 |    2
```

There are 100 bookings for an event that has only 10 seats, and the `sold` column is only `2`. This is called a **race condition**. If this were a real concert, 90 people would show up with no seat.

## Step 5: why does this happen?

```anim
{
  "title": "Two requests read the same tickets left",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "PostgreSQL", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ra", "label": "read: sold 9"},
    {"from": "b", "to": "db", "id": "rb", "label": "read: sold 9"},
    {"from": "a", "to": "db", "id": "wa", "label": "booking + sold = 10"},
    {"from": "b", "to": "db", "id": "wb", "label": "booking + sold = 10"},
    {"from": "db", "to": "db", "id": "res", "label": "2 booked, sold 10"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin runs every request in its own goroutine, so A and B run at the same time."},
    {"nodes": ["a", "db"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "A reads the event: quota 10, sold 9. There is 1 left, so it passes the check."},
    {"nodes": ["b", "db"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "B reads the event before A has written: also sold 9, also passes."},
    {"nodes": ["a", "db"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "A saves its booking and writes sold = 9 + 1 = 10."},
    {"nodes": ["b", "db"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "B also saves its booking and writes sold = 10, overwriting what A wrote."},
    {"nodes": ["db"], "edges": ["res"], "text": "The result is 2 bookings for the 1 last seat, and sold only went up by 1. With 100 requests, this gap is hit many times."}
  ]
}
```

The problem is the **gap between reading and writing**. During that gap, another request can read the same number. In step 6 we close that gap with a **transaction** and a **row lock**.

**Now our API can** accept ticket bookings, as long as buyers come one at a time.

## Step 6: transactions and SELECT ... FOR UPDATE

In this step you will make reading, checking, and writing one unit that no other request can slip into.

**Problem:** 100 requests at the same time get 100 bookings for 10 seats.

**What it is for:** two tools from PostgreSQL:

- **Transaction** (`BEGIN ... COMMIT`): several commands count as one. If one of them fails, they are all cancelled (**ROLLBACK**).
- **`SELECT ... FOR UPDATE`**: reads a row and **locks** it. Another transaction that wants to lock the same row has to wait until we COMMIT or ROLLBACK.

It's like a queue at a single cashier: whoever holds the event row, the others wait behind them. The full explanation is in [PostgreSQL: Transaction & Lock](#postgresql--transaction-lock) and [GORM: Transaction](#gorm--transaction).

## Step 6: Book in the repository

Since transactions are a database matter, `Book` moves to the repository:

@@code step06/internal/repository/booking.go 13-55@@

- `Transaction(func(tx) error)`: GORM opens a transaction. If the function returns `nil`, it COMMITs. If it returns an error, it does a ROLLBACK. Every command inside must use `tx`, not `r.db`.
- `clause.Locking{Strength: "UPDATE"}` adds `FOR UPDATE` to the end of the `SELECT`.
- `SetSold` in `EventRepository` is removed, because `sold` is now written inside the transaction.

## Step 6: the service gets short

@@code step06/internal/service/booking.go 10-22@@

The service no longer reads the event itself. The check and the save must happen inside the same transaction, and the transaction lives in the repository.

```anim
{
  "title": "FOR UPDATE makes the second request wait",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "event row", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "la", "label": "FOR UPDATE: gets"},
    {"from": "b", "to": "db", "id": "lb", "label": "FOR UPDATE: wait"},
    {"from": "a", "to": "db", "id": "ca", "label": "sold = 10, COMMIT"},
    {"from": "db", "to": "b", "id": "gb", "label": "read: sold 10", "dashed": true},
    {"from": "b", "to": "b", "id": "no", "label": "409 sold_out"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["la"], "token": {"edge": "la", "label": "A"}, "text": "A opens a transaction and locks the event row with FOR UPDATE. It reads: sold 9."},
    {"nodes": ["b", "db"], "edges": ["lb"], "token": {"edge": "lb", "label": "B"}, "text": "B wants to lock the same row. PostgreSQL makes it wait."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A saves its booking, writes sold = 10, then COMMITs. The lock is released."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "10"}, "text": "Only now does B get the lock, and it reads the latest number: sold 10."},
    {"nodes": ["b"], "edges": ["no"], "text": "Nothing is left, so B does a ROLLBACK and its client gets 409 sold_out."}
  ]
}
```

## Step 6: run and try it

The same experiment: a new event with a quota of 10 (id 5), 100 requests at the same time.

```text
     10 201
     90 409
```

```text
 bookings | tickets
----------+---------
       10 |      10
```

Exactly 10 succeed, 90 get `409 sold_out`, and `GET /events/5` shows `"quota":10,"sold":10`. No more tickets are sold beyond the quota.

This is the PostgreSQL log for one booking (with `log_statement = all`). The order is exactly like our code:

```text
statement: begin
SELECT * FROM "events" WHERE "events"."id" = $1 ORDER BY "events"."id" LIMIT $2 FOR UPDATE
INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
UPDATE "events" SET "sold"=$1 WHERE "id" = $2
statement: commit
```

## Step 6: but something is still missing

This code is **already correct**. The weak spot is speed: the lock is held from `SELECT ... FOR UPDATE` until `COMMIT`, which is **four commands**, and every command is one round trip between the app and the database. During that time, every buyer of the same event waits.

On the same computer, a round trip takes almost no time. In production, the app and the database are usually on different machines, and every round trip takes time. We measured it with `pgbench` (PostgreSQL's built-in benchmark tool): 20 clients book the same event for 8 seconds, through a proxy that adds a 0.5 ms delay in each direction, like a network:

| Method | Transactions per second | Average time |
| --- | --- | --- |
| `SELECT ... FOR UPDATE` then `UPDATE` | 87 | 230 ms |

In step 7 we try a method with fewer round trips, then compare the two.

**Now our API can** sell tickets without going over the quota, even when 100 buyers book in the same second.

## Step 7: one UPDATE that checks and adds

In this step you will combine "check the tickets left" and "add to sold" into one SQL command.

**Problem:** the row lock is held for four round trips to the database.

**What it is for:** PostgreSQL can check a condition and change a row in **one command**:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 4 AND sold + 1 <= quota;
```

If there are enough tickets, the row changes (1 row). If there aren't, no row changes (0 rows). While the command runs, PostgreSQL locks the row by itself, so there is no gap between the check and the write. A command like this is called **atomic**: it happens completely, or not at all.

## Step 7: the new Book

@@code step07/internal/repository/booking.go 26-58@@

- `gorm.Expr("sold + ?", qty)` produces the SQL `sold = sold + 1`. PostgreSQL computes it from the latest number in the table, not from a number Go read earlier.
- `RowsAffected == 0`: no row changed. `whyNot` checks whether the event exists, to tell a 404 from a 409.
- It is still inside a transaction: if the booking `INSERT` fails, the `sold` `UPDATE` is cancelled too.

## Step 7: run and try it

The 100 simultaneous requests experiment (a new event with a quota of 10, id 18):

```text
     10 201
     90 409
```

The result is just as correct as in step 6. The PostgreSQL log for one booking now has only two commands between `begin` and `commit`:

```text
statement: begin
UPDATE "events" SET "sold"=sold + $1 WHERE id = $2 AND sold + $3 <= quota
INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
statement: commit
```

A comparison with `pgbench` (20 clients, 8 seconds, the same event):

| Method | Direct: transactions/second | With 0.5 ms delay: transactions/second | With delay: average |
| --- | --- | --- | --- |
| `FOR UPDATE` (step 6) | 282 | 87 | 230 ms |
| Conditional `UPDATE` (step 7) | 315 | 117 | 170 ms |

On the same computer the difference is small (282 and 315). Once there is network delay, the conditional `UPDATE` serves about 35% more bookings, because the lock is held for a shorter time.

## Step 7: but something is still missing

Booking is safe now. Let's look at the admin side. Two admins open event 1 at the same time, and both read the price 150000:

| Who | Request | Response |
| --- | --- | --- |
| Admin A | `PUT /events/1` price 175000 | `{"id":1,"name":"Konser Senja",...,"price":175000,...}` |
| Admin B | `PUT /events/1` name "Konser Senja Spesial", old price 150000 | `{"id":1,"name":"Konser Senja Spesial",...,"price":150000,...}` |
| | `GET /events/1` | `{"id":1,"name":"Konser Senja Spesial",...,"price":150000,...}` |

Admin A's price increase is **lost without a trace**. Admin B doesn't know that the data they sent was out of date. This is called a **lost update**.

We can't use `FOR UPDATE` here: an admin reads the data, then thinks for a few minutes before saving. A database lock must not be held that long.

**Now our API can** sell tickets safely and faster, with one conditional `UPDATE`.

## Step 8: a version column for editing events

In this step you will reject changes made from out-of-date data.

**Problem:** two admins edit an event at the same time, and the first change is lost.

**What it is for:** every event has a `version` number. The client sends the version number it read. The server only saves if the version is still the same, then increases it. If it has changed, the server answers **409** and the client must read the data again. This is called **optimistic locking**: no lock is held, we only check when saving.

@@code step08/internal/migrations/00003_add_event_version.sql@@

@@diff step07/internal/model/event.go step08/internal/model/event.go@@

- `gorm:"default:1"`: without this, GORM sends `0` when creating a new event (the empty value of an `int`) instead of using the table's `DEFAULT 1`.
- `EventUpdate` = `EventInput` + `Version`. The fields of `EventInput` become fields of `EventUpdate` (**embedding**), so the JSON stays flat.

## Step 8: an Update that checks the version

@@code step08/internal/repository/event.go 50-69@@

- `Where("version = ?", e.Version)`: only change the row if the version is still the one the client read.
- `"version": gorm.Expr("version + 1")`: every change increases the version.
- `clause.Returning{}` adds `RETURNING *`, so `e` holds the latest data right away (including the new `sold` and `version`).
- `RowsAffected == 0`: the id doesn't exist (404), or the version has changed (409 `version_conflict`).

The service and handler only change `EventInput` to `EventUpdate`, and `fail` gets one line for `ErrConflict`:

@@diff step07/internal/handler/response.go step08/internal/handler/response.go@@

## Step 8: run and try it

Both admins read event 1 with `"version":1`:

| Who | Request | Status | Response |
| --- | --- | --- | --- |
| Admin A | `PUT /events/1` price 175000, `"version":1` | 200 | `{...,"price":175000,...,"version":2}` |
| Admin B | `PUT /events/1` new name, `"version":1` | 409 | `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| Admin B | `GET /events/1` | 200 | `{...,"price":175000,...,"version":2}` |
| Admin B | `PUT /events/1` new name, price 175000, `"version":2` | 200 | `{"id":1,"name":"Konser Senja Spesial",...,"price":175000,...,"version":3}` |
| | `PUT` without `version` | 400 | `{"error":{"code":"validation_failed","fields":{"version":"required"},...}}` |

Admin B is rejected, reads again, sees the new price, then saves again. The final result carries **both** changes: the new name and the price 175000.

## Step 8: why doesn't booking use version?

If version is so good, why not use it for booking tickets too? We tried it in the `try-optimistic` folder (not part of the steps): `Book` reads the event without a lock, then runs `UPDATE ... WHERE version = ?`.

@@diff step08/internal/repository/booking.go try-optimistic/internal/repository/booking.go@@

100 requests at the same time for an event with a quota of **50**:

```text
     10 201
     90 409
```

```text
{"id":21,"name":"Coba Optimistic",...,"quota":50,"sold":10,"version":11}
```

Only 10 succeed (the others get `409 version_conflict`), even though **40 seats are still left**. Every time one request succeeds, the version changes, and everyone who read the old version is rejected. Optimistic locking suits data that is **rarely** changed at the same time, like editing an event. For a fight over tickets, the conditional `UPDATE` from step 7 is much better.

## Step 8: but something is still missing

The event "Flash Sale 3" is sold out: quota 10, sold 10. An admin lowers its quota to 5:

```bash
curl -X PUT localhost:8080/events/18 -H 'Content-Type: application/json' \
  -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"version":1}'
```

```text
{"id":18,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"sold":10,"version":2}
```

Accepted. Now the event has sold 10 out of a quota of 5, which is impossible data. Our booking code guards the quota, but the event edit code doesn't. Every new piece of code that touches `sold` or `quota` has to remember the rule on its own.

**Now our API can** reject event changes made from out-of-date data.

## Step 9: rules in the database with CHECK

In this step you will write the rule "sold must not be negative and must not go over quota" directly in the table.

**Problem:** the quota rule is only guarded by some of the Go code.

**What it is for:** a **CHECK constraint** is a condition PostgreSQL checks every time a row is written. No matter who writes (our code, other code, an admin through `psql`), a row that breaks the rule is rejected. This is the last line of defense.

@@code step09/internal/migrations/00004_add_event_sold_check.sql@@

GORM turns this PostgreSQL error (code `23514`) into `gorm.ErrCheckConstraintViolated`, because we set `TranslateError: true` in step 3:

@@diff step08/internal/repository/event.go step09/internal/repository/event.go@@

`ErrQuotaBelowSold` is a new error in `model`, and `fail` answers it with `409 quota_below_sold`.

## Step 9: run and try it

When the server starts, the migration **fails**:

```text
2026/12/29 15:22:43 migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" of relation "events" is violated by some row (SQLSTATE 23514)
```

PostgreSQL won't add the rule while there is still a row that breaks it: event 18 from the previous slide. The broken data has to be fixed first:

```sql
SELECT id, name, quota, sold FROM events WHERE sold < 0 OR sold > quota;
UPDATE events SET quota = sold WHERE sold > quota;
```

```text
 id |     name     | quota | sold
----+--------------+-------+------
 18 | Flash Sale 3 |     5 |   10
```

After that the server runs: `migrate: OK    up 00004_add_event_sold_check.sql (6.38ms)`.

## Step 9: the rule is guarded everywhere

Now the admin tries again to lower the quota of event 18 to 5 (`"version":2`):

```text
{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}
```

The event doesn't change: `"quota":10,"sold":10`. Even straight from `psql`, without going through the API:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 18;
```

```text
ERROR:  new row for relation "events" violates check constraint "events_sold_check"
DETAIL:  Failing row contains (18, Flash Sale 3, 2027-05-03 19:00:00+07, 50000, 10, 11, 2).
```

The rule in the Go code gives a friendly error message. The rule in the database makes sure the data never breaks, even if some code forgets.

## Step 9: but something is still missing

A concert has numbered seats. Two buyers both want seat 7:

```bash
curl -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"quantity":1,"seat":7}'
```

```text
{"id":115,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.669485779+07:00"}
{"id":116,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.682407335+07:00"}
```

Both succeed. The `seat` field is ignored, because our API only counts **how many** tickets, not **which seat**. On the day of the concert, two people will hold tickets for the same seat.

**Now our API can** guard the quota rule in the database, so no code can break it.

## Step 10: seat numbers that can't be sold twice

In this step you will let buyers pick a **seat number**, and make sure one seat can only be booked once.

**Problem:** two buyers get the same seat 7.

**What it is for:** a new `seats` table. One row = one booked seat. The key is a **UNIQUE constraint**: PostgreSQL rejects a second row with the same `(event_id, seat_no)` pair. Like `CHECK` in step 9, the database guards this rule, so it stays correct even when 50 requests arrive at the same time.

@@code step10/internal/migrations/00005_create_seats.sql@@

- `ON DELETE CASCADE`: if the booking is deleted, its seats are deleted too.
- We name the constraint ourselves (`seats_event_id_seat_no_key`), so it is easy to spot in error messages.

## Step 10: the model

@@diff step09/internal/model/booking.go step10/internal/model/booking.go@@

- `Seats []int` with `gorm:"-"`: it is sent in the JSON, but GORM doesn't look for a `seats` column in the `bookings` table.
- For now, one booking = one seat. `BookingInput` now holds `seat`, not `quantity`.

## Step 10: Book with one seat

@@code step10/internal/repository/booking.go 29-72@@

- `? <= quota` in the `WHERE`: the seat number must not be larger than the number of seats.
- `gorm.ErrDuplicatedKey`: GORM translates the UNIQUE error from PostgreSQL (code `23505`). We turn it into `ErrSeatTaken`. Because an error is returned, the transaction does a ROLLBACK: the `sold` change and the booking already written are cancelled too.
- `whyNot` now tells three cases apart: the event doesn't exist (404), the seat number is outside the quota (400), or the tickets are sold out (409).

## Step 10: the list of taken seats

The client needs to know which seats are still free. A new route `GET /events/:id/seats`:

@@diff step09/internal/handler/booking.go step10/internal/handler/booking.go@@

`TakenSeats` in the repository gets every `seat_no` for one event, sorted from smallest. In `fail`, two new errors:

@@diff step09/internal/handler/response.go step10/internal/handler/response.go@@

## Step 10: run and try it

The event "Teater Anak" (id 20, quota 40):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/20/bookings` `{"seat":7}` | 201 | `{"id":117,"event_id":20,"quantity":1,"seats":[7],...}` |
| `POST /events/20/bookings` `{"seat":7}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `POST /events/20/bookings` `{"seat":41}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |
| `POST /events/20/bookings` `{"quantity":1}` (old way) | 400 | `{"error":{"code":"validation_failed","fields":{"seat":"required"},...}}` |
| `GET /events/20/seats` | 200 | `{"event_id":20,"taken":[7]}` |

Then **50 people book seat 12 at the same time**:

```text
      1 201
     49 409
```

```text
{"event_id":20,"taken":[7,12]}
```

One person gets seat 12, and the other 49 get `409 seat_taken`. `sold` goes up by exactly 2 (seats 7 and 12), because the 49 failed transactions were rolled back.

## Step 10: but something is still missing

A family wants four seats in a row: 20, 21, 22, 23. Our API only accepts one seat per request, so they book them one at a time. In between, someone else books seat 22 first:

| Who | Request | Status | Response |
| --- | --- | --- | --- |
| Someone else | `{"seat":22}` | 201 | `{"id":169,...,"seats":[22],...}` |
| Family | `{"seat":20}` | 201 | `{"id":170,...,"seats":[20],...}` |
| Family | `{"seat":21}` | 201 | `{"id":171,...,"seats":[21],...}` |
| Family | `{"seat":22}` | 409 | `{"error":{"code":"seat_taken",...}}` |
| Family | `{"seat":23}` | 201 | `{"id":173,...,"seats":[23],...}` |

The family now has three **separate** seats (20, 21, 23) in three bookings. They didn't want any seats unless all four sat together, but the seats are already booked.

**Now our API can** sell numbered seats, and one seat is never sold twice.

## Step 11: several seats at once

In this step you will accept several seats in one booking: **you get all of them, or none at all**.

**Problem:** seats are booked one at a time, so a buyer can end up with only some of them.

**What it is for:** a transaction already gives us "all or nothing". We just need to put all the seats into one transaction. If even one seat is already booked, the whole transaction does a ROLLBACK.

@@diff step10/internal/model/booking.go step11/internal/model/booking.go@@

The rules in the `binding` tag, read from left to right:

| Rule | Meaning |
| --- | --- |
| `required,min=1,max=10` | must be present, 1 to 10 seats |
| `unique` | no number may appear twice, for example `[5,5]` |
| `dive,gt=0` | `dive` = check each item in the slice, and every number must be more than 0 |

## Step 11: Book with many seats

@@diff step10/internal/repository/booking.go step11/internal/repository/booking.go hunks=3@@

- `n := len(seats)`: `sold` goes up by the number of seats.
- `slices.Max(seats)`: only the largest number needs to be checked against `quota`.
- `tx.Create(&rows)` with a slice: GORM makes **one** `INSERT` with all the seats. If one seat clashes with UNIQUE, the whole `INSERT` fails, then the whole transaction does a ROLLBACK.

## Step 11: run and try it

The event "Teater Keluarga" (id 22, quota 40). Someone has already booked seat 22:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/22/bookings` `{"seats":[20,21,22,23]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `GET /events/22/seats` | 200 | `{"event_id":22,"taken":[22]}` |
| `POST /events/22/bookings` `{"seats":[30,31,32,33]}` | 201 | `{"id":176,"event_id":22,"quantity":4,"seats":[30,31,32,33],...}` |
| `POST /events/22/bookings` `{"seats":[5,5]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"unique"},...}}` |
| `POST /events/22/bookings` `{"seats":[]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"min=1"},...}}` |
| `POST /events/22/bookings` `{"seats":[39,40,41]}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |

The first and second rows are the proof: the request for four seats is rejected, and seats 20, 21, 23 are **not** booked along with it. Only seat 22 is still taken. After all of this, event 22 shows `"sold":5` (seat 22 + the four seats 30 to 33).

## Step 11: the locking order matters

Picture A booking `[1,2]` and B booking `[2,1]` at the same moment. If each transaction locks the seats one by one in the order the client sent, a **deadlock** can happen: two transactions wait for each other forever.

```anim
{
  "title": "Deadlock: two transactions wait for each other",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "A: [1,2]"},
    {"id": "s1", "label": "seat 1"},
    {"id": "s2", "label": "seat 2"},
    {"id": "b", "label": "B: [2,1]"}
  ],
  "edges": [
    {"from": "a", "to": "s1", "id": "a1", "label": "hold"},
    {"from": "b", "to": "s2", "id": "b2", "label": "hold"},
    {"from": "a", "to": "s2", "id": "a2", "label": "awaits B"},
    {"from": "b", "to": "s1", "id": "b1", "label": "awaits A"},
    {"from": "b", "to": "b", "id": "kill", "label": "cancelled: 500"}
  ],
  "steps": [
    {"nodes": ["a", "s1"], "edges": ["a1"], "token": {"edge": "a1", "label": "A"}, "text": "A saves seat 1 first, and holds it until COMMIT."},
    {"nodes": ["b", "s2"], "edges": ["b2"], "token": {"edge": "b2", "label": "B"}, "text": "B saves seat 2 first, and holds it until COMMIT."},
    {"nodes": ["a", "s2"], "edges": ["a2"], "token": {"edge": "a2", "label": "A"}, "text": "A wants seat 2, but B holds it. A waits for B to finish."},
    {"nodes": ["b", "s1"], "edges": ["b1"], "token": {"edge": "b1", "label": "B"}, "text": "B wants seat 1, but A holds it. B waits for A to finish. Both wait forever."},
    {"nodes": ["b"], "edges": ["kill"], "text": "After about 1 second PostgreSQL detects it and cancels one of the transactions: deadlock detected, and the client gets 500."}
  ]
}
```

## Step 11: our code is safe from deadlocks

We tried it in the `try-deadlock` folder (not part of the steps): the seats are saved one by one in the client's order first, and only then is `sold` increased. 200 pairs of requests in opposite order (`[1,2]` and `[2,1]`, `[3,4]` and `[4,3]`, and so on) were sent at the same time:

```text
    200 201
    198 409
      2 500
```

```text
ERROR:  deadlock detected
DETAIL:  Process 232365 waits for ShareLock on transaction 34656; blocked by process 232357.
	Process 232357 waits for ShareLock on transaction 34653; blocked by process 232365.
```

The step 11 code, with the same experiment:

```text
    200 201
    200 409
```

No deadlock. The secret is the order: every booking **always** changes the event row first (`UPDATE events ...`), and only then saves the seats. Whoever changes the event row first goes on. The others wait at the event row, before holding any seat. The general rule: **if several transactions lock several rows, lock them in the same order**.

## Step 11: but something is still missing

The event "Konser Kecil" has 10 seats. One person books all of them, then leaves without paying:

```text
{"id":1547,"event_id":28,"quantity":10,"seats":[1,2,3,4,5,6,7,8,9,10],...}
```

The next buyer:

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

The concert is **sold out**, yet not a single rupiah has come in. Our bookings count as final right away, with no payment and no time limit. Anyone can lock up all the seats forever.

**Now our API can** book several seats at once: you get all of them, or nothing is booked.

## Step 12: seats are held while waiting for payment

In this step you will give every booking a **status** and a **payment deadline**.

**Problem:** a booking is final right away, so seats can be locked without ever being paid for.

**What it is for:** this is how real ticket sites work. After you pick seats, they are **held** for you for a few minutes (status `pending`). If you pay, the status becomes `paid`. If not, the seats are released for other people. In this step we build the "held" part first.

@@code step12/internal/migrations/00006_add_booking_hold.sql@@

Look at the trick in the first two lines. The new column is filled with `'paid'` for every booking that **already exists** (made before payments existed, so they count as paid). Then the default value is changed to `'pending'` for **new** bookings.

## Step 12: config and model

The hold time is set in the config:

@@diff step11/config.yaml step12/config.yaml@@

@@diff step11/internal/config/config.go step12/internal/config/config.go hunks=3-4@@

Viper turns the text `"10m"` into a `time.Duration` of 10 minutes automatically. The booking model gets two fields:

@@diff step11/internal/model/booking.go step12/internal/model/booking.go@@

`ExpiresAt` is a pointer (`*time.Time`), because old bookings have no deadline (`NULL` in the database, `null` in JSON).

## Step 12: the service fills in the deadline

@@code step12/internal/service/booking.go 12-28@@

The service decides the business rule "pending for `holdTTL`". The repository only stores: `Book` now receives a `*model.Booking` already filled in by the service, then adds the `ID` and `Quantity`.

The repository also gets `Get` for the new route `GET /bookings/:id`:

@@diff step11/internal/repository/booking.go step12/internal/repository/booking.go hunks=5@@

`Pluck("seat_no", &b.Seats)` takes just one column from the `seats` table into a slice.

## Step 12: run and try it

The old database holds 825 bookings from earlier experiments. After the migration:

```text
 status | count | with_expiry
--------+-------+-------------
 paid   |   825 |           0
```

All old bookings became `paid` with no deadline, as planned. For the next experiments we use an empty database, and hold seats for only 20 seconds so we don't have to wait 10 minutes:

```bash
APP_BOOKING_HOLD_TTL=20s go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[1,2]}` | 201 | `{"id":1,"event_id":1,"quantity":2,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209531+07:00",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209+07:00",...}` |
| `GET /bookings/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

The booking was made at 15:27:44, and `expires_at` is 20 seconds later: 15:28:04.

## Step 12: but something is still missing

We wait 25 seconds, until the deadline has passed (the clock shows 15:28:07), then check again:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209+07:00",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2]}` |
| `POST /events/1/bookings` `{"seats":[2]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |

The deadline has passed, but the booking is still `pending` and seats 1 and 2 are still taken. `expires_at` is only **text**. Nothing acts when the time runs out.

**Now our API can** record that a booking is waiting for payment, and until when.

## Step 13: a worker that releases seats

In this step you will build a **worker**: code that runs on its own in the background every few seconds, to release seats from bookings that are past their deadline.

**Problem:** bookings past their deadline still hold their seats.

**What it is for:** not all work is triggered by a request. Releasing seats must happen even when nobody opens the API. In Go, a **goroutine** with a **ticker** (a clock that ticks every few seconds) is enough.

@@diff step12/config.yaml step13/config.yaml@@

`StatusExpired = "expired"` is added in `model`, and `ExpireEvery` in `BookingConfig` (with a `>= 1s` check).

## Step 13: releasing expired bookings

In the repository, the simplest version first:

@@code step13/internal/repository/booking.go 105-135@@

- `ExpireDue` finds all `pending` bookings whose `expires_at` has passed, then releases them one by one.
- `release`: lower `sold`, delete the seats, mark it `expired`, all in one transaction.
- The order is the same as in `Book`: the event row first, then the seats. Remember the deadlock lesson from step 11.

## Step 13: the Expirer worker

@@code step13/internal/worker/expirer.go 12-40@@

- `time.NewTicker(x.every)` sends a signal to `ticker.C` every `every` (30 seconds).
- `select` waits for one of two things: a ticker signal (do the work), or `ctx.Done()` (the server is stopping, leave the loop).
- An error does not stop the worker. It logs it, then tries again on the next tick.

## Step 13: graceful shutdown

Now two things are running: the HTTP server and the worker. When the server is stopped (Ctrl+C, or deploying a new version), both must stop cleanly: no cutting off a request halfway, and no cutting off the worker in the middle of a transaction. This is called **graceful shutdown** (the full explanation is in [Golang Gin: Server](#gin--server)).

@@code step13/cmd/api/main.go 47-81@@

- `signal.NotifyContext`: `ctx` is cancelled on Ctrl+C (SIGINT) or SIGTERM (the signal a platform sends when it stops an app).
- `wg.Go(...)` (Go 1.25 and later) runs the worker in a goroutine and records it in the `WaitGroup`.
- `srv.Shutdown` stops accepting new requests and waits for running requests, for at most 10 seconds. `wg.Wait()` waits for the worker to exit.

## Step 13: run and try it

The server runs with `APP_BOOKING_HOLD_TTL=10s` and `APP_BOOKING_EXPIRE_EVERY=2s`. Booking 1 from the previous slide is still held. We book seats 3 and 4, then wait 14 seconds:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[3,4]}` | 201 | `{"id":3,...,"seats":[3,4],"status":"pending",...}` |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...,"sold":4,...}` |
| (14 seconds later) `GET /bookings/1` | 200 | `{"id":1,"event_id":1,"quantity":2,"seats":[],"status":"expired",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[]}` |
| `GET /events/1` | 200 | `{"id":1,...,"sold":0,...}` |
| `POST /events/1/bookings` `{"seats":[2]}` | 201 | `{"id":4,...,"seats":[2],"status":"pending",...}` |

Booking 1 became `expired` with no seats, `sold` went back to 0, and seat 2 can be booked by someone else. Then Ctrl+C. The server log (only the worker and shutdown lines):

```text
2026/12/29 15:29:06 expirer: released 1 booking(s)
2026/12/29 15:29:08 expirer: released 1 booking(s)
2026/12/29 15:29:10 shutting down...
2026/12/29 15:29:10 expirer: stopped
2026/12/29 15:29:10 stopped
```

The worker released booking 1, then booking 3. On Ctrl+C, the server stopped accepting requests, the worker exited, and only after that did the program finish.

## Step 13: but something is still missing

In production there are usually **two or more servers** behind a load balancer, so things keep running if one dies. Each server runs its own worker. Let's try it: two servers (ports 18080 and 18081, both `APP_BOOKING_HOLD_TTL=20s APP_BOOKING_EXPIRE_EVERY=1s`), an event with a quota of 1000, 30 bookings already paid (changed to `paid` through `psql`), and 500 `pending` bookings that will expire at the same time.

After 30 seconds:

```text
A released: 363
B released:
```

```text
2026/12/29 15:31:02 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
2026/12/29 15:31:03 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
```

```text
 sold | seats_taken
------+-------------
    0 |          66
```

```text
 status  | count
---------+-------
 expired |   464
 paid    |    30
 pending |    36
```

A mess. Both workers found the same bookings and both lowered `sold`. As a result `sold` became 0 even though 66 seats are still taken (30 of them already paid!). Then the `CHECK` from step 9 refused to let `sold` go below zero, so 36 bookings could never be released, and the log kept filling with an error every second.

**Now our API can** release unpaid seats automatically, and stop cleanly, as long as there is only one server.

## Step 14: FOR UPDATE SKIP LOCKED

In this step you will make several workers share the work without ever processing the same booking.

**Problem:** two workers release the same booking, and `sold` is lowered twice.

**What it is for:** in step 13, the worker reads the list of bookings **without a lock**, and only then releases them. Between reading and releasing, another worker reads the same list. The same problem as step 5, now in the worker.

The fix is `SELECT ... FOR UPDATE SKIP LOCKED`:

- `FOR UPDATE` locks the booking rows it takes, like step 6.
- `SKIP LOCKED`: rows locked by another transaction are **skipped**, not waited for. The second worker goes straight to other bookings that nobody holds yet.

Like two cashiers calling queue numbers: a number already called by cashier one will not be called by cashier two.

## Step 14: the new ExpireDue

@@diff step13/internal/repository/booking.go step14/internal/repository/booking.go hunks=2@@

- Finding and releasing now happen in **one transaction**, so the lock is held until all those bookings are released.
- `Limit(100)`: at most 100 bookings per round, so the transaction doesn't take too long. The rest are taken in the next round.
- `Order("event_id, id")`: all workers lock in the same order (the lesson from step 11).
- `release` now receives `tx`, instead of opening its own transaction.

```anim
{
  "title": "Two workers share bookings with SKIP LOCKED",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "worker A"},
    {"id": "db", "label": "expired bookings", "sub": "500 rows"},
    {"id": "b", "label": "worker B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ta", "label": "take 100, lock"},
    {"from": "b", "to": "db", "id": "tb", "label": "skip locked ones"},
    {"from": "db", "to": "b", "id": "gb", "label": "100 others", "dashed": true},
    {"from": "a", "to": "db", "id": "ca", "label": "release, COMMIT"},
    {"from": "b", "to": "db", "id": "cb", "label": "release, COMMIT"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ta"], "token": {"edge": "ta", "label": "A"}, "text": "Worker A takes the first 100 bookings and locks them with FOR UPDATE."},
    {"nodes": ["b", "db"], "edges": ["tb"], "token": {"edge": "tb", "label": "B"}, "text": "Worker B searches at the same time. SKIP LOCKED makes it skip the 100 rows A holds, without waiting."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "100"}, "text": "B gets the next 100 bookings. Not a single one is the same as A's."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A releases its seats and COMMITs. Its bookings are now expired, so they won't be taken again."},
    {"nodes": ["b", "db"], "edges": ["cb"], "token": {"edge": "cb", "label": "B"}, "text": "B finishes too. Every booking is released exactly once, and sold is lowered exactly once."}
  ]
}
```

## Step 14: run and try it

The exact same experiment: two servers, 30 `paid` bookings, 500 `pending` bookings that expire at the same time.

```text
A released: 355
B released: 145
```

```text
 sold | seats_taken
------+-------------
   30 |          30
```

```text
 status  | count
---------+-------
 expired |   500
 paid    |    30
```

355 + 145 = 500: every booking was released exactly once, shared by two workers. `sold` equals the number of taken seats (30, from the paid bookings), and there is not a single error in the log. Part of server A's log:

```text
2026/12/29 15:32:09 expirer: released 100 booking(s)
2026/12/29 15:32:14 expirer: released 4 booking(s)
2026/12/29 15:32:15 expirer: released 100 booking(s)
```

## Step 14: but something is still missing

Seats are now held and released correctly. But a buyer who **wants** to pay can't:

```bash
curl -i -X POST localhost:8080/bookings/1/pay
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 18

404 page not found
```

There is no way to pay yet. Every booking is sure to end up `expired`.

**Now our API can** run many servers at once, and their workers share the work without clashing.

## Step 15: paying for a booking (simulated)

In this step you will build `POST /bookings/:id/pay`, which changes a booking to `paid`.

**Problem:** there is no way to pay, so every booking ends up `expired`.

**What it is for:** we start with a **simulation**: the money counts as received right away. A real payment gateway (a service that processes cards or transfers, for example Midtrans or Xendit) only comes in at step 17. What matters now: a payments table and the flow.

@@code step15/internal/migrations/00007_create_payments.sql@@

@@code step15/internal/model/payment.go 8-23@@

## Step 15: the Pay service

@@code step15/internal/service/payment.go 22-45@@

- A booking can only be paid while it is still `pending` and `expires_at` has not passed.
- The total is the event price times the number of seats. The price is **always** taken from the database, never from the request (a client could send a fake price).
- `SetStatus` is a new method in `BookingRepository`. The handler only does `parseID`, calls `Pay`, then `201`. `ErrNotPayable` is answered with `409 not_payable`.

## Step 15: run and try it

A fresh database. Booking 1 has seats 10 and 11 at Konser Senja (2 x 150000):

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/1/pay` | 201 | `{"id":1,"booking_id":1,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[10,11],"status":"paid",...}` |
| `POST /bookings/1/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

A payment of 300000 is saved, the booking becomes `paid`, and paying again is refused.

## Step 15: but something is still missing

A buyer with a weak signal presses the "Pay" button twice. Two requests for booking 2 (seat 20) leave at almost the same time:

```bash
{ curl -s -X POST localhost:8080/bookings/2/pay &
  curl -s -X POST localhost:8080/bookings/2/pay & wait; }
```

```text
{"id":2,"booking_id":2,"amount":150000,"status":"succeeded",...} [201]
{"id":3,"booking_id":2,"amount":150000,"status":"succeeded",...} [201]
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  2 |          2 | 150000 | succeeded
  3 |          2 | 150000 | succeeded
```

**The buyer is charged twice** for one seat. Both requests read the booking while it was still `pending`, before either one could change it. The read-check-write problem again, this time with money.

**Now our API can** accept payments, and a paid booking becomes `paid`.

## Step 16: Idempotency-Key

In this step you will make a pay request that is sent many times still pay only **once**.

**Problem:** a double click or an automatic retry creates two payments.

**What it is for:** the client makes one unique **key** for one intent to pay (for example a UUID), then sends it in the `Idempotency-Key` header. Repeated clicks and retries use the **same** key. The server records that key together with its payment. A later request with the same key doesn't pay again, but gets a **copy of the first answer**. A request like this is called **idempotent**. Stripe and many other payment gateways use this pattern.

@@code step16/internal/migrations/00008_create_idempotency_keys.sql@@

`key TEXT PRIMARY KEY`: a key can only be stored once. This is what protects against simultaneous requests.

## Step 16: storing the key and the payment together

@@code step16/internal/repository/payment.go 48-80@@

- `clause.OnConflict{DoNothing: true}` makes `INSERT ... ON CONFLICT DO NOTHING`: if the key already exists, there is no error, just `RowsAffected == 0`.
- If two transactions insert the same key at the same time, PostgreSQL makes the second one **wait** until the first finishes. After that, the second sees the key already exists, then takes the payment made by the first transaction.
- The key, the payment, and the `paid` status are saved in **one transaction**. A key without a payment, or a payment without a key, is impossible.

## Step 16: service and handler

@@code step16/internal/service/payment.go 22-61@@

- Step 1 is the fast path: the key was used before, so send the old result right away.
- `sameBooking`: one key is for one booking only. A key used for another booking is answered with `422 idempotency_key_reused`.

@@code step16/internal/handler/payment.go 23-43@@

The `Idempotent-Replayed: true` header tells the client that this answer is a copy, not a new payment.

```anim
{
  "title": "A double click with the same Idempotency-Key",
  "layout": "sequence",
  "nodes": [
    {"id": "c1", "label": "click 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "c2", "label": "click 2"}
  ],
  "edges": [
    {"from": "c1", "to": "db", "id": "k1", "label": "INSERT key"},
    {"from": "c2", "to": "db", "id": "k2", "label": "INSERT key: wait"},
    {"from": "c1", "to": "db", "id": "p1", "label": "pay, COMMIT"},
    {"from": "db", "to": "c2", "id": "r2", "label": "key exists: payment 4", "dashed": true},
    {"from": "c2", "to": "c2", "id": "same", "label": "201, Replayed: true"}
  ],
  "steps": [
    {"nodes": ["c1", "db"], "edges": ["k1"], "token": {"edge": "k1", "label": "key"}, "text": "The first click inserts key 7f3a9c1e-klik inside a transaction."},
    {"nodes": ["c2", "db"], "edges": ["k2"], "token": {"edge": "k2", "label": "key"}, "text": "The second click inserts the same key. Because of the PRIMARY KEY, PostgreSQL makes it wait for the first transaction."},
    {"nodes": ["c1", "db"], "edges": ["p1"], "token": {"edge": "p1", "label": "Rp"}, "text": "The first click saves payment 4, records it on the key, then COMMITs."},
    {"nodes": ["db", "c2"], "edges": ["r2"], "token": {"edge": "r2", "label": "4"}, "text": "The second click goes on: the key already exists (0 rows), so it takes payment 4 instead of making a new one."},
    {"nodes": ["c2"], "edges": ["same"], "text": "Both clicks get the same payment. The money is charged only once."}
  ]
}
```

## Step 16: run and try it

Booking 3 (seat 30). Two simultaneous clicks with the same key:

```bash
{ curl -s -X POST localhost:8080/bookings/3/pay -H 'Idempotency-Key: 7f3a9c1e-klik' &
  curl -s -X POST localhost:8080/bookings/3/pay -H 'Idempotency-Key: 7f3a9c1e-klik' & wait; }
```

```text
{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474543+07:00"} [201]
{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474+07:00"} [201]
```

Both are payment **number 4**. A retry a little later, with `curl -i`:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
Content-Length: 108

{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474+07:00"}
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  4 |          3 | 150000 | succeeded

      key      | booking_id | payment_id
---------------+------------+------------
 7f3a9c1e-klik |          3 |          4
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/3/pay` without the header | 400 | `{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}}` |
| `POST /bookings/4/pay` key `7f3a9c1e-klik` | 422 | `{"error":{"code":"idempotency_key_reused","message":"this Idempotency-Key was used for another booking"}}` |
| `POST /bookings/3/pay` key `key-baru` | 409 | `{"error":{"code":"not_payable",...}}` |

## Step 16: but something is still missing

Our payments are still **pretend**. A buyer with an empty card pays for booking 4:

```bash
curl -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: kartu-kosong-1'
```

```text
{"id":5,"booking_id":4,"amount":150000,"status":"succeeded",...}
```

It is `succeeded` right away, and booking 4 becomes `paid`. In the real world, our API doesn't know whether the money arrived. The payment gateway knows, and its answer often comes **seconds or minutes later** (for example after the buyer makes a transfer in a mobile banking app).

**Now our API can** handle double clicks and retries without ever charging twice.

## Step 17: a webhook from the payment gateway

In this step you will receive payment results from the payment gateway through a **webhook**, and make sure that webhook can't be faked.

**Problem:** our API decides on its own that a payment succeeded.

**What it is for:** the flow becomes two stages:

1. `POST /bookings/:id/pay` creates a payment with status `pending`. (In a real app, this is also where we ask the payment gateway to create a bill.)
2. When the money arrives or is refused, the payment gateway calls `POST /webhooks/payments` on our API: "payment 6 `succeeded`".

The problem: **anyone** can call the webhook address. A prankster could send "payment 6 succeeded" without paying. That is why every webhook carries a **signature**.

## Step 17: HMAC signatures

**HMAC-SHA256** is a way to make a signature from a piece of text with a **secret** that only the payment gateway and our API know. Without that secret, a correct signature can't be made. Change just one letter in the body, and the signature changes completely.

@@code step17/internal/payment/signature.go 14-39@@

- What gets signed: `timestamp + "." + body`. The timestamp is signed too, so it can't be swapped.
- A webhook older (or further "in the future") than `tolerance` is refused. Without this, someone who once intercepted a webhook could send it again at any time (a **replay attack**).
- `hmac.Equal`, not `==`: `==` stops at the first different letter, so how long it takes leaks how many letters already match.

## Step 17: the secret in the config

@@diff step16/config.yaml step17/config.yaml@@

@@diff step16/internal/config/config.go step17/internal/config/config.go hunks=4@@

The server **refuses to run** if the secret is still the example from `config.yaml` or is too short. The real secret is set through env, never written in a file that goes into git. To make a random secret: `openssl rand -hex 32`.

## Step 17: the webhook handler

@@code step17/internal/handler/payment.go 54-80@@

- The body is read **raw** first with `io.ReadAll`, because the signature is computed from the exact bytes. `io.LimitReader` limits it to 64 KiB.
- Only after the signature matches is the body turned into a struct with `binding.JSON.BindBody` (JSON + `binding` tag validation).
- A wrong signature is answered with `401`, and the reason is written only in the log.

@@diff step16/internal/model/payment.go step17/internal/model/payment.go hunks=2@@

`oneof=succeeded failed`: any status other than those two fails validation.

## Step 17: Confirm and a fake payment gateway

`Pay` now creates a `pending` payment, and `CreateWithKey` no longer changes the booking to `paid`. `Confirm` does that, the simplest version first:

@@code step17/internal/repository/payment.go 80-100@@

To try it without a real payment gateway, we write a small program `cmd/fakepay` that sends signed webhooks, just like a payment gateway:

@@code step17/cmd/fakepay/main.go 21-43@@

`-age 10m` makes the webhook look as if it was sent 10 minutes ago, to test refusing old webhooks.

## Step 17: run and try it

Without a secret, the server refuses to run:

```text
2026/12/29 15:36:16 config: invalid config:
payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET
exit status 1
```

With a secret (`export APP_PAYMENT_WEBHOOK_SECRET=$(openssl rand -hex 32)`, in both the server terminal and the fakepay terminal). Booking 5 (seats 40 and 41):

| Step | Result |
| --- | --- |
| `POST /bookings/5/pay` key `bayar-5` | 201 `{"id":6,"booking_id":5,"amount":300000,"status":"pending",...}` |
| `GET /bookings/5` | 200 `{"id":5,...,"status":"pending",...}` |
| `go run ./cmd/fakepay -payment 6 -status succeeded` | `sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,...,"status":"succeeded",...}` |
| `GET /bookings/5` | 200 `{"id":5,...,"seats":[40,41],"status":"paid",...}` |

The booking only becomes `paid` after the webhook arrives. Then two cheating attempts:

| Attempt | Result |
| --- | --- |
| curl with `X-Webhook-Signature: 1234abcd` | 401 `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| `fakepay -payment 6 -status failed -age 10m` | `sent {"payment_id":6,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

```text
2026/12/29 15:36:18 webhook rejected: invalid webhook signature: signature mismatch
2026/12/29 15:36:18 webhook rejected: invalid webhook signature: timestamp too old or in the future
```

## Step 17: but something is still missing (1/2)

Real payment gateways **often send a webhook more than once** (if our answer is slow, they send it again), and the order is **not guaranteed**. We send "succeeded" for payment 6 again, then a "failed" that arrives late:

```text
sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,"booking_id":5,"amount":300000,"status":"succeeded",...}
sent {"payment_id":6,"status":"failed"} -> 200 {"id":6,"booking_id":5,"amount":300000,"status":"failed",...}
```

```text
{"id":5,...,"seats":[40,41],"status":"paid",...}
```

```text
 id | booking_id | status
----+------------+--------
  6 |          5 | failed
```

The booking is `paid`, but its payment is `failed`. Our data contradicts itself: the money was received, but it is recorded as failed.

## Step 17: but something is still missing (2/2)

The second case: the server runs with seats held for 5 seconds (`APP_BOOKING_HOLD_TTL=5s APP_BOOKING_EXPIRE_EVERY=1s`). A buyer books seat 60 (booking 8) and pays (payment 8), but the money only arrives after the deadline:

| Order | Result |
| --- | --- |
| booking 8, seat 60, pay | payment 8 `pending` |
| 8 seconds later, `GET /bookings/8` | `{"id":8,...,"seats":[],"status":"expired",...}` |
| someone else books seat 60 | `{"id":9,...,"seats":[60],"status":"pending",...}` |
| `fakepay -payment 8 -status succeeded` | `-> 200 {"id":8,...,"status":"succeeded",...}` |
| `GET /bookings/8` | `{"id":8,...,"seats":[],"status":"paid",...}` |
| `GET /bookings/9` | `{"id":9,...,"seats":[60],"status":"pending",...}` |

Booking 8 becomes `paid` **with no seats**, because seat 60 already belongs to booking 9. The first buyer paid and got nothing. `Confirm` just follows what the webhook says, without looking at the current status.

**Now our API can** receive payment results from the payment gateway, and refuse fake or old webhooks.

## Step 18: state machine

In this step you will write **status transition rules**: which status may move to which status.

**Problem:** duplicate webhooks, late webhooks, or webhooks that arrive after a booking expired break the status.

**What it is for:** bookings and payments are **state machines**: each status may only move to certain statuses. A `paid` booking may not go back to anything. A `failed` payment may not become `succeeded`. Every status change goes through the same single check.

```anim
{
  "title": "Booking statuses and their transitions",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "seats held"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"},
    {"id": "cancelled", "label": "cancelled", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "label": "worker"},
    {"from": "pending", "to": "cancelled", "label": "buyer cancels"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "A new booking is always pending: its seats are held until expires_at."},
    {"nodes": ["pending", "paid"], "edges": ["pending>paid"], "text": "A succeeded webhook moves it to paid."},
    {"nodes": ["pending", "expired"], "edges": ["pending>expired"], "text": "If it isn't paid in time, the worker moves it to expired and releases its seats."},
    {"nodes": ["pending", "cancelled"], "edges": ["pending>cancelled"], "text": "The buyer can cancel it while it is still pending."},
    {"nodes": ["paid", "expired", "cancelled"], "text": "These three are final statuses: no arrows leave them, so they can't change again."}
  ]
}
```

## Step 18: rules in the model

@@diff step17/internal/model/booking.go step18/internal/model/booking.go hunks=2-3@@

Payments get the same kind of rules, plus a `refund_needed` status: the money arrived, but the booking already expired or was cancelled, so the money must be returned.

@@diff step17/internal/model/payment.go step18/internal/model/payment.go hunks=2-3@@

## Step 18: Confirm follows the state machine

@@code step18/internal/repository/payment.go 80-113@@

- The payment row is locked with `FOR UPDATE`. Two webhooks for the same payment are processed **one at a time**, and the second sees the status the first already changed.
- `CanMovePayment` fails (for example `succeeded` → `succeeded`, or `succeeded` → `failed`): nothing changes, and the answer is `"ignored"`. Still `200`, so the payment gateway stops resending.
- Money arrives for a booking that can no longer become `paid`: the payment is marked `refund_needed`, not `succeeded`. The booking is not touched.

## Step 18: cancelling, and a CHECK for status

A buyer can now cancel their own `pending` booking (`POST /bookings/:id/cancel`):

@@code step18/internal/repository/booking.go 134-168@@

`release` now receives the target status, so it is shared by the worker (`expired`) and cancelling (`cancelled`). `ErrInvalidTransition` is answered with `409 invalid_transition`. Like step 9, the database guards it too:

@@code step18/internal/migrations/00009_add_status_checks.sql@@

## Step 18: run and try it

The server holds seats for 8 seconds. Booking 10 (seat 70), payment 9. The same webhook is sent twice, then a late "failed":

```text
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
```

Only the first webhook changed the data. Booking 10 stays `paid`, and payment 9 stays `succeeded`.

Money that arrives late: booking 11 (seat 71), payment 10, then we wait 11 seconds until the booking is `expired`:

```text
sent {"payment_id":10,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":10,"booking_id":11,"amount":150000,"status":"refund_needed",...}}
```

Booking 11 stays `expired` with `"seats":[]`. Its payment is marked `refund_needed`, so the finance team knows whose money must be returned.

## Step 18: cancelling

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[72,73]}` | 201 | `{"id":12,...,"seats":[72,73],"status":"pending",...}` |
| `POST /bookings/12/cancel` | 200 | `{"id":12,...,"seats":[],"status":"cancelled",...}` |
| `POST /bookings/12/cancel` | 409 | `{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}}` |
| `POST /bookings/10/cancel` (already `paid`) | 409 | `{"error":{"code":"invalid_transition",...}}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[10,11,20,30,31,40,41,70]}` |

Seats 72 and 73 are free again. From `psql`, an unknown status is refused:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 10;
```

```text
ERROR:  new row for relation "bookings" violates check constraint "bookings_status_check"
```

## Step 18: but something is still missing

A buyer opens the pay page in **two tabs**. Each tab makes its own Idempotency-Key (`tab-1` and `tab-2`), so by step 16 they are two different requests:

```text
{"id":11,"booking_id":13,"amount":150000,"status":"pending",...} [201]
{"id":12,"booking_id":13,"amount":150000,"status":"pending",...} [201]
```

The buyer pays in both tabs, and the payment gateway sends two webhooks:

```text
sent {"payment_id":11,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":11,...,"status":"succeeded",...}}
sent {"payment_id":12,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":12,...,"status":"refund_needed",...}}
```

```text
 id | booking_id | amount |    status
----+------------+--------+---------------
 11 |         13 | 150000 | succeeded
 12 |         13 | 150000 | refund_needed
```

The state machine keeps the data from breaking (the second payment is marked `refund_needed`), but the money **was already charged twice**. It is better if the second payment is never created.

**Now our API can** handle duplicate, late, or out-of-order webhooks without breaking the status, and buyers can cancel bookings.

## Step 19: one active payment per booking

In this step you will make the database refuse a second payment while the first is still in progress or has succeeded.

**Problem:** two tabs with two keys create two payments for one booking.

**What it is for:** a **partial unique index**: a UNIQUE rule that only applies to some rows. Here: `booking_id` must be unique **among payments that are `pending` or `succeeded`**. `failed` payments don't count, so a buyer can still try again after a failure.

@@code step19/internal/migrations/00010_one_active_payment.sql@@

The first part cleans up old data first (the lesson from step 9: an index can't be created while some data breaks it).

## Step 19: translating the error

@@diff step18/internal/repository/payment.go step19/internal/repository/payment.go@@

`ErrPaymentExists` is answered with `409 payment_exists`. Because the transaction is ROLLED BACK, the key that was used is cancelled too, so it can be used again later.

## Step 19: run and try it

At start, the migration cleans up old data: booking 2 from step 15 had two `succeeded` payments:

```text
 id | booking_id |    status
----+------------+---------------
  2 |          2 | succeeded
  3 |          2 | refund_needed
```

Two tabs for booking 14 (seat 90):

| Step | Result |
| --- | --- |
| `POST /bookings/14/pay` key `tab-a` | 201 `{"id":13,"booking_id":14,"amount":150000,"status":"pending",...}` |
| `POST /bookings/14/pay` key `tab-b` | 409 `{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}}` |
| `fakepay -payment 13 -status failed` | `-> 200 {"result":"updated","payment":{"id":13,...,"status":"failed",...}}` |
| `POST /bookings/14/pay` key `tab-b` | 201 `{"id":15,"booking_id":14,"amount":150000,"status":"pending",...}` |
| `fakepay -payment 15 -status succeeded` | `-> 200 {"result":"updated","payment":{"id":15,...,"status":"succeeded",...}}` |
| `GET /bookings/14` | 200 `{"id":14,...,"seats":[90],"status":"paid",...}` |

The second tab is refused while the first payment is still in progress. After the first payment fails, trying again is allowed, and it works. (Number 14 is skipped because an `INSERT` that was rolled back still uses up one number from `BIGSERIAL`.)

## Step 19: but something is still missing

The booking and payment flow is now safe. Now look at **who** uses it. A buyer books seats 95 and 96 (booking 15). Someone else, just by guessing the number:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/15` | 200 | `{"id":15,...,"seats":[95,96],"status":"pending",...}` |
| `POST /bookings/15/cancel` | 200 | `{"id":15,...,"seats":[],"status":"cancelled",...}` |

A stranger can see and **cancel** someone else's booking. Our API doesn't know who made the booking. Anyone can also create and change events.

**Now our API can** make sure a booking has only one payment that is in progress or has succeeded.

## Step 20: register, login, and JWT tokens

In this step you will create user accounts, and require a login to book.

**Problem:** the API doesn't know who is booking, so anyone can see and cancel someone else's booking.

**What it is for:** it works the same way as in the [Online Shop API](#dari-nol--slides) steps 29 to 32: the password is stored as a **bcrypt** hash, login returns a **JWT** token, and a middleware checks the token on every request. The full explanation is in [JWT: Introduction](#jwt--pengantar). What is new here: every booking gets an **owner**.

@@code step20/internal/migrations/00011_create_users.sql@@

`bookings.user_id` may be `NULL`, for old bookings made before there was a login.

@@code step20/internal/model/user.go 8-30@@

`json:"-"`: the password hash is never sent to the client.

## Step 20: AuthService

@@code step20/internal/service/auth.go 41-72@@

- An email that isn't registered still runs `bcrypt` with a fake hash (`dummyHash`). Without this, a login with an unregistered email answers much faster, and an attacker can guess which emails are registered.
- The token holds `sub` (the user id) and `exp` (expiry, 15 minutes), signed with HMAC-SHA256, just like the webhook in step 17.
- `WithValidMethods` rejects tokens with another algorithm, `WithExpirationRequired` rejects tokens without `exp`.

`auth.secret` is checked at start like the webhook secret: at least 32 characters, and not the example from `config.yaml`. Set it through `APP_AUTH_SECRET`.

## Step 20: the RequireLogin middleware

@@code step20/internal/middleware/auth.go 12-31@@

`c.Set("userID", id)` stores the user id in the Gin context, and the handler reads it with `middleware.UserID(c)`. The booking and payment routes are now placed behind this middleware:

@@diff step19/internal/handler/booking.go step20/internal/handler/booking.go hunks=2-3@@

The `Book` service receives `userID` and puts it in `Booking.UserID`. `GET /events/:id/seats` stays open: anyone may see the free seats.

## Step 20: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` budi, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"..."}` |
| `POST /auth/register` budi again | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` ani, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/register` ani, `rahasiaani` | 201 | `{"id":3,"email":"ani@example.com",...}` |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |
| `POST /events/1/bookings` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /events/1/bookings` budi's token | 201 | `{"id":16,"event_id":1,"user_id":1,"quantity":1,"seats":[1],"status":"pending",...}` |
| `POST /events/1/bookings` token `xxx.yyy.zzz` | 401 | `{"error":{"code":"unauthorized",...}}` |

Booking 16 is now recorded as owned by user 1 (`"user_id":1`). Id 2 was skipped because budi's second `INSERT` was rejected by UNIQUE.

## Step 20: but something is still missing

Logging in is not enough. Ani logs in with her own account, then opens budi's booking:

| Request (ani's token) | Status | Response |
| --- | --- | --- |
| `GET /bookings/16` | 200 | `{"id":16,"event_id":1,"user_id":1,...,"seats":[1],"status":"pending",...}` |
| `POST /bookings/16/cancel` | 200 | `{"id":16,"event_id":1,"user_id":1,...,"seats":[],"status":"cancelled",...}` |

Ani **cancels budi's booking**. Then, with no token at all, `POST /events` with `{"name":"Konser Palsu",...,"price":1,"quota":5}`:

```text
{"id":3,"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5,"sold":0,"version":1} [201]
```

Anyone can create an event. Our API knows **who** the user is, but it doesn't check yet **what** they are allowed to do.

**Now our API can** register users, give a token at login, and record the owner of every booking.

## Step 21: admins and booking owners

In this step you will limit two things: only an **admin** may create and change events, and only the **owner** may see, cancel, and pay for their booking.

**Problem:** ani can cancel budi's booking, and anyone can create an event.

**What it is for:** two different kinds of checks:

- **Role**: is this user an admin? Checked by a middleware, because it applies to the whole route.
- **Ownership**: does **this** booking belong to this user? Checked by the service, because it has to read the booking first.

@@code step21/internal/migrations/00012_add_user_role.sql@@

@@diff step20/internal/model/user.go step21/internal/model/user.go@@

## Step 21: the role inside the token

@@diff step20/internal/service/auth.go step21/internal/service/auth.go@@

The role is stored in the token too, so the middleware doesn't need to read the database on every request. The result: if a user's role is changed, their old token still carries the old role until they log in again.

@@code step21/internal/middleware/auth.go 30-41@@

@@diff step20/internal/handler/event.go step21/internal/handler/event.go@@

Middlewares run in order: `login` first (fills in the role), then `admin` (checks it).

## Step 21: ownership in the service

@@diff step20/internal/service/booking.go step21/internal/service/booking.go@@

- A booking owned by someone else gets a **404**, not a 403. With a 403, an attacker learns that a booking with that number exists.
- `Cancel` calls `Get` first, so the ownership rule is written only once.
- `Pay` in `PaymentService` gets the same check as its first step.
- New route `GET /bookings`: the list of bookings owned by the logged-in user (`ListByUser` gets all their seats in one query, not one query per booking).

## Step 21: run and try it

After the migration, every user becomes a `customer`. Budi is made an admin through `psql` (`UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'`):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` ani's token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` without a token | 401 | `{"error":{"code":"unauthorized",...}}` |
| `POST /events` budi's old token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` budi's token after logging in again | 201 | `{"id":4,"name":"Festival Kopi",...,"quota":200,...}` |

The third row proves the note on the previous slide: budi's old token still carries the `customer` role.

Ani books seats 5 and 6 (booking 17):

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings` ani's token | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` budi's token | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` budi's token | 404 | `{"error":{"code":"not_found",...}}` |
| `POST /bookings/17/pay` budi's token | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` ani's token | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

For budi, ani's booking seems not to exist. The booking stays untouched.

## Step 21: but something is still missing

Buyers keep opening the event detail page: everyone choosing a seat calls `GET /events/1` many times. Let's count how many times PostgreSQL reads the `events` table (PostgreSQL's built-in statistics):

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'events';
```

| When | `total_reads` |
| --- | --- |
| before | 682 |
| after 200 `GET /events/1` requests | 882 |

200 requests = **200 database reads**, for exactly the same data. When ticket sales open, thousands of people open the same page, and all of them queue at the database, which is also busy serving bookings.

**Now our API can** tell admins and buyers apart, and keep every booking for its owner only.

## Step 22: a Redis cache for event details

In this step you will keep a copy of the event details in **Redis**, so the next requests don't need to go to the database.

**Problem:** every `GET /events/:id` reads the database.

**What it is for:** the **cache-aside** pattern, the same as in the [Online Shop API](#dari-nol--slides) steps 16 to 18 (full explanation in [Caching: Cache-Aside](#caching--cache-aside)). The difference is the cached data: `sold` in an event changes **on every booking**. So:

- The TTL is **short** (5 seconds). For at most 5 seconds, the `sold` number on the event page may be a little behind.
- The copy is **deleted** every time `sold` changes (booking, cancel, expired) or the event is edited.
- The important part: the cache is only for **showing** data. The decision "are there seats left?" is still made by the database inside the conditional `UPDATE`. A stale cache can never make tickets sell beyond the quota.

```bash
go get github.com/redis/go-redis/v9
```

@@diff step21/config.yaml step22/config.yaml@@

## Step 22: EventCache

@@code step22/internal/service/cache.go 16-64@@

- The key uses the app name and a version as a prefix (`booking:event:v1:7`). If the shape of `Event` changes, switch to `v2`, and old copies are no longer read.
- A Redis problem = treated as a MISS and written to the log. The request is still served from the database.

## Step 22: using the cache

@@diff step21/internal/service/event.go step22/internal/service/event.go hunks=2-3@@

The handler adds an `X-Cache: HIT` or `MISS` header, so we can see where the answer came from. `BookingService` calls `cache.Forget` after `Book` and `Cancel` succeed:

@@diff step21/internal/service/booking.go step22/internal/service/booking.go hunks=2-3@@

The worker too: `ExpireDue` now returns the released bookings, and `Expirer` deletes the cache for their event. In `main.go`, the Redis client is created with short time limits, then `Ping`ed at start.

## Step 22: run and try it

```bash
curl -s -D - localhost:8080/events/1 | grep -E 'X-Cache|"id"'
```

| Order | `X-Cache` | `sold` |
| --- | --- | --- |
| `GET /events/1` | MISS | 12 |
| `GET /events/1` | HIT | 12 |
| ani books seat 7 (201) | | |
| `GET /events/1` | MISS | 13 |
| `GET /events/1` | HIT | 13 |

The content of Redis after the first request (`redis-cli GET booking:event:v1:1` and `TTL`):

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":12,"version":1}
5
```

After ani books, `EXISTS booking:event:v1:1` answers `0`: the key is already deleted, so the next request reads the new `sold` of 13. The database read count:

| When | `total_reads` |
| --- | --- |
| before | 894 |
| after 200 `GET /events/1` requests | 895 |

200 requests, only **1** database read.

## Step 22: but something is still missing

The event "Festival Kopi" (id 4) has 200 seats. Ani writes a small script that sends 100 booking requests, one seat per request, 10 at a time:

```bash
seq 1 100 | xargs -P 10 -I{} curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
  -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[{}]}' | sort | uniq -c
```

```text
    100 201
took .396859980 s
```

```text
{"id":4,"name":"Festival Kopi",...,"quota":200,"sold":100,"version":1}
```

In **0.4 seconds**, one person holds **half** of the concert's seats. Every booking is valid (she is logged in, the seats are free), but other buyers get no chance. This is how scalpers work with bots.

**Now our API can** serve event details from Redis, without loading the database.

## Step 23: rate limit per user

In this step you will limit how many times one user may book per minute.

**Problem:** one user with a script can hold hundreds of seats in a few seconds.

**What it is for:** a **rate limit**: at most 10 booking requests per minute per user. Anything over that gets **429 Too Many Requests**. The count is stored in Redis (the `redis_rate` library), so it stays correct even when the API runs on several servers. The basics are the same as in the Online Shop API steps 28 and 34 ([Rate Limit: Middleware](#rate-limit--middleware)). Here the limit is **per user**, because the booking routes already require a login.

```bash
go get github.com/go-redis/redis_rate/v10
```

@@diff step22/config.yaml step23/config.yaml@@

## Step 23: the RateLimitPerUser middleware

@@code step23/internal/middleware/ratelimit.go 14-37@@

- One key per route and per user, for example `booking:book:user:3`.
- A Redis problem: the request is still served (**fail-open**). The rate limit protects us, but it must not take down all bookings just because of Redis.
- `X-RateLimit-Remaining` tells the remaining allowance, `Retry-After` tells when to try again.

It is placed after `RequireLogin`, because it needs the user id:

@@diff step22/internal/handler/booking.go step23/internal/handler/booking.go hunks=1@@

## Step 23: run and try it

The same script, for the event "Festival Teh" (id 5, 200 seats):

```text
     10 201
     90 429
```

```text
{"id":5,"name":"Festival Teh",...,"quota":200,"sold":10,"version":1}
```

Ani gets only 10 seats. The next request, with `curl -i`:

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Remaining: 0
Content-Length: 80

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

Budi books at the same time, and is not affected:

```text
HTTP/1.1 201 Created
X-Ratelimit-Remaining: 9
```

The keys in Redis (`redis-cli --scan --pattern 'rate:*'`), one per user. `redis_rate` adds the `rate:` prefix itself:

```text
rate:booking:book:user:1
rate:booking:book:user:3
```

## Step 23: but something is still missing

Our API's features are complete. Now picture 2 a.m., the database has a problem, and buyers report "error". We stop PostgreSQL for a moment, then two buyers open two pages (`GET /events/1` and `GET /events`). Both receive:

```text
{"error":{"code":"internal","message":"something went wrong"}}
```

The server log:

```text
2026/12/29 15:48:22 /home/jason/golang-development/dari-nol-wip/booking/run/step23/internal/repository/event.go:39 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
2026/12/29 15:48:22 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/29 - 15:48:22 | 500 |   1.31ms |       127.0.0.1 | GET      "/events/1"
2026/12/29 15:48:22 /home/jason/golang-development/dari-nol-wip/booking/run/step23/internal/repository/event.go:33 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
2026/12/29 15:48:22 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/29 - 15:48:22 | 500 | 465.523µs |       127.0.0.1 | GET      "/events"
```

The problems:

- The response to the buyer carries no number they can report.
- The log lines have no request marker. With hundreds of requests per second, there is no way to know which error line belongs to which buyer.
- Three kinds of logs are mixed (GORM, `log.Printf`, Gin), each with its own shape, hard to search with tools.
- Every handler calls `fail(...)` itself. If one handler forgets, its error is lost.

**Now our API can** limit the number of bookings per user, so bots can't buy up the seats.

## Step 24: request ID, slog, and errors in one place

In this step you will give every request an **ID**, write all logs in one shape, and answer all errors in **one** middleware.

**Problem:** a 500 error can't be traced to a request, logs are mixed in three shapes, and every handler handles errors itself.

**What it is for:** this combines three fixes that were covered slowly in the [Online Shop API](#dari-nol--slides) steps 21 to 26. Here we use the final result directly:

| Part | Its job |
| --- | --- |
| `middleware.RequestID` | gives an ID (from the `X-Request-ID` header or a new one), and sends it in the response |
| `middleware.Logger` + `internal/logging` | one `slog` line per request, and a logger carrying `request_id` is stored in the context |
| `middleware.ErrorHandler` + `internal/apperror` | the handler only calls `c.Error(err)`, the middleware picks the status and the JSON |

## Step 24: request ID and logger

@@code step24/internal/middleware/requestid.go 10-25@@

An ID from the client is used only if it is safe to write to the log (letters, digits, `_`, `-`, at most 64 long). Otherwise, a new one is made with `rand.Text()` (Go 1.24 or later).

@@code step24/internal/middleware/logger.go 12-29@@

`logging.From(ctx)` (file `internal/logging/logging.go`) gets that logger back anywhere there is a `ctx`: in the service, in the worker, in the webhook handler. Every log line from one request carries the same `request_id`.

## Step 24: ErrorHandler

@@code step24/internal/middleware/errors.go 15-74@@

- `known`: a table of errors from `model` and their answers. Before, this was spread over a long `switch` in `fail`. Adding a new error = adding one row.
- `AppError` is for errors born on the HTTP side (wrong token, missing header, id is not a number), complete with their status and code.
- Unknown errors: the details are written to the log **together with the request_id**, the client only receives a general message.

## Step 24: shorter handlers

@@diff step23/internal/handler/event.go step24/internal/handler/event.go hunks=1-2@@

`fail` and `failBind` in `handler/response.go` are deleted. All that is left is `JSONFieldNames`, `badInput`, and `parseID`. The auth middleware uses the same path too:

@@diff step23/internal/middleware/auth.go step24/internal/middleware/auth.go hunks=2@@

In `main.go`, GORM logs are sent to `slog` (`gormlogger.NewSlogLogger`, only failed queries and queries slower than 200 ms), and `gin.Default()` is replaced by `gin.New()` with our own middleware:

@@code step24/cmd/api/main.go 45-51@@

@@code step24/cmd/api/main.go 85-89@@

## Step 24: run and try it

```bash
curl -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 4AUVT4SZ7W2ADWOWUN3PJTT3GL
Content-Length: 119
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` with `X-Request-ID: dari-load-balancer-42` | 200 | header `X-Request-Id: dari-load-balancer-42` |
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},...}}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

Then PostgreSQL is stopped, and `GET /events`:

```text
HTTP/1.1 500 Internal Server Error
X-Request-Id: S26XS5LNZBG2JUFG5XP7FBJY42

{"error":{"code":"internal","message":"something went wrong"}}
```

## Step 24: logs you can trace

The server log, in one `key=value` shape:

```text
time=2026-12-29T15:50:08.213+07:00 level=INFO msg=request request_id=4AUVT4SZ7W2ADWOWUN3PJTT3GL method=GET path=/events/1 status=200 latency=5.818802ms
time=2026-12-29T15:50:08.221+07:00 level=INFO msg=request request_id=dari-load-balancer-42 method=GET path=/events/1 status=200 latency=677.829µs
time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="SQL executed" trace.duration=0.190ms trace.sql="SELECT * FROM \"events\" ORDER BY id" trace.rows=0 trace.error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"
time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"
time=2026-12-29T15:50:08.358+07:00 level=INFO msg=request request_id=S26XS5LNZBG2JUFG5XP7FBJY42 method=GET path=/events status=500 latency=323.568µs
```

The buyer reports `S26XS5LNZBG2JUFG5XP7FBJY42`, and we find the cause right away with `grep S26XS5LNZBG2JUFG5XP7FBJY42`: the database connection was cut. The GORM line (`SQL executed`) doesn't carry the `request_id` yet, because GORM uses its own logger, but the `request failed` line right below it does.

## Step 24: but something is still missing

Look at `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
120 cmd/api/main.go
```

120 lines that create the logger, the database, Redis, four repositories, five services, four handlers, the worker, the router, and the server, **in an order that must be right**. Every new feature adds lines here, and one mistake in the order (for example a service created before its cache) only shows up when the program runs.

**Now our API can** be traced: every request has an ID, all logs have one shape, and all errors are answered in one place.

## Step 25: Wire and App

In this step you will let **Wire** write the wiring code, and move "run the server + worker + shutdown" into one `App` type.

**Problem:** the 120-line `main.go` is full of manual wiring that is easy to get in the wrong order.

**What it is for:** it works the same way as in the [Online Shop API](#dari-nol--slides) steps 43 to 45 (full explanation in [Wire: Introduction](#wire--pengantar)). Every component has a constructor function (a **provider**), and Wire works out the order of the calls. What is new here: `App` also runs the **worker**, and shutdown waits for both.

The new layout:

```text
internal/
├── platform/platform.go   logger, database (+ migration), Redis, rate limiter
├── server/router.go       global middleware + all routes
├── server/app.go          http.Server with time limits, App.Run: server + worker + shutdown
└── di/wire.go             provider list for Wire (wire_gen.go is generated)
```

## Step 25: platform

@@code step25/internal/platform/platform.go 21-58@@

- `server.mode` (new in the config, `debug` or `release`): in `release`, logs are written as JSON, easy for log collectors to process.
- Providers that open a connection return a **cleanup** function (closes the connection). Wire calls all of them in reverse order when the app stops.

## Step 25: App

@@code step25/internal/server/app.go 17-71@@

- Time limits on `http.Server`: a slow or misbehaving client can't hold a connection forever.
- `Run` waits for one of two things: a stop signal, or the server failing to run (for example the port is in use). After that: `stop()` cancels the worker's `ctx` (without it, when the port is in use the worker never stops and `wg.Wait()` waits forever), `Shutdown`, then wait for the worker. Real result when the port is already in use: `level=ERROR msg=server error="listen tcp :18080: bind: address already in use"`, then the program exits with `exit=1`.

## Step 25: Wire

@@code step25/internal/di/wire.go 17-47@@

- `wire.FieldsOf`: each part of `Config` becomes its own ingredient, so a provider only asks for the part it needs (`config.BookingConfig`, not the whole `Config`).
- `wire.Bind`: the service asks for the `repository.BookingRepository` interface, and Wire gives it a `*repository.BookingGorm`.

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

This command writes `internal/di/wire_gen.go`, with calls to all providers in the right order, including closing connections already opened if the next provider fails.

## Step 25: the new main.go

@@code step25/cmd/api/main.go 14-37@@

```text
  37 cmd/api/main.go
  64 internal/di/wire_gen.go
```

From 120 lines down to 37. The wiring (64 lines) is written by Wire, and updates itself every time `wire` is run again.

## Step 25: run and try it

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
time=2026-12-29T15:53:14.157+07:00 level=INFO msg=request request_id=OIOTYTS3AJLEZRTDAMZBKOVSHG method=GET path=/events/1 status=200 latency=2.458289ms
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="expirer stopped"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg=stopped
```

The server runs, serves a request, then Ctrl+C: it stops accepting requests, the worker stops, and only then does the program end. With `APP_SERVER_MODE=release`, the same logs in JSON:

```text
{"time":"2026-12-29T15:53:24.750679674+07:00","level":"INFO","msg":"listening","addr":":18080"}
{"time":"2026-12-29T15:53:25.796993434+07:00","level":"INFO","msg":"request","request_id":"KUTLT2WSM5PI2ADN42EQ6NFOMA","method":"GET","path":"/events/1","status":200,"latency":3555621}
```

With `APP_SERVER_MODE=prod` (a typo), the server refuses to run:

```text
2026/12/29 15:53:29 ERROR config error="invalid config:\nserver.mode must be debug or release (got \"prod\")"
```

## Step 25: but something is still missing

In production, a **load balancer** spreads requests over several servers. It needs to know which servers are healthy. We stop PostgreSQL while the server is running:

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...}` (from the Redis cache) |
| `GET /events` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /healthz` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |

The process stays alive and its port stays open, so the load balancer keeps sending buyers to this server, and they get a 500. The load balancer has no way to ask "are you ready?".

**Now our API can** be wired automatically by Wire, and `App` runs the server and the worker, then stops both cleanly.

## Step 26: /healthz and /readyz

In this step you will create two endpoints for the load balancer and the orchestrator (for example Kubernetes).

**Problem:** the load balancer can't tell which server is ready to serve.

**What it is for:** two different questions, two endpoints:

| Endpoint | Question | If it fails |
| --- | --- | --- |
| `/healthz` (liveness) | "is the process still alive?" | the process is restarted |
| `/readyz` (readiness) | "may buyers be sent here now?" | no requests are sent for now, but no restart |

`/healthz` deliberately does **not** check the database. If the database is down, restarting all the API servers doesn't help. It only makes them all restart at the same time.

## Step 26: HealthHandler

@@code step26/internal/handler/health.go 15-65@@

- The database is **required**: without a database almost every request fails, so `503`.
- Redis is **not required**: the cache and the rate limit are already fail-open (steps 22 and 23). The server can still serve, just slower, so it stays `200` with the status `degraded`.
- Error details are only written to the log. The response is only `ok` or `down`, so the database address doesn't leak to the public.
- `context.WithTimeout(..., time.Second)`: a check may not hang for more than 1 second.

`NewHealthHandler` is added to `wire.go`, and `health.Register(r)` to the router.

## Step 26: run and try it

| State | `/healthz` | `/readyz` |
| --- | --- | --- |
| everything up | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis down | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL down | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL back up | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

While PostgreSQL is down, the process still counts as alive (no restart), but not ready (no buyers are sent to it). While Redis is down, `GET /events/1` still answers from the database. The log:

```text
time=2026-12-29T15:54:52.039+07:00 level=WARN msg="readiness: redis" request_id=PNGTAY7D4I2FJVKCEYPSNJO22F error="dial tcp 127.0.0.1:16391: connect: connection refused"
time=2026-12-29T15:54:53.618+07:00 level=ERROR msg="readiness: database" request_id=4ZFIIRCRN5NAKY6FUWAY3V6GI5 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
```

## Step 26: but something is still missing

We did every experiment in these slides by hand: running curl, counting `201` and `409`, reading the database. If one day someone "tidies up" `Book` and, without noticing, brings back the race condition from step 5, nothing will tell us:

```bash
go test ./...
```

```text
?   	booking/cmd/api	[no test files]
?   	booking/internal/handler	[no test files]
?   	booking/internal/repository	[no test files]
?   	booking/internal/service	[no test files]
```

(and 12 other packages, all `[no test files]`). The code that is most dangerous when it breaks, the fight over seats, is guarded by nothing.

**Now our API can** tell the load balancer when it is alive, when it is ready, and when it is running without Redis.

## Step 27: tests with a real database

In this step you will write a test that runs 100 bookings at once against a real PostgreSQL, exactly like the curl experiments in steps 5 to 11.

**Problem:** the fight over seats is only checked by hand.

**What it is for:** race conditions, `UNIQUE`, `CHECK`, and transactions are **database** behaviour. A test with a fake repository can't prove them. A test like this is called an **integration test**: our code is tested together with a real database. The basics of testing in Go are in [Go Basics: Testing](#dasar-go--testing).

The rules:

- A **test-only** database (`booking_test`), with its address from the `APP_TEST_DATABASE_DSN` env. Never the development or production database.
- Without that env, the test is **skipped** (`SKIP`), so `go test ./...` still runs on anyone's laptop.
- Every test creates its own event, so tests don't disturb each other and no data needs to be deleted.

## Step 27: preparing the test

@@code step27/internal/repository/booking_test.go 19-59@@

- `t.Skip`: the test is marked as skipped, not failed.
- `gormlogger.Discard`: errors we cause on purpose (seat clashes) don't need to fill the screen.
- `SetMaxOpenConns(20)`: without this limit, 100 goroutines can open 100 connections, while PostgreSQL only accepts 100 (`max_connections`, a few kept for superusers). The test then sometimes fails with `remaining connection slots are reserved` (a real result).
- `migrations.Up`: the test database always has the latest tables.
- `t.Helper()`: on a failure, Go points to the line in the test that called it, not a line inside the helper.

## Step 27: 100 goroutines fighting over 10 seats

@@code step27/internal/repository/booking_test.go 61-98@@

- `wg.Go`: 100 goroutines call `repo.Book` at the same time. Each seat is targeted by 10 goroutines.
- `mu` guards the `ok` and `rejected` counts, because 100 goroutines write them at the same time.
- What is checked: exactly 10 succeed, 90 are rejected with a **known** error, and the database content matches (`sold` = 10, seats = 10).

`TestBookAllOrNothing` (in the same file) checks step 11: booking `[2,3]` when seat 2 is already taken must fail, and seat 3 stays free.

## Step 27: run and try it

```bash
createdb booking_test
export APP_TEST_DATABASE_DSN="postgres://booking:booking@127.0.0.1:15434/booking_test?sslmode=disable"
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
2026/12/30 09:16:20 migrate: OK    up 00001_create_events.sql (12.33ms)
...
2026/12/30 09:16:20 migrate: OK    up 00012_add_user_role.sql (2.44ms)
--- PASS: TestBookConcurrent (0.22s)
=== RUN   TestBookAllOrNothing
--- PASS: TestBookAllOrNothing (0.01s)
PASS
ok  	booking/internal/repository	0.242s
```

`-count=1` turns off the test result cache, so the test really runs. It also passes with `go test -race` (the race condition detector for Go code). Without the env:

```text
--- SKIP: TestBookConcurrent (0.00s)
    booking_test.go:64: APP_TEST_DATABASE_DSN is not set
```

## Step 27: this test really protects us

To prove it, in the `try-race-test` folder (a copy of step 27, not part of the step) the conditional `UPDATE` in `Book` is replaced with the step 5 way: read the event, check in Go, write the new `sold`.

@@diff step27/internal/repository/booking.go try-race-test/internal/repository/booking.go hunks=2@@

```text
--- FAIL: TestBookConcurrent (0.18s)
    booking_test.go:96: sold=1 seats=10, want 10 and 10
FAIL
```

`UNIQUE` still guards the seats (10 seats taken), but `sold` is only 1: nine writes overwrote each other. The test catches it right away.

## Step 27: but something is still missing

This test guards the repository. What about the **business rules** in the service? In the `try-pay-bug` folder (also a copy of step 27) the deadline check in `PaymentService.Pay` is removed:

@@diff step27/internal/service/payment.go try-pay-bug/internal/service/payment.go hunks=2@@

This means a booking past its deadline can still be paid. The test result:

```text
ok  	booking/internal/repository	0.122s
```

**It passes.** No test checks the rule "past the deadline may not be paid", nor "only the owner may pay", "one key for one booking", or the webhook signature. Writing an integration test for each of those rules is slow and needs a database.

**Now our API can** be proven safe from the fight over seats automatically, every time the tests run.

## Step 28: service tests with a fake repository

In this step you will test the business rules **without a database**, with a fake repository in memory.

**Problem:** the rules in the service and the model are not guarded by any test.

**What it is for:** this is why the service has depended on a repository **interface** since step 2. In the test, we give it our own struct that stores data in a map. A test like this is called a **unit test**: fast (milliseconds), it needs nothing but Go, so it can run every time you save a file.

Three new test files:

| File | What is tested |
| --- | --- |
| `internal/model/booking_test.go` | `CanMove`: status changes that are allowed and not allowed |
| `internal/payment/signature_test.go` | `Verify`: correct signature, wrong secret, changed body, too old |
| `internal/service/payment_test.go` | `Pay`: owner, deadline, already paid, same key, key for another booking |

## Step 28: table tests

@@code step28/internal/model/booking_test.go 5-23@@

One row in the table = one case. Adding a case only takes one more row. This pattern is called a **table-driven test**, and it is the most common one in Go.

@@code step28/internal/payment/signature_test.go 12-44@@

`t.Run(tt.name, ...)` creates a **subtest**: every case has its own name in the output, and can be run alone with `go test -run TestVerify/too_old`.

## Step 28: a fake repository

@@code step28/internal/service/payment_test.go 13-51@@

The **interface embedding** trick: `fakeBookings` holds a `repository.BookingRepository` (with a nil value), so it automatically satisfies that interface. We only need to write the methods `Pay` really uses. If the service calls another method, the test panics right away, a sign that the test needs updating.

## Step 28: testing Pay

@@code step28/internal/service/payment_test.go 53-94@@

Booking 10 can still be paid, booking 11 is past its deadline, booking 12 is already paid. The "same key again" row uses the key from the first row, so the order of the rows in this table matters (it says so in the comment).

## Step 28: run and try it

With no database at all:

```bash
go test ./... -count=1
```

```text
ok  	booking/internal/model	0.002s
ok  	booking/internal/payment	0.002s
ok  	booking/internal/repository	0.005s
ok  	booking/internal/service	0.005s
```

(`repository` passes because its database test is `SKIP`ped.) With `-v`:

```text
=== RUN   TestPay
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
```

And the same change as in `try-pay-bug` (the deadline check removed), now in a copy of step 28:

```text
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
```

Caught in 6 milliseconds, with a case name that tells you right away what broke. All the tests with the database and `-race` pass too.

**Now our API can** be guarded by two layers of tests: integration tests for database behaviour, unit tests for business rules.

## Where each concern lives

| Concern | Where | Step |
| --- | --- | --- |
| Tickets don't sell beyond the quota | `UPDATE ... WHERE sold + n <= quota` in `repository/booking.go` + `CHECK` in migration 00004 | 7, 9 |
| One seat, one buyer | `UNIQUE (event_id, seat_no)` in migration 00005 | 10 |
| All the seats or none at all | one transaction + one multi-row `INSERT` | 11 |
| No deadlocks | the same lock order: the event row first, then the seats | 11, 14 |
| Event edits don't overwrite each other | the `version` column | 8 |
| Seats aren't held forever | `pending` + `expires_at`, `worker/expirer.go` | 12, 13 |
| Several servers, one job | `FOR UPDATE SKIP LOCKED` | 14 |
| Click twice, pay once | the `idempotency_keys` table | 16 |
| Webhooks can't be faked | `payment/signature.go` (HMAC + timestamp) | 17 |
| Statuses don't break | `CanMove` / `CanMovePayment` + `FOR UPDATE` + `CHECK` | 18 |
| One active payment | partial unique index, migration 00010 | 19 |
| Who may do what | `middleware/auth.go` (role), service (owner) | 20, 21 |
| Fast and bot-proof | `service/cache.go`, `middleware/ratelimit.go` | 22, 23 |
| Traceable | `RequestID`, `Logger`, `ErrorHandler` | 24 |
| Wired and run | `di/wire.go`, `server/app.go`, `/healthz`, `/readyz` | 25, 26 |
| Guarded automatically | `*_test.go` | 27, 28 |

The big pattern: **rules about money and seats are always guarded by the database** (conditional `UPDATE`, `UNIQUE`, `CHECK`, row locks). Go code builds friendly error messages, but it is never the only guard.

## From step 1 to step 28

| Experiment | Step 5 | Step 28 |
| --- | --- | --- |
| 100 requests at once, quota 10 | 100 succeed, `sold` = 2 | 10 succeed, 90 `409` |
| 50 people, the same seat | (no seats yet) | 1 succeeds, 49 `409 seat_taken` |
| seat not paid for | held forever | released by the worker after 10 minutes |
| clicking pay twice | (no payments yet) | one payment, `Idempotent-Replayed: true` |
| fake webhook | (no webhooks yet) | `401 bad_signature` |
| money arrives after expiry | (no webhooks yet) | `refund_needed`, other people's seats are safe |
| bot with 100 requests | 100 seats in 0.4 seconds | 10 seats, the rest `429` |
| database down | `500` with no trace | `500` with `X-Request-Id`, `/readyz` `503` |
| `main.go` | 49 lines wired by hand (step 24: 120 lines) | 37 lines, wiring by Wire |
| tests | none | 4 packages, including 100 goroutines against PostgreSQL |

## Next steps

This API is ready for real use. If you want to keep going as practice:

| Idea | What it is for |
| --- | --- |
| Integrating a real payment gateway (sandbox mode) | replace `cmd/fakepay` with webhooks from Midtrans or Xendit |
| A refund worker | process `refund_needed` payments automatically, with the `SKIP LOCKED` pattern from step 14 |
| A ticket email after `paid` (the **outbox** pattern) | record "send email" in a table in the same transaction, then a worker sends it, so the email isn't lost even if the server dies |
| Refresh tokens + logout | like the Online Shop API step 35 |
| Seat classes (VIP, regular) with different prices | a `seat_classes` table, the total is calculated per seat |
| Metrics and tracing (Prometheus, OpenTelemetry) | see how many bookings per second and which queries are slow |
| `/readyz` answers 503 when shutdown starts | the load balancer stops sending requests before the server stops |

## Finished project

The step 28 code can also be read **file by file**, with an explanation of every file, a popup for every name in the code, and flow diagrams. Open **[Finished Project](#booking-project--readme-md)** in the menu, under "Ticket Booking API".

There you will also find `docs/curl.md`: every endpoint with example requests and real responses from the step 28 code.
