This chapter covers how to arrange folders and code so an API stays tidy once it has dozens of endpoints. There is no single required structure. What follows is a simple, widely used arrangement: **handler, service, repository**.

The example is a small task API, run and tested with Fiber v2.52.9. The module is named `learn-fiber-app`.

## Three layers

**What it is for:** keeping HTTP code, business rules, and database access from mixing in one handler function. As a result the business rules can be tested without HTTP, and the database can be swapped without touching the handlers.

| Layer | Job | Must not |
| --- | --- | --- |
| **handler** | read the request (params, body), validate input, call the service, write the response | contain business rules, call the database directly |
| **service** | business rules (for example "titles must be unique"), combining several repositories | know about `*fiber.Ctx`, HTTP statuses, or JSON |
| **repository** | read and write data (SQL, Redis, memory) | contain business rules |

Calls go one way: handler → service → repository. A lower layer never imports a higher one.

One extra package, **domain**, holds data types and business errors (`Task`, `ErrNotFound`). Every layer may import it.

## Folder layout

**What it is for:** giving every kind of code a clear home, so newcomers know where to look.

```text
learn-fiber-app/
  go.mod
  cmd/
    api/
      main.go          ← assembles everything, starts the server
  internal/
    config/
      config.go        ← reads the environment
    domain/
      task.go          ← data types and business errors
    repository/
      memory.go        ← storage (here: memory)
    service/
      task.go          ← business rules
      task_test.go
    handler/
      router.go        ← NewApp: middleware and all routes
      task.go          ← task endpoint handlers
      errors.go        ← ErrorHandler: errors to HTTP statuses
      task_test.go
```

Notes:

- `cmd/api/main.go`: one folder per program. If a worker appears later, add `cmd/worker/`.
- `internal/`: a Go rule. Packages inside cannot be imported from other modules, so our code is safe from accidental use.
- Start small. For an API with 3 endpoints, one `handler` package with one file per resource is enough. Split further only when it really feels cramped.

## Domain: types and business errors

**What it is for:** business errors such as "not found" are defined once, then used by the repository, service, and handler without any of them knowing about HTTP.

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

Note: `ErrNotFound` does not say "404". Choosing the HTTP status is the job of the `ErrorHandler`.

## Repository

**What it is for:** the only place that knows how data is stored. Replacing memory with PostgreSQL means writing a new repository, with no change to the service or handlers.

`internal/repository/memory.go`:

```go
package repository

import (
	"context"
	"sync"

	"learn-fiber-app/internal/domain"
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

Every method takes a `context.Context` as its first parameter, so database queries can later be cancelled when time runs out (see [the Context, Goroutines & Timeouts chapter](#fiber--context)). This in-memory repository ignores it, but the signature is ready.

## Service and the interface on the consumer side

**What it is for:** putting business rules in one place that can be tested without HTTP and without a database.

`internal/service/task.go`:

```go
package service

import (
	"context"

	"learn-fiber-app/internal/domain"
)

// interface written on the consumer side (service)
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

- The interface holds only the methods the service really uses, so it is small and easy to fake.
- `repository.MemoryTaskRepo` does not need to know the interface exists. It satisfies it automatically because the methods match.
- `NewTaskService` accepts an interface but returns `*TaskService` (a concrete struct).

The "titles must be unique" rule lives in the service, not the handler. If another entry point appears someday (a Kafka consumer, say), the rule applies there too.

## Handler with dependencies

**What it is for:** handlers need the service. Instead of a global variable, we keep the service in a struct and make the handlers methods.

`internal/handler/task.go`:

