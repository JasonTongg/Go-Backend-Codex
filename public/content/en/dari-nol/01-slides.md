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

```go
package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method and path together (Go 1.22 and later)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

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

In `main.go`: add 2 lines, change 5 lines, remove 3 lines.

**Where:** the `import` block and function `main` · lines 4–17

**Before**

```go:del=4-5,10-13,16-17
package main

import (
	"encoding/json"
	"log"
	"net/http"
)

func main() {
	// "GET /ping": method and path together (Go 1.22 and later)
	http.HandleFunc("GET /ping", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]string{"message": "pong"})
	})

	log.Println("listening on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
```

**After**

```go:add=5-6,10-13,16
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func main() {
	r := gin.Default() // already includes the Logger and Recovery middleware

	r.GET("/ping", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"message": "pong"})
	})

	r.Run(":8080")
}
```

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

```go
package main

import (
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
)

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// data lives in memory: it is lost every time the server stops
var (
	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
	nextID   = int64(3)
)

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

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

```go
// GET /products?q=ko : search by name
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
	out := []Product{} // not nil, so the JSON is [] and not null
	for _, p := range products {
		if strings.Contains(strings.ToLower(p.Name), q) {
			out = append(out, p)
		}
	}
	c.JSON(http.StatusOK, out)
}

// findIndex reads :id and looks for its position in the slice.
// On failure the error response is already sent and ok is false.
func findIndex(c *gin.Context) (int, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "id must be a number"})
		return 0, false
	}
	for i, p := range products {
		if p.ID == id {
			return i, true
		}
	}
	c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
	return 0, false
}
```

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

```go
func getProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	c.JSON(http.StatusOK, products[i])
}

func createProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	p.ID = nextID // the server picks the ID, not the client
	nextID++
	products = append(products, p)
	c.JSON(http.StatusCreated, p)
}
```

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

```go
func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	i, ok := findIndex(c)
	if !ok {
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	i, ok := findIndex(c)
	if !ok {
		return
	}
	products = append(products[:i], products[i+1:]...)
	c.Status(http.StatusNoContent) // 204: success, no body
}
```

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

In `main.go`: add 5 lines.

**Where:** the `import` block · insert after line 6

**After**

```go:add=2
	"strings"
	"sync"
```

**Where:** the `var` block · insert after line 18

**After**

```go:add=2
var (
	mu       sync.RWMutex // guards products and nextID
	products = []Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}}
```

**Where:** function `listProducts` · insert after line 35

**After**

```go:add=2-3
	q := strings.ToLower(c.Query("q"))
	mu.RLock() // RLock: many readers may hold it at once
	defer mu.RUnlock()
	out := []Product{} // not nil, so the JSON is [] and not null
```

**Where:** function `findIndex` · insert after line 46

**After**

```go:add=2
// On failure the error response is already sent and ok is false.
// The caller must already hold mu.
func findIndex(c *gin.Context) (int, bool) {
```

**Code that may look unfamiliar:**

- `"sync"`: Go's built-in package with tools for protecting data shared by goroutines, including the mutex.
- `mu sync.RWMutex`: the lock variable for `products` and `nextID`. It doesn't need a value: its empty value is ready to use.
- `mu.RLock()`: take the **read** lock. Many handlers may hold the read lock at the same time, but nobody may write.
- `defer mu.RUnlock()`: `defer` means "run this line when the function ends". So the lock is always released, wherever the function stops.
- The comment on `findIndex` is a reminder: this function doesn't lock by itself. Its caller must already hold `mu`.

## Step 4: adding sync.RWMutex (2/2)

The next four places, still in `main.go`:

In `main.go`: add 8 lines.

**Where:** function `getProduct` · insert after line 62

**After**

```go:add=2-3
func getProduct(c *gin.Context) {
	mu.RLock()
	defer mu.RUnlock()
	i, ok := findIndex(c)
```

**Where:** function `createProduct` · insert after line 75

**After**

```go:add=2-3
	}
	mu.Lock() // Lock: one writer only, readers wait
	defer mu.Unlock()
	p.ID = nextID // the server picks the ID, not the client
```

**Where:** function `updateProduct` · insert after line 87

**After**

```go:add=2-3
	}
	mu.Lock() // lock after reading the body: a slow client doesn't hold up others
	defer mu.Unlock()
	i, ok := findIndex(c)
```

**Where:** function `deleteProduct` · insert after line 97

**After**

```go:add=2-3
func deleteProduct(c *gin.Context) {
	mu.Lock()
	defer mu.Unlock()
	i, ok := findIndex(c)
```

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

In `main.go`: add 13 lines, change 1 line.

**Where:** the `import` block · insert after line 3

**After**

```go:add=2
import (
	"errors"
	"net/http"
	"strconv"
```

**Where:** the `import` block · insert after line 9

**After**

```go:add=2
	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)
```

**Where:** the `var` block, new struct `ProductInput`, new struct `ListQuery` · line 18

**Before**

```go:del=3
}

// data lives in memory: it is lost every time the server stops
var (
	mu       sync.RWMutex // guards products and nextID
```

**After**

```go:add=3-14
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

var (
	mu       sync.RWMutex // guards products and nextID
```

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

In `main.go`: add 32 lines, change 3 lines.

**Where:** function `listProducts`, new function `fail`, new function `failBind` · lines 35–42

**Before**

```go:del=3,5,10
}

// GET /products?q=ko : search by name
func listProducts(c *gin.Context) {
	q := strings.ToLower(c.Query("q"))
	mu.RLock() // RLock: many readers may hold it at once
	defer mu.RUnlock()
	out := []Product{} // not nil, so the JSON is [] and not null
	for _, p := range products {
		if strings.Contains(strings.ToLower(p.Name), q) {
			out = append(out, p)
		}
```

**After**

```go:add=3-27,29-34,39-42
}

// fail: every error has the same shape {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: turns a ShouldBind... error into a list of wrong fields
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // not a validation error: broken JSON, wrong type, etc.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // e.g. "required", or "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

func listProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	needle := strings.ToLower(q.Q)
	mu.RLock() // RLock: many readers may hold it at once
	defer mu.RUnlock()
	out := []Product{} // not nil, so the JSON is [] and not null
	for _, p := range products {
		if len(out) == q.Limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
```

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

In `main.go`: change 2 lines.

**Where:** function `findIndex` · line 55

**Before**

```go:del=3
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "id must be a number"})
		return 0, false
	}
```

**After**

```go:add=3
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
```

**Where:** function `findIndex` · line 63

**Before**

```go:del=3
		}
	}
	c.JSON(http.StatusNotFound, gin.H{"error": "product not found"})
	return 0, false
}
```

**After**

```go:add=3
		}
	}
	fail(c, http.StatusNotFound, "not_found", "product not found")
	return 0, false
}
```

**Code that may look unfamiliar:**

- `fail(c, http.StatusBadRequest, "bad_request", "id must be a number")`: the error response now has a code (`bad_request`) and a message.
- `fail(c, http.StatusNotFound, "not_found", "product not found")`: the same for a product that doesn't exist, with the code `not_found`.

## Step 5: input validation (5/6)

The seventh place: `createProduct` reads a `ProductInput`, then builds the product itself.

In `main.go`: change 4 lines.

**Where:** function `createProduct` · lines 78–85

**Before**

```go:del=2-4,9
func createProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
	mu.Lock() // Lock: one writer only, readers wait
	defer mu.Unlock()
	p.ID = nextID // the server picks the ID, not the client
	nextID++
	products = append(products, p)
```

**After**

```go:add=2-4,9
func createProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	mu.Lock() // Lock: one writer only, readers wait
	defer mu.Unlock()
	p := Product{ID: nextID, Name: strings.TrimSpace(in.Name), Price: in.Price}
	nextID++
	products = append(products, p)
```

**Code that may look unfamiliar:**

- `var in ProductInput`: the body is read into the input struct, not straight into `Product`.
- `failBind(c, err)` then `return`: if binding or a rule fails, send the error and stop. Nothing is saved.
- `Product{ID: nextID, Name: ..., Price: in.Price}`: create a new `Product` by filling in its fields one by one.
- `strings.TrimSpace(in.Name)`: remove spaces at the start and end of the name.

## Step 5: input validation (6/6)

The last two places: `updateProduct` in the same way. Save `main.go` after this.

In `main.go`: change 6 lines.

**Where:** function `updateProduct` · lines 92–94

**Before**

```go:del=2-4
func updateProduct(c *gin.Context) {
	var p Product
	if err := c.ShouldBindJSON(&p); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON body"})
		return
	}
```

**After**

```go:add=2-4
func updateProduct(c *gin.Context) {
	var in ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
```

**Where:** function `updateProduct` · lines 103–105

**Before**

```go:del=3-5
		return
	}
	p.ID = products[i].ID
	products[i] = p
	c.JSON(http.StatusOK, p)
}
```

**After**

```go:add=3-5
		return
	}
	products[i].Name = strings.TrimSpace(in.Name)
	products[i].Price = in.Price
	c.JSON(http.StatusOK, products[i])
}
```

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

```go
package model

import "errors"

// Product: the product data that is stored and sent to the client
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

// ProductInput: only the fields a client may send, with their rules
type ProductInput struct {
	Name  string `json:"name" binding:"required,min=2,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}

// ErrNotFound is used by every layer for "no such product"
var ErrNotFound = errors.New("product not found")
```

The content is the same as the structs in step 5, only moved.

**Code that may look unfamiliar:**

- `package model`: the first line of every file names its package. The name is the same as the folder's.
- Names that start with a **capital letter** (`Product`, `ErrNotFound`) can be used from other packages. Lowercase names can only be used inside their own package.
- `var ErrNotFound = errors.New("product not found")`: create one error with a fixed name. The repository uses it to say "this product doesn't exist" without knowing about HTTP. Later, `main.go` turns it into a 404.

## Step 6: the repository as an interface

**Create a new file** `internal/repository/product.go`:

```go
package repository

import (
	"context"

	"toko/internal/model"
)

// ProductRepository: how products are stored. The service only knows this interface,
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
}
```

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

```go
package repository

import (
	"context"
	"strings"
	"sync"

	"toko/internal/model"
)

// memoryRepo: step 5's main.go (slice + mutex), now behind an interface
type memoryRepo struct {
	mu       sync.RWMutex
	products []model.Product
	nextID   int64
}

func NewMemory() ProductRepository {
	return &memoryRepo{
		products: []model.Product{{ID: 1, Name: "Kopi", Price: 20000}, {ID: 2, Name: "Teh", Price: 15000}},
		nextID:   3,
	}
}

```

**Code that may look unfamiliar:**

- `type memoryRepo struct { mu ...; products ...; nextID ... }`: the lock, the data, and the next id, now kept together in one struct.
- `func NewMemory() ProductRepository`: a constructor. Its result has the interface type `ProductRepository`, so its users don't need to know the `memoryRepo` struct.
- `return &memoryRepo{...}`: create a new `memoryRepo`, then return its address (`&`). The methods are written for `*memoryRepo` (see part 2), so this address is what satisfies the interface.

## Step 6: the memory repository (2/4)

**Part 2 of 4** (paste below part 1):

```go
func (r *memoryRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	needle := strings.ToLower(q)
	out := []model.Product{}
	for _, p := range r.products {
		if len(out) == limit {
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
	}
	return out, nil
}
```

**Code that may look unfamiliar:**

- `func (r *memoryRepo) List(...)`: the `List` method of `memoryRepo`. The `(r *memoryRepo)` part is called the **receiver**: inside the method, the struct is called `r`. See [Go Basics: Struct & Method](#dasar-go--struct-method).
- `r.mu.RLock()` and `defer r.mu.RUnlock()`: remember: the read lock, and `defer` releases it when the method ends. Now the lock belongs to the struct (`r.mu`), not a global variable.
- `return out, nil`: return the result, and `nil` as the error, meaning "no error".

## Step 6: the memory repository (3/4)

**Part 3 of 4** (paste below part 2):

```go
// index finds a product's position; -1 if missing. The caller holds r.mu.
func (r *memoryRepo) index(id int64) int {
	for i, p := range r.products {
		if p.ID == id {
			return i
		}
	}
	return -1
}

func (r *memoryRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	i := r.index(id)
	if i < 0 {
		return model.Product{}, model.ErrNotFound
	}
	return r.products[i], nil
}
```

**Code that may look unfamiliar:**

- `index` starts with a lowercase letter, so it can only be used inside the `repository` package. Its result is the product's position, or `-1` if it isn't there.
- `return model.Product{}, model.ErrNotFound`: if the product doesn't exist, return an empty product (`model.Product{}`) and the `ErrNotFound` error.

## Step 6: the memory repository (4/4)

**Part 4 of 4** (paste below part 3). Save the file after this part.

```go
func (r *memoryRepo) Create(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = r.nextID
	r.nextID++
	r.products = append(r.products, *p)
	return nil
}

func (r *memoryRepo) Update(ctx context.Context, p *model.Product) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(p.ID)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products[i] = *p
	return nil
}

func (r *memoryRepo) Delete(ctx context.Context, id int64) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	i := r.index(id)
	if i < 0 {
		return model.ErrNotFound
	}
	r.products = append(r.products[:i], r.products[i+1:]...)
	return nil
}
```

**Code that may look unfamiliar:**

- `p.ID = r.nextID`: fill in the id of the product passed in through the pointer. Whoever called `Create` sees the new id right away.
- `*p`: take the product out of the pointer `p`, then store a copy of it in the slice.
- The repository returns an **error**, it doesn't send a response. It knows nothing about Gin.

## Step 6: main.go uses the repository (1/4)

**Replace everything in** `main.go`. Almost every function changes, so replacing it all is easier: delete the content of `main.go`, copy part 1, then paste parts 2, 3, and 4 below it, in order.

**Part 1 of 4:** the global variables `mu`, `products`, and `nextID` are replaced by one variable, `repo`.

```go
package main

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
	"toko/internal/repository"
)

// repo: where products are stored. The slice and mutex now live inside it.
var repo = repository.NewMemory()

func main() {
	r := gin.Default()
	r.GET("/products", listProducts)
	r.GET("/products/:id", getProduct)
	r.POST("/products", createProduct)
	r.PUT("/products/:id", updateProduct)
	r.DELETE("/products/:id", deleteProduct)
	r.Run(":8080")
}
```

**Code that may look unfamiliar:**

- `"toko/internal/model"` and `"toko/internal/repository"`: import our own packages. They start with the module name (`toko`), then the folder.
- `var repo = repository.NewMemory()`: create the memory repository once, when the program starts. Every handler uses this `repo`.
- Structs are no longer written in `main.go`. Their names now start with the package name: `model.Product`, `model.ProductInput`, `model.ListQuery`.

## Step 6: main.go uses the repository (2/4)

**Part 2 of 4** (paste below part 1): `fail` and `failBind` are the same as in step 5, plus a new helper function, `failErr`.

```go
// fail: every error has the same shape {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: turns a ShouldBind... error into a list of wrong fields
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // not a validation error: broken JSON, wrong type, etc.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // e.g. "required", or "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// failErr: an error from the repository becomes an HTTP status
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // the details only go to the log, never to the client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}
```

**Code that may look unfamiliar:**

- `errors.Is(err, model.ErrNotFound)`: check "is this error `ErrNotFound`?". If so, answer 404.
- `_ = c.Error(err)`: record the error in Gin (so it can reach the log), but don't send it to the client, because it may hold internal server details. `_ =` means "the result of this function is ignored on purpose".
- `failErr` is the only place that turns an error from the repository into an HTTP status: `ErrNotFound` becomes 404, any other error becomes 500.

## Step 6: main.go uses the repository (3/4)

**Part 3 of 4** (paste below part 2): the product list, `paramID`, and reading one product.

```go
func listProducts(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	out, err := repo.List(c.Request.Context(), q.Q, q.Limit)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, out)
}

// paramID reads :id. If it is not a number, a 400 response is already sent.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
	return id, true
}

func getProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := repo.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

**Code that may look unfamiliar:**

- `repo.List(c.Request.Context(), q.Q, q.Limit)`: ask the repository for data. `c.Request.Context()` is this request's context.
- `paramID` replaces `findIndex`. It only reads the id from the address. Finding the product is now the repository's job.
- `p, err := repo.Get(...)`: get the product and the error at once. If `err` isn't `nil`, hand it to `failErr`.

## Step 6: main.go uses the repository (4/4)

**Part 4 of 4** (paste below part 3). Save the file after this part.

```go
func createProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Create(c.Request.Context(), &p); err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}

func updateProduct(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Update(c.Request.Context(), &p); err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}

func deleteProduct(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := repo.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
	}
	c.Status(http.StatusNoContent) // 204: success, no body
}
```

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

```go
package service

import (
	"context"
	"strings"

	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo repository.ProductRepository
}

func NewProductService(repo repository.ProductRepository) *ProductService {
	return &ProductService{repo: repo}
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.Get(ctx, id)
}
```

**Code that may look unfamiliar:**

- `type ProductService struct { repo repository.ProductRepository }`: the service keeps the repository in the `repo` field. Its type is the interface, so any repository (memory, later PostgreSQL) can be used.
- `func NewProductService(repo ...) *ProductService`: a constructor. The repository is passed in as a parameter, not created inside. This pattern is called **dependency injection**: what a part needs (its dependency) is handed to it from outside, like a cook who gets ingredients from the storeroom. We keep using this pattern, up to wiring the whole application in steps 43 and 44.
- `func (s *ProductService) List(...)`: remember: a method with a receiver. Inside it, the service is called `s`.
- `return s.repo.List(ctx, q.Q, q.Limit)`: `List` and `Get` just pass the request on to the repository, then return its result as it is.

## Step 7: service (2/2)

**Part 2 of 2** (paste below part 1, then save):

```go
func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	return s.repo.Delete(ctx, id)
}
```

**Code that may look unfamiliar:**

- `strings.TrimSpace` now lives here, in `Create` and `Update`. If the rule changes, only the service changes.
- `s.repo.Create(ctx, &p)`: remember: `&p` gives the address of `p`, so the repository can fill in its id.
- `return model.Product{}, err`: if the repository fails, return an empty product and its error. On success, `return p, nil`.
- The service returns a product and an error. It doesn't send a response, because it knows nothing about HTTP.

For now the service is thin: it only tidies up the name and passes things on to the repository. That's fine. In step 16, the Redis cache logic moves in here.

## Step 7: main.go uses the service (1/3)

Open `main.go`. There are seven places to change, on this slide and the next two. For each box: find the place using **Where**, delete the red lines, write the green lines. Save once they are all done.

In `main.go`: add 1 line, change 3 lines.

**Where:** the `import` block, `var repo` (removed), new `var svc` · lines 14–17

**Before**

```go:del=4-5
	"toko/internal/repository"
)

// repo: where products are stored. The slice and mutex now live inside it.
var repo = repository.NewMemory()
```

**After**

```go:add=2,5-6
	"toko/internal/repository"
	"toko/internal/service"
)

// svc: the product business rules. The repository is handed in from outside through a parameter.
var svc = service.NewProductService(repository.NewMemory())
```

**Where:** function `failErr` · line 54

**Before**

```go:del=1
// failErr: an error from the repository becomes an HTTP status
func failErr(c *gin.Context, err error) {
```

**After**

```go:add=1
// failErr: turns a service error into an HTTP status
func failErr(c *gin.Context, err error) {
```

**Code that may look unfamiliar:**

- `"toko/internal/service"`: import the service package we just created.
- `var svc = service.NewProductService(repository.NewMemory())`: the repository is created, then handed straight to the service. `repo` is replaced by `svc`.
- In `failErr`, only the comment changes: errors now come from the service.

## Step 7: main.go uses the service (2/3)

The third and fourth places:

In `main.go`: change 2 lines.

**Where:** function `listProducts` · line 70

**Before**

```go:del=2
	}
	out, err := repo.List(c.Request.Context(), q.Q, q.Limit)
	if err != nil {
```

**After**

```go:add=2
	}
	out, err := svc.List(c.Request.Context(), q)
	if err != nil {
```

**Where:** function `getProduct` · line 93

**Before**

```go:del=2
	}
	p, err := repo.Get(c.Request.Context(), id)
	if err != nil {
```

**After**

```go:add=2
	}
	p, err := svc.Get(c.Request.Context(), id)
	if err != nil {
```

**Code that may look unfamiliar:**

- `svc.List(c.Request.Context(), q)`: the handler now calls the service, not the repository. The service receives the whole `q` (`ListQuery`).
- `svc.Get(c.Request.Context(), id)`: the same, for reading one product.

## Step 7: main.go uses the service (3/3)

The last three places. Save `main.go` after this.

In `main.go`: change 5 lines.

**Where:** function `createProduct` · lines 107–108

**Before**

```go:del=2-3
	}
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Create(c.Request.Context(), &p); err != nil {
		failErr(c, err)
```

**After**

```go:add=2-3
	}
	p, err := svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
```

**Where:** function `updateProduct` · lines 125–126

**Before**

```go:del=2-3
	}
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := repo.Update(c.Request.Context(), &p); err != nil {
		failErr(c, err)
```

**After**

```go:add=2-3
	}
	p, err := svc.Update(c.Request.Context(), id, in)
	if err != nil {
		failErr(c, err)
```

**Where:** function `deleteProduct` · line 138

**Before**

```go:del=2
	}
	if err := repo.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
```

**After**

```go:add=2
	}
	if err := svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
```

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

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"toko/internal/model"
	"toko/internal/service"
)

// ProductHandler: HTTP only (read the request, send the response).
// The real work is handed to the service.
type ProductHandler struct {
	svc *service.ProductService
}

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

// Register mounts every product route on the router
func (h *ProductHandler) Register(r gin.IRouter) {
	g := r.Group("/products")
	g.GET("", h.list)
	g.GET("/:id", h.get)
	g.POST("", h.create)
	g.PUT("/:id", h.update)
	g.DELETE("/:id", h.delete)
}
```

**Code that may look unfamiliar:**

- `package handler`: this file belongs to the `handler` package, not `main`.
- `NewProductHandler(svc)`: remember: a constructor. The service is passed in from outside (dependency injection again).
- `func (h *ProductHandler) Register(r gin.IRouter)`: a method that registers every product route. `gin.IRouter` is an interface from Gin: the main router or a group can both be passed in.
- `g := r.Group("/products")`: create a route group with the shared prefix `/products`. So the routes inside only need `""` (meaning `/products`) and `"/:id"` (meaning `/products/:id`).
- `g.GET("", h.list)`: `h.list` is the `list` method of handler `h`, given as the route's handler (no parentheses, because it isn't called now).

## Step 8: handler/product.go (2/4)

**Part 2 of 4** (paste below part 1):

```go
func (h *ProductHandler) list(c *gin.Context) {
	var q model.ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
	}
	out, err := h.svc.List(c.Request.Context(), q)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *ProductHandler) get(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

The content is the same as in step 7. Only two things differ:

- The functions become methods. The `(h *ProductHandler)` before the function name means "this method belongs to `ProductHandler`, and inside it the handler is called `h`". The `*` means the method uses the real handler, not a copy.
- `svc` becomes `h.svc`, the service kept in the handler.

**Code that may look unfamiliar:**

- `list` and `get` start with a lowercase letter: they can only be used inside the `handler` package. From outside, the routes are registered through `Register`.

## Step 8: handler/product.go (3/4)

**Part 3 of 4** (paste below part 2):

```go
func (h *ProductHandler) create(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusCreated, p)
}

func (h *ProductHandler) update(c *gin.Context) {
	var in model.ProductInput
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
	}
	id, ok := paramID(c)
	if !ok {
		return
	}
	p, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

**Code that may look unfamiliar:**

- `h.svc.Create(...)` and `h.svc.Update(...)`: the same as `svc.Create` in step 7, but the service is taken from the handler's field.

## Step 8: handler/product.go (4/4)

**Part 4 of 4** (paste below part 3, then save):

```go
func (h *ProductHandler) delete(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
	}
	c.Status(http.StatusNoContent) // 204: success, no body
}
```

**Code that may look unfamiliar:**

- `h.svc.Delete(c.Request.Context(), id)`: delete the product through the service. On success, answer 204 with no body.

## Step 8: handler/response.go (1/2)

**Create a new file** `internal/handler/response.go`. It holds the helper functions `fail`, `failBind`, `failErr`, and `paramID` from `main.go`, moved as they are. Only the first line (`package handler`) and the import list differ.

**Part 1 of 2:**

```go
package handler

import (
	"errors"
	"net/http"
	"strconv"
	"strings"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
)

// fail: every error has the same shape {"error": {"code", "message"}}
func fail(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: turns a ShouldBind... error into a list of wrong fields
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) { // not a validation error: broken JSON, wrong type, etc.
		fail(c, http.StatusBadRequest, "bad_request", "invalid request")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // e.g. "required", or "min" + "=2"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[strings.ToLower(fe.Field())] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}
```

**Code that may look unfamiliar:**

- `package handler`: the same as `product.go`. Every file in one folder must have the same package name, and they can use each other's functions without importing. That is why `product.go` can call `fail` and `failBind` directly.
- Remember: `errors.As(err, &ve)` checks whether `err` is a validation error, then copies it into `ve`.

## Step 8: handler/response.go (2/2)

**Part 2 of 2** (paste below part 1, then save):

```go
// failErr: turns a service error into an HTTP status
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // the details only go to the log, never to the client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

// paramID reads :id. If it is not a number, a 400 response is already sent.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		fail(c, http.StatusBadRequest, "bad_request", "id must be a number")
		return 0, false
	}
	return id, true
}
```

**Code that may look unfamiliar:**

- Remember: `errors.Is(err, model.ErrNotFound)` checks whether this error means "the product doesn't exist", then answers 404.
- Remember: `_ = c.Error(err)` records the error without sending its details to the client.

## Step 8: main.go only does the wiring

**Create a new file** `cmd/api/main.go`. All it does is wire the layers from the bottom up: the repository first, then the service that uses the repository, then the handler that uses the service.

```go
package main

import (
	"github.com/gin-gonic/gin"

	"toko/internal/handler"
	"toko/internal/repository"
	"toko/internal/service"
)

func main() {
	// wire from the bottom up: repository -> service -> handler
	repo := repository.NewMemory()
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(":8080")
}
```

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
| **table**, **column**, **row** | a database stores data like a spreadsheet: one `products` table, columns `id`/`name`/`price`, one row per product |
| **SQL** | the language for asking a database for data, for example `SELECT * FROM products` |
| **ORM** | a library that translates Go structs into SQL, so we don't have to write SQL ourselves. **GORM** is the most popular ORM in Go |
| **driver** | the connector between GORM and one kind of database (here PostgreSQL) |

## Step 9: preparing the database

Prepare a `toko` database with a `toko` user. Run these SQL commands as a PostgreSQL **superuser** (an admin user allowed to create new users and databases, for example `postgres`):

```sql
CREATE USER toko WITH PASSWORD 'toko';
CREATE DATABASE toko OWNER toko;
```

Then install GORM and its PostgreSQL driver:

```bash
go get gorm.io/gorm gorm.io/driver/postgres
```

In `model`, `Product` gets `gorm` tags so GORM knows the shape of its columns:

In `internal/model/product.go`: add 1 line, change 4 lines.

**Where:** struct `Product` · lines 5–9

**Before**

```go:del=3,5-7
import "errors"

// Product: the product data that is stored and sent to the client
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}
```

**After**

```go:add=3-4,6-8
import "errors"

// Product: the product data that is stored and sent to the client.
// AutoMigrate uses the gorm tags to create the products table columns.
type Product struct {
	ID    int64  `json:"id" gorm:"primaryKey"`
	Name  string `json:"name" gorm:"size:100;not null"`
	Price int64  `json:"price" gorm:"not null"`
}
```

- `primaryKey`: `ID` is the column that uniquely marks each row.
- `size:100;not null`: the name is at most 100 characters and may not be empty (`null`).

## Step 9: the GORM repository (1/3)

A new file `internal/repository/gorm.go`, a second implementation of the same interface:

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: a ProductRepository that stores in PostgreSQL through GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

- `NewGorm(db)` takes the database connection from outside, just like `NewMemory` but for PostgreSQL.
- `WithContext(ctx)`: the query is cancelled too if its request is cancelled.
- `Where("name ILIKE ?", ...)`: GORM fills the `?` safely. So there is no **SQL injection**, an attack that slips SQL commands in through the input.
- `ILIKE` is `LIKE` (search for similar text) that ignores upper/lower case in PostgreSQL.

## Step 9: the GORM repository (2/3)

```go
func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // translate GORM's error into ours
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM fills p.ID from the database
}
```

- `First(&p, id)` fetches one product with that id. If there is none, the result is the error `gorm.ErrRecordNotFound`.
- We translate that error into `model.ErrNotFound`, so the handler can still answer 404.
- `Create(p)` saves the product. GORM fills `p.ID` with the id from the database.

## Step 9: the GORM repository (3/3)

```go
func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // no row with that id
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

- `RowsAffected` is the number of rows that were changed or deleted.
- `RowsAffected == 0` means no row has that id, so we return `ErrNotFound`.

## Step 9: main.go opens the database (1/2)

New imports in `main.go`:

In `cmd/api/main.go`: add 6 lines.

**Where:** the `import` block · lines 4–6

**After**

```go:add=2-4,6-7,10
import (
	"log"
	"os"

	"github.com/gin-gonic/gin"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"toko/internal/handler"
	"toko/internal/model"
	"toko/internal/repository"
	"toko/internal/service"
```

- `gorm.io/gorm` is GORM, and `gorm.io/driver/postgres` is the **driver**: the connector between GORM and PostgreSQL.
- `log` and `os` are used on the next slide.

## Step 9: main.go opens the database (2/2)

In `cmd/api/main.go`: add 13 lines, change 2 lines.

**Where:** function `main` · lines 12–13

**Before**

```go:del=2-3
func main() {
	// wire from the bottom up: repository -> service -> handler
	repo := repository.NewMemory()
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)
```

**After**

```go:add=2-16
func main() {
	// database address from the DATABASE_URL env; if empty, use a local default
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	// create the products table from the Product struct (fine for learning)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	repo := repository.NewGorm(db) // the only wiring line that changes
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)
```

- `dsn` is a **DSN** (*data source name*): one line of text holding the database address, user, password, and database name.
- `os.Getenv("DATABASE_URL")` reads an **env** var (*environment variable*), a setting given to the program from outside when it starts. If it is empty, we use a local address.
- `gorm.Open` opens the connection to the database.
- `db.AutoMigrate(&model.Product{})` creates the `products` table from the `Product` struct if the table doesn't exist yet. A change to the shape of the tables like this is called a **migration**.

## Step 9: what didn't change

Compare the whole step 8 and step 9 folders with `diff -rq` (a command that only names the files that differ):

```text
Files step08/cmd/api/main.go and step09/cmd/api/main.go differ
Files step08/go.mod and step09/go.mod differ
Files step08/go.sum and step09/go.sum differ
Files step08/internal/model/product.go and step09/internal/model/product.go differ
Only in step09/internal/repository: gorm.go
```

Look: not a single file in `handler/` or `service/` is in that list. That means `handler` and `service` **didn't change by a single line**. That is what the interface from step 6 buys us.

## Step 9: run and try it

```bash
go run ./cmd/api
```

PostgreSQL must already be running. If your database is not at `localhost:5432` (5432 is PostgreSQL's default port), put its address in the `DATABASE_URL` env. The table starts empty:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[]` |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products?q=KO` | 200 | `[{"id":1,"name":"Kopi","price":20000}]` |

Stop the server with Ctrl+C, start it again, then read again:

| Request | Status | Response |
| --- | --- | --- |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

The table `AutoMigrate` created, seen with the command `\d products` in `psql` (PostgreSQL's terminal program):

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

The proof that the data really lives in PostgreSQL, not in memory:

- The table starts empty (`[]`), because there is no built-in Kopi and Teh any more.
- After the restart, Kopi and Teh **are still there**. In step 8, the same product was lost.
- The three columns in the table match the three fields of `Product`.

## Step 9: but something is still missing

`AutoMigrate` can only **add** columns, and it knows nothing about the data that is already there. An experiment: Kopi and Teh are already saved. Then we temporarily add a field `Stock int64` with the tag `gorm:"not null"` to `Product`, and start the server again:

```text
ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
[2.004ms] [rows:0] ALTER TABLE "products" ADD "stock" bigint NOT NULL
2026/12/29 12:07:20 migrate: ERROR: column "stock" of relation "products" contains null values (SQLSTATE 23502)
```

How to read this output:

- The second line is the SQL `AutoMigrate` made: add a `stock` column that may not be empty (`NOT NULL`).
- The first line is PostgreSQL's answer: Kopi and Teh have no stock yet, so the new column would be empty (`null`). PostgreSQL refuses.
- The third line: the server stops. We can't tell `AutoMigrate` "fill the stock of old products with 0". For that we have to write the SQL ourselves.

A second shortcoming: table changes are not recorded anywhere. The `\dt` command in psql (list tables) shows a single table:

```text
 public | products | table | toko
```

There is no record of which changes have run, or in what order. With two programmers and three servers, it is hard to know which table shape is the right one.

In step 10 we replace `AutoMigrate` with real **migrations**: numbered SQL files we write ourselves, run in order, and recorded in the database.

**Now our API can** store data permanently in PostgreSQL.

## Step 10: migrations with goose

In this step you will replace `AutoMigrate` with SQL migration files that our own program runs.

**What it is for:** every table change is written as a numbered file. Every server and every programmer runs the same files, in the same order, and the database records which files have already run.

| New term | Meaning |
| --- | --- |
| **migration file** | an SQL file holding one table change, with a sequence number, for example `00001_create_products.sql` |
| **Up** / **Down** | `Up`: the SQL that applies the change. `Down`: the SQL that undoes it again |
| **goose** | a Go library that runs migration files and records the ones that ran |
| **embed** | a Go feature that puts files (here the `.sql` files) inside the program at build time, so they don't have to be shipped separately |

```bash
go get github.com/pressly/goose/v3
```

The first file, `internal/migrations/00001_create_products.sql`:

```sql
-- +goose Up
CREATE TABLE products (
    id    BIGSERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    price BIGINT NOT NULL CHECK (price > 0)
);

-- +goose Down
DROP TABLE products;
```

- The `-- +goose Up` and `-- +goose Down` lines tell goose which part applies the change, and which part undoes it.
- `BIGSERIAL PRIMARY KEY`: the id is filled automatically with 1, 2, 3, and so on.
- `CHECK (price > 0)`: the database itself also refuses a zero or negative price, even if some code forgets to check.

## Step 10: the migrations package

The file `internal/migrations/migrations.go`, in the same folder as the SQL files:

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
var files embed.FS // every .sql file in this folder is built into the program

// Up runs the migrations that have not run yet, from the lowest number.
// goose records the ones that ran in the goose_db_version table.
func Up(ctx context.Context, db *sql.DB) error {
	// a lock in PostgreSQL: if two servers start at once, only one migrates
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
		log.Printf("migrate: %s", r) // e.g.: OK up 00001_create_products.sql (5.1ms)
	}
	return err
}
```

- `//go:embed *.sql` puts every `.sql` file in this folder into the `files` variable.
- `goose.NewProvider` prepares goose for PostgreSQL, with the files from `files`.
- `p.Up(ctx)` runs the files that have not run yet, from the lowest number. Files that already ran are skipped.
- **Session locker**: a lock in PostgreSQL. If two servers start at once, the second one waits until the first has finished migrating.
- Every result is printed to the log, so we know which file was just run.

## Step 10: main.go and the model

`AutoMigrate` is replaced by `migrations.Up`:

In `cmd/api/main.go`: add 5 lines, change 3 lines.

**Where:** the `import` block · insert after line 3

**After**

```go:add=2
import (
	"context"
	"log"
	"os"
```

**Where:** the `import` block · line 12

**Before**

```go:del=2
	"toko/internal/handler"
	"toko/internal/model"
	"toko/internal/repository"
	"toko/internal/service"
```

**After**

```go:add=2
	"toko/internal/handler"
	"toko/internal/migrations"
	"toko/internal/repository"
	"toko/internal/service"
```

**Where:** function `main` · lines 27–28

**Before**

```go:del=3-4
		log.Fatalf("open database: %v", err)
	}
	// create the products table from the Product struct (fine for learning)
	if err := db.AutoMigrate(&model.Product{}); err != nil {
		log.Fatalf("migrate: %v", err)
	}
```

**After**

```go:add=3-8
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM, used by goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	// run the migration files that have not run yet
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}
```

- `db.DB()` takes the standard Go `*sql.DB` connection behind GORM. goose uses this connection.

The `gorm` tags in `Product` are no longer needed, because the table shape is now written in the SQL file:

In `internal/model/product.go`: change 4 lines.

**Where:** struct `Product` · lines 6–10

**Before**

```go:del=2,4-6
// Product: the product data that is stored and sent to the client.
// AutoMigrate uses the gorm tags to create the products table columns.
type Product struct {
	ID    int64  `json:"id" gorm:"primaryKey"`
	Name  string `json:"name" gorm:"size:100;not null"`
	Price int64  `json:"price" gorm:"not null"`
}
```

**After**

```go:add=2,4-6
// Product: the product data that is stored and sent to the client.
// The table is created by the migration files in internal/migrations.
type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}
```

## Step 10: run and try it

If you followed step 9, the `products` table made by `AutoMigrate` is still there. The step 10 server refuses to start:

```text
2026/12/29 12:07:33 migrate: partial migration error (type:sql,version:1): ERROR: relation "products" already exists (SQLSTATE 42P07)
```

File `00001` wants to create the `products` table, but the table already exists. Drop the old table once in psql (`DROP TABLE products;`), then run it again:

```bash
go run ./cmd/api
```

```text
2026/12/29 12:11:54 migrate: OK    up 00001_create_products.sql (6.2ms)
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /products` `{"name":"Kopi","price":20000}` | 201 | `{"id":1,"name":"Kopi","price":20000}` |
| `POST /products` `{"name":"Teh","price":15000}` | 201 | `{"id":2,"name":"Teh","price":15000}` |
| `GET /products` | 200 | `[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]` |

Restart the server: this time there is **no** `migrate:` line in the log, because there is no new file.

## Step 10: the record in the database

`\dt` in psql now shows two tables: `goose_db_version` and `products`. The contents of `goose_db_version`:

| `version_id` | `is_applied` |
| --- | --- |
| 0 | t |
| 1 | t |

Version 0 is made by goose itself the first time it runs. Version 1 is file `00001`. `\d products` shows the same columns as in step 9, plus the rule from our SQL file:

| Column | Type | Nullable | Default |
| --- | --- | --- | --- |
| `id` | `bigint` | not null | `nextval('products_id_seq'::regclass)` |
| `name` | `character varying(100)` | not null | |
| `price` | `bigint` | not null | |

Below them: the primary key `products_pkey`, and the check constraint `products_price_check` `CHECK (price > 0)`.

What proves the migration works:

- The line `OK up 00001_create_products.sql`: goose ran our file.
- No `migrate:` line after the restart: a file that already ran is not run twice.
- The `goose_db_version` table records version 1.

## Step 10: but something is still missing

We want to know when each product was created. The **wrong** experiment: we add the line `created_at TIMESTAMPTZ NOT NULL DEFAULT now()` straight into file `00001` (which already ran), then restart the server.

The result: the server log has no `migrate:` line at all. The table contents with `SELECT * FROM products`:

| id | name | price |
| --- | --- | --- |
| 1 | Kopi | 20000 |
| 2 | Teh | 15000 |

There is no `created_at` column. goose sees that version 1 is already recorded in `goose_db_version`, so the file is not read again. This is on purpose: a file that already ran on other servers must not change silently.

The rule: a migration file that already ran is **never edited**. A new change always goes into a new file with the next number.

In step 11 we add the `created_at` and `updated_at` columns the right way: file `00002`.

**Now our API can** create and change tables through migration files recorded in the database.

## Step 11: created_at and updated_at

In this step you will add the columns `created_at` (when a product was created) and `updated_at` (when it was last changed) through a second migration file.

**What it is for:** creation and change times are almost always needed: showing "newest products", finding when a price was changed, or investigating odd data.

Following the rule from step 10, file `00001` is not touched. We make a new file `internal/migrations/00002_add_product_timestamps.sql`:

```sql
-- +goose Up
ALTER TABLE products
    ADD COLUMN created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();

-- +goose Down
ALTER TABLE products
    DROP COLUMN created_at,
    DROP COLUMN updated_at;
```

- `TIMESTAMPTZ` is a full time type with a time zone.
- `DEFAULT now()`: rows that already exist (Kopi and Teh) are filled right away with the time the migration runs. This is what `AutoMigrate` could not do in step 9.
- The `Down` part removes both columns again.

No Go code has to change to run it: `//go:embed *.sql` picks up this new file automatically.

## Step 11: the model and the repository

Two new fields in `Product`:

In `internal/model/product.go`: add 6 lines, change 1 line.

**Where:** the `import` block (removed) and the `import` block · line 3

**Before**

```go:del=3
package model

import "errors"

// Product: the product data that is stored and sent to the client.
```

**After**

```go:add=3-6
package model

import (
	"errors"
	"time"
)

// Product: the product data that is stored and sent to the client.
```

**Where:** struct `Product` · insert after line 10

**After**

```go:add=3-5
	Name  string `json:"name"`
	Price int64  `json:"price"`
	// filled automatically by GORM; omitzero: left out when empty
	CreatedAt time.Time `json:"created_at,omitzero"`
	UpdatedAt time.Time `json:"updated_at,omitzero"`
}
```

- GORM recognises the names `CreatedAt` and `UpdatedAt`: both are filled automatically when a product is created, and `UpdatedAt` is refreshed every time the product changes.
- `omitzero`: if the time is empty (the memory repository doesn't fill it), the field is left out of the JSON.

In `internal/repository/gorm.go`: add 3 lines, change 2 lines.

**Where:** the `import` block · insert after line 7

**After**

```go:add=2
	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"toko/internal/model"
```

**Where:** method `gormRepo.Create` and method `gormRepo.Update` · lines 42–46

**Before**

```go:del=2,6
func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error // GORM fills p.ID from the database
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
```

**After**

```go:add=2-3,7-8
func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	// RETURNING: p is filled again from the database (id, created_at, updated_at)
	return r.db.WithContext(ctx).Clauses(clause.Returning{}).Create(p).Error
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	// GORM also changes updated_at; RETURNING fills p with the latest row
	res := r.db.WithContext(ctx).Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
```

- `clause.Returning{}` adds `RETURNING *` to the SQL: the database sends back the contents of the row it just saved, and GORM fills them into `p`.
- Without it, `p` in `Update` only holds the data from the request, so `created_at` in the `PUT` response would be empty.

## Step 11: run and try it

```bash
go run ./cmd/api
```

```text
2026/12/29 12:11:56 migrate: OK    up 00002_add_product_timestamps.sql (4.23ms)
```

Only file `00002` runs, because `00001` is already recorded. Then:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products/1
curl -s -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Susu","price":18000}'
curl -s -w ' [%{http_code}]\n' -X PUT localhost:8080/products/3 \
  -H 'Content-Type: application/json' -d '{"name":"Susu Coklat","price":21000}'
```

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} [200]
{"id":3,"name":"Susu","price":18000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T12:11:57.025637+07:00"} [201]
{"id":3,"name":"Susu Coklat","price":21000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T12:11:58.03826+07:00"} [200]
```

| Part | Meaning |
| --- | --- |
| Kopi: `12:11:56.602429` in both columns | the old row was filled by `DEFAULT now()`, right when the migration ran |
| Susu: `created_at` = `updated_at` | a new product, never changed yet |
| Susu Coklat: `updated_at` moves to `12:11:58`, `created_at` stays | `PUT` refreshes the change time, the creation time is untouched |

`goose_db_version` now holds versions 0, 1, and 2.

## Step 11: but something is still missing

What happens when many requests arrive at once while the database is slow? An experiment:

1. In psql, we lock the `products` table for 6 seconds, pretending a query is slow.
2. During that time, 150 `GET /products/1` requests are sent at once.
3. After 2 seconds, we count the server's connections to PostgreSQL.

```bash
psql -U toko -c "BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(6); COMMIT;" &
for i in $(seq 150); do curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1 >> codes.txt & done
wait; sort codes.txt | uniq -c
```

```sql
SELECT count(*) FROM pg_stat_activity WHERE datname = 'toko' AND usename = 'toko' AND application_name <> 'psql';
```

| What we look at | Result |
| --- | --- |
| connections while the table is locked | 96 |
| statuses | `200` 96 times, `500` 54 times |
| server log | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

Every waiting request opens a **new connection** to PostgreSQL. This database accepts only 100 connections (`max_connections = 100`, PostgreSQL's default). Once it is full, PostgreSQL refuses, and 54 customers get a `500`. Worse: other programs (for example an admin's psql) can't get in either.

In step 12 we limit the number of connections with a **connection pool**.

**Now our API can** record when each product was created and last changed.

## Step 12: connection pool

In this step you will limit how many connections the server may open to PostgreSQL.

**What it is for:** a database can only serve a certain number of connections. With a limit, requests that arrive at once **queue up** waiting for a free connection, instead of opening new connections until the database is full.

| New term | Meaning |
| --- | --- |
| **connection** | an open line between our server and PostgreSQL. Opening one takes time, so it is better reused |
| **connection pool** | a set of connections that are kept and used in turn. The `*sql.DB` behind GORM already has a pool, but by default it has **no limit** |

For now we write the values straight in `main.go`:

In `cmd/api/main.go`: add 5 lines.

**Where:** the `import` block · insert after line 6

**After**

```go:add=3
	"log"
	"os"
	"time"

	"github.com/gin-gonic/gin"
```

**Where:** function `main` · insert after line 31

**After**

```go:add=3-6
		log.Fatalf("database: %v", err)
	}
	// connection pool: limit the connections to PostgreSQL
	sqlDB.SetMaxOpenConns(20)                  // at most 20 open connections
	sqlDB.SetMaxIdleConns(10)                  // 10 idle connections kept for reuse
	sqlDB.SetConnMaxLifetime(30 * time.Minute) // a connection is replaced after 30 minutes
	// run the migration files that have not run yet
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
```

- `SetMaxOpenConns(20)`: at most 20 open connections. The 21st request waits until a connection is free.
- `SetMaxIdleConns(10)`: after a busy moment, 10 connections are kept for the next requests. The rest are closed.
- `SetConnMaxLifetime(30 * time.Minute)`: a connection that is 30 minutes old is replaced by a new one. This stops old connections that the network or the database already cut from being used.

## Step 12: run and try it

The same experiment as at the end of step 11: the table is locked for 6 seconds, 150 requests at once, then the connections are counted.

| What we look at | Step 11 (no limit) | Step 12 (`SetMaxOpenConns(20)`) |
| --- | --- | --- |
| connections while the table is locked | 96 | 20 |
| statuses | `200` 96 times, `500` 54 times | `200` 150 times |

What proves the pool works:

- The connections stop at **20**, however many requests there are.
- All 150 requests succeed. They just wait their turn, then get served once the lock is released.
- PostgreSQL still has connections left for other servers and for the admin.

## Step 12: but something is still missing

Our shop grows. In psql we add 150 test products, so there are now 153 products:

```sql
INSERT INTO products (name, price) SELECT 'Produk ' || g, 1000 * g FROM generate_series(1, 150) g;
```

`jq` is a program for reading JSON in the terminal. `length` counts the items in the list, `.[0].id` and `.[-1].id` are the first and last id:

```bash
curl -s 'localhost:8080/products?limit=100' | jq 'length, .[0].id, .[-1].id'
curl -s -w ' [%{http_code}]\n' 'localhost:8080/products?limit=101'
```

```text
100
1
100
{"error":{"code":"validation_failed","fields":{"limit":"max=100"},"message":"input is not valid"}} [400]
```

The list stops at product 100, and `limit` is at most 100 (the rule from step 5). Products 101 to 153 **can't be read at all** through `GET /products`. Raising the limit is no way out either: the bigger the list, the heavier for the database and the slower for the client.

In step 13 we add **pagination**: the list is read page by page.

**Now our API can** serve many requests at once without flooding PostgreSQL with connections.

## Step 13: pagination with after_id

In this step you will make `GET /products` readable page by page with `?after_id=`.

**What it is for:** a long list is split into small pages. The client asks for the first page, then the next one, until the end. Every request stays light, however many products there are.

| New term | Meaning |
| --- | --- |
| **pagination** | splitting a long list into several pages |
| **offset** | the old way: "skip the first 100 rows, take the next 100" (`OFFSET 100`) |
| **keyset** | the way we use: "take the products with an id greater than the last id you have seen" (`WHERE id > 100`) |

A new query string `after_id`:

In `internal/model/product.go`: add 1 line, change 3 lines.

**Where:** struct `ListQuery` · lines 25–28

**Before**

```go:del=3,5-6
}

// ListQuery: the query string ?q=...&limit=...
type ListQuery struct {
	Q     string `form:"q"`
	Limit int    `form:"limit,default=10" binding:"min=1,max=100"`
}
```

**After**

```go:add=3,5-7
}

// ListQuery: the query string ?q=...&after_id=...&limit=...
type ListQuery struct {
	Q       string `form:"q"`
	AfterID int64  `form:"after_id" binding:"min=0"` // next page: products with id > after_id
	Limit   int    `form:"limit,default=10" binding:"min=1,max=100"`
}
```

- `after_id` is optional. If it isn't sent, it is 0, so the list starts at the first product.
- `min=0`: a negative id is refused.

## Step 13: the repository and the service

The `List` interface gets an `afterID` parameter:

In `internal/repository/product.go`: change 1 line.

**Where:** interface `ProductRepository` · line 12

**Before**

```go:del=3
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
```

**After**

```go:add=3
// so the storage (memory, PostgreSQL) can be swapped without changing the service.
type ProductRepository interface {
	List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error)
	Get(ctx context.Context, id int64) (model.Product, error)
	Create(ctx context.Context, p *model.Product) error
```

In GORM one extra `Where` is enough. The list is already sorted with `Order("id")`, so "after the last id" is always clear:

In `internal/repository/gorm.go`: add 1 line, change 1 line.

**Where:** method `gormRepo.List` · lines 22–26

**Before**

```go:del=3
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
```

**After**

```go:add=3,8
}

func (r *gormRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: the query is cancelled when the request is
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Where("id > ?", afterID). // keyset: continue after the last id already seen
		Order("id").
		Limit(limit).
```

The memory repository and the service follow along:

In `internal/repository/memory.go`: change 2 lines.

**Where:** method `memoryRepo.List` · line 25

**Before**

```go:del=3
}

func (r *memoryRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
```

**After**

```go:add=3
}

func (r *memoryRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
```

**Where:** method `memoryRepo.List` · line 34

**Before**

```go:del=3
			break
		}
		if strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
```

**After**

```go:add=3
			break
		}
		if p.ID > afterID && strings.Contains(strings.ToLower(p.Name), needle) {
			out = append(out, p)
		}
```

In `internal/service/product.go`: change 1 line.

**Where:** method `ProductService.List` · line 21

**Before**

```go:del=2
func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.Limit)
}
```

**After**

```go:add=2
func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.AfterID, q.Limit)
}
```

## Step 13: run and try it

Still with the 153 products from step 12. `jq -c '[length, .[0].id, .[-1].id]'` prints the count, the first id, and the last id on one line:

```bash
curl -s 'localhost:8080/products?limit=100' | jq -c '[length, .[0].id, .[-1].id]'
curl -s 'localhost:8080/products?after_id=100&limit=100' | jq -c '[length, .[0].id, .[-1].id]'
curl -s 'localhost:8080/products?after_id=153&limit=100' | jq -c '[length, .[0].id, .[-1].id]'
```

```text
[100,1,100]
[53,101,153]
[0,null,null]
```

| Page | Meaning |
| --- | --- |
| `[100,1,100]` | page 1: products 1 to 100. Its last id is 100 |
| `[53,101,153]` | page 2 with `after_id=100`: the remaining 53 products, 101 to 153 |
| `[0,null,null]` | page 3 is empty: the client knows the list has ended |

Small pages work too: `?limit=3` gives the ids `[1,2,3]`, then `?after_id=3&limit=3` gives `[4,5,6]`. Search still works: `?q=teh` only returns Teh. A negative id is refused:

```text
{"error":{"code":"validation_failed","fields":{"afterid":"min=0"},"message":"input is not valid"}} [400]
```

The key is still `afterid` (the Go field name in lower case), not `after_id`. We tidy that up later in step 51.

## Step 13: why not OFFSET?

Imagine a client is reading page 1 (3 products per page), and a product is deleted before it asks for page 2. We try it in psql, inside `BEGIN` ... `ROLLBACK` so the data goes back to how it was:

```sql
BEGIN;
SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 0;
DELETE FROM products WHERE id = 2;
SELECT id FROM products ORDER BY id LIMIT 3 OFFSET 3;
SELECT id FROM products WHERE id > 3 ORDER BY id LIMIT 3;
ROLLBACK;
```

| Query | Result |
| --- | --- |
| page 1, `OFFSET 0` | 1, 2, 3 |
| product 2 is deleted | |
| page 2 the offset way, `OFFSET 3` | 5, 6, 7: **product 4 is skipped** |
| page 2 the keyset way, `id > 3` | 4, 5, 6: nothing is skipped |

Offset counts row positions, so every position shifts when a row disappears. Keyset uses the last id already seen, so the result stays right. Keyset also stays fast on far pages: PostgreSQL jumps straight to `id > 100000` through an index, while `OFFSET 100000` has to read and throw away 100000 rows first.

After the experiment, we delete the test products again and reset the id counter so the next product gets id 4:

```sql
DELETE FROM products WHERE name LIKE 'Produk %';
SELECT setval('products_id_seq', 3);
```

## Step 13: but something is still missing

Every server setting is still written in the code, and now there are more of them:

```bash
grep -n 'postgres://\|Run(\|SetMax\|SetConnMax' cmd/api/main.go
```

```text
23:		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
34:	sqlDB.SetMaxOpenConns(20)                  // paling banyak 20 koneksi terbuka
35:	sqlDB.SetMaxIdleConns(10)                  // 10 koneksi menganggur disimpan untuk dipakai lagi
36:	sqlDB.SetConnMaxLifetime(30 * time.Minute) // koneksi diganti baru setelah 30 menit
48:	r.Run(":8080")
```

A production server may need a bigger pool than a laptop, but to change the number 20 we have to edit the code and build again. The port can't be changed either. An experiment: one step 13 server is already running, then we start a second server with `PORT=9090`:

```bash
PORT=9090 go run ./cmd/api
```

```text
[GIN-debug] Listening and serving HTTP on :8080
[GIN-debug] [ERROR] listen tcp :8080: bind: address already in use
```

Look at the second line: `address already in use` means port 8080 is already taken by the first server. `PORT` is ignored. The server still tries `:8080`, fails, and exits.

The database address can be changed through `DATABASE_URL`, but that is an `os.Getenv` we wrote by hand. Every new setting (Redis, how long to cache, and so on) would need code like that again.

In step 14 every setting moves to `config.yaml`, and each value can be overridden by an env var.

**Now our API can** split the product list into pages, without skipping any product.

## Step 14: configuration with Viper

In this step you will move every setting out of the code, into a `config.yaml` file.

**Problem:** the database address, the port, and the connection pool size are still written in the code. Just changing the port means editing the code and building again. Every environment also needs different values: your laptop, **staging** (a test server used before a release), and **production** (the real server customers use).

The fix: every setting moves to `config.yaml`, and every value can be overridden by an env var without editing the file. We use **Viper**, a library for reading settings from files and env vars.

```bash
go get github.com/spf13/viper
```

`config.yaml` in the project's root folder. **YAML** is an easy-to-read settings file format: each line holds `name: value`, and the spaces in front of a line show which group it belongs to:

```yaml
server:
  addr: ":8080"
  mode: debug # debug or release
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
  max_open_conns: 20 # at most 20 open connections
  max_idle_conns: 10 # idle connections kept for reuse
  conn_max_lifetime: 30m # a connection is replaced after 30 minutes
```

- `mode: debug` makes Gin print extra information for learning. In production, set it to `release`.
- The three connection pool numbers from step 12 move here too. `30m` means 30 minutes.

## Step 14: the config package (1/2)

```go
package config

import (
	"fmt"
	"strings"
	"time"

	"github.com/spf13/viper"
)

// Config: every app setting in one struct.
// The mapstructure tag = the key name in config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN             string        `mapstructure:"dsn"`
	MaxOpenConns    int           `mapstructure:"max_open_conns"`
	MaxIdleConns    int           `mapstructure:"max_idle_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"` // "30m" becomes 30 * time.Minute automatically
}
```

- The structs follow the shape of `config.yaml`: `server.addr` becomes `cfg.Server.Addr`, `database.max_open_conns` becomes `cfg.Database.MaxOpenConns`.
- The `mapstructure:"..."` tag tells Viper each field's key name in `config.yaml`.
- `ConnMaxLifetime` has the type `time.Duration`: Viper turns the text `30m` into 30 minutes.

## Step 14: the config package (2/2)

```go
// Load reads the config file, then APP_... env vars override the same keys.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // every env var starts with APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	return &cfg, nil
}
```

- `SetConfigFile` and `ReadInConfig` read the `config.yaml` file.
- `SetEnvPrefix("APP")` and `AutomaticEnv()`: env vars starting with `APP_` override the values in the file.
- `SetEnvKeyReplacer` turns dots into underscores, so the key `database.dsn` can be overridden by the env var `APP_DATABASE_DSN`.
- `Unmarshal(&cfg)` fills the `Config` struct with all those values.

## Step 14: main.go

In `cmd/api/main.go`: add 3 lines, change 10 lines, remove 3 lines.

**Where:** the `import` block · lines 6–7

**Before**

```go:del=2-3
	"log"
	"os"
	"time"
```

**After**

```go
	"log"
```

**Where:** the `import` block · insert after line 12

**After**

```go:add=1
	"toko/internal/config"
	"toko/internal/handler"
```

**Where:** function `main` · lines 20–25

**Before**

```go:del=2-5,7
func main() {
	// database address from the DATABASE_URL env; if empty, use a local default
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{})
	if err != nil {
```

**After**

```go:add=2-4,6-8
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err)
	}
	gin.SetMode(cfg.Server.Mode)

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
	if err != nil {
```

**Where:** function `main` · lines 33–36

**Before**

```go:del=2-5
	}
	// connection pool: limit the connections to PostgreSQL
	sqlDB.SetMaxOpenConns(20)                  // at most 20 open connections
	sqlDB.SetMaxIdleConns(10)                  // 10 idle connections kept for reuse
	sqlDB.SetConnMaxLifetime(30 * time.Minute) // a connection is replaced after 30 minutes
	// run the migration files that have not run yet
```

**After**

```go:add=2-5
	}
	// connection pool: the values now come from config.yaml
	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
	sqlDB.SetMaxIdleConns(cfg.Database.MaxIdleConns)
	sqlDB.SetConnMaxLifetime(cfg.Database.ConnMaxLifetime)
	// run the migration files that have not run yet
```

**Where:** function `main` · line 42

**Before**

```go:del=1
	repo := repository.NewGorm(db) // the only wiring line that changes
	svc := service.NewProductService(repo)
```

**After**

```go:add=1
	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo)
```

**Where:** function `main` · line 48

**Before**

```go:del=2
	h.Register(r)
	r.Run(":8080")
}
```

**After**

```go:add=2
	h.Register(r)
	r.Run(cfg.Server.Addr)
}
```

- `config.Load("config.yaml")` reads the settings. If it fails, the server stops with an error message.
- `gin.SetMode(cfg.Server.Mode)` uses the `mode` from the config.
- `os.Getenv`, the built-in DSN, and the pool numbers are gone from the code. Every value comes from `cfg`.

## Step 14: run and try it

```bash
go run ./cmd/api                        # uses the values in config.yaml
APP_SERVER_ADDR=:9090 go run ./cmd/api  # port overridden by env, file unchanged
```

| Try | Result |
| --- | --- |
| Normal run, `GET /products` | 200, three products: Kopi, Teh, Susu Coklat |
| `APP_SERVER_ADDR=:9090`, `GET :9090/products` | 200, and the Gin log says `Listening and serving HTTP on :9090` |
| Run from a folder with no `config.yaml` | stops with `config: read config: open config.yaml: no such file or directory` |

What proves the config works:

- Second row: the Gin log says `:9090`. The port changed without editing the code or the file.
- Last row: with no `config.yaml`, the server refuses to start. This is on purpose. It is better for the server to stop with a clear message than to run with wrong settings.

## Step 14: but something is still missing

Viper reads any value we give it, including wrong ones. First experiment, a typo turning `release` into `relase`:

```bash
APP_SERVER_MODE=relase go run ./cmd/api
```

```text
panic: gin mode unknown: relase (available mode: debug release test)
```

The server dies with a **panic** (the program stops suddenly) and a long pile of code lines. The message is there, but tucked in between those lines.

The second experiment is more dangerous: `APP_DATABASE_MAX_OPEN_CONNS=0`. The server starts as usual (`Listening and serving HTTP on :8080`), and `GET /products` answers 200. No warning at all. Then we repeat the 150-request experiment from step 11:

| What we look at | Result with `max_open_conns: 0` |
| --- | --- |
| connections while the table is locked | 96 |
| statuses | `200` 96 times, `500` 54 times |
| server log | `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute (SQLSTATE 53300)` |

To `SetMaxOpenConns`, the number 0 means **no limit**. One typo in the config silently throws away the fix from step 12, and we only find out when the shop is busy.

In step 15 the server checks every config value at start, and refuses to run if something is wrong.

**Now our API can** be configured through a file or env vars without changing the code.

## Step 15: checking the config at start

In this step you will make the server check every config value before it starts working.

**What it is for:** config mistakes are caught **when the server starts**, with a clear message, not when customers start getting errors. This principle is called **fail fast**: if something is wrong, stop as early as possible.

A new `Validate` method in the `config` package:

```go
// Validate checks every value. All mistakes are collected first,
// so they can be fixed at once, not one at a time.
func (c *Config) Validate() error {
	var errs []error
	check := func(ok bool, format string, args ...any) {
		if !ok {
			errs = append(errs, fmt.Errorf(format, args...))
		}
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(slices.Contains([]string{"debug", "release", "test"}, c.Server.Mode),
		"server.mode must be debug, release, or test (got %q)", c.Server.Mode)
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Database.MaxIdleConns >= 0 && c.Database.MaxIdleConns <= c.Database.MaxOpenConns,
		"database.max_idle_conns must be between 0 and max_open_conns (got %d)", c.Database.MaxIdleConns)
	check(c.Database.ConnMaxLifetime > 0, "database.conn_max_lifetime must be more than 0 (got %s)", c.Database.ConnMaxLifetime)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

- `check(ok, message)`: if `ok` is `false`, the message is collected in `errs`.
- The rules: `addr` and `dsn` are required, `mode` may only be `debug`, `release`, or `test`, `max_open_conns` is at least 1, `max_idle_conns` may not be larger than `max_open_conns`, and the connection lifetime must be more than 0.
- `slices.Contains` checks whether a value is in a list.
- `errors.Join` combines every mistake into one error. If the list is empty, the result is `nil`.

## Step 15: Load calls Validate

```go
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, fmt.Errorf("invalid config:\n%w", err) // the server does not run with a wrong config
	}
	return &cfg, nil
}
```

- `Validate` is called at the end of `Load`, so `main.go` doesn't need to change: every config that gets used has surely been checked.
- `%w` wraps the error from `Validate`, and `\n` puts each mistake on its own line.

## Step 15: run and try it

Both mistakes from the end of step 14 at once:

```bash
APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0 go run ./cmd/api
```

```text
2026/12/29 14:21:48 config: invalid config:
server.mode must be debug, release, or test (got "relase")
database.max_open_conns must be at least 1 (got 0)
database.max_idle_conns must be between 0 and max_open_conns (got 10)
```

Then another mistake:

```bash
APP_DATABASE_MAX_IDLE_CONNS=50 go run ./cmd/api
```

```text
2026/12/29 14:21:59 config: invalid config:
database.max_idle_conns must be between 0 and max_open_conns (got 50)
```

What proves the check works:

- The server **doesn't start** at all: no panic, and no request gets the chance to fail.
- Every mistake shows at once, one per line, with the wrong value (`got "relase"`, `got 0`). We can fix them all in one edit.
- The third line of the first output: `max_idle_conns: 10` is actually fine, but becomes wrong because `max_open_conns` was changed to 0. Rules that compare two values are checked too.

Without the wrong env vars, the server starts as usual and `GET /products` answers 200.

## Step 15: but something is still missing

Every `GET /products/1` reads the table in PostgreSQL, even though the data is the same. Let's count it with PostgreSQL's built-in statistics, which record how many times a table was read. How:

1. Run the query below in psql.
2. Send 100 requests.
3. Wait about 10 seconds (PostgreSQL doesn't update the number right away).
4. Run the same query again.

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'products';
```

```bash
for i in $(seq 100); do curl -s -o /dev/null localhost:8080/products/1; done
```

| When | `total_reads` |
| --- | --- |
| before | 362 |
| after 100 GETs | 462 |

Look at the difference: it went up by exactly **100**, which means one database read for every request. Products rarely change, but thousands of clients a second may read them, and every read loads the database.

In step 16 we keep products in **Redis**, so later requests don't need the database.

**Now our API can** refuse to start with a wrong config, and name every mistake at once.

## Step 16: Redis cache

In this step you will keep a copy of each product in Redis, so later GETs don't need the database.

**Problem:** the experiment in step 15 showed that every `GET /products/:id` always asks the database: 100 requests, 100 table reads. Yet products rarely change, while the number of readers can be huge.

| New term | Meaning |
| --- | --- |
| **cache** | a place that keeps copies of often-requested data, so it can be fetched faster. Like favourite dishes already waiting on the counter, so nobody has to go to the storeroom |
| **Redis** | a small database that keeps data in memory, so it is very fast. A good fit for a cache |
| **key** | the name of one piece of data in Redis, for example `product:1` |
| **HIT** / **MISS** | HIT: the data was found in the cache. MISS: it isn't in the cache, so we must go to the database |
| **TTL** (*time to live*) | how long data stays in the cache before it is deleted automatically |
| **stale data** | a copy in the cache that no longer matches the real data in the database |

## Step 16: the cache-aside pattern

We use the **cache-aside** pattern ("the cache sits beside the database"):

1. Check Redis for the key `product:<id>`.
2. If it is there (**HIT**), send it right away, without touching the database.
3. If not (**MISS**), fetch it from the database, store it in Redis with a 60-second TTL, then send it.
4. When a product is changed or deleted, delete its key so no stale data is served.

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

```bash
go get github.com/redis/go-redis/v9
```

New config: the Redis address, and the cache TTL:

In `config.yaml`: add 4 lines.

**Where:** the `redis:` section and the `cache:` section · insert after line 8

**After**

```yaml:add=3-6
  max_idle_conns: 10 # idle connections kept for reuse
  conn_max_lifetime: 30m # a connection is replaced after 30 minutes
redis:
  addr: "localhost:6379"
cache:
  ttl: 60s # how long one product stays in Redis
```

The full explanation of cache patterns is in [Caching Concepts](#caching--pengantar).

## Step 16: config

`config.go` gets two new structs, matching the two new sections in `config.yaml`. `Validate` from step 15 also gets two new rules, so an empty Redis address or a TTL that is too small is caught at start:

In `internal/config/config.go`: add 12 lines.

**Where:** struct `Config` · insert after line 17

**After**

```go:add=3-4
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
	Redis    RedisConfig    `mapstructure:"redis"`
	Cache    CacheConfig    `mapstructure:"cache"`
}
```

**Where:** struct `DatabaseConfig`, new struct `RedisConfig`, struct `CacheConfig` · insert after line 29

**After**

```go:add=3-10
	MaxIdleConns    int           `mapstructure:"max_idle_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"` // "30m" becomes 30 * time.Minute automatically
}

type RedisConfig struct {
	Addr string `mapstructure:"addr"`
}

type CacheConfig struct {
	TTL time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
}
```

**Where:** method `Config.Validate` · insert after line 69

**After**

```go:add=3-4
		"database.max_idle_conns must be between 0 and max_open_conns (got %d)", c.Database.MaxIdleConns)
	check(c.Database.ConnMaxLifetime > 0, "database.conn_max_lifetime must be more than 0 (got %s)", c.Database.ConnMaxLifetime)
	check(c.Redis.Addr != "", "redis.addr is required")
	check(c.Cache.TTL >= time.Second, "cache.ttl must be at least 1s (got %s)", c.Cache.TTL)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

## Step 16: service (1/3)

The service now holds a Redis client (the connector to Redis) and the cache settings:

```go
// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg}
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}
```

`cacheKey(1)` produces the key `"product:1"`.

## Step 16: service (2/3)

```go
// Get uses the cache-aside pattern: check Redis first, and only on a miss go to the database.
// hit is true when the data came from Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		log.Printf("cache get %s: %v", key, err) // Redis is in trouble: still serve from the database
	}

	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return p, false, nil
}
```

- The top part: try to fetch from Redis. If that works, turn the JSON back into a `Product` (`json.Unmarshal`) and return it with `hit = true`.
- `redis.Nil` is not a real error, it means "the key isn't there yet".
- If Redis is down or slow, we only log it and still fetch from the database. **A cache must never take the API down with it.**
- The bottom part: fetch from the database, turn it into JSON (`json.Marshal`), then store it in Redis with the TTL (`s.cfg.TTL`).
- `Get` now also returns `hit`, so the handler can tell the client.

## Step 16: service (3/3)

```go
// forget deletes the cache so the next GET reads fresh data
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}
```

- `forget` deletes the cache key of one product.
- After an update or delete succeeds in the database, `forget` is called. The next GET is a MISS and reads the fresh data.

## Step 16: handler

The `get` handler adds an `X-Cache` header holding `HIT` or `MISS`, so we can see where the data came from:

In `internal/handler/product.go`: add 5 lines, change 1 line.

**Where:** method `ProductHandler.get` · lines 51–55

**Before**

```go:del=3
		return
	}
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

**After**

```go:add=3,8-12
		return
	}
	p, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // makes it easy to see where the data came from
	c.JSON(http.StatusOK, p)
}
```

## Step 16: main.go

In `main.go`, the Redis client is created and passed to the service. `Ping` makes sure Redis can be reached at start:

In `cmd/api/main.go`: add 6 lines, change 1 line.

**Where:** the `import` block · insert after line 7

**After**

```go:add=2
	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
```

**Where:** function `main` · lines 42–43

**Before**

```go:del=4
	}

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo)
	h := handler.NewProductHandler(svc)
```

**After**

```go:add=3-7,9
	}

	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
	}

	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
```

## Step 16: run and try it (1/2)

Start Redis and PostgreSQL, then `go run ./cmd/api`. The `X-Cache` header is visible when curl uses `-i`. The first response, in full:

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}
```

In the table, `created_at` and `updated_at` are shortened to `...`:

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | `MISS` | `{"id":1,"name":"Kopi","price":20000,...}` |
| `GET /products/1` | 200 | `HIT` | the same |
| `GET /products/3` | 200 | `MISS` | `{"id":3,"name":"Susu Coklat","price":21000,...}` |
| `PUT /products/3` `{"name":"Susu Coklat","price":23000}` | 200 | | `{"id":3,"name":"Susu Coklat","price":23000,...}` |
| `GET /products/3` | 200 | `MISS` | `{"id":3,"name":"Susu Coklat","price":23000,...}` |
| `GET /products/3` | 200 | `HIT` | the same |

How to read the results:

- `MISS` then `HIT` for the same request: the first request fills Redis, the second is answered from Redis.
- After the PUT, `MISS` again with the new price: the old key was deleted, so there is no stale data.

## Step 16: run and try it (2/2)

Redis contents, seen with `redis-cli` (Redis's terminal program):

| Command | Result |
| --- | --- |
| `GET product:1` | `{"id":1,"name":"Kopi","price":20000,...}` |
| `TTL product:1` | `60` |
| `EXISTS product:3` (after the PUT) | `0` |

- `GET product:1` shows the product JSON stored in Redis.
- `TTL product:1` = `60`: the time left, in seconds.
- `EXISTS product:3` = `0` after the PUT: the key has been deleted.

Then we stopped Redis. `GET /products/2` still answers **200** with `X-Cache: MISS`, and the log says:

```text
2026/12/29 14:23:26 cache get product:2: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:23:27 cache set product:2: dial tcp 127.0.0.1:16390: connect: connection refused
```

`connection refused` means Redis can't be reached. But the status is still 200: the cache only speeds things up, it isn't required.

## Step 16: a lighter load on the database

The read-count experiment from step 15, repeated with the step 16 code (Redis emptied first with `redis-cli flushall`):

| Code | `total_reads` before | after 100 GETs | Increase |
| --- | --- | --- | --- |
| step 15 | 362 | 462 | 100 |
| step 16 | 467 | 468 | 1 |

Look at the "Increase" column: from 100 down to 1. Only the first request (`MISS`) reads the database. The other 99 are answered by Redis.

## Step 16: data can go stale

The cache is cleared when a product is changed **through the API**. What if the data is changed directly in the database, for example by an admin in psql?

```sql
UPDATE products SET price = 30000 WHERE id = 1;
```

| When | `X-Cache` | Response |
| --- | --- | --- |
| before the UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000,...}` |
| right after the UPDATE | `HIT` | `{"id":1,"name":"Kopi","price":20000,...}`, the old price |
| 60 seconds later | `MISS` | `{"id":1,"name":"Kopi","price":30000,...}` |

Look at the second row: the price in the database is already 30000, but the API still answers 20000 from the cache. Cached data can be **stale** for up to the TTL.

That is the price we accept for speed, and the TTL caps it at 60 seconds. The rule: change data through the API. If the data must always be exact, lower the TTL. (After this experiment we set the price back to 20000.)

## Step 16: but something is still missing

A Redis that is **down** is already safe: the connection is refused right away, and the API falls back to the database. What about a Redis that is **stuck**, where the process is still alive but doesn't answer? For the experiment we froze Redis with `kill -STOP` (like a Redis that hangs), then sent two GETs one after the other. The duration is curl's `time_total`:

| Request | Status | Duration |
| --- | --- | --- |
| `GET /products/1` | 200 | 13.722041 seconds |
| `GET /products/2` | 200 | 9.154636 seconds |

```text
2026/12/29 14:25:28 cache get product:1: i/o timeout
2026/12/29 14:25:39 cache set product:1: i/o timeout
2026/12/29 14:25:37 cache get product:2: i/o timeout
2026/12/29 14:25:42 cache set product:2: i/o timeout
```

The result is still 200, but every request waits **more than 9 seconds**, even though the database is healthy. `i/o timeout` shows up because go-redis uses long default time limits (several seconds per command, plus retries). Our client gave up long before that.

In step 17 we give Redis **short time limits**: if Redis doesn't answer quickly, use the database right away.

**Now our API can** serve product GETs from Redis, and keep working even when Redis is down.

## Step 17: Redis time limits

In this step you will give Redis short time limits, so a stuck Redis doesn't slow the API down with it.

**What it is for:** the cache only speeds things up. If Redis doesn't answer quickly, it is better to **give up fast** and read from the database than to make the client wait over ten seconds like at the end of step 16.

**Problem:** our Redis client uses go-redis's long default time limits. A stuck Redis makes every request wait more than 9 seconds.

There are three time limits we set:

| Time limit | Meaning | Our value |
| --- | --- | --- |
| `dial_timeout` | the longest time to **open a connection** to Redis | `1s` |
| `read_timeout` | the longest time to **wait for Redis's answer** to one command | `200ms` |
| `write_timeout` | the longest time to **send** one command to Redis | `200ms` |

Normally Redis answers in less than 1 millisecond, so 200ms is already very generous.

In `config.yaml`: add 3 lines.

**Where:** the `redis:` section · insert after line 10

**After**

```yaml:add=3-5
redis:
  addr: "localhost:6379"
  dial_timeout: 1s # time limit for opening a connection
  read_timeout: 200ms # time limit for waiting for Redis to answer
  write_timeout: 200ms # time limit for sending a command
cache:
  ttl: 60s # how long one product stays in Redis
```

## Step 17: config and main.go

`RedisConfig` gets three new fields, and `Validate` makes sure their values are more than 0:

In `internal/config/config.go`: add 5 lines, change 1 line.

**Where:** struct `RedisConfig` · line 35

**Before**

```go:del=2
type RedisConfig struct {
	Addr string `mapstructure:"addr"`
}
```

**After**

```go:add=2-5
type RedisConfig struct {
	Addr         string        `mapstructure:"addr"`
	DialTimeout  time.Duration `mapstructure:"dial_timeout"`
	ReadTimeout  time.Duration `mapstructure:"read_timeout"`
	WriteTimeout time.Duration `mapstructure:"write_timeout"`
}
```

**Where:** method `Config.Validate` · insert after line 80

**After**

```go:add=3-4
	check(c.Database.ConnMaxLifetime > 0, "database.conn_max_lifetime must be more than 0 (got %s)", c.Database.ConnMaxLifetime)
	check(c.Redis.Addr != "", "redis.addr is required")
	check(c.Redis.DialTimeout > 0 && c.Redis.ReadTimeout > 0 && c.Redis.WriteTimeout > 0,
		"redis.dial_timeout, read_timeout, and write_timeout must be more than 0")
	check(c.Cache.TTL >= time.Second, "cache.ttl must be at least 1s (got %s)", c.Cache.TTL)
	return errors.Join(errs...) // nil if there are no mistakes
```

In `main.go`, the values are passed on to `redis.Options`:

In `cmd/api/main.go`: add 6 lines, change 1 line.

**Where:** function `main` · line 43

**Before**

```go:del=3
	}

	rdb := redis.NewClient(&redis.Options{Addr: cfg.Redis.Addr})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
```

**After**

```go:add=3-9
	}

	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Redis.Addr,
		// the cache only speeds things up: better to give up fast and go to the database
		DialTimeout:  cfg.Redis.DialTimeout,
		ReadTimeout:  cfg.Redis.ReadTimeout,
		WriteTimeout: cfg.Redis.WriteTimeout,
	})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		log.Fatalf("redis: %v", err)
```

The service doesn't change at all: it still logs the error and falls back to the database. The difference is that the error now arrives much sooner.

## Step 17: run and try it

The same experiment as at the end of step 16: Redis is frozen with `kill -STOP`, then two GETs are sent one after the other.

| Request | Status | Step 16 | Step 17 |
| --- | --- | --- | --- |
| `GET /products/1` | 200 | 13.722041 seconds | 0.610449 seconds |
| `GET /products/2` | 200 | 9.154636 seconds | 0.410994 seconds |

```text
2026/12/29 14:26:04 cache get product:1: i/o timeout
2026/12/29 14:26:04 cache set product:1: i/o timeout
2026/12/29 14:26:04 cache get product:2: i/o timeout
2026/12/29 14:26:04 cache set product:2: i/o timeout
```

How to read the results:

- The status is still 200: the data comes from the database.
- The duration drops from over ten seconds to under 1 second. Each Redis command (`get`, then `set`) gives up after about 200ms.
- All four log lines have the same time (`14:26:04`): Redis is abandoned quickly.

## Step 17: but something is still missing

We started Redis again, then sent `GET /products/1`, `/products/2`, and `/products/3`. Redis afterwards:

| Command | Result |
| --- | --- |
| `TTL product:1` | `60` |
| `TTL product:2` | `60` |
| `TTL product:3` | `60` |

The first gap: all keys were made at the same time with **exactly the same** TTL, so they also all disappear in the same second. At that moment every request moves to the database at once.

The second gap is the key name. Redis is often shared by several apps. Imagine another app also uses the key `product:1`:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -s -i 127.0.0.1:8080/products/1
```

| `X-Cache` | Response |
| --- | --- |
| `HIT` | `{"id":0,"name":"Laptop","price":9000000}` |

Our shop API now sells a Laptop with `id` 0! The name `product:1` is too generic. The same problem happens if the `Product` struct changes one day: old cache entries (the old shape) are still read as if they had the new shape.

In step 18 the key gets a **prefix and a version** (`toko:product:v1:1`), and the TTL gets a bit of randomness.

**Now our API can** stay fast even when Redis is stuck, because Redis is abandoned after 200ms.

## Step 18: safer key names and TTLs

In this step you will fix two small things in the cache: the key name, and the TTL.

**What it is for:** a key that clearly belongs to someone doesn't clash with other apps, and a slightly random TTL keeps keys from disappearing all at once.

**Problem:** at the end of step 17, our key `product:1` was overwritten by another app, and every key had a TTL of exactly 60 seconds.

The two fixes:

| Fix | Example | What it is for |
| --- | --- | --- |
| an app-name **prefix** | `toko:` | the shop's keys don't clash with other apps in the same Redis |
| a **version** of the data shape | `v1` | if the `Product` struct changes, just bump it to `v2`. The old keys are no longer read, and they disappear by themselves when their TTL runs out |
| **jitter** (a small random extra) on the TTL | 60 to 66 seconds | keys made at the same time don't disappear in the same second |

All the changes are in the service's `product.go`:

In `internal/service/product.go`: add 10 lines, change 2 lines.

**Where:** the `import` block · line 9

**After**

```go:add=3,5
	"fmt"
	"log"
	"math/rand/v2"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
```

**Where:** function `cacheKey` and method `ProductService.ttl` · lines 29–30

**Before**

```go:del=4
}

func cacheKey(id int64) string {
	return fmt.Sprintf("product:%d", id)
}
```

**After**

```go:add=3-4,6-12
}

// cacheKey: app prefix + version of the data shape. When the Product struct changes,
// bump v1 to v2, so old cache entries are no longer read.
func cacheKey(id int64) string {
	return fmt.Sprintf("toko:product:v1:%d", id)
}

// ttl: the TTL from config plus up to 10% random, so keys created
// at the same time do not expire in the same second.
func (s *ProductService) ttl() time.Duration {
	return s.cfg.TTL + rand.N(s.cfg.TTL/10)
}
```

**Where:** method `ProductService.Get` · line 56

**Before**

```go:del=3
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.cfg.TTL).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
```

**After**

```go:add=3
	}
	if b, err := json.Marshal(p); err == nil {
		if err := s.cache.Set(ctx, key, b, s.ttl()).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
```

## Step 18: the code explained

```go
// cacheKey: app prefix + version of the data shape. When the Product struct changes,
// bump v1 to v2, so old cache entries are no longer read.
func cacheKey(id int64) string {
	return fmt.Sprintf("toko:product:v1:%d", id)
}

// ttl: the TTL from config plus up to 10% random, so keys created
// at the same time do not expire in the same second.
func (s *ProductService) ttl() time.Duration {
	return s.cfg.TTL + rand.N(s.cfg.TTL/10)
}
```

- `cacheKey(1)` now produces `"toko:product:v1:1"`.
- `rand.N(n)` (from `math/rand/v2`) gives a random number from 0 up to, but not including, `n`. With a 60-second TTL, `s.cfg.TTL/10` = 6 seconds, so the final TTL is between 60 and 66 seconds.
- `Set` now uses `s.ttl()`, not `s.cfg.TTL` directly.

## Step 18: run and try it

Redis was emptied, then we sent `GET /products/1`, `/products/2`, and `/products/3`. Redis contents, seen with `redis-cli --scan` (lists every key):

```text
toko:product:v1:2
toko:product:v1:1
toko:product:v1:3
```

| Command | Result |
| --- | --- |
| `TTL toko:product:v1:1` | `64` |
| `TTL toko:product:v1:2` | `63` |
| `TTL toko:product:v1:3` | `66` |

Then the "other app" experiment from step 17, repeated:

```bash
redis-cli SET product:1 '{"name":"Laptop","price":9000000}'
curl -s -i 127.0.0.1:8080/products/1
```

| `X-Cache` | Response |
| --- | --- |
| `HIT` | `{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}` |

How to read the results:

- Every key starts with `toko:product:v1:`.
- The TTLs differ (64, 63, 66), even though the keys were made almost at the same time.
- The other app's `product:1` no longer gets in the way: the API still answers Kopi from its own key, `toko:product:v1:1`.

## Step 18: but something is still missing

What about a product that **doesn't exist**? The read-count experiment from step 15, this time for `GET /products/999`:

| `total_reads` before | after 100 GETs | Increase |
| --- | --- | --- |
| 483 | 583 | 100 |

Two GETs for product 999 are both answered `404 Not Found` with the body `{"error":{"code":"not_found","message":"product not found"}}`, and `redis-cli --scan` afterwards is empty.

Look at the "Increase" column: 100 requests, 100 trips to the database. Only products that **exist** are kept in the cache. A prankster (or a buggy program) can keep asking for an id that doesn't exist, and every one of those requests goes straight to the database.

In step 19 we also remember "this product doesn't exist", just for a short while.

**Now our API can** share Redis with other apps without clashing, and its keys don't disappear all at once.

## Step 19: remembering products that don't exist

In this step you will store a "this product doesn't exist" mark in Redis, just for a short while.

**What it is for:** requests for an id that doesn't exist are answered from Redis too, so they can't be used to flood the database. This technique is called **negative caching** (keeping a "doesn't exist" answer in the cache).

**Problem:** at the end of step 18, 100 requests to `/products/999` meant 100 trips to the database.

How it works:

1. If the database answers "doesn't exist", store the value `-` under that product's key.
2. Its TTL is **short** (10 seconds): if the product was just created, we don't want to answer 404 for too long.
3. When a new product is created, its key is deleted, so the "doesn't exist" mark disappears right away.

This short TTL goes into the config:

In `config.yaml`: add 1 line.

**Where:** the `cache:` section · insert after line 15

**After**

```yaml:add=3
cache:
  ttl: 60s # how long one product stays in Redis
  negative_ttl: 10s # how long "product does not exist" is remembered
```

In `internal/config/config.go`: add 2 lines, change 1 line.

**Where:** struct `CacheConfig` · line 42

**Before**

```go:del=2
type CacheConfig struct {
	TTL time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
}
```

**After**

```go:add=2-3
type CacheConfig struct {
	TTL         time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
	NegativeTTL time.Duration `mapstructure:"negative_ttl"`
}
```

**Where:** method `Config.Validate` · insert after line 86

**After**

```go:add=3
		"redis.dial_timeout, read_timeout, and write_timeout must be more than 0")
	check(c.Cache.TTL >= time.Second, "cache.ttl must be at least 1s (got %s)", c.Cache.TTL)
	check(c.Cache.NegativeTTL > 0, "cache.negative_ttl must be more than 0 (got %s)", c.Cache.NegativeTTL)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

## Step 19: service (1/2)

```go
// notFound: the cache value for a product that does not exist
const notFound = "-"
```

```go
// Get uses the cache-aside pattern: check Redis first, and only on a miss go to the database.
// hit is true when the data came from Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		if string(b) == notFound { // looked up before, and it really does not exist
			return model.Product{}, true, model.ErrNotFound
		}
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		log.Printf("cache get %s: %v", key, err) // Redis is in trouble: still serve from the database
	}

	p, err := s.repo.Get(ctx, id)
	if errors.Is(err, model.ErrNotFound) {
		// store a short "does not exist" mark, so the same id stops going to the database
		s.save(ctx, key, notFound, s.cfg.NegativeTTL)
		return model.Product{}, false, err
	}
	if err != nil {
		return model.Product{}, false, err
	}
	if b, err := json.Marshal(p); err == nil {
		s.save(ctx, key, b, s.ttl())
	}
	return p, false, nil
}
```

- On a HIT, if the value is `-`, return `model.ErrNotFound` right away. `hit` is still `true`: this 404 answer comes from Redis.
- When the database answers `ErrNotFound`, the `-` mark is stored with `NegativeTTL` (10 seconds).
- Products that exist are still stored with `s.ttl()` (60 to 66 seconds).

## Step 19: service (2/2)

Storing into Redis now happens in two places, so it moves into a small function, `save`:

```go
// save stores into Redis. On failure just log it: the cache only speeds things up.
func (s *ProductService) save(ctx context.Context, key string, value any, ttl time.Duration) {
	if err := s.cache.Set(ctx, key, value, ttl).Err(); err != nil {
		log.Printf("cache set %s: %v", key, err)
	}
}
```

`Create` now calls `forget` too:

```go
func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, p.ID) // delete the "does not exist" mark for this id, if it was looked up before
	return p, nil
}
```

Without this line, a new product with id 4 could still be answered with 404 for 10 seconds, if id 4 was looked up before the product was created.

## Step 19: handler

The `X-Cache` header is now set **before** the error check, so a 404 answer also tells whether it came from Redis:

In `internal/handler/product.go`: add 5 lines, remove 5 lines.

**Where:** method `ProductHandler.get` · lines 52–60

**Before**

```go:del=7-11
	}
	p, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		failErr(c, err)
		return
	}
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // makes it easy to see where the data came from
	c.JSON(http.StatusOK, p)
}
```

**After**

```go:add=3-7
	}
	p, hit, err := h.svc.Get(c.Request.Context(), id)
	status := "MISS"
	if hit {
		status = "HIT"
	}
	c.Header("X-Cache", status) // set first, so a 404 from the cache shows it too
	if err != nil {
		failErr(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

## Step 19: run and try it (1/2)

Redis was emptied first.

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/999` | 404 | `MISS` | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/999` | 404 | `HIT` | the same |

| `redis-cli` command | Result |
| --- | --- |
| `GET toko:product:v1:999` | `-` |
| `TTL toko:product:v1:999` | `10` |

- The second GET for product 999 is answered from Redis (`HIT`), without touching the database.
- The key holds `-`, with a 10-second TTL.

## Step 19: run and try it (2/2)

Now a product that doesn't exist yet, and is then created:

| Request | Status | `X-Cache` | Response |
| --- | --- | --- | --- |
| `GET /products/4` | 404 | `MISS` | (the key `toko:product:v1:4` holds `-`) |
| `POST /products` `{"name":"Roti","price":12000}` | 201 | | `{"id":4,"name":"Roti","price":12000,...}` |
| `GET /products/4` | 200 | `MISS` | `{"id":4,"name":"Roti",...}` |

Look at the last row: `200` with `MISS`, not `404` with `HIT`. `Create` already deleted the `-` mark, so the new product shows up right away.

The read-count experiment for `GET /products/999`, repeated (Redis emptied first):

| Code | `total_reads` before | after 100 GETs | Increase |
| --- | --- | --- | --- |
| step 18 | 483 | 583 | 100 |
| step 19 | 587 | 588 | 1 |

From 100 down to 1: only the first request asks the database.

## Step 19: but something is still missing

One more situation: the cache is **empty**, and many requests for the same product arrive **at the same time**. For example right after a popular product's key disappeared because its TTL ran out.

For the experiment we locked the `products` table for 3 seconds (like a busy database), then sent 100 `GET /products/1` requests at once. The result: 100 times `200`. Then we counted the `SLOW SQL` lines in GORM's log (GORM writes this line for queries slower than 200ms):

```text
SLOW SQL lines: 100
```

One of them:

```text
2026/12/29 14:29:46 .../internal/repository/gorm.go:36 SLOW SQL >= 200ms
[2507.650ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

100 requests, **100 identical queries** to the database. They were all a MISS at the same moment, so they all went to the database before any of them could fill Redis. This is called a **cache stampede** (like a herd all running at one door).

In step 20 simultaneous requests for the same key are merged into **one** query.

**Now our API can** answer ids that don't exist from Redis, without loading the database again and again.

## Step 20: singleflight

In this step you will merge many simultaneous MISSes for the same product into one query.

**What it is for:** when a popular product's key disappears, the database is asked only **once**. Other requests arriving at the same moment wait for that query's result.

**Problem:** at the end of step 19, 100 simultaneous requests for product 1 caused 100 identical queries.

The tool is called **singleflight**, from the `golang.org/x/sync` package (an official package from the Go team, outside the standard library):

```bash
go get golang.org/x/sync
```

| Without singleflight | With singleflight |
| --- | --- |
| 100 simultaneous MISSes = 100 queries | 100 simultaneous MISSes = 1 query, the other 99 requests wait for its result |

Imagine 100 people asking the cashier the price of the same item. The cashier checks the storeroom just once, then tells the answer to everyone who is waiting.

`ProductService` gets one new field:

```go
// ProductService: the product business rules. Knows nothing about HTTP or Gin.
type ProductService struct {
	repo  repository.ProductRepository
	cache *redis.Client
	cfg   config.CacheConfig
	group singleflight.Group // merges simultaneous MISSes for the same key
}
```

A `singleflight.Group` is ready to use without filling anything in, so `NewProductService` doesn't change.

## Step 20: service

The MISS part of `Get` now goes through singleflight:

```go
	// MISS: other requests for the same id wait for this ONE query only
	ch := s.group.DoChan(key, func() (any, error) {
		// WithoutCancel: if the first request is canceled, the ones waiting still get a result
		return s.load(context.WithoutCancel(ctx), key, id)
	})
	select {
	case res := <-ch:
		if res.Err != nil {
			return model.Product{}, false, res.Err
		}
		return res.Val.(model.Product), false, nil
	case <-ctx.Done(): // this request itself was canceled or ran out of time
		return model.Product{}, false, ctx.Err()
	}
}
```

- `DoChan(key, fn)`: if nobody is fetching this `key` yet, `fn` runs. If someone already is, this request does **not** run `fn` again, but waits for the same result.
- The result is sent through the **channel** `ch`. `select` waits for whichever comes first: the result arrives, or this request itself is canceled (`ctx.Done()`), for example because the client closed the connection.
- `context.WithoutCancel(ctx)`: the shared query is not canceled when the **first** request is canceled. The other requests that are waiting still get a result.

## Step 20: load

The old MISS code moves into the `load` function. The only difference is the return values: no `hit`, because a result from `load` is always a MISS:

```go
// load reads from the database, then stores it in Redis.
// Through singleflight, load runs only once for many simultaneous requests.
func (s *ProductService) load(ctx context.Context, key string, id int64) (model.Product, error) {
	p, err := s.repo.Get(ctx, id)
	if errors.Is(err, model.ErrNotFound) {
		// store a short "does not exist" mark, so the same id stops going to the database
		s.save(ctx, key, notFound, s.cfg.NegativeTTL)
		return model.Product{}, err
	}
	if err != nil {
		return model.Product{}, err
	}
	if b, err := json.Marshal(p); err == nil {
		s.save(ctx, key, b, s.ttl())
	}
	return p, nil
}
```

Because `load` runs once for all the waiting requests, the `-` mark (negative caching from step 19) is also stored only once.

## Step 20: run and try it

The same experiment as at the end of step 19: Redis emptied, the table locked for 3 seconds, then 100 simultaneous `GET /products/1` requests.

| Code | Result of 100 requests | `SLOW SQL` lines |
| --- | --- | --- |
| step 19 | 100 times `200` | 100 |
| step 20 | 100 times `200` | 1 |

The only `SLOW SQL` line in step 20:

```text
[3001.272ms] [rows:1] SELECT * FROM "products" WHERE "products"."id" = 1 ORDER BY "products"."id" LIMIT 1
```

Look at the number in the last column: from 100 down to **1**. Every request still gets its product (100 times `200`), but the database is asked only once. That query waited about 3 seconds for the table lock (`3001.272ms`), and the other 99 requests waited for its result together.

## Step 20: but something is still missing

Our cache is complete now. The next gap is in the **log**. This is the Gin log for three GETs of product 1 (`MISS`, `HIT`, `HIT`), then two GETs of product 999 (`MISS`, `HIT`):

```text
[GIN] 2026/12/29 - 14:30:23 | 200 |   2.37ms |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 200 | 432.509µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 200 | 778.296µs |             ::1 | GET      "/products/1"
[GIN] 2026/12/29 - 14:30:23 | 404 |   2.88ms |             ::1 | GET      "/products/999"
[GIN] 2026/12/29 - 14:30:23 | 404 | 463.985µs |             ::1 | GET      "/products/999"
```

Look at the duration column: the `MISS` requests took about 2ms, the `HIT` requests under 1ms.

This log comes from the `Logger` that `gin.Default()` attaches. Its shape is fixed: we can't add information (for example a request ID) or change the format. For that we need to understand **middleware**.

In step 21 we write our own logger middleware.

**Now our API can** serve many simultaneous requests for the same product with just one query.

## Step 21: our first middleware

In this step you will write your first middleware: a logger of your own.

**Middleware** is code that runs for every request, before and after the handler. Like a security guard at the restaurant door: every guest passes the guard before meeting the waiter, and passes again on the way out.

**What it is for:** middleware puts code that is the same for **every** request in one place. For example logging, giving a request an ID, or rejecting a request. The handler doesn't need to know anything about it.

**Problem:** so far `gin.Default()` has attached two built-in middleware: `Logger` (colored logs in the terminal) and `Recovery` (catches panics). We use them without knowing how they work, and we can't control what the log contains.

In this step we write the simplest **logger of our own**, with plain `log.Printf`:

```go
// Logger logs one line for every request: method, path, status, and duration.
func Logger() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now() // 1. runs BEFORE the handler

		c.Next() // 2. run the handler

		// 3. runs AFTER the handler: the status and duration are known
		log.Printf("%s %s -> %d (%v)", c.Request.Method, c.Request.URL.Path, c.Writer.Status(), time.Since(start))
	}
```

The comments 1, 2, 3 in the code show the order things run in. The next slide explains it.

## Step 21: how `c.Next()` works

Middleware is a `func(c *gin.Context)` function, just like a handler. The difference is `c.Next()`:

| Part | When it runs | Example in `Logger` |
| --- | --- | --- |
| code **before** `c.Next()` | when the request comes in | note the start time |
| `c.Next()` | runs the next middleware and the handler | the product handler does its work |
| code **after** `c.Next()` | when the handler has finished | the status and duration are known |

That is why `c.Writer.Status()` (the response status) is only useful **after** `c.Next()`. Before the handler runs, there is no status yet. `time.Since(start)` measures how long it took since the start time.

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

In `main.go`, `gin.Default()` is replaced by `gin.New()` (an empty router), and we attach the middleware ourselves with `r.Use`:

In `cmd/api/main.go`: add 3 lines, change 1 line.

**Where:** the `import` block · insert after line 13

**After**

```go:add=3
	"toko/internal/config"
	"toko/internal/handler"
	"toko/internal/middleware"
	"toko/internal/migrations"
	"toko/internal/repository"
```

**Where:** function `main` · line 58

**Before**

```go:del=3
	h := handler.NewProductHandler(svc)

	r := gin.Default()
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

**After**

```go:add=3-5
	h := handler.NewProductHandler(svc)

	r := gin.New() // empty, no built-in middleware
	// same order as gin.Default(): Logger first, then Recovery
	r.Use(middleware.Logger(), gin.Recovery())
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

| Way | Middleware attached |
| --- | --- |
| `gin.Default()` | `gin.Logger()` + `gin.Recovery()` |
| `gin.New()` | none, we attach our own |

- `r.Use(...)` attaches middleware for every route.
- The order in `r.Use` matters: what is attached first sits on the **outside**, like the layers of an onion. `Logger` is outside `Recovery`, so a request that panics is still logged (with status 500).
- `r.Use` must also be called **before** the routes are registered.

## Step 21: run and try it

```bash
curl localhost:8080/products
curl localhost:8080/products/99
curl -X POST localhost:8080/products -d '{"name":""}'
curl localhost:8080/nope
```

The log in the server terminal, one line per request:

```text
2026/12/29 14:30:58 GET /products -> 200 (2.472694ms)
2026/12/29 14:30:58 GET /products/99 -> 404 (2.676909ms)
2026/12/29 14:30:58 POST /products -> 400 (151.788µs)
2026/12/29 14:30:58 GET /nope -> 404 (851ns)
```

- Each line holds the method, the path, the status after the `->`, and the duration. This is the format we wrote in `log.Printf`.
- `GET /nope` is logged too, even though the route doesn't exist. Middleware attached with `r.Use` (global middleware) also runs for 404 requests.

The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 21: but something is still missing

Two different clients, Budi and Ani, both ask for a product that doesn't exist (`-A` changes the app name curl sends):

```bash
curl -s -A budi localhost:8080/products/98
curl -s -A ani localhost:8080/products/98
```

The server log (GORM's log lines hidden):

```text
2026/12/29 14:30:58 GET /products/98 -> 404 (1.562296ms)
2026/12/29 14:30:58 GET /products/98 -> 404 (549.121µs)
```

If Ani reports "I just got a 404", which line is hers? **There is no way to tell.** The two lines are identical apart from the duration. Free-text log lines like these are also hard to search and to process with a program.

In step 22 every request gets an **ID** that is also sent to the client, and the log is written with `slog`.

**Now our API can** run our own code before and after every handler.

## Step 22: request ID

In this step you will give every request a unique number, and write a tidy log.

**Problem:** step 21's log is plain text. With thousands of requests per minute, when a client reports "I just got an error", we can't tell which log line is theirs.

The fix has two parts:

1. **Request ID:** every request gets a unique ID, like a queue ticket number. The ID is sent to the client in the `X-Request-ID` header and written in the log.
2. **Structured logs** with `log/slog` (built into Go): every value has a name (`status=404`), so it is easy to search and easy for programs to read.

```go
// RequestID gives every request an ID. If the client already sent an
// X-Request-ID header, that ID is used; otherwise a random ID is made.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if id == "" || len(id) > 64 { // don't trust the client's ID: limit its length
			b := make([]byte, 8)
			rand.Read(b)
			id = hex.EncodeToString(b) // 16 hex characters
		}
		c.Set("request_id", id)      // for the logger and handlers
		c.Header("X-Request-ID", id) // for the client, set BEFORE c.Next()
		c.Next()
	}
}
```

- If the client already sent an `X-Request-ID` (at most 64 characters), that ID is used. If not, the server makes a random ID.
- `c.Set("request_id", id)` stores the ID in the request's context, so other middleware can read it.
- The header is set **before** `c.Next()`. Once the handler writes the body, the headers are already sent and can't be added to.

## Step 22: a logger with slog

```go
// Logger writes one structured log line (key=value) for every request.
func Logger(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		c.Next()

		status := c.Writer.Status()
		level := slog.LevelInfo // 2xx and 3xx
		if status >= 500 {
			level = slog.LevelError
		} else if status >= 400 {
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"route", c.FullPath(), // route pattern, e.g. /products/:id
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // set by the RequestID middleware
		)
	}
}
```

- `route` holds the route **pattern** (`/products/:id`), not the real path (`/products/2`). That makes the log easy to group by endpoint.
- The **log level** is how important a log line is. Here the level follows the status: 2xx (success) `INFO`, 4xx (client mistake) `WARN`, 5xx (server mistake) `ERROR`.
- `c.GetString("request_id")` reads the value `RequestID` stored with `c.Set`.

## Step 22: main.go

In `cmd/api/main.go`: add 4 lines, change 2 lines.

**Where:** the `import` block · insert after line 5

**After**

```go:add=3-4
	"context"
	"log"
	"log/slog"
	"os"

	"github.com/gin-gonic/gin"
```

**Where:** function `main` · lines 59–61

**Before**

```go:del=4-5
	h := handler.NewProductHandler(svc)

	r := gin.New() // empty, no built-in middleware
	// same order as gin.Default(): Logger first, then Recovery
	r.Use(middleware.Logger(), gin.Recovery())
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

**After**

```go:add=3-4,6-7
	h := handler.NewProductHandler(svc)

	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format

	r := gin.New() // empty, no built-in middleware
	// RequestID first, so the ID exists when Logger writes the log
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

- `slog.NewTextHandler(os.Stdout, nil)` creates a logger that writes to the terminal in `name=value` format.
- `RequestID` is attached first, so the ID already exists when `Logger` writes the log at the end of the request.

## Step 22: run and try it

| Request | `X-Request-ID` header in the response |
| --- | --- |
| `GET /products/2` | `e7df8e43f6189b6b` (made by the server) |
| `GET /products/99` with the header `X-Request-ID: abc-123` | `abc-123` (from the client) |

The log in the server terminal:

```text
time=2026-12-29T14:31:09.840+07:00 level=INFO msg=request method=GET path=/products/2 route=/products/:id status=200 latency=3.279688ms request_id=e7df8e43f6189b6b
time=2026-12-29T14:31:09.850+07:00 level=WARN msg=request method=GET path=/products/99 route=/products/:id status=404 latency=1.864276ms request_id=abc-123
time=2026-12-29T14:31:09.856+07:00 level=WARN msg=request method=POST path=/products route=/products status=400 latency=111.003µs request_id=283e4d90e3d3f235
time=2026-12-29T14:31:09.860+07:00 level=WARN msg=request method=GET path=/nope route="" status=404 latency=395ns request_id=9e16c663c05bf510
```

How to read this log:

- Every value has a name: `status=404`, `route=/products/:id`, `request_id=abc-123`.
- The second line uses `request_id=abc-123`, the ID the client sent. A client reporting a problem just gives that ID, and we search the log for `request_id=abc-123`.
- The route `/nope` doesn't exist, so `route=""`.

## Step 22: but something is still missing

The `request` log now carries `request_id`. But what about log lines written **inside** the service? We stopped Redis, then sent `GET /products/3`. The response is `200` with the header `X-Request-Id: 2ea2cf7955950347`. The server log:

```text
redis: 2026/12/29 14:31:10 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:31:10 cache get toko:product:v1:3: dial tcp 127.0.0.1:16390: connect: connection refused
redis: 2026/12/29 14:31:11 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
2026/12/29 14:31:11 cache set toko:product:v1:3: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:31:11.260+07:00 level=INFO msg=request method=GET path=/products/3 route=/products/:id status=200 latency=853.60901ms request_id=2ea2cf7955950347
```

- The `redis: ...` lines are written by the go-redis library itself, not by our code.
- The `cache get` and `cache set` lines are written by our service with `log.Printf`. Neither has a `request_id`, neither has a level, and they look different from the `request` line.

With hundreds of requests per second, we can't tell which request the failed `cache get` belongs to. The service can't write the `request_id` because it knows nothing about Gin (the rule from step 7).

In step 23 the logger that already carries `request_id` is passed along through the **context**, so the service can use it too.

**Now our API can** trace every request in the log with an ID the client knows too.

## Step 23: a logger through the context

In this step you will make the service's log lines carry `request_id` too, in the same format as the `request` log.

**What it is for:** every log line of one request can be found with one `request_id`, from the middleware down to the service.

**Problem:** at the end of step 22, the service's `cache get` and `cache set` lines were written with `log.Printf`, without a `request_id`.

The service already receives `ctx` (the request's context) in every function. So the plan is:

1. The `Logger` middleware makes a logger just for this request, already carrying `request_id`.
2. That logger is **stored** in the request's context.
3. The service takes it back out of `ctx`, without knowing anything about Gin.

Two small functions in the new package `internal/logging` handle storing and taking it out:

```go
package logging

import (
	"context"
	"log/slog"
)

type ctxKey struct{}

// With stores the logger in the context. Any code that receives this ctx can use it.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From takes the logger out of the context. If there is none, it uses the default logger (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```

- `context.WithValue` makes a new context that carries one extra value.
- `ctxKey struct{}` is a key type owned by this package only, so it can never clash with other values in the context.
- `From` never returns `nil`. If there is no logger in the context (for example in a test), `slog.Default()` is used.

## Step 23: the Logger middleware

In `internal/middleware/logger.go`: add 6 lines, change 1 line, remove 1 line.

**Where:** the `import` block · insert after line 7

**After**

```go:add=2-3
	"github.com/gin-gonic/gin"

	"toko/internal/logging"
)
```

**Where:** function `Logger` · insert after line 13

**After**

```go:add=3-6
	return func(c *gin.Context) {
		start := time.Now()
		// a logger just for this request: every line carries request_id automatically
		reqLog := log.With("request_id", c.GetString("request_id")) // set by the RequestID middleware
		// store it in the context, so services can use it too (logging.From)
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), reqLog))
		c.Next()
```

**Where:** function `Logger` · line 23

**Before**

```go:del=3
			level = slog.LevelWarn
		}
		log.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
```

**After**

```go:add=3
			level = slog.LevelWarn
		}
		reqLog.Log(c.Request.Context(), level, "request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
```

**Where:** function `Logger` · line 29

**Before**

```go:del=3
			"status", status,
			"latency", time.Since(start),
			"request_id", c.GetString("request_id"), // set by the RequestID middleware
		)
	}
```

**After**

```go
			"status", status,
			"latency", time.Since(start),
		)
	}
```

- `log.With("request_id", ...)` makes a new logger that **always** adds `request_id` to every line.
- `c.Request.WithContext(...)` replaces the request's context with a context that carries that logger. All the code after it (handler, service, repository) receives this context.
- The `request` log line itself is also written through `reqLog`, so `request_id` no longer needs to be written by hand.

## Step 23: service

The three `log.Printf` calls in the service are replaced with the logger from the context:

In `internal/service/product.go`: add 2 lines, change 3 lines, remove 1 line.

**Where:** the `import` block · line 8

**Before**

```go:del=3
	"errors"
	"fmt"
	"log"
	"math/rand/v2"
	"strings"
```

**After**

```go
	"errors"
	"fmt"
	"math/rand/v2"
	"strings"
```

**Where:** the `import` block · insert after line 16

**After**

```go:add=2
	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
```

**Where:** method `ProductService.Get` · line 66

**Before**

```go:del=3
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		log.Printf("cache get %s: %v", key, err) // Redis is in trouble: still serve from the database
	}
```

**After**

```go:add=3-4
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = the key isn't there yet, which is normal
		// Redis has a problem: log it, then still serve from the database
		logging.From(ctx).Warn("cache get failed", "key", key, "error", err)
	}
```

**Where:** method `ProductService.save` · line 106

**Before**

```go:del=3
func (s *ProductService) save(ctx context.Context, key string, value any, ttl time.Duration) {
	if err := s.cache.Set(ctx, key, value, ttl).Err(); err != nil {
		log.Printf("cache set %s: %v", key, err)
	}
}
```

**After**

```go:add=3
func (s *ProductService) save(ctx context.Context, key string, value any, ttl time.Duration) {
	if err := s.cache.Set(ctx, key, value, ttl).Err(); err != nil {
		logging.From(ctx).Warn("cache set failed", "key", key, "error", err)
	}
}
```

**Where:** method `ProductService.forget` · line 113

**Before**

```go:del=3
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		log.Printf("cache del %d: %v", id, err)
	}
}
```

**After**

```go:add=3
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		logging.From(ctx).Warn("cache delete failed", "id", id, "error", err)
	}
}
```

- `logging.From(ctx).Warn(...)`: level `WARN`, because a Redis failure doesn't fail the request.
- `"key", key, "error", err`: every value has a name, just like the `request` log.
- In `load` (step 20), the context is `context.WithoutCancel(ctx)`. That context still carries the stored values, so the logger is still there.

## Step 23: main.go

In `cmd/api/main.go`: add 7 lines, remove 2 lines.

**Where:** function `main` · insert after line 27

**After**

```go:add=3-9
	}
	gin.SetMode(cfg.Server.Mode)

	var lh slog.Handler = slog.NewTextHandler(os.Stdout, nil) // key=value, easy for humans to read
	if cfg.Server.Mode == "release" {
		lh = slog.NewJSONHandler(os.Stdout, nil) // JSON, easy for log collectors to process
	}
	logger := slog.New(lh)
	slog.SetDefault(logger) // log.Printf and log.Fatalf go through this logger too

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
```

**Where:** function `main` · lines 61–62

**Before**

```go:del=3-4
	h := handler.NewProductHandler(svc)

	logger := slog.New(slog.NewTextHandler(os.Stdout, nil)) // key=value format

	r := gin.New() // empty, no built-in middleware
	// RequestID first, so the ID exists when Logger writes the log
```

**After**

```go
	h := handler.NewProductHandler(svc)

	r := gin.New() // empty, no built-in middleware
	// RequestID first, so the ID exists when Logger writes the log
```

- When `server.mode` = `release`, logs are written as **JSON**. Log collectors (for example on a production server) read JSON more easily than text.
- `slog.SetDefault(logger)` makes this logger the default one. As a result, any `log.Fatalf` after this line (for example when the database can't be opened) also goes through the same logger. That is why the logger is now created earlier, before the database is opened.

## Step 23: run and try it

The same experiment as at the end of step 22: Redis down, then `GET /products/3`. The response is `200` with the header `X-Request-Id: 0aab733d85afdc01`. The server log:

```text
redis: 2026/12/29 14:32:09 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:32:09.381+07:00 level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"
redis: 2026/12/29 14:32:09 pool.go:914: redis: connection pool: failed to dial after 5 attempts: dial tcp 127.0.0.1:16390: connect: connection refused
time=2026-12-29T14:32:09.805+07:00 level=WARN msg="cache set failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp 127.0.0.1:16390: connect: connection refused"
time=2026-12-29T14:32:09.805+07:00 level=INFO msg=request request_id=0aab733d85afdc01 method=GET path=/products/3 route=/products/:id status=200 latency=843.679177ms
```

How to read this log:

- The `cache get failed` and `cache set failed` lines now have a level (`WARN`) and `request_id=0aab733d85afdc01`, the same as the `request` line and the response header.
- Search for `request_id=0aab733d85afdc01`, and all three lines of this request show up at once.
- The `redis: ...` lines are still written by go-redis with its own logger. That is outside our code.

Then the server was started with `APP_SERVER_MODE=release`, and `GET /products/1` was sent. The whole log is just one JSON line:

```text
{"time":"2026-12-29T14:32:11.937253814+07:00","level":"INFO","msg":"request","request_id":"becc6aabd9304253","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":2460971}
```

In `release` mode Gin also doesn't write the `[GIN-debug]` lines. In JSON, `latency` is written in nanoseconds: `2460971` = about 2.46ms.

## Step 23: but something is still missing

Our log is tidy now. Next, look at what the client gets when something goes wrong. For the experiment we temporarily added a `GET /boom` route that calls `panic("demo")` on purpose. The results with the step 23 code:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (route doesn't exist) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

Look at the Body column: none of them is JSON, even though every other answer from our API is JSON.

In step 24 panics, routes that don't exist, and wrong methods are answered with JSON too.

**Now our API can** log from the service with the same `request_id`, and write JSON logs in production.

## Step 24: panic, 404, and 405 in JSON

In this step you will make panics, routes that don't exist, and wrong methods all answer in JSON.

**What it is for:** API clients (a **frontend** such as a website, or a mobile app) always read the response as JSON. If even one kind of error comes in another shape, their JSON-reading code (the parser) fails.

**Problem:** to test this, we temporarily added a route `GET /boom` that calls `panic("demo")` on purpose (this route is not in the final code). The result with step 23's code:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` (panic) | 500 | empty |
| `GET /nope` (no such route) | 404 | `404 page not found` (plain text) |
| `PATCH /products` (wrong method) | 404 | `404 page not found` (plain text) |

Look at the Body column: none of the three is JSON. The last row is also wrong: the path `/products` exists, only the method is wrong. The right answer is **405 Method Not Allowed**.

## Step 24: handlers for panic, 404, 405

Three new functions in `response.go`, all using `fail` so the JSON has the same shape:

```go
// Panic is called by gin.CustomRecovery on a panic. The panic value is already logged
// by Recovery; the client only gets a general message.
func Panic(c *gin.Context, recovered any) {
	c.Abort() // stop the rest of the chain
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

// NoRoute: a path with no route at all
func NoRoute(c *gin.Context) {
	fail(c, http.StatusNotFound, "route_not_found", "route not found")
}

// NoMethod: the path exists, but the method is wrong (e.g. PATCH /products)
func NoMethod(c *gin.Context) {
	fail(c, http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed")
}
```

- `Panic` is called by Recovery when a panic happens. `c.Abort()` stops the remaining middleware and handlers.
- The panic value (`demo`) and the **stack trace** (the list of functions that were running at the crash) are still written to the server log, but they are never sent to the client.
- `NoRoute` answers 404, `NoMethod` answers 405, both in JSON.

## Step 24: main.go

In `cmd/api/main.go`: add 3 lines, change 2 lines.

**Where:** function `main` · lines 68–70

**Before**

```go:del=3,5
	h := handler.NewProductHandler(svc)

	r := gin.New() // empty, no built-in middleware
	// RequestID first, so the ID exists when Logger writes the log
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.Recovery())
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

**After**

```go:add=3-4,6-8
	h := handler.NewProductHandler(svc)

	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	// RequestID first, so the ID exists when Logger writes the log
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	h.Register(r)
	r.Run(cfg.Server.Addr)
```

| Line | What it does |
| --- | --- |
| `gin.CustomRecovery(handler.Panic)` | the same as `gin.Recovery()`, but we write the response |
| `HandleMethodNotAllowed = true` | the default is `false`, so a wrong method is answered with 404 |
| `r.NoRoute(...)` | called when no route matches |
| `r.NoMethod(...)` | called when the path exists but the method is wrong |

## Step 24: run and try it

With the same temporary `/boom` route:

| Request | Status | Body |
| --- | --- | --- |
| `GET /boom` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |

Look at the Body column: all three are now JSON with the same shape, and `PATCH /products` answers 405. The 405 response also carries an `Allow: GET, POST` header (the allowed methods), filled in by Gin automatically. The log:

```text
time=2026-12-29T14:32:59.707+07:00 level=ERROR msg=request request_id=90da1265f1b8d300 method=GET path=/boom route=/boom status=500 latency=385.026µs
time=2026-12-29T14:32:59.712+07:00 level=WARN msg=request request_id=ef004410851fb667 method=GET path=/nope route="" status=404 latency=25.153µs
time=2026-12-29T14:32:59.718+07:00 level=WARN msg=request request_id=11092835935b5836 method=PATCH path=/products route="" status=405 latency=27.68µs
```

First line: the request that panicked is still logged with `level=ERROR status=500`, because `Logger` is attached outside Recovery. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

## Step 24: but something is still missing

When a 500 happens, our log doesn't keep its **cause**. A test: PostgreSQL is stopped, then `GET /products/99`. The client gets `500 {"error":{"code":"internal","message":"something went wrong"}}`, and our log only holds:

```text
time=2026-12-29T14:35:30.053+07:00 level=ERROR msg=request request_id=0e30cefaf054ea29 method=GET path=/products/99 route=/products/:id status=500 latency=1.32403ms
```

We know there was a 500, but not **why**. The cause (`connection refused` to the database) only shows up in GORM's log, with no `request_id`, so it is hard to tell which request it belongs to.

In step 25 the cause of every 500 is written to our log too, together with the `request_id`.

**Now our API can** answer with JSON in every case, including panics and wrong addresses.

## Step 25: central error handling

In this step you will move every way of answering errors into one middleware, so the cause of a 500 is logged too.

First, meet `c.Errors`. Every request in Gin has its own **error notebook**, called `c.Errors`. `c.Error(err)` writes one error into that notebook. It only writes: nothing is sent to the client.

**Problem:** in step 24, `failErr` writes a 500 error into the `c.Errors` notebook. But since step 21 we use our own logger, and that logger **never opens the notebook**. So nobody reads what is written there. That is why the test at the end of step 24 only gave `status=500` with no cause.

## Step 25: the idea

Like a waiter who just reports "the order failed" to the manager, and the manager talks to the customer. The order of things:

1. The handler finds an error and writes it in the notebook: `c.Error(err)`, then `return`.
2. One middleware, `ErrorHandler`, waits at `c.Next()` until the handler is done.
3. After `c.Next()`, the middleware opens the `c.Errors` notebook, reads the last entry, and writes the response.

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
| Who picks the status | `failErr`, called from every handler | the `ErrorHandler` middleware, one place |
| Details of a 500 | lost | in the log, together with `request_id` |

`c.Error` does **not** write a response and does **not** stop the handler. That is why the `return` after it is required.

## Step 25: the ErrorHandler middleware (1/2)

A new file `internal/middleware/errors.go`. Its first part:

```go
// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
```

- `c.Next()` runs the handler first. The lines after it only run once the handler is done.
- `len(c.Errors) == 0` means the notebook is empty: no error, so there is nothing to do.
- `c.Writer.Written()` is true when the response has already been written. If so, this middleware doesn't overwrite it.

## Step 25: the ErrorHandler middleware (2/2)

The rest picks the answer:

```go
		// 3. pick the answer from the last error
		err := c.Errors.Last().Err
		if errors.Is(err, model.ErrNotFound) {
			writeError(c, http.StatusNotFound, "not_found", "product not found")
			return
		}

		// 4. any other error: details only go to the log, the client gets a general message
		logging.From(c.Request.Context()).Error("request failed", "error", err) // request_id is included automatically
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// writeError: the same shape as fail in the handler {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}
```

- `c.Errors.Last().Err` takes the **last** entry in the notebook.
- If the error is `ErrNotFound`, the answer is 404.
- Any other error is logged with `logging.From(...)`, this request's logger from step 23. That is why `request_id` comes along automatically. The client only gets a general 500 message.
- `ErrorHandler()` needs no logger parameter: the logger is taken from the request's context.

## Step 25: what `errors.Is` does

`model.ErrNotFound` is a **sentinel error**: one fixed error value, made once with `errors.New` in `internal/model/product.go` (since step 6). The repository returns it, the service passes it on.

`errors.Is(err, model.ErrNotFound)` answers one yes/no question: "is this error `ErrNotFound`?"

| Error the handler recorded | `errors.Is(err, model.ErrNotFound)` | Answer to the client |
| --- | --- | --- |
| `GET /products/99`: the repository returns `ErrNotFound` | yes | 404 `not_found` |
| `GET /products/99` while PostgreSQL is stopped: a connection error | no | 500 `internal` |

Why not just `err == model.ErrNotFound`? An error can be **wrapped** (put inside another error, as we will do in step 26). `==` doesn't look inside the wrapping, but `errors.Is` still finds it.

## Step 25: handlers just record the error

In the handler, every `failErr(c, err)` is replaced by `c.Error(err)` (see the red and green lines):

In `internal/handler/product.go`: change 5 lines.

**Where:** method `ProductHandler.list` · line 40

**Before**

```go:del=2
	if err != nil {
		failErr(c, err)
		return
```

**After**

```go:add=2
	if err != nil {
		c.Error(err) // the ErrorHandler middleware answers
		return
```

**Where:** method `ProductHandler.get` · line 58

**Before**

```go:del=2
	if err != nil {
		failErr(c, err)
		return
```

**After**

```go:add=2
	if err != nil {
		c.Error(err)
		return
```

**Where:** method `ProductHandler.create` · line 72

**Before**

```go:del=2
	if err != nil {
		failErr(c, err)
		return
```

**After**

```go:add=2
	if err != nil {
		c.Error(err)
		return
```

**Where:** method `ProductHandler.update` · line 90

**Before**

```go:del=2
	if err != nil {
		failErr(c, err)
		return
```

**After**

```go:add=2
	if err != nil {
		c.Error(err)
		return
```

**Where:** method `ProductHandler.delete` · line 102

**Before**

```go:del=2
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		failErr(c, err)
		return
```

**After**

```go:add=2
	if err := h.svc.Delete(c.Request.Context(), id); err != nil {
		c.Error(err)
		return
```

The `return` after it stays, so the handler stops right there.

## Step 25: `failErr` is removed

`failErr` isn't used anymore, so it is removed from `response.go`, together with the `model` import only it used:

In `internal/handler/response.go`: add 1 line, remove 12 lines.

**Where:** the `import` block · insert after line 4

**After**

```go:add=2
	"errors"
	"fmt"
	"net/http"
```

**Where:** the `import` block · lines 11–12

**Before**

```go:del=2-3
	"github.com/go-playground/validator/v10"

	"toko/internal/model"
)
```

**After**

```go
	"github.com/go-playground/validator/v10"
)
```

**Where:** function `failErr` (removed) · lines 40–49

**Before**

```go:del=1-10
// failErr: turns a service error into an HTTP status
func failErr(c *gin.Context, err error) {
	if errors.Is(err, model.ErrNotFound) {
		fail(c, http.StatusNotFound, "not_found", "product not found")
		return
	}
	_ = c.Error(err) // the details only go to the log, never to the client
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}

// paramID reads :id. If it is not a number, a 400 response is already sent.
```

**After**

```go
// paramID reads :id. If it is not a number, a 400 response is already sent.
```

The new `fmt` import is used on the next slide.

## Step 25: a panic becomes a normal error

A panic also becomes an entry in the `c.Errors` notebook, so it goes the same way:

In `internal/handler/response.go`: add 1 line, change 2 lines, remove 1 line.

**Where:** function `Panic` · lines 60–64

**Before**

```go:del=1-2,5
// Panic is called by gin.CustomRecovery on a panic. The panic value is already logged
// by Recovery; the client only gets a general message.
func Panic(c *gin.Context, recovered any) {
	c.Abort() // stop the rest of the chain
	fail(c, http.StatusInternalServerError, "internal", "something went wrong")
}
```

**After**

```go:add=1-2,4
// Panic is called by gin.CustomRecovery on a panic. The panic is recorded as a
// normal error, then the ErrorHandler middleware answers 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // stop the rest of the chain
}
```

- `fmt.Errorf("panic: %v", recovered)` makes an error with the text `panic: ...`.
- `Panic` no longer writes a response itself. `ErrorHandler` answers with the 500.

## Step 25: middleware order

In `cmd/api/main.go`: add 4 lines, change 2 lines.

**Where:** function `main` · lines 70–71

**Before**

```go:del=3-4
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	// RequestID first, so the ID exists when Logger writes the log
	r.Use(middleware.RequestID(), middleware.Logger(logger), gin.CustomRecovery(handler.Panic))
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
```

**After**

```go:add=3-8
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(),         // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
```

Remember, what is attached first sits on the **outside**, like the layers of an onion. The request travels from left to right, then the answer comes back from right to left:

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
- `Logger` is outside `ErrorHandler`, so the log records the final status `ErrorHandler` picked.
- The middleware list is now written one per line and numbered, so the order is easy to read.

## Step 25: run and try it

The responses to the client don't change:

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `GET /boom` (temporary route, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /products/99`, PostgreSQL stopped | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

For the client nothing changes. The difference is in the log. Now the cause of a 500 is logged with the same `request_id` as its request line:

```text
level=ERROR msg="request failed" request_id=562c135a007261c1 error="panic: demo"
level=ERROR msg=request request_id=562c135a007261c1 method=GET path=/boom route=/boom status=500 latency=470.637µs
level=ERROR msg="request failed" request_id=b2f559f64e09764c error="failed to connect to `user=toko database=toko`: 127.0.0.1:15433 (127.0.0.1): dial error: dial tcp 127.0.0.1:15433: connect: connection refused"
level=ERROR msg=request request_id=b2f559f64e09764c method=GET path=/products/99 route=/products/:id status=500 latency=974.691µs
```

(The `time=...` prefix is removed so the lines fit.) How to read it:

- Lines 1 and 2 have the same `request_id`: the `request failed` line names the cause, `panic: demo`.
- Lines 3 and 4 are a pair too: the cause is `connection refused` to the database.
- That database message is only in the log, it never reaches the client.

## Step 25: but something is still missing

Look for every place that still writes error JSON:

```bash
grep -n '"error": gin.H' internal/handler/*.go internal/middleware/*.go
```

```text
internal/handler/response.go:16:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
internal/handler/response.go:34:	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
internal/middleware/errors.go:39:	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
```

There are three result lines, so there are still **three places** that write error JSON.

- `fail` and `failBind` in the handler package still answer wrong input, a non-numeric id, unknown routes, and wrong methods themselves.
- If the error JSON shape has to change (for example to add `request_id`), all three must change.

In step 26 every error goes through `c.Error`, and only `ErrorHandler` writes error JSON.

**Now our API can** log the cause of every 500, and handlers don't need to know how to answer errors.

## Step 26: AppError

In this step you will make an error type of your own that carries its HTTP status, so `ErrorHandler` answers every error.

**Problem:** the `ErrorHandler` middleware only knows one error, `ErrNotFound`. Other errors are still answered in many places:

| Case | Who answers in step 25 |
| --- | --- |
| invalid input | `failBind` in the handler |
| id is not a number | `paramID` calls `fail` |
| no such route, wrong method | `NoRoute`, `NoMethod` call `fail` |
| product not found, database error, panic | the `ErrorHandler` middleware |

There are still two ways of answering an error. We want **only one**: everything goes through `c.Error`, and only `ErrorHandler` writes the response.

The catch is that `ErrorHandler` can't guess that "id is not a number" should be answered with 400 and the code `bad_request`. The error itself has to **carry** that answer, like an order slip already marked "return to the customer with this message".

## Step 26: two kinds of error

Now we have two kinds of error:

| | Sentinel error (`ErrNotFound`) | `AppError` (new) |
| --- | --- | --- |
| Holds | only a message: `product not found` | status `400`, code `bad_request`, message `id must be a number`, and the original cause |
| Used when | the data isn't there (repository, service) | whoever makes the error already knows the answer for the client (handler, service) |
| How it's made | `errors.New("product not found")`, once in `internal/model` | `apperror.New(400, "bad_request", "id must be a number", err)`, where the error happens |

- Sentinels are still used for general cases that know nothing about HTTP.
- An `AppError` is like a complete order slip: `ErrorHandler` just reads what is on it.

## Step 26: `errors.Is` and `errors.As`

`ErrorHandler` recognises both kinds with two functions:

| Function | The question it answers |
| --- | --- |
| `errors.Is(err, model.ErrNotFound)` | "Is this error `ErrNotFound`?" The answer is yes or no. |
| `errors.As(err, &appErr)` | "Is this error an `AppError`? If so, take out its content (`Status`, `Code`, `Message`)." |

An example with `GET /products/abc`. `paramID` records `apperror.New(400, "bad_request", "id must be a number", err)`:

- `errors.Is(err, model.ErrNotFound)`: no.
- `errors.As(err, &appErr)`: yes. Now `appErr.Status` holds `400` and `appErr.Code` holds `"bad_request"`.

`&appErr` is the **place** to put the content: before the call `appErr` is still empty, after it it's filled in.

## Step 26: the apperror package

A new file `internal/apperror/apperror.go`:

```go
package apperror

// AppError: an error that already knows its answer for the client.
// Made in a handler or service when a special status is needed, e.g. 400 or 409.
type AppError struct {
	Status  int    // HTTP status, e.g. 400
	Code    string // for client programs to read, e.g. "bad_request"
	Message string // for humans to read
	Err     error  // the original cause (may be nil), only for the log
}

// Error makes *AppError satisfy the error interface
func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code + ": " + e.Message
}

// Unwrap lets errors.Is and errors.As see the original cause
func (e *AppError) Unwrap() error { return e.Err }

// New: a short way to make an AppError
func New(status int, code, message string, err error) *AppError {
	return &AppError{Status: status, Code: code, Message: message, Err: err}
}
```

- `AppError` is a struct with four fields: status, code, message, and the original cause.
- In Go, anything with an `Error() string` method counts as an `error`. So `*AppError` is a normal `error` and can be passed to `c.Error`.
- `Unwrap` lets `errors.Is` see the original cause, stored in `Err`.
- `Err` is only for the log. Only `Code` and `Message` are sent to the client.

## Step 26: ErrorHandler maps every error (1/3)

The first part of `ErrorHandler` is the same as in step 25. What's new is in the last three lines:

```go
// ErrorHandler: the one place that turns errors into responses.
// A handler just calls c.Error(err) and returns.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. run the handler first

		// 2. no error, or the handler already wrote its own response
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
```

- `last` is the last entry in the `c.Errors` notebook.
- `var appErr` and `var ve` are two **empty places**. Later `errors.As` fills one of them if the error matches.

## Step 26: ErrorHandler maps every error (2/3)

Then the answer is picked with a `switch`:

```go
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id is included automatically
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
	}
}
```

`switch {` with nothing after it is a short way to write `if ... else if ... else`. Each `case` holds one yes/no question. The next slide translates it.

## Step 26: ErrorHandler maps every error (3/3)

If that `switch` were written with `if`, it would look like this. It is read from the top: **the first match wins**, the rest are skipped.

| Written with `if` | The question | Answer to the client |
| --- | --- | --- |
| `if errors.As(last.Err, &appErr)` | is this an `AppError`? | that error's `Status` and `Code` |
| `else if errors.As(last.Err, &ve)` | is a `binding` rule broken? | 400 `validation_failed` + `fields` |
| `else if last.IsType(gin.ErrorTypeBind)` | is this some other binding error (broken JSON, wrong type)? | 400 `bad_request` |
| `else if errors.Is(last.Err, model.ErrNotFound)` | is the product missing? | 404 `not_found` |
| `else` (in a `switch` it's called `default`) | none of the above | 500 `internal`, details only in the log |

The `default` branch is the safety net. An unknown error always becomes a 500 with a general message. We never send `err.Error()` (the raw error text) to the client.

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

The old body of `failBind` moves into a small function `fieldErrors` in the same file, unchanged. `fieldErrors` still sends rule codes (`gt=0`). Steps 49 to 51 turn them into sentences.

## Step 26: handlers label input errors

Every entry in the `c.Errors` notebook can get a **label**. Gin calls it an `ErrorType`. The label `gin.ErrorTypeBind` means "an input mistake from the client":

In `internal/handler/product.go`: change 3 lines.

**Where:** method `ProductHandler.list` · line 35

**Before**

```go:del=2
	if err := c.ShouldBindQuery(&q); err != nil {
		failBind(c, err)
		return
```

**After**

```go:add=2
	if err := c.ShouldBindQuery(&q); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind) // mark it: a binding error
		return
```

**Where:** method `ProductHandler.create` · line 67

**Before**

```go:del=2
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
```

**After**

```go:add=2
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
```

**Where:** method `ProductHandler.update` · line 81

**Before**

```go:del=2
	if err := c.ShouldBindJSON(&in); err != nil {
		failBind(c, err)
		return
```

**After**

```go:add=2
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
```

- `c.Error(err).SetType(gin.ErrorTypeBind)`: record the error from `ShouldBind...`, then give it the binding label.
- In `ErrorHandler`, `last.IsType(gin.ErrorTypeBind)` asks "does this entry have the binding label?". If so, the answer is 400.

## Step 26: response.go without error JSON

`response.go` now doesn't write error responses at all. Code that needs a special status makes an `AppError` with `apperror.New(status, code, message, cause)`:

```go
// paramID reads :id. If it is not a number, the error is already recorded with c.Error.
func paramID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "id must be a number", err))
		return 0, false
	}
	return id, true
}

// Panic is called by gin.CustomRecovery on a panic. The panic is recorded as a
// normal error, then the ErrorHandler middleware answers 500.
func Panic(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered))
	c.Abort() // stop the rest of the chain
}

// NoRoute: a path with no route at all
func NoRoute(c *gin.Context) {
	c.Error(apperror.New(http.StatusNotFound, "route_not_found", "route not found", nil))
}

// NoMethod: the path exists, but the method is wrong (e.g. PATCH /products)
func NoMethod(c *gin.Context) {
	c.Error(apperror.New(http.StatusMethodNotAllowed, "method_not_allowed", "method not allowed", nil))
}
```

For example `paramID`: if the id is not a number, it records a 400 `bad_request` `AppError`, and `ErrorHandler` sends it.

## Step 26: run and try it

| Request | Status | Body |
| --- | --- | --- |
| `GET /products/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a number"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}` |
| `POST /products` `{bad` | 400 | `{"error":{"code":"bad_request","message":"invalid request"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"min=1"},"message":"input is not valid"}}` |
| `GET /products/99` | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `PATCH /products` | 405 | `{"error":{"code":"method_not_allowed","message":"method not allowed"}}` |
| `GET /boom` (temporary route, panic) | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `POST /products` `{"name":"Gula","price":18000}` | 201 | `{"id":5,"name":"Gula","price":18000,"created_at":"2026-12-29T14:36:01.441944+07:00","updated_at":"2026-12-29T14:36:01.441944+07:00"}` |

Every response is the same as before. For the client nothing changes. For us, changing the shape of error responses now takes **one file**. The full explanation is in [Golang Gin: Error Handling](#gin--error-handling).

But something is still missing: this API can't be called yet from a frontend on another website. The browser blocks it, as we try at the start of step 27.

**Now our API can** answer every kind of error from one place, and a handler just writes `c.Error(err)` and then `return`.

## Step 27: CORS

In this step you will allow other websites to call our API from the browser.

**What it is for:** letting a frontend at another address (for example React at `http://localhost:3000`) call our API from the **browser**.

| New term | Meaning |
| --- | --- |
| **origin** | the address a website comes from: scheme + host name + port, for example `http://localhost:3000` |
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

**Problem:** a browser only lets JavaScript (the code running in a website) read responses from the same origin. For a `POST` with a JSON body, the browser first sends a **preflight**. A test with step 26's code, imitating the browser with curl:

```bash
curl -i -X OPTIONS localhost:8080/products \
  -H 'Origin: http://localhost:3000' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: content-type'
```

```text
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST
Content-Type: application/json; charset=utf-8

{"error":{"code":"method_not_allowed","message":"method not allowed"}}
```

Look at the response headers: there is no `Access-Control-Allow-Origin`. That means the API gives no permission, so the browser blocks that `POST`. The browser console (the error message window for developers) only shows "CORS error". A plain GET is also answered without that header, so JavaScript may not read the result.

## Step 27: gin-contrib/cors

No need to write it ourselves. Use the official library from gin-contrib (a collection of extra middleware for Gin):

```bash
go get github.com/gin-contrib/cors@v1.7.9
```

(v1.7.10 and later require Go 1.26.10 or newer.) The list of origins comes from the config, so development and production can differ without changing the code:

In `config.yaml`: add 3 lines.

**Where:** the `cors:` section · insert after line 16

**After**

```yaml:add=3-5
  ttl: 60s # how long one product stays in Redis
  negative_ttl: 10s # how long "product does not exist" is remembered
cors:
  origins: # websites (frontends) allowed to call this API from a browser
    - "http://localhost:3000"
```

In `internal/config/config.go`: add 5 lines.

**Where:** struct `Config` · insert after line 19

**After**

```go:add=3
	Redis    RedisConfig    `mapstructure:"redis"`
	Cache    CacheConfig    `mapstructure:"cache"`
	CORS     CORSConfig     `mapstructure:"cors"`
}
```

**Where:** struct `CacheConfig` and struct `CORSConfig` · insert after line 43

**After**

```go:add=3-6
	TTL         time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
	NegativeTTL time.Duration `mapstructure:"negative_ttl"`
}

type CORSConfig struct {
	Origins []string `mapstructure:"origins"`
}
```

## Step 27: attaching CORS

In `cmd/api/main.go`: add 11 lines.

**Where:** the `import` block · line 8

**After**

```go:add=3,5
	"log/slog"
	"os"
	"time"

	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
```

**Where:** function `main` · insert after line 74

**After**

```go:add=3-11
		middleware.ErrorHandler(),         // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
			AllowOrigins: cfg.CORS.Origins, // from config.yaml
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type"},
			ExposeHeaders: []string{ // headers JavaScript may read
				"X-Request-ID",
			},
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
```

| Field | Response header | What it means to the browser |
| --- | --- | --- |
| `AllowOrigins` | `Access-Control-Allow-Origin` | which websites are allowed |
| `AllowMethods` | `Access-Control-Allow-Methods` | allowed methods (answered in the preflight) |
| `AllowHeaders` | `Access-Control-Allow-Headers` | headers the frontend may send |
| `ExposeHeaders` | `Access-Control-Expose-Headers` | response headers JavaScript may read |
| `MaxAge` | `Access-Control-Max-Age: 600` | the preflight result is kept for 600 seconds |

Each field in `cors.Config` becomes one response header. The browser reads those headers to decide whether the request is allowed. `ExposeHeaders` is written one header per line, because the list grows in step 28.

CORS is attached **globally** with `r.Use`. A preflight has no route of its own, so middleware attached to only one route group would never answer it.

## Step 27: run and try it

| Request | Status | CORS headers in the response |
| --- | --- | --- |
| preflight `OPTIONS /products`, `Origin: http://localhost:3000` | 204 | `Allow-Origin: http://localhost:3000`, `Allow-Methods: GET,POST,PUT,DELETE`, `Allow-Headers: Content-Type`, `Max-Age: 600` |
| the same preflight, `Origin: https://evil.com` | 403 | none, empty body |
| `GET /products/1`, `Origin: http://localhost:3000` | 200 | `Allow-Origin: http://localhost:3000`, `Expose-Headers: X-Request-Id` |
| `GET /products/1`, `Origin: https://evil.com` | 403 | none |
| `GET /products/1` without `Origin` (curl, Postman, another server) | 200 | none, and none is needed |

How to read this table:

- The allowed origin (`localhost:3000`) gets the `Allow-Origin` header. Another origin (`evil.com`) is refused with 403.
- A request with no `Origin` (for example from curl, or Postman, an app for trying APIs) still gets 200.

CORS only applies in the browser. curl and other apps don't send `Origin`, so they are not affected. That is why **CORS is not API security**. The security is the rate limit (step 28) and login (steps 29 to 33). The full explanation is in [Golang Gin: Middleware](#gin--middleware).

## Step 27: but something is still missing

CORS doesn't limit **how many** requests come in. Send 200 requests as fast as possible from one terminal:

```bash
for i in $(seq 200); do
  curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/products/1
done | sort | uniq -c
```

`sort | uniq -c` counts how many times each status appears:

```text
    200 200
```

This means: status `200` appeared 200 times. All 200 requests are served, in 0.96 seconds. A bot (an automated program) can keep doing this, and every request also loads Redis and the database.

In step 28 we limit the number of requests per IP per minute. An **IP** is the address of the computer sending the request.

**Now our API can** be called from a frontend at another address, only from the websites we allow.

## Step 28: rate limit

In this step you will cap the number of requests from one client.

**Problem:** one client (or bot) can send thousands of requests per second and make the API slow for everyone.

A **rate limit** is a cap on the number of requests in a period of time. Like a rule of "at most 3 free samples per person". We cap the number of requests **per IP per minute** with `redis_rate`. The count lives in Redis, so it stays right even when there are several servers later.

```bash
go get github.com/go-redis/redis_rate/v10@v10.0.1
```

```go
// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key "api:<IP>"; redis_rate adds the prefix "rate:", so in Redis: rate:api:<IP>
		res, err := limiter.Allow(c.Request.Context(), "api:"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
			logging.From(c.Request.Context()).Warn("rate limit failed", "error", err)
			c.Next()
			return
		}
		c.Header("X-RateLimit-Limit", strconv.Itoa(cfg.PerMinute)) // allowance per minute
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: how many seconds the client must wait
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			// same as a handler: record the error, ErrorHandler writes the JSON
			c.Error(apperror.New(http.StatusTooManyRequests, "rate_limited", "too many requests", nil))
			c.Abort() // stop the chain: the handler does not run
			return
		}
		c.Next()
	}
}
```

- The count is kept per client IP (`c.ClientIP()`). Its key is named `api:<IP>`, so every IP has its own allowance, and later there can be other counts with other names.
- If Redis has a problem, it is logged with `logging.From` (together with the `request_id`), and the request is still served.
- The `X-RateLimit-Limit` header tells the allowance per minute, and `X-RateLimit-Remaining` how much is left.
- This middleware can **reject** a request. Status **429 Too Many Requests** means "too many requests". It works the same way as handlers since step 26: `c.Error(apperror...)` then `c.Abort()`. `c.Abort()` stops the chain, so the handler doesn't run, and `ErrorHandler` writes the JSON.

## Step 28: config

`config.yaml` gets `rate.per_minute: 60`, and `config.go` gets `RateConfig`, plus one rule in `Validate` (step 15):

In `config.yaml`: add 2 lines.

**Where:** the `rate:` section · insert after line 19

**After**

```yaml:add=3-4
  origins: # websites (frontends) allowed to call this API from a browser
    - "http://localhost:3000"
rate:
  per_minute: 60 # request limit per IP per minute
```

In `internal/config/config.go`: add 6 lines.

**Where:** struct `Config` · insert after line 20

**After**

```go:add=3
	Cache    CacheConfig    `mapstructure:"cache"`
	CORS     CORSConfig     `mapstructure:"cors"`
	Rate     RateConfig     `mapstructure:"rate"`
}
```

**Where:** struct `CORSConfig` and struct `RateConfig` · insert after line 48

**After**

```go:add=3-6
type CORSConfig struct {
	Origins []string `mapstructure:"origins"`
}

type RateConfig struct {
	PerMinute int `mapstructure:"per_minute"`
}
```

**Where:** method `Config.Validate` · insert after line 93

**After**

```go:add=3
	check(c.Cache.TTL >= time.Second, "cache.ttl must be at least 1s (got %s)", c.Cache.TTL)
	check(c.Cache.NegativeTTL > 0, "cache.negative_ttl must be more than 0 (got %s)", c.Cache.NegativeTTL)
	check(c.Rate.PerMinute >= 1, "rate.per_minute must be at least 1 (got %d)", c.Rate.PerMinute)
	return errors.Join(errs...) // nil if there are no mistakes
}
```

A limit of 0 or less would refuse every request, so the server refuses to start with such a value.

## Step 28: adding the middleware

In `cmd/api/main.go`: add 4 lines.

**Where:** the `import` block · insert after line 11

**After**

```go:add=3
	"github.com/gin-contrib/cors"
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
```

**Where:** function `main` · insert after line 71

**After**

```go:add=3
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
```

**Where:** function `main` · lines 83–85

**After**

```go:add=3,7
			ExposeHeaders: []string{ // headers JavaScript may read
				"X-Request-ID",
				"X-RateLimit-Limit", "X-RateLimit-Remaining", "Retry-After", // from RateLimit
			},
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. request limit per IP
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
```

`SetTrustedProxies(nil)` matters. A **proxy** is a go-between server in front of our API, which passes on the real client IP in the `X-Forwarded-For` header. By default Gin trusts that header from anyone, so a client could fake its IP and slip past the limit. `nil` means "trust no proxy at all". (That is also what the `You trusted all proxies` warning, shown at every server start until now, means.)

- The rate limit is attached after CORS. Browser preflights are already answered by CORS, so they are not counted.
- The three rate limit headers are added to `ExposeHeaders`, so JavaScript in the frontend may read them.

## Step 28: run and try it

To see it quickly, the limit is lowered to 3 per minute through an env var:

```bash
APP_RATE_PER_MINUTE=3 go run ./cmd/api
```

| Request no. | Status | `X-Ratelimit-Limit` | `X-Ratelimit-Remaining` | `Retry-After` |
| --- | --- | --- | --- | --- |
| 1 | 200 | 3 | 2 | |
| 2 | 200 | 3 | 1 | |
| 3 | 200 | 3 | 0 | |
| 4 | 429 | 3 | 0 | 20 |

Look at the `X-Ratelimit-Remaining` column going down 2, 1, 0, then the 4th request is refused with 429. `Retry-After: 20` means "try again in 20 seconds". The body of the 4th response: `{"error":{"code":"rate_limited","message":"too many requests"}}`. (Go writes header names with a capital letter only at the start of each word, so `X-RateLimit-Limit` shows up as `X-Ratelimit-Limit`.)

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

## Step 28: a fake IP, the key in Redis, and headers for the browser

A fifth request with a fake `X-Forwarded-For: 1.2.3.4` header is still refused, because the IP can't be faked:

```text
HTTP/1.1 429 Too Many Requests
Retry-After: 20
X-Ratelimit-Limit: 3
X-Ratelimit-Remaining: 0
{"error":{"code":"rate_limited","message":"too many requests"}}
```

The count lives in Redis, under a name that is easy to recognise:

```bash
redis-cli --scan --pattern 'rate:*'
```

```text
rate:api:127.0.0.1
```

And requests from a browser may now read the rate limit headers:

```text
Access-Control-Expose-Headers: X-Request-Id,X-Ratelimit-Limit,X-Ratelimit-Remaining,Retry-After
```

The meaning of the `Retry-After` header is covered in [Golang Gin: Headers](#gin--header), and how limits work in [Rate Limit Concepts](#rate-limit--pengantar).

## Step 28: a flood of requests, and Redis down

The 200-request loop from the end of step 27, repeated with the default limit (60 per minute):

```text
     61 200
    139 429
```

This means: the first 61 requests are served (status 200), the other 139 are turned away (status 429) before they reach a handler. Why 61, not 60? The allowance of 60 per minute is refilled bit by bit, one per second. The loop ran for 1.17 seconds, so it got one extra.

Then Redis is stopped, and `GET /products/1` is sent again:

```text
HTTP/1.1 200 OK
X-Cache: MISS
time=2026-12-29T14:38:26.841+07:00 level=WARN msg="rate limit failed" request_id=d56a7782178269f1 error="dial tcp 127.0.0.1:16390: connect: connection refused"
```

The request is still served (`200`, straight from the database), and the problem is logged with its `request_id`. A rate limit must not take the API down just because Redis is having trouble.

## Step 28: but something is still missing

Anyone, without logging in, may change and delete products. A test with step 28's code, deleting the Gula product made in step 26:

```bash
curl -i -X DELETE localhost:8080/products/5
```

```text
HTTP/1.1 204 No Content
```

Look at `204 No Content`: the product is deleted right away, without asking who deletes it. A rate limit only caps **how many** requests come in, not **who** sends them.

In step 29 we build **user accounts**: register and login with passwords stored safely.

**Now our API can** turn away clients that send too many requests, with the same rule on every server.

## Step 29: users, register, and login

In this step you will build user accounts: sign up (register) and sign in (login), with passwords stored safely.

**Problem:** at the end of step 28, anyone could delete a product without logging in. We need **accounts**: only logged-in users may write data. The next few steps:

| Step | What is added |
| --- | --- |
| 29 (this one) | a user table, register, login with a bcrypt-hashed password |
| 30 and 31 | a safer login: the answer always takes the same time, and a limit on login attempts |
| 32 | a JWT token at login, then middleware that requires the token for POST, PUT, DELETE |

```bash
go get golang.org/x/crypto/bcrypt
```

## Step 29: the users table

The table is made by a new migration file, just like the `products` table in step 10:

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE users;
```

- `UNIQUE` makes PostgreSQL reject the same email twice. Later we turn that rejection into a 409 answer.
- The column is called `password_hash`, not `password`. What goes in it is explained two slides on.
- This migration runs by itself when the server starts, because it has never run. Its log: `migrate: OK    up 00003_create_users.sql (46.74ms)`.

## Step 29: the User model

```go
package model

import "errors"

// User: an account that may change data. The password is never stored as is.
type User struct {
	ID           int64  `json:"id"`
	Email        string `json:"email"`
	PasswordHash string `json:"-"` // json:"-": never sent to the client
}

// AuthInput: the body for register and login
type AuthInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt only reads 72 bytes
}

// ErrEmailTaken: returned by the repository when the email is already registered
var ErrEmailTaken = errors.New("email already registered")
```

- What is stored is not the password but `PasswordHash`.
- `PasswordHash` has the tag `json:"-"`, so it is never sent to the client.
- `binding:"required,email"`: the email must be filled in and must look like an email.
- `max=72` because bcrypt only reads the first 72 bytes of a password.
- `ErrEmailTaken` is a new sentinel, just like `ErrNotFound`: made once with `errors.New` in the `model` package.

## Step 29: why bcrypt

**A password must never be stored as it is.** If the database leaks, every password leaks with it. What we store is a **hash**: the result of "scrambling" the password into other text that can't be turned back. **bcrypt** is a way of making hashes built specially for passwords:

| | Content of the `password_hash` column |
| --- | --- |
| The real password | `rahasia123` (not stored) |
| What bcrypt stores | `$2a$10$cqhs4kob7E8kzlb82yIXheJQYy8YjXb4ZHsp.Z4ecHhO9IF9EFr7S` |

- A hash is **one-way**: it can't be turned back into the password.
- At login, bcrypt scrambles the typed password the same way, then compares the result with the stored hash.
- Every hash uses a **salt**, a random extra added before scrambling. So two users with the same password get different hashes.
- `$10$` is the **cost** (the amount of work): bcrypt is slow on purpose, so an attacker can't try millions of passwords per second.

## Step 29: the user repository

```go
// UserRepository: how users are stored
type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	ByEmail(ctx context.Context, email string) (model.User, error)
}

type gormUserRepo struct {
	db *gorm.DB
}

func NewGormUser(db *gorm.DB) UserRepository {
	return &gormUserRepo{db: db}
}

func (r *gormUserRepo) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the email already exists (UNIQUE in the migration)
		return model.ErrEmailTaken
	}
	return err
}

func (r *gormUserRepo) ByEmail(ctx context.Context, email string) (model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.User{}, model.ErrNotFound
	}
	return u, err
}
```

- The pattern is the same as the product repository: a `UserRepository` interface, then an implementation with GORM.
- `Create` turns the "email already exists" error (`gorm.ErrDuplicatedKey`, from the `UNIQUE` in the migration) into `model.ErrEmailTaken`.
- `ByEmail` finds a user by email.

`gorm.ErrDuplicatedKey` only appears when GORM is opened with `TranslateError: true` (see `main.go` later). Without it, the error is a raw PostgreSQL message.

## Step 29: the auth service (1/2)

```go
// AuthService: register and login
type AuthService struct {
	users repository.UserRepository
}

// errBadLogin: an unknown email and a wrong password get exactly the same answer
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository) *AuthService {
	return &AuthService{users: users}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: a one-way hash with a random salt. It can't be turned back into the password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}
```

- `bcrypt.GenerateFromPassword` makes the hash and its salt in one go.
- The email is stored in lowercase, so `Budi@Example.com` and `budi@example.com` count as the same.
- The repository returns the sentinel `model.ErrEmailTaken`. The service knows what it means for the client, so the service turns it into a 409 `AppError`. Status **409 Conflict** means "clashes with data that already exists". The original cause is still kept in `Err`.

## Step 29: the auth service (2/2)

```go
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		return model.User{}, errBadLogin // don't reveal that the email is not registered
	}
	if err != nil {
		return model.User{}, err
	}
	// compare the password with the stored hash
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.User{}, errBadLogin
	}
	return u, nil
}
```

- `bcrypt.CompareHashAndPassword` compares the typed password with the stored hash.
- `errBadLogin` is one `AppError` (status **401 Unauthorized**, meaning "we don't know who you are yet") made once above `NewAuthService`.
- An unknown email and a wrong password both return `errBadLogin`. If the messages were different, an attacker could guess which emails are registered.

## Step 29: handler (1/2)

```go
func (h *AuthHandler) Register(r gin.IRouter) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", h.login)
}

func (h *AuthHandler) register(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, u)
}
```

- Two new routes: `POST /auth/register` and `POST /auth/login`.
- `register` reads the input, calls the service, then answers 201 with the user's data.

## Step 29: handler (2/2)

```go
func (h *AuthHandler) login(c *gin.Context) {
	var in model.AuthInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	u, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"message": "login ok", "user": u})
}
```

- `login` has the same shape, it just calls `h.svc.Login` and answers 200.
- The handler only does `c.Error(err)` and then `return`. **`ErrorHandler` doesn't need to change at all**: the 409 and 401 errors already carry their own status and code. This is what the `AppError` from step 26 is for.

## Step 29: main.go

In `cmd/api/main.go`: add 4 lines, change 1 line.

**Where:** function `main` · line 39

**Before**

```go:del=3
	slog.SetDefault(logger) // log.Printf and log.Fatalf go through this logger too

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{})
	if err != nil {
		log.Fatalf("open database: %v", err)
```

**After**

```go:add=3-5
	slog.SetDefault(logger) // log.Printf and log.Fatalf go through this logger too

	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
```

**Where:** function `main` · insert after line 69

**After**

```go:add=3
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))

	r := gin.New()                  // empty, no built-in middleware
```

**Where:** function `main` · insert after line 93

**After**

```go:add=3
	r.NoMethod(handler.NoMethod) // 405 as JSON
	h.Register(r)
	authH.Register(r)
	r.Run(cfg.Server.Addr)
}
```

- `TranslateError: true` makes GORM turn PostgreSQL errors into GORM errors we can check, for example `gorm.ErrDuplicatedKey`.
- Auth is wired from the bottom up (repository, service, handler), then its routes are registered.
- There is no line for the `users` table: the migration already made it.

## Step 29: run and try it

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi@example.com","password":"rahasia123"}` | 201 | `{"id":1,"email":"budi@example.com"}` |
| the same register again | 409 | `{"error":{"code":"email_taken","message":"email already registered"}}` |
| `POST /auth/register` `{"email":"bukan-email","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}}` |
| `POST /auth/login` with the right password | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |
| `POST /auth/login` with a wrong password | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/login` with an unregistered email | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| `POST /auth/register` `{"email":"Ani@Example.com","password":"rahasia456"}` | 201 | `{"id":3,"email":"ani@example.com"}` |

How to read this table:

- The same register twice: the second gets 409 `email_taken`.
- A wrong password and an unknown email get **exactly the same** answer, as planned.
- `Ani@Example.com` is stored as `ani@example.com`. Its id is 3, not 2: the second register that failed (409) already used up number 2.
- The register and login responses never contain `password_hash`.

What is in the table:

```bash
psql -d toko -c 'SELECT id, email, password_hash FROM users;'
```

```text
 id |      email       |                        password_hash                         
----+------------------+--------------------------------------------------------------
  1 | budi@example.com | $2a$10$cqhs4kob7E8kzlb82yIXheJQYy8YjXb4ZHsp.Z4ecHhO9IF9EFr7S
  3 | ani@example.com  | $2a$10$tZQhx42tzCwF0N.WPoS3FOeJzpDptev0wxJxDmFehmROqNT56Q/dG
(2 rows)
```

Look at the `password_hash` column: only bcrypt hashes, no real passwords.

## Step 29: but something is still missing

The answer is the same, but **how long it takes** is not. Measure it with curl's `-w '%{time_total}'` option (the request time in seconds):

```bash
for i in 1 2 3; do
  curl -s -o /dev/null -w 'budi salah: %{time_total}s\n' -H 'Content-Type: application/json' \
    -X POST localhost:8080/auth/login -d '{"email":"budi@example.com","password":"salah12345"}'
  curl -s -o /dev/null -w 'tidak ada: %{time_total}s\n' -H 'Content-Type: application/json' \
    -X POST localhost:8080/auth/login -d '{"email":"siapa@example.com","password":"salah12345"}'
done
```

```text
budi salah: 0.053941s
tidak ada: 0.001838s
budi salah: 0.050022s
tidak ada: 0.001681s
budi salah: 0.065861s
tidak ada: 0.001960s
```

The server log shows the same thing (`latency=`, the `time=...` prefix removed):

```text
level=WARN msg=request request_id=538c50ccd7063a6a method=POST path=/auth/login route=/auth/login status=401 latency=57.790534ms
level=WARN msg=request request_id=f28fcf370548b23a method=POST path=/auth/login route=/auth/login status=401 latency=1.18829ms
```

- `budi salah` ("budi, wrong password": a registered email): about 50 ms, because bcrypt runs.
- `tidak ada` ("no such user": an unregistered email): about 2 ms, because the service returns right away without bcrypt.
- An attacker doesn't need to read the message: timing the answer is enough to learn which emails are registered. Guessing like this is called a **timing attack**.

In step 30 login always runs bcrypt, so it takes the same time.

**Now our API can** register users and check passwords safely.

## Step 30: login always takes the same time

In this step you will make a login with an unregistered email take as long as a login with a wrong password.

**What it is for:** an attacker can't time our answers to find out which emails are registered at our shop. A list of customer emails is valuable data, for example for email scams.

**Problem:** at the end of step 29, a wrong password took about 50 ms (bcrypt runs), while an unregistered email took only about 2 ms (bcrypt is skipped).

**The idea:** when the email isn't found, still run bcrypt once, against a fake hash. The result is thrown away. What matters is that it takes the same time as a wrong password.

## Step 30: a fake hash

In `internal/service/auth.go`: add 8 lines, change 2 lines.

**Where:** struct `AuthService` · line 18

**Before**

```go:del=3
// AuthService: register and login
type AuthService struct {
	users repository.UserRepository
}
```

**After**

```go:add=3-4
// AuthService: register and login
type AuthService struct {
	users     repository.UserRepository
	dummyHash []byte // a fake bcrypt hash, used when the email is not registered
}
```

**Where:** function `NewAuthService` · line 25

**Before**

```go:del=2
func NewAuthService(users repository.UserRepository) *AuthService {
	return &AuthService{users: users}
}
```

**After**

```go:add=2-7
func NewAuthService(users repository.UserRepository) *AuthService {
	// made once at start, with the same cost as real user hashes
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
	if err != nil {
		panic(err) // only fails when the password is longer than 72 bytes
	}
	return &AuthService{users: users, dummyHash: dummy}
}
```

**Where:** method `AuthService.Login` · insert after line 46

**After**

```go:add=3-4
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		// still run bcrypt (the result is not used), so it takes as long as a wrong password
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password))
		return model.User{}, errBadLogin // don't reveal that the email is not registered
	}
```

- `dummyHash` is made **once** in `NewAuthService`, when the server starts. Making it at every login would add even more time with `GenerateFromPassword`.
- Its cost is `bcrypt.DefaultCost`, the same as real user hashes. With a different cost, the time would differ too.
- The password `bukan-password-siapa-pun` ("nobody's password") is only material for making the hash. The comparison result is not used (`_ =`), so the login still fails with `errBadLogin`.
- The `panic` in `NewAuthService` can only happen if that password is longer than 72 bytes. That would be a mistake in our own code, so it is better to find out when the server starts.

## Step 30: run and try it

The same timing loop as at the end of step 29:

```text
budi salah: 0.055594s
tidak ada: 0.053288s
budi salah: 0.050818s
tidak ada: 0.050677s
budi salah: 0.049850s
tidak ada: 0.049754s
```

Look at the `budi salah` and `tidak ada` numbers: both now take about 50 ms. From the time an answer takes, an attacker can no longer tell a registered email from an unregistered one.

The answers are still right:

| Request | Status | Response |
| --- | --- | --- |
| login `siapa@example.com` (not registered) | 401 | `{"error":{"code":"invalid_login","message":"wrong email or password"}}` |
| login `budi@example.com` with the right password | 200 | `{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}` |

## Step 30: but something is still missing

An attacker can still **guess passwords** again and again. Try 70 guesses at budi's account from one IP, then 70 more from another IP. `[::1]` is the IPv6 address of the same computer; here it serves as a second IP:

```bash
for i in $(seq 70); do
  curl -s -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' \
    -X POST http://127.0.0.1:8080/auth/login \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan$i\"}"
done | sort | uniq -c
# then repeat with http://[::1]:8080
```

```text
127.0.0.1:
     63 401
      7 429
[::1]:
     63 401
      7 429
```

- From each IP, 63 guesses got checked (401). The only thing that stopped them is the general rate limit from step 28, which was made for reading products (60 per minute), not for login.
- A new IP gets a new allowance. An attacker with 100 IPs could try about 6000 passwords per minute against the same account.

In step 31 login gets two limits of its own: a much stricter one per IP, and one per email.

**Now our API can** answer a failed login in the same time, whatever the reason.

## Step 31: limiting login attempts

In this step you will limit login attempts: per IP, and per email.

**What it is for:** guessing passwords one by one (**brute force**) becomes so slow that it is no longer worth it.

**Problem:** at the end of step 30, one IP could guess about 60 passwords per minute, and every new IP got a new allowance.

Now login is guarded by three limits at once:

| Limit | Counted per | Allowance per minute | Stops |
| --- | --- | --- | --- |
| general (step 28) | IP | 60 | one client flooding every route |
| login | IP | 10 | one IP trying many emails or passwords |
| login per email | email | 5 | many IPs attacking **one account** |

The per-email limit matters most: an attacker may switch IPs as often as they like, the count still belongs to the same email.

## Step 31: config

In `config.yaml`: add 2 lines.

**Where:** the `rate:` section · insert after line 21

**After**

```yaml:add=3-4
rate:
  per_minute: 60 # request limit per IP per minute
  login_per_minute: 10 # POST /auth/login, per IP
  login_email_per_minute: 5 # POST /auth/login, per email
```

In `internal/config/config.go`: add 4 lines, change 1 line.

**Where:** struct `RateConfig` · line 53

**Before**

```go:del=2
type RateConfig struct {
	PerMinute int `mapstructure:"per_minute"`
}
```

**After**

```go:add=2-4
type RateConfig struct {
	PerMinute           int `mapstructure:"per_minute"`
	LoginPerMinute      int `mapstructure:"login_per_minute"`
	LoginEmailPerMinute int `mapstructure:"login_email_per_minute"`
}
```

**Where:** method `Config.Validate` · insert after line 99

**After**

```go:add=3-4
	check(c.Cache.NegativeTTL > 0, "cache.negative_ttl must be more than 0 (got %s)", c.Cache.NegativeTTL)
	check(c.Rate.PerMinute >= 1, "rate.per_minute must be at least 1 (got %d)", c.Rate.PerMinute)
	check(c.Rate.LoginPerMinute >= 1 && c.Rate.LoginEmailPerMinute >= 1,
		"rate.login_per_minute and login_email_per_minute must be at least 1")
	return errors.Join(errs...) // nil if there are no mistakes
}
```

Just like `per_minute`, both new limits must be at least 1. Otherwise the server refuses to start.

## Step 31: RateLimit with a name

The `RateLimit` middleware now takes a **name** and its own allowance, so it can be used for more than one limit:

In `internal/middleware/ratelimit.go`: add 1 line, change 5 lines, remove 1 line.

**Where:** the `import` block · line 12

**Before**

```go:del=2
	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/logging"
)
```

**After**

```go
	"toko/internal/apperror"
	"toko/internal/logging"
)
```

**Where:** function `RateLimit` · lines 18–22

**Before**

```go:del=3-4,6-7
// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
func RateLimit(limiter *redis_rate.Limiter, cfg config.RateConfig) gin.HandlerFunc {
	limit := redis_rate.PerMinute(cfg.PerMinute)
	return func(c *gin.Context) {
		// key "api:<IP>"; redis_rate adds the prefix "rate:", so in Redis: rate:api:<IP>
		res, err := limiter.Allow(c.Request.Context(), "api:"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
```

**After**

```go:add=3-5,7-8
// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
// name keeps counts apart: "api" for every request, "login" just for logins.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<IP>"; redis_rate adds the prefix "rate:", e.g. in Redis: rate:api:<IP>
		res, err := limiter.Allow(c.Request.Context(), name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
```

**Where:** function `RateLimit` · line 29

**Before**

```go:del=3
			return
		}
		c.Header("X-RateLimit-Limit", strconv.Itoa(cfg.PerMinute)) // allowance per minute
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
```

**After**

```go:add=3
			return
		}
		c.Header("X-RateLimit-Limit", strconv.Itoa(perMinute)) // allowance per minute
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
```

- `name` becomes the key prefix: the counts `api:<IP>` and `login:<IP>` are kept apart in Redis.
- `perMinute` is passed in directly, so the middleware doesn't need to know what is inside `RateConfig`.

## Step 31: the per-email limit (1/2)

The per-email limit can't live in middleware, because the email is only known after the JSON body is read. Its place is the service:

```go
// allowLogin: login attempt limit per email. It still holds even when
// the attacker keeps switching IPs, because it counts the email.
func (s *AuthService) allowLogin(ctx context.Context, email string) error {
	res, err := s.limiter.Allow(ctx, "login:email:"+email, s.emailLimit)
	if err != nil {
		// Redis has a problem: log it, then still serve the login
		logging.From(ctx).Warn("login limit failed", "error", err)
		return nil
	}
	if res.Allowed == 0 {
		return apperror.New(http.StatusTooManyRequests, "too_many_attempts", "too many login attempts, try again later", nil)
	}
	return nil
}
```

- Its key is `login:email:<email>`. The email is already lowercase, so `Budi@Example.com` counts under the same key.
- When the allowance is used up, the answer is a 429 `AppError` with a new code, `too_many_attempts`. It differs from `rate_limited`, so a client app can show the right message, for example "wait a moment before trying to log in again".
- If Redis has a problem, it is logged and the login is still served, just like in `RateLimit`.

## Step 31: the per-email limit (2/2)

`AuthService` now keeps the limiter and its allowance, and `Login` checks that limit **before** anything else:

In `internal/service/auth.go`: add 11 lines, change 5 lines.

**Where:** struct `AuthService` · lines 18–19

**Before**

```go:del=3-4
// AuthService: register and login
type AuthService struct {
	users     repository.UserRepository
	dummyHash []byte // a fake bcrypt hash, used when the email is not registered
}
```

**After**

```go:add=3-6
// AuthService: register and login
type AuthService struct {
	users      repository.UserRepository
	limiter    *redis_rate.Limiter
	emailLimit redis_rate.Limit // login attempt limit per email
	dummyHash  []byte           // a fake bcrypt hash, used when the email is not registered
}
```

**Where:** function `NewAuthService` · line 25

**Before**

```go:del=3
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository) *AuthService {
	// made once at start, with the same cost as real user hashes
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
```

**After**

```go:add=3
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository, limiter *redis_rate.Limiter, rate config.RateConfig) *AuthService {
	// made once at start, with the same cost as real user hashes
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
```

**Where:** function `NewAuthService` · line 31

**Before**

```go:del=3
		panic(err) // only fails when the password is longer than 72 bytes
	}
	return &AuthService{users: users, dummyHash: dummy}
}
```

**After**

```go:add=3-8
		panic(err) // only fails when the password is longer than 72 bytes
	}
	return &AuthService{
		users:      users,
		limiter:    limiter,
		emailLimit: redis_rate.PerMinute(rate.LoginEmailPerMinute),
		dummyHash:  dummy,
	}
}
```

**Where:** method `AuthService.Login` · line 51

**Before**

```go:del=2
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		// still run bcrypt (the result is not used), so it takes as long as a wrong password
```

**After**

```go:add=2-6
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	email := strings.ToLower(in.Email)
	if err := s.allowLogin(ctx, email); err != nil {
		return model.User{}, err
	}
	u, err := s.users.ByEmail(ctx, email)
	if errors.Is(err, model.ErrNotFound) {
		// still run bcrypt (the result is not used), so it takes as long as a wrong password
```

- `allowLogin` is called before looking up the user and before bcrypt. Refused guesses don't load the database or the CPU.
- Registered email or not, the count is the same. So this limit doesn't leak which emails are registered either.

## Step 31: handler and main.go

`Register` in the auth handler takes a middleware just for the login route:

In `internal/handler/auth.go`: add 1 line, change 2 lines.

**Where:** method `AuthHandler.Register` · lines 21–24

**Before**

```go:del=3,6
}

func (h *AuthHandler) Register(r gin.IRouter) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", h.login)
}
```

**After**

```go:add=3-4,7
}

// Register adds the /auth routes. loginLimit: a rate limit just for login.
func (h *AuthHandler) Register(r gin.IRouter, loginLimit gin.HandlerFunc) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", loginLimit, h.login)
}
```

In `cmd/api/main.go`: add 2 lines, change 3 lines.

**Where:** function `main` · line 72

**Before**

```go:del=3
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db)))

	r := gin.New()                  // empty, no built-in middleware
```

**After**

```go:add=3-4
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
	limiter := redis_rate.NewLimiter(rdb) // one limiter, used by several limits
	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db), limiter, cfg.Rate))

	r := gin.New()                  // empty, no built-in middleware
```

**Where:** function `main` · lines 92–97

**Before**

```go:del=3,8
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
		middleware.RateLimit(redis_rate.NewLimiter(rdb), cfg.Rate), // 6. request limit per IP
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	h.Register(r)
	authH.Register(r)
	r.Run(cfg.Server.Addr)
}
```

**After**

```go:add=3,8-9
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute), // 6. request limit per IP
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	h.Register(r)
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute))
	r.Run(cfg.Server.Addr)
}
```

- One `limiter` is made once, then used for all three limits.
- `POST /auth/login` goes through two rate limit middlewares: the general one (`api`) from `r.Use`, then the special one (`login`) on its route. The per-email limit is in the service.

## Step 31: run and try it (1/2)

Six wrong guesses at budi's account from `127.0.0.1`, then the **right** password from another IP, `[::1]`:

```bash
for i in 1 2 3 4 5 6; do
  curl -s -w ' %{http_code}\n' -H 'Content-Type: application/json' \
    -X POST http://127.0.0.1:8080/auth/login \
    -d "{\"email\":\"budi@example.com\",\"password\":\"tebakan12$i\"}"
done
curl -s -w ' %{http_code}\n' -H 'Content-Type: application/json' \
  -X POST 'http://[::1]:8080/auth/login' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} 429
{"error":{"code":"too_many_attempts","message":"too many login attempts, try again later"}} 429
```

- The first 5 guesses get checked (401). The 6th guess is refused with `too_many_attempts`.
- Last line: from another IP, even with the right password, budi's account stays locked. Switching IPs doesn't help the attacker.
- The price: the real budi has to wait a moment too. The allowance of 5 per minute refills one every 12 seconds. About 15 seconds later, the same login from `[::1]` works:

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}} 200
```

## Step 31: run and try it (2/2)

Still from `127.0.0.1`, six more logins, this time to different emails (`user1@example.com` to `user6@example.com`):

```text
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"invalid_login","message":"wrong email or password"}} 401
{"error":{"code":"rate_limited","message":"too many requests"}} 429
{"error":{"code":"rate_limited","message":"too many requests"}} 429
Retry-After: 6
X-Ratelimit-Limit: 10
X-Ratelimit-Remaining: 0
```

Every new email has its own allowance, but this IP has already tried 10 times (6 for budi, 4 here). The per-IP login limit refuses it with `rate_limited`, and `X-Ratelimit-Limit: 10` shows which limit was hit. The counts in Redis:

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

Other routes are not locked. `GET /products/1` from `127.0.0.1` is still served from the general allowance:

```text
HTTP/1.1 200 OK
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44
```

## Step 31: but something is still missing

Login is safe now, but it **doesn't give back anything yet** that can be used in the next request. Log in, then add and delete a product **without** anything from that login:

```bash
curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
curl -s -w ' %{http_code}\n' -X POST localhost:8080/products \
  -H 'Content-Type: application/json' -d '{"name":"Keju","price":30000}'
curl -i -X DELETE localhost:8080/products/6
```

```text
{"message":"login ok","user":{"id":1,"email":"budi@example.com"}}
{"id":6,"name":"Keju","price":30000,"created_at":"2026-12-29T14:42:40.211057+07:00","updated_at":"2026-12-29T14:42:40.211057+07:00"} 201
HTTP/1.1 204 No Content
```

- First line: the login response holds nothing that could be sent again in the next request.
- `POST` and `DELETE` without logging in still get **201** and **204**. Login and the product routes aren't connected at all yet.

In step 32 login hands out a **token**, and the write routes require it.

**Now our API can** stop password guessing, both from one IP and from many IPs attacking one account.

## Step 32: JWT token

In this step you will hand out a token at login, then require that token for POST, PUT, and DELETE.

**Problem:** at the end of step 31, login only answers "login ok", and `POST /products` without logging in still works. HTTP doesn't remember anything between requests, so the next request (for example `DELETE /products/3`) can't prove that its sender has logged in.

The fix is a **token**, something like a concert wristband. When login succeeds, the server gives a token. The client sends that token in a header on every following request:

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

## Step 32: what a JWT is

A **JWT** (*JSON Web Token*) is a token that holds data plus a **signature**. The data inside is called **claims**, for example the user ID and the expiry time. The signature is made with a **secret** (a secret key) only the server knows. If the token's content changes even slightly, the signature no longer matches and the token is rejected.

```bash
go get github.com/golang-jwt/jwt/v5
```

The secret and the token lifetime go into the config:

In `config.yaml`: add 3 lines.

**Where:** the `auth:` section · insert after line 23

**After**

```yaml:add=3-5
  login_per_minute: 10 # POST /auth/login, per IP
  login_email_per_minute: 5 # POST /auth/login, per email
auth:
  secret: "ganti-dengan-rahasia-panjang" # example only: set it through the env APP_AUTH_SECRET
  token_ttl: 15m # the token is valid for 15 minutes
```

The `secret` value in `config.yaml` is only an **example**. This file goes into Git, so anyone who reads the repo can see it. The real secret is set through the env var `APP_AUTH_SECRET`.

## Step 32: a safe secret, checked at start

Anyone who knows the secret can make a fake token, for example "I am user 1". So `Validate` from step 15 gets three new rules:

In `internal/config/config.go`: add 11 lines.

**Where:** new struct `AuthConfig` · insert after line 57

**After**

```go:add=3-7
}

type AuthConfig struct {
	Secret   string        `mapstructure:"secret"`    // the key that signs tokens
	TokenTTL time.Duration `mapstructure:"token_ttl"` // how long a token is valid
}

// Load reads the config file, then APP_... env vars override the same keys.
func Load(path string) (*Config, error) {
```

**Where:** new `const exampleSecret` · insert after line 77

**After**

```go:add=3-5
	return &cfg, nil
}

// exampleSecret: the example value in config.yaml. Anyone can read it, so it must not be used.
const exampleSecret = "ganti-dengan-rahasia-panjang"

// Validate checks every value. All mistakes are collected first,
```

**Where:** method `Config.Validate` · insert after line 101

**After**

```go:add=3-5
	check(c.Cache.NegativeTTL > 0, "cache.negative_ttl must be more than 0 (got %s)", c.Cache.NegativeTTL)
	check(c.Rate.PerMinute >= 1, "rate.per_minute must be at least 1 (got %d)", c.Rate.PerMinute)
	check(c.Auth.Secret != exampleSecret, "auth.secret is still the example from config.yaml: set APP_AUTH_SECRET")
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	check(c.Rate.LoginPerMinute >= 1 && c.Rate.LoginEmailPerMinute >= 1,
		"rate.login_per_minute and login_email_per_minute must be at least 1")
```

| Rule | Why |
| --- | --- |
| not the example value | anyone can read the example value |
| at least 32 characters | a short secret is easy to guess by trying many possibilities |
| `token_ttl` more than 0 | a token without a sensible lifetime must not be made |

The server is started without `APP_AUTH_SECRET`, then with a secret that is too short (`APP_AUTH_SECRET=rahasia`):

```text
2026/12/29 14:43:52 config: invalid config:
auth.secret is still the example from config.yaml: set APP_AUTH_SECRET
auth.secret must be at least 32 characters (got 28)
```

```text
2026/12/29 14:43:52 config: invalid config:
auth.secret must be at least 32 characters (got 7)
```

The server refuses to run, and the message points straight at what to fix.

## Step 32: making and checking tokens

`AuthService` now takes a `config.AuthConfig`, and `Login` ends with `return s.newToken(u.ID)` instead of returning the user:

```go
// newToken makes a JWT holding the user ID, signed with the secret (HS256)
func (s *AuthService) newToken(userID int64) (string, error) {
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(userID, 10), // who owns the token
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // after this the token is rejected
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// ParseToken checks the signature and expiry, then returns the user ID
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	},
		jwt.WithValidMethods([]string{"HS256"}), // reject tokens with another algorithm
		jwt.WithExpirationRequired(),            // reject tokens without an expiry
	)
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- `newToken` makes a token. `Subject` holds the user ID, `ExpiresAt` the expiry time.
- `SignedString([]byte(s.cfg.Secret))` signs the token with the secret.
- `ParseToken` checks the signature and the expiry, then returns the user ID.
- `WithValidMethods` rejects tokens that use another algorithm. Without it, an attacker could send a token with an algorithm we don't expect.
- `WithExpirationRequired` rejects tokens without an `exp`. Such a token would be valid forever.

## Step 32: the Auth middleware

New file `internal/middleware/auth.go`:

```go
// Auth requires the header "Authorization: Bearer <token>".
// If the token is valid, the user ID is stored with c.Set("user_id", ...).
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Next()
	}
}

// unauthorized: record a 401 AppError, then stop the chain. ErrorHandler writes the JSON.
func unauthorized(c *gin.Context, message string) {
	c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", message, nil))
	c.Abort()
}
```

- `strings.CutPrefix(..., "Bearer ")` takes the token from the `Authorization` header. If there is none, answer 401 `login required`.
- If the token isn't valid or has expired, answer 401 `invalid or expired token`.
- If it is valid, the user ID is stored with `c.Set("user_id", ...)`, then `c.Next()` passes on to the handler.

`unauthorized` works just like the rate limit in step 28: record an `AppError` with `c.Error`, then `c.Abort()` so the handler doesn't run. `ErrorHandler` writes the JSON.

## Step 32: only for write routes

Middleware can be attached to **a single route**, just by writing it before the handler. `g.POST("", auth, h.create)` means: run `auth` first, then `h.create`. GET doesn't get `auth`, so it stays open to everyone:

In `internal/handler/product.go`: add 1 line, change 5 lines.

**Where:** method `ProductHandler.Register` · lines 22–23

**Before**

```go:del=1-2
// Register mounts every product route on the router
func (h *ProductHandler) Register(r gin.IRouter) {
	g := r.Group("/products")
```

**After**

```go:add=1-3
// Register adds all product routes to the router.
// GET is open to everyone; POST, PUT, DELETE must pass the auth middleware first.
func (h *ProductHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	g := r.Group("/products")
```

**Where:** method `ProductHandler.Register` · lines 27–29

**Before**

```go:del=2-4
	g.GET("/:id", h.get)
	g.POST("", h.create)
	g.PUT("/:id", h.update)
	g.DELETE("/:id", h.delete)
}
```

**After**

```go:add=2-4
	g.GET("/:id", h.get)
	g.POST("", auth, h.create)
	g.PUT("/:id", auth, h.update)
	g.DELETE("/:id", auth, h.delete)
}
```

The login handler now sends the token:

In `internal/handler/auth.go`: change 2 lines.

**Where:** method `AuthHandler.login` · line 48

**Before**

```go:del=2
	}
	u, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
```

**After**

```go:add=2
	}
	token, err := h.svc.Login(c.Request.Context(), in)
	if err != nil {
```

**Where:** method `AuthHandler.login` · line 53

**Before**

```go:del=2
	}
	c.JSON(http.StatusOK, gin.H{"message": "login ok", "user": u})
}
```

**After**

```go:add=2
	}
	c.JSON(http.StatusOK, gin.H{"token": token}) // the client stores this token
}
```

## Step 32: main.go

In `main.go`, the `Auth` middleware is created and passed to `Register`. CORS also has to allow the `Authorization` header:

In `cmd/api/main.go`: add 2 lines, change 3 lines.

**Where:** function `main` · line 73

**Before**

```go:del=2
	limiter := redis_rate.NewLimiter(rdb) // one limiter, used by several limits
	authH := handler.NewAuthHandler(service.NewAuthService(repository.NewGormUser(db), limiter, cfg.Rate))
```

**After**

```go:add=2-3
	limiter := redis_rate.NewLimiter(rdb) // one limiter, used by several limits
	authSvc := service.NewAuthService(repository.NewGormUser(db), limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
```

**Where:** function `main` · line 86

**Before**

```go:del=2
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type"},
			ExposeHeaders: []string{ // headers JavaScript may read
```

**After**

```go:add=2
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{ // headers JavaScript may read
```

**Where:** function `main` · line 97

**Before**

```go:del=2
	r.NoMethod(handler.NoMethod) // 405 as JSON
	h.Register(r)
	// login: a per-IP rate limit stricter than the general one
```

**After**

```go:add=2-3
	r.NoMethod(handler.NoMethod) // 405 as JSON
	// product write routes (POST, PUT, DELETE) need login
	h.Register(r, middleware.Auth(authSvc))
	// login: a per-IP rate limit stricter than the general one
```

## Step 32: run and try it (1/2)

```bash
curl -s -X POST 127.0.0.1:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMTM0LCJpYXQiOjE3OTg1MzAyMzR9.l45f-B9jWoOTGaDgbwzlu0Y1Xjmv9adgxgKn63fZ8To"}
```

This token has three parts separated by dots. Its middle part is only written in **base64** (a way of writing data as letters and digits), not locked. Anyone can read it:

```bash
echo "$TOKEN" | cut -d. -f2 | base64 -d
```

```text
{"sub":"1","exp":1798531134,"iat":1798530234}
```

It holds user ID 1, the expiry time, and the time it was made. The difference between `exp` and `iat` is 900 seconds, the 15 minutes from `token_ttl`. So never put secret data in a JWT.

## Step 32: run and try it (2/2)

How to send the token: add `-H "Authorization: Bearer $TOKEN"` to curl. Four requests in a row: `POST /products` without a token, with the token from login, with the token's last 3 letters replaced by `xyz`, then `GET /products/1` without a token:

```text
{"error":{"code":"unauthorized","message":"login required"}} 401
{"id":7,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:43:54.115659+07:00","updated_at":"2026-12-29T14:43:54.115659+07:00"} 201
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"} 200
```

Then the server is started with `APP_AUTH_TOKEN_TTL=1s`. After logging in, we wait 2 seconds, then `DELETE /products/7`:

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
```

| What we see | What it means |
| --- | --- |
| first line 401, second line 201 | without a token it is refused, with a token it is allowed |
| third line 401 | a token changed even slightly is rejected right away, because its signature no longer matches |
| fourth line 200 | GET stays open without a token |
| 401 after 2 seconds | an expired token is rejected |

## Step 32: but something is still missing

Anyone may register. Try signing up as `iseng@example.com`, logging in, then deleting the Mentega product (id 7) with that token:

```text
{"id":4,"email":"iseng@example.com"} 201
HTTP/1.1 204 No Content
```

Look at `204 No Content`: the product really was deleted. A token only proves "this user has logged in", not "this user may change products". In a real shop, buyers must not change the product list.

In step 33 we give every user a **role**: a normal buyer or an admin. Only admins may write products.

**Now our API can** allow data changes only for users who have logged in, with a secret that is checked when the server starts.

## Step 33: the admin role

In this step you will give every user a **role**: `customer` (a buyer) or `admin`. Only admins may add, change, and delete products.

**What it is for:** telling "logged in" apart from "allowed to do this". In step 32, the freshly registered user `iseng@example.com` could delete a product. Now they can still log in, but only an admin can change products.

There are two different answers for two different problems:

| Status | What it means | Example |
| --- | --- | --- |
| `401 Unauthorized` | "who are you?": not logged in, or the token is not valid | `POST /products` without a token |
| `403 Forbidden` | "I know who you are, but you are not allowed" | a customer tries `DELETE /products/4` |

The plan: a `role` column in the `users` table, the role goes into the token, then a new `RequireAdmin` middleware checks it.

## Step 33: a role column through a migration

A new migration file, just like the `users` table in step 29:

```sql
-- +goose Up
ALTER TABLE users
    ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'customer'
    CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```

- `DEFAULT 'customer'`: existing users and every new user automatically become customers.
- `CHECK (role IN ('customer', 'admin'))`: the database refuses any other value, even if some code has a typo.

The `User` struct gets a `Role` field, and the role names are written once as constants:

In `internal/model/user.go`: add 7 lines.

**Where:** struct `User` and the `const` block · line 10

**After**

```go:add=3,5-10
	Email        string `json:"email"`
	PasswordHash string `json:"-"` // json:"-": never sent to the client
	Role         string `json:"role"`
}

// User roles. Only admins may change products.
const (
	RoleCustomer = "customer" // buyer: every new user
	RoleAdmin    = "admin"
)

// AuthInput: the body for register and login
```

Register always makes a customer. The client can't pick its own role, because `AuthInput` has no `role` field:

In `internal/service/auth.go`: change 1 line.

**Where:** method `AuthService.Register` · line 55

**Before**

```go:del=3
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
```

**After**

```go:add=3
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash), Role: model.RoleCustomer}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
```

## Step 33: the role inside the token

So the middleware doesn't have to ask the database on every request, the role is written into the token:

```go
// claims: the token contents. RegisteredClaims holds sub, exp, and iat; we add Role ourselves.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// newToken makes a JWT holding the user ID and role, signed with the secret (HS256)
func (s *AuthService) newToken(u model.User) (string, error) {
	now := time.Now()
	c := claims{
		Role: u.Role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   strconv.FormatInt(u.ID, 10), // who owns the token
			IssuedAt:  jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // after this the token is rejected
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString([]byte(s.cfg.Secret))
}

// ParseToken checks the signature and expiry, then returns the user ID and role
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	},
		jwt.WithValidMethods([]string{"HS256"}), // reject tokens with another algorithm
		jwt.WithExpirationRequired(),            // reject tokens without an expiry
	)
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}
```

- `claims` is our own token content: `Role` plus all the standard content from `jwt.RegisteredClaims` (`sub`, `exp`, `iat`). Writing `jwt.RegisteredClaims` inside a struct without a field name is called **embedding**: all its fields become fields of `claims` too.
- `newToken` now takes the whole `model.User`, so it can write both the ID and the role.
- `ParseToken` returns three values: the ID, the role, and an error.

The role in the token can't be faked: if `"customer"` is changed to `"admin"`, the signature no longer matches.

## Step 33: the RequireAdmin middleware

`Auth` now stores the role too, and there is a new middleware in the same file:

```go
// Auth requires the header "Authorization: Bearer <token>".
// If the token is valid, the user ID and role are stored with c.Set.
func Auth(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "login required")
			return
		}
		userID, role, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Set("role", role)
		c.Next()
	}
}

// RequireAdmin: only admins may pass. Placed after Auth.
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			// 403: we know who you are (logged in), but you are not allowed
			c.Error(apperror.New(http.StatusForbidden, "forbidden", "admin only", nil))
			c.Abort()
			return
		}
		c.Next()
	}
}
```

`RequireAdmin` runs **after** `Auth`, so by the time it runs, the role is already set. If the user isn't an admin, answer 403.

The product write routes get two middlewares, in order:

In `internal/handler/product.go`: change 5 lines.

**Where:** method `ProductHandler.Register` · lines 23–24

**Before**

```go:del=2-3
// Register adds all product routes to the router.
// GET is open to everyone; POST, PUT, DELETE must pass the auth middleware first.
func (h *ProductHandler) Register(r gin.IRouter, auth gin.HandlerFunc) {
	g := r.Group("/products")
```

**After**

```go:add=2-3
// Register adds all product routes to the router.
// GET is open to everyone; POST, PUT, DELETE must pass the auth and admin middleware first.
func (h *ProductHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	g := r.Group("/products")
```

**Where:** method `ProductHandler.Register` · lines 28–30

**Before**

```go:del=2-4
	g.GET("/:id", h.get)
	g.POST("", auth, h.create)
	g.PUT("/:id", auth, h.update)
	g.DELETE("/:id", auth, h.delete)
}
```

**After**

```go:add=2-4
	g.GET("/:id", h.get)
	g.POST("", auth, admin, h.create)
	g.PUT("/:id", auth, admin, h.update)
	g.DELETE("/:id", auth, admin, h.delete)
}
```

In `cmd/api/main.go`: change 2 lines.

**Where:** function `main` · lines 98–99

**Before**

```go:del=2-3
	r.NoMethod(handler.NoMethod) // 405 as JSON
	// product write routes (POST, PUT, DELETE) need login
	h.Register(r, middleware.Auth(authSvc))
	// login: a per-IP rate limit stricter than the general one
```

**After**

```go:add=2-3
	r.NoMethod(handler.NoMethod) // 405 as JSON
	// product write routes (POST, PUT, DELETE) need login, and must be admin
	h.Register(r, middleware.Auth(authSvc), middleware.RequireAdmin())
	// login: a per-IP rate limit stricter than the general one
```

## Step 33: the first admin

If every new user is a customer, where does the first admin come from? **Not** through the API, for example "the first user is automatically admin" or a `role` field at register: whoever signs up first could become admin.

The safe way: the server's owner changes it directly in the database, because only they have access to it:

```bash
psql -c "UPDATE users SET role = 'admin' WHERE email = 'budi@example.com';" \
  -c "SELECT id, email, role FROM users ORDER BY id;"
```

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

After that Budi has to **log in again**. His old token still holds `"role":"customer"`, and a token doesn't change by itself.

## Step 33: run and try it (1/2)

When the server starts, the new migration runs:

```text
time=2026-12-29T14:45:25.073+07:00 level=INFO msg="migrate: OK    up 00004_add_user_role.sql (9.66ms)"
```

A new user is automatically a customer:

```bash
curl -s -X POST 127.0.0.1:8080/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"citra@example.com","password":"citra12345"}'
```

```text
{"id":5,"email":"citra@example.com","role":"customer"} 201
```

The token of `iseng@example.com` now carries the role, and `DELETE /products/4` is refused:

```text
{"role":"customer","sub":"4","exp":1798531225,"iat":1798530325}
{"error":{"code":"forbidden","message":"admin only"}} 403
```

## Step 33: run and try it (2/2)

The order for Budi: `POST /products` before he is made admin, the `UPDATE` in psql (previous slide), `POST` again with the old token, then log in again and `POST` with the new token:

```text
{"error":{"code":"forbidden","message":"admin only"}} 403
{"error":{"code":"forbidden","message":"admin only"}} 403
{"role":"admin","sub":"1","exp":1798531225,"iat":1798530325}
{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:45:25.556509+07:00","updated_at":"2026-12-29T14:45:25.556509+07:00"} 201
```

With no token at all, `DELETE /products/4` is still 401:

```text
{"error":{"code":"unauthorized","message":"login required"}} 401
```

And the database refuses an unknown role:

```text
ERROR:  new row for relation "users" violates check constraint "users_role_check"
```

| What we see | What it means |
| --- | --- |
| the old token is still 403 | the role is read from the token, so a role change only applies after logging in again |
| the new token holds `"role":"admin"`, then 201 | an admin may write products |
| 401 without a token, 403 for a customer | two different problems, two different answers |
| `violates check constraint` | the `CHECK` in the migration guards the `role` column |

## Step 33: but something is still missing

The rate limit from step 28 counts **per IP**. What if Budi and Ani work in one office, on one Wi-Fi? On the internet, they show up with the same IP.

An experiment with a limit of 3 requests per minute (`APP_RATE_PER_MINUTE=3`): Budi sends 3 `GET /products/1` with his token, then Ani sends one with her own token:

```text
budi: 200
budi: 200
budi: 200
{"error":{"code":"rate_limited","message":"too many requests"}} ani: 429
```

The key in Redis:

```text
rate:api:127.0.0.1
```

Ani has sent only one request, but it is refused right away, because Budi used up the allowance. There is only one count for one IP.

In step 34 we count the allowance **per user** for those who are logged in, and still per IP for guests.

**Now our API can** tell buyers and admins apart, so only admins may change products.

## Step 34: rate limit per user

In this step you will count the request allowance **per user** for those who are logged in, and still **per IP** for guests.

**What it is for:** users on the same IP (one office, one Wi-Fi, one mobile network) don't use up each other's allowance. Like at the end of step 33: Budi used up the allowance, and Ani got the 429.

**An ordering problem:** the rate limit runs for **every** route, early in the middleware chain. But `Auth` from step 32 is only attached to the write routes, at the end of the chain. So when the rate limit runs, nobody knows yet who sent the request.

The fix: `Auth` is split into two middlewares.

| Middleware | Attached to | Its job |
| --- | --- | --- |
| `Authenticate` | every route, before the rate limit | "who are you?" If there is a valid token, store the ID and role. Without the header, go on as a **guest** |
| `RequireLogin` | write routes | "you must be logged in." If there is no user ID yet, answer 401 |

`RequireAdmin` from step 33 stays the same.

## Step 34: Authenticate and RequireLogin

```go
// Authenticate runs for every route: if there is a valid header
// "Authorization: Bearer <token>", the user ID and role are stored with c.Set.
// Without the header, the request goes on as a guest.
func Authenticate(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		header := c.GetHeader("Authorization")
		if header == "" {
			c.Next() // guest
			return
		}
		token, ok := strings.CutPrefix(header, "Bearer ")
		if !ok || token == "" {
			unauthorized(c, "invalid or expired token")
			return
		}
		userID, role, err := auth.ParseToken(token)
		if err != nil { // wrong signature, expired, or broken
			unauthorized(c, "invalid or expired token")
			return
		}
		c.Set("user_id", userID)
		c.Set("role", role)
		c.Next()
	}
}

// RequireLogin: only users who are logged in (set by Authenticate) may pass
func RequireLogin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if _, ok := c.Get("user_id"); !ok {
			unauthorized(c, "login required")
			return
		}
		c.Next()
	}
}
```

- No `Authorization` header: `c.Next()` right away, as a guest. Product GETs stay open.
- A header with a wrong or expired token: still 401, even on a GET route. A client that sends a broken token should find out, not be quietly treated as a guest.
- `RequireLogin` only checks: has `Authenticate` set `user_id`?

## Step 34: RateLimit with `by`

`RateLimit` gets a new parameter `by`: a function that answers "whose count is this?".

In `internal/middleware/ratelimit.go`: add 15 lines, change 4 lines.

**Where:** function `RateLimit` · lines 15–22

**Before**

```go:del=3,6,9-10
)

// RateLimit caps the number of requests per IP. The count lives in Redis,
// so it stays right even with more than one server running.
// name keeps counts apart: "api" for every request, "login" just for logins.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<IP>"; redis_rate adds the prefix "rate:", e.g. in Redis: rate:api:<IP>
		res, err := limiter.Allow(c.Request.Context(), name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
```

**After**

```go:add=3,6-7,10-11
)

// RateLimit limits the number of requests. The count is kept in Redis,
// so it stays right even with more than one server running.
// name keeps counts apart: "api" for every request, "login" just for logins.
// by answers "whose count is this?": ByIP or ByUser.
func RateLimit(limiter *redis_rate.Limiter, name string, perMinute int, by func(*gin.Context) string) gin.HandlerFunc {
	limit := redis_rate.PerMinute(perMinute)
	return func(c *gin.Context) {
		// key "<name>:<by>"; redis_rate adds the prefix "rate:", e.g. in Redis: rate:api:user:1
		res, err := limiter.Allow(c.Request.Context(), name+":"+by(c), limit)
		if err != nil {
			// Redis has a problem: log it, then still serve the request
```

**Where:** new function `ByIP` and new function `ByUser` · insert after line 41

**After**

```go:add=3-16
	}
}

// ByIP: a count per client IP
func ByIP(c *gin.Context) string {
	return "ip:" + c.ClientIP()
}

// ByUser: a count per user when logged in (set by Authenticate), per IP for guests.
// Users on the same IP (one office, one Wi-Fi) do not use up each other's allowance.
func ByUser(c *gin.Context) string {
	if id, ok := c.Get("user_id"); ok {
		return fmt.Sprintf("user:%d", id)
	}
	return ByIP(c)
}
```

| Function | Key in Redis | Used for |
| --- | --- | --- |
| `ByIP` | `rate:login:ip:127.0.0.1` | login: before logging in, all we know is the IP |
| `ByUser` | `rate:api:user:1`, or `rate:api:ip:...` for guests | every request |

The prefixes `user:` and `ip:` keep the two kinds of count from ever mixing up.

## Step 34: main.go

`Authenticate` is attached as middleware number 6, right before the rate limit. The product routes use `RequireLogin` instead of `Auth`:

In `cmd/api/main.go`: add 1 line, change 3 lines.

**Where:** function `main` · line 94

**Before**

```go:del=2
		}),
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute), // 6. request limit per IP
	)
```

**After**

```go:add=2-3
		}),
		middleware.Authenticate(authSvc),                                            // 6. who is logged in (if there is a token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. a limit per user, or per IP for guests
	)
```

**Where:** function `main` · lines 99–101

**Before**

```go:del=2,4
	// product write routes (POST, PUT, DELETE) need login, and must be admin
	h.Register(r, middleware.Auth(authSvc), middleware.RequireAdmin())
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute))
	r.Run(cfg.Server.Addr)
```

**After**

```go:add=2,4
	// product write routes (POST, PUT, DELETE) need login, and must be admin
	h.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	r.Run(cfg.Server.Addr)
```

## Step 34: run and try it

The same limit, 3 requests per minute (`APP_RATE_PER_MINUTE=3`). Budi sends 3 `GET /products/1`, Ani one, then Budi once more. Last, a guest without a token:

```text
budi: 200
budi: 200
budi: 200
ani: 200
{"error":{"code":"rate_limited","message":"too many requests"}} budi: 429
tamu: 200
```

The keys in Redis:

```text
rate:api:ip:127.0.0.1
rate:api:user:1
rate:api:user:3
```

A broken token (`Bearer abc.def.ghi`), then a header that isn't Bearer (`Basic ...`), then `DELETE /products/8` without a token and with Ani's token:

```text
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
{"error":{"code":"unauthorized","message":"login required"}} 401
{"error":{"code":"forbidden","message":"admin only"}} 403
```

| What we see | What it means |
| --- | --- |
| `ani: 200` after Budi's 3 requests | Ani has her own allowance |
| `budi: 429` | Budi is still limited |
| three different keys | one count per user (1 = Budi, 3 = Ani), and one for guests from that IP (`tamu` = guest) |
| 401, 401, 403 at the end | login and admin are still guarded as in step 33 |

## Step 34: but something is still missing

An access token lives 15 minutes. That is short on purpose: a stolen token can't be used for long. But as a result, every 15 minutes the user has to log in again with their password.

An experiment with a token lifetime of 2 seconds (`APP_AUTH_TOKEN_TTL=2s`): log in, `GET /products/1` with that token, then repeat 3 seconds later:

```text
GET dengan token: 200
{"error":{"code":"unauthorized","message":"invalid or expired token"}} (3 detik kemudian) 401
```

(`dengan token` = with the token, `3 detik kemudian` = 3 seconds later.) The only way now: send the password again. And the user can't **log out** either:

```bash
curl -s -w ' %{http_code}\n' -X POST 127.0.0.1:8080/auth/logout
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} 404
```

In step 35 we add a **refresh token**: a second token with a long life, only for asking for a new access token without the password, and it can be deleted at logout.

**Now our API can** share the request allowance fairly per user, even when many users are on the same IP.

## Step 35: refresh token and logout

In this step you will hand out **two** tokens at login, add `POST /auth/refresh` to ask for new tokens without the password, and `POST /auth/logout`.

**What it is for:** the access token stays short-lived (safe if stolen), but the user doesn't have to type their password every 15 minutes. And logout really takes away the ability to ask for new tokens.

| | Access token | Refresh token |
| --- | --- | --- |
| Form | JWT (step 32) | 26 random letters, holding no data at all |
| Lifetime | short: 15 minutes | long: 30 days |
| Sent to | every request, in the `Authorization` header | only `POST /auth/refresh` and `POST /auth/logout` |
| Stored by the server? | no. The server only checks the signature | yes, in Redis. That is why it can be deleted |

Refresh tokens use **rotation**: each time one is used, it stops working right away, and the client gets a new refresh token. So one refresh token can be used only **once**. If it is stolen and the thief uses it first, the real owner is refused at refresh time and knows something is wrong.

## Step 35: config and model

The refresh token lifetime goes into the config, and it must be longer than the access token's:

In `config.yaml`: add 1 line, change 1 line.

**Where:** the `auth:` section · line 26

**Before**

```yaml:del=3
auth:
  secret: "ganti-dengan-rahasia-panjang" # example only: set it through the env APP_AUTH_SECRET
  token_ttl: 15m # the token is valid for 15 minutes
```

**After**

```yaml:add=3-4
auth:
  secret: "ganti-dengan-rahasia-panjang" # example only: set it through the env APP_AUTH_SECRET
  token_ttl: 15m # an access token is valid for 15 minutes
  refresh_ttl: 720h # a refresh token is valid for 30 days
```

In `internal/config/config.go`: add 1 line.

**Where:** method `Config.Validate` · insert after line 113

**After**

```go:add=3
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	check(c.Auth.RefreshTTL > c.Auth.TokenTTL, "auth.refresh_ttl must be longer than token_ttl (got %s)", c.Auth.RefreshTTL)
	check(c.Rate.LoginPerMinute >= 1 && c.Rate.LoginEmailPerMinute >= 1,
		"rate.login_per_minute and login_email_per_minute must be at least 1")
```

The answer to login and refresh now has a fixed shape, and the body for refresh and logout holds only the refresh token:

In `internal/model/user.go`: add 13 lines.

**Where:** new struct `Tokens` and new struct `RefreshInput` · insert after line 24

**After**

```go:add=3-15
}

// Tokens: the answer to login and refresh
type Tokens struct {
	AccessToken  string `json:"access_token"`  // JWT, sent with every request
	RefreshToken string `json:"refresh_token"` // only for POST /auth/refresh and /auth/logout
	TokenType    string `json:"token_type"`    // always "Bearer"
	ExpiresIn    int    `json:"expires_in"`    // access token lifetime, in seconds
}

// RefreshInput: the body for refresh and logout
type RefreshInput struct {
	RefreshToken string `json:"refresh_token" binding:"required"`
}

// ErrEmailTaken: returned by the repository when the email is already registered
var ErrEmailTaken = errors.New("email already registered")
```

## Step 35: login hands out two tokens

`Login` now ends with `return s.issue(ctx, u)`. The `issue` function makes both tokens:

```go
// issue makes a new access token (JWT) and refresh token for the user
func (s *AuthService) issue(ctx context.Context, u model.User) (model.Tokens, error) {
	access, err := s.newToken(u)
	if err != nil {
		return model.Tokens{}, err
	}
	refresh := rand.Text() // crypto/rand: 26 random letters (128 bits), impossible to guess
	// store the hash, not the token: if Redis leaks, the tokens are still safe
	if err := s.rdb.Set(ctx, refreshKey(refresh), u.ID, s.cfg.RefreshTTL).Err(); err != nil {
		return model.Tokens{}, err
	}
	return model.Tokens{
		AccessToken:  access,
		RefreshToken: refresh,
		TokenType:    "Bearer",
		ExpiresIn:    int(s.cfg.TokenTTL.Seconds()),
	}, nil
}

// refreshKey: the Redis key for one refresh token, e.g. toko:refresh:3f2a...
func refreshKey(token string) string {
	sum := sha256.Sum256([]byte(token))
	return "toko:refresh:" + hex.EncodeToString(sum[:])
}
```

- `rand.Text()` from the `crypto/rand` package makes 26 random letters. It can't be guessed, and it holds no data, so it needs no signature.
- What is stored in Redis is the SHA-256 **hash** of that token, not the token. Its value is the user ID, with a lifetime of `refresh_ttl`. If Redis leaks, the real tokens are still unknown.
- Redis deletes that key by itself after 30 days, so nothing needs cleaning up.

`AuthService` gets a `*redis.Client` as a new parameter, so `main.go` needs just one change: `service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)`.

## Step 35: refresh with rotation

```go
// Refresh swaps a refresh token for a new pair of tokens (rotation:
// the old token stops working right away, so each refresh token can be used only once).
func (s *AuthService) Refresh(ctx context.Context, refreshToken string) (model.Tokens, error) {
	// GetDel: read and delete in one step, so two simultaneous requests
	// cannot use the same token
	userID, err := s.rdb.GetDel(ctx, refreshKey(refreshToken)).Int64()
	if errors.Is(err, redis.Nil) {
		return model.Tokens{}, errBadRefresh
	}
	if err != nil {
		return model.Tokens{}, err
	}
	// read the user again: the latest role goes into the new access token
	u, err := s.users.ByID(ctx, userID)
	if errors.Is(err, model.ErrNotFound) {
		return model.Tokens{}, errBadRefresh // the user was deleted
	}
	if err != nil {
		return model.Tokens{}, err
	}
	return s.issue(ctx, u)
}
```

- `GetDel` reads the key's value **and** deletes it, in one Redis command. If two simultaneous requests use the same refresh token, only one gets the user ID.
- `redis.Nil` means the key doesn't exist: the token is unknown, already used, logged out, or expired. All of these get the same 401.
- The user is read again from the database with `ByID` (a new method on `UserRepository`). So if their role changed (step 33), the new access token carries the latest role right away, without logging in again.

## Step 35: logout and the new routes

```go
// Logout deletes the refresh token. An access token already issued stays valid
// until it expires (token_ttl at most), which is why its lifetime is short.
func (s *AuthService) Logout(ctx context.Context, refreshToken string) error {
	return s.rdb.Del(ctx, refreshKey(refreshToken)).Err()
}
```

Logout just deletes the refresh token's key from Redis. Two new routes in the auth handler:

```go
// Register adds the /auth routes. loginLimit: a rate limit just for login.
func (h *AuthHandler) Register(r gin.IRouter, loginLimit gin.HandlerFunc) {
	g := r.Group("/auth")
	g.POST("/register", h.register)
	g.POST("/login", loginLimit, h.login)
	g.POST("/refresh", h.refresh)
	g.POST("/logout", h.logout)
}
```

The `logout` handler answers `204 No Content`: success, with no body. The `refresh` handler reads a `RefreshInput`, calls `Refresh`, then sends the new `Tokens`.

## Step 35: run and try it (1/2)

```bash
curl -s -X POST 127.0.0.1:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzYzLCJpYXQiOjE3OTg1MzA0NjN9.ds_D2UPZ-oBiBQSLsUO7i7ONmCADvxQ0oF6JRHb7Q0E","refresh_token":"MLAZZDGX5PIWVHYCSAGGVVOTKG","token_type":"Bearer","expires_in":900}
```

What Redis holds: the key, its value, then its remaining lifetime in seconds:

```bash
redis-cli --scan --pattern 'toko:refresh:*'
redis-cli get toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
redis-cli ttl toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
```

```text
toko:refresh:43bd3929a0c44956395e7855eb39e994bc558f4cc349067eb16aa1c195062549
1
2592000
```

| What we see | What it means |
| --- | --- |
| `"expires_in":900` | the access token is valid for 900 seconds = 15 minutes |
| the key holds a hash, not `MLAZZ...` | the real refresh token is not stored anywhere on the server |
| value `1` | it belongs to user 1, Budi |
| `2592000` | 30 days in seconds |

## Step 35: run and try it (2/2)

Three requests: log in, then refresh with the refresh token from login (`YEB6...`, about 1 second later), then refresh again with the **same** `YEB6...`. The refresh command:

```bash
curl -s -X POST 127.0.0.1:8080/auth/refresh -H 'Content-Type: application/json' \
  -d '{"refresh_token":"YEB6WZ6DLABB4JKBOTLOW5UNEJ"}'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzgxLCJpYXQiOjE3OTg1MzA0ODF9.bw6Siep5yQ9Aqs5-9tB5xG6Lrb8_tuI5QYw2s-oUnfQ","refresh_token":"YEB6WZ6DLABB4JKBOTLOW5UNEJ","token_type":"Bearer","expires_in":900}
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4iLCJzdWIiOiIxIiwiZXhwIjoxNzk4NTMxMzgzLCJpYXQiOjE3OTg1MzA0ODN9.sQXG_YSbXPNfxPU3RSZmm5wwzgiVqwX4GAuqWGISGTs","refresh_token":"LCBMJQFJFIQZRVUDSTD2CRFCS7","token_type":"Bearer","expires_in":900}
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} 401
```

Then log out with the newest refresh token, try a refresh with that token, and count the keys in Redis:

```text
204
{"error":{"code":"invalid_refresh_token","message":"invalid or expired refresh token"}} 401
keys after logout:
0
```

Last, with `APP_AUTH_TOKEN_TTL=2s`: log in (only `expires_in` is shown), wait 3 seconds, `GET /products/1` with the old access token, then refresh and `GET` with the new access token:

```text
{"expires_in":2}
{"error":{"code":"unauthorized","message":"invalid or expired token"}} 401
GET dengan access token baru: 200
```

(`dengan access token baru` = with the new access token.) The access token expired, but the user needs no password: a refresh is enough. The old refresh token is refused (rotation), and after logout nothing is left in Redis.

## Step 35: a limit worth knowing

Logout deletes the refresh token, but an **access token** already handed out can't be pulled back: the server doesn't store it. The experiment: log in, log out, then `POST /products` with the access token from that login:

```text
logout: 204
{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-29T14:47:49.849808+07:00","updated_at":"2026-12-29T14:47:49.849808+07:00"} POST dengan access token lama: 201
```

(`dengan access token lama` = with the old access token.) That access token stays valid until it expires, 15 minutes at most. This is why its lifetime is short.

If an app needs instant revocation (a bank, for example), the server has to keep a list of revoked tokens (a *denylist*) and check it on every request. That adds one Redis question to every request, and we don't build it here: for an online shop, a 15-minute lifetime is enough. The full explanation is in [Golang JWT: Access Tokens & Refresh Tokens](#jwt--refresh-token) and [Golang JWT: Logout & Revoking Tokens](#jwt--logout-revoke).

## Step 35: but something is still missing

The server waits for the database for as long as it takes. To test this, the `products` table is locked from `psql` for 8 seconds, as if another query were very slow:

```sql
BEGIN; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(8); COMMIT;
```

While it is locked, `GET /products` waits too. A curl limited to 6 seconds (`--max-time 6`) gives up without getting any answer:

```bash
curl -s --max-time 6 -o /dev/null -w 'status %{http_code} time %{time_total}\n' 127.0.0.1:8080/products; echo "exit $?"
```

```text
status 000 time 6.000705
exit 28
```

| What we see | What it means |
| --- | --- |
| `status 000` | the server answered nothing at all |
| `time 6.000705` | curl waited until its own limit ran out |
| `exit 28` | curl's exit code for a timeout |

The server never decides "this is taking too long". It waits as long as the database waits. In step 36 we give every request a time limit.

**Now our API can** extend a login without the password through a refresh token, and log out properly.

## Step 36: a time limit per request

In this step you will give every request a time limit, so the server stops waiting when something takes too long.

**What it is for:** stopping one slow query from holding the client and a database connection without limit. It is better to answer `504` (**Gateway Timeout**, "the server took too long to answer") after a few seconds than to make the client wait forever.

**Problem:** at the end of step 35, `GET /products` waited for the locked table with no limit. curl gave up after 6 seconds with status `000`: the server never answered at all.

## Step 36: what a context is

In step 6 we called a **context** a "note" that travels with one request. Now we use the most useful thing in it: **news of a cancel**.

Think of a context as a **stopwatch** passed from hand to hand: the handler gives it to the service, the service to the repository, the repository to GORM. Anyone holding it can ask "has the time run out yet?".

| New term | What it means |
| --- | --- |
| `ctx` | the variable name usually used for a context |
| `context.WithTimeout(parent, d)` | makes a new context from the `parent` context, with a stopwatch of `d` (for example 2 seconds) |
| **cancelled** | the stopwatch ran out, or was stopped by hand. Once cancelled, a context can't come back to life |
| `ctx.Done()` | the context's "bell": quiet while the context is alive, rings as soon as the context is cancelled |
| `context.DeadlineExceeded` | Go's built-in error that means "cancelled because the time ran out" |

A context **does not force** any code to stop. It only carries the news. Only code that listens for the bell stops.

## Step 36: the idea

What happens to `GET /products` while the table is locked, with a 2-second limit:

| No | What happens | The code |
| --- | --- | --- |
| 1 | the request comes in. The middleware makes a new context with a 2-second stopwatch | `context.WithTimeout(c.Request.Context(), d)` |
| 2 | that context is attached to the request, then the handler runs | `c.Request.WithContext(ctx)`, then `c.Next()` |
| 3 | the handler, service and repository pass that context on to GORM. The query is sent, then waits for the table to be released | `db.WithContext(ctx)` |
| 4 | second 2: the stopwatch runs out, the `ctx.Done()` bell rings | (automatic) |
| 5 | GORM hears that bell, stops waiting, then returns an error that wraps `context.DeadlineExceeded` | (inside GORM) |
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

New file `internal/middleware/timeout.go`:

```go
// Timeout gives every request a time limit. Database and Redis calls that use
// c.Request.Context() stop automatically when the time runs out.
func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // required: release the timer when the request ends
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}
```

| Line | What it means |
| --- | --- |
| `context.WithTimeout(c.Request.Context(), d)` | make a new context from the request's context, with a stopwatch of `d`. It returns **two** things: `ctx` and `cancel` (number 1) |
| `ctx` | the new context, to be passed on to the handler |
| `cancel` | a function that stops the stopwatch by hand |
| `defer cancel()` | call `cancel` when the middleware finishes (number 7) |
| `c.Request = c.Request.WithContext(ctx)` | replace the request with a copy that carries the new `ctx` (number 2) |
| `c.Next()` | run the handler. The middleware waits on this line until the handler is done |

## Step 36: why `defer cancel()`

Most requests finish long before the limit. For example, a normal `GET /products`: 7.2 ms.

| Without `cancel()` | With `defer cancel()` |
| --- | --- |
| the request finishes in 7.2 ms, but the stopwatch keeps running until the limit runs out | the stopwatch is stopped as soon as the request finishes |
| every request leaves one stopwatch behind in memory | nothing is left behind |

- `defer` means "run this when the function finishes", however it ends: success, error, or time running out.
- Calling `cancel` after the time has run out is safe: it has no effect.
- The new context is made from `c.Request.Context()`, so it is also cancelled if the client leaves first, as in step 6.

## Step 36: how the query knows time is up

The handler doesn't check the stopwatch itself. It only **passes the context on**, as it has done since steps 6 and 9 (number 3):

| Where | The line | What it does |
| --- | --- | --- |
| handler `list` | `h.svc.List(c.Request.Context(), q)` | takes the context from the request (now holding the stopwatch), then gives it to the service |
| service | `s.repo.List(ctx, q.Q, q.AfterID, q.Limit)` | passes it on to the repository |
| repository | `r.db.WithContext(ctx)` | gives it to GORM |
| GORM | (inside the library) | waits for the database's answer **while** listening for the `ctx.Done()` bell. Whichever comes first wins |

So not a single line in the handler, service or repository has to change.

What does **not** stop: code that doesn't take a context, for example `time.Sleep` or a long loop. This middleware doesn't "kill" the handler. It only rings the bell.

## Step 36: mapped to 504

When the time runs out, GORM returns an error that wraps `context.DeadlineExceeded` (number 5). One new branch in `ErrorHandler` turns it into a 504 (number 6):

In `internal/middleware/errors.go`: add 3 lines.

**Where:** the `import` block · insert after line 3

**After**

```go:add=2
import (
	"context"
	"errors"
	"net/http"
```

**Where:** function `ErrorHandler` · insert after line 41

**After**

```go:add=3-4
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
```

- `errors.Is` (step 25) looks inside the wrapping, so GORM's error is still recognised as `context.DeadlineExceeded`.
- This branch comes before `default`, so a timeout no longer becomes a 500.

## Step 36: attaching the middleware

The time limit comes from the config, and is checked at start too (step 15):

In `config.yaml`: add 1 line.

**Where:** the `server:` section · insert after line 3

**After**

```yaml:add=3
  addr: ":8080"
  mode: debug # debug or release
  request_timeout: 5s # time limit for one request
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

In `internal/config/config.go`: add 2 lines, change 2 lines.

**Where:** struct `ServerConfig` · lines 26–27

**Before**

```go:del=2-3
type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}
```

**After**

```go:add=2-4
type ServerConfig struct {
	Addr           string        `mapstructure:"addr"`
	Mode           string        `mapstructure:"mode"`
	RequestTimeout time.Duration `mapstructure:"request_timeout"`
}
```

**Where:** method `Config.Validate` · insert after line 98

**After**

```go:add=3
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(c.Server.RequestTimeout > 0, "server.request_timeout must be more than 0 (got %s)", c.Server.RequestTimeout)
	check(slices.Contains([]string{"debug", "release", "test"}, c.Server.Mode),
		"server.mode must be debug, release, or test (got %q)", c.Server.Mode)
```

Then `Timeout` is attached last (number 8), closest to the handler:

In `cmd/api/main.go`: add 1 line.

**Where:** function `main` · insert after line 95

**After**

```go:add=3
		middleware.Authenticate(authSvc),                                            // 6. who is logged in (if there is a token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. a limit per user, or per IP for guests
		middleware.Timeout(cfg.Server.RequestTimeout),                               // 8. a time limit per request
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
```

## Step 36: run and try it

To see it quickly, the time limit is lowered to 2 seconds through an env var, then the table is locked the same way, this time for 4 seconds:

```bash
APP_SERVER_REQUEST_TIMEOUT=2s go run ./cmd/api
```

Two `GET /products`: the first while the table is still locked, the second after the lock is released:

```text
{"error":{"code":"timeout","message":"server took too long to respond"}} 504
[{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"},{"id":2,"name":"Teh","price":15000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"},{"id":3,"name":"Susu Coklat","price":23000,"created_at":"2026-12-29T12:11:57.025637+07:00","updated_at":"2026-12-29T14:23:21.471172+07:00"},{"id":4,"name":"Roti","price":12000,"created_at":"2026-12-29T14:28:24.695227+07:00","updated_at":"2026-12-29T14:28:24.695227+07:00"},{"id":8,"name":"Mentega","price":25000,"created_at":"2026-12-29T14:45:25.556509+07:00","updated_at":"2026-12-29T14:45:25.556509+07:00"},{"id":9,"name":"Selai","price":22000,"created_at":"2026-12-29T14:47:49.849808+07:00","updated_at":"2026-12-29T14:47:49.849808+07:00"}] 200
```

The server log for those two requests:

```text
time=2026-12-29T14:48:51.337+07:00 level=ERROR msg=request request_id=ed72eae696e22df0 method=GET path=/products route=/products status=504 latency=2.007329529s
time=2026-12-29T14:48:53.358+07:00 level=INFO msg=request request_id=0b7a5ac662d0c175 method=GET path=/products route=/products status=200 latency=7.204267ms
```

| Event | Status | `latency` in the log |
| --- | --- | --- |
| `GET /products` while the table is locked | 504 | 2.007 seconds |
| `GET /products` after the lock is released | 200 | 7.2 ms |

Look at `latency=2.007329529s` in the log: the request stops right after 2 seconds with a clear JSON answer, even though the table is still locked. Once the lock is released, requests are back to normal. The full explanation is in [Golang Gin: Context, Goroutines & Timeout](#gin--context).

## Step 36: but something is still missing

Shop products need photos. Try sending a small PNG image, `kopi.png`. The option `-F image=@kopi.png` sends the file `kopi.png` as a field named `image`:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png 127.0.0.1:8080/images
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

There is no route that accepts files yet. In step 37 we start with the simplest upload of one file.

**Now our API can** stop waiting for work that takes too long and tell the client clearly.

## Step 37: uploading one file

In this step you will build a route that accepts one image file and saves it in a folder.

**What it is for:** shop products need photos. The admin app (or Postman, or curl) sends an image file to the API, and the API stores it. Sending a file to a server is called an **upload**.

**Problem:** up to step 36, our API only accepts JSON. Files aren't sent as JSON. Browsers and curl send files in the **`multipart/form-data`** format: one body with several parts (**fields**), and each part can be text or a file. Like an envelope holding several sheets: a letter (text) and a photo (a file).

We start with the **simplest** version, then improve it over six steps. At every step we check it with curl, then look for what is still missing:

| Step | What is added |
| --- | --- |
| 37 (this one) | upload one file, saved as it is |
| 38 | upload many files at once |
| 39 | simple checks: required, count, size, extension, unique name |
| 40 | the complete version: body limit, real content check, admin only, check everything first, config |
| 41 | saved files can be downloaded through a URL |
| 42 | the image is attached to a product |

## Step 37: the upload handler (1/2)

A new file, `internal/handler/upload.go`:

```go
package handler

import (
	"net/http"
	"path/filepath"

	"github.com/gin-gonic/gin"

	"toko/internal/apperror"
)

// UploadHandler: receives product image files and saves them in the dir folder.
type UploadHandler struct {
	dir string
}

func NewUploadHandler(dir string) *UploadHandler {
	return &UploadHandler{dir: dir}
}

func (h *UploadHandler) Register(r gin.IRouter) {
	r.POST("/images", h.single)
}
```

- `UploadHandler` keeps the target folder's name in its `dir` field. Its route is `POST /images`.

## Step 37: the upload handler (2/2)

```go
// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // the field name in the form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	dst := filepath.Join(h.dir, file.Filename) // save with the original name from the client
	if err := c.SaveUploadedFile(file, dst); err != nil {
		c.Error(err) // failed to write to disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
}
```

- `c.FormFile("image")` looks for the form part named `image` that holds a file. The result is a `*multipart.FileHeader`: the file name, its size, and a way to open its content. Nothing is saved yet.
- `filepath.Join(h.dir, file.Filename)` builds the target path, for example `uploads/kopi.png`. The file name is taken as it is from the client.
- `c.SaveUploadedFile(file, dst)` copies the file's content to `dst`. The `uploads` folder is created automatically if it doesn't exist.
- If there is no `image` field, the handler sends a 400 `AppError` through `c.Error`, just like `paramID` in step 26.

## Step 37: main.go

In `cmd/api/main.go`: add 2 lines.

**Where:** function `main` · insert after line 74

**After**

```go:add=3
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler("uploads") // target folder for uploads

	r := gin.New()                  // empty, no built-in middleware
```

**Where:** function `main` · insert after line 103

**After**

```go:add=3
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	uploadH.Register(r)
	r.Run(cfg.Server.Addr)
}
```

The upload handler is created with the folder `"uploads"`, then its routes are registered. The target folder is still written straight in the code. It moves to the config in step 40.

## Step 37: run and try it (1/2)

Get a small PNG image ready. Any image will do; we use `kopi.png` (73 bytes).

```bash
go run ./cmd/api
curl -i -F image=@kopi.png localhost:8080/images
```

- `-F` makes curl send `multipart/form-data`.
- `image=@kopi.png` means: the field `image`, whose content is the **file** `kopi.png`. The `@` means "read from a file".

## Step 37: run and try it (2/2)

The response from curl, then the content of the `uploads` folder:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59
X-Request-Id: f4d9800b9a0c6958
Date: Tue, 29 Dec 2026 07:50:53 GMT
Content-Length: 29

{"file":"kopi.png","size":73}
total 4
-rw-r--r-- 1 jason jason 73 Dec 29 14:50 kopi.png
```

Look at `201 Created` and the body `{"file":"kopi.png","size":73}`: the server received a 73-byte file. The last line comes from `ls -l uploads` (a command that lists a folder's content with sizes): there is a `kopi.png` of 73 bytes, the same as the original file. So its content was copied whole.

| Request | Status | Response |
| --- | --- | --- |
| `-F image=@kopi.png` | 201 | `{"file":"kopi.png","size":73}` |
| `-F name=kopi` (a form without a file) | 400 | `{"error":{"code":"bad_request","message":"field image is required"}}` |

## Step 37: but something is still missing

The upload works. Now let's send some odd things:

```bash
# another file (78 bytes), but sent with the name kopi.png
curl -F 'image=@kopi-baru.png;filename=kopi.png' localhost:8080/images
# plain text named .png
echo 'echo hacked' > virus.png
curl -F image=@virus.png localhost:8080/images
# a 50 MB file
head -c 52428800 /dev/zero > raksasa.png
curl -F image=@raksasa.png localhost:8080/images
```

- `;filename=kopi.png` changes the file name curl sends.
- `echo 'echo hacked' > virus.png` creates a plain text file named `virus.png`.
- `head -c 52428800 /dev/zero > raksasa.png` creates a file holding 50 MB of zeros.

| Attempt | Response | What happens |
| --- | --- | --- |
| another file named `kopi.png` | 201 `{"file":"kopi.png","size":78}` | the old `kopi.png` (73 bytes) is **overwritten**, gone without a warning |
| the text file `virus.png` | 201 `{"file":"virus.png","size":12}` | saved. `file uploads/virus.png` answers `ASCII text`, not an image |
| `raksasa.png`, 50 MB | 201 `{"file":"raksasa.png","size":52428800}` | saved in full, with no size limit |
| every attempt above | | sent **without a token**: anyone can fill up the server's disk |

Look at the Response column: all of them are 201. The `file` command in the second row is a program that guesses a file's type from its content.

## Step 37: what about dangerous file names?

The file name comes from the client. Let's try names that try to get out of the `uploads` folder. This attack is called **path traversal**: `..` means "the folder above", so `../../config.yaml` tries to write a file two folders above `uploads`:

| Name sent | Result |
| --- | --- |
| `../../config.yaml` | 201, saved as `uploads/config.yaml`. Go already strips the folder part (`filepath.Base` in the `mime/multipart` package), so it **can't get out** of the folder |
| `..\..\evil.exe` | 201, saved inside `uploads` with that odd name. On Linux, `\` is not a folder separator. The file doesn't show up in a plain `ls` because its name starts with a dot |
| `..` | 500. The server tries to write to `uploads/..` (the project folder itself), fails with `open .: is a directory`, and the project folder's permissions change from `755` to `750` |

The cause of that 500 is in the server log, with its `request_id`:

```text
time=2026-12-29T14:50:54.397+07:00 level=ERROR msg="request failed" request_id=a2d2e6ab5dbb2e23 error="open .: is a directory"
```

So path traversal with `/` is **already prevented by Go**. But a name from the client still can't be trusted: it can overwrite another file, it can be odd, and it can cause a 500 error.

**Now our API can** accept one file, but it accepts **anything**: any name, any content, any size, from anyone. We fix this bit by bit. Before that, step 38 adds uploading many files.

## Step 38: uploading many files

In this step you will accept several files at once in one request.

**What it is for:** a product usually has several photos (front, side, packaging). It is handier to send them in **one request**.

**Problem:** `c.FormFile` only takes the **first file**. A test with step 37's code, two files in the same field:

```bash
curl -F image=@kopi.png -F image=@teh.png localhost:8080/images
```

The result is 201 `{"file":"kopi.png","size":73}`, and `ls uploads` only holds `kopi.png`. Look: there is only one file name in the response. The file `teh.png` is ignored without any message.

## Step 38: c.MultipartForm

For many files, use `c.MultipartForm()`, which reads the **whole form** at once. A new route, `POST /images/many`:

In `internal/handler/upload.go`: add 20 lines.

**Where:** method `UploadHandler.Register` · insert after line 22

**After**

```go:add=3
func (h *UploadHandler) Register(r gin.IRouter) {
	r.POST("/images", h.single)
	r.POST("/images/many", h.many)
}
```

**Where:** new method `UploadHandler.many` · insert after line 38

**After**

```go:add=3-21
	c.JSON(http.StatusCreated, gin.H{"file": file.Filename, "size": file.Size})
}

// many: many files at once, all with the field name "images"
func (h *UploadHandler) many(c *gin.Context) {
	form, err := c.MultipartForm() // the whole form: text fields and files
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err))
		return
	}
	files := form.File["images"] // []*multipart.FileHeader
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, file.Filename)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, file.Filename)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
}
```

- `form.File` is a **map** (key → value pairs): field name → list of files (`[]*multipart.FileHeader`). Every file is sent with the same field name, `images`.
- `form.Value` (not used here) holds the plain text fields of the same form.
- Every file is saved the same way as in step 37.

## Step 38: run and try it

```bash
curl -i -F images=@kopi.png -F images=@teh.png localhost:8080/images/many
```

`-F` can be repeated. Every `-F images=@...` adds one file to the `images` field.

| Request | Status | Response |
| --- | --- | --- |
| `-F images=@kopi.png -F images=@teh.png` | 201 | `{"count":2,"files":["kopi.png","teh.png"]}` |
| a JSON body (`-H 'Content-Type: application/json' -d '{}'`) | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |

Look at `"count":2` and the two file names in the response. `ls -l uploads` now holds `kopi.png` and `teh.png`, 73 bytes each. Second row: a body that isn't multipart is rejected with 400.

## Step 38: but something is still missing

Three attempts: a form with no file, 30 files at once (the `for` loop builds 30 `-F` options), and a mix of odd files:

```bash
# a form with no file at all
curl -F title=kosong localhost:8080/images/many
# 30 files at once
args=""; for i in $(seq 30); do args="$args -F images=@kopi.png;filename=k$i.png"; done
curl $args localhost:8080/images/many
# a real PNG + text + a random 3 MB file
head -c 3145728 /dev/urandom > besar.jpg
curl -F images=@teh.png -F images=@virus.png -F images=@besar.jpg localhost:8080/images/many
```

| Attempt | Status | Response |
| --- | --- | --- |
| a form with no file | 201 | `{"count":0,"files":[]}`: "success", although nothing was uploaded |
| 30 files at once | 201 | `{"count":30,"files":["k1.png","k2.png",...]}`, and the `uploads` folder now holds 32 files |
| `teh.png` + `virus.png` + `besar.jpg` (3 MB) | 201 | `{"count":3,"files":["teh.png","virus.png","besar.jpg"]}` |

All of them get 201, including the ones that are clearly wrong. Plus every shortcoming from step 37. What we will fix in step 39:

| Shortcoming | Simple fix |
| --- | --- |
| no file still gives 201 | at least 1 file is required |
| no limit on the number of files | 5 files at most |
| no size limit | `file.Size` at most 2 MiB (about 2 MB) |
| any content is accepted | the **extension** (the end of the file name) must be `.png`, `.jpg`, or `.jpeg` |
| files with the same name overwrite each other | make a new, unique name |

**Now our API can** accept many files in one request.

## Step 39: simple checks

In this step you will reject files that are clearly wrong, with the simplest checks.

**Problem:** the five shortcomings in the table above. We fix them the **simplest** way first, using only the data already in the `*multipart.FileHeader`: `Size` and `Filename`.

The rules go at the top of `upload.go`:

```go
const (
	maxFiles = 5       // at most 5 files per request
	maxSize  = 2 << 20 // 2 MiB per file
)

// allowed extensions, taken from the file name
var allowedExt = map[string]bool{".png": true, ".jpg": true, ".jpeg": true}
```

- `maxFiles` and `maxSize` are the limits on count and size. `2 << 20` means 2 × 1,048,576 bytes = **2 MiB**.
- `allowedExt` is the list of allowed extensions.

## Step 39: the check and uniqueName functions

At the end of `upload.go`:

```go
// check: simple checks for one file, from its size and name
func check(file *multipart.FileHeader) error {
	if file.Size > maxSize {
		return apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "each file must be at most 2 MiB", nil)
	}
	ext := strings.ToLower(filepath.Ext(file.Filename)) // "Foto.PNG" -> ".png"
	if !allowedExt[ext] {
		return apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "only .png and .jpg files are allowed", nil)
	}
	return nil
}

// uniqueName: a new name from the current time, so files don't overwrite each other
func uniqueName(file *multipart.FileHeader) string {
	ext := strings.ToLower(filepath.Ext(file.Filename))
	return strconv.FormatInt(time.Now().UnixNano(), 10) + ext // e.g. 1798086134123456789.png
}
```

- `filepath.Ext("Foto.PNG")` gives `.PNG`, then `strings.ToLower` turns it into `.png`.
- `check` rejects a file that is too big, then a file whose extension isn't on the list.
- The error statuses are chosen to fit: **413** Payload Too Large ("too big") for the size, **415** Unsupported Media Type ("file type not supported") for the file type.
- `uniqueName` doesn't use the original name. The new name is made from the current time in nanoseconds, plus the extension.

## Step 39: used in single

```go
func (h *UploadHandler) single(c *gin.Context) {
	file, err := c.FormFile("image") // the field name in the form
	if err != nil {
		c.Error(apperror.New(http.StatusBadRequest, "bad_request", "field image is required", err))
		return
	}
	if err := check(file); err != nil {
		c.Error(err)
		return
	}
	name := uniqueName(file)
	if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
		c.Error(err) // failed to write to disk: 500
		return
	}
	c.JSON(http.StatusCreated, gin.H{"file": name, "size": file.Size})
}
```

The order: read the file, **check** it, make a new name, and only then save. The response now holds the new name, not the name from the client.

## Step 39: used in many

```go
	files := form.File["images"] // []*multipart.FileHeader
	if len(files) == 0 {
		c.Error(apperror.New(http.StatusBadRequest, "no_file", "send at least one file in field images", nil))
		return
	}
	if len(files) > maxFiles {
		c.Error(apperror.New(http.StatusBadRequest, "too_many_files", "at most 5 files per request", nil))
		return
	}
	names := make([]string, 0, len(files))
	for _, file := range files {
		if err := check(file); err != nil {
			c.Error(err)
			return
		}
		name := uniqueName(file)
		if err := c.SaveUploadedFile(file, filepath.Join(h.dir, name)); err != nil {
			c.Error(err)
			return
		}
		names = append(names, name)
	}
	c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
```

The number of files is checked first (0 and more than 5 are rejected). Then every file is checked right before it is saved.

## Step 39: run and try it

To see the status without `-i`, add `-w ' [%{http_code}]\n'`: curl prints the status after the body. `echo halo > catatan.txt` creates a small text file to try:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@kopi.png localhost:8080/images
echo halo > catatan.txt
curl -s -w ' [%{http_code}]\n' -F image=@catatan.txt localhost:8080/images
```

| Attempt | Status | Response |
| --- | --- | --- |
| `kopi.png` | 201 | `{"file":"1798530680947614345.png","size":73}` |
| another file named `kopi.png` | 201 | `{"file":"1798530680954178220.png","size":78}` |
| `catatan.txt` | 415 | `{"error":{"code":"unsupported_type","message":"only .png and .jpg files are allowed"}}` |
| `besar.jpg`, 3 MB | 413 | `{"error":{"code":"file_too_large","message":"each file must be at most 2 MiB"}}` |
| the name `..` | 415 | same as `catatan.txt` (in step 37 it became a 500) |
| many: no file | 400 | `{"error":{"code":"no_file","message":"send at least one file in field images"}}` |
| many: 6 files | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"count":2,"files":["1798530681037665152.png","1798530681037731732.png"]}` |

How to read this table:

- The first two rows: the file name in the response is now a number, not `kopi.png`. `ls -l uploads` holds two files (73 and 78 bytes). Files with the same name **no longer overwrite each other**.
- Wrong files are rejected with a clear code: 415, 413, or 400.

## Step 39: but something is still missing (1/2)

Send `virus.png` again, then one good file and one file that is too big in one request:

```bash
curl -s -w ' [%{http_code}]\n' -F image=@virus.png localhost:8080/images
curl -s -w ' [%{http_code}]\n' -F images=@kopi.png -F images=@besar.jpg localhost:8080/images/many
ls uploads
```

| Attempt | Status | What happens |
| --- | --- | --- |
| `virus.png` (text) | 201 `{"file":"1798530681044998050.png","size":12}` | it gets through. The extension is only a **name**, and the client writes the name |
| `kopi.png` + `besar.jpg` (3 MB) | 413 | but `kopi.png` was **already saved** first (the `uploads` folder gains 1 file: from 5 to 6). The client thinks everything failed, but half of it was saved |
| every attempt above | | still **without a token** |

Names made from the time are also easy to guess: if one file is called `1798530680947614345.png`, other files have names close to that number.

## Step 39: but something is still missing (2/2)

A 50 MB file is rejected with 413, but **when** is it rejected? We send it with the speed limited to 10 MB/second (`--limit-rate 10M`, like a fast internet connection), while watching the system's **temp folder** in another terminal. The temp folder is the folder for temporary files:

```bash
curl -s --limit-rate 10M -w ' [%{http_code}] upload=%{size_upload} time=%{time_total}\n' \
  -F image=@raksasa.png localhost:8080/images
# another terminal, while the upload runs
ls -l "${TMPDIR:-/tmp}" | grep multipart
```

| Time | What we see |
| --- | --- |
| second 4 | the temp folder holds `multipart-1117830974`, 38,207,341 bytes |
| second 5 | the 413 `file_too_large` response. curl records `upload=52429001 time=4.997162`: the **whole** 50 MB was sent first |
| after the response | `multipart-1117830974` (52,428,800 bytes) is **still there** |

Look at `upload=52429001` in the second row: the whole file was sent before it was rejected.

## Step 39: why the server takes in 50 MB first

- `file.Size` can only be checked **after** the whole body has been read. The server takes in 50 MB first, and only then rejects it.
- `router.MaxMultipartMemory` (32 MiB by default) is **not an upload limit**. It is only a memory limit. The rest is written to a temporary file on disk.

## Step 39: why the temporary file is left behind

Remember the result: `multipart-1117830974` (52,428,800 bytes) is **still there** after the response. Why?

1. **Where a big file is stored:** an upload bigger than `MaxMultipartMemory` (32 MiB) isn't kept in memory. Go writes it to the temp folder as a temporary file. That is `multipart-1117830974`.
2. **Who normally deletes it:** when the request ends, Go deletes that temporary file itself. But Go only looks at the form of the **original request**.
3. **Why it fails this time:** two of our middleware replace `c.Request` with a **copy** (`c.Request.WithContext(...)`): `Logger` (step 23, to store the logger) and `Timeout` (step 36). The handler reads the form through that copy, so the temporary file is recorded on the copy, not on the original request. Go cleans up the original request, and the file is missed.
4. **The fix (step 40):** the handler itself calls `RemoveAll()` once it is done with the form.

Like a cleaner who only clears the table written on the original order slip, while the guest has already moved to another table. We checked by sending `raksasa.png` again and counting temporary files one second after the response:

| Code that ran | Temporary files left |
| --- | --- |
| step 39 as it is | 1 |
| without `Timeout` | 1 (`Logger` still makes a copy) |
| without `Timeout`, and `Logger` not replacing the request | 0 |

So removing one middleware is not enough. It is safer for the handler to clean up itself.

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

## Step 39: the list of fixes

| Shortcoming | Fix in step 40 |
| --- | --- |
| the file content isn't checked | read the first 512 bytes with `http.DetectContentType` |
| a big body is read first | `http.MaxBytesReader`: stop reading as soon as the limit is passed |
| temporary files are left behind | `RemoveAll()` once the form has been used |
| a batch gets half saved | check **all** files first, then save; delete them again if it fails halfway |
| names can be guessed | random names from `crypto/rand` |
| no login | admin only: `RequireLogin` (step 34) and `RequireAdmin` (step 33) |
| limits written in the code | move them to `config.yaml` |

**Now our API can** reject files that are clearly wrong (no file, too many, too big, wrong extension), and files no longer overwrite each other.

## Step 40: a complete upload

In this step you will close the seven upload gaps from step 39, so uploads are ready for real use.

**Problem:** the seven shortcomings in step 39's table. The code will get much longer, so the upload rules move into a **service**, just like the products in step 7. The handler only deals with HTTP.

| Part | Its job |
| --- | --- |
| `config.yaml` + `UploadConfig` | the folder, the size limit per file, the number of files |
| `service/upload.go` (new) | count, size, real type, random name, save everything or nothing |
| `handler/upload.go` | body limit, read the form, turn form errors into an `AppError`, send the URLs |
| `main.go` | upload routes go through `RequireLogin` and `RequireAdmin`: admin only |

## Step 40: config

In `config.yaml`: add 4 lines.

**Where:** the `upload:` section · insert after line 28

**After**

```yaml:add=3-6
  token_ttl: 15m # an access token is valid for 15 minutes
  refresh_ttl: 720h # a refresh token is valid for 30 days
upload:
  dir: uploads # target folder for image files
  max_file_size: 2097152 # limit for one file in bytes (2 MiB)
  max_files: 5 # most files per request
```

In `internal/config/config.go`: add 9 lines.

**Where:** struct `Config` · insert after line 22

**After**

```go:add=3
	Rate     RateConfig     `mapstructure:"rate"`
	Auth     AuthConfig     `mapstructure:"auth"`
	Upload   UploadConfig   `mapstructure:"upload"`
}
```

**Where:** struct `AuthConfig` and struct `UploadConfig` · insert after line 63

**After**

```go:add=3-8
	TokenTTL   time.Duration `mapstructure:"token_ttl"`   // access token lifetime
	RefreshTTL time.Duration `mapstructure:"refresh_ttl"` // refresh token lifetime
}

type UploadConfig struct {
	Dir         string `mapstructure:"dir"`
	MaxFileSize int64  `mapstructure:"max_file_size"` // bytes per file
	MaxFiles    int    `mapstructure:"max_files"`
}
```

**Where:** method `Config.Validate` · insert after line 117

**After**

```go:add=3-4
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	check(c.Auth.RefreshTTL > c.Auth.TokenTTL, "auth.refresh_ttl must be longer than token_ttl (got %s)", c.Auth.RefreshTTL)
	check(c.Upload.Dir != "", "upload.dir is required")
	check(c.Upload.MaxFileSize >= 1 && c.Upload.MaxFiles >= 1, "upload.max_file_size and max_files must be at least 1")
	check(c.Rate.LoginPerMinute >= 1 && c.Rate.LoginEmailPerMinute >= 1,
		"rate.login_per_minute and login_email_per_minute must be at least 1")
```

- Three new upload settings: the target folder, the maximum size per file, and the maximum number of files.
- Viper reads `max_file_size` as a number of bytes. The values can be changed through env vars, for example `APP_UPLOAD_MAX_FILES=3`.
- `Validate` (step 15) gets two new rules: the folder is required, and both limits must be at least 1. A wrong config is refused as soon as the server starts.

## Step 40: UploadService (1/6)

A new file, `internal/service/upload.go`:

```go
// allowed types, taken from the file CONTENT, with the extension for the new name
var allowedTypes = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

// UploadService: the image upload rules (count, size, type) and how files are saved.
type UploadService struct {
	cfg config.UploadConfig
}

func NewUploadService(cfg config.UploadConfig) *UploadService {
	return &UploadService{cfg: cfg}
}

// MaxBody: the limit for the whole request body, for http.MaxBytesReader in the handler.
// Every file may be full size, plus 1 MiB for the multipart boundaries.
func (s *UploadService) MaxBody() int64 {
	return int64(s.cfg.MaxFiles)*s.cfg.MaxFileSize + 1<<20
}
```

- `allowedTypes` maps the type **detected from the file content** to the extension for the new name. A type such as `image/png` is called a **MIME type**: the standard name for a kind of file content. The extension from the client's name is no longer used.
- `MaxBody` = 5 × 2 MiB + 1 MiB = **11 MiB**, the biggest body that still makes sense. The extra 1 MiB is for the boundaries and headers of each multipart part.

## Step 40: UploadService (2/6)

`Save` starts by **checking** every file:

```go
// Save checks ALL files first, then saves. It returns the new file names.
// If one file fails to save, the files already saved are deleted again.
func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error) {
	if len(files) == 0 {
		return nil, apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", nil)
	}
	if len(files) > s.cfg.MaxFiles {
		msg := fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)
		return nil, apperror.New(http.StatusBadRequest, "too_many_files", msg, nil)
	}

	// 1. check everything; nothing has been written to disk yet
	exts := make([]string, len(files))
	for i, f := range files {
		ext, err := s.check(f)
		if err != nil {
			return nil, err
		}
		exts[i] = ext
	}
```

- The number of files is checked first: 0 files or more than `MaxFiles` is rejected with 400.
- Pass 1 (the first `for` loop) only **checks** each file's size and type through `check`. If one file is wrong, the function stops before anything is written to disk.

The errors use `AppError`, just like `AuthService` in step 29, because the service already knows the answer for the client (400, 413, 415).

## Step 40: UploadService (3/6)

Only when everything passes are the files saved:

```go
	// 2. only then save, one by one
	if err := os.MkdirAll(s.cfg.Dir, 0o755); err != nil {
		return nil, err
	}
	names := make([]string, 0, len(files))
	for i, f := range files {
		name, err := s.save(f, exts[i])
		if err != nil {
			s.remove(names) // don't leave a half-saved batch behind
			return nil, err
		}
		names = append(names, name)
	}
	return names, nil
}
```

- Pass 2 saves the files one by one. If saving fails halfway (a full disk, for example), `s.remove(names)` deletes the files already saved.
- The result: every file is saved, or none at all.

Other errors (failing to open or write a file) are returned as they are, then `ErrorHandler` answers 500 and logs the details.

## Step 40: UploadService (4/6)

```go
// check: the file size, then its real type from the first 512 bytes
func (s *UploadService) check(f *multipart.FileHeader) (string, error) {
	if f.Size > s.cfg.MaxFileSize {
		msg := fmt.Sprintf("%s: each file must be at most %d bytes", f.Filename, s.cfg.MaxFileSize)
		return "", apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", msg, nil)
	}
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	head := make([]byte, 512)
	n, _ := io.ReadFull(src, head) // small file: n < 512, that's fine
	ext, ok := allowedTypes[http.DetectContentType(head[:n])]
	if !ok {
		msg := f.Filename + ": only PNG and JPEG images are allowed"
		return "", apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", msg, nil)
	}
	return ext, nil
}
```

- `http.DetectContentType` reads the **marks at the start of the file content** (called *magic bytes*). Like the stamp on a book cover: a PNG always starts with `\x89PNG`, a JPEG with `\xFF\xD8\xFF`. Text named `virus.png` is detected as `text/plain; charset=utf-8`.
- `io.ReadFull` reads up to 512 bytes. Smaller files are fine: `n` holds the number of bytes read.

## Step 40: UploadService (5/6)

```go
// save writes one file with a random name. O_EXCL: fails if the name already exists,
// so an old file is never overwritten.
func (s *UploadService) save(f *multipart.FileHeader, ext string) (string, error) {
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	name := randomName(ext)
	path := filepath.Join(s.cfg.Dir, name)
	dst, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if err != nil {
		return "", err
	}
	_, err = io.Copy(dst, src)
	if cerr := dst.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		os.Remove(path) // throw away the partly written file
		return "", err
	}
	return name, nil
}
```

- `os.O_EXCL` makes `OpenFile` fail if the name already exists. So even if a random name happens to repeat, an old file is **never overwritten**.
- The service doesn't use `c.SaveUploadedFile`, because the service doesn't know about Gin. It does the same thing: open the file, create the target file, then `io.Copy` (copy the content from one file to another).

## Step 40: UploadService (6/6)

```go
// remove deletes files that were already saved (used when a batch fails)
func (s *UploadService) remove(names []string) {
	for _, name := range names {
		os.Remove(filepath.Join(s.cfg.Dir, name))
	}
}

// randomName: 16 random hex characters from crypto/rand, e.g. 3f9a1c0be2d47a65.png
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}
```

- `remove` is used in pass 2 when a batch fails halfway.
- `randomName` uses `crypto/rand`: 8 random bytes = 16 **hex** characters (digits 0-9 and letters a-f) that can't be guessed.

## Step 40: handler (1/2)

`UploadHandler` now takes the service, not a folder name:

```go
// Register: uploads are for admins only (log in first)
func (h *UploadHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	r.POST("/images", auth, admin, h.single)
	r.POST("/images/many", auth, admin, h.many)
}

// single: one file from the "image" field
func (h *UploadHandler) single(c *gin.Context) {
	h.limitBody(c)
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // delete temporary files, if any
	names, err := h.svc.Save([]*multipart.FileHeader{file})
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"url": "/uploads/" + names[0]})
}
```

- The upload routes go through `auth` and `admin`, just like `POST /products` (step 34): only admins may upload.
- `limitBody` is called **before** the form is read.
- `RemoveAll()` deletes the temporary files that were left behind in step 39. With an 11 MiB limit (smaller than `MaxMultipartMemory`, 32 MiB) everything usually stays in memory, but this is a safety net in case the limits in the config are raised.
- The response holds a **URL**, not just a file name.

## Step 40: handler (2/2)

```go
// many: up to max_files files from the "images" field
func (h *UploadHandler) many(c *gin.Context) {
	h.limitBody(c)
	form, err := c.MultipartForm()
	if err != nil {
		c.Error(formError(err))
		return
	}
	defer form.RemoveAll()
	names, err := h.svc.Save(form.File["images"])
	if err != nil {
		c.Error(err)
		return
	}
	urls := make([]string, len(names))
	for i, name := range names {
		urls[i] = "/uploads/" + name
	}
	c.JSON(http.StatusCreated, gin.H{"urls": urls})
}
```

`many` follows the same pattern for several files from the `images` field: limit the body, read the form, `defer form.RemoveAll()`, hand over to the service, then answer with a list of URLs.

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

The real result is on the "run and try it (2/2)" slide: 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent. In step 39, all 52,429,001 bytes were sent first, over 5 seconds.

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

## Step 40: `limitBody`

```go
// limitBody: a body over the limit stops being read, instead of being taken in first
func (h *UploadHandler) limitBody(c *gin.Context) {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())
}
```

| Part | What it means |
| --- | --- |
| `c.Request.Body` | the original body: a reader from the network |
| `http.MaxBytesReader(c.Writer, c.Request.Body, h.svc.MaxBody())` | wrap the original body in a counter, with a limit of `MaxBody()` = 11 MiB (number 1) |
| `c.Writer` | passed in so the wrapper can ask Go to close the connection after the response is sent (number 6) |
| `c.Request.Body = ...` | replace the body with its wrapper. Everything that reads the body after this (`FormFile`, `MultipartForm`) goes through the counter |

That is why `limitBody` must be called **before** the form is read. If it came after, the body would already be read in full, and the limit would be useless.

## Step 40: `formError`

```go
// formError: turns an error from reading the form into an AppError with the right status
func formError(err error) error {
	var tooBig *http.MaxBytesError
	switch {
	case errors.As(err, &tooBig): // the body went over the MaxBytesReader limit
		return apperror.New(http.StatusRequestEntityTooLarge, "too_large", "request body is too large", err)
	case errors.Is(err, http.ErrMissingFile): // there is no image field
		return apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", err)
	default: // not multipart/form-data, or broken
		return apperror.New(http.StatusBadRequest, "bad_request", "body must be multipart/form-data", err)
	}
}
```

An error from `FormFile` or `MultipartForm` is turned into an `AppError`. Read from the top, the first match wins:

| The question | Answer to the client |
| --- | --- |
| `errors.As(err, &tooBig)`: is this an error from `MaxBytesReader`? (number 5) | 413 `too_large` |
| `errors.Is(err, http.ErrMissingFile)`: is the `image` field missing? | 400 `no_file` |
| neither: the body isn't multipart, or is broken | 400 `bad_request` |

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

- `var tooBig *http.MaxBytesError` is an empty spot for `errors.As`, just like `var appErr` in step 26.
- The `ErrorHandler` middleware doesn't need to change at all: what reaches it is already an `AppError`.

## Step 40: main.go

In `cmd/api/main.go`: add 1 line, change 2 lines.

**Where:** function `main` · line 75

**Before**

```go:del=3
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler("uploads") // target folder for uploads

	r := gin.New()                  // empty, no built-in middleware
```

**After**

```go:add=3
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	r := gin.New()                  // empty, no built-in middleware
```

**Where:** function `main` · line 105

**Before**

```go:del=3
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	uploadH.Register(r)
	r.Run(cfg.Server.Addr)
}
```

**After**

```go:add=3-4
	// login: a per-IP rate limit stricter than the general one
	authH.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	// product image uploads also need login, and must be admin
	uploadH.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	r.Run(cfg.Server.Addr)
}
```

The upload service is built from `cfg.Upload`, then given to the handler. The upload routes use `RequireLogin()` and `RequireAdmin()`, just like the product write routes: guests get 401, customers get 403.

## Step 40: run and try it (1/2)

Log in as the admin (budi, step 33) to get a token, then keep it in the terminal variable `TOKEN`. `jq -r .access_token` takes the content of the `access_token` field from the login JSON:

```bash
TOKEN=$(curl -s -X POST localhost:8080/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"rahasia123"}' | jq -r .access_token)
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
```

| Attempt | Status | Response |
| --- | --- | --- |
| `kopi.png` **without** a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `kopi.png` with a customer token (ani) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `kopi.png` | 201 | `{"url":"/uploads/72146d0b14caeef6.png"}` |
| `virus.png` (text) | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| `besar.jpg`, 3 MB | 413 | `{"error":{"code":"file_too_large","message":"besar.jpg: each file must be at most 2097152 bytes"}}` |
| a form without a file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |
| a JSON body | 400 | `{"error":{"code":"bad_request","message":"body must be multipart/form-data"}}` |
| many: `kopi.png` + `teh.png` | 201 | `{"urls":["/uploads/955bf24ba5c5f0c0.png","/uploads/7c795d833c0a567a.png"]}` |
| many: 6 files | 400 | `{"error":{"code":"too_many_files","message":"at most 5 files per request"}}` |

Look at the first two rows (no token, refused with 401; a customer, refused with 403) and the `virus.png` row (refused with 415, even though its name ends in `.png`). A successful upload now answers with a URL holding a random name.

## Step 40: run and try it (2/2)

Step 39's shortcomings, tried again:

| Attempt | Step 39 | Step 40 |
| --- | --- | --- |
| many: `kopi.png` + `besar.jpg` (3 MB) | 413, but `kopi.png` was already saved | 413, `uploads` stays at 3 files: **nothing** is saved |
| many: `kopi.png` + `virus.png` | `virus.png` gets through | 415, `uploads` stays at 3 files |
| `raksasa.png`, 50 MB, `--limit-rate 10M` | 413 after 5.0 seconds, 52,429,001 bytes sent, a 50 MB temporary file left behind | 413 `too_large` after **1.1 seconds**, only 11,599,872 bytes sent, the temp folder is empty |
| the disk fails while saving the second file | (not tried yet) | 500, `uploads` stays at 0 files: the `kopi.png` that was already saved is deleted again |

Look at the "Step 40" column: no files are saved halfway any more, and the 50 MB file is rejected after 1.1 seconds, not after all of it was sent.

The last row was simulated with `ulimit -f 1000` before starting the server. `ulimit -f` limits the size of the files a program may write (here about 1 MB). Then we sent `kopi.png` + `galeri.png` (a real 1.4 MB PNG). The cause is logged, not sent to the client:

```text
time=2026-12-29T14:52:56.368+07:00 level=ERROR msg="request failed" request_id=736cbae899759869 error="write uploads/1b20e052ba1ca2c8.png: file too large"
```

## Step 40: but one thing is still missing

The API gives back a URL. Let's open that URL:

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -i localhost:8080/uploads/1d3f69ea7f881ae3.png
```

| Request | Status | Response |
| --- | --- | --- |
| upload `kopi.png` | 201 | `{"url":"/uploads/1d3f69ea7f881ae3.png"}` |
| `GET /uploads/1d3f69ea7f881ae3.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |

Look at the second row: 404. The file is in the `uploads` folder, but there is no route that serves it yet. The product image can't be shown in the app.

**Now our API can** accept uploads with complete checks: admins only, the size limited from the start, the real content checked, all files succeed or none do, and random names.

## Step 41: serving the images

In this step you will make uploaded images openable through a URL.

**Problem:** the URL from step 40 is answered with 404.

Gin can serve a folder's content with one line, `r.Static`. "Static" means the files are served as they are, with no handler processing them:

In `cmd/api/main.go`: add 2 lines.

**Where:** function `main` · insert after line 106

**After**

```go:add=3-4
	// product image uploads also need login, and must be admin
	uploadH.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
	r.Run(cfg.Server.Addr)
}
```

- `r.Static("/uploads", dir)` registers `GET /uploads/*filepath`. `*filepath` means "whatever the rest of the address is". A request for `/uploads/abc.png` reads the file `abc.png` from the upload folder.
- It doesn't clash with the upload routes, because uploads use another prefix (`POST /images`). If `Static` and another route share a prefix, Gin panics at startup. The explanation is in [Golang Gin: Uploads, Files & Static](#gin--file-static).
- Anyone may see product images, so `Static` doesn't use `RequireLogin`.

## Step 41: run and try it

```bash
curl -s -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/images
curl -s -D - -o unduh.png localhost:8080/uploads/22d89611d0edc1af.png
cmp unduh.png kopi.png && echo SAMA
```

The upload answers `{"url":"/uploads/22d89611d0edc1af.png"}`. `-D -` prints the response headers, `-o unduh.png` saves the body to a file:

```text
HTTP/1.1 200 OK
Accept-Ranges: bytes
Content-Length: 73
Content-Type: image/png
Last-Modified: Tue, 29 Dec 2026 07:53:26 GMT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 58
X-Request-Id: a189c231d4fb9f64
Date: Tue, 29 Dec 2026 07:53:26 GMT

SAMA
```

- Look at `200 OK` and `Content-Type: image/png`: the server sends an image.
- `cmp` compares two files. It finds no difference, so `SAMA` ("same") is printed: the downloaded file is exactly the same as the uploaded one.

| Request | Status | Result |
| --- | --- | --- |
| `GET /uploads/tidakada.png` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}` |
| `GET /uploads/` | 404 | an empty HTML page, the file names in the folder are not shown |
| `curl --path-as-is localhost:8080/uploads/../config.yaml` | 404 | `{"error":{"code":"route_not_found","message":"route not found"}}`: files outside the upload folder can't be read |

`Content-Type: image/png` is picked from the file extension. Because the extension comes from the content detection (step 40), a text file will never be served as an image or as HTML.

## Step 41: in production

Keeping files on the server's disk is fine for learning and for small apps. In production, usually:

| Problem with a local disk | The common solution |
| --- | --- |
| more than one server: a file only exists on one of them | **object storage** (a service made for storing files): Amazon S3, Google Cloud Storage, Cloudflare R2, MinIO |
| the server or container is replaced on **deploy** (installing a new version): the files go with it | object storage, separate from the API server |
| images put load on the API and its bandwidth | a **CDN** (a network of servers in many cities that keep copies of files) in front of the storage |
| big files through the API take time and connections | **presigned URLs** (one-time upload addresses with temporary permission): the client uploads straight to the storage |

The checks from step 40 stay the same. Only the `save` function changes, and the URL that is returned points to the storage or the CDN. That part isn't built in these slides.

## Step 41: but something is still missing

Images can now be uploaded and opened. But which product does an image belong to? Look at the product Kopi:

```bash
curl -s localhost:8080/products/1
```

```text
{"id":1,"name":"Kopi","price":20000,"created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T12:11:56.602429+07:00"}
```

It has no image. The `products` table has no place for an image either. Seen with `\d products` in psql:

```text
   Column   |           Type           | Collation | Nullable |               Default                
------------+--------------------------+-----------+----------+--------------------------------------
 id         | bigint                   |           | not null | nextval('products_id_seq'::regclass)
 name       | character varying(100)   |           | not null | 
 price      | bigint                   |           | not null | 
 created_at | timestamp with time zone |           | not null | now()
 updated_at | timestamp with time zone |           | not null | now()
```

Uploads and products still live apart. The admin app has to remember by itself which URL belongs to which product, and the shop app doesn't know which image to show.

In step 42 we attach the image to the product: a new `image_url` column and the route `POST /products/:id/image`.

**Now our API can** accept, check, and serve product images.

## Step 42: attaching the image to the product

In this step you will store the image address on the product itself, through a new route, `POST /products/:id/image`.

**What it is for:** the shop app only calls `GET /products/1`, and right away knows which image to show. The admin needs only one request to replace a product's photo, and the old photo is cleaned up too.

**Problem:** in step 41, uploads and products live apart. The `products` table has no column for an image yet.

| Part | What is added |
| --- | --- |
| migration `00005` | an `image_url` column in the `products` table |
| `model.Product` | an `ImageURL` field |
| repository | `UpdateImage`: changes only the image column |
| `ProductService` | `SetImage`: save the file, attach it to the product, delete the old file |
| `ProductHandler` | the route `POST /products/:id/image`, admin only |

## Step 42: migration and model

A new migration file, made the same way as in step 10:

```sql
-- +goose Up
ALTER TABLE products ADD COLUMN image_url TEXT NOT NULL DEFAULT '';

-- +goose Down
ALTER TABLE products DROP COLUMN image_url;
```

- `ADD COLUMN image_url TEXT NOT NULL DEFAULT ''` adds the column. Existing products automatically get the empty value `''`.
- The `Down` part drops the column again, if this migration ever has to be undone.

In `internal/model/product.go`: add 2 lines.

**Where:** struct `Product` · insert after line 13

**After**

```go:add=3-4
	Name  string `json:"name"`
	Price int64  `json:"price"`
	// set through POST /products/:id/image; omitempty: left out when empty
	ImageURL string `json:"image_url,omitempty"`
	// filled automatically by GORM; omitzero: left out when empty
	CreatedAt time.Time `json:"created_at,omitzero"`
```

`omitempty` leaves the `image_url` field out as long as it is empty. A product without an image keeps the same shape as before.

## Step 42: repository

The repository interface gets one new method:

In `internal/repository/product.go`: add 1 line.

**Where:** interface `ProductRepository` · insert after line 16

**After**

```go:add=3
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id int64) error
	UpdateImage(ctx context.Context, id int64, url string) (model.Product, error)
}
```

The GORM version:

```go
func (r *gormRepo) UpdateImage(ctx context.Context, id int64, url string) (model.Product, error) {
	p := model.Product{ID: id}
	// only the image_url column (and updated_at); RETURNING fills p with the latest row
	res := r.db.WithContext(ctx).Model(&p).Clauses(clause.Returning{}).Update("image_url", url)
	if res.Error != nil {
		return model.Product{}, res.Error
	}
	if res.RowsAffected == 0 {
		return model.Product{}, model.ErrNotFound
	}
	return p, nil
}
```

- `Update("image_url", url)` changes one column only (GORM also fills `updated_at`). The name and price are not touched.
- `clause.Returning{}` asks PostgreSQL to send back the latest row, just like `Update` in step 11. So `p` holds the full product right away.
- `RowsAffected == 0` means there is no row with that id: `model.ErrNotFound`.

The memory repository (used by tests) also gets `UpdateImage`, and its normal `Update` no longer wipes the image.

## Step 42: SetImage in the service

```go
// SetImage saves a new image, then attaches it to the product. The old image is deleted.
func (s *ProductService) SetImage(ctx context.Context, id int64, file *multipart.FileHeader) (model.Product, error) {
	// check the product first, before any file is saved
	old, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, err
	}
	names, err := s.uploads.Save([]*multipart.FileHeader{file}) // the same checks as POST /images
	if err != nil {
		return model.Product{}, err
	}
	p, err := s.repo.UpdateImage(ctx, id, "/uploads/"+names[0])
	if err != nil {
		s.uploads.Remove(names) // the database failed: the new file is unused, remove it
		return model.Product{}, err
	}
	if old.ImageURL != "" {
		s.uploads.Remove([]string{path.Base(old.ImageURL)}) // the old image is no longer used
	}
	s.forget(ctx, id)
	return p, nil
}
```

| No | What it does | Why |
| --- | --- | --- |
| 1 | `s.repo.Get`: check the product first | a missing product gets a 404, and no file has been saved yet |
| 2 | `s.uploads.Save`: the checks and saving from step 40 | exactly the same rules as `POST /images` |
| 3 | `UpdateImage`: write the URL to the database | if it fails, the new file is thrown away again |
| 4 | delete the old file | replaced photos don't pile up on the disk |
| 5 | `s.forget`: delete this product's cache | the next `GET` reads the new data |

`path.Base("/uploads/abc.png")` gives `abc.png`, the file name in the upload folder. So that `ProductService` can call it, the `remove` method of `UploadService` is renamed to `Remove` (a capital letter: usable from outside the package).

## Step 42: why the cache key goes up to v2

The shape of `Product` changed: there is a new `image_url` field. Old cache entries still have the old shape, without an image. That is why the version in the cache key goes up:

```go
// cacheKey: app prefix + version of the data shape. When the Product struct changes,
// bump v1 to v2, so old cache entries are no longer read.
// v2: Product now has image_url.
func cacheKey(id int64) string {
	return fmt.Sprintf("toko:product:v2:%d", id)
}
```

This is what the version in the key from step 18 is for. Redis after `GET /products/1` ran once with step 41's code, then once with step 42's code:

```text
toko:product:v1:1
toko:product:v2:1
```

Step 42's code only reads `v2`. The old `v1` entry is never read again, and disappears by itself when its TTL runs out. Without a version, `GET` could answer a product **without its image** from the old cache until the TTL ran out.

## Step 42: handler and main.go

```go
// image: POST /products/:id/image, one image file from the field "image"
func (h *ProductHandler) image(c *gin.Context) {
	id, ok := paramID(c)
	if !ok {
		return
	}
	limitBody(c, h.uploads.MaxBody())
	file, err := c.FormFile("image")
	if err != nil {
		c.Error(formError(err)) // same as a normal upload
		return
	}
	defer c.Request.MultipartForm.RemoveAll() // delete temporary files, if any
	p, err := h.svc.SetImage(c.Request.Context(), id, file)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

- The pattern is the same as `single` in `UploadHandler`: limit the body, read the `image` field, `RemoveAll()` at the end.
- `limitBody` is now a plain function in the `handler` package, so both handlers can use it. `ProductHandler` only needs `UploadService` for its body limit.
- The route is `g.POST("/:id/image", auth, admin, h.image)`: admin only, like the other product write routes.

In `cmd/api/main.go`: add 1 line, change 3 lines.

**Where:** function `main` · lines 70–75

**Before**

```go:del=2-3,7
	repo := repository.NewGorm(db)
	svc := service.NewProductService(repo, rdb, cfg.Cache)
	h := handler.NewProductHandler(svc)
	limiter := redis_rate.NewLimiter(rdb) // one limiter, used by several limits
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(service.NewUploadService(cfg.Upload))

	r := gin.New()                  // empty, no built-in middleware
```

**After**

```go:add=2-4,8
	repo := repository.NewGorm(db)
	uploads := service.NewUploadService(cfg.Upload)
	svc := service.NewProductService(repo, rdb, cfg.Cache, uploads)
	h := handler.NewProductHandler(svc, uploads)
	limiter := redis_rate.NewLimiter(rdb) // one limiter, used by several limits
	authSvc := service.NewAuthService(repository.NewGormUser(db), rdb, limiter, cfg.Rate, cfg.Auth)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(uploads)

	r := gin.New()                  // empty, no built-in middleware
```

One `UploadService` is shared by `ProductService`, `ProductHandler`, and `UploadHandler`.

## Step 42: run and try it (1/2)

At startup the new migration runs automatically. The server log has the line `migrate: OK    up 00005_add_product_image.sql (15.46ms)`. Then attach an image to product 1 with an admin token:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi.png localhost:8080/products/1/image
ls uploads
curl -s -D - localhost:8080/products/1 | tr -d '\r' | grep -i 'x-cache\|^{'
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e3e6e559acbff6ae.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.677159+07:00"} [200]
e3e6e559acbff6ae.png
X-Cache: MISS
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/e3e6e559acbff6ae.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.677159+07:00"}
```

- `grep` keeps only the `X-Cache` header and the body of the `GET`.
- The `POST` response already holds `image_url`, and `updated_at` changed too.
- The `GET /products/1` after it says `X-Cache: MISS`: `forget` deleted the old cache, so the data is read again from the database, image included.
- The image URL opens: `GET /uploads/e3e6e559acbff6ae.png` is answered with `200 image/png`.

## Step 42: run and try it (2/2)

Replace the image with another file, then try wrong requests:

```bash
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" -F image=@kopi-baru.png localhost:8080/products/1/image
ls uploads
```

```text
{"id":1,"name":"Kopi","price":20000,"image_url":"/uploads/ca52c431b0b14400.png","created_at":"2026-12-29T12:11:56.602429+07:00","updated_at":"2026-12-29T14:55:25.709575+07:00"} [200]
ca52c431b0b14400.png
```

Look at `ls uploads`: only the new file is there. The old file `e3e6e559acbff6ae.png` has been deleted.

| Attempt | Status | Response |
| --- | --- | --- |
| product 999 | 404 | `{"error":{"code":"not_found","message":"product not found"}}` |
| a customer token (ani) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `virus.png` | 415 | `{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}}` |
| a form without a file | 400 | `{"error":{"code":"no_file","message":"send at least one image file"}}` |

During those four failed attempts, `uploads` stays at 1 file. The product list, summed up with `jq -c 'map({id,name,image_url})'`:

```text
[{"id":1,"name":"Kopi","image_url":"/uploads/ca52c431b0b14400.png"},{"id":2,"name":"Teh","image_url":null},{"id":3,"name":"Susu Coklat","image_url":null}]
```

The `null` for Teh and Susu Coklat comes from `jq`: the `image_url` field really isn't sent (`omitempty`), because neither has an image yet.

## Step 42: but something is still missing

The features are complete. Now look at `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
111 cmd/api/main.go
```

`main.go` is already 111 lines. All the wiring is in the one `main` function: config, logger, database, migrations, Redis, repositories, services, handlers, middleware, and routes.

- Every new feature adds lines here. This step alone added three lines of wiring.
- No part can be reused, for example in tests.

In step 43 we split it into small constructor functions.

**Now our API can** store the image on its product, replace an image while cleaning up the old file, and answer a product together with its image URL.

## Step 43: wiring by hand

In this step you will split the long `main.go` into small constructor functions.

**Problem:** `main.go` is now 111 lines and holds all the wiring: config, logger, database (pool and migrations), Redis (with time limits), limiter, two repositories, three services, three handlers, eight middleware, and the routes. It is all in one function, so it is hard to read and can't be reused anywhere else.

We tidy it with the same pattern as the service in step 7: **every component** (a part of the app, for example the database or a handler) **gets its own constructor**, and everything it needs comes in through parameters. A constructor like this is called a **provider**. For example `NewProductService`, which we have used since step 7.

| New file | What it holds |
| --- | --- |
| `internal/platform/platform.go` | providers for the logger, database, Redis, and limiter |
| `internal/server/router.go` | the provider for the Gin router: middleware and routes |
| `internal/di/di.go` | one function that calls every provider in the right order |

## Step 43: platform (1/3)

It is the same as the start of step 42's `main.go`, only split per component. First, `NewLogger`:

```go
// NewLogger: key=value in development, JSON in release. It is also set
// as the default logger, so log.Printf goes through this logger too.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil) // key=value, easy for humans to read
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // JSON, easy for log collectors to process
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}
```

The same as in step 23: key=value in development, JSON in `release`. `slog.SetDefault` sets it as the default logger.

## Step 43: platform (2/3)

```go
// NewDB opens PostgreSQL, sets the connection pool, then runs the migrations.
// The second function (cleanup) is called when the app stops.
func NewDB(cfg config.DatabaseConfig) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // PostgreSQL "duplicate key" error -> gorm.ErrDuplicatedKey
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // the *sql.DB behind GORM, used by goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	sqlDB.SetMaxIdleConns(cfg.MaxIdleConns)
	sqlDB.SetConnMaxLifetime(cfg.ConnMaxLifetime)
	// run the migration files that have not run yet
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}
```

- `NewDB` returns three values: the database, a `func()`, and an error.
- That second function is called a **cleanup**: a function that closes the connection when the app stops, like turning off the stove after cooking.
- The connection pool (steps 12 and 14) and the migrations (step 10) move here too. If a migration fails, the connection already opened is closed again with `cleanup()`.
- Errors are wrapped with `fmt.Errorf("...: %w", err)`, so the message says which part failed.

## Step 43: platform (3/3)

```go
// NewRedis opens Redis with short time limits, then makes sure Redis answers.
func NewRedis(cfg config.RedisConfig) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{
		Addr: cfg.Addr,
		// the cache only speeds things up: better to give up fast and go to the database
		DialTimeout:  cfg.DialTimeout,
		ReadTimeout:  cfg.ReadTimeout,
		WriteTimeout: cfg.WriteTimeout,
	})
	if err := rdb.Ping(context.Background()).Err(); err != nil {
		rdb.Close()
		return nil, nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, func() { rdb.Close() }, nil
}

func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb) // one limiter, used by several limits
}
```

- `NewRedis` uses the short time limits from step 17, then `Ping` to make sure Redis answers. It also returns a cleanup, just like `NewDB`.
- `NewLimiter` and `NewLogger` don't open a connection, so they need no cleanup.

## Step 43: router (1/2)

It is the same as the end of step 42's `main.go`. The difference is that everything it needs now comes in through the parameters of `NewRouter`:

```go
// NewRouter sets up Gin: mode, middleware, then every route
func NewRouter(
	cfg *config.Config,
	logger *slog.Logger,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
	products *handler.ProductHandler,
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
) *gin.Engine {
```

Each parameter is one component that another provider has already made: the config, the logger, the limiter, the auth service, and three handlers.

## Step 43: router (2/2)

```go
	gin.SetMode(cfg.Server.Mode)
	r := gin.New()                  // empty, no built-in middleware
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(),         // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
			AllowOrigins: cfg.CORS.Origins, // from config.yaml
			AllowMethods: []string{"GET", "POST", "PUT", "DELETE"},
			AllowHeaders: []string{"Content-Type", "Authorization"},
			ExposeHeaders: []string{ // headers JavaScript may read
				"X-Request-ID",
				"X-RateLimit-Limit", "X-RateLimit-Remaining", "Retry-After", // from RateLimit
			},
			MaxAge: 10 * time.Minute, // the browser keeps the preflight result
		}),
		middleware.Authenticate(authSvc),                                            // 6. who is logged in (if there is a token)
		middleware.RateLimit(limiter, "api", cfg.Rate.PerMinute, middleware.ByUser), // 7. a limit per user, or per IP for guests
		middleware.Timeout(cfg.Server.RequestTimeout),                               // 8. a time limit per request
	)
	r.NoRoute(handler.NoRoute)   // 404 as JSON
	r.NoMethod(handler.NoMethod) // 405 as JSON
	// product write routes (POST, PUT, DELETE) need login, and must be admin
	products.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// login: a per-IP rate limit stricter than the general one
	auth.Register(r, middleware.RateLimit(limiter, "login", cfg.Rate.LoginPerMinute, middleware.ByIP))
	// product image uploads also need login, and must be admin
	uploads.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
	return r
}
```

Middleware, the product routes, auth, uploads, and `r.Static`, the same as before.

## Step 43: wiring in one function (1/2)

The file `internal/di/di.go` (`di` is short for dependency injection). The order goes from the bottom up, starting with the logger and the connections:

```go
// InitializeRouter wires every component by hand, from the bottom up.
// The second function (cleanup) closes the database and Redis when the app stops.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	// 1. the logger first (the migration log uses its format too), then the database and Redis
	logger := platform.NewLogger(cfg.Server)
	db, closeDB, err := platform.NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	rdb, closeRedis, err := platform.NewRedis(cfg.Redis)
	if err != nil {
		closeDB() // the database is already open: close it again before returning
		return nil, nil, err
	}
	limiter := platform.NewLimiter(rdb)
```

If Redis fails to open, the database that is already open is closed again (`closeDB()`) before returning.

## Step 43: wiring in one function (2/2)

```go
	// 2. repository -> service -> handler, the same as step 8
	productRepo := repository.NewGorm(db)
	userRepo := repository.NewGormUser(db)
	uploadSvc := service.NewUploadService(cfg.Upload)
	productSvc := service.NewProductService(productRepo, rdb, cfg.Cache, uploadSvc)
	authSvc := service.NewAuthService(userRepo, rdb, limiter, cfg.Rate, cfg.Auth)
	productH := handler.NewProductHandler(productSvc, uploadSvc)
	authH := handler.NewAuthHandler(authSvc)
	uploadH := handler.NewUploadHandler(uploadSvc)

	// 3. the Gin router with every middleware and route
	r := server.NewRouter(cfg, logger, limiter, authSvc, productH, authH, uploadH)

	cleanup := func() {
		closeRedis()
		closeDB()
	}
	return r, cleanup, nil
}
```

- Then the repositories, services, handlers, and finally the router.
- `cleanup` closes Redis, then the database: the reverse of the order they were opened in.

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

```go
package main

import (
	"log"
	"log/slog"
	"os"

	"toko/internal/config"
	"toko/internal/di"
)

func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err) // the logger does not exist yet, so use plain log
	}
	r, cleanup, err := di.InitializeRouter(cfg) // wire every component
	if err != nil {
		// the logger is already set up inside di: log as ERROR, then exit
		slog.Error("init failed", "error", err)
		os.Exit(1)
	}
	defer cleanup() // close Redis, then the database

	r.Run(cfg.Server.Addr)
}
```

- `di.InitializeRouter(cfg)` wires every component and returns the router.
- If the config can't be read, there is no logger yet, so it still uses `log.Fatalf`.
- If the wiring fails, the logger is already set up. `slog.Error` logs it as `ERROR`, then `os.Exit(1)` stops the program with a failure code.
- `defer cleanup()` closes Redis and the database when `main` ends.

From 111 lines down to 26.

## Step 43: run and try it

The API behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |

Uploads still work too: `POST /images` with an admin token is answered 201 `{"url":"/uploads/5cefe7bc3a795ac8.png"}`, and that URL is answered 200 `image/png`. Look at `MISS` then `HIT`, and the rate-limit allowance going down (59, 58): the cache and the rate limit still work.

Now try a Redis that can't be reached at startup (`APP_REDIS_ADDR=127.0.0.1:16391`, a port nobody uses). Our first try used `log.Fatalf("init: %v", err)` like the old `main.go`:

```text
time=2026-12-29T14:56:38.117+07:00 level=INFO msg="init: redis: dial tcp 127.0.0.1:16391: i/o timeout"
```

Look at `level=INFO`, although the server failed to start. Since `slog.SetDefault` (step 23), `log.Fatalf` goes through slog at level INFO. A program reading the logs won't treat it as an error. With `slog.Error` + `os.Exit(1)`, like the `main.go` above:

```text
time=2026-12-29T14:57:08.255+07:00 level=ERROR msg="init failed" error="redis: dial tcp 127.0.0.1:16391: i/o timeout"
exit 1
```

Now the level is `ERROR`, and the program exits with code 1 (`exit 1`, meaning failure).

## Step 43: but something is still missing

We write and maintain `di.go` (48 lines) by hand. To add one component, we must:

- call its provider in the right order,
- pass its parameters one by one,
- close the connections already opened if something fails.

Forgetting to close a connection doesn't break the **compile** (Go turning the code into a program), so the mistake isn't caught right away.

In step 44, **Wire** writes this function for us.

**Now our API can** be wired by one function with a clear order, and `main.go` is only 26 lines.

## Step 44: Google Wire

In this step you will let a tool called Wire write the wiring code for us.

**Problem:** we have to write and maintain `di.go` ourselves. Every new component means working out the order, passing the right parameters, and not forgetting to close connections when something fails. The bigger the app, the easier it is to get wrong.

**Wire** (made by Google) writes a function like `di.go` for us. We only give it the list of providers. Wire looks at what each provider needs (its parameters) and what it produces, then works out the order itself. Like a recipe: Wire knows the eggs must be beaten before they are fried. The result is plain Go code, with no **reflection** (the trick of inspecting types while the program runs).

`go install` installs the `wire` command on your computer. `go get` adds the Wire library to the project.

```bash
go install github.com/google/wire/cmd/wire@v0.7.0
go get github.com/google/wire@v0.7.0
```

## Step 44: wire.go

`di.go` is deleted. It is replaced by `internal/di/wire.go`, which only holds the list of ingredients (the `import` part isn't shown):

```go
//go:build wireinject

package di
```

```go
// InitializeRouter is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "Cache", "Rate", "Auth", "Upload"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		repository.NewGorm,
		repository.NewGormUser,
		service.NewUploadService,
		service.NewProductService,
		service.NewAuthService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		server.NewRouter,
	)
	return nil, nil, nil
}
```

- The `//go:build wireinject` line keeps this file **out of** normal builds. Only the `wire` command reads it.
- `wire.Build(...)` holds the list of every provider, in no particular order.
- `wire.FieldsOf` splits `Config` into its parts (`cfg.Database`, `cfg.Redis`, ...), just like we wrote by hand in `di.go`.
- `return nil, nil, nil` is only a placeholder. The body of this function never runs.

## Step 44: what wire generates (1/2)

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

The `wire` command writes a new file, `wire_gen.go`. It holds the wiring function, generated automatically (you don't need to edit it). The first part opens the connections:

```go
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	serverConfig := cfg.Server
	logger := platform.NewLogger(serverConfig)
	redisConfig := cfg.Redis
	client, cleanup, err := platform.NewRedis(redisConfig)
	if err != nil {
		return nil, nil, err
	}
	limiter := platform.NewLimiter(client)
	databaseConfig := cfg.Database
	db, cleanup2, err := platform.NewDB(databaseConfig)
	if err != nil {
		cleanup()
		return nil, nil, err
	}
```

If the database fails to open, `cleanup()` closes Redis, which is already open, just like `closeDB()` in `di.go`.

## Step 44: what wire generates (2/2)

The second part makes the repositories, services, handlers, and router, then returns the cleanup function:

```go
	userRepository := repository.NewGormUser(db)
	rateConfig := cfg.Rate
	authConfig := cfg.Auth
	authService := service.NewAuthService(userRepository, client, limiter, rateConfig, authConfig)
	productRepository := repository.NewGorm(db)
	cacheConfig := cfg.Cache
	uploadConfig := cfg.Upload
	uploadService := service.NewUploadService(uploadConfig)
	productService := service.NewProductService(productRepository, client, cacheConfig, uploadService)
	productHandler := handler.NewProductHandler(productService, uploadService)
	authHandler := handler.NewAuthHandler(authService)
	uploadHandler := handler.NewUploadHandler(uploadService)
	engine := server.NewRouter(cfg, logger, limiter, authService, productHandler, authHandler, uploadHandler)
	return engine, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

Wire works out by itself which provider makes each parameter. For example `NewProductHandler` needs `productService`, so `NewProductService` is called first.

## Step 44: the same as the hand-written one

Compare `wire_gen.go` with `di.go` from step 43.

**The same:** the providers that are called, and the function's shape `InitializeRouter(cfg) (*gin.Engine, func(), error)`. That is why the code of `main.go` doesn't change. Only the comment on the `defer cleanup()` line changes, because the closing order now follows `wire_gen.go`:

In `cmd/api/main.go`: change 1 line.

**Where:** function `main` · line 23

**Before**

```go:del=3
		os.Exit(1)
	}
	defer cleanup() // close Redis, then the database

	r.Run(cfg.Server.Addr)
```

**After**

```go:add=3
		os.Exit(1)
	}
	defer cleanup() // close the database, then Redis (order from wire_gen.go)

	r.Run(cfg.Server.Addr)
```

**Different** (the end result is still the same):

| What | The difference |
| --- | --- |
| Opening order | `di.go` opens the database first, then Redis. Wire opens Redis first, then the database. |
| When stopping | `di.go` closes Redis, then the database. Wire calls `cleanup2()` (database), then `cleanup()` (Redis). |
| Variable names | `di.go` uses `productSvc`, `authH`, ... Wire takes them from the type names: `productService`, `authHandler`, ... |

Compare both folders with `diff -rq`. Apart from the comment in `main.go`, only the Wire files and `go.mod`/`go.sum` differ:

```text
Files step43/cmd/api/main.go and step44/cmd/api/main.go differ
Files step43/go.mod and step44/go.mod differ
Files step43/go.sum and step44/go.sum differ
Only in step43/internal/di: di.go
Only in step44/internal/di: wire.go
Only in step44/internal/di: wire_gen.go
```

## Step 44: when an ingredient is missing

Wire fails before the program ever runs, so the mistake is caught right away. For example, if `platform.NewRedis` is left out:

```text
wire: .../internal/di/wire.go:19:1: inject InitializeRouter: no provider found for *github.com/redis/go-redis/v9.Client
	needed by *github.com/go-redis/redis_rate/v10.Limiter in provider "NewLimiter" (.../internal/platform/platform.go:71:6)
	needed by *github.com/gin-gonic/gin.Engine in provider "NewRouter" (.../internal/server/router.go:18:6)
wire: toko/internal/di: generate failed
wire: at least one generate failure
```

How to read this message: `no provider found for *redis.Client` means no provider makes a Redis client. The `needed by` lines show who needs it: `NewLimiter`, then `NewRouter`.

## Step 44: the API still behaves the same

With `wire_gen.go`, the API still behaves the same:

| Request | Status | `X-Cache` | `X-Ratelimit-Remaining` |
| --- | --- | --- | --- |
| `GET /products/2` | 200 | `MISS` | 59 |
| `GET /products/2` | 200 | `HIT` | 58 |
| `POST /images` with a token, `image=@kopi.png` | 201 | `{"url":"/uploads/e0b5cbac0f5901c2.png"}` | |

Whenever you add a provider, register it in `wire.go` and run `wire ./internal/di` again. The full explanation is in [Golang Wire](#wire--pengantar).

## Step 44: but something is still missing (1/2)

`main.go` still uses `r.Run()`. What happens if the server is stopped while a request is running?

We sent a POST uploaded slowly (`lambat.json`: a product with lots of spaces, 3 KB, sent at 1000 bytes per second). Then 1 second later we sent **SIGTERM**, the operating system's "please stop" signal to a program. This signal is sent on a deploy or by running `kill`:

```bash
curl -sS --limit-rate 1000 -w ' [%{http_code}]\n' -X POST localhost:8080/products \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  --data-binary @lambat.json
# in another terminal, 1 second later
kill -TERM <PID server>
```

```text
curl: (52) Empty reply from server
 [000]
```

Look at `Empty reply from server` and the status `[000]`: the server dies at once. The POST is cut off halfway with no answer. The client doesn't know whether the product was saved or not.

## Step 44: but something is still missing (2/2)

A malicious client can open a connection and then send its headers **very slowly**, never finishing:

```bash
exec 3<>/dev/tcp/127.0.0.1/8080
printf 'GET /products HTTP/1.1\r\nHost: localhost\r\n' >&3
timeout 20 cat <&3; echo "exit $?"
```

- Line 1 opens a **TCP** connection (the basic channel HTTP runs on) to the server, with a built-in bash feature.
- Line 2 sends headers without the closing empty line, so the server waits for the rest.
- Line 3 waits at most 20 seconds for the server to answer or close the connection, then prints its exit code.

```text
exit 124
```

**Exit code** (the number a program returns when it ends) `124` means `timeout` stopped `cat` after the full 20 seconds. The server is still waiting and never closes the connection. Hundreds of connections like this can use up the server (a **slowloris** attack).

In step 45 we use an `http.Server` with time limits, plus **graceful shutdown** (stopping the server politely: finish what is being served first).

**Now our API can** grow new components without writing wiring code by hand.

## Step 45: a server that is safe in production

In this step you will give the server time limits, and make it stop politely.

**Problem:** `r.Run()` in `main.go` uses an `http.Server` with no time limits. A client that deliberately sends its headers very slowly can hold a connection forever. Also, when the server stops (a new deploy, Ctrl+C), the requests that are running are cut off at once.

First, an `http.Server` (Go's built-in HTTP server, which `r.Run()` has quietly been creating all along) with time limits in `internal/server/http.go`:

```go
// NewHTTPServer: an http.Server with time limits, so a slow
// or malicious client can't hold a connection forever.
func NewHTTPServer(srv config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              srv.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // limit for reading the request headers
		ReadTimeout:       10 * time.Second, // limit for reading the whole request
		WriteTimeout:      15 * time.Second, // limit for writing the response
		IdleTimeout:       60 * time.Second, // idle keep-alive connections
	}
}
```

- `ReadHeaderTimeout: 5 * time.Second`: if the headers aren't complete within 5 seconds, the connection is closed. This is what stops slowloris.
- The other three limits cap the time for reading the request, writing the response, and idle connections.

## Step 45: Wire builds the http.Server

The `NewHTTPServer` provider is added to `wire.go`, and `InitializeRouter` is replaced by `InitializeServer`, which returns an `*http.Server`:

In `internal/di/wire.go`: add 2 lines, change 3 lines.

**Where:** the `import` block · line 6

**Before**

```go:del=2
import (
	"github.com/gin-gonic/gin"
	"github.com/google/wire"
```

**After**

```go:add=2-3
import (
	"net/http"

	"github.com/google/wire"
```

**Where:** function `InitializeRouter` and function `InitializeServer` · lines 17–19

**Before**

```go:del=3,5
)

// InitializeRouter is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeRouter(cfg *config.Config) (*gin.Engine, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
```

**After**

```go:add=3,5
)

// InitializeServer is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
```

**Where:** function `InitializeServer` · insert after line 35

**After**

```go:add=3
		handler.NewUploadHandler,
		server.NewRouter,
		server.NewHTTPServer,
	)
	return nil, nil, nil
```

- `NewHTTPServer` needs `config.ServerConfig` (the server address). `wire.FieldsOf` has provided that part since step 44, because `NewLogger` uses it too.
- After running `wire ./internal/di` again, `main.go` gets an `*http.Server` that is ready to use.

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

## Step 45: graceful shutdown (1/3)

The first part of `main`:

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		log.Fatalf("config: %v", err) // the logger does not exist yet, so use plain log
	}
	srv, cleanup, err := di.InitializeServer(cfg) // generated by Wire
	if err != nil {
		// the logger is already set up inside di: log as ERROR, then exit
		slog.Error("init failed", "error", err)
		os.Exit(1)
	}
	defer cleanup() // close the database, then Redis (order from wire_gen.go)

	// ctx is cancelled on Ctrl+C (SIGINT) or when the platform stops the app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
```

- `di.InitializeServer(cfg)` is made by Wire and returns an `*http.Server`. If it fails, the same as step 43: `slog.Error`, then `os.Exit(1)`. `defer cleanup()` only runs at the end of `main` (number 5).
- `signal.NotifyContext(...)` makes a `ctx` that is **cancelled** as soon as the program gets Ctrl+C (`os.Interrupt`) or SIGTERM. Think of `ctx` as a bell: silent while the server runs, ringing when it's told to stop.
- `defer stop()` stops listening for signals when `main` ends.

## Step 45: graceful shutdown (2/3)

The server is started, then `main` waits (numbers 1 and 2):

```go
	go func() {
		slog.Info("listening", "addr", srv.Addr)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			slog.Error("listen failed", "error", err)
			os.Exit(1)
		}
	}()

	<-ctx.Done() // wait for the stop signal
	slog.Info("shutting down")
```

- `go func() { ... }()` runs its body in a new goroutine, next to `main`. Without `go`, `main` would be stuck in `ListenAndServe` (it keeps serving requests and never finishes by itself), and would never reach the next line.
- When `Shutdown` closes the server, `ListenAndServe` ends with `http.ErrServerClosed`. That is normal, so it doesn't count as a failure. Any other error (for example a port already in use) is logged with `slog.Error`, then the program stops with `os.Exit(1)`.
- `<-ctx.Done()`: `main` stops at this line and waits until `ctx` is cancelled, that is, when the signal arrives.

## Step 45: graceful shutdown (3/3)

The signal has arrived. Now the server is closed politely (numbers 3 and 4):

```go
	// stop taking new requests, wait for running ones (10 seconds at most)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		slog.Error("shutdown failed", "error", err)
	}
	slog.Info("server stopped")
}
```

- `context.WithTimeout(..., 10*time.Second)` is the waiting limit: 10 seconds.
- `srv.Shutdown(shutdownCtx)` stops accepting new requests, then waits for the running requests to finish. If some are still running after 10 seconds, `Shutdown` stops waiting and its error is logged.
- After `main` ends, the `defer cleanup()` from part (1/3) closes the database, then Redis (number 5).

## Step 45: run and try it

We first logged in to get a token, then sent one POST that uploads slowly on purpose (a 3 KB body with `curl --limit-rate 1000`), then sent SIGTERM 1 second later, then one new request 0.2 seconds after that:

| Time | Event |
| --- | --- |
| 15:01:34 | the POST starts uploading |
| 15:01:35 | SIGTERM sent, log: `msg="shutting down"` |
| 15:01:35 | the new request is refused: `curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Couldn't connect to server` |
| 15:01:37 | the running POST still finishes: **201** `{"id":10,"name":"Roti Bakar","price":15000,...}` |
| 15:01:37 | log: `msg="server stopped"`, the program exits |

The log line of that POST: `status=201 latency=3.303355515s`. Look at 15:01:37: the POST that was running still finishes with **201**, two seconds after SIGTERM. Without graceful shutdown, that POST would be cut off halfway (see step 44). The full explanation is in [Golang Gin: Server](#gin--server).

## Step 45: slow headers, tried again

The slow-header experiment from step 44, repeated with the step 45 code:

```text
exit 0
```

Exit code `0`: `cat` finishes on its own, well before 20 seconds, because the server **closes the connection** after 5 seconds (`ReadHeaderTimeout`). In step 44, `timeout` had to stop it after 20 seconds (exit code `124`).

## Step 45: debug and release mode

The output when the step 45 server starts:

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /products                 --> toko/internal/handler.(*ProductHandler).list-fm (9 handlers)
[GIN-debug] GET    /products/:id             --> toko/internal/handler.(*ProductHandler).get-fm (9 handlers)
[GIN-debug] POST   /products                 --> toko/internal/handler.(*ProductHandler).create-fm (11 handlers)
...
time=2026-12-29T15:01:07.795+07:00 level=INFO msg=listening addr=:8080
```

This is **debug mode**, Gin's default. On every start, Gin prints a warning and a list of every route with the function names inside the code. Useful while learning, but in production it only clutters the log and reveals the inside of the code. Gin itself recommends **release mode** (the mode for real servers), see the line `Switch to "release" mode in production`.

## Step 45: switching to release mode

Our code has been ready since step 14: we call `gin.SetMode(cfg.Server.Mode)` (now in `server/router.go`), and `config.yaml` has `server.mode: debug`. So an env var is enough, with no code change:

```bash
APP_SERVER_MODE=release go run ./cmd/api
```

```text
{"time":"2026-12-29T15:01:14.470648354+07:00","level":"INFO","msg":"listening","addr":":8080"}
{"time":"2026-12-29T15:01:14.513188132+07:00","level":"INFO","msg":"request","request_id":"f400c861dc794cbb","method":"GET","path":"/products/1","route":"/products/:id","status":200,"latency":2764331}
```

The warning and the route list are gone. Only our own log is left, in JSON format (step 23 picks JSON in `release`). On a production server, set `APP_SERVER_MODE=release` (or change `mode` in `config.yaml`).

## Step 45: behind Nginx or a load balancer

Since step 28, the router calls `r.SetTrustedProxies(nil)`: the `X-Forwarded-For` header isn't trusted, so `c.ClientIP()` is the address connected directly to the server. That is right when clients connect directly.

In production, an API often sits behind **Nginx** (a program often placed in front of an API as its front door) or a **load balancer** (which spreads requests over several servers). Both are **proxies**: middlemen. Only that proxy connects to our server, and the proxy sends the real client IP in the `X-Forwarded-For` header.

We checked it with `httptest` (Go's built-in test tool, covered in step 47), with the proxy at `10.0.0.5` and `SetTrustedProxies(nil)`:

| Request through the proxy | `c.ClientIP()` |
| --- | --- |
| user A, `X-Forwarded-For: 1.2.3.4` | `10.0.0.5` |
| user B, `X-Forwarded-For: 5.6.7.8` | `10.0.0.5` |

Every user looks like `10.0.0.5` (the proxy's IP). As a result the limit of 60 requests a minute is shared by **everyone at once**.

## Step 45: trust only our proxy's IP

The fix: tell Gin that `10.0.0.5` is our proxy, with `r.SetTrustedProxies([]string{"10.0.0.5"})`. The result:

| Request | `c.ClientIP()` |
| --- | --- |
| user A through the proxy, `X-Forwarded-For: 1.2.3.4` | `1.2.3.4` |
| user B through the proxy, `X-Forwarded-For: 5.6.7.8` | `5.6.7.8` |
| directly from `203.0.113.9`, with a fake `X-Forwarded-For: 1.2.3.4` | `203.0.113.9` |

- The first two rows: each user has their own IP again, so each user gets their own rate limit.
- The last row: that request doesn't come from our proxy, so its header is ignored. A fake header from outside can't fool the server.

## Step 45: but something is still missing (1/2)

Look at the graceful shutdown table again. While the server finishes the old POST, **new** requests are refused right away:

```text
curl: (7) Failed to connect to 127.0.0.1 port 8080 after 0 ms: Couldn't connect to server
```

In production, requests come through a **load balancer**. The load balancer doesn't know this server is stopping, so it keeps sending requests here, and the clients who get them see an error. What we need: a way to tell the load balancer "don't send new requests here any more", **before** the server stops accepting connections.

## Step 45: but something is still missing (2/2)

A load balancer usually asks through a special address, for example `/healthz`. Our API doesn't have one yet:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/healthz
```

```text
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

Second, a server can be "alive but not healthy". We stopped PostgreSQL, then:

```bash
curl -s -w ' [%{http_code}]\n' localhost:8080/products
ps -o pid,stat,cmd -p <PID server>
```

```text
{"error":{"code":"internal","message":"something went wrong"}} [500]
    PID STAT CMD
 164177 Sl   ./app
```

The process is still running (`ps` still finds it), but every request that needs the database fails with 500. From the outside, this server looks healthy. The load balancer keeps sending requests here.

In step 46 we add **health checks**: `/healthz` ("is the process alive?") and `/readyz` ("ready for requests?"), and `/readyz` answers 503 as soon as the server starts stopping.

**Now our API can** be stopped and redeployed without cutting off the requests that are running.

## Step 46: health checks

In this step you will add two routes just for the load balancer: `GET /healthz` and `GET /readyz`.

**What it is for:** a load balancer (or a platform like Kubernetes) asks every server every few seconds: "are you still healthy?". From the answer it decides which server gets the requests. A regular question like this is called a **health check**.

**Problem:** in step 45, `/healthz` is answered with 404, a server whose database is down still looks healthy, and new requests during shutdown are refused right away.

There are two different questions:

| Route | Its question | If the answer isn't 200 |
| --- | --- | --- |
| `/healthz` (**liveness**) | "is the process alive and able to answer?" | the process is treated as stuck, then restarted |
| `/readyz` (**readiness**) | "ready for requests? do the database and Redis answer?" | don't send requests here for now, but **don't** restart it |

A database that is down for a moment is no reason to restart the API server. That is why `/healthz` doesn't check the database, only `/readyz` does.

## Step 46: health.go (1/2)

A new file, `internal/server/health.go`:

```go
// Health answers the load balancer's questions: "is this server alive? ready for requests?"
type Health struct {
	db       *sql.DB
	rdb      *redis.Client
	draining atomic.Bool // true once the server starts stopping
}

func NewHealth(db *gorm.DB, rdb *redis.Client) (*Health, error) {
	sqlDB, err := db.DB()
	if err != nil {
		return nil, err
	}
	return &Health{db: sqlDB, rdb: rdb}, nil
}

// Live: GET /healthz. As long as the process can answer, the answer is 200.
func (h *Health) Live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}
```

- `Health` holds the database connection (the `*sql.DB` behind GORM) and Redis, to check them.
- `draining` is `true` once the server starts stopping. Its type is `atomic.Bool`: a bool that one goroutine (`main`) can safely write while other goroutines (handlers) read it, with no mutex.
- `Live` always answers 200. If the process is completely stuck, this answer never comes, and that is the sign.

## Step 46: health.go (2/2)

```go
// Ready: GET /readyz. 200 only when the database and Redis answer,
// and the server is not stopping. Otherwise 503: do not send requests here for now.
func (h *Health) Ready(c *gin.Context) {
	if h.draining.Load() {
		c.JSON(http.StatusServiceUnavailable, gin.H{"status": "shutting_down"})
		return
	}
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	res := gin.H{"status": "ok", "database": "ok", "redis": "ok"}
	status := http.StatusOK
	if err := h.db.PingContext(ctx); err != nil {
		slog.Warn("readiness check failed", "check", "database", "error", err)
		res["database"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		slog.Warn("readiness check failed", "check", "redis", "error", err)
		res["redis"], res["status"], status = "down", "unavailable", http.StatusServiceUnavailable
	}
	c.JSON(status, res)
}

// Drain is called when the stop signal arrives: /readyz starts answering 503,
// but normal requests are still served until Shutdown.
func (h *Health) Drain() {
	h.draining.Store(true)
}
```

- Stopping (`draining`): 503 `shutting_down` right away, without checking anything.
- The database and Redis are **pinged** (sent a tiny "are you there?" question) with a 1-second time limit. Whatever doesn't answer is marked `down`, the answer is 503, and the cause is logged with `slog.Warn`.
- `Drain` is called by `main` when the stop signal arrives.

## Step 46: routes without middleware

In `internal/server/router.go`: add 5 lines.

**Where:** function `NewRouter` · insert after line 25

**After**

```go:add=3
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
	health *Health,
) *gin.Engine {
	gin.SetMode(cfg.Server.Mode)
```

**Where:** function `NewRouter` · insert after line 30

**After**

```go:add=3-6
	r.HandleMethodNotAllowed = true // a wrong method gets 405, not 404
	r.SetTrustedProxies(nil)        // don't trust X-Forwarded-For: the client IP can't be faked
	// health checks are registered BEFORE r.Use, so without middleware:
	// no rate limit, no token needed, and they do not flood the log
	r.GET("/healthz", health.Live)
	r.GET("/readyz", health.Ready)
	r.Use(
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
```

These two routes are registered **before** `r.Use(...)`, so they go through no middleware at all. The load balancer asks every few seconds, always from the same IP:

- no rate limit: health checks don't use up the allowance, and are never refused with 429,
- no token: the load balancer has no account,
- no log: thousands of "GET /healthz 200" lines per hour don't bury the important logs.

## Step 46: Wire and config

`main.go` now needs two things from Wire: the `http.Server` and `Health`. Both are wrapped in one new struct, `internal/server/app.go`:

```go
// App: what main.go needs, assembled by Wire
type App struct {
	HTTP   *http.Server
	Health *Health
}

func NewApp(srv *http.Server, health *Health) *App {
	return &App{HTTP: srv, Health: health}
}
```

In `internal/di/wire.go`: add 2 lines, change 2 lines, remove 2 lines.

**Where:** the `import` block · lines 6–7

**Before**

```go:del=2-3
import (
	"net/http"

	"github.com/google/wire"
```

**After**

```go
import (
	"github.com/google/wire"
```

**Where:** function `InitializeServer` and function `InitializeApp` · lines 18–20

**Before**

```go:del=3,5
)

// InitializeServer is just a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeServer(cfg *config.Config) (*http.Server, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
```

**After**

```go:add=3,5
)

// InitializeApp is only a list of ingredients. The `wire` command reads this file
// and writes wire_gen.go: the wiring code that calls everything in order.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// split Config into its parts; each provider asks only for what it needs
```

**Where:** function `InitializeApp` · insert after line 37

**After**

```go:add=3-4
		server.NewRouter,
		server.NewHTTPServer,
		server.NewHealth,
		server.NewApp,
	)
	return nil, nil, nil
```

`InitializeServer` is replaced by `InitializeApp`, with two new providers. After `wire ./internal/di`, Wire itself gives the database and Redis to `NewHealth`.

One new setting. In `config.go` it becomes the field `DrainDelay` in `ServerConfig`, and `Validate` rejects negative values:

In `config.yaml`: add 1 line.

**Where:** the `server:` section · insert after line 4

**After**

```yaml:add=3
  mode: debug # debug or release
  request_timeout: 5s # time limit for one request
  drain_delay: 5s # on stop: /readyz returns 503 for this long first, then Shutdown
database:
  dsn: "postgres://toko:toko@localhost:5432/toko?sslmode=disable"
```

## Step 46: main.go

The end of `main` (its start is the same as in step 45, only using `di.InitializeApp`):

```go
	<-ctx.Done() // wait for the stop signal
	stop()       // the next signal (a second Ctrl+C) kills the program right away

	// /readyz answers 503, so the load balancer stops sending new requests here.
	// During drain_delay, requests that still arrive are served.
	app.Health.Drain()
	slog.Info("draining", "delay", cfg.Server.DrainDelay)
	time.Sleep(cfg.Server.DrainDelay)
	slog.Info("shutting down")

	// stop taking new requests, wait for running ones (10 seconds at most)
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil {
		slog.Error("shutdown failed", "error", err)
	}
	slog.Info("server stopped")
}
```

| No | What happens | The code |
| --- | --- | --- |
| 1 | the signal arrives | `<-ctx.Done()` |
| 2 | the next Ctrl+C kills the program right away, if you can't wait | `stop()` |
| 3 | `/readyz` starts answering 503, normal requests are still served | `app.Health.Drain()` |
| 4 | wait `drain_delay`, so the load balancer has time to ask and stop sending requests here | `time.Sleep(cfg.Server.DrainDelay)` |
| 5 | only now stop accepting connections, and finish the running ones | `srv.Shutdown(shutdownCtx)` |

## Step 46: run and try it (1/2)

```bash
curl -si localhost:8080/healthz
curl -s -w ' [%{http_code}]\n' localhost:8080/readyz
grep -c 'path=/healthz\|path=/readyz' app.log
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 15

{"status":"ok"}
{"database":"ok","redis":"ok","status":"ok"} [200]
0
```

- There is no `X-Request-Id` or `X-Ratelimit-...` header: these routes really skip the middleware.
- `grep -c` counts the log lines for those two routes: `0`.

Then we stopped PostgreSQL and asked both routes again:

```text
{"database":"down","redis":"ok","status":"unavailable"} [503]
{"status":"ok"} [200]
time=2026-12-29T15:03:10.042+07:00 level=WARN msg="readiness check failed" check=database error="driver: bad connection"
```

`/readyz` answers 503 and names the `database` as `down`, while `/healthz` stays 200: the process is fine and needs no restart. After PostgreSQL is started again, `/readyz` is back to `{"database":"ok","redis":"ok","status":"ok"} [200]` without restarting the server.

## Step 46: run and try it (2/2)

Now a shutdown with a 3-second `drain_delay`. After SIGTERM, `/readyz` and `/products/1` are asked in turn, about every 0.5 seconds:

```bash
APP_SERVER_DRAIN_DELAY=3s go run ./cmd/api
# another terminal
kill -TERM <PID server>
for i in 1 2 3 4 5 6 7 8; do
  r=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/readyz)
  p=$(curl -s -m 1 -o /dev/null -w '%{http_code}' localhost:8080/products/1)
  echo "t=$((i-1))x0.5s readyz=$r products=$p"; sleep 0.5
done
```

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

```text
time=2026-12-29T15:03:12.924+07:00 level=INFO msg=draining delay=3s
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:03:15.930+07:00 level=INFO msg="server stopped"
```

- For 3 seconds, `/readyz` answers 503 (its body is `{"status":"shutting_down"}`), but `/products/1` stays **200**. In step 45, new requests were refused right away.
- Only after `msg="shutting down"` (3 seconds after `draining`) does the server stop accepting connections (`000`). By then the load balancer stopped sending requests here long ago.

## Step 46: but something is still missing

For 46 steps, we checked every change by hand:

1. start PostgreSQL and Redis,
2. run the server,
3. send curl requests one by one,
4. read the output with our own eyes.

If someone later changes `ErrorHandler` and the 404 answer turns wrong, nobody notices until a client complains.

In step 47 we write **automated tests**: checks like those curl requests run with one command, `go test`, with no database.

**Now our API can** tell the load balancer whether it is alive and ready, and stop without refusing the requests that still arrive.

## Step 47: testing with httptest

In this step you will write automated tests: code that checks the API's behaviour for us.

**What it is for:** making sure the API is still correct after every code change, with a single `go test` command. These tests need no PostgreSQL, no Redis, and no running server.

**Problem:** for 46 steps, we checked every change by starting the server and sending curl requests one by one. That is slow, it is easy to miss something, and it needs a running database.

The tools, all built into Go:

| Tool | What it does |
| --- | --- |
| the `testing` package | `xxx_test.go` files hold `TestXxx(t *testing.T)` functions, run with `go test` |
| `httptest.NewRequest` | builds a fake request, with no network |
| `httptest.NewRecorder` | a fake response notebook: the handler writes the status, headers, and body here, not to the network |
| `r.ServeHTTP(w, req)` | runs the request through the Gin router, just like the real server |

Picture testing a recipe in a practice kitchen: the ingredients and the customer are pretend, but the recipe and the cook are real. The requests and responses in a test are "pretend" too (they don't go over the network), but the router, the middleware, and the handlers are real.

## Step 47: the idea

One test is the same as one curl, only without the network. For example, checking `GET /products/1`:

| No | What happens | The code | With curl |
| --- | --- | --- | --- |
| 1 | build the same router as the app | `r := newTestRouter(t)` | `go run ./cmd/api` |
| 2 | build a fake request | `httptest.NewRequest(http.MethodGet, "/products/1", nil)` | `curl localhost:8080/products/1` |
| 3 | get an empty notebook ready for the response | `w := httptest.NewRecorder()` | the terminal screen |
| 4 | run the request through the router. The middleware and handler work as usual, but the answer is written to `w`, not to the network | `r.ServeHTTP(w, req)` | the server answers over the network |
| 5 | read the notebook: status, headers, and body | `w.Code`, `w.Header()`, `w.Body.String()` | reading the output by eye |
| 6 | compare with what is expected. If it differs, report a failure | `t.Errorf(...)` | "huh, why a 404?" |

The `nil` in number 2 means a request with no body.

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

## Step 47: a router for tests (1/2)

A new file, `internal/server/router_test.go`. `newTestRouter` starts with a small config just for tests:

```go
// newTestRouter: exactly the same router as the app, but without PostgreSQL and Redis.
func newTestRouter(t *testing.T) *gin.Engine {
	cfg := &config.Config{
		Server: config.ServerConfig{Mode: gin.TestMode, RequestTimeout: 5 * time.Second},
		Cache:  config.CacheConfig{TTL: time.Minute},
		CORS:   config.CORSConfig{Origins: []string{"http://localhost:3000"}}, // required by cors.New
		Rate:   config.RateConfig{PerMinute: 60, LoginPerMinute: 10, LoginEmailPerMinute: 5},
		Auth:   config.AuthConfig{Secret: secret, TokenTTL: time.Minute, RefreshTTL: time.Hour},
		// a temporary upload folder, deleted automatically after the test; small limits keep test bodies small
		Upload: config.UploadConfig{Dir: t.TempDir(), MaxFileSize: 1 << 10, MaxFiles: 2},
	}
```

- The config is built right in the code, with no `config.yaml`. It holds only the parts the router uses: the rate limits (steps 28 and 31), the secret and token lifetimes (steps 32 and 35), the upload limits (step 40).
- `Upload.Dir` is set to `t.TempDir()`: a temporary folder that is deleted automatically when the test ends. That is why `newTestRouter` takes `t`.
- `CORS.Origins` must be filled in. Without it, our first test run failed with `panic: conflict settings: all origins disabled` from `cors.New`.

## Step 47: a router for tests (2/2)

Then the router is built, without PostgreSQL and Redis:

```go
	// Redis is missing on purpose: every connection fails at once, with no retries.
	// The cache and the rate limit were built to keep working when Redis is down.
	rdb := redis.NewClient(&redis.Options{
		Dialer: func(ctx context.Context, network, addr string) (net.Conn, error) {
			return nil, errors.New("no redis in tests")
		},
		MaxRetries:    -1,
		DialerRetries: 1,
	})
	slog.SetDefault(slog.New(slog.DiscardHandler)) // our own "Redis is down" logs don't belong in the test output
	logging.Disable()                              // nor do the logs from the go-redis library

	logger := slog.New(slog.DiscardHandler)
	limiter := platform.NewLimiter(rdb)
	authSvc := service.NewAuthService(nil, rdb, limiter, cfg.Rate, cfg.Auth) // the user repository is not used in this test
	uploadSvc := service.NewUploadService(cfg.Upload)
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache, uploadSvc)
	return server.NewRouter(cfg, logger, limiter, authSvc,
		handler.NewProductHandler(productSvc, uploadSvc), handler.NewAuthHandler(authSvc),
		handler.NewUploadHandler(uploadSvc),
		new(server.Health)) // no database: /readyz is not called in this test
}
```

- The router is built by the same `server.NewRouter` as the app (the provider from step 43), so every middleware is tested too.
- The database is replaced by `repository.NewMemory()` from step 6. This is what the `ProductRepository` interface is for.
- Redis is replaced by a client that always fails to connect. The cache (step 16) and the rate limit (step 28) were built to keep working when Redis is down, so the tests don't need a real Redis.
- `slog.SetDefault(...DiscardHandler)` throws away the `slog` logs (step 23), so the test output isn't full of "Redis is down" messages.
- `new(server.Health)` is a health check (step 46) without a database. That's fine, because this test never calls `/readyz`.

## Step 47: the first test

The simplest test in this file: one request, then check its headers.

```go
func TestGetSetsCacheHeader(t *testing.T) {
	r := newTestRouter(t)
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))

	// Redis is down: the data still comes from the repository, so it is always a MISS
	if got := w.Header().Get("X-Cache"); got != "MISS" {
		t.Errorf("X-Cache = %q, want MISS", got)
	}
	if w.Header().Get("X-Request-ID") == "" {
		t.Error("X-Request-ID is empty")
	}
}
```

| Line | What it means |
| --- | --- |
| `func TestGetSetsCacheHeader(t *testing.T)` | its name starts with `Test`, so `go test` runs it. `t` is used to report failures |
| `w := httptest.NewRecorder()` | an empty notebook (number 3) |
| `r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, "/products/1", nil))` | build a `GET /products/1` request, then run it through the router (numbers 2 and 4) |
| `w.Header().Get("X-Cache")` | read the `X-Cache` header from the notebook (number 5) |
| `t.Errorf(...)`, `t.Error(...)` | report a failure, then carry on to the next line (number 6) |

Redis is down on purpose in the tests, so `X-Cache` is always `MISS`, just like when we stopped Redis in step 16. The second check makes sure the request ID middleware (step 22) runs too.

## Step 47: the first test, run it

`-run` picks tests by name:

```bash
go test -v -run TestGetSetsCacheHeader ./internal/server/
```

```text
--- PASS: TestGetSetsCacheHeader (0.06s)
PASS
ok  	toko/internal/server	0.062s
```

(The `=== RUN` line was removed to keep it short.) `--- PASS` means every check in that test passed. No PostgreSQL, no Redis, and no port was opened.

**The shortcoming:** this test checks only one request. For products we want to check 14 requests (the product list, one product, 404, 400, 401, 403, ...). If each one were written as a function like this, there would be 14 nearly identical functions. Only the method, path, body, token, and expected answer differ. Those differing parts are what we turn into a **table**.

## Step 47: a token for the write routes

```go
// token makes a valid JWT for user 1 with a given role, signed with the same secret
func token(t *testing.T, role string) string {
	claims := jwt.MapClaims{"sub": "1", "role": role, "exp": time.Now().Add(time.Hour).Unix()}
	s, err := jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(secret))
	if err != nil {
		t.Fatal(err)
	}
	return s
}
```

- The test makes its own JWT with the same secret as the test config (`secret` is the constant `"test-secret"` at the top of the file).
- The test picks the `role`: `token(t, "admin")` for an admin, `token(t, "customer")` for a normal buyer (step 33).
- The `Authenticate` middleware can't tell it apart from a token you get by logging in.
- `t.Fatal` stops the test if the token can't be created.

## Step 47: a table test (1/4)

A **table test** is a way of writing tests as a table. Every row of the table is one case: the request to send, then the expected status and body. First, the table's columns:

```go
func TestProductRoutes(t *testing.T) {
	tok := token(t, "admin")
	tests := []struct {
		name   string
		method string
		path   string
		body   string
		token  string
		status int
		want   string // the exact expected body
	}{
```

`tests` is a slice of structs with no name. Its fields are the table's columns: the case name, method, path, body, token, status, and expected body. `tok` is the admin token that many rows use.

## Step 47: a table test (2/4)

Then the rows. Every `{...}` is one case:

```go
		{"list products", "GET", "/products", "", "", 200,
			`[{"id":1,"name":"Kopi","price":20000},{"id":2,"name":"Teh","price":15000}]`},
		{"one product", "GET", "/products/1", "", "", 200,
			`{"id":1,"name":"Kopi","price":20000}`},
		{"product not found", "GET", "/products/99", "", "", 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"id is not a number", "GET", "/products/abc", "", "", 400,
			`{"error":{"code":"bad_request","message":"id must be a number"}}`},
		{"create without token", "POST", "/products", `{"name":"Susu","price":18000}`, "", 401,
			`{"error":{"code":"unauthorized","message":"login required"}}`},
		{"create with fake token", "POST", "/products", `{"name":"Susu","price":18000}`, "abc", 401,
			`{"error":{"code":"unauthorized","message":"invalid or expired token"}}`},
		{"create as customer", "POST", "/products", `{"name":"Susu","price":18000}`, token(t, "customer"), 403,
			`{"error":{"code":"forbidden","message":"admin only"}}`},
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
			`{"error":{"code":"bad_request","message":"invalid request"}}`},
		{"create ok", "POST", "/products", `{"name":"  Susu  ","price":18000}`, tok, 201,
			`{"id":3,"name":"Susu","price":18000}`},
		{"delete ok", "DELETE", "/products/2", "", tok, 204, ``},
		{"route not found", "GET", "/nope", "", "", 404,
			`{"error":{"code":"route_not_found","message":"route not found"}}`},
		{"wrong method", "PATCH", "/products", "", "", 405,
			`{"error":{"code":"method_not_allowed","message":"method not allowed"}}`},
		{"health check", "GET", "/healthz", "", "", 200, `{"status":"ok"}`},
	}
```

- Take the third row: send `GET /products/99` with no body and no token, and expect status 404 with a `not_found` body.
- `create as customer`: a normal buyer's token on `POST /products` must get a 403.
- `health check`: `GET /healthz` answers `{"status":"ok"}`.
- `create with invalid input` still expects rule codes (`"required"`, `"gt=0"`), because that is what the API answers right now.
- Adding a new case is just adding one row.

## Step 47: a table test (3/4)

Then every row of the table is sent, with the same numbers 1 to 4 as the first test:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t) // a new router per case: the data always starts with Kopi and Teh

			req := httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))
			req.Header.Set("Content-Type", "application/json")
			if tt.token != "" {
				req.Header.Set("Authorization", "Bearer "+tt.token)
			}
			w := httptest.NewRecorder() // captures the response, without opening a port
			r.ServeHTTP(w, req)
```

| Line | What it means |
| --- | --- |
| `for _, tt := range tests` | repeat for every row of the table. `tt` is the row being checked |
| `t.Run(tt.name, func(t *testing.T) {` | run that row as a subtest (a small test inside a test) with its own name |
| `r := newTestRouter(t)` | a new router for every case: the data always starts with Kopi and Teh, so the `delete ok` case doesn't affect the others |
| `httptest.NewRequest(tt.method, tt.path, strings.NewReader(tt.body))` | a request from the table's columns. `strings.NewReader` turns the body text into a reader, the form `NewRequest` asks for |
| `req.Header.Set(...)` | the JSON header, and the `Authorization` header if the `token` column is filled in |
| `w := httptest.NewRecorder()`, `r.ServeHTTP(w, req)` | the same as the first test |

## Step 47: a table test (4/4)

Finally, the notebook's contents are compared with the table's columns (numbers 5 and 6):

```go
			if w.Code != tt.status {
				t.Errorf("status = %d, want %d", w.Code, tt.status)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
```

| Line | What it means |
| --- | --- |
| `w.Code != tt.status` | the status we got is compared with the `status` column |
| `got := w.Body.String(); got != tt.want` | the body we got (`got`), as text, must be **exactly** the same as the `want` column |
| `t.Errorf(...)` | record a failure and keep going, so a wrong status and a wrong body both show up |

Take the `product not found` row: `w.Code` holds 404 and `w.Body` holds `{"error":{"code":"not_found","message":"product not found"}}`. Both match the table's columns, so this case passes.

## Step 47: a test for ErrorHandler (1/2)

The second file, `internal/middleware/errors_test.go`, tests the `ErrorHandler` middleware on its own. Its table:

```go
// Every error a handler records with c.Error must become the right status and JSON.
func TestErrorHandler(t *testing.T) {
	gin.SetMode(gin.TestMode)
	slog.SetDefault(slog.New(slog.DiscardHandler)) // the "request failed" log does not need to show in the test output
	tests := []struct {
		name   string
		err    error
		status int
		want   string
	}{
		{"AppError carries its own answer",
			apperror.New(409, "email_taken", "email already registered", nil), 409,
			`{"error":{"code":"email_taken","message":"email already registered"}}`},
		{"sentinel ErrNotFound, even when wrapped",
			fmt.Errorf("get product 9: %w", model.ErrNotFound), 404,
			`{"error":{"code":"not_found","message":"product not found"}}`},
		{"timeout",
			fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
			`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
		{"other error: details are not sent",
			errors.New("wrong database password"), 500,
			`{"error":{"code":"internal","message":"something went wrong"}}`},
	}
```

- Every row of the table holds one error passed to `c.Error`, then the expected status and body.
- The second row wraps `ErrNotFound` with `fmt.Errorf("... %w", ...)`. `errors.Is` still recognises it, so the answer is 404.

## Step 47: a test for ErrorHandler (2/2)

Its small route only calls `c.Error`, exactly like our handlers:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := gin.New()
			r.Use(middleware.ErrorHandler())
			r.GET("/", func(c *gin.Context) {
				c.Error(tt.err) // exactly like our handlers
			})
```

- The end of it (checking `w.Code` and `w.Body`) is the same as in the router test.

This test guards the error mapping from steps 25, 26, and 36: sentinels, `AppError`, and timeouts.

## Step 47: testing uploads (1/4)

Uploads are tested without a server too. The `multipart/form-data` body is built with the `mime/multipart` package, the same thing curl's `-F` does:

```go
// the PNG mark at the start of a file; http.DetectContentType only looks at the first bytes
const pngHead = "\x89PNG\r\n\x1a\n"

// multipartBody: a multipart/form-data body with one file in the "image" field.
// If file is empty, the form only holds a text field (no file).
func multipartBody(t *testing.T, file, content string) (*bytes.Buffer, string) {
	var buf bytes.Buffer
	w := multipart.NewWriter(&buf)
	if file == "" {
		w.WriteField("title", "kopi")
	} else {
		part, err := w.CreateFormFile("image", file)
		if err != nil {
			t.Fatal(err)
		}
		part.Write([]byte(content))
	}
	w.Close()
	return &buf, w.FormDataContentType() // "multipart/form-data; boundary=..."
}
```

`multipartBody` is a helper that builds a multipart body in memory, with one file in the `image` field.

## Step 47: testing uploads (2/4)

The table of upload cases:

```go
func TestUpload(t *testing.T) {
	tests := []struct {
		name    string
		file    string // the file name sent; empty = no file
		content string
		role    string // empty = no token
		status  int
		code    string // the expected error.code; empty on success
	}{
		{"valid png", "kopi.png", pngHead + "pixels", "admin", 201, ""},
		{"text named .png", "virus.png", "echo hacked", "admin", 415, "unsupported_type"},
		{"file too large", "besar.png", pngHead + strings.Repeat("x", 2<<10), "admin", 413, "file_too_large"},
		{"no file", "", "", "admin", 400, "no_file"},
		{"without token", "kopi.png", pngHead + "pixels", "", 401, "unauthorized"},
		{"customer", "kopi.png", pngHead + "pixels", "customer", 403, "forbidden"},
	}
```

- The limits in the test config are small on purpose (1 KiB per file, see `newTestRouter`), so a "too large" file only needs 2 KiB.
- The `role` column picks the token: `admin`, `customer`, or empty (no token).

These six cases are the same ones we checked with curl in step 40.

## Step 47: testing uploads (3/4)

Every case sends a request, then checks the status and `error.code`:

```go
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newTestRouter(t)
			body, contentType := multipartBody(t, tt.file, tt.content)
			req := httptest.NewRequest(http.MethodPost, "/images", body)
			req.Header.Set("Content-Type", contentType)
			if tt.role != "" {
				req.Header.Set("Authorization", "Bearer "+token(t, tt.role))
			}
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			var got struct {
				URL   string `json:"url"`
				Error struct {
					Code string `json:"code"`
				} `json:"error"`
			}
			json.Unmarshal(w.Body.Bytes(), &got)
			if w.Code != tt.status || got.Error.Code != tt.code {
				t.Fatalf("got %d %q, want %d %q (body %s)", w.Code, got.Error.Code, tt.status, tt.code, w.Body)
			}
```

- The response is read with `json.Unmarshal` into a small struct, because the URL holds a random name that is different every time.
- `t.Fatalf` stops that case at once. If the status is already wrong, checking the download is pointless.

## Step 47: testing uploads (4/4)

```go
			if tt.status != http.StatusCreated {
				return
			}
			// the saved file must be downloadable again from its URL, with the same content
			w = httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(http.MethodGet, got.URL, nil))
			if w.Code != http.StatusOK || w.Body.String() != tt.content {
				t.Errorf("GET %s = %d, body %q", got.URL, w.Code, w.Body)
			}
		})
	}
```

- A case that fails (not 201) stops at `return`.
- A successful case also **downloads** the file again from its URL (`r.Static` from step 41), then compares the content.

## Step 47: run and try it

```bash
go test -v ./...
```

```text
--- PASS: TestErrorHandler (0.00s)
    --- PASS: TestErrorHandler/AppError_carries_its_own_answer (0.00s)
    --- PASS: TestErrorHandler/sentinel_ErrNotFound,_even_when_wrapped (0.00s)
    --- PASS: TestErrorHandler/timeout (0.00s)
    --- PASS: TestErrorHandler/other_error:_details_are_not_sent (0.00s)
PASS
ok  	toko/internal/middleware	0.007s
--- PASS: TestProductRoutes (0.83s)
    --- PASS: TestProductRoutes/list_products (0.06s)
    --- PASS: TestProductRoutes/one_product (0.06s)
    --- PASS: TestProductRoutes/product_not_found (0.06s)
    --- PASS: TestProductRoutes/id_is_not_a_number (0.06s)
    --- PASS: TestProductRoutes/create_without_token (0.06s)
    --- PASS: TestProductRoutes/create_with_fake_token (0.06s)
    --- PASS: TestProductRoutes/create_as_customer (0.06s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.06s)
    --- PASS: TestProductRoutes/create_with_broken_JSON (0.06s)
    --- PASS: TestProductRoutes/create_ok (0.06s)
    --- PASS: TestProductRoutes/delete_ok (0.06s)
    --- PASS: TestProductRoutes/route_not_found (0.06s)
    --- PASS: TestProductRoutes/wrong_method (0.06s)
    --- PASS: TestProductRoutes/health_check (0.06s)
--- PASS: TestGetSetsCacheHeader (0.06s)
--- PASS: TestUpload (0.35s)
    --- PASS: TestUpload/valid_png (0.06s)
    --- PASS: TestUpload/text_named_.png (0.06s)
    --- PASS: TestUpload/file_too_large (0.06s)
    --- PASS: TestUpload/no_file (0.06s)
    --- PASS: TestUpload/without_token (0.06s)
    --- PASS: TestUpload/customer (0.06s)
PASS
ok  	toko/internal/server	1.243s
```

(The per-case `=== RUN` lines and the packages without tests were removed to make it fit.) How to read it:

- `-v` makes `go test` print every case. `./...` means "every package in the project".
- `--- PASS` means that case passed. The name after it is the name of the row in the table.
- `ok  toko/internal/server  1.243s`: every test in that package passed.

25 cases finish in about a second, with no database. Each case takes about 0.06 seconds because a new router is built for every case.

## Step 47: when something breaks

To see what a failure looks like, we temporarily changed the expected status for `product not found` from 404 to 400:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.81s)
    --- FAIL: TestProductRoutes/product_not_found (0.06s)
        router_test.go:127: status = 404, want 400
FAIL
FAIL	toko/internal/server	1.227s
FAIL
```

How to read it: `--- FAIL` names the failing case (`product_not_found`). `router_test.go:127` is the line of code. `status = 404, want 400` is the value it got compared with the one it expected.

A good habit: run `go test ./...` before every **commit** (saving your changes in git). The full explanation is in [Golang Gin: Testing](#gin--testing).

## Step 47: but something is still missing

These tests check the **routes**, but not every rule in the **services** is protected. Take `Update` in `ProductService`:

```go
func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}
```

The line `s.forget(ctx, id)` deletes the cache after a product changes (step 16). As an experiment, we removed that line for a moment, then:

```bash
go test ./...
```

```text
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.220s
```

Every test **still passes**, even though a `GET` after a `PUT` now sends old data from the cache until the TTL runs out. The cause: in the router tests Redis is down on purpose, so the cache never stores anything. The same goes for the negative cache (step 19), singleflight (step 20), and the refresh tokens in Redis (step 35): none of them is tested.

In step 48 we test the **services directly**, with a fake in-memory Redis and a repository that counts how many times the database is called.

**Now our API can** be checked automatically with one command, with no database and no curl.

## Step 48: testing services with a fake Redis

In this step you'll test `ProductService` and `AuthService` directly, without the router, with a fake in-memory Redis.

**What it's for:** the rules that only show when Redis is up (the cache, the "does not exist" mark, singleflight, refresh tokens) are protected by tests too. If someone accidentally deletes `s.forget`, a test fails right away.

**Problem:** in step 47 we deleted the line `s.forget(ctx, id)` and every test still passed, because Redis is always down in the router tests.

| New term | Meaning |
| --- | --- |
| **miniredis** | a fake Redis written in Go, running inside the test process. A normal go-redis client can connect to it, with no real Redis |
| **fake repository** | a small implementation of a repository interface for tests, for example one that keeps data in a map |
| **embedding** | putting another type inside a struct without a field name. All of that type's methods become methods of our struct |
| `atomic.Int64` | a number that is safe to add to from many goroutines at once, without a `Mutex` |

## Step 48: the idea

We don't go through HTTP. The test calls the service methods directly, then checks the results and what is in Redis.

| Test | What it protects | From step |
| --- | --- | --- |
| `TestGetUsesCache` | the second GET comes from the cache, TTL 60 seconds + up to 10% random | 16, 18 |
| `TestUpdateForgetsCache` | after `Update`, a GET reads the new data | 16 |
| `TestNotFoundIsCached` | a missing id goes to the database only once | 19 |
| `TestConcurrentMissLoadsOnce` | 20 simultaneous requests, the database is called once | 20 |
| `TestRefreshTokenWorksOnce` | a refresh token works only once (rotation) | 35 |
| `TestLogoutRevokesRefreshToken` | after logout, the refresh token is refused | 35 |
| `TestLoginLimitPerEmail` | the 6th attempt is refused even with the right password | 31 |

To count "how many times we went to the database", we wrap the repository in a counter.

## Step 48: adding miniredis

```bash
go get github.com/alicebob/miniredis/v2
```

New lines in `go.mod`:

```text
github.com/alicebob/miniredis/v2 v2.41.0
github.com/yuin/gopher-lua v1.1.1 // indirect
```

`gopher-lua` comes along because miniredis runs Lua scripts like a real Redis. `redis_rate` (step 28) uses Lua scripts, so the login limit test needs it. We don't import it ourselves, so it's marked `// indirect`.

This package is only used in `_test.go` files, so it doesn't end up in the program that runs on the server.

## Step 48: a repository that counts

A new file, `internal/service/product_test.go`:

```go
// countingRepo: a memory repository that counts how many times Get is called.
// Embedding: every other method comes from the memory repository as is.
type countingRepo struct {
	repository.ProductRepository
	gets  atomic.Int64
	delay time.Duration // pretend the database is slow
}

func (r *countingRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	r.gets.Add(1)
	time.Sleep(r.delay)
	return r.ProductRepository.Get(ctx, id)
}
```

- `repository.ProductRepository` is written without a field name (embedding). It holds the memory repository from step 6, so `List`, `Create`, `Update`, and the rest work right away.
- Only `Get` is written again: add to the count, wait for `delay`, then pass the call on to the memory repository.
- `gets.Add(1)` is safe to call from 20 goroutines at once. A plain `int64` with `gets++` would be a data race (step 4).

## Step 48: a service with a fake Redis

```go
// newService: a ProductService with a fake in-memory Redis (miniredis) and a counting repository
func newService(t *testing.T) (*service.ProductService, *countingRepo, *miniredis.Miniredis) {
	mr := miniredis.RunT(t) // fake Redis, stops by itself after the test
	rdb := redis.NewClient(&redis.Options{Addr: mr.Addr()})
	repo := &countingRepo{ProductRepository: repository.NewMemory()}
	cfg := config.CacheConfig{TTL: time.Minute, NegativeTTL: 10 * time.Second}
	return service.NewProductService(repo, rdb, cfg, nil), repo, mr // uploads are not used here
}
```

| Line | Meaning |
| --- | --- |
| `miniredis.RunT(t)` | start a fake Redis. The `T` at the end means it stops by itself when the test ends |
| `redis.NewClient(&redis.Options{Addr: mr.Addr()})` | the same go-redis client as the app, only its address points at the fake Redis |
| `config.CacheConfig{...}` | the cache TTL and the TTL of the "does not exist" mark, same as `config.yaml` |
| `service.NewProductService(repo, rdb, cfg, nil)` | the real service. `nil` for uploads, because this test doesn't use them |

The function returns three things: the service, the counting repository, and the fake Redis (so the test can read what is in it).

## Step 48: testing the cache

```go
func TestGetUsesCache(t *testing.T) {
	svc, repo, mr := newService(t)
	ctx := context.Background()

	if _, hit, err := svc.Get(ctx, 1); err != nil || hit {
		t.Fatalf("first Get: hit=%v err=%v, want MISS", hit, err)
	}
	if _, hit, err := svc.Get(ctx, 1); err != nil || !hit {
		t.Fatalf("second Get: hit=%v err=%v, want HIT", hit, err)
	}
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1", n)
	}
	// TTL 60 seconds + up to 10% random
	if ttl := mr.TTL("toko:product:v2:1"); ttl < time.Minute || ttl >= 66*time.Second {
		t.Errorf("TTL = %s, want between 60s and 66s", ttl)
	}
}
```

- The first GET must be a `MISS` (`hit` is `false`), the second GET must be a `HIT`.
- The repository may be called only **once**: the second GET is served by Redis.
- `mr.TTL(...)` reads the key's remaining lifetime straight from the fake Redis. The key is `toko:product:v2:1` (prefix and version from step 18, `v2` since step 42). The TTL must be between 60 and 66 seconds: 60 from the config, plus up to 10% random (step 18).

## Step 48: testing forgetting and "does not exist"

```go
func TestUpdateForgetsCache(t *testing.T) {
	svc, _, _ := newService(t)
	ctx := context.Background()

	svc.Get(ctx, 1) // now Kopi is in the cache
	if _, err := svc.Update(ctx, 1, model.ProductInput{Name: "Kopi Susu", Price: 25000}); err != nil {
		t.Fatal(err)
	}
	p, hit, err := svc.Get(ctx, 1)
	if err != nil || hit || p.Name != "Kopi Susu" {
		t.Errorf("after Update: name=%q hit=%v err=%v, want fresh Kopi Susu", p.Name, hit, err)
	}
}

func TestNotFoundIsCached(t *testing.T) {
	svc, repo, _ := newService(t)
	ctx := context.Background()

	for range 3 {
		if _, _, err := svc.Get(ctx, 99); !errors.Is(err, model.ErrNotFound) {
			t.Fatalf("err = %v, want ErrNotFound", err)
		}
	}
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1", n)
	}
}
```

- `TestUpdateForgetsCache`: Kopi goes into the cache first, then it is changed to Kopi Susu. The next GET must be a `MISS` holding the new name. This is the test that catches a missing `s.forget`.
- `TestNotFoundIsCached`: id 99 is looked up three times. All three are `ErrNotFound`, but the repository is called only once. The other two are answered by the "does not exist" mark in Redis (step 19).

## Step 48: testing singleflight

```go
func TestConcurrentMissLoadsOnce(t *testing.T) {
	svc, repo, _ := newService(t)
	repo.delay = 50 * time.Millisecond

	var wg sync.WaitGroup
	for range 20 { // 20 simultaneous requests for the same product
		wg.Go(func() {
			if _, _, err := svc.Get(context.Background(), 1); err != nil {
				t.Error(err)
			}
		})
	}
	wg.Wait()
	if n := repo.gets.Load(); n != 1 {
		t.Errorf("repository called %d times, want 1 (singleflight)", n)
	}
}
```

| Line | Meaning |
| --- | --- |
| `repo.delay = 50 * time.Millisecond` | the database pretends to be slow, so the 20 requests really arrive while the first query isn't finished |
| `var wg sync.WaitGroup` | a counter of goroutines still running |
| `wg.Go(func() {...})` | run the function in a new goroutine and record it in `wg` (Go 1.25 and later) |
| `wg.Wait()` | wait until all 20 goroutines are done |
| `repo.gets.Load() != 1` | out of 20 requests, the database may be called only once (step 20) |

## Step 48: testing AuthService (1/2)

The second file, `internal/service/auth_test.go`. First, a fake user repository:

```go
// fakeUsers: a fake in-memory user repository, enough for tests
type fakeUsers struct {
	byEmail map[string]model.User
}

func (f *fakeUsers) Create(ctx context.Context, u *model.User) error {
	if _, ok := f.byEmail[u.Email]; ok {
		return model.ErrEmailTaken
	}
	u.ID = int64(len(f.byEmail) + 1)
	f.byEmail[u.Email] = *u
	return nil
}

func (f *fakeUsers) ByEmail(ctx context.Context, email string) (model.User, error) {
	if u, ok := f.byEmail[email]; ok {
		return u, nil
	}
	return model.User{}, model.ErrNotFound
}

func (f *fakeUsers) ByID(ctx context.Context, id int64) (model.User, error) {
	for _, u := range f.byEmail {
		if u.ID == id {
			return u, nil
		}
	}
	return model.User{}, model.ErrNotFound
}
```

- `fakeUsers` keeps users in a map with the email as the key. Its three methods match the `UserRepository` interface (steps 29 and 35).
- `Create` returns `model.ErrEmailTaken` if the email already exists, same as the GORM repository.

## Step 48: testing AuthService (2/2)

Then a service with one registered user, and a helper for reading error codes:

```go
// newAuth: an AuthService with one registered user, budi@example.com
func newAuth(t *testing.T) *service.AuthService {
	rdb := redis.NewClient(&redis.Options{Addr: miniredis.RunT(t).Addr()})
	rate := config.RateConfig{LoginEmailPerMinute: 5}
	auth := config.AuthConfig{Secret: "test-secret", TokenTTL: time.Minute, RefreshTTL: time.Hour}
	svc := service.NewAuthService(&fakeUsers{byEmail: map[string]model.User{}}, rdb, redis_rate.NewLimiter(rdb), rate, auth)
	if _, err := svc.Register(context.Background(), model.AuthInput{Email: "budi@example.com", Password: "rahasia123"}); err != nil {
		t.Fatal(err)
	}
	return svc
}

// code takes AppError.Code from an error, empty if it is not an AppError
func code(err error) string {
	var appErr *apperror.AppError
	if errors.As(err, &appErr) {
		return appErr.Code
	}
	return ""
}
```

- `newAuth` uses the fake Redis for refresh tokens **and** for the per-email rate limit (`redis_rate.NewLimiter`).
- `code(err)` takes the `Code` out of an `AppError`, for example `"invalid_refresh_token"`. The tests compare codes, not sentences, so they don't fail when a sentence is reworded.

## Step 48: testing refresh tokens and login

```go
func TestRefreshTokenWorksOnce(t *testing.T) {
	svc := newAuth(t)
	ctx := context.Background()
	tokens, err := svc.Login(ctx, model.AuthInput{Email: "budi@example.com", Password: "rahasia123"})
	if err != nil {
		t.Fatal(err)
	}
	if _, err := svc.Refresh(ctx, tokens.RefreshToken); err != nil {
		t.Fatalf("first refresh: %v", err)
	}
	// rotation: the same refresh token must not work twice
	if _, err := svc.Refresh(ctx, tokens.RefreshToken); code(err) != "invalid_refresh_token" {
		t.Errorf("second refresh: err = %v, want invalid_refresh_token", err)
	}
}
```

Log in, refresh once (it works), then refresh again with the **same** token. Because of rotation (step 35), the second try must be `invalid_refresh_token`. `TestLogoutRevokesRefreshToken` is similar: log in, log out, then a refresh must be refused.

```go
func TestLoginLimitPerEmail(t *testing.T) {
	svc := newAuth(t)
	ctx := context.Background()
	wrong := model.AuthInput{Email: "budi@example.com", Password: "salah12345"}
	for i := range 5 { // first 5 attempts: wrong password
		if _, err := svc.Login(ctx, wrong); code(err) != "invalid_login" {
			t.Fatalf("attempt %d: err = %v, want invalid_login", i+1, err)
		}
	}
	// the 6th attempt is refused, even with the right password
	right := model.AuthInput{Email: "budi@example.com", Password: "rahasia123"}
	if _, err := svc.Login(ctx, right); code(err) != "too_many_attempts" {
		t.Errorf("attempt 6: err = %v, want too_many_attempts", err)
	}
}
```

Five wrong passwords, then the **right** password is still refused with `too_many_attempts` (step 31).

## Step 48: run and try it

```bash
go test -v ./internal/service/
go test ./...
```

```text
--- PASS: TestRefreshTokenWorksOnce (0.20s)
--- PASS: TestLogoutRevokesRefreshToken (0.17s)
--- PASS: TestLoginLimitPerEmail (0.41s)
--- PASS: TestGetUsesCache (0.01s)
--- PASS: TestUpdateForgetsCache (0.01s)
--- PASS: TestNotFoundIsCached (0.01s)
--- PASS: TestConcurrentMissLoadsOnce (0.07s)
PASS
ok  	toko/internal/service	0.871s
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.286s
ok  	toko/internal/service	0.914s
```

(The `=== RUN` lines and the packages without tests were removed.) All seven tests pass in under a second. The auth tests take the longest (0.2 to 0.4 seconds) because bcrypt is slow on purpose (step 29).

## Step 48: when something breaks

The same experiment as in step 47: we removed the line `s.forget(ctx, id)` in `Update` for a moment.

```text
ok  	toko/internal/middleware	0.006s
ok  	toko/internal/server	1.243s
--- FAIL: TestUpdateForgetsCache (0.01s)
    product_test.go:72: after Update: name="Kopi" hit=true err=<nil>, want fresh Kopi Susu
FAIL
FAIL	toko/internal/service	0.881s
FAIL
```

Now it's caught: after `Update`, a GET still sends `Kopi` from the cache (`hit=true`).

The second experiment: singleflight is skipped, and `Get` calls `s.load` directly.

```text
--- FAIL: TestConcurrentMissLoadsOnce (0.07s)
    product_test.go:104: repository called 20 times, want 1 (singleflight)
FAIL
FAIL	toko/internal/service	0.857s
FAIL
```

Without singleflight, 20 requests arriving at once mean 20 queries to the database. This test repeats the step 20 demo, but automatically.

## Step 48: but something is still missing

All tests pass, so the API's behaviour is protected. Now look at the answers from the side of an **app user**. Try registering with a wrong email and password:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email","password":"min=8"},"message":"input is not valid"}} [400]
```

`fields` still holds **rule codes** from the `binding` tag, not sentences:

| Field | What the API sends | What the user should read |
| --- | --- | --- |
| `email` | `email` | email must be a valid email address |
| `password` | `min=8` | password must be at least 8 characters |

- `"email":"email"` is confusing. It means "the `email` field failed the `email` rule".
- Every frontend (web, Android, iOS) has to turn every code into a sentence on its own. When a rule changes, every frontend has to change too.

In steps 49 to 51 the API sends sentences that are ready to display. We start with the simplest way: our own sentences, with no extra library.

**Now our API can** protect its cache, singleflight, and refresh token rules with automated tests, with no real Redis.

## Step 49: our own error messages

In this step you'll turn rule codes like `min=8` into sentences, with no extra library.

**What it's for:** the frontend only has to show what's in `fields` under the wrong input. No app needs its own list of code translations.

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
| `fe.Tag()` | the name of the failed rule, for example `"min"` |
| `fe.Param()` | the value after `=`, for example `"8"` from `min=8`. Always text |
| `fe.Kind()` | the field's kind of data: text (`reflect.String`), number (`reflect.Int`), and so on |
| `reflect` | Go's built-in package for looking at kinds of data while the program runs |

What happens to the body `{"email":"budi","password":"123"}`:

1. `ShouldBindJSON` fails on two rules. `ErrorHandler` receives `ValidationErrors` with two `FieldError`s, same as before.
2. `fieldErrors` loops over each `FieldError` and calls a new function, `message`.
3. `message` looks at `fe.Tag()`. For `"email"`, the result is `email must be a valid email address`.
4. For `"min"`, `message` also looks at `fe.Kind()`. The password is text, so `min=8` means 8 **characters**.
5. A rule that isn't in the list gets a general sentence, `... is not valid`.

## Step 49: fieldErrors calls message

In `internal/middleware/errors.go`, `fieldErrors` no longer builds codes like `min=8`. It calls `message`:

```go
// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		field := strings.ToLower(fe.Field()) // "Price" -> "price"
		fields[field] = message(field, fe)
	}
	return fields
}
```

| Line | Meaning |
| --- | --- |
| `field := strings.ToLower(fe.Field())` | the Go field name (`Price`) in lower case (`price`), same as before |
| `fields[field] = message(field, fe)` | the value is now a sentence from `message`, no longer a rule code |

In the imports, `"reflect"` is added for `fe.Kind()` on the next slide.

## Step 49: the message function (1/2)

```go
// message: one sentence for one failed rule.
// Only the rules this project uses; other rules get a general sentence.
func message(field string, fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return field + " is required"
	case "email":
		return field + " must be a valid email address"
	case "gt":
		return field + " must be greater than " + fe.Param()
```

- `switch fe.Tag()` picks the `case` that matches the name of the failed rule. Unlike `switch {` in `ErrorHandler`, each `case` here is one value, not a yes/no question.
- `field + " is required"` joins two texts: `"name"` + `" is required"` becomes `"name is required"`.
- `fe.Param()` fills in the number: `gt=0` becomes `price must be greater than 0`.

## Step 49: the message function (2/2)

```go
	case "min":
		if fe.Kind() == reflect.String { // for text, min = number of characters
			return field + " must be at least " + fe.Param() + " characters"
		}
		return field + " must be at least " + fe.Param()
	case "max":
		if fe.Kind() == reflect.String {
			return field + " must be at most " + fe.Param() + " characters"
		}
		return field + " must be at most " + fe.Param()
	}
	return field + " is not valid" // a rule that doesn't have a sentence yet
}
```

`min` and `max` mean different things, depending on the kind of data:

| Field | Rule | `fe.Kind()` | Sentence |
| --- | --- | --- | --- |
| `name` | `min=2` | `reflect.String` (text) | `name must be at least 2 characters` |
| `password` | `min=8` | `reflect.String` (text) | `password must be at least 8 characters` |
| `limit` | `min=1` | `reflect.Int` (number) | `limit must be at least 1` |

The last line is the fallback: a rule without its own `case` still gets a sentence, `... is not valid`.

## Step 49: the old test fails

The tests from step 47 still expect rule codes. Run them:

```bash
go test ./internal/server/
```

```text
--- FAIL: TestProductRoutes (0.81s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.06s)
        router_test.go:130: body = {"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}
FAIL
FAIL	toko/internal/server	1.234s
FAIL
```

We expected this failure, because we changed the API's answer on purpose. How to read it:

- `body = ...` is the body it got. It already holds sentences.
- `want ...` is the body in the test table. It still holds the old codes, `"name":"required","price":"gt=0"`.

This is what the step 47 tests are for: every change in the API's answers shows up right away. We just update the table.

## Step 49: updating the test

The old row is changed, and three new rows are added so that every rule has a case:

In `internal/server/router_test.go`: add 6 lines, change 1 line.

**Where:** function `TestProductRoutes` · line 102

**Before**

```go:del=2
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"required","price":"gt=0"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

**After**

```go:add=2-8
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
		{"limit too small", "GET", "/products?limit=0", "", "", 400,
			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

- `name too short`: `min` on text.
- `limit too small`: `min` on a number, through the query string.
- `register with invalid input`: `email`, and `min` on the password. Validation fails before the repository is used, so the `nil` in `NewAuthService` is fine.

## Step 49: run and try it

```bash
go test -v -run TestProductRoutes ./internal/server/
```

```text
--- PASS: TestProductRoutes (1.36s)
    --- PASS: TestProductRoutes/create_with_invalid_input (0.07s)
    --- PASS: TestProductRoutes/name_too_short (0.06s)
    --- PASS: TestProductRoutes/limit_too_small (0.07s)
    --- PASS: TestProductRoutes/register_with_invalid_input (0.08s)
ok  	toko/internal/server	1.368s
```

(Only the validation cases are shown. The other cases also `PASS`.) With the server running:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"","price":-5}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}` |
| `POST /products` `{"name":"S","price":18000}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}` |
| `GET /products?limit=0` | 400 | `{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}` |

Compare with step 48: `"password":"min=8"` is now `"password":"password must be at least 8 characters"`. The frontend just shows it.

## Step 49: but something is still missing

Apps for Indonesian users usually send the header `Accept-Language: id`, which means "I want Indonesian". Try it:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}} [400]
```

The answer is still in English. What's missing:

| Shortcoming | Why |
| --- | --- |
| one language only | `message` only has English sentences. A second language means writing every sentence again, plus code to pick the language |
| every rule is written by hand | the validator has more than 100 built-in rules, and we wrote 5. If a field later uses `oneof` or `url`, its sentence is just `... is not valid` |
| details are easy to miss | `min` and `max` alone already need a text-or-number check. Other rules have their own details |

In step 50 we use the validator's **official translation package**. It holds sentences for every built-in rule, in many languages.

**Now our API can** send validation error messages that people can read right away.

## Step 50: the validator's official translator

In this step you'll use the validator's official translation package, so every built-in rule has a sentence in English and Indonesian.

**What it's for:** one API for users with different languages. The app sends the user's language in a header, and the server answers in that language, with no separate endpoint.

**Problem:** in step 49, `Accept-Language: id` is still answered in English, and only 5 rules have a sentence.

| New term | Meaning |
| --- | --- |
| **translator** | a translator for one language. It holds one sentence for each rule, for example `{0} is a required field`. `{0}` is later filled with the field name |
| **locale** | a language code, for example `en` (English) and `id` (Indonesian) |
| **fallback** | the backup language, used when the requested language isn't available. Here it's English |
| `Accept-Language` | a header with the language the client wants, for example `id`, or from a browser `id-ID,id;q=0.9,en;q=0.8` |
| `fe.Translate(trans)` | a method of `FieldError`: takes the sentence for the failed rule from the translator `trans` |

## Step 50: the packages we use

| Import | What it holds |
| --- | --- |
| `github.com/go-playground/locales/en` and `.../locales/id` | the English and Indonesian language rules (numbers, plurals) |
| `ut "github.com/go-playground/universal-translator"` | a collection of translators for several languages, given the short name `ut` |
| `en_translations ".../validator/v10/translations/en"` | the validator's error sentences in English |
| `id_translations ".../validator/v10/translations/id"` | the validator's error sentences in Indonesian |

The last folders of `locales/en` and `translations/en` are both called `en`. So they don't clash, the last two lines get other names (`en_translations`, `id_translations`).

These packages were already downloaded together with Gin. After writing the imports on the next slide, run:

```bash
go mod tidy
```

These two lines move from the `// indirect` list to the main list in `go.mod`:

```text
github.com/go-playground/locales v0.14.1
github.com/go-playground/universal-translator v0.18.1
```

## Step 50: the idea

| No | What happens | The code |
| --- | --- | --- |
| 1 | when the server starts, the English and Indonesian translators are created and their sentences are registered with Gin's validator. Only once | `validation.Setup()` |
| 2 | a request comes in with the header `Accept-Language: id`. `ShouldBindJSON` fails, the handler calls `c.Error` | (same as before) |
| 3 | `ErrorHandler` reads that header and picks the Indonesian translator | `validation.Translator(uni, c.GetHeader("Accept-Language"))` |
| 4 | every `FieldError` is translated with that translator | `fe.Translate(trans)` |
| 5 | no header, or a language that isn't supported (for example `ja`): use English | (fallback) |

The code goes in a new package, `internal/validation`, because it prepares the validator for the whole app, not for one middleware.

## Step 50: the validation package (1/3)

New file `internal/validation/validation.go`. The first part of the `Setup` function:

```go
// Setup registers English and Indonesian error sentences with Gin's validator.
// Called once, before the router receives its first request.
func Setup() (*ut.UniversalTranslator, error) {
	// the validator every ShouldBind... uses
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return nil, errors.New("gin validator is not *validator.Validate")
	}

	// 1. two languages; the first argument = the backup language (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")
```

| Line | Meaning |
| --- | --- |
| `binding.Validator.Engine().(*validator.Validate)` | get the validator that every `ShouldBind...` uses. The sentences must be registered with that same validator |
| `if !ok` | Gin's validator was replaced with another one. Rare, but it's better to fail clearly |
| `ut.New(en.New(), en.New(), id.New())` | the first argument = the fallback, the rest = the supported languages. That's why `en` is written twice |
| `uni.GetTranslator("en")` | get the translator for one language |

## Step 50: the validation package (2/3)

The rest of `Setup`:

```go
	// 2. sentences for every built-in rule, per language
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return nil, err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return nil, err
	}
	return uni, nil
}
```

- `RegisterDefaultTranslations(v, transEN)` registers the English sentences for every built-in rule with the validator `v`. The next line does the same for Indonesian.
- `uni` is returned, so `ErrorHandler` can pick a language for each request.

Why call it **once, before the first request**? The `Register...` functions change the validator's contents without a lock. Called while other requests are being validated, they cause a data race like in step 4.

## Step 50: the validation package (3/3)

The second function picks the language from the header:

```go
// Translator picks the language from the Accept-Language header, for example "id-ID,id;q=0.9,en;q=0.8".
// Every language in the header is tried in order; if none is supported, the result is English.
func Translator(uni *ut.UniversalTranslator, header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // drop ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" -> "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
```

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

`FindTranslator` never returns nil. If nothing matches, the result is the fallback (English).

## Step 50: ErrorHandler uses the translator (1/2)

In `internal/middleware/errors.go`: add 3 lines, change 2 lines, remove 1 line.

**Where:** the `import` block · line 7

**Before**

```go:del=2
	"net/http"
	"reflect"
	"strings"
```

**After**

```go
	"net/http"
	"strings"
```

**Where:** the `import` block · insert after line 10

**After**

```go:add=2
	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
```

**Where:** the `import` block · insert after line 15

**After**

```go:add=2
	"toko/internal/model"
	"toko/internal/validation"
)
```

**Where:** function `ErrorHandler` · line 20

**Before**

```go:del=2
// A handler just calls c.Error(err) and returns.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
```

**After**

```go:add=2
// A handler just calls c.Error(err) and returns.
func ErrorHandler(uni *ut.UniversalTranslator) gin.HandlerFunc {
	return func(c *gin.Context) {
```

**Where:** function `ErrorHandler` · lines 37–38

**Before**

```go:del=3
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
```

**After**

```go:add=2,4
		case errors.As(last.Err, &ve):
			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // the client's language
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
			}})
```

- `ErrorHandler` now receives `uni`, the collection of translators from `Setup`.
- In the validation branch, the translator is picked from the `Accept-Language` header and given to `fieldErrors`.
- The `reflect` import is removed because the `message` function isn't used any more (next slide).

## Step 50: ErrorHandler uses the translator (2/2)

In `internal/middleware/errors.go`: change 3 lines, remove 1 line.

**Where:** function `fieldErrors` · lines 59–64

**Before**

```go:del=1-2,5-6
// fieldErrors: {"name": "name is required", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		field := strings.ToLower(fe.Field()) // "Price" -> "price"
		fields[field] = message(field, fe)
	}
```

**After**

```go:add=1-2,5
// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
	fields := gin.H{}
	for _, fe := range ve {
		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // a sentence in the language of trans
	}
```

- `fe.Translate(trans)` takes the sentence for the failed rule, in the language of `trans`, and fills in the field name and the number.
- The `message` function from step 49 (23 lines) is removed. The sentences for those five rules, and for every other built-in rule, now come from the translation package.
- The key is still `strings.ToLower(fe.Field())`, same as before.

## Step 50: wired by Wire (1/2)

`ErrorHandler` is created in `server.NewRouter`, so `NewRouter` also receives `uni`:

In `internal/server/router.go`: add 1 line, change 1 line.

**Where:** function `NewRouter` · insert after line 20

**After**

```go:add=3
	cfg *config.Config,
	logger *slog.Logger,
	uni *ut.UniversalTranslator,
	limiter *redis_rate.Limiter,
	authSvc *service.AuthService,
```

**Where:** function `NewRouter` · line 39

**Before**

```go:del=3
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(),         // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
```

**After**

```go:add=3
		middleware.RequestID(),            // 1. ID first, so every log has a request_id
		middleware.Logger(logger),         // 2. one log line per request
		middleware.ErrorHandler(uni),      // 3. c.Errors -> JSON response
		gin.CustomRecovery(handler.Panic), // 4. panic -> c.Error -> 500 through ErrorHandler
		cors.New(cors.Config{ // 5. permission for frontends on other domains
```

In `r.Use`, only the `ErrorHandler` line changes.

## Step 50: wired by Wire (2/2)

`validation.Setup` is registered as a provider in `wire.go`:

In `internal/di/wire.go`: add 1 line.

**Where:** function `InitializeApp` · insert after line 25

**After**

```go:add=3
		platform.NewRedis,
		platform.NewLimiter,
		validation.Setup,
		repository.NewGorm,
		repository.NewGormUser,
```

After `wire ./internal/di`, `wire_gen.go` calls `Setup` before the router is built. If `Setup` fails, the server doesn't start at all:

```go
	universalTranslator, err := validation.Setup()
	if err != nil {
		return nil, nil, err
	}
```

## Step 50: the tests follow

`go test` tells us right away that the tests still use the old shape:

```bash
go test ./internal/server/
```

```text
# toko/internal/server_test [toko/internal/server.test]
internal/server/router_test.go:63:3: not enough arguments in call to server.NewRouter
	have (*config.Config, *slog.Logger, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
	want (*config.Config, *slog.Logger, *ut.UniversalTranslator, *redis_rate.Limiter, *service.AuthService, *handler.ProductHandler, *handler.AuthHandler, *handler.UploadHandler, *server.Health)
FAIL	toko/internal/server [build failed]
FAIL
```

`not enough arguments` means an argument is missing. The `have` line (what was passed) and the `want` line (what is asked for) differ only in `*ut.UniversalTranslator`: `uni` isn't passed yet. In `newTestRouter`:

In `internal/server/router_test.go`: add 5 lines, change 1 line.

**Where:** the `import` block · insert after line 27

**After**

```go:add=2
	"toko/internal/service"
	"toko/internal/validation"
)
```

**Where:** function `newTestRouter` · insert after line 55

**After**

```go:add=2-5
	logger := slog.New(slog.DiscardHandler)
	uni, err := validation.Setup() // error sentences en + id, same as the app
	if err != nil {
		t.Fatal(err)
	}
	limiter := platform.NewLimiter(rdb)
```

**Where:** function `newTestRouter` · line 60

**Before**

```go:del=2
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache, uploadSvc)
	return server.NewRouter(cfg, logger, limiter, authSvc,
		handler.NewProductHandler(productSvc, uploadSvc), handler.NewAuthHandler(authSvc),
```

**After**

```go:add=2
	productSvc := service.NewProductService(repository.NewMemory(), rdb, cfg.Cache, uploadSvc)
	return server.NewRouter(cfg, logger, uni, limiter, authSvc,
		handler.NewProductHandler(productSvc, uploadSvc), handler.NewAuthHandler(authSvc),
```

`errors_test.go` gets the same addition: `validation.Setup()`, then `uni` is passed to `ErrorHandler`.

## Step 50: new sentences in the tests

The translation package's sentences differ a little from ours, for example `Name is a required field` instead of `name is required`. The old validation cases fail, so the four table rows are updated:

In `internal/server/router_test.go`: change 4 lines.

**Where:** function `TestProductRoutes` · lines 102–108

**Before**

```go:del=2,4,6,8
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name is required","price":"price must be greater than 0"},"message":"input is not valid"}}`},
		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"name must be at least 2 characters"},"message":"input is not valid"}}`},
		{"limit too small", "GET", "/products?limit=0", "", "", 400,
			`{"error":{"code":"validation_failed","fields":{"limit":"limit must be at least 1"},"message":"input is not valid"}}`},
		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

**After**

```go:add=2,4,6,8
		{"create with invalid input", "POST", "/products", `{"name":"","price":-5}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}`},
		{"name too short", "POST", "/products", `{"name":"S","price":18000}`, tok, 400,
			`{"error":{"code":"validation_failed","fields":{"name":"Name must be at least 2 characters in length"},"message":"input is not valid"}}`},
		{"limit too small", "GET", "/products?limit=0", "", "", 400,
			`{"error":{"code":"validation_failed","fields":{"limit":"Limit must be 1 or greater"},"message":"input is not valid"}}`},
		{"register with invalid input", "POST", "/auth/register", `{"email":"budi","password":"123"}`, "", 400,
			`{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`},
		{"create with broken JSON", "POST", "/products", `{bad`, tok, 400,
```

Notice the capital letters: `Name`, `Limit`, `Email`. We come back to them at the end of this step.

## Step 50: a language test (1/2)

A new test in `router_test.go`: the same body is sent with different `Accept-Language` headers.

```go
// Validation messages follow the Accept-Language header; an unsupported language falls back to English.
func TestValidationLanguage(t *testing.T) {
	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
	tests := []struct {
		lang string // the Accept-Language header value
		want string
	}{
		{"en", en},
		{"id", id},
		{"id-ID,id;q=0.9,en;q=0.8", id}, // an example header from a browser
		{"ja", en},                      // not supported: the backup language
	}
```

- `en` and `id` are the expected bodies for each language, kept in variables so they aren't written over and over.
- The third row copies a browser header. The fourth row uses a language that isn't supported, so the result must be English.

## Step 50: a language test (2/2)

```go
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			r := newTestRouter(t)
			body := strings.NewReader(`{"email":"budi","password":"123"}`)
			req := httptest.NewRequest(http.MethodPost, "/auth/register", body)
			req.Header.Set("Content-Type", "application/json")
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if w.Code != http.StatusBadRequest {
				t.Errorf("status = %d, want 400", w.Code)
			}
			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
		})
	}
}
```

| Line | Meaning |
| --- | --- |
| `t.Run(tt.lang, ...)` | the sub-test's name is the header value, so a failing case shows its language right away |
| `req.Header.Set("Accept-Language", tt.lang)` | the only thing that differs between cases: the language header |
| the rest | the same as the table test in step 47 |

## Step 50: run and try it

```bash
go test -v ./internal/server/
```

```text
--- PASS: TestValidationLanguage (0.23s)
    --- PASS: TestValidationLanguage/en (0.06s)
    --- PASS: TestValidationLanguage/id (0.06s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	1.654s
```

(The other tests were removed to fit. Everything passed.) With the server running, the body `{"email":"budi","password":"123"}` to `POST /auth/register`, all 400:

| `Accept-Language` | `fields` |
| --- | --- |
| not sent | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |
| `id` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `id-ID,id;q=0.9,en;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `fr-FR,id;q=0.8` | `{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"}` |
| `ja` | `{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"}` |

`GET /products?limit=0` with `Accept-Language: id` answers `{"limit":"Limit harus 1 atau lebih besar"}`. The `code` and `message` outside `fields` stay in English: only the per-field messages are translated, since those are the ones shown to the user.

## Step 50: compared with step 49

| | Step 49 (our own `message`) | Step 50 (translation package) |
| --- | --- | --- |
| Languages | English only | English and Indonesian, picked per request |
| Rules with a sentence | 5, written by hand | every built-in rule (more than 100) |
| `min` on text and numbers | checked by us with `fe.Kind()` | handled by the package: `... 8 characters in length` and `... must be 1 or greater` |
| Code we write | the `message` function, 23 lines | `Setup` and `Translator`, without a single sentence |

Is the step 49 approach useless now? No. The idea is still used, just somewhere else:

- **Our own rules** (`RegisterValidation`) aren't known to the translation package. Their sentences are registered with the translator ourselves, with `RegisterTranslation`. The same way replaces a built-in sentence that doesn't fit.
- **A small API with one language** and only a few rules is fine with a `switch` like step 49.

The full explanation, including `RegisterTranslation`, is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

## Step 50: but something is still missing

Look at the Indonesian answer again, then two requests with two-word field names:

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/register -H 'Accept-Language: id' \
  -H 'Content-Type: application/json' -d '{"email":"budi","password":"123"}'
curl -s -w ' [%{http_code}]\n' '127.0.0.1:8080/products?after_id=-1'
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/auth/refresh \
  -H 'Content-Type: application/json' -d '{}'
```

```text
{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}} [400]
{"error":{"code":"validation_failed","fields":{"afterid":"AfterID must be 0 or greater"},"message":"input is not valid"}} [400]
{"error":{"code":"validation_failed","fields":{"refreshtoken":"RefreshToken is a required field"},"message":"input is not valid"}} [400]
```

- `panjang minimal Password adalah 8 karakter` ("the minimum length of Password is 8 characters"): the Go name `Password` (capital P) shows up in the middle of the sentence, even though the client sent `password`.
- The cause: `{0}` in a translated sentence is filled with `fe.Field()`, and the validator only knows the Go field name.
- The key comes from a `strings.ToLower` guess. That guess only works for one-word names. The client sends `after_id` and `refresh_token`, but the keys become `afterid` and `refreshtoken`. The frontend can't match them to the right input.

In step 51, the validator is told the names the client uses: the names from the `json` and `form` tags.

**Now our API can** answer validation errors in English or Indonesian, following the `Accept-Language` header.

## Step 51: field names from the json tag

In this step you'll make the validator use the field names the client knows (`password`, `after_id`), not the Go names (`Password`, `AfterID`).

**What it's for:** the key in `fields` and the name inside the sentence always match the name in the JSON or query string, including two-word names like `after_id`. The frontend can put each message right under the correct input.

**Problem:** in step 50 the sentences use Go names (`panjang minimal Password ...`), and the keys come from a `strings.ToLower` guess (`afterid`, `refreshtoken`).

| New term | Meaning |
| --- | --- |
| `RegisterTagNameFunc(fn)` | tells the validator how to find the "name" of a field. `fn` is called once for each struct field |
| `reflect.StructField` | the description of one struct field: its Go name, its type, and its tags |
| `f.Tag.Get("json")` | the content of that field's `json` tag, for example `"name"` or `"limit,default=10"` |

Once that function is set, `fe.Field()` holds the name from the tag, and `{0}` in every translated sentence uses it too.

## Step 51: the idea

| Go field | Tag | `fe.Field()` in step 50 | `fe.Field()` in step 51 |
| --- | --- | --- | --- |
| `Password` | `json:"password"` | `Password` | `password` |
| `Limit` | `form:"limit,default=10"` | `Limit` | `limit` |
| `AfterID` | `form:"after_id"` | `AfterID` | `after_id` |
| `RefreshToken` | `json:"refresh_token"` | `RefreshToken` | `refresh_token` |

1. `Setup` sets the `fieldName` function on the validator, before the first request.
2. The first time a struct is validated, the validator calls `fieldName` for each field and stores the result.
3. `fe.Field()` holds that name, so `fieldErrors` no longer needs `strings.ToLower`.

The order matters: the validator stores (caches) field names per struct. If `RegisterTagNameFunc` is called after a struct has been validated, that struct keeps using the Go names. That's why the function is set in `Setup`, which Wire calls before the router is built.

## Step 51: the fieldName function (1/2)

In `Setup`, one new line goes first, before the translated sentences:

In `internal/validation/validation.go`: add 4 lines.

**Where:** the `import` block · insert after line 4

**After**

```go:add=3
import (
	"errors"
	"reflect"
	"strings"
```

**Where:** function `Setup` · insert after line 24

**After**

```go:add=3-5
	}

	// 0. field names come from the json/form tag, not the Go name
	v.RegisterTagNameFunc(fieldName)

	// 1. two languages; the first argument = the backup language (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
```

- It's numbered `0.` because it must run before the existing steps 1 and 2.
- The `reflect` import is needed for the `reflect.StructField` type on the next slide.

## Step 51: the fieldName function (2/2)

The `fieldName` function is added below `Setup`:

In `internal/validation/validation.go`: add 15 lines.

**Where:** function `Setup` and function `fieldName` · insert after line 37

**After**

```go:add=3-17
	}
	return uni, nil
}

// fieldName: the name the client knows. The json tag first (body), then form (query string).
// Example: `json:"name"` -> "name", `form:"limit,default=10"` -> "limit".
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0] // drop ",default=10"
		if name == "-" {
			return "" // json:"-": use the Go name
		}
		if name != "" {
			return name
		}
	}
	return "" // no tag: use the Go name
}
```

## Step 51: reading fieldName

| Line | Meaning |
| --- | --- |
| `for _, key := range []string{"json", "form"}` | try the `json` tag first (JSON body), then `form` (query string) |
| `strings.SplitN(f.Tag.Get(key), ",", 2)[0]` | take the part before the comma: `"limit,default=10"` becomes `"limit"` |
| `if name == "-"` then `return ""` | `json:"-"` means the field is never sent. An empty string makes the validator use the Go name |
| `if name != ""` then `return name` | a tag was found: use its name |
| `return ""` on the last line | a field without a tag: use the Go name |

Examples from our project:

| Struct | Go field | Tag | `fieldName` result |
| --- | --- | --- | --- |
| `ProductInput` | `Price` | `json:"price"` | `price` |
| `ListQuery` | `AfterID` | `form:"after_id"` | `after_id` |
| `RefreshInput` | `RefreshToken` | `json:"refresh_token"` | `refresh_token` |
| `User` | `PasswordHash` | `json:"-"` | `""`, so the Go name `PasswordHash` |

## Step 51: fieldErrors without guessing

In `internal/middleware/errors.go`: change 2 lines, remove 1 line.

**Where:** the `import` block · line 7

**Before**

```go:del=2
	"net/http"
	"strings"
```

**After**

```go
	"net/http"
```

**Where:** function `fieldErrors` · line 61

**Before**

```go:del=1
// fieldErrors: {"name": "Name is a required field", "price": "Price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
```

**After**

```go:add=1
// fieldErrors: {"name": "name is a required field", "price": "price must be greater than 0"}
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) gin.H {
```

**Where:** function `fieldErrors` · line 65

**Before**

```go:del=2
	for _, fe := range ve {
		fields[strings.ToLower(fe.Field())] = fe.Translate(trans) // a sentence in the language of trans
	}
```

**After**

```go:add=2
	for _, fe := range ve {
		fields[fe.Field()] = fe.Translate(trans) // Field() is already the name from the json/form tag
	}
```

- `fe.Field()` already holds `password`, so `strings.ToLower` is removed, and so is the `strings` import.
- The example in the comment changes too: `name is a required field`, in lower case.

## Step 51: the tests are updated

The step 50 tests fail again, this time only because of capital letters:

```text
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.06s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"Name is a required field","price":"Price must be greater than 0"},"message":"input is not valid"}}
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}
```

(Six more cases that fail the same way, and the summary lines, were removed to fit.) In `router_test.go`, four table rows and the two bodies in `TestValidationLanguage` are changed to lower case. For example, those two bodies:

In `internal/server/router_test.go`: change 2 lines.

**Where:** function `TestValidationLanguage` · lines 235–236

**Before**

```go:del=1-2
	en := `{"error":{"code":"validation_failed","fields":{"email":"Email must be a valid email address","password":"Password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"Email harus berupa alamat email yang valid","password":"panjang minimal Password adalah 8 karakter"},"message":"input is not valid"}}`
```

**After**

```go:add=1-2
	en := `{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`
	id := `{"error":{"code":"validation_failed","fields":{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"},"message":"input is not valid"}}`
```

## Step 51: a test for fieldName

`fieldName` is also tested directly with a sample struct. New file `internal/validation/validation_test.go`:

```go
// fieldName must pick the name from the tag, including two-word names like min_price.
func TestFieldName(t *testing.T) {
	type sample struct {
		Name     string `json:"name"`
		Limit    int    `form:"limit,default=10"`
		MinPrice int64  `json:"min_price"` // strings.ToLower would give "minprice"
		Secret   string `json:"-"`
		Note     string // no tag
	}
	want := []string{"name", "limit", "min_price", "", ""}
	typ := reflect.TypeOf(sample{})
	for i, w := range want {
		f := typ.Field(i)
		if got := fieldName(f); got != w {
			t.Errorf("%s: got %q, want %q", f.Name, got, w)
		}
	}
}
```

- `sample` exists only in this test. The `MinPrice` field stands for a two-word field, just like `after_id` and `refresh_token` in the project.
- `reflect.TypeOf(sample{}).Field(i)` takes the `i`-th field, exactly what the validator gives to `fieldName`.
- This file uses `package validation` (not `validation_test`), so it can call `fieldName`, whose first letter is lower case.

## Step 51: run and try it

```bash
go test -v ./...
```

```text
--- PASS: TestValidationLanguage (0.23s)
    --- PASS: TestValidationLanguage/en (0.05s)
    --- PASS: TestValidationLanguage/id (0.05s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	1.603s
--- PASS: TestFieldName (0.00s)
PASS
ok  	toko/internal/validation	0.005s
```

(The other tests and the other `PASS` lines were removed to fit. Everything passed.) With the server running, all 400:

| Request | `Accept-Language` | `fields` |
| --- | --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `en` | `{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"}` |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `id` | `{"email":"email harus berupa alamat email yang valid","password":"panjang minimal password adalah 8 karakter"}` |
| `GET /products?after_id=-1` | - | `{"after_id":"after_id must be 0 or greater"}` |
| `POST /auth/refresh` `{}` | - | `{"refresh_token":"refresh_token is a required field"}` |
| `GET /products?limit=0` | `id` | `{"limit":"limit harus 1 atau lebih besar"}` |

Now the key and the name inside the sentence always match what the client sent: `password`, `after_id`, `refresh_token`.

## Step 51: the journey of one error message

The `password` field from the body `{"email":"budi","password":"123"}`, step by step:

| Step | `fields.password` | What changed |
| --- | --- | --- |
| 48 | `min=8` | a rule code |
| 49 | `password must be at least 8 characters` | our own sentence, English only |
| 50 | `panjang minimal Password adalah 8 karakter` (`id`) | the translation package, two languages, but the Go name |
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

Not covered here: our own rules and aliases (`RegisterAlias`) need their own translated sentences through `RegisterTranslation`. How to do that is in [Golang Gin Validation: Error Messages & Translation](#gin-validation--terjemahan).

## Step 51: but something is still missing

**First shortcoming: nested input.** Our project doesn't have any yet, but an online shop usually has orders with many items. As an experiment, we wrote a temporary test with an order struct: the `items` field holds a list of items, each with a `product_id` (required) and a `qty` (at least 1). The body we send has **three** mistakes: the first item's `qty` is 0, the third item has no `product_id`, and the third item's `qty` is -1:

```text
{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}
```

The answer with the step 51 code:

```text
{"error":{"code":"validation_failed","fields":{"product_id":"product_id is a required field","qty":"qty must be 1 or greater"},"message":"input is not valid"}}
```

Only **two** keys. `fields` is a map, so the two `qty` mistakes overwrite each other. The item number is lost too: the frontend can't tell which item is wrong.

**Second shortcoming: the sentence changes with the language.** The same `password` field:

| `Accept-Language` | `fields.password` |
| --- | --- |
| `en` | `password must be at least 8 characters in length` |
| `id` | `panjang minimal password adalah 8 karakter` |

An app that wants to know **which rule** failed (for example to mark an input as "too short, at least 8") has to read a sentence, and that sentence is different in every language.

In step 52, every mistake becomes one object: the full field path, the rule's name, the rule's value, and the sentence.

**Now our API can** answer validation errors with sentences in the client's language, using the same field names as the JSON.

## Step 52: every field mistake becomes an object

In this step you'll change `fields` from a map `{"password": "sentence"}` into a list of objects. Each object holds the full field path, the name of the failed rule, the rule's value, and the sentence.

**What it's for:** a client program can read `rule` and `param` (the same in every language) without reading a sentence. People still read `message`. Nested input like `items[2].qty` no longer overwrites itself either.

**Problem:** in step 51, three mistakes in an order became two keys (the `qty` ones overwrite each other, the item number is lost), and the only description of the rule is a sentence that changes with the language.

| New term | Meaning |
| --- | --- |
| `fe.Namespace()` | the full path of the failed field, starting with the struct name, for example `AuthInput.password` or `orderInput.items[2].qty` |
| `strings.Cut(s, ".")` | cut `s` at the first dot. It returns the part before, the part after, and `true` if a dot was found |
| a JSON array (`[...]`) | an ordered list. Unlike an object `{...}`, its items may have the same field name |
| `omitempty` | a JSON tag: an empty field is left out |

## Step 52: the idea

The register body `{"email":"budi","password":"123"}`, the `password` field:

| | Step 51 | Step 52 |
| --- | --- | --- |
| Shape of `fields` | an object: `{"password":"..."}` | a list: `[{"field":"password",...}]` |
| Field | the object's key | `"field":"password"` |
| Rule | not there | `"rule":"min"`, `"param":"8"` |
| Sentence | the key's value | `"message":"panjang minimal password adalah 8 karakter"` |

For an order with three mistakes, `field` holds the full path: `items[0].qty`, `items[2].product_id`, `items[2].qty`. Three mistakes, three objects.

The frontend now has two choices: show `message` as it is, or build its own sentence from `rule` and `param`.

## Step 52: the fieldError struct

In `internal/middleware/errors.go`, one mistake now has its own struct:

```go
// fieldError: one mistake for one field.
type fieldError struct {
	Field   string `json:"field"`           // full path, e.g. "items[1].qty"
	Rule    string `json:"rule"`            // the rule that failed, e.g. "min" (the same in every language)
	Param   string `json:"param,omitempty"` // the rule's value, e.g. "8"
	Message string `json:"message"`         // a sentence for humans, in the client's language
}
```

- The `json` tags decide the key names in the JSON: `field`, `rule`, `param`, `message`.
- `param,omitempty`: rules without a value, for example `required` and `email`, don't send `"param":""`.
- The struct's name starts with a lower-case letter, because it's only used in this package.

## Step 52: fieldErrors fills the list

```go
// fieldErrors: [{"field":"password","rule":"min","param":"8","message":"..."}, ...]
func fieldErrors(ve validator.ValidationErrors, trans ut.Translator) []fieldError {
	fields := make([]fieldError, 0, len(ve))
	for _, fe := range ve {
		fields = append(fields, fieldError{
			Field:   fieldPath(fe),
			Rule:    fe.Tag(),
			Param:   fe.Param(),
			Message: fe.Translate(trans),
		})
	}
	return fields
}
```

| Line | Meaning |
| --- | --- |
| `[]fieldError` | the result is a slice, no longer `gin.H`. In JSON it becomes an array |
| `make([]fieldError, 0, len(ve))` | an empty slice with room for `len(ve)` mistakes. If it stays empty, the JSON is `[]`, not `null` |
| `fe.Tag()`, `fe.Param()` | the rule's name and value, from step 49 |
| `fe.Translate(trans)` | the sentence in the client's language, from step 50 |

The objects come in the same order as the validator's mistakes, which is the order of the fields in the struct.

## Step 52: the fieldPath function

```go
// fieldPath: "orderInput.items[1].qty" -> "items[1].qty" (drop the struct name in front).
func fieldPath(fe validator.FieldError) string {
	_, path, ok := strings.Cut(fe.Namespace(), ".")
	if !ok {
		return fe.Field()
	}
	return path
}
```

`fe.Namespace()` always starts with the Go struct name, which the client doesn't know. `strings.Cut` drops that part:

| `fe.Namespace()` | `fieldPath` result |
| --- | --- |
| `AuthInput.password` | `password` |
| `ListQuery.after_id` | `after_id` |
| `orderInput.items[2].qty` | `items[2].qty` |

The names in the path use the names from the tags (step 51), including the `items` part. If there's no dot at all, `fe.Field()` is the fallback. In the imports, `"strings"` comes back for `strings.Cut`.

## Step 52: the old tests fail

The shape of the answer changed, so the test table fails right away:

```text
--- FAIL: TestProductRoutes (0.98s)
    --- FAIL: TestProductRoutes/create_with_invalid_input (0.05s)
        router_test.go:141: body = {"error":{"code":"validation_failed","fields":[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}],"message":"input is not valid"}}
            want   {"error":{"code":"validation_failed","fields":{"name":"name is a required field","price":"price must be greater than 0"},"message":"input is not valid"}}
```

(The other validation cases fail the same way and were removed to fit.) The four table rows and the two bodies in `TestValidationLanguage` are changed to the new shape. For example, the register row:

In `internal/server/router_test.go`: change 1 line.

**Where:** function `TestProductRoutes` · line 113

**Before**

```go:del=1
			`{"error":{"code":"validation_failed","fields":{"email":"email must be a valid email address","password":"password must be at least 8 characters in length"},"message":"input is not valid"}}`},
```

**After**

```go:add=1
			`{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}],"message":"input is not valid"}}`},
```

`email` has no `param`, because the `email` rule has no value. `password` has `"param":"8"`.

## Step 52: testing nested input (1/3)

The project has no orders yet, so the full path is tested with sample structs in `internal/middleware/errors_test.go`:

```go
// An example of nested input: an order with many items.
type orderItem struct {
	ProductID int `json:"product_id" binding:"required"`
	Qty       int `json:"qty" binding:"min=1"`
}

type orderInput struct {
	Items []orderItem `json:"items" binding:"required,dive"` // dive: check every item too
}
```

- `orderItem`: one item. `product_id` is required, `qty` is at least 1.
- `orderInput`: a list of items. `required` means the list must be there. `dive` means the validator also goes into **every** item and checks the rules inside it. Without `dive`, the items in the list aren't checked at all.

## Step 52: testing nested input (2/3)

A small router with one route, then a body with the same three mistakes as the experiment in step 51:

```go
// Two items wrong in the same field both still show, each with its item number.
func TestNestedFieldPath(t *testing.T) {
	gin.SetMode(gin.TestMode)
	uni, err := validation.Setup()
	if err != nil {
		t.Fatal(err)
	}
	r := gin.New()
	r.Use(middleware.ErrorHandler(uni))
	r.POST("/orders", func(c *gin.Context) {
		var in orderInput
		if err := c.ShouldBindJSON(&in); err != nil {
			c.Error(err)
		}
	})

	body := `{"items":[{"product_id":1,"qty":0},{"product_id":2,"qty":3},{"qty":-1}]}`
	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest("POST", "/orders", strings.NewReader(body)))
```

- The `/orders` route exists only in this test. It does what our handlers do: `ShouldBindJSON`, then `c.Error(err)` if it fails.
- `ErrorHandler(uni)` is the real middleware, so what's tested is the real `fieldErrors` and `fieldPath` code.

## Step 52: testing nested input (3/3)

```go
	want := `{"error":{"code":"validation_failed","fields":[` +
		`{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},` +
		`{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},` +
		`{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}` +
		`],"message":"input is not valid"}}`
	if got := w.Body.String(); got != want {
		t.Errorf("body = %s\nwant   %s", got, want)
	}
}
```

- The expected body is written line by line with `+`, so its three objects are easy to read.
- Three mistakes become three objects, and each object carries its item number: `items[0]`, `items[2]`, `items[2]`.

## Step 52: run and try it

```bash
go test -v -run TestNestedFieldPath ./internal/middleware/
go test ./...
```

```text
--- PASS: TestNestedFieldPath (0.00s)
PASS
ok  	toko/internal/middleware	0.007s
ok  	toko/internal/middleware	0.008s
ok  	toko/internal/server	1.684s
ok  	toko/internal/service	0.883s
ok  	toko/internal/validation	0.005s
```

With the server running, all 400:

| Request | `fields` |
| --- | --- |
| `POST /auth/register` `{"email":"budi","password":"123"}` | `[{"field":"email","rule":"email","message":"email must be a valid email address"},{"field":"password","rule":"min","param":"8","message":"password must be at least 8 characters in length"}]` |
| `POST /products` `{"name":"","price":-5}` (admin) | `[{"field":"name","rule":"required","message":"name is a required field"},{"field":"price","rule":"gt","param":"0","message":"price must be greater than 0"}]` |
| `GET /products?after_id=-1` | `[{"field":"after_id","rule":"min","param":"0","message":"after_id must be 0 or greater"}]` |
| `POST /auth/refresh` `{}` | `[{"field":"refresh_token","rule":"required","message":"refresh_token is a required field"}]` |

The same register with `Accept-Language: id`, tidied with `python3 -m json.tool`:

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

Compare with the `en` answer in the table: `field`, `rule`, and `param` are exactly the same. Only `message` follows the language.

## Step 52: when something breaks

As an experiment, we changed `fieldPath` for a moment so it goes back to the short name (`return fe.Field()`):

```text
--- FAIL: TestNestedFieldPath (0.00s)
    errors_test.go:104: body = {"error":{"code":"validation_failed","fields":[{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"product_id","rule":"required","message":"product_id is a required field"},{"field":"qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
        want   {"error":{"code":"validation_failed","fields":[{"field":"items[0].qty","rule":"min","param":"1","message":"qty must be 1 or greater"},{"field":"items[2].product_id","rule":"required","message":"product_id is a required field"},{"field":"items[2].qty","rule":"min","param":"1","message":"qty must be 1 or greater"}],"message":"input is not valid"}}
FAIL
FAIL	toko/internal/middleware	0.009s
FAIL
```

Thanks to the list, all three mistakes are still there. But two of them are both called `qty`, and the item numbers are gone. The test catches it right away.

## Step 52: but something is still missing

The per-field messages follow the client's language now. What about the other messages? Five requests with `Accept-Language: id`:

```bash
L='Accept-Language: id'
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -d '{"email":"budi","password":"123"}' 127.0.0.1:8080/auth/register
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -d '{"email":"budi@example.com","password":"salahsalah"}' 127.0.0.1:8080/auth/login
curl -s -w ' [%{http_code}]\n' -H "$L" 127.0.0.1:8080/products/999
curl -s -w ' [%{http_code}]\n' -H "$L" -H 'Content-Type: application/json' \
  -X POST -d '{"name":"Susu","price":18000}' 127.0.0.1:8080/products
curl -s -w ' [%{http_code}]\n' -H "$L" 127.0.0.1:8080/nope
```

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}} [400]
{"error":{"code":"invalid_login","message":"wrong email or password"}} [401]
{"error":{"code":"not_found","message":"product not found"}} [404]
{"error":{"code":"unauthorized","message":"login required"}} [401]
{"error":{"code":"route_not_found","message":"route not found"}} [404]
```

- In the first line, `fields` is in Indonesian, but the `message` next to it is `input is not valid`. One answer, two languages.
- Every other message (`wrong email or password`, `product not found`, ...) stays in English. Yet these are the messages users see most often.

The response headers of `GET /products/999` (without `Date`, `X-Request-Id`, and the rate limit headers):

```text
HTTP/1.1 404 Not Found
Content-Type: application/json; charset=utf-8
X-Cache: HIT
Content-Length: 60
```

No header tells the client which language this answer is in.

In step 53, **every** error message follows the client's language, and the response states its language in the `Content-Language` header.

**Now our API can** send validation mistakes that programs (`rule`, `param`) and people (`message`) can read, with the full path for nested input.

## Step 53: every error message follows the client's language

In this step you'll answer **every** error message (not just validation messages) in the client's language, then state that language in the `Content-Language` header.

**What it's for:** a user of the Indonesian app reads `email atau password salah`, not `wrong email or password`. One answer uses one language only, and the client knows which one.

**Problem:** in step 52, with `Accept-Language: id`, only `fields` was in Indonesian. The `message` next to it, and every other message (`product not found`, `login required`, ...), stayed in English. The response didn't state its language either.

| New term | Meaning |
| --- | --- |
| `Content-Language` | a response header: the language of this answer's content, for example `id` |
| `Vary: Accept-Language` | a response header for caches along the way (proxies, CDNs): "answers for this URL differ, depending on the `Accept-Language` header". Without it, a cache could send an Indonesian answer to a client that asked for English |
| `trans.Add(key, text, false)` | registers one sentence with a translator. `false` means don't overwrite a sentence that is already there |
| `trans.T(key, params...)` | takes the sentence for `key`, then fills `{0}`, `{1}` with `params`. It fails if `key` isn't registered |

## Step 53: the idea

The English sentences already in the code (`"product not found"`) stay where they are. Each sentence also becomes the **key** for looking up its translation.

| No | What happens | The code |
| --- | --- | --- |
| 1 | when the server starts, the Indonesian translation table is registered with the `id` translator | `transID.Add(en, id, false)` in `Setup` |
| 2 | a handler or service makes an error as usual, with an English sentence | `apperror.New(..., "wrong email or password", nil)` |
| 3 | `ErrorHandler` picks the translator from `Accept-Language`, **once** for every kind of error | `validation.Translator(...)` |
| 4 | the sentence is translated before it's sent. If there's no translation, the English sentence is used | `validation.Message(trans, message)` |
| 5 | the response gets the `Content-Language` and `Vary` headers | `c.Header(...)` |

English needs no table: the sentences in the code are already English.

## Step 53: sentences with placeholders

Some messages have a part that changes, for example a file name: `virus.png: only PNG and JPEG images are allowed`. A sentence like that can't be a table key, because the file name is always different. So the changing part is replaced with `{0}`, and its value is kept separately in a new field, `Params`:

```go
// AppError: an error that already knows its answer for the client.
// Made in a handler or service when a special status is needed, e.g. 400 or 409.
type AppError struct {
	Status  int      // HTTP status, e.g. 400
	Code    string   // for client programs to read, e.g. "bad_request"
	Message string   // for humans to read, in English
	Params  []string // values for {0}, {1} in Message, e.g. a file name
	Err     error    // the original cause (may be nil), only for the log
}
```

- `Message` is now a **template**: an English sentence with empty slots `{0}`, `{1}`.
- `Params` holds the values, in order: `Params[0]` for `{0}`, `Params[1]` for `{1}`.
- The other lines in the struct only shifted their spacing, tidied by `gofmt`.

## Step 53: uploads use Params

Three messages in `internal/service/upload.go` that used to be built with `fmt.Sprintf`:

In `internal/service/upload.go`: add 3 lines, change 6 lines.

**Where:** method `UploadService.Save` · lines 42–43

**Before**

```go:del=2-3
	if len(files) > s.cfg.MaxFiles {
		msg := fmt.Sprintf("at most %d files per request", s.cfg.MaxFiles)
		return nil, apperror.New(http.StatusBadRequest, "too_many_files", msg, nil)
	}
```

**After**

```go:add=2-4
	if len(files) > s.cfg.MaxFiles {
		err := apperror.New(http.StatusBadRequest, "too_many_files", "at most {0} files per request", nil)
		err.Params = []string{strconv.Itoa(s.cfg.MaxFiles)}
		return nil, err
	}
```

**Where:** method `UploadService.check` · lines 75–76

**Before**

```go:del=2-3
	if f.Size > s.cfg.MaxFileSize {
		msg := fmt.Sprintf("%s: each file must be at most %d bytes", f.Filename, s.cfg.MaxFileSize)
		return "", apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", msg, nil)
	}
```

**After**

```go:add=2-4
	if f.Size > s.cfg.MaxFileSize {
		err := apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "{0}: each file must be at most {1} bytes", nil)
		err.Params = []string{f.Filename, strconv.FormatInt(s.cfg.MaxFileSize, 10)}
		return "", err
	}
```

**Where:** method `UploadService.check` · lines 88–89

**Before**

```go:del=2-3
	if !ok {
		msg := f.Filename + ": only PNG and JPEG images are allowed"
		return "", apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", msg, nil)
	}
```

**After**

```go:add=2-4
	if !ok {
		err := apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "{0}: only PNG and JPEG images are allowed", nil)
		err.Params = []string{f.Filename}
		return "", err
	}
```

- `"{0}: each file must be at most {1} bytes"` with `Params` `[file name, limit]`.
- `strconv.Itoa` and `strconv.FormatInt` turn numbers into text, because `Params` holds text.
- The `fmt` import isn't used any more and is removed. The `strconv` import is added.

## Step 53: the translation table (1/2)

A new file, `internal/validation/messages.go`. The keys are the English sentences from the code, the values are the Indonesian translations:

```go
// indonesian: translations of our own error messages.
// The key is the English sentence written in the code; {0}, {1} = values, e.g. a file name.
var indonesian = map[string]string{
	// ErrorHandler
	"input is not valid":              "input tidak valid",
	"invalid request":                 "request tidak valid",
	"product not found":               "produk tidak ditemukan",
	"server took too long to respond": "server terlalu lama menjawab",
	"something went wrong":            "terjadi kesalahan di server",

	// handler
	"id must be a number":              "id harus berupa angka",
	"route not found":                  "alamat tidak ditemukan",
	"method not allowed":               "method tidak diizinkan",
	"request body is too large":        "isi request terlalu besar",
	"body must be multipart/form-data": "isi request harus multipart/form-data",

	// middleware
	"login required":           "harus login dulu",
	"invalid or expired token": "token tidak valid atau sudah kedaluwarsa",
	"admin only":               "khusus admin",
	"too many requests":        "terlalu banyak request, coba lagi nanti",
```

The sentences are grouped by where they come from, so they're easy to find when a new message is added.

## Step 53: the translation table (2/2)

```go
	// service
	"wrong email or password":                   "email atau password salah",
	"email already registered":                  "email sudah terdaftar",
	"invalid or expired refresh token":          "refresh token tidak valid atau sudah kedaluwarsa",
	"too many login attempts, try again later":  "terlalu banyak percobaan login, coba lagi nanti",
	"send at least one image file":              "kirim minimal satu file gambar",
	"at most {0} files per request":             "maksimal {0} file per request",
	"{0}: each file must be at most {1} bytes":  "{0}: ukuran setiap file maksimal {1} byte",
	"{0}: only PNG and JPEG images are allowed": "{0}: hanya gambar PNG dan JPEG yang boleh",
}
```

- The last three lines have placeholders. `{0}` and `{1}` may sit anywhere in the translated sentence.
- This file lives in the `validation` package, because its translator is the same one the validation messages have used since step 50.

## Step 53: the Message function

```go
// Message translates one error message into the language of trans.
// If there is no translation (for example English), the original sentence is used.
func Message(trans ut.Translator, text string, params ...string) string {
	if s, err := trans.T(text, params...); err == nil {
		return s
	}
	for i, p := range params {
		text = strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p) // {0} -> the first value
	}
	return text
}
```

| Line | Meaning |
| --- | --- |
| `trans.T(text, params...)` | look up the sentence for `text` in the translator, then fill `{0}`, `{1}`. For `id`, the sentence comes from the table |
| `err == nil` | there is a translation: use it right away |
| `for i, p := range params` | no translation (English, or a sentence someone forgot to add to the table): fill `{0}`, `{1}` in the original sentence ourselves |
| `strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p)` | `i` = 0 gives `"{0}"`, which is replaced by the first value |

So `Message` never returns an empty sentence. At worst, the result is the English sentence.

## Step 53: the table is registered in Setup

In `internal/validation/validation.go`: add 7 lines.

**Where:** function `Setup` · insert after line 40

**After**

```go:add=3-9
		return nil, err
	}

	// 3. our own error messages (see messages.go); English needs no table
	for en, id := range indonesian {
		if err := transID.Add(en, id, false); err != nil {
			return nil, err
		}
	}
	return uni, nil
}
```

- Step 3 in `Setup`: every pair in the table is registered with the `id` translator.
- If `Add` fails (for example its key clashes with a sentence that is already registered), `Setup` fails and the server doesn't start. Better to find out at start-up than when a user sees the wrong message.

## Step 53: ErrorHandler (1/2)

The translator is now picked **at the start**, for every branch of the `switch`:

In `internal/middleware/errors.go`: add 5 lines, change 1 line.

**Where:** function `ErrorHandler` · line 30

**Before**

```go:del=1
		// 3. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
```

**After**

```go:add=1-6
		// 3. the client's language from Accept-Language, used for ALL messages
		trans := validation.Translator(uni, c.GetHeader("Accept-Language"))
		c.Header("Content-Language", trans.Locale())     // "en" or "id"
		c.Writer.Header().Add("Vary", "Accept-Language") // the response body differs per language

		// 4. pick the answer from the last error; the first match wins
		last := c.Errors.Last()
```

- `trans.Locale()` is the language code of the chosen translator: `"id"`, or `"en"` for any other language.
- `c.Header("Content-Language", ...)` tells the client the language of this answer.
- `Vary` is written with `Header().Add`, not `c.Header`. `c.Header` **replaces** the old value, but the CORS middleware (step 27) may already have written `Vary: Origin`. `Add` adds a new line without removing the old one.

## Step 53: ErrorHandler (2/2)

In `internal/middleware/errors.go`: add 3 lines, change 10 lines, remove 1 line.

**Where:** function `ErrorHandler` · lines 36–51

**Before**

```go:del=2,4,6,9,11,13,15,17
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
		case errors.As(last.Err, &ve):
			trans := validation.Translator(uni, c.GetHeader("Accept-Language")) // the client's language
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 4. any other error: details only go to the log, the client gets a general message
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id is included automatically
			writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
		}
```

**After**

```go:add=2,5-7,10,12,14,16,18
		case errors.As(last.Err, &appErr):
			writeError(c, trans, appErr.Status, appErr.Code, appErr.Message, appErr.Params...)
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code":    "validation_failed",
				"message": validation.Message(trans, "input is not valid"),
				"fields":  fieldErrors(ve, trans),
			}})
		case last.IsType(gin.ErrorTypeBind): // broken JSON, wrong type, etc.
			writeError(c, trans, http.StatusBadRequest, "bad_request", "invalid request")
		case errors.Is(last.Err, model.ErrNotFound):
			writeError(c, trans, http.StatusNotFound, "not_found", "product not found")
		case errors.Is(last.Err, context.DeadlineExceeded): // the Timeout time limit ran out
			writeError(c, trans, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
		default:
			// 5. any other error: details go only to the log, the client gets a general message
			logging.From(c.Request.Context()).Error("request failed", "error", last.Err) // request_id is included automatically
			writeError(c, trans, http.StatusInternalServerError, "internal", "something went wrong")
		}
```

**Where:** function `writeError` · lines 56–58

**Before**

```go:del=1-3
// writeError: every error has the same shape {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}
```

**After**

```go:add=1-4
// writeError: every error has the same shape {"error": {"code", "message"}}.
// message is written in English, then translated into the client's language.
func writeError(c *gin.Context, trans ut.Translator, status int, code, message string, params ...string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": validation.Message(trans, message, params...)}})
}
```

- Every `writeError` now receives `trans`. For an `AppError`, its `Params` are passed along too (`appErr.Params...`).
- `input is not valid` also goes through `validation.Message`, so one validation answer uses one language.
- `writeError` translates `message` before writing the JSON. Its comment is updated too: the sentence is written in English, then translated into the client's language.

## Step 53: the old test fails

The language test from step 50 catches the change right away:

```text
--- FAIL: TestValidationLanguage (0.22s)
    --- FAIL: TestValidationLanguage/id (0.05s)
        router_test.go:260: body = {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}}
            want   {"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input is not valid"}}
```

(The `id-ID,...` case that fails the same way was removed to fit.) The expected `id` body is changed to `"message":"input tidak valid"`. The test now also checks the `Content-Language` header:

In `internal/server/router_test.go`: add 4 lines, change 4 lines.

**Where:** function `TestValidationLanguage` · lines 240–244

**Before**

```go:del=3-6
		want string
	}{
		{"en", en},
		{"id", id},
		{"id-ID,id;q=0.9,en;q=0.8", id}, // an example header from a browser
		{"ja", en},                      // not supported: the backup language
	}
```

**After**

```go:add=2,4-7
		want string
		resp string // the expected Content-Language header
	}{
		{"en", en, "en"},
		{"id", id, "id"},
		{"id-ID,id;q=0.9,en;q=0.8", id, "id"}, // an example header from a browser
		{"ja", en, "en"},                      // not supported: the backup language
	}
```

**Where:** function `TestValidationLanguage` · insert after line 261

**After**

```go:add=2-4
			}
			if got := w.Header().Get("Content-Language"); got != tt.resp {
				t.Errorf("Content-Language = %q, want %q", got, tt.resp)
			}
		})
```

## Step 53: testing messages with placeholders (1/2)

A new test in `internal/middleware/errors_test.go`: one `AppError` with a placeholder, answered in three languages.

```go
// Every message, including those with a {0} placeholder, follows the client's language.
func TestErrorLanguage(t *testing.T) {
	gin.SetMode(gin.TestMode)
	uni, err := validation.Setup()
	if err != nil {
		t.Fatal(err)
	}
	r := gin.New()
	r.Use(middleware.ErrorHandler(uni))
	r.GET("/", func(c *gin.Context) {
		err := apperror.New(415, "unsupported_type", "{0}: only PNG and JPEG images are allowed", nil)
		err.Params = []string{"virus.exe"}
		c.Error(err)
	})

	tests := []struct {
		lang, want, contentLang string
	}{
		{"en", `{"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}`, "en"},
		{"id", `{"error":{"code":"unsupported_type","message":"virus.exe: hanya gambar PNG dan JPEG yang boleh"}}`, "id"},
		{"ja", `{"error":{"code":"unsupported_type","message":"virus.exe: only PNG and JPEG images are allowed"}}`, "en"},
	}
```

- Its small route makes an `AppError` with the template `{0}: only PNG ...` and the value `virus.exe`, exactly like `UploadService`.
- The `ja` row makes sure an unsupported language falls back to English, with `Content-Language: en`.

## Step 53: testing messages with placeholders (2/2)

```go
	for _, tt := range tests {
		t.Run(tt.lang, func(t *testing.T) {
			req := httptest.NewRequest("GET", "/", nil)
			req.Header.Set("Accept-Language", tt.lang)
			w := httptest.NewRecorder()
			r.ServeHTTP(w, req)

			if got := w.Body.String(); got != tt.want {
				t.Errorf("body = %s\nwant   %s", got, tt.want)
			}
			if got := w.Header().Get("Content-Language"); got != tt.contentLang {
				t.Errorf("Content-Language = %q, want %q", got, tt.contentLang)
			}
		})
	}
}
```

Besides the body, the test checks the `Content-Language` header. If someone ever deletes the line `c.Header("Content-Language", ...)`, this test fails.

## Step 53: run and try it

```bash
go test -v -run 'TestErrorLanguage|TestValidationLanguage|TestNestedFieldPath' ./internal/middleware/ ./internal/server/
```

```text
--- PASS: TestNestedFieldPath (0.00s)
--- PASS: TestErrorLanguage (0.00s)
    --- PASS: TestErrorLanguage/en (0.00s)
    --- PASS: TestErrorLanguage/id (0.00s)
    --- PASS: TestErrorLanguage/ja (0.00s)
PASS
ok  	toko/internal/middleware	0.009s
--- PASS: TestValidationLanguage (0.25s)
    --- PASS: TestValidationLanguage/en (0.06s)
    --- PASS: TestValidationLanguage/id (0.06s)
    --- PASS: TestValidationLanguage/id-ID,id;q=0.9,en;q=0.8 (0.06s)
    --- PASS: TestValidationLanguage/ja (0.06s)
PASS
ok  	toko/internal/server	0.259s
```

With the server running, the five requests from step 52 plus `GET /products/abc`, all with `Accept-Language: id`:

```text
{"error":{"code":"validation_failed","fields":[{"field":"email","rule":"email","message":"email harus berupa alamat email yang valid"},{"field":"password","rule":"min","param":"8","message":"panjang minimal password adalah 8 karakter"}],"message":"input tidak valid"}} [400]
{"error":{"code":"invalid_login","message":"email atau password salah"}} [401]
{"error":{"code":"not_found","message":"produk tidak ditemukan"}} [404]
{"error":{"code":"unauthorized","message":"harus login dulu"}} [401]
{"error":{"code":"route_not_found","message":"alamat tidak ditemukan"}} [404]
{"error":{"code":"bad_request","message":"id harus berupa angka"}} [400]
```

Compare with step 52: the first line now uses one language (`input tidak valid`), and every other message is in Indonesian too. `code` doesn't change, so client programs that read `code` keep working.

## Step 53: upload messages with placeholders

`$TOKEN` holds the admin's (budi's) access token. The first, third, fourth, and fifth requests use `Accept-Language: id`, the second one has no such header:

```bash
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H "Authorization: Bearer $TOKEN" \
  -F image=@virus.png 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@besar.jpg 127.0.0.1:8080/images
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png \
  -F images=@kopi.png -F images=@kopi.png -F images=@kopi.png 127.0.0.1:8080/images/many
curl -s -w ' [%{http_code}]\n' -H 'Accept-Language: id' -H "Authorization: Bearer $TOKEN" \
  -F image=@raksasa.png 127.0.0.1:8080/images
```

```text
{"error":{"code":"unsupported_type","message":"virus.png: hanya gambar PNG dan JPEG yang boleh"}} [415]
{"error":{"code":"unsupported_type","message":"virus.png: only PNG and JPEG images are allowed"}} [415]
{"error":{"code":"file_too_large","message":"besar.jpg: ukuran setiap file maksimal 2097152 byte"}} [413]
{"error":{"code":"too_many_files","message":"maksimal 5 file per request"}} [400]
{"error":{"code":"too_large","message":"isi request terlalu besar"}} [413]
```

- The first two lines: the same file, different languages. `{0}` is filled with `virus.png` in both.
- The third line: two values, the file name and the size limit from the config.
- The fourth line: its value is `max_files` from the config, which is 5.

## Step 53: the Content-Language and Vary headers

The response headers of `GET /products/999` (and `/nope` for the browser header), only the `Content-Language` and `Vary` lines:

| `Accept-Language` | Response headers |
| --- | --- |
| `id` | `Content-Language: id`, `Vary: Accept-Language` |
| `id-ID,id;q=0.9,en;q=0.8` | `Content-Language: id`, `Vary: Accept-Language` |
| `ja` | `Content-Language: en`, `Vary: Accept-Language` |
| `id`, plus `Origin: http://localhost:3000` | `Content-Language: id`, `Vary: Origin`, `Vary: Accept-Language` |

- `ja` isn't supported, so the answer is in English, and the header says so honestly: `en`.
- The last row proves `Header().Add` works: `Vary: Origin` from CORS is still there, and `Vary: Accept-Language` is added below it.

A **successful** response doesn't get this header:

```bash
curl -s -D - -o /dev/null -H 'Accept-Language: id' 127.0.0.1:8080/products/1 | grep -ic content-language
```

```text
0
```

It holds product data, not sentences, so there's no language to state.

## Step 53: but something is still missing

Falling back to English means the API never sends an empty message. But the same fallback can also **hide a mistake**. As an experiment, we wrote a temporary test that translates two sentences into Indonesian: one that is in the table, and one new sentence that hasn't been added yet (`category already exists`):

```text
produk tidak ditemukan
category already exists
--- PASS: TestMissing (0.00s)
PASS
ok  	toko/internal/validation	0.007s
```

The second sentence comes out in English, with no error or warning at all. When a new feature brings new messages later, someone has to remember their translations. Something that could be added later: a test that finds every `apperror.New` in the code and makes sure each sentence is in the table.

Another small shortcoming: only two languages are supported. A third language means one more table, plus a translator and `RegisterDefaultTranslations` for that language in `Setup`.

That's every step done. In the wrap-up we look at the final structure, then practise adding a new feature, including adding the sentence `category already exists` to the translation table.

**Now our API can** answer every error in the client's language, with one language per answer and a `Content-Language` header that states it.

## Wrap-up: the final structure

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

## Wrap-up: why the `internal/` folder

All our packages sit under `internal/`. Go has a special rule for this folder name: the packages inside it **may only be imported from the same module**.

We tried it from another module called `luar`, which imports `toko/internal/model` from the step 53 code:

```bash
go build .
```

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

As an experiment, in a copy of the step 53 code we added `import "toko/internal/service"` to `repository/gorm.go`. The repository now imports the service, while the service already imports the repository:

```bash
go build ./...
```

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

How is this structure used when adding a feature? Example: **product categories**, with just two endpoints, `GET /categories` and `POST /categories`.

This is an **extra exercise**, not part of step 53. The code is in `examples/gin-dari-nol/extra-category`: a copy of step 53 plus this feature. The order goes from the bottom up, the same as the dependency direction:

| No | File | What it does |
| --- | --- | --- |
| 1 | `migrations/00006_create_categories.sql` (new) | the `categories` table, no duplicate names |
| 2 | `model/category.go` (new) | the `Category` struct, `CategoryInput`, the `ErrCategoryExists` sentinel |
| 3 | `repository/category.go` (new) | the interface + a GORM implementation |
| 4 | `service/category.go` (new) | tidy the name, turn the sentinel into a 409 `AppError` |
| 5 | `handler/category.go` (new) | routes, binding, `c.Error` |
| 6 | `server/router.go` | register the category routes |
| 7 | `validation/messages.go` | the translation of the new message |
| 8 | `di/wire.go` | add three providers, then `wire ./internal/di` |

## Wrap-up: categories, table and model

```sql
-- +goose Up
CREATE TABLE categories (
    id   BIGSERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- +goose Down
DROP TABLE categories;
```

```go
package model

import "errors"

// Category: a product category, for example "Minuman"
type Category struct {
	ID   int64  `json:"id"`
	Name string `json:"name"`
}

// CategoryInput: what the client may send when creating a category
type CategoryInput struct {
	Name string `json:"name" binding:"required,min=2,max=50"`
}

// ErrCategoryExists: the category name is already taken
var ErrCategoryExists = errors.New("category already exists")
```

- `UNIQUE` makes PostgreSQL reject the same category name twice.
- The struct needs no `gorm` tags, because the table comes from a migration, just like `User` in step 29.
- The `binding` rules are like `ProductInput`: the name is required, 2 to 50 characters.

## Wrap-up: categories, repository

```go
// CategoryRepository: category storage. Knows nothing about HTTP.
type CategoryRepository interface {
	List(ctx context.Context) ([]model.Category, error)
	Create(ctx context.Context, c *model.Category) error
}

type gormCategoryRepo struct{ db *gorm.DB }

func NewGormCategory(db *gorm.DB) CategoryRepository {
	return &gormCategoryRepo{db: db}
}

func (r *gormCategoryRepo) List(ctx context.Context) ([]model.Category, error) {
	out := []model.Category{}
	err := r.db.WithContext(ctx).Order("name").Find(&out).Error
	return out, err
}

func (r *gormCategoryRepo) Create(ctx context.Context, c *model.Category) error {
	err := r.db.WithContext(ctx).Create(c).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) { // the name already exists (UNIQUE in the migration)
		return model.ErrCategoryExists
	}
	return err
}
```

Just like the user repository in step 29: GORM's duplicate error is translated into the `model.ErrCategoryExists` sentinel. The repository doesn't know which HTTP status fits.

## Wrap-up: categories, service

```go
// CategoryService: the business rules for categories. Knows nothing about Gin.
type CategoryService struct {
	repo repository.CategoryRepository
}

func NewCategoryService(repo repository.CategoryRepository) *CategoryService {
	return &CategoryService{repo: repo}
}

func (s *CategoryService) List(ctx context.Context) ([]model.Category, error) {
	return s.repo.List(ctx)
}

func (s *CategoryService) Create(ctx context.Context, in model.CategoryInput) (model.Category, error) {
	c := model.Category{Name: strings.TrimSpace(in.Name)}
	if err := s.repo.Create(ctx, &c); err != nil {
		if errors.Is(err, model.ErrCategoryExists) { // sentinel from the repository -> a 409 answer
			return model.Category{}, apperror.New(http.StatusConflict, "category_exists", "category already exists", err)
		}
		return model.Category{}, err
	}
	return c, nil
}
```

The service decides the answer for the client: the sentinel becomes a 409 `AppError`, like `email_taken` in step 29. The service doesn't use Gin at all.

## Wrap-up: categories, handler

```go
// Register: GET for everyone, POST needs login and admin
func (h *CategoryHandler) Register(r gin.IRouter, auth, admin gin.HandlerFunc) {
	g := r.Group("/categories")
	g.GET("", h.list)
	g.POST("", auth, admin, h.create)
}

func (h *CategoryHandler) list(c *gin.Context) {
	out, err := h.svc.List(c.Request.Context())
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, out)
}

func (h *CategoryHandler) create(c *gin.Context) {
	var in model.CategoryInput
	if err := c.ShouldBindJSON(&in); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	cat, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, cat)
}
```

The shape is the same as `ProductHandler`: read the input, call the service, send JSON. On failure, just `c.Error(err)` and `return`. `POST` uses the same `auth` and `admin` middleware as products. `ErrorHandler` **doesn't need to change**: it already knows validation errors, 409s, and 500s.

## Wrap-up: categories, router and translation

The routes are registered in the router, with the same login and admin middleware for `POST`:

In `internal/server/router.go`: add 3 lines.

**Where:** function `NewRouter` · insert after line 27

**After**

```go:add=3
	auth *handler.AuthHandler,
	uploads *handler.UploadHandler,
	categories *handler.CategoryHandler, // new feature: categories
	health *Health,
) *gin.Engine {
```

**Where:** function `NewRouter` · insert after line 64

**After**

```go:add=3-4
	// product image uploads also need login, and must be admin
	uploads.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// new feature: categories. GET for everyone, POST must be admin
	categories.Register(r, middleware.RequireLogin(), middleware.RequireAdmin())
	// GET /uploads/<name>: files from the upload folder, readable by anyone
	r.Static("/uploads", cfg.Upload.Dir)
```

The new message `category already exists` must also go into the translation table. Remember the shortcoming in step 53: if you forget, the message quietly stays in English.

In `internal/validation/messages.go`: add 1 line.

**Where:** `var indonesian` · insert after line 41

**After**

```go:add=3
	"{0}: each file must be at most {1} bytes":  "{0}: ukuran setiap file maksimal {1} byte",
	"{0}: only PNG and JPEG images are allowed": "{0}: hanya gambar PNG dan JPEG yang boleh",
	"category already exists":                   "kategori sudah ada", // new feature: categories
}
```

The table is created by a new migration file. No extra command is needed: when the server starts, goose runs the files that haven't run yet, and the log says `migrate: OK    up 00006_create_categories.sql (34.5ms)`.

## Wrap-up: categories, Wire

In `internal/di/wire.go`: add 3 lines.

**Where:** function `InitializeApp` · lines 30–35

**After**

```go:add=3,7,11
		repository.NewGorm,
		repository.NewGormUser,
		repository.NewGormCategory, // new feature: categories
		service.NewUploadService,
		service.NewProductService,
		service.NewAuthService,
		service.NewCategoryService,
		handler.NewProductHandler,
		handler.NewAuthHandler,
		handler.NewUploadHandler,
		handler.NewCategoryHandler,
		server.NewRouter,
		server.NewHTTPServer,
```

```bash
wire ./internal/di
```

```text
wire: toko/internal/di: wrote .../internal/di/wire_gen.go
```

Wire works out the order by itself. The new `wire_gen.go` has three extra lines, then `categoryHandler` is passed to `server.NewRouter`:

```go
	categoryRepository := repository.NewGormCategory(db)
	categoryService := service.NewCategoryService(categoryRepository)
	categoryHandler := handler.NewCategoryHandler(categoryService)
```

## Wrap-up: categories, run and try it

`$TOKEN` belongs to budi (admin), `$CT` to ani (customer):

```bash
curl -s -w ' [%{http_code}]\n' -X POST 127.0.0.1:8080/categories \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"Minuman"}'
curl -s -w ' [%{http_code}]\n' 127.0.0.1:8080/categories
```

| Try | Status | Response |
| --- | --- | --- |
| `POST` `{"name":"Minuman"}` without a token | 401 | `{"error":{"code":"unauthorized","message":"login required"}}` |
| `POST` `{"name":"Minuman"}` with `$CT` | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST` `{"name":"Minuman"}` | 201 | `{"id":1,"name":"Minuman"}` |
| `POST` `{"name":"  Makanan  "}` | 201 | `{"id":2,"name":"Makanan"}` |
| `GET /categories` | 200 | `[{"id":2,"name":"Makanan"},{"id":1,"name":"Minuman"}]` |
| `POST` `{"name":"A"}` | 400 | `{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"name must be at least 2 characters in length"}],"message":"input is not valid"}}` |
| `POST` `{"name":"A"}`, `Accept-Language: id` | 400 | `{"error":{"code":"validation_failed","fields":[{"field":"name","rule":"min","param":"2","message":"panjang minimal name adalah 2 karakter"}],"message":"input tidak valid"}}` |
| `POST` `{"name":"Minuman"}` again | 409 | `{"error":{"code":"category_exists","message":"category already exists"}}` |
| `POST` `{"name":"Minuman"}` again, `Accept-Language: id` | 409 | `{"error":{"code":"category_exists","message":"kategori sudah ada"}}` |

What proves the structure works: without changing a single line of middleware, the new feature gets login (401), the admin check (403), validation with messages in two languages (400), the same error shape (409), logs with `request_id`, the rate limit, and the timeout.

Note too: the list is sorted by name, and the spaces in `"  Makanan  "` are removed by the service.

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
