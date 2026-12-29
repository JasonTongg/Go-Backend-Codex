A Fiber handler can be tested **without starting a server**. No port, no `curl`. We build a fake request, hand it to the app with `app.Test`, and inspect the response that comes back. The tests are fast (milliseconds) and run anywhere, including CI.

All code in this chapter was run with Fiber v2.52.9. Besides Fiber, only the `testing` and `net/http/httptest` packages from the standard library are used.

## The basic tool: app.Test

**What it is for:** checking the status, headers, and body of an endpoint every time the code changes, so bugs show up before a deploy.

Fiber provides `app.Test(req, timeout...)`. It takes a plain `*http.Request`, runs it through the router and middleware just like a real server, and returns an `*http.Response`.

| Part | Purpose |
| --- | --- |
| `httptest.NewRequest(method, path, body)` | builds a fake `*http.Request` |
| `app.Test(req)` | runs the request through the app, returns `(*http.Response, error)` |
| `resp.StatusCode`, `resp.Header` | status and headers |
| `io.ReadAll(resp.Body)` | the body. Do not forget `resp.Body.Close()` |

```anim
{
  "title": "A test without a server: a fake request, app.Test, then check the *http.Response",
  "layout": "flow",
  "nodes": [
    {"id": "t", "label": "test", "sub": "`httptest`"},
    {"id": "app", "label": "app", "sub": "`app.Test`"},
    {"id": "resp", "label": "response", "sub": "`*http.Response`"}
  ],
  "edges": [
    {"from": "t", "to": "app", "label": "fake request"},
    {"from": "app", "to": "resp"},
    {"from": "resp", "to": "t", "label": "`resp.StatusCode`"}
  ],
  "steps": [
    {"nodes": ["t"], "text": "The test makes a fake `*http.Request` with `httptest.NewRequest`."},
    {"nodes": ["app"], "edges": ["t>app"], "token": {"edge": "t>app", "label": "req"}, "text": "`app.Test(req)` runs it through the router and middleware like the real server, without calling `Listen`."},
    {"nodes": ["resp"], "edges": ["app>resp"], "token": {"edge": "app>resp", "label": "resp"}, "text": "The result comes back as an `*http.Response`; Fiber has no recorder."},
    {"nodes": ["t"], "edges": ["resp>t"], "token": {"edge": "resp>t", "label": "resp"}, "text": "The test checks `resp.StatusCode` and `resp.Header`, then reads the body with `io.ReadAll(resp.Body)` and `resp.Body.Close()`."}
  ]
}
```

The difference from frameworks that use `httptest.NewRecorder`: Fiber has no recorder. The response comes back as an `*http.Response`, so the body is read from `resp.Body`.

Small but important facts, all from experiments:

| Topic | Result |
| --- | --- |
| `c.IP()` inside a test | `0.0.0.0` (not `192.0.2.1` as with plain `httptest`) |
| default `app.Test` timeout | 1000 ms. A slower handler gives the error `test: timeout error 1000ms` |
| `app.Test(req, 100)` | 100 ms timeout: error `test: timeout error 100ms` |
| `app.Test(req, -1)` | no time limit |
| startup banner | not printed, because `Listen` is never called |

The second argument is in **milliseconds** (type `int`), not a `time.Duration`. Do not write `app.Test(req, time.Second)`: that means one billion milliseconds.

## The NewApp function

**What it is for:** so the app can be built many times with different dependencies: a real database in `main`, a fake in tests.

The key to easy testing is separating **building the app** from **running the server**. Write a `NewApp` function that accepts the dependencies, and let `main` just call it. Dependencies are **small interfaces** so they are easy to replace with fakes.

The example used in this chapter: a simple task API with one API-key middleware, its own `ErrorHandler`, and `recover`. Create `router.go`:

