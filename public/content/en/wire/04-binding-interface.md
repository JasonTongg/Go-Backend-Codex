An **interface** in Go is a list of methods a type must have, no matter what the actual type is. Example: the `UserRepository` interface only says "must have a `FindByID` method". Any struct with that method can be used as a `UserRepository`, whether it reads from MySQL or just keeps data in memory for tests.

Clean code usually makes a service depend on an **interface**, not on a specific struct. That way, the repository's internals can be swapped without changing the service.

The problem is that Wire can't guess which struct to use for an interface. You have to tell Wire with a **binding**, using `wire.Bind`. A binding is a rule: "if something needs this interface, give it that struct".

## The problem

```go
type UserRepository interface {
	FindByID(ctx context.Context, id int) (User, error)
}

type UserRepositoryImpl struct{ db *sql.DB }

func NewUserRepository(db *sql.DB) *UserRepositoryImpl {
	return &UserRepositoryImpl{db: db}
}

// the service needs the INTERFACE
func NewUserService(repo UserRepository) *UserServiceImpl {
	return &UserServiceImpl{repo: repo}
}
```

Look at the types:

- `NewUserRepository` makes a `*UserRepositoryImpl` (a struct).
- `NewUserService` needs a `UserRepository` (an interface).

We know that `*UserRepositoryImpl` can be used as a `UserRepository`. But to Wire, these are **two different types**. Wire looks for a provider that returns exactly `UserRepository`, doesn't find one, and fails:

```text
inject InitializeServer: no provider found for app.UserRepository
needed by *app.UserServiceImpl in provider "NewUserService"
```

This message means: "nothing provides `UserRepository`, but `NewUserService` needs it".

## `wire.Bind`

The fix is to add a binding:

```go
wire.Bind(new(UserRepository), new(*UserRepositoryImpl))
//        └─ pointer to the interface   └─ pointer to the type the provider provides
```

Meaning: "if something needs `UserRepository`, give it the `*UserRepositoryImpl` value".

Bindings usually go in a provider set, right next to their provider:

```go
var userSet = wire.NewSet(
	NewUserRepository,                                       // provides *UserRepositoryImpl
	wire.Bind(new(UserRepository), new(*UserRepositoryImpl)), // UserRepository ← *UserRepositoryImpl
	NewUserService,
)
```

Now the flow is complete: `NewUserRepository` makes a `*UserRepositoryImpl` → the binding passes it on as a `UserRepository` → `NewUserService` receives it.

Rules for writing `wire.Bind`:

- **First argument:** `new(InterfaceName)`, a pointer to the interface. `new(...)` here is just a way to name a type for Wire.
- **Second argument:** a pointer to the type the provider **actually returns**.
  - The provider returns `*UserRepositoryImpl` → write `new(*UserRepositoryImpl)` (a pointer to a pointer, so there's a `*` inside).
  - The provider returns `UserRepositoryImpl` (not a pointer) → write `new(UserRepositoryImpl)`.
- **The struct's provider must be present** in the same set or the same `wire.Build`. A binding only passes a value on, it doesn't create one.
- **The struct must have every method of the interface.** If not, Wire gives the error `... does not implement ...`.

## Why providers should return structs, not interfaces

Go has a principle, *accept interfaces, return structs*: function parameters should be interfaces, but return values should be structs. This principle fits Wire well:

```go
// ✔ return a concrete struct, binding is set up in the provider set
func NewUserRepository(db *sql.DB) *UserRepositoryImpl

// ✘ return the interface directly
func NewUserRepository(db *sql.DB) UserRepository
```

If the provider returns the interface directly, you indeed don't need `wire.Bind`. But there are downsides:

- The value is only available as that interface. It can't also be available as its real struct, or as another interface.
- As a result, the same struct can't be used for several interfaces. For example, `*UserRepositoryImpl` has methods for reading **and** writing, so it fits both a `UserReader` and a `UserWriter` interface.

If the provider returns the struct, one struct can be bound to several interfaces at once:

```go
wire.NewSet(
	NewUserRepository,
	wire.Bind(new(UserReader), new(*UserRepositoryImpl)),
	wire.Bind(new(UserWriter), new(*UserRepositoryImpl)),
)
```

Wire calls `NewUserRepository` **only once**. The same value is then sent to everything that needs `UserReader` or `UserWriter`.

## Standard library interfaces

The same approach works for Go's built-in interfaces. Example: an `*httprouter.Router` used as an `http.Handler`, because an HTTP server only needs something that can handle requests.

```go
wire.Build(
	NewRouter,                                            // *httprouter.Router
	wire.Bind(new(http.Handler), new(*httprouter.Router)),
	NewServer,                                            // needs http.Handler
)
```

Other examples: `wire.Bind(new(io.Writer), new(*os.File))`, `wire.Bind(new(io.Reader), new(*bytes.Buffer))`.

## Swapping implementations

This is the main benefit of interfaces + bindings: you can swap the repository's internals without touching the service at all. For example, one repository that really uses MySQL, and another that just keeps data in memory (good for tests, since it needs no database).

```go
var mysqlSet = wire.NewSet(
	NewMySQLUserRepository,
	wire.Bind(new(UserRepository), new(*MySQLUserRepository)),
)

var memorySet = wire.NewSet(
	NewMemoryUserRepository,
	wire.Bind(new(UserRepository), new(*MemoryUserRepository)),
)

// the production injector uses mysqlSet, the test injector uses memorySet
```

`UserService` stays exactly the same. The only thing that changes is which set goes into `wire.Build`.

**Note:** if nothing in the injector uses a binding, Wire gives the error `unused interface binding to type …`.

**In short:** the provider makes a struct, and `wire.Bind` tells Wire that this struct may be used as a certain interface.
