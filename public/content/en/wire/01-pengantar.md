Wire (`github.com/google/wire`) is a tool for **dependency injection** (DI) in Go. Wire works through **code generation**: you write a list of constructors, and the `wire` command writes a plain Go file (`wire_gen.go`) for you that calls those constructors in the right order.

If "dependency injection" is a new term, don't worry. The section below explains it from scratch.

**Used for:** assembling an application with many layers (config → database → repository → service → controller → router `*fiber.App`) without writing that assembly code by hand.

> **Project status:** Google has marked the `google/wire` repository as *no longer maintained*. The tool still works (the last version is v0.7.0) and is still widely used. Wire's output is plain Go code, so the application does not need Wire while it runs. If you stop using Wire one day, you just maintain `wire_gen.go` by hand like normal code.

## What dependencies and dependency injection are

A **dependency** is "something a piece of code needs in order to work". Examples in a shop app:

- `UserService` needs a `UserRepository` to read user data from the database.
- `UserRepository` needs a database connection (`*sql.DB`).
- The database connection needs config (address, user, password).

So `UserRepository` is a dependency of `UserService`, and `*sql.DB` is a dependency of `UserRepository`.

There are two ways a service can get its dependencies:

| | Way 1: build it yourself inside | Way 2: receive it from outside (DI) |
| --- | --- | --- |
| Picture | the service creates its own repository inside its constructor | the repository is passed in as a constructor parameter: `NewUserService(repo)` |
| Swapping in a fake repository for tests | hard, you must change the service code | easy, just pass a fake repository |
| Sharing one database connection | hard, each part may open its own connection | easy, one connection is passed to everyone who needs it |

**Dependency injection** is way 2: each part **receives** what it needs through parameters, instead of creating it itself.

An analogy: a cook (the service) doesn't go shopping. The ingredients (repository, database) are prepared and handed to them. As a result, if you want to try the recipe with different ingredients (for example a fake database for tests), you don't have to change the cook.

## The problem Wire solves

DI has one consequence: **someone has to create all the parts and connect them** in the right order. Usually this happens in `main.go`. Without a DI tool, it looks like this:

```go
func main() {
	cfg := config.Load()
	db := database.NewDB(cfg)
	validate := validator.New()

	userRepo := repository.NewUserRepository(db)
	userService := service.NewUserService(userRepo, validate)
	userController := controller.NewUserController(userService)

	orderRepo := repository.NewOrderRepository(db)
	orderService := service.NewOrderService(orderRepo, userRepo, validate)
	orderController := controller.NewOrderController(orderService)

	router := app.NewRouter(userController, orderController)
	log.Fatal(router.Listen(cfg.Addr))
}
```

`app.NewRouter` registers every route and returns a `*fiber.App`. In Fiber, `*fiber.App` is both the router and the server, so it is started directly with `Listen`.

Look at the order. `db` must be created before `userRepo`, `userRepo` before `userService`, and so on. It is like building with Lego: the bottom pieces go on first.

The trouble starts as the app grows:

- Every time a constructor gains a parameter (say `NewUserService` now also needs a logger), this code must be changed by hand.
- With dozens of constructors, `main.go` gets long and easy to get out of order.

**With Wire**, you just give it the list of constructors. Wire works out who needs what by itself, then writes code like the above for you. You don't have to manage the order.

## Basic concepts

These four terms will keep coming up in the next chapters:

| Term | Meaning (simple version) | Example |
| --- | --- | --- |
| **Provider** | a plain function that **makes one thing**. Its parameters are the things it needs (dependencies), its return is the thing it makes. Think of a "small factory". | `func NewUserService(repo UserRepository) *UserService` makes a `*UserService`, needs a `UserRepository` |
| **Injector** | a function that produces the **finished product** (for example the server). You only write the function's "header" and the list of providers with `wire.Build(...)`. The function's **body** is written by Wire. | `func InitializeServer() *fiber.App` |
| **Provider set** | a **group of providers** bundled with `wire.NewSet(...)` so they can be reused. Think of one box holding several factories. | one set for all the user-related providers |
| **Binding** | an **extra rule** for Wire, for example "if something needs interface `X`, give it `*Y`" (`wire.Bind`). | "whoever needs `UserRepository` gets `*UserRepositoryImpl`" |

How Wire matches things: **by type**, not by parameter name. If a provider needs `*sql.DB`, Wire looks for another provider that returns `*sql.DB`. The parameter name (`db`, `conn`, or anything else) doesn't matter.

Here is the flow for `UserService`:

