This chapter covers how to arrange folders and code so an API stays tidy once it has dozens of endpoints. There is no single required structure. What follows is a simple, widely used arrangement: **handler, service, repository**.

The example is a small task API, run and tested with Gin v1.12.0. The module is named `belajar-gin-app`.

## Three layers

**What it is for:** keeping HTTP code, business rules, and database access out of one big handler function. As a result, business rules can be tested without HTTP, and the database can be swapped without touching handlers.

| Layer | Job | Must not |
| --- | --- | --- |
| **handler** | read the request (params, JSON), validate input, call the service, write the response | contain business rules, call the database directly |
| **service** | business rules (for example "titles must be unique"), combine several repositories | know about `*gin.Context`, HTTP statuses, or JSON |
| **repository** | read and write data (SQL, Redis, memory) | contain business rules |

Calls go one way: handler → service → repository. A lower layer never imports a higher one.

There is one extra package, **domain**, holding data types and business errors (`Task`, `ErrNotFound`). Every layer may import it.

## Folder layout

**What it is for:** giving each kind of code a clear home, so newcomers know where to look.

```text
belajar-gin-app/
  go.mod
  cmd/
    api/
      main.go          ← wires everything, starts the server
  internal/
    config/
      config.go        ← reads the environment
    domain/
      task.go          ← data types and business errors
    repository/
      memory.go        ← storage (here: memory)
    service/
      task.go          ← business rules
    handler/
      router.go        ← NewRouter: all routes
      task.go          ← task endpoint handlers
      errors.go        ← business errors to HTTP status
      task_test.go
```

Notes:

- `cmd/api/main.go`: one folder per program. If you later add a worker, create `cmd/worker/`.
- `internal/`: a Go rule. Packages inside cannot be imported from other modules, so our code is safe from accidental use.
- Start small. For an API with 3 endpoints, one `handler` package with one file per resource is enough. Split further only when it starts to feel cramped.

## Domain: types and business errors

**What it is for:** a business error such as "not found" is defined once and used by the repository, service, and handler, without any of them knowing about HTTP.

`internal/domain/task.go`:

```go
package domain

import "errors"

type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

// business errors: know nothing about HTTP
var (
	ErrNotFound = errors.New("task not found")
	ErrConflict = errors.New("task title already exists")
)
```

Notice: `ErrNotFound` does not say "404". Choosing the HTTP status is the handler's job.

## Repository

**What it is for:** the only place that knows how data is stored. Replacing memory with PostgreSQL means writing a new repository, with no change to the service or handlers.

`internal/repository/memory.go`:

```go
package repository

import (
	"context"
	"sync"

	"belajar-gin-app/internal/domain"
)

type MemoryTaskRepo struct {
	mu    sync.Mutex
	next  int
	tasks map[int]domain.Task
}

func NewMemoryTaskRepo() *MemoryTaskRepo {
	return &MemoryTaskRepo{next: 1, tasks: map[int]domain.Task{}}
}

func (r *MemoryTaskRepo) FindByID(
	ctx context.Context, id int,
) (domain.Task, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	t, ok := r.tasks[id]
	if !ok {
		return domain.Task{}, domain.ErrNotFound
	}
	return t, nil
}

func (r *MemoryTaskRepo) ExistsByTitle(
	ctx context.Context, title string,
) (bool, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, t := range r.tasks {
		if t.Title == title {
			return true, nil
		}
	}
	return false, nil
}

func (r *MemoryTaskRepo) Insert(
	ctx context.Context, t domain.Task,
) (domain.Task, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	t.ID = r.next
	r.next++
	r.tasks[t.ID] = t
	return t, nil
}
```

