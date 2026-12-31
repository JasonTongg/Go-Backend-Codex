In these slides we build an **Online Shop API** from zero to a proper API. It has product data (for example Kopi (coffee) priced at 20000), user accounts with register and login, and product image uploads. We start with a very simple version, then improve it bit by bit. By the end, the API is ready for real use.

Every step adds only **one new thing**. So you always know why a line of code is there.

Every step follows the same pattern:

1. **Problem:** what the previous version is missing.
2. **What to do:** a numbered list of actions. Which file to create or open, which code to copy or replace, then save.
3. **Code that may look unfamiliar:** a short explanation of every piece of code you may not know yet, or may have forgotten.
4. **Run and try it:** the exact commands to type, then the **Expected result** (the real result you should see) and which part of it to look at.
5. **But something is still missing:** we look at what isn't handled yet. These slides always say whether you should try it or just read.
6. **Now our API can ...:** a one-sentence summary.

All the code in these slides was run, and every result shown is a real result. The full code of each step is in `examples/gin-dari-nol/step01` to `step53` in this docs repo.

Move between slides with the arrow buttons, or the ← → keys on your keyboard.

> **When to read these slides?** Steps 1 to 8 only need Go and Gin basics. From step 9, the slides use PostgreSQL, GORM, goose, Viper, Redis, JWT, and Wire, which are stages 3 to 6 in the menu. They are best read after stage 5, as practice that brings everything together. Reading them now is fine too: each new tool is introduced slowly in its own step.

## How to use these slides (1/3): two terminals

A **terminal** is the window where you type commands (in VS Code: menu **Terminal → New Terminal**). While following these slides, keep **two terminals** open at the same time, both in the `toko` project folder:

| Terminal | Used for | What it looks like |
| --- | --- | --- |
| **Terminal 1 (server)** | running the server with `go run ...` | once the server runs, this terminal looks "stuck" and doesn't return to the `$` prompt. That is normal: the server is waiting for requests. The log of every request shows up here |
| **Terminal 2 (for trying it)** | sending requests with `curl`, and other commands such as `grep` | every command finishes in a moment, then the `$` prompt comes back |

Rules that always apply:

- **After changing code, the server must be restarted.** The server doesn't re-read code you just saved. How: click Terminal 1, press **Ctrl+C** (the server stops and the `$` prompt comes back), then run `go run ...` again.
- `go run` and `curl` are **never** typed in the same terminal. While the server runs in Terminal 1, that terminal can't be used for other commands.
- Every command box in these slides can be copied whole. Copy one box, paste it into the terminal it names, then press Enter.

## How to use these slides (2/3): changing code

Code in these slides is shown in three ways. The sentence above the code always says which one.

| What it says | What you do |
| --- | --- |
| "**Create a new file** `internal/model/product.go`" | create that file (create its folder first if it doesn't exist), then copy all the code in the box |
| "**Replace everything in** `main.go`" | open the file, delete everything in it, then copy the code in the box. If the code is split over several slides, copy part 1, then paste part 2 below it, and so on, in order |
| **Before** and **After** boxes | change only part of a file (see below) |

How to use the **Before** and **After** boxes:

1. Read the **Where** line. It gives the name of the function (or the `import` block, a struct, and so on) and the line numbers in your file. Example: "**Where:** function `listProducts` · lines 35–42".
2. Find that place in your file. Lines without a color in the box are **position markers**: they are already in your file and don't change.
3. Lines with a **red** background in the Before box: delete them. Lines with a **green** background in the After box: write them in their place. If there is only an After box, you just **insert** the green lines.
4. Save the file (Ctrl+S).

The line numbers in Where are the numbers in the file **before** you change anything. Once you insert some lines, the numbers below them shift. So the main guide is the function name and the marker lines.

Below every piece of code there is a list called **Code that may look unfamiliar**: a one-line explanation of every part you may not know yet, or may have forgotten. Parts already explained in an earlier step are recalled with the word "Remember:".

## How to use these slides (3/3): the expected result

Every command is followed by an **Expected result** box. It is the real result we got when running the same command. Your result should be the same, except for the parts that always change:

| Parts that may differ | Example |
| --- | --- |
| date and time | `Date: Wed, 30 Dec 2026 06:53:34 GMT`, `2026/12/30 13:53:34` |
| durations in the log | `16.37µs` |
| tokens, random codes, and random file names (from step 29) | `eyJhbGciOi...` |

A `...` inside a result means we shortened part of it to fit on the slide.

If your result is different, look in the **If your result is different** box. These boxes are where beginners often get stuck, for example when the server isn't running, you forgot to restart, or the database isn't up. If you don't find your case, compare your code with that step's full code in the `examples/gin-dari-nol/stepNN` folder.

## Getting ready: check the tools you need

You need three things: **Go 1.26** or newer, **curl**, and a code editor (for example VS Code). The commands in these slides are written for a **bash** terminal. On Linux and macOS, the built-in terminal is fine. On Windows, use **Git Bash** or **WSL**, not Command Prompt.

Check Go. Type in a terminal:

```bash
go version
```

**Expected result** (the version may be newer, and `linux/amd64` may differ depending on your computer):

```text
go version go1.26.0 linux/amd64
```

Check curl:

```bash
curl --version
```

**Expected result:** the first line starts with `curl` and a version number, for example:

```text
curl 8.5.0 (x86_64-pc-linux-gnu) libcurl/8.5.0 OpenSSL/3.0.13 ...
```

**If your result is different:** `command not found` means the program isn't installed. Install Go from go.dev/dl, then close and reopen the terminal.

PostgreSQL (the database) is only used from step 9, and Redis from step 16. Both must already be installed and running on your computer before those steps. How to create the database for this project and check the connection is explained in steps 9 and 16. Note: some outputs in these slides use port 15433 (PostgreSQL) and 16390 (Redis), because the experiments ran on separate databases. On your computer, use the default ports 5432 and 6379 as in `config.yaml`.

## Words you will see a lot

Picture a restaurant. You (the customer) order from a waiter, the waiter passes it to the kitchen, then brings your order back. An API works in a similar way.

| Term | Meaning | In the restaurant |
| --- | --- | --- |
| **server** | a program that waits for requests and answers them | the restaurant |
| **client** | a program that sends requests, for example a browser, a phone app, or `curl` | the customer |
| **request** | a message from the client to the server | the order |
| **response** | the server's answer to the client | the food that is served |
| **API** | the list of requests a server can handle, with the shape of each answer | the menu |
| **endpoint** / **route** | one address that can be requested, for example `GET /products` | one item on the menu |
| **handler** | the function that runs for one route | the cook who makes that dish |
| **JSON** | a text format for sending data, for example `{"name":"Kopi","price":20000}` | the language written on the bill |
| **status code** | a number in the response that tells the outcome: `200` success, `404` not found, `400` bad request, `500` server error | "order ready" or "sold out" |

`curl` is a terminal program for sending requests. We use it as the client throughout these slides.

## The journey

| Step | What is added | Why |
| --- | --- | --- |
| 1 | Plain `net/http`, one endpoint | the zero point: Go alone can already be a server |
| 2 | Gin | routing and JSON become shorter |
| 3 | Product CRUD in memory | an API that is actually useful |
| 4 | `sync.RWMutex` | data isn't corrupted when many requests arrive at once |
| 5 | Binding + validation | bad input is rejected with a clear message |
| 6 | `model` + `repository` | data storage is separated from the routes |
| 7 | `service` | business rules get their own place |
| 8 | `handler` + `cmd/api` | `main.go` only wires things together |
| 9 | PostgreSQL + GORM | data isn't lost when the server stops |
| 10 | Migrations with goose | table changes are recorded and run in order |
| 11 | `created_at` and `updated_at` | know when data was created and changed |
| 12 | Connection pool | many requests don't flood PostgreSQL |
| 13 | Pagination with `after_id` | the product list is split into pages, nothing is skipped |
| 14 | Viper | database address, port, and pool are no longer written in the code |
| 15 | Config check at start | the server refuses to run with a wrong config |
| 16 | Redis cache | product GETs are faster, the database is lighter |
| 17 | Redis time limits | a stuck Redis doesn't hold requests |
| 18 | Versioned keys + random TTL | cache entries don't clash and don't expire all at once |
| 19 | Remembering missing products | ids that don't exist don't keep hitting the database |
| 20 | `singleflight` | many requests at once need only one query |
| 21 | Our own logger middleware | understand how middleware and `c.Next()` work |
| 22 | Request ID + `slog` logs | every request can be traced in the log |
| 23 | Logger in the context | logs from the service carry the request ID too |
| 24 | Recovery, 404, 405 as JSON | the client always receives JSON |
| 25 | `c.Error` + error middleware | errors are answered in one place, the cause of a 500 is logged |
| 26 | `AppError` | every kind of error takes the same path |
| 27 | CORS | a frontend on another address may call the API |
| 28 | Rate limit | one client can't flood the API |
| 29 | Users, register, login + bcrypt | accounts with safe passwords |
| 30 | Login always takes the same time | an attacker can't guess which emails are registered |
| 31 | Login attempt limits | passwords can't be guessed over and over |
| 32 | JWT tokens + auth middleware | only logged-in users may write data |
| 33 | Admin role | only admins may change products |
| 34 | Per-user rate limit | users on one Wi-Fi don't use up each other's quota |
| 35 | Refresh token + logout | short access tokens, users still don't log in often |
| 36 | Per-request timeout | a slow query doesn't hold the client forever |
| 37 | Upload one file | products can have a photo |
| 38 | Upload many files | several photos in one request |
| 39 | Simple upload checks | obviously wrong files are rejected, names don't clash |
| 40 | Complete upload | body limit, real content check, admin only, all or nothing |
| 41 | `r.Static` | uploaded images can be opened by URL |
| 42 | Image attached to a product | a product stores the address of its image |
| 43 | Wiring by hand (providers) | a short `main.go`, every component has a constructor |
| 44 | Google Wire | the wiring code is generated |
| 45 | `http.Server` + graceful shutdown | a server that is safe in production |
| 46 | Health checks `/healthz` and `/readyz` | the load balancer knows when the server is ready or stopping |
| 47 | Testing with `httptest` | API behavior is checked automatically, without a database |
| 48 | Service tests with a fake Redis | cache and auth are checked automatically |
| 49 | Our own error messages | `min=8` becomes a sentence people can read |
| 50 | The validator's translations | validation messages in English or Indonesian, following `Accept-Language` |
| 51 | Field names from the `json` tag | keys and sentences use the same names as the JSON |
| 52 | Field errors as objects | clients read `rule` and `param`, full paths for nested input |
| 53 | Every message in the client's language | every error in the client's language, with a `Content-Language` header |

Many terms in this table may be new to you. That's fine: each one is explained the first time it is used. Steps 1 to 16 build the API. Steps 17 to 53 make it ready for real use.

## Step 1: the simplest API (1/2)

In this step you will build your first server, which answers `GET /ping` with `{"message":"pong"}`.

**What it is for:** seeing that Go alone, with no extra **library** (ready-made code written by someone else), can already be a web server. This is the zero point we will keep improving.

**What to do:**

1. Open a terminal (this will be **Terminal 1**), then go to the folder where you usually keep your projects.
2. Create the `toko` folder, go into it, then turn it into a Go project. Copy these three lines:

```bash
mkdir toko
cd toko
go mod init toko
```

**Expected result:**

```text
go: creating new go.mod: module toko
```

3. Open the `toko` folder in your editor (in VS Code: **File → Open Folder**). It now holds one file: `go.mod`.
4. Create a new file `main.go` in the `toko` folder (next to `go.mod`), then copy the code from the next slide. Save.

| New term | Meaning |
| --- | --- |
| **module** | one Go project. Marked by the `go.mod` file, which holds the project name (`toko`) and the list of libraries it uses |
| `mkdir` | creates a new folder |
| `cd` | moves to another folder |

## Step 1: the simplest API (2/2)

**Create a new file** `main.go`:

@@code step01/main.go@@

How it works: we register one **route** (`GET /ping`) with the function that answers it, then start the server on **port** 8080. A port is a numbered "door" on the computer where the server waits for requests.

**Code that may look unfamiliar:**

- `package main`: this file belongs to a program that can be run. Go starts running the program from the `main` function.
- `import (...)`: the list of Go's built-in packages we use. `encoding/json` to build JSON, `log` to print to the terminal, `net/http` for the web server.
- `// ...`: a **comment**. A note for humans, it doesn't run.
- `http.HandleFunc("GET /ping", ...)`: register a route. It means: "when a `GET` request to `/ping` arrives, run this function". That function is called a **handler**.
- `func(w http.ResponseWriter, r *http.Request) { ... }`: a function without a name, given directly as the handler. `w` is where the response is written, `r` holds the client's request.
- `*http.Request`: the `*` means **pointer**. The handler receives the address of the real request, not a copy. See [Pointer: meaning](#pointer--arti).
- `w.Header().Set("Content-Type", "application/json")`: write the header that tells the client the content is JSON.
- `map[string]string{"message": "pong"}`: a **map** holds key and value pairs. `json.NewEncoder(w).Encode(...)` turns it into `{"message":"pong"}` and writes it to `w`.
- `log.Println("listening on :8080")`: print one line to the terminal, starting with the date and time.
- `log.Fatal(http.ListenAndServe(":8080", nil))`: start the server on port 8080. This function keeps running as long as the server lives. If it fails (for example the port is already in use), `log.Fatal` prints the error and stops the program.

## Step 1: run the server

**Terminal 1 (server):** make sure you are in the `toko` folder, then run:

```bash
go run .
```

`go run .` compiles (translates the code into a program) every `.go` file in this folder, then runs it right away. The dot (`.`) means "this folder".

**Expected result** (the time at the start will differ):

```text
2026/12/30 13:53:34 listening on :8080
```

After this line appears, Terminal 1 looks stuck and doesn't return to the `$` prompt. That means the server is running and waiting for requests. Leave this terminal open.

**If your result is different:**

| Message | Meaning | What to do |
| --- | --- | --- |
| `go: go.mod file not found in current directory or any parent directory` | you are not in the `toko` folder | `cd toko`, then try again |
| `listen tcp :8080: bind: address already in use` then `exit status 1` | port 8080 is already used by another program, usually an old server still running in another terminal | find the terminal still running a server, press Ctrl+C there, then try again |

## Step 1: try it from Terminal 2

Open a second terminal (in VS Code: the **+** button in the terminal panel). This is **Terminal 2 (for trying it)**. Move into the `toko` folder here too with `cd`, because later this terminal is also used for commands such as `grep` that read the project's files. Then send a `GET /ping` request:

```bash
curl -i localhost:8080/ping
```

The `-i` option makes curl print the response status and **headers** too. Headers are extra notes above the content of the response.

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json
Date: Wed, 30 Dec 2026 06:53:34 GMT
Content-Length: 19

{"message":"pong"}
```

| Part | Meaning |
| --- | --- |
| `200 OK` | the route was found and the handler ran without an error |
| `Content-Type: application/json` | the client knows the content is JSON. We wrote this header ourselves |
| `{"message":"pong"}` | the **body** (the main content of the response), from `json.NewEncoder(w).Encode(...)` |

Look at `200 OK` and the body `{"message":"pong"}`: they are the sign that our server works.

The **method** is the kind of request: `GET` to read, `POST` to add, and so on. The `-X POST` option changes the method. Still in Terminal 2:

```bash
curl -i -X POST localhost:8080/ping
```

**Expected result:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, HEAD
Content-Type: text/plain; charset=utf-8
X-Content-Type-Options: nosniff
Date: Wed, 30 Dec 2026 06:53:34 GMT
Content-Length: 19

Method Not Allowed
```

Look at `405 Method Not Allowed` and `Allow: GET, HEAD`: our route is only for `GET`.

**If your result is different:** `curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server` means the server in Terminal 1 isn't running. Look at Terminal 1: if it is back at the `$` prompt, run `go run .` again.

## Step 1: but something is still missing

Look at **Terminal 1** after those two requests. It still shows the same thing:

```text
2026/12/30 13:53:34 listening on :8080
```

There is only the one line from our `log.Println`. **Requests are not logged at all.** If a client gets an error, we will never know.

The second gap: we write everything ourselves, so it is easy to forget something. **Try it yourself:**

1. In `main.go`, delete the line `w.Header().Set("Content-Type", "application/json")`, then save.
2. Terminal 1: press Ctrl+C, then `go run .` again.
3. Terminal 2: run `curl -i localhost:8080/ping` again.

**Expected result:**

```text
HTTP/1.1 200 OK
Date: Wed, 30 Dec 2026 06:53:35 GMT
Content-Length: 19
Content-Type: text/plain; charset=utf-8

{"message":"pong"}
```

Look at `Content-Type: text/plain`. The body is still JSON, but Go guesses it is plain text. A client that reads the header will get it wrong.

4. Put back the line you deleted (Ctrl+Z in the editor), then save.

Other features we need later would have to be written by hand too: path parameters, validation, and middleware (all explained in later steps). In step 2 we use **Gin**: JSON takes one line, `c.JSON(...)`, the header is filled in for us, and every request is logged.

**Now our API can** answer `GET /ping` with JSON.

## Step 2: moving to Gin (1/2)

In this step you will replace the step 1 code with **Gin**, the most popular web framework in Go.

**Problem:** in step 1, every handler has to write the header and turn the data into JSON itself, and requests are not logged.

A **framework** is a big library that already provides the skeleton, so we only fill in the parts that matter. Gin handles the header and the JSON with one line, `c.JSON(...)`.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the step 1 server. Wait until the `$` prompt comes back.
2. Still in Terminal 1, in the `toko` folder, install Gin:

```bash
go get github.com/gin-gonic/gin@v1.12.0
```

`go get` downloads a library and records it in `go.mod`. The `@v1.12.0` part picks the same version we used, so your results match the slides exactly.

**Expected result** (the full list is about 30 lines, shortened here):

```text
go: added github.com/bytedance/gopkg v0.1.3
...
go: added github.com/gin-gonic/gin v1.12.0
...
go: added google.golang.org/protobuf v1.36.10
```

The important line is `go: added github.com/gin-gonic/gin v1.12.0`. The other lines are libraries Gin needs. If your computer downloads them for the first time, you may also see `go: downloading ...` lines. That is normal.

3. Go to the next slide to change `main.go`.

## Step 2: moving to Gin (2/2)

**Replace everything in** `main.go`: almost every line changes, so the easiest way is to delete everything in `main.go`, then copy the whole **After** box. Save.

@@diff step01/main.go step02/main.go n=20@@

**Code that may look unfamiliar:**

- `"github.com/gin-gonic/gin"`: import the Gin library we just installed with `go get`. In the code, this package is called `gin`.
- `r := gin.Default()`: create a **router**, the part that matches each request with its handler. The `:=` means "create a new variable `r` and fill it with the result on the right". This router already has two built-in features attached: **Logger** (logs every request) and **Recovery** (if our code **panics**, meaning it crashes halfway, the server doesn't die with it).
- `r.GET("/ping", func(c *gin.Context) { ... })`: register the route `GET /ping`. A Gin handler takes one parameter, `c`, which holds the request and the tools to answer it.
- `c.JSON(http.StatusOK, gin.H{"message": "pong"})`: send status 200 and a JSON body. `http.StatusOK` is another name for the number 200. `gin.H` is short for `map[string]any`, a map for building JSON.
- `r.Run(":8080")`: start the server on port 8080.

## Step 2: run the server

**Terminal 1 (server):**

```bash
go run .
```

**Expected result:**

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /ping                     --> main.main.func1 (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

How to read it:

- The `[WARNING]` lines are only advice from Gin, **not errors**. The server runs normally. We deal with them in later steps.
- `GET /ping --> main.main.func1`: Gin shows the list of registered routes. Here there is one.
- `Listening and serving HTTP on :8080`: the server is ready for requests.

**If your result is different:** `main.go:6:2: no required module provides package github.com/gin-gonic/gin; to add it:` means Gin isn't installed in this project. Run the `go get` command from the previous slide in the `toko` folder, then run `go run .` again.

## Step 2: try it from Terminal 2

**Terminal 2 (for trying it):**

```bash
curl -i localhost:8080/ping
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

{"message":"pong"}
```

The body is the same as in step 1. Look at the header `Content-Type: application/json; charset=utf-8`: we didn't write it, `c.JSON` filled it in.

Now try the wrong method:

```bash
curl -i -X POST localhost:8080/ping
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

404 page not found
```

Note the difference from step 1. By default, Gin answers **404** for a wrong method, not 405. The full explanation and how to change it are in [Golang Gin: Routing](#gin--routing).

Now look at **Terminal 1**. Below the `Listening and serving` line, there is one line for every request:

```text
[GIN] 2026/12/30 - 13:54:07 | 200 |  16.37µs |             ::1 | GET      "/ping"
[GIN] 2026/12/30 - 13:54:07 | 404 |    413ns |             ::1 | POST     "/ping"
```

How to read one log line: time, status, how long it took, the client's address (`::1` means your own computer), the method, then the path. In step 1, Terminal 1 logged nothing.

## Step 2: but something is still missing

This API only has `/ping`. Run this command in **Terminal 2** to ask for product data:

```bash
curl -i localhost:8080/products
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Date: Wed, 30 Dec 2026 06:54:07 GMT
Content-Length: 18

404 page not found
```

Look at `404 Not Found`: the `/products` route doesn't exist yet. Terminal 1 also logs it as `| 404 | ... | GET "/products"`. A shop needs a list of products that can be read, added, changed, and deleted. That is what we build in step 3.

**Now our API can** do the same with shorter code, plus logging and protection from panics.

## Step 3: product CRUD in memory (1/5)

In this step you will build five routes for managing products.

**Problem:** `/ping` is no use to a shop. We need a list of products that can be read, added, changed, and deleted. These four actions are called **CRUD** (Create, Read, Update, Delete).

| New term | Meaning |
| --- | --- |
| **struct** | a container with several named pieces of data, for example `Product` with `ID`, `Name`, `Price` |
| **slice** | a list of data in Go, for example `[]Product` is a list of products |
| **memory** | where a program keeps data while it runs. Its content is gone when the program stops |
| **path parameter** | a part of the address that changes, for example `2` in `/products/2` |
| **query string** | the part of the address after the `?`, for example `?q=ko` |

For now the data is kept in a **slice** in memory. The database comes in step 9.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the step 2 server.
2. Open `main.go`, then delete everything in it.
3. Copy **part 1** (next slide) into `main.go`. Then paste **parts 2**, **3**, and **4** below it, in order, each separated by one empty line.
4. Save. The code is 104 lines in total.

## Step 3: product CRUD in memory (2/5)

**Part 1 of 4** (replace everything in `main.go`, starting here): the `Product` struct, the starting data, and the list of routes.

@@code step03/main.go 1-31@@

**Code that may look unfamiliar:**

- `type Product struct { ... }`: create a new data type named `Product` with three fields: `ID`, `Name`, `Price`. `int64` is a whole number, `string` is text.
- `` `json:"id"` ``: a **struct tag**. It sets the key name in the JSON: `id`, not `ID`.
- `var ( ... )`: create several variables at once, outside any function. Every function in this file can use them.
- `[]Product{{ID: 1, ...}, {ID: 2, ...}}`: a slice with two starting products, Kopi and Teh.
- `int64(3)`: the number 3 with type `int64`. `nextID` is the id for the next product.
- `r.GET("/products", listProducts)`: register a route. This time the handler isn't a nameless function but the name of a function written below (`listProducts`). Note: no parentheses, because we hand over the function, we don't call it.
- `GET`, `POST`, `PUT`, `DELETE`: the methods to read, add, change, and delete.
- `"/products/:id"`: the `:id` part is where the path parameter goes. `/products/2` matches this route, with `id` set to `2`.

## Step 3: product CRUD in memory (3/5)

**Part 2 of 4** (paste below part 1): the product list, and a helper function that finds one product.

@@code step03/main.go 33-60@@

**Code that may look unfamiliar:**

- `c.Query("q")`: read the value of `q` from the query string, for example `ko` from `?q=ko`. If it isn't there, the result is empty text, and every product matches.
- `strings.ToLower(...)` and `strings.Contains(a, b)`: turn text into lowercase, then check "does `a` contain `b`". So the search doesn't care about upper or lower case.
- `for _, p := range products { ... }`: repeat for every product. `p` holds the product. `_` means "we don't use this value (its position)".
- `out = append(out, p)`: add `p` to the end of the slice `out`.
- `func findIndex(c *gin.Context) (int, bool)`: this function returns **two values**: the product's position in the slice, and `true`/`false` (found or not).
- `c.Param("id")`: read the path parameter `id`. Its value is always text, so `strconv.ParseInt(..., 10, 64)` turns it into a number (base 10, 64 bits).
- `id, err := ...` then `if err != nil { ... return }`: the most common pattern in Go. A function that can fail returns `err`. If `err` isn't empty (`nil` means empty), send an error and stop with `return`.
- `gin.H{"error": "id must be a number"}`: the JSON `{"error":"id must be a number"}`. Remember: `gin.H` is a map for building JSON.

## Step 3: product CRUD in memory (4/5)

**Part 3 of 4** (paste below part 2): reading one product, and adding a product.

@@code step03/main.go 62-80@@

**Code that may look unfamiliar:**

- `i, ok := findIndex(c)` then `if !ok { return }`: take both values from `findIndex`. The `!` means "not". If nothing is found, `findIndex` has already sent the error response, so the handler just stops.
- `products[i]`: take the product at position `i` in the slice.
- `var p Product`: create a variable `p` of type `Product`, still empty.
- `c.ShouldBindJSON(&p)`: read the JSON body of the request and fill it into `p`. The `&` means "give the address of `p`", so Gin can fill the real variable `p`, not a copy. See [Pointer: meaning](#pointer--arti).
- `if err := ...; err != nil { ... }`: create `err` and check it on the same line. `err` only exists inside that `if`.
- `p.ID = nextID` then `nextID++`: the id is chosen by the server, not the client. `++` adds 1.
- `http.StatusCreated`: the number **201 Created**, the right status for new data.

## Step 3: product CRUD in memory (5/5)

**Part 4 of 4** (paste below part 3): changing and deleting a product.

@@code step03/main.go 82-104@@

**Code that may look unfamiliar:**

- `p.ID = products[i].ID` then `products[i] = p`: keep the old id, then overwrite the old product with the new data.
- `append(products[:i], products[i+1:]...)`: remove the product at position `i`. `products[:i]` is every product before `i`, `products[i+1:]` is every product after it. The `...` means "put its items in one by one", so the two parts are joined.
- `c.Status(http.StatusNoContent)`: send status **204** with no body. It means "success, nothing to send back".

## Step 3: run the server

**Terminal 1 (server):** make sure the old server has stopped (Ctrl+C), then:

```bash
go run .
```

**Expected result** (the `[WARNING]` lines above it are the same as in step 2, shortened here):

```text
...
[GIN-debug] GET    /products                 --> main.listProducts (3 handlers)
[GIN-debug] GET    /products/:id             --> main.getProduct (3 handlers)
[GIN-debug] POST   /products                 --> main.createProduct (3 handlers)
[GIN-debug] PUT    /products/:id             --> main.updateProduct (3 handlers)
[GIN-debug] DELETE /products/:id             --> main.deleteProduct (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Look at the five route lines: each route is connected to a function you wrote.

**If your result is different:** if the server doesn't start and you see a `# toko` line followed by a message that starts with `./main.go:` and two numbers, the code doesn't compile. Usually a part was skipped or cut off while copying. The first number is the line with the problem. Compare the four parts again. An example of such a message is in step 5.

## Step 3: how to write the curl commands

From now on we use a shorter form of curl. An example for adding a product:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

| Part | Meaning |
| --- | --- |
| `-s` | don't print progress information, only the result |
| `-w ' [%{http_code}]\n'` | after the body, print the status in square brackets, for example ` [201]` |
| `-X POST` | use the POST method. For `GET`, this part isn't needed |
| `-H 'Content-Type: application/json'` | add a header: "the body I send is JSON" |
| `-d '{...}'` | the body that is sent, here the new product's data |
| `\` at the end of a line | the command continues on the next line |

So the result is always one line: the server's body, then the status. Example: `{"id":3,"name":"Susu","price":18000} [201]`.

Copy every command box whole, including its continuation lines. If the address contains a `?`, put the address in single quotes (`'...'`), as on the next slide.

## Step 3: try reading products

Every command on this slide and the next ones runs in **Terminal 2**, in order, with the server from the "run the server" slide still running.

1. List all products:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

2. Search for products whose name contains "ko":

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=ko'
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

3. A product that doesn't exist, then an id that isn't a number:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":"product not found"} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":"id must be a number"} [400]
```

Look at the statuses: `[404]` for a product that doesn't exist, `[400]` for a badly written id.

## Step 3: try adding and changing

4. Add the product Susu (milk):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

Look at `"id":3` (the id from the server) and `[201]`.

5. Change product 3 into Susu Coklat (chocolate milk):

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu Coklat","price":21000} [200]
```

The id stays `3`: only the name and price change.

**If your result is different:** if the POST gave `"id":4` or higher, you had already added products before. That isn't wrong. Stop the server (Ctrl+C), start it again, then repeat from number 1 so the ids match the slides.

## Step 3: try deleting

6. Delete product 2 (Teh):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

**Expected result:**

```text
 [204]
```

There is only the status `[204]`, no body. That is indeed the right answer: "success, no content".

7. Run the same command once more:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

**Expected result:**

```text
{"error":"product not found"} [404]
```

The second one answers `[404]`, because product 2 really is gone.

Summary of step 3:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |
| `GET /products?q=ko` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products/99` | 404 | `{"error":"product not found"}` |
| `GET /products/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /products` `{"name":"Susu","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":21000}` | 200 | `{"id":3,"name":"Susu Coklat","price":21000}` |
| `DELETE /products/2` | 204 | (empty) |
| `DELETE /products/2` | 404 | `{"error":"product not found"}` |

## Step 3: but something is still missing (1/2)

**Try it yourself** in Terminal 2, with the same server still running.

First, send a product with no name and a negative price:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Expected result:**

```text
{"id":4,"name":"","price":-5} [201]
```

Data that is clearly wrong is still saved with `[201]`.

Second, look at the product list now:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":3,"name":"Susu Coklat","price":21000},{"id":4,"name":"","price":-5}] [200]
```

Then restart the server: click Terminal 1, press Ctrl+C, run `go run .` again. After that, in Terminal 2, run the same list command once more.

**Expected result** (after the restart):

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Susu Coklat and product id 4 are gone, and Teh is back. The slice only lives in the program's memory, so it goes back to the starting data every time the program stops.

## Step 3: but something is still missing (2/2)

Third, and most dangerous: when many requests arrive at the same time, the data can be corrupted **without any error**. We prove it in step 4.

| Gap | Fixed in |
| --- | --- |
| data corrupted when many requests arrive at once | step 4 |
| bad input is accepted | step 5 |
| data lost on restart | step 9 |

**Now our API can** do product CRUD, but its data isn't safe yet.

## Step 4: the data race problem (1/3)

In this step you will see data get corrupted when many requests arrive at once, then fix it with a lock.

**Problem:** Gin runs every request in its own **goroutine**. So many requests can be handled **at the same time**. In step 3, all of them read and write the same `products` and `nextID` without any protection.

| New term | Meaning |
| --- | --- |
| **goroutine** | a small "worker" in Go that can run at the same time as other workers |
| **data race** | two goroutines change the same data at the same time, so the result is a mess. Like two cashiers writing on the same line of one receipt book |
| **race detector** | a tool built into Go that detects data races while the program runs. Turned on with `-race` |

On the next slide we prove the problem with the race detector. The code is still the **step 3 code**: don't change `main.go` yet.

## Step 4: the data race problem (2/3)

**Try it yourself.**

1. **Terminal 1 (server):** press Ctrl+C, then start the server with the race detector:

```bash
go run -race .
```

Compiling with `-race` takes longer than usual (up to a minute the first time). Wait until `Listening and serving HTTP on :8080` appears, as usual.

2. **Terminal 2:** send 50 POSTs at once. Copy this box whole (four lines):

```bash
for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
```

- `for i in $(seq 50); do ... done` repeats the curl command 50 times.
- `-o /dev/null` throws away the response body, so the screen doesn't fill up.
- The `&` runs each curl in the background, so all 50 requests are sent almost at the same time. `wait` waits for all of them to finish.

**Expected result:** no output. The `$` prompt comes back once all requests are done.

3. **Terminal 2:** count the products. `grep -o '"id"'` prints every `"id"` it finds, and `wc -l` counts the lines:

```bash
curl -s localhost:8080/products | grep -o '"id"' | wc -l
```

**Expected result** on our machine (your number may differ every time you try):

```text
51
```

There should be 2 + 50 = **52** products. One product is missing, even though every request answered success.

## Step 4: the data race problem (3/3)

4. Look at **Terminal 1**. Between the `[GIN]` log lines there are several warnings like this one (shortened):

```text
==================
WARNING: DATA RACE
Read at 0x0000020f11a0 by goroutine 12:
  main.createProduct()
      .../toko/main.go:76 +0x1d0
...
```

`main.go:76` is the line `p.ID = nextID` in `createProduct`. In our run there were **7 warnings**. The cause: two requests read the same `nextID`, then overwrite each other on `append`.

**If your result is different:**

- Your number is 52 but there are `WARNING: DATA RACE` warnings: the data race still happened, this time by luck nothing was lost. Repeat steps 2 and 3 a few times.
- `go: -race requires cgo; enable cgo by setting CGO_ENABLED=1`: the race detector needs a C compiler (this often happens on Windows). Run `go run .` without `-race`. The warnings won't appear, but a count below 52 can still show up. If it doesn't, just read the results on this slide.

```anim
{
  "title": "Two requests write the same data without protection",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "data", "label": "`products`", "sub": "`nextID`"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "data", "id": "ra", "label": "read `nextID`"},
    {"from": "b", "to": "data", "id": "rb", "label": "read `nextID`"},
    {"from": "a", "to": "data", "id": "wa", "label": "`append`"},
    {"from": "b", "to": "data", "id": "wb", "label": "`append`"},
    {"from": "data", "to": "data", "id": "lost", "label": "1 product lost"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin runs every request in its own goroutine, so requests A and B are handled at the same time."},
    {"nodes": ["a", "data"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "Request A reads `nextID`."},
    {"nodes": ["b", "data"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "Request B reads the same `nextID` before A is done."},
    {"nodes": ["a", "data"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "Request A adds its product with `append`."},
    {"nodes": ["b", "data"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "Request B does an `append` too, and the two overwrite each other."},
    {"nodes": ["data"], "edges": ["lost"], "text": "One product vanishes without a single error in any response; in the run above, 1 vanished."}
  ]
}
```

## Step 4: adding sync.RWMutex (1/2)

The fix is a **mutex** (short for *mutual exclusion*), a lock for data. Like the lock on a fitting room in a clothes shop: while one person is inside, the others wait outside.

`sync.RWMutex` is a mutex with two kinds of lock: only one goroutine may **write** at a time, but many goroutines may **read** at the same time.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `main.go`. On this slide and the next there are eight places to change. For each box: find the place using the **Where** line and the lines without a color, then insert the green lines.
3. Save once all eight places are done.

@@diff step03/main.go step04/main.go n=1 hunks=1-4@@

**Code that may look unfamiliar:**

- `"sync"`: Go's built-in package with tools for protecting data shared by goroutines, including the mutex.
- `mu sync.RWMutex`: the lock variable for `products` and `nextID`. It doesn't need a value: its empty value is ready to use.
- `mu.RLock()`: take the **read** lock. Many handlers may hold the read lock at the same time, but nobody may write.
- `defer mu.RUnlock()`: `defer` means "run this line when the function ends". So the lock is always released, wherever the function stops.
- The comment on `findIndex` is a reminder: this function doesn't lock by itself. Its caller must already hold `mu`.

## Step 4: adding sync.RWMutex (2/2)

The next four places, still in `main.go`:

@@diff step03/main.go step04/main.go n=1 hunks=5-8@@

**Code that may look unfamiliar:**

- `mu.Lock()` and `defer mu.Unlock()`: take the **write** lock. While it is held, other handlers (reading or writing) wait.
- `get` only reads, so it uses `RLock`. `create`, `update`, and `delete` change data, so they use `Lock`.
- In `updateProduct`, the lock is taken **after** the body is read. So a client that is slow to send its body doesn't make other requests wait.

## Step 4: run and try it

Repeat exactly the same experiment with the step 4 code.

1. **Terminal 1 (server):** make sure the old server has stopped (Ctrl+C), then:

```bash
go run -race .
```

**Expected result:** the same as in step 3, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** send 50 POSTs at once again:

```bash
for i in $(seq 50); do
  curl -s -o /dev/null -X POST localhost:8080/products \
    -H 'Content-Type: application/json' -d '{"name":"Roti","price":10000}' &
done; wait
```

3. **Terminal 2:** count the products:

```bash
curl -s localhost:8080/products | grep -o '"id"' | wc -l
```

**Expected result:**

```text
52
```

4. Look at **Terminal 1**: there are only `[GIN] ... | 201 | ... POST "/products"` log lines, without a single `WARNING: DATA RACE`.

| Version | Number of products | `WARNING: DATA RACE` warnings |
| --- | --- | --- |
| Step 3 (no protection) | 51 | 7 |
| Step 4 (with mutex) | 52 | 0 |

`52` = 2 starting products + 50 POSTs, nothing lost. The race detector watches every memory access. No warnings means no two goroutines touched `products` at the same time without the lock.

**If your result is different:** if warnings still appear, probably one of the eight places was skipped, or the server wasn't restarted after saving `main.go`. Look at the function name below `WARNING: DATA RACE`: that is the function that isn't locked yet.

## Step 4: but something is still missing

The data is safe from races now, but it can still contain nonsense. **Try it yourself:** restart the server without `-race` (Terminal 1: Ctrl+C, then `go run .`), then run in Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Expected result:**

```text
{"id":3,"name":"","price":-5} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000},{"id":3,"name":"","price":-5}] [200]
```

A product with no name and a price of −5 is accepted (`[201]`), then shows up in the product list for everyone.

The second gap: errors are only text. Send the price as words:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":"mahal"}'
```

**Expected result:**

```text
{"error":"invalid JSON body"} [400]
```

There is no error code a client program can check, and the client doesn't know which field is wrong.

In step 5 we add **input validation** (checking the content of data before saving it) and one error shape for every response.

**Now our API can** serve many requests at once without losing data.

## Step 5: input validation (1/6)

In this step you will reject bad input, and give every error the same shape.

**Problem:** in step 4, `{"name":"","price":-5}` was still saved. Also, errors are sent as plain text, so a client can hardly tell the kinds of error apart.

The fix has two parts:

1. An **input-only** struct, with `binding` tags that hold the rules. Gin checks those rules automatically in `ShouldBindJSON` (for the body) or `ShouldBindQuery` (for the query string).
2. One **error shape** for every response: `{"error": {"code", "message"}}`. `code` is a short code for programs to read, `message` is a message for people to read.

| New term | Meaning |
| --- | --- |
| **validation** | checking the content of data before saving it, for example "the name is required" |
| **binding** | Gin reading the request (JSON body or query string) and filling it into a struct |
| **validator** | the library Gin uses to check the rules in the `binding` tag. It was installed together with Gin |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `main.go`. There are nine places to change, spread over the next five slides. Work in order from top to bottom. For each box: find the place using **Where**, delete the red lines, write the green lines.
3. Save once all nine places are done. No `go get` needed: the validator library was installed together with Gin in step 2.

## Step 5: input validation (2/6)

The first three places: two new imports, and two structs for input.

@@diff step04/main.go step05/main.go hunks=1-3@@

**Code that may look unfamiliar:**

- `"errors"`: Go's built-in package for checking what kind of error something is.
- `"github.com/go-playground/validator/v10"`: the validator library. In the code, this package is called `validator`.
- `binding:"required,min=2,max=100"`: the rules for `Name`: required, 2 to 100 characters long. Several rules are separated by commas.
- `binding:"required,gt=0"`: the price is required, and must be greater than (`gt`) 0.
- `form:"limit,default=10"`: `limit` is read from the query string (`?limit=5`), and is 10 when it isn't sent. `limit` is the most products to return.
- `ProductInput` has no `ID` field, so the client can no longer send an `id`.

The full list of rules is in [Golang Gin Validation: Built-in Rules](#gin-validation--tag-bawaan).

## Step 5: input validation (3/6)

The fourth place: two new helper functions for sending errors, written above `listProducts`. In the same box, `listProducts` now reads a `ListQuery` and stops after `limit` products.

@@diff step04/main.go step05/main.go hunks=4@@

**Code that may look unfamiliar:**

- `fail(c, status, code, message)`: our own helper function. Every error is sent through it, so the shape is always `{"error": {"code", "message"}}`.
- `code, message string`: two parameters of the same type may share one type written after them.
- `var ve validator.ValidationErrors` then `errors.As(err, &ve)`: check "is this `err` a validation error?". If so, it is copied into `ve`. If not (for example the JSON is broken), answer `bad_request`.
- `for _, fe := range ve`: `ve` holds one `fe` (*field error*) for every rule that failed.
- `fe.Tag()` and `fe.Param()`: the rule's name (`min`) and its number (`2`). Joined into `"min=2"`.
- `fe.Field()`: the field name in the struct (`Name`). `strings.ToLower` turns it into `name`.
- `c.ShouldBindQuery(&q)`: like `ShouldBindJSON`, but reads the query string into the struct `q`, and checks the `binding` rules too. Remember: `&q` gives the address of `q`, so Gin can fill it.
- `if len(out) == q.Limit { break }`: `len(out)` is the number of items in the slice. `break` stops the `for` loop. So the search stops once the result reaches `limit`.

## Step 5: input validation (4/6)

The fifth and sixth places: `findIndex` now sends its errors through `fail`.

@@diff step04/main.go step05/main.go hunks=5-6@@

**Code that may look unfamiliar:**

- `fail(c, http.StatusBadRequest, "bad_request", "id must be a number")`: the error response now has a code (`bad_request`) and a message.
- `fail(c, http.StatusNotFound, "not_found", "product not found")`: the same for a product that doesn't exist, with the code `not_found`.

## Step 5: input validation (5/6)

The seventh place: `createProduct` reads a `ProductInput`, then builds the product itself.

@@diff step04/main.go step05/main.go hunks=7@@

**Code that may look unfamiliar:**

- `var in ProductInput`: the body is read into the input struct, not straight into `Product`.
- `failBind(c, err)` then `return`: if binding or a rule fails, send the error and stop. Nothing is saved.
- `Product{ID: nextID, Name: ..., Price: in.Price}`: create a new `Product` by filling in its fields one by one.
- `strings.TrimSpace(in.Name)`: remove spaces at the start and end of the name.

## Step 5: input validation (6/6)

The last two places: `updateProduct` in the same way. Save `main.go` after this.

@@diff step04/main.go step05/main.go hunks=8-9@@

**Code that may look unfamiliar:**

- `products[i].Name = ...` and `products[i].Price = ...`: change two fields of the existing product one by one. Its id isn't touched, so it stays the same.
- `c.JSON(http.StatusOK, products[i])`: send the changed product.

## Step 5: run the server

**Terminal 1 (server):**

```bash
go run .
```

**Expected result:** the same as in step 3: five route lines, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** if a place was skipped, the server doesn't start and Go shows a compile error. A real example when the `failBind` function was forgotten:

```text
# toko
./main.go:4:2: "errors" imported and not used
./main.go:11:2: "github.com/go-playground/validator/v10" imported as validator and not used
./main.go:56:3: undefined: failBind
./main.go:105:3: undefined: failBind
./main.go:119:3: undefined: failBind
```

- `undefined: failBind`: the code calls a function that doesn't exist yet. Find the After box that holds that function, then write it.
- `imported and not used`: Go refuses imports that aren't used. It usually goes away once the skipped part is written.
- The number after `main.go:` is the line number in your file.

## Step 5: try bad input

Run these in **Terminal 2**, in order.

1. An empty name and a negative price:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

`fields` holds `"name":"required"` (the name is required) and `"price":"gt=0"` (the price must be greater than 0). So the client knows exactly which field is wrong.

2. A one-letter name and a price of zero:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"S","price":0}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}} [400]
```

Note that `price: 0` fails the `required` rule, not `gt=0`. For numbers, `required` rejects zero.

3. The price as words:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"price":"mahal"}'
```

**Expected result:**

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

This isn't a rule error, but JSON that doesn't fit the struct (the price must be a number). So the code is `bad_request`.

## Step 5: try good input

Still in **Terminal 2**:

4. A name with spaces at the start and end:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

Look at `"name":"Susu"`: the spaces are gone.

5. Limit the result to one product, then try a wrong limit:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=1'
```

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

6. A product that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Every error now has the same shape: `{"error":{"code":...,"message":...}}`.

## Step 5: summary of the results

| Request | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST` `{"name":"S","price":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"min=2","price":"required"},"message":"input is not valid"}}` |
| `POST` `{"price":"mahal"}` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `POST` `{"name":"  Susu  ","price":18000}` | 201 | `{"id":3,"name":"Susu","price":18000}` |
| `GET /products?limit=1` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |

Compare with step 4: the input `{"name":"","price":-5}` that used to get 201 now gets **400**. Good input still gets 201.

Note: `required` and `gt=0` are still **rule codes**, not sentences. In steps 49 to 51 we turn these codes into sentences ready to show, in English or Indonesian.

## Step 5: but something is still missing

Every response is right now. The gap is in the **code**. **Try it yourself** in Terminal 2 (in the `toko` folder): find the lines that touch the `products` slice directly. `grep` is a command that searches for text in files, and `-n` also prints line numbers:

```bash
grep -nE 'range products|products\[i\]|append\(products' main.go
```

**Expected result:**

```text
83:	for _, p := range products {
103:	for i, p := range products {
119:	c.JSON(http.StatusOK, products[i])
132:	products = append(products, p)
148:	products[i].Name = strings.TrimSpace(in.Name)
149:	products[i].Price = in.Price
150:	c.JSON(http.StatusOK, products[i])
160:	products = append(products[:i], products[i+1:]...)
```

The number in front of each line is its line number. There are eight lines, spread over **six functions** (`listProducts`, `findIndex`, `getProduct`, `createProduct`, `updateProduct`, `deleteProduct`). On top of that, `mu.Lock` appears in five places.

- When the data moves to PostgreSQL (step 9), all of those functions would have to be rewritten.
- Routes, **business rules** (the shop's rules, for example "tidy up the product name first"), and data storage are mixed in one 162-line file.

In steps 6 to 8 we split that code into layers, starting with data storage.

**Now our API can** reject bad input and always answer errors in the same shape.

## Step 6: splitting main.go, starting with the data

In this step you will move data storage out of `main.go`, into its own folder.

**Problem:** `main.go` is now 162 lines and mixes everything: routes, business rules, and data storage. As the `grep` above showed, moving the data to PostgreSQL would mean rewriting almost every function.

We will split it into **three layers**, each with one job. Like a restaurant: the waiter, the cook, and the storeroom each have their own job.

| Layer | Job | Must not know about | In the restaurant |
| --- | --- | --- | --- |
| `handler` | read the request, send the response | the database | waiter |
| `service` | business rules (for example tidying up the name) | HTTP and Gin | cook |
| `repository` | store and fetch data | HTTP and business rules | storeroom |

To keep it easy to follow, we move one layer per step. After each step, the API still runs with the same responses:

| Step | What moves | What `main.go` holds afterwards |
| --- | --- | --- |
| 6 (this one) | structs to `model`, slice + mutex to `repository` | routes and handlers |
| 7 | business rules to `service` | thinner routes and handlers |
| 8 | handlers to the `handler` package | only the wiring |

## Step 6: new folders

The structure we are going to build (the text on the right is a note, not part of the file name):

```text
toko/
├── go.mod
├── main.go                    routes and handlers (still here)
└── internal/
    ├── model/product.go       structs used by every layer
    └── repository/
        ├── product.go         the ProductRepository interface
        └── memory.go          storage in memory (the slice + mutex from step 5)
```

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. In the `toko` folder, create the new folders. `-p` also creates the parent folder (`internal`) if it doesn't exist:

```bash
mkdir -p internal/model internal/repository
```

**Expected result:** no output. In the editor, there is now an `internal` folder holding `model` and `repository`.

3. Create the three new files on the next slides, then replace the content of `main.go`.

| New term | Meaning |
| --- | --- |
| **package** | one folder of `.go` files. `model` and `repository` are two new packages |
| **importing your own package** | packages in our project are imported with the module name in front: `toko/internal/model` |
| `internal/` | a special folder: packages inside it can only be used from inside the `toko` module itself |

## Step 6: model

**Create a new file** `internal/model/product.go`. All the structs move here, plus one shared error:

@@code step06/internal/model/product.go@@

The content is the same as the structs in step 5, only moved.

**Code that may look unfamiliar:**

- `package model`: the first line of every file names its package. The name is the same as the folder's.
- Names that start with a **capital letter** (`Product`, `ErrNotFound`) can be used from other packages. Lowercase names can only be used inside their own package.
- `var ErrNotFound = errors.New("product not found")`: create one error with a fixed name. The repository uses it to say "this product doesn't exist" without knowing about HTTP. Later, `main.go` turns it into a 404.

## Step 6: the repository as an interface

**Create a new file** `internal/repository/product.go`:

@@code step06/internal/repository/product.go@@

An **interface** is a list of abilities, without their code. Like a job ad "can store and find products": anyone who can do these five things may be used. Each ability is called a **method**, a function attached to a type.

This is the key to the split. **The code that uses the repository only knows this interface.** In step 9, we only need to write a new implementation (code that really does those five methods) for PostgreSQL, without changing the code that uses it. See [Go Basics: Interface](#dasar-go--interface).

**Code that may look unfamiliar:**

- `type ProductRepository interface { ... }`: the list of five methods every repository must have.
- `ctx context.Context`: a **context** is a "note" carried along for one request. One thing it holds: a signal that the client has gone, so the work can be cancelled. The full explanation is in [Golang Gin: Context & Goroutine](#gin--context).
- `([]model.Product, error)`: this method returns two values: a list of products and an error.
- `p *model.Product`: `Create` and `Update` take a **pointer** to the product. So the repository can fill `p.ID` in the real product, and the caller sees that new id too.

## Step 6: the memory repository (1/4)

**Create a new file** `internal/repository/memory.go`. The code is split over four slides: copy part 1, then paste parts 2, 3, and 4 below it, in order.

The slice and mutex from step 5 move here. The difference is that they are now **fields** (contents) of the `memoryRepo` struct, not **global variables** (variables outside any function that can be used and changed from anywhere).

**Part 1 of 4:**

@@code step06/internal/repository/memory.go 1-24@@

**Code that may look unfamiliar:**

- `type memoryRepo struct { mu ...; products ...; nextID ... }`: the lock, the data, and the next id, now kept together in one struct.
- `func NewMemory() ProductRepository`: a constructor. Its result has the interface type `ProductRepository`, so its users don't need to know the `memoryRepo` struct.
- `return &memoryRepo{...}`: create a new `memoryRepo`, then return its address (`&`). The methods are written for `*memoryRepo` (see part 2), so this address is what satisfies the interface.

## Step 6: the memory repository (2/4)

**Part 2 of 4** (paste below part 1):

@@code step06/internal/repository/memory.go 25-39@@

**Code that may look unfamiliar:**

- `func (r *memoryRepo) List(...)`: the `List` method of `memoryRepo`. The `(r *memoryRepo)` part is called the **receiver**: inside the method, the struct is called `r`. See [Go Basics: Struct & Method](#dasar-go--struct-method).
- `r.mu.RLock()` and `defer r.mu.RUnlock()`: remember: the read lock, and `defer` releases it when the method ends. Now the lock belongs to the struct (`r.mu`), not a global variable.
- `return out, nil`: return the result, and `nil` as the error, meaning "no error".

## Step 6: the memory repository (3/4)

**Part 3 of 4** (paste below part 2):

@@code step06/internal/repository/memory.go 41-59@@

**Code that may look unfamiliar:**

- `index` starts with a lowercase letter, so it can only be used inside the `repository` package. Its result is the product's position, or `-1` if it isn't there.
- `return model.Product{}, model.ErrNotFound`: if the product doesn't exist, return an empty product (`model.Product{}`) and the `ErrNotFound` error.

## Step 6: the memory repository (4/4)

**Part 4 of 4** (paste below part 3). Save the file after this part.

@@code step06/internal/repository/memory.go 61-90@@

**Code that may look unfamiliar:**

- `p.ID = r.nextID`: fill in the id of the product passed in through the pointer. Whoever called `Create` sees the new id right away.
- `*p`: take the product out of the pointer `p`, then store a copy of it in the slice.
- The repository returns an **error**, it doesn't send a response. It knows nothing about Gin.

## Step 6: main.go uses the repository (1/4)

**Replace everything in** `main.go`. Almost every function changes, so replacing it all is easier: delete the content of `main.go`, copy part 1, then paste parts 2, 3, and 4 below it, in order.

**Part 1 of 4:** the global variables `mu`, `products`, and `nextID` are replaced by one variable, `repo`.

@@code step06/main.go 1-27@@

**Code that may look unfamiliar:**

- `"toko/internal/model"` and `"toko/internal/repository"`: import our own packages. They start with the module name (`toko`), then the folder.
- `var repo = repository.NewMemory()`: create the memory repository once, when the program starts. Every handler uses this `repo`.
- Structs are no longer written in `main.go`. Their names now start with the package name: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Step 6: main.go uses the repository (2/4)

**Part 2 of 4** (paste below part 1): `fail` and `failBind` are the same as in step 5, plus a new helper function, `failErr`.

@@code step06/main.go 29-62@@

**Code that may look unfamiliar:**

- `errors.Is(err, model.ErrNotFound)`: check "is this error `ErrNotFound`?". If so, answer 404.
- `_ = c.Error(err)`: record the error in Gin (so it can reach the log), but don't send it to the client, because it may hold internal server details. `_ =` means "the result of this function is ignored on purpose".
- `failErr` is the only place that turns an error from the repository into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500.

## Step 6: main.go uses the repository (3/4)

**Part 3 of 4** (paste below part 2): the product list, `paramID`, and reading one product.

@@code step06/main.go 64-99@@

**Code that may look unfamiliar:**

- `repo.List(c.Request.Context(), q.Q, q.Limit)`: ask the repository for data. `c.Request.Context()` is this request's context.
- `paramID` replaces `findIndex`. It only reads the id from the address. Finding the product is now the repository's job.
- `p, err := repo.Get(...)`: get the product and the error at once. If `err` isn't `nil`, hand it to `failErr`.

## Step 6: main.go uses the repository (4/4)

**Part 4 of 4** (paste below part 3). Save the file after this part.

@@code step06/main.go 101-143@@

Every handler follows the same pattern:

1. Read the input (`paramID` or `ShouldBindJSON`).
2. Call `repo` (`repo.Get`, `repo.Create`).
3. Turn the result into a response. If there is an error, hand it to `failErr`.

**Code that may look unfamiliar:**

- `repo.Create(c.Request.Context(), &p)`: pass the address of `p`, so the repository can fill `p.ID`. After this line, `p` has its id.
- The handlers no longer hold a mutex: the lock is now the repository's business.

## Step 6: run the server

**Terminal 1 (server):**

```bash
go run .
```

**Expected result:** the same as in step 5: five route lines (`main.listProducts`, `main.getProduct`, and so on), then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:**

```text
main.go:12:2: package toko/internal/model is not in std (...)
```

This real message appears when Go can't find the `internal/model` folder. Check: the folder is inside the `toko` folder (next to `go.mod`), its name is exactly `internal/model`, and the first line of `go.mod` is `module toko`. The same message for `toko/internal/repository` means the `internal/repository` folder is the problem.

## Step 6: run and try it (1/2)

Run these in **Terminal 2**, in order.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

This `[404]` now takes the new path: the repository returns `ErrNotFound`, then `failErr` turns it into a 404.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

## Step 6: run and try it (2/2)

Still in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

```text
 [204]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE localhost:8080/products/2
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

The responses are exactly the same as in step 5. That is the whole point: we reorganize the code **without changing its behavior**. The second `DELETE /products/2` answers 404: the repository really did delete the product.

## Step 6: but something is still missing

Storage has moved. **Try it yourself** in Terminal 2: look for the "tidy up the name" business rule in `main.go`:

```bash
grep -n 'TrimSpace' main.go
```

**Expected result:**

```text
107:	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
125:	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
```

There are two lines. So the same rule is written **twice**: in the `createProduct` handler (lines 101-113) and in `updateProduct` (lines 115-131).

- If the rule changes, we have to remember to change both.
- The rule also can't be used without Gin, because it sits inside a handler.

In step 7 the business rules move to the **service** layer.

**Now our API can** store data through a repository, so the storage can be swapped without touching the handlers.

## Step 7: service (1/2)

In this step you will move the business rules out of the handlers into a **service** layer.

**Problem:** the `createProduct` and `updateProduct` handlers still hold business rules: tidying up the name with `strings.TrimSpace`, then building the `model.Product`. Rules like these have nothing to do with HTTP, and there will be more of them later (for example the Redis cache in step 16).

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Create a new folder for the service:

```bash
mkdir -p internal/service
```

**Expected result:** no output.

3. **Create a new file** `internal/service/product.go`. Copy part 1 below, then paste part 2 (next slide) below it. Save.
4. Change `main.go` on the "main.go uses the service" slides.

**Part 1 of 2:**

@@code step07/internal/service/product.go 1-26@@

**Code that may look unfamiliar:**

- `type ProductService struct { repo repository.ProductRepository }`: the service keeps the repository in the `repo` field. Its type is the interface, so any repository (memory, later PostgreSQL) can be used.
- `func NewProductService(repo ...) *ProductService`: a constructor. The repository is passed in as a parameter, not created inside. This pattern is called **dependency injection**: what a part needs (its dependency) is handed to it from outside, like a cook who gets ingredients from the storeroom. We keep using this pattern, up to wiring the whole application in steps 43 and 44.
- `func (s *ProductService) List(...)`: remember: a method with a receiver. Inside it, the service is called `s`.
- `return s.repo.List(ctx, q.Q, q.Limit)`: `List` and `Get` just pass the request on to the repository, then return its result as it is.

## Step 7: service (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step07/internal/service/product.go 28-46@@

**Code that may look unfamiliar:**

- `strings.TrimSpace` now lives here, in `Create` and `Update`. If the rule changes, only the service changes.
- `s.repo.Create(ctx, &p)`: remember: `&p` gives the address of `p`, so the repository can fill in its id.
- `return model.Product{}, err`: if the repository fails, return an empty product and its error. On success, `return p, nil`.
- The service returns a product and an error. It doesn't send a response, because it knows nothing about HTTP.

For now the service is thin: it only tidies up the name and passes things on to the repository. That's fine. In step 16, the Redis cache logic moves in here.

## Step 7: main.go uses the service (1/3)

Open `main.go`. There are seven places to change, on this slide and the next two. For each box: find the place using **Where**, delete the red lines, write the green lines. Save once they are all done.

@@diff step06/main.go step07/main.go n=1 hunks=1-2@@

**Code that may look unfamiliar:**

- `"toko/internal/service"`: import the service package we just created.
- `var svc = service.NewProductService(repository.NewMemory())`: the repository is created, then handed straight to the service. `repo` is replaced by `svc`.
- In `failErr`, only the comment changes: errors now come from the service.

## Step 7: main.go uses the service (2/3)

The third and fourth places:

@@diff step06/main.go step07/main.go n=1 hunks=3-4@@

**Code that may look unfamiliar:**

- `svc.List(c.Request.Context(), q)`: the handler now calls the service, not the repository. The service receives the whole `q` (`ListQuery`).
- `svc.Get(c.Request.Context(), id)`: the same, for reading one product.

## Step 7: main.go uses the service (3/3)

The last three places. Save `main.go` after this.

@@diff step06/main.go step07/main.go n=1 hunks=5-7@@

**Code that may look unfamiliar:**

- `p, err := svc.Create(c.Request.Context(), in)`: pass the input as it is to the service. `strings.TrimSpace` and building the `model.Product` are gone from the handler.
- The handler now only reads the input, calls the service, then sends the response.

## Step 7: the path of one request

One request now passes through three layers. The animation below shows it step by step. Just read this, no need to try it.

```anim
{
  "title": "One request through the handler, service, and repository",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "client", "to": "h", "label": "`POST /products`"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "svc", "dashed": true},
    {"from": "svc", "to": "h", "dashed": true},
    {"from": "h", "to": "client", "label": "201", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>h"], "token": {"edge": "client>h", "label": "JSON"}, "text": "The client sends `POST /products` with the name `\"  Susu  \"`."},
    {"nodes": ["h"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "input"}, "text": "The handler only reads the input, then calls the service."},
    {"nodes": ["svc"], "text": "The service tidies the name with `strings.TrimSpace`, then builds the `model.Product`."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "product"}, "text": "The repository stores the product."},
    {"nodes": ["svc", "h"], "edges": ["repo>svc", "svc>h"], "token": {"edge": "svc>h", "label": "product"}, "text": "The service returns the product and an error to the handler; it does not send a response."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "The handler sends the response: 201 `{\"id\":3,\"name\":\"Susu\",\"price\":18000}`."}
  ]
}
```

## Step 7: run and try it (1/2)

**Terminal 1 (server):**

```bash
go run .
```

**Expected result:** the same as in step 6: five route lines, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** a real example when one place was skipped (here `getProduct` still calls `repo.Get`):

```text
# toko
./main.go:94:12: undefined: repo
```

The `repo` variable no longer exists, so every `repo.` call must have become `svc.`. Open the line it names (94), then change it as in the After box.

**Terminal 2 (for trying it):** add a product with spaces in its name:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu","price":18000} [201]
```

The spaces are still removed (`"Susu"`). The difference is that the service removes them now.

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

```text
{"id":3,"name":"Susu Coklat","price":21000} [200]
```

## Step 7: run and try it (2/2)

Still in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

Finally, make sure `TrimSpace` is gone from `main.go`:

```bash
grep -n 'TrimSpace' main.go
```

**Expected result:** no output at all. `grep` finds nothing, because the rule has moved to the service.

## Step 7: but something is still missing

**Try it yourself** in Terminal 2: look for the `svc` variable, then count the lines of `main.go` with `wc -l`:

```bash
grep -n 'var svc' main.go
```

**Expected result:**

```text
18:var svc = service.NewProductService(repository.NewMemory())
```

```bash
wc -l main.go
```

**Expected result:**

```text
144 main.go
```

- Line 18: `svc` is a **global variable**. It is created when the program starts and always uses the memory repository. Five handlers use it directly (`svc.List`, `svc.Get`, ...). To test the handlers with other data, or to use PostgreSQL later, that line has to change.
- `main.go` is still 144 lines: routes, five handlers, and the error helpers are all in one file.

In step 8 the handlers move to their own package, and the service is passed in as a parameter, not a global variable.

**Now our API can** keep its business rules in one place that knows nothing about HTTP.

## Step 8: the handler package

In this step you will move the handlers to their own package, so `main.go` only does the wiring.

**Problem:** `main.go` still holds every handler, plus the global variable `svc`. A global variable can be changed from anywhere, and is hard to swap for something else (for example when **testing**, meaning checking code automatically).

The structure we are going to build:

```text
toko/
├── cmd/api/main.go            NEW: wires everything and runs the server
├── main.go                    DELETED at the end of this step
└── internal/
    ├── handler/
    │   ├── product.go         NEW: routes and handlers
    │   └── response.go        NEW: fail, failBind, failErr, paramID
    ├── model/ ...             unchanged
    ├── repository/ ...        unchanged
    └── service/ ...           unchanged
```

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Create two new folders:

```bash
mkdir -p internal/handler cmd/api
```

**Expected result:** no output.

3. Create `internal/handler/product.go` (the next four slides), `internal/handler/response.go`, then `cmd/api/main.go`.
4. Delete the old `main.go` (on the "main.go only does the wiring" slide).

The `cmd/` folder is a Go project habit: every program that can be run gets its own folder inside it. Our program is called `api`.

## Step 8: handler/product.go (1/4)

**Create a new file** `internal/handler/product.go`. Copy part 1, then paste parts 2, 3, and 4 below it, in order.

The handlers become **methods** of the `ProductHandler` struct. The service is no longer global, but kept in the `svc` field.

**Part 1 of 4:**

@@code step08/internal/handler/product.go 1-30@@

**Code that may look unfamiliar:**

- `package handler`: this file belongs to the `handler` package, not `main`.
- `NewProductHandler(svc)`: remember: a constructor. The service is passed in from outside (dependency injection again).
- `func (h *ProductHandler) Register(r gin.IRouter)`: a method that registers every product route. `gin.IRouter` is an interface from Gin: the main router or a group can both be passed in.
- `g := r.Group("/products")`: create a route group with the shared prefix `/products`. So the routes inside only need `""` (meaning `/products`) and `"/:id"` (meaning `/products/:id`).
- `g.GET("", h.list)`: `h.list` is the `list` method of handler `h`, given as the route's handler (no parentheses, because it isn't called now).

## Step 8: handler/product.go (2/4)

**Part 2 of 4** (paste below part 1):

@@code step08/internal/handler/product.go 32-57@@

The content is the same as in step 7. Only two things differ:

- The functions become methods. The `(h *ProductHandler)` before the function name means "this method belongs to `ProductHandler`, and inside it the handler is called `h`". The `*` means the method uses the real handler, not a copy.
- `svc` becomes `h.svc`, the service kept in the handler.

**Code that may look unfamiliar:**

- `list` and `get` start with a lowercase letter: they can only be used inside the `handler` package. From outside, the routes are registered through `Register`.

## Step 8: handler/product.go (3/4)

**Part 3 of 4** (paste below part 2):

@@code step08/internal/handler/product.go 59-89@@

**Code that may look unfamiliar:**

- `h.svc.Create(...)` and `h.svc.Update(...)`: the same as `svc.Create` in step 7, but the service is taken from the handler's field.

## Step 8: handler/product.go (4/4)

**Part 4 of 4** (paste below part 3, then save):

@@code step08/internal/handler/product.go 91-101@@

**Code that may look unfamiliar:**

- `h.svc.Delete(c.Request.Context(), id)`: delete the product through the service. On success, answer 204 with no body.

## Step 8: handler/response.go (1/2)

**Create a new file** `internal/handler/response.go`. It holds the helper functions `fail`, `failBind`, `failErr`, and `paramID` from `main.go`, moved as they are. Only the first line (`package handler`) and the import list differ.

**Part 1 of 2:**

@@code step08/internal/handler/response.go 1-38@@

**Code that may look unfamiliar:**

- `package handler`: the same as `product.go`. Every file in one folder must have the same package name, and they can use each other's functions without importing. That is why `product.go` can call `fail` and `failBind` directly.
- Remember: `errors.As(err, &ve)` checks whether `err` is a validation error, then copies it into `ve`.

## Step 8: handler/response.go (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step08/internal/handler/response.go 40-58@@

**Code that may look unfamiliar:**

- Remember: `errors.Is(err, model.ErrNotFound)` checks whether this error means "the product doesn't exist", then answers 404.
- Remember: `_ = c.Error(err)` records the error without sending its details to the client.

## Step 8: main.go only does the wiring

**Create a new file** `cmd/api/main.go`. All it does is wire the layers from the bottom up: the repository first, then the service that uses the repository, then the handler that uses the service.

@@code step08/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `repo := repository.NewMemory()` and so on: three local variables inside `main`, not global variables. Each layer receives the layer below it as a parameter.
- `h.Register(r)`: register every product route on the router.

Then **delete the old `main.go`** in the `toko` folder (not the one in `cmd/api`). Everything in it has moved. In Terminal 2:

```bash
rm main.go
```

**Expected result:** no output. Check the Go files you have now:

```bash
find . -name '*.go' | sort
```

**Expected result:**

```text
./cmd/api/main.go
./internal/handler/product.go
./internal/handler/response.go
./internal/model/product.go
./internal/repository/memory.go
./internal/repository/product.go
./internal/service/product.go
```

Seven files, and no more `./main.go`.

## Step 8: run the server

`main.go` has moved folders, so the command to run it changes too.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

`./cmd/api` means "run the program in the `cmd/api` folder". You still type this command from the `toko` folder.

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Look at the names to the right of `-->`: the routes are now served by `ProductHandler` methods in the `toko/internal/handler` package, no longer `main.listProducts`.

**If your result is different:** if you type `go run .` as usual, the result is:

```text
no Go files in /home/.../toko
```

It means there are no `.go` files in the `toko` folder itself. That is right, because `main.go` has moved. Use `go run ./cmd/api`.

## Step 8: run and try it

Run these in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

The results are still exactly the same as in step 5. The last three steps only moved code around.

## Step 8: but something is still missing

The structure is tidy now, but the data still lives in memory. **Try it yourself:** repeat the restart experiment from step 3.

1. **Terminal 2:** add Susu, then read product 3:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Susu  ","price":18000}'
```

```text
{"id":3,"name":"Susu","price":18000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

```text
{"id":3,"name":"Susu","price":18000} [200]
```

2. **Terminal 1:** press Ctrl+C, then run `go run ./cmd/api` again.
3. **Terminal 2:** read product 3 once more (the same command):

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/3
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Product 3 exists before the restart (`[200]`), then `[404]` after it. The data can't be shared either: if we run two servers, each has its own slice.

In step 9 we add **PostgreSQL**, a **database** (a program made for storing data permanently on disk). Thanks to the `ProductRepository` interface, one new repository file is enough.

**Now our API can** be wired in one place, with every layer in its own package.

## Step 9: PostgreSQL + GORM

In this step you will store products in a PostgreSQL database, so the data isn't lost when the server stops.

**Problem:** as the experiment at the end of step 8 showed, in-memory data is lost every time the server restarts, and it can't be shared by more than one server.

| New term | Meaning |
| --- | --- |
| **database** | a special program that stores data on disk. The data stays even when our server stops |
| **PostgreSQL** | the database we use. It runs as its own program, separate from our Go server |
| **table**, **column**, **row** | a database stores data like a spreadsheet: one `products` table, columns `id`/`name`/`price`, one row per product |
| **SQL** | the language for asking a database for data, for example `SELECT * FROM products` |
| **psql** | PostgreSQL's built-in terminal program for typing SQL commands |
| **ORM** | a library that translates Go structs into SQL, so we don't have to write SQL ourselves. **GORM** is the most popular ORM in Go |
| **driver** | the connector between GORM and one kind of database (here PostgreSQL) |

This step is longer than usual. The order:

1. Check that PostgreSQL is running.
2. Create the `toko` user and database in psql, then check that the user can log in.
3. Install GORM, then change `model`, create a new repository, and change `main.go`.
4. Run the server, then prove the data survives a restart.

If you have never used PostgreSQL, read [PostgreSQL: Introduction](#postgresql--pengantar) first. If you have never used GORM, see [Golang GORM: Connection](#gorm--koneksi).

## Step 9: check that PostgreSQL is running

PostgreSQL must already be installed and **running** (working in the background) before our server can store data. Its default port is **5432**.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the step 8 server.
2. Terminal 2: check whether PostgreSQL accepts connections:

```bash
pg_isready -h localhost -p 5432
```

`pg_isready` is a small program that comes with PostgreSQL. It only asks "are you ready?". `-h localhost` means PostgreSQL on this computer, `-p 5432` means port 5432.

**Expected result:**

```text
localhost:5432 - accepting connections
```

`accepting connections` means PostgreSQL is running and ready to use. Go on to the next slide.

**If your result is different:**

```text
localhost:5432 - no response
```

It means no PostgreSQL answers on port 5432. Start it first, then run `pg_isready` again:

| System | Command to start PostgreSQL |
| --- | --- |
| Ubuntu / WSL | `sudo service postgresql start` (asks for your Linux password) |
| macOS (Homebrew) | `brew services start postgresql@16` (adjust the version number) |
| Windows (official installer) | it usually starts automatically. If not, open the **Services** app, find `postgresql`, then click **Start** |

If you see `command not found`, PostgreSQL isn't installed yet. Install it first: on Ubuntu/WSL `sudo apt install postgresql`, on macOS `brew install postgresql@16`, on Windows use the installer from postgresql.org. If your PostgreSQL uses another port (for example 5433), replace `5432` in the command above and in every command after it.

## Step 9: creating the user and the database (1/2)

Now we create a **user** `toko` with the password `toko`, and a **database** `toko` owned by that user. Our Go server will log in to PostgreSQL as this user.

To create a user and a database, we have to log in as a **superuser**: a PostgreSQL admin user allowed to create new users and databases. It is usually called `postgres`.

**What to do:**

1. Terminal 2: open psql as the superuser. The command depends on your system:

| System | Command |
| --- | --- |
| Ubuntu / WSL | `sudo -u postgres psql` (asks for your Linux password) |
| macOS (Homebrew) | `psql postgres` (your macOS user is already a superuser) |
| Windows (official installer) | `psql -U postgres -h localhost` (asks for the password you chose when installing PostgreSQL) |

Example for Ubuntu / WSL:

```bash
sudo -u postgres psql
```

**Expected result** (the version number may differ):

```text
psql (16.16 (Ubuntu 16.16-0ubuntu0.24.04.1))
Type "help" for help.

postgres=#
```

The `postgres=#` prompt means you are inside psql, logged in as `postgres`. From now on, what you type are SQL commands, not ordinary terminal commands.

2. Type (or paste) this command in psql, then press Enter:

```sql
CREATE USER toko WITH PASSWORD 'toko';
```

**Expected result:**

```text
CREATE ROLE
```

3. Then the second command:

```sql
CREATE DATABASE toko OWNER toko;
```

**Expected result:**

```text
CREATE DATABASE
```

4. Leave psql: type `\q` and press Enter. The normal terminal `$` prompt comes back.

**Code that may look unfamiliar:**

- `CREATE USER toko WITH PASSWORD 'toko'`: create a user called `toko` with the password `toko`. PostgreSQL calls users **roles**, that is why the result is `CREATE ROLE`.
- `CREATE DATABASE toko OWNER toko`: create a database called `toko`, and make the user `toko` its owner. The owner may create tables in it.
- `;` at the end: marks the end of one SQL command. Without `;`, psql waits for the rest of the command (the prompt changes to `postgres-#`). If that happens, type `;` and press Enter.
- `\q`: a psql-only command (starting with `\`) to quit.

## Step 9: creating the user and the database (2/2)

**If your result is different** when creating the user and the database:

```text
ERROR:  role "toko" already exists
```

```text
ERROR:  database "toko" already exists
```

It means you already created that user or database before. That's fine, just go on.

5. Still in Terminal 2, check that the user `toko` can log in to the `toko` database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'select 1'
```

**Expected result:**

```text
 ?column? 
----------
        1
(1 row)
```

The database answers with the number `1`. It means the address, user, password, and database name are all correct.

The text `postgres://toko:toko@localhost:5432/toko` is called a **DSN** (*data source name*): one line of text with everything needed to log in to a database. Our Go server will use the same DSN:

| Part | Meaning |
| --- | --- |
| `postgres://` | the kind of database |
| `toko:toko` | `user:password` |
| `@localhost:5432` | the address and port of PostgreSQL |
| `/toko` | the database name |
| `?sslmode=disable` (used in the Go code) | don't use an encrypted connection. Fine for a database on your own computer |

`-c 'select 1'` means "run this one SQL command, print the result, then quit". We will often use the pattern `psql <DSN> -c '...'` to look at what's in the database.

**If your result is different:**

| Message | Meaning | What to do |
| --- | --- | --- |
| `connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused` | PostgreSQL isn't running, or uses another port | see the slide "check that PostgreSQL is running" |
| `FATAL:  database "tokoo" does not exist` | the database name in the DSN has a typo (here `tokoo`) | check the part after `5432/` |
| a message that mentions `password` | wrong password | use the password you wrote in `CREATE USER` |

The outputs on these slides were made with PostgreSQL on port 5432, just like yours. If your port or password is different, change that part of the DSN. On the slide "main.go opens the database" you will see how to tell the Go server about the difference.

## Step 9: install GORM and change the model

**What to do:**

1. Terminal 1 (the server is already stopped), in the `toko` folder, install GORM and its PostgreSQL driver:

```bash
go get gorm.io/gorm@v1.31.2 gorm.io/driver/postgres@v1.6.3
```

`@v1.31.2` and `@v1.6.3` are the versions these slides were tested with. With the same versions, your result matches the slides exactly.

**Expected result** (if your computer downloads them for the first time, you also see `go: downloading ...` lines, that's normal):

```text
go: added github.com/jackc/pgpassfile v1.0.0
go: added github.com/jackc/pgservicefile v0.0.0-20240606120523-5a60cdf6a761
go: added github.com/jackc/pgx/v5 v5.10.0
go: added github.com/jackc/puddle/v2 v2.2.2
go: added github.com/jinzhu/inflection v1.0.0
go: added github.com/jinzhu/now v1.1.5
go: added gorm.io/driver/postgres v1.6.3
go: added gorm.io/gorm v1.31.2
```

The last two lines are the important ones. `pgx` is the PostgreSQL library the driver uses behind the scenes.

2. Open `internal/model/product.go`. In the `Product` struct, add a `gorm` tag after the `json` tag, so GORM knows the shape of each column. The comment above the struct also gets one more line. Delete the red lines, write the green lines, then save:

@@diff step08/internal/model/product.go step09/internal/model/product.go@@

**Code that may look unfamiliar:**

- Remember: the text between `` ` `` marks after a field is called a **tag**. The `json:"id"` tag sets the key name in JSON. A field may have several tags, separated by spaces.
- `gorm:"primaryKey"`: `ID` is the **primary key**, the column that uniquely marks every row. Its value is filled in automatically by the database: 1, 2, 3, and so on.
- `gorm:"size:100;not null"`: the name is at most 100 characters and may not be empty (`null`). Several rules are separated by `;`.

See [Golang GORM: Model & Tag](#gorm--model-tag).

## Step 9: the GORM repository (1/3)

**Create a new file** `internal/repository/gorm.go` (in the same folder as `memory.go`). This is the second implementation of the `ProductRepository` interface. The code is split over three slides: copy part 1, then paste parts 2 and 3 below it, in order.

**Part 1 of 3:**

@@code step09/internal/repository/gorm.go 1-30@@

**Code that may look unfamiliar:**

- `"gorm.io/gorm"`: import GORM, which you just installed. In the code it is called `gorm`.
- `type gormRepo struct { db *gorm.DB }`: this repository keeps the database connection in the field `db`. `*gorm.DB` is a pointer to the GORM object used for every query.
- `func NewGorm(db *gorm.DB) ProductRepository`: a constructor function, just like `NewMemory`. The database connection is given from outside (from `main.go`).
- `out := []model.Product{}`: an empty slice, not `nil`. If the table is empty, the JSON becomes `[]`, not `null`.
- `r.db.WithContext(ctx)`: the query is cancelled too if its request is cancelled. Remember: `ctx` is the context of the request.
- The dot at the end of a line (`WithContext(ctx).`): methods are chained, one per line, so it is easy to read. Go requires the dot at the end of the line, not at the start of the next one.
- `Where("name ILIKE ?", "%"+q+"%")`: GORM safely fills the `?` with the value on its right. So there is no **SQL injection**, an attack that slips SQL commands in through input.
- `ILIKE` is `LIKE` (searching for similar text) that ignores upper/lower case. `%` means "any text", so `%ko%` matches `Kopi`.
- `Order("id")`, `Limit(limit)`, `Find(&out)`: sort by id, take at most `limit` rows, then put the result into `out`. `.Error` takes the error of that query (`nil` on success).

## Step 9: the GORM repository (2/3)

**Part 2 of 3** (paste below part 1):

@@code step09/internal/repository/gorm.go 32-43@@

**Code that may look unfamiliar:**

- `var p model.Product`: create a variable `p` holding an empty product.
- `First(&p, id)`: take one product with that id and put it into `p`. If there is none, the result is the error `gorm.ErrRecordNotFound`.
- Remember: `errors.Is(err, gorm.ErrRecordNotFound)` checks the kind of error. We replace that GORM error with `model.ErrNotFound`, so the handler can still answer 404 without knowing about GORM.
- `Create(p)`: store the product. `p` is already a pointer (`*model.Product`), so GORM can fill `p.ID` with the id from the database.

## Step 9: the GORM repository (3/3)

**Part 3 of 3** (paste below part 2, then save):

@@code step09/internal/repository/gorm.go 45-65@@

**Code that may look unfamiliar:**

- `Model(p).Select("name", "price").Updates(p)`: change the row with id `p.ID`, and only the columns `name` and `price`.
- `res := ...`: keep the query result in `res`, because we need two things from it: `res.Error` and `res.RowsAffected`.
- `RowsAffected` is the number of rows changed or deleted. `0` means there is no row with that id, so we return `ErrNotFound`.
- `Delete(&model.Product{}, id)`: delete the row with that id from the products table. `&model.Product{}` only tells GORM which table is meant.

See [Golang GORM: Query](#gorm--query) and [Golang GORM: Update & Delete](#gorm--update-delete).

## Step 9: main.go opens the database (1/2)

**Replace everything in** `cmd/api/main.go`. More than half of the file changes, so replacing all of it is easier: delete its contents, copy part 1, then paste part 2 below it.

**Part 1 of 2:** the import list.

@@code step09/cmd/api/main.go 1-16@@

**Code that may look unfamiliar:**

- `"log"`: a built-in Go package for printing messages to the terminal, starting with the date and time.
- `"os"`: a built-in Go package for dealing with the operating system. Here it is used to read an env.
- `"gorm.io/driver/postgres"`: the driver, the connector between GORM and PostgreSQL.
- `"toko/internal/model"`: `main.go` now needs `model.Product` to create the table.

## Step 9: main.go opens the database (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step09/cmd/api/main.go 18-39@@

**Code that may look unfamiliar:**

- `os.Getenv("DATABASE_URL")`: read an **env** (*environment variable*), a setting given to the program from outside when it is run. If the env doesn't exist, the result is the empty text `""`.
- `if dsn == "" { dsn = "postgres://..." }`: if `DATABASE_URL` is empty, use the default DSN. It is the same DSN you just checked with psql.
- `gorm.Open(postgres.Open(dsn), &gorm.Config{})`: open a connection to the database through the PostgreSQL driver. `&gorm.Config{}` means GORM's default settings.
- `db, err := ...` then `if err != nil { log.Fatalf(...) }`: remember: Go functions return a result and an error. On failure, `log.Fatalf` prints the message and stops the program. `%v` is replaced by the error.
- `if err := db.AutoMigrate(...); err != nil`: a short form. Run the function, keep its error in `err`, then check it on the same line.
- `db.AutoMigrate(&model.Product{})`: create the `products` table from the `Product` struct if the table doesn't exist yet. A change to the shape of a table like this is called a **migration**.
- `repository.NewGorm(db)`: the only piece of wiring that changes. The service and the handler stay the same.

**If your PostgreSQL port or password is different:** the default DSN is in the `main` function, on the line `dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"`. Don't change the code. Set the env `DATABASE_URL` in Terminal 1, once every time you open a new terminal, before `go run`. Example for port 5433 and the password `rahasia`:

```bash
export DATABASE_URL='postgres://toko:rahasia@localhost:5433/toko?sslmode=disable'
```

If you followed these slides exactly (user `toko`, password `toko`, port 5432), skip this command. This way is used up to step 13. From step 14 on, the DSN moves to the file `config.yaml`.

## Step 9: what didn't change

Just read this, no need to try it. We compared the complete code folders of steps 8 and 9 (in this docs repo) with `diff -rq`, a command that only names the files that differ:

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

| File | Who changed it |
| --- | --- |
| `go.mod`, `go.sum` | the `go get` command earlier |
| `internal/model/product.go` | you, the `gorm` tags |
| `internal/repository/gorm.go` | you, a new file |
| `cmd/api/main.go` | you, new contents |

Notice: not a single file from `handler/` or `service/` is in that list. It means `handler` and `service` **didn't change by a single line**. This is the payoff of the interface from step 6. `memory.go` is also still there, `main.go` just doesn't use it anymore.

## Step 9: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened): the same as step 8.

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

There is no message about the database. It means the connection worked, and `AutoMigrate` created the `products` table without problems.

**If your result is different:** if the server can't log in to the database, it stops immediately. The last line before `exit status 1` names the cause. A real example:

```text
2026/12/30 14:25:10 open database: failed to connect to `user=toko database=toko`: 127.0.0.1:5432 (localhost): dial error: dial tcp 127.0.0.1:5432: connect: connection refused
exit status 1
```

| Part of the message | Meaning | What to do |
| --- | --- | --- |
| `connect: connection refused` (as above) | PostgreSQL isn't running, or uses another port | run `pg_isready -h localhost -p 5432`, then see the slide "check that PostgreSQL is running" |
| `FATAL: role "tokox" does not exist (SQLSTATE 28000)` | the user in the DSN doesn't exist (here the typo `tokox`) | create the user with `CREATE USER`, or fix `DATABASE_URL` |
| `FATAL: database "tokoo" does not exist (SQLSTATE 3D000)` | the database name in the DSN is wrong | create the database with `CREATE DATABASE`, or fix `DATABASE_URL` |

Above that line there are two more lines from GORM (starting with `[error] failed to initialize database`). They say the same thing, so reading the `open database: ...` line is enough.

## Step 9: try it from Terminal 2 (1/2)

The table was just created, so it is still empty. Run these in **Terminal 2**, in order:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[] [200]
```

An empty list. The built-in Kopi and Teh from step 8 are gone, because data is now read from a PostgreSQL table. Add Kopi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000} [201]
```

Then Teh:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":15000}'
```

**Expected result:**

```text
{"id":2,"name":"Teh","price":15000} [201]
```

The ids `1` and `2` are given by PostgreSQL, not by our code. Now search with capital letters:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=KO'
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000}] [200]
```

`KO` still finds `Kopi`, because `ILIKE` ignores upper/lower case.

## Step 9: try it from Terminal 2 (2/2)

Still in **Terminal 2**, ask for a product that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

Look at **Terminal 1**. Besides the `[GIN]` lines, there are now two lines from GORM:

```text
[GIN] 2026/12/30 - 14:25:11 | 200 |   1.39ms |             ::1 | GET      "/products"
[GIN] 2026/12/30 - 14:25:11 | 201 |   3.55ms |             ::1 | POST     "/products"
[GIN] 2026/12/30 - 14:25:11 | 201 |   2.39ms |             ::1 | POST     "/products"
[GIN] 2026/12/30 - 14:25:11 | 200 | 693.912µs |             ::1 | GET      "/products?q=KO"

2026/12/30 14:25:11 /home/.../toko/internal/repository/gorm.go:34 record not found
[0.913ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 99 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:25:11 | 404 |   1.03ms |             ::1 | GET      "/products/99"
```

This is not an error in our code. GORM logs every query that finds no row, together with the SQL it built from `First(&p, id)`. Lines like this are useful for seeing which SQL is really sent to the database.

Now prove the data isn't lost:

1. **Terminal 1:** press Ctrl+C, then run `go run ./cmd/api` again.
2. **Terminal 2:** read the product list:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Kopi and Teh are **still there** after the restart. In step 8, the same products disappeared.

## Step 9: look at the table in psql

Our data now lives in PostgreSQL, so we can look at it directly with psql, without going through the API. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Expected result:**

```text
                                    Table "public.products"
 Column |          Type          | Collation | Nullable |               Default                
--------+------------------------+-----------+----------+--------------------------------------
 id     | bigint                 |           | not null | nextval('products_id_seq'::regclass)
 name   | character varying(100) |           | not null | 
 price  | bigint                 |           | not null | 
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
```

These three columns were created by `AutoMigrate` from the three fields of `Product`. `character varying(100)` comes from the `size:100` tag, and `not null` from the `not null` tag.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT * FROM products'
```

**Expected result:**

```text
 id | name | price 
----+------+-------
  1 | Kopi | 20000
  2 | Teh  | 15000
(2 rows)
```

**Code that may look unfamiliar:**

- `\d products`: a psql-only command that shows the shape of the `products` table: its columns, types, and rules.
- `bigint`: a large whole number, the partner of `int64` in Go. `nextval('products_id_seq'...)` means the id is filled in automatically from a counter called `products_id_seq`.
- `SELECT * FROM products`: SQL for "take every column (`*`) from the `products` table".

## Step 9: but something is still missing (1/2)

`AutoMigrate` can only **add** columns, and it knows nothing about the data that is already there. **Try it yourself:** we add a stock column.

1. Open `internal/model/product.go`. In the `Product` struct, add this line right below the `Price` line, then save:

```text
	Stock int64  `json:"stock" gorm:"not null"`
```

2. Terminal 1: press Ctrl+C, then run `go run ./cmd/api` again.

**Expected result:**

```text
2026/12/30 14:25:13 /home/.../toko/cmd/api/main.go:28 ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
[0.438ms] [rows:0] ALTER TABLE "products" ADD "stock" bigint NOT NULL
2026/12/30 14:25:13 migrate: ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
exit status 1
```

How to read this output:

- The second line is the SQL that `AutoMigrate` built: add a `stock` column that may not be empty (`NOT NULL`).
- The first line is PostgreSQL's answer: Kopi and Teh have no stock yet, so the new column would be empty (`null`). PostgreSQL refuses.
- The third and fourth lines: `log.Fatalf("migrate: ...")` stops the server. We can't tell `AutoMigrate` "fill the stock of old products with 0". For that we have to write the SQL ourselves.

3. **Delete the `Stock` line again**, then save. Terminal 1: run `go run ./cmd/api` again. The server must start normally again, up to `Listening and serving HTTP on :8080`.

## Step 9: but something is still missing (2/2)

The second shortcoming: table changes aren't recorded anywhere. **Try it yourself** in Terminal 2: list the tables in the `toko` database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\dt'
```

**Expected result:**

```text
         List of relations
 Schema |   Name   | Type  | Owner 
--------+----------+-------+-------
 public | products | table | toko
(1 row)
```

`\dt` is the psql command that lists the tables. There is only one. There is no record of which changes have already been run, or in what order. With two programmers and three servers, it is hard to know which table shape is the right one.

In step 10 we replace `AutoMigrate` with real **migrations**: numbered SQL files we write ourselves, run in order, and recorded in the database.

**Now our API can** store data permanently in PostgreSQL.

## Step 10: migrations with goose

In this step you will replace `AutoMigrate` with SQL migration files that our own program runs at start.

**What it is for:** every table change is written as a numbered file. Every server and every programmer runs the same files, in the same order, and the database records which files have already run.

| New term | Meaning |
| --- | --- |
| **migration file** | an SQL file holding one table change, with a sequence number, for example `00001_create_products.sql` |
| **Up** / **Down** | `Up`: the SQL that applies the change. `Down`: the SQL that undoes it again |
| **goose** | a Go library that runs migration files and records the ones that have run |
| **embed** | a Go feature that puts files (here `.sql` files) inside the program at build time, so they don't have to be shipped separately |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Still in Terminal 1, in the `toko` folder, install goose (the version these slides were tested with):

```bash
go get github.com/pressly/goose/v3@v3.30.2
```

**Expected result** (the order of the lines may differ slightly, and there may be `go: downloading ...` lines):

```text
go: upgraded go 1.25.0 => 1.26.0
go: upgraded github.com/jackc/pgx/v5 v5.10.0 => v5.12.0
go: upgraded github.com/jackc/puddle/v2 v2.2.2 => v2.2.3
go: upgraded github.com/mattn/go-isatty v0.0.20 => v0.0.24
go: added github.com/mfridman/interpolate v0.2.0
go: added github.com/pressly/goose/v3 v3.30.2
go: added go.uber.org/multierr v1.11.0
go: upgraded golang.org/x/crypto v0.48.0 => v0.58.0
go: upgraded golang.org/x/net v0.51.0 => v0.62.0
go: upgraded golang.org/x/sync v0.19.0 => v0.25.0
go: upgraded golang.org/x/sys v0.41.0 => v0.50.0
go: upgraded golang.org/x/text v0.34.0 => v0.44.0
go: upgraded google.golang.org/protobuf v1.36.10 => v1.36.12
```

The important line is `go: added github.com/pressly/goose/v3 v3.30.2`. The `upgraded` lines mean goose needs newer versions of some libraries you already have, so Go raises them. That's normal.

3. Create a folder for the migration files:

```bash
mkdir -p internal/migrations
```

**Expected result:** no output.

4. Create two files in that folder (the next two slides), then change `main.go` and `model`.

## Step 10: the first migration file

**Create a new file** `internal/migrations/00001_create_products.sql`. The file name must start with a number: goose runs the files in order, from the smallest number.

@@code step10/internal/migrations/00001_create_products.sql@@

**Code that may look unfamiliar:**

- `-- +goose Up` and `-- +goose Down`: lines starting with `--` are SQL comments. These two special comments tell goose which part applies the change and which part undoes it.
- `CREATE TABLE products (...)`: create the `products` table with three columns. It has the same shape as the table `AutoMigrate` made in step 9, but now we write it ourselves.
- `BIGSERIAL PRIMARY KEY`: the id is a large whole number, filled in automatically 1, 2, 3, and so on, and it is the primary key.
- `VARCHAR(100) NOT NULL`: text of at most 100 characters, may not be empty.
- `CHECK (price > 0)`: the database itself also rejects a price of zero or below, even if some code forgets to check.
- `DROP TABLE products`: delete the table. This is the opposite of the `Up` part.

## Step 10: the migrations package (1/2)

**Create a new file** `internal/migrations/migrations.go`, in the same folder as the SQL file. Copy part 1, then paste part 2 (next slide) below it.

**Part 1 of 2:**

@@code step10/internal/migrations/migrations.go 1-14@@

**Code that may look unfamiliar:**

- `"database/sql"`: Go's built-in database package. goose uses the `*sql.DB` type from here.
- `"embed"`: Go's built-in package for the embed feature.
- `"github.com/pressly/goose/v3/lock"`: the part of goose that locks the database during a migration (explained in part 2).
- `//go:embed *.sql`: a special line for Go, not an ordinary comment. At build time, every `.sql` file in this folder is put into the variable below it. There must be no space between `//` and `go:embed`.
- `var files embed.FS`: the variable that holds those files. An `embed.FS` can be read like a folder.

## Step 10: the migrations package (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step10/internal/migrations/migrations.go 16-33@@

**Code that may look unfamiliar:**

- `func Up(ctx context.Context, db *sql.DB) error`: the function `main.go` calls. It receives the database connection and returns an error if a migration fails.
- `lock.NewPostgresSessionLocker()`: prepare a lock in PostgreSQL. If two servers start at the same time, the second waits until the first has finished migrating.
- `goose.NewProvider(goose.DialectPostgres, db, files, ...)`: set goose up for PostgreSQL, with the connection `db` and the files from `files`. `goose.WithSessionLocker(locker)` adds the lock from above.
- `results, err := p.Up(ctx)`: run every file that hasn't run yet, from the smallest number. Files that already ran are skipped. `results` holds the result of every file that just ran.
- `for _, r := range results`: repeat for each result. `_` means its position number isn't used.
- `log.Printf("migrate: %s", r)`: print one line per file, for example `migrate: OK up 00001_create_products.sql (9.72ms)`. `%s` is replaced by the result text.
- `return err`: the error is returned after all results are printed, so we still know which files ran.

## Step 10: main.go uses goose (1/2)

Open `cmd/api/main.go`. There are three places to change: two in the `import` section (this slide) and one in the `main` function (next slide). For each box: find the place using **Where**, delete the red lines, write the green lines.

@@diff step09/cmd/api/main.go step10/cmd/api/main.go hunks=1-2@@

**Code that may look unfamiliar:**

- `"context"`: Go's built-in package for contexts.
- `"toko/internal/migrations"` replaces `"toko/internal/model"`, because `main.go` doesn't use `model` anymore. Go refuses to compile if an import isn't used.

## Step 10: main.go uses goose (2/2)

The third place, in the `main` function: `AutoMigrate` is replaced by `migrations.Up`. Save `main.go` after this.

@@diff step09/cmd/api/main.go step10/cmd/api/main.go hunks=3@@

**Code that may look unfamiliar:**

- `sqlDB, err := db.DB()`: take the standard Go `*sql.DB` connection behind GORM. goose doesn't know GORM, so it uses this connection.
- `migrations.Up(context.Background(), sqlDB)`: run the migrations. `context.Background()` is an empty context, used because there is no request yet at start.
- `log.Fatalf("migrate: %v", err)`: if a migration fails, the server doesn't start at all. Stopping is better than running with the wrong tables.

## Step 10: the model without gorm tags

The table shape is now written in the SQL file, so the `gorm` tags in `Product` aren't needed anymore. Open `internal/model/product.go`, delete the red lines, write the green lines, then save:

@@diff step09/internal/model/product.go step10/internal/model/product.go@@

**Code that may look unfamiliar:**

- Remember: the `json:"..."` tags stay, because they are still used for JSON.
- GORM can still read and write the table without `gorm` tags: it matches field names to column names (`ID` with `id`, `Name` with `name`).

## Step 10: run the server (1/2)

If you followed step 9, the `products` table made by `AutoMigrate` still exists. File `00001` wants to create the same table, so the first attempt will fail. That is on purpose, so you see the error.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (for this first attempt):

```text
2026/12/30 14:39:41 migrate: partial migration error (type:sql,version:1): ERROR: relation "products" already exists (SQLSTATE 42P07)
exit status 1
```

`relation "products" already exists` means the `products` table already exists. The server refuses to start, because its migration failed.

Delete that old table, just this once. Kopi and Teh are deleted with it, we add them again later. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'DROP TABLE products;'
```

**Expected result:**

```text
DROP TABLE
```

**Code that may look unfamiliar:**

- `DROP TABLE products`: delete the `products` table with all its contents. This can't be undone, so it is only used for test data like this.

## Step 10: run the server (2/2)

**Terminal 1 (server):** run it again:

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
2026/12/30 14:39:41 migrate: OK    up 00001_create_products.sql (9.72ms)
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.
...
[GIN-debug] Listening and serving HTTP on :8080
```

What happens at start, in order:

1. `gorm.Open` opens a connection to PostgreSQL.
2. `migrations.Up` locks the database, then creates the record table `goose_db_version` (because it doesn't exist yet).
3. goose compares the files in `internal/migrations` with that record. File `00001` isn't recorded yet, so it runs and is then recorded. The line `migrate: OK up 00001_create_products.sql (9.72ms)` is the proof. The number in brackets is how long it took, and may differ.
4. The lock is released, then Gin starts accepting requests.

**If your result is different:**

```text
internal/migrations/migrations.go:13:12: pattern *.sql: no matching files found
```

It means `//go:embed *.sql` found no `.sql` file in the `internal/migrations` folder. Check: `00001_create_products.sql` is in the same folder as `migrations.go`, and its name ends in `.sql` (not `.sql.txt`).

## Step 10: try it from Terminal 2

The table is new, so it is empty. Add Kopi and Teh again in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Kopi","price":20000}'
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Teh","price":15000}'
```

**Expected result:**

```text
{"id":2,"name":"Teh","price":15000} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}] [200]
```

Now restart the server: **Terminal 1**, press Ctrl+C, then `go run ./cmd/api` again.

**Expected result:** this time the output starts right away with the Gin lines, **without** a `migrate:` line:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
```

goose sees that file `00001` is already recorded, so there is nothing to run. A file that already ran is never run twice.

## Step 10: the record in the database (1/2)

**Try it yourself** in Terminal 2: list the tables.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\dt'
```

**Expected result:**

```text
             List of relations
 Schema |       Name       | Type  | Owner 
--------+------------------+-------+-------
 public | goose_db_version | table | toko
 public | products         | table | toko
(2 rows)
```

There are two tables now. `goose_db_version` is goose's record book. Look inside it:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id;'
```

**Expected result:**

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
(2 rows)
```

- Version `0` is created by goose itself the first time it runs.
- Version `1` is file `00001`. The version number comes from the number at the start of the file name.
- `is_applied` = `t` (*true*): that file has been run.

**Code that may look unfamiliar:**

- `SELECT version_id, is_applied FROM goose_db_version`: take only two columns from goose's record table.
- `ORDER BY id`: sort by the `id` column, which is the order in which the files ran.

## Step 10: the record in the database (2/2)

Look at the shape of the `products` table made by file `00001`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Expected result:**

```text
                                    Table "public.products"
 Column |          Type          | Collation | Nullable |               Default                
--------+------------------------+-----------+----------+--------------------------------------
 id     | bigint                 |           | not null | nextval('products_id_seq'::regclass)
 name   | character varying(100) |           | not null | 
 price  | bigint                 |           | not null | 
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "products_price_check" CHECK (price > 0)
```

The columns are the same as in step 9. The difference is at the very bottom: `Check constraints` comes from `CHECK (price > 0)` in our SQL file.

Just read this, no need to try it: we tried to insert a price of 0 directly through psql, bypassing the API:

```text
ERROR:  new row for relation "products" violates check constraint "products_price_check"
DETAIL:  Failing row contains (3, Gratis, 0).
```

PostgreSQL refuses. Don't copy this: even though it is refused, the attempt already used up id number 3 (see `(3, Gratis, 0)`), so the next product would get id 4 and your results would no longer match the slides.

What proves the migration works:

- The line `migrate: OK up 00001_create_products.sql`: goose ran our file.
- After the restart there is no `migrate:` line: a file that already ran isn't run twice.
- The `goose_db_version` table records version 1.

## Step 10: but something is still missing

We want to know when each product was created. **Try it yourself** the **wrong** way: changing a migration file that has already run.

1. Open `internal/migrations/00001_create_products.sql`. On the `price` line, add a comma at the end, then add one line below it, so that part looks like this. Save.

```text
    price BIGINT NOT NULL CHECK (price > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
```

2. Terminal 1: press Ctrl+C, then `go run ./cmd/api`.

**Expected result:** no `migrate:` line at all, the output starts right away with the Gin lines:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
```

3. Terminal 2: look at the table contents:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT * FROM products;'
```

**Expected result:**

```text
 id | name | price 
----+------+-------
  1 | Kopi | 20000
  2 | Teh  | 15000
(2 rows)
```

There is no `created_at` column. goose sees that version 1 is already recorded in `goose_db_version`, so it doesn't read that file again. This is on purpose: a file that already ran on another server must not change silently.

4. **Put file `00001` back the way it was** (delete the `created_at` line and the comma you added), then save. The next step relies on the original `00001` file.

The rule: a migration file that has already run is **never changed**. A new change always goes into a new file with the next number. In step 11 we add the `created_at` and `updated_at` columns the right way: file `00002`.

**Now our API can** create and change tables through migration files that are recorded in the database.

## Step 11: created_at and updated_at

In this step you will add the columns `created_at` (when a product was created) and `updated_at` (when it was last changed) through a second migration file.

**What it is for:** creation and change times are almost always needed: showing "newest products", finding when a price was changed, or investigating odd data.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Make sure you put file `00001` back the way it was (end of step 10). Following the rule from step 10, that file is never touched again.
3. **Create a new file** `internal/migrations/00002_add_product_timestamps.sql` (in the same folder as `00001`), then copy:

@@code step11/internal/migrations/00002_add_product_timestamps.sql@@

4. Change `model` and the GORM repository on the next two slides.

**Code that may look unfamiliar:**

- `ALTER TABLE products ADD COLUMN ...`: change an existing table by adding a column. Two columns are added at once, separated by a comma.
- `TIMESTAMPTZ`: a complete time type (date and time) with a time zone.
- `NOT NULL DEFAULT now()`: may not be empty. If it isn't filled in, it gets the current time. Existing rows (Kopi and Teh) are filled right away with the time the migration runs. This is what `AutoMigrate` couldn't do in step 9.
- `DROP COLUMN`: the `Down` part removes both columns again.

No Go code needs to change for this file to run: `//go:embed *.sql` automatically includes the new file too.

## Step 11: the model

Open `internal/model/product.go`. There are two places to change: the `import` section and the `Product` struct. Delete the red lines, write the green lines, then save:

@@diff step10/internal/model/product.go step11/internal/model/product.go@@

**Code that may look unfamiliar:**

- `import ( "errors" "time" )`: when there is more than one import, they are written inside brackets, one per line. `time` is Go's built-in package for time.
- `time.Time`: the type for a date and time.
- GORM recognises the field names `CreatedAt` and `UpdatedAt`: both are filled in automatically when a product is created, and `UpdatedAt` is refreshed every time the product changes.
- `json:"created_at,omitzero"`: the key name in JSON is `created_at`. `omitzero` means that if the time is empty (for example in the memory repository, which doesn't fill it), the field isn't sent.

## Step 11: the repository

Open `internal/repository/gorm.go`. There are two places to change: the `import` section, and the `Create` and `Update` methods. Delete the red lines, write the green lines, then save:

@@diff step10/internal/repository/gorm.go step11/internal/repository/gorm.go@@

**Code that may look unfamiliar:**

- `"gorm.io/gorm/clause"`: the part of GORM for adding special pieces of SQL to a query.
- `Clauses(clause.Returning{})`: add `RETURNING *` at the end of the SQL. The database sends back the contents of the row it just stored (including `created_at` and `updated_at`, filled in by the database), and GORM puts them into `p`.
- Without this, `p` in `Update` only holds the data from the request, so `created_at` in the `PUT` response would be empty.

## Step 11: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
2026/12/30 14:41:25 migrate: OK    up 00002_add_product_timestamps.sql (3.31ms)
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.
...
[GIN-debug] Listening and serving HTTP on :8080
```

Only file `00002` runs, because `00001` is already recorded. If you restart the server once more, the `migrate:` line doesn't appear again.

**If your result is different:** if there is no `migrate: OK up 00002...` line, check the name and place of `00002_add_product_timestamps.sql`: it must be in `internal/migrations`, end in `.sql`, and start with `00002`.

## Step 11: try it from Terminal 2

Read Kopi in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Expected result** (the date and time will certainly differ):

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

Add Susu:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu","price":18000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:25.632123+07:00"} [201]
```

Wait a few seconds, then change Susu into Susu Coklat:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":21000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"} [200]
```

| Part | Meaning |
| --- | --- |
| Kopi: the same time in both columns | the old row was filled by `DEFAULT now()`, right when the migration ran |
| Susu: `created_at` = `updated_at` | a new product, never changed yet |
| Susu Coklat: `updated_at` changes, `created_at` stays | `PUT` refreshes the change time, the creation time isn't touched |

**If your result is different:** if Susu gets an id other than 3, you have added (or tried to add) another product before. That's fine, but the ids on the next slides will differ from yours.

## Step 11: the record in the database

**Try it yourself** in Terminal 2: goose's record now has version 2.

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT version_id, is_applied FROM goose_db_version ORDER BY id;'
```

**Expected result:**

```text
 version_id | is_applied 
------------+------------
          0 | t
          1 | t
          2 | t
(3 rows)
```

Also look at the time of each product directly in the table:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name, created_at, updated_at FROM products ORDER BY id;'
```

**Expected result:**

```text
 id |    name     |          created_at           |          updated_at           
----+-------------+-------------------------------+-------------------------------
  1 | Kopi        | 2026-12-30 14:41:25.283112+07 | 2026-12-30 14:41:25.283112+07
  2 | Teh         | 2026-12-30 14:41:25.283112+07 | 2026-12-30 14:41:25.283112+07
  3 | Susu Coklat | 2026-12-30 14:41:25.632123+07 | 2026-12-30 14:41:26.64327+07
(3 rows)
```

Kopi and Teh have exactly the same time: both were filled by `DEFAULT now()` in migration `00002`, in one command. `+07` is the time zone (Western Indonesia Time). On your computer it may differ.

## Step 11: but something is still missing

What happens when many requests arrive at the same time while the database is slow? Just read this, no need to try it: this experiment needs many simultaneous requests and fills PostgreSQL up on purpose.

What we did:

1. In psql we locked the `products` table for 6 seconds (`LOCK TABLE products`), pretending a query is slow.
2. During that time, 150 `GET /products/1` requests were sent at once.
3. After 2 seconds, we counted the server's connections to PostgreSQL (from the built-in table `pg_stat_activity`).

| What we looked at | Result |
| --- | --- |
| connections while the table was locked | 96 |
| statuses | 96 times `200`, 54 times `500` |

This message appeared in the server's Terminal 1:

```text
FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)
```

How to read it:

- Every waiting request opens a **new connection** to PostgreSQL. There is no limit.
- This database accepts only 100 connections (`max_connections = 100`, PostgreSQL's default). A few slots are kept for superusers. Once the rest are full, PostgreSQL refuses with the message above.
- As a result, 54 shoppers get `500`. Worse: other programs (for example an admin's psql that isn't a superuser) can't get in either.

In step 12 we limit the number of connections with a **connection pool**.

**Now our API can** record when each product was created and last changed.

## Step 12: connection pool

In this step you will limit how many connections the server may open to PostgreSQL.

**What it is for:** a database can only serve a certain number of connections. With a limit, requests that arrive together **queue** for a free connection, instead of opening new connections until the database is full.

| New term | Meaning |
| --- | --- |
| **connection** | an open line between our server and PostgreSQL. Opening one takes time, so it is better to reuse it |
| **connection pool** | a set of connections that are kept and used in turn. The `*sql.DB` behind GORM already has a pool, but by default it is **unlimited** |
| **idle** | a connection that isn't being used right now, waiting for the next request |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `cmd/api/main.go`. There are two places to change: the `import` section, and the `main` function right after `db.DB()`. For now we write the numbers directly in the code. Write the green lines, then save:

@@diff step11/cmd/api/main.go step12/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `"time"`: Go's built-in package for time, used for `time.Minute`.
- `sqlDB.SetMaxOpenConns(20)`: at most 20 open connections. Request number 21 waits until a connection is free.
- `sqlDB.SetMaxIdleConns(10)`: after a busy moment, 10 idle connections are kept for the next requests. The rest are closed.
- `sqlDB.SetConnMaxLifetime(30 * time.Minute)`: a connection that is 30 minutes old is replaced by a new one. This stops old connections that the network or the database already cut from being used.
- Remember: `sqlDB` is the `*sql.DB` from `db.DB()` in step 10. GORM and goose use the same pool.

## Step 12: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the usual Gin lines, ending with `[GIN-debug] Listening and serving HTTP on :8080`. There is no `migrate:` line, because there is no new migration file.

**Terminal 2 (for trying it):** make sure the server still works as usual:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

Then count the server's connections to the database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT count(*) FROM pg_stat_activity WHERE datname = 'toko' AND usename = 'toko' AND application_name <> 'psql';"
```

**Expected result:**

```text
 count 
-------
     1
(1 row)
```

When it's quiet, one connection is enough, and it is kept (idle) to be used again. This number goes up when many requests arrive together, but now it never goes above 20.

**Code that may look unfamiliar:**

- `pg_stat_activity`: a built-in PostgreSQL table with one row for every open connection.
- `SELECT count(*) ... WHERE ...`: count the rows that match: database `toko`, user `toko`, and not our own psql (`application_name <> 'psql'`). `<>` means "not equal to".
- In bash the SQL is written inside double quotes `"..."`, because it already contains single quotes `'toko'`.

Just read this, no need to try it: the 150-request experiment from the end of step 11, repeated with the step 12 code:

| What we looked at | Step 11 (no limit) | Step 12 (`SetMaxOpenConns(20)`) |
| --- | --- | --- |
| connections while the table was locked | 96 | 20 |
| statuses | 96 times `200`, 54 times `500` | 150 times `200` |

The connections stop at **20**, and all 150 requests succeed: they just wait their turn, then get served once the lock is released. PostgreSQL also still has connections left for other servers and for admins.

## Step 12: but something is still missing (1/2)

Our shop is growing. **Try it yourself**, and this time it is **required**, because step 13 uses this data: add 150 test products directly in psql. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "INSERT INTO products (name, price) SELECT 'Produk ' || g, 1000 * g FROM generate_series(1, 150) g;"
```

**Expected result:**

```text
INSERT 0 150
```

`INSERT 0 150` means 150 rows were added (the `0` in the middle is always 0 and can be ignored). There are now 153 products: Kopi, Teh, Susu Coklat, then `Produk 1` to `Produk 150` with ids 4 to 153.

**Code that may look unfamiliar:**

- `generate_series(1, 150) g`: a PostgreSQL function that produces the numbers 1 to 150, one row per number. Each number is called `g`.
- `'Produk ' || g`: `||` joins text, so the result is `Produk 1`, `Produk 2`, and so on. `1000 * g` becomes its price.
- `INSERT INTO products (name, price) SELECT ...`: insert all rows produced by the `SELECT` into the `products` table at once.

## Step 12: but something is still missing (2/2)

Now ask for as many products as possible. The response is too long to read, so we just count. Still in **Terminal 2**:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Expected result:**

```text
100
```

There are 100 products in the response. The last id:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Expected result:**

```text
"id":100
```

**Code that may look unfamiliar:**

- `|` (pipe): send the output of the command on the left as the input of the command on the right.
- `grep -o '"id":[0-9]*'`: take only pieces of text like `"id":12`, one per line. `[0-9]*` means "a number of any length".
- `wc -l`: count the lines. `tail -n 1`: show only the last line.

Try asking for more than 100:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=101'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"max=100"},"message":"input is not valid"}} [400]
```

The list stops at product 100, and `limit` is at most 100 (the rule from step 5). Products 101 to 153 **can't be read at all** through `GET /products`. Raising the limit isn't the answer either: the bigger the list, the heavier for the database and the slower for the client.

In step 13 we add **pagination**: the list is read page by page.

**Now our API can** serve many requests at once without flooding PostgreSQL with connections.

## Step 13: pagination with after_id

In this step you will make `GET /products` readable page by page with `?after_id=`.

**What it is for:** a long list is split into small pages. The client asks for the first page, then the next page, until the end. Every request stays light, however many products there are.

| New term | Meaning |
| --- | --- |
| **pagination** | splitting a long list into several pages |
| **offset** | the old way: "skip the first 100 rows, take the next 100" (`OFFSET 100`) |
| **keyset** | the way we use: "take products with an id larger than the last id you have seen" (`WHERE id > 100`) |

Five files change a little. They all just pass one new value, `after_id`, from the query string down to the database query.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `internal/model/product.go`. In the `ListQuery` struct, add the field `AfterID`. Delete the red lines, write the green lines, then save:

@@diff step12/internal/model/product.go step13/internal/model/product.go@@

**Code that may look unfamiliar:**

- `form:"after_id"`: remember: the `form` tag takes a value from the query string, here `?after_id=...`.
- `binding:"min=0"`: a negative id is rejected. There is no `required`, so `after_id` may be left out. If it is left out, its value is 0, so the list starts from the first product.
- The `Q` and `Limit` lines change too, but only their spaces: Go lines the tag columns up with the longer field name (`AfterID`).

## Step 13: the repository

3. Open `internal/repository/product.go`. The `List` method in the interface gets an `afterID` parameter. Delete the red line, write the green line, save:

@@diff step12/internal/repository/product.go step13/internal/repository/product.go@@

4. Open `internal/repository/gorm.go`, method `List`. In GORM one extra `Where` is enough. The list is already sorted with `Order("id")`, so "after the last id" is always clear. Save after changing it:

@@diff step12/internal/repository/gorm.go step13/internal/repository/gorm.go@@

**Code that may look unfamiliar:**

- `afterID int64`: the new parameter. Because the interface changes, **every** repository (GORM and memory) has to change too. If one is missed, Go refuses to compile.
- `Where("id > ?", afterID)`: only products with an id larger than `afterID`. GORM joins two `Where` calls in a row with `AND`.

## Step 13: the memory repository

5. Open `internal/repository/memory.go`, method `List`. Two lines change. `main.go` doesn't use the memory repository, but it still has to match the interface. Save after changing it:

@@diff step12/internal/repository/memory.go step13/internal/repository/memory.go@@

**Code that may look unfamiliar:**

- `p.ID > afterID && strings.Contains(...)`: `&&` means "and". A product is used only if its id is larger than `afterID` **and** its name matches.

## Step 13: the service

6. Open `internal/service/product.go`, method `List`. Pass `q.AfterID` on to the repository, then save:

@@diff step12/internal/service/product.go step13/internal/service/product.go@@

**Code that may look unfamiliar:**

- `s.repo.List(ctx, q.Q, q.AfterID, q.Limit)`: the service takes `AfterID` from `ListQuery` and passes it on. The handler doesn't need to change, because it already passes the whole `ListQuery` to the service.

## Step 13: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the usual Gin lines, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** a real example of forgetting to change `memory.go`:

```text
# toko/internal/repository
internal/repository/memory.go:19:9: cannot use &memoryRepo{…} (value of type *memoryRepo) as ProductRepository value in return statement: *memoryRepo does not implement ProductRepository (wrong type for method List)
		have List(context.Context, string, int) ([]model.Product, error)
		want List(context.Context, string, int64, int) ([]model.Product, error)
```

`have` is the `List` method you wrote, `want` is what the interface asks for: one `int64` (`afterID`) is missing. The same message for `gorm.go` means `gorm.go` was missed. If the message is `not enough arguments in call to s.repo.List` in `internal/service/product.go`, the service hasn't been changed yet.

## Step 13: try it from Terminal 2 (1/2)

We still have the 153 products from step 12. We count the products on each page, then look at the first and last id. **Page 1**, in **Terminal 2**:

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Expected result:**

```text
100
```

```bash
curl -s 'localhost:8080/products?limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Expected result:**

```text
"id":100
```

Page 1 holds products 1 to 100. Its last id is **100**: this number is sent as `after_id` for page 2.

**Page 2:**

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | wc -l
```

**Expected result:**

```text
53
```

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | head -n 1
```

**Expected result:**

```text
"id":101
```

```bash
curl -s 'localhost:8080/products?after_id=100&limit=100' | grep -o '"id":[0-9]*' | tail -n 1
```

**Expected result:**

```text
"id":153
```

Page 2 holds the remaining 53 products, from 101 to 153. Nothing is skipped. `head -n 1` shows only the first line. Remember: `|`, `grep -o`, `wc -l`, and `tail -n 1` were explained at the end of step 12.

## Step 13: try it from Terminal 2 (2/2)

**Page 3:**

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=153&limit=100'
```

**Expected result:**

```text
[] [200]
```

An empty page: the client knows the list has ended. Small pages work too:

```bash
curl -s 'localhost:8080/products?limit=3' | grep -o '"id":[0-9]*'
```

**Expected result:**

```text
"id":1
"id":2
"id":3
```

```bash
curl -s 'localhost:8080/products?after_id=3&limit=3' | grep -o '"id":[0-9]*'
```

**Expected result:**

```text
"id":4
"id":5
"id":6
```

Search still works:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?q=teh'
```

**Expected result:**

```text
[{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}] [200]
```

A negative id is rejected:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"afterid":"min=0"},"message":"input is not valid"}} [400]
```

The key is still `afterid` (the Go field name in lower case), not `after_id`. We tidy this up later in step 51.

## Step 13: why not OFFSET?

Imagine a client is reading page 1 (3 products per page), and then a product is deleted before it asks for page 2. **Try it yourself** in Terminal 2. Every command runs inside `BEGIN` ... `ROLLBACK`, so the data is back to how it was at the end:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c 'BEGIN' \
  -c 'SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 0' \
  -c 'DELETE FROM products WHERE id = 2' \
  -c 'SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 3' \
  -c 'SELECT id FROM products WHERE id > 3 ORDER BY id LIMIT 3' \
  -c 'ROLLBACK'
```

**Expected result** (one result for each `-c`, in order):

```text
BEGIN
 id 
----
  1
  2
  3
(3 rows)

DELETE 1
 id 
----
  5
  6
  7
(3 rows)

 id 
----
  4
  5
  6
(3 rows)

ROLLBACK
```

| Query | Result |
| --- | --- |
| page 1, `OFFSET 0` | 1, 2, 3 |
| product 2 deleted | `DELETE 1` |
| page 2 the offset way, `OFFSET 3` | 5, 6, 7: **product 4 is skipped** |
| page 2 the keyset way, `id > 3` | 4, 5, 6: nothing is skipped |

**Code that may look unfamiliar:**

- `BEGIN` and `ROLLBACK`: start a **transaction**, then cancel every change inside it. So product 2 isn't really deleted.
- `LIMIT 3 OFFSET 3`: skip the first 3 rows, then take 3 rows.
- Several `-c` in one `psql` run in order, on the same connection. A `\` at the end of a bash line means the command continues on the next line.

Offset counts row positions, so every position shifts when a row disappears. Keyset uses the last id already seen, so the result stays right. Keyset also stays fast on far pages: PostgreSQL jumps straight to `id > 100000` through the index, while `OFFSET 100000` has to read and throw away 100000 rows first.

## Step 13: clean up the test data

This is **required**. The test products aren't used anymore, and the following steps rely on the next product getting id 4. **Terminal 2:**

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "DELETE FROM products WHERE name LIKE 'Produk %';" \
  -c "SELECT setval('products_id_seq', 3);"
```

**Expected result:**

```text
DELETE 150
 setval 
--------
      3
(1 row)
```

**Code that may look unfamiliar:**

- `DELETE FROM products WHERE name LIKE 'Produk %'`: delete every product whose name starts with `Produk `. `%` means "any text".
- `setval('products_id_seq', 3)`: set the id counter to 3. Without this, the next product would get id 154, because the counter doesn't go back when rows are deleted.

Check the result:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

Only three products are left: Kopi, Teh, and Susu Coklat.

## Step 13: but something is still missing

Every server setting is still written in the code, and now there are more of them. **Try it yourself** in Terminal 2:

```bash
grep -n 'postgres://\|Run(\|SetMax\|SetConnMax' cmd/api/main.go
```

**Expected result:**

```text
23:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
34:	sqlDB.SetMaxOpenConns(20)                  // paling banyak 20 koneksi terbuka
35:	sqlDB.SetMaxIdleConns(10)                  // 10 koneksi menganggur disimpan untuk dipakai lagi
36:	sqlDB.SetConnMaxLifetime(30 * time.Minute) // koneksi diganti baru setelah 30 menit
48:	r.Run(":8080")
```

`grep -n` prints the matching lines together with their line numbers. `\|` means "or", so four words are searched at once.

A production server may need a bigger pool than a laptop, but to change the number 20 we have to change the code. The port can't be changed either. **Try it yourself:** leave the server in Terminal 1 running, then in **Terminal 2** run a second server with `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

After that the `$` prompt comes back in Terminal 2: the second server stops right away. Look at the last line: `address already in use` means port 8080 is already used by the first server. `PORT=9090` is ignored, because our code never reads it.

`PORT=9090` in front of a command means "set the env `PORT` for this command only". The database address can be changed the same way through `DATABASE_URL`, but only because we wrote `os.Getenv` ourselves. Every new setting (Redis, cache duration, and so on) would need code like that again.

In step 14 every setting moves to `config.yaml`, and each value can be overridden by an env.

**Now our API can** split the product list into pages, without skipping any product.

## Step 14: configuration with Viper

In this step you will move every setting from the code into the file `config.yaml`.

**Problem:** the database address, the port, and the connection pool size are still written in the code. Even to change the port we have to change the code. Every environment also needs different values: your laptop, **staging** (a test server before release), and **production** (the real server shoppers use).

The solution: every setting moves to `config.yaml`, and each value can be overridden by an env without changing the file. We use **Viper**, a library for reading settings from files and envs.

| New term | Meaning |
| --- | --- |
| **config** | the set of a program's settings: port, database address, pool size, and so on |
| **YAML** | an easy-to-read settings file format. Each line holds `name: value`, and the spaces at the start of a line show its group |
| **Viper** | a Go library for reading config from files and envs |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Still in Terminal 1, in the `toko` folder, install Viper (the version these slides were tested with):

```bash
go get github.com/spf13/viper@v1.21.0
```

**Expected result** (there may also be `go: downloading ...` lines):

```text
go: added github.com/fsnotify/fsnotify v1.9.0
go: added github.com/go-viper/mapstructure/v2 v2.4.0
go: added github.com/sagikazarmark/locafero v0.11.0
go: added github.com/sourcegraph/conc v0.3.1-0.20240121214520-5f936abd7ae8
go: added github.com/spf13/afero v1.15.0
go: added github.com/spf13/cast v1.10.0
go: added github.com/spf13/pflag v1.0.10
go: added github.com/spf13/viper v1.21.0
go: added github.com/subosito/gotenv v1.6.0
```

The important line is `go: added github.com/spf13/viper v1.21.0`.

3. Create `config.yaml`, then the `config` package, then replace `main.go` (the next slides).

## Step 14: config.yaml

**Create a new file** `config.yaml` in the project's main folder (next to `go.mod`, **not** in `cmd/api`), then copy:

@@code step14/config.yaml@@

**Code that may look unfamiliar:**

- `server:` and `database:`: group names. The lines below them that start with **two spaces** belong to that group. So `addr` is `server.addr`, and `dsn` is `database.dsn`.
- Use spaces, not the Tab key. YAML rejects a Tab at the start of a line.
- `# ...`: a YAML comment, not read by the program.
- `addr: ":8080"`: the server port. The quotes are there because the value starts with `:`.
- `mode: debug` makes Gin print extra information for learning. In production, set it to `release`.
- `dsn: "postgres://..."`: the same DSN as in step 9.
- The three connection pool numbers from step 12 move here too. `30m` means 30 minutes.

**If your PostgreSQL port or password is different:** from this step on, the DSN is read from the `dsn:` line in `config.yaml`. The `DATABASE_URL` env from step 9 **is no longer read**. Change the `dsn:` line in `config.yaml`, or set the env `APP_DATABASE_DSN` in Terminal 1 before `go run` (this env mechanism is explained on the slide "the config package (2/2)"):

```bash
export APP_DATABASE_DSN='postgres://toko:rahasia@localhost:5433/toko?sslmode=disable'
```

## Step 14: the config package (1/2)

Create a folder for the new package. **Terminal 1:**

```bash
mkdir -p internal/config
```

**Expected result:** no output.

**Create a new file** `internal/config/config.go`. Copy part 1, then paste part 2 (next slide) below it.

**Part 1 of 2:**

@@code step14/internal/config/config.go 1-28@@

**Code that may look unfamiliar:**

- The structs follow the shape of `config.yaml`: the group `server` becomes the field `Server` of type `ServerConfig`, and so on. So `server.addr` is read as `cfg.Server.Addr`, and `database.max_open_conns` as `cfg.Database.MaxOpenConns`.
- The `mapstructure:"..."` tag: tells Viper the key name in `config.yaml` for each field. It works like the `json` tag does for JSON.
- `ConnMaxLifetime time.Duration`: `time.Duration` is Go's type for a length of time. Viper turns the text `30m` into 30 minutes.

## Step 14: the config package (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step14/internal/config/config.go 30-46@@

**Code that may look unfamiliar:**

- `func Load(path string) (*Config, error)`: read the config from the file `path`. The result is a pointer to a `Config`, or an error.
- `v := viper.New()`: create a new config reader.
- `v.SetConfigFile(path)` and `v.ReadInConfig()`: choose the file, then read its contents.
- `v.SetEnvPrefix("APP")` and `v.AutomaticEnv()`: envs starting with `APP_` override the values from the file.
- `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))`: dots in key names are replaced by underscores. So `database.dsn` can be overridden by the env `APP_DATABASE_DSN`, and `server.addr` by `APP_SERVER_ADDR`.
- `v.Unmarshal(&cfg)`: fill the struct `cfg` with all those values. Remember: `&cfg` gives the address of `cfg`, so Viper can fill it.
- `fmt.Errorf("read config: %w", err)`: create a new error with the prefix `read config:`. `%w` wraps the original error, so the message stays complete.

See [Golang Viper: Environment Variables](#viper--env) and [Golang Viper: Unmarshalling into Structs](#viper--unmarshal).

## Step 14: main.go (1/2)

**Replace everything in** `cmd/api/main.go`. Many small lines change all over the file, so replacing all of it is easier: delete its contents, copy part 1, then paste part 2 below it.

**Part 1 of 2:** the import list. `"os"` and `"time"` are gone, `"toko/internal/config"` is added.

@@code step14/cmd/api/main.go 1-16@@

**Code that may look unfamiliar:**

- `"toko/internal/config"`: the config package you just created.
- `"os"` and `"time"` aren't used anymore: `os.Getenv` and `30 * time.Minute` have moved into `config.yaml`. Go refuses to compile if an import isn't used.

## Step 14: main.go (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step14/cmd/api/main.go 18-49@@

**Code that may look unfamiliar:**

- `cfg, err := config.Load("config.yaml")`: read the settings from the file `config.yaml` in the folder where you run `go run`. On failure, the server stops with an error message.
- `gin.SetMode(cfg.Server.Mode)`: use the `mode` from the config (`debug` or `release`).
- `postgres.Open(cfg.Database.DSN)`: the DSN now comes from the config, not from `os.Getenv`.
- `sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)` and the two lines below it: the pool numbers come from the config, not from the code.
- `r.Run(cfg.Server.Addr)`: the port from the config.

## Step 14: run and try it (1/2)

**Terminal 1 (server):** run it as usual, from the `toko` folder:

```bash
go run ./cmd/api
```

**Expected result:** the usual Gin lines, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (for trying it):**

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

The same three products. Every setting now comes from `config.yaml`.

**If your result is different:** a real example when one line in `config.yaml` starts with a Tab instead of spaces:

```text
2026/12/30 14:42:53 config: read config: While parsing config: yaml: line 3: found character that cannot start any token
exit status 1
```

`line 3` points at the wrong line. Delete the Tab at the start of that line, then type two spaces.

## Step 14: run and try it (2/2)

Now change the port **without changing the file**. **Terminal 1:** press Ctrl+C, then run it with the env `APP_SERVER_ADDR`:

```bash
APP_SERVER_ADDR=:9090 go run ./cmd/api
```

**Expected result** (the last line):

```text
[GIN-debug] Listening and serving HTTP on :9090
```

**Terminal 2:** ask port 9090:

```bash
curl -s -w ' [%{http_code}]\n' localhost:9090/products
```

**Expected result:**

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"},{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}] [200]
```

The same three products, but through port 9090. Port 8080 is empty now:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result:**

```text
 [000]
```

`[000]` means curl got no answer at all, because there is no server on port 8080. The env `APP_SERVER_ADDR` overrides `server.addr` from the file, for that command only.

Finally, see what happens when `config.yaml` can't be found. **Terminal 1:** press Ctrl+C, then run it from the `internal` folder (there is no `config.yaml` there):

```bash
cd internal
go run ../cmd/api
```

**Expected result:**

```text
2026/12/30 14:42:52 config: read config: open config.yaml: no such file or directory
exit status 1
```

The server refuses to start. This is on purpose: it is better for the server to stop with a clear message than to run with the wrong settings. Go back to the `toko` folder and run the server as usual:

```bash
cd ..
go run ./cmd/api
```

Remember: `config.yaml` is always looked for in the folder where you type `go run`. That is why `go run ./cmd/api` is always typed from the `toko` folder.

## Step 14: but something is still missing

Viper reads whatever values we give it, including wrong ones. **Try it yourself**, the first experiment: mistype `release` as `relase`. **Terminal 1:** press Ctrl+C, then:

```bash
APP_SERVER_MODE=relase go run ./cmd/api
```

**Expected result:**

```text
panic: gin mode unknown: relase (available mode: debug release test)

goroutine 1 [running]:
github.com/gin-gonic/gin.SetMode({0x3b5491ec010?, 0xb?})
	/home/.../go/pkg/mod/github.com/gin-gonic/gin@v1.12.0/mode.go:75 +0x12b
main.main()
	/home/.../toko/cmd/api/main.go:23 +0x8c
exit status 2
```

The server dies with a **panic** (the program stops suddenly), together with a list of the functions that were running (`goroutine 1 [running]: ...`). The message is on the first line, but with a bigger config, a list like this is confusing.

The second experiment is more dangerous. **Try it yourself:** run it with `max_open_conns` set to 0:

```bash
APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Expected result:** the server starts as usual, ending with `[GIN-debug] Listening and serving HTTP on :8080`. There is no warning at all. **Terminal 2:** this time we only need the status code:

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products
```

**Expected result:**

```text
200
```

`-o /dev/null` throws the response body away, so only the status from `-w` is printed. The server answers normally, as if nothing were wrong.

Just read this, no need to try it: with `max_open_conns: 0`, we repeated the 150-request experiment from step 11:

| What we looked at | Result with `max_open_conns: 0` |
| --- | --- |
| connections while the table was locked | 96 |
| statuses | 96 times `200`, 54 times `500` |
| server log | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

For `SetMaxOpenConns`, the number 0 means **no limit**. One typo in the config silently throws away the fix from step 12, and we only find out when the shop is busy.

Before going on, stop this server (Ctrl+C in Terminal 1). In step 15 the server checks every config value at start, and refuses to start if something is wrong.

**Now our API can** be configured through a file or envs without changing the code.

## Step 15: checking the config at start

In this step you will make the server check every config value before it starts working.

**What it is for:** config mistakes are caught **when the server starts**, with a clear message, not when shoppers start getting errors. This principle is called **fail fast**: if something is wrong, stop as early as possible.

**What to do:**

1. Terminal 1: press Ctrl+C if the server is still running.
2. Open `internal/config/config.go`. There are two places to change: the `import` section (this slide), then the `Load` function and the new `Validate` method (next slide). Write the green lines in place:

@@diff step14/internal/config/config.go step15/internal/config/config.go hunks=1@@

**Code that may look unfamiliar:**

- `"errors"`: Go's built-in package for errors. Here it is used for `errors.Join`.
- `"slices"`: Go's built-in package for slices. Here it is used for `slices.Contains`.

## Step 15: the Validate method

Still in `internal/config/config.go`, at the end of the `Load` function. Write the green lines (insert the `Validate` call before `return &cfg, nil`, then add the `Validate` method below the `Load` function), then save:

@@diff step14/internal/config/config.go step15/internal/config/config.go hunks=2@@

**Code that may look unfamiliar:**

- `cfg.Validate()` is called at the end of `Load`, so `main.go` doesn't need to change: every config that gets used has been checked.
- `fmt.Errorf("invalid config:\n%w", err)`: remember: `%w` wraps the original error. `\n` is a line break, so every mistake appears on its own line.
- `func (c *Config) Validate() error`: a method of `Config`. Remember: `(c *Config)` is the receiver, inside the method the config is called `c`.
- `var errs []error`: an empty slice to collect the mistakes.
- `check := func(ok bool, format string, args ...any) { ... }`: a small function kept in the variable `check` (called a **closure**). It can use `errs` from outside. If `ok` is `false`, the message is added to `errs` with `append`.
- `args ...any`: a parameter that accepts any number of values, of any type. Those values are passed on to `fmt.Errorf` with `args...`.
- `%q`, `%d`, `%s` in the messages: replaced by the values. `%q` adds quotes (`"relase"`), `%d` is for numbers, `%s` for text or a duration.
- `slices.Contains([]string{"debug", "release", "test"}, c.Server.Mode)`: check whether `mode` is in that list.
- `errors.Join(errs...)`: join all mistakes into one error, one mistake per line. If `errs` is empty, the result is `nil`.

## Step 15: run and try it

**Terminal 1 (server):** two mistakes from the end of step 14 at once:

```bash
APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

**Expected result:**

```text
2026/12/30 14:42:54 config: invalid config:
server.mode must be debug, release, or test (got "relase")
database.max_open_conns must be at least 1 (got 0)
database.max_idle_conns must be between 0 and max_open_conns (got 10)
exit status 1
```

Then another mistake:

```bash
APP_DATABASE_MAX_IDLE_CONNS=50 go run ./cmd/api
```

**Expected result:**

```text
2026/12/30 14:42:54 config: invalid config:
database.max_idle_conns must be between 0 and max_open_conns (got 50)
exit status 1
```

What proves the check works:

- The server **doesn't start** at all: no panic, and no request had the chance to fail.
- Every mistake appears at once, one per line, together with the wrong value (`got "relase"`, `got 0`). We can fix them all in one edit.
- The third line of the first output: `max_idle_conns: 10` is actually fine, but becomes wrong because `max_open_conns` was set to 0. Rules that compare two values are checked too.

Now run it without the wrong envs:

```bash
go run ./cmd/api
```

**Expected result:** the usual Gin lines, ending with `[GIN-debug] Listening and serving HTTP on :8080`. This server is used on the next slide, so leave it running.

## Step 15: but something is still missing

Every `GET /products/1` reads the table in PostgreSQL, even though the data is the same. **Try it yourself:** we count with PostgreSQL's built-in statistics, which record how many times a table is read. The server from the previous slide must still be running in Terminal 1.

1. **Terminal 2:** look at the current number of reads:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products'"
```

**Expected result** (your number will certainly differ, what matters is that you note it):

```text
 total_reads 
-------------
          36
(1 row)
```

2. Send 100 `GET /products/1` requests:

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

**Expected result:** no output. The command finishes in a second or two.

3. Wait about 10 seconds (PostgreSQL doesn't update the number right away), then run the `psql` command from number 1 again.

**Expected result:**

```text
 total_reads 
-------------
         136
(1 row)
```

Look at the difference: it went up by exactly **100** (from 36 to 136), meaning one database read for every request. Products rarely change, but they can be read thousands of times per second, and all of that loads the database.

**Code that may look unfamiliar:**

- `pg_stat_user_tables`: a built-in PostgreSQL table with statistics for each table. `seq_scan` and `idx_scan` are counts of table reads (two ways of reading). `coalesce(idx_scan, 0)` means "use 0 if it's empty".
- `for i in $(seq 100); do ...; done`: a loop in bash. `seq 100` produces the numbers 1 to 100, and the command between `do` and `done` runs once for each number.
- Remember: `curl -s -o /dev/null` sends the request but throws its response body away (`/dev/null` is Linux's "trash bin"), so the screen doesn't fill up.

In step 16 we keep products in **Redis**, so the next requests don't need to go to the database.

**Now our API can** refuse to start with a wrong config, and name all its mistakes at once.

## Step 16: Redis cache

In this step you will keep a copy of products in Redis, so the next GET doesn't need to go to the database.

**Problem:** the experiment in step 15 showed that every `GET /products/:id` always asks the database: 100 requests, 100 table reads. Yet products rarely change, while the number of readers can be very large.

| New term | Meaning |
| --- | --- |
| **cache** | a place to keep a copy of often-requested data, so it can be fetched faster. Like favourite dishes already prepared in the display case, so there's no need to go to the storeroom |
| **Redis** | a small database that keeps data in memory, so it is very fast. Well suited for a cache. It runs as its own program, like PostgreSQL. Its default port is **6379** |
| **redis-cli** | Redis's built-in terminal program for typing Redis commands |
| **key** | the name of one piece of data in Redis, for example `product:1` |
| **HIT** / **MISS** | HIT: the data was found in the cache. MISS: it isn't in the cache, so we must go to the database |
| **TTL** (*time to live*) | how long data is kept in the cache before it is deleted automatically |
| **stale data** | a copy in the cache that no longer matches the real data in the database |

If you have never used Redis, read [Redis: Introduction & Setup](#redis--setup) first.

## Step 16: check that Redis is running

Like PostgreSQL in step 9, Redis must already be installed and running before our server uses it.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: ask Redis whether it is alive:

```bash
redis-cli ping
```

**Expected result:**

```text
PONG
```

`ping` is the Redis command for checking the connection. A Redis that is alive always answers `PONG`. Without other options, `redis-cli` automatically contacts the Redis on this computer (`127.0.0.1`), port 6379.

**If your result is different:**

```text
Could not connect to Redis at 127.0.0.1:6379: Connection refused
```

This means no Redis is running on port 6379. Start it first, then repeat `redis-cli ping`:

| System | Command to start Redis |
| --- | --- |
| Ubuntu / WSL | `sudo service redis-server start` |
| macOS (Homebrew) | `brew services start redis` |

If you see `command not found`, Redis isn't installed yet. Install it first: on Ubuntu/WSL `sudo apt install redis-server`, on macOS `brew install redis`. On Windows, use Redis inside WSL. The outputs on these slides were made with Redis on port 6379, like yours.

## Step 16: the cache-aside pattern

We use the **cache-aside** pattern ("a cache beside the database"):

1. Check Redis for the key `product:<id>`.
2. If it is there (**HIT**), send it right away, without going to the database.
3. If it isn't (**MISS**), fetch it from the database, store it in Redis with a 60-second TTL, then send it.
4. When a product is changed or deleted, delete its key so there's no stale data.

The animation below shows it step by step. Just read this, no need to try it.

```anim
{
  "title": "Cache-aside: a MISS, then a HIT, then the key is deleted",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "id": "get1", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "miss", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "label": "fetch"},
    {"from": "db", "to": "svc", "label": "product", "dashed": true},
    {"from": "svc", "to": "redis", "id": "set", "label": "store, TTL 60 s"},
    {"from": "svc", "to": "redis", "id": "get2", "label": "check key"},
    {"from": "redis", "to": "svc", "id": "hit", "label": "HIT", "dashed": true},
    {"from": "svc", "to": "redis", "id": "del", "label": "delete key"}
  ],
  "steps": [
    {"nodes": ["svc", "redis"], "edges": ["get1"], "token": {"edge": "get1", "label": "key"}, "text": "First request: the service checks Redis for the key `product:<id>`."},
    {"nodes": ["redis", "svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "The key is not there (**MISS**), so it has to go to the database."},
    {"nodes": ["svc", "db"], "edges": ["svc>db", "db>svc"], "token": {"edge": "db>svc", "label": "product"}, "text": "The service fetches the product from the database."},
    {"nodes": ["svc", "redis"], "edges": ["set"], "token": {"edge": "set", "label": "product"}, "text": "The product is stored in Redis with a 60-second TTL, then sent."},
    {"nodes": ["svc", "redis"], "edges": ["get2", "hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "The next request: the key is there (**HIT**), so it is sent right away without touching the database."},
    {"nodes": ["svc", "redis"], "edges": ["del"], "token": {"edge": "del", "label": "key"}, "text": "When the product is changed or deleted, its key is deleted so no stale data is served."}
  ]
}
```

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 16: install go-redis and change config.yaml

**What to do:**

1. Terminal 1 (the server has already stopped), in the `toko` folder, install **go-redis**, the Go library for talking to Redis (the version these slides were tested with):

```bash
go get github.com/redis/go-redis/v9@v9.24.1
```

**Expected result** (there may also be `go: downloading ...` lines):

```text
go: upgraded github.com/klauspost/cpuid/v2 v2.3.0 => v2.4.0
go: added github.com/redis/go-redis/v9 v9.24.1
go: added go.uber.org/atomic v1.12.0
```

2. Open `config.yaml`. At the very bottom, add two new groups: the Redis address and the cache TTL. Write the green lines (two spaces in front, not a Tab), then save:

@@diff step15/config.yaml step16/config.yaml@@

**Code that may look unfamiliar:**

- `redis:` then `addr: "localhost:6379"`: the Redis address, read as `redis.addr`. If your Redis uses another port, change the number here, or set the env `APP_REDIS_ADDR`.
- `cache:` then `ttl: 60s`: every product is kept in Redis for 60 seconds. `60s` means 60 seconds.

## Step 16: config.go

Open `internal/config/config.go`. There are three places to change, all of them only add lines: two fields in the struct `Config`, two new structs below `DatabaseConfig`, and two rules in `Validate`. Write the green lines in place, then save:

@@diff step15/internal/config/config.go step16/internal/config/config.go@@

**Code that may look unfamiliar:**

- `Redis RedisConfig` and `Cache CacheConfig`: two new groups, matching the two new sections in `config.yaml`. Remember: the `mapstructure` tag is the key name in YAML.
- `TTL time.Duration`: Viper turns the text `60s` into 60 seconds.
- `check(c.Redis.Addr != "", ...)` and `check(c.Cache.TTL >= time.Second, ...)`: two new rules for `Validate` from step 15. An empty Redis address, or a TTL under 1 second, is caught right at start.

## Step 16: service (1/3)

**Replace everything in** `internal/service/product.go`. Almost every part changes: the struct, the constructor, and the methods `Get`, `Update`, `Delete`. Delete its contents, copy part 1, then paste parts 2 and 3 below it, in order.

**Part 1 of 3:**

@@code step16/internal/service/product.go 1-31@@

**Code that may look unfamiliar:**

- `"encoding/json"`: Go's built-in package for turning a struct into JSON and back. Redis only stores text, so the product is stored as JSON.
- `"github.com/redis/go-redis/v9"`: the go-redis you just installed. In the code it is used under the name `redis`.
- `cache *redis.Client`: the Redis **client**, the connector to Redis. It is created in `main.go`, then given to the service.
- `cfg config.CacheConfig`: the cache settings from `config.yaml` (it holds `TTL`).
- `NewProductService(repo, cache, cfg)`: remember: dependency injection. Everything the service needs is given from outside.
- `fmt.Sprintf("product:%d", id)`: build text from a pattern. `%d` is replaced by a number, so `cacheKey(1)` produces `"product:1"`.

## Step 16: service (2/3)

**Part 2 of 3** (paste below part 1):

@@code step16/internal/service/product.go 33-61@@

**Code that may look unfamiliar:**

- `(model.Product, bool, error)`: `Get` now returns three values. The second value (`hit`) is `true` if the data came from Redis.
- `s.cache.Get(ctx, key).Bytes()`: fetch the key's contents from Redis as `[]byte` (a sequence of bytes, that is, its JSON text).
- `json.Unmarshal(b, &p)`: turn the JSON back into a `Product`. If that succeeds (`== nil`), return right away with `hit = true`.
- `errors.Is(err, redis.Nil)`: `redis.Nil` is not a real error, it means "the key doesn't exist yet". That is normal on a MISS.
- `else if !errors.Is(...)`: `!` means "not". Other errors (Redis down or slow) are only logged with `log.Printf`, then we still fetch from the database. **The cache must not take the API down with it.**
- `json.Marshal(p)`: turn the product into JSON.
- `s.cache.Set(ctx, key, b, s.cfg.TTL).Err()`: store that JSON in Redis with the TTL from the config. `.Err()` takes its error.
- `if b, err := ...; err == nil { ... }`: a short form. These `b` and `err` only exist inside the `if` braces.

## Step 16: service (3/3)

**Part 3 of 3** (paste below part 2, then save):

@@code step16/internal/service/product.go 63-93@@

**Code that may look unfamiliar:**

- `forget` starts with a lowercase letter: it is only used inside the `service` package. It deletes one product's cache key with `s.cache.Del`.
- `s.forget(ctx, id)` is called in `Update` and `Delete`, **after** the database was changed successfully. The next GET will be a MISS, then read the latest data.
- `Create` doesn't call `forget`, because a new product has never been in the cache.

## Step 16: handler

Open `internal/handler/product.go`, method `get`. The handler adds an `X-Cache` header holding `HIT` or `MISS`, so we can see where the data came from. Delete the red lines, write the green lines, then save:

@@diff step15/internal/handler/product.go step16/internal/handler/product.go@@

**Code that may look unfamiliar:**

- `p, hit, err := h.svc.Get(...)`: receive three values from the service, matching the new `Get`.
- `status := "MISS"` then `if hit { status = "HIT" }`: start with `MISS`, switch to `HIT` if the data came from Redis.
- `c.Header("X-Cache", status)`: add a header to the response. We made this header up ourselves, only to make it easy to see how the cache works.

## Step 16: main.go

Open `cmd/api/main.go`. There are two places to change: the `import` section, and the `main` function before the line `repo := ...`. The Redis client is created and then passed to the service. Write the green lines, delete the red lines, then save:

@@diff step15/cmd/api/main.go step16/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})`: create a Redis client with the address from the config. `&redis.Options{...}` is a pointer to a settings struct, and `Addr:` fills one of its fields.
- `rdb.Ping(context.Background()).Err()`: send `PING` to Redis at start, just like `redis-cli ping`. If Redis can't be reached, the server stops with `log.Fatalf`.
- `service.NewProductService(repo, rdb, cfg.Cache)`: the service now receives the repository, the Redis client, and the cache settings.

## Step 16: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the usual Gin lines, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** a real example when Redis isn't running:

```text
redis: 2026/12/30 14:46:42 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:46:42 redis: dial tcp 127.0.0.1:6379: connect: connection refused
exit status 1
```

The first line comes from go-redis itself (it already tried 5 times), the second from our `log.Fatalf("redis: %v", err)`. Start Redis (see the slide "check that Redis is running"), check it with `redis-cli ping`, then run the server again.

## Step 16: try it from Terminal 2 (1/4)

The `X-Cache` header is only visible when curl uses `-i`. **Terminal 2:**

```bash
curl -i localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

`X-Cache: MISS`: Kopi isn't in Redis yet, so it was fetched from the database, then stored in Redis. Run the same command once more:

```bash
curl -i localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

`X-Cache: HIT`: the body is exactly the same, but this time it was answered from Redis, without going to the database.

**If your result is different:** if the second request is still `MISS`, maybe more than 60 seconds passed since the first request (the TTL ran out). Run the two commands close together.

## Step 16: try it from Terminal 2 (2/4)

Look inside Redis directly with `redis-cli`. Still in **Terminal 2**, list all keys:

```bash
redis-cli KEYS '*'
```

**Expected result:**

```text
1) "product:1"
```

The contents of that key:

```bash
redis-cli GET product:1
```

**Expected result:**

```text
"{\"id\":1,\"name\":\"Kopi\",\"price\":20000,\"created_at\":\"2026-12-30T14:41:25.283112+07:00\",\"updated_at\":\"2026-12-30T14:41:25.283112+07:00\"}"
```

That is the product JSON the service stored. `redis-cli` shows it inside quotes, so every `"` inside it is written `\"`. Its remaining time:

```bash
redis-cli TTL product:1
```

**Expected result** (the number is 60 or a little below):

```text
(integer) 60
```

**Code that may look unfamiliar:**

- `KEYS '*'`: list all keys. `*` means "any name". The single quotes stop bash from turning `*` into a list of files. This command is slow with millions of keys, so it is only used for learning.
- `GET product:1`: fetch the contents of one key.
- `TTL product:1`: the remaining time in seconds. `(integer)` means the answer is a number.

## Step 16: try it from Terminal 2 (3/4)

Now prove the cache is deleted when a product changes. Read Susu Coklat first:

```bash
curl -i localhost:8080/products/3
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 138

{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:41:26.64327+07:00"}
```

Change its price to 23000:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu Coklat","price":23000}'
```

**Expected result:**

```text
{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"} [200]
```

Is the key still there?

```bash
redis-cli EXISTS product:3
```

**Expected result:**

```text
(integer) 0
```

`EXISTS` answers `1` if the key exists, `0` if it doesn't. The key `product:3` has been deleted by `forget`.

## Step 16: try it from Terminal 2 (4/4)

Still in **Terminal 2**, read Susu Coklat again:

```bash
curl -i localhost:8080/products/3
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"}
```

Run the same command once more:

```bash
curl -i localhost:8080/products/3
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:46:43 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:41:25.632123+07:00","updated_at":"2026-12-30T14:46:43.153593+07:00"}
```

After the PUT, a `MISS` again with the new price, then a `HIT`: the old key was deleted, so there's no stale data. Also look at the processing times in **Terminal 1**:

```text
[GIN] 2026/12/30 - 14:46:43 | 200 |   2.92ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:46:43 | 200 | 260.498µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:46:43 | 200 |   1.12ms |             ::1 | GET      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 |   3.33ms |             ::1 | PUT      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 | 822.126µs |             ::1 | GET      "/products/3"
[GIN] 2026/12/30 - 14:46:43 | 200 | 135.172µs |             ::1 | GET      "/products/3"
```

The HIT requests (the second and the last line) are much faster than the MISS ones, because they don't need the database. Your numbers may differ, but the pattern is the same.

## Step 16: a lighter load on the database

**Try it yourself:** the read-count experiment from step 15, now with the cache. The server must still be running in Terminal 1.

1. **Terminal 2:** empty Redis, so the first request is sure to be a MISS:

```bash
redis-cli FLUSHALL
```

**Expected result:**

```text
OK
```

2. Look at the current number of reads (the same command as in step 15):

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products'"
```

**Expected result** (your number will certainly differ, just note it):

```text
 total_reads 
-------------
         140
(1 row)
```

3. Send the same 100 requests as in step 15:

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

4. Wait about 10 seconds, then run the `psql` command from number 2 again.

**Expected result:**

```text
 total_reads 
-------------
         141
(1 row)
```

| Code | Increase after 100 GETs |
| --- | --- |
| step 15 (no cache) | 100 (36 became 136) |
| step 16 (with cache) | 1 (140 became 141) |

Only the first request (`MISS`) reads the database. The other 99 requests are answered by Redis.

**Code that may look unfamiliar:**

- `FLUSHALL`: delete **all** keys in Redis. Safe here because this Redis is only used for learning. Never use it on a production Redis.
- Remember: `for i in $(seq 100); do ...; done` repeats a command 100 times, and `-o /dev/null` throws the response body away.

## Step 16: data can go stale

The cache is deleted when a product is changed **through the API**. What if data is changed directly in the database, for example by an admin through psql? **Try it yourself** in Terminal 2, in order and quickly (within 60 seconds):

1. Read Kopi, so it is in the cache:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"} [200]
```

2. Change its price directly in the database, not through the API:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'UPDATE products SET price = 30000 WHERE id = 1;'
```

**Expected result:**

```text
UPDATE 1
```

3. Read it again through the API:

```bash
curl -i localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:47:05 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

The price in the database is already 30000, but the API still answers 20000 from the cache (`HIT`). This is **stale data**.

**Code that may look unfamiliar:**

- `UPDATE products SET price = 30000 WHERE id = 1`: change the `price` column to 30000, only in the row with id 1. `UPDATE 1` means one row changed.

## Step 16: data can go stale (continued)

4. Look at the key's remaining life:

```bash
redis-cli TTL product:1
```

**Expected result** (your number will certainly differ):

```text
(integer) 48
```

Wait that long (48 seconds in this example), then run `redis-cli TTL product:1` again until the result is:

```text
(integer) -2
```

`-2` means the key no longer exists: the TTL ran out and Redis deleted it automatically.

5. Read it again through the API (the same command as number 3):

```bash
curl -i localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:47:54 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":30000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

A `MISS`, and the price is finally 30000. Data from the cache can be stale for at most the TTL. This is the price we pay for speed. The rule: change data through the API. If data must always be exact, make the TTL smaller.

6. **Required:** set Kopi's price back to 20000, then delete its key, so your data matches the next slides:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'UPDATE products SET price = 20000 WHERE id = 1;'
```

**Expected result:**

```text
UPDATE 1
```

```bash
redis-cli DEL product:1
```

**Expected result:**

```text
(integer) 1
```

`DEL` deletes a key, and `(integer) 1` means one key was deleted. If your result is `(integer) 0`, the key was already gone. That is fine too.

## Step 16: if Redis is down

Just read this, no need to try it: we stopped Redis while the server was still running, then asked for Teh:

```bash
curl -i localhost:8080/products/2
```

**Expected result** (while Redis is down):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:47:56 GMT
Content-Length: 131

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:41:25.283112+07:00","updated_at":"2026-12-30T14:41:25.283112+07:00"}
```

The status is still `200`, and the data is correct. Terminal 1 logs:

```text
redis: 2026/12/30 14:47:55 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:47:55 cache get product:2: dial tcp 127.0.0.1:6379: connect: connection refused
redis: 2026/12/30 14:47:56 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:6379: connect: connection refused
2026/12/30 14:47:56 cache set product:2: dial tcp 127.0.0.1:6379: connect: connection refused
[GIN] 2026/12/30 - 14:47:56 | 200 | 805.15ms |             ::1 | GET      "/products/2"
```

- `cache get product:2: ... connection refused`: our `log.Printf` in `Get`. Redis can't be reached, so the service moves on to the database.
- `cache set product:2: ...`: storing into Redis fails too, and is only logged.
- The request still succeeds: the cache only speeds things up, it isn't required. The server doesn't stop either. (Only the `Ping` at start makes the server stop.)

## Step 16: but something is still missing

A Redis that is **down** is already safe: the connection is refused right away, then the API moves on to the database. What about a Redis that is **stuck**, meaning its process is still alive but doesn't answer? Just read this, no need to try it. We froze Redis with `kill -STOP` (like a Redis that hangs), then sent two GETs one at a time. The duration was measured with curl's `time_total`:

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}\n' localhost:8080/products/1
```

**Expected result** (while Redis is stuck):

```text
200 10.057739
```

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}\n' localhost:8080/products/2
```

**Expected result** (while Redis is stuck):

```text
200 10.049679
```

Terminal 1:

```text
2026/12/30 14:48:01 cache get product:1: i/o timeout
2026/12/30 14:48:06 cache set product:1: i/o timeout
[GIN] 2026/12/30 - 14:48:06 | 200 |   10.05s |             ::1 | GET      "/products/1"
2026/12/30 14:48:11 cache get product:2: i/o timeout
2026/12/30 14:48:16 cache set product:2: i/o timeout
[GIN] 2026/12/30 - 14:48:16 | 200 |   10.04s |             ::1 | GET      "/products/2"
```

The result is still 200, but every request waits **about 10 seconds**, even though the database is healthy. `%{time_total}` is the request's duration in seconds. `i/o timeout` means go-redis gave up waiting for an answer: it uses a long default time limit (a few seconds per command), and `Get` then `Set` each wait about 5 seconds. Our client gave up long before that.

In step 17 we give Redis a **short time limit**: if Redis doesn't answer quickly, use the database right away.

**Now our API can** serve product GETs from Redis, and keep running even when Redis is down.

## Step 17: Redis time limits

In this step you will give Redis short time limits, so a stuck Redis doesn't slow the API down with it.

**What it is for:** the cache only speeds things up. If Redis doesn't answer quickly, it is better to **give up fast** and read from the database than to make the client wait a long time like at the end of step 16.

**Remember: the data in our database.** After step 16 there are three products: 1 Kopi, 2 Teh, 3 Susu Coklat. The commands in the next steps use these ids. If you added or deleted other products, your ids may differ: look at your product list with `curl -s localhost:8080/products`, then use your own ids whenever a command uses an id.

**Problem:** our Redis client uses go-redis's long default time limits. A **stuck** Redis (the process is still alive, but doesn't answer) makes every request wait with it, about 10 seconds per request (the experiment in step 16).

| New term | Meaning |
| --- | --- |
| **timeout** (time limit) | the longest time to wait for something. Past it, the program stops waiting and treats it as a failure |
| **stuck** (*hang*) | the program is still alive, but doesn't answer at all. Different from **down**: when it is down, the connection is refused right away |

There are three time limits we set:

| Time limit | Meaning | Our value |
| --- | --- | --- |
| `dial_timeout` | the longest time to **open a connection** to Redis | `1s` (1 second) |
| `read_timeout` | the longest time to **wait for Redis's answer** to one command | `200ms` (0.2 seconds) |
| `write_timeout` | the longest time to **send** one command to Redis | `200ms` |

Normally Redis answers in less than 1 millisecond, so 200ms is already very generous.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `config.yaml`, add 3 lines in the `redis:` section (this slide, below). Save.
3. Open `internal/config/config.go`, change 2 places (the "config.go" slide). Save.
4. Open `cmd/api/main.go`, change 1 place (the "main.go" slide). Save.
5. Run the server and try it (the "run the server" slide and after).

Change `config.yaml`. The box below only has **After**, which means you just insert the green lines below the line `addr: "localhost:6379"`:

@@diff step16/config.yaml step17/config.yaml@@

**Code that may look unfamiliar:**

- `1s` and `200ms`: how a duration is written in the config. `s` = seconds, `ms` = milliseconds (1/1000 of a second). Viper turns them into a `time.Duration` in Go.
- Remember: in YAML, the space at the start of a line (2 spaces) shows that this key belongs to `redis:`. If the spaces are wrong, the value isn't read. Text after `#` is only a comment.

## Step 17: config.go

Open `internal/config/config.go`. There are two places to change. For each box: find the place using **Where**, delete the red lines, write the green lines. Save once both are done.

@@diff step16/internal/config/config.go step17/internal/config/config.go@@

**Code that may look unfamiliar:**

- `time.Duration`: Go's type for a length of time. The value `200ms` from `config.yaml` automatically becomes `200 * time.Millisecond`.
- Remember: `` `mapstructure:"dial_timeout"` `` is a **struct tag**, a label behind a field. Viper uses it to match the `DialTimeout` field with the `dial_timeout` key in `config.yaml`.
- The extra spaces in the line `Addr         string`: just automatic alignment (gofmt) so the columns line up. It means the same as `Addr string`.
- Remember: `check(condition, message)` from step 15: if the condition isn't met, the message is collected and the server refuses to start.
- `&&` means "and": all three time limits must be more than 0.

## Step 17: main.go

Open `cmd/api/main.go`. Find the place using **Where** (in the `main` function, the line that creates `rdb`). Delete the red line, write the green lines, then save:

@@diff step16/cmd/api/main.go step17/cmd/api/main.go@@

**Code that may look unfamiliar:**

- Remember: `redis.NewClient(&redis.Options{...})` creates the Redis client (the connection to Redis) from step 16. `&` hands the address of the `Options` struct to that function.
- The `redis.Options` struct is now written over several lines: one field per line. Every line ends with a comma, **including** the last one. If you forget the last comma, Go refuses with the error `syntax error: unexpected newline in composite literal; possibly missing comma or }`.
- `DialTimeout`, `ReadTimeout`, `WriteTimeout`: field names that belong to go-redis. We take their values from the config, for example `cfg.Redis.ReadTimeout`.
- `rdb.Ping(...)`: unchanged. At start, the server still checks that Redis can be reached.

The service doesn't change at all: it still logs the error and falls back to the database. The difference is that the error now arrives much sooner.

## Step 17: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

The same as step 16. Our change isn't visible here, but it will be when Redis gets stuck.

**If your result is different:**

| What appears | What it means | Fix |
| --- | --- | --- |
| `config: invalid config:` then `redis.dial_timeout, read_timeout, and write_timeout must be more than 0` | `Validate` found an empty (0) time limit. Usually the 3 lines in `config.yaml` weren't added, or their spaces are wrong so they aren't part of `redis:` | check `config.yaml` again, save, run again |
| `cfg.Redis.DialTimeout undefined (type config.RedisConfig has no field or method DialTimeout)` | `main.go` already uses the new fields, but the `RedisConfig` struct in `config.go` hasn't been changed (or saved) | change `config.go` as on the previous slide |
| `redis: dial tcp 127.0.0.1:6379: connect: connection refused`, then `exit status 1` | Redis isn't running. `redis-cli ping` also answers `Could not connect to Redis at 127.0.0.1:6379: Connection refused` | remember step 16: start Redis, then check with `redis-cli ping` (it must answer `PONG`) |

## Step 17: try a stuck Redis (1/2)

First, make sure the cache still works as usual. **Terminal 2 (for trying it):**

```bash
curl -si localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:24:53 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

Remember: `-i` shows the response headers, so `X-Cache` is visible. `-si` is `-s` and `-i` together. Send the same command once more:

```bash
curl -si localhost:8080/products/1
```

**Expected result:** the same, except the line `X-Cache: HIT`. If your first request was already a `HIT`, that is fine too: product 1 was still stored in Redis from an earlier test.

**If your result is different:** if there is no output at all, the server in Terminal 1 isn't running or has stopped. Check Terminal 1: its last line must be `[GIN-debug] Listening and serving HTTP on :8080`.

## Step 17: try a stuck Redis (2/2)

Now we make Redis **stuck** for 5 seconds, then send two GETs right away. Copy the whole box below into **Terminal 2** at once (all three lines must run within 5 seconds):

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' localhost:8080/products/2
```

- `redis-cli CLIENT PAUSE 5000 ALL`: a Redis command that makes Redis stop answering every client for 5000 milliseconds (5 seconds). The process stays alive, exactly like a stuck Redis. After 5 seconds, Redis is back to normal by itself.
- `-o /dev/null`: throw the response body away, we only need the numbers.
- `-w '%{http_code} %{time_total}s\n'`: print the status, then how long the request took in seconds.

**Expected result** (your seconds may differ; what matters is that they are under 1 second):

```text
OK
200 0.655839s
200 0.458382s
```

New lines appear in **Terminal 1**:

```text
2026/12/30 14:24:54 cache get product:1: i/o timeout
2026/12/30 14:24:54 cache set product:1: i/o timeout
[GIN] 2026/12/30 - 14:24:54 | 200 | 655.45ms |             ::1 | GET      "/products/1"
2026/12/30 14:24:54 cache get product:2: i/o timeout
2026/12/30 14:24:54 cache set product:2: i/o timeout
[GIN] 2026/12/30 - 14:24:54 | 200 | 457.96ms |             ::1 | GET      "/products/2"
```

How to read the results:

- The status is still `200`: the data was read from the database.
- `i/o timeout` means "the time limit ran out". Each Redis command (`get`, then `set`) gives up after about 0.2 to 0.3 seconds, so one request finishes in 0.4 to 0.7 seconds.
- For comparison, the step 16 code waited **5.079683 seconds** in the same test: the request was held until Redis woke up again. (Here Redis is stuck for only 5 seconds. If Redis stays stuck longer, the step 16 code waits about 10 seconds per request, as in step 16.)

**If your result is different:** if you get `0.00...s` and no `i/o timeout` in Terminal 1, curl probably ran after the 5 seconds were over (for example because the lines were typed one by one). Copy all three lines at once, then try again.

## Step 17: but something is still missing (1/2)

**Try it yourself** in Terminal 2. Empty Redis first, then ask for three products:

```bash
redis-cli FLUSHALL
```

**Expected result:**

```text
OK
```

`FLUSHALL` deletes **every** key in your Redis. That is safe here, because this Redis is only used for learning. Never run it on a production Redis.

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/3
```

**Expected result:**

```text
200
200
200
```

Then look at the remaining lifetime (TTL) of the three keys:

```bash
redis-cli TTL product:1
redis-cli TTL product:2
redis-cli TTL product:3
```

**Expected result** (`59` is fine if you were a bit slow):

```text
(integer) 60
(integer) 60
(integer) 60
```

`(integer)` is just how `redis-cli` marks that the answer is a number.

The first gap: all keys were made at the same time with **exactly the same** TTL, so they also all disappear in the same second. At that moment every request moves to the database at once.

## Step 17: but something is still missing (2/2)

The second gap is the key name. Redis is often shared by several apps. **Try it yourself:** pretend another app also uses the key `product:1`, then ask our API for product 1. In Terminal 2:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
```

**Expected result:**

```text
OK
```

```bash
curl -si localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:24:59 GMT
Content-Length: 40

{"id":0,"name":"Laptop","price":9000000}
```

Our shop API now sells a Laptop with `id` 0! The name `product:1` is too generic. The same problem happens if the `Product` struct changes one day: old cache entries (the old shape) are still read as if they had the new shape.

Clean up the fake key again:

```bash
redis-cli DEL product:1
```

**Expected result:**

```text
(integer) 1
```

`1` means one key was deleted.

In step 18 the key gets a **prefix and a version** (`toko:product:v1:1`), and the TTL gets a bit of randomness.

**Now our API can** stay fast even when Redis is stuck, because Redis is abandoned after about 200ms.

## Step 18: safer key names and TTLs

In this step you will improve two small things in the cache: the key name, and the TTL.

**What it is for:** a key that clearly shows its owner doesn't collide with other apps, and a slightly random TTL keeps keys from disappearing all at once.

**Problem:** at the end of step 17, our `product:1` key was overwritten by another app, and every key had a TTL of exactly 60 seconds.

The three fixes:

| Fix | Example | What it is for |
| --- | --- | --- |
| an app-name **prefix** | `toko:` | the shop's keys don't collide with other apps on the same Redis |
| a **version** of the data shape | `v1` | if the `Product` struct changes, just bump it to `v2`. Old keys are no longer read, and disappear by themselves when their TTL runs out |
| **jitter** (a small random extra) on the TTL | 60 to 66 seconds | keys made at the same time don't disappear in the same second |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `internal/service/product.go`. There are three places to change (this slide and the next one). For each box: find the place using **Where**, delete the red lines, write the green lines.
3. Save the file, then run the server and try it.

This is the only file that changes in step 18. The first place, the `import` section (insert the two green lines):

@@diff step17/internal/service/product.go step18/internal/service/product.go hunks=1@@

**Code that may look unfamiliar:**

- `"math/rand/v2"`: Go's built-in package for random numbers. `v2` is its newer version. In the code, this package is called `rand`.
- `"time"`: the built-in package for time. We need the `time.Duration` type on the next slide.
- The imports are in alphabetical order. If your editor sorts them automatically when saving, that's fine.

## Step 18: cacheKey and ttl

The second and third places, still in `internal/service/product.go`. Save the file once both are done.

@@diff step17/internal/service/product.go step18/internal/service/product.go hunks=2-3@@

**Code that may look unfamiliar:**

- Remember: `fmt.Sprintf("toko:product:v1:%d", id)` builds a text. `%d` is replaced by the number `id`, so `cacheKey(1)` now gives `"toko:product:v1:1"`.
- `func (s *ProductService) ttl() time.Duration`: remember: a method that belongs to `ProductService`. This method takes no parameters and returns one `time.Duration` (a length of time).
- `s.cfg.TTL/10`: a tenth of the TTL. With a TTL of 60 seconds, that is 6 seconds.
- `rand.N(n)`: a random number from 0 up to (but not including) `n`. Here `n` is a length of time, so the result is a length of time too: between 0 and 6 seconds. The final TTL is between 60 and 66 seconds.
- `s.cache.Set(ctx, key, b, s.ttl())`: every time a product is stored, `ttl()` is called again, so every key gets its own random number.

## Step 18: run and try it (1/2)

**Terminal 1 (server):** run it again:

```bash
go run ./cmd/api
```

**Expected result:** the same as step 17: five route lines, then `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (for trying it):** empty Redis, then ask for three products:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/2
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/3
```

**Expected result:**

```text
OK
200
200
200
```

Show every key that starts with `toko:`:

```bash
redis-cli --scan --pattern 'toko:*'
```

**Expected result** (the order may differ):

```text
"toko:product:v1:2"
"toko:product:v1:3"
"toko:product:v1:1"
```

`--scan --pattern 'toko:*'` means "show every key whose name starts with `toko:`". The `*` means "anything".

## Step 18: run and try it (2/2)

Look at the TTL of the three keys:

```bash
redis-cli TTL toko:product:v1:1
redis-cli TTL toko:product:v1:2
redis-cli TTL toko:product:v1:3
```

**Expected result** (your numbers will differ, because they are random):

```text
(integer) 64
(integer) 61
(integer) 60
```

What matters: the numbers are between 60 and 66, and not all the same. Repeat the "other app" test from step 17:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -si localhost:8080/products/1
```

**Expected result:**

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:25:20 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

How to read the results:

- The "other app's" `product:1` no longer gets in the way. The API still answers Kopi (`HIT`) from its own key, `toko:product:v1:1`.
- Clean up that fake key with `redis-cli DEL product:1` (it answers `(integer) 1`).

**If your result is different:** if `--scan` shows nothing, the running server is still the old code (its keys are still called `product:1` and so on, without `toko:`). Save `product.go`, then restart the server in Terminal 1 (Ctrl+C, then `go run ./cmd/api`).

## Step 18: but something is still missing

What about a product that **doesn't exist**? **Try it yourself** in Terminal 2:

```bash
curl -si localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:25:20 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

There is no `X-Cache` header at all. Send the same command once more: the result is exactly the same. Now look at **Terminal 1**. Every GET added three lines like these (the file path before `internal` is shortened to `...`):

```text

2026/12/30 14:25:32 .../internal/repository/gorm.go:36 record not found
[0.394ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:25:32 | 404 | 648.707µs |             ::1 | GET      "/products/999"
```

GORM writes the `record not found` and `SELECT ...` lines every time it asks the database and finds nothing. Two GETs, two queries to the database. Check Redis too:

```bash
redis-cli EXISTS toko:product:v1:999
```

**Expected result:**

```text
(integer) 0
```

`0` means that key doesn't exist. Only products that **exist** are stored in the cache.

Just read this, no need to try it: we also counted how many times the `products` table was read (from PostgreSQL's statistics) before and after 100 `GET /products/999` requests:

| Reads before | After 100 GETs | Increase |
| --- | --- | --- |
| 17 | 117 | 100 |

100 requests, 100 trips to the database. A prankster (or a buggy program) can keep asking for ids that don't exist, and every one of those requests hits the database directly.

In step 19 we also remember "this product doesn't exist", just for a short while.

**Now our API can** share Redis with other apps without collisions, and its keys don't all disappear at once.

## Step 19: remembering products that don't exist

In this step you will store a "this product doesn't exist" marker in Redis, just for a short while.

**What it is for:** requests for ids that don't exist are answered from Redis too, so they can't be used to flood the database.

**Problem:** at the end of step 18, every `GET /products/999` always asks the database: 100 requests, 100 queries.

| New term | Meaning |
| --- | --- |
| **negative caching** | storing the answer "doesn't exist" in the cache, not only data that exists |

How it works:

1. If the database answers "doesn't exist", store the value `-` under that product's key.
2. Its TTL is **short** (10 seconds): if the product was just created, we don't want to answer 404 for too long.
3. When a new product is created, its key is deleted, so the "doesn't exist" marker goes away immediately.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. `config.yaml`: add 1 line (this slide).
3. `internal/config/config.go`: change 2 places (this slide).
4. `internal/service/product.go`: change 4 places (the three "service" slides).
5. `internal/handler/product.go`: change 1 place (the "handler" slide).
6. Save every file, then run the server and try it.

Open `config.yaml`, insert the green line in the `cache:` section, then save:

@@diff step18/config.yaml step19/config.yaml@@

Open `internal/config/config.go`. Two places: delete the red line, write the green lines, then save:

@@diff step18/internal/config/config.go step19/internal/config/config.go@@

**Code that may look unfamiliar:**

- `negative_ttl: 10s`: how long the "doesn't exist" marker is kept, 10 seconds.
- `NegativeTTL time.Duration`: a new field for that value. Remember: the tag `mapstructure:"negative_ttl"` matches it with the key in `config.yaml`.
- `check(c.Cache.NegativeTTL > 0, ...)`: the server refuses to start if the value is 0, for example because the line in `config.yaml` was forgotten.

## Step 19: service (1/3)

Open `internal/service/product.go`. There are four places to change, on this slide and the next two. Save once they are all done.

The first and second places: a new constant `notFound`, and a check for that marker on a HIT.

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=1-2@@

**Code that may look unfamiliar:**

- `const notFound = "-"`: a **constant**, a fixed value that can't be changed. It holds the `-` marker meaning "this product doesn't exist". It is written once here, so it can't be mistyped somewhere else.
- `string(b) == notFound`: `b` holds the bytes from Redis. `string(b)` turns them into text, which is then compared with `"-"`.
- `return model.Product{}, true, model.ErrNotFound`: remember: `Get` returns three values: the product, `hit`, and an error. The product is empty, `hit` is `true` (the answer came from Redis), and the error is "not found".

## Step 19: service (2/3)

The third place, at the bottom of `Get`. Storing into Redis now happens in two places, so it moves into a new small method, `save`:

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=3@@

**Code that may look unfamiliar:**

- Remember: `errors.Is(err, model.ErrNotFound)` asks "does this error mean the product doesn't exist?".
- `s.save(ctx, key, notFound, s.cfg.NegativeTTL)`: store the `-` marker with the short TTL (10 seconds), then still return the error. The handler answers 404 as usual.
- The `if err != nil { return ... }` after it: other errors (for example the database being down) are **not** stored in the cache.
- `func (s *ProductService) save(ctx, key string, value any, ttl time.Duration)`: a new method. `any` means "any value": here it can be the text `"-"` or the product JSON (`b`).
- `s.cache.Set(...).Err()`: remember: store into Redis, then take its error. If it fails, logging it with `log.Printf` is enough, because the cache only speeds things up.

## Step 19: service (3/3)

The fourth place, in the `Create` method. Insert one green line, then save `product.go`:

@@diff step18/internal/service/product.go step19/internal/service/product.go hunks=4@@

**Code that may look unfamiliar:**

- `s.forget(ctx, p.ID)`: remember: `forget` deletes one product's cache key (step 16). `p.ID` is the id the database just gave it.

Without this line, a new product with id 4 could still be answered with 404 for 10 seconds, if id 4 had been looked up before the product was created.

## Step 19: handler

Open `internal/handler/product.go`, find the `get` method using **Where**. The `X-Cache` header is now set **before** the error check, so a 404 also tells us whether it came from Redis. Delete the five red lines, write the five green lines above `if err != nil {`, then save:

@@diff step18/internal/handler/product.go step19/internal/handler/product.go@@

**Code that may look unfamiliar:**

- The lines are exactly the same, they just move. The header must be set before `failErr` writes the 404 response, because headers can't be added after the response has been sent.
- Remember: `c.Header("X-Cache", status)` adds a header to the response.

## Step 19: run and try it (1/3)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 18: five route lines, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** a real example of what happens if the `negative_ttl` line was not added to `config.yaml` (or its spaces are wrong):

```text
2026/12/30 14:32:54 config: invalid config:
cache.negative_ttl must be more than 0 (got 0s)
exit status 1
```

`Validate` from step 15 rejects the value 0. Add the line under `ttl: 60s` (with 2 spaces in front, lined up with `ttl`), save, then run it again.

**Terminal 2 (for trying it):** empty Redis, then ask for product 999:

```bash
redis-cli FLUSHALL
curl -si localhost:8080/products/999
```

**Expected result:**

```text
OK
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Now the 404 answer also carries the `X-Cache: MISS` header. Send it again, right away (within 10 seconds):

```bash
curl -si localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

`X-Cache: HIT`: the second 404 answer came from Redis. (If you waited more than 10 seconds, the marker is already gone and the result is `MISS` again. That is also correct.)

## Step 19: run and try it (2/3)

Look at **Terminal 1**. The two GETs above produced:

```text

2026/12/30 14:38:11 .../internal/repository/gorm.go:36 record not found
[1.457ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:38:11 | 404 |    7.9ms |             ::1 | GET      "/products/999"
[GIN] 2026/12/30 - 14:38:11 | 404 | 233.147µs |             ::1 | GET      "/products/999"
```

There is only **one** `record not found` line (one query to the database), then two `[GIN]` lines. In step 18, every GET had its own `record not found` line.

Look at the key in Redis (Terminal 2):

```bash
redis-cli GET toko:product:v1:999
redis-cli TTL toko:product:v1:999
```

**Expected result** (the TTL may be smaller than 10, because time keeps running):

```text
"-"
(integer) 10
```

**If your result is different:** if you get `(nil)` and `(integer) -2`, the marker is already gone because more than 10 seconds have passed (`-2` means the key doesn't exist). Send `curl -si localhost:8080/products/999` again, then quickly run both commands.

Its value is `-` (the "doesn't exist" marker), with a TTL of 10 seconds.

Just read this, no need to try it: the table read count for 100 `GET /products/999` requests, with the step 18 code and the step 19 code (Redis emptied first):

| Code | Reads before | After 100 GETs | Increase |
| --- | --- | --- | --- |
| step 18 | 17 | 117 | 100 |
| step 19 | 226 | 227 | 1 |

From 100 down to 1: only the first request asks the database.

## Step 19: run and try it (3/3)

Now a product that doesn't exist yet, and then gets created. Our last product is id 3, so the next product gets id 4. In Terminal 2, ask for product 4 first (it doesn't exist yet):

```bash
curl -si localhost:8080/products/4
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

Now Redis holds the `-` marker for id 4. Create the product (within 10 seconds):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Roti","price":12000}'
```

**Expected result:**

```text
{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"} [201]
```

Then ask for product 4 again:

```bash
curl -si localhost:8080/products/4
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
Date: Wed, 30 Dec 2026 07:38:11 GMT
Content-Length: 132

{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"}
```

`200` with `MISS`, not `404` with `HIT`. `Create` already deleted the `-` marker, so the new product is visible right away.

**If your result is different:**

- If the POST answers with an id other than 4, that's fine: the database picks the id, and it can be bigger if you added other products before. Use that id in the GET command.
- If the last GET is still `404` with `X-Cache: HIT`, the line `s.forget(ctx, p.ID)` in `Create` is missing or the server was not restarted.

## Step 19: but something is still missing

One more situation: the cache is **empty**, then many requests for the same product arrive **at the same time**. For example, right after a popular product's key disappeared because its TTL ran out.

Just read this, no need to try it (the experiment needs 100 requests that truly arrive at the same time). What we did:

1. Redis was emptied, so every request will MISS.
2. The `products` table was locked for 3 seconds from psql, like a busy database. While it is locked, queries on that table must wait.
3. 100 `GET /products/1` requests were sent at the same time.

| What was measured | Result |
| --- | --- |
| status of the 100 requests | 100 times `200` |
| `SLOW SQL` lines in the Terminal 1 log | 100 |

GORM writes a `SLOW SQL` line for a query that takes longer than 200ms. One of them:

```text
2026/12/30 14:38:48 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2443.401ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

100 requests, **100 identical queries** to the database, each waiting about 2.4 seconds. They all MISS at the same moment, so they all go to the database before any of them has had time to fill Redis.

| New term | Meaning |
| --- | --- |
| **cache stampede** | many requests MISS on the same key at the same time, and they all rush to the database. Like a herd running together toward one door |

The full explanation is in [Caching Concepts: Stampede, Penetration & Avalanche](#caching--masalah-klasik).

In step 20, simultaneous requests for the same key are merged into **one** query.

**Now our API can** answer ids that don't exist from Redis, without putting constant load on the database.

## Step 20: singleflight

In this step you will merge many simultaneous MISSes for the same product into one query.

**What it is for:** when a popular product's key disappears, the database is asked only **once**. Other requests that arrive at the same time wait for the result of that query.

**Problem:** at the end of step 19, 100 simultaneous requests for product 1 produced 100 identical queries.

The tool is called **singleflight**, from the package `golang.org/x/sync` (an official package from the Go team, outside the standard library).

| Without singleflight | With singleflight |
| --- | --- |
| 100 simultaneous MISSes = 100 queries | 100 simultaneous MISSes = 1 query, the other 99 requests wait for its result |

Imagine 100 people asking a cashier the price of the same item. The cashier checks the warehouse once, then tells the answer to everyone who is waiting.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: add the package to the project. The number after `@` is the version used when these slides were tested, so your result matches:

```bash
go get golang.org/x/sync@v0.25.0
```

**Expected result:** usually no output. If Go needs to download it first, a line starting with `go: downloading` appears. That is also correct.

3. Open `internal/service/product.go` and change 3 places (this slide and the next one). Save.
4. Terminal 2: tidy up `go.mod` (the command is on the "tidy go.mod" slide).
5. Run the server and try it.

The first and second places: import singleflight, then a new field in the `ProductService` struct.

@@diff step19/internal/service/product.go step20/internal/service/product.go hunks=1-2@@

**Code that may look unfamiliar:**

- `"golang.org/x/sync/singleflight"`: imports the `singleflight` package we just added with `go get`.
- `group singleflight.Group`: a new field in the service. A `singleflight.Group` is ready to use without filling anything in, so `NewProductService` doesn't need to change.

## Step 20: service

The third place, in the `Get` method. The MISS part (from `p, err := s.repo.Get(ctx, id)` to the end of `Get`) is replaced. Its contents move into a new method `load` below it. Delete the red lines, write the green lines, then save:

@@diff step19/internal/service/product.go step20/internal/service/product.go hunks=3@@

**Code that may look unfamiliar:**

- `s.group.DoChan(key, func() (any, error) { ... })`: if nobody is fetching this `key` yet, the function inside the curly braces runs. If someone already is, this request does **not** run it again, but waits for the same result.
- `func() (any, error) { ... }`: a **function without a name** (closure) written right in place. It may use the variables around it (`ctx`, `key`, `id`).
- `context.WithoutCancel(ctx)`: a new context that is **not canceled** when the first request is canceled. The other waiting requests still get the result.
- `ch`: a **channel**, a pipe for sending values between parts of a program that run at the same time. The query result is sent through it.
- `select { case ...: case ...: }`: waits on several channels at once, then runs the `case` that is ready **first**.
- `res := <-ch`: takes one value out of the channel `ch` (the `<-` sign). `res.Err` holds the error, `res.Val` holds the result.
- `res.Val.(model.Product)`: a **type assertion**. `res.Val` has type `any` (anything), so we tell Go "this is definitely a `model.Product`".
- `<-ctx.Done()`: this channel fires if this request itself is canceled, for example when the client closes the connection. Then `ctx.Err()` returns the reason.
- `load`: the old MISS code, moved as it is. The only difference is the return values: no `hit`, because the result of `load` is always a MISS.

Full explanation: [Go Basics: Goroutines & Channels](#dasar-go--goroutine-channel) and [Go Basics: Context](#dasar-go--context).

## Step 20: tidy go.mod and run

After `product.go` is saved, run this in **Terminal 2**:

```bash
go mod tidy
```

**Expected result:** no output. `go mod tidy` tidies `go.mod` to match the imports the code really uses. Check the result:

```bash
grep -n 'golang.org/x/sync' go.mod
```

**Expected result:**

```text
11:	golang.org/x/sync v0.25.0
```

There is no `// indirect` after it: the package is now used directly by our code. (The line number `11` may differ.)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 19: five route lines, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** a real example of what happens if the singleflight import line was skipped:

```text
# toko/internal/service
internal/service/product.go:25:8: undefined: singleflight
```

Add `"golang.org/x/sync/singleflight"` to the `import` section (the first place on the previous slide), save, then run it again.

**Terminal 2:** make sure the cache still works:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -si localhost:8080/products/1
```

**Expected result:**

```text
OK
200
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Date: Wed, 30 Dec 2026 07:38:55 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

The first request (MISS) now goes through singleflight and `load`, then fills Redis. The second request is a `HIT`.

## Step 20: an experiment with 100 simultaneous requests

Just read this, no need to try it. The same experiment as at the end of step 19: Redis emptied, the `products` table locked for 3 seconds, then 100 `GET /products/1` requests sent at the same time.

| Code | Status of the 100 requests | `SLOW SQL` lines in the log |
| --- | --- | --- |
| step 19 | 100 times `200` | 100 |
| step 20 | 100 times `200` | 1 |

The only `SLOW SQL` line in step 20:

```text
2026/12/30 14:38:58 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2526.791ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

Look at the last column of the table: from 100 down to **1**. Every request still gets its product (100 times `200`), but the database is asked only once. That query waited about 2.5 seconds for the table lock (`2526.791ms`), and the other 99 requests waited for its result together.

Because `load` runs once for all waiting requests, the `-` marker (negative caching from step 19) is also stored only once.

## Step 20: but something is still missing

Our cache is complete. The next shortcoming is in the **log**. **Try it yourself** in Terminal 2: empty Redis, then send three GETs for product 1 and two GETs for product 999:

```bash
redis-cli FLUSHALL
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/999
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/999
```

**Expected result:**

```text
OK
200
200
200
404
404
```

Then look at **Terminal 1**:

```text
[GIN] 2026/12/30 - 14:38:58 | 200 |   1.24ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:38:58 | 200 | 148.833µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/30 - 14:38:58 | 200 | 149.207µs |             ::1 | GET      "/products/1"

2026/12/30 14:38:58 .../internal/repository/gorm.go:36 record not found
[0.386ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 999 ORDER BY "products"."id" LIMIT 1
[GIN] 2026/12/30 - 14:38:58 | 404 | 719.562µs |             ::1 | GET      "/products/999"
[GIN] 2026/12/30 - 14:38:58 | 404 | 121.969µs |             ::1 | GET      "/products/999"
```

Look at the duration column (the fourth value from the left): the MISS request takes about 1ms, the HIT requests far below 1ms (`µs` = microseconds, a thousandth of a millisecond).

These `[GIN]` lines are written by the `Logger` middleware that `gin.Default()` attaches. Their shape is fixed: we can't add information (for example a request ID) or change the format. For that we need to understand **middleware**.

In step 21 we write our own logger middleware.

**Now our API can** serve many simultaneous requests for the same product with just one query.

## Step 21: our first middleware

In this step you will write your first middleware: your own logger.

A **middleware** is code that runs for every request, before and after the handler. Like a security guard at a restaurant door: every guest passes the guard before meeting the waiter, and passes again when leaving.

**What it is for:** middleware puts code that is the same for **every** request in one place. For example writing a log, giving the request an ID, or rejecting the request. Handlers don't need to know anything about it.

**Problem:** until now `gin.Default()` attached two built-in middleware for us: `Logger` (the `[GIN]` lines in Terminal 1) and `Recovery` (catches panics). We used them without knowing how they work, and we can't control what the log contains.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: create a new folder for middleware:

```bash
mkdir -p internal/middleware
```

**Expected result:** no output.

3. **Create a new file** `internal/middleware/logger.go`, copy all of the code below, then save.
4. Change `cmd/api/main.go` (the "attaching the middleware" slide).
5. Run the server and try it.

In this step we write the simplest possible **logger of our own**, with plain `log.Printf`:

@@code step21/internal/middleware/logger.go@@

**Code that may look unfamiliar:**

- `package middleware`: this file belongs to the new `middleware` package. Remember: the package name is the same as its folder name.
- `func Logger() gin.HandlerFunc`: a function that **returns another function**. `gin.HandlerFunc` is Gin's type for `func(c *gin.Context)`, the same shape as a handler.
- `return func(c *gin.Context) { ... }`: a function without a name (closure) that runs for every request. `Logger()` itself is called only once, when the server starts.
- `start := time.Now()`: note the current time.
- `c.Next()`: run the next middleware and the handler, then come back here after they are all done.
- `log.Printf("%s %s -> %d (%v)", ...)`: write one log line. `%s` is replaced by text, `%d` by a number, `%v` by any value (here the duration).
- `c.Request.Method` and `c.Request.URL.Path`: the request method (`GET`, `POST`, ...) and address, for example `/products/99`.
- `c.Writer.Status()`: the response status the handler has written. `time.Since(start)`: how long since `start`.

Comments 1, 2, 3 in the code show the order in which it runs. The next slide explains it.

## Step 21: how `c.Next()` works

A middleware is a `func(c *gin.Context)`, just like a handler. The difference is `c.Next()`:

| Part | When it runs | Example in `Logger` |
| --- | --- | --- |
| code **before** `c.Next()` | when the request comes in | note the start time |
| `c.Next()` | runs the next middleware and the handler | the product handler does its work |
| code **after** `c.Next()` | when the handler is done | the status and duration are known |

That is why `c.Writer.Status()` (the response status) is only useful **after** `c.Next()`. Before the handler runs, there is no status yet. `time.Since(start)` measures the duration from the start time.

```anim
{
  "title": "Logger: before and after c.Next()",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "log", "label": "Logger"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "log", "label": "request"},
    {"from": "log", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "log", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "log"], "edges": ["client>log"], "token": {"edge": "client>log", "label": "request"}, "text": "The request comes in; the code before `c.Next()` notes the start time."},
    {"nodes": ["log"], "edges": ["log>h"], "token": {"edge": "log>h", "label": "request"}, "text": "`c.Next()` runs the next middleware and the handler."},
    {"nodes": ["h"], "text": "The product handler does its work; Logger waits at `c.Next()`."},
    {"nodes": ["log"], "edges": ["h>log"], "token": {"edge": "h>log", "label": "done"}, "text": "The handler finishes, then the code after `c.Next()` runs."},
    {"nodes": ["log"], "text": "The status and duration are known now: `c.Writer.Status()` and `time.Since(start)`."}
  ]
}
```

## Step 21: attaching the middleware

Open `cmd/api/main.go`. Two places change: add the `middleware` import, then replace `gin.Default()` with `gin.New()` (an empty router) and attach our own middleware with `r.Use`. Delete the red lines, write the green lines, then save:

@@diff step20/cmd/api/main.go step21/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `"toko/internal/middleware"`: imports the package we just created.
- `gin.New()`: an empty router, without built-in middleware.
- `r.Use(middleware.Logger(), gin.Recovery())`: attaches two middleware to **every** route. `middleware.Logger()` is called (it has parentheses), because it returns the middleware function. `gin.Recovery()` is Gin's built-in panic catcher, which we now attach ourselves.

| Way | Middleware attached |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | none, we attach them ourselves |

- The order in `r.Use` matters: the one attached first sits on the **outside**, like the layers of an onion. `Logger` is outside `Recovery`, so a request that panics is still logged (with status 500).
- `r.Use` must also be called **before** the routes are registered (`h.Register(r)`).

## Step 21: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:**

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (3 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (3 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (3 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (3 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

Compare with before: the first warning, `Creating an Engine instance with the Logger and Recovery middleware already attached`, is gone, because we no longer use `gin.Default()`. `(3 handlers)` means every route goes through 3 functions: `Logger`, `Recovery`, then its handler.

**If your result is different:**

| What appears | What it means |
| --- | --- |
| `cmd/api/main.go:60:8: undefined: middleware` | the import line `"toko/internal/middleware"` hasn't been added |
| `package toko/internal/middleware is not in std (...)` | Go can't find the `internal/middleware` folder. Check the folder name, and make sure `logger.go` is inside it |

## Step 21: run and try it

**Terminal 2 (for trying it):** send four requests, one at a time:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
```

**Expected result** (the product list, now with Roti):

```text
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:23:47.211985+07:00","updated_at":"2026-12-30T14:23:47.211985+07:00"},{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"},{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-30T14:38:11.817635+07:00","updated_at":"2026-12-30T14:38:11.817635+07:00"}] [200]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":""}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"required"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
404 page not found [404]
```

Now look at **Terminal 1**. The old `[GIN]` lines are gone. Instead there are lines from our logger (the GORM `record not found` line for product 99 shows up too):

```text
2026/12/30 14:40:01 GET /products -> 200 (1.462554ms)

2026/12/30 14:40:01 .../internal/repository/gorm.go:36 record not found
[0.865ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 99 ORDER BY "products"."id" LIMIT 1
2026/12/30 14:40:01 GET /products/99 -> 404 (1.562497ms)
2026/12/30 14:40:01 POST /products -> 400 (70.345µs)
2026/12/30 14:40:01 GET /nope -> 404 (501ns)
```

- Each line holds the method, the path, the status after the `->` sign, and the duration in parentheses. This is the format we wrote in `log.Printf`.
- `GET /nope` is logged too, even though the route doesn't exist. Middleware attached with `r.Use` (global middleware) also runs for 404 requests.

The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 21: but something is still missing

**Try it yourself:** two different clients, Budi and Ani, both ask for a product that doesn't exist. `-A budi` changes the app name curl sends, pretending this request comes from Budi's app. In Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -A budi localhost:8080/products/98
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -A ani localhost:8080/products/98
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

In **Terminal 1** you see:

```text

2026/12/30 14:40:01 .../internal/repository/gorm.go:36 record not found
[0.696ms] [rows:0] SELECT * FROM "products" WHERE "products"."id" = 98 ORDER BY "products"."id" LIMIT 1
2026/12/30 14:40:01 GET /products/98 -> 404 (2.029626ms)
2026/12/30 14:40:01 GET /products/98 -> 404 (111.507µs)
```

(The second request has no GORM line, because the "doesn't exist" marker has been in Redis since step 19.)

If Ani reports "I just got a 404", which line is hers? **You can't tell.** The two `GET /products/98` lines are identical, except for the duration. Free-text logs like this are also hard for programs to search and process.

In step 22 every request gets an **ID** that is also sent to the client, and the log is written with `slog`.

**Now our API can** run our own code before and after every handler.

## Step 22: request ID

In this step you will give every request a unique number, and write a tidy log.

**What it is for:** when a client reports "I just got an error", we can find that request's log line right away.

**Problem:** the step 21 log is just plain text. With thousands of requests per minute, we can't tell which log line belongs to whom.

There are two fixes:

1. **Request ID:** every request gets a unique ID, like a queue number. The ID is sent to the client in the `X-Request-ID` header and written in the log.
2. **Structured logging** with `log/slog` (built into Go): every value has a name (`status=404`), so it is easy to search and for programs to read.

| New term | Meaning |
| --- | --- |
| **structured log** | a log where every value is named, for example `status=404 path=/products/99`, instead of a free sentence |
| **log level** | how important a log line is: `INFO` (normal), `WARN` (needs attention), `ERROR` (something is broken) |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. **Create a new file** `internal/middleware/requestid.go` (this slide). Save.
3. **Replace everything in** `internal/middleware/logger.go` (the next slide). Save.
4. Change `cmd/api/main.go` (the "main.go" slide). Save.
5. Run the server and try it.

**Create a new file** `internal/middleware/requestid.go` and copy all of this code:

@@code step22/internal/middleware/requestid.go@@

**Code that may look unfamiliar:**

- `c.GetHeader("X-Request-ID")`: reads the `X-Request-ID` header from the request. The result is `""` (empty text) if the client didn't send it.
- `id == "" || len(id) > 64`: `||` means "or". A new ID is created if the client sent no ID, **or** its ID is longer than 64 characters (an ID from the client isn't trusted blindly).
- `make([]byte, 8)`: creates a slice of 8 empty bytes.
- `rand.Read(b)`: fills `b` with random bytes. `rand` here comes from `crypto/rand`, a safe source of randomness.
- `hex.EncodeToString(b)`: turns those 8 bytes into 16 hex letters/digits, for example `dce2b3bbe55aa481`.
- `c.Set("request_id", id)`: stores the ID in this request's Gin context, so other middleware can read it with `c.GetString("request_id")`.
- `c.Header("X-Request-ID", id)`: sets the header on the response. It is set **before** `c.Next()`: once the handler writes the body, the headers have been sent and can't be added anymore.

## Step 22: a logger with slog

**Replace everything in** `internal/middleware/logger.go` with this code (delete all of its contents first), then save:

@@code step22/internal/middleware/logger.go@@

**Code that may look unfamiliar:**

- `Logger(log *slog.Logger)`: the logger now **receives** a `*slog.Logger` through a parameter, instead of using `log.Printf`. Inside this function, the name `log` means that parameter.
- `level := slog.LevelInfo`, then `if ... else if`: the level follows the status. 2xx and 3xx are `INFO`, 4xx (client's fault) `WARN`, 5xx (server's fault) `ERROR`.
- `log.Log(ctx, level, "request", "method", ..., "path", ...)`: writes one log line. `"request"` is the message. After it, values always come in **pairs**: name, then value.
- `c.FullPath()`: the route **pattern** (`/products/:id`), not the real address (`/products/2`). That makes the log easy to group per endpoint. For an address that has no route, the result is `""`.
- `c.GetString("request_id")`: reads the value `RequestID` stored with `c.Set`.

## Step 22: main.go

Open `cmd/api/main.go`. Two places: add the `log/slog` and `os` imports, then create the logger and attach `RequestID`. Delete the red lines, write the green lines, then save:

@@diff step21/cmd/api/main.go step22/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `slog.New(slog.NewTextHandler(os.Stdout, nil))`: creates a logger that writes to the terminal (`os.Stdout`) in the `name=value` format. `nil` means use the default settings.
- `middleware.Logger(logger)`: the logger is given to the middleware through a parameter (dependency injection again).
- `RequestID` is attached first, so the ID already exists when `Logger` writes its log at the end of the request.

## Step 22: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (4 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (4 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (4 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (4 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (4 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Now it is `(4 handlers)`: `RequestID`, `Logger`, `Recovery`, then the handler.

**If your result is different:** if you see `not enough arguments in call to middleware.Logger`, `logger.go` has been replaced but `main.go` doesn't pass `logger` to `middleware.Logger(...)` yet.

## Step 22: run and try it (1/2)

**Terminal 2 (for trying it):** ask for product 2, and look at the headers:

```bash
curl -si localhost:8080/products/2
```

**Expected result** (your ID will certainly differ, because it is random):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: dce2b3bbe55aa481
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 131

{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-30T14:23:47.211985+07:00","updated_at":"2026-12-30T14:23:47.211985+07:00"}
```

There is a new header: `X-Request-Id`, holding 16 random characters made by the server. (Go writes header names with a capital letter only at the start of each word, so `X-Request-ID` shows up as `X-Request-Id`. It's the same header.)

Now send your own ID, `abc-123`, in a header (`-H`):

```bash
curl -si -H 'X-Request-ID: abc-123' localhost:8080/products/99
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: abc-123
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 60

{"error":{"code":"not_found","message":"product not found"}}
```

The server uses the client's ID: `X-Request-Id: abc-123`. (If your `X-Cache` is `HIT`, the "doesn't exist" marker for product 99 is still in Redis from step 21. That is also correct.)

## Step 22: run and try it (2/2)

Two more requests in Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":""}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"required"},"message":"input is not valid"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
404 page not found [404]
```

Look at **Terminal 1**. The four requests above produced (the GORM lines for product 99 shortened to `...`):

```text
time=2026-12-30T14:41:36.198+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=2.120846ms request_id=dce2b3bbe55aa481
...
time=2026-12-30T14:41:36.204+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=813.308µs request_id=abc-123
time=2026-12-30T14:41:36.209+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=139.938µs request_id=9258acef8da4ae46
time=2026-12-30T14:41:36.214+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=577ns request_id=c6488e3afe355f7c
```

How to read this log:

- Every value has a name: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- `level=INFO` for status 200, `level=WARN` for 404 and 400.
- The second line uses `request_id=abc-123`, the ID the client sent. A client who reports a problem only needs to mention that ID, then we search the log for `request_id=abc-123`.
- The route `/nope` doesn't exist, so `route=""`.

## Step 22: but something is still missing

The `request` log already carries `request_id`. But what about logs written **inside** the service? **Try it yourself:** make Redis stuck for 5 seconds like in step 17, then immediately ask for product 3. Copy both lines at once into Terminal 2:

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/3
```

**Expected result:**

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 246d516dbe4db509
Date: Wed, 30 Dec 2026 07:41:36 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"}
```

In **Terminal 1**:

```text
2026/12/30 14:41:36 cache get toko:product:v1:3: i/o timeout
2026/12/30 14:41:36 cache set toko:product:v1:3: i/o timeout
time=2026-12-30T14:41:36.906+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=678.526683ms request_id=246d516dbe4db509
```

- The third line (`msg=request`) has `request_id=246d516dbe4db509`, the same as the response header.
- The `cache get` and `cache set` lines are written by our service with `log.Printf`. Neither has a `request_id` or a level, and their shape differs from the `request` line.

With hundreds of requests per second, we can't tell which request the failed `cache get` belongs to. The service can't write `request_id` because it knows nothing about Gin (the rule from step 7).

In step 23 the logger that already carries `request_id` is passed along through the **context**, so the service can use it too.

**Now our API can** track every request in the log with an ID the client knows too.

## Step 23: a logger through the context

In this step you will make the service's log lines carry `request_id` too, in the same format as the `request` log.

**What it is for:** every log line of one request can be found with one `request_id`, from the middleware down to the service.

**Problem:** at the end of step 22, the `cache get` and `cache set` lines from the service are written with `log.Printf`, without `request_id`.

The service already receives `ctx` (the request context) in every function. So the plan is:

1. The `Logger` middleware creates a logger just for this request, which already carries `request_id`.
2. That logger is **stored** in the request context.
3. The service takes it back out of `ctx`, without needing to know anything about Gin.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: create a new folder:

```bash
mkdir -p internal/logging
```

**Expected result:** no output.

3. **Create a new file** `internal/logging/logging.go` (this slide). Save.
4. Change `internal/middleware/logger.go` (the "Logger middleware" slide), `internal/service/product.go` (the two "service" slides), and `cmd/api/main.go` (the "main.go" slide). Save each file.
5. Run the server and try it.

**Create a new file** `internal/logging/logging.go` and copy all of this code. The two small functions in it take care of storing and fetching the logger:

@@code step23/internal/logging/logging.go@@

**Code that may look unfamiliar:**

- `type ctxKey struct{}`: a new type with nothing inside. It is used as the **key** for storing a value in the context. Because this type belongs to the `logging` package itself, it can never collide with other stored values.
- `context.WithValue(ctx, ctxKey{}, l)`: creates a new context that is the same as `ctx`, plus one stored value: the logger `l`, under the key `ctxKey{}`.
- `ctx.Value(ctxKey{})`: fetches the value stored under that key. The result has type `any`.
- `l, ok := ... .(*slog.Logger)`: a type assertion with two values. `ok` is `true` if the value really is a `*slog.Logger`, and `false` if there is none. This form never makes the program crash.
- `return slog.Default()`: if there is no logger in the context (for example in a test), use the default logger. So `From` never returns `nil`.

The full explanation of context is in [Go Basics: Context](#dasar-go--context).

## Step 23: the Logger middleware

Open `internal/middleware/logger.go`. There are four places to change. For each box: find the place using **Where**, delete the red lines, write the green lines. Save once they are all done.

@@diff step22/internal/middleware/logger.go step23/internal/middleware/logger.go@@

**Code that may look unfamiliar:**

- `log.With("request_id", ...)`: creates a new logger that **always** adds `request_id` to every line.
- `c.Request.WithContext(...)`: makes a copy of the request with a new context, which carries that logger. The result is stored back into `c.Request`, so all code after it (handler, service, repository) receives this context through `c.Request.Context()`.
- `reqLog.Log(...)`: the `request` log line itself is also written through `reqLog`, so `"request_id", ...` no longer needs to be written by hand (the last red line).

## Step 23: service (1/2)

Open `internal/service/product.go`. There are five places to change, on this slide and the next one. The first two are in the `import` section: delete `"log"`, add `"toko/internal/logging"`.

@@diff step22/internal/service/product.go step23/internal/service/product.go hunks=1-2@@

**Code that may look unfamiliar:**

- `"log"` is deleted because after this step there is no `log.Printf` left in this file. Go refuses imports that aren't used.
- `"toko/internal/logging"`: the package we just created.

## Step 23: service (2/2)

The three `log.Printf` calls in the service are replaced with the logger from the context. Save `product.go` once all three are done.

@@diff step22/internal/service/product.go step23/internal/service/product.go hunks=3-5@@

**Code that may look unfamiliar:**

- `logging.From(ctx).Warn(...)`: takes the logger from the context, then writes one line with level `WARN`. Level `WARN`, because a Redis failure doesn't make the request fail.
- `"key", key, "error", err`: in pairs, name then value, just like the `request` log.
- In `load` (step 20), the context is `context.WithoutCancel(ctx)`. That context still carries the stored values, so the logger is still there.

## Step 23: main.go

Open `cmd/api/main.go`. Two places: the logger is now created earlier (before the database is opened), and it can write JSON. Delete the red lines, write the green lines, then save:

@@diff step22/cmd/api/main.go step23/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `var lh slog.Handler = slog.NewTextHandler(...)`: `slog.Handler` is an interface: "something that writes log lines". `var` with the type written out, so the variable `lh` can later hold a different kind of handler.
- `if cfg.Server.Mode == "release" { lh = slog.NewJSONHandler(...) }`: when `server.mode` = `release`, the log is written as **JSON**. Log collectors (for example on a production server) read JSON more easily than text.
- `slog.SetDefault(logger)`: makes this logger the default logger. As a result, `log.Printf` and `log.Fatalf` after this line (for example when the database fails to open) are also written through the same logger.
- The old line `logger := slog.New(...)` further down is deleted (the red line), because the logger has already been created above.

## Step 23: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 22: five route lines with `(4 handlers)`, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:**

| What appears | What it means |
| --- | --- |
| `internal/service/product.go:8:2: "log" imported and not used` | the `"log"` import in the service hasn't been deleted |
| `package toko/internal/logging is not in std (...)` | the `internal/logging` folder or the `logging.go` file doesn't exist, or its name has a typo |

## Step 23: run and try it (1/2)

The same experiment as at the end of step 22. Copy both lines at once into **Terminal 2 (for trying it)**:

```bash
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/3
```

**Expected result** (your ID will certainly differ):

```text
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 0d2080d1fb675b49
Date: Wed, 30 Dec 2026 07:42:01 GMT
Content-Length: 139

{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-30T14:23:47.223608+07:00","updated_at":"2026-12-30T14:23:47.233203+07:00"}
```

In **Terminal 1**:

```text
time=2026-12-30T14:42:01.643+07:00 level=WARN msg="cache get failed" request_id=0d2080d1fb675b49 key=toko:product:v1:3 error="i/o timeout"
time=2026-12-30T14:42:01.872+07:00 level=WARN msg="cache set failed" request_id=0d2080d1fb675b49 key=toko:product:v1:3 error="i/o timeout"
time=2026-12-30T14:42:01.873+07:00 level=INFO msg=request request_id=0d2080d1fb675b49 method=GET path=/products/3 route=/products/:id status=200 latency=675.527213ms
```

How to read this log:

- The `cache get failed` and `cache set failed` lines now have a level (`WARN`) and `request_id=0d2080d1fb675b49`, the same as the `request` line and the `X-Request-Id` header.
- Search for that `request_id`, and all three lines of this request turn up at once.

## Step 23: run and try it (2/2)

Now try `release` mode. **Terminal 1:** press Ctrl+C, then run it with the env `APP_SERVER_MODE=release`. Remember: env variables starting with `APP_` override the values in `config.yaml` (step 14).

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

**Expected result:** no output at all, and the terminal stays "quiet". The server is still running. In `release` mode Gin doesn't write `[GIN-debug]` lines.

**Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"} [200]
```

In **Terminal 1** one JSON line appears:

```text
{"time":"2026-12-30T14:42:07.903013146+07:00","level":"INFO","msg":"request","request_id":"90f12fb924952555","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":1818995}
```

Its contents are the same as the text line, only the shape is JSON. In JSON, `latency` is written in nanoseconds: `1818995` = about 1.8ms.

When you're done, go back to the normal mode. **Terminal 1:** press Ctrl+C, then `go run ./cmd/api` (without the env).

## Step 23: but something is still missing

Our log is tidy now. Next, look at the answer the client gets when something goes wrong. **Try it yourself** in Terminal 2, ask for an address that doesn't exist:

```bash
curl -si localhost:8080/nope
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: a0f1c950ada1b2e1
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 18

404 page not found
```

Then a method that doesn't exist for `/products` (`PATCH`):

```bash
curl -si -X PATCH localhost:8080/products
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
X-Request-Id: 621fa26eed7a70b4
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 18

404 page not found
```

Look at `Content-Type: text/plain`: the answer is plain text, not JSON, even though every other answer from our API is JSON.

Just read this, no need to try it: we also temporarily added a route `GET /boom` that deliberately calls `panic("demo")`. Its answer:

```text
HTTP/1.1 500 Internal Server Error
X-Request-Id: 7d6d8366d7b93f27
Date: Wed, 30 Dec 2026 07:42:10 GMT
Content-Length: 0

```

`Content-Length: 0`: the body is completely **empty**.

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (route doesn't exist) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

In step 24 panics, routes that don't exist, and wrong methods are answered with JSON too.

**Now our API can** log from the service with the same `request_id`, and write JSON logs in production.

## Step 24: panic, 404, and 405 in JSON

In this step you will make panics, routes that don't exist, and wrong methods answer with JSON.

**What it is for:** API clients (a **frontend** like a website, or a mobile app) always read the response as JSON. If even one kind of error is sent in another shape, their JSON-reading code (parser) fails.

**Problem:** at the end of step 23, these three kinds of error are not answered with JSON:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (route doesn't exist) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

The last row is also wrong: the address `/products` exists, only the method is wrong. The correct answer is **405 Method Not Allowed**.

| New term | Meaning |
| --- | --- |
| **panic** | a fatal error in Go that stops the running function, for example accessing data that doesn't exist. Without something to catch it, a panic kills the whole program |
| **Recovery** | middleware that catches panics, so the server stays alive and the client still gets an answer |
| **405 Method Not Allowed** | the status for "the address exists, but this method isn't allowed" |

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Open `internal/handler/response.go` and add three functions at the very bottom (the next slide). Save.
3. Open `cmd/api/main.go` and change 1 place (the "main.go" slide). Save.
4. Run the server and try it.

## Step 24: handlers for panic, 404, 405

Open `internal/handler/response.go`. The box below only has an **After**: insert all the green lines at the **very bottom of the file**, after the `paramID` function. Then save.

@@diff step23/internal/handler/response.go step24/internal/handler/response.go@@

**Code that may look unfamiliar:**

- `func Panic(c *gin.Context, recovered any)`: Recovery will call this function when a panic happens. `recovered` holds what was panicked (for example the text `"demo"`), with type `any` (anything). We don't use it here: Recovery already writes it to the log.
- The names `Panic`, `NoRoute`, `NoMethod` start with a capital letter, so they can be called from another package (from `main.go`).
- `c.Abort()`: stops the next middleware and handlers in the chain.
- Remember: `fail(c, status, code, message)` from step 5 writes error JSON in the shape `{"error":{"code":...,"message":...}}`. The three new functions use it, so the shape matches the other errors.
- `http.StatusMethodNotAllowed`: the constant for the number 405.

The panic value and the **stack trace** (the list of functions that were running at the crash) are still written to the server log, but never sent to the client.

## Step 24: main.go

Open `cmd/api/main.go` and find the part that creates the router (`r := gin.New()`) using **Where**. Delete the red lines, write the green lines, then save:

@@diff step23/cmd/api/main.go step24/cmd/api/main.go@@

**Code that may look unfamiliar:**

| Line | What it does |
| --- | --- |
| `r.HandleMethodNotAllowed = true` | the default is `false`, so a wrong method is answered with 404. With `true`, Gin answers 405 |
| `gin.CustomRecovery(handler.Panic)` | the same as `gin.Recovery()`, but we write the response through `handler.Panic` |
| `r.NoRoute(handler.NoRoute)` | called when no route matches |
| `r.NoMethod(handler.NoMethod)` | called when the address exists but the method is wrong |

- `handler.Panic` is written **without** parentheses: the function is handed to Gin to be called later, not called now.
- The extra spaces before the `//` comments are just automatic alignment (gofmt).

## Step 24: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 23: five route lines with `(4 handlers)`, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:** if you see `undefined: handler.Panic` (also `handler.NoRoute`, `handler.NoMethod`), the three new functions haven't been added to `response.go`, or the file hasn't been saved.

**Terminal 2 (for trying it):**

```bash
curl -si localhost:8080/nope
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Request-Id: 53d17fb25c74a708
Date: Wed, 30 Dec 2026 07:42:45 GMT
Content-Length: 64

{"error":{"code":"route_not_found","message":"route not found"}}
```

```bash
curl -si -X PATCH localhost:8080/products
```

**Expected result:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8
X-Request-Id: c33882e3f2907c4d
Date: Wed, 30 Dec 2026 07:42:45 GMT
Content-Length: 70

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

How to read the results:

- Both are now `Content-Type: application/json` with the same shape as other errors.
- `PATCH /products` answers `405`, with the header `Allow: GET, POST` (the methods allowed for `/products`). Gin fills in this header automatically.

The log in **Terminal 1**:

```text
time=2026-12-30T14:42:45.472+07:00 level=WARN msg=request request_id=53d17fb25c74a708 method=GET path=/nope route="" status=404 latency=44.388µs
time=2026-12-30T14:42:45.478+07:00 level=WARN msg=request request_id=c33882e3f2907c4d method=PATCH path=/products route="" status=405 latency=59.068µs
```

## Step 24: try a panic (temporary route)

**Try it yourself** (when you're done, the line is deleted again):

1. Terminal 1: press Ctrl+C.
2. Open `cmd/api/main.go`. Right above the line `h.Register(r)`, add this line (a temporary route that deliberately panics): `r.GET("/boom", func(c *gin.Context) { panic("demo") })`. Save.
3. Terminal 1: `go run ./cmd/api`. The route list now has the line `[GIN-debug] GET    /boom                     --> main.main.func1 (4 handlers)`.
4. Terminal 2:

```bash
curl -si localhost:8080/boom
```

**Expected result:**

```text
HTTP/1.1 500 Internal Server Error
Content-Type: application/json; charset=utf-8
X-Request-Id: e736cb74a7f297aa
Date: Wed, 30 Dec 2026 07:42:48 GMT
Content-Length: 62

{"error":{"code":"internal","message":"something went wrong"}}
```

A panic is now answered with JSON 500, and the server stays alive. In **Terminal 1** many lines appear (shortened with `...`):

```text
2026/12/30 14:42:48 [Recovery] 2026/12/30 - 14:42:48 panic recovered:
GET /boom HTTP/1.1
...
demo
.../cmd/api/main.go:74 (0x1575884)
	main.func1: r.GET("/boom", func(c *gin.Context) { panic("demo") })
...
time=2026-12-30T14:42:48.092+07:00 level=ERROR msg=request request_id=e736cb74a7f297aa method=GET path=/boom route=/boom status=500 latency=556.87µs
```

- `panic recovered:` then `demo`: Recovery caught the panic and logged its value. The lines after it are the stack trace: the file name and line number where the panic happened (`main.go:74`).
- The last line: the request that panicked is still logged with `level=ERROR status=500`, because `Logger` is attached outside Recovery.

5. Delete the `/boom` line from `main.go` again, save, then restart the server (Ctrl+C, `go run ./cmd/api`).

The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

## Step 24: but something is still missing

When a 500 error happens, our log doesn't keep its **cause**. Just read this, no need to try it (you don't need to stop your PostgreSQL): we cut the connection to PostgreSQL, then sent `GET /products/99`:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

And our log only contains:

```text
time=2026-12-30T14:42:49.656+07:00 level=ERROR msg=request request_id=05ad5886d0a93f4c method=GET path=/products/99 route=/products/:id status=500 latency=779.418µs
```

We know there was a 500 error, but not **why**. The cause (the database connection dropped) only shows up in GORM's log line, without `request_id`. With many requests, it's hard to match it to the right request.

In step 25 the cause of every 500 error is written to our log too, together with `request_id`.

**Now our API can** answer with JSON in every case, including panics and wrong addresses.

## Step 25: central error handling

In this step you will move the way errors are answered into one middleware, so the cause of a 500 error is written to the log.

First, meet `c.Errors`. Every request in Gin has its own **error notebook**, called `c.Errors`. `c.Error(err)` writes one error into that notebook. It only writes: nothing is sent to the client.

**Problem:** in step 24, `failErr` writes 500 errors into the `c.Errors` notebook. But since step 21 we use our own logger, and that logger **never opens the notebook**. So nobody reads those notes. That is why the experiment at the end of step 24 only produced `status=500` without a cause.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. **Create a new file** `internal/middleware/errors.go` (the two "ErrorHandler middleware" slides). Save.
3. Change `internal/handler/product.go` (the "handlers just record the error" slide). Save.
4. Change `internal/handler/response.go` (the "`failErr` is removed" and "a panic becomes a normal error" slides). Save.
5. Change `cmd/api/main.go` (the "middleware order" slide). Save.
6. Run the server and try it.

## Step 25: the idea

Like a waiter who just reports "the order failed" to the manager, and the manager talks to the customer. The order of events:

1. The handler finds an error and writes it in the notebook: `c.Error(err)`, then `return`.
2. One middleware, `ErrorHandler`, waits in `c.Next()` until the handler is done.
3. After `c.Next()`, the middleware opens the `c.Errors` notebook, reads the last note, then writes the response.

```anim
{
  "title": "The handler records the error, ErrorHandler answers",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "h", "label": "handler"},
    {"id": "errs", "label": "`c.Errors`", "sub": "notebook"}
  ],
  "edges": [
    {"from": "eh", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "eh", "label": "`return`", "dashed": true},
    {"from": "h", "to": "errs", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "errs", "label": "read"},
    {"from": "eh", "to": "client", "label": "response", "dashed": true}
  ],
  "steps": [
    {"nodes": ["eh", "h"], "edges": ["eh>h"], "token": {"edge": "eh>h", "label": "request"}, "text": "`ErrorHandler` runs the handler through `c.Next()`, then waits until the handler is done."},
    {"nodes": ["h", "errs"], "edges": ["h>errs"], "token": {"edge": "h>errs", "label": "err"}, "text": "The handler finds an error and writes it in the notebook: `c.Error(err)`."},
    {"nodes": ["h", "eh"], "edges": ["h>eh"], "text": "The handler does `return`; `c.Error` does not write a response."},
    {"nodes": ["eh", "errs"], "edges": ["eh>errs"], "token": {"edge": "eh>errs", "label": "err", "back": true}, "text": "After `c.Next()`, `ErrorHandler` opens the `c.Errors` notebook and reads the last entry."},
    {"nodes": ["eh", "client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "JSON"}, "text": "`ErrorHandler` writes the response, from one place only."}
  ]
}
```

| | Before | After |
| --- | --- | --- |
| In the handler | `failErr(c, err)` | `c.Error(err)` then `return` |
| Who picks the status | `failErr`, called from each handler | the `ErrorHandler` middleware, one place |
| Details of a 500 error | lost | in the log, together with `request_id` |

`c.Error` does **not** write a response and does **not** stop the handler. That is why the `return` after it is required.

## Step 25: the ErrorHandler middleware (1/2)

**Create a new file** `internal/middleware/errors.go`. Copy part 1, then paste part 2 (the next slide) below it.

**Part 1 of 2:**

@@code step25/internal/middleware/errors.go 1-22@@

**Code that may look unfamiliar:**

- Remember: `func ErrorHandler() gin.HandlerFunc` returns the middleware function, just like `Logger()` in step 21.
- `c.Next()` runs the handler first. The lines after it only run once the handler is done.
- `len(c.Errors) == 0`: `len` counts the contents. Zero means the notebook is empty: no error, so there's nothing to do.
- `c.Writer.Written()` is `true` if the response has already been written. If so, this middleware doesn't overwrite it.
- Remember: `||` means "or". If either one is true, the function returns right away.

## Step 25: the ErrorHandler middleware (2/2)

**Part 2 of 2** (paste it below part 1, then save):

@@code step25/internal/middleware/errors.go 24-40@@

**Code that may look unfamiliar:**

- `c.Errors.Last().Err` takes the error from the **last** note in the notebook.
- Remember: `errors.Is(err, model.ErrNotFound)` asks "is this the product-not-found error?". If yes, the answer is 404 (more explanation two slides from now).
- `logging.From(c.Request.Context()).Error("request failed", "error", err)`: any other error is logged with level `ERROR`, through this request's logger from step 23. That is why `request_id` comes along automatically. The client only receives a generic 500 message.
- `ErrorHandler()` doesn't need a logger parameter: the logger is taken from the request context.
- `writeError`: a small function that writes error JSON, in the same shape as `fail` in the handler. Its name starts with a lowercase letter, so it is only used inside the `middleware` package.

## Step 25: what `errors.Is` does

`model.ErrNotFound` is a **sentinel error**: one fixed error value, created once with `errors.New` in `internal/model/product.go` (since step 6). The repository returns it, the service passes it on.

`errors.Is(err, model.ErrNotFound)` answers one yes/no question: "is this error `ErrNotFound`?"

| Error recorded by the handler | `errors.Is(err, model.ErrNotFound)` | Answer to the client |
| --- | --- | --- |
| `GET /products/99`: the repository returns `ErrNotFound` | yes | 404 `not_found` |
| `GET /products/99` while PostgreSQL is down: a connection error | no | 500 `internal` |

Why isn't `err == model.ErrNotFound` enough? An error can be **wrapped** (put inside another error, as we will do in step 26). `==` doesn't look inside the wrapping, while `errors.Is` can still find it. The full explanation is in [Go Basics: Error](#dasar-go--error).

## Step 25: handlers just record the error

Open `internal/handler/product.go`. There are five places, one in each handler (`list`, `get`, `create`, `update`, `delete`). In each place, `failErr(c, err)` is replaced with `c.Error(err)`. Delete the red lines, write the green lines, then save:

@@diff step24/internal/handler/product.go step25/internal/handler/product.go n=1@@

**Code that may look unfamiliar:**

- `c.Error(err)`: writes the error into the `c.Errors` notebook. The `ErrorHandler` middleware answers later.
- The `return` after it stays, so the handler stops there.

## Step 25: `failErr` is removed

Open `internal/handler/response.go`. `failErr` is no longer used, so it is removed, together with the `model` import that only it used. Three places: delete the red lines, write the green lines. (Don't save yet: there is one more place on the next slide.)

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=1-3@@

**Code that may look unfamiliar:**

- `"fmt"`: a new import, used on the next slide.
- The `"toko/internal/model"` import is deleted. If it's left behind, Go refuses with the error `"toko/internal/model" imported and not used`.

## Step 25: a panic becomes a normal error

The last place in `response.go`, the `Panic` function. A panic is also turned into a note in the `c.Errors` notebook, so it goes down the same path. Delete the red lines, write the green lines, then save `response.go`:

@@diff step24/internal/handler/response.go step25/internal/handler/response.go n=1 hunks=4@@

**Code that may look unfamiliar:**

- `fmt.Errorf("panic: %v", recovered)`: creates a new error with the text `panic: ...`. `%v` is replaced by the panic value, for example `demo`.
- `Panic` no longer writes the response itself. `ErrorHandler` answers with 500.

## Step 25: middleware order

Open `cmd/api/main.go` and find `r.Use(...)` using **Where**. The middleware list is now written one per line, numbered, and gets `middleware.ErrorHandler()`. Delete the red lines, write the green lines, then save:

@@diff step24/cmd/api/main.go step25/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `r.Use(` then one middleware per line, each ending with a comma, then `)`: the same as writing them all on one line. It is written this way so the order is easy to read.

Remember, the one attached first sits on the **outside**, like the layers of an onion. The request travels from left to right, then the answer comes back from right to left:

```anim
{
  "title": "Middleware order: the request goes right, the answer comes back left",
  "layout": "flow",
  "nodes": [
    {"id": "rid", "label": "RequestID"},
    {"id": "log", "label": "Logger"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "rec", "label": "Recovery"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "rid", "to": "log"},
    {"from": "log", "to": "eh"},
    {"from": "eh", "to": "rec"},
    {"from": "rec", "to": "h"},
    {"from": "h", "to": "rec", "dashed": true},
    {"from": "rec", "to": "eh", "dashed": true},
    {"from": "eh", "to": "log", "dashed": true},
    {"from": "log", "to": "rid", "dashed": true}
  ],
  "steps": [
    {"nodes": ["rid"], "edges": ["rid>log"], "token": {"edge": "rid>log", "label": "request"}, "text": "What is attached first sits on the outside: the request goes through `RequestID` first."},
    {"nodes": ["log", "eh", "rec"], "edges": ["log>eh", "eh>rec"], "token": {"edge": "eh>rec", "label": "request"}, "text": "The request travels from left to right: `Logger`, `ErrorHandler`, `Recovery`."},
    {"nodes": ["h"], "edges": ["rec>h"], "token": {"edge": "rec>h", "label": "request"}, "text": "Then the handler runs."},
    {"nodes": ["h", "rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "On a panic, `Recovery` calls `c.Error`."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "`ErrorHandler` is outside `Recovery`, so it writes the 500 response."},
    {"nodes": ["log"], "edges": ["eh>log"], "token": {"edge": "eh>log", "label": "500"}, "text": "`Logger` is outside `ErrorHandler`, so the log records the final status `ErrorHandler` picked."},
    {"nodes": ["rid"], "edges": ["log>rid"], "token": {"edge": "log>rid", "label": "500"}, "text": "The answer comes back from right to left, out through `RequestID`."}
  ]
}
```

- `ErrorHandler` must be outside `Recovery`. On a panic, Recovery calls `c.Error`, then `ErrorHandler` writes the 500 response.
- `Logger` is outside `ErrorHandler`, so the log records the final status chosen by `ErrorHandler`.

## Step 25: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (5 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (5 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (5 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (5 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (5 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

`(5 handlers)`: four middleware, then the handler.

**If your result is different:**

| What appears | What it means |
| --- | --- |
| `internal/handler/response.go:13:2: "toko/internal/model" imported and not used` | the `model` import in `response.go` hasn't been deleted |
| `internal/handler/response.go:51:10: undefined: fmt` | the `"fmt"` import hasn't been added |
| `cmd/api/main.go:73:14: undefined: middleware.ErrorHandler` | the file `internal/middleware/errors.go` hasn't been created or saved |

## Step 25: run and try it (1/2)

**Terminal 2 (for trying it):** the responses for the client don't change:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

The `404` is now answered by `ErrorHandler`, while the `400` (the id isn't a number) is still answered by `paramID` itself. The log in **Terminal 1** (the GORM lines shortened to `...`):

```text
...
time=2026-12-30T14:45:05.662+07:00 level=WARN msg=request request_id=2814ff2f2c040c96 method=GET path=/products/99 route=/products/:id status=404 latency=1.797028ms
time=2026-12-30T14:45:05.666+07:00 level=WARN msg=request request_id=2c54c2b328dac626 method=GET path=/products/abc route=/products/:id status=400 latency=34.454µs
```

404 and 400 errors are the client's mistakes, so there is no `request failed` line.

## Step 25: run and try it (2/2)

The difference is in the log of a 500 error. **Try it yourself** with the temporary `/boom` route, the same as in step 24:

1. Terminal 1: Ctrl+C. In `cmd/api/main.go`, right above `h.Register(r)`, add again: `r.GET("/boom", func(c *gin.Context) { panic("demo") })`. Save, then `go run ./cmd/api`.
2. Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/boom
```

**Expected result:**

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

In **Terminal 1**, after Recovery's stack trace, two lines with the same `request_id` appear:

```text
time=2026-12-30T14:45:08.256+07:00 level=ERROR msg="request failed" request_id=8cc058d177d2cc2d error="panic: demo"
time=2026-12-30T14:45:08.256+07:00 level=ERROR msg=request request_id=8cc058d177d2cc2d method=GET path=/boom route=/boom status=500 latency=432.024µs
```

The `request failed` line names the cause: `panic: demo`.

3. Delete the `/boom` line again, save, then restart the server.

Just read this, no need to try it: with PostgreSQL down, `GET /products/99` also answers `500 {"error":{"code":"internal","message":"something went wrong"}}`, and our log now records the cause:

```text
time=2026-12-29T14:35:40.866+07:00 level=ERROR msg="request failed" request_id=b2f559f64e09764c error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused"
time=2026-12-29T14:35:40.866+07:00 level=ERROR msg=request request_id=b2f559f64e09764c method=GET path=/products/99 route=/products/:id status=500 latency=974.691µs
```

- The two lines pair up through `request_id`. The cause: `connection refused` to the database.
- That database message only lives in the log, it never reaches the client.

## Step 25: but something is still missing

**Try it yourself** in Terminal 2: find every place that still writes error JSON:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

**Expected result:**

```text
internal/handler/response.go:16:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
internal/handler/response.go:34:	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:39:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

`grep -n` searches for text in files and shows the line numbers. `*.go` means every `.go` file in that folder. There are three result lines, so there are still **three places** that write error JSON.

- `fail` and `failBind` in the handler still answer wrong input, ids that aren't numbers, routes that don't exist, and wrong methods themselves.
- If we want to change the shape of the error JSON (for example to add `request_id`), all three must change.

In step 26 every error goes through `c.Error`, and only `ErrorHandler` writes error JSON.

**Now our API can** log the cause of every 500 error, and handlers don't need to know how to answer errors.

## Step 26: AppError

In this step you will create your own kind of error that carries its HTTP status, so every error is answered by `ErrorHandler`.

**Problem:** the `ErrorHandler` middleware only knows one error, `ErrNotFound`. Other errors are still answered in many places:

| Case | Who answers in step 25 |
| --- | --- |
| invalid input | `failBind` in the handler |
| id isn't a number | `paramID` calls `fail` |
| route doesn't exist, wrong method | `NoRoute`, `NoMethod` call `fail` |
| product doesn't exist, database error, panic | the `ErrorHandler` middleware |

There are still two ways of answering errors. We want **just one**: everything goes through `c.Error`, and only `ErrorHandler` writes the response.

The catch is that `ErrorHandler` can't guess that "id isn't a number" should be answered with 400 and the code `bad_request`. The error itself must **carry** that answer, like a note already marked "return to the customer with this message".

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: create a new folder:

```bash
mkdir -p internal/apperror
```

**Expected result:** no output.

3. **Create a new file** `internal/apperror/apperror.go` (the "apperror package" slide).
4. **Replace everything in** `internal/middleware/errors.go` (the four "ErrorHandler maps every error" slides).
5. Change `internal/handler/product.go` (the "handlers label input errors" slide).
6. **Replace everything in** `internal/handler/response.go` (the "response.go without error JSON" slide).
7. Save every file, then run the server and try it.

## Step 26: two kinds of error

Now we have two kinds of error:

| | Sentinel error (`ErrNotFound`) | `AppError` (new) |
| --- | --- | --- |
| What it holds | just a message: `product not found` | status `400`, code `bad_request`, message `id must be a number`, and the original cause |
| Used when | the data doesn't exist (repository, service) | whoever creates the error already knows the answer for the client (handler, service) |
| How it's made | `errors.New("product not found")`, once in `internal/model` | `apperror.New(400, "bad_request", "id must be a number", err)`, where the error happens |

- Sentinels are still used for general things that know nothing about HTTP.
- An `AppError` is like a complete note: `ErrorHandler` just reads what's on it.

## Step 26: `errors.Is` and `errors.As`

`ErrorHandler` recognizes both kinds of error with two functions:

| Function | Question it answers |
| --- | --- |
| `errors.Is(err, model.ErrNotFound)` | "Is this error `ErrNotFound`?" The answer is yes or no. |
| `errors.As(err, &appErr)` | "Is this error an `AppError`? If so, take out its contents (`Status`, `Code`, `Message`)." |

An example with `GET /products/abc`. `paramID` records `apperror.New(400, "bad_request", "id must be a number", err)`:

- `errors.Is(err, model.ErrNotFound)`: no.
- `errors.As(err, &appErr)`: yes. Now `appErr.Status` holds `400` and `appErr.Code` holds `"bad_request"`.

`&appErr` is the **place** to put the contents: before the call `appErr` is still empty, after it, it is filled.

## Step 26: the apperror package

**Create a new file** `internal/apperror/apperror.go`, copy all of this code, then save:

@@code step26/internal/apperror/apperror.go@@

**Code that may look unfamiliar:**

- `type AppError struct { ... }`: a struct with four fields: the HTTP status, a code for programs, a message for humans, and the original cause (`Err`).
- `func (e *AppError) Error() string`: in Go, anything that has an `Error() string` method counts as an `error` (this is how the `error` **interface** works). So `*AppError` is a normal `error` and can be passed to `c.Error`.
- `e.Code + ": " + e.Err.Error()`: `+` joins text. This text is only for the log, for example `bad_request: strconv.ParseInt: ...`.
- `func (e *AppError) Unwrap() error { return e.Err }`: lets `errors.Is` and `errors.As` see the original cause stored in `Err` (the "wrapped" error).
- `func New(...) *AppError`: a short way to create an `AppError`. Remember: `&AppError{...}` creates the struct and returns its address.
- `Err` is only for the log. Only `Code` and `Message` are sent to the client.

The full explanation of interfaces is in [Go Basics: Interface](#dasar-go--interface).

## Step 26: ErrorHandler maps every error (1/4)

**Replace everything in** `internal/middleware/errors.go` (delete all of its contents first). Copy part 1, then paste parts 2 and 3 below it, in order. The start of `ErrorHandler` is the same as in step 25. What's new is in the imports and the last three lines.

**Part 1 of 3:**

@@code step26/internal/middleware/errors.go 1-30@@

**Code that may look unfamiliar:**

- New imports: `"strings"`, `"github.com/go-playground/validator/v10"`, and `"toko/internal/apperror"`. All three are used in parts 2 and 3.
- `last := c.Errors.Last()`: the last note in the `c.Errors` notebook (including its label, see the "handlers label input errors" slide).
- `var appErr *apperror.AppError` and `var ve validator.ValidationErrors`: two **empty places**. Later `errors.As` fills one of them if the error matches.

## Step 26: ErrorHandler maps every error (2/4)

**Part 2 of 3** (paste it below part 1):

@@code step26/internal/middleware/errors.go 31-48@@

**Code that may look unfamiliar:**

- `switch {` with nothing after it is a short way to write `if ... else if ... else`. Each `case` holds one yes/no question. The next slide translates it.
- `case errors.As(last.Err, &appErr):`: if this is an `AppError`, send its `Status`, `Code`, and `Message`.
- `fieldErrors(ve)`: a small function in part 3, with the same contents as the old `failBind`.
- `last.IsType(gin.ErrorTypeBind)`: does this note carry the "input mistake" label?
- `default:`: runs if no `case` matches.

## Step 26: ErrorHandler maps every error (3/4)

If that `switch` were written with `if`, it would look like this. Read it from the top: **the first match wins**, the rest are skipped.

| Written with `if` | The question | Answer to the client |
| --- | --- | --- |
| `if errors.As(last.Err, &appErr)` | is this an `AppError`? | that error's `Status` and `Code` |
| `else if errors.As(last.Err, &ve)` | was a `binding` rule broken? | 400 `validation_failed` + `fields` |
| `else if last.IsType(gin.ErrorTypeBind)` | is this another binding error (broken JSON, wrong type)? | 400 `bad_request` |
| `else if errors.Is(last.Err, model.ErrNotFound)` | does the product not exist? | 404 `not_found` |
| `else` (called `default` in a `switch`) | none of the above | 500 `internal`, details only in the log |

The `default` branch is the safety net. An unknown error always becomes a 500 with a generic message. We never send `err.Error()` (the original error text) to the client.

```anim
{
  "title": "ErrorHandler: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "last", "label": "`c.Errors.Last()`"},
    {"id": "app", "label": "an `AppError`?", "kind": "decision"},
    {"id": "appS", "label": "that error's `Status` and `Code`", "kind": "end"},
    {"id": "ve", "label": "a `binding` rule broken?", "kind": "decision"},
    {"id": "s400v", "label": "400", "sub": "`validation_failed` + `fields`", "kind": "end"},
    {"id": "bind", "label": "another binding error?", "sub": "broken JSON, wrong type", "kind": "decision"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`", "kind": "end"},
    {"id": "nf", "label": "the product is missing?", "sub": "`ErrNotFound`", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`, details only in the log", "kind": "end"}
  ],
  "edges": [
    {"from": "last", "to": "app"},
    {"from": "app", "to": "appS", "label": "yes", "beside": true},
    {"from": "app", "to": "ve", "label": "no"},
    {"from": "ve", "to": "s400v", "label": "yes", "beside": true},
    {"from": "ve", "to": "bind", "label": "no"},
    {"from": "bind", "to": "s400b", "label": "yes", "beside": true},
    {"from": "bind", "to": "nf", "label": "no"},
    {"from": "nf", "to": "s404", "label": "yes", "beside": true},
    {"from": "nf", "to": "s500", "label": "no"}
  ],
  "steps": [
    {"nodes": ["last", "app"], "edges": ["last>app"], "token": {"edge": "last>app", "label": "err"}, "text": "`last` is the last entry in the `c.Errors` book; the questions are read from the top, and the first match wins."},
    {"nodes": ["appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`errors.As(last.Err, &appErr)`: if it is an `AppError`, the client gets that error's `Status` and `Code`."},
    {"nodes": ["ve", "s400v"], "edges": ["app>ve", "ve>s400v"], "token": {"edge": "app>ve", "label": "err"}, "text": "`errors.As(last.Err, &ve)`: a `binding` rule is broken → 400 `validation_failed` + `fields`."},
    {"nodes": ["bind", "s400b"], "edges": ["ve>bind", "bind>s400b"], "token": {"edge": "ve>bind", "label": "err"}, "text": "`last.IsType(gin.ErrorTypeBind)`: another binding error (broken JSON, wrong type) → 400 `bad_request`."},
    {"nodes": ["nf", "s404"], "edges": ["bind>nf", "nf>s404"], "token": {"edge": "bind>nf", "label": "err"}, "text": "`errors.Is(last.Err, model.ErrNotFound)`: the product is missing → 404 `not_found`."},
    {"nodes": ["s500"], "edges": ["nf>s500"], "token": {"edge": "nf>s500", "label": "500"}, "text": "None of the above: `default` is the safety net, 500 `internal` with a general message, the details only in the log."}
  ]
}
```

## Step 26: ErrorHandler maps every error (4/4)

**Part 3 of 3** (paste it below part 2, then save):

@@code step26/internal/middleware/errors.go 50-66@@

**Code that may look unfamiliar:**

- `writeError`: the same as in step 25, only its comment changed.
- `fieldErrors`: the old `failBind` code, moved here unchanged. The difference is that it **returns** the list of fields (`gin.H`) instead of writing the response itself.
- `for _, fe := range ve`: remember: repeat for every field mistake. `_` throws away the index because it isn't used.
- `strings.ToLower(fe.Field())`: the field name in lowercase, for example `Price` becomes `price`.

`fieldErrors` still sends the rule codes (`gt=0`). Steps 49 to 51 turn them into sentences.

## Step 26: handlers label input errors

Every note in the `c.Errors` notebook can be given a **label**. Gin calls it an `ErrorType`. The label `gin.ErrorTypeBind` means "an input mistake from the client".

Open `internal/handler/product.go`. There are three places (in `list`, `create`, and `update`), where `failBind(c, err)` is replaced each time. Delete the red lines, write the green lines, then save:

@@diff step25/internal/handler/product.go step26/internal/handler/product.go n=1@@

**Code that may look unfamiliar:**

- `c.Error(err).SetType(gin.ErrorTypeBind)`: records the error from `ShouldBind...`, then gives it the binding label. `c.Error(err)` returns the note it just wrote, so `.SetType(...)` can be called right after it.
- In `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` asks "does this note carry the binding label?". If yes, the answer is 400.

## Step 26: response.go without error JSON

**Replace everything in** `internal/handler/response.go` with this code, then save. `fail` and `failBind` are gone. Whatever needs a special status creates an `AppError` with `apperror.New(status, code, message, cause)`:

@@code step26/internal/handler/response.go@@

**Code that may look unfamiliar:**

- `c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))`: in `paramID`, if the id isn't a number, record a 400 `AppError`. `err` (from `strconv.ParseInt`) is stored as the original cause, only for the log.
- `apperror.New(..., nil)` in `NoRoute` and `NoMethod`: `nil` means there is no other cause.
- The `"errors"`, `"strings"`, and `validator` imports are gone from this file, because that code moved to `errors.go`.

Take `paramID` as an example: if the id isn't a number, it records a 400 `bad_request` `AppError`, and `ErrorHandler` sends it.

## Step 26: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 25: five route lines with `(5 handlers)`, then `[GIN-debug] Listening and serving HTTP on :8080`.

**If your result is different:**

| What appears | What it means |
| --- | --- |
| `internal/handler/product.go:35:3: undefined: failBind` (and lines 67, 81) | `response.go` has been replaced, but the three places in `product.go` haven't been changed |
| `package toko/internal/apperror is not in std (...)` | the `internal/apperror` folder or the `apperror.go` file doesn't exist |

Also make sure only `ErrorHandler` still writes error JSON. In **Terminal 2**:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

**Expected result:**

```text
internal/middleware/errors.go:35:			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:52:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

In step 25 there were three results, two of them in `internal/handler`. Now they are all in `internal/middleware/errors.go`.

## Step 26: run and try it (1/2)

In **Terminal 2 (for trying it)**, send various wrong requests. The responses must be exactly the same as before, even though `ErrorHandler` now answers all of them.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/abc
```

```text
{"error":{"code":"bad_request","message":"id must be a number"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

```text
{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}} [400]
```

Broken JSON (`{bad`, the closing brace is missing):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{bad'
```

```text
{"error":{"code":"bad_request","message":"invalid request"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

```text
{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}} [400]
```

## Step 26: run and try it (2/2)

Still in **Terminal 2**:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/99
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/nope
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -X PATCH localhost:8080/products
```

```text
{"error":{"code":"method_not_allowed","message":"method not allowed"}} [405]
```

Finally, add a new product, Gula (sugar). We will use it again at the end of step 28:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Gula","price":18000}'
```

**Expected result:**

```text
{"id":5,"name":"Gula","price":18000,"created_at":"2026-12-30T14:48:57.017104+07:00","updated_at":"2026-12-30T14:48:57.017104+07:00"} [201]
```

Remember this product's id (in the example: `5`). If your id is different, use yours in step 28.

| Request | Status | Who answers now |
| --- | --- | --- |
| `GET /products/abc` | 400 | an `AppError` from `paramID` |
| `POST` `{"name":"","price":-5}` | 400 | `errors.As(..., &ve)`: a `binding` rule was broken |
| `POST` `{bad` | 400 | the `gin.ErrorTypeBind` label |
| `GET /products?limit=0` | 400 | `errors.As(..., &ve)` |
| `GET /products/99` | 404 | `errors.Is(..., model.ErrNotFound)` |
| `GET /nope`, `PATCH /products` | 404, 405 | an `AppError` from `NoRoute`, `NoMethod` |

Every response is the same as before. For the client nothing changes. For us, changing the shape of error responses now takes **one file**. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

But something is still missing: this API can't be called yet from a frontend on another website. The browser blocks it, as we will try at the start of step 27.

**Now our API can** answer every kind of error from one place, and handlers just write `c.Error(err)` then `return`.

## Step 27: CORS

In this step you will allow other websites to call our API from the browser.

**What it is for:** letting a frontend at another address (for example React at `http://localhost:3000`) call our API from the **browser**.

| New term | Meaning |
| --- | --- |
| **origin** | where a website comes from: scheme + host name + port, for example `http://localhost:3000` |
| **CORS** (*Cross-Origin Resource Sharing*) | a browser rule: a website from another origin may only read an API's response if the API allows it |
| **preflight** | an `OPTIONS` request the browser sends first to ask "may I?", before the real request |

```anim
{
  "title": "Preflight: the browser asks \"may I?\" first",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser", "sub": "`localhost:3000`"},
    {"id": "api", "label": "API"}
  ],
  "edges": [
    {"from": "br", "to": "api", "id": "pre", "label": "`OPTIONS`"},
    {"from": "api", "to": "br", "id": "preok", "label": "204 + Allow-Origin", "dashed": true},
    {"from": "br", "to": "api", "id": "post", "label": "`POST`"},
    {"from": "api", "to": "br", "id": "res", "label": "response + Allow-Origin", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["pre"], "token": {"edge": "pre", "label": "Origin"}, "text": "For a `POST` with a JSON body, the browser first sends a **preflight**: an `OPTIONS` request that asks \"may I?\"."},
    {"nodes": ["api"], "edges": ["preok"], "token": {"edge": "preok", "label": "204"}, "text": "An API that allows that origin answers with an `Access-Control-Allow-Origin` header."},
    {"nodes": ["br"], "edges": ["post"], "token": {"edge": "post", "label": "JSON"}, "text": "Only then does the browser send the real request."},
    {"nodes": ["api", "br"], "edges": ["res"], "token": {"edge": "res", "label": "response"}, "text": "Its response carries `Access-Control-Allow-Origin` too, so the JavaScript on that website may read it."}
  ]
}
```

## Step 27: the problem

**Problem:** the browser only lets JavaScript (the code running in a website) read responses from the same origin. For a `POST` with a JSON body, the browser first sends a **preflight**.

**Try it yourself** with the step 26 code that is running. curl can imitate a browser's preflight. In **Terminal 2**:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

- `-X OPTIONS`: send a request with the `OPTIONS` method, like a preflight.
- `Origin: ...`: the address of the website making the call (our frontend).
- `Access-Control-Request-Method` and `Access-Control-Request-Headers`: the browser asks "may I send a `POST` with the `content-type` header?".

**Expected result:**

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8
X-Request-Id: 8a07f3f24425e973
Date: Wed, 30 Dec 2026 07:48:57 GMT
Content-Length: 70

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

Look at the response headers: not a single one starts with `Access-Control-Allow-`. That means the API gives no permission, so the browser blocks that `POST`. The browser console (the error message window for developers) only shows "CORS error". A plain GET is also answered without those headers, so JavaScript on another website may not read its result.

## Step 27: gin-contrib/cors

No need to write it ourselves. Use the library from gin-contrib (a collection of extra middleware for Gin).

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: add the library. The version is pinned to `v1.7.9`, the version used when these slides were tested (v1.7.10 and later require Go 1.26.10 or newer):

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

**Expected result** (`go: downloading ...` lines may appear too):

```text
go: upgraded github.com/bytedance/gopkg v0.1.3 => v0.1.4
go: upgraded github.com/bytedance/sonic v1.15.0 => v1.15.2
go: upgraded github.com/bytedance/sonic/loader v0.5.0 => v0.5.1
go: upgraded github.com/cloudwego/base64x v0.1.6 => v0.1.7
go: upgraded github.com/gabriel-vasile/mimetype v1.4.12 => v1.4.13
go: added github.com/gin-contrib/cors v1.7.9
go: upgraded github.com/gin-contrib/sse v1.1.0 => v1.1.1
go: upgraded github.com/go-playground/validator/v10 v10.30.1 => v10.30.3
go: upgraded github.com/goccy/go-json v0.10.5 => v0.10.6
go: upgraded github.com/pelletier/go-toml/v2 v2.2.4 => v2.4.3
go: upgraded github.com/quic-go/quic-go v0.59.0 => v0.60.0
go: upgraded go.mongodb.org/mongo-driver/v2 v2.5.0 => v2.8.0
go: upgraded golang.org/x/arch v0.22.0 => v0.29.0
```

The important line is `go: added github.com/gin-contrib/cors v1.7.9`. The other `upgraded` lines are normal: cors needs slightly newer versions of a few packages we already have.

3. Change `config.yaml` and `internal/config/config.go` (this slide). Save.
4. Change `cmd/api/main.go` (the "attaching CORS" slide). Save.
5. Terminal 2: `go mod tidy`, then run the server and try it.

The list of origins comes from the config, so development and production can differ without changing code. Open `config.yaml` and insert the green lines at the very bottom:

@@diff step26/config.yaml step27/config.yaml@@

Open `internal/config/config.go`, two places (insert the green lines):

@@diff step26/internal/config/config.go step27/internal/config/config.go@@

**Code that may look unfamiliar:**

- `origins:` then lines starting with `- `: a **list** in YAML. Each `- "..."` line is one item of the list. To add another origin, add a new `- "..."` line.
- `Origins []string`: remember: `[]string` is a slice of text. Viper fills it from the list in the YAML.
- `CORS CORSConfig` in the `Config` struct: the new `cors:` section of `config.yaml` goes into this field.

## Step 27: attaching CORS

Open `cmd/api/main.go`. Two places: import `cors` (and `time`), then the 5th middleware in `r.Use(...)`. Insert the green lines, then save:

@@diff step26/cmd/api/main.go step27/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `cors.New(cors.Config{...})`: creates the CORS middleware with the settings inside the curly braces.
- `[]string{"GET", "POST", "PUT", "DELETE"}`: a slice of text, written out directly.
- `10 * time.Minute`: a duration of 10 minutes.
- `}),` at the end: `}` closes `cors.Config{`, `)` closes `cors.New(`, then a comma because this is one item in the `r.Use(` list.

| Field | Response header | What it means for the browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | which websites are allowed |
| `AllowMethods` | `Access-Control-Allow-Methods` | the allowed methods (answered in the preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | the headers the frontend may send |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | the response headers JavaScript may read |
| `MaxAge` | `Access-Control-Max-Age: 600` | the preflight result is kept for 600 seconds |

Every field in `cors.Config` becomes one response header. `ExposeHeaders` is written one header per line, because in step 28 the list grows.

CORS is attached **globally** with `r.Use`. A preflight has no route of its own, so middleware attached only to one route group would never answer it.

## Step 27: run the server

After `main.go` is saved, tidy up `go.mod` in **Terminal 2**:

```bash
go mod tidy
```

**Expected result:** no output.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (6 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (6 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (6 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (6 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (6 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

`(6 handlers)`: there are now five middleware (the 5th is CORS), then the handler.

**If your result is different:** a real example of what happens if the `go get` on the previous slide was skipped:

```text
cmd/api/main.go:10:2: no required module provides package github.com/gin-contrib/cors; to add it:
	go get github.com/gin-contrib/cors
```

Run `go get github.com/gin-contrib/cors@v1.7.9` in Terminal 2, then `go run ./cmd/api` again.

## Step 27: run and try it (1/2)

**Terminal 2 (for trying it):** the same preflight as before, from `http://localhost:3000`:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

**Expected result:**

```text
HTTP/1.1 204 No Content
Access-Control-Allow-Headers: Content-Type
Access-Control-Allow-Methods: GET,POST,PUT,DELETE
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Max-Age: 600
Allow: GET, POST
Vary: Origin
Vary: Access-Control-Request-Method
Vary: Access-Control-Request-Headers
X-Request-Id: 88b75b6c3c184f19
Date: Wed, 30 Dec 2026 07:50:01 GMT

```

Now it's `204 No Content` (success, no body), with four `Access-Control-...` headers. The browser reads `Access-Control-Allow-Origin: http://localhost:3000` as permission, then sends the real `POST`.

The same preflight, but from another website we don't allow:

```bash
curl -si -X OPTIONS localhost:8080/products \
  -H 'Origin: https://evil.com' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

**Expected result:**

```text
HTTP/1.1 403 Forbidden
Allow: GET, POST
X-Request-Id: 211775f6c035e846
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 0

```

`403 Forbidden` (refused), without an `Access-Control-Allow-Origin` header, and an empty body.

## Step 27: run and try it (2/2)

A plain GET from `http://localhost:3000`:

```bash
curl -si -H 'Origin: http://localhost:3000' localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id
Content-Type: application/json; charset=utf-8
Vary: Origin
X-Cache: MISS
X-Request-Id: 1b8a68fc8c313092
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

There is `Access-Control-Allow-Origin` and `Access-Control-Expose-Headers: X-Request-Id`, so JavaScript on `localhost:3000` may read the body and the `X-Request-Id` header. From `https://evil.com`:

```bash
curl -si -H 'Origin: https://evil.com' localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 403 Forbidden
X-Request-Id: d3fc47b3f0a06991
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 0

```

Without any `Origin` header at all (like plain curl, Postman, or another server):

```bash
curl -si localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Request-Id: 11dc837f6b3bf772
Date: Wed, 30 Dec 2026 07:50:01 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

| Request | Status | CORS headers |
| --- | --- | --- |
| preflight from `http://localhost:3000` | 204 | present |
| preflight from `https://evil.com` | 403 | absent |
| `GET` from `http://localhost:3000` | 200 | present |
| `GET` from `https://evil.com` | 403 | absent |
| `GET` without `Origin` | 200 | absent, not needed |

CORS only applies in the browser. curl and other apps don't send `Origin`, so they are not affected. That is why **CORS is not API security**. The security is the rate limit (step 28) and login (steps 29 to 33). The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 27: but something is still missing

CORS doesn't limit **how many** requests are sent. **Try it yourself** in Terminal 2: send 200 requests as fast as possible. Copy the whole box (three lines) at once:

```bash
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

- `for i in $(seq 200); do ... done`: repeats the command inside 200 times. `seq 200` produces the numbers 1 to 200.
- Each `curl` only prints its status (`-w '%{http_code}\n'`).
- `| sort | uniq -c`: sorts all the statuses, then counts how many times each status appears.

**Expected result** (takes about 1 second):

```text
    200 200
```

The left number is the count, the right number is the status: status `200` appeared 200 times. Every request was served. A bot (an automated program) can do this nonstop, and every request adds load to Redis and the database.

In step 28 we limit the number of requests per IP per minute. An **IP** is the address of the computer sending the request.

**Now our API can** be called from a frontend at another address, only from websites we allow.

## Step 28: rate limit

In this step you will limit the number of requests from one client.

**What it is for:** one client (or bot) can't make the API slow for everyone.

**Problem:** at the end of step 27, all 200 requests from one terminal were served. One client could send thousands of requests per second.

| New term | Meaning |
| --- | --- |
| **rate limit** | a limit on the number of requests within a period of time. Like the rule "each person may take at most 3 free samples" |
| **429 Too Many Requests** | the status for "too many requests, try again later" |
| **proxy** | an intermediate server in front of our API (for example a load balancer) that forwards requests from clients |

We limit the number of requests **per IP per minute** with the `redis_rate` library. The counts are stored in Redis, so they stay correct even if there are several servers later.

**What to do:**

1. Terminal 1: press Ctrl+C to stop the server.
2. Terminal 2: add the library (the version used when these slides were tested):

```bash
go get github.com/go-redis/redis_rate/v10@v10.0.1
```

**Expected result** (`go: downloading ...` lines may appear too):

```text
go: added github.com/go-redis/redis_rate/v10 v10.0.1
```

3. **Create a new file** `internal/middleware/ratelimit.go` (this slide and the next).
4. Change `config.yaml` and `internal/config/config.go` (the "config" slide).
5. Change `cmd/api/main.go` (the "adding the middleware" slide).
6. Save every file. Terminal 2: `go mod tidy`, then run the server and try it.

**Create a new file** `internal/middleware/ratelimit.go`. Copy part 1, then paste part 2 (the next slide) below it.

**Part 1 of 2:**

@@code step28/internal/middleware/ratelimit.go 1-28@@

**Code that may look unfamiliar:**

- `RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig)`: this middleware receives the counter from `redis_rate` and the settings from the config.
- `redis_rate.PerMinute(cfg.PerMinute)`: the rule "at most N requests per minute". Created once, outside the per-request function.
- `c.ClientIP()`: the IP of the client that sent the request.
- `limiter.Allow(ctx, "api:"+c.ClientIP(), limit)`: asks Redis "may this pass?", and adds to the count at the same time. Each IP has its own count, named `api:<IP>`.
- `if err != nil { ... c.Next(); return }`: if Redis has a problem, it is logged with `logging.From` (including `request_id`), and the request is still served.

## Step 28: ratelimit.go (2/2)

**Part 2 of 2** (paste it below part 1, then save):

@@code step28/internal/middleware/ratelimit.go 29-41@@

**Code that may look unfamiliar:**

- `strconv.Itoa(n)`: turns a number into text, because header values must be text.
- `X-RateLimit-Limit`: the allowance per minute. `X-RateLimit-Remaining`: how much of it is left (`res.Remaining`).
- `res.Allowed == 0`: the allowance is used up, this request may not pass.
- `math.Ceil(res.RetryAfter.Seconds())`: how many seconds until the client may try again, rounded up. Sent in the `Retry-After` header.
- `c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", ...))`: remember step 26: record a 429 `AppError`, and `ErrorHandler` writes its JSON.
- `c.Abort()`: stops the chain, so the handler doesn't run.

## Step 28: config

Open `config.yaml`, insert the green lines at the very bottom, then save:

@@diff step27/config.yaml step28/config.yaml@@

Open `internal/config/config.go`. Three places (insert the green lines), then save:

@@diff step27/internal/config/config.go step28/internal/config/config.go@@

**Code that may look unfamiliar:**

- `rate.per_minute: 60`: an allowance of 60 requests per IP per minute.
- `PerMinute int`: a whole number, with the tag `mapstructure:"per_minute"`.
- `check(c.Rate.PerMinute >= 1, ...)`: a limit of 0 or less would reject every request, so the server refuses to start with such a value.

## Step 28: adding the middleware

Open `cmd/api/main.go`. Three places: import `redis_rate`, `SetTrustedProxies(nil)`, then the rate limit headers in `ExposeHeaders` and the 6th middleware. Insert the green lines, then save:

@@diff step27/cmd/api/main.go step28/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `r.SetTrustedProxies(nil)`: a proxy forwards the real client IP in the `X-Forwarded-For` header. By default Gin trusts that header from anyone, so a client could fake its IP and escape the limit. `nil` means "don't trust any proxy". (That is also what the `You trusted all proxies` warning shown at every server start was about.)
- `redis_rate.NewLimiter(rdb)`: creates a counter that stores its counts in our Redis (`rdb`).
- The rate limit is attached after CORS. A browser's preflight has already been answered by CORS, so it isn't counted.
- The three rate limit headers are added to `ExposeHeaders`, so JavaScript in the frontend may read them.

## Step 28: run the server

After every file is saved, tidy up `go.mod` in **Terminal 2**:

```bash
go mod tidy
```

**Expected result:** no output. Check the result:

```bash
grep -n 'redis_rate' go.mod
```

**Expected result:**

```text
9:	github.com/go-redis/redis_rate/v10 v10.0.1
```

(The line number `9` may differ.)

To see the result quickly, run the server with an allowance of only **3 requests per minute**. `APP_RATE_PER_MINUTE=3` in front of the command sets an env variable that overrides `rate.per_minute` in `config.yaml` (remember step 14), only for this command.

**Terminal 1 (server):**

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Expected result:**

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (7 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (7 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

- `(7 handlers)`: six middleware (the 6th is `RateLimit`), then the handler.
- The `You trusted all proxies` warning is **gone**, thanks to `r.SetTrustedProxies(nil)`.

**If your result is different:**

| What appears | What it means |
| --- | --- |
| `rate.per_minute must be at least 1 (got 0)` | the `rate:` section hasn't been added to `config.yaml` (or its spaces are wrong) |
| `cmd/api/main.go:12:2: no required module provides package github.com/go-redis/redis_rate/v10; to add it:` | the `go get` on the first slide of this step was skipped. Run `go get github.com/go-redis/redis_rate/v10@v10.0.1`, then `go run` again |

A real example of the first message:

```text
2026/12/31 08:37:10 config: invalid config:
rate.per_minute must be at least 1 (got 0)
exit status 1
```

## Step 28: run and try it (1/2)

**Terminal 2 (for trying it):** empty Redis first, so the count starts from zero:

```bash
redis-cli FLUSHALL
```

**Expected result:**

```text
OK
```

Then send the same request **four times**, quickly (within 20 seconds). The first request:

```bash
curl -si localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 2
X-Request-Id: 52dcec69c173d822
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

There are two new headers: `X-Ratelimit-Limit: 3` (the allowance per minute) and `X-Ratelimit-Remaining: 2` (what's left of it). (Go writes header names with a capital letter only at the start of each word, so `X-RateLimit-Limit` shows up as `X-Ratelimit-Limit`.)

Send the same command again, twice:

```bash
curl -si localhost:8080/products/1
```

```bash
curl -si localhost:8080/products/1
```

**Expected result:** the same as above, but with `X-Cache: HIT`, and `X-Ratelimit-Remaining` drops to `1`, then `0`. The second response:

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 4f2183d5259ccbab
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

## Step 28: run and try it (2/2)

The allowance is now `0`. Send it once more (the 4th request):

```bash
curl -si localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 8b11ed404d2518d3
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`429 Too Many Requests`: rejected before reaching the handler (there is no `X-Cache` header). `Retry-After: 20` means "try again in 20 seconds". The body is written by `ErrorHandler` from the 429 `AppError`.

| Request no. | Status | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- |
| 1 | 200 | 2 | |
| 2 | 200 | 1 | |
| 3 | 200 | 0 | |
| 4 | 429 | 0 | 20 |

**If your result is different:**

- If `X-Ratelimit-Remaining` doesn't drop as in the table, or the 4th request is still `200`, you sent them too slowly. An allowance of 3 per minute refills one every 20 seconds. Run `redis-cli FLUSHALL`, then send the four requests faster.
- `Retry-After` may be smaller than 20, if some time has already passed.
- If there are no `X-Ratelimit-...` headers at all, the server hasn't been restarted, or the `RateLimit` middleware isn't attached in `r.Use`.

## Step 28: how the rate limit works

```anim
{
  "title": "A limit of 3 per minute: the 4th request is refused",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "rl", "label": "RateLimit"},
    {"id": "redis", "label": "Redis"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "rl", "id": "r1", "label": "request 1"},
    {"from": "rl", "to": "redis", "id": "c1", "label": "count per IP"},
    {"from": "rl", "to": "h", "label": "`c.Next()`"},
    {"from": "rl", "to": "client", "id": "ok", "label": "2 left", "dashed": true},
    {"from": "client", "to": "rl", "id": "r4", "label": "request 4"},
    {"from": "rl", "to": "redis", "id": "c4", "label": "count per IP"},
    {"from": "rl", "to": "client", "id": "no", "label": "429", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "rl"], "edges": ["r1"], "token": {"edge": "r1", "label": "request"}, "text": "Every request goes through the rate limit middleware first."},
    {"nodes": ["rl", "redis"], "edges": ["c1"], "token": {"edge": "c1", "label": "IP"}, "text": "The count is kept in Redis per client IP (`c.ClientIP()`)."},
    {"nodes": ["h", "client"], "edges": ["rl>h", "ok"], "token": {"edge": "ok", "label": "200"}, "text": "There is allowance left: the handler runs, and `X-Ratelimit-Remaining` drops to 2."},
    {"nodes": ["client", "rl", "redis"], "edges": ["r4", "c4"], "token": {"edge": "r4", "label": "request"}, "text": "Requests 2 and 3 pass too (1 left, then 0), then the 4th request arrives."},
    {"nodes": ["rl", "client"], "edges": ["no"], "token": {"edge": "no", "label": "429"}, "text": "The allowance is used up: `c.Error` then `c.Abort()`. The handler does not run, and `ErrorHandler` answers 429."}
  ]
}
```

## Step 28: a fake IP and the key in Redis

Now pretend to come through a proxy, with a fake header `X-Forwarded-For: 1.2.3.4`. If the server trusted this header, we would get a new allowance as the IP `1.2.3.4`. In Terminal 2:

```bash
curl -si -H 'X-Forwarded-For: 1.2.3.4' localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
X-Request-Id: 07efc1953fee6119
Date: Thu, 31 Dec 2026 01:37:11 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

Still `429`. Because of `SetTrustedProxies(nil)`, that header is ignored, and `c.ClientIP()` keeps using the connection's real IP.

Look at the count in Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Expected result:**

```text
"rate:api:::1"
```

There is only **one** key, for our IP. `redis_rate` adds the prefix `rate:` in front of the name `api:<IP>` we use. `::1` is the IPv6 address for "this computer itself", and `127.0.0.1` is the IPv4 one. If your result is `"rate:api:127.0.0.1"`, that is also correct. There is no key for `1.2.3.4`.

Look at **Terminal 1**. The five requests above produced:

```text
time=2026-12-31T08:37:11.041+07:00 level=INFO msg=request request_id=52dcec69c173d822 method=GET path=/products/1 route=/products/:id status=200 latency=4.190597ms
time=2026-12-31T08:37:11.047+07:00 level=INFO msg=request request_id=b389d9dc60199bb2 method=GET path=/products/1 route=/products/:id status=200 latency=539.571µs
time=2026-12-31T08:37:11.052+07:00 level=INFO msg=request request_id=4f2183d5259ccbab method=GET path=/products/1 route=/products/:id status=200 latency=471.798µs
time=2026-12-31T08:37:11.057+07:00 level=WARN msg=request request_id=8b11ed404d2518d3 method=GET path=/products/1 route=/products/:id status=429 latency=215.418µs
time=2026-12-31T08:37:11.061+07:00 level=WARN msg=request request_id=07efc1953fee6119 method=GET path=/products/1 route=/products/:id status=429 latency=199.216µs
```

Three `INFO` lines with `status=200`, then two `WARN` lines with `status=429`. Rejected requests are still logged, because `Logger` is attached outside `RateLimit`.

## Step 28: headers for the browser

Back to the normal allowance, 60 per minute. **Terminal 1:** press Ctrl+C, then run it without `APP_RATE_PER_MINUTE`:

```bash
go run ./cmd/api
```

**Expected result:** the same as before, `(7 handlers)` then `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2:** empty Redis (the old count was made with an allowance of 3), then send a GET from `http://localhost:3000` like in step 27:

```bash
redis-cli FLUSHALL
curl -si -H 'Origin: http://localhost:3000' localhost:8080/products/1
```

**Expected result:**

```text
OK
HTTP/1.1 200 OK
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
Content-Type: application/json; charset=utf-8
Vary: Origin
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 6e066a4d7f25bb0e
Date: Thu, 31 Dec 2026 01:37:12 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

- `X-Ratelimit-Limit: 60`: the allowance from `config.yaml` again.
- `Access-Control-Expose-Headers` now holds four headers. JavaScript on `localhost:3000` may read the remaining allowance and `Retry-After`, for example to show "try again in 20 seconds".

The meaning of the `Retry-After` header is covered in [Golang Gin: Headers](#gin--header), and how limits work in [Rate Limit Concepts](#rate-limit--pengantar).

## Step 28: a flood of requests

The 200-request loop from the end of step 27, now with an allowance of 60 per minute. Empty Redis first, then copy the whole box at once into Terminal 2:

```bash
redis-cli FLUSHALL
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

**Expected result** (takes about 1 second):

```text
OK
     60 200
    140 429
```

Remember: the left number is the count, the right number is the status. The first 60 requests are served (`200`), the other 140 are rejected (`429`) before reaching the handler, so they put no load on the Redis cache or the database.

**If your result is different:** `61 200` and `139 429` are also correct. The allowance of 60 per minute refills little by little, one per second. If your loop runs longer than 1 second, it gets one extra.

## Step 28: a stuck Redis

What if Redis gets stuck? The rate limit uses Redis too. Copy all three lines at once into Terminal 2:

```bash
redis-cli FLUSHALL
redis-cli CLIENT PAUSE 5000 ALL
curl -si localhost:8080/products/1
```

**Expected result** (takes about 1 second):

```text
OK
OK
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 169ca0639774bc27
Date: Thu, 31 Dec 2026 01:37:13 GMT
Content-Length: 130

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:23:47.19884+07:00","updated_at":"2026-12-30T14:23:47.19884+07:00"}
```

The request is still served (`200`, straight from the database). There are no `X-Ratelimit-...` headers, because Redis didn't answer, so the count is unknown.

In **Terminal 1**:

```text
time=2026-12-31T08:37:13.459+07:00 level=WARN msg="rate limit failed" request_id=169ca0639774bc27 error="i/o timeout"
time=2026-12-31T08:37:13.685+07:00 level=WARN msg="cache get failed" request_id=169ca0639774bc27 key=toko:product:v1:1 error="i/o timeout"
time=2026-12-31T08:37:13.906+07:00 level=WARN msg="cache set failed" request_id=169ca0639774bc27 key=toko:product:v1:1 error="i/o timeout"
time=2026-12-31T08:37:13.906+07:00 level=INFO msg=request request_id=169ca0639774bc27 method=GET path=/products/1 route=/products/:id status=200 latency=899.452962ms
```

- The first line: `msg="rate limit failed"`, from `RateLimit`. Remember: if `limiter.Allow` fails, it is logged and `c.Next()` is still called.
- All four lines have the same `request_id` as the response header.

A rate limit must not take the API down just because Redis has a problem. Wait 5 seconds until Redis is running again before you continue.

## Step 28: but something is still missing

Anyone, without logging in, may change and delete products. **Try it yourself** in Terminal 2: delete the product Gula (id 5) created in step 26:

```bash
curl -si -X DELETE localhost:8080/products/5
```

**Expected result:**

```text
HTTP/1.1 204 No Content
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: c664938e5802f7c5
Date: Thu, 31 Dec 2026 01:37:19 GMT

```

Check the product:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/5
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

The product is deleted right away, without asking who is deleting it. A rate limit only limits the **number** of requests, not **who** sends them.

In step 29 we create **user accounts**: register and log in with passwords stored safely.

**Now our API can** reject clients that send too many requests, with the same rule on every server.

## Step 29: users, register, and login

In this step you will build user accounts: signing up (**register**) and signing in (**login**), with passwords stored safely.

**What it is for:** the shop needs to know **who** sends a request. Buyers need an account to shop, and admins need an account to change products.

**Remember: the data in our database.** After step 28 there are four products: 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti (Gula, id 5, was deleted in step 28). There are no users yet. If your data differs, your ids may differ: look at your product list with `curl -s localhost:8080/products`, then use your own ids whenever a command uses an id.

**Problem:** at the end of step 28, anyone could delete a product without logging in. The next few steps:

| Step | What is added |
| --- | --- |
| 29 (this one) | a `users` table, register, login with passwords hashed by bcrypt |
| 30 and 31 | a safer login: the answer always takes the same time, and a limit on login attempts |
| 32 | a JWT token at login, then a middleware that requires the token for POST, PUT, DELETE |

| New term | Meaning |
| --- | --- |
| **register** | creating a new account with an email and a password |
| **login** | proving "this is me" with an email and password that are already registered |
| **hash** | the result of "scrambling" a password into other text that can't be turned back. Explained on the "why bcrypt" slide |
| **bcrypt** | a way of making hashes that is made for passwords |

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the step 28 server.
2. Install the bcrypt library (next slide).
3. Create five new files, in order: the migration `00003_create_users.sql`, `internal/model/user.go`, `internal/repository/user.go`, `internal/service/auth.go`, `internal/handler/auth.go`. All their folders exist from earlier steps, so no `mkdir` is needed.
4. Change `cmd/api/main.go` in three places, then run `go mod tidy`.
5. Run the server, then try register and login from Terminal 2.

## Step 29: install bcrypt

In **Terminal 2**, in the `toko` folder:

```bash
go get golang.org/x/crypto/bcrypt@v0.62.0
```

`golang.org/x/crypto/bcrypt` is the bcrypt package made by the Go team. `@v0.62.0` is the version these slides were tested with, so your result is exactly the same.

**Expected result:** no output. The library was actually downloaded before, because another library uses it. That's why `go.mod` still marks it `// indirect` (meaning "used by another library, not by our code"). We tidy that mark with `go mod tidy` once all files are done (the "main.go" slide).

**If your result is different:** `go: go.mod file not found in current directory or any parent directory.` means you are not in the `toko` folder. Move to the `toko` folder with `cd` first, then try again.

## Step 29: the users table

**Create a new file** `internal/migrations/00003_create_users.sql`, then copy all of it:

@@code step29/internal/migrations/00003_create_users.sql@@

**Code that may look unfamiliar:**

- Remember: `-- +goose Up` and `-- +goose Down` are markers for goose (step 10). The `Up` part runs when the migration is applied, the `Down` part when it is rolled back.
- `BIGSERIAL PRIMARY KEY`: the `id` column holds a number that PostgreSQL fills in automatically (1, 2, 3, ...), and it is the unique marker of every row.
- `VARCHAR(255)`: text of at most 255 characters. `TEXT`: text without a length limit.
- `NOT NULL`: this column must be filled.
- `UNIQUE`: PostgreSQL refuses the same email twice. We will turn that refusal into a 409 answer.
- `TIMESTAMPTZ NOT NULL DEFAULT now()`: a date and time (with time zone). If it isn't given, PostgreSQL fills in the current time.
- The column is called `password_hash`, not `password`. Its content is explained two slides from now.

You don't have to run anything for this file. Remember: every `.sql` file in this folder is built into the program (`//go:embed *.sql` in `migrations.go`), and migrations that never ran are run automatically when the server starts.

## Step 29: the User model

**Create a new file** `internal/model/user.go`, then copy all of it:

@@code step29/internal/model/user.go@@

**Code that may look unfamiliar:**

- What is stored is not the password, but `PasswordHash`.
- `` `json:"-"` ``: a struct tag with the name `-` means this field **never** goes into JSON. So the password hash is never sent to the client.
- `binding:"required,email"`: the email must be given and must look like an email (an `@` and a domain name).
- `binding:"required,min=8,max=72"`: the password is 8 to 72 characters. `max=72` because bcrypt only reads the first 72 bytes of a password.
- `errors.New("email already registered")`: makes one error value with a fixed message. Remember: this is called a **sentinel**, like `ErrNotFound` in `product.go`. Other code can check for it with `errors.Is(err, model.ErrEmailTaken)`.
- `User` has no `gorm` tags. Remember: since step 10 tables are created by migrations, so GORM only needs to match field names with column names (`PasswordHash` with `password_hash`).

## Step 29: why bcrypt

Just read this, no need to try it.

**Passwords must never be stored as they are.** If the database leaks, every password leaks with it. What is stored is a **hash** made by **bcrypt**. A real example from our run (you will see your own at the end of this step):

| | Content of the `password_hash` column |
| --- | --- |
| Real password | `rahasia123` (not stored) |
| What bcrypt stores | `$2a$10$tywx0Qc7oxRaDk/82YNISO8HSqEC8YA91Ol941bDqQSjzWSeDyrIy` |

- A hash is **one way**: it can't be turned back into the password.
- At login, bcrypt scrambles the typed password the same way, then compares the result with the stored hash.
- Every hash uses a **salt**, a random extra added before scrambling. So two users with the same password get different hashes. Your hash will also surely differ from the example above.
- `$10$` is the **cost** (amount of work): bcrypt is slow on purpose (about 50 ms), so an attacker can't try millions of passwords per second.

## Step 29: the user repository

**Create a new file** `internal/repository/user.go`, then copy all of it:

@@code step29/internal/repository/user.go@@

**Code that may look unfamiliar:**

- The pattern is the same as the product repository (steps 6 and 9): the `UserRepository` interface lists the methods, then the `gormUserRepo` struct fulfils it with GORM.
- `NewGormUser(db) UserRepository`: a constructor function. Its result has the interface type, so other code doesn't need to know there is GORM behind it.
- `func (r *gormUserRepo) Create(...)`: Remember: writing `(r *gormUserRepo)` before the function name makes this function a **method** of `gormUserRepo`.
- `u *model.User` and `Create(u)`: Remember: `*` means pointer. GORM writes the new `ID` straight into the real user, so after `Create`, `u.ID` holds the id from the database.
- `r.db.WithContext(ctx)`: Remember: the query is cancelled too if its request is cancelled.
- `errors.Is(err, gorm.ErrDuplicatedKey)`: checks "is this error because of duplicate data?" (the email already exists, because of `UNIQUE`). If so, return our sentinel, `model.ErrEmailTaken`.
- `Where("email = ?", email).First(&u)`: finds the first row with the same email. GORM safely replaces the `?` with the value of `email`. See [Golang GORM: Query](#gorm--query).
- `gorm.ErrRecordNotFound`: GORM's error when no row exists. It becomes `model.ErrNotFound`, like in the product repository.

`gorm.ErrDuplicatedKey` only appears when GORM is opened with `TranslateError: true` (we add it in `main.go` soon). Without it, the error is a raw message from PostgreSQL.

## Step 29: the auth service (1/2)

**Create a new file** `internal/service/auth.go`. Copy part 1, then paste part 2 (next slide) below it.

**Part 1 of 2:**

@@code step29/internal/service/auth.go 1-42@@

**Code that may look unfamiliar:**

- `apperror.New(http.StatusUnauthorized, "invalid_login", ...)`: Remember: `AppError` (step 26) is an error that already carries the status, code, and message for the client. Status **401 Unauthorized** means "you haven't proven who you are".
- `var errBadLogin = ...` outside a function: made once when the program starts, then used many times.
- `bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)`: makes the hash and its salt in one go. `[]byte(...)` turns text into a sequence of bytes, the form bcrypt asks for. `bcrypt.DefaultCost` is 10 (the `$10$` in the hash).
- `string(hash)`: turns the bytes back into text, so it can be stored in the `password_hash` column.
- `strings.ToLower(in.Email)`: the email is stored in lowercase, so `Budi@Example.com` and `budi@example.com` count as the same.
- `s.users.Create(ctx, &u)`: Remember: `&u` passes the address of `u`, so the repository can fill in `u.ID`.
- `errors.Is(err, model.ErrEmailTaken)`: the repository returns the sentinel. The service knows what it means for the client, so the service turns it into a 409 `AppError`. Status **409 Conflict** means "clashes with data that already exists". The original cause is kept in the last parameter (`err`).
- `return u, nil`: Remember: this function returns two values. `nil` in the error position means "no error".

## Step 29: the auth service (2/2)

**Part 2 of 2** (paste it below part 1, then save):

@@code step29/internal/service/auth.go 44-57@@

**Code that may look unfamiliar:**

- `s.users.ByEmail(ctx, strings.ToLower(in.Email))`: finds the user by the lowercase email, the same as at register.
- `bcrypt.CompareHashAndPassword(hash, password)`: compares the typed password with the stored hash. The result is `nil` when they match, and an error when they don't. So `!= nil` means "wrong password".
- An unregistered email and a wrong password both return `errBadLogin`. If the messages were different ("no such email" or "wrong password"), an attacker could find out which emails are registered.

## Step 29: the handler (1/2)

**Create a new file** `internal/handler/auth.go`. Copy part 1, then paste part 2 (next slide) below it.

**Part 1 of 2:**

@@code step29/internal/handler/auth.go 1-39@@

**Code that may look unfamiliar:**

- Remember: `Register(r gin.IRouter)` attaches the routes, like `ProductHandler.Register` (step 8). `r.Group("/auth")` adds the prefix `/auth`, so the routes are `POST /auth/register` and `POST /auth/login`.
- Remember: `c.ShouldBindJSON(&in)` reads the JSON body into `in` and checks the `binding` rules at the same time.
- `c.Error(err).SetType(gin.ErrorTypeBind)`: records the error and marks it as "error reading the input". Remember: `ErrorHandler` (step 25) turns it into a 400.
- `c.Request.Context()`: the request's context, passed on to the service.
- `c.JSON(http.StatusCreated, u)`: answers 201 with the user data. `PasswordHash` is left out, because of the `json:"-"` tag.

## Step 29: the handler (2/2)

**Part 2 of 2** (paste it below part 1, then save):

@@code step29/internal/handler/auth.go 41-53@@

**Code that may look unfamiliar:**

- `login` has the same shape as `register`, it just calls `h.svc.Login` and answers 200.
- `gin.H{"message": "login ok", "user": u}`: Remember: `gin.H` is a map for building JSON. The result is `{"message":"login ok","user":{...}}`.
- The handler only does `c.Error(err)` and `return`. **`ErrorHandler` doesn't need to change at all**: the 409 and 401 errors already carry their own status and code. This is what the `AppError` from step 26 is for.

## Step 29: main.go

Open `cmd/api/main.go`. Three places change, all in the `main` function. For each box: find the place with **Where**, delete the red lines, write the green lines. Then save.

@@diff step28/cmd/api/main.go step29/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `&gorm.Config{ TranslateError: true, }`: the GORM config struct now has one field filled in. `TranslateError: true` makes GORM turn PostgreSQL errors into GORM errors that can be checked, for example `gorm.ErrDuplicatedKey`. The comma after `true` is required in Go when the `}` is on the next line.
- `handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))`: wiring from the inside out: the user repository first, then the service that uses it, then the handler that uses the service.
- `authH.Register(r)`: attaches the `/auth/register` and `/auth/login` routes.
- There is no line for the `users` table: the migration creates it.

Finally, tidy `go.mod`. In **Terminal 2**, in the `toko` folder:

```bash
go mod tidy
```

**Expected result:** no output. `go mod tidy` reads every import in our code, then tidies `go.mod`. Because `auth.go` now uses bcrypt directly, the `golang.org/x/crypto v0.62.0` line moves to the first `require` block, without the `// indirect` mark.

## Step 29: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
time=2026-12-30T14:22:50.269+07:00 level=INFO msg="migrate: OK    up 00003_create_users.sql (73.23ms)"
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (7 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (7 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (7 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Look at two things:

- The first line: `migrate: OK    up 00003_create_users.sql`. The `users` table was just created. When you restart the server later, this line doesn't appear again, because the migration is already recorded.
- Two new routes at the bottom: `POST /auth/register` and `POST /auth/login`.

**If your result is different:**

- `cmd/api/main.go:72:19: undefined: handler.NewAuthHandler`: the code calls a function that doesn't exist yet. Usually `internal/handler/auth.go` wasn't created or wasn't saved. Another name that is `undefined` means another file was skipped.
- `open database: failed to connect ... connect: connection refused`: PostgreSQL isn't running. Remember: how to check it is in step 9.

## Step 29: try register

In steps 29 to 36 (the login part) we write the address `127.0.0.1:8080`, not `localhost:8080`. It means the same: your own computer, and both may be used. The difference is that the name `localhost` is sometimes answered through the IPv6 address `::1`. Rate limits count per address, so in these steps we need an address that is certain, so your results match the slides.

Run these in **Terminal 2**, in order.

1. Register Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"id":1,"email":"budi@example.com"} [201]
```

A new user with `"id":1`. Notice: there is no password or hash in the response.

2. Register the same email again (exactly the same command):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"error":{"code":"email_taken","message":"email already registered"}} [409]
```

`UNIQUE` in the table refuses it, then the repository and the service turn it into 409 `email_taken`.

3. A badly written email, and a password that is too short:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"bukan-email","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

The `binding` rules in `AuthInput` work: `email` fails the `email` rule, `password` fails the `min=8` rule.

**If your result is different:** if number 2 answers `{"error":{"code":"internal","message":"something went wrong"}} [500]`, then `TranslateError: true` isn't in `main.go` yet. Terminal 1 shows the cause: `level=ERROR msg="request failed" ... error="ERROR: duplicate key value violates unique constraint \"users_email_key\" (SQLSTATE 23505)"`. Without `TranslateError`, GORM doesn't turn this error into `gorm.ErrDuplicatedKey`, so the repository doesn't recognize it. Add the line, restart the server, then try again with another email.

## Step 29: try login

Still in **Terminal 2**:

4. Log in with the right password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

5. A wrong password, then an email that isn't registered:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salah12345"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"siapa@example.com","password":"salah12345"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

These two answers are **exactly the same**, as planned: from the answer, an attacker can't tell whether the email is registered.

6. Register Ani with capital letters, then log in with different capital letters:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"Ani@Example.com","password":"rahasia456"}'
```

```text
{"id":3,"email":"ani@example.com"} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ANI@example.com","password":"rahasia456"}'
```

```text
{"message":"login ok","user":{"id":3,"email":"ani@example.com"}} [200]
```

- The email is stored as `ani@example.com`, and logging in with `ANI@example.com` still works.
- Ani's id is `3`, not `2`. The second register that failed (409) in number 2 already used sequence number 2. PostgreSQL doesn't reuse sequence numbers, and that is normal.

In **Terminal 1** you will also see a few red lines from GORM, for example `record not found` (on the login with an unregistered email) and `duplicate key value violates unique constraint` (on the duplicate register). Those are only GORM notes, not server errors. The answers are still 401 and 409 as above.

## Step 29: look at the users table

Look at the `users` table with psql. Run this in **Terminal 2**. The database address in this command is the same as `dsn` in `config.yaml`:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c "SELECT id, email, password_hash FROM users;"
```

**Expected result** (your `password_hash` values will surely differ, because the salt is random):

```text
 id |      email       |                        password_hash                         
----+------------------+--------------------------------------------------------------
  1 | budi@example.com | $2a$10$tywx0Qc7oxRaDk/82YNISO8HSqEC8YA91Ol941bDqQSjzWSeDyrIy
  3 | ani@example.com  | $2a$10$KVpDPytzszhJDNWHlay1v.UiPn2L/dDcXrAed5hBNcWMipHwy5v7W
(2 rows)
```

Look at the `password_hash` column: only bcrypt hashes starting with `$2a$10$`, no real password.

Summary of step 29:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` Budi | 201 | `{"id":1,"email":"budi@example.com"}` |
| register Budi again | 409 | `{"error":{"code":"email_taken",...}}` |
| register `bukan-email` / `123` | 400 | `validation_failed`, `email` and `min=8` |
| login Budi, right password | 200 | `{"message":"login ok","user":{...}}` |
| login with a wrong password, or an unregistered email | 401 | `{"error":{"code":"invalid_login",...}}` (exactly the same) |
| register `Ani@Example.com` | 201 | `{"id":3,"email":"ani@example.com"}` |

**If your result is different:** `psql: command not found` means the psql program isn't installed or isn't on your PATH. Remember: how to install and use psql is in step 9.

## Step 29: but there is still a shortcoming

The answers are the same, but **how long they take** is different. **Try it yourself** in Terminal 2, with the same server still running. Copy this whole box at once:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada:  %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

| Part | Meaning |
| --- | --- |
| `for i in 1 2 3; do ... done` | repeat the commands inside three times |
| `-o /dev/null` | throw away the response body, we don't need it |
| `-w 'budi salah: %{time_total}s\n'` | print how long the request took in seconds, after a label (`budi salah` = "budi, wrong password", `tidak ada` = "doesn't exist") |

**Expected result** (your numbers may differ a little, but the pattern is the same):

```text
budi salah: 0.054229s
tidak ada:  0.001477s
budi salah: 0.061002s
tidak ada:  0.002679s
budi salah: 0.058204s
tidak ada:  0.001188s
```

- `budi salah` (registered email, wrong password): about 0.05 seconds (50 ms), because bcrypt runs.
- `tidak ada` (unregistered email): about 0.002 seconds (2 ms), because the service returns right away without bcrypt.
- An attacker doesn't need to read the message: measuring the time is enough to know which emails are registered. Guessing like this is called a **timing attack**.

In step 30 login always runs bcrypt, so it always takes the same time.

**Now our API can** register users and check passwords safely.

## Step 30: login always takes the same time

In this step you will make a login with an unregistered email take as long as a login with a wrong password.

**What it is for:** an attacker can't measure the answer time to find out which emails are registered in our shop. A list of customer emails is valuable data, for example for email scams.

**Problem:** at the end of step 29, a wrong password took about 50 ms (bcrypt runs), while an unregistered email took only about 2 ms (bcrypt is skipped).

**The idea:** if the email isn't found, still run bcrypt once, with a **fake hash** (the hash of a password nobody has). The comparison result is thrown away. What matters is that the time is the same as with a wrong password.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Open `internal/service/auth.go`. Three places change (next slide): the `AuthService` struct, the `NewAuthService` function, and the `Login` method. For each box: find the place with **Where**, delete the red lines, write the green lines.
3. Save. No other file changes, and no `go get` is needed.

## Step 30: a fake hash

@@diff step29/internal/service/auth.go step30/internal/service/auth.go@@

**Code that may look unfamiliar:**

- `dummyHash []byte`: a new field that keeps the fake hash. `[]byte` is a sequence of bytes, the form of the hash bcrypt produces.
- `dummy, err := bcrypt.GenerateFromPassword(...)` in `NewAuthService`: the fake hash is made **once**, when the server starts. If it were made at every login, `GenerateFromPassword` would add even more time.
- `bcrypt.DefaultCost`: Remember: cost 10, the same as real user hashes. With a different cost, the time would be different too.
- `panic(err)`: stops the program with an error message. Here it can only happen if the password is longer than 72 bytes. That would be a mistake in our own code, so it's better to find out when the server starts.
- `&AuthService{users: users, dummyHash: dummy}`: fills two fields at once, by name.
- `_ = bcrypt.CompareHashAndPassword(s.dummyHash, ...)`: runs the comparison with the fake hash. Remember: `_ =` means "the result is not used on purpose". The login still fails with `errBadLogin` on the next line.

## Step 30: run it and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines and the product routes are shortened):

```text
...
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (7 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

The same as step 29, but without the `migrate: OK` line: migration `00003` already ran.

**Terminal 2 (for trying it):** run the same measuring loop as at the end of step 29:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada:  %{time_total}s\n' -X POST 127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

**Expected result** (your numbers may differ a little):

```text
budi salah: 0.053748s
tidak ada:  0.051903s
budi salah: 0.053297s
tidak ada:  0.051414s
budi salah: 0.053829s
tidak ada:  0.053457s
```

Look at the `tidak ada` numbers: before about 0.002 seconds, now about 0.05 seconds, the same as `budi salah`. From the answer time, an attacker can no longer tell registered and unregistered emails apart.

**If your result is different:** if `tidak ada` is still about 0.002 seconds, the running server still has the old code. Click Terminal 1, press Ctrl+C, run `go run ./cmd/api` again, then repeat the loop.

## Step 30: the answers are still right

Still in **Terminal 2**. Log in with an email that isn't registered:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"siapa@example.com","password":"salah12345"}'
```

**Expected result:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

Then log in as Budi with the right password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

The answers are the same as in step 29: the fake hash only adds time, it doesn't change the result.

The log in **Terminal 1** also shows how long each request took (`latency=`). Every login now takes about 50 ms, for example:

```text
time=2026-12-30T14:37:02.140+07:00 level=WARN msg=request request_id=ca10b8d12963f3cc method=POST path=/auth/login route=/auth/login status=401 latency=53.110845ms
time=2026-12-30T14:37:02.196+07:00 level=WARN msg=request request_id=1f97a68e4535e91d method=POST path=/auth/login route=/auth/login status=401 latency=51.531816ms
```

## Step 30: but there is still a shortcoming (1/2)

An attacker can still **guess passwords** many times. **Try it yourself** in Terminal 2, with the same server still running.

First, **wait one minute**, so the general rate limit from step 28 (60 requests per minute per IP) is full again. Then send 70 password guesses for Budi's account from the address `127.0.0.1`. Copy this whole box at once:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
```

| Part | Meaning |
| --- | --- |
| `$(seq 70)` | the numbers 1 to 70, so the loop runs 70 times |
| `-w '%{http_code}\n'` | print only the status, one per line |
| `"...tebakan$i..."` | the body uses double quotes, so `$i` is replaced by the guess number (`tebakan1`, `tebakan2`, ...; `tebakan` = "guess"). The quotes inside the JSON are written `\"` |
| `\| sort \| uniq -c` | sort all statuses, then count how many times each status appears |

**Expected result** (the numbers may differ by one or two):

```text
     63 401
      7 429
```

63 guesses were checked (401, wrong password). Only 7 were refused (429), by the general rate limit from step 28. That limit was made for reading products, not for login.

**If your result is different:** if there are far more than 7 `429`s, you didn't wait a full minute, so part of the allowance was already used by earlier requests. Wait one minute, then try again.

## Step 30: but there is still a shortcoming (2/2)

Now send 70 more guesses, this time from the address **`[::1]`**. `::1` is the IPv6 address of the same computer (like `127.0.0.1`, but the IPv6 version). In a URL, an IPv6 address is written inside square brackets. To the server this looks like **another IP**, so we use it to pretend to be a second attacker:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -X POST 'http://[::1]:8080/auth/login' \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
```

**Expected result:**

```text
     63 401
      7 429
```

From the new IP, another 63 guesses were checked. Look at the counters in Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Expected result:**

```text
rate:api:::1
rate:api:127.0.0.1
```

There is one counter per IP: `rate:api:::1` (the prefix `rate:api:` followed by the address `::1`) and `rate:api:127.0.0.1`. Every new IP gets a new allowance. An attacker with 100 IPs could try about 6000 passwords per minute on the same account.

In step 31 login gets two limits of its own: a much stricter one per IP, and one per email.

**Now our API can** answer failed logins in the same time, whatever the reason.

## Step 31: limiting login attempts

In this step you will limit login attempts: per IP, and per email.

**What it is for:** guessing passwords one by one (**brute force**) becomes so slow that it is no longer worth it.

**Problem:** at the end of step 30, one IP could guess about 60 passwords per minute, and every new IP got a new allowance.

Now login is protected by three limits at once:

| Limit | Counted per | Allowance per minute | Stops |
| --- | --- | --- | --- |
| general (step 28) | IP | 60 | one client flooding every route |
| login | IP | 10 | one IP trying many emails or passwords |
| login per email | email | 5 | many IPs attacking **one** and the same **account** |

The per-email limit is the most important one: the attacker may switch IPs as often as they like, the count stays with the same email.

| New term | Meaning |
| --- | --- |
| **brute force** | guessing a password by trying a huge number of possibilities, one by one |

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Change six files, in order, following the next slides: `config.yaml`, `internal/config/config.go`, `internal/middleware/ratelimit.go`, `internal/service/auth.go` (two slides), `internal/handler/auth.go`, and `cmd/api/main.go`.
3. For each box: find the place with **Where**, delete the red lines, write the green lines. Save each file when you're done with it.
4. No `go get` is needed: the `redis_rate` library has been installed since step 28.

## Step 31: config

Open `config.yaml`, then add two lines in the `rate:` section:

@@diff step30/config.yaml step31/config.yaml@@

**Code that may look unfamiliar:**

- `login_per_minute: 10`: the login allowance per IP, 10 times per minute.
- `login_email_per_minute: 5`: the login allowance per email, 5 times per minute.
- Remember: in YAML, the spaces at the start of a line decide the section. Both new lines start with two spaces, lined up with `per_minute`, so they belong to the `rate:` section.

Then open `internal/config/config.go`. Two places change: the `RateConfig` struct and the `Validate` method:

@@diff step30/internal/config/config.go step31/internal/config/config.go@@

**Code that may look unfamiliar:**

- Remember: `` `mapstructure:"login_per_minute"` `` tells Viper which key in `config.yaml` fills this field. So `rate.login_per_minute` goes into `Rate.LoginPerMinute`, and can be overridden by the env `APP_RATE_LOGIN_PER_MINUTE`.
- Remember: `check(condition, message)` is a helper function inside `Validate` (step 15). If the condition is `false`, the message is collected, and the server refuses to start.
- `&&` means "and": both new limits must be at least 1. The `check(...)` call is written on two lines because it's long. Go allows that as long as the first line ends with a comma.

## Step 31: RateLimit with a name

The `RateLimit` middleware now takes a **name** and its own allowance, so one function can be used for more than one limit. Open `internal/middleware/ratelimit.go`. Three places change:

@@diff step30/internal/middleware/ratelimit.go step31/internal/middleware/ratelimit.go@@

**Code that may look unfamiliar:**

- The `"toko/internal/config"` import is removed, because `RateLimit` no longer takes a `config.RateConfig`. Remember: Go refuses imports that aren't used.
- `name string, perMinute int`: two new parameters replace `cfg config.RateConfig`. Example use: `RateLimit(limiter, "login", 10)`.
- `name+":"+c.ClientIP()`: the `+` sign joins text. The result is for example `login:127.0.0.1`. Remember: `redis_rate` adds the prefix `rate:`, so the key in Redis becomes `rate:login:127.0.0.1`. The `api` and `login` counts are separate.
- `strconv.Itoa(perMinute)`: turns a number into text for the `X-RateLimit-Limit` header. This header now shows the allowance of the limit that applies (60 or 10).

## Step 31: the per-email limit (1/2)

The per-email limit can't be built in a middleware, because the email is only known after the JSON body is read. Its place is the service. Open `internal/service/auth.go`. The first four places: the imports, the `AuthService` struct, and the `NewAuthService` function:

@@diff step30/internal/service/auth.go step31/internal/service/auth.go hunks=1-4@@

**Code that may look unfamiliar:**

- `"github.com/go-redis/redis_rate/v10"`: the same rate limit library as the middleware (step 28). `"toko/internal/config"` and `"toko/internal/logging"`: our own packages.
- `limiter *redis_rate.Limiter`: the allowance counter that keeps its counts in Redis. It is given by `main.go`, so the service and the middleware use the same limiter.
- `emailLimit redis_rate.Limit`: the rule for the allowance, for example "5 per minute".
- `redis_rate.PerMinute(rate.LoginEmailPerMinute)`: makes an "N times per minute" rule from the number in the config.
- `return &AuthService{ ... }` written over several lines: one field per line, each ending with a comma. It means exactly the same as writing everything on one line.

## Step 31: the per-email limit (2/2)

The last two places in the same file: the start of the `Login` method, and the new `allowLogin` method at the very bottom of the file. Save after this.

@@diff step30/internal/service/auth.go step31/internal/service/auth.go hunks=5-6@@

**Code that may look unfamiliar:**

- `email := strings.ToLower(in.Email)`: the lowercase email is kept in a variable, because it is used twice (for the limit and for finding the user). So `Budi@Example.com` is counted under the same key as `budi@example.com`.
- `s.allowLogin(ctx, email)` is called **before** finding the user and before bcrypt. Refused guesses put no load on the database and the CPU.
- `s.limiter.Allow(ctx, "login:email:"+email, s.emailLimit)`: records one attempt for the key `login:email:<email>`, then answers "still allowed or not". Remember: in Redis it becomes `rate:login:email:<email>`.
- `res.Allowed == 0`: the allowance is used up. The answer is a 429 `AppError` with a new code, `too_many_attempts`. The code differs from `rate_limited`, so a client app can show the right message, for example "wait a moment before trying to log in again".
- `logging.From(ctx).Warn(...)`: Remember: the logger from the context (step 23), so the log carries the `request_id`. If Redis has a problem, it is logged and the login is still served (`return nil`), just like `RateLimit`.
- Registered email or not, the count is the same. So this limit doesn't reveal which emails are registered either.

## Step 31: handler and main.go

Open `internal/handler/auth.go`. The `Register` method takes a middleware just for the login route:

@@diff step30/internal/handler/auth.go step31/internal/handler/auth.go@@

**Code that may look unfamiliar:**

- `loginLimit gin.HandlerFunc`: a parameter whose type is a middleware. Remember: a Gin middleware is a `func(c *gin.Context)` function.
- `g.POST("/login", loginLimit, h.login)`: a middleware can be attached to **just one route** by writing it before the handler. It means: run `loginLimit` first, then `h.login`. The `/register` route doesn't get it.

Then open `cmd/api/main.go`. Two places in the `main` function:

@@diff step30/cmd/api/main.go step31/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `limiter := redis_rate.NewLimiter(rdb)`: one limiter is made once, then used for all three limits (general, login per IP, and per email in the service).
- `service.NewAuthService(repository.NewGormUser(db), limiter, cfg.Rate)`: the service now takes the limiter and the rate config.
- `middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute)`: the same general limit as before, now with the name `api`.
- `authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute))`: makes the login-per-IP middleware, then gives it to `Register`. So `POST /auth/login` goes through two rate limits: the general one (`api`) from `r.Use`, then its own (`login`).

## Step 31: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines and the product routes are shortened):

```text
...
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Look at `(8 handlers)` on the login route, one more than the other routes: that is the `loginLimit` middleware attached to this route only.

**If your result is different:** if you forgot to change `main.go`, the server doesn't start and Go shows errors like these (a real example):

```text
# toko/cmd/api
cmd/api/main.go:72:57: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository)
	want (repository.UserRepository, *redis_rate.Limiter, config.RateConfig)
cmd/api/main.go:92:52: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, config.RateConfig)
	want (*redis_rate.Limiter, string, int)
cmd/api/main.go:97:17: not enough arguments in call to authH.Register
	have (*gin.Engine)
	want (gin.IRouter, gin.HandlerFunc)
```

`not enough arguments` means too few parameters were given. The `have` line is what you gave, the `want` line is what the function asks for. Open `main.go` at that line number, then compare it with the After box on the previous slide.

## Step 31: try the per-email limit

Run these in **Terminal 2**, in order, without long pauses in between.

1. Six wrong guesses for Budi's account from `127.0.0.1`. Copy the whole box at once:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan12$i\"}"
done
```

**Expected result:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

The first 5 guesses are checked (401). The 6th is refused with `too_many_attempts`: the allowance of 5 per minute for Budi's email is used up.

2. Now log in with the **right** password, from another IP, `[::1]`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 'http://[::1]:8080/auth/login' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} [429]
```

From another IP, even with the right password, Budi's account stays locked for a while. Switching IPs doesn't help an attacker. The price: the real Budi also has to wait a little. We try again two slides from now.

**If your result is different:** if all six guesses answer `401`, the running server still has the step 30 code. Restart the server in Terminal 1 (Ctrl+C, then `go run ./cmd/api`), wait one minute, then try again.

## Step 31: try the login limit per IP

3. Still from `127.0.0.1`, six more logins, this time to different emails (`user1@example.com` to `user6@example.com`):

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' [%{http_code}]\n' -X POST http://127.0.0.1:8080/auth/login \
    -H 'Content-Type: application/json' \
    -d "{\"email\":\"user$i@example.com\",\"password\":\"tebakan123\"}"
done
```

**Expected result:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

Every new email has its own allowance, but the IP `127.0.0.1` has already tried to log in 10 times (6 for Budi, 4 here). The login limit per IP refuses it, this time with the code `rate_limited`.

4. One more login, with `-i` so the response headers are shown too:

```bash
curl -i -X POST http://127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"user7@example.com","password":"tebakan123"}'
```

**Expected result:**

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Limit: 10
X-Ratelimit-Remaining: 0
X-Request-Id: 5b34905a5b3fc107
Date: Wed, 30 Dec 2026 07:40:06 GMT
Content-Length: 63

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`X-Ratelimit-Limit: 10` shows which limit was hit: the login limit per IP (10 per minute), not the general one (60). `Retry-After: 6` means "try again in 6 seconds": the allowance of 10 per minute refills one every 6 seconds.

5. Look at all the counters in Redis. `| sort` sorts the result lines, so the order is the same as on the slide:

```bash
redis-cli --scan --pattern 'rate:*' | sort
```

**Expected result:**

```text
rate:api:127.0.0.1
rate:api:::1
rate:login:127.0.0.1
rate:login:::1
rate:login:email:budi@example.com
rate:login:email:user1@example.com
rate:login:email:user2@example.com
rate:login:email:user3@example.com
rate:login:email:user4@example.com
```

There are three kinds of counters: `rate:api:` (general, per IP), `rate:login:` (login, per IP), and `rate:login:email:` (login, per email). `user5` and `user6` have no counter: their requests were already refused by the middleware before reaching the service.

**If your result is different:** extra keys are leftovers from earlier tries (for example from step 30) that haven't expired yet. That's fine: Redis deletes them by itself after about a minute.

## Step 31: other routes are not locked

6. Login from `127.0.0.1` is limited right now, but other routes are not locked. Read product 1 from the same IP:

```bash
curl -i 127.0.0.1:8080/products/1
```

**Expected result** (the date and `X-Ratelimit-Remaining` may differ):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 46
X-Request-Id: dadb4e7b982b1cf0
Date: Wed, 30 Dec 2026 07:40:06 GMT
Content-Length: 132

{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"}
```

`200 OK` with `X-Ratelimit-Limit: 60`: only the general limit applies here.

7. **Wait 15 seconds**, then repeat Budi's correct login from `[::1]` (the same command as number 2):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 'http://[::1]:8080/auth/login' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

The allowance of 5 per minute refills one every 12 seconds. After 15 seconds, the real Budi can log in again. For an attacker, that means only 5 guesses per minute for one account, from any number of IPs.

**If your result is different:** if it is still `429 too_many_attempts`, wait a few more seconds, then try again.

## Step 31: but there is still a shortcoming

Login is safe now, but it **doesn't give anything** that can be used in the next request. **Try it yourself** in Terminal 2. **Wait one minute** first, so the login allowance is full again.

1. Log in as Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result:**

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} [200]
```

The login response only contains "login ok" and the user data. There is nothing that can be sent again in the next request to prove "I'm logged in".

2. Add a Keju (cheese) product, **without** anything from that login:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Keju","price":30000}'
```

**Expected result:**

```text
{"id":6,"name":"Keju","price":30000,"created_at":"2026-12-30T14:41:21.538652+07:00","updated_at":"2026-12-30T14:41:21.538652+07:00"} [201]
```

3. Delete that Keju product (id 6):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/6
```

**Expected result:**

```text
 [204]
```

`POST` and `DELETE` without logging in still give **201** and **204**. Login and the product routes aren't connected at all yet.

**If your result is different:** if Keju got another id (for example 7), you added another product before. That's not wrong: delete it with your id.

In step 32 login gives a **token**, and the write routes require that token.

**Now our API can** stop password guessing, both from one IP and from many IPs attacking one account.

## Step 32: JWT token

In this step you will hand out a token at login, then require that token for POST, PUT, and DELETE.

**What it is for:** only users who have logged in may add, change, and delete products.

**Problem:** at the end of step 31, login only answers "login ok", and `POST /products` without logging in still works. HTTP doesn't remember anything between requests, so the next request (for example `DELETE /products/3`) can't prove that its sender has logged in.

The fix is a **token**, something like a concert wristband. When login succeeds, the server gives a token. The client sends that token in the `Authorization` **header** on every following request, with the prefix `Bearer ` ("carrier"):

```text
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

```anim
{
  "title": "Login hands out a token, the Auth middleware checks it",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "login", "label": "login"},
    {"id": "auth", "label": "Auth"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "login", "label": "email + password"},
    {"from": "login", "to": "client", "label": "token", "dashed": true},
    {"from": "client", "to": "auth", "label": "Bearer token"},
    {"from": "auth", "to": "auth", "label": "check token"},
    {"from": "auth", "to": "h", "label": "`c.Next()`"},
    {"from": "auth", "to": "client", "label": "401", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client", "login"], "edges": ["client>login"], "token": {"edge": "client>login", "label": "login"}, "text": "The client logs in with email and password."},
    {"nodes": ["login", "client"], "edges": ["login>client"], "token": {"edge": "login>client", "label": "token"}, "text": "Login succeeds: the server hands out a token, like a concert wristband."},
    {"nodes": ["client", "auth"], "edges": ["client>auth"], "token": {"edge": "client>auth", "label": "token"}, "text": "The next request, for example `POST /products`, sends the token in the `Authorization` header."},
    {"nodes": ["auth"], "edges": ["auth>auth"], "text": "The `Auth` middleware checks the token's signature and expiry."},
    {"nodes": ["auth", "h"], "edges": ["auth>h"], "token": {"edge": "auth>h", "label": "user_id"}, "text": "Valid token: the user ID is stored with `c.Set(\"user_id\", ...)`, then `c.Next()` passes on to the handler."},
    {"nodes": ["auth", "client"], "edges": ["auth>client"], "token": {"edge": "auth>client", "label": "401"}, "text": "No token, or an invalid one: answer 401, and the handler never runs."}
  ]
}
```

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Install the JWT library with `go get` (next slide).
3. Change `config.yaml` and `internal/config/config.go`.
4. Change `internal/service/auth.go` (two slides), create the new file `internal/middleware/auth.go`, then change `internal/handler/product.go`, `internal/handler/auth.go`, and `cmd/api/main.go`.
5. Run `go mod tidy`, then prepare a **secret** in Terminal 1 before running the server.

## Step 32: what a JWT is

A **JWT** (*JSON Web Token*) is a token that holds data plus a **signature**.

| New term | Meaning |
| --- | --- |
| **claims** | the data inside the token, for example the user ID and the expiry time |
| **secret** | a secret key only the server knows, used to make the signature |
| **signature** | a code computed from the token's content and the secret. If the content changes even slightly, the signature no longer matches and the token is rejected |
| **expiry** | a token is only valid until a certain time, here 15 minutes |

Install the JWT library. In **Terminal 2**, in the `toko` folder:

```bash
go get github.com/golang-jwt/jwt/v5@v5.4.0
```

**Expected result:**

```text
go: upgraded github.com/golang-jwt/jwt/v5 v5.3.1 => v5.4.0
```

`upgraded ... v5.3.1 => v5.4.0` means this library was already in `go.mod` (version 5.3.1, used by another library), and is now raised to the version these slides were tested with. We tidy its `// indirect` mark with `go mod tidy` on the "main.go" slide.

Then open `config.yaml` and add an `auth:` section at the very bottom:

@@diff step31/config.yaml step32/config.yaml@@

**Code that may look unfamiliar:**

- `auth:` without spaces in front: a new section, lined up with `rate:`.
- `secret: "ganti-dengan-rahasia-panjang"` ("replace with a long secret"): this value is only an **example**. `config.yaml` goes into Git, so anyone who reads the repo can see it. The real secret is set through the env var `APP_AUTH_SECRET`.
- `token_ttl: 15m`: the token lifetime, 15 minutes. **TTL** (*time to live*) means "how long it may live".

## Step 32: the secret is checked at start

Anyone who knows the secret can make fake tokens, for example "I'm user 1". So `Validate` from step 15 gets three new rules. Open `internal/config/config.go`. Four places change:

@@diff step31/internal/config/config.go step32/internal/config/config.go@@

**Code that may look unfamiliar:**

- `Auth AuthConfig` with the tag `mapstructure:"auth"`: Remember: this tag connects the `auth:` section in `config.yaml` with the `AuthConfig` struct.
- `TokenTTL time.Duration`: Remember: Viper turns the text `15m` into a duration of 15 minutes.
- `const exampleSecret = "..."`: a **constant**, a fixed value that can't change while the program runs. It is exactly the same as the example in `config.yaml`.
- `c.Auth.Secret != exampleSecret`: `!=` means "not equal to". The server refuses to start if the secret is still the example.
- `len(c.Auth.Secret) >= 32`: `len` counts the characters. A short secret is easy to guess by trying many possibilities.
- `c.Auth.TokenTTL > 0`: tokens without a sensible lifetime must not be made.

## Step 32: making and checking tokens (1/2)

Open `internal/service/auth.go`. `AuthService` now keeps the auth config, and `Login` returns a token instead of a user. The first six places:

@@diff step31/internal/service/auth.go step32/internal/service/auth.go hunks=1-6@@

**Code that may look unfamiliar:**

- `"strconv"`, `"time"`: standard Go packages for turning numbers into text, and for time. `"github.com/golang-jwt/jwt/v5"`: the JWT library we just installed. In the code it is called `jwt`.
- `cfg config.AuthConfig`: a new field holding the secret and the token lifetime, filled from the new `NewAuthService` parameter.
- `Login(...) (string, error)`: Login now returns **text** (the token), not a `model.User`. That's why every `return model.User{}, err` inside `Login` becomes `return "", err`. `""` is empty text.

## Step 32: making and checking tokens (2/2)

The last place in the same file: the end of `Login`, then two new methods below it. Save after this.

@@diff step31/internal/service/auth.go step32/internal/service/auth.go hunks=7@@

**Code that may look unfamiliar:**

- `return s.newToken(u.ID)`: if the password is right, make a token for this user.
- `jwt.RegisteredClaims{...}`: the standard content of a JWT. `Subject` (written `sub` in the token) holds the user ID as text, `IssuedAt` (`iat`) the creation time, `ExpiresAt` (`exp`) the expiry time.
- `strconv.FormatInt(userID, 10)`: turns the number `1` into the text `"1"` (base 10).
- `jwt.NewNumericDate(now.Add(s.cfg.TokenTTL))`: the current time plus 15 minutes, in the form JWT uses.
- `jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))`: makes a token with the **HS256** signing method, then signs it with the secret. The result is the token text.
- `jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {...}, ...)`: reads the token, checks its signature and expiry, then fills `claims`. The unnamed function in the middle tells the library which secret to check with. `any` means "a value of any type".
- `jwt.WithValidMethods([]string{"HS256"})`: rejects tokens that use another signing method. Without it, an attacker could send a token with a method we don't expect.
- `jwt.WithExpirationRequired()`: rejects tokens without an `exp`. Such a token would be valid forever.
- `strconv.ParseInt(claims.Subject, 10, 64)`: turns the text `"1"` back into a number. Remember: the result is two values, the number and an error, and both are returned directly.

The functions of this library are explained in more detail in [Golang JWT: Setup & Making Tokens](#jwt--membuat-token) and [Golang JWT: Verifying Tokens](#jwt--verifikasi).

## Step 32: the Auth middleware

**Create a new file** `internal/middleware/auth.go`, then copy all of it:

@@code step32/internal/middleware/auth.go@@

**Code that may look unfamiliar:**

- `c.GetHeader("Authorization")`: reads the `Authorization` header of the request. If it isn't there, the result is empty text.
- `strings.CutPrefix(text, "Bearer ")`: if the text starts with `Bearer `, removes that prefix and returns the rest (the token) with `ok` set to `true`. If it doesn't start with `Bearer `, `ok` is `false`.
- `!ok || token == ""`: `||` means "or". If there is no `Bearer ` prefix, or the token is empty, answer 401 `login required`.
- `auth.ParseToken(token)`: checks the token with the service. If it fails (wrong signature, expired, or broken), answer 401 `invalid or expired token`.
- `c.Set("user_id", userID)`: stores the user ID in the Gin context, so the handlers after it can read it with `c.GetInt64("user_id")`.
- `c.Next()`: Remember: continue to the next middleware or handler.
- `unauthorized(c, message)`: the helper function below it. Remember: it works like the rate limit in step 28: record an `AppError` with `c.Error`, then `c.Abort()` so the handler doesn't run. `ErrorHandler` writes the JSON.

## Step 32: only for the write routes

A middleware can be attached to **just one route** by writing it before the handler. Open `internal/handler/product.go`, then change the `Register` method:

@@diff step31/internal/handler/product.go step32/internal/handler/product.go n=1@@

**Code that may look unfamiliar:**

- `auth gin.HandlerFunc`: a new parameter, holding the `Auth` middleware from `main.go`.
- `g.POST("", auth, h.create)`: run `auth` first, then `h.create`. GET doesn't get `auth`, so it stays open to everyone.

Then open `internal/handler/auth.go`. The `login` handler now sends the token:

@@diff step31/internal/handler/auth.go step32/internal/handler/auth.go n=1@@

**Code that may look unfamiliar:**

- `token, err := h.svc.Login(...)`: the result of `Login` is now the token text, so it is called `token`, not `u`.
- `gin.H{"token": token}`: the login response becomes `{"token":"eyJ..."}`.

## Step 32: main.go

Open `cmd/api/main.go`. Three places in the `main` function: the auth service is kept in a variable so it can be used twice, CORS allows the `Authorization` header, and the `Auth` middleware is given to the product routes.

@@diff step31/cmd/api/main.go step32/cmd/api/main.go n=1@@

**Code that may look unfamiliar:**

- `authSvc := service.NewAuthService(..., cfg.Auth)`: the auth service is now used twice: by the auth handler (for login) and by the `Auth` middleware (for checking tokens).
- `AllowHeaders: []string{"Content-Type", "Authorization"}`: Remember: CORS (step 27). A frontend in the browser may now send the `Authorization` header.
- `h.Register(r, middleware.Auth(authSvc))`: makes the `Auth` middleware, then gives it to the product routes.

Finally, tidy `go.mod`. In **Terminal 2**:

```bash
go mod tidy
```

**Expected result:** no output. The `github.com/golang-jwt/jwt/v5 v5.4.0` line is now in the first `require` block, without `// indirect`.

**If your result is different:** if you forgot to change `main.go`, the server can't be compiled (a real example):

```text
# toko/cmd/api
cmd/api/main.go:73:94: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository, *redis_rate.Limiter, config.RateConfig)
	want (repository.UserRepository, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
cmd/api/main.go:97:13: not enough arguments in call to h.Register
	have (*gin.Engine)
	want (gin.IRouter, gin.HandlerFunc)
```

## Step 32: run the server without a secret

The server now needs a safe secret. First try it without one, so you see the check working.

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the server refuses to run):

```text
2026/12/30 14:42:16 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
exit status 1
```

Two rules fail at once: the secret is still the example, and it is only 28 characters long.

Try again with a secret that is too short. Writing `NAME=value` before `go run` sets the env var for that command only:

```bash
APP_AUTH_SECRET=rahasia go run ./cmd/api
```

**Expected result:**

```text
2026/12/30 14:42:16 config: invalid config:
auth.secret must be at least 32 characters (got 7)
exit status 1
```

The server refuses to run, and the message points straight at what to fix.

## Step 32: prepare a secret, then run

Make a random secret 64 characters long, then keep it in the env var `APP_AUTH_SECRET`. Still in **Terminal 1 (server)**:

```bash
export APP_AUTH_SECRET=$(openssl rand -hex 32)
```

| Part | Meaning |
| --- | --- |
| `openssl rand -hex 32` | makes 32 random bytes, written as 64 letters and digits (`0-9`, `a-f`) |
| `$(...)` | runs the command inside, then uses its result in that spot |
| `export NAME=value` | keeps the env var in this terminal. Every following command **in this terminal** reads it, including `go run` |

**Expected result:** no output. Check its length (`${#NAME}` counts the characters in the env var):

```bash
echo ${#APP_AUTH_SECRET}
```

**Expected result:**

```text
64
```

Now run the server as usual:

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (8 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (8 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (8 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Product `POST`, `PUT`, and `DELETE` now have `(8 handlers)`: one extra from the `Auth` middleware. `GET` stays at 7.

**If your result is different:**

- `openssl: command not found`: openssl isn't installed. Use random text of your own, at least 32 characters, for example `export APP_AUTH_SECRET=isi-dengan-kalimat-acak-buatanmu-yang-panjang-sekali`.
- `auth.secret is still the example` appears again: `export` was run in another terminal. An env var only applies in the terminal where it was made. Run `export` in Terminal 1, then `go run` in Terminal 1 too.
- If you close Terminal 1 and open it again, the env var is gone. Run `export` again. The secret will be different, so old tokens stop working: just log in again.

## Step 32: log in and keep the token

**Terminal 2 (for trying it):** log in as Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (your token will surely differ):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E"} [200]
```

We will send this token in several of the next requests. So you don't have to paste it again and again, keep it in the env var `TOKEN`:

1. Select the text between `"token":"` and the closing quote `"`, that is from `eyJ...` up to just before `"}`. Don't copy the quotes.
2. Copy it (in a terminal usually **Ctrl+Shift+C**, or right-click then Copy).
3. In **Terminal 2**, type `export TOKEN=`, paste your token right after it (no space), then press Enter. It looks like this, **but use your own token**, because its value surely differs from the example:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E
```

Check its content:

```bash
echo "$TOKEN"
```

**Expected result:** your whole token printed on one line, starting with `eyJ` and containing exactly two dots. Example:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkl8E
```

From now on, every command that says `$TOKEN` uses this token. The env var `TOKEN` only exists in Terminal 2. If you close that terminal, log in again and repeat the `export`.

## Step 32: anyone can read the token's content

A token has three parts separated by dots: the **header** (the signing method), the **payload** (the content, the claims), and the **signature**. The middle part is only written in **base64** (a way of writing data as letters and digits), not locked. Read it in **Terminal 2**:

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

| Part | Meaning |
| --- | --- |
| `cut -d. -f2` | cuts the text at every dot (`-d.`), then takes part 2 (`-f2`), the payload |
| `base64 -d` | turns base64 writing back into the original text |

**Expected result** (your numbers differ):

```text
{"sub":"1","exp":1798617437,"iat":1798616537}
```

- `"sub":"1"`: the token belongs to user 1, Budi.
- `exp` and `iat`: the expiry time and the creation time, in seconds since 1 January 1970. They are 900 seconds apart, the 15 minutes from `token_ttl`.
- Anyone holding the token can read its content. So **don't put secret data** in a JWT. What others can't do is **change** it, because the signature would no longer match.

**If your result is different:** if `base64: invalid input` is added at the end, the content is still readable. That message appears because the base64 inside a JWT doesn't use `=` signs at the end. Just ignore it.

## Step 32: try with and without a token (1/2)

Still in **Terminal 2**, in order.

1. Add a product **without** a token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

The `Auth` middleware refuses, because there is no `Authorization` header. The handler never runs.

2. The same request, **with** the token. The extra `-H "Authorization: Bearer $TOKEN"` sends a header containing your token. Notice the **double** quotes around this header: only inside double quotes is `$TOKEN` replaced by the env var's value.

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Expected result:**

```text
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:42:17.383398+07:00","updated_at":"2026-12-30T14:42:17.383398+07:00"} [201]
```

With the token, the Mentega (butter) product is created with id 7.

**If your result is different:**

- `invalid or expired token` right after logging in: usually the token wasn't copied completely, or the quotes were copied too. Run `echo "$TOKEN"` again, compare it with the login response, then repeat the `export`.
- `invalid or expired token` after more than 15 minutes: the token really has expired. Log in again, then `export TOKEN=...` with the new token.
- Still `login required` even though you used `$TOKEN`: the env var `TOKEN` is empty, for example because `export` was run in another terminal. `echo "$TOKEN"` will print an empty line.

## Step 32: try with and without a token (2/2)

3. Change the token slightly: replace its last 3 characters with `xyz`. Writing `${TOKEN%???}` means "the content of `TOKEN` without its last 3 characters" (each `?` stands for one character). Look at the result first:

```bash
echo "${TOKEN%???}xyz"
```

**Expected result:** your token, ending in `xyz`. Example:

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDM3LCJpYXQiOjE3OTg2MTY1Mzd9.ytrYi_GWqZvrn1w_0-L5FZkIRLuaH7WY4s5wwyPkxyz
```

Then send that changed token to update product 7:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer ${TOKEN%???}xyz" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega Murah","price":1000}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

A token changed even slightly is rejected right away, because the signature doesn't match.

4. The real token, but without the `Bearer ` prefix:

```bash
curl -s -w ' [%{http_code}]\n' -X PUT 127.0.0.1:8080/products/7 \
  -H "Authorization: $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega Murah","price":1000}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Without the `Bearer ` prefix, `strings.CutPrefix` finds no token, so it counts as not logged in.

5. Read product 7 without a token:

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/7
```

**Expected result:**

```text
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:42:17.383398+07:00","updated_at":"2026-12-30T14:42:17.383398+07:00"} [200]
```

GET stays open to everyone, and the name is still `Mentega`: both PUTs really weren't run.

| Header sent | Answer |
| --- | --- |
| no `Authorization` | 401 `login required` |
| `Authorization: <token>` without `Bearer ` | 401 `login required` |
| `Bearer` + a changed token | 401 `invalid or expired token` |
| `Bearer` + an expired token | 401 `invalid or expired token` (next slide) |
| `Bearer` + the real token | the handler runs |

## Step 32: an expired token

A token lives 15 minutes. So we don't have to wait that long, we run the server with a token lifetime of **1 second**.

1. **Terminal 1:** press Ctrl+C, then run the server with an extra env var. `APP_AUTH_SECRET` doesn't need to be written again, because it was already `export`ed in this terminal:

```bash
APP_AUTH_TOKEN_TTL=1s go run ./cmd/api
```

**Expected result:** the same as before, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** log in again:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2NTM5LCJpYXQiOjE3OTg2MTY1Mzh9.bLRL0sVWI1wbXCs4odT6ftooaZuMncWoMRFKADlH3SA"} [200]
```

3. Keep this new token the same way: `export TOKEN=` then paste **your token**:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2NTM5LCJpYXQiOjE3OTg2MTY1Mzh9.bLRL0sVWI1wbXCs4odT6ftooaZuMncWoMRFKADlH3SA
```

4. Delete product 7 with that token. Copying the token surely took more than 1 second, so it has already expired:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer $TOKEN"
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

An expired token is rejected with the same message as a changed token. Product 7 is not deleted.

5. Put the server back to the normal token lifetime. **Terminal 1:** press Ctrl+C, then:

```bash
go run ./cmd/api
```

Then in **Terminal 2**, log in as Budi again (the same login command as number 2), and `export TOKEN=...` with the new token. This token is valid for 15 minutes, and is used in the next step.

## Step 32: but there is still a shortcoming

Anyone may register. **Try it yourself** in Terminal 2: sign up as a new user, `iseng@example.com` (*iseng* = "prankster"), then delete the Mentega product (id 7) with that user's token.

1. Sign up:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Expected result:**

```text
{"id":4,"email":"iseng@example.com"} [201]
```

2. Log in as iseng:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NDQxLCJpYXQiOjE3OTg2MTY1NDF9.STz4hDRYP-b2RwZgeHBAR6SNFmZL4R4dXUKFiQRkJCc"} [200]
```

3. Keep this token in **another** env var, `TOKEN_ISENG`, so `TOKEN` (Budi's) isn't overwritten. Paste **your token**:

```bash
export TOKEN_ISENG=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NDQxLCJpYXQiOjE3OTg2MTY1NDF9.STz4hDRYP-b2RwZgeHBAR6SNFmZL4R4dXUKFiQRkJCc
```

4. Delete product 7 with iseng's token, then read product 7:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/7 \
  -H "Authorization: Bearer $TOKEN_ISENG"
```

```text
 [204]
```

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/7
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

The product really was deleted. A token only proves "this user has logged in", not "this user may change products". In a real shop, buyers must not change the product list.

In step 33 we give every user a **role**: a regular buyer or an admin. Only admins may write products.

**Now our API can** limit data changes to users who have logged in, with a secret that is checked when the server starts.

## Step 33: the admin role

In this step you will give every user a **role**: `customer` (a buyer) or `admin`. Only admins may add, change, and delete products.

**What it is for:** to tell "logged in" apart from "allowed to do this". In step 32, the freshly registered user `iseng@example.com` could delete products. Now they can still log in, but only admins can change products.

There are two different answers for two different problems:

| Status | Meaning | Example |
| --- | --- | --- |
| `401 Unauthorized` | "who are you?": not logged in, or the token isn't valid | `POST /products` without a token |
| `403 Forbidden` | "I know who you are, but you're not allowed" | a customer trying `DELETE /products/4` |

How: a `role` column in the `users` table, the role goes into the token, then a new middleware `RequireAdmin` checks it.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Create the new migration file `00004_add_user_role.sql`.
3. Change `internal/model/user.go`, `internal/service/auth.go` (two slides), `internal/middleware/auth.go`, `internal/handler/product.go`, and `cmd/api/main.go`.
4. Run the server, then make Budi an admin with psql (on the "the first admin" slide).

## Step 33: a role column through a migration

**Create a new file** `internal/migrations/00004_add_user_role.sql`, then copy all of it:

@@code step33/internal/migrations/00004_add_user_role.sql@@

**Code that may look unfamiliar:**

- `ALTER TABLE users ADD COLUMN role ...`: changes the existing `users` table by adding a `role` column. Existing data isn't lost.
- `VARCHAR(20) NOT NULL DEFAULT 'customer'`: text of at most 20 characters, required. Existing users and every new user automatically become `customer`.
- `CHECK (role IN ('customer', 'admin'))`: the database refuses any other value, even if some code has a typo. `IN (...)` means "one of this list".
- `ALTER TABLE users DROP COLUMN role`: the `Down` part, which removes the column again if the migration is rolled back.

Remember: the number `00004` is higher than the last migration (`00003`), so goose runs it automatically when the server starts.

## Step 33: model and register

Open `internal/model/user.go`. The `User` struct gets a `Role` field, and the role names are written once as constants:

@@diff step32/internal/model/user.go step33/internal/model/user.go@@

**Code that may look unfamiliar:**

- `Role string` with the tag `json:"role"`: the role is sent in responses, for example `"role":"customer"`.
- `const ( RoleCustomer = "customer"; RoleAdmin = "admin" )`: two constants at once. Other code writes `model.RoleAdmin`, not `"admin"`, so a typo is caught at compile time.

Then open `internal/service/auth.go` and find the `Register` method. Register always creates a customer:

@@diff step32/internal/service/auth.go step33/internal/service/auth.go hunks=1@@

**Code that may look unfamiliar:**

- `Role: model.RoleCustomer`: a new user is always a customer. The client can't pick its own role, because `AuthInput` has no `role` field.

## Step 33: the role inside the token

Still in `internal/service/auth.go`. So the middleware doesn't have to ask the database on every request, the role is written into the token too. The next two places, then save:

@@diff step32/internal/service/auth.go step33/internal/service/auth.go hunks=2-3@@

**Code that may look unfamiliar:**

- `type claims struct { Role string ...; jwt.RegisteredClaims }`: our own token content. `jwt.RegisteredClaims` is written without a field name: this is called **embedding**. All its fields (`Subject`, `ExpiresAt`, ...) become fields of `claims` too, so `c.Subject` can be used directly.
- `` `json:"role"` ``: inside the token, the role is written with the key `role`, next to `sub`, `exp`, `iat`.
- `newToken(u model.User)`: now takes the whole user (not just the ID), so it can write both the ID and the role.
- `c := claims{ Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{...} }`: fills a struct with an embedded field. The embedded field is filled using its type name (`RegisteredClaims:`).
- `ParseToken(token string) (int64, string, error)`: now returns **three** values: the ID, the role, and an error. On failure, `return 0, "", err`.
- `id, err := strconv.ParseInt(...)` then `return id, c.Role, err`: turns `sub` into a number, then returns all three.

The role in the token can't be faked: if `"customer"` were changed to `"admin"`, the signature would no longer match.

## Step 33: the RequireAdmin middleware

Open `internal/middleware/auth.go`. `Auth` now stores the role too, and there is a new middleware `RequireAdmin` below it. Three places:

@@diff step32/internal/middleware/auth.go step33/internal/middleware/auth.go@@

**Code that may look unfamiliar:**

- `"toko/internal/model"`: a new import, to use `model.RoleAdmin`.
- `userID, role, err := auth.ParseToken(token)`: takes the three values from `ParseToken`.
- `c.Set("role", role)`: stores the role in the Gin context, next to `user_id`.
- `c.GetString("role")`: reads the stored `role` as text. If it isn't there, the result is empty text.
- `RequireAdmin` is attached **after** `Auth`, so when it runs, the role is already filled in. If the user isn't an admin, it records a 403 `AppError` then calls `c.Abort()`.

## Step 33: routes and main.go

The product write routes get two middlewares, in order. Open `internal/handler/product.go` and change the `Register` method:

@@diff step32/internal/handler/product.go step33/internal/handler/product.go n=1@@

**Code that may look unfamiliar:**

- `auth, admin gin.HandlerFunc`: two parameters with the same type, the type written once at the end.
- `g.POST("", auth, admin, h.create)`: runs `auth` (logged in?), then `admin` (an admin?), then `h.create`. The order matters: `admin` needs the role stored by `auth`.

Then open `cmd/api/main.go`, in the `main` function:

@@diff step32/cmd/api/main.go step33/cmd/api/main.go n=1@@

**Code that may look unfamiliar:**

- `middleware.RequireAdmin()`: makes the admin middleware, then gives it to `Register` as the third parameter.

## Step 33: run the server

**Terminal 1 (server):** Remember: `APP_AUTH_SECRET` is still stored in this terminal since step 32.

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
time=2026-12-30T14:45:35.595+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (4.42ms)"
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (7 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (7 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (9 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (9 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (9 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (7 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

- `migrate: OK    up 00004_add_user_role.sql`: the `role` column was just added.
- The product write routes now have `(9 handlers)`: `Auth` and `RequireAdmin` were added.

**If your result is different:**

- `auth.secret is still the example from config.yaml`: this Terminal 1 doesn't have `APP_AUTH_SECRET` (for example, the terminal was just opened). Repeat `export APP_AUTH_SECRET=$(openssl rand -hex 32)` from step 32.
- `internal/middleware/auth.go:22:18: assignment mismatch: 2 variables but auth.ParseToken returns 3 values` (a real example): `ParseToken` already returns three values, but `Auth` in `middleware/auth.go` wasn't changed yet. Do the "the RequireAdmin middleware" slide.

## Step 33: customers are refused with 403

Run these in **Terminal 2**, in order.

1. Register a new user, Citra:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"citra@example.com","password":"citra12345"}'
```

**Expected result:**

```text
{"id":5,"email":"citra@example.com","role":"customer"} [201]
```

A new user automatically gets `"role":"customer"`.

2. Log in as iseng. Iseng's token from step 32 doesn't contain a role yet, so we ask for a new token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"iseng@example.com","password":"iseng12345"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.G_KA8keuz-kLyxs00RvPIWSOPdsy4G9BzAX7eFn1Hls"} [200]
```

Copy that token, then keep it in `TOKEN_ISENG` (paste **your token**, not this example):

```bash
export TOKEN_ISENG=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiI0IiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.G_KA8keuz-kLyxs00RvPIWSOPdsy4G9BzAX7eFn1Hls
```

3. Read the token's content. Remember: `cut -d. -f2` takes the middle part of the token, `base64 -d` turns it back into text:

```bash
echo "$TOKEN_ISENG" | cut -d. -f2 | base64 -d
```

**Expected result:**

```text
{"role":"customer","sub":"4","exp":1798617636,"iat":1798616736}
```

The token now carries `"role":"customer"`.

4. Iseng tries to delete product 4 (Roti):

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/4 \
  -H "Authorization: Bearer $TOKEN_ISENG"
```

**Expected result:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

The token is valid (it passes `Auth`), but it isn't an admin, so `RequireAdmin` answers **403**. Roti is not deleted.

## Step 33: Budi isn't an admin yet either

5. Log in as Budi, then keep the token in `TOKEN`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.BFVWhNCwFCFX6B1b13rM8Z53ZRDq03y5m_NyGF3XHWE"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.BFVWhNCwFCFX6B1b13rM8Z53ZRDq03y5m_NyGF3XHWE
```

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

**Expected result:**

```text
{"role":"customer","sub":"1","exp":1798617636,"iat":1798616736}
```

Budi is still a `customer` too: the migration gave every existing user the role `customer`.

6. Budi tries to add a product:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Expected result:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Now **nobody** can add products. We need a first admin.

## Step 33: the first admin

If every new user is a customer, where does the first admin come from? **Not** through the API, for example "the first user is automatically admin" or a `role` field at register: whoever registers first could become admin.

The safe way: the server owner changes it directly in the database, because only they have access to it. Run this in **Terminal 2**. The `-c` option may be written twice: the first command changes Budi's role, the second shows all users:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';" \
  -c "SELECT id, email, role FROM users ORDER BY id;"
```

**Expected result:**

```text
UPDATE 1
 id |       email       |   role   
----+-------------------+----------
  1 | budi@example.com  | admin
  3 | ani@example.com   | customer
  4 | iseng@example.com | customer
  5 | citra@example.com | customer
(4 rows)
```

- `UPDATE 1`: one row changed.
- Budi is now `admin`, the others stay `customer`.

**If your result is different:** `UPDATE 0` means no row matched. Check the spelling of the email in your command (it must be lowercase, exactly `budi@example.com`).

7. Try adding the product again with Budi's **old** token (the same command as number 6):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Expected result:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Still 403! The old token still contains `"role":"customer"`, and a token doesn't change by itself. The role is read from the token, not from the database. So Budi has to **log in again**.

## Step 33: log in again as admin

8. Log in as Budi again (the same login command as number 5):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.twnx09uLdXBIV8pTFi2pWipKa7NIha8nTlyazTdtUEg"} [200]
```

Keep this **new** token in `TOKEN`, replacing the old one (paste **your token**):

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.twnx09uLdXBIV8pTFi2pWipKa7NIha8nTlyazTdtUEg
```

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

**Expected result:**

```text
{"role":"admin","sub":"1","exp":1798617636,"iat":1798616736}
```

The new token contains `"role":"admin"`.

9. Add the Mentega product with the new token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Mentega","price":25000}'
```

**Expected result:**

```text
{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-30T14:45:36.324488+07:00","updated_at":"2026-12-30T14:45:36.324488+07:00"} [201]
```

Admins may write products. Mentega gets id 8 (id 7 was used by the Mentega that iseng deleted in step 32).

10. With no token at all, delete product 4:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/4
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Without a token it's still **401**, not 403: `Auth` runs first and refuses it before `RequireAdmin`.

## Step 33: the database guards the role too

11. Try to set an unknown role directly in the database:

```bash
psql "postgres://toko:toko@localhost:5432/toko" \
  -c "UPDATE users SET role = 'superadmin' WHERE email = 'citra@example.com';"
```

**Expected result** (the `DETAIL` content is shortened):

```text
ERROR:  new row for relation "users" violates check constraint "users_role_check"
DETAIL:  Failing row contains (5, citra@example.com, $2a$10$aDIaasj4LR5Dj1eMusnAzu6DlN8g6s6869J5o.ciDOEJ7QWzwZvoe, 2026-12-30 14:45:36.077146+07, superadmin).
```

The `CHECK` from the migration refuses it. Citra's role stays `customer`.

| What you see | Meaning |
| --- | --- |
| iseng: 403 | logged in, but not an admin |
| Budi's old token still 403 | the role is read from the token, so a role change only applies after logging in again |
| the new token contains `"role":"admin"`, then 201 | admins may write products |
| 401 without a token, 403 for a customer | two different problems, two different answers |
| `violates check constraint` | the `CHECK` in the migration guards the content of the `role` column |

## Step 33: but there is still a shortcoming (1/2)

The rate limit from step 28 counts **per IP**. What if Budi and Ani work in the same office, on one Wi-Fi? On the internet, they show up with the same IP. **Try it yourself**, with a very small limit so it shows quickly: 3 requests per minute.

1. **Terminal 2:** log in as Ani, then keep the token in `TOKEN_ANI`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Expected result** (your token differs):

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.GppnhKzfVCktpI3mUwTKAUvoRknxP-0w61BwN9VwPkQ"} [200]
```

```bash
export TOKEN_ANI=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3NjM2LCJpYXQiOjE3OTg2MTY3MzZ9.GppnhKzfVCktpI3mUwTKAUvoRknxP-0w61BwN9VwPkQ
```

2. **Wait one minute**, so the rate limit counts from the earlier requests run out.
3. **Terminal 1:** press Ctrl+C, then run the server with a limit of 3 requests per minute. Remember: `NAME=value` in front of `go run` only applies to that command:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Expected result:** the same as on the "run the server" slide, without the `migrate` line, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

## Step 33: but there is still a shortcoming (2/2)

4. **Terminal 2:** Budi reads product 1 three times with his token. `-o /dev/null` throws the body away, so only the label and the status are printed:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi: %{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
done
```

**Expected result:**

```text
budi: 200
budi: 200
budi: 200
```

5. Then Ani reads product 1 **once**, with her own token:

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN_ANI" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

6. Look at the count in Redis:

```bash
redis-cli --scan --pattern 'rate:*'
```

**Expected result:**

```text
rate:api:127.0.0.1
```

Ani has only sent one request, yet she is refused right away, because Budi used up the allowance. There is only **one** count per IP, whoever the sender is.

**If your result is different:** if Budi already gets `429` before the third request, the old count hasn't run out yet. Wait another minute, then repeat numbers 4 and 5.

In step 34 we count the allowance **per user** for logged-in users, and still per IP for guests.

**Now our API can** tell buyers and admins apart, so only admins may change products.

## Step 34: rate limit per user

In this step you will count the request allowance **per user** for logged-in users, and keep counting **per IP** for guests.

**What it is for:** users sharing the same IP (one office, one Wi-Fi, one mobile network) don't use up each other's allowance. Like at the end of step 33: Budi used up the allowance, and Ani got the 429.

**The ordering problem:** the rate limit runs for **every** route, at the start of the middleware chain (`r.Use`). But `Auth` from step 32 is only attached to the write routes, at the end of the chain. So when the rate limit runs, nobody knows who sent the request yet.

The solution: split `Auth` into two middlewares.

| Middleware | Attached to | Its job |
| --- | --- | --- |
| `Authenticate` | every route, before the rate limit | "who are you?" If there's a valid token, store the ID and role. Without the header, continue as a **guest** |
| `RequireLogin` | the write routes | "you must be logged in." If there's no user ID yet, answer 401 |

`RequireAdmin` from step 33 stays the same.

| New term | Meaning |
| --- | --- |
| **guest** | a request without an `Authorization` header, from someone who isn't logged in |

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Replace the whole content of `internal/middleware/auth.go` (two slides).
3. Change `internal/middleware/ratelimit.go`, `cmd/api/main.go`, and one comment in `config.yaml`.
4. Run the server, then try it with Budi's and Ani's tokens.

## Step 34: Authenticate and RequireLogin (1/2)

Almost all of `internal/middleware/auth.go` changes, so it's easier to rewrite it. Open that file, **delete all of its content**, then copy part 1. Part 2 is on the next slide.

**Replace the whole content** of `internal/middleware/auth.go`. **Part 1 of 2:**

@@code step34/internal/middleware/auth.go 1-38@@

**Code that may look unfamiliar:**

- `Authenticate` replaces `Auth`. It's almost the same, with one addition at the start.
- `header := c.GetHeader("Authorization")` then `if header == "" { c.Next(); return }`: without the header, the request continues straight away as a guest. GET products stays open.
- Remember: `strings.CutPrefix(header, "Bearer ")` removes the `Bearer ` prefix and returns the rest (the token) plus `ok`. `ok` is `false` if the header doesn't start with `Bearer `.
- `auth.ParseToken(token)`: the function from step 32 (in step 33 it also returns the role). It checks the token's signature and age, then returns the user ID, the role, and an error.
- There is a header but it isn't `Bearer ...`, or the token is wrong or expired: still 401 `invalid or expired token`, even on a GET route. A client sending a broken token should find out, not be quietly treated as a guest.
- Remember: `c.Set("user_id", userID)` and `c.Set("role", role)` store the ID and role for the middlewares and handlers that come after.

## Step 34: Authenticate and RequireLogin (2/2)

**Part 2 of 2** (paste it below part 1, then save):

@@code step34/internal/middleware/auth.go 40-68@@

**Code that may look unfamiliar:**

- `RequireLogin` only checks one thing: has `Authenticate` filled in `user_id`?
- `if _, ok := c.Get("user_id"); !ok { ... }`: `c.Get` returns two values: the stored value and `ok` (whether it exists). The value isn't used (`_`); what matters is `ok`. If it's missing, answer 401 `login required`.
- `RequireAdmin` and `unauthorized` are the same as in step 33. Only the `RequireAdmin` comment changes: it's now attached after `RequireLogin`.

## Step 34: RateLimit with `by`

`RateLimit` gets a new parameter `by`: a function that answers "whose count is this?". Open `internal/middleware/ratelimit.go`. Three places: import `fmt`, the `RateLimit` function, and two new functions at the very bottom:

@@diff step33/internal/middleware/ratelimit.go step34/internal/middleware/ratelimit.go@@

**Code that may look unfamiliar:**

- `"fmt"`: Go's built-in package for building text, used in `ByUser`.
- `by func(*gin.Context) string`: a parameter whose value is a **function**. The function receives the Gin context and returns text, for example `ip:127.0.0.1` or `user:1`.
- `name+":"+by(c)`: call the `by` function for this request, then join it with the limit's name. Example result: `api:user:1`. Remember: in Redis it becomes `rate:api:user:1`.
- `ByIP(c)`: `"ip:" + c.ClientIP()`, for example `ip:127.0.0.1`.
- `ByUser(c)`: if `Authenticate` has stored `user_id`, count per user. If not (a guest), use `ByIP`.
- `fmt.Sprintf("user:%d", id)`: build text from a pattern. `%d` is replaced by the number `id`, so the result is for example `user:1`.

| Function | Key in Redis | Used for |
| --- | --- | --- |
| `ByIP` | `rate:login:ip:127.0.0.1` | login: before logging in, all we know is the IP |
| `ByUser` | `rate:api:user:1`, or `rate:api:ip:...` for guests | every request |

The `user:` and `ip:` prefixes mean the two kinds of counts can never get mixed up.

## Step 34: main.go and config.yaml

Open `cmd/api/main.go`. `Authenticate` is attached as middleware number 6, right before the rate limit. The product routes use `RequireLogin` instead of `Auth`:

@@diff step33/cmd/api/main.go step34/cmd/api/main.go n=1@@

**Code that may look unfamiliar:**

- `middleware.Authenticate(authSvc)` inside `r.Use(...)`: runs for **every** route, before the rate limit. So when the rate limit runs, `user_id` has already been stored (if there's a token).
- `middleware.ByUser` and `middleware.ByIP` are written **without parentheses**: we hand over the function, we don't call it. `RateLimit` calls it later, for every request.
- `h.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: the product write routes now check what `Authenticate` stored.

Finally, open `config.yaml`. Only the comment changes, to match its new meaning:

@@diff step33/config.yaml step34/config.yaml@@

**Code that may look unfamiliar:**

- Remember: text after `#` in YAML is a comment, the program doesn't read it. `per_minute` now applies per user (per IP for guests).

## Step 34: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (10 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (10 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (10 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (8 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Every route gets one extra handler (`GET` goes from 7 to 8): that's `Authenticate`, which now runs for every route.

**If your result is different:** if `main.go` hasn't been changed yet, Go shows an error like this (a real example):

```text
# toko/cmd/api
cmd/api/main.go:94:40: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, string, int)
	want (*redis_rate.Limiter, string, int, func(*gin.Context) string)
cmd/api/main.go:99:27: undefined: middleware.Auth
cmd/api/main.go:101:59: not enough arguments in call to middleware.RateLimit
	have (*redis_rate.Limiter, string, int)
	want (*redis_rate.Limiter, string, int, func(*gin.Context) string)
```

`undefined: middleware.Auth` appears because `Auth` was renamed to `Authenticate`. Do the "main.go and config.yaml" slide.

## Step 34: tokens and login are still guarded

The tokens from step 33 may already be older than 15 minutes. So we log in again as Budi and Ani. Run these in **Terminal 2**.

1. Log in as Budi, then store the token in `TOKEN` (paste **your token**):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.8eW8ubR9zSH9pesraMsKV9H3re2Jvo34OzuWvRAM5qw"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.8eW8ubR9zSH9pesraMsKV9H3re2Jvo34OzuWvRAM5qw
```

2. Log in as Ani, then store the token in `TOKEN_ANI`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.GtK7rNhSnEC4XJ85hbzrRbeYajmSghW8FijhKAOrwsQ"} [200]
```

```bash
export TOKEN_ANI=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3ODQxLCJpYXQiOjE3OTg2MTY5NDF9.GtK7rNhSnEC4XJ85hbzrRbeYajmSghW8FijhKAOrwsQ
```

3. A broken token, on a GET route:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Authorization: Bearer abc.def.ghi' 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

Even though GET is open to guests, a broken token is still rejected.

4. A header that isn't `Bearer` (for example an older login style called `Basic`):

```bash
curl -s -w ' [%{http_code}]\n' -H 'Authorization: Basic YnVkaTpyYWhhc2lh' 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

5. Delete product 8 (Mentega) without a token, then with Ani's token:

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/8
```

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

```bash
curl -s -w ' [%{http_code}]\n' -X DELETE 127.0.0.1:8080/products/8 \
  -H "Authorization: Bearer $TOKEN_ANI"
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

Login and admin are still guarded like in step 33: without a token `RequireLogin` answers 401, and a customer is rejected by `RequireAdmin` with 403.

## Step 34: an allowance per user

Now repeat the experiment from the end of step 33, with the same limit: 3 requests per minute.

6. **Terminal 1:** press Ctrl+C, then:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

**Expected result:** it ends with `[GIN-debug] Listening and serving HTTP on :8080`.

7. **Terminal 2:** Budi reads product 1 three times:

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi: %{http_code}\n' \
    -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
done
```

**Expected result:**

```text
budi: 200
budi: 200
budi: 200
```

8. Ani reads product 1 once:

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN_ANI" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

Ani is served now (`[200]`): she has her own allowance.

9. Budi once more (his fourth request):

```bash
curl -s -w ' [%{http_code}]\n' \
  -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"rate_limited","message":"too many requests"}} [429]
```

Budi is still limited after using his 3 requests.

10. Finally, a guest without a token:

```bash
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

## Step 34: the counts in Redis

11. Look at the counts for the general limit (`api`) in Redis:

```bash
redis-cli --scan --pattern 'rate:api:*' | sort
```

**Expected result:**

```text
rate:api:ip:127.0.0.1
rate:api:user:1
rate:api:user:3
```

| What you see | Meaning |
| --- | --- |
| `ani: 200` after Budi's 3 requests | Ani has her own allowance |
| `budi: 429` on the fourth request | Budi is still limited |
| `rate:api:user:1` and `rate:api:user:3` | one count per user (1 = Budi, 3 = Ani) |
| `rate:api:ip:127.0.0.1` | the count for guests from that IP |

**If your result is different:** if Ani also gets `429`, the running server is still the step 33 code. In Redis you'll see `rate:api:127.0.0.1` (without `ip:` or `user:`). Restart the server with the new code, then repeat numbers 7 to 10.

## Step 34: but there's still a shortcoming

The access token lives for 15 minutes. That's short on purpose: a stolen token can't be used for long. But as a result, every 15 minutes the user has to log in again with their password. **Try it yourself**, with a token lifetime of 30 seconds so you see it quickly.

1. **Terminal 1:** press Ctrl+C, then:

```bash
APP_AUTH_TOKEN_TTL=30s go run ./cmd/api
```

2. **Terminal 2:** log in as Budi, then `export TOKEN=...` with **your token**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2OTczLCJpYXQiOjE3OTg2MTY5NDN9.2pfDgaV6KGqez0hvX6s5oRosXSDn9D83sgM7Q-bbYUs"} [200]
```

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE2OTczLCJpYXQiOjE3OTg2MTY5NDN9.2pfDgaV6KGqez0hvX6s5oRosXSDn9D83sgM7Q-bbYUs
```

3. Right away, read product 1 with that token:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

4. **Wait 30 seconds**, then run the same command once more:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

The token has expired. The only way now: send the password again. (If number 3 already answered 401, you needed more than 30 seconds to copy the token. That's also correct: the token had already expired.)

5. And the user also can't **log out**:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/logout
```

**Expected result:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

There's no logout route yet.

In step 35 we add a **refresh token**: a second, long-lived token used only to ask for a new access token without the password, and which can be deleted on logout.

**Now our API can** share the request allowance fairly per user, even when many users share the same IP.

## Step 35: refresh token and logout

In this step you will hand out **two** tokens on login, add `POST /auth/refresh` to ask for new tokens without the password, and add `POST /auth/logout`.

**What it is for:** the access token stays short-lived (safe if stolen), but the user doesn't have to type their password every 15 minutes. And logout really takes away the ability to ask for new tokens.

| | Access token | Refresh token |
| --- | --- | --- |
| Form | JWT (step 32) | 26 random letters, containing no data at all |
| Lifetime | short: 15 minutes | long: 30 days |
| Sent to | every request, in the `Authorization` header | only `POST /auth/refresh` and `POST /auth/logout` |
| Stored by the server? | no. The server only checks the signature | yes, in Redis. That's why it can be deleted |

| New term | Meaning |
| --- | --- |
| **access token** | the JWT we've used since step 32, sent with every request |
| **refresh token** | a second token, used only to ask for a new access token |
| **rotation** | every time a refresh token is used, it stops working immediately, and the client gets a new refresh token |

Because of rotation, a refresh token can be used only **once**. If it's stolen and the thief uses it first, the real owner is rejected on refresh, and knows something is wrong.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Change 7 files, one at a time following the slides: `config.yaml`, `internal/config/config.go`, `internal/model/user.go`, `internal/repository/user.go`, `internal/service/auth.go` (five slides), `internal/handler/auth.go`, and `cmd/api/main.go`.
3. Run the server, then try login, refresh, and logout.

## Step 35: config for the refresh token lifetime

The refresh token lifetime goes into the config, and it must be longer than the access token's. Open `config.yaml` and find the `auth:` section:

@@diff step34/config.yaml step35/config.yaml@@

**Code that may look unfamiliar:**

- `refresh_ttl: 720h`: 720 hours = 30 days. Remember: **TTL** (*time to live*) means "how long it may live". Viper doesn't know a days unit (`d`), so we write it in hours.

Then open `internal/config/config.go`. Two places: the `AuthConfig` struct and the `Validate` method:

@@diff step34/internal/config/config.go step35/internal/config/config.go@@

**Code that may look unfamiliar:**

- `RefreshTTL time.Duration` with the tag `mapstructure:"refresh_ttl"`: Remember: this tag connects `refresh_ttl` in `config.yaml` to this field, and Viper turns the text `720h` into a duration.
- `check(c.Auth.RefreshTTL > c.Auth.TokenTTL, ...)`: Remember: `check` from step 15 records a message if the condition is false, and the server refuses to start. A refresh token shorter than the access token would be useless.
- The other fields are only shifted to line up. Their content doesn't change, apart from the comments.

## Step 35: model and repository

The login and refresh answers now have a fixed shape. Open `internal/model/user.go`, then add two new structs below the `AuthInput` struct:

@@diff step34/internal/model/user.go step35/internal/model/user.go@@

**Code that may look unfamiliar:**

- `Tokens`: the JSON shape of the login and refresh answers. Remember: the tag `json:"access_token"` sets the field's name in JSON.
- `ExpiresIn int`: the access token's lifetime in **seconds**, for example `900` (15 minutes). The client can use it to know when to refresh.
- `RefreshInput`: the body shape for refresh and logout, containing only the refresh token. Remember: `binding:"required"` means this field must be present. If it's empty, the answer is 400.

On refresh, the server needs to read the user by **ID** (from Redis), not by email. Open `internal/repository/user.go`. Two places: the `UserRepository` interface and a new method at the very bottom:

@@diff step34/internal/repository/user.go step35/internal/repository/user.go@@

**Code that may look unfamiliar:**

- `ByID(ctx context.Context, id int64) (model.User, error)` inside the `interface`: Remember: an interface is a list of methods a type must have. Since the list grows, `gormUserRepo` must also have a `ByID` method.
- `r.db.WithContext(ctx).First(&u, id)`: Remember: `First` fetches one row. The number `id` after it means "look up by primary key", the same as the `Get` method in `internal/repository/gorm.go` (the product repository).
- `errors.Is(err, gorm.ErrRecordNotFound)`: there's no user with that ID. We replace it with our own `model.ErrNotFound`, so the service doesn't need to know about GORM.

## Step 35: auth service (1/5)

Open `internal/service/auth.go`. This file changes the most, so we do it in five slides. The first three places: the imports and the `AuthService` struct:

@@diff step34/internal/service/auth.go step35/internal/service/auth.go hunks=1-3@@

**Code that may look unfamiliar:**

- `"crypto/rand"`: Go's built-in package for **secure** random numbers (impossible to guess). Used to create the refresh token.
- `"crypto/sha256"`: Go's built-in package for **SHA-256**, a fast one-way hash. Used so Redis doesn't store the real refresh token.
- `"encoding/hex"`: turns binary data into the letters `0-9` and `a-f`, so it can be used as a Redis key name.
- `"github.com/redis/go-redis/v9"`: the Redis library we've used since step 16 (cache). In code it's called `redis`.
- `rdb *redis.Client`: a new field, the Redis connection where refresh tokens are stored.

## Step 35: auth service (2/5)

Still in the same file. The next two places: a new error, and `NewAuthService` receiving the Redis connection:

@@diff step34/internal/service/auth.go step35/internal/service/auth.go hunks=4-5@@

**Code that may look unfamiliar:**

- `errBadRefresh`: one 401 answer for every refresh token problem: unknown, already used, logged out, or expired. Remember: `apperror.New(status, code, message, err)` from step 26 creates an error that `ErrorHandler` answers as JSON.
- `rdb *redis.Client` in the `NewAuthService` parameter list, then `rdb: rdb` inside the struct: the Redis connection from `main.go` is stored in the service.

## Step 35: auth service (3/5)

Still in the same file. The `Login` method now returns **two** tokens (`model.Tokens`), not a single text. Almost every `return` line changes, so **replace the whole `Login` method** (from the comment line `// Login memeriksa ...` to its closing `}`) with this:

@@code step35/internal/service/auth.go 74-94@@

**Code that may look unfamiliar:**

- `(model.Tokens, error)`: Login returns a `Tokens` struct and an error.
- `return model.Tokens{}, err`: `model.Tokens{}` is an **empty** `Tokens` struct (every field empty). Used when there's an error, replacing `return "", err` from step 32.
- `return s.issue(ctx, u)`: if the password is right, create both tokens through the `issue` method (slide 5/5). Before, it was `return s.newToken(u)`, which only created the access token.
- The rest is the same as before: the login attempt limit, the dummy bcrypt for unregistered emails, then comparing the password.

## Step 35: auth service (4/5)

Still in the same file. **Paste these two new methods right below the `Login` method** (after the closing `}` of `Login`):

@@code step35/internal/service/auth.go 96-123@@

**Code that may look unfamiliar:**

- `refreshKey(refreshToken)`: a small function (slide 5/5) that turns a refresh token into a Redis key name, for example `toko:refresh:43bd...`.
- `s.rdb.GetDel(ctx, key)`: the Redis command `GETDEL`: read the key's value **and** delete it, in one command. If two requests use the same refresh token at the same time, only one gets the value. This is **rotation**: the old token stops working immediately.
- `.Int64()`: turn the key's value (the text `"1"`) into the number `1`, the user ID.
- `errors.Is(err, redis.Nil)`: `redis.Nil` means the key doesn't exist: the token is unknown, already used, logged out, or expired. All of them are answered with `errBadRefresh`.
- `s.users.ByID(ctx, userID)`: read the user from the database again, using the new repository method. So if their role changed (step 33), the new access token carries the latest role right away, without logging in again.
- `Logout`: `s.rdb.Del(ctx, key)` deletes the refresh token's key from Redis. `.Err()` takes only the error (the other result isn't used).

## Step 35: auth service (5/5)

Still in the same file. **Paste these last two functions right below the `Logout` method**, then save the file:

@@code step35/internal/service/auth.go 125-148@@

**Code that may look unfamiliar:**

- `issue`: creates the access token with `s.newToken(u)` (from steps 32 and 33), then creates the refresh token.
- `rand.Text()`: from `crypto/rand`, produces 26 random letters, for example `MLAZZDGX5PIWVHYCSAGGVVOTKG`. Impossible to guess, and it contains no data, so it needs no signature.
- `s.rdb.Set(ctx, key, u.ID, s.cfg.RefreshTTL)`: the Redis command `SET` with a lifetime: store the user ID in that key for 30 days. After that Redis deletes it by itself, so nothing needs cleaning up.
- `int(s.cfg.TokenTTL.Seconds())`: the access token's lifetime in seconds. `Seconds()` gives a decimal number (`900.0`), and `int(...)` turns it into the whole number `900`.
- `sha256.Sum256([]byte(token))`: compute the SHA-256 hash of the token. The result is 32 bytes. `[]byte(token)` turns the text into bytes.
- `hex.EncodeToString(sum[:])`: turn those 32 bytes into 64 characters `0-9a-f`. `sum[:]` means "all of `sum`", because `EncodeToString` asks for a slice.
- Why a hash? Redis stores the hash, not the real token. If the contents of Redis leak, the real tokens stay unknown, just like passwords stored as bcrypt hashes.

## Step 35: auth handler

Open `internal/handler/auth.go`. Two places: two new routes in the `Register` method, then the end of the `login` method together with two new methods below it:

@@diff step34/internal/handler/auth.go step35/internal/handler/auth.go@@

**Code that may look unfamiliar:**

- `g.POST("/refresh", h.refresh)` and `g.POST("/logout", h.logout)`: two new routes in the `/auth` group, so their addresses are `POST /auth/refresh` and `POST /auth/logout`. They don't use the strict login limit (`loginLimit`), because there's no password to guess here.
- `tokens, err := h.svc.Login(...)` then `c.JSON(http.StatusOK, tokens)`: Login now returns a `Tokens` struct, and that struct is sent straight as JSON.
- Remember: `c.ShouldBindJSON(&in)` reads the JSON body into `in` and checks the `binding` tags. If it fails, `c.Error(err).SetType(gin.ErrorTypeBind)` marks it as an input error, and `ErrorHandler` answers 400.
- `c.Status(http.StatusNoContent)`: answer **204 No Content**: success, with no body at all.

## Step 35: main.go

Open `cmd/api/main.go`. Find the line `authSvc := service.NewAuthService(...)` in the `main` function, then add `rdb` as the second argument:

@@diff step34/cmd/api/main.go step35/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `rdb`: Remember: the Redis connection created near the top of `main` since step 16, already used for the cache and the rate limit. Now `AuthService` uses it too.

No `go get` needed: the Redis library has been installed since step 16.

## Step 35: run the server

**Terminal 1 (server):** Remember: `APP_AUTH_SECRET` is still stored in this terminal since step 32.

```bash
go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (8 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (8 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (10 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (10 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (10 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (8 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (9 handlers)
[GIN-debug] POST   /auth/refresh             --> toko/internal/handler.(*AuthHandler).refresh-fm (8 handlers)
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (8 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Two new routes at the bottom: `POST /auth/refresh` and `POST /auth/logout`.

**If your result is different:**

- `main.go` hasn't been changed (a real example):

```text
# toko/cmd/api
cmd/api/main.go:73:83: not enough arguments in call to service.NewAuthService
	have (repository.UserRepository, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
	want (repository.UserRepository, *redis.Client, *redis_rate.Limiter, config.RateConfig, config.AuthConfig)
```

`have` is what you pass, `want` is what the function asks for. The missing one is `*redis.Client`: add `rdb` (the "main.go" slide).

- The `ByID` method hasn't been added to the repository (a real example):

```text
# toko/internal/repository
internal/repository/user.go:24:9: cannot use &gormUserRepo{…} (value of type *gormUserRepo) as UserRepository value in return statement: *gormUserRepo does not implement UserRepository (missing method ByID)
```

`missing method ByID`: the interface already asks for `ByID`, but `gormUserRepo` doesn't have it yet. Add the method (the "model and repository" slide).

## Step 35: login hands out two tokens

**Terminal 2 (for trying it):** log in as Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (both of your tokens will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMxLCJpYXQiOjE3OTg2ODExMzF9.rElyA-Sx2tpgtGrjheYeOSZck91qGUazrzsRcsCUBCU","refresh_token":"XIH5T7R5VRU67TPB53EB3QY46M","token_type":"Bearer","expires_in":900} [200]
```

| What you see | Meaning |
| --- | --- |
| `"access_token":"eyJ..."` | a JWT like before, previously called `token` |
| `"refresh_token":"XIH5..."` | 26 random letters |
| `"token_type":"Bearer"` | send the access token with `Authorization: Bearer ...` |
| `"expires_in":900` | the access token is valid for 900 seconds = 15 minutes |

Now store **both** tokens, each in its own env. It works like step 32: select the text between the quotes (without the quotes), copy it, then paste it after `export NAME=`.

1. The access token (from `eyJ...` up to just before `","refresh_token"`) into `TOKEN`:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMxLCJpYXQiOjE3OTg2ODExMzF9.rElyA-Sx2tpgtGrjheYeOSZck91qGUazrzsRcsCUBCU
```

2. The refresh token (the 26 letters after `"refresh_token":"`) into `REFRESH`:

```bash
export REFRESH=XIH5T7R5VRU67TPB53EB3QY46M
```

Use **your own tokens**, not the examples above. Check the value:

```bash
echo "$REFRESH"
```

**Expected result:** your refresh token, 26 capital letters and digits on one line. Example:

```text
XIH5T7R5VRU67TPB53EB3QY46M
```

## Step 35: the refresh token in Redis

Look at what the server stored in Redis. **Terminal 2:**

```bash
redis-cli --scan --pattern 'toko:refresh:*'
```

**Expected result** (the letters will differ):

```text
"toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6"
```

Copy your key (without the quotes), then look at its value and remaining lifetime. The example below uses the key from this slide, **replace it with your key**:

```bash
redis-cli get toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6
redis-cli ttl toko:refresh:87f03463ace4664bd10b3024ae1875da11364bd853aa280b8acd90ca0e3dd2f6
```

| Part | Meaning |
| --- | --- |
| `redis-cli get KEY` | show the key's value |
| `redis-cli ttl KEY` | show the key's remaining lifetime, in seconds |

**Expected result:**

```text
"1"
(integer) 2592000
```

| What you see | Meaning |
| --- | --- |
| the key holds 64 characters `0-9a-f`, not `XIH5...` | that's the SHA-256 hash of the refresh token. The real token isn't stored anywhere on the server |
| value `"1"` | belongs to user 1, Budi |
| `2592000` | 30 days in seconds (30 × 24 × 60 × 60) |

**If your result is different:** if `ttl` answers a slightly smaller number, for example `2591990`, that's normal: a few seconds have passed since login. If `get` answers `(nil)`, the key you pasted is wrong or cut off: copy it again from the `--scan` result.

## Step 35: refresh with rotation

Ask for new tokens with the refresh token, without the password. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

| Part | Meaning |
| --- | --- |
| `-d "..."` | the body is written between **double** quotes, so `$REFRESH` is replaced by its value. Between single quotes (`'...'`), `$REFRESH` would be sent as is |
| `\"` | a double quote that is sent as part of the JSON. `\` means "the next character doesn't close the text" |

So what's sent is `{"refresh_token":"XIH5T7R5VRU67TPB53EB3QY46M"}` (with your refresh token).

**Expected result:**

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMzLCJpYXQiOjE3OTg2ODExMzN9.7Y60WFXNPjIW1TlKeP1wtLOmKCwVIwU-XE7VYOqFEVA","refresh_token":"YWM4IAVGHSE5U4FCKGB2LMZVUT","token_type":"Bearer","expires_in":900} [200]
```

Two **new** tokens: `refresh_token` is now `YWM4...`, no longer `XIH5...`.

Now run **exactly the same** command once more. `$REFRESH` still holds the old refresh token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Expected result:**

```text
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

This is rotation: the old refresh token was deleted from Redis (`GetDel`) when it was first used, so it can't be used again.

Store the two **new** tokens from the successful refresh answer (the `[200]` above), the same way as before:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgyMDMzLCJpYXQiOjE3OTg2ODExMzN9.7Y60WFXNPjIW1TlKeP1wtLOmKCwVIwU-XE7VYOqFEVA
export REFRESH=YWM4IAVGHSE5U4FCKGB2LMZVUT
```

**If your result is different:** if the **first** refresh already answers 401, the value of `$REFRESH` is wrong. Check it with `echo "$REFRESH"`: it must be 26 letters, without quotes. If it's wrong, log in again and repeat the `export`.

## Step 35: logout

Log out with the latest refresh token. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/logout \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Expected result:**

```text
 [204]
```

Only ` [204]`, without any JSON: **204 No Content** means success, and there really is no body.

Try to refresh with that token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Expected result:**

```text
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} [401]
```

Count the refresh token keys left in Redis (`wc -l` counts lines):

```bash
redis-cli --scan --pattern 'toko:refresh:*' | wc -l
```

**Expected result:**

```text
0
```

The first login's and the first refresh's tokens were used up (rotation), and the last one was deleted by logout. Nothing is left.

Finally, a body without a refresh token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"refreshtoken":"required"},"message":"input is not valid"}} [400]
```

`binding:"required"` on `RefreshInput` works. The field name is written `refreshtoken` (the Go field name, all lowercase), not `refresh_token`. Remember: this rule is the same for all our validation messages so far, and later in step 51 we switch to the name from the `json` tag.

## Step 35: a limit worth knowing

Logout deletes the refresh token, but an **access token** that was already handed out can't be taken back: the server doesn't store it. Try it yourself: `$TOKEN` still holds the access token from the refresh earlier, even though we've logged out. Add the product Selai with that token. **Terminal 2:**

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Selai","price":22000}'
```

**Expected result:**

```text
{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-31T08:38:53.372075+07:00","updated_at":"2026-12-31T08:38:53.372075+07:00"} [201]
```

The product is still created (`[201]`) even after logout. That access token stays valid until it expires, at most 15 minutes. This is why its lifetime is short.

If an application needs instant revocation (a bank, for example), the server must keep a list of revoked tokens (a *denylist*) and check it on every request. That adds one question to Redis on every request, and we don't build it here: for an online shop, a 15-minute lifetime is enough. The full explanation is in [Golang JWT: Access Tokens & Refresh Tokens](#jwt--refresh-token) and [Golang JWT: Logout & Revoking Tokens](#jwt--logout-revoke).

**If your result is different:** the `id` may differ if you created or deleted other products. What matters is the status `[201]`.

## Step 35: access token expired, just refresh

Now the problem from the end of step 34: the access token expires. To see it quickly, its lifetime is set to 30 seconds.

1. **Terminal 1:** press Ctrl+C, then:

```bash
APP_AUTH_TOKEN_TTL=30s go run ./cmd/api
```

**Expected result:** it ends with `[GIN-debug] Listening and serving HTTP on :8080`.

2. **Terminal 2:** log in as Budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTY0LCJpYXQiOjE3OTg2ODExMzR9.1t8yaRUBpK2UC8d31pSkSL0O5XQbrWk5xy_rH9DXQOE","refresh_token":"WW3AX5AT3SD5OLRA46CNRKPMLO","token_type":"Bearer","expires_in":30} [200]
```

`"expires_in":30`: the access token is valid for only 30 seconds.

3. Store both of your tokens, like before:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTY0LCJpYXQiOjE3OTg2ODExMzR9.1t8yaRUBpK2UC8d31pSkSL0O5XQbrWk5xy_rH9DXQOE
export REFRESH=WW3AX5AT3SD5OLRA46CNRKPMLO
```

4. **Wait 30 seconds**, then read product 1 with that access token:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]
```

5. In step 34, the only way out was logging in again with the password. Now a refresh is enough:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH\"}"
```

**Expected result:**

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTk0LCJpYXQiOjE3OTg2ODExNjR9.z9tMXRy3AIqzUrZwzi7ocuvG_qyqV_qdfsqJ1fw_R4E","refresh_token":"5MNXUIUXUU7R3VURSTUXOHOXUL","token_type":"Bearer","expires_in":30} [200]
```

6. Store both new tokens, then **right away** (before 30 seconds pass) read product 1 again:

```bash
export TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjgxMTk0LCJpYXQiOjE3OTg2ODExNjR9.z9tMXRy3AIqzUrZwzi7ocuvG_qyqV_qdfsqJ1fw_R4E
export REFRESH=5MNXUIUXUU7R3VURSTUXOHOXUL
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" 127.0.0.1:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-30T14:22:12.487522+07:00","updated_at":"2026-12-30T14:22:12.487522+07:00"} [200]
```

The access token expired, but the user doesn't need the password: a refresh is enough. Real apps do this refresh automatically behind the scenes, so the user doesn't notice anything.

**If your result is different:** if number 6 answers 401, you needed more than 30 seconds to copy the token. Repeat numbers 5 and 6 more quickly.

7. **Terminal 1:** press Ctrl+C, then run the server again with the normal token lifetime:

```bash
go run ./cmd/api
```

## Step 35: but there's still a shortcoming

The server waits for the database for as long as it takes. **Try it yourself**: lock the `products` table from psql for 8 seconds, as if another query were very slow, then ask for `GET /products`.

Make sure the server in Terminal 1 is running again (number 7 on the previous slide). In **Terminal 2**, copy **all three lines** below at once, paste them, then press Enter:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;' > /dev/null &
sleep 1
curl -s --max-time 6 -o /dev/null -w 'status %{http_code} time %{time_total}\n' 127.0.0.1:8080/products; echo "exit $?"
```

| Part | Meaning |
| --- | --- |
| `BEGIN; ... COMMIT;` | one transaction: every command between them counts as one piece of work |
| `LOCK TABLE products IN ACCESS EXCLUSIVE MODE` | lock the `products` table. While it's locked, other queries on this table must wait |
| `SELECT pg_sleep(8)` | stay idle for 8 seconds. The lock is only released at `COMMIT` |
| `> /dev/null` | throw away psql's output, so it doesn't get in the way |
| `&` at the end of the line | run psql **in the background**, so the terminal is free for the next command right away |
| `sleep 1` | wait 1 second, so psql has time to lock the table |
| `--max-time 6` | curl gives up if it isn't done after 6 seconds |
| `-o /dev/null` | throw away the response body, we only need the status and the time |
| `%{time_total}` | how long the request took, in seconds |
| `echo "exit $?"` | show curl's exit code. `$?` holds the exit code of the previous command |

**Expected result:**

```text
[1] 15674
status 000 time 5.999752
exit 28
```

| What you see | Meaning |
| --- | --- |
| `[1] 15674` | psql runs in the background as job number 1. The second number is the process number, and will be different on your computer |
| `status 000` | the server didn't answer anything |
| `time 5.999752` | curl waited until its own limit ran out |
| `exit 28` | curl's exit code for a timeout |

A few seconds later, when you press Enter or run another command, a line `[1]+  Done  psql ...` appears: psql has finished and the lock is released.

Look at **Terminal 1** as well. After about 6 seconds a log like this appears (GORM's file location line is left out):

```text
[6223.361ms] [rows:0] SELECT * FROM "products" WHERE name ILIKE '%%' AND id > 0 ORDER BY id LIMIT 10
time=2026-12-31T08:39:31.871+07:00 level=ERROR msg="request failed" request_id=07e07009f3a49ccf error="context canceled"
time=2026-12-31T08:39:31.871+07:00 level=ERROR msg=request request_id=07e07009f3a49ccf method=GET path=/products route=/products status=500 latency=6.225269294s
```

The query only stopped after 6.2 seconds, and only because **curl left** (`context canceled`). The server itself never decided "this is taking too long". A more patient client would wait for as long as the database waits.

**If your result is different:** if the result is `status 200` with a small time, psql didn't manage to lock the table before curl ran. Wait until `[1]+  Done` appears, then try again, and make sure all three lines are pasted at once.

In step 36 we give every request a time limit.

**Now our API can** extend a login without the password through a refresh token, and log out properly.

## Step 36: a time limit per request

In this step you will give every request a time limit, so the server stops waiting when something takes too long.

**What it is for:** it stops one slow query from holding the client and a database connection forever. Answering `504` (**Gateway Timeout**, "the server took too long to answer") after a few seconds is better than making the client wait forever.

**The problem:** at the end of step 35, `GET /products` waited on the locked table with no limit. curl gave up after 6 seconds with status `000`: the server never answered anything.

**What to do:**

1. First understand what a context is (the next two slides, just read them).
2. Terminal 1: press **Ctrl+C** to stop the server.
3. Create the new file `internal/middleware/timeout.go`, then change `internal/middleware/errors.go`, `config.yaml`, `internal/config/config.go`, and `cmd/api/main.go`.
4. Run the server with a 2-second limit, then lock the table again like in step 35.

## Step 36: what a context is

Just read this, no need to try it.

In step 6 we described a **context** as a "note" carried along during one request. Now we use its most useful content: **cancellation news**.

Picture a context as a **stopwatch** passed from hand to hand: the handler gives it to the service, the service to the repository, the repository to GORM. Anyone holding it can ask "has the time run out yet?".

| New term | Meaning |
| --- | --- |
| `ctx` | the variable name usually used for a context |
| `context.WithTimeout(parent, d)` | creates a new context from the `parent` context, with a stopwatch of `d` (for example 2 seconds) |
| **cancelled** | the stopwatch ran out, or was stopped by hand. Once cancelled, a context can't come back to life |
| `ctx.Done()` | the context's "bell": silent while the context is alive, rings as soon as the context is cancelled |
| `context.DeadlineExceeded` | Go's built-in error meaning "cancelled because the time ran out" |

A context **doesn't forcibly stop** any code. It only carries the news. Only code that listens for the bell stops.

## Step 36: the idea

Just read this, no need to try it.

What happens to `GET /products` while the table is locked, with a 2-second limit:

| No | What happens | The code |
| --- | --- | --- |
| 1 | the request comes in. The middleware creates a new context with a 2-second stopwatch | `context.WithTimeout(c.Request.Context(), d)` |
| 2 | that context is attached to the request, then the handler runs | `c.Request.WithContext(ctx)`, then `c.Next()` |
| 3 | the handler, service, and repository pass that context to GORM. The query is sent, then waits for the table to be released | `db.WithContext(ctx)` |
| 4 | second 2: the stopwatch runs out, the `ctx.Done()` bell rings | (automatic) |
| 5 | GORM hears the bell, stops waiting, then returns an error that wraps `context.DeadlineExceeded` | (inside GORM) |
| 6 | the handler records that error, then `ErrorHandler` answers 504 | `c.Error(err)` |
| 7 | the middleware finishes, the stopwatch is released | `defer cancel()` |

```anim
{
  "title": "A 2-second stopwatch for GET /products",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "Timeout"},
    {"id": "h", "label": "handler", "sub": "down to repository"},
    {"id": "gorm", "label": "GORM"}
  ],
  "edges": [
    {"from": "mw", "to": "mw", "id": "start", "label": "2 s stopwatch"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "gorm", "label": "`ctx`"},
    {"from": "gorm", "to": "gorm", "id": "bell", "label": "`ctx.Done()`"},
    {"from": "gorm", "to": "h", "label": "error", "dashed": true},
    {"from": "h", "to": "h", "id": "ans", "label": "ErrorHandler: 504"},
    {"from": "mw", "to": "mw", "id": "cancel", "label": "`cancel()`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["start"], "text": "The request comes in; the middleware makes a new context with a 2-second stopwatch."},
    {"nodes": ["mw", "h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "That context is attached to the request, then the handler runs."},
    {"nodes": ["h", "gorm"], "edges": ["h>gorm"], "token": {"edge": "h>gorm", "label": "ctx"}, "text": "The handler, service and repository pass the context on to GORM; the query waits for the table to be released."},
    {"nodes": ["gorm"], "edges": ["bell"], "text": "Second 2: the stopwatch runs out, the `ctx.Done()` bell rings."},
    {"nodes": ["gorm", "h"], "edges": ["gorm>h"], "token": {"edge": "gorm>h", "label": "err"}, "text": "GORM stops waiting and returns an error that wraps `context.DeadlineExceeded`."},
    {"nodes": ["h"], "edges": ["ans"], "text": "The handler records that error, then `ErrorHandler` answers 504."},
    {"nodes": ["mw"], "edges": ["cancel"], "text": "The middleware finishes, and the stopwatch is released with `defer cancel()`."}
  ]
}
```

The next slides show the code for each number.

## Step 36: the Timeout middleware

**Create a new file** `internal/middleware/timeout.go`, then copy all of it:

@@code step36/internal/middleware/timeout.go@@

**Code that may look unfamiliar:**

| Line | Meaning |
| --- | --- |
| `"context"`, `"time"` | Go's built-in packages: context, and durations (`time.Duration`) |
| `func Timeout(d time.Duration) gin.HandlerFunc` | Remember: a middleware is made by a function that returns a `gin.HandlerFunc`. `d` is the time limit, for example 2 seconds |
| `context.WithTimeout(c.Request.Context(), d)` | create a new context from the request's context, with a stopwatch of `d`. It returns **two** things: `ctx` and `cancel` (number 1) |
| `ctx` | the new context that will be passed to the handler |
| `cancel` | a function to stop the stopwatch by hand |
| `defer cancel()` | call `cancel` when the middleware finishes (number 7) |
| `c.Request = c.Request.WithContext(ctx)` | replace the request with a copy that carries the new `ctx` (number 2) |
| `c.Next()` | Remember: run the next middlewares and the handler. This middleware waits on that line until the handler is done |

## Step 36: why `defer cancel()`

Just read this, no need to try it.

Most requests finish long before their limit. For example a normal `GET /products`: only a few milliseconds.

| Without `cancel()` | With `defer cancel()` |
| --- | --- |
| the request finishes in a few milliseconds, but the stopwatch keeps running until its limit runs out | the stopwatch is stopped as soon as the request is done |
| every request leaves a stopwatch behind in memory | nothing is left behind |

- `defer` means "run this when the function finishes", however it ends: success, error, or time out.
- Calling `cancel` after the time has already run out is safe: it has no effect.
- The new context is created from `c.Request.Context()`, so it's also cancelled if the client leaves first, like in step 6.

## Step 36: how the query knows time is up

Just read this, no need to try it.

The handler doesn't check the stopwatch itself. It only **passes** the context along, as it has since steps 6 and 9 (number 3):

| Where | The line | What it does |
| --- | --- | --- |
| handler `list` | `h.svc.List(c.Request.Context(), q)` | takes the context from the request (now carrying the stopwatch), then gives it to the service |
| service | `s.repo.List(ctx, q.Q, q.AfterID, q.Limit)` | passes it to the repository |
| repository | `r.db.WithContext(ctx)` | gives it to GORM |
| GORM | (inside the library) | waits for the database's answer **while** listening for the `ctx.Done()` bell. Whichever comes first wins |

So not a single line in the handler, service, or repository needs to change.

What does **not** stop: code that doesn't take a context, for example `time.Sleep` or a long loop. This middleware doesn't "kill" the handler. It only rings the bell.

## Step 36: mapped to 504

When time runs out, GORM returns an error that wraps `context.DeadlineExceeded` (number 5). One new branch in `ErrorHandler` turns it into a 504 (number 6). Open `internal/middleware/errors.go`. Two places: the imports, and one new `case` in the `ErrorHandler` function:

@@diff step35/internal/middleware/errors.go step36/internal/middleware/errors.go@@

**Code that may look unfamiliar:**

- `"context"`: needed to write `context.DeadlineExceeded`.
- `case errors.Is(last.Err, context.DeadlineExceeded):`: Remember: `errors.Is` (step 25) looks inside the wrapping, so the error from GORM is still recognized as `context.DeadlineExceeded`.
- `http.StatusGatewayTimeout`: the number `504`.
- This branch sits above `default`, so a timeout no longer becomes a 500.

## Step 36: config and main.go

The time limit comes from the config, and is checked at startup too (step 15). Open `config.yaml`, then add one line in the `server:` section:

@@diff step35/config.yaml step36/config.yaml@@

**Code that may look unfamiliar:**

- `request_timeout: 5s`: a normal limit of 5 seconds. The env `APP_SERVER_REQUEST_TIMEOUT` can replace it, for example with `2s`. Remember: the env name is built from `APP_` + the section name + the field name, all in capitals.

Open `internal/config/config.go`. Two places: the `ServerConfig` struct and the `Validate` method:

@@diff step35/internal/config/config.go step36/internal/config/config.go@@

**Code that may look unfamiliar:**

- `RequestTimeout time.Duration` with the tag `mapstructure:"request_timeout"`: Remember: Viper turns the text `5s` into a duration of 5 seconds.
- `check(c.Server.RequestTimeout > 0, ...)`: a time limit of 0 would make every request fail right away, so the server refuses to start.

Finally, open `cmd/api/main.go`. In the `main` function, add `Timeout` as middleware number 8, the last one in `r.Use(...)`, closest to the handler:

@@diff step35/cmd/api/main.go step36/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `middleware.Timeout(cfg.Server.RequestTimeout)`: attach the new middleware with the time limit from the config.
- Because it's attached last, the stopwatch starts right before the handler, and that new context is the one the handler passes on to the service, repository, and GORM.

## Step 36: run the server

To see it quickly, the time limit is lowered to 2 seconds through the env.

**Terminal 1 (server):** Remember: `APP_AUTH_SECRET` is still stored in this terminal since step 32.

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

**Expected result** (the `[WARNING]` lines are shortened):

```text
...
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (9 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (11 handlers)
[GIN-debug] PUT    /products/:id             --> toko/internal/handler.(*ProductHandler).update-fm (11 handlers)
[GIN-debug] DELETE /products/:id             --> toko/internal/handler.(*ProductHandler).delete-fm (11 handlers)
[GIN-debug] POST   /auth/register            --> toko/internal/handler.(*AuthHandler).register-fm (9 handlers)
[GIN-debug] POST   /auth/login               --> toko/internal/handler.(*AuthHandler).login-fm (10 handlers)
[GIN-debug] POST   /auth/refresh             --> toko/internal/handler.(*AuthHandler).refresh-fm (9 handlers)
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Every route gets one extra handler (`GET` goes from 8 to 9): that's the `Timeout` middleware.

**If your result is different:**

- `config.go` hasn't been changed (a real example):

```text
# toko/cmd/api
cmd/api/main.go:96:33: cfg.Server.RequestTimeout undefined (type config.ServerConfig has no field or method RequestTimeout)
```

`main.go` uses the field `RequestTimeout`, which doesn't exist yet in the `ServerConfig` struct. Do the `config.go` part of the "config and main.go" slide.

- A time limit of 0, for example `APP_SERVER_REQUEST_TIMEOUT=0s` (a real example):

```text
2026/12/31 08:40:07 config: invalid config:
server.request_timeout must be more than 0 (got 0s)
exit status 1
```

The new rule in `Validate` works: the server refuses to start. Use a value above 0, for example `2s`.

## Step 36: try it with a locked table

The table is locked the same way as in step 35, this time for **4 seconds**. Then two `GET /products`: the first while the table is still locked, the second after the lock is released.

**Terminal 2 (for trying it):** copy **all five lines** below at once, paste them, then press Enter:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(4); COMMIT;' > /dev/null &
sleep 1
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products
sleep 3
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/products
```

| Line | Meaning |
| --- | --- |
| line 1 | Remember: psql locks the `products` table for 4 seconds, in the background (`&`) |
| `sleep 1` | wait 1 second, so psql has time to lock the table |
| first curl | while the table is still locked |
| `sleep 3` | wait until the lock is released (1 + 3 = 4 seconds, plus the 2 seconds of the first curl) |
| second curl | after the lock is released |

**Expected result** (the product list on the last line is shortened here; your terminal shows it in full):

```text
[1] 16883
{"error":{"code":"timeout","message":"server took too long to respond"}} [504]
[1]+  Done                    psql "postgres://toko:toko@localhost:5432/toko" -c 'BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(4); COMMIT;' > /dev/null
[{"id":1,"name":"Kopi","price":20000,...},{"id":2,"name":"Teh",...},{"id":3,"name":"Susu Coklat",...},{"id":4,"name":"Roti",...},{"id":8,"name":"Mentega",...},{"id":9,"name":"Selai",...}] [200]
```

| What you see | Meaning |
| --- | --- |
| `[1] 16883` | psql runs in the background. The process number will be different |
| `timeout ... [504]` | the first curl gets a clear JSON answer, not `000` like in step 35 |
| `[1]+  Done ...` | psql finished, the lock is released |
| the product list `[200]` | the second curl is back to normal |

**If your result is different:**

- The first curl answers `[200]` right away: psql didn't manage to lock the table in time. Wait until `[1]+  Done` appears, then paste all five lines again.
- The first curl answers `{"error":{"code":"internal","message":"something went wrong"}} [500]`: `errors.go` hasn't been changed, so the timeout falls into the `default` branch. Do the "mapped to 504" slide, then restart the server.
- The first curl only answers after a few seconds with the product list `[200]`: the running server is still the step 35 code (without `Timeout`), so it waits until the lock is released. Restart the server after saving every file.

## Step 36: the server log

Look at **Terminal 1**. For the two requests above, a log like this appears (the file location on the GORM line is shortened to `...`, because the folder differs on every computer):

```text
2026/12/31 08:40:11 .../internal/repository/gorm.go:30 timeout: context deadline exceeded
[2004.507ms] [rows:0] SELECT * FROM "products" WHERE name ILIKE '%%' AND id > 0 ORDER BY id LIMIT 10
time=2026-12-31T08:40:11.807+07:00 level=ERROR msg=request request_id=0f015ecfaede45f3 method=GET path=/products route=/products status=504 latency=2.0061011s
time=2026-12-31T08:40:14.839+07:00 level=INFO msg=request request_id=5a47de4887908b27 method=GET path=/products route=/products status=200 latency=5.816587ms
```

| What you see | Meaning |
| --- | --- |
| `gorm.go:30 timeout: context deadline exceeded` | GORM heard the `ctx.Done()` bell and stopped waiting (number 5) |
| `[2004.507ms]` | the query stopped right after 2 seconds |
| `status=504 latency=2.0061011s` | `ErrorHandler` answered 504 (number 6) |
| `status=200 latency=5.816587ms` | after the lock is released, requests are back to normal: just a few milliseconds |

Compare with step 35: there the query only stopped after 6.2 seconds, and only because curl left. Now **the server itself** decides to stop after 2 seconds, with a clear JSON answer. The full explanation is in [Golang Gin: Context, Goroutines & Timeout](#gin--context).

When you're done trying, go back to the normal time limit. **Terminal 1:** press Ctrl+C, then:

```bash
go run ./cmd/api
```

## Step 36: but there's still a shortcoming

Shop products need photos. **Try it yourself**: send a small PNG image to the API.

1. Create a small PNG image (2×2 pixels, 73 bytes) from text. In **Terminal 2**, in the `toko` folder, copy this whole command (one long line), paste it, then press Enter:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mPI9zMHIgYIBQAbngPRdmob5AAAAABJRU5ErkJggg==' | base64 -d > kopi.png
```

| Part | Meaning |
| --- | --- |
| `echo '...'` | write out that long text. The text is the content of a PNG image written in base64 |
| `base64 -d` | Remember: turn base64 text back into its original content, here the image file's content |
| `> kopi.png` | save the result to the file `kopi.png` |

**Expected result:** no output. Now there's a file `kopi.png` in the `toko` folder.

2. Send that file:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png 127.0.0.1:8080/images
```

| Part | Meaning |
| --- | --- |
| `-F image=@kopi.png` | send the file `kopi.png` as a field named `image`. The `@` sign means "take the content from this file" |

**Expected result:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

There's no route that accepts files yet. In step 37 we start with the simplest single-file upload.

**Now our API can** stop waiting for work that takes too long and tell the client clearly.

## Step 37: uploading one file

In this step you will build a route `POST /images` that accepts one image file, then saves it in the `uploads` folder.

**What it is for:** shop products need photos. The admin app (or Postman, or curl) sends an image file to the API, and the API stores it.

**Remember: the data in our database.** After step 36 there are the products 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti, 8 Mentega, and 9 Selai, and the users Budi (id 1, admin), Ani (id 3), iseng (id 4), and Citra (id 5). If your data differs, your ids may differ: use the ids from your own product list (`curl -s localhost:8080/products`).

**Remember: the server address.** In steps 29 to 36 we wrote `127.0.0.1:8080`, because the login rate limit counts per address and we needed a fixed address. From step 37 we no longer test per-address limits (for logged-in users, the rate limit counts per user since step 34), so we go back to `localhost:8080`. Both are your own computer.

**Problem:** up to step 36, our API only accepts JSON. Files aren't sent as JSON. Browsers and curl send files in the **`multipart/form-data`** format: one body with several parts (**fields**), and each part can be text or a file. Like an envelope holding several sheets: a letter (text) and a photo (a file).

| New term | Meaning |
| --- | --- |
| **upload** | sending a file from the client to the server |
| **`multipart/form-data`** | the body format for sending a form that contains files. One body is split into several parts |
| **field** | one part inside the form. Every field has a name, for example `image`, and its content is text or a file |

We start with the **simplest** version, then improve it over five steps. At every step we try it with curl, then look for what is still missing:

| Step | What is added |
| --- | --- |
| 37 (this one) | upload one file, saved as it is |
| 38 | upload many files at once |
| 39 | simple checks: required, count, size, extension, unique name |
| 40 | the complete version: body limit, real content check, admin only, check everything first, config |
| 41 | saved files can be downloaded through a URL |
| 42 | the image is attached to a product |

## Step 37: get an image ready for trying

To try an upload we need one image file. So that your result matches the slides exactly, we create a small PNG image (2×2 pixels, 73 bytes) from text.

**What to do:**

1. Click **Terminal 2**. Make sure you are in the `toko` folder (the folder that holds `go.mod`).
2. Copy this whole command (one long line), paste it, then press Enter:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mPI9zMHIgYIBQAbngPRdmob5AAAAABJRU5ErkJggg==' | base64 -d > kopi.png
```

**Expected result:** no output. There is now a `kopi.png` file in the `toko` folder.

3. Check its size:

```bash
ls -l kopi.png
```

**Expected result** (the user name, date, and time may differ):

```text
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
```

The important part is the number `73`: the file size in bytes.

| Part of the command | Meaning |
| --- | --- |
| `echo '...'` | prints the text inside the quotes. That text is the image's content written in **base64** (a way of writing binary data as letters and digits) |
| `\|` | a **pipe**: the output of the left command is given to the right command |
| `base64 -d` | turns base64 text back into the original data (`-d` = decode) |
| `> kopi.png` | write the result to the file `kopi.png` (the file is created or overwritten) |
| `ls -l` | lists files with their sizes |

If you already created `kopi.png` in step 36, this command just overwrites it with the same content. Test files like this one are only for trying things out; the Go code doesn't use them.

## Step 37: the upload handler (1/2)

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the step 36 server.
2. **Create a new file** `internal/handler/upload.go` (the `internal/handler` folder exists since step 8). Copy part 1, then paste part 2 below it.

**Part 1 of 2:**

@@code step37/internal/handler/upload.go 1-23@@

**Code that may look unfamiliar:**

- `"path/filepath"`: Go's built-in package for building file and folder paths correctly.
- `type UploadHandler struct { dir string }`: a struct with one field, `dir`, holding the target folder's name.
- `return &UploadHandler{dir: dir}`: remember: `&` creates the struct and returns its **address** (a pointer), so everything that uses this handler holds the same handler.
- `func (h *UploadHandler) Register(r gin.IRouter)`: remember: a method of `UploadHandler` (step 8). `gin.IRouter` can be the main router or a route group.
- `r.POST("/images", h.single)`: register the route `POST /images`. `h.single` is written without parentheses, because the function is only called later, when a request arrives.

## Step 37: the upload handler (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step37/internal/handler/upload.go 25-38@@

**Code that may look unfamiliar:**

- `file, err := c.FormFile("image")`: look for the form field named `image` that holds a file. The result is a `*multipart.FileHeader`: the file name (`file.Filename`), its size (`file.Size`), and a way to open its content. Nothing is saved to disk yet.
- `if err != nil { ...; return }`: remember: if there is an error, handle it and leave the function early. Here the error means there is no `image` field.
- `c.Error(apperror.New(400, ...))`: remember: send an `AppError` through `c.Error`, then the `ErrorHandler` middleware (step 26) writes the JSON response.
- `filepath.Join(h.dir, file.Filename)`: join the folder name and the file name, for example `uploads/kopi.png`. The file name is taken as it is from the client.
- `c.SaveUploadedFile(file, dst)`: a Gin function that copies the file's content to the path `dst`. The `uploads` folder is created automatically if it doesn't exist.
- `if err := ...; err != nil`: an `if` with one statement in front. `err` only exists inside this `if`.
- `c.JSON(http.StatusCreated, gin.H{...})`: answer `201 Created` with the file's name and size.

## Step 37: main.go

**What to do:** open `cmd/api/main.go`, find the two places in **Where**, then insert the green lines. Save.

@@diff step36/cmd/api/main.go step37/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `handler.NewUploadHandler("uploads")`: create the upload handler with the target folder `uploads`. The folder is relative to where the server runs, so `toko/uploads`. The folder name is still written straight in the code; it moves to the config in step 40.
- `uploadH.Register(r)`: register the `POST /images` route on the router, before `r.Run` starts the server.

## Step 37: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

Remember: since step 32 the server needs the `APP_AUTH_SECRET` env in Terminal 1. If Terminal 1 is a new terminal, set it again first, as in step 32.

**Expected result** (the `[WARNING]` lines and other routes are shortened):

```text
...
[GIN-debug] POST   /auth/logout              --> toko/internal/handler.(*AuthHandler).logout-fm (9 handlers)
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Look at the `POST /images` line: the new route is registered.

**If your result is different:** if you see this, `APP_AUTH_SECRET` isn't set in Terminal 1:

```text
2026/12/30 14:25:09 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
exit status 1
```

Set `APP_AUTH_SECRET` again as in step 32, then run `go run ./cmd/api` again.

## Step 37: run and try it (1/2)

**Terminal 2 (for trying it):** send `kopi.png` as the field `image`:

```bash
curl -i -F image=@kopi.png localhost:8080/images
```

| Part of the command | Meaning |
| --- | --- |
| `-F` | send a `multipart/form-data` body. curl also uses the `POST` method automatically |
| `image=@kopi.png` | a field named `image`, whose content is the **file** `kopi.png`. The `@` means "read the content from this file" |

**Expected result** (`X-Request-Id` and `Date` will differ; the `X-Ratelimit-Remaining` number may differ too):

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 71b253d4efe0a0e6
Date: Wed, 30 Dec 2026 07:25:09 GMT
Content-Length: 29

{"file":"kopi.png","size":73}
```

Look at `201 Created` and the body `{"file":"kopi.png","size":73}`: the server received a 73-byte file.

**If your result is different:**

| Message | Meaning | What to do |
| --- | --- | --- |
| `curl: (26) Failed to open/read local data from file/application` | curl can't find `kopi.png` | run curl from the `toko` folder, where `kopi.png` was created |
| `{"error":{"code":"route_not_found",...}}` with `404` | the server is still running the old code | Terminal 1: Ctrl+C, then `go run ./cmd/api` again |

## Step 37: run and try it (2/2)

Still in **Terminal 2**. Look at the content of the `uploads` folder:

```bash
ls -l uploads
```

**Expected result:**

```text
total 4
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
```

There is a `kopi.png` of 73 bytes, the same as the original file. So its content was copied whole.

Now send a form that holds only text, with no file. `-F name=kopi` (without `@`) sends a text field named `name`:

```bash
curl -s -w ' [%{http_code}]\n' -F name=kopi localhost:8080/images
```

**Expected result:**

```text
{"error":{"code":"bad_request","message":"field image is required"}} [400]
```

There is no `image` field, so `c.FormFile` fails and the handler answers 400.

## Step 37: but something is still missing (1/2)

The upload works. Now let's send some odd things. **Try it yourself** in Terminal 2, one command at a time.

1. Create a second, different image (3×3 pixels, 78 bytes), then send it with the name `kopi.png`. The `;filename=kopi.png` part changes the file name curl sends:

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAMAAAADCAIAAADZSiLoAAAAFUlEQVR42mOoCDCqCIiqCGhiwMICAJdKCjNuwb5sAAAAAElFTkSuQmCC' | base64 -d > kopi-baru.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
```

**Expected result:**

```text
{"file":"kopi.png","size":78} [201]
```

2. Create a plain text file named `virus.png`, then send it:

```bash
echo 'echo hacked' > virus.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
```

**Expected result:**

```text
{"file":"virus.png","size":12} [201]
```

3. Create a 50 MB file full of zeros, then send it. `head -c 52428800 /dev/zero` takes 52,428,800 bytes (50 MB) from `/dev/zero`, an endless source of zeros:

```bash
head -c 52428800 /dev/zero > raksasa.png
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@raksasa.png localhost:8080/images
```

**Expected result:**

```text
{"file":"raksasa.png","size":52428800} [201]
```

## Step 37: but something is still missing (2/2)

Look at the `uploads` folder again, then at the content of the saved `virus.png`:

```bash
ls -l uploads
```

**Expected result:**

```text
total 51208
-rw-r--r-- 1 jason jason       78 Dec 30 14:25 kopi.png
-rw-r--r-- 1 jason jason 52428800 Dec 30 14:25 raksasa.png
-rw-r--r-- 1 jason jason       12 Dec 30 14:25 virus.png
```

```bash
cat uploads/virus.png
```

**Expected result:**

```text
echo hacked
```

| Attempt | Response | What happens |
| --- | --- | --- |
| another file named `kopi.png` | 201 | `kopi.png` is now 78 bytes: the old file (73 bytes) was **overwritten**, gone without a warning |
| the text file `virus.png` | 201 | saved. `cat` shows its content is text, not an image |
| `raksasa.png`, 50 MB | 201 | saved in full, with no size limit |
| every attempt above | | sent **without a token**: anyone can fill up the server's disk |

All of them are answered 201, including the ones that are clearly wrong.

## Step 37: what about dangerous file names?

Just read this, no need to try it.

The file name comes from the client. We tried names that try to get out of the `uploads` folder. This attack is called **path traversal**: `..` means "the folder above", so `../../config.yaml` tries to write a file two folders above `uploads`:

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=../../config.yaml' localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..\..\evil.exe' localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..' localhost:8080/images
```

```text
{"file":"config.yaml","size":73} [201]
{"file":"..\\..\\evil.exe","size":73} [201]
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

| Name sent | What happens |
| --- | --- |
| `../../config.yaml` | saved as `uploads/config.yaml`. Go already strips the folder part from the file name, so it **can't get out** of the folder |
| `..\..\evil.exe` | saved inside `uploads` with that odd name. On Linux, `\` is not a folder separator |
| `..` | 500. The server tries to write to `uploads/..`, which is the project folder itself. It fails, and the project folder's permissions change from `755` to `750` |

The cause of that 500 is in the server log (Terminal 1), with its `request_id`:

```text
time=2026-12-30T14:25:09.813+07:00 level=ERROR msg="request failed" request_id=3aefbe677c7a2f53 error="open .: is a directory"
```

So path traversal with `/` is **already prevented by Go**. But a name from the client still can't be trusted: it can overwrite another file, it can be odd, and it can cause a 500 error.

**Now our API can** accept one file, but it accepts **anything**: any name, any content, any size, from anyone. We fix this bit by bit. Before that, step 38 adds uploading many files.

## Step 38: uploading many files

In this step you will accept several files at once in one request, through a new route `POST /images/many`.

**What it is for:** one product usually has several photos (front, side, packaging). It is more practical to send them in **one request**.

**Problem:** `c.FormFile` only takes the **first file**. **Try it yourself** with the step 37 code that is still running in Terminal 1.

1. Terminal 2: create a second image, `teh.png` (also 73 bytes, but a different color):

```bash
echo 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEElEQVR42mOw6bEBIgYIBQAcfgQRsTfKmAAAAABJRU5ErkJggg==' | base64 -d > teh.png
```

2. Empty the `uploads` folder first, so its content matches the slides. `rm -rf uploads` deletes that folder and everything in it (the folder is created again automatically on the next upload):

```bash
rm -rf uploads
```

3. Send two files in the same field, `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

**Expected result:**

```text
{"file":"kopi.png","size":73} [201]
```

```bash
ls uploads
```

**Expected result:**

```text
kopi.png
```

Only one file name in the response, and only `kopi.png` is saved. The file `teh.png` is ignored without any message.

## Step 38: c.MultipartForm

For many files, use `c.MultipartForm()`, which reads the **whole form** at once.

**What to do:**

1. Terminal 1: press **Ctrl+C**.
2. Open `internal/handler/upload.go`. Insert the green lines in the two places in **Where**: one route line in `Register`, then the new method `many` at the end of the file. Save.

@@diff step37/internal/handler/upload.go step38/internal/handler/upload.go@@

**Code that may look unfamiliar:**

- `form, err := c.MultipartForm()`: read the whole form. It fails if the body isn't `multipart/form-data`.
- `form.File["images"]`: `form.File` is a **map** (key → value pairs): field name → list of files. The result is `[]*multipart.FileHeader`, a **slice** (list) holding every file in the field `images`.
- `form.Value` (not used here) holds the plain text fields of the same form.
- `names := make([]string, 0, len(files))`: create an empty slice for the file names. The third number only reserves room for as many items as there are files.
- `for _, file := range files { ... }`: repeat for every file. `_` means the index isn't used.
- `names = append(names, file.Filename)`: add one name to the end of the slice.
- `len(names)`: the number of items in the slice.

## Step 38: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened):

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**Terminal 2 (for trying it):** empty `uploads`, then send two files to the field `images`. `-F` can be repeated, and every `-F images=@...` adds one file:

```bash
rm -rf uploads
```

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

**Expected result:**

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: 1d101d09b9de28ab
Date: Wed, 30 Dec 2026 07:25:48 GMT
Content-Length: 42

{"count":2,"files":["kopi.png","teh.png"]}
```

```bash
ls -l uploads
```

**Expected result:**

```text
total 8
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 kopi.png
-rw-r--r-- 1 jason jason 73 Dec 30 14:25 teh.png
```

Look at `"count":2` and the two file names: both are saved. A body that isn't multipart is rejected:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images/many -H 'Content-Type: application/json' -d '{}'
```

**Expected result:**

```text
{"error":{"code":"bad_request","message":"body must be multipart/form-data"}} [400]
```

## Step 38: but something is still missing (1/2)

**Try it yourself** in Terminal 2. First, a form with no file at all (only a text field `title`):

```bash
curl -s -w ' [%{http_code}]\n' -F title=kosong localhost:8080/images/many
```

**Expected result:**

```text
{"count":0,"files":[]} [201]
```

"Success", even though nothing was uploaded.

Second, 30 files at once. Typing 30 `-F` options is tiring, so we build them with a loop. The first command fills the variable `args`, the second one uses it:

```bash
args=""; for i in $(seq 30); do args="$args -F images=@kopi.png;filename=k$i.png"; done
```

**Expected result:** no output.

```bash
curl -s -w ' [%{http_code}]\n' $args localhost:8080/images/many
```

**Expected result:**

```text
{"count":30,"files":["k1.png","k2.png","k3.png","k4.png","k5.png","k6.png","k7.png","k8.png","k9.png","k10.png","k11.png","k12.png","k13.png","k14.png","k15.png","k16.png","k17.png","k18.png","k19.png","k20.png","k21.png","k22.png","k23.png","k24.png","k25.png","k26.png","k27.png","k28.png","k29.png","k30.png"]} [201]
```

| Part of the command | Meaning |
| --- | --- |
| `args=""` | create a terminal variable `args` that is still empty |
| `for i in $(seq 30); do ...; done` | repeat 30 times. `seq 30` produces the numbers 1 to 30, and each number is stored in `i` |
| `args="$args -F images=@kopi.png;filename=k$i.png"` | add one `-F` option to `args`. The file is always `kopi.png`, but its name is `k1.png`, `k2.png`, and so on |
| `$args` | the content of the variable `args` (30 `-F` options) is pasted into the curl command |

## Step 38: but something is still missing (2/2)

Count the files in the `uploads` folder. `wc -l` counts lines, and `ls` prints one file name per line:

```bash
ls uploads | wc -l
```

**Expected result:**

```text
32
```

32 files: two from the earlier try, plus 30.

Third, a mix: a real PNG, the text file `virus.png`, and a random 3 MB file named `besar.jpg`. `/dev/urandom` is an endless source of random bytes:

```bash
head -c 3145728 /dev/urandom > besar.jpg
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@teh.png -F images=@virus.png -F images=@besar.jpg localhost:8080/images/many
```

**Expected result:**

```text
{"count":3,"files":["teh.png","virus.png","besar.jpg"]} [201]
```

All of them are answered 201, including the ones that are clearly wrong. On top of that come all the shortcomings of step 37. What we fix in step 39:

| Shortcoming | Simple fix |
| --- | --- |
| no file still gives 201 | at least 1 file is required |
| unlimited number of files | at most 5 files |
| unlimited size | `file.Size` at most 2 MiB (about 2 MB) |
| any content is accepted | the **extension** (the end of the file name) must be `.png`, `.jpg`, or `.jpeg` |
| the same name overwrites | create a new, unique name |

**Now our API can** accept many files in one request.

## Step 39: simple checks

In this step you will reject files that are clearly wrong, with the simplest checks.

**Problem:** the five shortcomings in the table above. We fix them the **simplest** way first, using only data that is already in `*multipart.FileHeader`: `Size` and `Filename`.

Almost all of `upload.go` changes, so this time we **replace everything in it**.

**What to do:**

1. Terminal 1: press **Ctrl+C**.
2. Open `internal/handler/upload.go` and delete everything in it.
3. Copy parts 1 to 4 from the next four slides, in order, then save.

| New term | Meaning |
| --- | --- |
| **extension** | the end of a file name after the last dot, for example `.png`. Written by the sender, so it can lie |
| **MiB** (mebibyte) | 1,048,576 bytes (1024 × 1024). 2 MiB is a little more than 2 MB |
| **413** Payload Too Large | the "upload too big" status |
| **415** Unsupported Media Type | the "file type not supported" status |

## Step 39: upload.go (1/4)

**Replace everything in** `internal/handler/upload.go`. **Part 1 of 4:**

@@code step39/internal/handler/upload.go 1-22@@

**Code that may look unfamiliar:**

- `"mime/multipart"`: Go's built-in package for multipart forms. Used for the type `*multipart.FileHeader` in part 4.
- `"strconv"`, `"strings"`, `"time"`: turning numbers into text, working with text, and reading the current time.
- `const ( maxFiles = 5; maxSize = 2 << 20 )`: **constants**, fixed values that can't change while the program runs.
- `2 << 20`: shift the number 2 left 20 times in binary, which equals 2 × 1,048,576 = 2,097,152 bytes = **2 MiB**.
- `var allowedExt = map[string]bool{".png": true, ...}`: a map from extension to `true`. `allowedExt[".gif"]` gives `false`, because a missing key gives the empty value (`false`).

## Step 39: upload.go (2/4)

**Part 2 of 4** (paste below part 1):

@@code step39/internal/handler/upload.go 24-55@@

The struct, `NewUploadHandler`, and `Register` are the same as in step 38. The change is in `single`. The order: read the file, **check** it, create a new name, and only then save. The response now holds the new name, not the name from the client.

**Code that may look unfamiliar:**

- `if err := check(file); err != nil`: call `check` (part 4). If the file doesn't pass, `check` returns an `AppError`, and `c.Error(err)` passes it on to the `ErrorHandler`.
- `name := uniqueName(file)`: create a new file name (part 4).

## Step 39: upload.go (3/4)

**Part 3 of 4** (paste below part 2):

@@code step39/internal/handler/upload.go 57-87@@

The number of files is checked first: 0 files and more than 5 files are rejected. Then each file is checked right before it is saved.

**Code that may look unfamiliar:**

- `len(files) == 0`, `len(files) > maxFiles`: the number of items in the slice `files`, compared with the limit.
- `apperror.New(http.StatusBadRequest, "no_file", "...", nil)`: the `nil` at the end means there is no original error to wrap. The cause is already clear from the message.

## Step 39: upload.go (4/4)

**Part 4 of 4** (paste below part 3, then save):

@@code step39/internal/handler/upload.go 89-105@@

**Code that may look unfamiliar:**

- `func check(file *multipart.FileHeader) error`: a plain function (not a method). It returns `nil` if the file passes.
- `file.Size > maxSize`: too big, answer **413** `file_too_large`.
- `filepath.Ext("Foto.PNG")` gives `.PNG`, then `strings.ToLower` turns it into `.png`. So capital letters are still accepted.
- `!allowedExt[ext]`: `!` means "not". An extension that isn't in the list is answered **415** `unsupported_type`.
- `time.Now().UnixNano()`: the current time in nanoseconds since 1970, for example `1798616143847901152`.
- `strconv.FormatInt(..., 10) + ext`: turn that number into text (base 10), then add the extension. The original name from the client is no longer used.

## Step 39: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened): the same as step 38, ending with the two upload routes and the `Listening` line:

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (9 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**If your result is different:** a real example of what you get if part 4 isn't pasted yet:

```text
# toko/internal/handler
internal/handler/upload.go:4:2: "mime/multipart" imported and not used
internal/handler/upload.go:7:2: "strconv" imported and not used
internal/handler/upload.go:8:2: "strings" imported and not used
internal/handler/upload.go:9:2: "time" imported and not used
internal/handler/upload.go:45:12: undefined: check
internal/handler/upload.go:49:10: undefined: uniqueName
internal/handler/upload.go:75:13: undefined: check
internal/handler/upload.go:79:11: undefined: uniqueName
```

`undefined: check` means the function `check` can't be found. The "not used" imports show up too, because the code that uses them is in part 4. Paste part 4 at the end of the file, save, then run it again.

## Step 39: run and try it (1/2)

**Terminal 2 (for trying it).** Empty `uploads`, then send `kopi.png` twice: the original, then `kopi-baru.png` with the name `kopi.png`. To see the status without `-i`, we use `-w ' [%{http_code}]\n'` again:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

**Expected result** (the number in the file name will differ, because it comes from the time):

```text
{"file":"1798616143847901152.png","size":73} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
```

```text
{"file":"1798616143853206355.png","size":78} [201]
```

```bash
ls -l uploads
```

```text
total 8
-rw-r--r-- 1 jason jason 73 Dec 30 14:35 1798616143847901152.png
-rw-r--r-- 1 jason jason 78 Dec 30 14:35 1798616143853206355.png
```

Two files (73 and 78 bytes) with numbers as names. Files sent with the same name **no longer overwrite each other**.

Now wrong files. `echo halo > catatan.txt` creates a small text file:

```bash
echo halo > catatan.txt
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@besar.jpg localhost:8080/images
```

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413]
```

`catatan.txt` is rejected with 415 because its extension is `.txt`. `besar.jpg` (3 MB) is rejected with 413 because it is bigger than 2 MiB.

## Step 39: run and try it (2/2)

Still in **Terminal 2**. The name `..` that caused a 500 error in step 37:

```bash
curl -s -w ' [%{http_code}]\n' -F 'image=@kopi.png;filename=..' localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}} [415]
```

Now it is rejected with 415, because `..` doesn't have the extension `.png`. Then three tries for `/images/many`: no file, 6 files, and 2 files:

```bash
curl -s -w ' [%{http_code}]\n' -F title=kosong localhost:8080/images/many
```

```text
{"error":{"code":"no_file","message":"send at least one file in field images"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png localhost:8080/images/many
```

```text
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

```text
{"count":2,"files":["1798616143901476052.png","1798616143901539226.png"]} [201]
```

| Try | Status | Why |
| --- | --- | --- |
| no file | 400 `no_file` | `len(files) == 0` |
| 6 files | 400 `too_many_files` | `len(files) > maxFiles` |
| 2 files | 201 | passes every check, a new name for both |

## Step 39: but something is still missing (1/2)

**Try it yourself** in Terminal 2. Send `virus.png` again (text with a `.png` name):

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
```

**Expected result:**

```text
{"file":"1798616143907880146.png","size":12} [201]
```

It passes. The extension is only a **name**, and the name is written by the client. Now count the files in `uploads`, send one good file and one file that is too big in one request, then count again:

```bash
ls uploads | wc -l
```

```text
5
```

```bash
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
```

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413]
```

```bash
ls uploads | wc -l
```

```text
6
```

The answer is 413, but `uploads` grew from 5 to 6: `kopi.png` was **already saved** before `besar.jpg` was checked. The client thinks everything failed, yet half of it was saved.

Names from the time are also easy to guess: if one file is named `1798616143847901152.png`, other files are near that number. And every try above is still **without a token**.

## Step 39: but something is still missing (2/2)

The 50 MB file is rejected with 413, but **when** is it rejected? **Try it yourself:** send `raksasa.png` with the speed limited to 10 MB per second (like a fast internet connection), then look at the system's **temp folder**, the folder for temporary files (on Linux usually `/tmp`).

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' -F image=@raksasa.png localhost:8080/images
```

**Expected result** (this command takes about 5 seconds):

```text
{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}} [413] upload=52429001 time=4.998372
```

| Part of the command | Meaning |
| --- | --- |
| `--limit-rate 10M` | send at most 10 MB per second |
| `%{size_upload}` | the number of bytes already sent |
| `%{time_total}` | how long the request took, in seconds |

Look at `upload=52429001`: the **whole** 50 MB is sent first, for 5 seconds, and only then rejected. Now look at the temp folder. `${TMPDIR:-/tmp}` means "the content of the env `TMPDIR`, or `/tmp` if it is empty", and `grep multipart` keeps only the lines that contain the word `multipart`:

```bash
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

**Expected result** (the number in the file name will differ):

```text
-rw------- 1 jason jason 52428800 Dec 30 14:35 multipart-3424238454
```

A 50 MB temporary file is **left behind**, even though the request has finished. Every try adds one file like this. Delete them with:

```bash
rm -f "${TMPDIR:-/tmp}"/multipart-*
```

**Expected result:** no output. Run the `ls -l ... | grep multipart` command again: now there is no output at all.

We also looked at the temp folder **while** the upload was running (at second 4), from another terminal:

```text
-rw------- 1 jason jason 42008429 Dec 30 14:35 multipart-2476138007
```

The server was writing that 50 MB upload to disk (42 MB so far), even though it gets rejected in the end.

## Step 39: why the server accepts 50 MB first

- `file.Size` can only be checked **after** the whole body has been read. The server accepts 50 MB first, and only then rejects it.
- `router.MaxMultipartMemory` (Gin's default is 32 MiB) is **not an upload limit**. It is only a memory limit: form parts up to 32 MiB are kept in memory, the rest is written to a temporary file on disk.

So without an extra limit, a client can make the server read and write a file of any size.

## Step 39: why the temporary file is left behind

Remember the result above: `multipart-3424238454` (52,428,800 bytes) **is still there** after the response. Why?

1. **Where a big file is stored:** an upload bigger than `MaxMultipartMemory` (32 MiB) isn't kept in memory. Go writes it to the temp folder as a temporary file.
2. **Who normally deletes it:** after the request finishes, Go deletes that temporary file itself. But Go only looks at the form of the **original request**.
3. **Why it fails this time:** two of our middleware replace `c.Request` with a **copy** (`c.Request.WithContext(...)`): `Logger` (step 23, to carry the logger) and `Timeout` (step 36). The handler reads the form through that copy, so the temporary file is recorded on the copy, not on the original request. Go cleans up the original request, and that file is missed.
4. **The fix (step 40):** the handler itself calls `RemoveAll()` after it is done with the form.

Like a cleaner who only clears the table written on the original receipt, while the guest has moved to another table. Just read this, no need to try it: we sent `raksasa.png` with three versions of the code, then counted the temporary files one second after the response:

| Code that was run | Temporary files left behind |
| --- | --- |
| step 39 as it is | 1 |
| without `Timeout` | 1 (`Logger` still makes a copy) |
| without `Timeout`, and `Logger` doesn't replace the request | 0 |

So removing one middleware isn't enough. It is safer for the handler to clean up itself.

```anim
{
  "title": "Why multipart-... is left in the temp folder",
  "layout": "sequence",
  "nodes": [
    {"id": "asli", "label": "original request"},
    {"id": "copy", "label": "copy"},
    {"id": "h", "label": "handler"},
    {"id": "temp", "label": "temp folder"}
  ],
  "edges": [
    {"from": "asli", "to": "copy", "label": "`WithContext(ctx)`"},
    {"from": "h", "to": "copy", "label": "read form"},
    {"from": "copy", "to": "temp", "label": "> 32 MiB"},
    {"from": "asli", "to": "asli", "id": "clean", "label": "clean up form"},
    {"from": "temp", "to": "temp", "id": "left", "label": "still there"},
    {"from": "h", "to": "temp", "label": "`RemoveAll()`"}
  ],
  "steps": [
    {"nodes": ["asli", "copy"], "edges": ["asli>copy"], "token": {"edge": "asli>copy", "label": "ctx"}, "text": "The `Logger` and `Timeout` middleware replace `c.Request` with a copy: `c.Request.WithContext(ctx)`."},
    {"nodes": ["h", "copy"], "edges": ["h>copy"], "text": "The handler reads the form through that copy."},
    {"nodes": ["copy", "temp"], "edges": ["copy>temp"], "token": {"edge": "copy>temp", "label": "file"}, "text": "An upload bigger than 32 MiB is written by Go to the temp folder, and recorded on the copy."},
    {"nodes": ["asli"], "edges": ["clean"], "text": "When the request ends, Go only cleans up the form of the original request."},
    {"nodes": ["temp"], "edges": ["left"], "text": "The temporary file is missed, and is still there after the response."},
    {"nodes": ["h", "temp"], "edges": ["h>temp"], "token": {"edge": "h>temp", "label": "delete"}, "text": "The fix in step 40: the handler itself calls `RemoveAll()` once it is done with the form."}
  ]
}
```

## Step 39: list of fixes

| Shortcoming | Fix in step 40 |
| --- | --- |
| the file content isn't checked | read the first 512 bytes with `http.DetectContentType` |
| a big body is read first | `http.MaxBytesReader`: stop reading as soon as the limit is passed |
| temporary files are left behind | `RemoveAll()` after the form has been used |
| a batch is half saved | check **all** files first, then save; delete them again if it fails halfway |
| names can be guessed | random names from `crypto/rand` |
| no login | admin only: `RequireLogin` (step 34) and `RequireAdmin` (step 33) |
| limits are written in the code | move to `config.yaml` |

**Now our API can** reject files that are clearly wrong (no file, too many, too big, wrong extension), and files no longer overwrite each other.

## Step 40: the complete upload

In this step you will close the seven upload shortcomings from step 39, so uploads are ready for real use.

**Problem:** the seven shortcomings in the step 39 table. The code gets much longer, so the upload rules move to a **service**, just like products in step 7. The handler only deals with HTTP.

| Part | Its job |
| --- | --- |
| `config.yaml` + `UploadConfig` | folder, size limit per file, number of files |
| `service/upload.go` (new) | count, size, real type, random name, save all or nothing |
| `handler/upload.go` | body limit, read the form, turn form errors into `AppError`, send URLs |
| `main.go` | upload routes go through `RequireLogin` and `RequireAdmin`: admin only |

**What to do** (the order matches the next slides):

1. Terminal 1: press **Ctrl+C**.
2. `config.yaml`: add an `upload` section.
3. `internal/config/config.go`: add `UploadConfig` and two rules in `Validate`.
4. Create a new file `internal/service/upload.go` (six parts).
5. Replace everything in `internal/handler/upload.go` (five parts).
6. `cmd/api/main.go`: create the upload service and attach `RequireLogin` + `RequireAdmin`.

Until everything is done, `go run` will fail. That is normal: run the server after item 6.

## Step 40: config.yaml

**What to do:** open `config.yaml` (in the `toko` folder), then insert the green lines at the very bottom, after the `auth` section. Save.

@@diff step39/config.yaml step40/config.yaml@@

**Code that may look unfamiliar:**

- `upload:`: a new section. The lines below it are indented by two spaces, so all three belong to `upload`. In YAML, the number of spaces at the start of a line matters.
- `dir: uploads`: the target folder, relative to where the server runs.
- `max_file_size: 2097152`: the limit for one file in bytes (2 MiB). Viper reads it as a plain number.
- `max_files: 5`: at most 5 files per request. Like other settings, the value can be replaced through an env, for example `APP_UPLOAD_MAX_FILES=3`.

## Step 40: config.go

**What to do:** open `internal/config/config.go`, then insert the green lines in the three places in **Where**. Save.

@@diff step39/internal/config/config.go step40/internal/config/config.go@@

**Code that may look unfamiliar:**

- `Upload UploadConfig \`mapstructure:"upload"\``: remember: the `mapstructure` tag tells Viper that this field is filled from the `upload` section in the YAML (step 14).
- `MaxFileSize int64`: `int64` is a big whole number. File sizes in Go (`file.Size`) are also `int64`, so they can be compared directly.
- `check(c.Upload.Dir != "", "upload.dir is required")`: remember: a rule in `Validate` (step 15). If the condition is false, that message goes into the error list, and the server refuses to start.
- `&&`: "and". Both limits must be at least 1.

## Step 40: UploadService (1/6)

**Create a new file** `internal/service/upload.go`. Copy part 1, then paste parts 2 to 6 below it, in order.

**Part 1 of 6:**

@@code step40/internal/service/upload.go 1-33@@

**Code that may look unfamiliar:**

- `"crypto/rand"`: a safe random number generator (it can't be guessed). `"encoding/hex"`: writes bytes as the characters 0-9 and a-f.
- `"io"` and `"os"`: built-in packages for reading and writing data, and for creating and deleting files.
- `allowedTypes`: a map from the type **detected from the file content** to the extension for the new name. A type like `image/png` is called a **MIME type**: the standard name for a kind of file content. The extension from the client's name is no longer used.
- `cfg config.UploadConfig`: the service keeps the `upload` section of the config, just like `ProductService` keeps `CacheConfig`.
- `MaxBody()`: 5 × 2 MiB + 1 MiB = **11 MiB**, the biggest body that still makes sense. The extra 1 MiB is for the separators and headers of each multipart part. `int64(...)` turns `MaxFiles` (type `int`) into `int64`, because Go won't multiply two different number types.

## Step 40: UploadService (2/6)

**Part 2 of 6** (paste below part 1). `Save` starts by **checking** every file:

@@code step40/internal/service/upload.go 35-54@@

**Code that may look unfamiliar:**

- `func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error)`: takes a list of files and returns **two values**: the list of new names and an error.
- `return nil, apperror.New(...)`: failure: an empty name list (`nil`) and an `AppError`. The service already knows the answer for the client (400, 413, 415), just like `AuthService` in step 29.
- `fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)`: build a text. `%d` is replaced by the number `MaxFiles`.
- `exts := make([]string, len(files))`: a slice of `len(files)` empty texts, one place for each file's extension.
- `for i, f := range files`: `i` is the index (starting at 0), `f` is the file.
- Round 1 only **checks**, through `s.check`. If one file is wrong, the function stops before anything is written to disk.

## Step 40: UploadService (3/6)

**Part 3 of 6** (paste below part 2). Only after everything passes is it saved:

@@code step40/internal/service/upload.go 56-70@@

**Code that may look unfamiliar:**

- `os.MkdirAll(s.cfg.Dir, 0o755)`: create the upload folder if it doesn't exist (together with its parent folders). `0o755` is the folder permission: the owner may write, others may only read.
- Round 2 saves the files one by one through `s.save`. If it fails halfway (for example, the disk is full), `s.remove(names)` deletes the files already saved. The result: either all files are saved, or none at all.
- `return nil, err`: other errors (failing to open or write a file) are returned as they are, and then `ErrorHandler` answers 500 and writes the details to the log.

## Step 40: UploadService (4/6)

**Part 4 of 6** (paste below part 3):

@@code step40/internal/service/upload.go 72-92@@

**Code that may look unfamiliar:**

- `src, err := f.Open()`: open the uploaded file's content for reading.
- `defer src.Close()`: `defer` delays a command until the function ends. So the file is always closed, whichever `return` the function leaves through.
- `head := make([]byte, 512)`: room for the first 512 bytes.
- `n, _ := io.ReadFull(src, head)`: read up to 512 bytes. `n` is the number of bytes read. A smaller file is fine, so its error is thrown away on purpose with `_`.
- `http.DetectContentType(head[:n])`: guess the file type from **the marks at the start of its content** (*magic bytes*). PNG always starts with `\x89PNG`, JPEG starts with `\xFF\xD8\xFF`. Text named `virus.png` is detected as `text/plain; charset=utf-8`. `head[:n]` means only the first `n` bytes.
- `ext, ok := allowedTypes[...]`: reading a map with two values. `ok` is `false` if the type isn't in the list.

## Step 40: UploadService (5/6)

**Part 5 of 6** (paste below part 4):

@@code step40/internal/service/upload.go 94-118@@

**Code that may look unfamiliar:**

- `os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)`: create a new file for writing. `|` combines options. `os.O_EXCL` makes `OpenFile` fail if the name already exists, so even if a random name happens to repeat, an old file is **never overwritten**.
- `_, err = io.Copy(dst, src)`: copy the whole content from the uploaded file to the target file. The sign is `=` (not `:=`) because `err` was already created earlier.
- `if cerr := dst.Close(); err == nil { err = cerr }`: close the target file. If copying succeeded but closing failed, the closing error is used.
- `os.Remove(path)`: a half-written file is thrown away.
- The service doesn't use `c.SaveUploadedFile`, because the service doesn't know about Gin.

## Step 40: UploadService (6/6)

**Part 6 of 6** (paste below part 5, then save):

@@code step40/internal/service/upload.go 120-132@@

**Code that may look unfamiliar:**

- `remove`: delete files that were already saved. Used in round 2 when a batch fails halfway.
- `rand.Read(b)`: fill `b` with 8 random bytes from `crypto/rand`.
- `hex.EncodeToString(b) + ext`: 8 bytes become 16 **hex** characters (0-9 and a-f), then the extension is added. For example `3f9a1c0be2d47a65.png`. It can't be guessed from another file's name.

## Step 40: handler (1/5)

**Replace everything in** `internal/handler/upload.go`: delete everything in it, then copy parts 1 to 5 (five slides, with explanations in between), in order. `UploadHandler` now receives the service, not a folder name.

**Part 1 of 5:**

@@code step40/internal/handler/upload.go 1-27@@

**Code that may look unfamiliar:**

- `svc *service.UploadService`: the handler keeps the upload service. Checking and saving are handed over to it.
- `Register(r gin.IRouter, auth, admin gin.HandlerFunc)`: `auth, admin gin.HandlerFunc` means two parameters of the same type. They hold the middleware `RequireLogin` and `RequireAdmin` from `main.go`.
- `r.POST("/images", auth, admin, h.single)`: a route can be given several handlers. Gin runs them in order: check login, check admin, then `single`. The same as `POST /products` in step 34.

## Step 40: handler (2/5)

**Part 2 of 5** (paste below part 1):

@@code step40/internal/handler/upload.go 29-44@@

**Code that may look unfamiliar:**

- `h.limitBody(c)`: limit the body size **before** the form is read (part 4).
- `c.Error(formError(err))`: turn the error from `FormFile` into the right `AppError` (part 5).
- `defer c.Request.MultipartForm.RemoveAll()`: after the handler finishes, delete this form's temporary files. This is the fix for the files left behind in step 39.
- `[]*multipart.FileHeader{file}`: create a slice holding one file, because `Save` takes a list.
- `"/uploads/" + names[0]`: the response holds a **URL** (an address for opening the file), not just a file name. `names[0]` is the first item of the slice.

## Step 40: handler (3/5)

**Part 3 of 5** (paste below part 2):

@@code step40/internal/handler/upload.go 46-65@@

`many` follows the same pattern for many files from the field `images`: limit the body, read the form, `defer form.RemoveAll()`, hand over to the service, then answer with a list of URLs.

**Code that may look unfamiliar:**

- `urls := make([]string, len(names))`: a slice with the same length as `names`.
- `for i, name := range names { urls[i] = "/uploads/" + name }`: fill each place with that file's URL.

Parts 4 and 5 come after the next three explanation slides.

## Step 40: what `MaxBytesReader` is

`limitBody` is called at the start of `single` and `many`. Before looking inside it, meet three terms:

| New term | What it means |
| --- | --- |
| **body** | the content of a request after the headers. For an upload, the body holds the bytes of the files being sent |
| **reader** | a data source that is read bit by bit. `c.Request.Body` is a reader: Go doesn't receive the body all at once, it reads it piece by piece as it arrives over the network |
| `http.MaxBytesReader` | a reader that **wraps** the original body and counts every byte that passes. As soon as the limit is passed, it stops reading |

Like a water meter with an automatic tap: the water (bytes) still flows through the same pipe, but as soon as the amount passes the limit, the tap closes.

## Step 40: the body limit, the idea

What happens when `raksasa.png` (50 MB) is sent to `POST /images`:

| No | What happens |
| --- | --- |
| 1 | `limitBody` wraps the body in a `MaxBytesReader` with a limit of `MaxBody()` = 11 MiB. No byte has been read yet |
| 2 | `c.FormFile("image")` starts reading the body **through that wrapper**. Every piece is counted |
| 3 | as long as the total is still under 11 MiB, pieces are passed on as usual |
| 4 | as soon as it passes 11 MiB, the wrapper stops reading and returns a `*http.MaxBytesError` |
| 5 | `FormFile` fails with that error, then `formError` turns it into an `AppError` 413 `too_large` |
| 6 | Go sends the 413 response, then closes the connection. The client stops sending the rest of the file |

We try it ourselves on the "compared with step 39" slide: 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent. In step 39, all 52,429,001 bytes were sent first, over 5 seconds.

```anim
{
  "title": "MaxBytesReader stops raksasa.png at 11 MiB",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mbr", "label": "`MaxBytesReader`", "sub": "limit 11 MiB"},
    {"id": "ff", "label": "`FormFile`"},
    {"id": "fe", "label": "`formError`"}
  ],
  "edges": [
    {"from": "client", "to": "mbr", "label": "body"},
    {"from": "mbr", "to": "ff"},
    {"from": "ff", "to": "fe", "label": "error"},
    {"from": "fe", "to": "client", "label": "413", "dashed": true}
  ],
  "steps": [
    {"nodes": ["mbr"], "text": "`limitBody` wraps the body in a `MaxBytesReader` with an 11 MiB limit; no byte has been read yet."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "text": "`c.FormFile(\"image\")` starts reading the body through that wrapper; every piece is counted."},
    {"nodes": ["client", "mbr", "ff"], "edges": ["client>mbr", "mbr>ff"], "token": {"edge": "mbr>ff", "label": "bytes"}, "text": "As long as the total is under 11 MiB, pieces are passed on as usual."},
    {"nodes": ["mbr", "ff"], "edges": ["mbr>ff"], "token": {"edge": "mbr>ff", "label": "err"}, "text": "As soon as it passes 11 MiB, the wrapper stops reading and returns a `*http.MaxBytesError`."},
    {"nodes": ["ff", "fe"], "edges": ["ff>fe"], "token": {"edge": "ff>fe", "label": "err"}, "text": "`FormFile` fails, then `formError` turns it into an `AppError` 413 `too_large`."},
    {"nodes": ["fe", "client"], "edges": ["fe>client"], "token": {"edge": "fe>client", "label": "413"}, "text": "Go sends the 413 response, then closes the connection; the client stops sending the rest of the file."}
  ]
}
```

## Step 40: why checking each file's size is not enough

The service already checks the size of each file (at most 2 MiB). Why do we still need `MaxBytesReader`?

| | Per-file check (`check` in the service) | `MaxBytesReader` (in the handler) |
| --- | --- | --- |
| When it works | **after** the whole body has arrived and the form has been read | **while** the body is being read |
| What it counts | the size of one file | the total bytes of the whole body |
| Its limit | 2 MiB per file, exact | 11 MiB for everything, rough |
| `raksasa.png` 50 MB | if it is the only check (step 39): 50 MB is received first, then rejected | stops at about 11 MiB |
| `besar.jpg` 3 MB | rejected with 413 `file_too_large`, with the file name in the message | passes, because 3 MB is still under 11 MiB |

So the two complete each other. `MaxBytesReader` is the front door that turns away huge uploads from the start. The per-file check gives an exact limit and a clear message.

## Step 40: handler (4/5): `limitBody`

**Part 4 of 5** (paste below part 3):

@@code step40/internal/handler/upload.go 67-70@@

| Part | Meaning |
| --- | --- |
| `c.Request.Body` | the original body: a reader from the network |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | wrap the original body in a counter, with a limit of `MaxBody()` = 11 MiB (number 1) |
| `c.Writer` | passed in so the wrapper can ask Go to close the connection after the response is sent (number 6) |
| `c.Request.Body = ...` | replace the body with its wrapper. Everything that reads the body after this (`FormFile`, `MultipartForm`) goes through the counter |

That is why `limitBody` must be called **before** the form is read. If it came after, the body would already be fully read, and the limit would be useless.

**Code that may look unfamiliar:**

- `func (h *UploadHandler) limitBody(c *gin.Context)`: a method with no return value. It only replaces `c.Request.Body`.

## Step 40: handler (5/5): `formError`

**Part 5 of 5** (paste below part 4, then save):

@@code step40/internal/handler/upload.go 72-83@@

An error from `FormFile` or `MultipartForm` is turned into an `AppError`. Read from the top, the first match wins:

| The question | Answer to the client |
| --- | --- |
| `errors.As(err, &tooBig)`: is this an error from `MaxBytesReader`? (number 5) | 413 `too_large` |
| `errors.Is(err, http.ErrMissingFile)`: is the `image` field missing? | 400 `no_file` |
| neither: the body isn't multipart, or is broken | 400 `bad_request` |

**Code that may look unfamiliar:**

- `var tooBig *http.MaxBytesError`: an empty spot for `errors.As`, just like `var appErr` in step 26.
- `switch { case ...: }`: a `switch` with no value in front. Each `case` holds a condition, and the first one that is true runs. `default` runs if nothing matches.
- Remember: `errors.As` checks whether `err` contains an error of that type, then copies it into `tooBig`. `errors.Is` checks whether `err` is (or wraps) a specific error (step 25).
- The `ErrorHandler` middleware doesn't need to change at all: what reaches it is already an `AppError`.

```anim
{
  "title": "formError: the first match wins",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "error from `FormFile`", "sub": "or `MultipartForm`"},
    {"id": "big", "label": "from `MaxBytesReader`?", "sub": "`errors.As(err, &tooBig)`", "kind": "decision"},
    {"id": "s413", "label": "413", "sub": "`too_large`", "kind": "end"},
    {"id": "miss", "label": "the `image` field missing?", "sub": "`http.ErrMissingFile`", "kind": "decision"},
    {"id": "s400n", "label": "400", "sub": "`no_file`", "kind": "end"},
    {"id": "s400b", "label": "400", "sub": "`bad_request`: not multipart, or broken", "kind": "end"}
  ],
  "edges": [
    {"from": "err", "to": "big"},
    {"from": "big", "to": "s413", "label": "yes", "beside": true},
    {"from": "big", "to": "miss", "label": "no"},
    {"from": "miss", "to": "s400n", "label": "yes", "beside": true},
    {"from": "miss", "to": "s400b", "label": "no"}
  ],
  "steps": [
    {"nodes": ["err", "big"], "edges": ["err>big"], "token": {"edge": "err>big", "label": "err"}, "text": "An error from `FormFile` or `MultipartForm` is turned into an `AppError`; read from the top, the first match wins."},
    {"nodes": ["s413"], "edges": ["big>s413"], "token": {"edge": "big>s413", "label": "413"}, "text": "`errors.As(err, &tooBig)`: an error from `MaxBytesReader` (number 5) → 413 `too_large`."},
    {"nodes": ["miss", "s400n"], "edges": ["big>miss", "miss>s400n"], "token": {"edge": "big>miss", "label": "err"}, "text": "`errors.Is(err, http.ErrMissingFile)`: the `image` field is missing → 400 `no_file`."},
    {"nodes": ["s400b"], "edges": ["miss>s400b"], "token": {"edge": "miss>s400b", "label": "400"}, "text": "Neither: the body isn't multipart, or is broken → 400 `bad_request`."}
  ]
}
```

## Step 40: main.go

**What to do:** open `cmd/api/main.go`, find the two places in **Where**, delete the red lines, and type the green lines. Save.

@@diff step39/cmd/api/main.go step40/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `handler.NewUploadHandler(service.NewUploadService(cfg.Upload))`: create the upload service from the `upload` section of the config, then hand it straight to the handler. The folder `"uploads"` is no longer written in the code.
- `uploadH.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: remember: `RequireLogin` rejects guests with 401, `RequireAdmin` rejects customers with 403 (steps 33 and 34). The same as the product write routes.

## Step 40: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened):

```text
...
[GIN-debug] POST   /images                   --> toko/internal/handler.(*UploadHandler).single-fm (11 handlers)
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

The number `(11 handlers)` went up from 9: two new middleware (`RequireLogin` and `RequireAdmin`) now sit in front of the upload handlers.

**If your result is different:** real examples of what happens if a part is missing.

Part 5 of the handler (`formError`) isn't pasted yet:

```text
# toko/internal/handler
internal/handler/upload.go:4:2: "errors" imported and not used
internal/handler/upload.go:10:2: "toko/internal/apperror" imported and not used
internal/handler/upload.go:34:11: undefined: formError
internal/handler/upload.go:51:11: undefined: formError
```

The file `internal/service/upload.go` hasn't been created yet:

```text
# toko/internal/handler
internal/handler/upload.go:16:15: undefined: service.UploadService
internal/handler/upload.go:19:36: undefined: service.UploadService
```

The `upload` section hasn't been added to `config.yaml` yet:

```text
2026/12/30 14:41:37 config: invalid config:
upload.dir is required
upload.max_file_size and max_files must be at least 1
exit status 1
```

Read the file name and line number at the start of the message (for example `upload.go:34`), then compare it with the matching slide.

## Step 40: without a token and with a customer token

**Terminal 2 (for trying it):** empty `uploads`, then send `kopi.png` **without** a token:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

Guests are rejected with 401. Now log in as **ani** (a customer, step 29):

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Expected result** (the token will differ):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiY3VzdG9tZXIiLCJzdWIiOiIzIiwiZXhwIjoxNzk4NjE3Mjc3LCJpYXQiOjE3OTg2MTYzNzd9.uCAATlojZbvC8i9gzKI4WurvkzphPL2DOkSUg2vgvBs","refresh_token":"7UN32TAAVP6JHQ7EFSFHY76ASA","token_type":"Bearer","expires_in":900}
```

Remember how to store a token (step 32): copy the `access_token` value in **your result** (the text between the quotes, starting with `eyJ`, without the quotes), then store it in a terminal variable. This time it is called `TOKEN_ANI`, so it doesn't get mixed up with the admin token:

```bash
export TOKEN_ANI=eyJhbGciOi...
```

Replace `eyJhbGciOi...` with your own token. Its value will differ from the example. Then try an upload with ani's token:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN_ANI" -F image=@kopi.png localhost:8080/images
```

**Expected result:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

The customer is rejected with 403: logged in, but not an admin.

## Step 40: log in as the admin

Now log in as **budi**, our admin since step 33:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (the token will differ):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3Mjc4LCJpYXQiOjE3OTg2MTYzNzh9.wXoVE96RX6-CEzBLKeOdYqyNvgqDASvvjcAGGw7gxzw","refresh_token":"H4ZRF6QNKPFGY3NQ2JZ3E46MZ5","token_type":"Bearer","expires_in":900}
```

Copy your own `access_token`, then:

```bash
export TOKEN=eyJhbGciOi...
```

`TOKEN` is used until step 46 for every admin request. `export` only works in the terminal where you typed it, so always send admin requests from **Terminal 2**.

**If your result is different** (this applies to every request with a token in steps 40 to 46):

| Result | Meaning | What to do |
| --- | --- | --- |
| `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]` | the token is older than 15 minutes (`"expires_in":900`), or was copied wrong | log in as budi again, then `export TOKEN=...` with the new token |
| `{"error":{"code":"unauthorized","message":"login required"}} [401]` | `$TOKEN` is empty, for example because you are using another terminal | run `export TOKEN=...` again in this terminal |

Restarting the server doesn't invalidate the token, because the secret stays the same (`APP_AUTH_SECRET`).

## Step 40: run and try it (1/2)

Upload with the admin token:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Expected result** (the file name is random, so it will differ):

```text
{"url":"/uploads/0966cd2cdf13f924.png"} [201]
```

It works, and the response holds a URL with a random 16-character name. Then the wrong files:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@virus.png localhost:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@besar.jpg localhost:8080/images
```

```text
{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}} [413]
```

Look at `virus.png`: rejected with 415, even though its name ends in `.png`. Its content is checked, not its name.

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F name=kopi localhost:8080/images
```

```text
{"error":{"code":"no_file","message":"send at least one image file"}} [400]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -X POST localhost:8080/images -H 'Content-Type: application/json' -d '{}'
```

```text
{"error":{"code":"bad_request","message":"body must be multipart/form-data"}} [400]
```

A form without the `image` field is answered `no_file`, a JSON body is answered `bad_request`: two branches of `formError`.

## Step 40: run and try it (2/2)

Still in **Terminal 2**, now `/images/many`:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

**Expected result:**

```text
{"urls":["/uploads/06c57da84a263cb7.png","/uploads/4be7f186dda67828.png"]} [201]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png localhost:8080/images/many
```

```text
{"error":{"code":"too_many_files","message":"at most 5 files per request"}} [400]
```

A summary of every try in this step:

| Try | Status | Rejected by |
| --- | --- | --- |
| no token | 401 | `RequireLogin` |
| customer token (ani) | 403 | `RequireAdmin` |
| `kopi.png` | 201 | |
| `virus.png` (text) | 415 | `check`: the content isn't PNG or JPEG |
| `besar.jpg` 3 MB | 413 | `check`: bigger than `max_file_size` |
| form without a file | 400 | `formError`: `http.ErrMissingFile` |
| JSON body | 400 | `formError`: not multipart |
| many: 2 files | 201 | |
| many: 6 files | 400 | `Save`: more than `max_files` |

## Step 40: compared with step 39

**Try it yourself:** repeat the tries that went wrong in step 39. Count the files in `uploads` first (1 + 2 files were saved above):

```bash
ls uploads | wc -l
```

```text
3
```

One good file and one file that is too big in one request, then count again:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
```

```text
{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}} [413]
```

```bash
ls uploads | wc -l
```

```text
3
```

Still 3: `kopi.png` is **not** saved, because every file is checked first. Finally, the 50 MB `raksasa.png` at 10 MB per second, then the temp folder:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' -H "Authorization: Bearer $TOKEN" -F image=@raksasa.png localhost:8080/images
```

```text
{"error":{"code":"too_large","message":"request body is too large"}} [413] upload=11599872 time=1.104262
```

```bash
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

**Expected result:** no output. No temporary file is left behind.

| Try | Step 39 | Step 40 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` | 413, but `kopi.png` was already saved | 413, `uploads` stays at 3: **nothing** is saved |
| `raksasa.png` 50 MB | 413 after 5 seconds, 52,429,001 bytes sent, a 50 MB temporary file left behind | 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent, the temp folder is empty |

## Step 40: if the disk fails halfway

Just read this, no need to try it.

What if the first file is already saved and then the second one fails to be written (for example, the disk is full)? We simulated this with `ulimit -f 1000` before starting the server. `ulimit -f` limits the size of files a program may write (here about 1 MB). Then we sent `kopi.png` + `galeri.png` (a real 1.4 MB PNG) to `/images/many`:

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
```

`uploads` stays at 0 files: the `kopi.png` that was briefly saved is deleted again by `s.remove(names)`. The cause is written to the server log, not sent to the client:

```text
time=2026-12-30T14:41:24.203+07:00 level=ERROR msg="request failed" request_id=98762c9812ac8b9a error="write uploads/36674dc1c79a276a.png: file too large"
```

## Step 40: but one thing is still missing

The API gives a URL. **Try it yourself:** upload `kopi.png`, then open the URL from its response:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Expected result:**

```text
{"url":"/uploads/4fcfc8f56b026055.png"} [201]
```

Replace `4fcfc8f56b026055.png` in the next command with the file name from **your result**:

```bash
curl -i localhost:8080/uploads/4fcfc8f56b026055.png
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55
X-Request-Id: ce6770228328f099
Date: Wed, 30 Dec 2026 07:39:39 GMT
Content-Length: 64

{"error":{"code":"route_not_found","message":"route not found"}}
```

404. The file is in the `uploads` folder, but there is no route that serves it yet. Product images can't be shown in the app.

**Now our API can** accept uploads with complete checks: admin only, size limited from the start, real content checked, all files succeed or none do, and random names.

## Step 41: serving images

In this step you will make uploaded images openable through a URL.

**Problem:** the URL from step 40 is answered with 404.

Gin can serve the content of one folder with one line, `r.Static`. "Static" means files are served as they are, with no handler processing them.

**What to do:**

1. Terminal 1: press **Ctrl+C**.
2. Open `cmd/api/main.go`, find the place in **Where** (right before `r.Run`), then insert the two green lines. Save.

@@diff step40/cmd/api/main.go step41/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `r.Static("/uploads", cfg.Upload.Dir)`: register the route `GET /uploads/*filepath`. `*filepath` means "whatever is left of the address". A request for `/uploads/abc.png` reads the file `abc.png` from the upload folder.
- It doesn't clash with the upload routes, because uploads use another prefix (`POST /images`). If `Static` and another route share a prefix, Gin panics at startup. The explanation is in [Golang Gin: Uploads, Files & Static](#gin--file-static).
- Anyone may look at product images, so `Static` doesn't use `RequireLogin`.

## Step 41: run and try it (1/2)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

Two new routes from `r.Static`: `GET` and `HEAD` (`HEAD` is the same as `GET`, but only the headers, with no body).

**Terminal 2 (for trying it):** empty `uploads`, then upload `kopi.png`. Remember: `$TOKEN` is the admin token from step 40. If you get `invalid or expired token`, log in as budi again and `export TOKEN=...`.

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

**Expected result:**

```text
{"url":"/uploads/3ac8ac6ae6c89307.png"} [201]
```

Now download that URL. Replace `3ac8ac6ae6c89307.png` with the file name from **your result**:

```bash
curl -s -D - -o unduh.png localhost:8080/uploads/3ac8ac6ae6c89307.png
```

**Expected result:**

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 73
Content-Type: image/png
Last-Modified: Wed, 30 Dec 2026 07:41:57 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: 634b496eeec8523e
Date: Wed, 30 Dec 2026 07:41:57 GMT
```

| Part of the command | Meaning |
| --- | --- |
| `-D -` | print the response headers to the screen (`-` means the screen) |
| `-o unduh.png` | save the body (the image content) to the file `unduh.png`, not to the screen |

Look at `200 OK`, `Content-Length: 73`, and `Content-Type: image/png`: the server sends a 73-byte image.

## Step 41: run and try it (2/2)

Make sure the downloaded file is exactly the same as the uploaded one. `cmp` compares two files byte by byte, and stays silent if they are the same. `&& echo SAMA` means "if `cmp` succeeds, print SAMA" (SAMA is Indonesian for "same"):

```bash
cmp unduh.png kopi.png && echo SAMA
```

**Expected result:**

```text
SAMA
```

Three URLs that must not succeed:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/uploads/tidakada.png
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/uploads/
```

```text
<!doctype html>
<meta name="viewport" content="width=device-width">
<pre>
</pre>
 [404]
```

```bash
curl -s -w ' [%{http_code}]\n' --path-as-is localhost:8080/uploads/../config.yaml
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

- `tidakada.png`: the file doesn't exist, 404.
- `/uploads/`: an empty HTML page with 404. The list of file names in the folder is **not** shown.
- `--path-as-is` makes curl send `..` as it is. A file outside the upload folder (`config.yaml`) can't be read.

`Content-Type: image/png` is chosen from the file extension. Because the extension comes from detecting the content (step 40), a text file will never be served as an image or as HTML.

## Step 41: in production

Storing files on the server's disk is enough for learning and for small apps. In production, usually:

| Problem with local disk | Common solution |
| --- | --- |
| more than one server: a file exists on only one of them | **object storage** (a service made for storing files): Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| the server or container is replaced on **deploy** (installing a new version): the files are lost with it | object storage, separate from the API server |
| images put load on the API and its bandwidth | a **CDN** (a network of servers in many cities that keep copies of files) in front of the storage |
| big files through the API take time and connections | a **presigned URL** (a one-time upload address with temporary permission): the client uploads straight to the storage |

The checks from step 40 stay the same. Only the `save` function changes, and the returned URL points to the storage or the CDN. That part isn't built in these slides.

## Step 41: but something is still missing

Images can now be uploaded and opened. But which product does an image belong to? **Try it yourself** in Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} [200]
```

No image. The `products` table also has no place for an image yet. Look at the table's shape with `psql` (the terminal program for PostgreSQL). `\d products` means "show the columns of the table `products`":

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c '\d products'
```

**Expected result:**

```text
                                       Table "public.products"
   Column   |           Type           | Collation | Nullable |               Default                
------------+--------------------------+-----------+----------+--------------------------------------
 id         | bigint                   |           | not null | nextval('products_id_seq'::regclass)
 name       | character varying(100)   |           | not null | 
 price      | bigint                   |           | not null | 
 created_at | timestamp with time zone |           | not null | now()
 updated_at | timestamp with time zone |           | not null | now()
Indexes:
    "products_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "products_price_check" CHECK (price > 0)
```

There is no column for an image. Uploads and products still stand on their own. The admin app has to remember by itself which URL belongs to which product, and the shopper app doesn't know which image to show.

**If your result is different:** if the terminal answers `psql: command not found` (or another message containing `command not found`), the `psql` program isn't installed (it usually comes with PostgreSQL). If the connection is refused, the address in the command must match `database.dsn` in `config.yaml`.

In step 42 we attach the image to the product: a new column `image_url` and a route `POST /products/:id/image`.

**Now our API can** accept, check, and serve product images.

## Step 42: attaching the image to a product

In this step you will store the image address on the product itself, through a new route `POST /products/:id/image`.

**What it is for:** the shopper app only needs to call `GET /products/1`, and it immediately knows which image to show. The admin needs only one request to replace a product photo, and the old photo is cleaned up too.

**Problem:** in step 41, uploads and products stand on their own. The `products` table has no column for an image yet.

| Part | What is added |
| --- | --- |
| migration `00005` | an `image_url` column in the `products` table |
| `model.Product` | an `ImageURL` field |
| repository | `UpdateImage`: changes only the image column |
| `ProductService` | `SetImage`: save the file, attach it to the product, delete the old file |
| `ProductHandler` | the route `POST /products/:id/image`, admin only |

**What to do** (one slide per file, in the same order):

1. Terminal 1: press **Ctrl+C**.
2. Create the migration file `internal/migrations/00005_add_product_image.sql`.
3. Change `internal/model/product.go`, `internal/repository/product.go`, `internal/repository/gorm.go`, and `internal/repository/memory.go`.
4. Change `internal/service/product.go` (three slides) and `internal/service/upload.go`.
5. Change `internal/handler/upload.go`, `internal/handler/product.go` (two slides), then `cmd/api/main.go`.

That is 11 files. Until everything is done, `go run` will fail. That is normal.

## Step 42: migration and model

**Create a new file** `internal/migrations/00005_add_product_image.sql` (in the same folder as `00001` to `00004`):

@@code step42/internal/migrations/00005_add_product_image.sql@@

**Code that may look unfamiliar:**

- `-- +goose Up` and `-- +goose Down`: remember: goose markers (step 10). `Up` runs when the migration is applied, `Down` when it is rolled back.
- `ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT ''`: add a text column `image_url`. Existing products automatically get the empty value `''`.
- `DROP COLUMN image_url`: remove the column again.

This migration runs automatically when the server starts, just like `00001` to `00004`.

Then open `internal/model/product.go` and insert the green line:

@@diff step41/internal/model/product.go step42/internal/model/product.go@@

**Code that may look unfamiliar:**

- `ImageURL string \`json:"image_url,omitempty"\``: a new field. GORM fills it from the `image_url` column.
- `omitempty`: if the value is empty (`""`), the field `image_url` isn't sent in the JSON. Products without an image keep the same shape as before.

## Step 42: repository

Open `internal/repository/product.go` and insert one new method in the interface:

@@diff step41/internal/repository/product.go step42/internal/repository/product.go@@

Then open `internal/repository/gorm.go` and insert the method `UpdateImage` at the end of the file:

@@diff step41/internal/repository/gorm.go step42/internal/repository/gorm.go@@

**Code that may look unfamiliar:**

- `UpdateImage(ctx, id, url) (model.Product, error)`: everything that satisfies the `ProductRepository` interface must now have this method. That is why the memory repository (next slide) must get it too.
- `p := model.Product{ID: id}`: a struct with only the `ID`. GORM uses that `ID` for `WHERE id = ...`.
- `Model(&p).Update("image_url", url)`: changes only one column (GORM also fills `updated_at`). Name and price are untouched.
- `Clauses(clause.Returning{})`: remember: asks PostgreSQL to send back the latest content of the row (step 11). So `p` immediately holds the complete product.
- `res.RowsAffected == 0`: there is no row with that id, so `model.ErrNotFound`.

## Step 42: the memory repository

Open `internal/repository/memory.go`. This repository is used in tests (step 47), so it must also have `UpdateImage`. Insert the green lines in two places:

@@diff step41/internal/repository/memory.go step42/internal/repository/memory.go@@

**Code that may look unfamiliar:**

- `p.ImageURL = r.products[i].ImageURL`: a normal `Update` (changing name and price) keeps the old image, just like the GORM version that doesn't touch the `image_url` column.
- `r.mu.Lock()` and `defer r.mu.Unlock()`: remember: lock the slice while it is being changed, so simultaneous requests don't corrupt the data (step 4).
- `r.index(id)`: a helper function that already exists in this file. It returns the product's position in the slice, or `-1` if it isn't there.

## Step 42: SetImage in the service (1/3)

Open `internal/service/product.go`. Two small changes first: the imports and the `uploads` field:

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=1-2@@

**Code that may look unfamiliar:**

- `"mime/multipart"` and `"path"`: built-in packages. `multipart` for the uploaded file type, `path` for working with URL paths.
- `uploads *UploadService`: `ProductService` uses the `UploadService` from step 40 to save images. Both are in the `service` package, so writing `UploadService` without a prefix is enough.
- `NewProductService(..., uploads *UploadService)`: a new fourth parameter. That is why `main.go` must change later too.

## Step 42: SetImage in the service (2/3)

Still in `internal/service/product.go`. Raise the cache key version from `v1` to `v2` (the reason is on the slide "why the cache key goes up to v2"):

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=3@@

**Code that may look unfamiliar:**

- `fmt.Sprintf("toko:product:v2:%d", id)`: remember: build the Redis key from the product id, for example `toko:product:v2:1` (step 18). Only the version number changes.

## Step 42: SetImage in the service (3/3)

Still in `internal/service/product.go`. Insert the method `SetImage` at the end of the file. Save.

@@diff step41/internal/service/product.go step42/internal/service/product.go hunks=4@@

| No | What it does | Why |
| --- | --- | --- |
| 1 | `s.repo.Get`: check the product first | a product that doesn't exist is answered 404, and no file has been saved yet |
| 2 | `s.uploads.Save`: the checks and saving from step 40 | the rules are exactly the same as `POST /images` |
| 3 | `UpdateImage`: write the URL to the database | if it fails, the new file is thrown away again |
| 4 | delete the old file | replaced photos don't pile up on disk |
| 5 | `s.forget`: delete this product's cache | the next `GET` reads the new data |

**Code that may look unfamiliar:**

- `path.Base("/uploads/abc.png")` gives `abc.png`: the last part of the path, which is the file name in the upload folder.
- `s.uploads.Remove(...)`: delete a file through the method `Remove` of `UploadService` (next slide).
- Remember: `s.forget(ctx, id)` deletes this product's cache from Redis (step 16).

## Step 42: UploadService.Remove

Open `internal/service/upload.go`. The method `remove` is renamed to `Remove` (capital letter: usable from outside `UploadService`), in two places. Delete the red lines and type the green lines. Save.

@@diff step41/internal/service/upload.go step42/internal/service/upload.go@@

**Code that may look unfamiliar:**

- Remember: names that start with a capital letter can be used from other packages, or from other structs through a method. Here `ProductService` calls `s.uploads.Remove(...)`. Actually both are in one package, so a lowercase name would work too; the capital letter marks that this method really is used from outside `UploadService`.

## Step 42: the upload handler

Open `internal/handler/upload.go`. `limitBody` becomes a plain function, so `ProductHandler` can use it too. Change the three places in **Where**. Save.

@@diff step41/internal/handler/upload.go step42/internal/handler/upload.go@@

**Code that may look unfamiliar:**

- `func limitBody(c *gin.Context, max int64)`: no `(h *UploadHandler)` in front, so it is no longer a method. The limit is given through the parameter `max`.
- `limitBody(c, h.svc.MaxBody())`: how it is called now. Inside it is still the `http.MaxBytesReader` from step 40.

## Step 42: the product handler (1/2)

Open `internal/handler/product.go`. Change the struct and `NewProductHandler`, then add one route in `Register`:

@@diff step41/internal/handler/product.go step42/internal/handler/product.go hunks=1-2@@

**Code that may look unfamiliar:**

- `uploads *service.UploadService`: `ProductHandler` only needs `UploadService` for its body limit (`MaxBody()`).
- `g.POST("/:id/image", auth, admin, h.image)`: the route `POST /products/:id/image`, admin only, just like the other product write routes. The method `h.image` is created on the next slide.

## Step 42: the product handler (2/2)

Still in `internal/handler/product.go`. Insert the method `image` at the end of the file. Save.

@@diff step41/internal/handler/product.go step42/internal/handler/product.go hunks=3@@

**Code that may look unfamiliar:**

- `id, ok := paramID(c)`: remember: read `:id` from the URL. If it isn't a number, `paramID` has already sent a 400 error, so a plain `return` is enough (step 8).
- The pattern is the same as `single` in `UploadHandler`: limit the body, read the field `image`, `RemoveAll()` at the end.
- `h.svc.SetImage(c.Request.Context(), id, file)`: hand over to the service. Remember: `c.Request.Context()` carries the request's time limit (step 36).
- `c.JSON(http.StatusOK, p)`: answer 200 with the complete product, including `image_url`.

## Step 42: main.go

Open `cmd/api/main.go`. Delete the red lines and type the green lines. Save.

@@diff step41/cmd/api/main.go step42/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `uploads := service.NewUploadService(cfg.Upload)`: the upload service is now created first, because `NewProductService` needs it.
- One and the same `UploadService` is shared by `ProductService`, `ProductHandler`, and `UploadHandler`.

## Step 42: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (route lines shortened). The first line comes from the new migration:

```text
time=2026-12-30T14:42:39.849+07:00 level=INFO msg="migrate: OK    up 00005_add_product_image.sql (11.44ms)"
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
[GIN-debug] POST   /products/:id/image       --> toko/internal/handler.(*ProductHandler).image-fm (11 handlers)
...
[GIN-debug] Listening and serving HTTP on :8080
```

Look at `migrate: OK up 00005_add_product_image.sql`: the `image_url` column has been added. This line appears only once. On the next start, migrations that already ran aren't run again.

**If your result is different:** real examples of what happens if one file is missed. `memory.go` doesn't have `UpdateImage` yet:

```text
# toko/internal/repository
internal/repository/memory.go:19:9: cannot use &memoryRepo{…} (value of type *memoryRepo) as ProductRepository value in return statement: *memoryRepo does not implement ProductRepository (missing method UpdateImage)
```

`main.go` hasn't been changed yet:

```text
# toko/cmd/api
cmd/api/main.go:70:46: not enough arguments in call to service.NewProductService
	have (repository.ProductRepository, *redis.Client, config.CacheConfig)
	want (repository.ProductRepository, *redis.Client, config.CacheConfig, *service.UploadService)
cmd/api/main.go:71:33: not enough arguments in call to handler.NewProductHandler
	have (*service.ProductService)
	want (*service.ProductService, *service.UploadService)
```

`have` is what you pass in, `want` is what the function asks for. Open the file and line it names, then compare it with that file's slide.

## Step 42: run and try it (1/2)

**Terminal 2 (for trying it).** Remember: `$TOKEN` is the admin token (budi). If you get `invalid or expired token`, log in again:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NjE3NDYwLCJpYXQiOjE3OTg2MTY1NjB9.VtHPQQOo3cW24EXcwqqcEUUnM_ujiB-G6qiV23Ymeo8","refresh_token":"3ZBMXD77SUKBIUWXNKQ6DBNMNS","token_type":"Bearer","expires_in":900}
```

```bash
export TOKEN=eyJhbGciOi...
```

(replace it with your own `access_token`). Empty `uploads`, then attach an image to product 1:

```bash
rm -rf uploads
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/1/image
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e0670f42f80b7044.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.442181+07:00"} [200]
```

The response now holds `image_url`, and `updated_at` changed too.

```bash
ls uploads
```

```text
e0670f42f80b7044.png
```

Now read product 1 like the shopper app does, with the response headers:

```bash
curl -s -D - localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57
X-Request-Id: a0d1b6602a910ad2
Date: Wed, 30 Dec 2026 07:42:40 GMT
Content-Length: 176

{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e0670f42f80b7044.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.442181+07:00"}
```

`X-Cache: MISS`: the old cache was deleted by `forget`, so the data is read again from the database, complete with its image. The image URL can be opened (replace the file name with yours). `-o /dev/null` throws away the body, and `-w` prints only the status and the `Content-Type`:

```bash
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' localhost:8080/uploads/e0670f42f80b7044.png
```

```text
200 image/png
```

## Step 42: run and try it (2/2)

Replace the image with another file:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi-baru.png localhost:8080/products/1/image
```

**Expected result:**

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/b430cfa883561081.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.473114+07:00"} [200]
```

```bash
ls uploads
```

```text
b430cfa883561081.png
```

Only the new file is there. The old file `e0670f42f80b7044.png` has been deleted. Then four tries that must fail: a product that doesn't exist, a customer token (remember: `TOKEN_ANI` from step 40; if it has expired, log in as ani again), the text file `virus.png`, and a form without a file:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/999/image
```

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN_ANI" -F image=@kopi.png localhost:8080/products/1/image
```

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@virus.png localhost:8080/products/1/image
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F name=kopi localhost:8080/products/1/image
```

```text
{"error":{"code":"no_file","message":"send at least one image file"}} [400]
```

## Step 42: the content of the products table

After those four failed tries, `ls uploads` still shows one file, `b430cfa883561081.png`. Look at the table content in psql too:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name, image_url FROM products ORDER BY id;'
```

**Expected result:**

```text
 id |    name     |           image_url           
----+-------------+-------------------------------
  1 | Kopi        | /uploads/b430cfa883561081.png
  2 | Teh         | 
  3 | Susu Coklat | 
  4 | Roti        | 
  8 | Mentega     | 
  9 | Selai       | 
(6 rows)
```

Only Kopi has an image. The other products hold empty text (`DEFAULT ''` from the migration), so the field `image_url` isn't sent in their JSON (`omitempty`).

## Step 42: why the cache key goes up to v2

Just read this, no need to try it.

The shape of `Product` changed: there is a new field `image_url`. The old cache content still has the old shape, without an image. That is why the version in the cache key went up from `v1` to `v2` (slide "SetImage in the service (2/3)"). This is what the version in the key we made in step 18 is for.

We ran `GET /products/1` once with the step 41 code, then once with the step 42 code, then looked at Redis with `redis-cli --scan` (lists every key that matches):

```bash
redis-cli --scan --pattern 'toko:product:*'
```

```text
toko:product:v1:1
toko:product:v2:1
```

The step 42 code only reads `v2`. The old `v1` content is never read again, and disappears by itself once its TTL runs out. Without a version, `GET` could answer with a product **without an image** from the old cache until the TTL runs out.

## Step 42: but something is still missing

The feature is complete. **Try it yourself** in Terminal 2: count the lines of `main.go`.

```bash
wc -l cmd/api/main.go
```

**Expected result:**

```text
111 cmd/api/main.go
```

`main.go` is already 111 lines. All the wiring is in one function `main`: config, logger, database, migrations, Redis, repositories, services, handlers, middleware, and routes.

- Every new feature adds lines here. This step alone added three wiring lines.
- No part of it can be reused, for example in tests.

In step 43 we split it into small constructor functions.

**Now our API can** store an image on its product, replace the image while cleaning up the old file, and answer with the complete product including its image URL.

## Step 43: wiring by hand

In this step you will split the long `main.go` into small constructor functions.

**Problem:** `main.go` is now 111 lines and holds all the wiring: config, logger, database (pool and migrations), Redis (with time limits), limiter, two repositories, three services, three handlers, eight middleware, and routes. Everything is in one function, so it is hard to read and can't be reused anywhere else.

We tidy it up with the same pattern as the service in step 7: **every component** (a part of the app, for example the database or a handler) **has its own constructor function**, and everything it needs comes in through parameters. A constructor function like this is called a **provider**. An example is `NewProductService`, which we have used since step 7.

| New file | What it holds |
| --- | --- |
| `internal/platform/platform.go` | providers for the logger, database, Redis, and limiter |
| `internal/server/router.go` | the provider for the Gin router: middleware and routes |
| `internal/di/di.go` | one function that calls every provider in the right order |

The content of these three files is **not new code**: all of it is moved from the step 42 `main.go`, then split per component.

**What to do:**

1. Terminal 1: press **Ctrl+C**.
2. Terminal 2: create three new folders:

```bash
mkdir -p internal/platform internal/server internal/di
```

**Expected result:** no output.

3. Create `internal/platform/platform.go` (3 parts), `internal/server/router.go` (2 parts), and `internal/di/di.go` (2 parts), then replace everything in `cmd/api/main.go`. All of them are on the next slides.

## Step 43: platform (1/3)

**Create a new file** `internal/platform/platform.go`. **Part 1 of 3:**

@@code step43/internal/platform/platform.go 1-28@@

**Code that may look unfamiliar:**

- `package platform`: a new package for the app's "basic tools": logger, database, Redis.
- `func NewLogger(cfg config.ServerConfig) *slog.Logger`: the logger provider. It only asks for the `server` section of the config, because it only needs `Mode`.
- `var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)`: remember: the key=value format during development, replaced by `slog.NewJSONHandler` in `release` (step 23).
- `slog.SetDefault(logger)`: install this logger as the default logger, so `slog.Info(...)` and `log.Printf(...)` anywhere use this format too.

## Step 43: platform (2/3)

**Part 2 of 3** (paste below part 1):

@@code step43/internal/platform/platform.go 30-53@@

**Code that may look unfamiliar:**

- `(*gorm.DB, func(), error)`: `NewDB` returns **three values**: the database, a function, and an error.
- That second value, `func()`, is called a **cleanup**: a function that closes the connection when the app stops, like turning off the stove after cooking.
- `cleanup := func() { sqlDB.Close() }`: creates a function without a name and stores it in a variable. Its body doesn't run yet; it runs only when `cleanup()` is called.
- `return nil, nil, fmt.Errorf("open database: %w", err)`: remember: `%w` wraps the original error, and the message starts with the name of the part that failed (step 25).
- The connection pool (steps 12 and 14) and the migrations (step 10) move here too. If a migration fails, the connection that is already open is closed again with `cleanup()`.

## Step 43: platform (3/3)

**Part 3 of 3** (paste below part 2, then save):

@@code step43/internal/platform/platform.go 55-73@@

**Code that may look unfamiliar:**

- `NewRedis`: remember: the short time limits from step 17. `rdb.Ping(...)` makes sure Redis answers. If it doesn't, the client is closed again and an error is returned.
- `return rdb, func() { rdb.Close() }, nil`: the cleanup for Redis is written directly in the `return`.
- `NewLimiter` and `NewLogger` don't open connections, so they don't need a cleanup.

## Step 43: router (1/2)

**Create a new file** `internal/server/router.go`. Its content is the same as the last part of the step 42 `main.go`. The difference: everything it needs now comes in through the parameters of `NewRouter`.

**Part 1 of 2:**

@@code step43/internal/server/router.go 1-26@@

**Code that may look unfamiliar:**

- `func NewRouter(cfg *config.Config, logger *slog.Logger, ...) *gin.Engine`: parameters may be written one per line. The comma at the end of the last line is required when `)` is on its own line.
- Every parameter is one component made by another provider: config, logger, limiter, auth service, and three handlers.
- `*gin.Engine`: the type of the Gin router, which so far we got from `gin.New()`.

## Step 43: router (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step43/internal/server/router.go 27-61@@

Middleware, product routes, auth, upload, and `r.Static`, exactly the same as in the step 42 `main.go`.

**Code that may look unfamiliar:**

- `products.Register(...)`, `auth.Register(...)`, `uploads.Register(...)`: the variable names now follow the parameter names (`products`, `auth`, `uploads`), not `h`, `authH`, `uploadH` as in `main.go`.
- `return r`: the complete router is returned. Starting the server is still `main.go`'s job.

## Step 43: wiring in one function (1/2)

**Create a new file** `internal/di/di.go` (`di` is short for **dependency injection**: every component receives what it needs from the outside). The order goes from the bottom up, starting with the logger and the connections.

**Part 1 of 2:**

@@code step43/internal/di/di.go 1-28@@

**Code that may look unfamiliar:**

- `db, closeDB, err := platform.NewDB(cfg.Database)`: receive three values from `NewDB`. Its cleanup function is stored under the name `closeDB`.
- `closeDB()`: if Redis fails to open, the database that is already open is closed again before leaving.
- `cfg.Server`, `cfg.Database`, `cfg.Redis`: every provider is given only the part of the config it needs.

## Step 43: wiring in one function (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step43/internal/di/di.go 30-48@@

**Code that may look unfamiliar:**

- Then repositories, services, handlers, and finally the router. The content is the same as the step 42 `main.go`, only the variable names are clearer (`productRepo`, `uploadSvc`, `productH`, ...).
- `cleanup := func() { closeRedis(); closeDB() }`: one function that closes Redis and then the database, the reverse of the order they were opened in.
- `return r, cleanup, nil`: return the router, the cleanup function, and `nil` (no error).

```anim
{
  "title": "The wiring order in di.go",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "database", "sub": "`NewDB`"},
    {"id": "redis", "label": "Redis", "sub": "`NewRedis`"},
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "router", "label": "router", "sub": "`NewRouter`"}
  ],
  "edges": [
    {"from": "db", "to": "redis"},
    {"from": "redis", "to": "repo"},
    {"from": "repo", "to": "svc"},
    {"from": "svc", "to": "h"},
    {"from": "h", "to": "router"},
    {"from": "redis", "to": "db", "label": "cleanup", "dashed": true}
  ],
  "steps": [
    {"nodes": ["db"], "text": "The wiring starts with the connections: the logger is made first, then the database is opened."},
    {"nodes": ["redis"], "edges": ["db>redis"], "text": "Then Redis; if Redis fails to open, the database is closed again (`closeDB()`)."},
    {"nodes": ["repo"], "edges": ["redis>repo"], "text": "Then the repositories."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "text": "Then the services."},
    {"nodes": ["h"], "edges": ["svc>h"], "text": "Then the handlers."},
    {"nodes": ["router"], "edges": ["h>router"], "text": "Finally the router, which `di.InitializeRouter(cfg)` returns to `main`."},
    {"nodes": ["redis", "db"], "edges": ["redis>db"], "token": {"edge": "redis>db", "label": "close"}, "text": "`cleanup` closes Redis, then the database: the reverse of the order they were opened in."}
  ]
}
```

## Step 43: the new main.go

**Replace everything in** `cmd/api/main.go`: delete everything in it (111 lines), then copy this code. Save.

@@code step43/cmd/api/main.go@@

**Code that may look unfamiliar:**

- `r, cleanup, err := di.InitializeRouter(cfg)`: wire up every component, receiving the router, the cleanup function, and an error.
- `log.Fatalf("config: %v", err)`: if the config can't be read, there is no logger yet, so plain `log` is still used.
- `slog.Error("init failed", "error", err)`: if the wiring fails, the logger is already installed. Record it as `ERROR`.
- `os.Exit(1)`: stop the program with **exit code** 1 (the number a program returns when it ends; anything other than 0 means failure).
- `defer cleanup()`: close Redis and the database when `main` ends.

From 111 lines down to 26. Imports that are no longer used (`gorm`, `redis`, `cors`, ...) disappear from `main.go` too, because they are now used in `platform` and `server`.

## Step 43: run and try it

First check the layout of the new files. **Terminal 2:**

```bash
find internal/platform internal/server internal/di -name '*.go' | sort
```

**Expected result:**

```text
internal/di/di.go
internal/platform/platform.go
internal/server/router.go
```

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened): the same as step 42, ending with the `Listening` line:

```text
...
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] Listening and serving HTTP on :8080
```

**Terminal 2 (for trying it):** the API's behavior must not change. Read product 2 twice, headers only (`-D -` prints the headers, `-o /dev/null` throws away the body):

```bash
curl -s -D - -o /dev/null localhost:8080/products/2
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: e989c33c96dc5601
Date: Wed, 30 Dec 2026 07:45:01 GMT
Content-Length: 131
```

Run the same command once more:

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: 5b8b7754641094df
Date: Wed, 30 Dec 2026 07:45:01 GMT
Content-Length: 131
```

`MISS` then `HIT`, and the rate limit allowance goes down (59, 58): the cache and the rate limit still work. (If the first one is already `HIT`, product 2 is still in the cache from an earlier try. That is also correct.) Uploads still work too (remember: `$TOKEN` from step 40):

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/d67468bc8d015088.png"} [201]
```

## Step 43: if Redis can't be reached

**Try it yourself:** run the server with a wrong Redis address, so the wiring fails. Port 16391 isn't used by any program.

**Terminal 1 (server):** press Ctrl+C, then:

```bash
APP_REDIS_ADDR=127.0.0.1:16391 go run ./cmd/api
```

`APP_REDIS_ADDR=...` in front of the command replaces `redis.addr` from `config.yaml`, for this command only.

**Expected result:**

```text
redis: 2026/12/30 14:45:01 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16391: connect: connection refused
time=2026-12-30T14:45:01.973+07:00 level=ERROR msg="init failed" error="redis: dial tcp 127.0.0.1:16391: connect: connection refused"
exit status 1
```

- The first line comes from the go-redis library itself.
- The second line comes from `slog.Error` in `main.go`: `level=ERROR`, then `os.Exit(1)`. `go run` reports it as `exit status 1`.
- The database that was already open is closed again by `closeDB()` in `di.go` before leaving.

After that, run the server properly again: `go run ./cmd/api`.

Just read this, no need to try it.

Why not use `log.Fatalf` like the old `main.go`? We tried it: the two lines `slog.Error(...)` and `os.Exit(1)` were replaced with `log.Fatalf("init: %v", err)`, then the server was started with Redis down:

```text
redis: 2026/12/31 08:37:25 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16391: connect: connection refused
time=2026-12-31T08:37:25.938+07:00 level=INFO msg="init: redis: dial tcp 127.0.0.1:16391: connect: connection refused"
exit status 1
```

`level=INFO`, even though the server failed to start. Since `slog.SetDefault` (step 23), `log.Fatalf` is written through slog at level INFO. A log reader won't treat it as an error. That is why `main.go` uses `slog.Error` + `os.Exit(1)`.

## Step 43: but something is still missing

**Try it yourself** in Terminal 2: count the lines of `main.go` and `di.go`.

```bash
wc -l cmd/api/main.go internal/di/di.go
```

**Expected result:**

```text
  26 cmd/api/main.go
  48 internal/di/di.go
  74 total
```

`main.go` is down to 26 lines. But we write and maintain `di.go` (48 lines) ourselves. To add one component, we must:

- call its provider in the right order,
- pass its parameters one by one,
- close the connections that are already open if something fails.

Forgetting to close a connection doesn't make the **compile** (the process where Go turns code into a program) fail, so the mistake isn't noticed right away.

In step 44, **Wire** writes this function for us.

**Now our API can** be wired by one function with a clear order, and `main.go` is down to 26 lines.

## Step 44: Google Wire

In this step you will let a tool called Wire write the wiring code for us.

**Problem:** we have to write and maintain `di.go` ourselves. Every time there is a new component, we have to think about the order, pass the right parameters, and not forget to close connections if something fails. The bigger the app, the easier it is to make a mistake.

**Wire** (made by Google) writes a function like `di.go` for us. We only give it a list of providers. Wire looks at what every provider needs (its parameters) and what it produces, then works out the order by itself. Like a recipe: Wire knows the egg must be beaten before it is fried. The result is plain Go code, with no **reflection** (the trick of inspecting types while the program runs).

| New term | Meaning |
| --- | --- |
| **code generator** | a program that writes Go code for us. Wire is a code generator |
| **injector** | a wiring function like `InitializeRouter`. We write its "list of ingredients", Wire writes its body |

**What to do** (the next slides, in order):

1. Terminal 1: press **Ctrl+C**.
2. Install the `wire` command on your computer.
3. Delete `internal/di/di.go`, then create `internal/di/wire.go`.
4. Add the Wire library to the project with `go get`.
5. Run `wire ./internal/di` to create `wire_gen.go`.
6. Change one comment in `cmd/api/main.go`.

## Step 44: installing the wire command

`go install` downloads a Go program, compiles it, then puts the result in Go's `bin` folder (usually `~/go/bin`). The `@v0.7.0` part picks the same version we used when these slides were tested.

**Terminal 2:**

```bash
go install github.com/google/wire/cmd/wire@v0.7.0
```

**Expected result** (the `go: downloading` lines only appear the first time; if it was downloaded before, there is no output at all):

```text
go: downloading github.com/google/wire v0.7.0
go: downloading github.com/google/subcommands v1.2.0
go: downloading golang.org/x/tools v0.24.1
go: downloading github.com/pmezard/go-difflib v1.0.0
go: downloading golang.org/x/sync v0.8.0
go: downloading golang.org/x/mod v0.20.0
```

Check that the terminal can find the `wire` command. `which` prints the location of a program:

```bash
which wire
```

**Expected result** (your home folder name will differ):

```text
/home/jason/go/bin/wire
```

**If your result is different:** if `which wire` prints nothing, or the `wire` command is later answered like this:

```text
bash: wire: command not found
```

it means the program is installed, but the folder `~/go/bin` isn't in the **PATH** yet (the list of folders where the terminal looks for programs). Add it with this command, then check again with `which wire`:

```bash
export PATH="$PATH:$(go env GOPATH)/bin"
```

`go env GOPATH` prints your Go folder (usually `/home/yourname/go`). So you don't have to repeat this every time you open a terminal, add that `export` line at the end of the file `~/.bashrc`.

## Step 44: wire.go

`di.go` is replaced by `wire.go`, which only holds the **list of ingredients**.

**What to do:**

1. Terminal 2: delete `di.go`:

```bash
rm internal/di/di.go
```

**Expected result:** no output.

2. **Create a new file** `internal/di/wire.go`, copy this code, and save:

@@code step44/internal/di/wire.go@@

**Code that may look unfamiliar:**

- `//go:build wireinject`: a **build tag**. This special comment line makes the file **left out** when compiling with a normal `go run` or `go build`. The file is only read by the `wire` command. The blank line after it is required.
- `"github.com/google/wire"`: the Wire library. In this file it is only used for `wire.Build` and `wire.FieldsOf`.
- `wire.Build(...)`: the list of all providers, in no particular order. Wire finds the order.
- `wire.FieldsOf(new(*config.Config), "Server", ...)`: split `*config.Config` into its fields (`cfg.Server`, `cfg.Database`, ...). So a provider that asks for `config.DatabaseConfig` gets `cfg.Database`, just like we wrote ourselves in `di.go`.
- `new(*config.Config)`: the way to tell Wire about a **type**. The value itself isn't used.
- `return nil, nil, nil`: just filler so the code is valid. This function's body is never run.

## Step 44: go get and running wire

**What to do** (everything in **Terminal 2**, in the `toko` folder):

1. Add the Wire library to the project. `wire.go` uses `wire.Build`, so the library must be listed in `go.mod`:

```bash
go get github.com/google/wire@v0.7.0
```

**Expected result:**

```text
go: added github.com/google/wire v0.7.0
```

2. Run Wire for the package `internal/di`:

```bash
wire ./internal/di
```

**Expected result** (your folder path will differ):

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

Wire reads `wire.go`, then writes a new file, `wire_gen.go`.

3. Tidy up `go.mod`. Earlier, `go get` recorded Wire as `// indirect`, because at that moment no normal file used it yet. `go mod tidy` reads every file and fixes the record:

```bash
go mod tidy
```

**Expected result:** no output. Check the Wire line in `go.mod`:

```bash
grep google/wire go.mod
```

```text
	github.com/google/wire v0.7.0
```

4. Look at the content of the folder `internal/di`:

```bash
ls internal/di
```

```text
wire.go
wire_gen.go
```

**If your result is different:**

| Message | Meaning | What to do |
| --- | --- | --- |
| `bash: wire: command not found` | the folder `~/go/bin` isn't in the PATH yet | see the slide "installing the wire command" |
| `could not import github.com/google/wire (invalid package name: "")` | `go get github.com/google/wire@v0.7.0` hasn't been run yet | run `go get`, then `wire ./internal/di` again |
| on `go run`: `build constraints exclude all Go files in .../internal/di` | `wire_gen.go` hasn't been created yet. The only file in that folder, `wire.go`, is left out of the build on purpose | run `wire ./internal/di` |

## Step 44: what wire produced (1/2)

`wire_gen.go` is Wire's output. **Don't write or change it by hand**: if `wire.go` changes, run `wire ./internal/di` again. Just read it to understand it. The first part opens the connections:

@@code step44/internal/di/wire_gen.go 1-37@@

**Code that may look unfamiliar:**

- `// Code generated by Wire. DO NOT EDIT.`: a sign that this file was made by a program. Changes made by hand are lost when `wire` runs again.
- `//go:build !wireinject`: the opposite of `wire.go`. `!` means "not": this file is part of a normal build, and `wire.go` isn't. So there is only one `InitializeRouter` when the program is compiled.
- `serverConfig := cfg.Server`: the result of `wire.FieldsOf`.
- `client, cleanup, err := platform.NewRedis(redisConfig)`: Wire names variables after their type (`*redis.Client` becomes `client`).
- If the database fails to open, `cleanup()` closes the Redis that is already open, just like `closeDB()` in `di.go`.

## Step 44: what wire produced (2/2)

The second part creates the repositories, services, handlers, and router, then returns the cleanup function:

@@code step44/internal/di/wire_gen.go 38-55@@

Wire finds by itself which provider produces each parameter. For example, `NewProductHandler` needs a `*service.ProductService`, so `NewProductService` is called first.

**Code that may look unfamiliar:**

- `return engine, func() { cleanup2(); cleanup() }, nil`: a combined cleanup function, written directly in the `return`. `cleanup2` closes the database, `cleanup` closes Redis.

## Step 44: the same as the hand-written one

Compare `wire_gen.go` with `di.go` from step 43.

**What is the same:** the providers that are called, and the function's shape `InitializeRouter(cfg) (*gin.Engine, func(), error)`. That is why the code of `main.go` doesn't change. Only the comment on the `defer cleanup()` line changes, because the closing order now follows `wire_gen.go`.

**What to do:** open `cmd/api/main.go` and replace the comment. Save.

@@diff step43/cmd/api/main.go step44/cmd/api/main.go@@

**What is different** (the end result is still the same):

| Thing | The difference |
| --- | --- |
| Opening order | `di.go` opens the database first, then Redis. Wire opens Redis first, then the database. |
| When stopping | `di.go` closes Redis, then the database. Wire calls `cleanup2()` (database), then `cleanup()` (Redis). |
| Variable names | `di.go` uses `productSvc`, `authH`, ... Wire takes them from the type names: `productService`, `authHandler`, ... |

**Code that may look unfamiliar:**

- `// ...` after code: remember: a comment for humans. Changing it doesn't change how the program runs.

## Step 44: if an ingredient is missing

Wire fails before the program runs, so mistakes are caught right away. **Try it yourself:**

1. In `internal/di/wire.go`, turn the line `platform.NewRedis,` into a comment by adding `//` in front of it: `// platform.NewRedis,`. Save.
2. Terminal 2:

```bash
wire ./internal/di
```

**Expected result** (folder paths shortened):

```text
wire: /home/.../toko/internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (/home/.../toko/internal/platform/platform.go:71:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (/home/.../toko/internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

How to read this message: `no provider found for *redis.Client` means no provider creates a Redis client. The `needed by` lines show who needs it: `NewLimiter`, then `NewRouter`. The old `wire_gen.go` isn't changed.

3. Remove the `//` in front of `platform.NewRedis,` again, save, then run `wire ./internal/di` once more. **Expected result:** `wire: toko/internal/di: wrote .../internal/di/wire_gen.go`, the same as before.

## Step 44: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (shortened): the same as step 43, ending with `[GIN-debug] Listening and serving HTTP on :8080`.

**Terminal 2 (for trying it):** the API's behavior stays the same. Run this command twice:

```bash
curl -s -D - -o /dev/null localhost:8080/products/2
```

**Expected result** (the first one is `MISS`, the second `HIT`; if product 2 is still in the cache from step 43, both are `HIT`):

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: b92af9468367da8b
Date: Wed, 30 Dec 2026 07:48:25 GMT
Content-Length: 131
```

Uploads with the admin token still work too:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

```text
{"url":"/uploads/058dcc1980fe3506.png"} [201]
```

Whenever you add a new provider, just register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

## Step 44: but something is still missing (1/2)

`main.go` still uses `r.Run()`. What happens if the server is shut down while a request is running? **Try it yourself** in Terminal 2.

1. Create a JSON body that is big on purpose: the product "Roti Bakar" with 3000 spaces in the middle (JSON may contain any number of spaces). `%3000s` in `printf` writes an empty text 3000 characters wide, which is 3000 spaces:

```bash
printf '{"name":"Roti Bakar",%3000s"price":15000}' '' > lambat.json
```

```bash
ls -l lambat.json
```

```text
-rw-r--r-- 1 jason jason 3035 Dec 30 14:48 lambat.json
```

2. Send that body slowly (1000 bytes per second, so about 3 seconds), then 1 second later send **SIGTERM** to the server. Copy this whole box at once:

```bash
(
  curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    --data-binary @lambat.json &
  sleep 1
  kill -TERM $(pgrep -x api)
  wait
)
```

**Expected result:**

```text
curl: (52) Empty reply from server
 [000]
```

| Part of the command | Meaning |
| --- | --- |
| `( ... )` | run all the lines inside as one group |
| `&` at the end of curl | run curl **in the background**, so the next line runs right away without waiting for curl to finish |
| `sleep 1` | wait 1 second |
| `pgrep -x api` | find the **PID** (process number) of the program named `api`. `go run ./cmd/api` compiles the program with its folder's name, `api` |
| `kill -TERM <PID>` | send the SIGTERM signal to that process, just like when a server is shut down during a deploy |
| `wait` | wait for the background curl to finish |

## Step 44: but something is still missing (2/2)

The result of that try: `Empty reply from server` and the status `[000]`. The server died immediately, and the POST was cut off halfway without an answer. **Terminal 1** only writes:

```text
signal: terminated
```

That is a `go run` message: the program was stopped by a signal. The client doesn't know whether the product was saved. Check in psql:

```bash
psql "postgres://toko:toko@localhost:5432/toko" -c 'SELECT id, name FROM products ORDER BY id;'
```

```text
 id |    name     
----+-------------
  1 | Kopi
  2 | Teh
  3 | Susu Coklat
  4 | Roti
  8 | Mentega
  9 | Selai
(6 rows)
```

Roti Bakar wasn't saved.

**If your result is different:** if you see `kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]`, `pgrep` didn't find the program `api`: the server in Terminal 1 isn't running. Run `go run ./cmd/api` first.

The second shortcoming: a bad client can open a connection and then send its headers **very slowly**, without ever finishing. **Terminal 1:** run `go run ./cmd/api` again. **Terminal 2:**

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

- Line 1 opens a **TCP** connection (the basic channel HTTP runs on) to the server, with a built-in bash feature, and names it channel number 3.
- Line 2 sends headers without the closing blank line, so the server waits for the rest.
- Line 3 waits at most 20 seconds for the server to answer or close the connection, then prints the exit code.

**Expected result** (after 20 seconds):

```text
exit 124
```

Exit code `124` means `timeout` stopped `cat` after the full 20 seconds. The server is still waiting and never closes the connection. Hundreds of connections like this can use up the server's capacity (a **slowloris** attack). Close the channel with `exec 3>&-`.

In step 45 we use `http.Server` with time limits, plus **graceful shutdown** (shutting the server down politely: first finish what is being served).

**Now our API can** gain components without writing wiring code by hand.

## Step 45: a server that is safe in production

In this step you will give the server time limits, and make it stop politely.

**Problem:** `r.Run()` in `main.go` uses an `http.Server` without time limits. A client that sends its headers very slowly on purpose can hold a connection forever. On top of that, when the server is shut down (a new deploy, Ctrl+C), requests that are running are cut off immediately.

| New term | Meaning |
| --- | --- |
| **`http.Server`** | Go's built-in HTTP server. Until now it was created quietly by `r.Run()`, with default settings and no time limits |
| **signal** | a message from the operating system to a program. **SIGINT** is sent when you press Ctrl+C, **SIGTERM** when the program is asked to stop (deploy, `kill`) |
| **graceful shutdown** | stopping politely: refuse new requests, finish the running ones, then exit |

**What to do** (the next slides, in order):

1. Terminal 1: press **Ctrl+C**.
2. Create a new file `internal/server/http.go`.
3. Change `internal/di/wire.go`.
4. Replace everything in `cmd/api/main.go` (three parts).
5. Run `wire ./internal/di` again.

## Step 45: http.go

**Create a new file** `internal/server/http.go`:

@@code step45/internal/server/http.go@@

**Code that may look unfamiliar:**

- `func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server`: a new provider. It needs the server address (`srv.Addr`) and the Gin router.
- `Handler: r`: every request the `http.Server` receives is passed on to the Gin router.
- `ReadHeaderTimeout: 5 * time.Second`: if a request's headers aren't complete within 5 seconds, the connection is closed. This is what deals with bad clients that send headers very slowly.
- `ReadTimeout`, `WriteTimeout`, `IdleTimeout`: time limits for reading the whole request, writing the response, and an idle connection waiting for the next request.
- `5 * time.Second`: `time.Second` is one second. Times 5 makes 5 seconds.

## Step 45: Wire creates the http.Server

Open `internal/di/wire.go`. `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`, and `server.NewHTTPServer` is added to the list. Delete the red lines and type the green lines. Save.

@@diff step44/internal/di/wire.go step45/internal/di/wire.go@@

**Code that may look unfamiliar:**

- `"net/http"` replaces `"github.com/gin-gonic/gin"` in the imports, because the function now returns an `*http.Server`, not a `*gin.Engine`.
- `server.NewHTTPServer`: Wire sees that this provider needs a `config.ServerConfig` and a `*gin.Engine`. `config.ServerConfig` has been provided by `wire.FieldsOf` since step 44 (because `NewLogger` uses it too), and `*gin.Engine` is created by `server.NewRouter`.

`wire_gen.go` hasn't changed yet. We run `wire` again after `main.go` is replaced.

## Step 45: graceful shutdown, the idea

**Graceful shutdown** means stopping the server politely. Like a restaurant about to close: the door is locked to new guests, but guests who are already eating may finish.

The order of things, and the lines in `main.go` that do each one:

| No | What happens | The code |
| --- | --- | --- |
| 1 | the server starts serving requests in a separate goroutine | `go func() { ... srv.ListenAndServe() ... }()` |
| 2 | `main` waits for Ctrl+C or SIGTERM | `<-ctx.Done()` |
| 3 | the signal arrives: the server stops accepting new requests | `srv.Shutdown(shutdownCtx)` |
| 4 | the server waits for the running requests, 10 seconds at most | `context.WithTimeout(..., 10*time.Second)` |
| 5 | Redis and the database are closed, the program exits | `defer cleanup()` |

```anim
{
  "title": "Graceful shutdown: no new guests, current guests finish",
  "layout": "sequence",
  "nodes": [
    {"id": "sig", "label": "signal", "sub": "Ctrl+C / SIGTERM"},
    {"id": "main", "label": "`main`"},
    {"id": "srv", "label": "server", "sub": "goroutine"},
    {"id": "res", "label": "Redis + DB"}
  ],
  "edges": [
    {"from": "main", "to": "srv", "label": "`go func()`"},
    {"from": "main", "to": "main", "id": "wait", "label": "`<-ctx.Done()`"},
    {"from": "sig", "to": "main", "label": "SIGTERM"},
    {"from": "main", "to": "srv", "id": "stop", "label": "`Shutdown`"},
    {"from": "srv", "to": "srv", "id": "drain", "label": "max 10 s"},
    {"from": "main", "to": "res", "label": "`cleanup()`"}
  ],
  "steps": [
    {"nodes": ["main", "srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "srv"}, "text": "The server starts serving requests in a separate goroutine."},
    {"nodes": ["main"], "edges": ["wait"], "text": "`main` waits for Ctrl+C or SIGTERM."},
    {"nodes": ["sig", "main"], "edges": ["sig>main"], "token": {"edge": "sig>main", "label": "signal"}, "text": "The signal arrives: the `ctx` bell rings."},
    {"nodes": ["main", "srv"], "edges": ["stop"], "token": {"edge": "stop", "label": "Shutdown"}, "text": "`srv.Shutdown` makes the server stop accepting new requests."},
    {"nodes": ["srv"], "edges": ["drain"], "text": "The server waits for the running requests, 10 seconds at most."},
    {"nodes": ["main", "res"], "edges": ["main>res"], "token": {"edge": "main>res", "label": "close"}, "text": "Redis and the database are closed (`defer cleanup()`), the program exits."}
  ]
}
```

The next three slides show `main.go` piece by piece.

## Step 45: main.go (1/3)

**Replace everything in** `cmd/api/main.go`: delete everything in it, then copy parts 1, 2, and 3 in order.

**Part 1 of 3:**

@@code step45/cmd/api/main.go 1-33@@

**Code that may look unfamiliar:**

- `"errors"`, `"net/http"`, `"os/signal"`, `"syscall"`, `"time"`: new built-in packages. `os/signal` is for listening to signals, `syscall` holds signal names like `SIGTERM`.
- `srv, cleanup, err := di.InitializeServer(cfg)`: the function from Wire (created when `wire` runs later). If it fails, the same as step 43: `slog.Error` then `os.Exit(1)`. `defer cleanup()` only runs at the end of `main` (number 5).
- `signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)`: create a `ctx` that is **canceled** as soon as the program receives Ctrl+C (`os.Interrupt`) or SIGTERM. Think of `ctx` as a bell: silent while the server runs, ringing when there is an order to stop.
- `ctx, stop := ...`: this function returns two values: the context and a `stop` function.
- `defer stop()`: stop listening for signals when `main` ends.

## Step 45: main.go (2/3)

**Part 2 of 3** (paste below part 1). The server is started, then `main` waits (numbers 1 and 2):

@@code step45/cmd/api/main.go 35-44@@

**Code that may look unfamiliar:**

- `go func() { ... }()`: `go` runs the function in a new **goroutine**, a line of work that runs next to `main`. The `()` at the end calls that nameless function right away. Without `go`, `main` would be stuck in `ListenAndServe` (this function keeps serving requests and doesn't end by itself), and would never reach the next line.
- `srv.ListenAndServe()`: start the server on `srv.Addr` (`:8080`).
- `err != nil && !errors.Is(err, http.ErrServerClosed)`: when the server is closed by `Shutdown`, `ListenAndServe` ends with `http.ErrServerClosed`. That is normal, so it isn't treated as a failure. Other errors (for example, the port is already in use) are logged, then the program stops with `os.Exit(1)`.
- `<-ctx.Done()`: `ctx.Done()` is a **channel** (a pipe between goroutines). `<-` means "wait until something comes out of this channel". So `main` stops at this line until `ctx` is canceled, which happens when a signal arrives.

## Step 45: main.go (3/3)

**Part 3 of 3** (paste below part 2, then save). The signal has arrived. Now the server is closed politely (numbers 3 and 4):

@@code step45/cmd/api/main.go 46-53@@

**Code that may look unfamiliar:**

- `context.WithTimeout(context.Background(), 10*time.Second)`: a new context that cancels itself after 10 seconds. This is the waiting time limit.
- `defer cancel()`: release that context's timer when `main` ends.
- `srv.Shutdown(shutdownCtx)`: stop accepting new connections, then wait for the running requests to finish. If something is still running after 10 seconds, `Shutdown` stops waiting and its error is written to the log.
- After `main` ends, `defer cleanup()` from part 1 closes the database and then Redis (number 5).

## Step 45: run wire again

`main.go` now calls `di.InitializeServer`, which doesn't exist in `wire_gen.go` yet. Every time `wire.go` changes, run `wire` again. **Terminal 2:**

```bash
wire ./internal/di
```

**Expected result** (your home folder name will differ):

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

`wire_gen.go` is rewritten: it now holds `InitializeServer`, and at the end it calls `server.NewHTTPServer(serverConfig, engine)`.

**If your result is different:** if you run `go run` without running `wire` first, you get:

```text
# toko/cmd/api
cmd/api/main.go:23:26: undefined: di.InitializeServer
```

It means `wire_gen.go` is still the old version. Run `wire ./internal/di`, then `go run` again.

## Step 45: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (routes in the middle shortened):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
...
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:49:42.262+07:00 level=INFO msg=listening addr=:8080
```

The last line changed: it used to be `[GIN-debug] Listening and serving HTTP on :8080` from `r.Run`, now it is `msg=listening addr=:8080` from our own `slog.Info`.

## Step 45: graceful shutdown, tried

**Try it yourself:** repeat the step 44 try, plus one new request 0.2 seconds after SIGTERM. **Terminal 2** (remember: `$TOKEN` from step 40, and `lambat.json` from step 44). Copy the whole box at once:

```bash
(
  curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    --data-binary @lambat.json &
  sleep 1
  kill -TERM $(pgrep -x api)
  sleep 0.2
  curl -sS -w ' [%{http_code}]\n' localhost:8080/products/1
  wait
)
```

**Expected result** (about 3 seconds):

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
 [000]
{"id":10,"name":"Roti Bakar","price":15000,"created_at":"2026-12-30T14:49:45.681013+07:00","updated_at":"2026-12-30T14:49:45.681013+07:00"} [201]
```

**Terminal 1** writes (login lines from earlier tries may show up too):

```text
time=2026-12-30T14:49:43.683+07:00 level=INFO msg="shutting down"
time=2026-12-30T14:49:45.685+07:00 level=INFO msg=request request_id=c7a6a1c402e5ef92 method=POST path=/products route=/products status=201 latency=3.006061523s
time=2026-12-30T14:49:45.783+07:00 level=INFO msg="server stopped"
```

| Time | What happens |
| --- | --- |
| 14:49:43 | SIGTERM arrives, log `msg="shutting down"`. The server stops accepting new connections |
| 14:49:43 | the new request (`GET /products/1`) is refused: `curl: (7) Failed to connect` |
| 14:49:45 | the running POST still finishes: **201**, Roti Bakar is saved with id 10 |
| 14:49:45 | log `msg="server stopped"`, the program exits by itself |

Notice: the running POST still finishes with **201**, two seconds after SIGTERM. In step 44, the same POST was cut off (`Empty reply from server`). The full explanation is in [Golang Gin: Server](#gin--server).

Pressing **Ctrl+C** in Terminal 1 triggers the same graceful shutdown, because `signal.NotifyContext` listens for `os.Interrupt` (Ctrl+C) and `SIGTERM`.

## Step 45: slow headers, tried again

**Try it yourself:** the slow header try from step 44, repeated with the step 45 code. **Terminal 1:** run `go run ./cmd/api` again (the server above has stopped). **Terminal 2:**

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

**Expected result** (after about 5 seconds, not 20):

```text
exit 0
```

Exit code `0`: `cat` ended by itself, because the server **closed the connection** after 5 seconds (`ReadHeaderTimeout`). In step 44, `timeout` had to stop it after 20 seconds (exit code `124`). Close the channel with `exec 3>&-`.

## Step 45: debug and release mode

Look again at the Terminal 1 output when the step 45 server started (slide "run the server"). That is **debug mode**, Gin's default. On every start, Gin prints a warning and a list of all routes with the function names inside the code. Useful while learning, but in production it only clutters the log and reveals what is inside the code. Gin itself recommends **release mode** (the mode for real servers), see the line `Switch to "release" mode in production`.

Our code has been ready since step 14: `gin.SetMode(cfg.Server.Mode)` (now in `server/router.go`), and `config.yaml` holds `server.mode: debug`. So we only need to change it through an env, without changing the code.

**Try it yourself. Terminal 1:** press Ctrl+C, then:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

**Terminal 2:**

```bash
curl -s -o /dev/null localhost:8080/products/1
```

**Expected result in Terminal 1:**

```text
{"time":"2026-12-30T14:49:52.748589794+07:00","level":"INFO","msg":"listening","addr":":8080"}
{"time":"2026-12-30T14:49:53.087994031+07:00","level":"INFO","msg":"request","request_id":"54a1e92ba270f069","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":3446228}
```

The warning and the route list are gone. Only our own logs are left, in JSON format (step 23 picks JSON in `release`). On a production server, set `APP_SERVER_MODE=release` (or change `mode` in `config.yaml`).

After that, press Ctrl+C and run the plain `go run ./cmd/api` again, so the output on the next slides matches.

## Step 45: behind Nginx or a load balancer

Just read this, no need to try it.

Since step 28, the router calls `r.SetTrustedProxies(nil)`: the `X-Forwarded-For` header isn't trusted, so `c.ClientIP()` is the address connected directly to the server. That is right when clients connect directly.

In production, an API often sits behind **Nginx** (a program often placed in front of an API as its front door) or a **load balancer** (which spreads requests over several servers). Both are **proxies**: middlemen. Only that proxy connects to our server, and the proxy sends the real client IP in the `X-Forwarded-For` header.

We checked it with `httptest` (Go's built-in test tool, covered in step 47), with the proxy at `10.0.0.5` and `SetTrustedProxies(nil)`:

| Request through the proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Every user looks like `10.0.0.5` (the proxy's IP). As a result the limit of 60 requests a minute is shared by **everyone at once**.

## Step 45: trust only our proxy's IP

Just read this, no need to try it.

The fix: tell Gin that `10.0.0.5` is our proxy, with `r.SetTrustedProxies([]string{"10.0.0.5"})`. The result:

| Request | `c.ClientIP()` |
| --- | --- |
| user A through the proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B through the proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| directly from `203.0.113.9`, with a fake `X-Forwarded-For: 1.2.3.4` | `203.0.113.9` |

- The first two rows: each user has their own IP again, so each user gets their own rate limit.
- The last row: that request doesn't come from our proxy, so its header is ignored. A fake header from outside can't fool the server.

## Step 45: but something is still missing (1/2)

Look again at the graceful shutdown result above. While the server was finishing the old POST, **new** requests were refused right away:

```text
curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

In production, requests come through a **load balancer**. The load balancer doesn't know this server is stopping, so it keeps sending requests here, and the clients that land here get an error. What we need: a way to tell the load balancer "don't send new requests here anymore", **before** the server stops accepting connections.

A load balancer usually asks through a special address, for example `/healthz`. **Try it yourself** in Terminal 2 (the step 45 server must be running in Terminal 1):

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

**Expected result:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Our API doesn't have that address yet.

## Step 45: but something is still missing (2/2)

Just read this, no need to try it (it requires stopping PostgreSQL).

A server can be "alive but not healthy". We cut the connection to PostgreSQL, then:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
ps -o pid,stat,cmd -p $(pgrep -x api)
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
    PID STAT CMD
 296724 Sl   /home/jason/.cache/go-build/e1/e10f37fdbf9fd7c98b54d42b84bf1049a6268601e854e91c9059b60fb6d49805-d/api
```

`ps` shows the process with that PID: the process is still running (`S` means it is waiting for work). But every request that needs the database fails with 500. From the outside, this server looks healthy, and the load balancer keeps sending requests here.

In step 46 we add **health checks**: `/healthz` ("is the process alive?") and `/readyz` ("ready to accept requests?"), and `/readyz` answers 503 as soon as the server starts stopping.

**Now our API can** be shut down and redeployed without cutting off requests that are running.

## Step 46: health checks

In this step you will add two special routes for the load balancer: `GET /healthz` and `GET /readyz`.

**What it is for:** a load balancer (or a platform like Kubernetes) asks every server every few seconds: "are you still healthy?". From the answer it decides which server gets the requests. A regular question like this is called a **health check**.

**Problem:** in step 45, `/healthz` is answered with 404, a server whose database is down still looks healthy, and new requests during shutdown are refused right away.

There are two different questions:

| Route | The question | If the answer isn't 200 |
| --- | --- | --- |
| `/healthz` (**liveness**) | "is the process alive and able to answer?" | the process is considered stuck, and is restarted |
| `/readyz` (**readiness**) | "ready to accept requests? do the database and Redis answer?" | don't send requests here for now, but **don't** restart it |

A database that is down for a moment is no reason to restart the API server. That is why `/healthz` doesn't check the database, only `/readyz` does.

**What to do** (the next slides, in order):

1. Terminal 1: press **Ctrl+C**.
2. Create the new files `internal/server/health.go` (two parts) and `internal/server/app.go`.
3. Change `internal/server/router.go`, `internal/di/wire.go`, `config.yaml`, `internal/config/config.go`, and `cmd/api/main.go`.
4. Run `wire ./internal/di` again.

## Step 46: health.go (1/2)

**Create a new file** `internal/server/health.go`. **Part 1 of 2:**

@@code step46/internal/server/health.go 1-34@@

**Code that may look unfamiliar:**

- `db *sql.DB`: Go's built-in database connection (`database/sql`) that sits behind GORM. `db.DB()` in `NewHealth` gets it, just like in `NewDB` (step 43).
- `draining atomic.Bool`: `true` from the moment the server starts stopping. `atomic.Bool` is a bool that is safe to be written by one goroutine (`main`) and read by other goroutines (handlers) at the same time, without a mutex.
- `func NewHealth(db *gorm.DB, rdb *redis.Client) (*Health, error)`: a provider with two return values. Wire knows how to pass its error along.
- `Live`: always answers 200 `{"status":"ok"}`. If the process is completely stuck, this answer never comes, and that is the sign.

## Step 46: health.go (2/2)

**Part 2 of 2** (paste below part 1, then save):

@@code step46/internal/server/health.go 36-62@@

**Code that may look unfamiliar:**

- `h.draining.Load()`: read the value of the `atomic.Bool`. If the server is stopping, answer 503 `shutting_down` right away, without checking anything.
- `context.WithTimeout(c.Request.Context(), time.Second)`: a time limit of 1 second for both checks.
- `h.db.PingContext(ctx)` and `h.rdb.Ping(ctx).Err()`: send a small "are you there?" question (a **ping**) to the database and Redis.
- `res["database"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable`: fills three variables at once in one line. Whatever doesn't answer is marked `down`, and the answer becomes **503** Service Unavailable ("can't serve yet").
- `slog.Warn(...)`: the cause is written to the log at level WARN.
- `h.draining.Store(true)`: in `Drain`, write the value `true`. Called by `main` when the stop signal arrives.

## Step 46: app.go

`main.go` now needs two things from Wire: the `http.Server` and `Health`. A function can only have one main result, so both are wrapped in one new struct.

**Create a new file** `internal/server/app.go`:

@@code step46/internal/server/app.go@@

**Code that may look unfamiliar:**

- `import "net/http"`: importing a single package may be written without parentheses.
- `App` is just a container: `HTTP` to start and stop the server, `Health` for `Drain()`.
- `NewApp(srv, health)`: the provider for `App`. Wire calls it last.

## Step 46: routes without middleware

Open `internal/server/router.go`. Add a `health` parameter, then register two routes **before** `r.Use(...)`. Insert the green lines. Save.

@@diff step45/internal/server/router.go step46/internal/server/router.go@@

These two routes are registered before `r.Use(...)`, so they don't go through any middleware. The load balancer asks every few seconds, always from the same IP:

- no rate limit: health checks don't use up the allowance, and are never rejected with 429,
- no token: the load balancer has no account,
- no log: thousands of "GET /healthz 200" lines per hour don't bury the important logs.

**Code that may look unfamiliar:**

- `health *Health`: just `Health`, without `server.`, because `router.go` and `health.go` are in the same package.
- `r.GET("/healthz", health.Live)`: the method `Live` of `health` is used as the handler.

## Step 46: wire.go and config

Open `internal/di/wire.go`. `InitializeServer` is replaced by `InitializeApp`, with two new providers. Delete the red lines and type the green lines. Save.

@@diff step45/internal/di/wire.go step46/internal/di/wire.go@@

Then open `config.yaml` and insert one new setting in the `server` section:

@@diff step45/config.yaml step46/config.yaml@@

**Code that may look unfamiliar:**

- `InitializeApp(cfg *config.Config) (*server.App, func(), error)`: its main result is now `*server.App`. The import `"net/http"` is no longer used in this file, so it is removed.
- `server.NewHealth`, `server.NewApp`: Wire itself gives the database and Redis to `NewHealth`, then the `http.Server` and `Health` to `NewApp`.
- `drain_delay: 5s`: when stopping, `/readyz` answers 503 for 5 seconds first, and only then does the server really stop accepting connections.

## Step 46: config.go

Open `internal/config/config.go` and insert the green lines in two places. Save.

@@diff step45/internal/config/config.go step46/internal/config/config.go@@

**Code that may look unfamiliar:**

- `DrainDelay time.Duration \`mapstructure:"drain_delay"\``: Viper reads `5s` from the YAML as a `time.Duration` (5 seconds).
- `check(c.Server.DrainDelay >= 0, ...)`: a negative value is rejected at startup. `0s` is allowed, meaning no delay.

## Step 46: main.go

Open `cmd/api/main.go`. Change the three places in **Where**: the Wire function name, one line `srv := app.HTTP`, and the drain steps after the signal arrives. Delete the red lines and type the green lines. Save.

@@diff step45/cmd/api/main.go step46/cmd/api/main.go@@

| No | What happens | The code |
| --- | --- | --- |
| 1 | the signal arrives | `<-ctx.Done()` |
| 2 | the next Ctrl+C kills the program right away, if you can't wait | `stop()` |
| 3 | `/readyz` starts answering 503, normal requests are still served | `app.Health.Drain()` |
| 4 | wait for `drain_delay`, so the load balancer has time to ask and stop sending requests here | `time.Sleep(cfg.Server.DrainDelay)` |
| 5 | only now stop accepting connections, and finish the running ones | `srv.Shutdown(shutdownCtx)` |

**Code that may look unfamiliar:**

- `app, cleanup, err := di.InitializeApp(cfg)`: the main result is now `*server.App`.
- `srv := app.HTTP`: take the `http.Server` out of `App`, so the rest of the code (`srv.ListenAndServe`, `srv.Shutdown`) doesn't need to change.
- `stop()`: stop listening for signals early. After this, a second Ctrl+C goes back to Go's default behavior: the program dies immediately.
- `time.Sleep(cfg.Server.DrainDelay)`: pause at this line for `drain_delay`. Meanwhile the server goroutine keeps serving requests.

## Step 46: run wire again

`wire.go` changed, so run `wire` again. **Terminal 2:**

```bash
wire ./internal/di
```

**Expected result:**

```text
wire: toko/internal/di: wrote /home/.../toko/internal/di/wire_gen.go
```

**If your result is different:** if `go run` is run without `wire` first, the old `wire_gen.go` still calls `NewRouter` without `health`:

```text
# toko/internal/di
internal/di/wire_gen.go:50:93: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler)
	want (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
```

Run `wire ./internal/di`, then `go run` again.

## Step 46: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result** (other routes shortened):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /healthz                  --> toko/internal/server.(*Health).Live-fm (1 handlers)
[GIN-debug] GET    /readyz                   --> toko/internal/server.(*Health).Ready-fm (1 handlers)
[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
...
time=2026-12-30T14:50:11.457+07:00 level=INFO msg=listening addr=:8080
```

Look at `(1 handlers)` on `/healthz` and `/readyz`: only their own handler, without a single middleware. The other routes have 9 or more.

## Step 46: run and try it (1/2)

**Terminal 2 (for trying it):**

```bash
curl -si localhost:8080/healthz
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Date: Wed, 30 Dec 2026 07:50:11 GMT
Content-Length: 15

{"status":"ok"}
```

There are no `X-Request-Id` and `X-Ratelimit-...` headers: this route really doesn't go through middleware.

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
```

```text
{"database":"ok","redis":"ok","status":"ok"} [200]
```

The database and Redis answer, so the server is ready. Now one normal request, for comparison:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/b430cfa883561081.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-30T14:42:40.473114+07:00"} [200]
```

Look at **Terminal 1**. There is only one new log line, for `/products/1`:

```text
time=2026-12-30T14:50:11.883+07:00 level=INFO msg=request request_id=7be31cd5f7cc7f50 method=GET path=/products/1 route=/products/:id status=200 latency=3.646348ms
```

`/healthz` and `/readyz` aren't logged, because they don't go through the `Logger` middleware.

## Step 46: if the database is down

Just read this, no need to try it (it requires stopping PostgreSQL).

We cut the connection to PostgreSQL, then asked both routes again:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

```text
{"database":"down","redis":"ok","status":"unavailable"} [503]
{"status":"ok"} [200]
```

The log in Terminal 1:

```text
time=2026-12-30T14:50:12.402+07:00 level=WARN msg="readiness check failed" check=database error="driver: bad connection"
```

`/readyz` answers 503 and names the `database` that is `down`, while `/healthz` stays 200: the process is healthy and doesn't need a restart. Once PostgreSQL is back, `/readyz` returns to `{"database":"ok","redis":"ok","status":"ok"} [200]` without restarting the server.

## Step 46: run and try it (2/2)

Now a shutdown with a `drain_delay` of 3 seconds. **Try it yourself.**

**Terminal 1 (server):** press Ctrl+C, then run it with a 3-second delay:

```bash
APP_SERVER_DRAIN_DELAY=3s go run ./cmd/api
```

**Terminal 2:** send SIGTERM, then ask `/readyz` and `/products/1` in turn, about every 0.5 seconds. Copy the whole box at once:

```bash
kill -TERM $(pgrep -x api)
for i in 1 2 3 4 5 6 7 8; do
  r=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/readyz)
  p=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/products/1)
  echo "t=$((i-1))x0.5s readyz=$r products=$p"; sleep 0.5
done
```

**Expected result:**

```text
t=0x0.5s readyz=503 products=200
t=1x0.5s readyz=503 products=200
t=2x0.5s readyz=503 products=200
t=3x0.5s readyz=503 products=200
t=4x0.5s readyz=503 products=200
t=5x0.5s readyz=503 products=200
t=6x0.5s readyz=000 products=000
t=7x0.5s readyz=000 products=000
```

| Part of the command | Meaning |
| --- | --- |
| `for i in 1 2 ... 8; do ...; done` | repeat 8 times |
| `r=$(...)` | store the output of the command inside `$( )` in the variable `r` |
| `-m 1` | curl gives up after 1 second |
| `-o /dev/null -w '%{http_code}'` | throw away the body, print only the status. `000` means no answer at all |
| `$((i-1))` | calculate `i - 1` |

## Step 46: what happens during the drain

The log in **Terminal 1** during that try (the `GET /products/1` lines shortened):

```text
time=2026-12-30T14:50:18.653+07:00 level=INFO msg=draining delay=3s
time=2026-12-30T14:50:18.662+07:00 level=INFO msg=request request_id=9c5926054177f9c7 method=GET path=/products/1 route=/products/:id status=200 latency=468.087µs
...
time=2026-12-30T14:50:21.653+07:00 level=INFO msg="shutting down"
time=2026-12-30T14:50:21.653+07:00 level=INFO msg="server stopped"
```

- For 3 seconds (14:50:18 to 14:50:21), `/readyz` answers 503, but `/products/1` stays **200**. In step 45, new requests were refused right away.
- The body of the `/readyz` answer at that time: `{"status":"shutting_down"}`.
- Only after `msg="shutting down"` does the server stop accepting connections (`000`). By then the load balancer stopped sending requests here long ago.

**If your result is different:** if you press **Ctrl+C twice** in Terminal 1 during the drain, the program stops immediately (that is what `stop()` is for), and Terminal 1 writes:

```text
time=2026-12-30T14:50:26.791+07:00 level=INFO msg=draining delay=5s
signal: interrupt
```

Run `go run ./cmd/api` again to continue.

## Step 46: but something is still missing

For 46 steps, we checked every change by hand:

1. starting PostgreSQL and Redis,
2. running the server,
3. sending curl commands one by one,
4. reading the output with our own eyes.

If someone later changes `ErrorHandler` and the 404 answer becomes wrong, nobody notices until a client complains.

In step 47 we write **automated tests**: checks like the curl commands above run with one command, `go test`, without a database.

**Now our API can** tell the load balancer whether it is alive and ready, and stop without refusing requests that are still coming in.

## Step 47: testing with httptest

In this step you will write automated tests: code that checks the API's behavior for us.

**What it is for:** making sure the API stays correct every time the code changes, with a single `go test` command. These tests need no PostgreSQL, no Redis, and no running server.

**Remember: the data in our database.** After step 46 there are the products 1 Kopi, 2 Teh, 3 Susu Coklat, 4 Roti, 8 Mentega, 9 Selai, and 10 Roti Bakar, and the users Budi (id 1, admin) and Ani (id 3). The tests in steps 47 and 48 don't use the database at all. For the curl commands in later steps, if your data differs, your ids may differ: use the ids from your own product list (`curl -s localhost:8080/products`).

**Problem:** for 46 steps, we checked every change by running the server and sending curl requests one by one. That is slow, easy to miss something, and needs a running database.

| New term | Meaning |
| --- | --- |
| **automated test** | a Go function that runs our code and compares the result with what we expect. Run with `go test` |
| **`_test.go` file** | a file whose name ends with `_test.go`. Only `go test` reads it; it is not part of the server program |
| **pass** (*PASS*) and **fail** (*FAIL*) | the result of a test: every check matched, or something did not match |

The tools we use, all built into Go:

| Tool | What it does |
| --- | --- |
| package `testing` | a `xxx_test.go` file holds `TestXxx(t *testing.T)` functions, run with `go test` |
| `httptest.NewRequest` | builds a fake request, with no network |
| `httptest.NewRecorder` | a fake response notebook: the handler writes the status, headers, and body here instead of to the network |
| `r.ServeHTTP(w, req)` | runs the request through the Gin router, just like the real server |

Think of testing a recipe in a practice kitchen: the ingredients and the customers are pretend, but the recipe and the cook are real. The request and response in a test are also "pretend" (they don't go over the network), but the router, middleware, and handlers are real.

## Step 47: the idea

One test is the same as one curl, just without the network. For example, checking `GET /products/1`:

| No | What happens | The code | With curl |
| --- | --- | --- | --- |
| 1 | build the same router as the app | `r := newTestRouter(t)` | `go run ./cmd/api` |
| 2 | build a fake request | `httptest.NewRequest(http.MethodGet, "/products/1", nil)` | `curl localhost:8080/products/1` |
| 3 | prepare an empty notebook for the response | `w := httptest.NewRecorder()` | the terminal screen |
| 4 | run the request through the router. Middleware and handlers work as usual, but the answer is written to `w`, not to the network | `r.ServeHTTP(w, req)` | the server answers over the network |
| 5 | read the notebook: status, headers, and body | `w.Code`, `w.Header()`, `w.Body.String()` | reading the output with your eyes |
| 6 | compare with what we expect. If different, report a failure | `t.Errorf(...)` | "huh, why 404?" |

`nil` in number 2 means a request without a body.

```anim
{
  "title": "One test: a fake request through the real router",
  "layout": "sequence",
  "nodes": [
    {"id": "test", "label": "test"},
    {"id": "router", "label": "router", "sub": "middleware + handler"},
    {"id": "w", "label": "`w`", "sub": "recorder"}
  ],
  "edges": [
    {"from": "test", "to": "test", "id": "mk", "label": "`newTestRouter`"},
    {"from": "test", "to": "test", "id": "req", "label": "`NewRequest`"},
    {"from": "test", "to": "test", "id": "rec", "label": "`NewRecorder`"},
    {"from": "test", "to": "router", "label": "`ServeHTTP(w, req)`"},
    {"from": "router", "to": "w", "label": "status, body"},
    {"from": "test", "to": "w", "label": "read"},
    {"from": "test", "to": "test", "id": "cmp", "label": "`t.Errorf`"}
  ],
  "steps": [
    {"nodes": ["test", "router"], "edges": ["mk"], "text": "Build the same router as the app."},
    {"nodes": ["test"], "edges": ["req"], "text": "Build a fake request, without the network."},
    {"nodes": ["test", "w"], "edges": ["rec"], "text": "Get an empty notebook `w` ready for the response."},
    {"nodes": ["router", "w"], "edges": ["test>router", "router>w"], "token": {"edge": "test>router", "label": "req"}, "text": "The request runs through the router; the middleware and handler work, but the answer is written to `w`, not to the network."},
    {"nodes": ["test", "w"], "edges": ["test>w"], "token": {"edge": "test>w", "label": "w.Code", "back": true}, "text": "Read the notebook: status, headers, and body."},
    {"nodes": ["test"], "edges": ["cmp"], "text": "Compare with what is expected; if it differs, `t.Errorf` reports a failure."}
  ]
}
```

## Step 47: what to do

In this step you only **add two test files**. The app code does not change at all.

**What to do:**

1. You don't need to stop the server. Tests don't use port 8080, so the server in Terminal 1 can keep running or be stopped.
2. Create a new file `internal/server/router_test.go`. The code is long (220 lines), so it is split into **12 parts** on the next slides. Copy part 1, paste part 2 below it, and so on up to part 12, in order.
3. Create a new file `internal/middleware/errors_test.go` (2 parts).
4. Save both files. No `go get` needed: every package the tests use is already in `go.mod`.

Contents of `router_test.go`, from top to bottom:

| Part | Contents |
| --- | --- |
| 1 | `package`, the `import` list, the `secret` constant |
| 2 and 3 | the `newTestRouter` function: the same router as the app, without PostgreSQL and Redis |
| 4 | the `token` function: makes a fake login token for tests |
| 5 to 7 | `TestProductRoutes`: 14 requests to the product routes, written as a table |
| 8 | `TestGetSetsCacheHeader`: the simplest test, one request |
| 9 to 12 | `TestUpload`: image uploads without a server |

Naming rules you must follow, because `go test` only looks for these:

- the file name ends with `_test.go`;
- a test function name starts with `Test` followed by a capital letter, with one parameter `t *testing.T`.

## Step 47: router_test.go (part 1)

**Create a new file** `internal/server/router_test.go`.

**Part 1 of 12** (starting from the first line of the file):

@@code step47/internal/server/router_test.go 1-30@@

**Code that may look unfamiliar:**

- `package server_test`: this file is **not** part of package `server`, but a separate test package in the same folder. So the test can only use names starting with a capital letter (`server.NewRouter`), exactly like other code that uses package `server`.
- `"net/http/httptest"`: the built-in package for fake requests and responses (`NewRequest`, `NewRecorder`).
- `"testing"`: the built-in package for writing tests. It contains, among others, the `testing.T` type.
- `"bytes"` and `"mime/multipart"`: to build an upload body in memory (part 9).
- `"encoding/json"`: to read the JSON response (part 11).
- `"net"` and `"errors"`: to build a Redis connection that always fails (part 3).
- `"github.com/redis/go-redis/v9/logging"`: the go-redis library's log settings, used to turn its logs off.
- `const secret = "test-secret"`: a **constant**, a fixed value that cannot change. Used for the test config and to sign test tokens.

## Step 47: router_test.go (part 2)

**Part 2 of 12** (paste below part 1): the start of the `newTestRouter` function, with a small config just for tests.

@@code step47/internal/server/router_test.go 32-42@@

- The config is built directly in code, without `config.yaml`. It only holds what the router uses: rate limits (steps 28 and 31), the token secret and lifetimes (steps 32 and 35), upload limits (step 40).
- `CORS.Origins` must be filled. Without it, our first test failed with `panic: conflict settings: all origins disabled` from `cors.New`.

**Code that may look unfamiliar:**

- `func newTestRouter(t *testing.T) *gin.Engine`: a helper function (not a test, because its name doesn't start with `Test`). It takes `t` and returns a Gin router.
- `&config.Config{...}`: build a `Config` struct, then take its address (`&`). Remember: `NewRouter` asks for `*config.Config`, a pointer.
- `gin.TestMode`: Gin's test mode. `[GIN-debug]` lines are not printed, so the test output stays clean.
- `5 * time.Second`, `time.Minute`, `time.Hour`: durations, written with constants from package `time`.
- `t.TempDir()`: create a temporary folder that is **deleted automatically** when the test ends. Used as the upload folder, so the test doesn't litter your `uploads` folder. That is why `newTestRouter` needs `t`.
- `1 << 10`: the number 1 shifted 10 bits, equal to 1024. So the per-file limit in the test is only 1 KiB.

## Step 47: router_test.go (part 3)

**Part 3 of 12** (paste below part 2): the rest of `newTestRouter`. The router is built without PostgreSQL and Redis.

@@code step47/internal/server/router_test.go 43-64@@

- The router is built by the same `server.NewRouter` as the app (the provider from step 43), so every middleware is tested too.
- The database is replaced by `repository.NewMemory()` from step 6, which always starts with Kopi (id 1) and Teh (id 2). This is what the `ProductRepository` interface is for.
- Redis is replaced by a client that always fails to connect. The cache (step 16) and rate limit (step 28) were already made to keep working when Redis is down, so the test needs no real Redis.

**Code that may look unfamiliar:**

- `Dialer: func(...) (net.Conn, error) { return nil, errors.New(...) }`: a function without a name that go-redis uses to open a connection. It returns an error right away, so every attempt to reach Redis fails immediately.
- `MaxRetries: -1`, `DialerRetries: 1`: don't retry. Without this, every request in the test waits while go-redis retries several times.
- `slog.SetDefault(slog.New(slog.DiscardHandler))`: throw away every `slog` log (`DiscardHandler` = trash can). The test output is not flooded with "Redis is down" messages.
- `logging.Disable()`: also turn off the go-redis library's logs.
- `service.NewAuthService(nil, ...)`: `nil` in place of the user repository, because this test never reads users from a database.
- `new(server.Health)`: `new(T)` makes an empty value of type `T` and returns its address (`*server.Health`). A health check without a database is fine, because this test never calls `/readyz`.
- `return server.NewRouter(...)`: return the assembled router, just like Wire does in the app.

## Step 47: router_test.go (part 4)

**Part 4 of 12** (paste below part 3): the `token` function, for routes that need a login.

@@code step47/internal/server/router_test.go 66-74@@

- The test makes its own JWT with the same `secret` as the test config (parts 1 and 2). The `Authenticate` middleware can't tell it apart from a token from a real login.
- The test picks the `role`: `token(t, "admin")` for an admin, `token(t, "customer")` for a regular buyer (step 33).

**Code that may look unfamiliar:**

- `jwt.MapClaims{"sub": "1", "role": role, "exp": ...}`: the token's contents as a map. `sub` = user id, `role` = role, `exp` = expiry time.
- `time.Now().Add(time.Hour).Unix()`: one hour from now, as a number of seconds.
- `jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))`: make a token with the HS256 algorithm, then sign it with the secret. Remember: same as `newToken` in step 32.
- `t.Fatal(err)`: report a failure and **stop** this test right away. If the token can't be made, there is no point in going on.

## Step 47: router_test.go (part 5)

A **table test** is a way to write tests as a table: every row is one case (the request to send, then the expected status and body). So 14 requests fit in one function.

**Part 5 of 12** (paste below part 4): the start of `TestProductRoutes`, with the table's columns.

@@code step47/internal/server/router_test.go 76-86@@

**Code that may look unfamiliar:**

- `func TestProductRoutes(t *testing.T)`: its name starts with `Test`, so `go test` runs it. `t` is used to report failures.
- `tok := token(t, "admin")`: an admin token, used by many table rows.
- `tests := []struct { ... }{`: a slice of **structs without a name**. Their fields (`name`, `method`, `path`, ...) are the table's columns. The rows come after `}{` in part 6.
- `want string // exact expected body`: the expected body, compared letter by letter.

## Step 47: router_test.go (part 6)

**Part 6 of 12** (paste below part 5): the table rows. Each `{...}` is one case.

@@code step47/internal/server/router_test.go 87-113@@

Example, the third row: send `GET /products/99` with no body and no token, expect status 404 with body `{"error":{"code":"not_found",...}}`.

**Code that may look unfamiliar:**

- The values in each row follow the column order from part 5: `name`, `method`, `path`, `body`, `token`, `status`, `want`. `""` means empty (no body, or no token).
- `` `...` `` (backticks): text taken as is. Quotes `"` inside need no `\`, so JSON can be written exactly as in curl.
- `"abc"` in the token column: a fake token, must be refused with 401.
- `token(t, "customer")`: a regular buyer's token, must be refused with 403 on write routes.
- `create with invalid input` still expects rule codes (`"required"`, `"gt=0"`), because that is what the API answers right now.
- Adding a new case is just adding one row.

## Step 47: router_test.go (part 7)

**Part 7 of 12** (paste below part 6): every table row is sent, then the result is compared. This is the end of `TestProductRoutes`.

@@code step47/internal/server/router_test.go 114-134@@

Take the `product not found` row: `w.Code` holds 404 and `w.Body` holds `{"error":{"code":"not_found","message":"product not found"}}`. Both match the table's columns, so this case passes.

**Code that may look unfamiliar:**

- `for _, tt := range tests`: repeat for every table row. `tt` is the row being checked.
- `t.Run(tt.name, func(t *testing.T) { ... })`: run that row as a **subtest** (a small test inside a test) with its own name. If it fails, its name is printed too.
- `r := newTestRouter(t)`: a new router for every case. The data always starts with Kopi and Teh, so the `delete ok` case doesn't affect other cases.
- `strings.NewReader(tt.body)`: turn the body text into a *reader*, the form `NewRequest` asks for.
- `req.Header.Set(...)`: set a request header, like `-H` in curl.
- `"Bearer "+tt.token`: join two texts into `Bearer eyJ...`.
- `w.Code != tt.status`: the status we got is compared with the `status` column. `!=` means "not equal to".
- `if got := w.Body.String(); got != tt.want`: take the body as text (`got`), then compare it with the `want` column.
- `t.Errorf("status = %d, want %d", ...)`: record a failure with a message, then **keep going**. So a wrong status and a wrong body both show up. `%d` is filled with a number, `%s` with text, `\n` is a line break.

## Step 47: router_test.go (part 8)

**Part 8 of 12** (paste below part 7): the simplest test in this file. One request, then check its headers.

@@code step47/internal/server/router_test.go 136-148@@

Redis is deliberately down in the test, so `X-Cache` is always `MISS`, just like when Redis was stopped in step 16. The second check makes sure the request ID middleware (step 22) runs too.

**Code that may look unfamiliar:**

- `httptest.NewRequest(http.MethodGet, "/products/1", nil)`: a `GET /products/1` request without a body (number 2 on the "the idea" slide).
- `r.ServeHTTP(w, ...)`: run the request through the router; the answer is written to `w` (number 4).
- `w.Header().Get("X-Cache")`: read the `X-Cache` header from the notebook (number 5).
- `%q`: the text inside quotes, for example `"HIT"`. Empty text shows up as `""`.
- `t.Error(...)`: like `t.Errorf`, but without `%` formatting.

## Step 47: router_test.go (part 9)

**Part 9 of 12** (paste below part 8): a helper for the upload tests. It builds a `multipart/form-data` body in memory, the same thing curl `-F` does.

@@code step47/internal/server/router_test.go 150-169@@

**Code that may look unfamiliar:**

- `const pngHead = "\x89PNG\r\n\x1a\n"`: the first 8 bytes of every PNG file. `\x89` is one byte with the value 89 (hexadecimal). The upload check (step 40) only looks at the first bytes, so this is enough to "pretend to be a PNG".
- `(*bytes.Buffer, string)`: this function returns two values: the body, and the `Content-Type` header value.
- `var buf bytes.Buffer`: a place to hold bytes in memory, like an empty file.
- `multipart.NewWriter(&buf)`: a multipart body writer that writes into `buf`.
- `w.WriteField("title", "kopi")`: add a plain text field (used for the "no file" case).
- `w.CreateFormFile("image", file)`: add a file field named `image`, like `-F image=@kopi.png`.
- `part.Write([]byte(content))`: write the file contents. `[]byte(...)` turns text into a sequence of bytes.
- `w.Close()`: close the body (writes the end marker). Required, otherwise the body is incomplete.
- `w.FormDataContentType()`: the matching header value, for example `multipart/form-data; boundary=...`.

## Step 47: router_test.go (part 10)

**Part 10 of 12** (paste below part 9): the start of `TestUpload`, with the table of upload cases.

@@code step47/internal/server/router_test.go 171-186@@

- The limit in the test config is deliberately small (1 KiB per file, see part 2), so a "too large" file only needs 2 KiB.
- These six cases are the same ones we checked with curl in step 40.

**Code that may look unfamiliar:**

- The `role` column picks the token: `"admin"`, `"customer"`, or `""` (no token).
- The `code` column: the expected `error.code`, empty when the upload succeeds.
- `pngHead + "pixels"`: two texts joined, so the contents are a valid "PNG".
- `strings.Repeat("x", 2<<10)`: the letter `x` repeated 2048 times (`2<<10` = 2048), so a 2 KiB file.

## Step 47: router_test.go (part 11)

**Part 11 of 12** (paste below part 10): every case sends an upload, then checks the status and `error.code`.

@@code step47/internal/server/router_test.go 187-208@@

**Code that may look unfamiliar:**

- `body, contentType := multipartBody(...)`: take two values from the helper in part 9.
- `var got struct { URL string ...; Error struct { Code string ... } ... }`: a small struct without a name, only to read two things from the JSON: `url`, and `error.code`.
- `json.Unmarshal(w.Body.Bytes(), &got)`: read the JSON response into `got`. The response is read this way (not compared exactly) because the URL contains a random name that differs every time.
- `||`: "or". If the status is wrong **or** the code is wrong, the test fails.
- `t.Fatalf(...)`: like `t.Errorf`, but stops this case right away. If the status is already wrong, checking the download is pointless.

## Step 47: router_test.go (part 12)

**Part 12 of 12** (paste below part 11, then save the file): the end of `TestUpload`.

@@code step47/internal/server/router_test.go 209-220@@

- Failing cases (not 201) stop at `return`.
- Successful cases also **download** the file again from its URL (`r.Static` from step 41), then compare its contents with what was sent.

**Code that may look unfamiliar:**

- `http.StatusCreated`: the number 201.
- `w = httptest.NewRecorder()`: a new notebook for the second request. `=` (not `:=`) because the variable `w` already exists; we only replace its value.
- `got.URL`: the address from the upload response, for example `/uploads/ab12cd34ef567890.png`.

## Step 47: errors_test.go

The second file tests the `ErrorHandler` middleware on its own, without the full router.

**Create a new file** `internal/middleware/errors_test.go`.

**Part 1 of 2:**

@@code step47/internal/middleware/errors_test.go 1-40@@

- Each table row holds one error passed to `c.Error`, then the expected status and body.
- This test guards the error mapping from steps 25, 26, and 36: sentinels, `AppError`, and timeouts.

**Code that may look unfamiliar:**

- `package middleware_test`: like `server_test`, a separate test package.
- `gin.SetMode(gin.TestMode)`: test mode, without `[GIN-debug]` lines.
- `apperror.New(409, "email_taken", ...)`: Remember: an `AppError` carries its own status, code, and message (step 26).
- `fmt.Errorf("get product 9: %w", model.ErrNotFound)`: wrap `ErrNotFound` with extra context. `%w` keeps the original error, so `errors.Is` in `ErrorHandler` still recognizes it and answers 404.
- `context.DeadlineExceeded`: Go's built-in error when a deadline runs out (step 36).
- `errors.New("wrong database password")`: an ordinary error. `ErrorHandler` must answer 500 **without** sending this sentence to the client.

## Step 47: errors_test.go (continued)

**Part 2 of 2** (paste below part 1, then save):

@@code step47/internal/middleware/errors_test.go 41-60@@

The small route only calls `c.Error`, exactly like our handlers. The end (checking `w.Code` and `w.Body`) is the same as part 7 of `router_test.go`.

**Code that may look unfamiliar:**

- `r := gin.New()`: an empty router, with no middleware at all.
- `r.Use(middleware.ErrorHandler())`: install only the middleware we want to test.
- `r.GET("/", func(c *gin.Context) { c.Error(tt.err) })`: a small route that passes on the error from the table row. `tt` comes from the loop outside this function.
- `httptest.NewRequest("GET", "/", nil)`: the method can be written as the text `"GET"`, same as `http.MethodGet`.

## Step 47: run the first test

**Terminal 2 (for trying it):** make sure you are in the `toko` folder, then run just one test, the simplest one (part 8):

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

| Part | Meaning |
| --- | --- |
| `go test` | find `_test.go` files, compile them, then run the `TestXxx` functions inside |
| `-v` | *verbose*: print the name of every test that runs |
| `-run TestGetSetsCacheHeader` | only run tests whose name matches |
| `./internal/server/` | the package being tested |

**Expected result** (the seconds may differ):

```text
=== RUN   TestGetSetsCacheHeader
--- PASS: TestGetSetsCacheHeader (0.05s)
PASS
ok  	toko/internal/server	0.059s
```

- `=== RUN`: the test starts.
- `--- PASS`: every check in that test passed.
- `ok  toko/internal/server`: that package passed. No PostgreSQL, no Redis, no port was opened.

**If your result is different:**

- A part of `router_test.go` is missing. A real example when parts 9 to 12 were not pasted:

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:4:2: "bytes" imported and not used
internal/server/router_test.go:6:2: "encoding/json" imported and not used
internal/server/router_test.go:9:2: "mime/multipart" imported and not used
FAIL	toko/internal/server [build failed]
FAIL
```

`[build failed]` means the test file can't be compiled, so no test ran yet. The "unused" imports are used in the missing parts. Check all twelve parts again.

- You are not in the `toko` folder. The result:

```text
go: go.mod file not found in current directory or any parent directory; see 'go help modules'
```

This means Go can't find `go.mod`, so it doesn't know which project you mean. Move into the `toko` folder with `cd` first, then try again.

## Step 47: run all tests

**Terminal 2:** run every test in every package:

```bash
go test ./...
```

`./...` means "this folder and every folder inside it".

**Expected result:**

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	0.005s
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	1.076s
?   	toko/internal/service	[no test files]
```

- `?  ...  [no test files]`: that package has no test file yet. Not an error.
- `ok`: every test in that package passed. There are two: `middleware` (`errors_test.go`) and `server` (`router_test.go`).

**If your result is different:** if you see `pattern ./...: directory prefix . does not contain main module or its selected dependencies` followed by `FAIL	./... [setup failed]`, you are not in the `toko` folder. Move there with `cd` first.

Without `-v`, `go test` prints only one line per package. To see every case, add `-v`. For example, for the `middleware` package:

```bash
go test -v ./internal/middleware/
```

**Expected result:**

```text
=== RUN   TestErrorHandler
=== RUN   TestErrorHandler/AppError_carries_its_own_answer
=== RUN   TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped
=== RUN   TestErrorHandler/timeout
=== RUN   TestErrorHandler/other_error:_details_are_not_sent
--- PASS: TestErrorHandler (0.00s)
    --- PASS: TestErrorHandler/AppError_carries_its_own_answer (0.00s)
    --- PASS: TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped (0.00s)
    --- PASS: TestErrorHandler/timeout (0.00s)
    --- PASS: TestErrorHandler/other_error:_details_are_not_sent (0.00s)
PASS
ok  	toko/internal/middleware	0.005s
```

Every table row shows up as a subtest, named `TestErrorHandler/row_name` (spaces become `_`). `go test -v ./internal/server/` prints the same kind of list for the 21 cases in `router_test.go`.

## Step 47: when something breaks

What does a failing test look like? **Try it yourself** by deliberately making one expectation wrong:

1. Open `internal/server/router_test.go` and find line 91 (the `product not found` row in the table).
2. Change the number `404` on that line to `400`, then save:

@@code step47/internal/server/router_test.go 91-92@@

3. **Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines are shortened to `...`):

```text
...
ok  	toko/internal/middleware	(cached)
...
--- FAIL: TestProductRoutes (0.70s)
    --- FAIL: TestProductRoutes/product_not_found (0.05s)
        router_test.go:127: status = 404, want 400
FAIL
FAIL	toko/internal/server	1.092s
?   	toko/internal/service	[no test files]
FAIL
```

How to read it:

- `--- FAIL: TestProductRoutes/product_not_found`: the case that failed.
- `router_test.go:127`: the line of code that reported it (the `t.Errorf` for the status).
- `status = 404, want 400`: the API answered 404, the table expected 400. Here the table is wrong, because we changed it on purpose.
- `(cached)`: the `middleware` package hasn't changed since the last test, so `go test` reuses the old result without running it again.

4. Change `400` back to `404`, save, then run `go test ./...` again. **Expected result:** back to `ok  	toko/internal/server	(cached)`, because the file is the same again as when the test last passed.

**Code that may look unfamiliar:**

- Only the status number in the 6th column changes. The line below it (`want`) is not touched.

A good habit: run `go test ./...` before every **commit** (saving changes to git). The full explanation is in [Golang Gin: Testing](#gin--testing) and [Go Basics: Testing Basics](#dasar-go--testing).

## Step 47: but something is still missing

These tests check the **routes**, but not every rule in the **services** is guarded. For example, the `Update` method in `internal/service/product.go`:

@@code step47/internal/service/product.go 131-138@@

The line `s.forget(ctx, id)` deletes the cache after a product changes (step 16). **Try it yourself:** turn that line off, then see whether the tests notice.

1. Open `internal/service/product.go` and find the `Update` method (lines 131–138). On line 136, add `// ` in front of `s.forget(ctx, id)`, so it becomes `// s.forget(ctx, id)`. That line is now only a comment. Save.
2. **Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.106s
?   	toko/internal/service	[no test files]
```

3. Remove the `// ` you added, then save.

**Code that may look unfamiliar:**

- `func (s *ProductService) Update(...)`: Remember: a method of `ProductService`.
- `s.forget(ctx, id)`: delete this product's cache key in Redis, so the next `GET` reads fresh data from the database.

Every test **still passes**, even though without that line a `GET` after a `PUT` sends old data from the cache until the TTL runs out. The reason: in the router tests, Redis is deliberately down, so the cache never stores anything. The same goes for the negative cache (step 19), singleflight (step 20), and refresh tokens in Redis (step 35): none of them is tested. The `service` package also still has `[no test files]`.

In step 48 we test the **services directly**, with a fake Redis in memory and a repository that can count how many times the database is called.

**Now our API can** be checked automatically with one command, without a database and without curl.

## Step 48: testing services with a fake Redis

In this step you will test `ProductService` and `AuthService` directly, without the router, with a fake Redis in memory.

**What it is for:** rules that only show up when Redis is running (the cache, the "does not exist" marker, singleflight, refresh tokens) are guarded by tests too. If someone accidentally deletes `s.forget`, a test fails right away.

**Problem:** in step 47, we turned off the line `s.forget(ctx, id)` and every test still passed, because Redis is always down in the router tests.

| New term | Meaning |
| --- | --- |
| **miniredis** | a fake Redis written in Go, running inside the test process. A normal go-redis client can connect to it, with no real Redis |
| **fake repository** | a small implementation of a repository interface for tests, for example storing data in a map |
| **embedding** | putting another type inside a struct without a field name. All of that type's methods become methods of our struct too |
| `atomic.Int64` | a number that is safe to add to from many goroutines at once, without a `Mutex` |

## Step 48: the idea

We don't go through HTTP. The test calls the service's methods directly, then checks the result and what is in Redis.

| Test | What it guards | From step |
| --- | --- | --- |
| `TestGetUsesCache` | the second GET comes from the cache, TTL 60 seconds + random up to 10% | 16, 18 |
| `TestUpdateForgetsCache` | after `Update`, GET reads the new data | 16 |
| `TestNotFoundIsCached` | an id that doesn't exist goes to the database only once | 19 |
| `TestConcurrentMissLoadsOnce` | 20 simultaneous requests, the database is called once | 20 |
| `TestRefreshTokenWorksOnce` | a refresh token can be used only once (rotation) | 35 |
| `TestLogoutRevokesRefreshToken` | after logout, the refresh token is refused | 35 |
| `TestLoginLimitPerEmail` | the 6th attempt is refused even with the right password | 31 |

To count "how many times we went to the database", we wrap the repository with a counter.

**What to do:**

1. Terminal 2 (folder `toko`): install miniredis with `go get` (next slide).
2. Create a new file `internal/service/product_test.go` (4 parts).
3. Create a new file `internal/service/auth_test.go` (4 parts).
4. Terminal 2: run `go mod tidy`, then `go test`.

The app code does not change. You don't need to stop the server.

## Step 48: adding miniredis

**Terminal 2 (for trying it):** in the `toko` folder, run:

```bash
go get github.com/alicebob/miniredis/v2@v2.41.0
```

`@v2.41.0` is the version these slides were tested with. With the same version, your result will match the slides.

**Expected result:**

```text
go: added github.com/alicebob/miniredis/v2 v2.41.0
go: added github.com/yuin/gopher-lua v1.1.1
```

These two lines are added to `go.mod`:

```text
github.com/alicebob/miniredis/v2 v2.41.0 // indirect
github.com/yuin/gopher-lua v1.1.1 // indirect
```

- `gopher-lua` is downloaded too because miniredis runs Lua scripts like real Redis. `redis_rate` (step 28) uses Lua scripts, so the login limit test needs it.
- `// indirect` means "no code imports it directly yet". For miniredis, this marker goes away once the test files are written and `go mod tidy` runs (the "go mod tidy" slide).
- This package is only used in `_test.go` files, so it does not end up in the program that runs on the server.

## Step 48: product_test.go (part 1)

**Create a new file** `internal/service/product_test.go`.

**Part 1 of 4:** imports, then a repository that can count.

@@code step48/internal/service/product_test.go 1-32@@

- `repository.ProductRepository` is written without a field name (embedding). It holds the memory repository from step 6, so `List`, `Create`, `Update`, and the rest work right away.
- Only `Get` is written again: add to the count, wait for `delay`, then pass on to the memory repository.

**Code that may look unfamiliar:**

- `package service_test`: a separate test package, like `server_test` in step 47.
- `"github.com/alicebob/miniredis/v2"`: the fake Redis we just installed.
- `"sync/atomic"`: the built-in package for numbers that are safe to use from many goroutines.
- `gets atomic.Int64`: a counter. `gets.Add(1)` adds 1, `gets.Load()` reads its value. Safe to call from 20 goroutines at once. A plain `int64` with `gets++` would be a data race (step 4).
- `delay time.Duration`: how long to wait, used to pretend the database is slow.
- `func (r *countingRepo) Get(...)`: the `Get` method of `countingRepo`. Because we write it ourselves, it "covers" the memory repository's `Get`.
- `time.Sleep(r.delay)`: wait for `delay`. Its starting value is 0, so it doesn't wait.
- `r.ProductRepository.Get(ctx, id)`: call the real `Get` of the memory repository inside.

## Step 48: product_test.go (part 2)

**Part 2 of 4** (paste below part 1): the function that builds the service, then the first cache test.

@@code step48/internal/service/product_test.go 34-60@@

- The first GET must be a `MISS` (`hit` is `false`), the second GET must be a `HIT`.
- The repository may be called only **once**: Redis serves the second GET.
- The key is `toko:product:v2:1` (prefix and version from step 18, `v2` since step 42). The TTL must be between 60 and 66 seconds: 60 from the config, plus random up to 10% (step 18).

**Code that may look unfamiliar:**

- `(*service.ProductService, *countingRepo, *miniredis.Miniredis)`: `newService` returns three values: the service, the counting repository, and the fake Redis (so the test can read what is in it).
- `miniredis.RunT(t)`: start a fake Redis. The `T` at the end means it stops by itself when the test ends.
- `redis.NewClient(&redis.Options{Addr: mr.Addr()})`: the same go-redis client as the app, only pointed at the fake Redis.
- `&countingRepo{ProductRepository: repository.NewMemory()}`: fill the embedded field with the memory repository. The field's name is the same as its type's name.
- `service.NewProductService(repo, rdb, cfg, nil)`: the real service. `nil` for uploads, because this test doesn't use them.
- `context.Background()`: an empty context, because there is no HTTP request here.
- `if _, hit, err := svc.Get(ctx, 1); err != nil || hit`: `Get` returns three values. The product isn't used (`_`). The test fails if there is an error **or** `hit` is `true`.
- `!hit`: "not a hit". `!` flips `true`/`false`.
- `mr.TTL("toko:product:v2:1")`: read the key's remaining lifetime straight from the fake Redis.
- `66*time.Second`: 66 seconds.

## Step 48: product_test.go (part 3)

**Part 3 of 4** (paste below part 2): the cache is deleted after `Update`, and the "does not exist" marker.

@@code step48/internal/service/product_test.go 62-88@@

- `TestUpdateForgetsCache`: Kopi is put in the cache first, then changed to Kopi Susu. The next GET must be a `MISS` and hold the new name. This is the test that catches a missing `s.forget`.
- `TestNotFoundIsCached`: id 99 is looked up three times. All are `ErrNotFound`, but the repository is called only once. The other two are answered by the "does not exist" marker in Redis (step 19).

**Code that may look unfamiliar:**

- `svc, _, _ := newService(t)`: of the three values, only the service is used. The other two are thrown away with `_`.
- `model.ProductInput{Name: "Kopi Susu", Price: 25000}`: the same input as the body of `PUT /products/1`.
- `p, hit, err := svc.Get(ctx, 1)`: all three values are used in the next check.
- `p.Name != "Kopi Susu"`: the name we got must be the new name.
- `for range 3`: repeat 3 times, without a counter variable (Go 1.22 and later).
- `errors.Is(err, model.ErrNotFound)`: Remember: checks whether this error is "not found", even when wrapped.

## Step 48: product_test.go (part 4)

**Part 4 of 4** (paste below part 3, then save): singleflight.

@@code step48/internal/service/product_test.go 90-106@@

**Code that may look unfamiliar:**

- `repo.delay = 50 * time.Millisecond`: the database pretends to be 50 milliseconds slow, so the 20 requests really arrive while the first query isn't finished yet.
- `var wg sync.WaitGroup`: a counter of goroutines that are still running.
- `for range 20 { wg.Go(func() {...}) }`: run the same function in 20 new goroutines, and record them in `wg`. `wg.Go` exists since Go 1.25.
- `t.Error(err)` inside a goroutine: allowed, `t.Error` is safe to call from any goroutine.
- `wg.Wait()`: wait until all 20 goroutines are done.
- `repo.gets.Load() != 1`: out of 20 requests, the database may be called only once (step 20).

## Step 48: auth_test.go (part 1)

**Create a new file** `internal/service/auth_test.go`.

**Part 1 of 4:** imports, then a fake user repository.

@@code step48/internal/service/auth_test.go 1-31@@

- `fakeUsers` stores users in a map with the email as the key.
- `Create` returns `model.ErrEmailTaken` if the email already exists, like the GORM repository (step 29).

**Code that may look unfamiliar:**

- `"github.com/go-redis/redis_rate/v10"`: the rate limit library from step 28, used for the per-email login limit.
- `byEmail map[string]model.User`: a map with text keys (emails) and `model.User` values.
- `if _, ok := f.byEmail[u.Email]; ok`: check whether the email is already in the map. `ok` is `true` if it is.
- `u.ID = int64(len(f.byEmail) + 1)`: the new id = number of users + 1. `int64(...)` turns a plain number into an `int64`.
- `f.byEmail[u.Email] = *u`: store the user's value (`*u` takes the value behind the pointer `u`).

## Step 48: auth_test.go (part 2)

**Part 2 of 4** (paste below part 1): two more methods, a service with one registered user, and a helper to read the error code.

@@code step48/internal/service/auth_test.go 33-68@@

- The three methods of `fakeUsers` (`Create`, `ByEmail`, `ByID`) match the `UserRepository` interface (steps 29 and 35). That is why `&fakeUsers{...}` can be given to `NewAuthService`.
- `newAuth` uses the fake Redis for refresh tokens **and** for the per-email rate limit.
- `code(err)` takes the `Code` from an `AppError`, for example `"invalid_refresh_token"`. The test compares codes, not sentences, so it doesn't fail too when a sentence is reworded.

**Code that may look unfamiliar:**

- `return model.User{}, model.ErrNotFound`: an empty user plus the "not found" error.
- `for _, u := range f.byEmail`: go through every value in the map. `_` throws away the key (the email).
- `redis_rate.NewLimiter(rdb)`: a limiter that stores its counts in the fake Redis.
- `map[string]model.User{}`: an empty map.
- `var appErr *apperror.AppError` then `errors.As(err, &appErr)`: Remember: checks whether `err` is an `AppError`, then copies it into `appErr`.

## Step 48: auth_test.go (part 3)

**Part 3 of 4** (paste below part 2): refresh tokens and logout.

@@code step48/internal/service/auth_test.go 70-96@@

Log in, refresh once (works), then refresh again with the **same** token. Because of rotation (step 35), the second attempt must be `invalid_refresh_token`. `TestLogoutRevokesRefreshToken` is similar: log in, log out, then refresh must be refused.

**Code that may look unfamiliar:**

- `tokens.RefreshToken`: a field of the `model.Tokens` struct from the login.
- `tokens, _ := svc.Login(...)`: the error is thrown away with `_`, because a login with the right password always works here.
- `t.Fatalf("first refresh: %v", err)`: `%v` is filled with any value, here the error message.

## Step 48: auth_test.go (part 4)

**Part 4 of 4** (paste below part 3, then save): the per-email login limit.

@@code step48/internal/service/auth_test.go 98-112@@

Five wrong passwords, then the **right** password is still refused with `too_many_attempts` (step 31).

**Code that may look unfamiliar:**

- `for i := range 5`: repeat 5 times, `i` goes from 0 to 4. `i+1` is used so the error message says "attempt 1" to "attempt 5".

## Step 48: go mod tidy, then run

**Terminal 2:** tidy `go.mod`, because miniredis is now imported by the test files:

```bash
go mod tidy
```

**Expected result:** no output. In `go.mod`, the miniredis line moves to the first `require` list, without `// indirect`:

```text
github.com/alicebob/miniredis/v2 v2.41.0
```

Then run the service tests with `-v`:

```bash
go test -v ./internal/service/
```

**Expected result** (the seconds may differ):

```text
=== RUN   TestRefreshTokenWorksOnce
--- PASS: TestRefreshTokenWorksOnce (0.18s)
=== RUN   TestLogoutRevokesRefreshToken
--- PASS: TestLogoutRevokesRefreshToken (0.15s)
=== RUN   TestLoginLimitPerEmail
--- PASS: TestLoginLimitPerEmail (0.35s)
=== RUN   TestGetUsesCache
--- PASS: TestGetUsesCache (0.01s)
=== RUN   TestUpdateForgetsCache
--- PASS: TestUpdateForgetsCache (0.01s)
=== RUN   TestNotFoundIsCached
--- PASS: TestNotFoundIsCached (0.01s)
=== RUN   TestConcurrentMissLoadsOnce
--- PASS: TestConcurrentMissLoadsOnce (0.06s)
PASS
ok  	toko/internal/service	0.778s
```

All seven tests pass in under a second. The auth tests take the longest (0.15 to 0.35 seconds) because bcrypt is slow on purpose (step 29). The tests from `auth_test.go` run first, because `go test` reads files in name order.

## Step 48: all tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result:**

```text
?   	toko/cmd/api	[no test files]
?   	toko/internal/apperror	[no test files]
?   	toko/internal/config	[no test files]
?   	toko/internal/di	[no test files]
?   	toko/internal/handler	[no test files]
?   	toko/internal/logging	[no test files]
ok  	toko/internal/middleware	(cached)
?   	toko/internal/migrations	[no test files]
?   	toko/internal/model	[no test files]
?   	toko/internal/platform	[no test files]
?   	toko/internal/repository	[no test files]
ok  	toko/internal/server	(cached)
ok  	toko/internal/service	0.786s
```

Compare with step 47: the last line used to be `?  toko/internal/service  [no test files]`, now it is `ok`.

**If your result is different:**

- The `go get` from the "adding miniredis" slide wasn't run (or was run in another folder). The real output:

```text
# toko/internal/service
internal/service/auth_test.go:9:2: no required module provides package github.com/alicebob/miniredis/v2; to add it:
	go get github.com/alicebob/miniredis/v2
FAIL	toko/internal/service [setup failed]
FAIL
```

Run the `go get` from that slide in the `toko` folder (with `@v2.41.0`), then try again.

- A part was skipped while copying. A real example when part 2 of `product_test.go` was skipped:

```text
# toko/internal/service_test [toko/internal/service.test]
internal/service/product_test.go:11:2: "github.com/alicebob/miniredis/v2" imported as miniredis and not used
internal/service/product_test.go:12:2: "github.com/redis/go-redis/v9" imported as redis and not used
internal/service/product_test.go:14:2: "toko/internal/config" imported and not used
internal/service/product_test.go:17:2: "toko/internal/service" imported and not used
internal/service/product_test.go:35:15: undefined: newService
internal/service/product_test.go:49:18: undefined: newService
internal/service/product_test.go:63:18: undefined: newService
FAIL	toko/internal/service [build failed]
FAIL
```

`undefined: newService` means that function hasn't been written. Compare again with the four parts of each file.

## Step 48: when something breaks

**Try it yourself**, the same experiment as in step 47:

1. Open `internal/service/product.go`. In the `Update` method, line 136, change `s.forget(ctx, id)` to `// s.forget(ctx, id)`. Save.
2. **Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	(cached)
--- FAIL: TestUpdateForgetsCache (0.01s)
    product_test.go:72: after Update: name="Kopi" hit=true err=<nil>, want fresh Kopi Susu
FAIL
FAIL	toko/internal/service	0.788s
FAIL
```

Now it is caught: after `Update`, GET still sends `Kopi` from the cache (`hit=true`), when it should be `Kopi Susu`.

3. Remove the `// ` in front of `s.forget(ctx, id)` again, save, then run `go test ./...` once more. **Expected result:** the last line is back to `ok  	toko/internal/service ...`.

A second experiment, **just read this, no need to try it**: in the `Get` method, we skipped singleflight, so every request calls `s.load` directly. The result:

```text
--- FAIL: TestConcurrentMissLoadsOnce (0.07s)
    product_test.go:104: repository called 20 times, want 1 (singleflight)
FAIL
FAIL	toko/internal/service	0.857s
FAIL
```

Without singleflight, 20 requests arriving together mean 20 database queries. This test repeats step 20's demo, but automatically.

## Step 48: but something is still missing

Every test passes, so the API's behavior is guarded. Now look at the answers from the **app user's** side. **Try it yourself** with the server running.

**Terminal 1 (server):** if the server isn't running, start it (Remember: Redis and PostgreSQL must be running, and `APP_AUTH_SECRET` must be set as in step 32):

```bash
go run ./cmd/api
```

**Expected result** (the `[GIN-debug]` lines shortened):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:25:00.589+07:00 level=INFO msg=listening addr=:8080
```

**Terminal 2:** register with a wrong email and password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

The `fields` still hold **rule codes** from the `binding` tag, not sentences:

| Field | What the API sends | What the user should read |
| --- | --- | --- |
| `email` | `email` | email must be a valid email address |
| `password` | `min=8` | password must be at least 8 characters |

- `"email":"email"` is confusing. It means "field `email` failed the `email` rule".
- Every frontend (web, Android, iOS) has to turn every code into a sentence by itself. When the rules change, every frontend has to change too.

In steps 49 to 51, the API sends sentences ready to display. We start with the simplest way: our own sentences, with no extra library.

**Now our API can** guard the cache, singleflight, and refresh token rules with automated tests, without a real Redis.

## Step 49: our own error messages

In this step you will turn rule codes like `min=8` into sentences, with no extra library.

**What it is for:** the frontend just shows what is in `fields` under the wrong input. No list of code translations is needed in every app.

**Problem:** in step 48, `fields` holds codes like `"password":"min=8"`. The other messages in this API (`input is not valid`, `product not found`) are in English, so we write these sentences in English too.

Which rules need a sentence? We check every input struct in `internal/model`:

| Struct | Field | `binding` rules |
| --- | --- | --- |
| `ProductInput` | `Name` | `required,min=2,max=100` |
| `ProductInput` | `Price` | `required,gt=0` |
| `ListQuery` | `AfterID` | `min=0` |
| `ListQuery` | `Limit` | `min=1,max=100` |
| `AuthInput` | `Email` | `required,email` |
| `AuthInput` | `Password` | `required,min=8,max=72` |
| `RefreshInput` | `RefreshToken` | `required` |

So there are only **five rules**: `required`, `email`, `gt`, `min`, and `max`.

## Step 49: the idea

| New term | Meaning |
| --- | --- |
| `validator.FieldError` | one rule that failed on one field. `validator.ValidationErrors` is a list of `FieldError` |
| `fe.Tag()` | the name of the rule that failed, for example `"min"` |
| `fe.Param()` | the value after `=`, for example `"8"` from `min=8`. Always text |
| `fe.Kind()` | the field's kind of data: text (`reflect.String`), number (`reflect.Int`), and so on |
| `reflect` | Go's built-in package for looking at kinds of data while the program runs |

What happens with the body `{"email":"budi","password":"123"}`:

1. `ShouldBindJSON` fails on two rules. `ErrorHandler` receives `ValidationErrors` holding two `FieldError`s, as before.
2. `fieldErrors` loops over every `FieldError`, then calls a new function, `message`.
3. `message` looks at `fe.Tag()`. For `"email"`, the result is `email must be a valid email address`.
4. For `"min"`, `message` also looks at `fe.Kind()`. The password is text, so `min=8` means 8 **characters**.
5. A rule that isn't on the list gets a general sentence, `... is not valid`.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server. The server stops after about 5 seconds (`drain_delay` from step 46), then the `$` prompt comes back.
2. Open `internal/middleware/errors.go`. Two places change (the next two slides): delete the red lines, write the green lines. Save.
3. Terminal 2: run `go test ./...`. One test fails **on purpose**, because the API's answer changes.
4. Update `internal/server/router_test.go`, then run the tests again.
5. Run the server and try it with curl.

## Step 49: errors.go (1/2)

The first place, in the `import` section: add the `reflect` package, for `fe.Kind()` on the next slide.

@@diff step48/internal/middleware/errors.go step49/internal/middleware/errors.go hunks=1@@

**Code that may look unfamiliar:**

- `"reflect"`: a built-in Go package. Here it is only used for the constant `reflect.String` ("the text kind of data").

## Step 49: errors.go (2/2)

The second place: `fieldErrors` no longer builds codes like `min=8`. It calls a new function `message`, written right below it (to the end of the file).

@@diff step48/internal/middleware/errors.go step49/internal/middleware/errors.go hunks=2@@

`min` and `max` mean different things, depending on the kind of data:

| Field | Rule | `fe.Kind()` | Sentence |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (text) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (text) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (number) | `limit must be at least 1` |

**Code that may look unfamiliar:**

- `field := strings.ToLower(fe.Field())`: the Go field name (`Price`) in lowercase (`price`), as before. Stored in a variable because it is used twice.
- `fields[field] = message(field, fe)`: the value is now a sentence from `message`, no longer a rule code.
- `switch fe.Tag() { case "required": ... }`: pick the `case` equal to the name of the rule that failed. Unlike `switch {` in `ErrorHandler`, here each `case` is one value, not a yes/no question.
- `return field + " is required"`: join two texts. `"name"` + `" is required"` becomes `"name is required"`. `return` leaves the function right away.
- `fe.Param()`: fills in the number. `gt=0` becomes `price must be greater than 0`.
- `if fe.Kind() == reflect.String`: if the field is text, `min` means a number of characters.
- `return field + " is not valid"` on the last line: a fallback. A rule without its own `case` still gets a sentence.

## Step 49: the old test fails

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened to `...`):

```text
...
ok  	toko/internal/middleware	0.005s
...
--- FAIL: TestProductRoutes (0.73s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:130: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	1.141s
ok  	toko/internal/service	(cached)
FAIL
```

We expect this failure, because we changed the API's answer on purpose. How to read it:

- `body = ...` is the body we got. It already holds sentences.
- `want ...` is the body in the test table. It still holds the old codes, `"name":"required","price":"gt=0"`.

This is what the tests from step 47 are for: every change in the API's answer is caught right away. We just update the table.

**If your result is different:** a real example when the `message` function (the bottom of the After box on the previous slide) was not written (the `?` lines shortened):

```text
# toko/internal/middleware
internal/middleware/errors.go:7:2: "reflect" imported and not used
internal/middleware/errors.go:64:19: undefined: message
FAIL	toko/cmd/api [build failed]
FAIL	toko/internal/di [build failed]
FAIL	toko/internal/middleware [build failed]
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	0.812s
FAIL
```

`undefined: message` means that function doesn't exist yet. `"reflect" imported and not used` shows up too because `reflect` is only used inside `message`. Write the function, then try again.

## Step 49: updating the test

Open `internal/server/router_test.go` and find the `TestProductRoutes` function (the `create with invalid input` table row). One row changes, then three new cases are added so every rule has a case. Delete the red lines, write the green lines, save:

@@diff step48/internal/server/router_test.go step49/internal/server/router_test.go n=1@@

**Code that may look unfamiliar:**

- `name too short`: `min` on text.
- `limit too small`: `min` on a number, through the query string `?limit=0`. The `token` column is empty, because `GET /products` needs no login.
- `register with invalid input`: `email`, and `min` on the password. Validation fails before the repository is used, so the `nil` in `NewAuthService` (part 3 in step 47) is no problem.
- Remember: the order of a row's values = `name`, `method`, `path`, `body`, `token`, `status`, `want`.

## Step 49: run the tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.290s
ok  	toko/internal/service	(cached)
```

All `ok`. To see the new cases, run only `TestProductRoutes` with `-v`:

```bash
go test -v -run TestProductRoutes ./internal/server/
```

**Expected result** (the `=== RUN` lines shortened to `...`):

```text
...
--- PASS: TestProductRoutes (0.87s)
    --- PASS: TestProductRoutes/list_products (0.05s)
    --- PASS: TestProductRoutes/one_product (0.05s)
    --- PASS: TestProductRoutes/product_not_found (0.05s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.05s)
    --- PASS: TestProductRoutes/create_without_token (0.05s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.06s)
    --- PASS: TestProductRoutes/create_as_customer (0.05s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.05s)
    --- PASS: TestProductRoutes/name_too_short (0.05s)
    --- PASS: TestProductRoutes/limit_too_small (0.05s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.05s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.05s)
    --- PASS: TestProductRoutes/create_ok (0.05s)
    --- PASS: TestProductRoutes/delete_ok (0.05s)
    --- PASS: TestProductRoutes/route_not_found (0.05s)
    --- PASS: TestProductRoutes/wrong_method (0.05s)
    --- PASS: TestProductRoutes/health_check (0.05s)
PASS
ok  	toko/internal/server	0.874s
```

Look at the three new lines: `name_too_short`, `limit_too_small`, and `register_with_invalid_input`. There are now 17 cases.

## Step 49: run the server

**Terminal 1 (server):** Remember: PostgreSQL and Redis must be running, and `APP_AUTH_SECRET` must be set (step 32).

```bash
go run ./cmd/api
```

**Expected result** (the `[GIN-debug]` lines shortened):

```text
...
[GIN-debug] POST   /images/many              --> toko/internal/handler.(*UploadHandler).many-fm (11 handlers)
[GIN-debug] GET    /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
[GIN-debug] HEAD   /uploads/*filepath        --> github.com/gin-gonic/gin.(*RouterGroup).createStaticHandler.func1 (9 handlers)
time=2026-12-30T14:38:59.242+07:00 level=INFO msg=listening addr=:8080
```

**If your result is different:** the server stops by itself and the `$` prompt comes back. Read its last line:

| Last line (real examples) | Meaning |
| --- | --- |
| `auth.secret is still the example from config.yaml: set APP_AUTH_SECRET` | the env var `APP_AUTH_SECRET` isn't set in this terminal. Set it as in step 32, then run again |
| `level=ERROR msg="init failed" error="open database: ... connect: connection refused"` | PostgreSQL isn't running |
| `level=ERROR msg="init failed" error="redis: dial tcp ...: connect: connection refused"` | Redis isn't running |
| `level=ERROR msg="listen failed" error="listen tcp :8080: bind: address already in use"` | an old server is still running in another terminal. Stop it with Ctrl+C there first |

## Step 49: try it from Terminal 2 (1/2)

1. Register with a wrong email and password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

Compare with step 48: `"password":"min=8"` is now `"password":"password must be at least 8 characters"`.

2. Adding a product needs an admin token. Remember: log in as budi (admin), then store the `access_token` in the variable `TOKEN`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (token shortened, your value will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"YRFKBGDAY4LUHWT3XHXHFMIAQA","token_type":"Bearer","expires_in":900} [200]
```

Copy your own `access_token` value (the long text between the quotes after `"access_token":"`, without the quotes), then in Terminal 2 type:

```bash
export TOKEN=eyJhbGciOi...
```

Replace `eyJhbGciOi...` with your token. The token is valid for 15 minutes (`expires_in: 900` seconds).

## Step 49: try it from Terminal 2 (2/2)

3. A product with no name and a negative price, as admin:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}} [400]
```

4. A one-letter name:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"S","price":18000}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}} [400]
```

5. `limit` in the query string, too small:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=0'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}} [400]
```

Notice that `characters` only shows up for text (`name`), not for numbers (`limit`). The frontend just shows the sentence.

**If your result is different:** if numbers 3 and 4 answer `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]`, the token is more than 15 minutes old or was copied wrong. Log in again (number 2), then `export TOKEN=...` with the new token.

## Step 49: but something is still missing

Apps for Indonesian users usually send the header `Accept-Language: id`, meaning "I want Indonesian". **Try it yourself** in Terminal 2:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

The answer is still English. The shortcomings:

| Shortcoming | Why |
| --- | --- |
| only one language | `message` only has English sentences. A second language means writing every sentence again, plus code to pick the language |
| every rule written by hand | the validator has more than 100 built-in rules, we have written 5. If a field later uses `oneof` or `url`, its sentence is just `... is not valid` |
| details are easy to miss | `min` and `max` alone already need a text-or-number check. Other rules have their own details |

In step 50 we use the validator's **official translation package**. It holds sentences for every built-in rule, in many languages.

**Now our API can** send validation error messages that people can read right away.

## Step 50: the validator's official translator

In this step you will use the validator's official translation package, so every built-in rule has a sentence in English and Indonesian.

**What it is for:** one API for users with different languages. The app sends the user's language in a header, and the server answers in that language, without separate endpoints.

**Problem:** in step 49, `Accept-Language: id` is still answered in English, and only 5 rules have a sentence.

| New term | Meaning |
| --- | --- |
| **translator** | a translator for one language. It holds one sentence for every rule, for example `{0} is a required field`. `{0}` is later filled with the field name |
| **locale** | a language code, for example `en` (English) and `id` (Indonesian) |
| **fallback** | the backup language, used when the requested language isn't available. Here, English |
| `Accept-Language` | a header holding the language the client wants, for example `id`, or from a browser `id-ID,id;q=0.9,en;q=0.8` |
| `fe.Translate(trans)` | a method of `FieldError`: takes the sentence for the failed rule from the translator `trans` |

## Step 50: the packages we use

| Import | Contents |
| --- | --- |
| `github.com/go-playground/locales/en` and `.../locales/id` | English and Indonesian language rules (numbers, plurals) |
| `ut "github.com/go-playground/universal-translator"` | a collection of translators for several languages, given the short name `ut` |
| `en_translations ".../validator/v10/translations/en"` | the validator's error sentences in English |
| `id_translations ".../validator/v10/translations/id"` | the validator's error sentences in Indonesian |

The last folders, `locales/en` and `translations/en`, are both named `en`. To avoid a clash, the last two lines get other names (`en_translations`, `id_translations`).

These packages were already downloaded along with Gin, so **no `go get` is needed**. Just `go mod tidy` after the code is written.

## Step 50: the idea

| No | What happens | The code |
| --- | --- | --- |
| 1 | when the server starts, the English and Indonesian translators are made, then their sentences are registered with Gin's validator. Only once | `validation.Setup()` |
| 2 | a request comes in with the header `Accept-Language: id`. `ShouldBindJSON` fails, the handler calls `c.Error` | (same as before) |
| 3 | `ErrorHandler` reads that header, then picks the Indonesian translator | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | every `FieldError` is translated with that translator | `fe.Translate(trans)` |
| 5 | no header, or an unsupported language (for example `ja`): use English | (fallback) |

The code goes into a new package, `internal/validation`, because it prepares the validator for the whole app, not for one middleware.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Terminal 2 (folder `toko`): create a new folder for the `validation` package:

```bash
mkdir -p internal/validation
```

**Expected result:** no output.

3. Create a new file `internal/validation/validation.go` (3 parts).
4. Change three existing files: `internal/middleware/errors.go`, `internal/server/router.go`, and `internal/di/wire.go`.
5. Terminal 2: `go mod tidy`, then `wire ./internal/di`, then `go build ./...`.
6. Update two test files, run `go test`, then try it with the server.

## Step 50: validation.go (1/3)

**Create a new file** `internal/validation/validation.go`.

**Part 1 of 3:** the package and the import list (see the "packages we use" table).

@@code step50/internal/validation/validation.go 1-14@@

**Code that may look unfamiliar:**

- `package validation`: a new package, named after its folder.
- `"github.com/gin-gonic/gin/binding"`: the part of Gin that runs `ShouldBind...`. We need the validator inside it.
- `ut "github.com/go-playground/universal-translator"`: an import with **another name**. In the code, this package is called `ut`, not its long name.
- `en_translations "..."`, `id_translations "..."`: the same, given other names so they don't clash with `en` and `id` above them.

## Step 50: validation.go (2/3)

**Part 2 of 3** (paste below part 1): the `Setup` function.

@@code step50/internal/validation/validation.go 16-38@@

Why is it called **once, before the first request**? The `Register...` functions change the validator's contents without a lock. If called while another request is being validated, there is a data race like in step 4.

**Code that may look unfamiliar:**

- `func Setup() (*ut.UniversalTranslator, error)`: returns the collection of translators, or an error.
- `binding.Validator.Engine().(*validator.Validate)`: take the validator used by every `ShouldBind...`. The sentences must be registered with that same validator. The `.(*validator.Validate)` part is a **type assertion**: "I'm sure this holds a `*validator.Validate`".
- `v, ok := ...` then `if !ok`: a type assertion with two values. `ok` is `false` if the type turns out to be different (Gin's validator was replaced). Rare, but better to fail clearly.
- `ut.New(en.New(), en.New(), id.New())`: the first argument = fallback, the rest = supported languages. That is why `en` appears twice.
- `transEN, _ := uni.GetTranslator("en")`: get the translator for one language. The second value (`true`/`false`, found or not) is thrown away with `_`, because we know `en` exists.
- `en_translations.RegisterDefaultTranslations(v, transEN)`: register the English sentences for every built-in rule with the validator `v`. The next line does the same for Indonesian.
- `return uni, nil`: `uni` is returned, so `ErrorHandler` can pick a language for every request.

## Step 50: validation.go (3/3)

**Part 3 of 3** (paste below part 2, then save): the `Translator` function, which picks the language from the header.

@@code step50/internal/validation/validation.go 40-54@@

An example with the header `fr-FR,id;q=0.8` (French first, then Indonesian):

```anim
{
  "title": "From the header fr-FR,id;q=0.8 to the id translator",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "raw", "label": "`fr-FR,id;q=0.8`", "sub": "Accept-Language"},
    {"id": "split", "label": "split on commas", "sub": "fr-FR, id;q=0.8"},
    {"id": "q", "label": "drop ;q=...", "sub": "fr-FR, id"},
    {"id": "base", "label": "add the part before -", "sub": "fr-FR, fr, id, id"},
    {"id": "find", "label": "`FindTranslator`", "sub": "result: id"}
  ],
  "edges": [
    {"from": "raw", "to": "split"},
    {"from": "split", "to": "q"},
    {"from": "q", "to": "base"},
    {"from": "base", "to": "find"}
  ],
  "steps": [
    {"nodes": ["raw"], "text": "The header is `fr-FR,id;q=0.8`: French first, then Indonesian."},
    {"nodes": ["split"], "edges": ["raw>split"], "text": "Split on commas: `\"fr-FR\"`, `\"id;q=0.8\"`."},
    {"nodes": ["q"], "edges": ["split>q"], "text": "The `;q=...` part is dropped: `\"fr-FR\"`, `\"id\"`."},
    {"nodes": ["base"], "edges": ["q>base"], "text": "The part before `-` is added: `\"fr-FR\"`, `\"fr\"`, `\"id\"`, `\"id\"`."},
    {"nodes": ["find"], "edges": ["base>find"], "token": {"edge": "base>find", "label": "list"}, "text": "`FindTranslator(...)` picks `\"id\"`, the first one supported."},
    {"nodes": ["find"], "text": "`FindTranslator` never returns nil: if nothing matches, the result is the fallback (English)."}
  ]
}
```

**Code that may look unfamiliar:**

- `var langs []string`: a slice of texts, still empty. Filled with the list of languages from the header.
- `strings.Split(header, ",")`: cut the text at every comma.
- `strings.SplitN(part, ";", 2)[0]`: cut at `;` into at most 2 pieces, then take the first piece (`[0]`). So `id;q=0.8` becomes `id`.
- `strings.TrimSpace(...)`: remove spaces at the start and end.
- `continue`: skip this piece, go on to the next round.
- `langs = append(langs, lang, base)`: add two values at once, for example `fr-FR` then `fr`.
- `uni.FindTranslator(langs...)`: `langs...` passes the slice's contents as arguments one by one. `FindTranslator` picks the first supported one, and never returns nil: if nothing matches, the result is the fallback (English).

## Step 50: errors.go (1/3)

Open `internal/middleware/errors.go`. The changes are split over three slides. For every box: find the place with **Where**, delete the red lines, write the green lines.

The first three places, all in the `import` section:

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=1-3@@

**Code that may look unfamiliar:**

- `"reflect"` is deleted: the `message` function that used it is deleted too (slide 3/3).
- `ut "github.com/go-playground/universal-translator"`: Remember: an import with the short name `ut`.
- `"toko/internal/validation"`: the package we just made.

## Step 50: errors.go (2/3)

The next two places, in the `ErrorHandler` function:

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=4-5@@

**Code that may look unfamiliar:**

- `ErrorHandler(uni *ut.UniversalTranslator)`: the middleware now receives the collection of translators from `Setup`.
- `c.GetHeader("Accept-Language")`: read a header value from the request. Empty if the client didn't send it.
- `trans := validation.Translator(uni, ...)`: pick the translator for the header, only in the validation branch.
- `fieldErrors(ve, trans)`: the translator is given to `fieldErrors`.

## Step 50: errors.go (3/3)

The last two places: `fieldErrors` uses the translator, then the whole `message` function from step 49 is **deleted** (all red lines to the end of the file). Save after this.

@@diff step49/internal/middleware/errors.go step50/internal/middleware/errors.go n=1 hunks=6-7@@

**Code that may look unfamiliar:**

- `fe.Translate(trans)`: take the sentence for the failed rule in the language of `trans`, then fill in the field name and the number.
- The key is still `strings.ToLower(fe.Field())`, as before.
- The `message` function (23 lines) isn't needed any more: the sentences for those five rules, and every other built-in rule, now come from the translation package.

## Step 50: router.go

`ErrorHandler` is installed in `server.NewRouter`, so `NewRouter` receives `uni` too. Open `internal/server/router.go`, change three places, save:

@@diff step49/internal/server/router.go step50/internal/server/router.go@@

**Code that may look unfamiliar:**

- `uni *ut.UniversalTranslator,`: a new parameter of `NewRouter`, written after `logger`. The parameter order matters: the tests and `wire_gen.go` call it in the same order.
- `middleware.ErrorHandler(uni)`: in `r.Use`, only this line changes. The comment on its right shifts too, because `gofmt` lines it up.

## Step 50: wire.go

`validation.Setup` is registered as a provider. Open `internal/di/wire.go`, add two lines, save:

@@diff step49/internal/di/wire.go step50/internal/di/wire.go@@

**Code that may look unfamiliar:**

- `validation.Setup,`: no parentheses, because we give the function to Wire, we don't call it. Wire sees that `Setup` produces a `*ut.UniversalTranslator`, and `NewRouter` needs one.
- Remember: the order inside `wire.Build(...)` doesn't matter. Wire works out the order by itself.

## Step 50: go mod tidy, wire, go build

Every command on this slide runs in **Terminal 2**, in the `toko` folder.

1. Tidy `go.mod`:

```bash
go mod tidy
```

**Expected result:** no output. In `go.mod`, these two lines move from the `// indirect` list to the main list, because `validation.go` now imports them directly:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

2. Regenerate `wire_gen.go` (Remember: the `wire` command was installed in step 44):

```bash
wire ./internal/di
```

**Expected result** (`...` is the project folder on your computer):

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

In the new `wire_gen.go`, `Setup` is called before the router is built. If `Setup` fails, the server doesn't start at all:

@@code step50/internal/di/wire_gen.go 26-29@@

**Code that may look unfamiliar:**

- `universalTranslator, err := validation.Setup()`: Wire picks the variable name from the type's name. It is then given to `server.NewRouter(...)` below.

3. Make sure everything compiles:

```bash
go build ./...
```

**Expected result:** no output.

**If your result is different:** if `go build` shows this error, you forgot to run `wire ./internal/di` (number 2). The old `wire_gen.go` still calls `NewRouter` without `uni`:

```text
# toko/internal/di
internal/di/wire_gen.go:55:108: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
```

If you see `command not found`, install it first with `go install github.com/google/wire/cmd/wire@v0.7.0` as in step 44.

## Step 50: the tests follow

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened to `...`):

```text
# toko/internal/middleware_test [toko/internal/middleware.test]
internal/middleware/errors_test.go:44:10: not enough arguments in call to middleware.ErrorHandler
	have ()
	want (*ut.UniversalTranslator)
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:63:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
...
FAIL	toko/internal/middleware [build failed]
...
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
FAIL
```

`not enough arguments` means "arguments are missing". The `have` line (what was given) and the `want` line (what is asked for) only differ in `*ut.UniversalTranslator`: both tests don't pass `uni` yet. We fix this on the next three slides.

## Step 50: errors_test.go

Open `internal/middleware/errors_test.go`, change three places, save:

@@diff step49/internal/middleware/errors_test.go step50/internal/middleware/errors_test.go@@

**Code that may look unfamiliar:**

- `uni, err := validation.Setup()`: the test prepares the translators the same way as the app.
- `if err != nil { t.Fatal(err) }`: Remember: if `Setup` fails, stop the test right away.
- `middleware.ErrorHandler(uni)`: `uni` is given to the middleware.

## Step 50: router_test.go (1/3)

Open `internal/server/router_test.go`. The first three places, in the `import` section and the `newTestRouter` function:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=1-3@@

**Code that may look unfamiliar:**

- `uni, err := validation.Setup()`: the same as in `errors_test.go`.
- `server.NewRouter(cfg, logger, uni, ...)`: `uni` goes in third position, matching the new parameter order in `router.go`.

## Step 50: router_test.go (2/3)

The fourth place, in the `TestProductRoutes` table. The translation package's sentences differ a little from ours (for example `Name is a required field`, not `name is required`), so the four validation rows are updated:

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=4@@

Notice the capital letters: `Name`, `Limit`, `Email`. We discuss them at the end of this step.

**Code that may look unfamiliar:**

- Only the `want` column (the expected body) changes. The method, path, body, and status stay the same.

## Step 50: router_test.go (3/3)

The fifth place: a new test `TestValidationLanguage`, written at the **end of the file**, after `TestUpload`. The same body is sent with different `Accept-Language` headers. Save after this.

@@diff step49/internal/server/router_test.go step50/internal/server/router_test.go n=1 hunks=5@@

**Code that may look unfamiliar:**

- `en := ...` and `id := ...`: the expected body for each language, stored in variables so they aren't written again and again.
- The third table row imitates a browser's header. The fourth row (`ja`) uses an unsupported language, so the result must be English.
- `t.Run(tt.lang, ...)`: the subtest's name is the header value, so a failing case shows its language right away.
- `req.Header.Set("Accept-Language", tt.lang)`: the only thing that differs between cases: the language header.
- `http.StatusBadRequest`: the number 400.

## Step 50: run the tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	0.006s
...
ok  	toko/internal/server	1.461s
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
```

Then look at the new language test:

```bash
go test -v -run TestValidationLanguage ./internal/server/
```

**Expected result:**

```text
=== RUN   TestValidationLanguage
=== RUN   TestValidationLanguage/en
=== RUN   TestValidationLanguage/id
=== RUN   TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8
=== RUN   TestValidationLanguage/ja
--- PASS: TestValidationLanguage (0.21s)
    --- PASS: TestValidationLanguage/en (0.05s)
    --- PASS: TestValidationLanguage/id (0.05s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.05s)
    --- PASS: TestValidationLanguage/ja (0.05s)
PASS
ok  	toko/internal/server	0.212s
```

All four languages pass: `en` and `ja` are answered in English, `id` and the browser header in Indonesian.

## Step 50: run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 49, ending with the line `level=INFO msg=listening addr=:8080`.

## Step 50: try it from Terminal 2 (1/2)

Every request on this slide sends the same body to `POST /auth/register`. Only the `Accept-Language` header differs.

1. Without an `Accept-Language` header:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

2. Indonesian:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

3. A header like the one a browser sends:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id-ID,id;q=0.9,en;q=0.8' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

## Step 50: try it from Terminal 2 (2/2)

4. French first, then Indonesian (the example in the `Translator` animation):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: fr-FR,id;q=0.8' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

5. Japanese, which isn't supported:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: ja' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

6. A wrong `limit`, in Indonesian:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' 'localhost:8080/products?limit=0'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"Limit harus 1 atau lebih besar"},"message":"input is not valid"}} [400]
```

In short: no header and `ja` are answered in English (fallback), the rest in Indonesian. The `code` and `message` outside `fields` stay English: only the per-field messages, the ones shown to users, are translated.

**If your result is different:** if the answer is still `password must be at least 8 characters` (step 49's sentence), the running server is still the old version. Stop it with Ctrl+C in Terminal 1, then run `go run ./cmd/api` again.

## Step 50: compared with step 49

| | Step 49 (our own `message`) | Step 50 (translation package) |
| --- | --- | --- |
| Languages | English only | English and Indonesian, picked per request |
| Rules with a sentence | 5, written by hand | every built-in rule (more than 100) |
| `min` on text and numbers | checked ourselves with `fe.Kind()` | handled by the package: `... 8 characters in length` and `... must be 1 or greater` |
| Code we write | the `message` function, 23 lines | `Setup` and `Translator`, without a single sentence |

Does that make step 49's way useless? No. The idea is still used, in other places:

- **Custom rules** (`RegisterValidation`) aren't known to the translation package. Their sentences are registered with the translator ourselves using `RegisterTranslation`. The same way is used to replace a built-in sentence that doesn't fit.
- **A small API with one language** and few rules is fine with a `switch` like step 49.

The full explanation, including `RegisterTranslation`, is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

## Step 50: but something is still missing

**Try it yourself** in Terminal 2. Look again at the Indonesian answer from number 2:

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

Then two requests with two-word field names. First, a wrong `after_id`:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"afterid":"AfterID must be 0 or greater"},"message":"input is not valid"}} [400]
```

Second, a refresh without `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"refreshtoken":"RefreshToken is a required field"},"message":"input is not valid"}} [400]
```

- `panjang minimal Password adalah 8 karakter`: the Go name `Password` (capitalized) appears in the middle of the sentence, while the client sent `password`.
- The cause: `{0}` in the translated sentence is filled with `fe.Field()`, and the validator only knows the Go field name.
- The key is a guess by `strings.ToLower`. That guess only works for one-word names. The client sends `after_id` and `refresh_token`, but the keys become `afterid` and `refreshtoken`. The frontend can't match them to the right input.

In step 51, the validator is told the names the client uses: the names from the `json` and `form` tags.

**Now our API can** answer validation errors in English or Indonesian, following the `Accept-Language` header.

## Step 51: field names from the json tag

In this step you will make the validator use the field names the client knows (`password`, `after_id`), not the Go names (`Password`, `AfterID`).

**What it is for:** the keys in `fields` and the names inside the sentences always match the names in the JSON or query string, including two-word names like `after_id`. The frontend can put each message right under the right input.

**Problem:** in step 50, the sentences use Go names (`panjang minimal Password ...`), and the keys are guesses by `strings.ToLower` (`afterid`, `refreshtoken`).

| New term | Meaning |
| --- | --- |
| `RegisterTagNameFunc(fn)` | tells the validator how to find a field's "name". `fn` is called once for every struct field |
| `reflect.StructField` | the description of one struct field: its Go name, its type, and its tags |
| `f.Tag.Get("json")` | the value of that field's `json` tag, for example `"name"` or `"limit,default=10"` |

Once that function is installed, `fe.Field()` holds the name from the tag, and `{0}` in every translated sentence uses it too.

## Step 51: the idea

| Go field | Tag | `fe.Field()` in step 50 | `fe.Field()` in step 51 |
| --- | --- | --- | --- |
| `Password` | `json:"password"` | `Password` | `password` |
| `Limit` | `form:"limit,default=10"` | `Limit` | `limit` |
| `AfterID` | `form:"after_id"` | `AfterID` | `after_id` |
| `RefreshToken` | `json:"refresh_token"` | `RefreshToken` | `refresh_token` |

1. `Setup` installs the `fieldName` function in the validator, before the first request.
2. The first time a struct is validated, the validator calls `fieldName` for every field, then stores the results.
3. `fe.Field()` holds that name, so `fieldErrors` doesn't need `strings.ToLower` any more.

The order matters: the validator caches field names per struct. If `RegisterTagNameFunc` is called after a struct has already been validated, that struct keeps using Go names. That is why this function is installed in `Setup`, which Wire calls before the router is built.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Change `internal/validation/validation.go` (two slides) and `internal/middleware/errors.go` (one slide). Save.
3. Terminal 2: `go test ./...` (the old tests fail because of capital letters), then update `internal/server/router_test.go`.
4. Create a new test file `internal/validation/validation_test.go`, then run the tests again.
5. Run the server and try it with curl.

No `wire` this time: no provider changes.

## Step 51: the fieldName function (1/2)

Open `internal/validation/validation.go`. The first two places: import `reflect`, and one new line at the start of `Setup`, before the translated sentences are registered.

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=1-2@@

**Code that may look unfamiliar:**

- `"reflect"`: needed for the `reflect.StructField` type on the next slide.
- `v.RegisterTagNameFunc(fieldName)`: install the `fieldName` function (no parentheses, because the function is handed over, not called now). The validator calls it later.
- The comment is numbered `0.` because it must run before the existing steps 1 and 2.

## Step 51: the fieldName function (2/2)

The third place: the `fieldName` function, added below `Setup` (before `Translator`). Save after this.

@@diff step50/internal/validation/validation.go step51/internal/validation/validation.go hunks=3@@

**Code that may look unfamiliar:**

- `func fieldName(f reflect.StructField) string`: takes the description of one field, returns the name the client uses.
- `for _, key := range []string{"json", "form"}`: try the `json` tag first (JSON body), then `form` (query string). `[]string{...}` is a slice of texts filled right away.
- `strings.SplitN(f.Tag.Get(key), ",", 2)[0]`: take the part before the comma. `"limit,default=10"` becomes `"limit"`.
- `if name == "-"` then `return ""`: `json:"-"` means the field is never sent. Empty text makes the validator use the Go name.
- `if name != ""` then `return name`: a tag was found, use its name.
- `return ""` on the last line: a field without a tag, use the Go name.

Examples from our project:

| Struct | Go field | Tag | `fieldName` result |
| --- | --- | --- | --- |
| `ProductInput` | `Price` | `json:"price"` | `price` |
| `ListQuery` | `AfterID` | `form:"after_id"` | `after_id` |
| `RefreshInput` | `RefreshToken` | `json:"refresh_token"` | `refresh_token` |
| `User` | `PasswordHash` | `json:"-"` | `""`, so the Go name `PasswordHash` |

## Step 51: fieldErrors without guessing

Open `internal/middleware/errors.go`, change two places, save:

@@diff step50/internal/middleware/errors.go step51/internal/middleware/errors.go n=1@@

**Code that may look unfamiliar:**

- `"strings"` is deleted: `strings.ToLower` was its only user in this file. If it isn't deleted, Go refuses to compile with `"strings" imported and not used`.
- `fields[fe.Field()] = ...`: `fe.Field()` already holds `password`, so it is used directly as the key.
- The example in the comment changes too: `name is a required field`, lowercase.

## Step 51: the old tests fail

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (shortened: the `?` lines, and six other cases failing the same way, are replaced with `...`):

```text
...
ok  	toko/internal/middleware	0.008s
...
--- FAIL: TestProductRoutes (0.90s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
...
--- FAIL: TestValidationLanguage (0.22s)
...
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
...
FAIL
FAIL	toko/internal/server	1.541s
ok  	toko/internal/service	(cached)
?   	toko/internal/validation	[no test files]
FAIL
```

Eight cases fail, all only because of capital letters: `body` already has `name`, `password` (lowercase), `want` still has `Name`, `Password`. That is exactly the change we want.

## Step 51: updating the tests

Open `internal/server/router_test.go`. Two places: four table rows in `TestProductRoutes`, and two bodies at the start of `TestValidationLanguage`. Delete the red lines, write the green lines, save:

@@diff step50/internal/server/router_test.go step51/internal/server/router_test.go@@

**Code that may look unfamiliar:**

- Only the first letter of the field names inside the sentences changes: `Name` becomes `name`, `Limit` becomes `limit`, `Email` becomes `email`, `Password` becomes `password`.

## Step 51: a test for fieldName

`fieldName` is also tested directly, with a sample struct.

**Create a new file** `internal/validation/validation_test.go`, copy all of it, save:

@@code step51/internal/validation/validation_test.go@@

**Code that may look unfamiliar:**

- `package validation` (not `validation_test`): this test file is **inside** package `validation`, so it can call `fieldName`, whose first letter is lowercase.
- `type sample struct { ... }` inside the function: a struct that exists only in this test. The `MinPrice` field stands for a two-word field, like `after_id` and `refresh_token` in the project.
- `want := []string{"name", "limit", "min_price", "", ""}`: the expected results for the five fields, in order.
- `reflect.TypeOf(sample{})`: the type description of `sample`. `.Field(i)` takes field number `i`, exactly what the validator gives to `fieldName`.
- `for i, w := range want`: `i` = the position (0, 1, 2, ...), `w` = the expected value.

## Step 51: run the tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.448s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	0.004s
```

The `validation` package is now `ok`, not `[no test files]`. Look at its test:

```bash
go test -v ./internal/validation/
```

**Expected result:**

```text
=== RUN   TestFieldName
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.004s
```

## Step 51: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 49, ending with the line `level=INFO msg=listening addr=:8080`.

**Terminal 2**, in order:

1. Register without a language header:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}} [400]
```

2. Register in Indonesian:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}} [400]
```

Notice `panjang minimal password` (lowercase), no longer `Password`.

## Step 51: try two-word names

3. A wrong `after_id`:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"after_id":"after_id must be 0 or greater"},"message":"input is not valid"}} [400]
```

4. A refresh without `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"refresh_token":"refresh_token is a required field"},"message":"input is not valid"}} [400]
```

5. A wrong `limit`, in Indonesian:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' 'localhost:8080/products?limit=0'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":{"limit":"limit harus 1 atau lebih besar"},"message":"input is not valid"}} [400]
```

Now the keys and the names inside the sentences always match what the client sent: `password`, `after_id`, `refresh_token`. In step 50, numbers 3 and 4 were still `afterid` and `refreshtoken`.

**If your result is different:** if the key is still `afterid`, the running server is still the old version. Restart the server in Terminal 1 (Ctrl+C, then `go run ./cmd/api`).

## Step 51: the journey of one error message

The `password` field from the body `{"email":"budi","password":"123"}`, step by step:

| Step | Value of `fields.password` | What changed |
| --- | --- | --- |
| 48 | `min=8` | a rule code |
| 49 | `password must be at least 8 characters` | our own sentence, English only |
| 50 | `panjang minimal Password adalah 8 karakter` (`id`) | translation package, two languages, but the Go name |
| 51 | `panjang minimal password adalah 8 karakter` (`id`), `password must be at least 8 characters in length` (`en`) | the name from the `json` tag |

```anim
{
  "title": "fields.password from step 48 to step 51",
  "layout": "flow",
  "nodes": [
    {"id": "s30", "label": "step 48", "sub": "`min=8`"},
    {"id": "s31", "label": "step 49", "sub": "own sentence"},
    {"id": "s32", "label": "step 50", "sub": "two languages, Go name"},
    {"id": "s33", "label": "step 51", "sub": "name from json tag"}
  ],
  "edges": [
    {"from": "s30", "to": "s31"},
    {"from": "s31", "to": "s32"},
    {"from": "s32", "to": "s33"}
  ],
  "steps": [
    {"nodes": ["s30"], "text": "Step 48: it holds a rule code, `min=8`."},
    {"nodes": ["s31"], "edges": ["s30>s31"], "token": {"edge": "s30>s31", "label": "password"}, "text": "Step 49: our own sentence, English only: `password must be at least 8 characters`."},
    {"nodes": ["s32"], "edges": ["s31>s32"], "token": {"edge": "s31>s32", "label": "password"}, "text": "Step 50: the translation package, two languages, but the Go name: `panjang minimal Password adalah 8 karakter`."},
    {"nodes": ["s33"], "edges": ["s32>s33"], "token": {"edge": "s32>s33", "label": "password"}, "text": "Step 51: the name from the `json` tag: `password must be at least 8 characters in length` (`en`)."}
  ]
}
```

Not covered yet: custom rules and aliases (`RegisterAlias`) need their own translated sentences through `RegisterTranslation`. How to do it is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

## Step 51: but something is still missing

**First shortcoming: nested input.** Just read this, no need to try it. Our project doesn't have one yet, but an online shop usually has orders holding many items. As an experiment, we wrote a temporary test with an order struct: the `items` field holds a list of items, each item has `product_id` (required) and `qty` (at least 1). The body sent has **three** mistakes: the first item's `qty` is 0, the third item has no `product_id`, and the third item's `qty` is -1:

```text
{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}
```

The answer with step 51's code:

```text
{"error":{"code":"validation_failed","fields":{"product_id":"product_id is a required field","qty":"qty must be 1 or greater"},"message":"input is not valid"}}
```

Only **two** keys. `fields` is a map, so the two `qty` mistakes overwrite each other. The item number is lost too: the frontend can't tell which item is wrong. (We use the same order struct for real in step 52's test.)

**Second shortcoming: the sentence changes per language.** Look again at numbers 1 and 2 on the "run and try it" slide. The same `password` field:

| `Accept-Language` | Value of `fields.password` |
| --- | --- |
| (not sent, so `en`) | `password must be at least 8 characters in length` |
| `id` | `panjang minimal password adalah 8 karakter` |

An app that wants to know **which rule** failed (for example to mark an input "too short, at least 8") has to read the sentence, and the sentence differs in every language.

In step 52, every mistake becomes one object: the full field path, the rule name, the rule's value, and the sentence.

**Now our API can** answer validation errors with sentences in the client's language, using the same field names as the JSON.

## Step 52: every field mistake becomes an object

In this step you will change `fields` from a map `{"password": "sentence"}` into a list of objects. Every object holds the full field path, the name of the rule that failed, the rule's value, and the sentence.

**What it is for:** client programs can read `rule` and `param` (the same in every language) without reading the sentence. People still read `message`. Nested input like `items[2].qty` doesn't overwrite each other either.

**Problem:** in step 51, three mistakes in an order became two keys (`qty` overwrote each other, the item number was lost), and the only description of the rule was a sentence that changes per language.

| New term | Meaning |
| --- | --- |
| `fe.Namespace()` | the full path of the failed field, starting with the struct name, for example `AuthInput.password` or `orderInput.items[2].qty` |
| `strings.Cut(s, ".")` | cut `s` at the first dot. The result is the part before, the part after, and `true` if the dot was found |
| JSON array (`[...]`) | an ordered list. Unlike an object `{...}`, its items may have the same field names |
| `omitempty` | a JSON tag: an empty field is not sent |

## Step 52: the idea

The register body `{"email":"budi","password":"123"}`, field `password`:

| | Step 51 | Step 52 |
| --- | --- | --- |
| Shape of `fields` | object: `{"password":"..."}` | list: `[{"field":"password",...}]` |
| Field | the object key | `"field":"password"` |
| Rule | none | `"rule":"min"`, `"param":"8"` |
| Sentence | the key's value | `"message":"panjang minimal password adalah 8 karakter"` |

For an order with three mistakes, `field` holds the full path: `items[0].qty`, `items[2].product_id`, `items[2].qty`. Three mistakes, three objects.

The frontend now has two choices: show `message` as it is, or build its own sentence from `rule` and `param`.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Change `internal/middleware/errors.go` (two slides). Save.
3. Terminal 2: `go test ./...` (the old tests fail because the answer's shape changes), then update `internal/server/router_test.go` and `internal/middleware/errors_test.go`.
4. Run the tests again, then run the server and try it with curl.

## Step 52: errors.go (1/2)

Open `internal/middleware/errors.go`. The first place: import `strings` again, for `strings.Cut`.

@@diff step51/internal/middleware/errors.go step52/internal/middleware/errors.go hunks=1@@

**Code that may look unfamiliar:**

- `"strings"`: in step 51 this import was deleted because it was no longer used. Now `fieldPath` uses it again (next slide).

## Step 52: errors.go (2/2)

The second place, at the bottom of the file: the old `fieldErrors` function is replaced. Write all green lines in the After box (to the end of the file) in its place. Save after this.

@@diff step51/internal/middleware/errors.go step52/internal/middleware/errors.go hunks=2@@

**Code that may look unfamiliar:**

- `type fieldError struct { ... }`: a new struct for one mistake. Its name starts with a lowercase letter, because it is only used in this package.
- `` `json:"param,omitempty"` ``: rules without a value, like `required` and `email`, don't send `"param":""`.
- `[]fieldError`: `fieldErrors` now returns a slice, no longer a `gin.H`. In JSON it becomes an array.
- `make([]fieldError, 0, len(ve))`: an empty slice with room for `len(ve)` mistakes. If it stays empty, its JSON is `[]`, not `null`.
- `fields = append(fields, fieldError{...})`: add one object to the end of the slice.
- `_, path, ok := strings.Cut(fe.Namespace(), ".")`: cut at the first dot. The part before the dot (the struct name) is thrown away with `_`.

## Step 52: reading fieldErrors and fieldPath

What goes into every object in `fieldErrors`:

| Field | Filled from | Example for `password` |
| --- | --- | --- |
| `Field` | `fieldPath(fe)` | `password` |
| `Rule` | `fe.Tag()`, the rule name (step 49) | `min` |
| `Param` | `fe.Param()`, the rule's value (step 49) | `8` |
| `Message` | `fe.Translate(trans)`, the sentence in the client's language (step 50) | `panjang minimal password adalah 8 karakter` |

The objects come in the same order as the validator's mistakes, which is the order of the fields in the struct.

`fe.Namespace()` always starts with the Go struct name, which the client doesn't know. `fieldPath` removes that part:

| `fe.Namespace()` | `fieldPath` result |
| --- | --- |
| `AuthInput.password` | `password` |
| `ListQuery.after_id` | `after_id` |
| `orderInput.items[2].qty` | `items[2].qty` |

The names in the path use the names from the tags (step 51), including the `items` part. If there is no dot at all (`ok` is `false`), `fe.Field()` is used as a fallback.

## Step 52: the old tests fail

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (shortened: the `?` lines, and other cases failing the same way, are replaced with `...`):

```text
...
ok  	toko/internal/middleware	0.010s
...
--- FAIL: TestProductRoutes (0.89s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
...
FAIL
FAIL	toko/internal/server	1.473s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
FAIL
```

`body` now holds an array `[{"field":"name",...}]`, `want` still holds an object `{"name":...}`. Eight cases fail the same way: four in `TestProductRoutes`, four in `TestValidationLanguage`.

## Step 52: updating router_test.go

Open `internal/server/router_test.go`. Two places, as in step 51: four table rows in `TestProductRoutes`, and two bodies at the start of `TestValidationLanguage`. Delete the red lines, write the green lines, save:

@@diff step51/internal/server/router_test.go step52/internal/server/router_test.go@@

**Code that may look unfamiliar:**

- Only the contents of `fields` change: from an object `{"name":"..."}` to an array `[{"field":"name","rule":"required","message":"..."}]`.
- `email` has no `param`, because the `email` rule has no value. `password` has `"param":"8"`.

## Step 52: testing nested input (1/2)

The project has no orders yet, so the full path is tested with a sample struct. Open `internal/middleware/errors_test.go`. The first place: import `strings`.

@@diff step51/internal/middleware/errors_test.go step52/internal/middleware/errors_test.go hunks=1@@

**Code that may look unfamiliar:**

- `"strings"`: for `strings.NewReader` in the new test (next slide).

## Step 52: testing nested input (2/2)

The second place: two sample structs and a new test `TestNestedFieldPath`, written at the **end of the file**, after `TestErrorHandler`. Save after this.

@@diff step51/internal/middleware/errors_test.go step52/internal/middleware/errors_test.go hunks=2@@

**Code that may look unfamiliar:**

- `orderItem`: one item. `product_id` is required, `qty` at least 1.
- `binding:"required,dive"`: `required` means the list must be there. `dive` means the validator also goes into **every** item and checks the rules inside. Without `dive`, the items in the list aren't checked at all.
- `r.POST("/orders", ...)`: a small route that exists only in this test. It does the same as our handlers: `ShouldBindJSON`, then `c.Error(err)` on failure.
- `uni, err := validation.Setup()`: prepares the translators like the real app (step 50). `t.Fatal(err)` stops the test if it fails.
- `middleware.ErrorHandler(uni)`: the real middleware, so what is tested is the real `fieldErrors` and `fieldPath` code.
- `` body := `{...}` ``: text between backticks is taken as is, so quotes `"` inside need no `\`.
- `strings.NewReader(body)`: turns text into a request body. `httptest.NewRequest` builds a fake request, `r.ServeHTTP(w, ...)` runs it without a real server, and `w` stores the answer (step 47).
- `want := ... + ... + ...`: the expected body is written line by line and joined with `+`, so its three objects are easy to read.

Three mistakes become three objects, and every object carries its item number: `items[0]`, `items[2]`, `items[2]`.

## Step 52: run the tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	0.006s
...
ok  	toko/internal/server	1.455s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

Then just the nested input test:

```bash
go test -v -run TestNestedFieldPath ./internal/middleware/
```

**Expected result:**

```text
=== RUN   TestNestedFieldPath
--- PASS: TestNestedFieldPath (0.00s)
PASS
ok  	toko/internal/middleware	0.005s
```

## Step 52: when something breaks

**Try it yourself:** make `fieldPath` go back to short names, then watch the test catch it.

1. Open `internal/middleware/errors.go` and find the `fieldPath` function. Right below the line `func fieldPath(fe validator.FieldError) string {`, insert one line:

```text
	return fe.Field()
```

Now the function returns `fe.Field()` right away, and the lines below it never run. Save.

2. **Terminal 2:**

```bash
go test ./internal/middleware/
```

**Expected result:**

```text
--- FAIL: TestNestedFieldPath (0.00s)
    errors_test.go:104: body = {"error":{"code":"validation_failed","fields":[{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"product_id","rule":"required","message":"product_id is a required field"},{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
        want   {"error":{"code":"validation_failed","fields":[{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
FAIL
FAIL	toko/internal/middleware	0.006s
FAIL
```

Thanks to the list, all three mistakes are still there. But two of them are both called `qty`, and the item numbers are lost. The test catches it right away.

3. Delete the inserted line again, save, then run `go test ./internal/middleware/` once more.

**Expected result** (the time may differ, or it says `(cached)`):

```text
ok  	toko/internal/middleware	0.007s
```

## Step 52: run and try it (1/2)

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 49, ending with the line `level=INFO msg=listening addr=:8080`.

**Terminal 2**, in order:

1. Register without a language header:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}} [400]
```

2. Remember: adding a product needs an admin token, and tokens are valid for 15 minutes. Log in again as budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (token shortened, your value will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"IQZC2GPNFPHTVUE5JVOV5CMZNW","token_type":"Bearer","expires_in":900} [200]
```

Copy your own `access_token` value (without the quotes), then:

```bash
export TOKEN=eyJhbGciOi...
```

Replace `eyJhbGciOi...` with your token.

3. A product with no name and a negative price, as admin:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"","price":-5}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}} [400]
```

4. A wrong `after_id`:

```bash
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?after_id=-1'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"after_id","rule":"min","param":"0","message":"after_id must be 0 or greater"}],"message":"input is not valid"}} [400]
```

5. A refresh without `refresh_token`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/refresh \
  -H 'Content-Type: application/json' \
  -d '{}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"refresh_token","rule":"required","message":"refresh_token is a required field"}],"message":"input is not valid"}} [400]
```

## Step 52: run and try it (2/2)

6. The same register with `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}} [400]
```

One long line is hard to read. The same content, laid out line by line (we used `python3 -m json.tool`, a program that formats JSON; you don't have to try it):

```text
{
    "error": {
        "code": "validation_failed",
        "fields": [
            {
                "field": "email",
                "rule": "email",
                "message": "email harus berupa alamat email yang valid"
            },
            {
                "field": "password",
                "rule": "min",
                "param": "8",
                "message": "panjang minimal password adalah 8 karakter"
            }
        ],
        "message": "input is not valid"
    }
}
```

Compare with number 1: `field`, `rule`, and `param` are exactly the same. Only `message` follows the language.

## Step 52: but something is still missing

The per-field messages now follow the client's language. What about the other messages? **Try it yourself** in Terminal 2: four more requests, all with `Accept-Language: id` (we already saw register with `id` in number 6).

1. Log in with a wrong password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
```

**Expected result:**

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
```

2. A product that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/999
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"product not found"}} [404]
```

3. Add a product without a token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

4. An address that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/nope
```

**Expected result:**

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

## Step 52: but something is still missing (continued)

- In number 6 (the "run and try it (2/2)" slide), `fields` is in Indonesian, but the `message` next to it is `input is not valid`. One answer, two languages.
- Every other message (`wrong email or password`, `product not found`, ...) stays English. Yet these are the messages users see most often.

Now look at the response **headers** for `GET /products/999`. `-D -` prints the response headers to the screen, and `-o /dev/null` throws the body away:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/999
```

**Expected result** (`Date`, `X-Request-Id`, and `X-Ratelimit-Remaining` will be different):

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 47
X-Request-Id: 6e60debd467b213d
Date: Wed, 30 Dec 2026 07:39:16 GMT
Content-Length: 60
```

`X-Cache: HIT` because id 999 was just looked up (the "does not exist" marker from step 19). No header tells the client which language this answer uses.

In step 53, **every** error message follows the client's language, and the response states its language in the `Content-Language` header.

**Now our API can** send validation mistakes that programs (`rule`, `param`) and people (`message`) can read, with full paths for nested input.

## Step 53: every error message follows the client's language

In this step you will make **every** error message (not only validation messages) answer in the client's language, then state the language in the `Content-Language` header.

**What it is for:** a user of an Indonesian-language app reads `email atau password salah`, not `wrong email or password`. One answer uses only one language, and the client knows which one.

**Problem:** in step 52, with `Accept-Language: id`, only the contents of `fields` are in Indonesian. The `message` next to them, and every other message (`product not found`, `login required`, ...), stay English. The response doesn't name its language either.

| New term | Meaning |
| --- | --- |
| `Content-Language` | a response header: the language of this answer's content, for example `id` |
| `Vary: Accept-Language` | a response header for caches along the way (proxies, CDNs): "answers for this URL differ, depending on the `Accept-Language` header". Without it, a cache could send an Indonesian answer to a client that asked for English |
| `trans.Add(key, text, false)` | registers one sentence with a translator. `false` means don't overwrite a sentence that already exists |
| `trans.T(key, params...)` | takes the sentence for `key`, then fills `{0}`, `{1}` with `params`. Fails if `key` was never registered |

## Step 53: the idea

The English sentences already in the code (`"product not found"`) stay where they are. Each sentence is also the **key** to look up its translation.

| No | What happens | The code |
| --- | --- | --- |
| 1 | when the server starts, the Indonesian translation table is registered with the `id` translator | `transID.Add(en, id, false)` in `Setup` |
| 2 | a handler or service makes an error as usual, with an English sentence | `apperror.New(..., "wrong email or password", nil)` |
| 3 | `ErrorHandler` picks the translator from `Accept-Language`, **once** for every kind of error | `validation.Translator(...)` |
| 4 | the sentence is translated before it is sent. If there is no translation, the English sentence is used | `validation.Message(trans, message)` |
| 5 | the response gets the `Content-Language` and `Vary` headers | `c.Header(...)` |

English needs no table: the sentences in the code are already English.

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Change `internal/apperror/apperror.go` (add the `Params` field).
3. Change `internal/service/upload.go` (three messages use `Params`).
4. Create a new file `internal/validation/messages.go` (3 parts).
5. Change `internal/validation/validation.go` and `internal/middleware/errors.go`.
6. Terminal 2: `go test ./...` (one old test fails), then update `internal/server/router_test.go` and add a new test to `internal/middleware/errors_test.go`.
7. Run the tests again, then run the server and try it with curl.

## Step 53: sentences with placeholders

Some messages have a part that changes, for example a file name: `virus.png: only PNG and JPEG images are allowed`. A sentence like that can't be a table key, because the file name is always different. So the changing part is replaced with `{0}`, and its value is stored separately in a new field, `Params`.

Open `internal/apperror/apperror.go`. Change the `AppError` struct, then save:

@@diff step52/internal/apperror/apperror.go step53/internal/apperror/apperror.go@@

**Code that may look unfamiliar:**

- `Params []string`: a new field, holding a list of texts. It doesn't need to be filled for messages without placeholders. The `New` function doesn't change.
- `Message` is now a **template**: an English sentence with empty slots `{0}`, `{1}`.
- `Params` holds the values, in order: `Params[0]` for `{0}`, `Params[1]` for `{1}`.
- The other lines in the struct only shift their spacing so the comments line up (done by `gofmt`). Their content doesn't change.

## Step 53: uploads use Params (1/2)

Open `internal/service/upload.go`. Three messages in this file used to be built with `fmt.Sprintf`. After the change, `fmt` is no longer used, and `strconv` is needed. Two places in the `import` section:

@@diff step52/internal/service/upload.go step53/internal/service/upload.go n=1 hunks=1-2@@

**Code that may look unfamiliar:**

- Delete `"fmt"`. If it stays, Go refuses: `"fmt" imported and not used`.
- `"strconv"`: Go's built-in package for turning numbers into text and back.

## Step 53: uploads use Params (2/2)

The next three places: one in the `Save` method, two in the `check` method. Delete the red lines, write the green lines, then save:

@@diff step52/internal/service/upload.go step53/internal/service/upload.go n=1 hunks=3-5@@

**Code that may look unfamiliar:**

- `err := apperror.New(...)`: the error is made first and stored in the variable `err`, so its `Params` can be filled before it is returned.
- `"{0}: each file must be at most {1} bytes"` with `Params` `[file name, limit]`.
- `err.Params = []string{...}`: fill the `Params` field with a list of texts.
- `strconv.Itoa(s.cfg.MaxFiles)`: turns an `int` into text, for example `5` into `"5"`. `Params` holds texts, so numbers must be turned into text first.
- `strconv.FormatInt(s.cfg.MaxFileSize, 10)`: the same, for an `int64` number. `10` means written in base 10 (ordinary numbers).

## Step 53: the translation table (1/3)

**Create a new file** `internal/validation/messages.go`. The keys are the English sentences from the code, the values are the Indonesian translations.

**Part 1 of 3:** the package, imports, and the start of the table.

@@code step53/internal/validation/messages.go 1-31@@

**Code that may look unfamiliar:**

- `var indonesian = map[string]string{ ... }`: a map filled right away. Each line is `"key": "value",`. The key is the English sentence, the value is the Indonesian sentence.
- Its name starts with a lowercase letter, so it can only be used inside package `validation`.
- The sentences are grouped by where they come from (the comments `// ErrorHandler`, `// handler`, ...), so they are easy to find when a new message is added.
- `ut "github.com/go-playground/universal-translator"`: the same package as in step 50, with the short name `ut`.

## Step 53: the translation table (2/3)

**Part 2 of 3** (paste below part 1): the rest of the table, the sentences from the services.

@@code step53/internal/validation/messages.go 32-42@@

**Code that may look unfamiliar:**

- The last three lines have placeholders. `{0}` and `{1}` may sit anywhere in the translated sentence.
- The key must be **exactly the same** as the sentence in the code, including `{0}` and `{1}`. One letter off, and the translation isn't found.
- The `}` on the last line closes the map.

This file lives in package `validation`, because its translator is the same one the validation messages use since step 50.

## Step 53: the Message function (3/3)

**Part 3 of 3** (paste below part 2, then save): the `Message` function.

@@code step53/internal/validation/messages.go 43-54@@

**Code that may look unfamiliar:**

| Line | Meaning |
| --- | --- |
| `params ...string` | a variadic parameter: can be given zero, one, or many texts. Inside the function, `params` is a `[]string` |
| `if s, err := trans.T(text, params...); err == nil` | look up the sentence for `text` in the translator, then fill `{0}`, `{1}`. `params...` passes every item of the slice one by one. For `id`, the sentence comes from the table |
| `err == nil` | a translation exists: use it right away |
| `for i, p := range params` | no translation (English, or a sentence someone forgot to add to the table): fill `{0}`, `{1}` in the original sentence ourselves. `i` is the position, `p` the value |
| `strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p)` | `i` = 0 gives `"{0}"`, then every `{0}` in `text` is replaced with the first value |

So `Message` never returns an empty sentence. At worst, the result is the English sentence.

## Step 53: the table is registered in Setup

Open `internal/validation/validation.go`. In the `Setup` function, right before `return uni, nil` at the end of the function, add step 3. Save:

@@diff step52/internal/validation/validation.go step53/internal/validation/validation.go@@

**Code that may look unfamiliar:**

- `for en, id := range indonesian`: repeat for every pair in the table. `en` holds the key (the English sentence), `id` holds its translation.
- `transID.Add(en, id, false)`: register one sentence with the `id` translator. `transID` was already made at the top of `Setup` since step 50.
- If `Add` fails (for example a key clashes with a sentence already registered), `Setup` fails and the server doesn't start. Better to find out at startup than when a user sees a wrong message.

## Step 53: ErrorHandler (1/2)

Open `internal/middleware/errors.go`. The first place, in the `ErrorHandler` function: the translator is now picked **at the start**, for every branch of the `switch`. Insert three new lines, and change the comment number `// 3.` to `// 4.`:

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=1@@

**Code that may look unfamiliar:**

- `validation.Translator(uni, c.GetHeader("Accept-Language"))`: the function from step 50, which picks the translator from the header. It used to be called only inside the validation branch.
- `trans.Locale()`: the language code of the chosen translator: `"id"`, or `"en"` for any other language.
- `c.Header("Content-Language", ...)`: tells the client the language of this answer.
- `c.Writer.Header().Add("Vary", ...)`: `Vary` is written with `Add`, not `c.Header`. `c.Header` **replaces** the old value, while the CORS middleware (step 27) may already have written `Vary: Origin`. `Add` adds a new line without deleting the old one.

## Step 53: ErrorHandler (2/2)

Two more places: the contents of the `switch` in `ErrorHandler`, and the `writeError` function below it. Delete the red lines, write the green lines, then save:

@@diff step52/internal/middleware/errors.go step53/internal/middleware/errors.go n=1 hunks=2-3@@

**Code that may look unfamiliar:**

- Every `writeError` now receives `trans` as its second argument.
- `appErr.Params...`: the items of the `Params` slice are passed one by one to the `params ...string` parameter of `writeError`.
- The line `trans := validation.Translator(...)` in the validation branch is deleted, because `trans` is already made at the start.
- `"message": validation.Message(trans, "input is not valid")`: `input is not valid` is translated too, so one validation answer uses one language.
- `func writeError(c *gin.Context, trans ut.Translator, ...)`: `ut.Translator` is the translator type. The `ut` import is already there since step 50.
- `writeError` translates `message` before writing the JSON. Its comment is updated too.

## Step 53: the old test fails

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (shortened, the `?` lines replaced with `...`):

```text
...
ok  	toko/internal/middleware	0.008s
...
--- FAIL: TestValidationLanguage (0.21s)
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
            want   {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.05s)
        router_test.go:260: body = ...
            want   ...
FAIL
FAIL	toko/internal/server	1.482s
ok  	toko/internal/service	0.801s
ok  	toko/internal/validation	0.004s
FAIL
```

The language test from step 50 catches the change right away: `body` now has `"message":"input tidak valid"`, `want` still has `"input is not valid"`. (The `body` and `want` lines of the second case are the same as the first, so they are shortened to `...`.) `service` isn't `(cached)` because code it uses (`apperror`, `upload.go`) changed.

**If your result is different:** if you see `undefined: ...` or `imported and not used`, a part was skipped. Compare again with the previous slides; the file name and line number are in the error message.

## Step 53: updating router_test.go

Open `internal/server/router_test.go`, function `TestValidationLanguage`. Three places: the expected `id` body, the table of cases (a new `resp` column), and a header check at the end. Save after this:

@@diff step52/internal/server/router_test.go step53/internal/server/router_test.go n=1@@

**Code that may look unfamiliar:**

- `resp string`: a new table column, holding the expected `Content-Language` header. Every table row now has three values, for example `{"ja", en, "en"}`.
- `w.Header().Get("Content-Language")`: take the `Content-Language` header from the recorded answer.
- `%q`: writes the text with quotes, so empty text shows up as `""`.

## Step 53: testing messages with placeholders

Open `internal/middleware/errors_test.go`. Write the new test `TestErrorLanguage` at the **end of the file**, after `TestNestedFieldPath`. The `apperror` import is already in this file. Save:

@@diff step52/internal/middleware/errors_test.go step53/internal/middleware/errors_test.go@@

**Code that may look unfamiliar:**

- `r.GET("/", ...)`: a small route that exists only in the test. It makes an `AppError` with the template `{0}: only PNG ...` and the value `virus.exe`, exactly like `UploadService`.
- `lang, want, contentLang string`: three columns of the same type may be written on one line.
- `req.Header.Set("Accept-Language", tt.lang)`: adds a header to the fake request before it runs.
- The `ja` row makes sure an unsupported language falls back to English, with `Content-Language: en`.
- Besides the body, the test checks the `Content-Language` header. If someone ever deletes the `c.Header("Content-Language", ...)` line, this test fails.

## Step 53: run the tests

**Terminal 2:**

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	0.009s
...
ok  	toko/internal/server	1.465s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

Then the new test:

```bash
go test -v -run TestErrorLanguage ./internal/middleware/
```

**Expected result:**

```text
=== RUN   TestErrorLanguage
=== RUN   TestErrorLanguage/en
=== RUN   TestErrorLanguage/id
=== RUN   TestErrorLanguage/ja
--- PASS: TestErrorLanguage (0.00s)
    --- PASS: TestErrorLanguage/en (0.00s)
    --- PASS: TestErrorLanguage/id (0.00s)
    --- PASS: TestErrorLanguage/ja (0.00s)
PASS
ok  	toko/internal/middleware	0.006s
```

**If your result is different:** if `TestErrorLanguage/id` fails like this, the `transID.Add` loop in `Setup` (`validation.go`) hasn't been written, so the table was never registered:

```text
--- FAIL: TestErrorLanguage (0.00s)
    --- FAIL: TestErrorLanguage/id (0.00s)
        errors_test.go:138: body = {"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}
            want   {"error":{"code":"unsupported_type","message":"virus.exe: hanya gambar PNG dan JPEG yang boleh"}}
FAIL
FAIL	toko/internal/middleware	0.011s
```

## Step 53: run and try it

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the same as step 49, ending with the line `level=INFO msg=listening addr=:8080`.

**Terminal 2:** the five requests from step 52, plus `GET /products/abc`, all with `Accept-Language: id`.

1. Register with wrong input:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/register \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}} [400]
```

2. Log in with a wrong password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}'
```

**Expected result:**

```text
{"error":{"code":"invalid_login","message":"email atau password salah"}} [401]
```

3. A product that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/999
```

**Expected result:**

```text
{"error":{"code":"not_found","message":"produk tidak ditemukan"}} [404]
```

## Step 53: run and try it (continued)

4. Add a product without a token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Susu","price":18000}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"harus login dulu"}} [401]
```

5. An address that doesn't exist:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/nope
```

**Expected result:**

```text
{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}} [404]
```

6. An id that isn't a number:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' localhost:8080/products/abc
```

**Expected result:**

```text
{"error":{"code":"bad_request","message":"id harus berupa angka"}} [400]
```

Compare with step 52: number 1 now uses one language (`input tidak valid`), and every other message follows Indonesian too. `code` doesn't change, so client programs that read `code` keep working.

**If your result is different:** if the messages are still English, the running server is still the old version. Restart the server in Terminal 1 (Ctrl+C, then `go run ./cmd/api`).

## Step 53: upload messages with placeholders (1/2)

Remember: the files `kopi.png`, `virus.png`, `besar.jpg` (3 MB), and `raksasa.png` (50 MB) were made in the project folder in steps 37 and 38. Run curl from that project folder. If any of them is gone, make it again (for `kopi.png`, use any small PNG image):

```bash
echo 'echo hacked' > virus.png
head -c 3145728 /dev/urandom > besar.jpg
head -c 52428800 /dev/zero > raksasa.png
```

Uploads need an admin token. Remember: log in as budi, then `export TOKEN=...` with your own `access_token` (as in step 52).

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (token shortened, your value will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"K5SVGF45MWZPT6U67352VJQLJ2","token_type":"Bearer","expires_in":900} [200]
```

```bash
export TOKEN=eyJhbGciOi...
```

Replace `eyJhbGciOi...` with your token.

1. A file that isn't an image, with `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png
```

**Expected result:**

```text
{"error":{"code":"unsupported_type","message":"virus.png: hanya gambar PNG dan JPEG yang boleh"}} [415]
```

2. The same file, **without** a language header:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png
```

**Expected result:**

```text
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
```

The same file, different languages. `{0}` is filled with `virus.png` in both.

## Step 53: upload messages with placeholders (2/2)

3. A file that is too large (3 MB, the limit is 2 MiB):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@besar.jpg
```

**Expected result:**

```text
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
```

Two values: `{0}` the file name, `{1}` the size limit from the config.

4. Six files at once (the limit is 5):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images/many \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png
```

**Expected result:**

```text
{"error":{"code":"too_many_files","message":"maksimal 5 file per request"}} [400]
```

The value is `max_files` from the config, which is 5.

5. A 50 MB request:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/images \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -F image=@raksasa.png
```

**Expected result:**

```text
{"error":{"code":"too_large","message":"isi request terlalu besar"}} [413]
```

**If your result is different:** if the answer looks like this (or `invalid or expired token` for number 2, the one without a language header), the token is more than 15 minutes old or was copied wrong. Log in again, then `export TOKEN=...` with the new token:

```text
{"error":{"code":"unauthorized","message":"token tidak valid atau sudah kedaluwarsa"}} [401]
```

## Step 53: the Content-Language and Vary headers (1/2)

Now look at the response headers. Remember: `-D -` prints the headers to the screen, `-o /dev/null` throws the body away. In every result, `X-Request-Id`, `Date`, and `X-Ratelimit-Remaining` will be different.

1. `Accept-Language: id`:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45
X-Request-Id: fdb912c1c95fa98b
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

Compared with step 52, there are two new lines: `Content-Language: id` and `Vary: Accept-Language`.

2. A header like the one an Indonesian-language browser sends:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id-ID,id;q=0.9,en;q=0.8' localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44
X-Request-Id: 2ebb10548db555af
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

3. Japanese (`ja`), which isn't supported:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: ja' localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Content-Language: en
Content-Type: application/json; charset=utf-8
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 43
X-Request-Id: c1fa904aacec9bd3
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 60
```

`ja` isn't supported, so the answer is English, and the header is honest: `en`. `Content-Length` is 60, not 65, because `product not found` is shorter than `produk tidak ditemukan`.

## Step 53: the Content-Language and Vary headers (2/2)

4. With an `Origin` header, like a request from a frontend at `http://localhost:3000` (CORS, step 27):

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' \
  -H 'Origin: http://localhost:3000' localhost:8080/products/999
```

**Expected result:**

```text
HTTP/1.1 404 Not Found
Access-Control-Allow-Origin: http://localhost:3000
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
Content-Language: id
Content-Type: application/json; charset=utf-8
Vary: Origin
Vary: Accept-Language
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 42
X-Request-Id: 31779a90975c0a04
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 65
```

This proves `Header().Add`: `Vary: Origin` from CORS is still there, and `Vary: Accept-Language` is added below it.

5. A **successful** response:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' localhost:8080/products/1
```

**Expected result:**

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 41
X-Request-Id: 89326310a9efd79b
Date: Wed, 30 Dec 2026 07:39:22 GMT
Content-Length: 128
```

No `Content-Language` and no `Vary`. Those headers are only written by `ErrorHandler` when there is an error. A successful answer holds product data, not sentences, so there is no language to name. (`X-Cache` may be `HIT` if you just opened product 1.)

## Step 53: but something is still missing

The fallback to English means the API never sends an empty message. But the same fallback can also **hide a mistake**.

**Try it yourself:** write a temporary test that translates two sentences into Indonesian: one that is in the table, and one new sentence that hasn't been added yet (`category already exists`).

1. **Create a new file** `internal/validation/missing_test.go`, with this content:

```text
package validation

import "testing"

// Temporary test: what happens to a sentence that is not in the table yet?
func TestMissing(t *testing.T) {
	uni, err := Setup()
	if err != nil {
		t.Fatal(err)
	}
	trans := Translator(uni, "id")
	t.Log(Message(trans, "product not found"))
	t.Log(Message(trans, "category already exists"))
}
```

**Code that may look unfamiliar:**

- `package validation` (not `validation_test`): this test is in the same package, so it can call `Setup`, `Translator`, and `Message` without the `validation.` prefix.
- `Translator(uni, "id")`: pick the Indonesian translator, as when a client sends `Accept-Language: id`.
- `t.Log(...)`: prints text in the test output. Only visible when the test runs with `-v` (or when the test fails).

2. **Terminal 2:**

```bash
go test -v -run TestMissing ./internal/validation/
```

**Expected result:**

```text
=== RUN   TestMissing
    missing_test.go:12: produk tidak ditemukan
    missing_test.go:13: category already exists
--- PASS: TestMissing (0.00s)
PASS
ok  	toko/internal/validation	0.015s
```

The second sentence comes out in English, with no error or warning at all. The test still says `PASS`.

3. Delete the file `internal/validation/missing_test.go`. This test is only for the experiment.

When a new feature later brings a new message, its translation has to be remembered by hand. What could be added later: a test that finds every `apperror.New` in the code, then makes sure each of its sentences is in the table.

Another small shortcoming: only two languages are supported. A third language means one more table, plus a translator and `RegisterDefaultTranslations` for that language in `Setup`.

All steps are done at this point. In the wrap-up we look at the final structure, then practice adding a new feature, including adding the sentence `category already exists` to the translation table.

**Now our API can** answer every error in the client's language, with one language per answer and a `Content-Language` header that names it.

## Wrap-up: the final structure

Just read this, no need to try it. This is what the `toko` folder holds after step 53, with the job of every file and folder:

```text
toko/
├── config.yaml
├── uploads/                    uploaded images, created automatically
├── cmd/api/main.go             read config, let Wire wire it, run, drain, shut down
└── internal/
    ├── config/config.go        Viper: config.yaml + APP_... env vars, then Validate
    ├── migrations/             goose SQL files (00001 to 00005), built into the program
    ├── model/                  Product, User, Tokens, inputs, sentinel errors (ErrNotFound, ErrEmailTaken)
    ├── apperror/apperror.go    AppError: an error that carries a status, a code, and message values
    ├── logging/logging.go      a logger inside the context (With and From)
    ├── repository/
    │   ├── product.go          the ProductRepository interface
    │   ├── gorm.go             products in PostgreSQL through GORM
    │   ├── user.go             users in PostgreSQL
    │   └── memory.go           the in-memory version, used in tests
    ├── service/                products + Redis cache, auth (bcrypt, JWT, refresh tokens), uploads (+ tests)
    ├── handler/                routes and handlers, just c.Error(err) on failure
    ├── middleware/             request ID, logger, errors (+ test), rate limit, auth, timeout
    ├── validation/             Gin's validator + error sentences en/id, including our own messages (+ test)
    ├── platform/platform.go    opens the database (+ migrations), Redis, limiter, logger
    ├── server/                 the Gin router, http.Server, health checks, and the router test
    └── di/                     wire.go + wire_gen.go
```

`(+ test)` means that folder also holds the `_test.go` files from steps 47 to 53.

## Wrap-up: why the `internal/` folder

All our packages sit under `internal/`. Go has a special rule for this folder name: the packages inside it **may only be imported from the same module**.

Just read this, no need to try it. We made another module called `luar` outside the `toko` folder, which imports `toko/internal/model` from the step 53 code, then ran:

```bash
go build .
```

The result:

```text
package luar
	main.go:6:2: use of internal package toko/internal/model not allowed
```

The **compiler** (the program that turns Go code into a finished program) refuses: `use of internal package ... not allowed`. So we may change anything in `internal/` at any time without fear of breaking someone else's program. Only code in the `toko` module itself uses it.

## Wrap-up: the dependency direction

A **dependency** here means "a package that is used". Who imports whom, from `go list` on the step 53 code (project packages only). The `→` means "imports":

```text
cmd/api      → config, di
di           → config, platform, repository, service, handler, server, validation
server       → config, handler, middleware, service
handler      → service, model, apperror
middleware   → service, model, apperror, logging, validation
service      → repository, model, apperror, config, logging
platform     → config, migrations
repository   → model
model, apperror, config, logging, migrations, validation → nothing
```

The direction is always **downward**: `cmd/api → di → server → handler → service → repository → model`. A lower layer never imports a higher one. That is why each layer can be tested or replaced on its own, like the in-memory repository in the step 47 and 48 tests.

## Wrap-up: when the direction is broken

Just read this, no need to try it. As an experiment, in a copy of the step 53 code we added `import "toko/internal/service"` to `repository/gorm.go`. The repository now imports the service, while the service already imports the repository:

```bash
go build ./...
```

The result:

```text
package toko/cmd/api
	imports toko/internal/di from main.go
	imports toko/internal/handler from wire_gen.go
	imports toko/internal/service from auth.go
	imports toko/internal/repository from auth.go
	imports toko/internal/service from gorm.go: import cycle not allowed
```

Read it from the top: `service` imports `repository`, then `repository` imports `service` again. This is called an **import cycle**. Go **does not allow imports that go in a circle**. If the repository needs something from the service, that is a sign the code is in the wrong layer. Move it to `model` (for example a sentinel error), which every layer may use.

## Wrap-up: what goes where

| Folder | Its job | Not allowed |
| --- | --- | --- |
| `handler` | read and validate input (`ShouldBind...`), call the service, send JSON, `c.Error(err)` on failure | querying the database, writing error JSON itself |
| `service` | business rules, cache, turning sentinels into `AppError` | using `gin.Context` or anything about HTTP |
| `repository` | store and load data from the database | knowing about HTTP or business rules |
| `model` | data structs, inputs, sentinel errors | importing other project packages |
| `apperror` | the `AppError` type | importing other project packages |
| `logging` | storing and taking a logger through the context | importing other project packages |
| `migrations` | SQL files that change tables, from the lowest number up | Go code other than `embed` |
| `middleware` | code for many routes: logging, errors, auth, rate limit, timeout | the business rules of one feature |
| `validation` | preparing Gin's validator once when the server starts, error sentences en + id for every message | routes, business rules, writing responses |
| `platform` | opening connections: database (then migrations), Redis, limiter, logger | routes or business rules |
| `server` | building the router, health checks, and the `http.Server` | handler logic |
| `di` | wiring everything together (Wire) | any logic other than wiring |
| `config` | reading `config.yaml` and env vars, then checking the values | importing other project packages |

The journey of one request through these layers is covered in [Golang Gin: Request Flow & Goroutines](#gin--alur-request), its error path in [Golang Gin: Error Handling](#gin--error-handling), and other structure choices in [Golang Gin: Project Structure](#gin--struktur-proyek).

## Wrap-up: exercise, adding a category feature

How is this structure used when adding a feature? Example: **product categories**, with just two endpoints, `GET /categories` (everyone) and `POST /categories` (admins only).

This is an **extra exercise**, not part of step 53. You do it in the same `toko` folder. The finished code is in `examples/gin-dari-nol/extra-category`: a copy of step 53 plus this feature. The order goes bottom-up, the same as the dependency direction:

| No | File | What you do |
| --- | --- | --- |
| 1 | `internal/migrations/00006_create_categories.sql` (new) | the `categories` table, names may not repeat |
| 2 | `internal/model/category.go` (new) | the `Category` and `CategoryInput` structs, the `ErrCategoryExists` sentinel |
| 3 | `internal/repository/category.go` (new) | interface + GORM implementation |
| 4 | `internal/service/category.go` (new) | tidy the name, turn the sentinel into a 409 `AppError` |
| 5 | `internal/handler/category.go` (new) | routes, binding, `c.Error` |
| 6 | `internal/server/router.go` (change) | register the category routes |
| 7 | `internal/validation/messages.go` (change) | the translation of the new message |
| 8 | `internal/di/wire.go` (change) | add three providers, then `wire ./internal/di` |
| 9 | `internal/server/router_test.go` (change) | `NewRouter` now needs a `CategoryHandler` |

**What to do:**

1. Terminal 1: press **Ctrl+C** to stop the server.
2. Create five new files (numbers 1 to 5). All the folders already exist, so just create the files.
3. Change three files (numbers 6 to 8), then run `wire ./internal/di` and `go build ./...` in Terminal 2.
4. Change `router_test.go` (number 9), then `go test ./...`.
5. Run the server, then try nine requests with curl.

## Wrap-up: categories, table

**Create a new file** `internal/migrations/00006_create_categories.sql`. Its number must be 00006, one higher than the last migration file (00005):

@@code extra-category/internal/migrations/00006_create_categories.sql@@

**Code that may look unfamiliar:**

- `-- +goose Up` / `-- +goose Down`: markers for goose. The `Up` part runs when the migration is applied, the `Down` part when it is rolled back (step 10).
- `BIGSERIAL PRIMARY KEY`: an id number filled automatically by PostgreSQL: 1, 2, 3, ...
- `VARCHAR(50) NOT NULL`: text of at most 50 characters, required.
- `UNIQUE`: PostgreSQL refuses the same category name twice.
- `DROP TABLE categories;`: deletes the table again.

No extra command is needed to run it: when the server starts, goose runs files that have never run.

## Wrap-up: categories, model

**Create a new file** `internal/model/category.go`:

@@code extra-category/internal/model/category.go@@

**Code that may look unfamiliar:**

- `Category`: one category. The struct needs no `gorm` tags, because the table is made by a migration, like `User` in step 29.
- `CategoryInput`: what the client may send. The `binding` rules are the same as `ProductInput`: the name is required, 2 to 50 characters.
- `var ErrCategoryExists = errors.New(...)`: a sentinel error, a fixed error value that can be checked with `errors.Is`, like `ErrEmailTaken`.

## Wrap-up: categories, repository (1/2)

**Create a new file** `internal/repository/category.go`.

**Part 1 of 2:** imports, the interface, and the constructor.

@@code extra-category/internal/repository/category.go 1-22@@

**Code that may look unfamiliar:**

- `type CategoryRepository interface { ... }`: the list of methods a category store must have. The service only knows this interface, not GORM.
- `type gormCategoryRepo struct{ db *gorm.DB }`: the implementation, holding a GORM connection. Its name starts with a lowercase letter, so it can only be made through `NewGormCategory`.
- `func NewGormCategory(db *gorm.DB) CategoryRepository`: the constructor. It returns the interface, so Wire knows this function provides a `CategoryRepository`.

## Wrap-up: categories, repository (2/2)

**Part 2 of 2** (paste below part 1, then save): the `List` and `Create` methods.

@@code extra-category/internal/repository/category.go 23-36@@

**Code that may look unfamiliar:**

- `out := []model.Category{}`: an empty slice, not `nil`. If there are no categories yet, its JSON is `[]`, not `null`.
- `r.db.WithContext(ctx)`: the query is cancelled too if the request is cancelled or times out.
- `.Order("name").Find(&out)`: take every row, ordered by name, store them in `out`.
- `.Create(c)`: `INSERT` one row. GORM fills `c.ID` with the id PostgreSQL made.
- `errors.Is(err, gorm.ErrDuplicatedKey)`: the name already exists (breaks `UNIQUE`). This error is turned into the sentinel `model.ErrCategoryExists`, like the user repository in step 29. The repository doesn't know which HTTP status fits.

## Wrap-up: categories, service

**Create a new file** `internal/service/category.go`. Save after copying all of it:

@@code extra-category/internal/service/category.go@@

**Code that may look unfamiliar:**

- `repo repository.CategoryRepository`: the service stores the interface, not GORM directly.
- `strings.TrimSpace(in.Name)`: remove spaces at the start and end, so `"  Makanan  "` becomes `"Makanan"`.
- `s.repo.Create(ctx, &c)`: `&c` is the address of the variable `c`, so the repository can fill `c.ID`.
- `errors.Is(err, model.ErrCategoryExists)`: the sentinel from the repository becomes a 409 `AppError` (`http.StatusConflict`), like `email_taken` in step 29.
- `"category already exists"`: an English sentence, which is also the translation key (step 53).
- `return model.Category{}, err`: on failure, return an empty struct and the error.

The service decides the answer for the client. The service doesn't use Gin at all.

## Wrap-up: categories, handler (1/2)

**Create a new file** `internal/handler/category.go`.

**Part 1 of 2:** imports, the struct, the constructor, and `Register`.

@@code extra-category/internal/handler/category.go 1-26@@

**Code that may look unfamiliar:**

- `Register(r gin.IRouter, auth, admin gin.HandlerFunc)`: `gin.IRouter` can be a `*gin.Engine` or a group. `auth` and `admin` are middleware handed over by the router.
- `g := r.Group("/categories")`: every route in `g` starts with `/categories`.
- `g.GET("", h.list)`: `""` means exactly `/categories`.
- `g.POST("", auth, admin, h.create)`: before `h.create`, the request goes through `auth` (must be logged in) then `admin` (must be an admin).

## Wrap-up: categories, handler (2/2)

**Part 2 of 2** (paste below part 1, then save): the `list` and `create` handlers.

@@code extra-category/internal/handler/category.go 27-49@@

**Code that may look unfamiliar:**

- `h.svc.List(c.Request.Context())`: the request's context is passed to the service, then to the repository.
- `c.Error(err)` then `return`: hand the error to `ErrorHandler`, don't write error JSON yourself.
- `c.Error(err).SetType(gin.ErrorTypeBind)`: mark it as a binding error. `ErrorHandler` turns it into a 400 answer.
- `c.JSON(http.StatusCreated, cat)`: send the new category with status 201.

Its shape is the same as `ProductHandler`. `ErrorHandler` **doesn't need to change**: it already knows validation errors, 409, and 500.

## Wrap-up: categories, router

Open `internal/server/router.go`, function `NewRouter`. Two places: a new parameter `categories`, and one line to register its routes, right after `uploads.Register(...)`. Save:

@@diff step53/internal/server/router.go extra-category/internal/server/router.go@@

**Code that may look unfamiliar:**

- `categories *handler.CategoryHandler`: a new parameter, written after `uploads` and before `health`. This order matters for the test on a later slide.
- `categories.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())`: the same login and admin middleware as uploads and products.

## Wrap-up: categories, translation

The new message `category already exists` must go into the translation table too. Remember the shortcoming in step 53: if you forget, the message quietly stays English.

Open `internal/validation/messages.go`. Add one line at the **end** of the `indonesian` map, before the closing `}`. Save:

@@diff step53/internal/validation/messages.go extra-category/internal/validation/messages.go@@

**Code that may look unfamiliar:**

- The key must be exactly the same as the sentence in `service/category.go`: `"category already exists"`.
- Don't forget the comma at the end of the line.

## Wrap-up: categories, Wire

Open `internal/di/wire.go`, function `InitializeApp`. Add three providers to the `wire.Build(...)` list. Save:

@@diff step53/internal/di/wire.go extra-category/internal/di/wire.go@@

**Code that may look unfamiliar:**

- The three new lines are the constructors from the new files. Their order in this list doesn't matter; Wire works out who needs whom.

Then in **Terminal 2** (folder `toko`), regenerate `wire_gen.go` (Remember: the `wire` command was installed in step 44):

```bash
wire ./internal/di
```

**Expected result** (`...` is the project folder on your computer):

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

The new `wire_gen.go` has three extra lines, then `categoryHandler` is given to `server.NewRouter`:

@@code extra-category/internal/di/wire_gen.go 54-56@@

**Code that may look unfamiliar:**

- The repository is made from `db`, the service from the repository, the handler from the service. Wire works out this order, not us.

## Wrap-up: categories, go build

**Terminal 2:**

```bash
go build ./...
```

**Expected result:** no output.

**If your result is different:** if you see this error, you forgot to run `wire ./internal/di`. The old `wire_gen.go` still calls `NewRouter` without a `*handler.CategoryHandler`:

```text
# toko/internal/di
internal/di/wire_gen.go:60:129: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *handler.CategoryHandler, *server.Health)
```

Read the `have` and `want` lines: the missing one is `*handler.CategoryHandler`.

## Wrap-up: categories, router test

Now run the tests:

```bash
go test ./...
```

**Expected result** (shortened, the `?` lines replaced with `...`): the router test **fails to compile**.

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:68:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *handler.CategoryHandler, *server.Health)
...
FAIL	toko/internal/server [build failed]
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
FAIL
```

The router test from step 47 also calls `server.NewRouter`, so it needs the new argument too. Open `internal/server/router_test.go`, function `newTestRouter`. Add two lines right before `new(server.Health))`. Save:

@@diff step53/internal/server/router_test.go extra-category/internal/server/router_test.go@@

**Code that may look unfamiliar:**

- `handler.NewCategoryHandler(nil)`: a category handler without a service. This test never calls `/categories`, so the service is never used. If it were called, the program would panic because of the `nil`.

Run it again:

```bash
go test ./...
```

**Expected result** (the `?` lines shortened):

```text
...
ok  	toko/internal/middleware	(cached)
...
ok  	toko/internal/server	1.437s
ok  	toko/internal/service	(cached)
ok  	toko/internal/validation	(cached)
```

## Wrap-up: categories, run the server

**Terminal 1 (server):**

```bash
go run ./cmd/api
```

**Expected result:** the first line now runs the new migration, and two `/categories` routes show up in the route list (shortened, the other route lines replaced with `...`):

```text
time=2026-12-30T14:39:27.862+07:00 level=INFO msg="migrate: OK    up 00006_create_categories.sql (19.66ms)"
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
...
[GIN-debug] GET    /categories               --> toko/internal/handler.(*CategoryHandler).list-fm (9 handlers)
[GIN-debug] POST   /categories               --> toko/internal/handler.(*CategoryHandler).create-fm (11 handlers)
...
time=2026-12-30T14:39:27.912+07:00 level=INFO msg=listening addr=:8080
```

`(11 handlers)` on `POST`: two more handlers than `GET`, namely `auth` and `admin`. The `migrate` line shows up only once. When the server runs again, the table already exists and that line doesn't appear.

**If your result is different:** if there is no `migrate: OK ... 00006` line, check the migration file name: it must be in the `internal/migrations/` folder and start with `00006_`.

## Wrap-up: categories, two tokens

Remember: budi is an admin (step 33), ani is a customer registered in step 29. We need both tokens. In **Terminal 2**:

1. Log in as budi:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

**Expected result** (token shortened, your value will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"NIZECTCNWZY3QIJHP7ILAUEMBG","token_type":"Bearer","expires_in":900} [200]
```

Copy budi's `access_token` value, then:

```bash
export TOKEN=eyJhbGciOi...
```

2. Log in as ani:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"ani@example.com","password":"rahasia456"}'
```

**Expected result** (token shortened, your value will be different):

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xl...","refresh_token":"KPH6U4XCHG2PTUCOPF7TCJBRIJ","token_type":"Bearer","expires_in":900} [200]
```

Copy ani's `access_token` value, then store it in a **different** variable, `CT` (customer token):

```bash
export CT=eyJhbGciOi...
```

Replace `eyJhbGciOi...` with each person's token. Now `$TOKEN` belongs to budi, `$CT` to ani.

## Wrap-up: categories, try it (1/3)

**Terminal 2**, in order:

1. Add a category without a token:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Expected result:**

```text
{"error":{"code":"unauthorized","message":"login required"}} [401]
```

2. With ani's token (customer):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $CT" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Expected result:**

```text
{"error":{"code":"forbidden","message":"admin only"}} [403]
```

3. With budi's token (admin):

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Expected result:**

```text
{"id":1,"name":"Minuman"} [201]
```

## Wrap-up: categories, try it (2/3)

4. A name with spaces at the front and back:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"  Makanan  "}'
```

**Expected result:**

```text
{"id":2,"name":"Makanan"} [201]
```

The service removes the spaces (`strings.TrimSpace`).

5. The category list, without a token:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/categories
```

**Expected result:**

```text
[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}] [200]
```

The list is ordered by name (`Order("name")`), so `Makanan` comes first even though its id is 2.

6. A name that is too short:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"A"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"name must be at least 2 characters in length"}],"message":"input is not valid"}} [400]
```

## Wrap-up: categories, try it (3/3)

7. A name that is too short, with `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"A"}'
```

**Expected result:**

```text
{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"panjang minimal name adalah 2 karakter"}],"message":"input tidak valid"}} [400]
```

8. A name that already exists:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Expected result:**

```text
{"error":{"code":"category_exists","message":"category already exists"}} [409]
```

9. A name that already exists, with `Accept-Language: id`:

```bash
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/categories \
  -H 'Accept-Language: id' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
```

**Expected result:**

```text
{"error":{"code":"category_exists","message":"kategori sudah ada"}} [409]
```

**If your result is different:**

- Number 9 is still `category already exists`: the translation line in `messages.go` wasn't added, or its key is one letter off. Restart the server after fixing it.
- Number 3 or 4 answers `{"error":{"code":"unauthorized","message":"invalid or expired token"}} [401]`: the token is more than 15 minutes old. Log in again, then `export TOKEN=...` (or `export CT=...`).
- Number 3 answers `409` with `category already exists`: the category `Minuman` already exists because you ran this request before. That is also correct; the next category's id will differ from the example.

## Wrap-up: categories, what this proves

In Terminal 1, every request writes one log line. For numbers 8 and 9, GORM also writes a red warning about the duplicate name (the folder path at the start shortened to `...`):

```text
2026/12/30 14:39:28 .../internal/repository/category.go:31 duplicated key not allowed: ERROR: duplicate key value violates unique constraint "categories_name_key" (SQLSTATE 23505)
[0.800ms] [rows:0] INSERT INTO "categories" ("name") VALUES ('Minuman') RETURNING "id"
time=2026-12-30T14:39:28.493+07:00 level=WARN msg=request request_id=1c955846e6669bfc method=POST path=/categories route=/categories status=409 latency=1.117704ms
```

This is normal: PostgreSQL refuses the duplicate name because of `UNIQUE`, the repository turns it into `ErrCategoryExists`, and the client receives 409.

What proves the structure works: without changing a single line in the middleware, the new feature right away gets login (401), the admin check (403), validation with two-language messages (400), the same error shape (409), logs with `request_id`, rate limiting, and timeouts.

## Wrap-up: from step 1 to step 53

| Topic | Step 1 | Step 53 |
| --- | --- | --- |
| Routing and JSON | `net/http`, encode by hand | Gin, `c.JSON` |
| Data | none | PostgreSQL through GORM, tables from goose migrations, a connection pool, pages with `after_id` |
| Wrong input | not checked | `binding` validation, every field has a `rule`, a `param`, and a sentence |
| Language | | every error message in English or Indonesian, with `Content-Language` |
| Structure | one file | handler / service / repository |
| Settings | written in the code | `config.yaml` + env vars, checked at start |
| Read speed | | Redis cache with short time limits, versioned keys, random TTLs, remembering missing products, singleflight |
| Logs | | `slog` with a request ID, all the way into the service logs |
| Errors | | one `ErrorHandler`, JSON in every case including panic, 404, 405 |
| Access | anyone can do anything | CORS per origin, bcrypt login that always takes the same time, JWT + refresh tokens, an admin role |
| Image files | | safe uploads, admins only, attached to products, served with `r.Static` |
| Protection | | rate limit per user (per IP for guests), login limits per IP and per email, per-request timeout, server time limits |
| Wiring | | providers + Wire |
| Stopping the server | requests cut off | health checks, draining, graceful shutdown |
| Checking behaviour | curl one by one | `go test` for the router and services, no database |

## Wrap-up: next steps

What these slides don't cover, and where to learn it:

- **More testing** (repositories against a real test database, **mocks**, meaning fake components for tests): [Golang Gin: Testing](#gin--testing).
- Revoking an access token before it expires (a list of refused tokens), when a short lifetime is not enough: [Golang JWT: Logout & Revoking Tokens](#jwt--logout-revoke).
- Fuller GORM queries: [Golang GORM](#gorm--ringkasan).
- More settings with Viper: [Golang Viper](#viper--pengantar).
- Fuller **uploads, downloads, and static files** (the original name in a download header, `embed.FS`): [Golang Gin: Uploads, Files & Static](#gin--file-static).
- Running the server in production (load balancer, Docker, Kubernetes): [Golang Gin: Server](#gin--server).

The final code of these slides can be opened file by file, with explanations, in [Finished Project](#gin-project--readme-md), the next chapter of this Online Shop API collection.