```anim
{
  "title": "Wire follows the needs downward, then calls the providers bottom-up",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "svc", "label": "`NewUserService`", "sub": "`*UserService`"},
    {"id": "repo", "label": "`NewUserRepository`", "sub": "`UserRepository`"},
    {"id": "db", "label": "`NewDB`", "sub": "`*sql.DB`"},
    {"id": "cfg", "label": "`config.Load`", "sub": "config"}
  ],
  "edges": [
    {"from": "svc", "to": "repo", "label": "needs"},
    {"from": "repo", "to": "db", "label": "needs"},
    {"from": "db", "to": "cfg", "label": "needs"},
    {"from": "cfg", "to": "db"},
    {"from": "db", "to": "repo"},
    {"from": "repo", "to": "svc"}
  ],
  "steps": [
    {"nodes": ["svc"], "text": "What is asked for: `*UserService`, made by the provider `NewUserService`."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "needs"}, "text": "`NewUserService` needs `UserRepository`; Wire looks for a provider that returns that type."},
    {"nodes": ["db"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "needs"}, "text": "`NewUserRepository` needs `*sql.DB`, which `NewDB` makes."},
    {"nodes": ["cfg"], "edges": ["db>cfg"], "token": {"edge": "db>cfg", "label": "needs"}, "text": "`NewDB` needs config, and `config.Load` needs nothing."},
    {"nodes": ["cfg"], "text": "Wire calls them bottom-up, starting with `config.Load`."},
    {"nodes": ["db"], "edges": ["cfg>db"], "token": {"edge": "cfg>db", "label": "config"}, "text": "The config is given to `NewDB`."},
    {"nodes": ["repo"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "*sql.DB"}, "text": "`*sql.DB` is given to `NewUserRepository`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "`UserRepository` is given to `NewUserService`, and `*UserService` is done."}
  ]
}
```

## Wire vs other DI approaches

Wire is not the only way. The comparison:

| | Wire | Uber `dig` / `fx` | Manual |
| --- | --- | --- | --- |
| When dependencies are assembled | when code is generated (before compiling) | while the program runs (inspecting types at runtime with reflection) | written by hand |
| If a dependency is missing | caught when `wire` runs | caught only when the app starts | caught at compile time |
| Output | plain, readable Go code | an in-memory container | plain Go code |
| Needs an extra step | yes, run `wire` after every change | no | no |
| Good for | medium to large applications | large applications with a lifecycle (fx) | small applications |

**In short:** for a small application with five to ten constructors, assembling by hand in `main.go` is often enough and simpler. Wire starts to pay off when there are many constructors that change often.

## Install

Wire has two parts: the library (used in your code) and the command-line tool (used to generate).

```bash
# 1. library: contains the marker functions wire.Build, wire.NewSet, etc.
go get github.com/google/wire

# 2. command line tool for generating code
go install github.com/google/wire/cmd/wire@latest
```

Make sure the folder `$(go env GOPATH)/bin` is in your `PATH` (so the `wire` command can be run from a terminal), then check:

```bash
wire help
```

## Workflow

1. Write **providers** (plain constructors).
2. Write an **injector** in a file with the `wireinject` build tag (usually named `injector.go` or `wire.go`).
3. Run `wire` in that package's folder.
4. Wire creates the file `wire_gen.go`. This file is committed, and the function inside it is called from `main`.
5. Every time a provider or injector changes, run `wire` again (or `go generate ./...`).

```anim
{
  "title": "The Wire workflow",
  "layout": "flow",
  "nodes": [
    {"id": "prov", "label": "provider", "sub": "plain constructor"},
    {"id": "inj", "label": "injector", "sub": "`wireinject`"},
    {"id": "wire", "label": "`wire`"},
    {"id": "gen", "label": "`wire_gen.go`"},
    {"id": "main", "label": "`main`"}
  ],
  "edges": [
    {"from": "prov", "to": "inj"},
    {"from": "inj", "to": "wire"},
    {"from": "wire", "to": "gen"},
    {"from": "gen", "to": "main"}
  ],
  "steps": [
    {"nodes": ["prov"], "text": "Write the providers, which are plain constructors."},
    {"nodes": ["inj"], "edges": ["prov>inj"], "text": "Write the injector in a file with the `wireinject` build tag, usually `injector.go` or `wire.go`."},
    {"nodes": ["wire"], "edges": ["inj>wire"], "text": "Run `wire` in that package folder."},
    {"nodes": ["gen"], "edges": ["wire>gen"], "text": "Wire creates the file `wire_gen.go`, which is committed too."},
    {"nodes": ["main"], "edges": ["gen>main"], "text": "The function in `wire_gen.go` is called from `main`."},
    {"nodes": ["wire"], "text": "Every time a provider or injector changes, run `wire` again (or `go generate ./...`)."}
  ]
}
```

Details for each step are in the Providers & Injectors chapter.
