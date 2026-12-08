Imagine an app with 30 providers. If you list every one of them in `wire.Build`, the list is very long. It is even more of a hassle when two injectors (say one for the HTTP server and one for a worker) use almost the same providers: you'd have to write the list twice.

The fix: a **provider set**, a named group of providers created with `wire.NewSet`. Think of one box holding several providers. In `wire.Build`, you just mention the box's name.

- One set can be used in several injectors.
- One set can contain other sets.

## `wire.NewSet`

Example: all repository providers are grouped in the `repository` package, and all service providers in the `service` package.

```go
package repository

import "github.com/google/wire"

var Set = wire.NewSet(
	NewUserRepository,
	NewOrderRepository,
)
```

```go
package service

var Set = wire.NewSet(
	NewUserService,
	NewOrderService,
)
```

In the injector, just mention the set name. One line, `repository.Set`, stands for all the repository providers:

```go
func InitializeServer() (*http.Server, error) {
	wire.Build(
		config.Load,
		database.NewDB,
		repository.Set,
		service.Set,
		controller.Set,
		NewRouter,
		NewServer,
	)
	return nil, nil
}
```

If you add a new repository later, you just add it to `repository.Set`. The injector doesn't need to change.

## Sets inside sets

A set can contain other sets. Example: one set per feature (user, order), plus one big `AppSet` that combines them all.

```go
var UserSet = wire.NewSet(
	repository.NewUserRepository,
	service.NewUserService,
	controller.NewUserController,
)

var OrderSet = wire.NewSet(
	repository.NewOrderRepository,
	service.NewOrderService,
	controller.NewOrderController,
)

var AppSet = wire.NewSet(
	UserSet,
	OrderSet,
	NewRouter,
)
```

`wire.NewSet` can mix: providers, other sets, `wire.Bind`, `wire.Struct`, `wire.Value`, `wire.InterfaceValue`, and `wire.FieldsOf`. (All of these are covered in the next chapters.)

## Provider set rules

- **A set must be declared at package level**, meaning outside any function: `var X = wire.NewSet(...)`. Not inside a function.
- **A set may be "incomplete".** For example, `repository.Set` needs `*sql.DB`, but `*sql.DB` is not in that set. That's fine. Wire only checks completeness when the set is used in `wire.Build`, and at that point `*sql.DB` can come from another provider.
- **There cannot be two providers for the same type** once all sets are merged. Example: `UserSet` and `AppSet` both include `NewDB`. The result is the error `multiple bindings for *sql.DB`. The fix: put shared providers (like `NewDB`) in **one** set only.
- **Unused providers.** If listed directly in `wire.Build` and unused, it is an error. If inside a set, an unused provider is **not** an error. But if **nothing** in the whole set is used, it is still an error (`unused provider set`).

## How to organize sets

There are several ways to group providers. Pick the one that matches your project's folder structure:

| Pattern | Example | Good for |
| --- | --- | --- |
| per layer | `repository.Set`, `service.Set`, `controller.Set` | CRUD apps with a folder per layer |
| per feature/domain | `user.Set`, `order.Set`, `payment.Set` | large apps with a folder per feature |
| infrastructure | `InfraSet = wire.NewSet(NewDB, NewRedis, NewLogger)` | shared connections |

An example per-feature set that also contains interface bindings. `wire.Bind` here means "if something needs this interface, give it this struct". The full explanation is in the Binding Interfaces chapter.

```go
var userSet = wire.NewSet(
	repository.NewUserRepository,
	wire.Bind(new(repository.UserRepository), new(*repository.UserRepositoryImpl)),
	service.NewUserService,
	wire.Bind(new(service.UserService), new(*service.UserServiceImpl)),
	controller.NewUserController,
	wire.Bind(new(controller.UserController), new(*controller.UserControllerImpl)),
)
```

## Provider sets in libraries (advanced, fine to skip for now)

This section only matters if you build a **library** that exports a provider set for others to use. The problem: if that set's contents change, users' code may suddenly fail to generate. Wire's official guidance:

- **Safe:** replacing a provider with another one that has the same output type, or removing a dependency.
- **Unsafe:**
  - adding a new output type to the set. It can clash with the user's own provider for the same type.
  - adding a new dependency the user does not provide yet. Their injector would be missing an ingredient.
- **Advice:** keep library sets as small as possible. Don't include providers for common types like `*sql.DB` or `*http.Client`, because users most likely already have their own provider for those types.
