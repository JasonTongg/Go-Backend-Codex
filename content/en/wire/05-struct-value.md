So far, every provider has been a function you write yourself. But some cases come up often, and writing a function for them feels like a waste of time. For these, Wire offers a few **markers** (special functions used inside `wire.Build` or `wire.NewSet`):

| Marker | Problem it solves |
| --- | --- |
| `wire.Struct` | a constructor that only copies its parameters into struct fields |
| `wire.Value`, `wire.InterfaceValue` | you need a fixed value, for example a 5-second timeout |
| `wire.FieldsOf` | you need one part of a big struct, for example the `Database` part of a config |

## `wire.Struct`: a struct provider without a constructor

Many constructors only copy their parameters into fields, with no other logic. `wire.Struct` makes Wire fill those fields itself, so you don't need to write the constructor.

```go
type Handlers struct {
	User  *UserController
	Order *OrderController
}

// without wire.Struct, you would have to write:
// func NewHandlers(u *UserController, o *OrderController) *Handlers { ... }

var Set = wire.NewSet(
	NewUserController,
	NewOrderController,
	wire.Struct(new(Handlers), "User", "Order"), // fill the named fields
)
```

You name the fields to fill (`"User"`, `"Order"`). If you want every field filled, use `"*"`:

```go
wire.Struct(new(Handlers), "*") // fill ALL fields
```

The code Wire generates looks roughly like this:

```go
handlers := &Handlers{
	User:  userController,
	Order: orderController,
}
```

Things to know:

- **It provides two types at once.** `wire.Struct(new(S), ...)` provides both `S` and `*S` (the pointer version). The injector can ask for either one.
- **Fields that are not named are left empty** (zero value).
- **Every filled field needs a provider** for its type. And there can't be two filled fields of the same type, because Wire picks by type.

### Excluding fields with the `wire:"-"` tag

Sometimes a field must not be filled by Wire, for example a `sync.Mutex` (a lock for concurrent access). Give it the `wire:"-"` tag:

```go
type UserService struct {
	Repo  UserRepository
	Cache *redis.Client
	mu    sync.Mutex `wire:"-"` // not filled by Wire even when using "*"
}

wire.Struct(new(UserService), "*")
```

With `"*"`, Wire fills `Repo` and `Cache`, but skips `mu`.

**Note:** naming a field tagged `wire:"-"` directly, for example `wire.Struct(new(UserService), "mu")`, is an error.

### The "options struct" pattern

The problem: a constructor with many parameters, for example `NewOrderService(db, cache, logger, clock)`. Every time there is a new dependency, the function signature changes.

Wire's official guidance suggests: gather all dependencies into one struct, and let Wire fill it with `wire.Struct`:

```go
type ServiceDeps struct {
	DB     *sql.DB
	Cache  *redis.Client
	Logger *slog.Logger
	Clock  Clock
}

func NewOrderService(d ServiceDeps) *OrderService { ... }

var Set = wire.NewSet(
	wire.Struct(new(ServiceDeps), "*"),
	NewOrderService,
)
```

Now, when there's a new dependency, you just add one field to `ServiceDeps`. The signature of `NewOrderService` doesn't change.

## `wire.Value`: fixed values

Sometimes what you need is not the result of a function, but a fixed value. For example, a 5-second timeout for an HTTP client. Instead of writing a provider `func NewTimeout() Timeout { return ... }`, use `wire.Value`:

```go
type Timeout time.Duration

func InitializeClient() *http.Client {
	wire.Build(
		wire.Value(Timeout(5*time.Second)),
		NewHTTPClient, // needs Timeout
	)
	return nil
}
```

Why a separate `Timeout` type, rather than plain `time.Duration`? Because Wire picks by type. A dedicated type makes it clear this value is a timeout, and it won't clash with other `time.Duration` values in the app.

Generated output:

```go
func InitializeClient() *http.Client {
	timeout := _wireTimeoutValue
	client := NewHTTPClient(timeout)
	return client
}

var (
	_wireTimeoutValue = Timeout(5 * time.Second)
)
```

Things to know:

- **It is computed only once.** The expression in `wire.Value` is copied into a package-level variable (see `_wireTimeoutValue`), and computed **one time** when the package loads.
- **It cannot call functions or receive from channels.** `wire.Value(time.Now())` or `wire.Value(os.Getenv("X"))` is rejected with the error `argument to Value is too complex`. For values like that, write a normal provider.

## `wire.InterfaceValue`: values for interface types

The problem: `wire.Value(os.Stdin)` provides its real type, `*os.File`. If a provider needs an `io.Reader` (an interface), Wire won't match them. Use `wire.InterfaceValue` to provide a value as an interface:

```go
func InitializeApp() *App {
	wire.Build(
		wire.InterfaceValue(new(io.Reader), os.Stdin),
		wire.InterfaceValue(new(io.Writer), os.Stdout),
		NewApp, // needs io.Reader and io.Writer
	)
	return nil
}
```

Meaning: "provide `os.Stdin` as an `io.Reader`, and `os.Stdout` as an `io.Writer`".

## `wire.FieldsOf`: struct fields as providers

The problem: you have one provider that returns a big struct, for example a `Config` containing `Database`, `Server`, and `Redis` parts. But `NewDB` only needs the `Database` part, and `NewServer` only needs the `Server` part.

Instead of handing the whole config to every constructor, `wire.FieldsOf` splits the struct: each named field becomes its own provider.

```go
type Config struct {
	Database DatabaseConfig
	Server   ServerConfig
	Redis    RedisConfig
}

func LoadConfig() (*Config, error) { ... }

func NewDB(c DatabaseConfig) (*sql.DB, error)       { ... }
func NewServer(c ServerConfig, h http.Handler) *http.Server { ... }

func InitializeServer() (*http.Server, error) {
	wire.Build(
		LoadConfig,
		wire.FieldsOf(new(*Config), "Database", "Server"),
		NewDB,
		NewServer,
		// ...
	)
	return nil, nil
}
```

Generated output:

```go
config, err := LoadConfig()
if err != nil {
	return nil, err
}
databaseConfig := config.Database
serverConfig := config.Server
```

Things to know:

- **The first argument follows the type the provider returns.** `LoadConfig` returns `*Config`, so you write `new(*Config)`. If the provider returns `Config` (not a pointer), write `new(Config)`.
- **Pointer bonus.** If the provider supplies a pointer to the struct (`new(*Config)`), Wire also provides pointers to its fields (for example `*DatabaseConfig`).
- **Why it's useful:** each constructor receives only the part it really needs. `NewDB` doesn't need to know there is a Redis or Server config.

## Summary

| Marker | Provides | Used when |
| --- | --- | --- |
| `wire.Struct(new(S), "A", "B")` | `S` and `*S` | the constructor only fills fields |
| `wire.Struct(new(S), "*")` | `S` and `*S` | filling all fields (except `wire:"-"`) |
| `wire.Value(expr)` | the type of `expr` | a fixed value without function calls |
| `wire.InterfaceValue(new(I), expr)` | interface `I` | a fixed value as an interface |
| `wire.FieldsOf(new(S), "A")` | the type of field `A` | splitting a config struct into parts |
