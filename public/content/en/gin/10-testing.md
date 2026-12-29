Gin handlers can be tested **without running a server**. No port, no `curl`. We build a fake request, hand it to the router, and inspect the recorded response. The tests are fast (milliseconds) and run anywhere, including CI.

All code in this chapter was run with Gin v1.12.0 and uses only the `testing` and `net/http/httptest` packages from the standard library.

## Basic tools

**What it is for:** checking the status, headers, and body of an endpoint every time the code changes, so bugs are caught before a deploy.

Three parts are always used:

| Part | Purpose |
| --- | --- |
| `httptest.NewRequest(method, path, body)` | creates a fake `*http.Request` |
| `httptest.NewRecorder()` | collects the response: `w.Code`, `w.Header()`, `w.Body` |
| `router.ServeHTTP(w, req)` | runs the request through the router, exactly like the real server |

```anim
{
  "title": "A test without a server: a fake request, router.ServeHTTP, then check the recorder",
  "layout": "flow",
  "nodes": [
    {"id": "t", "label": "test", "sub": "`httptest`"},
    {"id": "r", "label": "router", "sub": "`ServeHTTP`"},
    {"id": "w", "label": "recorder", "sub": "`w`"}
  ],
  "edges": [
    {"from": "t", "to": "r", "label": "fake request"},
    {"from": "r", "to": "w", "label": "response"},
    {"from": "w", "to": "t", "label": "`w.Code`, `w.Body`"}
  ],
  "steps": [
    {"nodes": ["t", "w"], "text": "The test makes a fake request with `httptest.NewRequest` and a response holder with `httptest.NewRecorder()`."},
    {"nodes": ["r"], "edges": ["t>r"], "token": {"edge": "t>r", "label": "req"}, "text": "`router.ServeHTTP(w, req)` runs the request through the router, exactly like the real server, with no port and no `curl`."},
    {"nodes": ["w"], "edges": ["r>w"], "token": {"edge": "r>w", "label": "response"}, "text": "The response written through the router is recorded in the recorder `w`."},
    {"nodes": ["t"], "edges": ["w>t"], "token": {"edge": "w>t", "label": "w"}, "text": "The test checks `w.Code`, `w.Header()`, and `w.Body`, in milliseconds."}
  ]
}
```

Two small but important things:

- `httptest.NewRequest` uses the client address `192.0.2.1:1234`, so `c.ClientIP()` in a test is `192.0.2.1`.
- Call `gin.SetMode(gin.TestMode)` once in `TestMain`. Without it, every `gin.New()` prints debug logs into the test output.

Test output without `TestMode` (debug mode):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /api/tasks/:id            --> belajar-gin-test.NewRouter.getTask.func2 (3 handlers)
[GIN-debug] POST   /api/tasks                --> belajar-gin-test.NewRouter.createTask.func3 (3 handlers)
```

With `gin.TestMode`, those lines disappear.

```go
func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	m.Run()
}
```

## The NewRouter function

**What it is for:** so the router can be built many times with different dependencies: a real database in `main`, a fake in tests.

The key to easy testing is separating **building the router** from **running the server**. Write a `NewRouter` function that accepts the dependencies, and let `main` just call it. Dependencies are **small interfaces** so they are easy to replace with fakes.

The example used in this chapter: a simple task API with one API-key middleware. Create `router.go`:

```go
package main

import (
	"errors"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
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
	Title string `json:"title" binding:"required,min=3"`
}

func NewRouter(d Deps) *gin.Engine {
	r := gin.New()
	r.Use(gin.Recovery())

	api := r.Group("/api", APIKeyAuth(d.APIKey))
	api.GET("/tasks/:id", getTask(d.Tasks))
	api.POST("/tasks", createTask(d.Tasks))
	return r
}

func APIKeyAuth(key string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetHeader("X-API-Key") != key {
			c.AbortWithStatusJSON(http.StatusUnauthorized,
				gin.H{"error": "wrong api key"})
			return
		}
		c.Next()
	}
}

func getTask(s TaskStore) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.Atoi(c.Param("id"))
		if err != nil {
			c.JSON(http.StatusBadRequest,
				gin.H{"error": "id must be a number"})
			return
		}
		t, err := s.Get(id)
		if errors.Is(err, ErrNotFound) {
			c.JSON(http.StatusNotFound,
				gin.H{"error": err.Error()})
			return
		}
		if err != nil {
			c.JSON(http.StatusInternalServerError,
				gin.H{"error": "something went wrong"})
			return
		}
		c.JSON(http.StatusOK, t)
	}
}