```go
package main

import (
	"errors"
	"strconv"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
}

var ErrNotFound = errors.New("task not found")

// small interface: only what the handler needs
type TaskStore interface {
	Get(id int) (Task, error)
	Create(title string) Task
}

type Deps struct {
	Tasks  TaskStore
	APIKey string
}

type createTaskRequest struct {
	Title string `json:"title"`
}

func NewApp(d Deps) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
		ErrorHandler:          errorHandler,
	})
	app.Use(recover.New())

	api := app.Group("/api", APIKeyAuth(d.APIKey))
	api.Get("/tasks/:id", getTask(d.Tasks))
	api.Post("/tasks", createTask(d.Tasks))
	api.Get("/panic", func(c *fiber.Ctx) error {
		panic("on purpose")
	})
	return app
}

func errorHandler(c *fiber.Ctx, err error) error {
	code := fiber.StatusInternalServerError
	msg := "something went wrong"

	var fe *fiber.Error
	switch {
	case errors.Is(err, ErrNotFound):
		code, msg = fiber.StatusNotFound, err.Error()
	case errors.As(err, &fe):
		code, msg = fe.Code, fe.Message
	}
	return c.Status(code).JSON(fiber.Map{"error": msg})
}

func APIKeyAuth(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if c.Get("X-API-Key") != key {
			return fiber.NewError(
				fiber.StatusUnauthorized, "wrong api key")
		}
		return c.Next()
	}
}

func getTask(s TaskStore) fiber.Handler {
	return func(c *fiber.Ctx) error {
		id, err := strconv.Atoi(c.Params("id"))
		if err != nil {
			return fiber.NewError(
				fiber.StatusBadRequest, "id must be a number")
		}
		t, err := s.Get(id)
		if err != nil {
			return err
		}
		return c.JSON(t)
	}
}

func createTask(s TaskStore) fiber.Handler {
	return func(c *fiber.Ctx) error {
		var req createTaskRequest
		if err := c.BodyParser(&req); err != nil || len(req.Title) < 3 {
			return fiber.NewError(
				fiber.StatusBadRequest, "invalid data")
		}
		return c.Status(fiber.StatusCreated).JSON(s.Create(req.Title))
	}
}

func main() {
	app := NewApp(Deps{Tasks: newMemStore(), APIKey: "rahasia"})
	_ = app.Listen(":18928")
}
```

And `store.go` (in-memory storage):

```go
package main

import "sync"

type memStore struct {
	mu    sync.Mutex
	next  int
	tasks map[int]Task
}

func newMemStore() *memStore {
	return &memStore{next: 1, tasks: map[int]Task{}}
}

func (m *memStore) Get(id int) (Task, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	t, ok := m.tasks[id]
	if !ok {
		return Task{}, ErrNotFound
	}
	return t, nil
}

func (m *memStore) Create(title string) Task {
	m.mu.Lock()
	defer m.mu.Unlock()
	t := Task{ID: m.next, Title: title}
	m.tasks[t.ID] = t
	m.next++
	return t
}
```