```go
package handler

import (
	"context"

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"

	"learn-fiber-app/internal/domain"
)

// interface written on the consumer side (handler)
type TaskService interface {
	Get(ctx context.Context, id int) (domain.Task, error)
	Create(ctx context.Context, title string) (domain.Task, error)
}

type TaskHandler struct {
	svc      TaskService
	validate *validator.Validate
}

func NewTaskHandler(svc TaskService) *TaskHandler {
	return &TaskHandler{svc: svc, validate: validator.New()}
}

type createTaskRequest struct {
	Title string `json:"title" validate:"required,min=3,max=100"`
}

func (h *TaskHandler) Get(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "id must be a number")
	}
	task, err := h.svc.Get(c.UserContext(), id)
	if err != nil {
		return err
	}
	return c.JSON(task)
}

func (h *TaskHandler) Create(c *fiber.Ctx) error {
	var req createTaskRequest
	if err := c.BodyParser(&req); err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "invalid data")
	}
	if err := h.validate.Struct(req); err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "invalid data")
	}
	task, err := h.svc.Create(c.UserContext(), req.Title)
	if err != nil {
		return err
	}
	return c.Status(fiber.StatusCreated).JSON(task)
}
```

Patterns used:

- `TaskHandler` holds its dependencies (`svc` and `validate`). A method such as `h.Get` has type `func(*fiber.Ctx) error`, the same as `fiber.Handler`, so it can be attached to a route directly: `v1.Get("/tasks/:id", h.Task.Get)`.
- The `TaskService` interface is written in the handler package, again on the consumer side. In handler tests we just build a fake service.
- The handler passes `c.UserContext()` to the service, not `c` itself: a `*fiber.Ctx` only lives while the handler runs and is reused by other requests, so it must not travel to lower layers (see [the Context, Goroutines & Timeouts chapter](#fiber--context)).
- Handlers **return errors** and do not write error JSON themselves. Bad input is answered with `fiber.NewError(400, ...)`, and errors from the service are returned as they are. Everything is translated in one place, see the next section.
- The validator is built once in `NewTaskHandler` and reused. Validation details are in [Golang Fiber Validation](#validation--pengantar).

## Where errors are mapped to HTTP statuses

**What it is for:** one place that decides "this error becomes which status", so all endpoints are consistent and internal errors do not leak to the client.

In Fiber that place is the `ErrorHandler` in `fiber.Config`. `internal/handler/errors.go`:

```go
package handler

import (
	"errors"
	"log"

	"github.com/gofiber/fiber/v2"

	"learn-fiber-app/internal/domain"
)

// the only place errors become HTTP statuses
func ErrorHandler(c *fiber.Ctx, err error) error {
	var fe *fiber.Error
	switch {
	case errors.Is(err, domain.ErrNotFound):
		return c.Status(fiber.StatusNotFound).
			JSON(fiber.Map{"error": err.Error()})
	case errors.Is(err, domain.ErrConflict):
		return c.Status(fiber.StatusConflict).
			JSON(fiber.Map{"error": err.Error()})
	case errors.As(err, &fe):
		return c.Status(fe.Code).
			JSON(fiber.Map{"error": fe.Message})
	default:
		log.Printf("unexpected error: %v", err)
		return c.Status(fiber.StatusInternalServerError).
			JSON(fiber.Map{"error": "something went wrong"})
	}
}
```

| Returned error | Status | Body |
| --- | --- | --- |
| `domain.ErrNotFound` | 404 | its message |
| `domain.ErrConflict` | 409 | its message |
| `*fiber.Error` (for example from `fiber.NewError(400, ...)`) | the code in that error | the `Message` of that error |
| anything else | 500 | `something went wrong` (the real message only goes to the log) |

`errors.Is` is used because the service may wrap errors with `fmt.Errorf("...: %w", err)`. The order of the `case`s matters: business errors are checked first, `*fiber.Error` second, and `default` last as a safety net. This approach is covered fully in [the Error Handling chapter](#fiber--error-handling).

## The app and router

**What it is for:** all middleware and routes gathered in one function, so they are easy to read and easy to use in tests.

`internal/handler/router.go`:

```go
package handler

import (
	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/logger"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

type Handlers struct {
	Task *TaskHandler
}

func NewApp(h Handlers) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
		ErrorHandler:          ErrorHandler,
	})
	app.Use(recover.New(), logger.New())

	app.Get("/healthz", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"status": "ok"})
	})

	v1 := app.Group("/api/v1")
	v1.Get("/tasks/:id", h.Task.Get)
	v1.Post("/tasks", h.Task.Create)
	return app
}
```

`NewApp` receives all handlers through the `Handlers` struct. When a new resource appears, add one field. The function does not call `Listen`, so tests can use it directly (see [the Testing chapter](#fiber--testing)). The `ErrorHandler` is installed here, so tests that use `NewApp` also test the error mapping. The `/api/v1` group prepares room for future API versions.

## Config

**What it is for:** addresses and timeouts change between environments. Read them once at the start, then pass them to whoever needs them.

`internal/config/config.go`:

```go
package config

import (
	"os"
	"time"
)

type Config struct {
	Addr            string
	ShutdownTimeout time.Duration
}

func Load() Config {
	return Config{
		Addr:            getenv("ADDR", ":8080"),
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

For a bigger project this can be replaced by a config library or a `.env` file. The shape stays the same: one struct, read in `main`.

## main: wiring everything

**What it is for:** the only place that knows every concrete implementation. This is where dependencies are connected (*constructor injection*).

`cmd/api/main.go`:

```go
package main

import (
	"context"
	"log"
	"os/signal"
	"syscall"

	"learn-fiber-app/internal/config"
	"learn-fiber-app/internal/handler"
	"learn-fiber-app/internal/repository"
	"learn-fiber-app/internal/service"
)

func main() {
	cfg := config.Load()

	// assemble from the bottom up
	repo := repository.NewMemoryTaskRepo()
	taskSvc := service.NewTaskService(repo)
	taskHandler := handler.NewTaskHandler(taskSvc)
	app := handler.NewApp(handler.Handlers{Task: taskHandler})

	ctx, stop := signal.NotifyContext(
		context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	go func() {
		if err := app.Listen(cfg.Addr); err != nil {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	_ = app.ShutdownWithTimeout(cfg.ShutdownTimeout)
}
```

Assembly goes from the bottom up: repository → service → handler → app. There are no global variables and no `init()` quietly configuring things. To move to PostgreSQL, one line changes here: `repository.NewMemoryTaskRepo()` is replaced by a new repository. This `main` is deliberately short. Connection timeouts, health checks, and trusted proxies are in [the Server chapter](#fiber--server).

```anim
{
  "title": "main wires from the bottom up: repository, service, handler, app",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "app", "label": "app"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "`repo`"},
    {"from": "svc", "to": "h", "label": "`taskSvc`"},
    {"from": "h", "to": "app", "label": "`taskHandler`"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "`main` builds the bottom layer first: `repository.NewMemoryTaskRepo()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "The repository goes into the service through its constructor: `service.NewTaskService(repo)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "taskSvc"}, "text": "The service goes into the handler: `handler.NewTaskHandler(taskSvc)`."},
    {"nodes": ["app"], "edges": ["h>app"], "token": {"edge": "h>app", "label": "taskHandler"}, "text": "The handler goes into the app: `handler.NewApp(...)`; there are no global variables."},
    {"nodes": ["repo"], "text": "Moving to PostgreSQL? One line changes: `repository.NewMemoryTaskRepo()` is replaced by a new repository."}
  ]
}
```

## Experiment results

Run with `ADDR=:18930 ./api`, then tested with `curl`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `POST /api/v1/tasks` `{"title":"learn fiber"}` | 201 | `{"id":1,"title":"learn fiber","done":false}` |
| `POST /api/v1/tasks` `{"title":"learn fiber"}` (second time) | 409 | `{"error":"task title already exists"}` |
| `GET /api/v1/tasks/1` | 200 | `{"id":1,"title":"learn fiber","done":false}` |
| `GET /api/v1/tasks/9` | 404 | `{"error":"task not found"}` |
| `GET /api/v1/tasks/abc` | 400 | `{"error":"id must be a number"}` |
| `POST /api/v1/tasks` `{"title":"a"}` | 400 | `{"error":"invalid data"}` |
| `POST /api/v1/tasks` `{bad` (broken JSON) | 400 | `{"error":"invalid data"}` |

## Tests per layer

**What it is for:** each layer is tested with a fake of the layer below it, so tests are fast and focused.

| Layer under test | Fake used | How |
| --- | --- | --- |
| handler | fake `TaskService` | `httptest` + `app.Test` |
| service | fake `TaskRepository` | call methods directly, no Fiber |
| repository | a real database (or equivalent) | integration test |

A handler test example: the fake service returns a specific error, and we check the status that comes out.

`internal/handler/task_test.go`:

```go
package handler

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"

	"learn-fiber-app/internal/domain"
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
			app := NewApp(Handlers{
				Task: NewTaskHandler(fakeService{err: tc.err}),
			})
			req := httptest.NewRequest(
				http.MethodGet, "/api/v1/tasks/1", nil)
			resp, err := app.Test(req)
			if err != nil {
				t.Fatal(err)
			}
			if resp.StatusCode != tc.status {
				t.Errorf("status = %d, want %d",
					resp.StatusCode, tc.status)
			}
		})
	}
}
```

A service test example, with no Fiber and no HTTP at all. `internal/service/task_test.go`:

```go
package service

import (
	"context"
	"errors"
	"testing"

	"learn-fiber-app/internal/domain"
)

type fakeRepo struct{ exists bool }

func (f fakeRepo) FindByID(
	ctx context.Context, id int,
) (domain.Task, error) {
	return domain.Task{}, domain.ErrNotFound
}

func (f fakeRepo) ExistsByTitle(
	ctx context.Context, title string,
) (bool, error) {
	return f.exists, nil
}

func (f fakeRepo) Insert(
	ctx context.Context, t domain.Task,
) (domain.Task, error) {
	t.ID = 1
	return t, nil
}

func TestCreateRejectsDuplicate(t *testing.T) {
	svc := NewTaskService(fakeRepo{exists: true})
	_, err := svc.Create(context.Background(), "learn fiber")
	if !errors.Is(err, domain.ErrConflict) {
		t.Errorf("err = %v, want ErrConflict", err)
	}

	svc = NewTaskService(fakeRepo{exists: false})
	task, err := svc.Create(context.Background(), "learn fiber")
	if err != nil || task.ID != 1 {
		t.Errorf("task = %+v, err = %v", task, err)
	}
}
```

```text
ok  	learn-fiber-app/internal/handler	0.004s
ok  	learn-fiber-app/internal/service	0.002s
```

These two tests need no real repository or database. Because `NewApp` installs `logger.New()`, the handler tests also print one log line per request to the test output. It does not affect the result. If it feels noisy, make the logger middleware switchable through a `NewApp` parameter. More complete testing coverage is in [the Testing chapter](#fiber--testing).

## Do not be too dogmatic

The structure above is a tool, not a rule. A few guidelines:

- **Small API:** a handler that calls the repository directly is fine too. Add a service once business rules appear that deserve their own tests.
- **Do not create interfaces "just in case".** Create an interface when there are two implementations (real and fake), or when you want to break a dependency between packages.
- **Do not leak HTTP types into the service.** `*fiber.Ctx` belongs only in the handler package and middleware. Besides being untidy, `*fiber.Ctx` is reused after the handler returns, so keeping it in a service or goroutine is a bug.
- **Do not leak database types into the handler.** A handler should not know about `sql.ErrNoRows`; the repository translates it into `domain.ErrNotFound`.
- **Separate request structs from domain structs** when their shapes start to differ (for example `createTaskRequest` has no `ID`).

The complete version of this structure, with middleware, pagination, and tests, is in [the Full Template chapter](#fiber--template).

## Summary

| Topic | Where |
| --- | --- |
| Data types and business errors | `internal/domain` |
| Business rules | `internal/service` |
| Data access | `internal/repository` |
| Request, response | `internal/handler` |
| Mapping errors to statuses | `ErrorHandler` in `fiber.Config` |
| Middleware and all routes | `NewApp(handlers)` |
| Dependency wiring | `cmd/api/main.go` |
| Config | `internal/config`, read once in `main` |
| Interfaces | written on the consumer side |

**In short:** handlers deal with HTTP, services with business rules, repositories with data. Interfaces are written on the consumer side, dependencies are wired in `main` through constructors, and errors are mapped to HTTP statuses in a single `ErrorHandler`.