func createTask(s TaskStore) gin.HandlerFunc {
	return func(c *gin.Context) {
		var req createTaskRequest
		if err := c.ShouldBindJSON(&req); err != nil {
			c.JSON(http.StatusBadRequest,
				gin.H{"error": "invalid data"})
			return
		}
		c.JSON(http.StatusCreated, s.Create(req.Title))
	}
}

func main() {
	r := NewRouter(Deps{Tasks: newMemStore(), APIKey: "rahasia"})
	_ = r.Run(":18904")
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

Important: `NewRouter` does not call `Run`, does not read the environment, and does not open connections. All it does is assemble routes.

## Fakes for dependencies

**What it is for:** testing a handler without a database, and forcing conditions that are hard to create with a real one (connection errors, missing data).

A fake is a small struct in the test file that satisfies the interface. The `fakeStore` example uses function fields, so each test can set its own behaviour:

```go
// fake: a stand-in dependency we control
type fakeStore struct {
	getFn func(id int) (Task, error)
}

func (f fakeStore) Get(id int) (Task, error) { return f.getFn(id) }
func (f fakeStore) Create(title string) Task {
	return Task{ID: 99, Title: title}
}
```

The `do` helper tidies up request creation so it is not repeated in every test:

```go
func do(r http.Handler, method, path, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-API-Key", "rahasia")
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	return w
}
```

## Table-driven tests

**What it is for:** testing one endpoint with many cases (success, not found, bad input, server error) without rewriting the code.

One test, one table of cases, `t.Run` for each row:

```go
func TestGetTask(t *testing.T) {
	store := fakeStore{getFn: func(id int) (Task, error) {
		switch id {
		case 1:
			return Task{ID: 1, Title: "learn gin"}, nil
		case 2:
			return Task{}, ErrNotFound
		}
		return Task{}, errors.New("db connection lost")
	}}
	r := NewRouter(Deps{Tasks: store, APIKey: "rahasia"})

	tests := []struct {
		name   string
		path   string
		status int
		body   string
	}{
		{"found", "/api/tasks/1", 200, `{"id":1,"title":"learn gin"}`},
		{"not found", "/api/tasks/2", 404, `{"error":"task not found"}`},
		{"id not a number", "/api/tasks/abc", 400, `{"error":"id must be a number"}`},
		{"store error", "/api/tasks/3", 500, `{"error":"something went wrong"}`},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := do(r, http.MethodGet, tc.path, "")
			if w.Code != tc.status {
				t.Errorf("status = %d, want %d", w.Code, tc.status)
			}
			if w.Body.String() != tc.body {
				t.Errorf("body = %s, want %s", w.Body, tc.body)
			}
		})
	}
}
```

Result of `go test -v` (the table is exactly the same as the code above):

| Case | Request | Status | Body |
| --- | --- | --- | --- |
| found | `GET /api/tasks/1` | 200 | `{"id":1,"title":"learn gin"}` |
| not found | `GET /api/tasks/2` | 404 | `{"error":"task not found"}` |
| id not a number | `GET /api/tasks/abc` | 400 | `{"error":"id must be a number"}` |
| store error | `GET /api/tasks/3` | 500 | `{"error":"something went wrong"}` |

When a case fails, the message points at the wrong row. Example after changing `id must be a number` to `bad id` in the table:

```text
--- FAIL: TestGetTask (0.00s)
    --- FAIL: TestGetTask/id_not_a_number (0.00s)
        router_test.go:68: body = {"error":"id must be a number"}, want {"error":"bad id"}
FAIL
```

Run a single case with `go test -run 'TestGetTask/not_found'`. Spaces in case names become `_`.

## Reading the JSON response

**What it is for:** bodies whose field order can change, or that contain unpredictable values (timestamps, random IDs), are a poor fit for string comparison.

The easiest way: `json.Unmarshal` into a struct, then compare the fields that matter.

```go
func TestCreateTask(t *testing.T) {
	r := NewRouter(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	w := do(r, http.MethodPost, "/api/tasks", `{"title":"write a test"}`)
	if w.Code != http.StatusCreated {
		t.Fatalf("status = %d", w.Code)
	}
	var got Task
	if err := json.Unmarshal(w.Body.Bytes(), &got); err != nil {
		t.Fatal(err)
	}
	if got.ID != 99 || got.Title != "write a test" {
		t.Errorf("got = %+v", got)
	}

	w = do(r, http.MethodPost, "/api/tasks", `{"title":"a"}`)
	if w.Code != http.StatusBadRequest {
		t.Errorf("status = %d, want 400", w.Code)
	}
}
```

| Request | Status | What is checked |
| --- | --- | --- |
| `POST /api/tasks` `{"title":"write a test"}` | 201 | `id` = 99, `title` = `write a test` |
| `POST /api/tasks` `{"title":"a"}` | 400 | fails the `min=3` validation |

Use `t.Fatalf` for checks that make the rest of the test meaningless when they fail (wrong status, unreadable JSON), and `t.Errorf` for the rest.

To compare a whole body, `w.Body.String()` is enough, as in the table-driven test above. `c.JSON` does not add a trailing newline, so there is no need for `strings.TrimSpace`.

## Testing middleware

**What it is for:** making sure the middleware rejects bad requests **and** lets good requests through, without depending on the application's routes.

Two ways:

1. **Through the application router.** Easy, and it also checks that the middleware is attached to the right group.
2. **Alone.** Build a mini router with one middleware and one marker handler.

```go
func TestAPIKeyAuth(t *testing.T) {
	r := NewRouter(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	req := httptest.NewRequest(http.MethodGet, "/api/tasks/1", nil)
	req.Header.Set("X-API-Key", "salah")
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)

	if w.Code != http.StatusUnauthorized {
		t.Errorf("status = %d, want 401", w.Code)
	}
}

// middleware tested alone, without the app router
func TestAPIKeyAuthAlone(t *testing.T) {
	called := false
	r := gin.New()
	r.Use(APIKeyAuth("k"))
	r.GET("/ping", func(c *gin.Context) {
		called = true
		c.Status(http.StatusNoContent)
	})

	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest("GET", "/ping", nil))
	if w.Code != 401 || called {
		t.Errorf("code=%d called=%v", w.Code, called)
	}

	req := httptest.NewRequest("GET", "/ping", nil)
	req.Header.Set("X-API-Key", "k")
	w = httptest.NewRecorder()
	r.ServeHTTP(w, req)
	if w.Code != 204 || !called {
		t.Errorf("code=%d called=%v", w.Code, called)
	}
}
```

| Request to `/ping` | Status | `called` |
| --- | --- | --- |
| no `X-API-Key` header | 401 | `false`: the handler never ran |
| `X-API-Key: k` | 204 | `true` |

The `called` variable proves that `AbortWithStatusJSON` + `return` really stops the handler chain. `Abort` is explained in the [Middleware chapter](#gin--middleware).

## gin.CreateTestContext

**What it is for:** testing a single stand-alone handler without routing, or testing helper functions that take a `*gin.Context`.

`gin.CreateTestContext(w)` returns a ready-to-use `*gin.Context` and its engine. Because no router runs, we fill in what the router normally fills in: `c.Request` and `c.Params`.

```go
func TestHandlerDirect(t *testing.T) {
	w := httptest.NewRecorder()
	c, _ := gin.CreateTestContext(w)
	c.Request = httptest.NewRequest("GET", "/api/tasks/1", nil)
	c.Params = gin.Params{{Key: "id", Value: "1"}}

	store := fakeStore{getFn: func(id int) (Task, error) {
		return Task{ID: id, Title: "x"}, nil
	}}
	getTask(store)(c)

	if w.Code != 200 {
		t.Errorf("status = %d", w.Code)
	}
}
```

This is only possible because the handler is built by a function that returns a `gin.HandlerFunc` (`getTask(store)`), so it can be called directly. If the handler uses `c.Param`, `c.Request`, or `c.Set`, set up what it needs first. What does not run: middleware, route order, and 404/405. For those, use `router.ServeHTTP`.

As a rule: use `router.ServeHTTP` for almost every test, and `CreateTestContext` for special cases.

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
--- PASS: TestHandlerDirect (0.00s)
PASS
```

Commands used often:

| Command | Purpose |
| --- | --- |
| `go test ./...` | all tests in all packages |
| `go test -run TestGetTask` | only tests whose name matches |
| `go test -race ./...` | detects data races (important with goroutines and shared state) |
| `go test -count=1 ./...` | bypasses the test result cache |
| `go test -cover ./...` | prints the coverage percentage |

## Summary

| Topic | How |
| --- | --- |
| Mode | `gin.SetMode(gin.TestMode)` in `TestMain` |
| Creating a request | `httptest.NewRequest` |
| Capturing the response | `httptest.NewRecorder` |
| Running it | `router.ServeHTTP(w, req)` |
| A testable router | `NewRouter(deps)` |
| Dependencies | small interfaces + fakes in the test file |
| Many cases | table-driven with `t.Run` |
| Middleware | through the app router, or a mini router of your own |
| A single handler | `gin.CreateTestContext` |

**In short:** keep `NewRouter(deps)` separate from `main`, replace dependencies with fakes, send requests through `httptest` and `router.ServeHTTP`, then check `w.Code` and `w.Body` in a table-driven test.