Important: `NewApp` does not call `Listen`, does not read the environment, and does not open connections. It only assembles middleware and routes. Handlers do not write error JSON themselves: they return an `error`, and `errorHandler` turns it into a status and body (see [the Error Handling chapter](#fiber--error-handling)). That keeps handlers short, and the tests can check the whole error path.

## Fakes for dependencies

**What it is for:** testing handlers without a database, and forcing conditions that are hard to create with a real one (connection errors, missing data).

A fake is a small struct in the test file that satisfies the interface. The `fakeStore` example uses function fields, so each test can set its own behaviour:

```go
type fakeStore struct {
	getFn func(id int) (Task, error)
}

func (f fakeStore) Get(id int) (Task, error) { return f.getFn(id) }
func (f fakeStore) Create(title string) Task {
	return Task{ID: 99, Title: title}
}
```

The `do` helper tidies request building so it is not repeated in every test. It returns the status and the body as a string:

```go
func do(t *testing.T, app *fiber.App, method, path, body string) (int, string) {
	t.Helper()
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-API-Key", "rahasia")
	resp, err := app.Test(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		t.Fatal(err)
	}
	return resp.StatusCode, string(b)
}
```

Note `t.Helper()`: when `do` fails, the error message points to the line in the test that called it, not a line inside `do`.

## Table-driven tests

**What it is for:** testing one endpoint with many cases (success, not found, bad input, server error) without rewriting the code.

One test, one table of cases, `t.Run` for each row:

```go
func TestGetTask(t *testing.T) {
	store := fakeStore{getFn: func(id int) (Task, error) {
		switch id {
		case 1:
			return Task{ID: 1, Title: "learn fiber"}, nil
		case 2:
			return Task{}, ErrNotFound
		}
		return Task{}, errors.New("db connection lost")
	}}
	app := NewApp(Deps{Tasks: store, APIKey: "rahasia"})

	tests := []struct {
		name   string
		path   string
		status int
		body   string
	}{
		{"found", "/api/tasks/1", 200, `{"id":1,"title":"learn fiber"}`},
		{"not found", "/api/tasks/2", 404, `{"error":"task not found"}`},
		{"id not a number", "/api/tasks/abc", 400, `{"error":"id must be a number"}`},
		{"store error", "/api/tasks/3", 500, `{"error":"something went wrong"}`},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			status, body := do(t, app, http.MethodGet, tc.path, "")
			if status != tc.status {
				t.Errorf("status = %d, want %d", status, tc.status)
			}
			if body != tc.body {
				t.Errorf("body = %s, want %s", body, tc.body)
			}
		})
	}
}
```

Result of `go test -v` (the table is exactly the one in the code above):

| Case | Request | Status | Body |
| --- | --- | --- | --- |
| found | `GET /api/tasks/1` | 200 | `{"id":1,"title":"learn fiber"}` |
| not found | `GET /api/tasks/2` | 404 | `{"error":"task not found"}` |
| id not a number | `GET /api/tasks/abc` | 400 | `{"error":"id must be a number"}` |
| store error | `GET /api/tasks/3` | 500 | `{"error":"something went wrong"}` |

The last case matters: `fakeStore` returns the error `db connection lost`, yet the body only says `something went wrong`. This test proves internal errors do not leak to the client.

When a case fails, the message points at the wrong row. Example after changing `id must be a number` to `wrong id` in the table:

```text
--- FAIL: TestGetTask (0.00s)
    --- FAIL: TestGetTask/id_not_a_number (0.00s)
        router_test.go:72: body = {"error":"id must be a number"}, want {"error":"wrong id"}
FAIL
```

Run a single case with `go test -run 'TestGetTask/not_found'`. Spaces in case names become `_`.

## Reading the JSON response

**What it is for:** bodies whose field order can change, or that hold unpredictable values (times, random IDs), are not suitable for string comparison.

The easiest way: `json.Unmarshal` into a struct, then compare the fields that matter.

```go
func TestCreateTask(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	status, body := do(t, app, http.MethodPost, "/api/tasks", `{"title":"write a test"}`)
	if status != http.StatusCreated {
		t.Fatalf("status = %d", status)
	}
	var got Task
	if err := json.Unmarshal([]byte(body), &got); err != nil {
		t.Fatal(err)
	}
	if got.ID != 99 || got.Title != "write a test" {
		t.Errorf("got = %+v", got)
	}

	status, _ = do(t, app, http.MethodPost, "/api/tasks", `{"title":"a"}`)
	if status != http.StatusBadRequest {
		t.Errorf("status = %d, want 400", status)
	}
}
```

| Request | Status | What is checked |
| --- | --- | --- |
| `POST /api/tasks` `{"title":"write a test"}` | 201 | `id` = 99, `title` = `write a test` |
| `POST /api/tasks` `{"title":"a"}` | 400 | a title shorter than 3 characters is rejected |

Use `t.Fatalf` for checks where a failure makes the rest of the test meaningless (wrong status, unreadable JSON), and `t.Errorf` for the rest.

To compare a whole body, the string from `do` is enough, as in the table-driven test above. `c.JSON` does not add a trailing newline, so there is no need for `strings.TrimSpace`. To check a header, use `resp.Header.Get("Content-Type")` straight from the `*http.Response`.

## Testing middleware

**What it is for:** making sure the middleware rejects bad requests **and** passes good ones, without depending on the application's routes.

Two ways:

1. **Through the full app.** Easy, and it also checks that the middleware is attached to the right group.
2. **Alone.** Build a small `fiber.New()` with one middleware and one marker handler.

```go
func TestAPIKeyAuth(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	req := httptest.NewRequest(http.MethodGet, "/api/tasks/1", nil)
	req.Header.Set("X-API-Key", "salah")
	resp, err := app.Test(req)
	if err != nil {
		t.Fatal(err)
	}
	if resp.StatusCode != http.StatusUnauthorized {
		t.Errorf("status = %d, want 401", resp.StatusCode)
	}
}

// middleware tested alone, without NewApp
func TestAPIKeyAuthAlone(t *testing.T) {
	called := false
	app := fiber.New()
	app.Use(APIKeyAuth("k"))
	app.Get("/ping", func(c *fiber.Ctx) error {
		called = true
		return c.SendStatus(fiber.StatusNoContent)
	})

	resp, _ := app.Test(httptest.NewRequest("GET", "/ping", nil))
	if resp.StatusCode != 401 || called {
		t.Errorf("code=%d called=%v", resp.StatusCode, called)
	}

	req := httptest.NewRequest("GET", "/ping", nil)
	req.Header.Set("X-API-Key", "k")
	resp, _ = app.Test(req)
	if resp.StatusCode != 204 || !called {
		t.Errorf("code=%d called=%v", resp.StatusCode, called)
	}
}
```

| Request to `/ping` | Status | `called` |
| --- | --- | --- |
| no `X-API-Key` header | 401 | `false`: the handler never ran |
| `X-API-Key: k` | 204 | `true` |

In the small test, `fiber.New()` uses the default `ErrorHandler`. The middleware returns `fiber.NewError(401, "wrong api key")`, and Fiber's default handler respects `*fiber.Error`: status `401`, plain-text body `wrong api key`. The `called` variable proves that returning an error without calling `c.Next()` really stops the handler chain. The middleware chain is explained in [the Middleware chapter](#fiber--middleware).

## Testing the ErrorHandler and panics

**What it is for:** the `ErrorHandler` is the one place that decides the shape of every API error. If it is wrong, every endpoint is wrong, so it deserves its own test.

Attach the `ErrorHandler` to a small `fiber.New`, register routes that deliberately return specific errors, then check the results:

```go
func TestErrorHandler(t *testing.T) {
	app := fiber.New(fiber.Config{ErrorHandler: errorHandler})
	app.Get("/teapot", func(c *fiber.Ctx) error {
		return fiber.NewError(418, "i am a teapot")
	})
	app.Get("/boom", func(c *fiber.Ctx) error {
		return errors.New("internal secret")
	})

	tests := []struct {
		path   string
		status int
		body   string
	}{
		{"/teapot", 418, `{"error":"i am a teapot"}`},
		{"/boom", 500, `{"error":"something went wrong"}`},
		{"/no-such-route", 404, `{"error":"Cannot GET /no-such-route"}`},
	}
	for _, tc := range tests {
		status, body := do(t, app, "GET", tc.path, "")
		if status != tc.status || body != tc.body {
			t.Errorf("%s: %d %s", tc.path, status, body)
		}
	}
}

func TestPanic(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})
	status, body := do(t, app, "GET", "/api/panic", "")
	if status != 500 {
		t.Errorf("status = %d, body = %s", status, body)
	}
}
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /teapot` (`fiber.NewError(418, ...)`) | 418 | `{"error":"i am a teapot"}` |
| `GET /boom` (`errors.New("internal secret")`) | 500 | `{"error":"something went wrong"}` |
| `GET /no-such-route` (no such route) | 404 | `{"error":"Cannot GET /no-such-route"}` |
| `GET /api/panic` (handler panics, `recover` installed) | 500 | `{"error":"something went wrong"}` |

Two things show in the table. First, the message `internal secret` does not leak. Second, a missing route also goes through the `ErrorHandler`: Fiber creates it as a 404 `*fiber.Error` with the message `Cannot GET /no-such-route`. The panic test confirms `recover` is really installed, and because the panic becomes a normal error, the `ErrorHandler` still answers.

## Testing timeouts

**What it is for:** making sure a test does not hang forever when a handler gets stuck, and that a slow handler really counts as a failure.

```go
func TestTimeout(t *testing.T) {
	app := fiber.New()
	app.Get("/slow", func(c *fiber.Ctx) error {
		time.Sleep(300 * time.Millisecond)
		return c.SendString("ok")
	})
	_, err := app.Test(httptest.NewRequest("GET", "/slow", nil), 100)
	if err == nil {
		t.Error("expected a timeout")
	}
}
```

`app.Test(req, 100)` returns the error `test: timeout error 100ms` for a handler that needs 300 ms. That is useful for testing time-limited code, such as a handler with `context.WithTimeout` (see [the Context, Goroutines & Timeouts chapter](#fiber--context)). Conversely, when a test deliberately calls a slow endpoint (a big upload, say), raise the limit or use `-1`.

## Running the tests

All tests in this chapter pass:

```bash
go test -v ./...
```

```text
--- PASS: TestGetTask (0.00s)
    --- PASS: TestGetTask/found (0.00s)
    --- PASS: TestGetTask/not_found (0.00s)
    --- PASS: TestGetTask/id_not_a_number (0.00s)
    --- PASS: TestGetTask/store_error (0.00s)
--- PASS: TestCreateTask (0.00s)
--- PASS: TestAPIKeyAuth (0.00s)
--- PASS: TestAPIKeyAuthAlone (0.00s)
--- PASS: TestErrorHandler (0.00s)
--- PASS: TestPanic (0.00s)
--- PASS: TestTimeout (0.10s)
PASS
```

Commonly used commands:

| Command | Purpose |
| --- | --- |
| `go test ./...` | all tests in all packages |
| `go test -run TestGetTask` | only tests whose name matches |
| `go test -race ./...` | detects data races (important with goroutines and shared state) |
| `go test -count=1 ./...` | no test result cache |
| `go test -cover ./...` | prints the coverage percentage (68.1% in this chapter) |

## Summary

| Topic | How |
| --- | --- |
| Building a request | `httptest.NewRequest` |
| Running it | `app.Test(req)` (default timeout 1000 ms, second argument in milliseconds) |
| Reading the response | `resp.StatusCode`, `io.ReadAll(resp.Body)` |
| A testable app | `NewApp(deps)` |
| Dependencies | small interfaces + fakes in the test file |
| Many cases | table-driven with `t.Run` |
| Middleware | through the full app, or its own small `fiber.New()` |
| ErrorHandler | routes that trigger errors on a small `fiber.New` |
| Panics | `recover` middleware installed in `NewApp` |

**In short:** separate `NewApp(deps)` from `main`, swap dependencies for fakes, send requests with `httptest.NewRequest` and `app.Test`, then check `resp.StatusCode` and the body in a table-driven test.