Every method takes a `context.Context` as its first parameter, so database queries can later be cancelled when the client leaves (see the [Context, Goroutines & Timeouts chapter](#gin--context)). This in-memory repository ignores it, but the signature is ready.

## Service and the interface on the consumer side

**What it is for:** putting business rules in one place that can be tested without HTTP and without a database.

`internal/service/task.go`:

```go
package service

import (
	"context"

	"belajar-gin-app/internal/domain"
)

// interface lives on the consumer side (service)
type TaskRepository interface {
	FindByID(ctx context.Context, id int) (domain.Task, error)
	ExistsByTitle(ctx context.Context, title string) (bool, error)
	Insert(ctx context.Context, t domain.Task) (domain.Task, error)
}

type TaskService struct {
	repo TaskRepository
}

func NewTaskService(repo TaskRepository) *TaskService {
	return &TaskService{repo: repo}
}

func (s *TaskService) Get(
	ctx context.Context, id int,
) (domain.Task, error) {
	return s.repo.FindByID(ctx, id)
}

func (s *TaskService) Create(
	ctx context.Context, title string,
) (domain.Task, error) {
	exists, err := s.repo.ExistsByTitle(ctx, title)
	if err != nil {
		return domain.Task{}, err
	}
	if exists {
		return domain.Task{}, domain.ErrConflict
	}
	return s.repo.Insert(ctx, domain.Task{Title: title})
}
```

Look at where `TaskRepository` is written: **in the service package**, on the side that uses it, not in the repository package. This is a Go habit: *"accept interfaces, return structs"*.

- The interface only contains methods the service really uses, so it is small and easy to fake.
- `repository.MemoryTaskRepo` does not need to know the interface exists. It satisfies it automatically because the methods match.
- `NewTaskService` accepts an interface but returns `*TaskService` (a concrete struct).

The rule "titles must be unique" lives in the service, not the handler. If another entry point appears someday (say a Kafka consumer), the rule applies there too.

## Handler with dependencies

**What it is for:** handlers need the service. Instead of a global variable, we store the service in a struct and make the handlers methods.

`internal/handler/task.go`:

```go
package handler

import (
	"context"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

// interface lives on the consumer side (handler)
type TaskService interface {
	Get(ctx context.Context, id int) (domain.Task, error)
	Create(ctx context.Context, title string) (domain.Task, error)
}

type TaskHandler struct {
	svc TaskService
}

func NewTaskHandler(svc TaskService) *TaskHandler {
	return &TaskHandler{svc: svc}
}

type createTaskRequest struct {
	Title string `json:"title" binding:"required,min=3,max=100"`
}

func (h *TaskHandler) Get(c *gin.Context) {
	id, err := strconv.Atoi(c.Param("id"))
	if err != nil {
		c.JSON(http.StatusBadRequest,
			gin.H{"error": "id must be a number"})
		return
	}
	task, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		respondError(c, err)
		return
	}
	c.JSON(http.StatusOK, task)
}

func (h *TaskHandler) Create(c *gin.Context) {
	var req createTaskRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest,
			gin.H{"error": "invalid data"})
		return
	}
	task, err := h.svc.Create(c.Request.Context(), req.Title)
	if err != nil {
		respondError(c, err)
		return
	}
	c.JSON(http.StatusCreated, task)
}
```

The patterns used:

- `TaskHandler` holds its dependency (`svc`). Methods like `h.Get` match `gin.HandlerFunc`, so they can be attached to a route directly: `v1.GET("/tasks/:id", h.Task.Get)`.
- The `TaskService` interface is written in the handler package, again on the consumer side. In handler tests we just build a fake service.
- The handler passes `c.Request.Context()` to the service, not `c` itself.
- Bad input (id not a number, invalid JSON) is answered with `400` right in the handler. Validation details are in [Golang Gin Validation](#gin-validation--pengantar).

## Where errors are mapped to HTTP statuses

**What it is for:** one place that decides "this error becomes which status", so all endpoints are consistent and internal errors do not leak to clients.

`internal/handler/errors.go`:

```go
package handler

import (
	"errors"
	"log"
	"net/http"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

// the only place business errors become HTTP statuses
func respondError(c *gin.Context, err error) {
	switch {
	case errors.Is(err, domain.ErrNotFound):
		c.JSON(http.StatusNotFound, gin.H{"error": err.Error()})
	case errors.Is(err, domain.ErrConflict):
		c.JSON(http.StatusConflict, gin.H{"error": err.Error()})
	default:
		log.Printf("unexpected error: %v", err)
		c.JSON(http.StatusInternalServerError,
			gin.H{"error": "something went wrong"})
	}
}
```

| Error from the service | Status | Body |
| --- | --- | --- |
| `domain.ErrNotFound` | 404 | the error message |
| `domain.ErrConflict` | 409 | the error message |
| anything else | 500 | `something went wrong` (the real message only goes to the log) |

`errors.Is` is used because a service may wrap errors with `fmt.Errorf("...: %w", err)`. For a tidier approach with a central middleware, see the [Error Handling chapter](#gin--error-handling).

## Router

**What it is for:** all routes gathered in one function, so they are easy to read and easy to use in tests.

`internal/handler/router.go`:

```go
package handler

import "github.com/gin-gonic/gin"

type Handlers struct {
	Task *TaskHandler
}

func NewRouter(h Handlers) *gin.Engine {
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())

	r.GET("/healthz", func(c *gin.Context) {
		c.JSON(200, gin.H{"status": "ok"})
	})

	v1 := r.Group("/api/v1")
	{
		v1.GET("/tasks/:id", h.Task.Get)
		v1.POST("/tasks", h.Task.Create)
	}
	return r
}
```

`NewRouter` receives all handlers through the `Handlers` struct. When a new resource appears, add one field. The function does not call `Run`, so tests can use it directly (see the [Testing chapter](#gin--testing)). The `/api/v1` group leaves room for the next API version.

## Config

**What it is for:** the address, mode, and timeouts change between environments. Read once at the start, then passed to whatever needs it.

`internal/config/config.go`:

```go
package config

import (
	"os"
	"time"
)

type Config struct {
	Addr            string
	GinMode         string
	ShutdownTimeout time.Duration
}

func Load() Config {
	return Config{
		Addr:            getenv("ADDR", ":8080"),
		GinMode:         getenv("GIN_MODE", "release"),
		ShutdownTimeout: 10 * time.Second,
	}
}

func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}
```

For bigger projects this part can be replaced by a config library or a `.env` file. The shape stays the same: one struct, read in `main`.

## main: wiring everything

**What it is for:** the only place that knows every concrete implementation. This is where dependencies are connected (*constructor injection*).

`cmd/api/main.go`:

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/config"
	"belajar-gin-app/internal/handler"
	"belajar-gin-app/internal/repository"
	"belajar-gin-app/internal/service"
)

func main() {
	cfg := config.Load()
	gin.SetMode(cfg.GinMode)

	// wire from the bottom up
	repo := repository.NewMemoryTaskRepo()
	taskSvc := service.NewTaskService(repo)
	taskHandler := handler.NewTaskHandler(taskSvc)
	router := handler.NewRouter(handler.Handlers{Task: taskHandler})

	srv := &http.Server{
		Addr:              cfg.Addr,
		Handler:           router,
		ReadHeaderTimeout: 5 * time.Second,
	}

	ctx, stop := signal.NotifyContext(
		context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	sctx, cancel := context.WithTimeout(
		context.Background(), cfg.ShutdownTimeout)
	defer cancel()
	_ = srv.Shutdown(sctx)
}
```

Wiring goes from the bottom up: repository → service → handler → router. There are no global variables and no `init()` quietly configuring something. To move to PostgreSQL, one line changes here: `repository.NewMemoryTaskRepo()` is replaced by a new repository. Server details (timeouts, graceful shutdown) are in the [Server chapter](#gin--server).

```anim
{
  "title": "main wires from the bottom up: repository, service, handler, router",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "router", "label": "router"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "`repo`"},
    {"from": "svc", "to": "h", "label": "`taskSvc`"},
    {"from": "h", "to": "router", "label": "`taskHandler`"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "`main` builds the bottom layer first: `repository.NewMemoryTaskRepo()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "The repository goes into the service through its constructor: `service.NewTaskService(repo)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "taskSvc"}, "text": "The service goes into the handler: `handler.NewTaskHandler(taskSvc)`."},
    {"nodes": ["router"], "edges": ["h>router"], "token": {"edge": "h>router", "label": "taskHandler"}, "text": "The handler goes into the router: `handler.NewRouter(...)`; there are no global variables."},
    {"nodes": ["repo"], "text": "Moving to PostgreSQL? One line changes: `repository.NewMemoryTaskRepo()` is replaced by a new repository."}
  ]
}
```

## Test result

Started with `ADDR=:18905 ./api`, then tested with `curl`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `POST /api/v1/tasks` `{"title":"learn gin"}` | 201 | `{"id":1,"title":"learn gin","done":false}` |
| `POST /api/v1/tasks` `{"title":"learn gin"}` (second time) | 409 | `{"error":"task title already exists"}` |
| `GET /api/v1/tasks/1` | 200 | `{"id":1,"title":"learn gin","done":false}` |
| `GET /api/v1/tasks/9` | 404 | `{"error":"task not found"}` |
| `GET /api/v1/tasks/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /api/v1/tasks` `{"title":"a"}` | 400 | `{"error":"invalid data"}` |

## Tests per layer

**What it is for:** each layer is tested with a fake of the layer below it, so tests are fast and focused.

| Layer under test | Fake used | How |
| --- | --- | --- |
| handler | fake `TaskService` | `httptest` + `router.ServeHTTP` |
| service | fake `TaskRepository` | call the methods directly, no Gin |
| repository | a real database (or equivalent) | integration test |

A handler test example: the fake service returns a given error, and we check the resulting status.

`internal/handler/task_test.go`:

```go
package handler

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

type fakeService struct{ err error }

func (f fakeService) Get(
	ctx context.Context, id int,
) (domain.Task, error) {
	return domain.Task{ID: id, Title: "x"}, f.err
}

func (f fakeService) Create(
	ctx context.Context, title string,
) (domain.Task, error) {
	return domain.Task{ID: 1, Title: title}, f.err
}

func TestGetMapsErrors(t *testing.T) {
	gin.SetMode(gin.TestMode)
	tests := []struct {
		name   string
		err    error
		status int
	}{
		{"ok", nil, 200},
		{"not found", domain.ErrNotFound, 404},
		{"conflict", domain.ErrConflict, 409},
		{"other", context.DeadlineExceeded, 500},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			r := NewRouter(Handlers{
				Task: NewTaskHandler(fakeService{err: tc.err}),
			})
			w := httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(
				http.MethodGet, "/api/v1/tasks/1", nil))
			if w.Code != tc.status {
				t.Errorf("status = %d, want %d", w.Code, tc.status)
			}
		})
	}
}
```

```text
--- PASS: TestGetMapsErrors (0.00s)
    --- PASS: TestGetMapsErrors/ok (0.00s)
    --- PASS: TestGetMapsErrors/not_found (0.00s)
    --- PASS: TestGetMapsErrors/conflict (0.00s)
    --- PASS: TestGetMapsErrors/other (0.00s)
PASS
ok  	belajar-gin-app/internal/handler	0.004s
```

This test needs no real service, no real repository, and no database. A fuller discussion of testing is in the [Testing chapter](#gin--testing).

## Do not be too dogmatic

The structure above is a tool, not a rule. A few guidelines:

- **Small API:** a handler calling the repository directly is fine too. Add a service once business rules appear that deserve their own tests.
- **Do not create interfaces "just in case".** Create one when there are two implementations (real and fake), or when you want to cut a dependency between packages.
- **Do not leak HTTP types into the service.** `*gin.Context` belongs only in the handler package and middleware.
- **Do not leak database types into the handler.** A handler should not know about `sql.ErrNoRows`; the repository translates it into `domain.ErrNotFound`.
- **Separate request structs from domain structs** once their shapes start to differ (for example `createTaskRequest` has no `ID`).

The full version of this structure, with middleware, pagination, and tests, is in the [Full Template chapter](#gin--template).

## Summary

| Topic | Where |
| --- | --- |
| Data types and business errors | `internal/domain` |
| Business rules | `internal/service` |
| Data access | `internal/repository` |
| Requests, responses, HTTP statuses | `internal/handler` |
| Error to status mapping | one function in `internal/handler` |
| All routes | `NewRouter(handlers)` |
| Dependency wiring | `cmd/api/main.go` |
| Config | `internal/config`, read once in `main` |
| Interfaces | written on the consumer side |

**In short:** the handler deals with HTTP, the service with business rules, the repository with data. Interfaces are written on the consumer side, dependencies are wired in `main` through constructors, and business errors are mapped to HTTP statuses in one place.
