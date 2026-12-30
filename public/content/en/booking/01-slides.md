In these slides we build a **Ticket Booking API** from zero to a proper API. Our example: a concert called "Konser Senja" with 100 seats and a ticket price of 150000. A buyer picks seat numbers, the seats are held for 10 minutes, and then they are paid for through a payment gateway. We start with a very simple version, then improve it bit by bit.

How is this different from the [Online Shop API](#dari-nol--slides)? In a booking system, **the items are limited and people fight over them**. A hundred people can press the "book" button in the same second for the last 10 seats. An API that looks correct when you test it alone can sell more tickets than there are seats. Most of these slides are about preventing that.

Every step adds only **one new thing**, and follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **The idea:** how it works first, often with a step-by-step animation. Press the play button, or move forward one step at a time.
3. **Change:** a **What to do** list (which file, which folder), then the code. New files are shown in full. When existing code changes, there are two boxes: **Before** (lines with a red background are removed or replaced) and **After** (lines with a green background are new or changed). The **Where** line names the function, method, or struct that changes, plus its line numbers in your file (the numbers before the change). After the code comes **Code that may look unfamiliar**: a short explanation of every part of the code that may be new or forgotten.
4. **Run and try it:** the commands to type, in which terminal, and the **Expected result** you should see. This includes attempts that **must fail**.
5. **But something is still missing:** we try what isn't handled yet, look at the result, then decide what the next step adds.
6. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every result shown is a real result. The full code of each step is in `examples/booking-dari-nol/step01` to `step37` in this docs repo. If your code doesn't run, compare it with the folder of the same step. After step 37 there is a **Wrap-up**: the final structure, the direction of dependencies, and an exercise to add a waitlist feature (`extra-waitlist`).

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

> **When to read these slides?** After the [Online Shop API](#dari-nol--slides) slides. What was covered there (Gin, the handler/service/repository layers, GORM, goose, Viper, JWT, middleware, Wire) is explained again briefly here, so it's fine if you have forgotten it. The new topics, explained slowly: transactions, row locks, seats that must never be sold twice, hold times, workers, payments that are safe to retry, webhooks, and state machines.

## How to use these slides (1/2)

You will use **two terminals** (command line windows) at the same time. In VS Code: menu **Terminal → New Terminal**, then the **+** button for the second terminal.

| Name in the slides | What it is for | What runs in it |
| --- | --- | --- |
| **Terminal 1 (server)** | runs our API | `go run ...`; this terminal is "busy" while the server runs, don't close it |
| **Terminal 2 (for trying)** | sends requests to the API | `curl ...`, `psql ...` |
| **Terminal 3** | only in a few experiments | explained on its slide |

Every command is in its own box. Copy one box, paste it into the terminal it names, then press Enter. The commands are for a **bash** terminal: Linux, macOS, WSL, or Git Bash on Windows.

After a command comes **Expected result**: the text that should appear. Compare it with your screen. Numbers that change on every run (times, dates, processing times like `123.778µs`) may differ. What must match is the shape, the status code (`200`, `404`, ...), and the JSON content.

If your result is different, look for the **If your result is different** box. It lists the most common error messages, what they mean, and how to fix them.

## How to use these slides (2/2)

Three habits that prevent most problems:

1. **Every time the code changes, restart the server.** Click Terminal 1, press **Ctrl+C** (the server stops), then run the same `go run` command again. A server that is already running still uses the old code.
2. **Run commands from the project folder.** Every `go ...` command runs in the `booking` folder (the folder that has `go.mod`). Check with `pwd` (current folder) and `ls` (folder contents).
3. **Save files before running.** In VS Code: **Ctrl+S**. An unsaved file has a dot on its tab.

The line numbers in **Where** are the numbers before the file changes. If one file has several Where lines, the numbers further down can shift after the first change. What you can always rely on: the function name in Where, and the uncoloured lines in the **Before** box (those lines are in your file exactly as in the box).

Two kinds of experiments in the **but something is still missing** part:

| Label in the slides | Meaning |
| --- | --- |
| **Try it yourself** | type the commands; if the code is changed for the experiment, the slide tells you to change it back |
| **Just read** | an experiment that needs special tools or setup; only read the result |

A note on ports: steps 1 to 8 were run exactly as on your computer, with the API on port 8080 and PostgreSQL on port 5432. From step 9 on, the results come from experiments on a separate server with ports 18080 (API), 15434 (PostgreSQL), and 16391 (Redis). On your computer, keep using the default ports 8080, 5432, and 6379 as in `config.yaml`.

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
| **deadlock** | two transactions each wait for a lock the other one holds, forever | A holds seat 1, B holds seat 2 |
| **worker** | code that works on its own in the background, without waiting for a request | releases seats that were not paid |
| **idempotent** | sending it twice gives the same result as sending it once | the pay button clicked twice |
| **webhook** | a request from another service to our API to tell us something | "payment 3 succeeded" |
| **HMAC** | a signature made from a text and a secret; without the secret, nobody can make it | the `X-Webhook-Signature` header |
| **state machine** | a list of statuses and the moves between them that are allowed | `pending` → `paid` |
| **cache** | a copy of data in a place that is faster to read | event details in Redis |
| **token** (JWT) | proof of login that is sent with every request | the `Authorization: Bearer ...` header |
| **rate limit** | a limit on how many requests one user can send in a given time | 10 bookings per minute |
| **integration test** / **unit test** | a test with a real database / a test without a database, using fake parts | 100 goroutines fight over 10 seats |

`curl` is a terminal program for sending requests. We use it as our client throughout these slides. `psql` is a program for typing SQL commands straight into PostgreSQL. We use it to look at what is in a table, and sometimes to hold a row lock on purpose.

## The journey of one ticket

Before writing code, look at the final goal first: the journey of one ticket in the finished API (step 37).

```anim
{
  "title": "One ticket's journey to paid",
  "layout": "flow",
  "nodes": [
    {"id": "pick", "label": "pick seats", "sub": "POST /events/1/bookings"},
    {"id": "hold", "label": "pending", "sub": "seats held 10 minutes"},
    {"id": "pay", "label": "pay", "sub": "POST /bookings/7/pay"},
    {"id": "hook", "label": "webhook", "sub": "from payment gateway"},
    {"id": "paid", "label": "paid", "sub": "buyer owns the ticket"}
  ],
  "edges": [
    {"from": "pick", "to": "hold"},
    {"from": "hold", "to": "pay"},
    {"from": "pay", "to": "hook", "dashed": true},
    {"from": "hook", "to": "paid"}
  ],
  "steps": [
    {"nodes": ["pick"], "text": "The buyer picks seats. A hundred people can pick the same seat in the same second, but only one may win."},
    {"nodes": ["pick", "hold"], "edges": ["pick>hold"], "text": "The new booking is pending: the seats are held for this buyer, and nobody else can book them."},
    {"nodes": ["hold", "pay"], "edges": ["hold>pay"], "text": "The buyer pays. Clicking twice must not take the money twice."},
    {"nodes": ["pay", "hook"], "edges": ["pay>hook"], "text": "The payment result comes later, through a webhook from the payment gateway. A fake webhook must be rejected."},
    {"nodes": ["hook", "paid"], "edges": ["hook>paid"], "text": "A valid webhook moves the booking to paid. If the buyer doesn't pay within 10 minutes, a worker releases the seats for other people."}
  ]
}
```

Each sentence in this animation is one problem we solve in these slides.

## The road ahead (1/2)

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
| 13 | Worker | unpaid seats are released automatically |
| 14 | Graceful shutdown | the server and the worker stop without cutting off work |
| 15 | `FOR UPDATE SKIP LOCKED` | two servers don't release the same seats |
| 16 | Paying (simulated) | a booking can become `paid` |
| 17 | `Idempotency-Key` | clicking twice doesn't pay twice |
| 18 | Webhook | the payment result comes from the payment gateway |
| 19 | HMAC signature | a fake webhook is rejected |

## The road ahead (2/2)

| Step | What is added | Why |
| --- | --- | --- |
| 20 | Timestamp + `hmac.Equal` | an old recorded webhook can't be sent again |
| 21 | State machine | a duplicate or late webhook doesn't break the status |
| 22 | Cancel + status `CHECK` | buyers can cancel, the database rejects strange statuses |
| 23 | One active payment | two tabs don't create two payments |
| 24 | Register + login | users have an account and a token |
| 25 | Login required | every booking has an owner |
| 26 | Owner only | other people's bookings can't be seen or cancelled |
| 27 | Admin role | only admins change events |
| 28 | Redis cache | event details are fast, the database does less work |
| 29 | Clear the cache when data changes | the seat numbers on the event page are never stale |
| 30 | Rate limit per user | one user can't grab all the seats with a script |
| 31 | Request ID + `slog` | every log line can be traced to its request |
| 32 | Errors in one place | every error is answered in the same shape |
| 33 | `App` + providers | a short `main.go`, the server and the worker run together |
| 34 | Wire | the wiring code is written automatically |
| 35 | `/healthz` and `/readyz` | the load balancer knows when the server is ready |
| 36 | Tests with a real database | the fight for seats is checked automatically |
| 37 | Service tests with a fake repository | business rules are checked automatically, fast, no database |

What you need: Go 1.26 or later, curl, PostgreSQL (from step 3), and Redis (from step 28). How to install them is in [Go Basics: Introduction](#dasar-go--pengantar), [PostgreSQL: Introduction](#postgresql--pengantar), and [Redis: Setup](#redis--setup).

## Step 1: a list of events in memory

In this step you will build an API that shows the list of events and adds a new event.

**Use:** the simplest possible starting point. All the code is in one file, `main.go`, and the data is kept in memory (RAM). From here we improve it bit by bit.

| New term | Meaning |
| --- | --- |
| **API** | a program that receives requests and answers with data (here JSON), not with web pages |
| **route** | a method + path pair, for example `GET /events`, together with the code that answers it |
| **JSON** | a text format for data, for example `{"id":1,"name":"Konser Senja"}` |
| **module** | one Go project. Its name is written in the `go.mod` file |
| **memory** | where data lives while the program runs. Data in memory is lost when the program stops |

If Gin is still new to you, read [Golang Gin: Introduction](#gin--pengantar) first.

## Step 1: set up the project folder

**What to do:**

1. Open a terminal. This is **Terminal 1**.
2. Check that Go is installed.
3. Make a `booking` folder, go into it, then turn it into a Go module.
4. Install Gin, the library for building the API.

```bash
go version
```

**Expected result:**

```text
go version go1.26.0 linux/amd64
```

The number must be 1.26 or later. The `linux/amd64` part may differ (for example `windows/amd64` or `darwin/arm64`).

```bash
mkdir booking && cd booking
go mod init booking
```

**Expected result:**

```text
go: creating new go.mod: module booking
```

```bash
go get github.com/gin-gonic/gin@v1.12.0
```

**Expected result:** about 30 lines that start with `go: added`. The most important one is this line:

```text
go: added github.com/gin-gonic/gin v1.12.0
```

`@v1.12.0` picks the same version as these slides, so your results match. The `booking` folder now has `go.mod` (the module name and the list of libraries) and `go.sum` (a fingerprint of every library).

## Step 1: main.go

**What to do:** create a new file `main.go` in the `booking` folder (next to `go.mod`), copy the whole box into it, then save.

```go
package main

import (
	"net/http"
	"strconv"
	"sync"
	"time"

	"github.com/gin-gonic/gin"
)

// Event: one event, e.g. a concert, with a limited number of tickets (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // price of one ticket, in rupiah
	Quota    int       `json:"quota"` // number of tickets for sale
}

var (
	mu     sync.Mutex // guards events and nextID
	nextID int64      = 3
	events            = []Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	}
)

func main() {
	r := gin.Default()

	r.GET("/events", func(c *gin.Context) {
		mu.Lock()
		defer mu.Unlock()
		c.JSON(http.StatusOK, events)
	})

	r.GET("/events/:id", func(c *gin.Context) {
		id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
		mu.Lock()
		defer mu.Unlock()
		for _, e := range events {
			if e.ID == id {
				c.JSON(http.StatusOK, e)
				return
			}
		}
		c.JSON(http.StatusNotFound, gin.H{"error": "event not found"})
	})

	r.POST("/events", func(c *gin.Context) {
		var e Event
		if err := c.ShouldBindJSON(&e); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON"})
			return
		}
		mu.Lock()
		defer mu.Unlock()
		e.ID = nextID
		nextID++
		events = append(events, e)
		c.JSON(http.StatusCreated, e)
	})

	r.Run(":8080")
}
```

What's in it: the `Event` struct, a list of two events in memory, and three routes: `GET /events`, `GET /events/:id`, `POST /events`.

## Step 1: main.go explained (1/2)

**Code that may look unfamiliar** (lines 1 to 28):

- `package main`: this file is a program that can be run. Go starts running it from the `main` function.
- `import ( ... )`: the packages we use. `net/http` has the status codes (`http.StatusOK` = 200), `strconv` turns text into numbers, `sync` has the mutex, `time` is for dates and times, and `github.com/gin-gonic/gin` is Gin.
- `type Event struct { ... }`: makes a new data type that holds several fields. One `Event` = one show.
- `int64`, `int`, `string`, `time.Time`: a big whole number, a whole number, text, and a time.
- `` `json:"starts_at"` ``: a **struct tag**. The field `StartsAt` is written as `"starts_at"` in JSON.
- `var ( ... )`: makes several variables outside any function. Every function in this file can use them.
- `sync.Mutex`: a lock. `mu.Lock()` lets only one request through; other requests wait until `mu.Unlock()`. This stops two requests from changing `events` at the same time.
- `[]Event{ ... }`: a **slice** (list) of `Event`, filled with two events right away.
- `time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC)`: the time March 1, 2027 at 19:00 in the UTC time zone.

More detail: [Go Basics: Struct & Method](#dasar-go--struct-method) and [Go Basics: Slice & Map](#dasar-go--slice-map).

## Step 1: main.go explained (2/2)

**Code that may look unfamiliar** (lines 30 to 67):

- `r := gin.Default()`: `:=` makes a new variable and fills it at the same time. `gin.Default()` makes a router that already has a logger (the log lines in Terminal 1) and recovery (the server doesn't die if there is a panic).
- `r.GET("/events", func(c *gin.Context) { ... })`: when a `GET /events` request arrives, run this function. A function with no name written in place like this is called an **anonymous function**.
- `c *gin.Context`: everything about this request (path, body, headers) and the way to answer it. The `*` means **pointer**: the function receives the address of the `Context`, not a copy.
- `defer mu.Unlock()`: `defer` runs a command when the function finishes. So the lock is always released, even if the function stops halfway with `return`.
- `c.JSON(http.StatusOK, events)`: send an answer with status 200; its content is `events` turned into JSON.
- `c.Param("id")`: the `:id` part of the URL, as text. For `/events/2` it gives `"2"`.
- `id, _ := strconv.ParseInt(..., 10, 64)`: turn text into a number (base 10, 64 bits). This function returns **two values**: the number and an error. `_` means the second value is thrown away (step 2 checks it).
- `for _, e := range events`: repeat for every event. `_` throws away the position number, `e` holds the event.
- `gin.H{"error": "event not found"}`: a short way to make the JSON `{"error":"event not found"}`.
- `var e Event`: an empty variable of type `Event`.
- `if err := c.ShouldBindJSON(&e); err != nil { ... }`: read the JSON body into `e`. `&e` is the address of `e`, so `ShouldBindJSON` can fill it. `err != nil` means there is an error: answer 400, then `return` (stop).
- `nextID++`: add 1. `append(events, e)`: add `e` to the end of the slice.
- `r.Run(":8080")`: start the server on port 8080. The program stays on this line while the server runs.

More detail: [Golang Gin: Routing](#gin--routing) and [Pointer: What it means](#pointer--arti).

## Step 1: run the server (Terminal 1)

**What to do:** in **Terminal 1**, make sure you are still in the `booking` folder, then run:

```bash
go run .
```

**Expected result:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /events                   --> main.main.func1 (3 handlers)
[GIN-debug] GET    /events/:id               --> main.main.func2 (3 handlers)
[GIN-debug] POST   /events                   --> main.main.func3 (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

- The `[WARNING]` lines are reminders from Gin for production. While learning, just ignore them.
- The three `GET`/`POST` lines are our routes.
- The last line is the important one: `Listening and serving HTTP on :8080`. The server is running and waiting for requests. This terminal is now "busy"; leave it open.

**If your result is different:**

| What appears | What it means | How to fix it |
| --- | --- | --- |
| `go: go.mod file not found in current directory or any parent directory; see 'go help modules'` | you are not in the project folder | `cd booking`, then try again |
| `[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use` | port 8080 is already in use, usually by a server still running in another terminal | find that terminal, press Ctrl+C, then try again |

## Step 1: try it from Terminal 2

**What to do:** open a second terminal. This is **Terminal 2**. Any folder is fine. Run these commands one at a time.

List all events:

```bash
curl localhost:8080/events
```

**Expected result:**

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00Z","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}]
```

The two events from the slice in `main.go`. The `$` (the terminal prompt) will appear stuck to the end of the JSON; that's normal.

One event, with the status and headers (`-i`):

```bash
curl -i localhost:8080/events/2
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:02:30 GMT
Content-Length: 92

{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}
```

The first line, `200 OK`, means it worked. The date in `Date` will surely be different on your computer.

An event that doesn't exist:

```bash
curl -i localhost:8080/events/9
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:02:30 GMT
Content-Length: 27

{"error":"event not found"}
```

## Step 1: the log in Terminal 1

Now look at **Terminal 1**. Every request adds one log line under `Listening and serving HTTP on :8080`:

```text
[GIN] 2026/12/30 - 14:02:30 | 200 | 123.778µs |             ::1 | GET      "/events"
[GIN] 2026/12/30 - 14:02:30 | 200 | 55.761µs |             ::1 | GET      "/events/2"
[GIN] 2026/12/30 - 14:02:30 | 404 | 39.071µs |             ::1 | GET      "/events/9"
```

| Part | Meaning |
| --- | --- |
| `2026/12/30 - 14:02:30` | when the request arrived |
| `200`, `404` | the status that was sent |
| `123.778µs` | how long it took (µs = a millionth of a second) |
| `::1` | the sender's address; `::1` = this computer itself |
| `GET "/events"` | the method and the path |

**If your result is different:** if curl answers

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

the server is not running. Look at Terminal 1: if there is no `Listening and serving HTTP on :8080`, run `go run .` again in the `booking` folder.

## Step 1: but something is still missing

**Try it yourself** in Terminal 2: send an event that is clearly wrong, a negative quota.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}'
```

**Expected result:**

```text
{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}
```

- `-X POST`: send with the POST method. `-H '...'`: add a header that says the body is JSON. `-d '...'`: the body content.

Then an almost empty event:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"price":-1}'
```

**Expected result:**

```text
{"id":4,"name":"","starts_at":"0001-01-01T00:00:00Z","price":-1,"quota":0}
```

Both are **accepted**. Now there is an event with a quota of `-5`, and an event with no name and a price of `-1`. Nothing checks the input. The second problem: all the code is in one file. Once bookings and payments are added, `main.go` will get very long.

Finally, stop the server: click **Terminal 1**, press **Ctrl+C**. The last line in Terminal 1 becomes:

```text
signal: interrupt
```

In step 2 we add validation and split the code into layers, like in the Online Shop API.

**Now our API can** show and add events.

## Step 2: layers and validation

In this step you will split `main.go` into layers, and reject wrong input.

**Problem:** an event with a quota of `-5` is accepted, and all the code piles up in one file.

**Use:** each layer has one job, so the code is easy to find and replace. The folder layout is the same as the [Online Shop API](#dari-nol--slides):

```text
booking/
├── cmd/api/main.go            wires everything together, then starts the server
└── internal/
    ├── model/event.go         the shape of the data + the input rules
    ├── repository/            stores and reads data
    ├── service/event.go       business rules
    └── handler/               HTTP: reads the request, writes the response
```

| New term | Meaning |
| --- | --- |
| **package** | one folder of Go code. All files in one folder use the same package name |
| **layer** | a group of code with one job: handler, service, repository |
| **interface** | a list of methods a type must have, without their bodies |
| **validation** | checking input before using it, for example the quota must be more than 0 |

## Step 2: set up the folders

**What to do:**

1. If the step 1 server is still running, click **Terminal 1** and press **Ctrl+C**.
2. In **Terminal 1**, in the `booking` folder, delete the old `main.go` and make the new folders:

```bash
rm main.go
mkdir -p cmd/api internal/model internal/repository internal/service internal/handler
```

**Expected result:** no text at all. In a terminal, "no text" usually means it worked.

`mkdir -p` makes a folder together with its parent folders (`cmd/api` makes `cmd`, then `api` inside it).

Then create seven files on the next slides. Each slide names the full file path.

## Step 2: model/event.go

**What to do:** create a new file `internal/model/event.go`, copy the whole box into it, then save.

```go
package model

import (
	"errors"
	"time"
)

// Event: one event with a limited number of tickets (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // price of one ticket, in rupiah
	Quota    int       `json:"quota"` // number of tickets for sale
}

// EventInput: the fields the client may send, with their rules
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

var ErrNotFound = errors.New("not found")
```

**Code that may look unfamiliar:**

- `package model`: the package name is the same as its folder name. Other files use it as `model.Event`.
- `EventInput`: only the fields a client may send. A client can't send its own `id`.
- `` binding:"required,max=100" ``: rules for Gin. `required` must be filled, `max=100` at most 100 characters, `gt=0` more than 0, `gte=0` 0 or more, `lte=100000` at most 100000. The full list is in [Gin Validation: Built-in Tags](#gin-validation--tag-bawaan).
- `errors.New("not found")`: makes one error value. `ErrNotFound` is used by every layer for "the data doesn't exist".
- Names that start with a capital letter (`Event`, `ErrNotFound`) can be used from other packages. Lowercase names only inside their own package.

## Step 2: repository/event.go

**What to do:** create a new file `internal/repository/event.go`, copy all of it, then save.

```go
package repository

import (
	"context"

	"booking/internal/model"
)

// EventRepository: every way to save and read events.
// The service only knows this interface; it does not care if the data is in memory or in a database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
```

**Code that may look unfamiliar:**

- `type EventRepository interface { ... }`: the list of ways to store events. Any type that has these four methods counts as an `EventRepository`, without writing "implements".
- `ctx context.Context`: carries information about the request, for example "this request was cancelled". It is always the first parameter.
- `([]model.Event, error)`: the method returns two values: the result and an error. If it worked, the error is `nil`.
- `e *model.Event`: a pointer, so the repository can fill in `e.ID` and the caller sees the change.

More detail: [Go Basics: Interface](#dasar-go--interface) and [Go Basics: Context](#dasar-go--context).

## Step 2: repository/memory.go

**What to do:** create a new file `internal/repository/memory.go`, copy all of it, then save.

```go
package repository

import (
	"context"
	"sync"

	"booking/internal/model"
)

// Memory stores events in a slice. The data is lost when the server stops.
type Memory struct {
	mu     sync.Mutex
	nextID int64
	events []model.Event
}

func NewMemory(seed []model.Event) *Memory {
	return &Memory{nextID: int64(len(seed)) + 1, events: seed}
}

func (m *Memory) List(ctx context.Context) ([]model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	return append([]model.Event(nil), m.events...), nil // a copy, so the original slice cannot be changed from outside
}

func (m *Memory) Get(ctx context.Context, id int64) (model.Event, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	for _, e := range m.events {
		if e.ID == id {
			return e, nil
		}
	}
	return model.Event{}, model.ErrNotFound
}

func (m *Memory) Create(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	e.ID = m.nextID
	m.nextID++
	m.events = append(m.events, *e)
	return nil
}

func (m *Memory) Update(ctx context.Context, e *model.Event) error {
	m.mu.Lock()
	defer m.mu.Unlock()
	for i := range m.events {
		if m.events[i].ID == e.ID {
			m.events[i] = *e
			return nil
		}
	}
	return model.ErrNotFound
}
```

**Code that may look unfamiliar:**

- `func (m *Memory) List(...)`: a method of `Memory`. `(m *Memory)` is called the **receiver**: inside the method, `m` is the `Memory` it was called on.
- `NewMemory(seed)`: a function that makes one (a **constructor**). `&Memory{...}` makes a new `Memory` and returns its address.
- `append([]model.Event(nil), m.events...)`: makes a copy of the slice. `...` means "pass every item of the slice one by one".
- `return model.Event{}, model.ErrNotFound`: if nothing is found, return an empty event and an error.
- `m.events[i] = *e`: `*e` takes the value stored at the address `e`.

## Step 2: service/event.go

**What to do:** create a new file `internal/service/event.go`, copy all of it, then save.

```go
package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: business rules for events. Knows nothing about HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventInput) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Update(ctx, &e)
	return e, err
}
```

**Code that may look unfamiliar:**

- `repo repository.EventRepository`: the service only knows the interface. It doesn't know whether the data is in memory or in a database.
- `strings.TrimSpace(in.Name)`: removes spaces at the start and end of the name. `"  Konser  "` becomes `"Konser"`.
- `err := s.repo.Create(ctx, &e)` then `return e, err`: return the event and the error as they are. If `err` is not `nil`, the caller decides the answer.

## Step 2: handler/response.go (1/2)

**What to do:** create a new file `internal/handler/response.go`, copy all of it, then save.

```go
package handler

import (
	"errors"
	"log"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"

	"booking/internal/model"
)

// JSONFieldNames: validation errors use the JSON field name ("starts_at"), not the Go name ("StartsAt")
func JSONFieldNames() {
	if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
		v.RegisterTagNameFunc(func(f reflect.StructField) string {
			return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		})
	}
}

// writeError: every error uses the same shape {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: broken JSON or input that fails validation -> 400
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) {
		writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // example: "required", or "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// fail: service error -> HTTP status. One place for all handlers.
func fail(c *gin.Context, err error) {
	switch {
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	default:
		log.Printf("error: %v", err) // details are only for the log, the client gets a generic message
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// parseID reads :id from the path. If it is not a number, it answers 400 right away.
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		writeError(c, http.StatusBadRequest, "bad_request", "id must be a positive number")
		return 0, false
	}
	return id, true
}
```

## Step 2: handler/response.go (2/2)

**Code that may look unfamiliar:**

- `JSONFieldNames`: makes validation errors use the JSON names (`"starts_at"`), not the Go names (`"StartsAt"`). Called once in `main`.
- `writeError`: every error is sent in the same shape: `{"error":{"code":"...","message":"..."}}`. A client only needs to read `code`.
- `var ve validator.ValidationErrors` and `errors.As(err, &ve)`: "is this error a validation error? If so, fill `ve`". If not (for example broken JSON), answer `bad_request`.
- `for _, fe := range ve`: every field that is wrong. `fe.Tag()` is the rule name (`gt`), `fe.Param()` its number (`0`), so the result is `"gt=0"`.
- `switch { case errors.Is(err, model.ErrNotFound): ... }`: `errors.Is` checks "is this error `ErrNotFound`?". A `switch` with no value checks each `case` from the top.
- `default:` any other error becomes 500. The details are only written to the log with `log.Printf`; the client only gets a general message.
- `parseID` returns `(int64, bool)`. `false` means the 400 answer was already sent, and the handler just has to `return`.

More detail: [Go Basics: Error](#dasar-go--error) and [Gin Validation: Error Handling](#gin-validation--error-handling).

## Step 2: handler/event.go

**What to do:** create a new file `internal/handler/event.go`, copy all of it, then save.

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type EventHandler struct {
	svc *service.EventService
}

func NewEventHandler(svc *service.EventService) *EventHandler {
	return &EventHandler{svc: svc}
}

func (h *EventHandler) Register(r *gin.Engine) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", h.create)
	r.PUT("/events/:id", h.update)
}

func (h *EventHandler) list(c *gin.Context) {
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, events)
}

func (h *EventHandler) get(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	e, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}

func (h *EventHandler) create(c *gin.Context) {
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	e, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, e)
}

func (h *EventHandler) update(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	e, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}
```

**Code that may look unfamiliar:**

- `Register(r *gin.Engine)`: registers all event routes on the router. `h.list` is the `list` method of `h`, passed as a function (not called yet).
- `c.Request.Context()`: the context of this HTTP request, passed on to the service.
- `id, ok := parseID(c)` then `if !ok { return }`: if the id is wrong, `parseID` already answered 400, so the handler stops.
- The pattern is always the same: read the input, call the service, then `c.JSON` if it worked, `failBind` if the input is wrong, or `fail` if the service returned an error.

## Step 2: cmd/api/main.go

**What to do:** create a new file `cmd/api/main.go`, copy all of it, then save.

```go
package main

import (
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/handler"
	"booking/internal/model"
	"booking/internal/repository"
	"booking/internal/service"
)

func main() {
	repo := repository.NewMemory([]model.Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	})
	events := handler.NewEventHandler(service.NewEventService(repo))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
```

**Code that may look unfamiliar:**

- `"booking/internal/handler"`: imports a package from our own project. `booking` is the module name in `go.mod`, followed by the folder path.
- `repository.NewMemory([]model.Event{...})`: makes the in-memory storage, filled with two events right away.
- `handler.NewEventHandler(service.NewEventService(repo))`: wires from the inside out: the repository goes into the service, the service goes into the handler.
- `events.Register(r)`: the event routes are registered by their own handler.

## Step 2: the journey of one request

```anim
{
  "title": "POST /events goes through three layers",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "POST /events", "sub": "event JSON"},
    {"id": "h", "label": "handler", "sub": "ShouldBindJSON"},
    {"id": "s", "label": "service", "sub": "TrimSpace name"},
    {"id": "r", "label": "repository", "sub": "store, give id"},
    {"id": "res", "label": "201", "sub": "event + id"}
  ],
  "edges": [
    {"from": "req", "to": "h"},
    {"from": "h", "to": "s"},
    {"from": "s", "to": "r"},
    {"from": "r", "to": "res"}
  ],
  "steps": [
    {"nodes": ["req", "h"], "edges": ["req>h"], "text": "The handler reads the JSON into EventInput. If a binding rule is broken, failBind answers 400 and the request stops here."},
    {"nodes": ["h", "s"], "edges": ["h>s"], "text": "Input that passes goes on to the service. The service tidies the name with strings.TrimSpace, without knowing anything about HTTP."},
    {"nodes": ["s", "r"], "edges": ["s>r"], "text": "The service calls the repository through the EventRepository interface. For now it is Memory: a slice in memory."},
    {"nodes": ["r", "res"], "edges": ["r>res"], "text": "The event gets an id, then the handler sends it with c.JSON and status 201."}
  ]
}
```

Each layer only talks to the layer next to it. Because the service only knows the interface, in step 3 `Memory` can be replaced by PostgreSQL without changing the service.

## Step 2: check the files, then go mod tidy

**What to do:** in **Terminal 1**, in the `booking` folder, check that all seven files are there:

```bash
find . -name '*.go' | sort
```

**Expected result:**

```text
./cmd/api/main.go
./internal/handler/event.go
./internal/handler/response.go
./internal/model/event.go
./internal/repository/event.go
./internal/repository/memory.go
./internal/service/event.go
```

If one is missing or has a different name, fix it first. The `main.go` in the top folder must be gone.

Then tidy the list of libraries. `response.go` uses the `validator` package directly, so `go.mod` needs an update:

```bash
go mod tidy
```

**Expected result:** no text at all.

## Step 2: run the server (Terminal 1)

**What to do:** in **Terminal 1**, in the `booking` folder, run this. Note: now it's `./cmd/api`, not `.`, because `main.go` moved to the `cmd/api` folder.

```bash
go run ./cmd/api
```

**Expected result:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /events                   --> booking/internal/handler.(*EventHandler).list-fm (3 handlers)
[GIN-debug] GET    /events/:id               --> booking/internal/handler.(*EventHandler).get-fm (3 handlers)
[GIN-debug] POST   /events                   --> booking/internal/handler.(*EventHandler).create-fm (3 handlers)
[GIN-debug] PUT    /events/:id               --> booking/internal/handler.(*EventHandler).update-fm (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

There are now four routes, and their handler names point to methods of `EventHandler`.

**If your result is different:** if you see

```text
no Go files in /home/kamu/booking
```

you typed `go run .`. The top folder has no `.go` files any more. Use `go run ./cmd/api`.

## Step 2: try it from Terminal 2 (1/2)

**What to do:** in **Terminal 2**, send the event with a negative quota again:

```bash
curl -i -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}'
```

**Expected result:**

```text
HTTP/1.1 400 Bad Request
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:05:33 GMT
Content-Length: 95

{"error":{"code":"validation_failed","fields":{"quota":"gt=0"},"message":"input is not valid"}}
```

It is now rejected with `400`, and `fields` names the wrong field with its rule: `quota` must be `gt=0`.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"price":-1}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}
```

All four mistakes are named at once.

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{rusak'
```

**Expected result:**

```text
{"error":{"code":"bad_request","message":"invalid JSON body"}}
```

## Step 2: try it from Terminal 2 (2/2)

A correct event:

```bash
curl -i -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}'
```

**Expected result:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:05:33 GMT
Content-Length: 89

{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}
```

`201 Created`, and the event got `"id":3`. Change its price to 60000 with `PUT`:

```bash
curl -X PUT localhost:8080/events/3 -H 'Content-Type: application/json' -d '{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":60000,"quota":40}'
```

**Expected result:**

```text
{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":60000,"quota":40}
```

An id that isn't a number, then an id that doesn't exist:

```bash
curl localhost:8080/events/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a positive number"}}
```

```bash
curl localhost:8080/events/99
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | `code` |
| --- | --- | --- |
| `POST` quota `-5` / `{"price":-1}` | 400 | `validation_failed` |
| `POST` body `{rusak` | 400 | `bad_request` |
| `POST` Teater Anak, quota 40 | 201 | |
| `PUT /events/3` | 200 | |
| `GET /events/abc` | 400 | `bad_request` |
| `GET /events/99` | 404 | `not_found` |

## Step 2: but something is still missing

**Try it yourself:** stop the server (Terminal 1, **Ctrl+C**), start it again with `go run ./cmd/api`, then in Terminal 2 look for the "Teater Anak" event you just made:

```bash
curl localhost:8080/events/3
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"not found"}}
```

**Event number 3 is gone.** Its data was only in memory, so it disappeared when the server stopped. For a booking system that's fatal: buyers' orders would be lost too.

Stop the server again (Ctrl+C in Terminal 1). In step 3 we store the data in **PostgreSQL**.

**Now our API can** reject wrong input with a clear message, and its code is organised in layers.

## Step 3: PostgreSQL, GORM, and goose

In this step you will store events in PostgreSQL.

**Problem:** the data is lost every time the server stops.

**Use:** a database keeps data on disk, so it is still there after the server stops, and several servers can share it.

| New term | Meaning |
| --- | --- |
| **database** | a special program that stores data safely. We use **PostgreSQL** |
| **table**, **column**, **row** | data is stored like a spreadsheet: an `events` table, columns `id`/`name`/..., one row per event |
| **SQL** | the language for talking to a database, for example `SELECT * FROM events` |
| **GORM** | a Go library that translates structs into SQL, so we rarely write SQL ourselves |
| **migration** | a numbered SQL file that creates or changes tables. **goose** runs them in order |
| **DSN** | a database address on one line: user, password, host, port, database name |

More detail: [PostgreSQL: Introduction](#postgresql--pengantar) and [GORM: Connection](#gorm--koneksi).

## Step 3: prepare the database (Terminal 2)

PostgreSQL must already be installed and running on your computer (default port 5432).

**What to do:** in **Terminal 2**, create the user `booking` (password `booking`) and the database `booking`. These commands run as the **superuser** `postgres` (PostgreSQL's built-in admin user):

```bash
psql -U postgres -h localhost -c "CREATE USER booking WITH PASSWORD 'booking';"
```

**Expected result:**

```text
CREATE ROLE
```

```bash
psql -U postgres -h localhost -c "CREATE DATABASE booking OWNER booking;"
```

**Expected result:**

```text
CREATE DATABASE
```

Check that the new user can log in to its database:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT 1'
```

**Expected result:**

```text
 ?column? 
----------
        1
(1 row)
```

**If your result is different:**

- If it asks `Password for user postgres:`, type the password you set when you installed PostgreSQL.
- If you see `role "booking" already exists` or `database "booking" already exists`, the user or database is already there. Just continue.
- If you see this, PostgreSQL isn't running. Start it first (how to install and start it is in [PostgreSQL: Introduction](#postgresql--pengantar)):

```text
psql: error: connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused
	Is the server running on that host and accepting TCP/IP connections?
```

## Step 3: install the libraries

**What to do:** in **Terminal 1**, in the `booking` folder, install GORM, the PostgreSQL driver for GORM, and goose:

```bash
go get gorm.io/gorm@v1.31.2 gorm.io/driver/postgres@v1.6.3 github.com/pressly/goose/v3@v3.30.2
```

**Expected result:** about 20 lines of `go: added` and `go: upgraded`. The three important lines:

```text
go: added github.com/pressly/goose/v3 v3.30.2
go: added gorm.io/driver/postgres v1.6.3
go: added gorm.io/gorm v1.31.2
```

A line like `go: upgraded go 1.25.0 => 1.26.0` is also normal: the new libraries need Go 1.26, so `go.mod` is raised too.

## Step 3: the first migration

**What to do:**

1. In **Terminal 1**, make the migrations folder:

```bash
mkdir -p internal/migrations
```

2. Create a new file `internal/migrations/00001_create_events.sql`, copy all of it, then save.

```sql
-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
```

**Code that may look unfamiliar:**

- `-- +goose Up`: the commands below it run when the migration runs. `-- +goose Down` is for undoing it. In SQL, `--` starts a comment, but goose reads these two markers.
- `CREATE TABLE events ( ... )`: makes the `events` table with five columns.
- `BIGSERIAL PRIMARY KEY`: a number id that is filled in automatically: 1, 2, 3, and so on. **Primary key** = the unique marker of each row.
- `TEXT`, `TIMESTAMPTZ`, `BIGINT`, `INTEGER`: text, a time together with its time zone, a big number, a normal number.
- `NOT NULL`: this column must be filled.
- `00001_`: the order number. goose runs the files from the smallest number.

## Step 3: migrations.go

**What to do:** create a new file `internal/migrations/migrations.go`, copy all of it, then save.

```go
package migrations

import (
	"context"
	"database/sql"
	"embed"
	"log"

	"github.com/pressly/goose/v3"
	"github.com/pressly/goose/v3/lock"
)

//go:embed *.sql
var files embed.FS // all .sql files in this folder are embedded into the program

// Up runs the migrations that have not run yet, from the lowest number up.
// goose records the ones that have run in the goose_db_version table.
func Up(ctx context.Context, db *sql.DB) error {
	// PostgreSQL lock: if two servers start at the same time, only one migrates
	locker, err := lock.NewPostgresSessionLocker()
	if err != nil {
		return err
	}
	p, err := goose.NewProvider(goose.DialectPostgres, db, files, goose.WithSessionLocker(locker))
	if err != nil {
		return err
	}
	results, err := p.Up(ctx)
	for _, r := range results {
		log.Printf("migrate: %s", r) // example: OK up 00001_create_events.sql (5.1ms)
	}
	return err
}
```

**Code that may look unfamiliar:**

- `//go:embed *.sql` and `embed.FS`: put every `.sql` file in this folder inside the program. The server doesn't need the migrations folder when it runs. The `//go:embed` line must sit right above `var files`.
- `lock.NewPostgresSessionLocker()`: a lock for migrations. If two servers start at the same time, only one runs the migrations.
- `goose.NewProvider(...)`: sets goose up for PostgreSQL, with the files from `files`.
- `results, err := p.Up(ctx)`: run the migrations that have never run. `results` has one result per file.
- `log.Printf("migrate: %s", r)`: write one log line per migration. `%s` is replaced by the text of `r`.

## Step 3: the GORM repository

**What to do:**

1. Delete the in-memory storage, because PostgreSQL replaces it:

```bash
rm internal/repository/memory.go
```

2. Open `internal/repository/event.go`. At every **Where**, replace the red lines with the green lines (if there is only an **After** box, add the green lines at that place), then save.

In `internal/repository/event.go`: add 43 lines.

**Where:** the `import` block · insert after line 4

**After**

```go:add=3-5
import (
	"context"
	"errors"

	"gorm.io/gorm"

	"booking/internal/model"
```

**Where:** new struct `EventGorm`, new function `NewEventGorm`, new method `EventGorm.List`, … · insert after line 16

**After**

```go:add=3-42
	Update(ctx context.Context, e *model.Event) error
}

// EventGorm stores events in PostgreSQL through GORM
type EventGorm struct {
	db *gorm.DB
}

func NewEventGorm(db *gorm.DB) *EventGorm {
	return &EventGorm{db: db}
}

func (r *EventGorm) List(ctx context.Context) ([]model.Event, error) {
	var events []model.Event
	err := r.db.WithContext(ctx).Order("id").Find(&events).Error
	return events, err
}

func (r *EventGorm) Get(ctx context.Context, id int64) (model.Event, error) {
	var e model.Event
	err := r.db.WithContext(ctx).First(&e, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return e, model.ErrNotFound
	}
	return e, err
}

func (r *EventGorm) Create(ctx context.Context, e *model.Event) error {
	return r.db.WithContext(ctx).Create(e).Error
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

## Step 3: the GORM repository explained

**Code that may look unfamiliar:**

- `db *gorm.DB`: the database connection, made once in `main` and then shared.
- `r.db.WithContext(ctx)`: the query is cancelled too if the request is cancelled.
- `Order("id").Find(&events)`: `SELECT * FROM events ORDER BY id`, with the result put into `events`. `.Error` takes its error.
- `First(&e, id)`: find one row with that id. If there is none, the error is `gorm.ErrRecordNotFound`.
- `errors.Is(err, gorm.ErrRecordNotFound)`: we turn it into `model.ErrNotFound`, so the service doesn't need to know about GORM.
- `Create(e)`: `INSERT INTO events ...`. GORM fills `e.ID` with the id from the database.
- `Model(&model.Event{ID: e.ID}).Select("name", ...).Updates(e)`: `UPDATE events SET name=..., ... WHERE id = ...`, only for those four columns.
- `res.RowsAffected`: the number of rows that changed. `0` means the id doesn't exist.
- GORM guesses the table name from the struct name: `Event` becomes the `events` table.

More detail: [GORM: Query](#gorm--query) and [GORM: Update & Delete](#gorm--update-delete).

## Step 3: main.go (1/2)

**What to do:** open `cmd/api/main.go`. Replace the `import` part like this:

In `cmd/api/main.go`: add 4 lines, change 2 lines.

**Where:** the `import` block · lines 4–9

**Before**

```go:del=2,7
import (
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/handler"
	"booking/internal/model"
	"booking/internal/repository"
	"booking/internal/service"
```

**After**

```go:add=2-4,7-8,11
import (
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"booking/internal/handler"
	"booking/internal/migrations"
	"booking/internal/repository"
	"booking/internal/service"
```

`time` and `model` aren't used any more (the sample events are gone), so their imports are removed too. Go refuses a program that imports a package without using it.

## Step 3: main.go (2/2)

Then in the `main` function, replace the making of `repo` with code that opens the database, then save:

In `cmd/api/main.go`: add 15 lines, change 4 lines.

**Where:** function `main` · lines 15–19

**Before**

```go:del=2-4,6
func main() {
	repo := repository.NewMemory([]model.Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	})
	events := handler.NewEventHandler(service.NewEventService(repo))

	handler.JSONFieldNames()
```

**After**

```go:add=2-7,9-21
func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM: the connection pool, also used by goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // at most 20 connections to PostgreSQL at once
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
```

**Code that may look unfamiliar:**

- `os.Getenv("DATABASE_URL")`: reads an environment variable. If it is empty (`""`), use the default address `localhost:5432`.
- `gorm.Open(postgres.Open(dsn), &gorm.Config{...})`: opens the connection to PostgreSQL.
- `TranslateError: true`: PostgreSQL errors are translated into GORM errors that can be checked with `errors.Is`. Important from step 10.
- `log.Fatalf(...)`: writes a message, then stops the program. We use it when the server really can't run.
- `db.DB()`: the `*sql.DB` behind GORM, a set of connections (a pool). goose uses it too.
- `SetMaxOpenConns(20)`: at most 20 connections to PostgreSQL at the same time.
- `context.Background()`: an empty context, for work that isn't part of a request.

## Step 3: run the server (Terminal 1)

**What to do:** in **Terminal 1**, in the `booking` folder:

```bash
go mod tidy
```

**Expected result:** no text at all. Then run the server:

```bash
go run ./cmd/api
```

**Expected result:** the first line comes from goose, then Gin's text as in step 2:

```text
2026/12/30 14:13:22 migrate: OK    up 00001_create_events.sql (11.04ms)
```

```text
[GIN-debug] Listening and serving HTTP on :8080
```

`OK up 00001_create_events.sql` means the `events` table has been created.

**If your result is different:** if PostgreSQL isn't running, the server stops with this message:

```text
2026/12/30 14:13:25 /home/kamu/booking/cmd/api/main.go:23
[error] failed to initialize database, got error failed to connect to `user=booking database=booking`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
2026/12/30 14:13:25 open database: failed to connect to `user=booking database=booking`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
exit status 1
```

`connection refused` on port `5432` means there is no PostgreSQL there. Start PostgreSQL, then try again.

## Step 3: try it from Terminal 2

The database is still empty:

```bash
curl localhost:8080/events
```

```text
[]
```

Create two events:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}
```

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}'
```

```text
{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}
```

Now restart the server: **Terminal 1**, Ctrl+C, then `go run ./cmd/api` again. This time there is no `migrate` line, because migration 00001 has already run. Then in Terminal 2:

```bash
curl localhost:8080/events
```

**Expected result:**

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

The data survived the restart. The `+07:00` time appears because the time is stored together with its time zone.

## Step 3: look inside the database (Terminal 2)

Let's look straight into PostgreSQL with `psql`. The list of tables (`\dt`):

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c '\dt'
```

**Expected result:**

```text
              List of relations
 Schema |       Name       | Type  |  Owner  
--------+------------------+-------+---------
 public | events           | table | booking
 public | goose_db_version | table | booking
(2 rows)
```

`goose_db_version` is goose's own record:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id'
```

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
(2 rows)
```

Row `0` was made by goose when it created the table, row `1` is `00001_create_events.sql`. When the server starts, goose only runs files whose number isn't here yet. That's why a migration is **never changed** after it has run: a change is always written in a new file with the next number.

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT * FROM events'
```

```text
 id |      name      |       starts_at        | price  | quota 
----+----------------+------------------------+--------+-------
  1 | Konser Senja   | 2027-03-01 19:00:00+07 | 150000 |   100
  2 | Stand Up Malam | 2027-03-08 20:00:00+07 |  75000 |    50
(2 rows)
```

## Step 3: but something is still missing

The database address and the port `:8080` are still written in the code.

**Try it yourself:** while the server in Terminal 1 is still running, in **Terminal 2** go into the `booking` folder (`cd` to that folder), then run a second server. `echo "exit code: $?"` shows the **exit code**: the number a program returns when it finishes (0 = success, anything else = failure).

```bash
go run ./cmd/api; echo "exit code: $?"
```

**Expected result** (its last lines):

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
exit code: 0
```

The second server failed because port 8080 is already in use, but its exit code is **0**, the code for "success". The cause: the error from `r.Run(":8080")` is never checked. A deploy script would think the server is running.

In step 4 we move the settings into a config file, check them at startup, and check the error from `r.Run`.

**Now our API can** store events in PostgreSQL, and its table is created automatically by a migration.

## Step 4: config with Viper

In this step you will read the server and database addresses from `config.yaml`, which environment variables can override.

**Problem:** the settings are written in the code, and a server that fails to start gives no sign.

**Use:** the same code can run on a laptop, a test server, and production, with only different settings.

| New term | Meaning |
| --- | --- |
| **config** | a program's settings (port, database address) kept outside the code |
| **YAML** | a config file format: `key: value`, and indented content belongs to the key above it |
| **environment variable** (env) | a setting given from the terminal, for example `APP_SERVER_ADDR=:9090 go run ./cmd/api` |
| **Viper** | a Go library that reads config from files and env |

More detail: [Viper: Introduction](#viper--pengantar) and [Viper: Env](#viper--env).

## Step 4: install Viper and create config.yaml

**What to do:**

1. Stop the old server (Terminal 1, Ctrl+C).
2. In **Terminal 1**, in the `booking` folder, install Viper:

```bash
go get github.com/spf13/viper@v1.21.0
```

**Expected result:** a few `go: added` lines, including:

```text
go: added github.com/spf13/viper v1.21.0
```

3. Create a new file `config.yaml` in the `booking` folder (next to `go.mod`, **not** in `cmd/api`), copy its content, then save.

```yaml
server:
  addr: ":8080"
database:
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # at most 20 connections to PostgreSQL at once
```

**Code that may look unfamiliar:**

- `server:` then `addr: ":8080"` indented by two spaces: the full key is `server.addr`. In YAML the number of spaces matters; don't use Tab.
- `# ...`: a comment in YAML.
- The values in this file are only fallbacks for your own computer. On a server, env overrides them.

## Step 4: config.go (1/2)

**What to do:**

1. Make the config folder:

```bash
mkdir -p internal/config
```

2. Create a new file `internal/config/config.go`, copy all of it, then save.

```go
package config

import (
	"errors"
	"fmt"
	"strings"

	"github.com/spf13/viper"
)

// Config: all app settings in one struct.
// The mapstructure tag = the key name in config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
}

type DatabaseConfig struct {
	DSN          string `mapstructure:"dsn"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

// Load reads the config file, then APP_... env vars override the same values.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // all env vars start with APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, fmt.Errorf("invalid config:\n%w", err) // the server does not run with a wrong config
	}
	return &cfg, nil
}

// Validate checks every value. All mistakes are collected first,
// so they can be fixed all at once, not one by one.
func (c *Config) Validate() error {
	var errs []error
	check := func(ok bool, format string, args ...any) {
		if !ok {
			errs = append(errs, fmt.Errorf(format, args...))
		}
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

## Step 4: config.go (2/2)

**Code that may look unfamiliar:**

- `` `mapstructure:"server"` ``: a tag for Viper. The `server` key in YAML is put into the `Server` field.
- `viper.New()` and `v.SetConfigFile(path)`: make a config reader, and say which file to read.
- `v.SetEnvPrefix("APP")` + `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))` + `v.AutomaticEnv()`: the env `APP_SERVER_ADDR` overrides `server.addr`, `APP_DATABASE_DSN` overrides `database.dsn`.
- `v.ReadInConfig()`: reads the file. `v.Unmarshal(&cfg)`: copies its content into the `cfg` struct.
- `fmt.Errorf("read config: %w", err)`: makes a new error that wraps the old one. `%w` keeps the original error, so `errors.Is` can still recognise it.
- `check := func(ok bool, format string, args ...any) { ... }`: a small function inside a function. `args ...any` means it accepts any number of extra values, of any type.
- `errors.Join(errs...)`: joins all the mistakes into one error, one mistake per line. The result is `nil` if the list is empty.
- `(*Config, error)`: `Load` returns a pointer to the config and an error.

## Step 4: main.go (1/2)

**What to do:** open `cmd/api/main.go`. In the `import` part, remove `"os"` and add `"booking/internal/config"`:

In `cmd/api/main.go`: add 1 line, remove 1 line.

**Where:** the `import` block · line 6

**Before**

```go:del=3
	"context"
	"log"
	"os"

	"github.com/gin-gonic/gin"
```

**After**

```go
	"context"
	"log"

	"github.com/gin-gonic/gin"
```

**Where:** the `import` block · insert after line 11

**After**

```go:add=3
	"gorm.io/gorm"

	"booking/internal/config"
	"booking/internal/handler"
	"booking/internal/migrations"
```

## Step 4: main.go (2/2)

Then in the `main` function, change these three places, then save:

In `cmd/api/main.go`: add 2 lines, change 6 lines.

**Where:** function `main` · lines 19–23

**Before**

```go:del=2-4,6
func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
	})
```

**After**

```go:add=2-4,6
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
	})
```

**Where:** function `main` · line 33

**Before**

```go:del=3
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // at most 20 connections to PostgreSQL at once
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
```

**After**

```go:add=3
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
```

**Where:** function `main` · line 43

**Before**

```go:del=3
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
```

**After**

```go:add=3-5
	r := gin.Default()
	events.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // example: the port is already used by another program
	}
}
```

**Code that may look unfamiliar:**

- `cfg, err := config.Load("config.yaml")`: reads the config. The file name is relative to the folder where you run `go run`.
- `cfg.Database.DSN`: the value of `database.dsn` from YAML (or from the env `APP_DATABASE_DSN`).
- `if err := r.Run(cfg.Server.Addr); err != nil { log.Fatalf(...) }`: the error from `r.Run` is now checked. If the port is already in use, the program exits with exit code 1.

## Step 4: run the server (Terminal 1)

**What to do:** in **Terminal 1**, in the `booking` folder:

```bash
go mod tidy
```

**Expected result:** no text at all.

```bash
go run ./cmd/api
```

**Expected result:** the same Gin text as in step 3, ending with:

```text
[GIN-debug] Listening and serving HTTP on :8080
```

There is no `migrate` line, because there is no new migration yet. Check from **Terminal 2** that the data from step 3 is still there:

```bash
curl localhost:8080/events
```

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

**If your result is different:** if the server stops with

```text
2026/12/30 14:14:08 config: read config: open config.yaml: no such file or directory
exit status 1
```

`config.yaml` wasn't found. There are two causes: you ran `go run` from another folder (for example from `cmd/api`), or `config.yaml` was saved in the wrong folder. Go back to the `booking` folder and make sure `ls` shows `config.yaml`.

## Step 4: try a wrong config

**Try it yourself:** while the server in Terminal 1 runs, start a second server from **Terminal 2** (in the `booking` folder):

```bash
go run ./cmd/api
```

**Expected result** (its last lines):

```text
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
2026/12/30 14:14:08 listen: listen tcp :8080: bind: address already in use
exit status 1
```

The error is checked now: `log.Fatalf` writes `listen: ...`, and `exit status 1` means the program exited with exit code 1 (failure).

**Try it yourself, then change it back:** stop the server in Terminal 1 (Ctrl+C). In `config.yaml`, change `addr: ":8080"` to `addr: ""`, save, then run it with an env that is also wrong:

```bash
APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Expected result:**

```text
2026/12/30 14:14:10 config: invalid config:
server.addr is required
database.max_open_conns must be at least 1 (got 0)
exit status 1
```

Both mistakes appear together, and the server refuses to run. **Change** `addr: ":8080"` back in `config.yaml` and save.

## Step 4: the port from env

**Try it yourself:** in **Terminal 1**, run the server on port 9090 without changing any file:

```bash
APP_SERVER_ADDR=:9090 go run ./cmd/api
```

**Expected result** (its last line):

```text
[GIN-debug] Listening and serving HTTP on :9090
```

In **Terminal 2**, port 9090 answers and port 8080 doesn't:

```bash
curl localhost:9090/events/1
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}
```

```bash
curl localhost:8080/events/1
```

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

The env only applies to that one command. Stop the server (Ctrl+C), then run it again normally: `go run ./cmd/api`. The server is back on port 8080.

## Step 4: but something is still missing

Our API is tidy now, but it can't yet do its main job. Try to book a ticket from **Terminal 2**:

```bash
curl -i -X POST localhost:8080/events/1/bookings
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 07:14:08 GMT
Content-Length: 18

404 page not found
```

`404 page not found` (plain text, not our JSON) is Gin's built-in answer when there is no such route. In step 5 we make the first booking.

**Now our API can** read its settings from `config.yaml` and env, and refuses to run if the config is wrong.

## Step 5: the first booking

In this step you will build `POST /events/:id/bookings`: booking several tickets for one event.

**Problem:** events exist, but nobody can book yet.

**Use:** this is the heart of a booking system. We start with the easiest way to think about it: read the tickets left, check, then save.

| New term | Meaning |
| --- | --- |
| **booking** | one order: for which event, how many tickets |
| **sold** | a new event column: the number of tickets already sold |
| **foreign key** | a column that must point to a row that really exists in another table |
| **409 Conflict** | an HTTP status: the request is fine, but it clashes with the current state of the data (tickets are gone) |

Files created and changed in this step:

| File | What happens |
| --- | --- |
| `internal/migrations/00002_create_bookings.sql` | new |
| `internal/model/booking.go` | new |
| `internal/repository/booking.go` | new |
| `internal/service/booking.go` | new |
| `internal/handler/booking.go` | new |
| `internal/model/event.go` | changed: the `Sold` field |
| `internal/repository/event.go` | changed: the `SetSold` method |
| `internal/handler/response.go` | changed: the `ErrSoldOut` error |
| `cmd/api/main.go` | changed: wires up bookings |

## Step 5: migration 00002

**What to do:** create a new file `internal/migrations/00002_create_bookings.sql`, copy all of it, then save.

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0;

CREATE TABLE bookings (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT      NOT NULL REFERENCES events (id),
    quantity   INTEGER     NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE bookings;
ALTER TABLE events DROP COLUMN sold;
```

**Code that may look unfamiliar:**

- `ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0`: adds the `sold` column to a table that already exists. Old events automatically get `sold` = 0.
- `REFERENCES events (id)`: a **foreign key**. A booking can only point to an event that really exists.
- `DEFAULT now()`: if it isn't filled, `created_at` gets the current time.
- `-- +goose Down` undoes it in reverse order: drop the table first, then the column.

Remember: migration 00001 is **not changed**. A table change is always written in a new file.

## Step 5: model

**What to do:**

1. Create a new file `internal/model/booking.go`, copy all of it, then save.

```go
package model

import (
	"errors"
	"time"
)

// Booking: one ticket booking for one event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // number of tickets in this booking
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: what the client sends when booking
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
```

2. Open `internal/model/event.go`. Add the green line to the `Event` struct, then save:

In `internal/model/event.go`: add 1 line.

**Where:** struct `Event` · insert after line 14

**After**

```go:add=3
	Price    int64     `json:"price"` // price of one ticket, in rupiah
	Quota    int       `json:"quota"` // number of tickets for sale
	Sold     int       `json:"sold"`  // number of tickets already booked
}
```

**Code that may look unfamiliar:**

- `` binding:"required,gt=0,lte=10" ``: the number of tickets must be filled, more than 0, at most 10 per order.
- `ErrSoldOut`: a new error for "not enough tickets". The handler turns it into 409.
- `Sold int` with the tag `json:"sold"`: GORM fills it from the `sold` column, and the event JSON now shows `"sold"`.

## Step 5: repository (1/2)

**What to do:** create a new file `internal/repository/booking.go`, copy all of it, then save.

```go
package repository

import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
)

// BookingRepository: stores ticket bookings
type BookingRepository interface {
	Create(ctx context.Context, b *model.Booking) error
}

// BookingGorm stores bookings in PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Create(ctx context.Context, b *model.Booking) error {
	return r.db.WithContext(ctx).Create(b).Error
}
```

**Code that may look unfamiliar:**

- The pattern is the same as `EventGorm` in step 3: a `BookingRepository` interface, a `BookingGorm` struct that holds a `*gorm.DB`, and a `NewBookingGorm` constructor.
- `r.db.WithContext(ctx).Create(b).Error`: `INSERT INTO bookings ...`. GORM fills `b.ID` and `b.CreatedAt`. The table is `bookings`, guessed from the struct name `Booking`.

## Step 5: repository (2/2)

**What to do:** open `internal/repository/event.go`. At every **Where**, add the green lines, then save.

In `internal/repository/event.go`: add 6 lines.

**Where:** interface `EventRepository` · insert after line 18

**After**

```go:add=3
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
	SetSold(ctx context.Context, id int64, sold int) error
}
```

**Where:** new method `EventGorm.SetSold` · insert after line 59

**After**

```go:add=3-7
	return nil
}

// SetSold writes the new number of tickets sold
func (r *EventGorm) SetSold(ctx context.Context, id int64, sold int) error {
	return r.db.WithContext(ctx).Model(&model.Event{ID: id}).Update("sold", sold).Error
}
```

**Code that may look unfamiliar:**

- `SetSold` is added twice: in the `EventRepository` interface (the list of abilities) and as an `EventGorm` method (its body). With only one of them, the program doesn't compile.
- `Model(&model.Event{ID: id}).Update("sold", sold)`: `UPDATE events SET sold = ... WHERE id = ...`, only one column.

## Step 5: the Book service

**What to do:** create a new file `internal/service/booking.go`, copy all of it, then save.

```go
package service

import (
	"context"

	"booking/internal/model"
	"booking/internal/repository"
)

// BookingService: rules for booking tickets
type BookingService struct {
	events   repository.EventRepository
	bookings repository.BookingRepository
}

func NewBookingService(events repository.EventRepository, bookings repository.BookingRepository) *BookingService {
	return &BookingService{events: events, bookings: bookings}
}

// Book: the simplest version. Read the tickets left, check, then save.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. read the event: what the quota is and how many are sold
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. check: are there enough left?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. save the booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. write the new sold count
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
```

Four sensible steps:

| No | Step | Command to the database |
| --- | --- | --- |
| 1 | read the event | `SELECT * FROM events WHERE id = 3` |
| 2 | check the tickets left in Go | (none, it's computed in Go) |
| 3 | save the booking | `INSERT INTO bookings ...` |
| 4 | write the new `sold` | `UPDATE events SET sold = 8 WHERE id = 3` |

**Code that may look unfamiliar:**

- `BookingService` holds **two** repositories: events (to read and write `sold`) and bookings (to save the order).
- `return model.Booking{}, err`: if it fails, return an empty booking with its error, then stop. This "check `err`, then return" pattern shows up in almost every function.
- `e.Sold+in.Quantity > e.Quota`: tickets sold plus this order is more than the quota, so there aren't enough.

## Step 5: handler

**What to do:**

1. Create a new file `internal/handler/booking.go`, copy all of it, then save.

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type BookingHandler struct {
	svc *service.BookingService
}

func NewBookingHandler(svc *service.BookingService) *BookingHandler {
	return &BookingHandler{svc: svc}
}

func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
}

func (h *BookingHandler) book(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	var in model.BookingInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	b, err := h.svc.Book(c.Request.Context(), eventID, in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, b)
}
```

2. Open `internal/handler/response.go`. In the `fail` function, add the green lines, then save:

In `internal/handler/response.go`: add 2 lines.

**Where:** function `fail` · insert after line 56

**After**

```go:add=3-4
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
	default:
		log.Printf("error: %v", err) // details are only for the log, the client gets a generic message
```

**Code that may look unfamiliar:**

- `r.POST("/events/:id/bookings", h.book)`: here `:id` is the **event** id. `parseID` reads it, just like in the event handler.
- `c.JSON(http.StatusCreated, b)`: answer 201 with the new booking.
- `case errors.Is(err, model.ErrSoldOut)`: the sold-out error is answered with `409` and the code `sold_out`.

## Step 5: main.go

**What to do:** open `cmd/api/main.go`. In the `main` function, replace the red line with the green lines, then save:

In `cmd/api/main.go`: add 3 lines, change 1 line.

**Where:** function `main` · lines 38–42

**Before**

```go:del=3
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // example: the port is already used by another program
```

**After**

```go:add=3-5,10
	}

	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(eventRepo, repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	if err := r.Run(cfg.Server.Addr); err != nil {
		log.Fatalf("listen: %v", err) // example: the port is already used by another program
```

**Code that may look unfamiliar:**

- `eventRepo := repository.NewEventGorm(db)`: the event repository is now kept in a variable, because **two** services use it.
- `bookings.Register(r)`: registers the booking route on the same router.

## Step 5: run the server (Terminal 1)

**What to do:** in **Terminal 1**, stop the old server (Ctrl+C), then from the `booking` folder:

```bash
go run ./cmd/api
```

**Expected result:** the first line from goose, then Gin's text with the new route:

```text
2026/12/30 14:14:48 migrate: OK    up 00002_create_bookings.sql (12.32ms)
```

```text
[GIN-debug] POST   /events/:id/bookings      --> booking/internal/handler.(*BookingHandler).book-fm (3 handlers)
```

```text
[GIN-debug] Listening and serving HTTP on :8080
```

Migration 00002 runs by itself at startup. You don't need to run any SQL.

## Step 5: try it from Terminal 2 (1/2)

Create the event "Promo Kilat" with a quota of 10:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10}'
```

**Expected result:**

```text
{"id":3,"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

This event got `"id":3`. All the next commands use the number 3 in the URL. If your id is different (for example because you made extra events), replace 3 with your id.

Book 8 tickets:

```bash
curl -i -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":8}'
```

**Expected result:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:14:48 GMT
Content-Length: 85

{"id":1,"event_id":3,"quantity":8,"created_at":"2026-12-30T14:14:48.893730173+07:00"}
```

Book 3 more. Only 2 are left, so it must be rejected:

```bash
curl -i -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":3}'
```

**Expected result:**

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:14:48 GMT
Content-Length: 65

{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

**If your result is different:** if the answer is `404 page not found`, your server is still running the step 4 code. Ctrl+C in Terminal 1, then `go run ./cmd/api` again.

## Step 5: try it from Terminal 2 (2/2)

Book 2 (exactly what's left), then 1 (already gone):

```bash
curl -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":2}'
```

```text
{"id":2,"event_id":3,"quantity":2,"created_at":"2026-12-30T14:14:48.936007087+07:00"}
```

```bash
curl -X POST localhost:8080/events/3/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

```bash
curl localhost:8080/events/3
```

```text
{"id":3,"name":"Promo Kilat","starts_at":"2027-04-10T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

`"sold":10`: 8 + 2 = 10, the same as the quota. Then wrong input, on event 2:

```bash
curl -X POST localhost:8080/events/2/bookings -H 'Content-Type: application/json' -d '{"quantity":0}'
```

```text
{"error":{"code":"validation_failed","fields":{"quantity":"required"},"message":"input is not valid"}}
```

```bash
curl -X POST localhost:8080/events/2/bookings -H 'Content-Type: application/json' -d '{"quantity":49}'
```

```text
{"error":{"code":"validation_failed","fields":{"quantity":"lte=10"},"message":"input is not valid"}}
```

```bash
curl -X POST localhost:8080/events/9/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | Why |
| --- | --- | --- |
| 8, then 2 tickets | 201 | still enough |
| 3, then 1 ticket | 409 | not enough left |
| `{"quantity":0}` | 400 | to the validator, 0 is the same as "not filled", so `required` |
| `{"quantity":49}` | 400 | more than 10 |
| event 9 | 404 | the event doesn't exist |

## Step 5: but something is still missing

In the real world, buyers don't come one at a time.

**Try it yourself** in **Terminal 2**. Create the event "Flash Sale" with a quota of 10 (its id is 4):

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale","starts_at":"2027-05-01T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":4,"name":"Flash Sale","starts_at":"2027-05-01T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

Then send **100 requests at the same time**, each booking 1 ticket. Copy all four lines at once:

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Expected result:**

```text
    100 201
```

- `for i in $(seq 100)`: repeat 100 times. The `&` at the end of curl runs it in the background, so a hundred curls run at once. `wait` waits until they are all done.
- `-s -o /dev/null -w '%{http_code}\n'`: don't show the body, only the status code. `sort | uniq -c` counts how many times each code appears.

**A hundred requests got `201`.** Check the database:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 4'
```

```text
 bookings | tickets 
----------+---------
      100 |     100
(1 row)
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT quota, sold FROM events WHERE id = 4'
```

```text
 quota | sold 
-------+------
    10 |    3
(1 row)
```

There are 100 bookings for an event with only 10 seats, and `sold` is only `3`. Your `sold` number may be different (2, 5, 11, ...), because it depends on the order of the requests. One thing is certain: it's far from right. This is called a **race condition**. If this were a real concert, 90 people would turn up with no seat.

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

The problem is the **gap between reading and writing**. During that gap, another request can read the same number. A **goroutine** is a function that runs at the same time as other functions; Gin makes one goroutine for every request.

## Step 5: the gap on a timeline

The animation as a table. Each row is one moment, from top to bottom:

| Moment | Request A | Request B | `sold` in the table |
| --- | --- | --- | --- |
| 1 | read the event: `sold` 9 | | 9 |
| 2 | | read the event: `sold` 9 | 9 |
| 3 | check: 9 + 1 ≤ 10, passes | check: 9 + 1 ≤ 10, passes | 9 |
| 4 | `INSERT` booking | `INSERT` booking | 9 |
| 5 | `UPDATE ... sold = 10` | | 10 |
| 6 | | `UPDATE ... sold = 10` | 10 |

At moment 6, B writes a number it computed from what it read at moment 2. A's write at moment 5 is overwritten. That's why 100 bookings only raise `sold` a little: almost every write overwrites another.

In step 6 we close that gap with a **transaction** and a **row lock**.

**Now our API can** take ticket orders, as long as buyers come one at a time.

## Step 6: a transaction and SELECT ... FOR UPDATE

In this step you will make read, check, and write one unit that no other request can slip into.

**Problem:** 100 requests at the same time get 100 bookings for 10 seats.

**Use:** two tools from PostgreSQL:

- **Transaction** (`BEGIN ... COMMIT`): several commands count as one. If one fails, they are all cancelled (**ROLLBACK**).
- **`SELECT ... FOR UPDATE`**: reads a row while **locking** it. Another transaction that wants to lock the same row has to wait until we COMMIT or ROLLBACK.

Files changed: `internal/repository/booking.go`, `internal/repository/event.go`, `internal/service/booking.go`, `cmd/api/main.go`. No new files.

More detail: [PostgreSQL: Transaction & Lock](#postgresql--transaction-lock) and [GORM: Transaction](#gorm--transaction).

## Step 6: what a transaction is

Three commands control a transaction:

| Command | Meaning |
| --- | --- |
| `BEGIN` | start a transaction; the commands after it aren't visible to others yet |
| `COMMIT` | save everything at once; now everyone can see it |
| `ROLLBACK` | cancel everything, as if it never happened |

An example for booking: the booking `INSERT` succeeds, but the sold `UPDATE` fails. Without a transaction, the booking stays saved and `sold` doesn't go up. With a transaction, both are cancelled together. There is no half-done state.

A transaction alone isn't enough for the race condition: two transactions can still read `sold` 9 at the same time. That's why we also need a **lock**.

## Step 6: the idea, a queue on the event row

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

Like a queue at a single checkout: whoever holds the event row, the others wait behind them. The gap between reading and writing is now closed.

## Step 6: Book in the repository

Because a transaction is a database matter, `Book` moves to the repository.

**What to do:** open `internal/repository/booking.go`. At every **Where**, replace the red lines with the green lines (an **After** box alone = add the green lines), then save.

In `internal/repository/booking.go`: add 28 lines, change 3 lines.

**Where:** the `import` block · lines 5–6

**After**

```go:add=3,6
import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**Where:** interface `BookingRepository` · line 13

**Before**

```go:del=3
// BookingRepository: stores ticket bookings
type BookingRepository interface {
	Create(ctx context.Context, b *model.Booking) error
}
```

**After**

```go:add=3-4
// BookingRepository: stores ticket bookings
type BookingRepository interface {
	// Book books qty tickets for one event: checks the tickets left and saves, in one transaction
	Book(ctx context.Context, eventID int64, qty int) (model.Booking, error)
}
```

**Where:** method `BookingGorm.Create` and method `BookingGorm.Book` · lines 25–26

**Before**

```go:del=3-4
}

func (r *BookingGorm) Create(ctx context.Context, b *model.Booking) error {
	return r.db.WithContext(ctx).Create(b).Error
}
```

**After**

```go:add=3-29
}

// Book: every step inside ONE transaction, and the event row is locked first.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: lock this event row.
		// Other requests for the same event wait here until our transaction finishes.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. check: are there enough left? (sold is surely the latest, because we locked the row)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. save the booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. write the new sold count
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, lock released
	})
	return b, err
}
```

## Step 6: Book explained

**Code that may look unfamiliar:**

- `r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error { ... })`: GORM opens a transaction (`BEGIN`), then runs our function. The function returns `nil` = `COMMIT`, returns an error = `ROLLBACK`.
- `tx`: the connection **inside** the transaction. Every command inside the function must use `tx`, not `r.db`. A command through `r.db` runs outside the transaction and isn't covered by the lock.
- `var b model.Booking` is written outside the function, then filled inside it (`b = ...`, without `:=`). A function inside a function can change variables outside it; that way the booking can be returned after the transaction ends.
- `tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID)`: `SELECT * FROM events WHERE id = ... FOR UPDATE`. `clause` is GORM's package for adding parts of SQL.
- `errors.Is(err, gorm.ErrRecordNotFound)`: the event doesn't exist, return `model.ErrNotFound`.
- `return model.ErrSoldOut`: returns an error, so the transaction is rolled back, and the same error reaches the service and the handler (409).
- `tx.Model(&e).Update("sold", e.Sold+qty)`: `UPDATE events SET sold = ... WHERE id = ...`.

More detail: [GORM: Transaction](#gorm--transaction) and [GORM: Clause](#gorm--clause).

## Step 6: event.go and the service

**What to do:**

1. Open `internal/repository/event.go`. `SetSold` isn't used any more (sold is written inside the transaction). Remove the red lines at both **Where** lines, then save:

In `internal/repository/event.go`: remove 6 lines.

**Where:** interface `EventRepository` · line 19

**Before**

```go:del=3
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
	SetSold(ctx context.Context, id int64, sold int) error
}
```

**After**

```go
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
```

**Where:** method `EventGorm.SetSold` (removed) · lines 61–65

**Before**

```go:del=3-7
	return nil
}

// SetSold writes the new number of tickets sold
func (r *EventGorm) SetSold(ctx context.Context, id int64, sold int) error {
	return r.db.WithContext(ctx).Model(&model.Event{ID: id}).Update("sold", sold).Error
}
```

**After**

```go
	return nil
}
```

2. Open `internal/service/booking.go`. Replace the red lines with the green lines, then save:

In `internal/service/booking.go`: change 4 lines, remove 19 lines.

**Where:** struct `BookingService`, function `NewBookingService`, method `BookingService.Book` · lines 12–40

**Before**

```go:del=3,7-8,11,13-31
// BookingService: rules for booking tickets
type BookingService struct {
	events   repository.EventRepository
	bookings repository.BookingRepository
}

func NewBookingService(events repository.EventRepository, bookings repository.BookingRepository) *BookingService {
	return &BookingService{events: events, bookings: bookings}
}

// Book: the simplest version. Read the tickets left, check, then save.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. read the event: what the quota is and how many are sold
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. check: are there enough left?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. save the booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. write the new sold count
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
```

**After**

```go:add=6-7,10,12
// BookingService: rules for booking tickets
type BookingService struct {
	bookings repository.BookingRepository
}

func NewBookingService(bookings repository.BookingRepository) *BookingService {
	return &BookingService{bookings: bookings}
}

// Book: the check and the save now happen in the repository, inside one transaction
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	return s.bookings.Book(ctx, eventID, in.Quantity)
}
```

**Code that may look unfamiliar:**

- The service now only holds a `BookingRepository`, and `Book` is a single line: it passes the order on to the repository. Checking and saving must happen inside the same transaction, and the transaction lives in the repository.
- `in.Quantity`: the field from the JSON input, passed on as `qty`.

## Step 6: main.go

**What to do:** open `cmd/api/main.go`. `NewBookingService` now takes only one repository. Replace the red line with the green line, then save:

In `cmd/api/main.go`: change 1 line.

**Where:** function `main` · line 40

**Before**

```go:del=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(eventRepo, repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
```

**After**

```go:add=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(repository.NewBookingGorm(db)))

	handler.JSONFieldNames()
```

**Code that may look unfamiliar:** `eventRepo` is still used by `NewEventService` on the line above, so the variable stays.

## Step 6: run the server (Terminal 1)

**What to do:** in **Terminal 1**, Ctrl+C, then:

```bash
go run ./cmd/api
```

**Expected result:** Gin's text as in step 5, ending with `Listening and serving HTTP on :8080`. There is no `migrate` line, because there is no new migration.

**If your result is different:** if you see

```text
# booking/cmd/api
cmd/api/main.go:40:77: too many arguments in call to service.NewBookingService
	have (*repository.EventGorm, *repository.BookingGorm)
	want (repository.BookingRepository)
```

you forgot to change `main.go`. `cmd/api/main.go:40:77` means the file `cmd/api/main.go`, line 40, column 77. `have` is what you passed (two repositories), `want` is what the function asks for (one). Go back to the slide **Step 6: main.go**.

## Step 6: try it from Terminal 2 (1/2)

The same experiment as in step 5, on a new event:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":5,"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/5/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Expected result:**

```text
     10 201
     90 409
```

Exactly 10 succeed, 90 get `409 sold_out`. Check the database and the event:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 5'
```

```text
 bookings | tickets 
----------+---------
       10 |      10
(1 row)
```

```bash
curl localhost:8080/events/5
```

```text
{"id":5,"name":"Flash Sale 2","starts_at":"2027-05-02T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

10 bookings, 10 tickets, `"sold":10`. No more tickets are sold beyond the quota. This result must be **exactly the same** on your computer.

## Step 6: try it from Terminal 2 (2/2)

**Try it yourself:** let's prove that the second request really **waits**. You need a third terminal.

1. Open **Terminal 3**, then start psql:

```bash
psql "postgres://booking:booking@localhost:5432/booking"
```

2. In Terminal 3 (the prompt is now `booking=>`), type these two commands. Don't type COMMIT yet:

```sql
BEGIN;
SELECT id, quota, sold FROM events WHERE id = 1 FOR UPDATE;
```

**Expected result:**

```text
BEGIN
 id | quota | sold 
----+-------+------
  1 |   100 |    0
(1 row)
```

3. In **Terminal 2**, book a ticket for the same event:

```bash
curl -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"quantity":2}'
```

**Expected result:** **no answer**, curl stays silent. The request is waiting for the lock that Terminal 3 holds.

4. In **Terminal 3**, type `COMMIT;`. Terminal 3 answers `COMMIT`, and right away curl in Terminal 2 answers:

```text
{"id":113,"event_id":1,"quantity":2,"created_at":"2026-12-30T14:14:58.4302219+07:00"}
```

Your `"id"` number may differ. In **Terminal 1** there is a note from GORM that the query was slow (about 4 seconds, for as long as you didn't COMMIT):

```text
2026/12/30 14:14:58 /home/kamu/booking/internal/repository/booking.go:35 SLOW SQL >= 200ms
[3999.163ms] [rows:1] SELECT * FROM "events" WHERE "events"."id" = 1 ORDER BY "events"."id" LIMIT 1 FOR UPDATE
[GIN] 2026/12/30 - 14:14:58 | 201 |       4s |             ::1 | POST     "/events/1/bookings"
```

Type `\q` in Terminal 3 to leave psql.

## Step 6: what happens in PostgreSQL

**Just read:** this is the PostgreSQL log for one booking (it needs the setting `log_statement = all` on the PostgreSQL server). The order is exactly like our code:

```text
statement: begin
execute stmtcache_9253aa6ff2114beac2aef03a914e849fa894dc1efc929708: SELECT * FROM "events" WHERE "events"."id" = $1 ORDER BY "events"."id" LIMIT $2 FOR UPDATE
execute stmtcache_325bb9451c5a6bb359c378f5ccaf48dead7d1ed43465e1f0: INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
execute stmtcache_7e1c5640312862e020ef600af32d60f835a9eb87d0250568: UPDATE "events" SET "sold"=$1 WHERE "id" = $2
statement: commit
```

- `begin` and `commit` are sent by `Transaction`.
- `$1`, `$2`: places for values sent separately from the SQL (the event id, the number of tickets).
- `execute stmtcache_...` is how the Go driver sends a prepared query. What matters is the query behind it.

## Step 6: but something is still missing

This code is **already correct**. What's missing is speed: the lock is held from `SELECT ... FOR UPDATE` until `COMMIT`, that's **four commands**, and every command is one round trip between the app and the database. During that time, every buyer of the same event waits, like the curl just now.

**Just read:** in production, the app and the database are usually on different machines, and every round trip takes time. We measured it with `pgbench` (PostgreSQL's built-in benchmark tool): 20 clients book the same event for 8 seconds, through a proxy that adds a 0.5 ms delay in each direction, like a network:

| Approach | Transactions per second | Average time |
| --- | --- | --- |
| `SELECT ... FOR UPDATE` then `UPDATE` | 87 | 230 ms |

In step 7 we try an approach with fewer round trips, then compare them.

**Now our API can** sell tickets without going over the quota, even when 100 buyers book in the same second.

## Step 7: one UPDATE that checks and adds

In this step you will merge "check the tickets left" and "add to sold" into one SQL command.

**Problem:** the row lock is held for four round trips to the database.

**Use:** PostgreSQL can check a condition and change a row in **one command**:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 4 AND sold + 1 <= quota;
```

If there are enough tickets, the row changes (1 row). If not, no row changes (0 rows). There is no more "read first in Go" step.

| New term | Meaning |
| --- | --- |
| **atomic** | happens completely, or not at all; nothing can slip in halfway |
| **RowsAffected** | the number of rows changed by one `UPDATE` command |

File changed: only `internal/repository/booking.go`.

## Step 7: the idea, why one command is safe

```anim
{
  "title": "Conditional UPDATE waits, then checks again",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "event row", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ua", "label": "UPDATE: 1 row"},
    {"from": "b", "to": "db", "id": "ub", "label": "UPDATE: wait"},
    {"from": "a", "to": "db", "id": "ca", "label": "COMMIT, sold 10"},
    {"from": "db", "to": "db", "id": "re", "label": "recheck WHERE"},
    {"from": "db", "to": "b", "id": "zb", "label": "0 rows", "dashed": true}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ua"], "token": {"edge": "ua", "label": "A"}, "text": "A runs the conditional UPDATE. The condition holds (9 + 1 ≤ 10), the row changes, and PostgreSQL locks it until A is done."},
    {"nodes": ["b", "db"], "edges": ["ub"], "token": {"edge": "ub", "label": "B"}, "text": "B runs the same UPDATE on the same row. A has that row locked, so B waits."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A COMMITs. The row now holds sold = 10, and the lock is released."},
    {"nodes": ["db"], "edges": ["re"], "text": "Before changing it, PostgreSQL checks B's WHERE again against the latest row: 10 + 1 ≤ 10 is false."},
    {"nodes": ["db", "b"], "edges": ["zb"], "token": {"edge": "zb", "label": "0"}, "text": "B's UPDATE changes 0 rows. Our code sees RowsAffected = 0 and answers 409 sold_out."}
  ]
}
```

The difference from step 5: there, what was checked was the **old** number Go had read. Here, what is checked is the **newest** number in the table, at the moment the row is really changed.

## Step 7: try it in psql first

**Try it yourself, then change it back.** The step 6 server is still running in Terminal 1. In **Terminal 2**, create the event "Kursi Terakhir" with a quota of 10, then book 9 tickets:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Kursi Terakhir","starts_at":"2027-05-05T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":6,"name":"Kursi Terakhir","starts_at":"2027-05-05T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
curl -X POST localhost:8080/events/6/bookings -H 'Content-Type: application/json' -d '{"quantity":9}'
```

```text
{"id":114,"event_id":6,"quantity":9,"created_at":"2026-12-30T14:15:26.561513254+07:00"}
```

Now run the conditional `UPDATE` **twice**, straight in PostgreSQL:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota'
```

```text
UPDATE 1
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota'
```

```text
UPDATE 0
```

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT id, quota, sold FROM events WHERE id = 6'
```

```text
 id | quota | sold 
----+-------+------
  6 |    10 |   10
(1 row)
```

- First `UPDATE 1`: one row changed, the last seat is "sold".
- Second, the exact same command: `UPDATE 0`. The condition `10 + 1 <= 10` is false, so nothing changes. This `1` or `0` is what Go will read later through `RowsAffected`.

**Change** `sold` back to 9, because psql didn't make a booking:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'UPDATE events SET sold = 9 WHERE id = 6'
```

```text
UPDATE 1
```

## Step 7: the new Book

**What to do:** open `internal/repository/booking.go`. At both **Where** lines, replace the red lines with the green lines, then save.

In `internal/repository/booking.go`: add 13 lines, change 11 lines, remove 10 lines.

**Where:** the `import` block · lines 5–8

**Before**

```go:del=3,6
import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**After**

```go
import (
	"context"

	"gorm.io/gorm"

	"booking/internal/model"
```

**Where:** method `BookingGorm.Book` and new method `BookingGorm.whyNot` · lines 28–55

**Before**

```go:del=3,7-12,14-15,17-21,23-27
}

// Book: every step inside ONE transaction, and the event row is locked first.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: lock this event row.
		// Other requests for the same event wait here until our transaction finishes.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. check: are there enough left? (sold is surely the latest, because we locked the row)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. save the booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. write the new sold count
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, lock released
	})
	return b, err
}
```

**After**

```go:add=3,7-13,15-16,18,20,24-35
}

// Book: one UPDATE that checks and adds at once, then saves the booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		// PostgreSQL checks and adds in one command, so there is no gap in between.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // no row changed: the event does not exist, or not enough tickets
			return r.whyNot(tx, eventID)
		}
		// 2. save the booking; if it fails, the UPDATE above is undone too (ROLLBACK)
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
	})
	return b, err
}

// whyNot tells apart "event not found" (404) and "sold out" (409)
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64) error {
	var n int64
	if err := tx.Model(&model.Event{}).Where("id = ?", eventID).Count(&n).Error; err != nil {
		return err
	}
	if n == 0 {
		return model.ErrNotFound
	}
	return model.ErrSoldOut
}
```

## Step 7: the new Book explained

**Code that may look unfamiliar:**

- `tx.Model(&model.Event{}).Where("id = ? AND sold + ? <= quota", eventID, qty)`: each `?` is replaced by the next value, in order: `eventID`, then `qty`. GORM sends the values separately from the SQL, so it's safe from SQL injection.
- `Update("sold", gorm.Expr("sold + ?", qty))`: `gorm.Expr` means "this is an SQL formula, not a number". The result is `SET sold = sold + 1`, computed by PostgreSQL from the newest number in the table.
- `res := ...` then `res.Error` and `res.RowsAffected`: the result of the command. `RowsAffected == 0` means no row changed.
- `r.whyNot(tx, eventID)`: nothing changed, but why? `Count(&n)` counts the events with that id. `0` = the event doesn't exist (404), otherwise = the tickets are gone (409).
- Still inside `Transaction`: if the booking `INSERT` fails, the sold `UPDATE` is cancelled too.
- The `errors` and `clause` imports are removed, because they aren't used any more.

## Step 7: run and try it (1/2)

**What to do:** in **Terminal 1**, Ctrl+C, then `go run ./cmd/api`. **Expected result:** ends with `Listening and serving HTTP on :8080`, with no `migrate` line.

In **Terminal 2**, the 100-request experiment on a new event:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10}'
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":0}
```

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/7/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

**Expected result:**

```text
     10 201
     90 409
```

```bash
curl localhost:8080/events/7
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":10}
```

Just as correct as step 6. An event that doesn't exist is still answered with 404, thanks to `whyNot`:

```bash
curl -X POST localhost:8080/events/99/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

## Step 7: run and try it (2/2)

**Try it yourself** with three terminals, like in step 6. Event 6 ("Kursi Terakhir") now has `sold` 9.

1. **Terminal 3:** `psql "postgres://booking:booking@localhost:5432/booking"`, then type (don't COMMIT yet):

```sql
BEGIN;
UPDATE events SET sold = sold + 1 WHERE id = 6 AND sold + 1 <= quota;
```

**Expected result:**

```text
BEGIN
UPDATE 1
```

2. **Terminal 2:** book 1 ticket for event 6. curl will stay **silent**, waiting for the row lock:

```bash
curl -X POST localhost:8080/events/6/bookings -H 'Content-Type: application/json' -d '{"quantity":1}'
```

3. **Terminal 3:** type `COMMIT;`. Right away curl in Terminal 2 answers:

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

When the API's `UPDATE` is finally allowed to run, `sold` is already 10. PostgreSQL checks the condition again, 0 rows change, and the API answers `409`. Check in Terminal 2:

```bash
psql "postgres://booking:booking@localhost:5432/booking" -c 'SELECT count(*) AS bookings, sum(quantity) AS tickets FROM bookings WHERE event_id = 6'
```

```text
 bookings | tickets 
----------+---------
        1 |       9
(1 row)
```

Still one booking of 9 tickets. The request that lost saved nothing. Type `\q` in Terminal 3.

## Step 7: compared with step 6

**Just read:** a comparison with `pgbench` (20 clients, 8 seconds, the same event):

| Approach | Direct: transactions/s | With 0.5 ms delay: transactions/s | With delay: average |
| --- | --- | --- | --- |
| `FOR UPDATE` (step 6) | 282 | 87 | 230 ms |
| Conditional `UPDATE` (step 7) | 315 | 117 | 170 ms |

On the same computer the difference is small (282 and 315). Once there is network delay, the conditional `UPDATE` serves about 35% more orders, because the lock is held for a shorter time: from `UPDATE` to `COMMIT` there are two commands, not four. This is the PostgreSQL log for one booking:

```text
statement: begin
execute stmtcache_3b922c988bcd9d98c3ed98463403e5498720f07ca4c0a5b3: UPDATE "events" SET "sold"=sold + $1 WHERE id = $2 AND sold + $3 <= quota
execute stmtcache_325bb9451c5a6bb359c378f5ccaf48dead7d1ed43465e1f0: INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
statement: commit
```

## Step 7: but something is still missing

Booking is safe now. Let's look at the admin side.

**Try it yourself** in **Terminal 2**. Two admins open event 1 at the same time, and both read the price 150000:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2}
```

Admin A raises the price to 175000:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":0}
```

Admin B changes the name, with the old price they read earlier:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100}'
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":0}
```

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2}
```

- Admin A's price increase is **gone without a trace**. Admin B doesn't know the data they sent was out of date. This is called a **lost update**.
- Notice also `"sold":0` in the `PUT` answers, while `sold` = 2 in the database (see the `GET`). `PUT` returns the data that was sent, not what's in the table. Step 8 fixes this too.

We can't use `FOR UPDATE` here: an admin reads the data, then thinks for a few minutes before saving. A database lock must not be held that long.

**Now our API can** sell tickets safely and faster, with one conditional `UPDATE`.

## Step 8: a version column for editing events

In this step you will reject changes made from data that is already out of date.

**Problem:** two admins edit an event at the same time, and the first change is lost.

**Use:** every event has a `version` number. The client sends the version it read. The server only saves if the version is still the same, then raises it. If it has changed, the server answers **409** and the client must read again. This is called **optimistic locking**: no lock is held, we only check when saving.

| Approach | When it checks | Good for |
| --- | --- | --- |
| `FOR UPDATE` (step 6) | before reading: others wait | quick changes, within one request |
| `version` (this step) | when saving: the loser is rejected | people read, think for a long time, then save |

New file: `internal/migrations/00003_add_event_version.sql`. Files changed: `internal/model/event.go`, `internal/repository/event.go`, `internal/service/event.go`, `internal/handler/event.go`, `internal/handler/response.go`.

## Step 8: the idea

```anim
{
  "title": "Two admins, one version",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "admin A"},
    {"id": "db", "label": "event 1", "sub": "version 1"},
    {"id": "b", "label": "admin B"}
  ],
  "edges": [
    {"from": "db", "to": "a", "id": "ra", "label": "read: version 1", "dashed": true},
    {"from": "db", "to": "b", "id": "rb", "label": "read: version 1", "dashed": true},
    {"from": "a", "to": "db", "id": "wa", "label": "save, version 1"},
    {"from": "b", "to": "db", "id": "wb", "label": "save, version 1"},
    {"from": "db", "to": "b", "id": "no", "label": "409 conflict", "dashed": true}
  ],
  "steps": [
    {"nodes": ["db", "a"], "edges": ["ra"], "token": {"edge": "ra", "label": "v1"}, "text": "Admin A opens event 1 and reads version 1."},
    {"nodes": ["db", "b"], "edges": ["rb"], "token": {"edge": "rb", "label": "v1"}, "text": "Admin B opens the same event, also version 1. Nothing is locked."},
    {"nodes": ["a", "db"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "A saves a new price with version 1. It still matches, so it is saved, and version goes up to 2."},
    {"nodes": ["b", "db"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "B saves with version 1. The table already has version 2: WHERE version = 1 matches no row."},
    {"nodes": ["db", "b"], "edges": ["no"], "token": {"edge": "no", "label": "409"}, "text": "B gets 409 version_conflict. B reads again, sees A's new price, then saves again with version 2."}
  ]
}
```

Nobody waits. Whoever is late is just told their data is out of date.

## Step 8: migration and model

**What to do:**

1. Create a new file `internal/migrations/00003_add_event_version.sql`, copy all of it, then save.

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- +goose Down
ALTER TABLE events DROP COLUMN version;
```

2. Open `internal/model/event.go`. At both **Where** lines, replace the red lines with the green lines, then save.

In `internal/model/event.go`: add 10 lines, change 4 lines.

**Where:** struct `Event` · lines 13–15

**Before**

```go:del=3-5
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // price of one ticket, in rupiah
	Quota    int       `json:"quota"` // number of tickets for sale
	Sold     int       `json:"sold"`  // number of tickets already booked
}
```

**After**

```go:add=3-6
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // price of one ticket, in rupiah
	Quota    int       `json:"quota"`                    // number of tickets for sale
	Sold     int       `json:"sold"`                     // number of tickets already booked
	Version  int       `json:"version" gorm:"default:1"` // goes up by 1 every time the event changes; a new event starts at 1
}
```

**Where:** `var ErrNotFound` (removed), new struct `EventUpdate`, the `var` block · line 26

**Before**

```go:del=3
}

var ErrNotFound = errors.New("not found")
```

**After**

```go:add=3-12
}

// EventUpdate: for PUT. Version = the event version the client last read.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
)
```

## Step 8: migration and model explained

**Code that may look unfamiliar:**

- `ADD COLUMN version INTEGER NOT NULL DEFAULT 1`: a new column starting at 1. Events that already exist automatically get `version` = 1.
- `` gorm:"default:1" ``: without this, GORM sends `0` when creating a new event (the empty value of `int`), instead of using `DEFAULT 1` from the table.
- The spaces before `//` on the `Price`, `Quota`, `Sold` lines change too: that's `gofmt` (Go's code formatter) lining up the comments. The content is the same.
- `type EventUpdate struct { EventInput; Version int ... }`: `EventInput` is written without a field name. This is called **embedding**: every field of `EventInput` (`Name`, `Price`, ...) also becomes a field of `EventUpdate`, and the JSON stays flat (`{"name":..., "version":2}`).
- `var ( ErrNotFound = ...; ErrConflict = ... )`: two errors made in one `var` block. `ErrConflict` is a new error for "someone else already changed it".

## Step 8: an Update that checks the version

**What to do:** open `internal/repository/event.go`. At both **Where** lines, replace the red lines with the green lines (an **After** box alone = add the green lines), then save.

In `internal/repository/event.go`: add 10 lines, change 4 lines.

**Where:** the `import` block · insert after line 7

**After**

```go:add=2
	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
```

**Where:** method `EventGorm.Update` · lines 49–56

**Before**

```go:del=4-5,9-10
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
```

**After**

```go:add=3-4,6-11,15-19
}

// Update only succeeds if the version is still the same as the one the client read.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // the id does not exist, or the version has already changed
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
```

**Code that may look unfamiliar:**

- `Model(e).Clauses(clause.Returning{})`: adds `RETURNING *` at the end of the `UPDATE`. PostgreSQL sends back the row after the change, so `e` right away holds the new `sold` and `version`.
- `Where("version = ?", e.Version)`: only change it if the version is still the one the client read.
- `Updates(map[string]any{ ... })`: a **map** from column names to values. `any` means the values can be of any type.
- `"version": gorm.Expr("version + 1")`: every change raises the version, computed by PostgreSQL.
- `if _, err := r.Get(ctx, e.ID); err != nil`: `RowsAffected == 0` can have two causes. We read the event: if it doesn't exist, return `Get`'s error (`ErrNotFound`, 404). If it exists, its version has changed (`ErrConflict`, 409). `_` throws away the event because we don't use it.

## Step 8: service and handler

**What to do:** change these three files. At every **Where**, replace the red lines with the green lines (or add the green lines), then save.

1. `internal/service/event.go`:

In `internal/service/event.go`: change 2 lines.

**Where:** method `EventService.Update` · lines 34–35

**Before**

```go:del=3-4
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventInput) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Update(ctx, &e)
	return e, err
```

**After**

```go:add=3-4
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	err := s.repo.Update(ctx, &e)
	return e, err
```

2. `internal/handler/event.go`:

In `internal/handler/event.go`: change 1 line.

**Where:** method `EventHandler.update` · line 68

**Before**

```go:del=3
		return
	}
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
```

**After**

```go:add=3
		return
	}
	var in model.EventUpdate
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
```

3. `internal/handler/response.go`:

In `internal/handler/response.go`: add 2 lines.

**Where:** function `fail` · insert after line 56

**After**

```go:add=3-4
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	case errors.Is(err, model.ErrConflict):
		writeError(c, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry")
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
```

**Code that may look unfamiliar:**

- `in model.EventUpdate`: `PUT` now reads an `EventUpdate` (with `version`), while `POST` stays `EventInput`.
- `Version: in.Version`: the client's version is passed on to the repository.
- `case errors.Is(err, model.ErrConflict)`: answered with `409` and the code `version_conflict`. It's 409 like `sold_out`, but the `code` is different, so the client knows what to do.

## Step 8: run the server (Terminal 1)

**What to do:** in **Terminal 1**, Ctrl+C, then:

```bash
go run ./cmd/api
```

**Expected result:** the first line from goose:

```text
2026/12/30 14:15:35 migrate: OK    up 00003_add_event_version.sql (3.6ms)
```

then Gin's text, ending with `Listening and serving HTTP on :8080`.

In **Terminal 2**, events now have a `version`:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":2,"version":1}
```

**If your result is different:** if `"version"` doesn't appear in the JSON, your server is still the old code. Ctrl+C and run it again.

## Step 8: try it from Terminal 2 (1/2)

A `PUT` without `version` is now rejected:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100}'
```

```text
{"error":{"code":"validation_failed","fields":{"version":"required"},"message":"input is not valid"}}
```

Both admins read `"version":1`. Admin A saves first, with a price of 200000:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"version":1}'
```

**Expected result:**

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":2}
```

Saved, `version` goes up to 2, and `"sold":2` is now correct (thanks to `RETURNING`). Admin B saves a new name, still with `"version":1`:

```bash
curl -i -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"version":1}'
```

**Expected result:**

```text
HTTP/1.1 409 Conflict
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:15:36 GMT
Content-Length: 98

{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}
```

Admin B is rejected, and admin A's change is safe.

## Step 8: try it from Terminal 2 (2/2)

Admin B reads again:

```bash
curl localhost:8080/events/1
```

```text
{"id":1,"name":"Konser Senja Spesial","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":2}
```

They see the new price 200000 and `"version":2`, then save their name with the newest data:

```bash
curl -X PUT localhost:8080/events/1 -H 'Content-Type: application/json' -d '{"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"version":2}'
```

```text
{"id":1,"name":"Konser Senja Akustik","starts_at":"2027-03-01T19:00:00+07:00","price":200000,"quota":100,"sold":2,"version":3}
```

The final result carries **both** changes: B's name and A's price, with `version` 3. An event that doesn't exist is still 404:

```bash
curl -X PUT localhost:8080/events/99 -H 'Content-Type: application/json' -d '{"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"version":1}'
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

| Request | Status | Why |
| --- | --- | --- |
| `PUT` without `version` | 400 | `version` is required |
| A, `version` 1 | 200 | the version matches, goes up to 2 |
| B, `version` 1 | 409 | the version in the table is already 2 |
| B, `version` 2 after reading again | 200 | the version matches, goes up to 3 |
| `PUT /events/99` | 404 | the event doesn't exist |

## Step 8: why doesn't booking use version?

**Just read.** If version is so good, why not use it for booking tickets too? We tried it in the `try-optimistic` folder (not part of the steps, don't change your code): `Book` reads the event without a lock, then runs `UPDATE ... WHERE version = ?`.

In `internal/repository/booking.go`: add 6 lines, change 7 lines, remove 1 line.

**Where:** method `BookingGorm.Book` · lines 26–41

**Before**

```go:del=3,7-8,10-11,15-16,18
}

// Book: one UPDATE that checks and adds at once, then saves the booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		// PostgreSQL checks and adds in one command, so there is no gap in between.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // no row changed: the event does not exist, or not enough tickets
			return r.whyNot(tx, eventID)
		}
		// 2. save the booking; if it fails, the UPDATE above is undone too (ROLLBACK)
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
```

**After**

```go:add=3-4,8-14,16-17,21-22
}

// Book (EXPERIMENT): optimistic locking for booking tickets.
// Read without a lock, then UPDATE only if version has not been changed by someone else.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		var e model.Event
		if err := tx.First(&e, eventID).Error; err != nil {
			return err
		}
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut
		}
		res := tx.Model(&model.Event{}).
			Where("id = ? AND version = ?", eventID, e.Version).
			Updates(map[string]any{"sold": e.Sold + qty, "version": gorm.Expr("version + 1")})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // another request changed this event first
			return model.ErrConflict
		}
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
```

## Step 8: try-optimistic results

**Just read.** 100 requests at the same time for an event with a quota of **50**:

```text
     10 201
     90 409
```

```text
{"id":21,"name":"Coba Optimistic",...,"quota":50,"sold":10,"version":11}
```

Only 10 succeeded (the rest got `409 version_conflict`), even though **40 seats were still left**. Every time one request succeeds, the version changes, and everyone who read the old version is rejected. `"version":11` means this event only changed 10 times.

Optimistic locking fits data that is **rarely** changed at the same time, like editing an event. For a fight over tickets, the conditional `UPDATE` from step 7 is much better: a request is only rejected when the seats really are gone.

## Step 8: but something is still missing

**Try it yourself** in **Terminal 2**. Event 7 ("Flash Sale 3") is sold out:

```bash
curl localhost:8080/events/7
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":10,"sold":10,"version":1}
```

An admin lowers its quota to 5:

```bash
curl -X PUT localhost:8080/events/7 -H 'Content-Type: application/json' -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"version":1}'
```

```text
{"id":7,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"sold":10,"version":2}
```

Accepted. Now the event has sold 10 out of a quota of 5, which is impossible data. Our booking code guards the quota, but the event edit code doesn't. Every new piece of code that touches `sold` or `quota` has to remember the rule on its own.

**Now our API can** reject event changes made from out-of-date data.

## Step 9: rules in the database with CHECK

In this step you will write the rule "sold must not be negative and must not go over quota" directly in the table.

**Problem:** the quota rule is only guarded by some of the Go code.

**Use:** a **CHECK constraint** is a condition PostgreSQL checks every time a row is written. No matter who writes, a row that breaks the rule is rejected. This is the last line of defense:

| Who writes `sold` or `quota` | Guarded by Go code? | Guarded by `CHECK`? |
| --- | --- | --- |
| `Book` (step 7) | yes, conditional `UPDATE` | yes |
| `PUT /events/:id` | no | yes |
| an admin through `psql` | no | yes |
| new code not written yet | not always | yes |

## Step 9: migration and a new error

```sql
-- +goose Up
-- last line of defense: whatever the code does, sold can never be negative or exceed quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
```

GORM turns this PostgreSQL error (code `23514`) into `gorm.ErrCheckConstraintViolated`, because we set `TranslateError: true` in step 3:

In `internal/repository/event.go`: add 3 lines.

**Where:** method `EventGorm.Update` · insert after line 58

**After**

```go:add=3-5
			"version": gorm.Expr("version + 1"),
		})
	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL rejects it: CHECK events_sold_check
		return model.ErrQuotaBelowSold
	}
	if res.Error != nil {
		return res.Error
```

`ErrQuotaBelowSold` is a new error in `model`, and `fail` answers it with `409 quota_below_sold`.

## Step 9: run and try it (1/2)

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

## Step 9: run and try it (2/2)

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

**Use:** a new `seats` table. One row = one booked seat. The key is a **UNIQUE constraint**: PostgreSQL rejects a second row with the same `(event_id, seat_no)` pair. Like `CHECK` in step 9, the database guards this rule, so it stays correct even when 50 requests arrive at the same time.

```sql
-- +goose Up
-- one row = one booked seat
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- a seat in an event may appear only once
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
```

- `ON DELETE CASCADE`: if the booking is deleted, its seats are deleted too.
- We name the constraint ourselves (`seats_event_id_seat_no_key`), so it is easy to spot in error messages.

## Step 10: the idea, two INSERTs for the same seat

```anim
{
  "title": "UNIQUE: second INSERT waits, then fails",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "seats table", "sub": "UNIQUE (event, seat)"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ia", "label": "INSERT seat 7"},
    {"from": "b", "to": "db", "id": "ib", "label": "INSERT seat 7: wait"},
    {"from": "a", "to": "db", "id": "ca", "label": "COMMIT"},
    {"from": "db", "to": "b", "id": "eb", "label": "23505: exists", "dashed": true},
    {"from": "b", "to": "b", "id": "rb", "label": "ROLLBACK, 409"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ia"], "token": {"edge": "ia", "label": "A"}, "text": "A inserts seat 7 inside its transaction. No COMMIT yet, so it is not final."},
    {"nodes": ["b", "db"], "edges": ["ib"], "token": {"edge": "ib", "label": "B"}, "text": "B inserts seat 7 too. PostgreSQL doesn't know yet if A will COMMIT or ROLLBACK, so B has to wait."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A COMMITs. Seat 7 now officially belongs to A."},
    {"nodes": ["db", "b"], "edges": ["eb"], "token": {"edge": "eb", "label": "err"}, "text": "B's INSERT fails with code 23505 (unique violation)."},
    {"nodes": ["b"], "edges": ["rb"], "text": "B's transaction does a ROLLBACK, including the sold it already added, and its client gets 409 seat_taken. If A had done a ROLLBACK, B would get the seat."}
  ]
}
```

## Step 10: the model

In `internal/model/booking.go`: add 13 lines, change 3 lines.

**Where:** struct `Booking`, struct `Seat`, struct `BookingInput`, … · lines 12–21

**Before**

```go:del=3,9,12
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // number of tickets in this booking
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: what the client sends when booking
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
```

**After**

```go:add=3-4,6-13,18,21-25
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"`       // number of tickets in this booking
	Seats     []int     `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
	CreatedAt time.Time `json:"created_at"`
}

// Seat: one booked seat
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: what the client sends when booking
type BookingInput struct {
	Seat int `json:"seat" binding:"required,gt=0"` // seat number, 1 to quota
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
)
```

- `Seats []int` with `gorm:"-"`: it is sent in the JSON, but GORM doesn't look for a `seats` column in the `bookings` table.
- For now, one booking = one seat. `BookingInput` now holds `seat`, not `quantity`.

## Step 10: Book with one seat

```go
func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take one ticket, only if some are left and the seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. save the booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. save the seat; UNIQUE (event_id, seat_no) rejects a seat already booked
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold and the booking above are undone too
		}
		b.Seats = []int{seat}
		return err
	})
	return b, err
}

// whyNot: why did the UPDATE change no rows?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}
```

- `? <= quota` in the `WHERE`: the seat number must not be larger than the number of seats.
- `gorm.ErrDuplicatedKey`: GORM translates the UNIQUE error from PostgreSQL (code `23505`). We turn it into `ErrSeatTaken`. Because an error is returned, the transaction does a ROLLBACK: the `sold` change and the booking already written are cancelled too.
- `whyNot` now tells three cases apart: the event doesn't exist (404), the seat number is outside the quota (400), or the tickets are sold out (409).

## Step 10: the list of taken seats

The client needs to know which seats are still free. A new route `GET /events/:id/seats`:

In `internal/handler/booking.go`: add 15 lines.

**Where:** method `BookingHandler.Register` · insert after line 21

**After**

```go:add=3
func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
	r.GET("/events/:id/seats", h.seats)
}
```

**Where:** new method `BookingHandler.seats` · insert after line 40

**After**

```go:add=3-16
	c.JSON(http.StatusCreated, b)
}

// seats: seats already booked, so the client can pick ones still free
func (h *BookingHandler) seats(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
}
```

`TakenSeats` in the repository gets every `seat_no` for one event, sorted from smallest.

## Step 10: seat errors

In `fail`, two new errors:

In `internal/handler/response.go`: add 4 lines.

**Where:** function `fail` · insert after line 62

**After**

```go:add=3-6
	case errors.Is(err, model.ErrSoldOut):
		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
	case errors.Is(err, model.ErrSeatTaken):
		writeError(c, http.StatusConflict, "seat_taken", "seat is already taken")
	case errors.Is(err, model.ErrInvalidSeat):
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		log.Printf("error: %v", err) // details are only for the log, the client gets a generic message
```

## Step 10: run and try it (1/3)

The event "Teater Anak" (id 20, quota 40):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/20/bookings` `{"seat":7}` | 201 | `{"id":117,"event_id":20,"quantity":1,"seats":[7],...}` |
| `POST /events/20/bookings` `{"seat":7}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `POST /events/20/bookings` `{"seat":41}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |
| `POST /events/20/bookings` `{"quantity":1}` (old way) | 400 | `{"error":{"code":"validation_failed","fields":{"seat":"required"},...}}` |
| `GET /events/20/seats` | 200 | `{"event_id":20,"taken":[7]}` |

- Second row: the same seat is rejected with `409 seat_taken`.
- Third row: this event has only 40 seats, so seat 41 is rejected with `400`.
- Last row: the list of taken seats holds only seat 7.

## Step 10: run and try it (2/3)

Then **50 people book seat 12 at the same time**:

```text
      1 201
     49 409
```

```text
{"event_id":20,"taken":[7,12]}
```

One person gets seat 12, and the other 49 get `409 seat_taken`. `GET /events/20` shows `"sold":2` (seats 7 and 12), because the 49 failed transactions were rolled back, including their `sold + 1`.

## Step 10: run and try it (3/3)

The animation said: the second `INSERT` **waits** until the first one is done. We prove it in a fresh database. For this test we prepared two booking rows through `psql` (id 1 and 2), so there is a `booking_id` we can use. Then `psql` inserts seat 7 for event 1 inside a transaction, sleeps 3 seconds, then COMMITs. Half a second later, the API gets `{"seat":7}`.

While it waits, `pg_stat_activity`:

```text
 state  | wait_event_type |  wait_event   |                            query
--------+-----------------+---------------+--------------------------------------------------------------
 active | Lock            | transactionid | INSERT INTO "seats" ("event_id","seat_no","booking_id") VALU
 active | Timeout         | PgSleep       | SELECT pg_sleep(3)
```

| psql ends with | curl result | curl time |
| --- | --- | --- |
| `COMMIT` (seat 7) | `{"error":{"code":"seat_taken","message":"seat is already taken"}} [409]` | 2.51 seconds |
| `ROLLBACK` (seat 8) | `{"id":4,"event_id":1,"quantity":1,"seats":[8],...} [201]` | 2.51 seconds |

The API's `INSERT` waits (`Lock`), and then the result depends on the first transaction: COMMIT means the seat is already taken (`409`), ROLLBACK means the seat is free again (`201`). Booking id 3 was skipped because a failed attempt used it.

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

**Use:** a transaction already gives us "all or nothing". We just need to put all the seats into one transaction. If even one seat is already booked, the whole transaction does a ROLLBACK.

In `internal/model/booking.go`: add 1 line, change 1 line.

**Where:** struct `BookingInput` · line 27

**Before**

```go:del=3
// BookingInput: what the client sends when booking
type BookingInput struct {
	Seat int `json:"seat" binding:"required,gt=0"` // seat number, 1 to quota
}
```

**After**

```go:add=3-4
// BookingInput: what the client sends when booking
type BookingInput struct {
	// 1 to 10 seats, no duplicate numbers, every number > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}
```

## Step 11: input rules

The rules in the `binding` tag, read from left to right:

| Rule | Meaning |
| --- | --- |
| `required,min=1,max=10` | must be present, 1 to 10 seats |
| `unique` | no number may appear twice, for example `[5,5]` |
| `dive,gt=0` | `dive` = check each item in the slice; every number must be more than 0 |

## Step 11: Book with many seats

In `internal/repository/booking.go`: add 5 lines, change 10 lines.

**Where:** method `BookingGorm.Book` · lines 29–52

**Before**

```go:del=3,6,8-9,14,17,21-22,24,26
}

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take one ticket, only if some are left and the seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. save the booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. save the seat; UNIQUE (event_id, seat_no) rejects a seat already booked
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold and the booking above are undone too
		}
		b.Seats = []int{seat}
		return err
	})
```

**After**

```go:add=3,5,7,9-10,15,18,22-27,29,31
}

func (r *BookingGorm) Book(ctx context.Context, eventID int64, seats []int) (model.Booking, error) {
	var b model.Booking
	n := len(seats)
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take n tickets, only if enough are left and the highest seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. save the booking
		b = model.Booking{EventID: eventID, Quantity: n}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. save all seats in one INSERT; if even one is already booked, everything is canceled
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: no seats, booking, or sold are saved
		}
		b.Seats = seats
		return err
	})
```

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

## Step 11: the idea, deadlock

Now one transaction can hold several seats. Picture A booking `[1,2]` and B booking `[2,1]` at the same moment. If each transaction holds the seats one by one in the order the client sent, a **deadlock** can happen: two transactions wait for each other forever.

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

## Step 11: a real deadlock

We tried it in the `try-deadlock` folder (not part of the steps): the seats are saved one by one in the client's order first, and only then is `sold` increased. 200 pairs of requests in opposite order (`[1,2]` and `[2,1]`, `[3,4]` and `[4,3]`, and so on) were sent at the same time:

```text
    200 201
    198 409
      2 500
```

The PostgreSQL log for one of the `500`s:

```text
ERROR:  deadlock detected
DETAIL:  Process 232365 waits for ShareLock on transaction 34656; blocked by process 232357.
	Process 232357 waits for ShareLock on transaction 34653; blocked by process 232365.
```

- `200 201`: from each pair, one wins.
- `198 409`: the loser is rejected cleanly, `seat_taken`.
- `2 500`: two requests got stuck in a deadlock. PostgreSQL cancels one of the transactions, and the client gets a server error.

## Step 11: the idea, the same order

The step 11 code doesn't hold seats first. It **always** changes the event row first (`UPDATE events ...`), and only then saves the seats:

```anim
{
  "title": "Every transaction locks the event row first",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "A: [1,2]"},
    {"id": "ev", "label": "event row"},
    {"id": "st", "label": "seats 1 and 2"},
    {"id": "b", "label": "B: [2,1]"}
  ],
  "edges": [
    {"from": "a", "to": "ev", "id": "ae", "label": "UPDATE: gets"},
    {"from": "b", "to": "ev", "id": "be", "label": "UPDATE: wait"},
    {"from": "a", "to": "st", "id": "as", "label": "INSERT, COMMIT"},
    {"from": "b", "to": "st", "id": "bs", "label": "INSERT: 23505"},
    {"from": "b", "to": "b", "id": "bx", "label": "ROLLBACK, 409"}
  ],
  "steps": [
    {"nodes": ["a", "ev"], "edges": ["ae"], "token": {"edge": "ae", "label": "A"}, "text": "A changes the event row first (sold + 2). The event row is now locked by A."},
    {"nodes": ["b", "ev"], "edges": ["be"], "token": {"edge": "be", "label": "B"}, "text": "B also starts at the event row, and waits there. B doesn't hold any seat yet."},
    {"nodes": ["a", "st"], "edges": ["as"], "token": {"edge": "as", "label": "A"}, "text": "A saves seats 1 and 2 with no trouble, then COMMITs."},
    {"nodes": ["b", "st"], "edges": ["bs"], "token": {"edge": "bs", "label": "B"}, "text": "B gets the event row, then tries to save its seats: UNIQUE rejects them."},
    {"nodes": ["b"], "edges": ["bx"], "text": "B does a ROLLBACK and gets 409 seat_taken. Nobody waits for each other, so there is no deadlock."}
  ]
}
```

The general rule: **if several transactions lock several rows, lock them in the same order.**

## Step 11: our code is safe from deadlocks

The same experiment (200 pairs of requests in opposite order) with the step 11 code:

```text
    200 201
    200 409
```

No `500`. From each pair, one wins and one is rejected cleanly. Whoever changes the event row first goes on. The others wait at the event row, before holding any seat.

| Code | Locking order | 200 opposite pairs |
| --- | --- | --- |
| `try-deadlock` | seats first, in the client's order | `500` twice (deadlock) |
| step 11 | event row first, then seats | `500` zero times |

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

**Use:** this is how real ticket sites work. After you pick seats, they are **held** for you for a few minutes (status `pending`). If you pay, the status becomes `paid`. If not, the seats are released for other people. In this step we build the "held" part first.

| Status | Meaning | The seats |
| --- | --- | --- |
| `pending` | waiting for payment until `expires_at` | held for this buyer |
| `paid` | already paid | belong to this buyer |

## Step 12: the idea, the hold time

```anim
{
  "title": "The hold time of one booking",
  "layout": "flow",
  "nodes": [
    {"id": "new", "label": "booking made", "sub": "09:56:35"},
    {"id": "hold", "label": "pending", "sub": "seats 20, 21 held"},
    {"id": "exp", "label": "expires_at", "sub": "09:56:55"},
    {"id": "after", "label": "after that", "sub": "seats released?"}
  ],
  "edges": [
    {"from": "new", "to": "hold"},
    {"from": "hold", "to": "exp", "label": "20 sec"},
    {"from": "exp", "to": "after", "dashed": true}
  ],
  "steps": [
    {"nodes": ["new"], "text": "The buyer books seats 20 and 21. The service notes the current time, then adds the hold time (20 seconds in this experiment)."},
    {"nodes": ["new", "hold"], "edges": ["new>hold"], "text": "The booking is saved with status pending. Its seats are already in the seats table, so other people get 409 seat_taken."},
    {"nodes": ["hold", "exp"], "edges": ["hold>exp"], "text": "The payment deadline is saved in the expires_at column. Until that time, the buyer may pay."},
    {"nodes": ["exp", "after"], "edges": ["exp>after"], "text": "After expires_at passes, the seats should become free again. In this step nothing does that yet: we see the result at the end of the step."}
  ]
}
```

## Step 12: migration

```sql
-- +goose Up
-- old bookings (made before holds existed) count as already paid
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- new bookings start as pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- payment deadline; NULL for old bookings
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
```

Look at the trick in the first two lines. The new column is filled with `'paid'` for every booking that **already exists** (made before payments existed, so they count as paid). Then the default value is changed to `'pending'` for **new** bookings.

| Booking | `status` | `expires_at` |
| --- | --- | --- |
| old, before the migration | `paid` | `NULL` |
| new, after the migration | `pending` | creation time + hold time |

## Step 12: config

The hold time is set in the config:

In `config.yaml`: add 2 lines.

**Where:** the `booking:` section · insert after line 5

**After**

```yaml:add=3-4
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # at most 20 connections to PostgreSQL at once
booking:
  hold_ttl: 10m # seats are held for 10 minutes; after that the booking expires
```

In `internal/config/config.go`: add 5 lines.

**Where:** struct `DatabaseConfig` and struct `BookingConfig` · insert after line 24

**After**

```go:add=3-6
	DSN          string `mapstructure:"dsn"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

type BookingConfig struct {
	HoldTTL time.Duration `mapstructure:"hold_ttl"` // "10m" automatically becomes 10 * time.Minute
}
```

**Where:** method `Config.Validate` · insert after line 59

**After**

```go:add=3
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

Viper turns the text `"10m"` into a `time.Duration` of 10 minutes automatically.

## Step 12: model

The booking model gets two fields:

In `internal/model/booking.go`: add 8 lines, change 5 lines.

**Where:** the `const` block and struct `Booking` · lines 8–14

**Before**

```go:del=5-9
)

// Booking: one ticket booking for one event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"`       // number of tickets in this booking
	Seats     []int     `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
	CreatedAt time.Time `json:"created_at"`
}
```

**After**

```go:add=3-8,11-17
)

// Booking status
const (
	StatusPending = "pending" // seats held, waiting for payment until ExpiresAt
	StatusPaid    = "paid"
)

// Booking: one ticket booking for one event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	Quantity  int        `json:"quantity"`       // number of tickets in this booking
	Seats     []int      `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // payment deadline; nil for old bookings
	CreatedAt time.Time  `json:"created_at"`
}
```

`ExpiresAt` is a pointer (`*time.Time`), because old bookings have no deadline (`NULL` in the database, `null` in JSON).

## Step 12: the service fills in the deadline

```go
// BookingService: rules for booking tickets
type BookingService struct {
	bookings repository.BookingRepository
	holdTTL  time.Duration // how long seats are held before payment
}

func NewBookingService(bookings repository.BookingRepository, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, holdTTL: cfg.HoldTTL}
}

// Book: a new booking has status pending, and its seats are held until ExpiresAt
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}
```

The service decides the business rule "pending for `holdTTL`". The repository only stores: `Book` now receives a `*model.Booking` already filled in by the service, then adds the `ID` and `Quantity`.

## Step 12: Get in the repository

The repository also gets `Get` for the new route `GET /bookings/:id`:

In `internal/repository/booking.go`: add 15 lines.

**Where:** new method `BookingGorm.Get` · insert after line 79

**After**

```go:add=3-17
}

// Get: one booking with its seat numbers
func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).First(&b, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return b, model.ErrNotFound
	}
	if err != nil {
		return b, err
	}
	err = r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
	return b, err
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
```

`Pluck("seat_no", &b.Seats)` takes just one column from the `seats` table into a slice.

## Step 12: run and try it (1/2)

We start from a fresh database. With the step 11 code, three bookings are made at Konser Senja: seats `[1,2]`, `[5]`, and `[10,11,12]`. Then the step 12 server is started:

```text
2026/12/30 09:56:34 migrate: OK    up 00006_add_booking_hold.sql (13.55ms)
```

```sql
SELECT status, count(*), count(expires_at) AS with_expiry FROM bookings GROUP BY status;
```

```text
 status | count | with_expiry
--------+-------+-------------
 paid   |     3 |           0
```

All three old bookings became `paid` with no deadline (`with_expiry` 0), as planned in the migration.

## Step 12: run and try it (2/2)

So we don't have to wait 10 minutes, the server runs with seats held for 20 seconds:

```bash
APP_BOOKING_HOLD_TTL=20s go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[20,21]}` | 201 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.82799294+07:00","created_at":"2026-12-30T09:56:35.830078416+07:00"}` |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.827992+07:00",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"paid","expires_at":null,...}` |
| `GET /bookings/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

- Booking 4 was made at 09:56:35, and `expires_at` is 20 seconds later: 09:56:55.
- Booking 1 (old) is `paid` with `"expires_at":null`.

A wrong config is refused, like in step 4:

```text
$ APP_BOOKING_HOLD_TTL=0s ./app
2026/12/30 09:57:01 config: invalid config:
booking.hold_ttl must be at least 1s (got 0s)
exit=1
```

## Step 12: but something is still missing

We wait 25 seconds, until the deadline has passed (the clock shows 09:57:00), then check again:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[20,21],"status":"pending","expires_at":"2026-12-30T09:56:55.827992+07:00",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2,5,10,11,12,20,21]}` |
| `POST /events/1/bookings` `{"seats":[21]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |

The deadline has passed, but booking 4 is still `pending`, seats 20 and 21 are still taken, and other buyers are refused. `expires_at` is only **text**. Nothing acts when the time runs out.

**Now our API can** record that a booking is waiting for payment, and until when.

## Step 13: a worker that releases seats

In this step you will build a **worker**: code that runs on its own in the background every few seconds, to release seats from bookings that are past their deadline.

**Problem:** bookings past their deadline still hold their seats.

**Use:** not all work is triggered by a request. Releasing seats must happen even when nobody opens the API. In Go, a **goroutine** with a **ticker** (a clock that ticks every few seconds) is enough. Other examples of worker jobs: sending queued emails, cleaning up old data, checking payments that are stuck.

How often the worker runs is set in the config:

In `config.yaml`: add 1 line.

**Where:** the `booking:` section · insert after line 7

**After**

```yaml:add=3
booking:
  hold_ttl: 10m # seats are held for 10 minutes; after that the booking expires
  expire_every: 30s # how often the worker looks for expired bookings
```

`StatusExpired = "expired"` is added in `model`, and `ExpireEvery` in `BookingConfig` (with a `>= 1s` check).

## Step 13: the idea, one worker round

```anim
{
  "title": "On every ticker tick, the worker releases expired bookings",
  "layout": "sequence",
  "nodes": [
    {"id": "t", "label": "ticker", "sub": "every 30 sec"},
    {"id": "w", "label": "worker"},
    {"id": "db", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "t", "to": "w", "id": "tick", "label": "tick"},
    {"from": "w", "to": "db", "id": "find", "label": "find overdue"},
    {"from": "db", "to": "w", "id": "list", "label": "booking 4", "dashed": true},
    {"from": "w", "to": "db", "id": "rel", "label": "sold - 2, drop seats, expired"},
    {"from": "w", "to": "w", "id": "wait", "label": "wait for next tick"}
  ],
  "steps": [
    {"nodes": ["t", "w"], "edges": ["tick"], "token": {"edge": "tick", "label": "⏰"}, "text": "The ticker sends a signal to the worker every ExpireEvery. No request is involved."},
    {"nodes": ["w", "db"], "edges": ["find"], "token": {"edge": "find", "label": "?"}, "text": "The worker looks for pending bookings whose expires_at has passed."},
    {"nodes": ["db", "w"], "edges": ["list"], "token": {"edge": "list", "label": "4"}, "text": "PostgreSQL returns the list, for example booking 4 with seats 20 and 21."},
    {"nodes": ["w", "db"], "edges": ["rel"], "token": {"edge": "rel", "label": "tx"}, "text": "For each booking, in one transaction: sold is lowered, its seats are deleted, and its status becomes expired."},
    {"nodes": ["w"], "edges": ["wait"], "text": "Done. The worker waits until the next tick, then starts again from the top."}
  ]
}
```

## Step 13: releasing expired bookings

In the repository, the simplest version first:

```go
// ExpireDue (simple version): find overdue bookings, then release them one by one
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: return the tickets, delete the seats, mark expired; in one transaction.
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
```

- `ExpireDue` finds all `pending` bookings whose `expires_at` has passed, then releases them one by one.
- `release`: lower `sold`, delete the seats, mark it `expired`, all in one transaction.
- The order is the same as in `Book`: the event row first, then the seats. Remember the deadlock lesson from step 11.

## Step 13: the Expirer worker

```go
// Expirer: a background worker that releases the seats of unpaid bookings
type Expirer struct {
	bookings repository.BookingRepository
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, every: cfg.ExpireEvery}
}

// Run works every x.every, until ctx is canceled (when the server stops)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server stopping: leave the loop
			log.Println("expirer: stopped")
			return
		case <-ticker.C: // time to work
			n, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
			} else if n > 0 {
				log.Printf("expirer: released %d booking(s)", n)
			}
		}
	}
}
```

- `time.NewTicker(x.every)` sends a signal to `ticker.C` every `every` (30 seconds).
- `select` waits for one of two things: a ticker signal (do the work), or `ctx.Done()` (asked to stop, leave the loop).
- An error does not stop the worker. It logs it, then tries again on the next tick.

## Step 13: starting the worker in main.go

In `cmd/api/main.go`: add 4 lines, change 1 line.

**Where:** the `import` block · insert after line 15

**After**

```go:add=3
	"booking/internal/repository"
	"booking/internal/service"
	"booking/internal/worker"
)
```

**Where:** function `main` · lines 39–40

**Before**

```go:del=3
	eventRepo := repository.NewEventGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(repository.NewBookingGorm(db), cfg.Booking))

	handler.JSONFieldNames()
```

**After**

```go:add=2,4-6
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)
	go expirer.Run(context.Background()) // the worker runs on its own goroutine, next to the server

	handler.JSONFieldNames()
```

- `go expirer.Run(...)`: the worker runs in its own goroutine, next to the HTTP server.
- `context.Background()` is a context that is **never** cancelled. So the `ctx.Done()` branch in the worker never happens yet. We come back to this in step 14.

## Step 13: run and try it

The same database as in step 12. The server runs with `APP_BOOKING_HOLD_TTL=10s APP_BOOKING_EXPIRE_EVERY=2s`. Booking 4 from step 12 is still held. We book seats 30 and 31, then wait 14 seconds:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/4` | 200 | `{"id":4,...,"seats":[],"status":"expired",...}` |
| `POST /events/1/bookings` `{"seats":[30,31]}` | 201 | `{"id":6,...,"seats":[30,31],"status":"pending",...}` |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...,"sold":8,...}` |
| (14 seconds later) `GET /bookings/6` | 200 | `{"id":6,...,"seats":[],"status":"expired",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2,5,10,11,12]}` |
| `GET /events/1` | 200 | `{"id":1,...,"sold":6,...}` |
| `POST /events/1/bookings` `{"seats":[21]}` | 201 | `{"id":7,...,"seats":[21],"status":"pending",...}` |

Server log (only the worker lines):

```text
2026/12/30 09:57:04 expirer: released 1 booking(s)
2026/12/30 09:57:18 expirer: released 1 booking(s)
```

- Booking 4 (step 12) is released in the first round, 2 seconds after the server starts. Booking 6 is released after its deadline passes.
- `sold` drops from 8 to 6, and only the seats of bookings that are already `paid` are left.
- Seat 21, which was refused in step 12, can now be booked. (Id 5 was skipped because the booking refused in step 12 used it.)

## Step 13: but something is still missing (1/2)

What happens when the server is stopped, for example while deploying a new version, while a request is **still** being processed? To make sure the request is really running, `psql` holds the row of event 1 for 5 seconds (like the experiment in step 6):

```sql
BEGIN;
SELECT id FROM events WHERE id = 1 FOR UPDATE;
SELECT pg_sleep(5);
COMMIT;
```

Half a second later, a buyer books seat 40. The request waits for the event row. One second later, the server is stopped with Ctrl+C (the `SIGINT` signal):

```bash
curl -sS -w ' [%{http_code}]\n' -X POST localhost:8080/events/1/bookings \
  -H 'Content-Type: application/json' -d '{"seats":[40]}'
```

## Step 13: but something is still missing (2/2)

The curl result:

```text
curl: (52) Empty reply from server
 [000]
```

```text
server exit=130
```

Three counts from `psql` (`SELECT count(*)`): bookings before the experiment, bookings after it, and seat 40:

```text
 bookings_before
-----------------
               6

 bookings_after
----------------
              6

 seat_40
---------
       0
```

- `Empty reply from server` and status `[000]`: the server died in the middle of the request, with no answer at all. The buyer doesn't know whether seat 40 is theirs.
- `exit=130` means the program was killed by a signal, not finished cleanly.
- The number of bookings stays 6 and seat 40 is free: PostgreSQL cancelled the transaction because its connection was cut. The data is safe thanks to the transaction, but the buyer got no answer.
- The server log shows nothing after Ctrl+C. The worker was also killed halfway, without a chance to write `expirer: stopped`.

**Now our API can** release unpaid seats automatically.

## Step 14: graceful shutdown

In this step you will make the server and the worker stop **cleanly** when they are shut down.

**Problem:** Ctrl+C or a deploy cuts off running requests, and the worker dies in the middle of its work.

**Use:** **graceful shutdown** means stopping the server politely (the full explanation is in [Golang Gin: Server](#gin--server)). The order:

| No | What happens | Why |
| --- | --- | --- |
| 1 | a stop signal arrives | Ctrl+C (`SIGINT`) or the platform stopping the app (`SIGTERM`) |
| 2 | stop accepting new requests | no new work is started |
| 3 | wait for running requests | every buyer gets an answer |
| 4 | ask the worker to stop, then wait | the worker finishes the round it is working on |
| 5 | the program ends | nothing is cut off |

## Step 14: the idea, the stop order

```anim
{
  "title": "The stop order: server and worker",
  "layout": "sequence",
  "nodes": [
    {"id": "os", "label": "signal", "sub": "Ctrl+C"},
    {"id": "main", "label": "main"},
    {"id": "srv", "label": "server"},
    {"id": "wk", "label": "worker"}
  ],
  "edges": [
    {"from": "os", "to": "main", "id": "sig", "label": "SIGINT: cancel ctx"},
    {"from": "main", "to": "wk", "id": "stop", "label": "ctx.Done()"},
    {"from": "main", "to": "srv", "id": "shut", "label": "Shutdown"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "finish requests"},
    {"from": "srv", "to": "main", "id": "done", "label": "done", "dashed": true},
    {"from": "wk", "to": "main", "id": "wdone", "label": "wg.Wait() done", "dashed": true}
  ],
  "steps": [
    {"nodes": ["os", "main"], "edges": ["sig"], "token": {"edge": "sig", "label": "SIGINT"}, "text": "signal.NotifyContext catches Ctrl+C. The program does not die right away: ctx is cancelled."},
    {"nodes": ["main", "wk"], "edges": ["stop"], "token": {"edge": "stop", "label": "ctx"}, "text": "The worker uses the same ctx. Its select sees ctx.Done(), then leaves the loop."},
    {"nodes": ["main", "srv"], "edges": ["shut"], "token": {"edge": "shut", "label": "stop"}, "text": "main calls srv.Shutdown: stop accepting new connections."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "Running requests are allowed to finish, for at most 10 seconds."},
    {"nodes": ["srv", "main"], "edges": ["done"], "token": {"edge": "done", "label": "ok"}, "text": "Shutdown returns after the last request has answered."},
    {"nodes": ["wk", "main"], "edges": ["wdone"], "token": {"edge": "wdone", "label": "ok"}, "text": "wg.Wait() makes sure the worker has exited. Only now does the program end."}
  ]
}
```

## Step 14: main.go

```go
	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}

	// ctx is canceled on Ctrl+C (SIGINT) or when the platform stops the app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { expirer.Run(ctx) }) // the worker stops by itself when ctx is canceled

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // wait for the stop signal
	log.Println("shutting down...")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil { // wait for running requests
		log.Printf("shutdown: %v", err)
	}
	wg.Wait() // wait for the worker to finish
	log.Println("stopped")
}
```

## Step 14: reading the code

| Part | What it does |
| --- | --- |
| `signal.NotifyContext(...)` | `ctx` is cancelled when `SIGINT` or `SIGTERM` arrives |
| `wg.Go(func() { expirer.Run(ctx) })` | the worker runs in a goroutine and is recorded in the `WaitGroup` (Go 1.25 and later) |
| `go func() { srv.ListenAndServe() }()` | the server runs in a goroutine, so `main` can wait for a signal |
| `<-ctx.Done()` | `main` waits here until a signal arrives |
| `srv.Shutdown(shutdownCtx)` | stop accepting new requests, wait for running ones, for at most 10 seconds |
| `wg.Wait()` | wait for the worker to exit |

`gin.Engine` is given to `http.Server` as the `Handler`. `r.Run` can't be used anymore, because `r.Run` has no way to stop cleanly.

## Step 14: run and try it

The exact same experiment as at the end of step 13: `psql` holds event 1 for 5 seconds, a buyer books seat 40, then Ctrl+C one second later.

```text
{"id":8,"event_id":1,"quantity":1,"seats":[40],"status":"pending",...,"created_at":"2026-12-30T09:57:33.70136333+07:00"} [201]
real 4.52s
```

```text
server exit=0
```

Server log (without the `[GIN-debug]` warning lines):

```text
2026/12/30 09:57:30 shutting down...
2026/12/30 09:57:30 expirer: stopped
2026/12/30 09:57:33 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step14/internal/repository/booking.go:41 SLOW SQL >= 200ms
[4508.215ms] [rows:1] UPDATE "events" SET "sold"=sold + 1 WHERE id = 1 AND sold + 1 <= quota AND 40 <= quota
[GIN] 2026/12/30 - 09:57:33 | 201 |    4.51s |       127.0.0.1 | POST     "/events/1/bookings"
2026/12/30 09:57:33 stopped
```

## Step 14: reading the result

| Time | Event |
| --- | --- |
| 09:57:30 | Ctrl+C: `shutting down...`, the worker exits right away (`expirer: stopped`) |
| 09:57:30 to 09:57:33 | the server accepts no new requests, but the seat 40 request is still waited for |
| 09:57:33 | psql finishes, the `UPDATE` runs (GORM logs it as `SLOW SQL`, 4.5 seconds waiting for the lock), the buyer gets `201` |
| 09:57:33 | only after that comes `stopped`, and the program exits with `exit=0` |

Compare with step 13: the same buyer now gets a `201` answer and booking 8, not `Empty reply`.

## Step 14: but something is still missing (1/2)

In production there are usually **two or more servers** behind a load balancer, so things keep running if one dies. Each server runs its own worker. Let's try it: two servers (ports 18080 and 18081, both `APP_BOOKING_HOLD_TTL=20s APP_BOOKING_EXPIRE_EVERY=1s`), an event with a quota of 1000, 30 bookings already paid (changed to `paid` through `psql`), and 500 `pending` bookings that will expire at the same time:

```text
 status  | count
---------+-------
 paid    |    30
 pending |   500
```

After 30 seconds, the number of bookings released according to each server's log:

```text
A released: 363
B released:
```

## Step 14: but something is still missing (2/2)

Server B's log is full of errors, every second:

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

**Now our API can** stop cleanly: running requests finish, the worker stops, and only then does the program exit.

## Step 15: FOR UPDATE SKIP LOCKED

In this step you will make several workers share the work without ever processing the same booking.

**Problem:** two workers release the same booking, and `sold` is lowered twice.

**Use:** in step 13, the worker reads the list of bookings **without a lock**, and only then releases them. Between reading and releasing, another worker reads the same list. The same problem as step 5, now in the worker.

The fix is `SELECT ... FOR UPDATE SKIP LOCKED`:

| Part | Meaning |
| --- | --- |
| `FOR UPDATE` | lock the booking rows it takes, like step 6 |
| `SKIP LOCKED` | rows locked by another transaction are **skipped**, not waited for |

Like two cashiers calling queue numbers: a number already called by cashier one will not be called by cashier two.

## Step 15: the idea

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

Why isn't `FOR UPDATE` alone enough? Without `SKIP LOCKED`, worker B **waits** for A's 100 rows, then finds they are all `expired`. Safe, but B wastes time waiting, and both workers always work on the same rows.

## Step 15: the new ExpireDue

In `internal/repository/booking.go`: add 15 lines, change 14 lines, remove 7 lines.

**Where:** method `BookingGorm.ExpireDue`, method `BookingGorm.release`, function `release` · lines 105–134

**Before**

```go:del=3,6-7,10-14,19,21-32
}

// ExpireDue (simple version): find overdue bookings, then release them one by one
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: return the tickets, delete the seats, mark expired; in one transaction.
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
```

**After**

```go:add=3-5,8-22,29,31-40
}

// ExpireDue takes at most 100 overdue bookings, then releases them, in one transaction.
// FOR UPDATE SKIP LOCKED: rows locked by another worker are skipped, so two workers
// never process the same booking, and never wait for each other.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // events are locked in order from the smallest id: two workers never deadlock each other
			Limit(100).Find(&due).Error
		if err != nil {
			return err
		}
		for _, b := range due {
			if err := release(tx, b); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return 0, err
	}
	return len(due), nil
}

// release: return the tickets, delete the seats, mark expired.
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func release(tx *gorm.DB, b model.Booking) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", model.StatusExpired).Error
}
```

- Finding and releasing now happen in **one transaction**, so the lock is held until all those bookings are released.
- `release` now receives `tx`, instead of opening its own transaction.

## Step 15: Limit and Order

| Part | What it does |
| --- | --- |
| `Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"})` | `FOR UPDATE SKIP LOCKED` at the end of the `SELECT` |
| `Limit(100)` | at most 100 bookings per round, so the transaction doesn't take too long; the rest are taken in the next round |
| `Order("event_id, id")` | all workers lock in the same order (the lesson from step 11) |

## Step 15: run and try it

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

- 355 + 145 = 500: every booking is released exactly once, shared by two workers.
- `sold` equals the number of taken seats (30, from the bookings that are already paid).
- Not a single error in the log.

## Step 15: the logs of both servers

Parts of the logs of server A and B, look at the times:

```text
2026/12/29 15:32:09 expirer: released 100 booking(s)
2026/12/29 15:32:14 expirer: released 4 booking(s)
2026/12/29 15:32:15 expirer: released 100 booking(s)
```

```text
2026/12/29 15:32:14 expirer: released 15 booking(s)
2026/12/29 15:32:15 expirer: released 34 booking(s)
2026/12/29 15:32:16 expirer: released 96 booking(s)
```

In the same second (15:32:14 and 15:32:15), both servers work at the same time, but each gets different bookings. Nobody waits for the other.

## Step 15: but something is still missing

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

## Step 16: paying for a booking (simulated)

In this step you will build `POST /bookings/:id/pay`, which changes a booking to `paid`.

**Problem:** there is no way to pay, so every booking ends up `expired`.

**Use:** we start with a **simulation**: the money counts as received right away. A real payment gateway (a service that processes cards or transfers, for example Midtrans or Xendit) only comes in at step 18. What matters now: a payments table and the flow.

```sql
-- +goose Up
CREATE TABLE payments (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    amount     BIGINT      NOT NULL,
    status     TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE payments;
```

```go
// Payment status
const (
	PaymentSucceeded = "succeeded" // money received
)

// Payment: one payment for one booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // ticket price x number of seats, in rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// ErrNotPayable: the booking cannot be paid, e.g. already paid or already expired
var ErrNotPayable = errors.New("booking cannot be paid")
```

## Step 16: the pay flow

```anim
{
  "title": "POST /bookings/1/pay, simulated version",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "pay request", "sub": "booking 1"},
    {"id": "check", "label": "check booking", "sub": "pending? not expired?"},
    {"id": "price", "label": "compute total", "sub": "price x seats"},
    {"id": "save", "label": "save payment", "sub": "succeeded"},
    {"id": "paid", "label": "booking paid", "sub": "buyer owns seats"}
  ],
  "edges": [
    {"from": "req", "to": "check"},
    {"from": "check", "to": "price"},
    {"from": "price", "to": "save"},
    {"from": "save", "to": "paid"}
  ],
  "steps": [
    {"nodes": ["req"], "text": "The buyer presses Pay for booking 1 (seats 10 and 11)."},
    {"nodes": ["req", "check"], "edges": ["req>check"], "text": "The booking must still be pending and expires_at must not have passed. If not, the answer is 409 not_payable."},
    {"nodes": ["check", "price"], "edges": ["check>price"], "text": "The total is taken from the event price in the database: 2 x 150000 = 300000. Never from the request."},
    {"nodes": ["price", "save"], "edges": ["price>save"], "text": "Simulation: the payment is saved right away with status succeeded."},
    {"nodes": ["save", "paid"], "edges": ["save>paid"], "text": "The booking is changed to paid. Its seats now belong to the buyer, and the worker will not release them."}
  ]
}
```

## Step 16: the Pay service

```go
// Pay (simple version): check the booking, "charge" the money, then mark it paid.
// The money is fake: there is no real payment gateway yet.
func (s *PaymentService) Pay(ctx context.Context, bookingID int64) (model.Payment, error) {
	// 1. the booking must still be pending and not past its deadline
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, model.ErrNotPayable
	}
	// 2. compute the total: ticket price x number of seats
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, err
	}
	// 3. simulation: pretend the money arrives right away
	p := model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	if err := s.payments.Create(ctx, &p); err != nil {
		return model.Payment{}, err
	}
	// 4. booking paid
	return p, s.bookings.SetStatus(ctx, b.ID, model.StatusPaid)
}
```

- A booking can only be paid while it is still `pending` and `expires_at` has not passed.
- The total is the event price times the number of seats. The price is **always** taken from the database, never from the request (a client could send a fake price).
- `SetStatus` is a new method in `BookingRepository`. The handler only does `parseID`, calls `Pay`, then `201`. `ErrNotPayable` is answered with `409 not_payable`.

## Step 16: run and try it (1/2)

We start from a fresh database (the `payments` table is created at start):

```text
2026/12/30 10:07:48 migrate: OK    up 00007_create_payments.sql (9.69ms)
```

From this step on, curl runs with `-s -w ' [%{http_code}]\n'`, so the HTTP status is also printed at the end, for example `[201]`.

Booking 1 has seats 10 and 11 at Konser Senja (2 x 150000):

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/1/pay` | 201 | `{"id":1,"booking_id":1,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[10,11],"status":"paid",...}` |
| `POST /bookings/1/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |
| `POST /bookings/99/pay` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  1 |          1 | 300000 | succeeded
```

- `amount` 300000: computed by the server from the price in the database.
- Paying again is refused with `409`, because booking 1 is no longer `pending`.

## Step 16: run and try it (2/2)

What if the buyer pays **after** the deadline, but the worker hasn't come by yet? The server runs with seats held for 3 seconds and the worker only every 1 minute:

```bash
APP_BOOKING_HOLD_TTL=3s APP_BOOKING_EXPIRE_EVERY=1m go run ./cmd/api
```

| Time | Request | Status | Response |
| --- | --- | --- | --- |
| 10:07:52 | `POST /events/1/bookings` `{"seats":[25]}` | 201 | `{"id":3,...,"status":"pending","expires_at":"2026-12-30T10:07:55.648297169+07:00",...}` |
| 10:07:56 | `POST /bookings/3/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

Booking 3 is still `pending` (the worker hasn't run yet), but `expires_at` 10:07:55 has passed. The `time.Now().After(*b.ExpiresAt)` check in `Pay` refuses it. So we don't depend on when the worker comes by.

## Step 16: but something is still missing

A buyer with a weak signal presses the "Pay" button twice. Two requests for booking 2 (seat 20) leave at almost the same time:

```bash
( curl -s -X POST localhost:8080/bookings/2/pay &
  curl -s -X POST localhost:8080/bookings/2/pay & wait )
```

```text
{"id":2,"booking_id":2,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:50.045688734+07:00"} [201]
{"id":3,"booking_id":2,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:50.04971791+07:00"} [201]
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  2 |          2 | 150000 | succeeded
  3 |          2 | 150000 | succeeded
```

Two payments (number 2 and 3), 4 milliseconds apart. **The buyer is charged twice** for one seat.

## Step 16: why twice?

```anim
{
  "title": "Two clicks read the same booking",
  "layout": "sequence",
  "nodes": [
    {"id": "k1", "label": "click 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "k2", "label": "click 2"}
  ],
  "edges": [
    {"from": "k1", "to": "db", "id": "r1", "label": "read booking 2"},
    {"from": "k2", "to": "db", "id": "r2", "label": "read booking 2"},
    {"from": "db", "to": "k1", "id": "a1", "label": "pending", "dashed": true},
    {"from": "db", "to": "k2", "id": "a2", "label": "pending", "dashed": true},
    {"from": "k1", "to": "db", "id": "w1", "label": "payment 2, paid"},
    {"from": "k2", "to": "db", "id": "w2", "label": "payment 3, paid"}
  ],
  "steps": [
    {"nodes": ["k1", "db"], "edges": ["r1"], "token": {"edge": "r1", "label": "?"}, "text": "The first click reads booking 2."},
    {"nodes": ["k2", "db"], "edges": ["r2"], "token": {"edge": "r2", "label": "?"}, "text": "A few milliseconds later, the second click also reads booking 2. Nobody has written anything yet."},
    {"nodes": ["db", "k1", "k2"], "edges": ["a1", "a2"], "text": "Both see status pending, so both pass the check."},
    {"nodes": ["k1", "db"], "edges": ["w1"], "token": {"edge": "w1", "label": "Rp"}, "text": "The first click saves payment 2 and marks the booking paid."},
    {"nodes": ["k2", "db"], "edges": ["w2"], "token": {"edge": "w2", "label": "Rp"}, "text": "The second click saves payment 3. It already passed the check, so it doesn't know the booking was just paid."}
  ]
}
```

The read-check-write problem again (like step 5), this time with money.

**Now our API can** accept payments, and a paid booking becomes `paid`.

## Step 17: Idempotency-Key

In this step you will make a pay request that is sent many times still pay only **once**.

**Problem:** a double click or an automatic retry creates two payments.

**Use:** the client makes one unique **key** for one intent to pay (for example a UUID), then sends it in the `Idempotency-Key` header. Repeated clicks and retries use the **same** key. The server records that key together with its payment. A later request with the same key doesn't pay again, but gets a **copy of the first answer**. A request like this is called **idempotent**. Stripe and many other payment gateways use this pattern.

| Request | Key | What happens |
| --- | --- | --- |
| first click | `7f3a9c1e-klik` | pay, save key + payment |
| second click, retry | `7f3a9c1e-klik` | no new payment, send a copy |
| another intent to pay | new key | treated as a new request |

## Step 17: the idempotency_keys table

```sql
-- +goose Up
-- one row = one Idempotency-Key that was used, and the payment it created
CREATE TABLE idempotency_keys (
    key        TEXT PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    payment_id BIGINT      REFERENCES payments (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE idempotency_keys;
```

`key TEXT PRIMARY KEY`: a key can only be stored once. This is what protects against simultaneous requests, in the same way as UNIQUE in step 10.

## Step 17: storing the key and the payment together

```go
func (r *PaymentGorm) CreateWithKey(ctx context.Context, key string, p *model.Payment) (bool, error) {
	replayed := false
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT key ... ON CONFLICT DO NOTHING.
		// If another transaction just inserted the same key, PostgreSQL waits until that transaction finishes.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key already exists: return the payment that request created
			old, found, err := findByKey(tx, key)
			if err != nil {
				return err
			}
			if !found {
				return model.ErrKeyReused
			}
			*p, replayed = old, true
			return nil
		}
		// 2. save the payment, then record which key this payment belongs to
		if err := tx.Create(p).Error; err != nil {
			return err
		}
		if err := tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error; err != nil {
			return err
		}
		// 3. booking paid
		return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
	})
	return replayed, err
}
```

- `clause.OnConflict{DoNothing: true}` makes `INSERT ... ON CONFLICT DO NOTHING`: if the key already exists, there is no error, just `RowsAffected == 0`.
- If two transactions insert the same key at the same time, PostgreSQL makes the second one **wait** until the first finishes. After that, the second sees the key already exists, then takes the payment made by the first transaction.
- The key, the payment, and the `paid` status are saved in **one transaction**. A key without a payment, or a payment without a key, is impossible.

## Step 17: service

```go
// Pay pays for a booking once per key. A repeated request with the same key
// gets the same payment (replayed = true), without paying again.
func (s *PaymentService) Pay(ctx context.Context, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. has this key been used? send back the first result
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 2. the booking must still be pending and not past its deadline
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 3. compute the total: ticket price x number of seats
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 4. simulation: pretend the money arrives right away; the key, payment, and paid status are saved together
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: one key is only for one booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}
```

- Step 1 is the fast path: the key was used before, so send the old result right away.
- `sameBooking`: one key is for one booking only. A key used for another booking is answered with `422 idempotency_key_reused`.

## Step 17: handler

```go
func (h *PaymentHandler) pay(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	// a unique key made by the client (e.g. a UUID); a second click or a retry uses the same key
	key := c.GetHeader("Idempotency-Key")
	if key == "" || len(key) > 100 {
		writeError(c, http.StatusBadRequest, "idempotency_key_required", "header Idempotency-Key (1-100 characters) is required")
		return
	}
	p, replayed, err := h.svc.Pay(c.Request.Context(), key, id)
	if err != nil {
		fail(c, err)
		return
	}
	if replayed {
		c.Header("Idempotent-Replayed", "true") // this response is a copy of the first request's
	}
	c.JSON(http.StatusCreated, p)
}
```

The `Idempotent-Replayed: true` header tells the client that this answer is a copy, not a new payment.

## Step 17: the idea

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

## Step 17: run and try it (1/2)

Booking 4 (seat 30). Without the header, the request is refused:

```text
$ curl -X POST localhost:8080/bookings/4/pay
{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}} [400]
```

Two simultaneous clicks with the same key:

```bash
( curl -s -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: 7f3a9c1e-klik' &
  curl -s -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: 7f3a9c1e-klik' & wait )
```

```text
{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.33443464+07:00"} [201]
{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.334434+07:00"} [201]
```

Both are payment **number 4**. Look at `created_at`: the first one is longer (`.33443464`, the time from Go when the payment was made). The second has only 6 digits (`.334434`): it was read from PostgreSQL, so this is the payment already saved, not a new one.

## Step 17: run and try it (2/2)

A retry a little later, with `curl -i` to see the headers:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
Date: Wed, 30 Dec 2026 03:07:59 GMT
Content-Length: 108

{"id":4,"booking_id":4,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.334434+07:00"}
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  4 |          4 | 150000 | succeeded

      key      | booking_id | payment_id
---------------+------------+------------
 7f3a9c1e-klik |          4 |          4
```

Three requests, one payment. Cases of misuse:

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/5/pay` key `7f3a9c1e-klik` | 422 | `{"error":{"code":"idempotency_key_reused","message":"this Idempotency-Key was used for another booking"}}` |
| `POST /bookings/4/pay` key `key-baru` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

A new key doesn't make a booking that is already `paid` payable again: the check from step 16 still applies.

## Step 17: but something is still missing

Our payments are still **pretend**. A buyer with an empty card pays for booking 5 (seat 31):

```bash
curl -X POST localhost:8080/bookings/5/pay -H 'Idempotency-Key: kartu-kosong-1'
```

```text
{"id":5,"booking_id":5,"amount":150000,"status":"succeeded","created_at":"2026-12-30T10:07:59.412294181+07:00"} [201]
```

```text
$ curl localhost:8080/bookings/5
{"id":5,"event_id":1,"quantity":1,"seats":[31],"status":"paid",...} [200]
```

It is `succeeded` right away, and booking 5 becomes `paid`. In the real world, our API doesn't know whether the money arrived. The payment gateway knows, and its answer often comes **seconds or minutes later** (for example after the buyer makes a transfer in a mobile banking app).

**Now our API can** handle double clicks and retries without ever charging twice.

## Step 18: a webhook from the payment gateway

In this step you will receive payment results from the payment gateway through a **webhook**.

**Problem:** our API decides on its own that a payment succeeded.

**Use:** a **webhook** is an address on our API that **another server** calls when something happens. Here: the payment gateway calls `POST /webhooks/payments` when money arrives or is refused. The flow becomes two stages:

1. `POST /bookings/:id/pay` creates a payment with status `pending`. (In a real app, this is also where we ask the payment gateway to create a bill.)
2. When the money arrives or is refused, the payment gateway calls our webhook: "payment 6 `succeeded`".

## Step 18: the webhook flow

```anim
{
  "title": "Paying in two stages",
  "layout": "sequence",
  "nodes": [
    {"id": "u", "label": "buyer"},
    {"id": "api", "label": "our API"},
    {"id": "pg", "label": "gateway", "sub": "Midtrans, Xendit"}
  ],
  "edges": [
    {"from": "u", "to": "api", "id": "pay", "label": "POST /pay"},
    {"from": "api", "to": "u", "id": "pend", "label": "201 pending", "dashed": true},
    {"from": "u", "to": "pg", "id": "money", "label": "send money"},
    {"from": "pg", "to": "api", "id": "hook", "label": "webhook succeeded"},
    {"from": "api", "to": "api", "id": "mark", "label": "payment + booking"},
    {"from": "api", "to": "pg", "id": "ok", "label": "200", "dashed": true}
  ],
  "steps": [
    {"nodes": ["u", "api"], "edges": ["pay"], "token": {"edge": "pay", "label": "6"}, "text": "The buyer presses Pay for booking 6. The API creates payment 6 with status pending."},
    {"nodes": ["api", "u"], "edges": ["pend"], "text": "The answer is 201 with status pending. Booking 6 is also still pending."},
    {"nodes": ["u", "pg"], "edges": ["money"], "token": {"edge": "money", "label": "Rp"}, "text": "The buyer pays at the payment gateway: card, transfer, or e-wallet. It can take a few minutes."},
    {"nodes": ["pg", "api"], "edges": ["hook"], "token": {"edge": "hook", "label": "6"}, "text": "The money arrives. The payment gateway calls POST /webhooks/payments on our API."},
    {"nodes": ["api"], "edges": ["mark"], "text": "The API changes payment 6 to succeeded and booking 6 to paid."},
    {"nodes": ["api", "pg"], "edges": ["ok"], "text": "The 200 answer tells the payment gateway that the webhook was received."}
  ]
}
```

## Step 18: the payment model

In `internal/model/payment.go`: add 8 lines.

**Where:** the `const` block · line 10

**After**

```go:add=3,5
// Payment status
const (
	PaymentPending   = "pending"   // waiting to hear from the payment gateway
	PaymentSucceeded = "succeeded" // money received
	PaymentFailed    = "failed"    // rejected, e.g. insufficient balance
)
```

**Where:** new struct `WebhookEvent` · insert after line 29

**After**

```go:add=3-8
}

// WebhookEvent: the webhook content from the payment gateway
type WebhookEvent struct {
	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
}

var (
	// ErrNotPayable: the booking cannot be paid, e.g. already paid or already expired
```

`oneof=succeeded failed`: any status other than those two fails validation.

## Step 18: Pay creates a pending payment

In `internal/service/payment.go`: add 5 lines, change 2 lines.

**Where:** method `PaymentService.Pay` · lines 46–47

**Before**

```go:del=3-4
		return model.Payment{}, false, err
	}
	// 4. simulation: pretend the money arrives right away; the key, payment, and paid status are saved together
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
```

**After**

```go:add=3-4
		return model.Payment{}, false, err
	}
	// 4. the payment waits to hear from the payment gateway; the key and payment are saved together
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentPending}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
```

**Where:** new method `PaymentService.HandleWebhook` · insert after line 61

**After**

```go:add=3-7
	return p, replayed, nil
}

// HandleWebhook records the payment result sent by the payment gateway
func (s *PaymentService) HandleWebhook(ctx context.Context, ev model.WebhookEvent) (model.Payment, error) {
	return s.payments.Confirm(ctx, ev.PaymentID, ev.Status)
}
```

## Step 18: Confirm

`CreateWithKey` no longer changes the booking to `paid`. `Confirm` does that now, the simplest version first:

```go
// Confirm (simple version): just follow what the webhook says
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.Payment, error) {
	var p model.Payment
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.First(&p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if err := tx.Model(&p).Update("status", status).Error; err != nil {
			return err
		}
		if status == model.PaymentSucceeded { // money received: booking paid
			return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
		}
		return nil
	})
	return p, err
}
```

## Step 18: the webhook handler

```go
// webhook: called by the payment gateway when a payment succeeds or fails
func (h *PaymentHandler) webhook(c *gin.Context) {
	var ev model.WebhookEvent
	if err := c.ShouldBindJSON(&ev); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

The route is registered in `Register`: `r.POST("/webhooks/payments", h.webhook)`.

## Step 18: run and try it

Booking 6 (seats 40 and 41):

| Step | Status | Response |
| --- | --- | --- |
| `POST /bookings/6/pay` key `bayar-6` | 201 | `{"id":6,"booking_id":6,"amount":300000,"status":"pending",...}` |
| `GET /bookings/6` | 200 | `{"id":6,...,"seats":[40,41],"status":"pending",...}` |
| webhook `{"payment_id":6,"status":"succeeded"}` | 200 | `{"id":6,"booking_id":6,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/6` | 200 | `{"id":6,...,"seats":[40,41],"status":"paid",...}` |

After paying, the booking is still `pending`. Only after the webhook arrives does the booking become `paid`. Wrong webhooks:

| Webhook | Status | Response |
| --- | --- | --- |
| `{"payment_id":6,"status":"refunded"}` | 400 | `{"error":{"code":"validation_failed","fields":{"status":"oneof=succeeded failed"},"message":"input is not valid"}}` |
| `{"payment_id":999,"status":"succeeded"}` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

The webhook is sent with plain curl, for example:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -d '{"payment_id":6,"status":"succeeded"}'
```

## Step 18: but something is still missing

**Anyone** can type the curl command above. A prankster books seat 50 (booking 7), presses Pay (payment 7 `pending`), then **doesn't pay**, but sends a webhook themselves:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -d '{"payment_id":7,"status":"succeeded"}'
```

```text
{"id":7,"booking_id":7,"amount":150000,"status":"succeeded",...} [200]
```

```text
$ curl localhost:8080/bookings/7
{"id":7,"event_id":1,"quantity":1,"seats":[50],"status":"paid",...} [200]
```

Seat 50 is paid **without a single cent**. In the server log, this fake webhook can't be told apart from a real one:

```text
[GIN] 2026/12/30 - 10:08:02 | 200 |    3.7ms |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 400 | 82.657µs |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 404 |   1.64ms |       127.0.0.1 | POST     "/webhooks/payments"
[GIN] 2026/12/30 - 10:08:02 | 200 |    3.3ms |       127.0.0.1 | POST     "/webhooks/payments"
```

The first line is from the "payment gateway", the last line from the prankster. Both look exactly the same.

**Now our API can** receive payment results from the payment gateway, and a booking only becomes `paid` after the money really arrives.

## Step 19: HMAC signatures

In this step you will make fake webhooks get refused, with a **signature**.

**Problem:** anyone can call the webhook and mark a payment as succeeded.

**Use:** **HMAC-SHA256** is a way to make a signature from a piece of text with a **secret** that only the payment gateway and our API know. The payment gateway sends that signature in the `X-Webhook-Signature` header. Our API computes it again from the body it received. A match means the sender knows the secret, and the body was not changed on the way.

| What is sent | Can it be made without the secret? |
| --- | --- |
| body `{"payment_id":8,"status":"succeeded"}` | yes, by anyone |
| a matching signature for that body | no |

## Step 19: the idea

```anim
{
  "title": "The signature is made and checked with the same secret",
  "layout": "flow",
  "nodes": [
    {"id": "body", "label": "webhook body", "sub": "payment 8 succeeded"},
    {"id": "sign", "label": "HMAC-SHA256", "sub": "at the gateway"},
    {"id": "sig", "label": "signature", "sub": "7c5db55c..."},
    {"id": "check", "label": "recompute", "sub": "in our API"},
    {"id": "ok", "label": "match?", "sub": "yes: process, no: 401"}
  ],
  "edges": [
    {"from": "body", "to": "sign", "label": "+ secret"},
    {"from": "sign", "to": "sig"},
    {"from": "sig", "to": "check", "label": "header"},
    {"from": "check", "to": "ok"}
  ],
  "steps": [
    {"nodes": ["body"], "text": "The payment gateway prepares the body: payment 8 succeeded."},
    {"nodes": ["body", "sign"], "edges": ["body>sign"], "text": "The body and the secret go into HMAC-SHA256. Only the payment gateway and our API know the secret."},
    {"nodes": ["sign", "sig"], "edges": ["sign>sig"], "text": "The result is 64 hex letters. Change just one letter in the body, and the result changes completely."},
    {"nodes": ["sig", "check"], "edges": ["sig>check"], "text": "The body and the signature are sent together. Our API computes the HMAC again from the body it received, with the same secret."},
    {"nodes": ["check", "ok"], "edges": ["check>ok"], "text": "Same: a real webhook, so it is processed. Different: 401 bad_signature, and the body is not touched at all."}
  ]
}
```

## Step 19: Sign and Verify

```go
// Sign creates the webhook signature: HMAC-SHA256(secret, body), written as hex.
// Only someone who knows the secret can create it. Used by the payment gateway (and cmd/fakepay).
func Sign(secret string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify is used by our API: compute the signature from the body again, then compare it with the one sent
func Verify(secret, signature string, body []byte) error {
	if Sign(secret, body) != signature {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```

- `Sign` is used by the sender (the payment gateway). `Verify` is used by the receiver (our API). Both use the same function, so the result is sure to be the same if the secret and the body are the same.
- `hex.EncodeToString`: the 32 bytes from SHA-256 are written as 64 letters `0-9a-f`, so they can be sent in a header.
- A new package `internal/payment`: signatures are not the job of the handler or the database.

## Step 19: the secret in the config

In `config.yaml`: add 2 lines.

**Where:** the `payment:` section · insert after line 8

**After**

```yaml:add=3-4
  hold_ttl: 10m # seats are held for 10 minutes; after that the booking expires
  expire_every: 30s # how often the worker looks for expired bookings
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # in production set it via the env APP_PAYMENT_WEBHOOK_SECRET
```

In `internal/config/config.go`: add 9 lines.

**Where:** struct `BookingConfig` and struct `PaymentConfig` · insert after line 31

**After**

```go:add=3-6
	HoldTTL     time.Duration `mapstructure:"hold_ttl"` // "10m" automatically becomes 10 * time.Minute
	ExpireEvery time.Duration `mapstructure:"expire_every"`
}

type PaymentConfig struct {
	WebhookSecret string `mapstructure:"webhook_secret"` // secret key shared with the payment gateway
}
```

**Where:** new `const exampleSecret` · insert after line 54

**After**

```go:add=3-5
}

// exampleSecret: the example value in config.yaml. Anyone can read it, so it must not be used.
const exampleSecret = "ganti-dengan-rahasia-webhook-panjang"

// Validate checks every value. All mistakes are collected first,
// so they can be fixed all at once, not one by one.
```

**Where:** method `Config.Validate` · insert after line 68

**After**

```go:add=3-4
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	check(c.Booking.ExpireEvery >= time.Second, "booking.expire_every must be at least 1s (got %s)", c.Booking.ExpireEvery)
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	return errors.Join(errs...) // nil if there are no mistakes
}
```

The server **refuses to run** if the secret is still the example from `config.yaml` or is too short. The real secret is set through env, never written in a file that goes into git. To make a random secret: `openssl rand -hex 32`.

## Step 19: the webhook handler

```go
// webhook: check the signature first, only then trust the content
func (h *PaymentHandler) webhook(c *gin.Context) {
	// the signature is computed from the exact body bytes, so the body is read raw first (max. 64 KiB)
	body, err := io.ReadAll(io.LimitReader(c.Request.Body, 64<<10))
	if err != nil {
		writeError(c, http.StatusBadRequest, "bad_request", "cannot read body")
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Signature"), body)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
		writeError(c, http.StatusUnauthorized, "bad_signature", "invalid webhook signature")
		return
	}
	var ev model.WebhookEvent
	if err := binding.JSON.BindBody(body, &ev); err != nil { // JSON + binding tag validation
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

- The body is read **raw** first with `io.ReadAll`, because the signature is computed from the exact bytes. One different space means a different signature. `io.LimitReader` limits it to 64 KiB.
- Only after the signature matches is the body turned into a struct with `binding.JSON.BindBody` (JSON + `binding` tag validation).
- A wrong signature is answered with `401`, and the reason is written only in the log. `NewPaymentHandler` now receives `cfg.Payment`.

## Step 19: a fake payment gateway

To try it without a real payment gateway, we write a small program `cmd/fakepay` that sends signed webhooks, just like a payment gateway:

```go
func main() {
	url := flag.String("url", "http://localhost:8080/webhooks/payments", "alamat webhook API")
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // the same secret as the API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	answer, _ := io.ReadAll(resp.Body)
	fmt.Printf("sent %s -> %d %s\n", body, resp.StatusCode, answer)
}
```

It uses `payment.Sign` and the same `APP_PAYMENT_WEBHOOK_SECRET` env as the server.

## Step 19: run and try it (1/3)

Without a secret, the server refuses to run:

```text
$ go run ./cmd/api
2026/12/30 10:08:03 config: invalid config:
payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET
exit status 1
```

With a secret (`export APP_PAYMENT_WEBHOOK_SECRET=$(openssl rand -hex 32)`, in the server terminal **and** the fakepay terminal). Booking 8 (seat 60):

| Step | Result |
| --- | --- |
| `POST /bookings/8/pay` key `bayar-8` | 201 `{"id":8,"booking_id":8,"amount":150000,"status":"pending",...}` |
| `go run ./cmd/fakepay -payment 8 -status succeeded` | `sent {"payment_id":8,"status":"succeeded"} -> 200 {"id":8,...,"status":"succeeded",...}` |
| `GET /bookings/8` | 200 `{"id":8,...,"seats":[60],"status":"paid",...}` |

A real webhook is still accepted, like in step 18.

## Step 19: run and try it (2/3)

A signature is not magic. `openssl` can make the same signature, **if** it knows the secret:

```bash
echo -n '{"payment_id":8,"status":"succeeded"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= 7c5db55c261572fb84748b2662c52b2d90624a1e7c6c7fd772a29f5afc65bc30
```

This is what fakepay sends in the `X-Webhook-Signature` header. Without the secret, there is no way to guess it.

## Step 19: run and try it (3/3)

Now the prankster tries again. Booking 9 (seat 61), payment 9 `pending`:

| Attempt | Status | Response |
| --- | --- | --- |
| header `X-Webhook-Signature: 1234abcd`, body of payment 8 | 401 | `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| no signature header | 401 | `{"error":{"code":"bad_signature",...}}` |
| the real signature of payment 8, body changed to `"payment_id":9` | 401 | `{"error":{"code":"bad_signature",...}}` |

```text
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
2026/12/30 10:08:05 webhook rejected: invalid webhook signature: signature mismatch
```

```text
$ curl localhost:8080/bookings/9
{"id":9,"event_id":1,"quantity":1,"seats":[61],"status":"pending",...} [200]
```

The third attempt matters most: a **real** signature that someone has seen, but with the body changed a little, is still refused. Booking 9 is still `pending`.

## Step 19: but something is still missing (1/2)

A signature proves "the payment gateway once made this body". But it does **not** prove **when**. Example: payment 9 uses one bill. The buyer tries a first card (refused), then a second card (succeeds). The payment gateway sends two real webhooks:

```text
$ go run ./cmd/fakepay -payment 9 -status failed
sent {"payment_id":9,"status":"failed"} -> 200 {"id":9,"booking_id":9,"amount":150000,"status":"failed",...}
$ go run ./cmd/fakepay -payment 9 -status succeeded
sent {"payment_id":9,"status":"succeeded"} -> 200 {"id":9,"booking_id":9,"amount":150000,"status":"succeeded",...}
```

Booking 9 is now `paid`. But someone managed to **record** the first webhook (its body and headers), for example from a proxy log:

```bash
echo -n '{"payment_id":9,"status":"failed"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= 8672dc6292cd742e199ae2b6543a1ec70bea308f142a97db8fd42968b8be9766
```

## Step 19: but something is still missing (2/2)

One minute later (10:08:05 → 10:09:05), the recording is sent again **exactly the same**:

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -H 'X-Webhook-Signature: 8672dc6292cd742e199ae2b6543a1ec70bea308f142a97db8fd42968b8be9766' \
  -d '{"payment_id":9,"status":"failed"}'
```

```text
{"id":9,"booking_id":9,"amount":150000,"status":"failed",...} [200]
```

```text
 booking_id | booking_status | payment_id | payment_status
------------+----------------+------------+----------------
          9 | paid           |          9 | failed
```

Accepted, because the signature really is real. Our data now contradicts itself: the booking is `paid`, but its payment is `failed`. Sending a recording again like this is called a **replay attack**, and the recording works **forever**.

**Now our API can** refuse fake webhooks and webhooks whose body was changed.

## Step 20: a timestamp against replay

In this step you will make old recorded webhooks impossible to send again.

**Problem:** the signature from step 19 is valid forever, so a recorded webhook can be sent again at any time.

**Use:** the payment gateway adds the **send time** (a timestamp, in seconds since 1970) in the `X-Webhook-Timestamp` header, and that time **is signed too**: what gets HMAC'd is now `timestamp + "." + body`. Our API refuses a webhook older than the **tolerance** (here 5 minutes). Stripe, Slack, and many other services do it this way.

| The recorder tries | Result |
| --- | --- |
| resend an old recording as is | older than the tolerance: refused |
| swap the timestamp for the current time | the signature no longer matches: refused |

## Step 20: the idea

```anim
{
  "title": "A recorded webhook expires",
  "layout": "sequence",
  "nodes": [
    {"id": "pg", "label": "gateway"},
    {"id": "api", "label": "our API", "sub": "10s tolerance"},
    {"id": "rec", "label": "recorder"}
  ],
  "edges": [
    {"from": "pg", "to": "api", "id": "send", "label": "ts 10:09:08 + sig"},
    {"from": "api", "to": "pg", "id": "ok", "label": "200", "dashed": true},
    {"from": "rec", "to": "api", "id": "old", "label": "replay, 10:09:20"},
    {"from": "api", "to": "rec", "id": "no1", "label": "401: too old", "dashed": true},
    {"from": "rec", "to": "api", "id": "newts", "label": "ts changed"},
    {"from": "api", "to": "rec", "id": "no2", "label": "401: bad sig", "dashed": true}
  ],
  "steps": [
    {"nodes": ["pg", "api"], "edges": ["send"], "token": {"edge": "send", "label": "ts"}, "text": "The payment gateway sends a webhook with timestamp 1798600148 (10:09:08) and a signature over timestamp + body."},
    {"nodes": ["api", "pg"], "edges": ["ok"], "text": "It is 0 seconds old and the signature matches: accepted."},
    {"nodes": ["rec", "api"], "edges": ["old"], "token": {"edge": "old", "label": "ts"}, "text": "The recorder sends the same recording 12 seconds later."},
    {"nodes": ["api", "rec"], "edges": ["no1"], "text": "It is 12 seconds old, more than the 10-second tolerance: 401, without touching any data."},
    {"nodes": ["rec", "api"], "edges": ["newts"], "token": {"edge": "newts", "label": "ts"}, "text": "The recorder swaps the timestamp header for the current time, but the signature is still the old one."},
    {"nodes": ["api", "rec"], "edges": ["no2"], "text": "The signature is computed from the new timestamp, so it doesn't match: 401. Without the secret, the recorder can't make a new one."}
  ]
}
```

## Step 20: the new Sign and Verify

```go
// Sign creates the webhook signature: HMAC-SHA256(secret, timestamp + "." + body), written as hex.
// Only someone who knows the secret can create it. Used by the payment gateway (and cmd/fakepay).
func Sign(secret, timestamp string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(timestamp + "."))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify is used by our API: the signature must match, and the timestamp must not be too old
// (so an old webhook someone recorded cannot be sent again).
func Verify(secret, timestamp, signature string, body []byte, now time.Time, tolerance time.Duration) error {
	sec, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return fmt.Errorf("%w: bad timestamp", model.ErrBadSignature)
	}
	if age := now.Sub(time.Unix(sec, 0)); age > tolerance || age < -tolerance {
		return fmt.Errorf("%w: timestamp too old or in the future", model.ErrBadSignature)
	}
	want := Sign(secret, timestamp, body)
	// hmac.Equal compares in constant time, so it does not leak how many characters match
	if !hmac.Equal([]byte(want), []byte(signature)) {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```

- `Sign` writes `timestamp + "."` first, then the body. The timestamp is signed too, so it can't be swapped.
- A webhook older (or further "in the future") than `tolerance` is refused. The limit into the future helps when the clocks of the two servers differ a little.
- A timestamp that isn't a number (or is missing) is refused with the reason `bad timestamp`.

## Step 20: hmac.Equal, not ==

Look at the last line: `hmac.Equal`, not `!=` like in step 19.

| Attacker's guess | `==` stops at | Time to compare |
| --- | --- | --- |
| `0000...` | letter 1 | fastest |
| `7c00...` | letter 3 | a bit longer |
| `7c5d...` | letter 5 | longer still |

`==` stops at the first different letter. An attacker who sends millions of guesses and measures how long each answer takes can guess the signature **letter by letter**. This is called a **timing attack**. `hmac.Equal` always compares all the letters, so the answer takes the same time for any guess. The rule is easy: always compare secrets (signatures, tokens) with `hmac.Equal`.

## Step 20: config

In `config.yaml`: add 1 line.

**Where:** the `payment:` section · insert after line 10

**After**

```yaml:add=3
payment:
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # in production set it via the env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhooks older than this are rejected
```

In `internal/config/config.go`: add 2 lines, change 1 line.

**Where:** struct `PaymentConfig` · line 36

**Before**

```go:del=2
type PaymentConfig struct {
	WebhookSecret string `mapstructure:"webhook_secret"` // secret key shared with the payment gateway
}
```

**After**

```go:add=2-3
type PaymentConfig struct {
	WebhookSecret    string        `mapstructure:"webhook_secret"` // secret key shared with the payment gateway
	WebhookTolerance time.Duration `mapstructure:"webhook_tolerance"`
}
```

**Where:** method `Config.Validate` · insert after line 78

**After**

```go:add=3
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

## Step 20: handler

In `internal/handler/payment.go`: add 1 line, change 1 line.

**Where:** method `PaymentHandler.webhook` · line 61

**Before**

```go:del=3
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Signature"), body)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
```

**After**

```go:add=3-4
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Timestamp"),
		c.GetHeader("X-Webhook-Signature"), body, time.Now(), h.cfg.WebhookTolerance)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
```

`time.Now()` is passed in from the handler, not called inside `Verify`. That way `Verify` is easy to test with any time.

## Step 20: fakepay

In `cmd/fakepay/main.go`: add 3 lines, change 1 line.

**Where:** function `main` · lines 23–30

**Before**

```go:del=10
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // the same secret as the API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
```

**After**

```go:add=3,8,12-13
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	age := flag.Duration("age", 0, "buat webhook seolah-olah dikirim selama ini yang lalu, contoh 10m")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // the same secret as the API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})
	ts := strconv.FormatInt(time.Now().Add(-*age).Unix(), 10)

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Timestamp", ts)
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, ts, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
```

`-age 10m` makes the webhook look as if it was sent 10 minutes ago, to test refusing old webhooks.

## Step 20: run and try it (1/3)

So we don't have to wait 5 minutes, the server runs with a 10-second tolerance:

```bash
APP_PAYMENT_WEBHOOK_TOLERANCE=10s go run ./cmd/api
```

First, the recording from step 19 ("payment 9 failed", without a timestamp) is sent again:

```text
{"error":{"code":"bad_signature","message":"invalid webhook signature"}} [401]
```

Then the normal flow. Booking 10 (seat 62), payment 10:

| Step | Result |
| --- | --- |
| `go run ./cmd/fakepay -payment 10 -status succeeded` | `sent {"payment_id":10,"status":"succeeded"} -> 200 {"id":10,...,"status":"succeeded",...}` |
| `GET /bookings/10` | 200 `{"id":10,...,"seats":[62],"status":"paid",...}` |
| `go run ./cmd/fakepay -payment 10 -status failed -age 10m` | `sent {"payment_id":10,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

The new webhook is accepted. The "10 minutes ago" webhook is refused, and booking 10 stays `paid`.

## Step 20: run and try it (2/3)

Now we are the recorder. A webhook is made by hand at 10:09:08 (timestamp `1798600148`):

```bash
printf '%s.%s' '1798600148' '{"payment_id":10,"status":"succeeded"}' | openssl dgst -sha256 -hmac "$APP_PAYMENT_WEBHOOK_SECRET"
```

```text
SHA2-256(stdin)= a8d37baa2490a12bc96f467ce8deab7c337f7814257ba566643753d883653df1
```

```bash
curl -X POST localhost:8080/webhooks/payments -H 'Content-Type: application/json' \
  -H 'X-Webhook-Timestamp: 1798600148' \
  -H 'X-Webhook-Signature: a8d37baa2490a12bc96f467ce8deab7c337f7814257ba566643753d883653df1' \
  -d '{"payment_id":10,"status":"succeeded"}'
```

| Time | Sent | Status |
| --- | --- | --- |
| 10:09:08 | the recording, right away | 200 |
| 10:09:20 | exactly the same recording | 401 |
| 10:09:20 | the recording, but with `X-Webhook-Timestamp: 1798600160` (the current time) | 401 |

## Step 20: run and try it (3/3)

The reason for each refusal is in the server log:

```text
2026/12/30 10:09:08 webhook rejected: invalid webhook signature: bad timestamp
2026/12/30 10:09:08 webhook rejected: invalid webhook signature: timestamp too old or in the future
2026/12/30 10:09:20 webhook rejected: invalid webhook signature: timestamp too old or in the future
2026/12/30 10:09:20 webhook rejected: invalid webhook signature: signature mismatch
```

| Log line | From the attempt |
| --- | --- |
| `bad timestamp` | the step 19 recording, without a timestamp header |
| `timestamp too old` (10:09:08) | fakepay `-age 10m` |
| `timestamp too old` (10:09:20) | the recording, 12 seconds later |
| `signature mismatch` | the recording with the timestamp swapped |

The client still only sees `401 bad_signature`. The attacker is not told which part was wrong.

## Step 20: but something is still missing (1/2)

Real payment gateways **often send a webhook more than once** (if our answer is slow, they send it again), and the order is **not guaranteed**. All of these are real webhooks with fresh timestamps, so they pass the check. Booking 11 (seat 63), payment 11:

```text
$ go run ./cmd/fakepay -payment 11 -status succeeded
sent {"payment_id":11,"status":"succeeded"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"succeeded",...}
$ go run ./cmd/fakepay -payment 11 -status succeeded
sent {"payment_id":11,"status":"succeeded"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"succeeded",...}
$ go run ./cmd/fakepay -payment 11 -status failed
sent {"payment_id":11,"status":"failed"} -> 200 {"id":11,"booking_id":11,"amount":150000,"status":"failed",...}
```

```text
{"id":11,"event_id":1,"quantity":1,"seats":[63],"status":"paid",...} [200]
```

```text
 id | booking_id | status
----+------------+--------
 11 |         11 | failed
```

The booking is `paid`, but its payment is `failed`. The same mess as the replay in step 19, this time from valid webhooks.

## Step 20: but something is still missing (2/2)

The second case: the server runs with seats held for 5 seconds (`APP_BOOKING_HOLD_TTL=5s APP_BOOKING_EXPIRE_EVERY=1s`). A buyer books seat 64 (booking 12) and pays (payment 12), but the money only arrives after the deadline:

| Order | Result |
| --- | --- |
| booking 12, seat 64, pay | payment 12 `pending` |
| 8 seconds later, `GET /bookings/12` | `{"id":12,...,"seats":[],"status":"expired",...}` |
| someone else books seat 64 | `{"id":13,...,"seats":[64],"status":"pending",...}` |
| `fakepay -payment 12 -status succeeded` | `-> 200 {"id":12,...,"status":"succeeded",...}` |
| `GET /bookings/12` | `{"id":12,...,"seats":[],"status":"paid",...}` |
| `GET /bookings/13` | `{"id":13,...,"seats":[64],"status":"pending",...}` |

Booking 12 becomes `paid` **with no seats**, because seat 64 already belongs to booking 13. The first buyer paid and got nothing. `Confirm` just follows what the webhook says, without looking at the current status.

**Now our API can** refuse fake webhooks, changed webhooks, and old recorded webhooks.

## Step 21: state machine

In this step you will write **status transition rules**: which status may move to which status.

**Problem:** duplicate webhooks, late webhooks, or webhooks that arrive after a booking expired break the status.

**Use:** bookings and payments are **state machines**: each status may only move to certain statuses. A `paid` booking may not go back to anything. A `failed` payment may not become `succeeded`. Every status change goes through **the same single check**.

| From | May move to | Who moves it |
| --- | --- | --- |
| booking `pending` | `paid`, `expired` | webhook, worker |
| booking `paid` / `expired` | nothing | final status |
| payment `pending` | `succeeded`, `failed`, `refund_needed` | webhook |
| other payments | nothing | final status |

## Step 21: booking statuses

```anim
{
  "title": "Booking statuses and their transitions",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "seats held"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "label": "worker"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "A new booking is always pending: its seats are held until expires_at."},
    {"nodes": ["pending", "paid"], "edges": ["pending>paid"], "text": "A succeeded webhook moves it to paid."},
    {"nodes": ["pending", "expired"], "edges": ["pending>expired"], "text": "If it isn't paid in time, the worker moves it to expired and releases its seats."},
    {"nodes": ["paid", "expired"], "text": "These two are final statuses: no arrows leave them. Booking 12 from step 20 (expired, then paid) can't happen again."}
  ]
}
```

## Step 21: payment statuses

```anim
{
  "title": "Payment statuses and their transitions",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "awaits webhook"},
    {"id": "succeeded", "label": "succeeded", "kind": "end"},
    {"id": "failed", "label": "failed", "kind": "end"},
    {"id": "refund", "label": "refund_needed", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "succeeded", "label": "money in"},
    {"from": "pending", "to": "failed", "label": "refused"},
    {"from": "pending", "to": "refund", "label": "late"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "The payment is created as pending by POST /pay."},
    {"nodes": ["pending", "succeeded"], "edges": ["pending>succeeded"], "text": "The money arrives and the booking is still pending: the payment is succeeded, the booking is paid."},
    {"nodes": ["pending", "failed"], "edges": ["pending>failed"], "text": "The card is refused: the payment is failed. The booking stays pending, and the buyer may try again."},
    {"nodes": ["pending", "refund"], "edges": ["pending>refund"], "text": "The money arrives, but the booking already expired: the payment is refund_needed. The money must be returned, and the booking is not touched."},
    {"nodes": ["succeeded", "failed", "refund"], "text": "Three final statuses. A second succeeded webhook, or a late failed one, can't change them again."}
  ]
}
```

## Step 21: booking rules in the model

In `internal/model/booking.go`: add 12 lines.

**Where:** the `import` block · insert after line 4

**After**

```go:add=3
import (
	"errors"
	"slices"
	"time"
)
```

**Where:** new `var bookingFlow` and new function `CanMove` · insert after line 13

**After**

```go:add=3-13
	StatusExpired = "expired" // not paid in time; its seats have been released
)

// bookingFlow: which statuses a booking may move to from each status (state machine).
// paid and expired are final statuses: they cannot move anywhere.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired},
}

// CanMove: may a booking move from status from to status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: one ticket booking for one event
```

The rules are just **data** (a map from a status to a list of targets). To add a new status later, you only change this map.

## Step 21: payment rules in the model

In `internal/model/payment.go`: add 19 lines.

**Where:** the `import` block · insert after line 4

**After**

```go:add=3
import (
	"errors"
	"slices"
	"time"
)
```

**Where:** the `const` block, new `var paymentFlow`, new function `CanMovePayment` · line 13

**After**

```go:add=3-4,6-15
	PaymentSucceeded = "succeeded" // money received
	PaymentFailed    = "failed"    // rejected, e.g. insufficient balance
	// PaymentRefundNeeded: money came in, but the booking already expired: the money must be returned
	PaymentRefundNeeded = "refund_needed"
)

// paymentFlow: the payment state machine. Only pending may change.
var paymentFlow = map[string][]string{
	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
}

// CanMovePayment: may a payment move from status from to status to?
func CanMovePayment(from, to string) bool {
	return slices.Contains(paymentFlow[from], to)
}

// Payment: one payment for one booking
```

**Where:** new struct `WebhookResult` · insert after line 31

**After**

```go:add=3-8
}

// WebhookResult: the response for the payment gateway. Result "ignored" = a repeated or late webhook.
type WebhookResult struct {
	Result  string  `json:"result"`
	Payment Payment `json:"payment"`
}

// WebhookEvent: the webhook content from the payment gateway
type WebhookEvent struct {
```

`WebhookResult` tells the payment gateway whether this webhook changed something (`updated`) or not (`ignored`).

## Step 21: Confirm follows the state machine

```go
// Confirm follows the state machine. The payment and booking rows are locked (FOR UPDATE),
// so two webhooks for the same payment are processed one at a time.
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error) {
	var out model.WebhookResult
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		p := &out.Payment
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// repeated webhook, or one that arrives after a final status: changes nothing
		if !model.CanMovePayment(p.Status, status) {
			out.Result = "ignored"
			return nil
		}
		if status == model.PaymentSucceeded {
			var b model.Booking
			if err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, p.BookingID).Error; err != nil {
				return err
			}
			if !model.CanMove(b.Status, model.StatusPaid) {
				status = model.PaymentRefundNeeded // booking already expired: its seats may belong to someone else now
			} else if err := tx.Model(&b).Update("status", model.StatusPaid).Error; err != nil {
				return err
			}
		}
		out.Result = "updated"
		return tx.Model(p).Update("status", status).Error
	})
	return out, err
}
```

- The payment row is locked with `FOR UPDATE` (step 6). Two webhooks for the same payment are processed **one at a time**, and the second sees the status the first already changed.
- `CanMovePayment` fails (for example `succeeded` → `succeeded`, or `succeeded` → `failed`): nothing changes, and the answer is `"ignored"`. Still `200`, so the payment gateway stops resending.
- Money arrives for a booking that can no longer become `paid`: the payment is marked `refund_needed`, not `succeeded`. The booking is not touched.

`Pay` uses the same rule too (`model.CanMove(b.Status, model.StatusPaid)`), and the webhook handler now sends `WebhookResult`.

## Step 21: run and try it (1/2)

The server holds seats for 8 seconds (`APP_BOOKING_HOLD_TTL=8s APP_BOOKING_EXPIRE_EVERY=1s`). Booking 14 (seat 70), payment 13. The same webhook is sent twice, then a late "failed":

```text
sent {"payment_id":13,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":13,...,"status":"succeeded",...}}
sent {"payment_id":13,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":13,...,"status":"succeeded",...}}
sent {"payment_id":13,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":13,...,"status":"succeeded",...}}
```

```text
{"id":14,"event_id":1,"quantity":1,"seats":[70],"status":"paid",...} [200]
```

Only the first webhook changed the data (`updated`). The other two are `ignored`: payment 13 stays `succeeded`, and booking 14 stays `paid`. Compare this with payment 11 in step 20, which ended up `failed`.

## Step 21: run and try it (2/2)

Money that arrives late: booking 15 (seat 71), payment 14, then we wait 11 seconds:

```text
$ curl localhost:8080/bookings/15
{"id":15,"event_id":1,"quantity":1,"seats":[],"status":"expired",...} [200]
$ go run ./cmd/fakepay -payment 14 -status succeeded
sent {"payment_id":14,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":14,"booking_id":15,"amount":150000,"status":"refund_needed",...}}
$ curl localhost:8080/bookings/15
{"id":15,"event_id":1,"quantity":1,"seats":[],"status":"expired",...} [200]
```

Booking 15 stays `expired` with `"seats":[]`, and doesn't become `paid` with no seats like booking 12. Its payment is marked `refund_needed`, so the finance team knows whose money must be returned.

## Step 21: but something is still missing

First, a buyer who changes their mind **can't cancel**. They book seats 72 and 73 (booking 16):

```text
$ curl -X POST localhost:8080/bookings/16/cancel
404 page not found [404]
```

The seats stay held until `expires_at` (10 minutes in production), even though someone else may want to buy them.

Second, the status rules exist only in the **Go code**. From `psql` (or from other code that forgets to call `CanMove`), any status is accepted, even one that doesn't exist:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 14;
```

```text
UPDATE 1
```

```text
$ curl localhost:8080/bookings/14
{"id":14,"event_id":1,"quantity":1,"seats":[70],"status":"refunded",...} [200]
```

`refunded` is not in our state machine. Booking 14 now can't move anywhere, but it isn't a final status we know either.

**Now our API can** handle duplicate, late, or out-of-order webhooks without breaking the status.

## Step 22: cancelling, and a CHECK for status

In this step you will add a `cancelled` status through `POST /bookings/:id/cancel`, and make the database guard the list of statuses too.

**Problem:** buyers can't cancel, and the database accepts any status.

**Use:** because the rules are already a state machine, adding `cancelled` takes just **one line** in `bookingFlow`. The checks follow automatically. Then, like step 9, a `CHECK` in the database becomes the last guard against anyone who writes directly.

## Step 22: all booking statuses

```anim
{
  "title": "Booking statuses, now with cancelled",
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
    {"nodes": ["pending", "cancelled"], "edges": ["pending>cancelled"], "text": "New: the buyer can cancel it themselves while it is still pending. Its seats are released right away."},
    {"nodes": ["paid", "cancelled"], "text": "There is no arrow from paid to cancelled: cancelling a booking that is already paid is refused with 409 invalid_transition."},
    {"nodes": ["cancelled"], "text": "The same goes for cancelled to cancelled: cancelling twice is refused. Three final statuses, no arrows leave them."}
  ]
}
```

## Step 22: the new rule

In `internal/model/booking.go`: add 3 lines, change 5 lines.

**Where:** the `const` block and `var bookingFlow` · lines 11–19

**Before**

```go:del=3-5,9,11
// Booking status
const (
	StatusPending = "pending" // seats held, waiting for payment until ExpiresAt
	StatusPaid    = "paid"
	StatusExpired = "expired" // not paid in time; its seats have been released
)

// bookingFlow: which statuses a booking may move to from each status (state machine).
// paid and expired are final statuses: they cannot move anywhere.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired},
}
```

**After**

```go:add=3-6,10,12
// Booking status
const (
	StatusPending   = "pending" // seats held, waiting for payment until ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // not paid in time; its seats have been released
	StatusCancelled = "cancelled" // canceled by the buyer; its seats have been released
)

// bookingFlow: which statuses a booking may move to from each status (state machine).
// paid, expired, and cancelled are final statuses: they cannot move anywhere.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}
```

**Where:** the `var` block · insert after line 55

**After**

```go:add=3-4
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: a status change that is not in bookingFlow, e.g. paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
```

## Step 22: Cancel in the repository

```go
// Cancel: lock the booking, check the state machine, then release its seats
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // e.g. already paid or expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: return the tickets, delete the seats, then change the status (expired or cancelled).
// Same order as Book: the event row first, then the seats, to avoid deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
```

- `release` now receives the target status, so it is shared by the worker (`expired`) and cancelling (`cancelled`).
- The booking is locked with `FOR UPDATE` first, so the worker and a cancel don't release the same seats twice.
- `ErrInvalidTransition` is answered with `409 invalid_transition`.

## Step 22: CHECK for status

```sql
-- +goose Up
-- last line of defense: status may only be one of this list
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
```

The list in `CHECK` is the same as the list of statuses in the model. If a new status comes later, both change together: the model in the code, the CHECK through a new migration.

## Step 22: run and try it (1/3)

The step 22 server is started on the same database:

```text
$ go run ./cmd/api
2026/12/30 10:09:46 migrate: partial migration error (type:sql,version:9): ERROR: check constraint "bookings_status_check" of relation "bookings" is violated by some row (SQLSTATE 23514)
exit status 1
```

**It fails**, and this is the step 9 lesson again: a `CHECK` can't be added while some row breaks it. Which row?

```sql
SELECT id, status FROM bookings WHERE status NOT IN ('pending', 'paid', 'expired', 'cancelled');
```

```text
 id |  status
----+----------
 14 | refunded
```

It is booking 14, which we broke with `psql` in step 21. Put it back to its real status:

```sql
UPDATE bookings SET status = 'paid' WHERE id = 14;
```

```text
UPDATE 1
```

Then start it again:

```text
2026/12/30 10:09:47 migrate: OK    up 00009_add_status_checks.sql (3.29ms)
```

A migration that failed is not recorded, so goose tries it again, and this time it works. In production, always check the data first before adding a `CHECK`.

## Step 22: run and try it (2/3)

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[74,75]}` | 201 | `{"id":17,...,"seats":[74,75],"status":"pending",...}` |
| `POST /bookings/17/cancel` | 200 | `{"id":17,...,"seats":[],"status":"cancelled",...}` |
| `POST /bookings/17/cancel` | 409 | `{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}}` |
| `POST /bookings/14/cancel` (already `paid`) | 409 | `{"error":{"code":"invalid_transition",...}}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[10,11,20,30,31,40,41,50,60,61,62,63,70,72,73]}` |

- Seats 74 and 75 are not in the `taken` list: they are free again right away.
- Cancelling twice, or cancelling a `paid` booking, is refused by the same `CanMove`.

## Step 22: run and try it (3/3)

From `psql`, the attempt that worked in step 21 is now refused by the database:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 14;
UPDATE payments SET status = 'done' WHERE booking_id = 14;
```

```text
ERROR:  new row for relation "bookings" violates check constraint "bookings_status_check"
DETAIL:  Failing row contains (14, 1, 1, 2026-12-30 10:09:34.02581+07, refunded, 2026-12-30 10:09:42.023193+07).
ERROR:  new row for relation "payments" violates check constraint "payments_status_check"
DETAIL:  Failing row contains (13, 14, 150000, done, 2026-12-30 10:09:34.04896+07).
```

The Go code guards **transitions** (from where to where). `CHECK` guards **values** (only known statuses). They complete each other.

## Step 22: but something is still missing

A buyer opens the pay page in **two tabs**. Each tab makes its own Idempotency-Key (`tab-1` and `tab-2`), so by step 17 they are two different requests. Booking 18 (seat 80):

```text
{"id":15,"booking_id":18,"amount":150000,"status":"pending",...} [201]
{"id":16,"booking_id":18,"amount":150000,"status":"pending",...} [201]
```

The buyer pays in both tabs, and the payment gateway sends two webhooks:

```text
sent {"payment_id":15,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":15,...,"status":"succeeded",...}}
sent {"payment_id":16,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":16,...,"status":"refund_needed",...}}
```

```text
 id | booking_id | amount |    status
----+------------+--------+---------------
 15 |         18 | 150000 | succeeded
 16 |         18 | 150000 | refund_needed
```

The state machine keeps the data from breaking (the second payment is marked `refund_needed`), but the money **was already charged twice**. It is better if the second payment is never created.

**Now our API can** cancel bookings, and the database refuses unknown statuses.

## Step 23: one active payment per booking

In this step you will make the database refuse a second payment while the first is still in progress or has succeeded.

**Problem:** two tabs with two keys create two payments for one booking.

**Use:** a **partial unique index**: a UNIQUE rule that only applies to some rows. Here: `booking_id` must be unique **among payments that are `pending` or `succeeded`**. `failed` payments don't count, so a buyer can still try again after a failure.

| Payments of booking 19 | Counted by the index? |
| --- | --- |
| `pending` | yes: only one allowed |
| `succeeded` | yes: only one allowed |
| `failed`, `refund_needed` | no: any number allowed |

```sql
-- +goose Up
-- old data: if a booking has more than one active payment, the first one is kept,
-- the rest are marked refund_needed (the money must be returned)
UPDATE payments p
SET status = 'refund_needed'
WHERE p.status IN ('pending', 'succeeded')
  AND EXISTS (
    SELECT 1 FROM payments q
    WHERE q.booking_id = p.booking_id AND q.status IN ('pending', 'succeeded') AND q.id < p.id
  );

-- a booking may have only one payment that is in progress or has succeeded
CREATE UNIQUE INDEX payments_one_active_per_booking
    ON payments (booking_id) WHERE status IN ('pending', 'succeeded');

-- +goose Down
DROP INDEX payments_one_active_per_booking;
```

The first part cleans up old data first (the lesson from steps 9 and 22: an index can't be created while some data breaks it).

## Step 23: translating the error

In `internal/repository/payment.go`: add 5 lines, change 2 lines.

**Where:** method `PaymentGorm.CreateWithKey` · lines 71–72

**Before**

```go:del=3-4
			return nil
		}
		// 2. save the payment, then record which key this payment belongs to
		if err := tx.Create(p).Error; err != nil {
			return err
		}
```

**After**

```go:add=3-9
			return nil
		}
		// 2. save the payment, then record which key this payment belongs to.
		// Index payments_one_active_per_booking rejects a second active payment for the same booking.
		err := tx.Create(p).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrPaymentExists // ROLLBACK: this key is undone too, so it can be used again
		}
		if err != nil {
			return err
		}
```

`ErrPaymentExists` is answered with `409 payment_exists`. Because the transaction is ROLLED BACK, the key that was used is cancelled too, so it can be used again later.

## Step 23: run and try it (1/2)

At start, the migration cleans up old data. Booking 2 from step 16 (the double click) had two `succeeded` payments:

```text
2026/12/30 10:09:50 migrate: OK    up 00010_one_active_payment.sql (14.77ms)
```

```text
 id | booking_id |    status
----+------------+---------------
  2 |          2 | succeeded
  3 |          2 | refund_needed
```

The first one is left alone, and the second is marked `refund_needed`. The double payment from step 16 is finally recorded to be returned.

## Step 23: run and try it (2/2)

Two tabs for booking 19 (seat 90):

| Step | Result |
| --- | --- |
| `POST /bookings/19/pay` key `tab-a` | 201 `{"id":17,"booking_id":19,"amount":150000,"status":"pending",...}` |
| `POST /bookings/19/pay` key `tab-b` | 409 `{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}}` |
| `fakepay -payment 17 -status failed` | `-> 200 {"result":"updated","payment":{"id":17,...,"status":"failed",...}}` |
| `POST /bookings/19/pay` key `tab-b` | 201 `{"id":19,"booking_id":19,"amount":150000,"status":"pending",...}` |
| `fakepay -payment 19 -status succeeded` | `-> 200 {"result":"updated","payment":{"id":19,...,"status":"succeeded",...}}` |
| `GET /bookings/19` | 200 `{"id":19,...,"seats":[90],"status":"paid",...}` |

```text
 id | booking_id |  status
----+------------+-----------
 17 |         19 | failed
 19 |         19 | succeeded
```

The second tab is refused while the first payment is still in progress. After the first payment fails, trying again is allowed, and it works. (Number 18 is skipped because an `INSERT` that was rolled back still uses up one number from `BIGSERIAL`.)

## Step 23: tried directly in psql

The guard is in the database, not in Go. The proof: in a new database with the step 23 migrations (`booking_s23`), booking 1 already has a `succeeded` payment. Then we write directly with psql, without going through the API:

```bash
psql "postgres://booking:booking@127.0.0.1:15434/booking_s23" \
  -c "INSERT INTO payments (booking_id, amount, status) VALUES (1, 150000, 'pending')"
```

```text
ERROR:  duplicate key value violates unique constraint "payments_one_active_per_booking"
DETAIL:  Key (booking_id)=(1) already exists.
```

| Status written | Result |
| --- | --- |
| `pending` | `ERROR: duplicate key ... "payments_one_active_per_booking"` |
| `failed` | `INSERT 0 1` |
| `refund_needed` | `INSERT 0 1` |

This index only applies to `pending` and `succeeded` rows (`WHERE status IN (...)`). There can be any number of payments that failed or must be refunded.

## Step 23: but something is still missing

The booking and payment flow is now safe. Now look at **who** uses it. A buyer books seats 95 and 96 (booking 20). Someone else, just by guessing the number:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/20` | 200 | `{"id":20,...,"seats":[95,96],"status":"pending",...}` |
| `POST /bookings/20/cancel` | 200 | `{"id":20,...,"seats":[],"status":"cancelled",...}` |
| `POST /events` `{"name":"Konser Palsu",...,"price":1000,"quota":5}` | 201 | `{"id":3,"name":"Konser Palsu",...,"price":1000,"quota":5,"sold":0,"version":1}` |

A stranger can see and **cancel** someone else's booking, and anyone can create an event. Our API doesn't know **who** sent the request.

**Now our API can** make sure a booking has only one payment that is in progress or has succeeded.

## Step 24: register and login

In this step you will create user accounts: sign up with an email and password, then log in to get a **token**.

**Problem:** the API doesn't know who is booking, so anyone can see and cancel someone else's booking.

**Use:** it works the same way as in the [Online Shop API](#dari-nol--slides) steps 29 to 32. The full explanation is in [JWT: Introduction](#jwt--pengantar). In short:

| Part | What it does |
| --- | --- |
| **bcrypt** hash | the password is never stored as is; only its scrambled result is stored |
| **JWT** token | a "pass card" from the server: it holds the user id and an expiry time, signed with HMAC like the webhook in step 19 |

In this step we make the accounts and the token first. Using the token to guard routes comes in step 25.

## Step 24: the users table

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```

`email ... UNIQUE`: one email for only one account, guarded by the database like the seats in step 10.

## Step 24: the user model

```go
// User: a buyer account
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"` // bcrypt hash; never sent to the client
	CreatedAt    time.Time `json:"created_at"`
}

// RegisterInput: bcrypt only reads the first 72 bytes, so the password is limited to 72
type RegisterInput struct {
	Email    string `json:"email" binding:"required,email,max=254"`
	Password string `json:"password" binding:"required,min=8,max=72"`
}

type LoginInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required"`
}

var (
	ErrEmailTaken = errors.New("email already registered")
	ErrBadLogin   = errors.New("wrong email or password")
)
```

- `json:"-"`: the password hash is never sent to the client.
- `max=72`: bcrypt only reads the first 72 bytes. Longer passwords are refused, so nobody thinks the rest is checked too.

## Step 24: AuthService

```go
func (s *AuthService) Register(ctx context.Context, in model.RegisterInput) (model.User, error) {
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(strings.TrimSpace(in.Email)), PasswordHash: string(hash)}
	err = s.users.Create(ctx, &u)
	return u, err
}

// Login returns a token if the email and password match
func (s *AuthService) Login(ctx context.Context, in model.LoginInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(strings.TrimSpace(in.Email)))
	if errors.Is(err, model.ErrNotFound) {
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password)) // same work, result thrown away
		return "", model.ErrBadLogin
	}
	if err != nil {
		return "", err
	}
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", model.ErrBadLogin
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // user id
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
}
```

- The email is cleaned up (`ToLower`, `TrimSpace`) before it is stored and searched, so `Budi@Example.com` and `budi@example.com` count as the same.
- An email that isn't registered still runs `bcrypt` with a fake hash (`dummyHash`). Without this, a login with an unregistered email answers much faster, and an attacker can guess which emails are registered.
- The token holds `sub` (the user id), `iat` (when it was made), and `exp` (expiry, 15 minutes), signed with HMAC-SHA256.

## Step 24: config

In `config.yaml`: add 3 lines.

**Where:** the `auth:` section · insert after line 11

**After**

```yaml:add=3-5
  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # in production set it via the env APP_PAYMENT_WEBHOOK_SECRET
  webhook_tolerance: 5m # webhooks older than this are rejected
auth:
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # in production set it via the env APP_AUTH_SECRET
  token_ttl: 15m # tokens are valid for 15 minutes
```

In `internal/config/config.go`: add 3 lines.

**Where:** method `Config.Validate` · insert after line 80

**After**

```go:add=3-5
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	check(c.Auth.Secret != exampleJWTSecret, "auth.secret is still the example from config.yaml: set APP_AUTH_SECRET")
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

`auth.secret` is checked at start like the webhook secret: at least 32 characters, and not the example from `config.yaml`. Set it through `APP_AUTH_SECRET`.

## Step 24: handler and routes

```go
func (h *AuthHandler) Register(r *gin.Engine) {
	r.POST("/auth/register", h.register)
	r.POST("/auth/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.RegisterInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusCreated, u)
}

func (h *AuthHandler) login(c *gin.Context) {
	var in model.LoginInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"token": token}) // the client sends this token in the Authorization header
}
```

`UserGorm.Create` turns a UNIQUE violation (`23505`) into `ErrEmailTaken`, and `fail` answers it with `409 email_taken`. A wrong login is answered with `401 bad_login`.

## Step 24: run and try it (1/3)

A new database. With the step 23 code, one booking is made first (booking 1, seat 1), before there are any accounts. Then the step 24 server, without a secret:

```text
$ go run ./cmd/api
2026/12/30 10:20:24 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
exit status 1
```

With `export APP_AUTH_SECRET=$(openssl rand -hex 32)`:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `budi@example.com`, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"2026-12-30T10:20:25.838342092+07:00"}` |
| `POST /auth/register` `Budi@Example.com`, `lainlagi99` | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` `ani@example.com`, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/register` `bukan-email`, `rahasia123` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email"},...}}` |
| `POST /auth/register` `ani@example.com`, `rahasiaani` | 201 | `{"id":3,"email":"ani@example.com",...}` |

The second row: capital letters still count as budi's email. Ani gets id 3: id 2 was used up by the `INSERT` that UNIQUE refused.

## Step 24: run and try it (2/3)

What is stored in the database:

```sql
SELECT id, email, left(password_hash, 29) AS hash_awal, length(password_hash) AS panjang FROM users ORDER BY id;
```

```text
 id |      email       |           hash_awal           | panjang
----+------------------+-------------------------------+---------
  1 | budi@example.com | $2a$10$VPstECo92DVdaFpV0Ttbve |      60
  3 | ani@example.com  | $2a$10$XoqJP1lbkwQQSCfuOuJXv. |      60
```

There is no `rahasia123` anywhere. `$2a$` = bcrypt, `10` = the difficulty level (`DefaultCost`), then a random salt and the result, 60 characters in total.

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjAxNzI2LCJpYXQiOjE3OTg2MDA4MjZ9.kGXHXcluAYjVVrj_d4Lf2aRSxijo-5A4D4cFaXRfiaM"}` |

The token has three parts separated by dots. The middle part is just base64, so anyone can read it:

```text
$ echo '<token>' | cut -d. -f2 | tr '_-' '/+' | base64 -d
{"sub":"1","exp":1798601726,"iat":1798600826}
```

`exp - iat` = 900 seconds = 15 minutes, matching `token_ttl`. Because anyone can read its content, a token must not hold secrets. What makes it safe is the third part: the signature.

## Step 24: run and try it (3/3)

Can an attacker tell which emails are registered from how long a login takes to answer? Three wrong passwords for budi, then three emails that don't exist:

```bash
for i in 1 2 3; do curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah123"}'; done
```

| Email | Try 1 | Try 2 | Try 3 |
| --- | --- | --- | --- |
| `budi@example.com` (registered) | 401, 0.049885s | 401, 0.052460s | 401, 0.051010s |
| `tidakada@example.com` | 401, 0.053663s | 401, 0.052616s | 401, 0.053080s |

The answers and their timing are the same (about 50 ms, the bcrypt time). That is the work of `dummyHash`.

## Step 24: but something is still missing

The token is made, but **nobody checks it**:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[2]}` without a token | 201 | `{"id":2,"event_id":1,"quantity":1,"seats":[2],"status":"pending",...}` |
| same, `{"seats":[3]}` with budi's token | 201 | `{"id":3,"event_id":1,"quantity":1,"seats":[3],"status":"pending",...}` |
| same, `{"seats":[4]}` with `Authorization: Bearer ngawur` | 201 | `{"id":4,"event_id":1,"quantity":1,"seats":[4],"status":"pending",...}` |

All three are exactly the same. Booking 3 is not recorded as budi's, and even the nonsense token is accepted. There isn't even a column to record who owns a booking.

**Now our API can** register users with safe passwords, and give a token at login.

## Step 25: login required to book

In this step you will require a valid token to book, see, cancel, and pay for a booking, and record the **owner** of every booking.

**Problem:** the token is ignored, and bookings have no owner.

**Use:** a **middleware** checks the token before the handler runs. If it isn't valid, the request stops there with `401`. If it is valid, the user id is stored in the context, and the service records it in the booking.

```anim
{
  "title": "The token is used on every request",
  "layout": "sequence",
  "nodes": [
    {"id": "c", "label": "client"},
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "c", "to": "mw", "id": "req", "label": "Bearer token"},
    {"from": "mw", "to": "mw", "id": "chk", "label": "signature, exp"},
    {"from": "mw", "to": "c", "id": "no", "label": "401", "dashed": true},
    {"from": "mw", "to": "h", "id": "ok", "label": "userID = 1"},
    {"from": "h", "to": "c", "id": "res", "label": "201, user_id 1", "dashed": true}
  ],
  "steps": [
    {"nodes": ["c", "mw"], "edges": ["req"], "token": {"edge": "req", "label": "JWT"}, "text": "The client sends the token from login in the header Authorization: Bearer <token>."},
    {"nodes": ["mw"], "edges": ["chk"], "text": "The middleware computes the signature again with auth.secret, then checks exp."},
    {"nodes": ["mw", "c"], "edges": ["no"], "text": "Wrong signature, expired token, or no token: it stops here with 401. The handler never runs."},
    {"nodes": ["mw", "h"], "edges": ["ok"], "token": {"edge": "ok", "label": "1"}, "text": "Valid token: the user id (sub) is stored with c.Set, then c.Next() runs the handler."},
    {"nodes": ["h", "c"], "edges": ["res"], "text": "The handler reads that id with middleware.UserID(c), and the new booking is recorded as owned by user 1."}
  ]
}
```

## Step 25: the owner column

```sql
-- +goose Up
-- booking owner; NULL for old bookings made before login existed
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
```

`user_id` may be `NULL`, for old bookings made before there was a login.

In `internal/model/booking.go`: add 1 line.

**Where:** struct `Booking` · insert after line 31

**After**

```go:add=3
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // booking owner; nil for old bookings
	Quantity  int        `json:"quantity"`       // number of tickets in this booking
	Seats     []int      `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
```

## Step 25: ParseToken and the middleware

```go
// ParseToken checks the token's signature and expiry, then returns the user id
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- `WithValidMethods([]string{"HS256"})` rejects tokens with another algorithm, including `none` (a token without a signature).
- `WithExpirationRequired` rejects tokens without `exp`.

```go
// RequireLogin: routes behind it are only for requests with a valid Authorization: Bearer <token> header
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
		c.Set("userID", id) // read by handlers via UserID(c)
		c.Next()
	}
}

// UserID: the id of the logged-in user (set by RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
```

`strings.CutPrefix` separates the word `Bearer ` from the token. A header without `Bearer ` is refused too.

## Step 25: routes behind the middleware (1/2)

In `internal/handler/booking.go`: add 2 lines, change 5 lines.

**Where:** the `import` block · insert after line 7

**After**

```go:add=3
	"github.com/gin-gonic/gin"

	"booking/internal/middleware"
	"booking/internal/model"
	"booking/internal/service"
```

**Where:** method `BookingHandler.Register` · lines 20–24

**Before**

```go:del=3-4,6-7
}

func (h *BookingHandler) Register(r *gin.Engine) {
	r.POST("/events/:id/bookings", h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings/:id", h.get)
	r.POST("/bookings/:id/cancel", h.cancel)
}
```

**After**

```go:add=3-5,7-8
}

// Register: booking, viewing, and canceling bookings require login (auth middleware)
func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings/:id", auth, h.get)
	r.POST("/bookings/:id/cancel", auth, h.cancel)
}
```

**Where:** method `BookingHandler.book` · line 37

**Before**

```go:del=3
		return
	}
	b, err := h.svc.Book(c.Request.Context(), eventID, in)
	if err != nil {
		fail(c, err)
```

**After**

```go:add=3
		return
	}
	b, err := h.svc.Book(c.Request.Context(), middleware.UserID(c), eventID, in)
	if err != nil {
		fail(c, err)
```

## Step 25: routes behind the middleware (2/2)

In `cmd/api/main.go`: add 2 lines, change 3 lines.

**Where:** function `main` · lines 52–60

**Before**

```go:del=3,10-11
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
	auth := handler.NewAuthHandler(service.NewAuthService(repository.NewUserGorm(db), cfg.Auth))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.Default()
	auth.Register(r)
	events.Register(r)
	bookings.Register(r)
	payments.Register(r)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

**After**

```go:add=3-4,9,12-13
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
	authSvc := service.NewAuthService(repository.NewUserGorm(db), cfg.Auth)
	auth := handler.NewAuthHandler(authSvc)
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.Default()
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
	events.Register(r)
	bookings.Register(r, requireLogin)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

`PaymentHandler.Register` gets the same middleware, and `Book` in the service receives `userID` and puts it in `Booking.UserID`. `GET /events/:id/seats` stays open: anyone may see the free seats.

## Step 25: run and try it (1/3)

At start, the migration adds the column. Old bookings have no owner:

```text
2026/12/30 10:20:28 migrate: OK    up 00012_add_booking_owner.sql (3.62ms)
```

```text
 id | user_id | status
----+---------+---------
  1 |         | pending
  2 |         | pending
  3 |         | pending
  4 |         | pending
```

Budi logs in, then books seat 10:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /events/1/bookings` budi's token | 201 | `{"id":5,"event_id":1,"user_id":1,"quantity":1,"seats":[10],"status":"pending",...}` |
| `GET /bookings/5` budi's token | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[10],...}` |
| `GET /events/1/seats` without a token | 200 | `{"event_id":1,"taken":[1,2,3,4,10]}` |

Booking 5 is recorded as owned by user 1 (`"user_id":1`).

## Step 25: run and try it (2/3)

Wrong tokens, all for `GET /bookings/5`:

| `Authorization` header | Status |
| --- | --- |
| none | 401 |
| budi's token, without the word `Bearer ` | 401 |
| `Bearer xxx.yyy.zzz` | 401 |
| `Bearer` + a self-made token: content `{"sub":"1",...}`, signed with a guessed secret | 401 |
| `Bearer` + a `{"alg":"none"}` token without a signature | 401 |

All of them are answered with `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}`. The fourth row matters most: anyone can write the token's content (`sub` 1 = budi), but without `auth.secret` the signature doesn't match. The fifth row is refused by `WithValidMethods`.

## Step 25: run and try it (3/3)

An expired token. The server runs with tokens that are valid for 3 seconds:

```bash
APP_AUTH_TOKEN_TTL=3s go run ./cmd/api
```

| Time | Request (budi's new token) | Status |
| --- | --- | --- |
| right after login | `GET /bookings/5` | 200 |
| 4 seconds later | `GET /bookings/5` | 401 |

The same token is refused after `exp` has passed. The buyer must log in again.

## Step 25: but something is still missing

Logging in is not enough. Ani logs in with her own account (a valid token), then opens budi's booking:

| Request (ani's token) | Status | Response |
| --- | --- | --- |
| `GET /bookings/5` | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[10],"status":"pending",...}` |
| `POST /bookings/5/cancel` | 200 | `{"id":5,"event_id":1,"user_id":1,...,"seats":[],"status":"cancelled",...}` |
| `GET /bookings/1` | 200 | `{"id":1,"event_id":1,"user_id":null,...,"seats":[1],...}` |

Ani **cancels budi's booking**, even though the answer itself says `"user_id":1`. Our API knows **who** sent the request, but doesn't check yet whether the booking is **theirs**.

**Now our API can** refuse requests without a valid token, and record the owner of every new booking.

## Step 26: only the booking owner

In this step you will make sure only the owner can see, cancel, and pay for a booking.

**Problem:** ani can cancel budi's booking.

**Use:** an **ownership** check: does **this** booking belong to **this** user? A middleware can't answer that, because it has to read the booking from the database first. So it belongs in the service.

| Request | Checked by | Question |
| --- | --- | --- |
| all booking routes | middleware (step 25) | logged in? |
| `GET`, `cancel`, `pay` for one booking | service (this step) | is this booking theirs? |

## Step 26: ownership in the service

In `internal/service/booking.go`: add 15 lines, change 3 lines.

**Where:** method `BookingService.Get`, new method `BookingService.Get`, method `BookingService.ListMine`, … · lines 30–35

**Before**

```go:del=3-4,8
}

func (s *BookingService) Get(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Get(ctx, id)
}

// Cancel: only pending bookings may be canceled (see model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	return s.bookings.Cancel(ctx, id)
}
```

**After**

```go:add=3-16,20-23
}

// Get: someone else's booking gets "not found" (404), so we do not leak whether that id is in use
func (s *BookingService) Get(ctx context.Context, userID, id int64) (model.Booking, error) {
	b, err := s.bookings.Get(ctx, id)
	if err != nil {
		return model.Booking{}, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

func (s *BookingService) ListMine(ctx context.Context, userID int64) ([]model.Booking, error) {
	return s.bookings.ListByUser(ctx, userID)
}

// Cancel: only pending bookings may be canceled (see model.CanMove)
func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
	if _, err := s.Get(ctx, userID, id); err != nil { // owner only
		return model.Booking{}, err
	}
	return s.bookings.Cancel(ctx, id)
}
```

- A booking owned by someone else gets a **404**, not a 403. With a 403, an attacker learns that a booking with that number exists.
- Old bookings (`user_id` `NULL`) have no owner, so nobody can open them through the API.
- `Cancel` calls `Get` first, so the ownership rule is written only once.

## Step 26: Pay

`Pay` in `PaymentService` gets the same check as its first step:

In `internal/service/payment.go`: add 8 lines, change 2 lines.

**Where:** method `PaymentService.Pay` · lines 24–25

**Before**

```go:del=3-4
// Pay creates a payment (status pending) once per key. A repeated request with the same key
// gets the same payment (replayed = true). The result comes later via webhook.
func (s *PaymentService) Pay(ctx context.Context, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. has this key been used? send back the first result
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
```

**After**

```go:add=3-12
// Pay creates a payment (status pending) once per key. A repeated request with the same key
// gets the same payment (replayed = true). The result comes later via webhook.
func (s *PaymentService) Pay(ctx context.Context, userID int64, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. only the booking owner may pay for it
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.UserID == nil || *b.UserID != userID {
		return model.Payment{}, false, model.ErrNotFound
	}
	// 2. has this key been used? send back the first result
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
```

## Step 26: the booking list

New route `GET /bookings`: the list of bookings owned by the logged-in user.

```go
func (r *BookingGorm) ListByUser(ctx context.Context, userID int64) ([]model.Booking, error) {
	list := []model.Booking{}
	if err := r.db.WithContext(ctx).Where("user_id = ?", userID).Order("id DESC").Find(&list).Error; err != nil {
		return nil, err
	}
	// all seats in one query (not one query per booking)
	var seats []model.Seat
	ids := make([]int64, len(list))
	for i, b := range list {
		ids[i] = b.ID
	}
	if err := r.db.WithContext(ctx).Where("booking_id IN ?", ids).Order("seat_no").Find(&seats).Error; err != nil {
		return nil, err
	}
	for i := range list {
		list[i].Seats = []int{}
		for _, s := range seats {
			if s.BookingID == list[i].ID {
				list[i].Seats = append(list[i].Seats, s.SeatNo)
			}
		}
	}
	return list, nil
}
```

The seats of all the bookings are fetched in **one** query (`WHERE booking_id IN ...`), not one query per booking. With 50 bookings, that is 2 queries, not 51.

## Step 26: run and try it

Budi books seats 20 and 21 (booking 6), and ani books seat 30 (booking 7):

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/6` ani's token | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/6/cancel` ani's token | 404 | `{"error":{"code":"not_found",...}}` |
| `POST /bookings/6/pay` ani's token | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/999` ani's token | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/1` budi's token (old booking) | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/6` budi's token | 200 | `{"id":6,"event_id":1,"user_id":1,"quantity":2,"seats":[20,21],...}` |
| `GET /bookings` ani's token | 200 | `[{"id":7,"event_id":1,"user_id":3,"quantity":1,"seats":[30],...}]` |
| `GET /bookings` budi's token | 200 | `[{"id":6,...,"seats":[20,21],...},{"id":5,...,"seats":[],"status":"cancelled",...}]` |

Compare the first and fourth rows: budi's booking and a booking that doesn't exist get **exactly the same** answer. For ani, budi's booking seems not to exist. Budi's list also shows booking 5, which ani cancelled in step 25: that damage was already done.

## Step 26: but something is still missing

Bookings are now safe. But look at the event routes. With no token at all:

```bash
curl -X POST localhost:8080/events -H 'Content-Type: application/json' \
  -d '{"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5}'
```

```text
{"id":3,"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5,"sold":0,"version":1} [201]
```

Worse, ani (a normal buyer) changes the price of Konser Senja from 150000 to 1000:

| Request | Status | Response |
| --- | --- | --- |
| `PUT /events/1` ani's token, `"price":1000,"version":1` | 200 | `{"id":1,"name":"Konser Senja",...,"price":1000,"quota":100,"sold":7,"version":2}` |

The next buyers pay 1000 rupiah per seat. (We set the price back to 150000, also without a token, and that works too.) Anyone can create and change events.

**Now our API can** keep every booking for its owner only.

## Step 27: admin

In this step you will make sure only an **admin** can create and change events.

**Problem:** normal buyers, even without logging in, can create events and change prices.

**Use:** a **role**: a user is a `customer` or an `admin`. Unlike ownership, a role applies to the **whole route**, and no data needs to be read. So it belongs in a middleware, right after `RequireLogin`.

```sql
-- +goose Up
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
    CONSTRAINT users_role_check CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```

A `role` column with the default value `customer`. `CHECK` refuses any role other than `customer` and `admin`.

## Step 27: the user model

In `internal/model/user.go`: add 7 lines, change 1 line.

**Where:** struct `User` and the `const` block · lines 8–11

**Before**

```go:del=3
)

// User: a buyer account
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"` // bcrypt hash; never sent to the client
	CreatedAt    time.Time `json:"created_at"`
```

**After**

```go:add=3-9,13
)

// User role
const (
	RoleCustomer = "customer" // buyer: only manages their own bookings
	RoleAdmin    = "admin"    // manager: may create and update events
)

// User: a buyer or admin account
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	Role         string    `json:"role" gorm:"default:customer"`
	PasswordHash string    `json:"-"` // bcrypt hash; never sent to the client
	CreatedAt    time.Time `json:"created_at"`
```

## Step 27: the role inside the token

In `internal/service/auth.go`: add 7 lines, change 9 lines.

**Where:** new struct `claims` · insert after line 16

**After**

```go:add=3-8
	"booking/internal/repository"
)

// claims: the token content. Role is stored too, so the middleware does not need to ask the database.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// AuthService: register, login, and JWT tokens
```

**Where:** method `AuthService.Login` and method `AuthService.ParseToken` · lines 55–71

**Before**

```go:del=3,7-8,11-14,17,19
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // user id
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
}

// ParseToken checks the token's signature and expiry, then returns the user id
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

**After**

```go:add=3,7-8,11-14,17,19-20
	}
	now := time.Now()
	c := claims{Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // user id
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(s.secret)
}

// ParseToken checks the token's signature and expiry, then returns the user's id and role
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}
```

The role is stored in the token too, so the middleware doesn't need to read the database on every request. The result: if a user's role is changed, their old token still carries the old role until they log in again.

## Step 27: RequireAdmin

```go
// RequireAdmin goes after RequireLogin: users who are not admins get 403
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": gin.H{
				"code": "forbidden", "message": "admin only",
			}})
			return
		}
		c.Next()
	}
}
```

In `internal/handler/event.go`: add 1 line, change 3 lines.

**Where:** method `EventHandler.Register` · lines 20–24

**Before**

```go:del=3,6-7
}

func (h *EventHandler) Register(r *gin.Engine) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", h.create)
	r.PUT("/events/:id", h.update)
}
```

**After**

```go:add=3-4,7-8
}

// Register: anyone may read events; only admins may create and update them
func (h *EventHandler) Register(r *gin.Engine, login, admin gin.HandlerFunc) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", login, admin, h.create)
	r.PUT("/events/:id", login, admin, h.update)
}
```

## Step 27: middleware order

```anim
{
  "title": "POST /events passes two middlewares",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "POST /events"},
    {"id": "login", "label": "RequireLogin", "sub": "valid token? 401"},
    {"id": "admin", "label": "RequireAdmin", "sub": "admin role? 403"},
    {"id": "h", "label": "create", "sub": "201"}
  ],
  "edges": [
    {"from": "req", "to": "login"},
    {"from": "login", "to": "admin", "label": "role"},
    {"from": "admin", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "text": "A request to create an event comes in to the POST /events route."},
    {"nodes": ["req", "login"], "edges": ["req>login"], "text": "RequireLogin checks the token. Without a valid token: 401, stop."},
    {"nodes": ["login", "admin"], "edges": ["login>admin"], "text": "Valid token: the id and role are stored in the context. RequireAdmin reads that role. Not an admin: 403, stop."},
    {"nodes": ["admin", "h"], "edges": ["admin>h"], "text": "Only an admin reaches the handler. The order matters: RequireAdmin needs the role that RequireLogin fills in."}
  ]
}
```

## Step 27: run and try it (1/2)

After the migration, every user becomes a `customer`:

```text
 id |      email       |   role
----+------------------+----------
  1 | budi@example.com | customer
  3 | ani@example.com  | customer
```

Budi logs in (the old token), then is made an admin through `psql`. An unknown role is refused by CHECK:

```sql
UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';
UPDATE users SET role = 'superadmin' WHERE email = 'ani@example.com';
```

```text
UPDATE 1
ERROR:  new row for relation "users" violates check constraint "users_role_check"
```

| Request `POST /events` "Festival Kopi" | Status | Response |
| --- | --- | --- |
| ani's token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| without a token | 401 | `{"error":{"code":"unauthorized",...}}` |
| budi's old token | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| budi's token after logging in again | 201 | `{"id":4,"name":"Festival Kopi",...,"price":50000,"quota":200,"sold":0,"version":1}` |
| `PUT /events/1` ani's token, `"price":1000` | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |

## Step 27: run and try it (2/2)

Why is budi's old token refused? The content of both tokens:

```text
token lama:            {"role":"customer","sub":"1","exp":1798601739,"iat":1798600839}
token setelah login:   {"role":"admin","sub":"1","exp":1798601739,"iat":1798600839}
```

This is the note on the previous slide: the role is read from the token, not from the database. After 15 minutes at most (`token_ttl`), the old token expires on its own.

An admin is also **not** automatically allowed to open someone else's booking. Ani books seat 40 (booking 8):

```text
$ curl localhost:8080/bookings/8 -H 'Authorization: Bearer <token admin budi>'
{"error":{"code":"not_found","message":"not found"}} [404]
```

The role controls **events**. Ownership from step 26 still controls **bookings**.

## Step 27: but something is still missing

Buyers keep opening the event detail page: everyone choosing a seat calls `GET /events/1` many times. Let's count how many times PostgreSQL reads the `events` table (PostgreSQL's built-in statistics):

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'events';
```

| When | `total_reads` |
| --- | --- |
| before | 32 |
| after 200 `GET /events/1` requests | 232 |

200 requests = **200 database reads**, for exactly the same data. When ticket sales open, thousands of people open the same page, and all of them queue at the database, which is also busy serving bookings.

(PostgreSQL sends these statistics with a small delay, so we wait 12 seconds before each measurement.)

**Now our API can** tell admins and buyers apart: only admins manage events.

## Step 28: a Redis cache for event details

In this step you will keep a copy of the event details in **Redis**, so the next requests don't need to go to the database.

**Problem:** every `GET /events/:id` reads the database.

**Use:** **Redis** is a small database that keeps data in memory, so it is very fast. The pattern is **cache-aside**, the same as in the [Online Shop API](#dari-nol--slides) steps 16 to 18 (full explanation in [Caching: Cache-Aside](#caching--cache-aside)):

| Step | If it is in Redis (HIT) | If it is not (MISS) |
| --- | --- | --- |
| 1 | send the copy from Redis | read from PostgreSQL |
| 2 | done, the database is not touched | save the copy to Redis, with a lifetime (TTL) of 5 seconds |

We start with the simplest version: a copy only disappears when its lifetime runs out.

## Step 28: the idea

```anim
{
  "title": "GET /events/1 with cache-aside",
  "layout": "sequence",
  "nodes": [
    {"id": "api", "label": "API"},
    {"id": "r", "label": "Redis"},
    {"id": "db", "label": "PostgreSQL"}
  ],
  "edges": [
    {"from": "api", "to": "r", "id": "get1", "label": "GET key"},
    {"from": "r", "to": "api", "id": "nil", "label": "empty: MISS", "dashed": true},
    {"from": "api", "to": "db", "id": "sel", "label": "SELECT event 1"},
    {"from": "api", "to": "r", "id": "set", "label": "SET key, 5 sec"},
    {"from": "api", "to": "r", "id": "get2", "label": "GET key again"},
    {"from": "r", "to": "api", "id": "hit", "label": "found: HIT", "dashed": true}
  ],
  "steps": [
    {"nodes": ["api", "r"], "edges": ["get1"], "token": {"edge": "get1", "label": "?"}, "text": "First request: the API asks Redis with the key booking:event:v1:1."},
    {"nodes": ["r", "api"], "edges": ["nil"], "text": "Not there yet. This is a MISS."},
    {"nodes": ["api", "db"], "edges": ["sel"], "token": {"edge": "sel", "label": "SQL"}, "text": "The API reads event 1 from PostgreSQL as usual."},
    {"nodes": ["api", "r"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "The result is saved to Redis as JSON, with a lifetime of 5 seconds."},
    {"nodes": ["api", "r"], "edges": ["get2"], "token": {"edge": "get2", "label": "?"}, "text": "The next request, within 5 seconds: the API asks Redis again."},
    {"nodes": ["r", "api"], "edges": ["hit"], "text": "Found. This is a HIT: the answer comes straight from memory, PostgreSQL is not touched."}
  ]
}
```

## Step 28: Redis config

```bash
go get github.com/redis/go-redis/v9
```

In `config.yaml`: add 4 lines.

**Where:** the `redis:` section and the `cache:` section · insert after line 14

**After**

```yaml:add=3-6
  secret: "ganti-dengan-rahasia-jwt-yang-panjang" # in production set it via the env APP_AUTH_SECRET
  token_ttl: 15m # tokens are valid for 15 minutes
redis:
  addr: "localhost:6379"
cache:
  event_ttl: 5s # short, because the number of tickets sold keeps changing
```

## Step 28: the Redis client in main.go

In `cmd/api/main.go`: add 11 lines, change 1 line.

**Where:** function `main` · lines 48–50

**Before**

```go:del=5
	}

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
```

**After**

```go:add=3-13,16
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// the cache only speeds things up: better to give up fast and go to the database
		DialTimeout: time.Second, ReadTimeout: 200 * time.Millisecond, WriteTimeout: 200 * time.Millisecond,
	})
	defer rdb.Close()
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}
	cache := service.NewEventCache(rdb, cfg.Cache)

	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo, cache))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	payments := handler.NewPaymentHandler(service.NewPaymentService(bookingRepo, eventRepo, repository.NewPaymentGorm(db)), cfg.Payment)
```

- The time limit is short (200 ms). The cache only makes things faster: if Redis is slow, it is better to give up quickly and go to the database.
- `Ping` at start: if Redis can't be reached at all, the server refuses to run, so a wrong address shows up right away.

## Step 28: EventCache

```go
// EventCache: a copy of event details in Redis (cache-aside pattern).
// It lives briefly: after EventTTL, Redis deletes it by itself.
type EventCache struct {
	rdb *redis.Client
	cfg config.CacheConfig
}

func NewEventCache(rdb *redis.Client, cfg config.CacheConfig) *EventCache {
	return &EventCache{rdb: rdb, cfg: cfg}
}

// key: app name prefix + data shape version, e.g. "booking:event:v1:7"
func eventKey(id int64) string {
	return fmt.Sprintf("booking:event:v1:%d", id)
}

// Get: ok = false if it is not in the cache (MISS). A Redis problem also counts as a MISS.
func (c *EventCache) Get(ctx context.Context, id int64) (model.Event, bool) {
	var e model.Event
	data, err := c.rdb.Get(ctx, eventKey(id)).Bytes()
	if err != nil {
		if !errors.Is(err, redis.Nil) { // redis.Nil = the key does not exist yet, that is normal
			log.Printf("cache get %d: %v", id, err)
		}
		return e, false
	}
	return e, json.Unmarshal(data, &e) == nil
}

func (c *EventCache) Set(ctx context.Context, e model.Event) {
	data, err := json.Marshal(e)
	if err == nil {
		err = c.rdb.Set(ctx, eventKey(e.ID), data, c.cfg.EventTTL).Err()
	}
	if err != nil {
		log.Printf("cache set %d: %v", e.ID, err) // a cache failure does not fail the request
	}
}
```

- The key uses the app name and a version as a prefix (`booking:event:v1:7`). If the shape of `Event` changes, switch to `v2`, and old copies are no longer read.
- A Redis problem = treated as a MISS and written to the log. The request is still served from the database.

## Step 28: using the cache in the service

In `internal/service/event.go`: add 10 lines, change 5 lines.

**Where:** struct `EventService` and function `NewEventService` · lines 13–17

**Before**

```go:del=3,6-7
// EventService: business rules for events. Knows nothing about HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}
```

**After**

```go:add=3-4,7-8
// EventService: business rules for events. Knows nothing about HTTP.
type EventService struct {
	repo  repository.EventRepository
	cache *EventCache
}

func NewEventService(repo repository.EventRepository, cache *EventCache) *EventService {
	return &EventService{repo: repo, cache: cache}
}
```

**Where:** method `EventService.Get` · lines 24–25

**Before**

```go:del=3-4
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}
```

**After**

```go:add=3-13
}

// Get: check Redis first (hit = true); if it is not there, go to the database and then save to Redis
func (s *EventService) Get(ctx context.Context, id int64) (e model.Event, hit bool, err error) {
	if cached, ok := s.cache.Get(ctx, id); ok {
		return cached, true, nil
	}
	e, err = s.repo.Get(ctx, id)
	if err != nil {
		return e, false, err
	}
	s.cache.Set(ctx, e)
	return e, false, nil
}
```

## Step 28: the X-Cache header

In `internal/handler/event.go`: add 5 lines, change 1 line.

**Where:** method `EventHandler.get` · lines 42–46

**Before**

```go:del=3
		return
	}
	e, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, e)
}
```

**After**

```go:add=3,8-12
		return
	}
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
	source := "MISS" // from the database
	if hit {
		source = "HIT" // from Redis
	}
	c.Header("X-Cache", source)
	c.JSON(http.StatusOK, e)
}
```

The `X-Cache: HIT` or `MISS` header lets us see where the answer came from.

## Step 28: run and try it (1/3)

Redis must be running first. With a wrong address, the server refuses to run:

```text
$ APP_REDIS_ADDR=127.0.0.1:16399 go run ./cmd/api
redis: 2026/12/30 10:24:06 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16399: i/o timeout
2026/12/30 10:24:06 redis: dial tcp 127.0.0.1:16399: i/o timeout
exit status 1
```

With the right Redis, two requests in a row:

```bash
curl -s -D - localhost:8080/events/1 | grep -E 'X-Cache|"id"'
```

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
X-Cache: HIT
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
```

The content of Redis after the first request:

```text
$ redis-cli GET booking:event:v1:1
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":8,"version":3}
$ redis-cli TTL booking:event:v1:1
5
```

`TTL` 5: Redis will delete it by itself in 5 seconds.

## Step 28: run and try it (2/3)

The same database read count as in step 27:

| When | `total_reads` |
| --- | --- |
| before | 233 |
| after 200 `GET /events/1` requests | 234 |

200 requests, only **1** database read. The rest are HITs from Redis.

## Step 28: run and try it (3/3)

What if Redis goes down **while** the server is running? We stop Redis for a moment:

```text
$ redis-cli PING
Could not connect to Redis at 127.0.0.1:16391: Connection refused
```

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja",...,"sold":8,"version":3}
```

```text
2026/12/30 10:24:35 cache get 1: dial tcp 127.0.0.1:16391: connect: connection refused
2026/12/30 10:24:35 cache set 1: dial tcp 127.0.0.1:16391: connect: connection refused
```

The buyer still gets an answer (from the database), and the problem is written to the log. After Redis is started again, the next requests are `MISS` then `HIT` as usual, without restarting the server.

## Step 28: but something is still missing

At 10:24:42, a new copy is made (`MISS`, `sold` 8). In the same second, ani books seat 50, then admin budi raises the price to 175000:

| Order (10:24:42) | Result |
| --- | --- |
| `GET /events/1` | `MISS`, `"price":150000,...,"sold":8` |
| ani: `POST /events/1/bookings` `{"seats":[50]}` | 201, booking 9 |
| `GET /events/1` | `HIT`, `"price":150000,...,"sold":8` |
| budi: `PUT /events/1` `"price":175000` | 200 `{...,"price":175000,"quota":100,"sold":9,"version":4}` |
| `GET /events/1` | `HIT`, `"price":150000,...,"sold":8` |

The `PUT` answer itself already says `"sold":9` and the new price, but the event page still shows the **old price and old sold**. Only at 10:24:48, after the lifetime runs out:

```text
X-Cache: MISS
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":175000,"quota":100,"sold":9,"version":4}
```

For 5 seconds, buyers see the wrong price. A shorter TTL makes the problem smaller, but also makes the cache less useful.

**Now our API can** serve event details from Redis, without loading the database.

## Step 29: delete the copy when the data changes

In this step you will delete the copy in Redis **every time** an event or its number of sold tickets changes.

**Problem:** after a booking or a price edit, the event page shows old data until the TTL runs out.

**Use:** the code that changes the data knows exactly when the data changes. So right after a successful change, it **throws away** the old copy (invalidation). The next request is always a MISS and reads the new data. The TTL stays as a safety net.

| Who changes it | Deleted after |
| --- | --- |
| `BookingService.Book` | a successful booking (`sold` goes up) |
| `BookingService.Cancel` | a successful cancel (`sold` goes down) |
| `Expirer` | the worker releases a booking (`sold` goes down) |
| `EventService.Update` | an admin edits the event |

The important part: the cache is only for **showing** data. The decision "are there seats left?" is still made by the database inside the conditional `UPDATE` (step 7). A stale cache can never make tickets sell beyond the quota.

## Step 29: the idea

```anim
{
  "title": "A booking deletes the event copy",
  "layout": "sequence",
  "nodes": [
    {"id": "u", "label": "ani"},
    {"id": "api", "label": "API"},
    {"id": "db", "label": "database"},
    {"id": "r", "label": "Redis"}
  ],
  "edges": [
    {"from": "u", "to": "api", "id": "book", "label": "book seat 51"},
    {"from": "api", "to": "db", "id": "tx", "label": "sold 9 to 10"},
    {"from": "api", "to": "r", "id": "del", "label": "DEL key"},
    {"from": "u", "to": "api", "id": "get", "label": "GET /events/1"},
    {"from": "api", "to": "db", "id": "sel", "label": "MISS: SELECT"},
    {"from": "api", "to": "r", "id": "set", "label": "SET sold 10"}
  ],
  "steps": [
    {"nodes": ["u", "api"], "edges": ["book"], "token": {"edge": "book", "label": "51"}, "text": "Ani books seat 51 at event 1. The copy of event 1 (sold 9) is in Redis right now."},
    {"nodes": ["api", "db"], "edges": ["tx"], "token": {"edge": "tx", "label": "tx"}, "text": "The booking transaction COMMITs: sold in PostgreSQL becomes 10. The copy in Redis is now stale."},
    {"nodes": ["api", "r"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "Right after the booking succeeds, BookingService calls Forget: the key booking:event:v1:1 is deleted."},
    {"nodes": ["u", "api"], "edges": ["get"], "text": "Whoever opens the event page next..."},
    {"nodes": ["api", "db"], "edges": ["sel"], "token": {"edge": "sel", "label": "SQL"}, "text": "...gets a MISS, because the key is gone. The data is read from PostgreSQL: sold 10."},
    {"nodes": ["api", "r"], "edges": ["set"], "text": "The new copy (sold 10) is saved. The requests after that are HITs with the right number."}
  ]
}
```

## Step 29: Forget

In `internal/service/cache.go`: add 11 lines, change 1 line.

**Where:** struct `EventCache` · line 17

**Before**

```go:del=2
// EventCache: a copy of event details in Redis (cache-aside pattern).
// It lives briefly: after EventTTL, Redis deletes it by itself.
type EventCache struct {
	rdb *redis.Client
```

**After**

```go:add=2
// EventCache: a copy of event details in Redis (cache-aside pattern).
// It lives briefly, and is deleted every time the number of tickets sold changes.
type EventCache struct {
	rdb *redis.Client
```

**Where:** new method `EventCache.Forget` · insert after line 53

**After**

```go:add=3-13
	}
}

// Forget deletes the event copy; called every time sold or the event content changes
func (c *EventCache) Forget(ctx context.Context, ids ...int64) {
	keys := make([]string, len(ids))
	for i, id := range ids {
		keys[i] = eventKey(id)
	}
	if err := c.rdb.Del(ctx, keys...).Err(); err != nil {
		log.Printf("cache forget %v: %v", ids, err)
	}
}
```

`DEL` on a key that doesn't exist is not an error, so it is safe to call at any time.

## Step 29: who calls Forget (1/3)

In `internal/service/event.go`: add 3 lines, change 2 lines.

**Where:** method `EventService.Update` · lines 46–47

**Before**

```go:del=3-4
func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	err := s.repo.Update(ctx, &e)
	return e, err
}
```

**After**

```go:add=3-7
func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	if err := s.repo.Update(ctx, &e); err != nil {
		return e, err
	}
	s.cache.Forget(ctx, id) // event content changed: drop the old copy
	return e, nil
}
```

## Step 29: who calls Forget (2/3)

In `internal/service/booking.go`: add 7 lines, change 3 lines.

**Where:** method `BookingService.Book` · lines 26–27

**Before**

```go:del=3-4
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}
```

**After**

```go:add=3-7
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
		return model.Booking{}, err
	}
	s.cache.Forget(ctx, eventID) // sold changed
	return b, nil
}
```

**Where:** method `BookingService.Cancel` · line 51

**Before**

```go:del=3
		return model.Booking{}, err
	}
	return s.bookings.Cancel(ctx, id)
}
```

**After**

```go:add=3-7
		return model.Booking{}, err
	}
	b, err := s.bookings.Cancel(ctx, id)
	if err == nil {
		s.cache.Forget(ctx, b.EventID) // sold changed
	}
	return b, err
}
```

`Forget` is called **after** the change succeeds, not before. If the copy were deleted before COMMIT, another request could still read the old data and save it to Redis again.

## Step 29: who calls Forget (3/3)

The worker too: `ExpireDue` now returns the released bookings, and `Expirer` deletes the copy of their event:

In `internal/worker/expirer.go`: add 5 lines, change 3 lines.

**Where:** method `Expirer.Run` · lines 32–36

**Before**

```go:del=3,6-7
			return
		case <-ticker.C: // time to work
			n, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
			} else if n > 0 {
				log.Printf("expirer: released %d booking(s)", n)
			}
		}
```

**After**

```go:add=3,6-12
			return
		case <-ticker.C: // time to work
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
				continue
			}
			if len(released) > 0 {
				log.Printf("expirer: released %d booking(s)", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // this event's sold changed
				}
			}
		}
```

## Step 29: run and try it (1/2)

| Order | `X-Cache` | Content |
| --- | --- | --- |
| `GET /events/1` | MISS | `"price":175000,...,"sold":9` |
| `GET /events/1` | HIT | `"price":175000,...,"sold":9` |
| ani books seat 51 (booking 10, 201) | | |
| `redis-cli EXISTS booking:event:v1:1` | | `0` |
| `GET /events/1` | MISS | `"sold":10` |
| `GET /events/1` | HIT | `"sold":10` |
| budi (admin) changes the price back to 150000 (200) | | |
| `GET /events/1` | MISS | `"price":150000,...,"sold":10,"version":5` |
| ani cancels booking 10 (200) | | |
| `GET /events/1` | MISS | `"sold":9` |

`EXISTS` 0: the key was deleted right after the booking. Every change shows up right away, without waiting 5 seconds.

## Step 29: run and try it (2/2)

The cache still works for data that doesn't change:

| When | `total_reads` |
| --- | --- |
| before | 251 |
| after 200 `GET /events/1` requests | 252 |

Still only **1** database read for 200 requests.

## Step 29: but something is still missing

The event "Festival Kopi" (id 4) has 200 seats, none sold yet. Ani writes a small script that sends 100 booking requests, one seat per request, 10 at a time:

```bash
time (seq 1 100 | xargs -P 10 -I{} curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
  -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[{}]}' | sort | uniq -c)
```

```text
    100 201
real	0m0.550s
```

```text
{"id":4,"name":"Festival Kopi",...,"quota":200,"sold":100,"version":1}
```

In **0.55 seconds**, one person holds **half** of the concert's seats. Every booking is valid (she is logged in, the seats are free), but other buyers get no chance. This is how scalpers work with bots.

**Now our API can** serve event details from Redis, and the event page always shows the latest numbers.

## Step 30: rate limit per user

In this step you will limit how many times one user may book per minute.

**Problem:** one user with a script can hold hundreds of seats in a few seconds.

**Use:** a **rate limit**: at most 10 booking requests per minute per user. Anything over that gets **429 Too Many Requests**. The count is stored in Redis (the `redis_rate` library), so it stays correct even when the API runs on several servers. The basics are the same as in the Online Shop API steps 28 and 34 ([Rate Limit: Middleware](#rate-limit--middleware)). Here the limit is **per user**, because the booking routes already require a login.

```anim
{
  "title": "10 bookings per minute, per user",
  "layout": "sequence",
  "nodes": [
    {"id": "ani", "label": "ani's bot"},
    {"id": "mw", "label": "limit"},
    {"id": "r", "label": "Redis"},
    {"id": "budi", "label": "budi"}
  ],
  "edges": [
    {"from": "ani", "to": "mw", "id": "a10", "label": "request 1-10"},
    {"from": "mw", "to": "r", "id": "cnt", "label": "count user:3"},
    {"from": "mw", "to": "ani", "id": "ok", "label": "10 x 201", "dashed": true},
    {"from": "ani", "to": "mw", "id": "a90", "label": "request 11-100"},
    {"from": "mw", "to": "ani", "id": "no", "label": "90 x 429", "dashed": true},
    {"from": "budi", "to": "mw", "id": "b1", "label": "1 request"},
    {"from": "mw", "to": "budi", "id": "bok", "label": "201, 9 left", "dashed": true}
  ],
  "steps": [
    {"nodes": ["ani", "mw"], "edges": ["a10"], "token": {"edge": "a10", "label": "10"}, "text": "Ani's bot sends booking requests. The limit middleware runs after RequireLogin, so it knows this is user 3."},
    {"nodes": ["mw", "r"], "edges": ["cnt"], "text": "Every request is counted in Redis with the key rate:booking:book:user:3."},
    {"nodes": ["mw", "ani"], "edges": ["ok"], "text": "The first ten requests are within the allowance: passed on to the handler, 201."},
    {"nodes": ["ani", "mw"], "edges": ["a90"], "token": {"edge": "a90", "label": "90"}, "text": "The rest arrive in the same minute."},
    {"nodes": ["mw", "ani"], "edges": ["no"], "text": "The allowance is used up: 429, with Retry-After. The handler never runs, the seats are not touched."},
    {"nodes": ["budi", "mw"], "edges": ["b1"], "token": {"edge": "b1", "label": "1"}, "text": "Budi books at the same time. His key is different: rate:booking:book:user:1."},
    {"nodes": ["mw", "budi"], "edges": ["bok"], "text": "Budi's allowance is still full: 201, 9 left. Ani's bot doesn't bother other buyers."}
  ]
}
```

## Step 30: config

```bash
go get github.com/go-redis/redis_rate/v10
```

In `config.yaml`: add 2 lines.

**Where:** the `rate:` section · insert after line 18

**After**

```yaml:add=3-4
cache:
  event_ttl: 5s # short, because the number of tickets sold keeps changing
rate:
  book_per_minute: 10 # one user gets at most 10 booking requests per minute
```

## Step 30: the rate limit middleware

```go
// RateLimitPerUser: one user gets at most perMinute requests per minute for this route.
// Added after RequireLogin, because it needs the user id. The counts are stored in Redis,
// so they stay correct even when the API runs on several servers.
func RateLimitPerUser(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := fmt.Sprintf("booking:%s:user:%d", name, UserID(c)) // redis_rate adds the prefix "rate:"
		res, err := limiter.Allow(c.Request.Context(), key, redis_rate.PerMinute(perMinute))
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis problem: the request is still served
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds until you may try again (rounded up)
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests, try again later",
			}})
			return
		}
		c.Next()
	}
}
```

- One key per route and per user, for example `booking:book:user:3`.
- A Redis problem: the request is still served (**fail-open**). The rate limit protects us, but it must not take down all bookings just because of Redis.
- `X-RateLimit-Remaining` tells the remaining allowance, `Retry-After` tells when to try again.

## Step 30: adding the middleware (1/2)

It is placed after `RequireLogin`, because it needs the user id:

In `internal/handler/booking.go`: add 1 line, change 3 lines.

**Where:** method `BookingHandler.Register` · lines 21–23

**Before**

```go:del=3-5
}

// Register: booking, viewing, and canceling bookings require login (auth middleware)
func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
```

**After**

```go:add=3-6
}

// Register: booking, viewing, and canceling bookings require login (auth middleware).
// Booking is also limited per user (limit middleware).
func (h *BookingHandler) Register(r *gin.Engine, auth, limit gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, limit, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
```

## Step 30: adding the middleware (2/2)

In `cmd/api/main.go`: add 1 line, change 1 line.

**Where:** function `main` · line 74

**Before**

```go:del=3
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookings.Register(r, requireLogin)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

**After**

```go:add=3-4
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
	bookLimit := middleware.RateLimitPerUser(redis_rate.NewLimiter(rdb), "book", cfg.Rate.BookPerMinute)
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}
```

## Step 30: run and try it (1/2)

Budi (admin) creates the event "Festival Teh" (id 5, 200 seats). Ani runs the same script:

```text
     10 201
     90 429
real	0m0.207s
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
Date: Wed, 30 Dec 2026 03:25:26 GMT
Content-Length: 80

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

Budi books in the same second, and is not affected:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Remaining: 9
```

The keys in Redis (`redis-cli --scan --pattern 'rate:*'`), one per user. `redis_rate` adds the `rate:` prefix itself:

```text
rate:booking:book:user:3
rate:booking:book:user:1
```

## Step 30: run and try it (2/2)

Ani waits as long as `Retry-After` says (7 seconds), then tries twice:

| Time | Request | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 10:25:33 | seat 152 | 201 | 0 | |
| 10:25:33 | seat 153 | 429 | 0 | 5 |

10 per minute means the allowance refills **one every 6 seconds**, not 10 at once at the start of each minute. So a bot can't wait for the next minute and then buy up seats again.

Then Redis is stopped for a moment. Ani books seat 154:

```text
{"id":123,"event_id":5,"user_id":3,"quantity":1,"seats":[154],"status":"pending",...} [201]
```

```text
2026/12/30 10:25:34 rate limit: dial tcp 127.0.0.1:16391: connect: connection refused
```

Fail-open: the booking still goes through, and the Redis problem is written to the log.

## Step 30: but something is still missing

Our API's features are complete. Now picture 2 a.m., the database has a problem, and buyers report "error". We stop PostgreSQL for a moment, then two buyers open two pages (`GET /events/2` and `GET /events`). Both receive:

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

The server log:

```text
2026/12/30 10:25:41 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step30/internal/repository/event.go:39 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[0.770ms] [rows:0] SELECT * FROM "events" WHERE "events"."id" = 2 ORDER BY "events"."id" LIMIT 1
2026/12/30 10:25:41 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/30 - 10:25:41 | 500 |   2.25ms |       127.0.0.1 | GET      "/events/2"
2026/12/30 10:25:41 /home/jason/golang-development/dari-nol-wip/booking-v2/run/step30/internal/repository/event.go:33 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[0.390ms] [rows:0] SELECT * FROM "events" ORDER BY id
2026/12/30 10:25:41 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/30 - 10:25:41 | 500 | 484.813µs |       127.0.0.1 | GET      "/events"
```

The problems:

- The response to the buyer carries no number they can report.
- The log lines have no request marker. With hundreds of requests per second, there is no way to know which error line belongs to which buyer.
- Three kinds of logs are mixed (GORM, `log.Printf`, Gin), each with its own shape, hard to search with tools.

**Now our API can** limit the number of bookings per user, so bots can't buy up the seats.

## Step 31: request ID and slog

In this step you will give every request an **ID**, and write all logs in **one shape** that carries that ID.

**Problem:** a 500 error can't be traced to a request, and logs are mixed in three shapes.

**Use:** it works the same way as in the [Online Shop API](#dari-nol--slides) steps 21 to 24.

| Part | Its job |
| --- | --- |
| `middleware.RequestID` | gives an ID (from the `X-Request-ID` header or a new one), and sends it in the response |
| `slog` | Go's built-in logger: every line has the `key=value` shape, easy to search with `grep` or other tools |
| `middleware.Logger` + `internal/logging` | one line per request, and a logger carrying `request_id` is stored in the context |

A buyer who sees an error only needs to report its ID. We search for that ID in the log.

## Step 31: request ID

```go
// validID: an ID from the client is only used if it is short and safe to write to the log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID gives every request an ID. The ID from the X-Request-ID header is used if present
// (e.g. from a load balancer), otherwise a new one is made. The ID is also sent in the response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 random characters
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```

An ID from the client is used only if it is safe to write to the log (letters, digits, `_`, `-`, at most 64 long). Otherwise, a new one is made with `rand.Text()` (Go 1.24 or later). Load balancers often make their own ID already, so the same ID can be traced from the load balancer all the way to the API.

## Step 31: the logger inside the context (1/2)

```go
type ctxKey struct{}

// With stores the logger in the context. All code that receives this ctx can use it.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From gets the logger from the context. If there is none, it uses the default logger (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```

```go
// Logger records one line per request. A logger that carries request_id is stored
// in the request context, so logs from services and repositories carry the same request_id.
func Logger(base *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		l := base.With("request_id", c.GetString("requestID"))
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), l))

		c.Next()

		l.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency", time.Since(start),
		)
	}
}
```

## Step 31: the logger inside the context (2/2)

`logging.From(ctx)` gets that logger back anywhere there is a `ctx`: in the service, in the worker, in the webhook handler. Every log line from one request carries the same `request_id`. For example in `fail`:

In `internal/handler/response.go`: change 1 line.

**Where:** function `fail` · line 80

**Before**

```go:del=3
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		log.Printf("error: %v", err) // details are only for the log, the client gets a generic message
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
```

**After**

```go:add=3
		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
	default:
		logging.From(c.Request.Context()).Error("request failed", "error", err) // details are only for the log, the client gets a generic message
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
```

## Step 31: main.go (1/2)

In `cmd/api/main.go`: add 14 lines, change 4 lines.

**Where:** new function `fatal` and function `main` · lines 29–47

**Before**

```go:del=6,12,16,21
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM: the connection pool, also used by goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}
```

**After**

```go:add=3-8,10-13,16,20-23,26,30,35
)

// fatal: log the error and then exit (used at startup, before the server runs)
func fatal(msg string, err error) {
	slog.Error(msg, "error", err)
	os.Exit(1)
}

func main() {
	// key=value logs; also set as the default logger, so log.Printf goes through here too
	logger := slog.New(slog.NewTextHandler(os.Stdout, nil))
	slog.SetDefault(logger)

	cfg, err := config.Load("config.yaml")
	if err != nil {
		fatal("config", err)
	}
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
		// GORM logs go through slog too: only failed queries and queries slower than 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		fatal("open database", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM: the connection pool, also used by goose
	if err != nil {
		fatal("database", err)
	}
	defer sqlDB.Close()
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		fatal("migrate", err)
	}
```

- `slog.SetDefault`: the old `log.Printf` calls (for example in the cache) are also written through `slog`, so they have the same shape.
- GORM logs go to `slog` too, but only failed queries and queries slower than 200 ms.

## Step 31: main.go (2/2)

In `cmd/api/main.go`: add 2 lines, change 1 line.

**Where:** function `main` · line 71

**Before**

```go:del=2
	handler.JSONFieldNames()
	r := gin.Default()
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

**After**

```go:add=2-4
	handler.JSONFieldNames()
	r := gin.New()
	// order matters: RequestID first, because Logger needs its ID
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

`gin.Default()` is replaced by `gin.New()`: no built-in Gin logger, because we add our own logger. `gin.Recovery()` stays, so a panic in a handler doesn't take down the server.

## Step 31: run and try it (1/2)

```bash
curl -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: A4UIGNOUONU2DFMWAUKSLNHY2F
Date: Wed, 30 Dec 2026 03:28:44 GMT
Content-Length: 118
```

| `X-Request-ID` header sent | `X-Request-Id` in the response |
| --- | --- |
| none | `A4UIGNOUONU2DFMWAUKSLNHY2F` (new one made) |
| `dari-load-balancer-42` | `dari-load-balancer-42` (used) |
| `ada spasi; rm -rf` | `EYWEFTU7KPMRGKK27FQ3KYWBFF` (rejected, new one made) |

## Step 31: run and try it (2/2)

PostgreSQL is stopped, then `GET /events/2`:

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: L43J4EROWKOCI5OPXQWG36IYM2

{"error":{"code":"internal","message":"something went wrong"}}
```

The server log, in one `key=value` shape:

```text
time=2026-12-30T10:28:44.221+07:00 level=INFO msg=request request_id=A4UIGNOUONU2DFMWAUKSLNHY2F method=GET path=/events/1 status=200 latency=2.809486ms
time=2026-12-30T10:28:44.233+07:00 level=INFO msg=request request_id=dari-load-balancer-42 method=GET path=/events/1 status=200 latency=661.59µs
time=2026-12-30T10:28:44.243+07:00 level=INFO msg=request request_id=EYWEFTU7KPMRGKK27FQ3KYWBFF method=GET path=/events/1 status=200 latency=1.010361ms
time=2026-12-30T10:28:50.358+07:00 level=ERROR msg="SQL executed" trace.duration=1.124ms trace.sql="SELECT * FROM \"events\" WHERE \"events\".\"id\" = 2 ORDER BY \"events\".\"id\" LIMIT 1" trace.rows=0 trace.error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:28:50.359+07:00 level=ERROR msg="request failed" request_id=L43J4EROWKOCI5OPXQWG36IYM2 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:28:50.359+07:00 level=INFO msg=request request_id=L43J4EROWKOCI5OPXQWG36IYM2 method=GET path=/events/2 status=500 latency=1.598094ms
```

The buyer reports `L43J4EROWKOCI5OPXQWG36IYM2`, and `grep L43J4EROWKOCI5OPXQWG36IYM2` finds the cause right away: the database can't be reached. The GORM line (`SQL executed`) doesn't carry the `request_id` yet, because GORM uses its own logger, but the `request failed` line right below it does.

## Step 31: but something is still missing

A route that doesn't exist:

```text
$ curl -i localhost:8080/tidak-ada
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: 6APK64OWNM7KYPCG445RH4A7KW
Content-Length: 18

404 page not found
```

All other errors have the JSON shape `{"error":{...}}`, but this one is **plain text**. A client app that always reads JSON will fail here.

And where are errors written to the response?

```text
$ grep -rn 'fail(c\|failBind(c\|writeError(c\|AbortWithStatusJSON' internal --include=*.go | grep -v 'func ' | wc -l
40
```

40 places, spread over 7 files (`handler/auth.go`, `event.go`, `booking.go`, `payment.go`, `response.go`, `middleware/auth.go`, `ratelimit.go`). Every handler must remember to call `fail(...)` and then `return`. If one forgets, its error is lost without a trace.

**Now our API can** be traced: every request has an ID, and all logs have one shape.

## Step 32: errors in one place

In this step you will answer all errors in **one** middleware.

**Problem:** 40 places write errors on their own, and a route that doesn't exist gets a plain text answer.

**Use:** the handler only passes the error on with `c.Error(err)` and then `return`. The `ErrorHandler` middleware runs **after** the handler finishes, looks at the error it was given, then picks the status and the JSON. It works the same way as in the [Online Shop API](#dari-nol--slides) steps 25 and 26.

| Part | Its job |
| --- | --- |
| `internal/apperror` | `AppError`: errors born on the HTTP side (wrong token, missing header, id is not a number), complete with their status and code |
| `middleware.ErrorHandler` | the only place that turns an error into a response |
| `middleware.NotFound` | a route that doesn't exist gets a JSON answer too |

## Step 32: ErrorHandler

```go
// known: model errors and their responses for the client. The first match is used.
var known = []struct {
	err     error
	status  int
	code    string
	message string
}{
	{model.ErrNotFound, http.StatusNotFound, "not_found", "not found"},
	{model.ErrEmailTaken, http.StatusConflict, "email_taken", "email is already registered"},
	{model.ErrBadLogin, http.StatusUnauthorized, "bad_login", "wrong email or password"},
	{model.ErrConflict, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry"},
	{model.ErrQuotaBelowSold, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold"},
	{model.ErrSoldOut, http.StatusConflict, "sold_out", "not enough tickets left"},
	{model.ErrSeatTaken, http.StatusConflict, "seat_taken", "seat is already taken"},
	{model.ErrNotPayable, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired"},
	{model.ErrPaymentExists, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid"},
	{model.ErrKeyReused, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking"},
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
}

// ErrorHandler: the one place that turns errors into responses.
// Other handlers and middleware just call c.Error(err) and then return (or c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the response is already written
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the response from the last error
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
			return
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
			return
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, empty body
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. other errors: details go only to the log (request_id is added automatically), the client gets a generic message
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}
```

- `known`: a table of errors from `model` and their answers. Before, this was spread over a long `switch` in `fail`. Adding a new error = adding one row.
- Unknown errors: the details are written to the log **together with the request_id**, the client only receives a general message.

## Step 32: shorter handlers (1/2)

In `internal/handler/event.go`: change 2 lines.

**Where:** method `EventHandler.list` · line 31

**Before**

```go:del=3
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		fail(c, err)
		return
	}
```

**After**

```go:add=3
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		_ = c.Error(err)
		return
	}
```

**Where:** method `EventHandler.get` · line 44

**Before**

```go:del=3
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		fail(c, err)
		return
	}
```

**After**

```go:add=3
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
```

`fail` and `failBind` in `handler/response.go` are deleted. All that is left is `JSONFieldNames`, `badInput`, and `parseID`.

## Step 32: shorter handlers (2/2)

The auth middleware uses the same path too:

In `internal/middleware/auth.go`: change 2 lines, remove 1 line.

**Where:** function `RequireLogin` · lines 19–21

**Before**

```go:del=3-5
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
```

**After**

```go:add=3-4
		id, role, err := auth.ParseToken(token)
		if !ok || err != nil {
			_ = c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", "login required: send a valid Bearer token", err))
			c.Abort()
			return
		}
```

## Step 32: adding the ErrorHandler

In `cmd/api/main.go`: add 1 line, change 2 lines.

**Where:** function `main` · lines 87–88

**Before**

```go:del=3-4
	handler.JSONFieldNames()
	r := gin.New()
	// order matters: RequestID first, because Logger needs its ID
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

**After**

```go:add=3-5
	handler.JSONFieldNames()
	r := gin.New()
	// order matters: RequestID first (Logger needs its ID), ErrorHandler before Recovery
	r.Use(middleware.RequestID(), middleware.Logger(logger), middleware.ErrorHandler(), middleware.Recovery())
	r.NoRoute(middleware.NotFound)
	requireLogin := middleware.RequireLogin(authSvc)
	auth.Register(r)
```

`ErrorHandler` is added **before** `Recovery`: a panic caught by `Recovery` is also answered through the same path.

## Step 32: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},"message":"input is not valid"}}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |
| `POST /events/1/bookings` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /bookings/1/pay` token `x` | 401 | `{"error":{"code":"unauthorized",...}}` |

Now `GET /tidak-ada` is JSON too. Then PostgreSQL is stopped, and `GET /events`:

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: F5GAHDCPDSTVIYXG7V2VEM7IUH

{"error":{"code":"internal","message":"something went wrong"}}
```

```text
time=2026-12-30T10:29:03.389+07:00 level=ERROR msg="request failed" request_id=F5GAHDCPDSTVIYXG7V2VEM7IUH error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
time=2026-12-30T10:29:03.389+07:00 level=INFO msg=request request_id=F5GAHDCPDSTVIYXG7V2VEM7IUH method=GET path=/events status=500 latency=1.481277ms
```

The same answer and log as in step 31, but now written from **one** place.

## Step 32: but something is still missing

Look at `main.go`:

```text
$ wc -l cmd/api/main.go
120 cmd/api/main.go
```

120 lines that create the logger, the database, Redis, four repositories, five services, four handlers, the worker, the router, and the server, **in an order that must be right**, then run the server and the worker, then shut them down. All those jobs are mixed in one `main` function, and every new feature adds lines here.

**Now our API can** answer all errors in the same shape, from one place.

## Step 33: wiring and App

In this step you will split `main.go` into parts, each with a clear job.

**Problem:** the 120-line `main.go` mixes creating connections, wiring components together, and running the server.

**Use:** every component has a constructor function (a **provider**). One function, `InitializeApp`, calls all of them in order. Running the server, the worker, and shutdown move into an `App` type. We write the wiring **by hand** first, so we can see what Wire will do for us later.

```text
internal/
├── platform/platform.go   logger, database (+ migration), Redis, rate limiter
├── server/router.go       middleware global + semua route
├── server/app.go          http.Server dengan batas waktu, App.Run: server + worker + shutdown
└── di/di.go               InitializeApp: panggil semua provider berurutan
```

## Step 33: platform

```go
// NewLogger: key=value in debug, JSON in release. Also set as the default logger,
// so log.Printf is written through this logger too.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // easy for log collector programs to process
		gin.SetMode(gin.ReleaseMode)
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB opens PostgreSQL, sets up the pool, then runs the migrations.
// The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig, logger *slog.Logger) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL error -> GORM error that can be checked with errors.Is
		// GORM logs go through slog too: only failed queries and queries slower than 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM: the connection pool, also used by goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}
```

- `server.mode` (new in the config, `debug` or `release`): in `release`, logs are written as JSON, easy for log collectors to process.
- Providers that open a connection return a **cleanup** function (closes the connection).

## Step 33: http.Server and App

```go
// NewHTTPServer: an http.Server with timeouts, so slow
// or malicious clients cannot hold a connection forever.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}

// App: everything that keeps running while the app is alive: the HTTP server and the worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}
```

- Time limits on `http.Server`: a slow or misbehaving client can't hold a connection forever.
- `App` only keeps the two things that keep running while the app is alive: the HTTP server and the worker.

## Step 33: App.Run

```go
// Run runs the server and worker until ctx is canceled (Ctrl+C / SIGTERM), then shuts down cleanly:
// stop accepting new requests, wait for running requests, wait for the worker to finish.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // so the worker can also be stopped when the server fails to run
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // the worker stops by itself when ctx is canceled

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // example: the port is already in use
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // stop signal
	case err = <-errc: // server failed to start
	}
	slog.Info("shutting down")
	stop() // the worker stops too, whatever the reason
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // wait for the worker
	return err
}
```

- `Run` waits for one of two things: a stop signal, or the server failing to run (for example the port is in use).
- After that: `stop()` cancels the worker's `ctx`, `Shutdown`, then wait for the worker. Without `stop()`, when the port is in use the worker never stops and `wg.Wait()` waits forever.

## Step 33: the stop order

```anim
{
  "title": "App.Run: two ways to stop, one order",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "main"},
    {"id": "app", "label": "App.Run"},
    {"id": "srv", "label": "server"},
    {"id": "wk", "label": "worker"}
  ],
  "edges": [
    {"from": "app", "to": "srv", "id": "start", "label": "ListenAndServe"},
    {"from": "app", "to": "wk", "id": "go", "label": "wg.Go(Run)"},
    {"from": "main", "to": "app", "id": "sig", "label": "Ctrl+C / fail"},
    {"from": "app", "to": "wk", "id": "stop", "label": "stop(): cancel"},
    {"from": "app", "to": "srv", "id": "shut", "label": "Shutdown"},
    {"from": "wk", "to": "app", "id": "wait", "label": "wg.Wait() done", "dashed": true},
    {"from": "app", "to": "main", "id": "ret", "label": "return", "dashed": true}
  ],
  "steps": [
    {"nodes": ["app", "srv"], "edges": ["start"], "text": "Run starts the server in a goroutine. If it fails (for example the port is in use), the error is sent through a channel."},
    {"nodes": ["app", "wk"], "edges": ["go"], "text": "The worker runs with wg.Go, using the App's ctx."},
    {"nodes": ["main", "app"], "edges": ["sig"], "token": {"edge": "sig", "label": "!"}, "text": "Run waits for one of two: a stop signal from main, or an error from the server."},
    {"nodes": ["app", "wk"], "edges": ["stop"], "token": {"edge": "stop", "label": "ctx"}, "text": "Whatever the cause, stop() cancels ctx. The worker leaves its loop: log expirer stopped."},
    {"nodes": ["app", "srv"], "edges": ["shut"], "text": "Shutdown: stop accepting new connections, finish the requests already running."},
    {"nodes": ["wk", "app"], "edges": ["wait"], "text": "wg.Wait() makes sure the worker has really finished, not cut off in the middle of a transaction."},
    {"nodes": ["app", "main"], "edges": ["ret"], "text": "Run returns to main. Only after that does cleanup close Redis, then the database."}
  ]
}
```

## Step 33: InitializeApp by hand

```go
// InitializeApp wires the whole app by hand: call every provider in order,
// pass each result to the next provider. cleanup closes the connections already opened.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	logger := platform.NewLogger(cfg.Server)
	db, closeDB, err := platform.NewDB(cfg.Database, logger)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // the database is already open: close it before giving up
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)

	// repository
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	paymentRepo := repository.NewPaymentGorm(db)
	userRepo := repository.NewUserGorm(db)

	// service
	cache := service.NewEventCache(rdb, cfg.Cache)
	authSvc := service.NewAuthService(userRepo, cfg.Auth)
	eventSvc := service.NewEventService(eventRepo, cache)
	bookingSvc := service.NewBookingService(bookingRepo, cache, cfg.Booking)
	paymentSvc := service.NewPaymentService(bookingRepo, eventRepo, paymentRepo)

	// handler, router, server, worker
	r := server.NewRouter(logger, authSvc, limiter, cfg.Rate,
		handler.NewAuthHandler(authSvc),
		handler.NewEventHandler(eventSvc),
		handler.NewBookingHandler(bookingSvc),
		handler.NewPaymentHandler(paymentSvc, cfg.Payment),
	)
	srv := server.NewHTTPServer(cfg.Server, r)
	expirer := worker.NewExpirer(bookingRepo, cache, cfg.Booking)
	app := server.NewApp(srv, expirer)

	cleanup := func() {
		closeRedis() // reverse of the opening order
		closeDB()
	}
	return app, cleanup, nil
}
```

- We decide the order: the database before the repositories, the cache before the services that use it.
- If Redis fails to open, the database that is already open is closed first (`closeDB()`), and only then do we give up.
- `cleanup` closes the connections in the reverse order they were opened.

## Step 33: the new main.go

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		slog.Error("config", "error", err)
		os.Exit(1)
	}
	app, cleanup, err := di.InitializeApp(cfg) // wired by hand in internal/di/di.go
	if err != nil {
		slog.Error("init", "error", err)
		os.Exit(1)
	}
	defer cleanup() // close connections (di.go sets the order)

	// ctx is canceled on Ctrl+C (SIGINT) or when the platform stops the app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	if err := app.Run(ctx); err != nil {
		slog.Error("server", "error", err)
		cleanup()
		os.Exit(1)
	}
	slog.Info("stopped")
}
```

```text
$ wc -l cmd/api/main.go internal/di/di.go internal/server/*.go internal/platform/*.go
  37 cmd/api/main.go
  57 internal/di/di.go
  71 internal/server/app.go
  31 internal/server/router.go
  76 internal/platform/platform.go
 272 total
```

From 120 lines in one file down to 37 lines in `main.go`. The total is bigger, but every file has **one** job.

## Step 33: run and try it (1/2)

The server runs, serves one request, then Ctrl+C:

```text
time=2026-12-30T10:29:12.281+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:12.323+07:00 level=INFO msg=request request_id=SQAZKD23JC25UYFCBZNPKGVRWT method=GET path=/events/1 status=200 latency=2.167132ms
time=2026-12-30T10:29:12.326+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:12.327+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:12.327+07:00 level=INFO msg=stopped
```

The order is the same as in the picture: it stops accepting requests, the worker stops, and only then does the program end. With `APP_SERVER_MODE=release`, the same logs in JSON:

```text
{"time":"2026-12-30T10:29:14.638235183+07:00","level":"INFO","msg":"listening","addr":":18080"}
{"time":"2026-12-30T10:29:14.684975407+07:00","level":"INFO","msg":"request","request_id":"TJPXW6HSAIKVRFQVG72UV3OJ7R","method":"GET","path":"/events/1","status":200,"latency":468397}
```

With `APP_SERVER_MODE=prod` (a typo), the server refuses to run:

```text
2026/12/30 10:29:15 ERROR config error="invalid config:\nserver.mode must be debug or release (got \"prod\")"
exit=1
```

## Step 33: run and try it (2/2)

A second server is started while port 18080 is already used by the first server:

```text
time=2026-12-30T10:29:17.080+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:17.102+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:17.102+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:17.102+07:00 level=ERROR msg=server error="listen tcp :18080: bind: address already in use"
exit=1
```

The server fails, but the worker is still stopped cleanly (`expirer stopped`), and the program exits with `exit=1`. This is the second path in the stop order picture.

## Step 33: but something is still missing

`di.go` is written by hand, so it can be wrong. For example, while tidying up, the line that creates the worker is swapped for an empty declaration:

```text
49:	var expirer *worker.Expirer // lupa dibuat
50:	app := server.NewApp(srv, expirer)
```

```text
$ go build ./... && go vet ./... && echo build ok
build ok
```

The compiler and `go vet` don't complain. Only when it runs:

```text
time=2026-12-30T10:30:39.482+07:00 level=INFO msg=listening addr=:18080
panic: runtime error: invalid memory address or nil pointer dereference [recovered, repanicked]
[signal SIGSEGV: segmentation violation code=0x1 addr=0x18 pc=0x158da24]

goroutine 25 [running]:
...
booking/internal/worker.(*Expirer).Run(0x0, {0x19a99a0, 0x36f93742e320})
	.../internal/worker/expirer.go:26 +0x44
booking/internal/server.(*App).Run.func1()
	.../internal/server/app.go:47 +0x25
exit=2
```

`Run(0x0, ...)`: the worker is `nil`. The program dies right after start, and a mistake like this only shows up when the program runs.

**Now our API can** be wired in one place, and `App` runs the server and the worker, then stops both cleanly.

## Step 34: Wire

In this step you will let **Wire** write `di.go` for us.

**Problem:** wiring by hand can be wrong, and the mistake only shows up when the program runs.

**Use:** it works the same way as in the [Online Shop API](#dari-nol--slides) steps 43 to 45 (full explanation in [Wire: Introduction](#wire--pengantar)). We only write a **list** of providers. Wire reads the input and output types of each provider, then writes the code that calls them in the right order. A missing ingredient shows up when the code is **generated**, not when the program runs.

| | `di.go` (step 33) | Wire (this step) |
| --- | --- | --- |
| what we write | every call, in order | a list of providers |
| forgotten provider | compiles fine, panics at run time | `wire` fails, no code is generated |

## Step 34: wire.go

```go
// InitializeApp is only a list of ingredients. The `wire` command reads this file
// and then writes wire_gen.go: the assembly code that calls everything in order.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Booking", "Payment", "Auth", "Redis", "Cache", "Rate"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		// repository: GORM structs are used as their interfaces
		repository.NewEventGorm, wire.Bind(new(repository.EventRepository), new(*repository.EventGorm)),
		repository.NewBookingGorm, wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm)),
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		service.NewEventCache,
		service.NewEventService,
		service.NewBookingService,
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewEventHandler,
		handler.NewBookingHandler,
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		worker.NewExpirer,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewApp,
	)
	return nil, nil, nil
}
```

- `wire.FieldsOf`: each part of `Config` becomes its own ingredient, so a provider only asks for the part it needs (`config.BookingConfig`, not the whole `Config`).
- `wire.Bind`: the service asks for the `repository.BookingRepository` interface, and Wire gives it a `*repository.BookingGorm`.
- `di.go` is deleted. `main.go` doesn't change, because the function name is still `InitializeApp`.

## Step 34: Wire finds the order by itself

```anim
{
  "title": "From an ingredient list to a call order",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "NewDB", "sub": "*gorm.DB"},
    {"id": "repo", "label": "NewBookingGorm", "sub": "repository"},
    {"id": "svc", "label": "NewBookingService", "sub": "service"},
    {"id": "h", "label": "NewBookingHandler", "sub": "handler"},
    {"id": "app", "label": "NewApp", "sub": "*server.App"}
  ],
  "edges": [
    {"from": "db", "to": "repo"},
    {"from": "repo", "to": "svc"},
    {"from": "svc", "to": "h"},
    {"from": "h", "to": "app"}
  ],
  "steps": [
    {"nodes": ["app"], "text": "InitializeApp must return *server.App. Wire looks for the provider that makes it: NewApp."},
    {"nodes": ["h", "app"], "edges": ["h>app"], "text": "NewApp needs *http.Server, the server needs a router, the router needs handlers. Wire keeps going back to find who makes each ingredient."},
    {"nodes": ["svc", "h"], "edges": ["svc>h"], "text": "NewBookingHandler needs *service.BookingService, made by NewBookingService."},
    {"nodes": ["repo", "svc"], "edges": ["repo>svc"], "text": "NewBookingService needs the BookingRepository interface. wire.Bind says: use *BookingGorm from NewBookingGorm."},
    {"nodes": ["db", "repo"], "edges": ["db>repo"], "text": "NewBookingGorm needs *gorm.DB from NewDB. In wire_gen.go the order is written from here upward: db first, App last."}
  ]
}
```

If an ingredient has no provider, Wire stops with the error `no provider found` (tried on the "but something is still missing" slide).

## Step 34: generating wire_gen.go

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

```text
wire: booking/internal/di: wrote .../internal/di/wire_gen.go
```

`wire_gen.go` contains calls to all providers in the right order, including closing connections already opened if the next provider fails. Run this command again every time `wire.go` or its providers change.

```text
$ wc -l cmd/api/main.go internal/di/wire.go internal/di/wire_gen.go
  37 cmd/api/main.go
  47 internal/di/wire.go
  64 internal/di/wire_gen.go
```

## Step 34: run and try it

Now the same mistake as in step 33: one provider is forgotten. This time `server.NewHTTPServer` is removed from `wire.Build`:

```text
$ go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
wire: .../internal/di/wire.go:19:1: inject InitializeApp: no provider found for *net/http.Server
	needed by *booking/internal/server.App in provider "NewApp" (.../internal/server/app.go:36:6)
wire: booking/internal/di: generate failed
wire: at least one generate failure
exit status 1
```

Wire refuses to generate the code, and says exactly what is missing: `*http.Server`, needed by `NewApp`. The mistake shows up **before** the program ever runs.

With the correct `wire.go`, the server runs and stops exactly as in step 33:

```text
time=2026-12-30T10:29:35.618+07:00 level=INFO msg=listening addr=:18080
time=2026-12-30T10:29:35.668+07:00 level=INFO msg=request request_id=K5GVHL45UTOMCNUIZN4SGFODVQ method=GET path=/events/1 status=200 latency=2.41788ms
time=2026-12-30T10:29:35.672+07:00 level=INFO msg="shutting down"
time=2026-12-30T10:29:35.672+07:00 level=INFO msg="expirer stopped"
time=2026-12-30T10:29:35.672+07:00 level=INFO msg=stopped
```

## Step 34: but something is still missing

In production, a **load balancer** spreads requests over several servers. It needs to know which servers are healthy. We stop PostgreSQL while the server is running:

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...}` (from the Redis cache) |
| `GET /events` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /healthz` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |

The process stays alive and its port stays open, so the load balancer keeps sending buyers to this server, and they get a 500. The load balancer has no way to ask "are you ready?".

**Now our API can** be wired automatically by Wire, and wrong wiring shows up before the program runs.

## Step 35: /healthz and /readyz

In this step you will create two endpoints for the load balancer and the orchestrator (for example Kubernetes).

**Problem:** the load balancer can't tell which server is ready to serve.

**Use:** two different questions, two endpoints:

| Endpoint | Question | If it fails |
| --- | --- | --- |
| `/healthz` (liveness) | "is the process still alive?" | the process is restarted |
| `/readyz` (readiness) | "may buyers be sent here now?" | no requests are sent for now, but no restart |

`/healthz` deliberately does **not** check the database. If the database is down, restarting all the API servers doesn't help. It only makes them all restart at the same time.

## Step 35: when the database is down

```anim
{
  "title": "Database down: alive, but not ready",
  "layout": "sequence",
  "nodes": [
    {"id": "orc", "label": "k8s"},
    {"id": "lb", "label": "balancer"},
    {"id": "api", "label": "API"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "orc", "to": "api", "id": "h", "label": "GET /healthz"},
    {"from": "api", "to": "orc", "id": "h200", "label": "200 ok", "dashed": true},
    {"from": "lb", "to": "api", "id": "r", "label": "GET /readyz"},
    {"from": "api", "to": "db", "id": "ping", "label": "ping"},
    {"from": "api", "to": "lb", "id": "r503", "label": "503", "dashed": true}
  ],
  "steps": [
    {"nodes": ["orc", "api"], "edges": ["h"], "token": {"edge": "h", "label": "?"}, "text": "The database is stopped. The orchestrator (here k8s, short for Kubernetes) asks: is the API process still alive?"},
    {"nodes": ["api", "orc"], "edges": ["h200"], "text": "/healthz doesn't check the database, so it stays 200. The process is not restarted."},
    {"nodes": ["lb", "api"], "edges": ["r"], "token": {"edge": "r", "label": "?"}, "text": "The load balancer asks: may buyers be sent here?"},
    {"nodes": ["api", "db"], "edges": ["ping"], "text": "/readyz tries to ping the database with a 1 second limit. It fails."},
    {"nodes": ["api", "lb"], "edges": ["r503"], "text": "The answer is 503 with database down. Buyers are not sent to this server until the database is back and /readyz returns 200 again."}
  ]
}
```

The real results are on the "run and try it" slide: while PostgreSQL is down, `/healthz` `200`, `/readyz` `503`.

## Step 35: HealthHandler

```go
// HealthHandler answers the load balancer / orchestrator's questions:
// "is this process alive?" (/healthz) and "can it receive requests?" (/readyz)
type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Register(r gin.IRouter) {
	r.GET("/healthz", h.live)
	r.GET("/readyz", h.ready)
}

// live: just "the process still answers". It deliberately does NOT check the database:
// if the database is down, restarting the app does not help.
func (h *HealthHandler) live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}
```

`live` only answers `200`, without checking anything. The only question is "is this process still answering?".

## Step 35: the /readyz check

```go
// ready: check dependencies with a short timeout.
// Database is required (without it every request fails) -> 503.
// Redis is optional (cache and rate limit already fail open) -> still 200, status "degraded".
func (h *HealthHandler) ready(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	log := logging.From(ctx)

	checks := gin.H{"database": "ok", "redis": "ok"}
	status, code := "ok", http.StatusOK

	sqlDB, err := h.db.DB()
	if err == nil {
		err = sqlDB.PingContext(ctx)
	}
	if err != nil {
		log.Error("readiness: database", "error", err) // details only in the log, not in the response
		checks["database"] = "down"
		status, code = "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		log.Warn("readiness: redis", "error", err)
		checks["redis"] = "down"
		if code == http.StatusOK {
			status = "degraded"
		}
	}
	c.JSON(code, gin.H{"status": status, "checks": checks})
}
```

- The database is **required**: without a database almost every request fails, so `503`.
- Redis is **not required**: the cache and the rate limit are already fail-open (steps 28 and 30). The server can still serve, just slower, so it stays `200` with the status `degraded`.
- Error details are only written to the log. The response is only `ok` or `down`, so the database address doesn't leak to the public.
- `context.WithTimeout(..., time.Second)`: a check may not hang for more than 1 second.

## Step 35: adding it with Wire (1/2)

In `internal/di/wire.go`: add 1 line.

**Where:** function `InitializeApp` · insert after line 36

**After**

```go:add=3
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewHealthHandler,
		handler.NewEventHandler,
		handler.NewBookingHandler,
```

## Step 35: adding it with Wire (2/2)

In `internal/server/router.go`: add 1 line, change 1 line.

**Where:** function `NewRouter` · line 17

**Before**

```go:del=3
// NewRouter installs the global middleware and then each handler's routes
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**After**

```go:add=3
// NewRouter installs the global middleware and then each handler's routes
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Where:** function `NewRouter` · insert after line 25

**After**

```go:add=3
	requireLogin := middleware.RequireLogin(authSvc)
	bookLimit := middleware.RateLimitPerUser(limiter, "book", rate.BookPerMinute)
	health.Register(r)
	auth.Register(r)
	events.Register(r, requireLogin, middleware.RequireAdmin())
```

One line in `wire.go`, then run `wire` again. Wire itself knows that `NewHealthHandler` needs `*gorm.DB` and `*redis.Client`, and passes them in.

## Step 35: run and try it

| State | `/healthz` | `/readyz` |
| --- | --- | --- |
| everything up | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis down | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL down | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL back up | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

While PostgreSQL is down, the process still counts as alive (no restart), but not ready (no buyers are sent to it). While Redis is down, `GET /events/1` still answers `200` with `X-Cache: MISS` (from the database). The log:

```text
time=2026-12-30T10:29:47.652+07:00 level=WARN msg="readiness: redis" request_id=RDFFFHVUG3X4NEDANF4GRCSL66 error="dial tcp 127.0.0.1:16391: connect: connection refused"
time=2026-12-30T10:29:49.104+07:00 level=ERROR msg="readiness: database" request_id=K2RE7SUEJA2FVF6JXCD7MSLVY4 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
```

## Step 35: but something is still missing

We did every experiment in these slides by hand: running curl, counting `201` and `409`, reading the database. If one day someone "tidies up" `Book` and, without noticing, brings back the race condition from step 5, nothing will tell us:

```text
$ go test ./...
?   	booking/cmd/api	[no test files]
?   	booking/cmd/fakepay	[no test files]
?   	booking/internal/apperror	[no test files]
?   	booking/internal/config	[no test files]
?   	booking/internal/di	[no test files]
?   	booking/internal/handler	[no test files]
?   	booking/internal/logging	[no test files]
?   	booking/internal/middleware	[no test files]
?   	booking/internal/migrations	[no test files]
?   	booking/internal/model	[no test files]
?   	booking/internal/payment	[no test files]
?   	booking/internal/platform	[no test files]
?   	booking/internal/repository	[no test files]
?   	booking/internal/server	[no test files]
?   	booking/internal/service	[no test files]
?   	booking/internal/worker	[no test files]
```

16 packages, all `[no test files]`. The code that is most dangerous when it breaks, the fight over seats, is guarded by nothing.

**Now our API can** tell the load balancer when it is alive, when it is ready, and when it is running without Redis.
## Step 36: tests with a real database

In this step you will write a test that runs 100 bookings at once against a real PostgreSQL, exactly like the curl experiments in steps 5 to 11.

**Problem:** the fight over seats is only checked by hand.

**Use:** race conditions, `UNIQUE`, `CHECK`, and transactions are **database** behaviour. A test with a fake repository can't prove them. A test like this is called an **integration test**: our code is tested together with a real database. The basics of testing in Go are in [Go Basics: Testing](#dasar-go--testing).

The rules:

- A **test-only** database (`booking_test`), with its address from the `APP_TEST_DATABASE_DSN` env. Never the development or production database.
- Without that env, the test is **skipped** (`SKIP`), so `go test ./...` still runs on anyone's laptop.
- Every test creates its own event, so tests don't disturb each other and no data needs to be deleted.

## Step 36: preparing the test

```go
// testDB opens a TEST-ONLY database (never the development/production database).
// Without APP_TEST_DATABASE_DSN, the tests are skipped (SKIP), so `go test ./...` still runs anywhere.
func testDB(t *testing.T) *gorm.DB {
	t.Helper()
	dsn := os.Getenv("APP_TEST_DATABASE_DSN")
	if dsn == "" {
		t.Skip("APP_TEST_DATABASE_DSN is not set")
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true,
		Logger:         gormlogger.Discard, // errors we trigger on purpose do not need to be printed
	})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	sqlDB.SetMaxOpenConns(20) // like database.max_open_conns: 100 goroutines share 20 connections
	t.Cleanup(func() { sqlDB.Close() })
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		t.Fatal(err)
	}
	return db
}

// newEvent: every test creates its own event, so tests do not interfere with each other
func newEvent(t *testing.T, db *gorm.DB, quota int) model.Event {
	t.Helper()
	e := model.Event{Name: t.Name(), StartsAt: time.Now().Add(24 * time.Hour), Price: 50000, Quota: quota}
	if err := NewEventGorm(db).Create(context.Background(), &e); err != nil {
		t.Fatal(err)
	}
	return e
}

func pending(eventID int64) *model.Booking {
	expires := time.Now().Add(10 * time.Minute)
	return &model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
}
```

- `t.Skip`: the test is marked as skipped, not failed.
- `gormlogger.Discard`: errors we cause on purpose (seat clashes) don't need to fill the screen.
- `SetMaxOpenConns(20)`: without this limit, 100 goroutines can open 100 connections, while PostgreSQL only accepts 100 (`max_connections`, a few kept for superusers). The test then sometimes fails with `remaining connection slots are reserved` (a real result).
- `migrations.Up`: the test database always has the latest tables.
- `t.Helper()`: on a failure, Go points to the line in the test that called it, not a line inside the helper.

## Step 36: 100 goroutines fighting over 10 seats

```go
// 100 concurrent requests fight over 10 seats (10 people want each seat).
// What may happen: exactly 10 succeed, the rest get ErrSeatTaken or ErrSoldOut, and sold = 10.
func TestBookConcurrent(t *testing.T) {
	db := testDB(t)
	repo := NewBookingGorm(db)
	e := newEvent(t, db, 10)

	var wg sync.WaitGroup
	var mu sync.Mutex
	ok, rejected := 0, 0
	for i := range 100 {
		wg.Go(func() {
			err := repo.Book(context.Background(), pending(e.ID), []int{i%10 + 1})
			mu.Lock()
			defer mu.Unlock()
			switch {
			case err == nil:
				ok++
			case errors.Is(err, model.ErrSeatTaken), errors.Is(err, model.ErrSoldOut):
				rejected++
			default:
				t.Errorf("unexpected error: %v", err)
			}
		})
	}
	wg.Wait()

	if ok != 10 || rejected != 90 {
		t.Errorf("ok=%d rejected=%d, want ok=10 rejected=90", ok, rejected)
	}
	var got model.Event
	db.First(&got, e.ID)
	var seats int64
	db.Model(&model.Seat{}).Where("event_id = ?", e.ID).Count(&seats)
	if got.Sold != 10 || seats != 10 {
		t.Errorf("sold=%d seats=%d, want 10 and 10", got.Sold, seats)
	}
}
```

- `wg.Go`: 100 goroutines call `repo.Book` at the same time. Each seat is targeted by 10 goroutines.
- `mu` guards the `ok` and `rejected` counts, because 100 goroutines write them at the same time.
- What is checked: exactly 10 succeed, 90 are rejected with a **known** error, and the database content matches (`sold` = 10, seats = 10).

`TestBookAllOrNothing` (in the same file) checks step 11: booking `[2,3]` when seat 2 is already taken must fail, and seat 3 stays free.

## Step 36: run and try it (1/2)

First without the env, like on the laptop of someone who hasn't set up a test database:

```bash
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
    booking_test.go:64: APP_TEST_DATABASE_DSN is not set
--- SKIP: TestBookConcurrent (0.00s)
=== RUN   TestBookAllOrNothing
    booking_test.go:102: APP_TEST_DATABASE_DSN is not set
--- SKIP: TestBookAllOrNothing (0.00s)
PASS
ok  	booking/internal/repository	0.004s
```

Both tests are `SKIP`, but the final result is still `ok`. `-count=1` turns off the test result cache, so the tests really run.

## Step 36: run and try it (2/2)

The `booking_test` database is created (owned by the `booking` user), then the env is set:

```bash
export APP_TEST_DATABASE_DSN="postgres://booking:booking@127.0.0.1:15434/booking_test?sslmode=disable"
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
2026/12/30 10:33:18 migrate: OK    up 00001_create_events.sql (21.06ms)
...
2026/12/30 10:33:18 migrate: OK    up 00013_add_user_role.sql (2.94ms)
--- PASS: TestBookConcurrent (0.26s)
=== RUN   TestBookAllOrNothing
--- PASS: TestBookAllOrNothing (0.02s)
PASS
ok  	booking/internal/repository	0.288s
```

All thirteen migrations run on the test database, then 100 goroutines finish in 0.26 seconds. It also passes with `-race` (the race condition detector for Go code):

```text
$ go test -race ./internal/repository/ -count=1
ok  	booking/internal/repository	1.191s
```

## Step 36: without SetMaxOpenConns

In a copy of step 36, the line `sqlDB.SetMaxOpenConns(20)` is removed from the test, then the test is run three times:

```bash
go test ./internal/repository/ -count=1 -run TestBookConcurrent
```

```text
--- FAIL: TestBookConcurrent (0.24s)
    booking_test.go:81: unexpected error: failed to connect to `user=booking database=booking_test`: 127.0.0.1:15434 (127.0.0.1): server error: FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
    booking_test.go:81: unexpected error: failed to connect to ...: FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
    booking_test.go:88: ok=10 rejected=88, want ok=10 rejected=90
FAIL
```

| Try | Connections refused | `rejected` |
| --- | --- | --- |
| 1 | 2 | 88 |
| 2 | 1 | 89 |
| 3 | 2 | 88 |

In this experiment PostgreSQL accepts 100 connections, and 3 of them are kept for superusers. 100 goroutines with no pool limit ask for more than what is left. The result changes every time it runs: a test like this is called **flaky** (sometimes it passes, sometimes it fails). With a limit of 20, the other goroutines wait their turn for a connection, and the test always passes.

## Step 36: this test really protects us

To prove it, in the `try-race-test` folder (a copy of step 36, not part of the step) the conditional `UPDATE` in `Book` is replaced with the step 5 way: read the event, check in Go, write the new `sold`.

In `internal/repository/booking.go`: add 3 lines, change 6 lines, remove 2 lines.

**Where:** method `BookingGorm.Book` · lines 43–51

**Before**

```go:del=3-8,10-11
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. take n tickets, only if enough are left and the highest seat number does not exceed quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. save the booking
```

**After**

```go:add=3-6,8-12
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// "simplified": read, check in Go, then write (like step 5)
		var e model.Event
		if err := tx.First(&e, eventID).Error; err != nil {
			return err
		}
		if e.Sold+n > e.Quota {
			return model.ErrSoldOut
		}
		if err := tx.Model(&e).Update("sold", e.Sold+n).Error; err != nil {
			return err
		}
		// 2. save the booking
```

```text
--- FAIL: TestBookConcurrent (0.17s)
    booking_test.go:96: sold=3 seats=10, want 10 and 10
FAIL
FAIL	booking/internal/repository	0.192s
```

`UNIQUE` still guards the seats (10 seats taken), but `sold` is only 3: the writes overwrote each other. The test catches it right away, with numbers that show what broke.

## Step 36: but something is still missing

This test guards the repository. What about the **business rules** in the service? In the `try-pay-bug` folder (also a copy of step 36) the deadline check in `PaymentService.Pay` is removed:

In `internal/service/payment.go`: change 1 line.

**Where:** method `PaymentService.Pay` · line 42

**Before**

```go:del=3
	}
	// 3. the booking must still be able to become paid, and not be past its deadline
	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
```

**After**

```go:add=3
	}
	// 3. the booking must still be able to become paid, and not be past its deadline
	if !model.CanMove(b.Status, model.StatusPaid) {
		return model.Payment{}, false, model.ErrNotPayable
	}
```

This means a booking past its deadline can still be paid. The test result, with the database:

```text
$ go test ./... -count=1
ok  	booking/internal/repository	0.117s
```

**It passes.** No test checks the rule "past the deadline may not be paid", nor "only the owner may pay", "one key for one booking", or the webhook signature. Writing an integration test for each of those rules is slow and needs a database.

**Now our API can** be proven safe from the fight over seats automatically, every time the tests run.

## Step 37: service tests with a fake repository

In this step you will test the business rules **without a database**, with a fake repository in memory.

**Problem:** the rules in the service and the model are not guarded by any test.

**Use:** this is why the service has depended on a repository **interface** since step 2. In the test, we give it our own struct that stores data in a map. A test like this is called a **unit test**: fast (milliseconds), it needs nothing but Go, so it can run every time you save a file.

Three new test files:

| File | What is tested |
| --- | --- |
| `internal/model/booking_test.go` | `CanMove`: status changes that are allowed and not allowed |
| `internal/payment/signature_test.go` | `Verify`: correct signature, wrong secret, changed body, too old |
| `internal/service/payment_test.go` | `Pay`: owner, deadline, already paid, same key, key for another booking |

## Step 37: two layers of tests

```anim
{
  "title": "Two layers of tests",
  "layout": "flow",
  "nodes": [
    {"id": "unit", "label": "unit test", "sub": "no database"},
    {"id": "svc", "label": "service", "sub": "fake repository"},
    {"id": "integ", "label": "integration test", "sub": "env DSN"},
    {"id": "repo", "label": "repository", "sub": "real query"},
    {"id": "db", "label": "database", "sub": "booking_test"}
  ],
  "edges": [
    {"from": "unit", "to": "svc"},
    {"from": "integ", "to": "repo"},
    {"from": "repo", "to": "db"}
  ],
  "steps": [
    {"nodes": ["unit", "svc"], "edges": ["unit>svc"], "text": "The unit test calls the service with a fake repository in memory. The result comes out in a few milliseconds."},
    {"nodes": ["integ", "repo"], "edges": ["integ>repo"], "text": "The integration test calls the real repository. Without the APP_TEST_DATABASE_DSN env, this test is skipped (SKIP)."},
    {"nodes": ["repo", "db"], "edges": ["repo>db"], "text": "The repository runs queries on the booking_test database, so UNIQUE, CHECK, and transactions are tested too."}
  ]
}
```

Unit tests guard the **rules** (who may pay, and when). Integration tests guard **database behaviour** (the fight over seats). The two complete each other.

## Step 37: table tests

```go
// The table holds all the important cases; one row = one case
func TestCanMove(t *testing.T) {
	tests := []struct {
		from, to string
		want     bool
	}{
		{StatusPending, StatusPaid, true},
		{StatusPending, StatusExpired, true},
		{StatusPending, StatusCancelled, true},
		{StatusPaid, StatusCancelled, false}, // already paid cannot be canceled
		{StatusExpired, StatusPaid, false},   // late payment
		{StatusCancelled, StatusPending, false},
	}
	for _, tt := range tests {
		if got := CanMove(tt.from, tt.to); got != tt.want {
			t.Errorf("CanMove(%q, %q) = %v, want %v", tt.from, tt.to, got, tt.want)
		}
	}
}
```

One row in the table = one case. Adding a case only takes one more row. This pattern is called a **table-driven test**, and it is the most common one in Go.

## Step 37: subtests

```go
func TestVerify(t *testing.T) {
	const secret = "rahasia-untuk-tes-saja-panjang-sekali"
	now := time.Unix(1_800_000_000, 0)
	ts := strconv.FormatInt(now.Unix(), 10)
	body := []byte(`{"payment_id":1,"status":"succeeded"}`)
	good := Sign(secret, ts, body)

	tests := []struct {
		name      string
		secret    string
		timestamp string
		signature string
		body      []byte
		wantErr   bool
	}{
		{"valid", secret, ts, good, body, false},
		{"wrong secret", "rahasia-lain", ts, good, body, true},
		{"body changed", secret, ts, good, []byte(`{"payment_id":2,"status":"succeeded"}`), true},
		{"too old", secret, strconv.FormatInt(now.Add(-6*time.Minute).Unix(), 10), good, body, true},
		{"not a number", secret, "kemarin", good, body, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := Verify(tt.secret, tt.timestamp, tt.signature, tt.body, now, 5*time.Minute)
			if tt.wantErr && !errors.Is(err, model.ErrBadSignature) {
				t.Errorf("err = %v, want ErrBadSignature", err)
			}
			if !tt.wantErr && err != nil {
				t.Errorf("err = %v, want nil", err)
			}
		})
	}
}
```

`t.Run(tt.name, ...)` creates a **subtest**: every case has its own name in the output, and can be run alone.

## Step 37: running one subtest

When one case fails, just run that case alone. The test name and the subtest name are separated by `/`:

```bash
go test ./internal/payment/ -run TestVerify/too_old -v -count=1
```

```text
=== RUN   TestVerify
=== RUN   TestVerify/too_old
--- PASS: TestVerify (0.00s)
    --- PASS: TestVerify/too_old (0.00s)
PASS
ok  	booking/internal/payment	0.002s
```

Only `too_old` runs. The other four cases (`valid`, `wrong_secret`, `body_changed`, `not_a_number`) are skipped.

## Step 37: a fake repository

```go
// Fake in-memory repository: service tests are fast and need no database.
// The interface is embedded, so we only write the methods Pay uses;
// other methods we did not write will panic if called (a sign the test is wrong).
type fakeBookings struct {
	repository.BookingRepository
	rows map[int64]model.Booking
}

func (f *fakeBookings) Get(_ context.Context, id int64) (model.Booking, error) {
	b, ok := f.rows[id]
	if !ok {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

type fakeEvents struct {
	repository.EventRepository
}

func (f *fakeEvents) Get(_ context.Context, id int64) (model.Event, error) {
	return model.Event{ID: id, Price: 150000}, nil
}

type fakePayments struct {
	repository.PaymentRepository
	byKey map[string]model.Payment
}

func (f *fakePayments) FindByKey(_ context.Context, key string) (model.Payment, bool, error) {
	p, ok := f.byKey[key]
	return p, ok, nil
}

func (f *fakePayments) CreateWithKey(_ context.Context, key string, p *model.Payment) (bool, error) {
	p.ID = int64(len(f.byKey) + 1)
	f.byKey[key] = *p
	return false, nil
}
```

The **interface embedding** trick: `fakeBookings` holds a `repository.BookingRepository` (with a nil value), so it automatically satisfies that interface. We only need to write the methods `Pay` really uses. If the service calls another method, the test panics right away, a sign that the test needs updating.

## Step 37: testing Pay

```go
func TestPay(t *testing.T) {
	ani, budi := int64(1), int64(2)
	later, earlier := time.Now().Add(5*time.Minute), time.Now().Add(-time.Minute)
	bookings := &fakeBookings{rows: map[int64]model.Booking{
		10: {ID: 10, EventID: 1, UserID: &ani, Quantity: 2, Status: model.StatusPending, ExpiresAt: &later},
		11: {ID: 11, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPending, ExpiresAt: &earlier},
		12: {ID: 12, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPaid, ExpiresAt: &later},
	}}
	svc := NewPaymentService(bookings, &fakeEvents{}, &fakePayments{byKey: map[string]model.Payment{}})
	ctx := context.Background()

	// row order matters: the "same key again" row uses the key from the first row
	tests := []struct {
		name         string
		user         int64
		key          string
		booking      int64
		wantErr      error
		wantReplayed bool
	}{
		{"owner pays", ani, "key-1", 10, nil, false},
		{"same key again", ani, "key-1", 10, nil, true},
		{"same key, other booking", ani, "key-1", 12, model.ErrKeyReused, false},
		{"not the owner", budi, "key-2", 10, model.ErrNotFound, false},
		{"hold expired", ani, "key-3", 11, model.ErrNotPayable, false},
		{"already paid", ani, "key-4", 12, model.ErrNotPayable, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p, replayed, err := svc.Pay(ctx, tt.user, tt.key, tt.booking)
			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("err = %v, want %v", err, tt.wantErr)
			}
			if replayed != tt.wantReplayed {
				t.Errorf("replayed = %v, want %v", replayed, tt.wantReplayed)
			}
			if err == nil && p.Amount != 300000 { // 2 seats x 150000
				t.Errorf("amount = %d, want 300000", p.Amount)
			}
		})
	}
}
```

Booking 10 can still be paid, booking 11 is past its deadline, booking 12 is already paid. The "same key again" row uses the key from the first row, so the order of the rows in this table matters (it says so in the comment).

## Step 37: run and try it (1/3)

With no database at all (the `APP_TEST_DATABASE_DSN` env is empty):

```bash
go test ./... -count=1
```

```text
ok  	booking/internal/model	0.003s
ok  	booking/internal/payment	0.003s
ok  	booking/internal/repository	0.018s
ok  	booking/internal/service	0.003s
```

The `[no test files]` lines are not shown. Compare with the end of step 35: there were 16 packages with no tests, now 4 packages have tests. `repository` passes because its database test is `SKIP`.

## Step 37: run and try it (2/3)

```bash
go test ./internal/service/ ./internal/model/ ./internal/payment/ -v -count=1 -run 'TestPay|TestCanMove|TestVerify'
```

```text
=== RUN   TestPay
...
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
ok  	booking/internal/service	0.004s
=== RUN   TestCanMove
--- PASS: TestCanMove (0.00s)
...
--- PASS: TestVerify (0.00s)
    --- PASS: TestVerify/valid (0.00s)
    --- PASS: TestVerify/wrong_secret (0.00s)
    --- PASS: TestVerify/body_changed (0.00s)
    --- PASS: TestVerify/too_old (0.00s)
    --- PASS: TestVerify/not_a_number (0.00s)
PASS
ok  	booking/internal/payment	0.002s
```

Every table row shows up with its own name. Go replaces the spaces in case names with `_`.

## Step 37: run and try it (3/3)

The same change as in `try-pay-bug` (the deadline check removed), now in a copy of step 37:

```text
$ go test ./... -count=1
ok  	booking/internal/model	0.003s
ok  	booking/internal/payment	0.004s
ok  	booking/internal/repository	0.007s
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
FAIL	booking/internal/service	0.007s
FAIL
```

In step 36 this bug got through. Now it is caught in 7 milliseconds, and the case name (`hold_expired`) tells you right away which rule broke. All the tests with the database and `-race` pass too:

```text
$ go test -race ./... -count=1
ok  	booking/internal/model	1.014s
ok  	booking/internal/payment	1.012s
ok  	booking/internal/repository	1.161s
ok  	booking/internal/service	1.017s
```

**Now our API can** be guarded by two layers of tests: integration tests for database behaviour, unit tests for business rules.
## Wrap-up: the final structure

```text
booking/
├── config.yaml
├── cmd/
│   ├── api/main.go             baca config, minta Wire merakit, jalankan App sampai Ctrl+C
│   └── fakepay/main.go         payment gateway tiruan: mengirim webhook bertanda tangan
└── internal/
    ├── config/config.go        Viper: config.yaml + env APP_..., lalu Validate
    ├── migrations/             file SQL goose (00001 sampai 00013), ikut masuk ke program
    ├── model/                  Event, Booking, Payment, User, CanMove, sentinel error (+ test)
    ├── apperror/apperror.go    AppError: error yang membawa status dan kode
    ├── logging/logging.go      logger di dalam context (With dan From)
    ├── payment/signature.go    Sign dan Verify: HMAC + timestamp (+ test)
    ├── repository/             query GORM: UPDATE bersyarat, FOR UPDATE, SKIP LOCKED (+ test dengan database)
    ├── service/                aturan booking, bayar, auth, cache Redis (+ test dengan repository palsu)
    ├── handler/                route dan handler, cukup c.Error(err) saat gagal
    ├── middleware/             request ID, logger, error, auth + role, rate limit
    ├── worker/expirer.go       melepas kursi yang tidak dibayar
    ├── platform/platform.go    membuka database (+ migration), Redis, limiter, logger
    ├── server/                 router Gin, http.Server, App (server + worker + shutdown)
    └── di/                     wire.go + wire_gen.go
```

There are 57 files in step 37: 13 migrations, 4 test files, and the rest is Go code.

## Wrap-up: why the `internal/` folder

All our packages sit under `internal/`. Go has a special rule for this folder name: the packages inside it **may only be imported from the same module**.

We tried it from another module called `luar`, which imports `booking/internal/model` from the step 37 code:

```bash
go build .
```

```text
package luar
	main.go:6:2: use of internal package booking/internal/model not allowed
```

The **compiler** (the program that turns Go code into a finished program) refuses: `use of internal package ... not allowed`. So we may change anything in `internal/` at any time without fear of breaking someone else's program. Only code in the `booking` module itself uses it.

## Wrap-up: the dependency direction

A **dependency** here means "a package that is used". Who imports whom, from `go list` on the step 37 code (project packages only). The `→` means "imports":

```text
cmd/api      → config, di
cmd/fakepay  → payment
di           → config, platform, repository, service, handler, server, worker
server       → config, handler, middleware, service, worker
handler      → service, middleware, model, payment, apperror, config, logging
middleware   → service, model, apperror, logging
worker       → service, repository, config
service      → repository, model, config, logging
platform     → config, migrations
payment      → model
repository   → model
model, apperror, config, logging, migrations → tidak ada
```

The direction is always **downward**: `cmd/api → di → server → handler → service → repository → model`. A lower layer never imports a higher one. That is why each layer can be tested or replaced on its own, like the fake repository in the step 37 tests.

## Wrap-up: when the direction is broken

As an experiment, in a copy of the step 37 code we added `import _ "booking/internal/service"` to `repository/user.go`. The repository now imports the service, while the service already imports the repository:

```bash
go build ./...
```

```text
package booking/cmd/api
	imports booking/internal/di from main.go
	imports booking/internal/handler from wire_gen.go
	imports booking/internal/middleware from booking.go
	imports booking/internal/service from auth.go
	imports booking/internal/repository from auth.go
	imports booking/internal/service from user.go: import cycle not allowed
```

Read it from the top: `service` imports `repository`, then `repository` imports `service` again. This is called an **import cycle** (an import that goes in a circle). Go **does not allow imports that go in a circle**. If the repository needs something from the service, that is a sign the code is in the wrong layer. Move it to `model` (for example a sentinel error like `ErrSeatTaken`), which every layer may use.

## Wrap-up: what goes where

| Folder | Its job | Not allowed |
| --- | --- | --- |
| `handler` | read and validate input, call the service, send JSON, `c.Error(err)` on failure | querying the database, writing error JSON itself |
| `service` | business rules (owner, deadline, status), cache | using `gin.Context` or anything about HTTP |
| `repository` | store and load data; money and seat rules are guarded in the query (conditional `UPDATE`, `FOR UPDATE`) | knowing about HTTP |
| `model` | data structs, inputs, `CanMove`, sentinel errors | importing other project packages |
| `payment` | creating and checking webhook signatures | knowing about HTTP or the database |
| `apperror` | the `AppError` type | importing other project packages |
| `logging` | storing and taking a logger through the context | importing other project packages |
| `migrations` | SQL files that change tables, from the lowest number up | Go code other than `embed` |
| `middleware` | code for many routes: request ID, logging, errors, auth, rate limit | the business rules of one feature |
| `worker` | background jobs (releasing seats) | receiving HTTP requests |
| `platform` | opening connections: database (then migrations), Redis, limiter, logger | routes or business rules |
| `server` | the router, `http.Server`, the `App` that starts and stops everything | handler logic |
| `di` | wiring everything together (Wire) | any logic other than wiring |
| `config` | reading `config.yaml` and env vars, then checking the values | importing other project packages |

## Wrap-up: where each concern lives

| Concern | Where | Step |
| --- | --- | --- |
| Tickets don't sell beyond the quota | `UPDATE ... WHERE sold + n <= quota` in `repository/booking.go` + `CHECK` in migration 00004 | 7, 9 |
| One seat, one buyer | `UNIQUE (event_id, seat_no)` in migration 00005 | 10 |
| All the seats or none at all | one transaction + one multi-row `INSERT` | 11 |
| No deadlocks | the same lock order: the event row first, then the seats | 11, 15 |
| Event edits don't overwrite each other | the `version` column | 8 |
| Seats aren't held forever | `pending` + `expires_at`, `worker/expirer.go` | 12, 13 |
| Stopping without cutting off work | graceful shutdown of the server and the worker | 14, 33 |
| Several servers, one job | `FOR UPDATE SKIP LOCKED` | 15 |
| Click twice, pay once | the `idempotency_keys` table | 17 |
| Webhooks can't be faked | `payment/signature.go` (HMAC, then timestamp) | 19, 20 |
| Statuses don't break | `CanMove` / `CanMovePayment` + `FOR UPDATE` + `CHECK` | 21, 22 |
| One active payment | partial unique index, migration 00010 | 23 |
| Who may do what | `middleware/auth.go` (login, role), service (owner) | 25, 26, 27 |
| Fast and bot-proof | `service/cache.go`, `middleware/ratelimit.go` | 28, 29, 30 |
| Traceable | `RequestID`, `Logger`, `ErrorHandler` | 31, 32 |
| Wired and run | `server/app.go`, `di/wire.go`, `/healthz`, `/readyz` | 33, 34, 35 |
| Guarded automatically | `*_test.go` | 36, 37 |

The big pattern: **rules about money and seats are always guarded by the database** (conditional `UPDATE`, `UNIQUE`, `CHECK`, row locks). Go code builds friendly error messages, but it is never the only guard.

## Wrap-up: exercise, adding a waiting list feature

How is this structure used when adding a feature? Example: a **waiting list**. When the tickets are sold out, a buyer can sign up with `POST /events/:id/waitlist` and get a queue number.

The rules:

- The user must be logged in.
- Only allowed when the tickets are **sold out**. If tickets are still left, the answer is `409 tickets_left` (just book a ticket).
- One user only once per event: `409 already_waiting`.

This is an **extra exercise**, not part of step 37. The code is in `examples/booking-dari-nol/extra-waitlist`: a copy of step 37 plus this feature. The order goes from the bottom up, the same as the dependency direction:

| No | File | What it does |
| --- | --- | --- |
| 1 | `migrations/00014_create_waitlist.sql` (new) | the `waitlist` table, one user once per event |
| 2 | `model/waitlist.go` (new) | the `WaitlistEntry` struct, the `ErrAlreadyWaiting` and `ErrTicketsLeft` sentinels |
| 3 | `repository/waitlist.go` (new) | a conditional `INSERT`, then count the queue number |
| 4 | `service/waitlist.go` (new) | a logged-in user joins the waiting list |
| 5 | `handler/waitlist.go` (new) | route, `c.Error` |
| 6 | `server/router.go` | register the route with the login middleware |
| 7 | `middleware/errors.go` | two new rows in the `known` table |
| 8 | `di/wire.go` | add three providers, then run `wire` |

## Wrap-up: waiting list, table

```sql
-- +goose Up
-- waiting list for sold-out events; one user only once per event
CREATE TABLE waitlist (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT NOT NULL REFERENCES events (id),
    user_id    BIGINT NOT NULL REFERENCES users (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (event_id, user_id)
);

-- +goose Down
DROP TABLE waitlist;
```

`UNIQUE (event_id, user_id)` makes PostgreSQL reject the same user twice, just like the seat `UNIQUE` in step 10.

## Wrap-up: waiting list, model

```go
package model

import (
	"errors"
	"time"
)

// WaitlistEntry: one user on the waiting list of one event
type WaitlistEntry struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	UserID    int64     `json:"user_id"`
	Position  int64     `json:"position" gorm:"-"` // place on the waiting list, counted when read
	CreatedAt time.Time `json:"created_at"`
}

// TableName: the table name from migration 00014 (GORM would guess "waitlist_entries")
func (WaitlistEntry) TableName() string { return "waitlist" }

var (
	ErrAlreadyWaiting = errors.New("already on the waiting list")
	ErrTicketsLeft    = errors.New("event still has tickets left")
)
```

- `gorm:"-"`: `Position` is not in the table. Its value is calculated when it is read.
- `TableName`: without this method, GORM looks for a table named `waitlist_entries`.

## Wrap-up: waiting list, repository

```go
// Join: join the waiting list, only when the event is sold out
func (r *WaitlistGorm) Join(ctx context.Context, w *model.WaitlistEntry) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. conditional INSERT: the database checks "sold out" in the same statement,
		// like the conditional UPDATE in Book (step 7)
		res := tx.Exec(`INSERT INTO waitlist (event_id, user_id)
			SELECT id, ? FROM events WHERE id = ? AND sold >= quota`, w.UserID, w.EventID)
		if errors.Is(res.Error, gorm.ErrDuplicatedKey) { // UNIQUE (event_id, user_id)
			return model.ErrAlreadyWaiting
		}
		if res.Error != nil {
			return res.Error
		}
		// 2. no row inserted: the event does not exist, or tickets are still left
		if res.RowsAffected == 0 {
			var n int64
			if err := tx.Model(&model.Event{}).Where("id = ?", w.EventID).Count(&n).Error; err != nil {
				return err
			}
			if n == 0 {
				return model.ErrNotFound
			}
			return model.ErrTicketsLeft
		}
		if err := tx.Where("event_id = ? AND user_id = ?", w.EventID, w.UserID).First(w).Error; err != nil {
			return err
		}
		// 3. place = how many people joined earlier, plus this user
		return tx.Model(&model.WaitlistEntry{}).
			Where("event_id = ? AND id <= ?", w.EventID, w.ID).
			Count(&w.Position).Error
	})
}
```

Just like the conditional `UPDATE` in step 7: the condition `sold >= quota` is checked by the database **in the same statement** as the `INSERT`. There is no gap between "check that tickets are sold out" and "join the list". Only if no row was added (`RowsAffected == 0`) do we find out why: the event doesn't exist (404) or tickets are still left (409).

## Wrap-up: waiting list, three outcomes

```anim
{
  "title": "POST /events/:id/waitlist",
  "layout": "graph",
  "nodes": [
    {"id": "ins", "label": "conditional INSERT", "sub": "sold >= quota"},
    {"id": "dup", "label": "409", "sub": "already_waiting", "kind": "end"},
    {"id": "zero", "label": "0 rows added", "kind": "decision"},
    {"id": "nf", "label": "404", "sub": "not_found", "kind": "end"},
    {"id": "left", "label": "409", "sub": "tickets_left", "kind": "end"},
    {"id": "ok", "label": "201", "sub": "position", "kind": "end"}
  ],
  "edges": [
    {"from": "ins", "to": "dup", "label": "23505"},
    {"from": "ins", "to": "zero", "label": "0 rows"},
    {"from": "zero", "to": "nf", "label": "no event"},
    {"from": "zero", "to": "left", "label": "tickets left"},
    {"from": "ins", "to": "ok", "label": "1 row"}
  ],
  "steps": [
    {"nodes": ["ins"], "text": "One INSERT ... SELECT statement. The row is only added if the event exists and sold >= quota."},
    {"nodes": ["ins", "ok"], "edges": ["ins>ok"], "text": "One row is added: the queue number is counted, and the answer is 201."},
    {"nodes": ["ins", "dup"], "edges": ["ins>dup"], "text": "The same user signs up again: UNIQUE refuses with code 23505, and the repository turns it into ErrAlreadyWaiting."},
    {"nodes": ["ins", "zero"], "edges": ["ins>zero"], "text": "No row was added. The repository finds out why."},
    {"nodes": ["zero", "nf", "left"], "edges": ["zero>nf", "zero>left"], "text": "The event doesn't exist: 404. The event exists but its tickets aren't sold out yet: 409 tickets_left."}
  ]
}
```

## Wrap-up: waiting list, service

```go
// WaitlistService: waiting list rules
type WaitlistService struct {
	waitlist repository.WaitlistRepository
}

func NewWaitlistService(waitlist repository.WaitlistRepository) *WaitlistService {
	return &WaitlistService{waitlist: waitlist}
}

// Join: userID joins the waiting list of eventID. The result carries the place (Position).
func (s *WaitlistService) Join(ctx context.Context, userID, eventID int64) (model.WaitlistEntry, error) {
	w := model.WaitlistEntry{EventID: eventID, UserID: userID}
	if err := s.waitlist.Join(ctx, &w); err != nil {
		return model.WaitlistEntry{}, err
	}
	return w, nil
}
```

The service is thin: the "sold out" and "once per event" rules are already guarded by the database.

## Wrap-up: waiting list, handler

```go
// Register: joining the waiting list requires login (auth middleware)
func (h *WaitlistHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
	r.POST("/events/:id/waitlist", auth, h.join)
}

func (h *WaitlistHandler) join(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	w, err := h.svc.Join(c.Request.Context(), middleware.UserID(c), eventID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, w)
}
```

The shape is the same as `BookingHandler`: read the id, call the service with `middleware.UserID(c)`, send JSON. On failure, just `c.Error(err)` and `return`.

## Wrap-up: waiting list, router

The route is registered in the router, with the same login middleware:

In `internal/server/router.go`: add 1 line, change 1 line.

**Where:** function `NewRouter` · line 17

**Before**

```go:del=3
// NewRouter installs the global middleware and then each handler's routes
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**After**

```go:add=3
// NewRouter installs the global middleware and then each handler's routes
func NewRouter(logger *slog.Logger, authSvc *service.AuthService, limiter *redis_rate.Limiter, rate config.RateConfig,
	health *handler.HealthHandler, auth *handler.AuthHandler, events *handler.EventHandler, bookings *handler.BookingHandler, payments *handler.PaymentHandler, waitlist *handler.WaitlistHandler) *gin.Engine {
	handler.JSONFieldNames()
	r := gin.New()
```

**Where:** function `NewRouter` · insert after line 30

**After**

```go:add=3
	bookings.Register(r, requireLogin, bookLimit)
	payments.Register(r, requireLogin)
	waitlist.Register(r, requireLogin)
	return r
}
```

## Wrap-up: waiting list, error table

Two new sentinels are added to the `known` table in `ErrorHandler`, so they are answered with `409` and their own codes:

In `internal/middleware/errors.go`: add 2 lines.

**Where:** `var known` · insert after line 33

**After**

```go:add=3-4
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
	{model.ErrAlreadyWaiting, http.StatusConflict, "already_waiting", "you are already on the waiting list"},
	{model.ErrTicketsLeft, http.StatusConflict, "tickets_left", "tickets are still available, book instead"},
}
```

If you forget, both errors fall through to the last line of `ErrorHandler`: `500 internal`, like what happened to the unknown error in step 32.

## Wrap-up: waiting list, Wire

In `internal/di/wire.go`: add 3 lines.

**Where:** function `InitializeApp` · insert after line 31

**After**

```go:add=3
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		repository.NewWaitlistGorm, wire.Bind(new(repository.WaitlistRepository), new(*repository.WaitlistGorm)),
		service.NewEventCache,
		service.NewEventService,
```

**Where:** function `InitializeApp` · insert after line 36

**After**

```go:add=3
		service.NewPaymentService,
		service.NewAuthService,
		service.NewWaitlistService,
		handler.NewHealthHandler,
		handler.NewEventHandler,
```

**Where:** function `InitializeApp` · insert after line 41

**After**

```go:add=3
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		handler.NewWaitlistHandler,
		worker.NewExpirer,
		server.NewRouter,
```

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

```text
wire: booking/internal/di: wrote .../internal/di/wire_gen.go
```

Wire works out the order by itself. The new `wire_gen.go` has three extra lines, then `waitlistHandler` is passed to `server.NewRouter`:

```go
	waitlistGorm := repository.NewWaitlistGorm(db)
	waitlistService := service.NewWaitlistService(waitlistGorm)
	waitlistHandler := handler.NewWaitlistHandler(waitlistService)
	engine := server.NewRouter(logger, authService, limiter, rateConfig, healthHandler, authHandler, eventHandler, bookingHandler, paymentHandler, waitlistHandler)
```

## Wrap-up: waiting list, run and try it (1/2)

The table is created by a new migration file. No extra command is needed: when the server starts, goose runs the files that haven't run yet:

```text
time=2026-12-30T10:38:43.664+07:00 level=INFO msg="migrate: OK    up 00014_create_waitlist.sql (17.59ms)"
```

The admin (budi, `$ADM`) creates an event with 2 tickets. `$ANI` is ani's token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/events/6/waitlist \
  -H "Authorization: Bearer $ANI"
```

```text
{"error":{"code":"tickets_left","message":"tickets are still available, book instead"}} [409]
```

Tickets are still left, so ani is refused. Then budi books seats 1 and 2 (booking 124). Now the tickets are sold out.

## Wrap-up: waiting list, run and try it (2/2)

| Try | Status | Response |
| --- | --- | --- |
| without a token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `$ANI` | 201 | `{"id":1,"event_id":6,"user_id":3,"position":1,"created_at":"2026-12-30T10:38:44.020132+07:00"}` |
| `$ADM` | 201 | `{"id":2,"event_id":6,"user_id":1,"position":2,"created_at":"2026-12-30T10:38:44.03217+07:00"}` |
| `$ANI` again | 409 | `{"error":{"code":"already_waiting","message":"you are already on the waiting list"}}` |
| event 999 | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| event `abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

What proves the structure works: without changing `RequireLogin`, `RequestID`, or `Logger`, the new feature gets login (401) right away, the same error shape (400, 404, 409), and logs with `request_id`:

```text
time=2026-12-30T10:38:44.023+07:00 level=INFO msg=request request_id=ETRUDRJWLPDV7YYKXI23RI4TVW method=POST path=/events/6/waitlist status=201 latency=4.062527ms
```

## Wrap-up: waiting list, one trap

The first version of our repository used `tx.Raw("INSERT ... RETURNING id, created_at").Scan(w)`. The result (a real result):

```text
{"id":1,"event_id":0,"user_id":0,"position":0,"created_at":"2026-12-30T10:38:13.300545+07:00"} [201]
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

- `Scan` refills the struct from the query result. Columns that are not returned (`event_id`, `user_id`) become 0.
- The duplicate error from `Raw(...).Scan` is **not** translated into `gorm.ErrDuplicatedKey`, so `errors.Is` fails and a user who signs up twice gets a `500`.

With `tx.Exec` and then `RowsAffected` (the same pattern as step 7), both problems are fixed. The lesson: really try every error path, not only the path that succeeds.

## Wrap-up: from step 1 to step 37

| Experiment | At first | Step 37 |
| --- | --- | --- |
| 100 requests at once, quota 10 | step 5: 100 succeed, `sold` = 2 | 10 succeed, 90 `409` |
| 50 people, the same seat | (no seats yet) | 1 succeeds, 49 `409 seat_taken` |
| seat not paid for | step 12: held forever | released by the worker after 10 minutes |
| clicking pay twice | step 16: two payments | one payment, `Idempotent-Replayed: true` |
| fake webhook | step 18: the booking becomes `paid` | `401 bad_signature` |
| old webhook sent again | step 19: accepted | `401 bad_signature` (timestamp too old) |
| money arrives after expiry | step 20: booking `paid` with no seats | `refund_needed`, other people's seats are safe |
| anyone changes an event's price | step 26: possible, with no token | admins only, others get `401` or `403` |
| bot with 100 requests | step 29: 100 seats in 0.55 seconds | 10 seats, the rest `429` |
| database down | step 30: `500` with no trace | `500` with `X-Request-Id`, `/readyz` `503` |
| `main.go` | step 32: 120 lines wired by hand | 37 lines, wiring by Wire |
| tests | none | 4 packages, including 100 goroutines against PostgreSQL |

## Wrap-up: next steps

This API is ready for real use. If you want to keep going as practice:

| Idea | What it is for |
| --- | --- |
| A waiting list that calls people automatically | when a booking is `expired` or `cancelled`, a worker tells person number 1 on the `waitlist` |
| Integrating a real payment gateway (sandbox mode) | replace `cmd/fakepay` with webhooks from Midtrans or Xendit |
| A refund worker | process `refund_needed` payments automatically, with the `SKIP LOCKED` pattern from step 14 |
| A ticket email after `paid` (the **outbox** pattern) | record "send email" in a table in the same transaction, then a worker sends it; the email isn't lost even if the server dies |
| Refresh tokens + logout | like the [Online Shop API](#dari-nol--slides) |
| Seat classes (VIP, regular) with different prices | a `seat_classes` table, the total is calculated per seat |
| Metrics and tracing (Prometheus, OpenTelemetry) | see how many bookings per second and which queries are slow |
| `/readyz` answers 503 when shutdown starts | the load balancer stops sending requests before the server stops |

## Finished project

The step 37 code can also be read **file by file**, with an explanation of every file, a popup for every name in the code, and flow diagrams. Open **[Finished Project](#booking-project--readme-md)** in the menu, under "Ticket Booking API".

There you will also find `docs/curl.md`: every endpoint with example requests and real responses from the step 37 code.
