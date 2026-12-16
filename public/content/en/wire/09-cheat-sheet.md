A quick-lookup summary of Google Wire syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every `wire_gen.go` snippet and error message on this page is real output from `wire` v0.7.0 with Go 1.26. Unimportant code is shortened to `...`, and the package name in error messages is replaced with `app`.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Writing a constructor (provider)",
      "hint": "func New... · (T, func(), error)",
      "q": "What does the constructor do?",
      "options": [
        {
          "label": "Never fails and opens no connection",
          "hint": "func NewX(dep) *X",
          "cards": [
            "Provider shapes / Plain ★"
          ]
        },
        {
          "label": "Can fail, but needs no closing",
          "hint": "(T, error)",
          "cards": [
            "Provider shapes / Can fail (T, error) ★"
          ]
        },
        {
          "label": "Cannot fail, but must be closed",
          "hint": "(T, func())",
          "cards": [
            "Provider shapes / With cleanup (T, func())"
          ]
        },
        {
          "label": "Can fail and must be closed",
          "hint": "(T, func(), error)",
          "cards": [
            "Provider shapes / Fail + cleanup (T, func(), error) ★"
          ]
        },
        {
          "label": "Just crash on failure",
          "hint": "panic(err)",
          "cards": [
            "Provider shapes / Panic on failure"
          ]
        },
        {
          "label": "Compare all provider shapes",
          "hint": "(T, error) · (T, func()) · panic",
          "cards": [
            "Provider shapes / Plain ★",
            "Provider shapes / Can fail (T, error) ★",
            "Provider shapes / With cleanup (T, func())",
            "Provider shapes / Fail + cleanup (T, func(), error) ★",
            "Provider shapes / Panic on failure"
          ]
        }
      ]
    },
    {
      "label": "Writing the connecting function (injector)",
      "hint": "wire.Build · return nil · (T, func(), error)",
      "q": "What does the injector need?",
      "options": [
        {
          "label": "Simple, no errors",
          "hint": "wire.Build · return nil · panic(wire.Build)",
          "cards": [
            "Injector shapes / Return a zero value ★",
            "Injector shapes / panic(wire.Build(...))"
          ]
        },
        {
          "label": "Some provider can fail",
          "hint": "(T, error) + wire.Build",
          "cards": [
            "Injector shapes / (T, error)"
          ]
        },
        {
          "label": "Some connection must be closed",
          "hint": "(T, func(), error) + wire.Build",
          "cards": [
            "Injector shapes / (T, func(), error) ★"
          ]
        },
        {
          "label": "Needs a context or outside values",
          "hint": "ctx context.Context + wire.Build",
          "cards": [
            "Injector shapes / With context & parameters"
          ]
        }
      ]
    },
    {
      "label": "Organizing many providers",
      "hint": "wire.NewSet · wire.Build",
      "q": "How do you want to organize them?",
      "options": [
        {
          "label": "Small app, list everything in one place",
          "hint": "wire.Build",
          "cards": [
            "Grouping providers / Directly in wire.Build"
          ]
        },
        {
          "label": "Grouped by layer (repository, service, handler)",
          "hint": "wire.NewSet · RepositorySet · ServiceSet",
          "cards": [
            "Grouping providers / One set per layer"
          ]
        },
        {
          "label": "Grouped by feature",
          "hint": "wire.NewSet · UserSet",
          "cards": [
            "Grouping providers / One set per feature ★"
          ]
        },
        {
          "label": "Many injectors share the same base",
          "hint": "wire.NewSet(InfraSet, UserSet)",
          "cards": [
            "Grouping providers / Sets inside sets"
          ]
        }
      ]
    },
    {
      "label": "Using interfaces",
      "hint": "wire.Bind · new(Interface) · new(*Impl)",
      "q": "Which situation is it?",
      "options": [
        {
          "label": "Bind an interface to its struct",
          "hint": "wire.Bind(new(I), new(*Impl))",
          "cards": [
            "Interfaces / wire.Bind ★"
          ]
        },
        {
          "label": "The struct must stay private to the package",
          "hint": "func NewX() Interface",
          "cards": [
            "Interfaces / Provider returns the interface"
          ]
        },
        {
          "label": "One struct used as two interfaces",
          "hint": "wire.Bind · new(*Impl)",
          "cards": [
            "Interfaces / One struct, two interfaces"
          ]
        },
        {
          "label": "Accept a standard library interface (e.g. http.Handler)",
          "hint": "wire.Bind · http.Handler",
          "cards": [
            "Interfaces / Standard library interface"
          ]
        }
      ]
    },
    {
      "label": "Filling a struct",
      "hint": "wire.Struct · \"*\" · wire:\"-\"",
      "q": "Does the struct have logic when created?",
      "options": [
        {
          "label": "Yes, validation, defaults or private fields",
          "hint": "func NewX(...) *X",
          "cards": [
            "Structs without a constructor / Plain constructor"
          ]
        },
        {
          "label": "No, Wire may fill the fields directly",
          "hint": "wire.Struct · \"*\" · wire:\"-\"",
          "q": "Which fields does Wire fill?",
          "options": [
            {
              "label": "Only some fields that I name",
              "hint": "wire.Struct(new(T), \"A\", \"B\")",
              "cards": [
                "Structs without a constructor / wire.Struct with named fields"
              ]
            },
            {
              "label": "All fields, the struct only holds dependencies",
              "hint": "wire.Struct(new(T), \"*\")",
              "cards": [
                "Structs without a constructor / wire.Struct \"*\" ★"
              ]
            },
            {
              "label": "Almost all, except internal fields",
              "hint": "wire.Struct \"*\" + wire:\"-\"",
              "cards": [
                "Structs without a constructor / \"*\" + wire:\"-\" tag"
              ]
            }
          ]
        },
        {
          "label": "The constructor has many parameters (5 or more)",
          "hint": "Options struct + wire.Struct \"*\"",
          "cards": [
            "Structs without a constructor / Options struct"
          ]
        }
      ]
    },
    {
      "label": "Providing fixed values",
      "hint": "wire.Value · wire.InterfaceValue",
      "q": "Where does the value come from?",
      "options": [
        {
          "label": "A plain constant",
          "hint": "wire.Value",
          "cards": [
            "Fixed values / wire.Value ★"
          ]
        },
        {
          "label": "Computed from env or a file",
          "hint": "func NewX() T",
          "cards": [
            "Fixed values / Provider function"
          ]
        },
        {
          "label": "Only known at runtime",
          "hint": "parameter injector",
          "cards": [
            "Fixed values / Injector parameter"
          ]
        },
        {
          "label": "A fixed value for an interface (e.g. os.Stdout)",
          "hint": "wire.InterfaceValue",
          "cards": [
            "Fixed values / wire.InterfaceValue"
          ]
        }
      ]
    },
    {
      "label": "Splitting a config or two values of the same type",
      "hint": "wire.FieldsOf · named type",
      "q": "Which problem is it?",
      "options": [
        {
          "label": "A large config whose parts go to different providers",
          "hint": "wire.FieldsOf · *Config",
          "q": "How much do you want to take?",
          "options": [
            {
              "label": "Pass the whole config as is",
              "hint": "*Config",
              "cards": [
                "Parts of a config / The whole *Config"
              ]
            },
            {
              "label": "Take just some fields",
              "hint": "wire.FieldsOf",
              "cards": [
                "Parts of a config / wire.FieldsOf ★"
              ]
            },
            {
              "label": "Fields need processing first",
              "hint": "func XOf(cfg *Config) T",
              "cards": [
                "Parts of a config / Small provider per field"
              ]
            }
          ]
        },
        {
          "label": "Two values of the same type (two strings, two databases)",
          "hint": "named type · struct pembungkus",
          "q": "What are the values like?",
          "options": [
            {
              "label": "I want to see the error first",
              "hint": "host string, port string",
              "cards": [
                "Same type / Two string parameters (rejected)"
              ]
            },
            {
              "label": "Simple values (string, int, duration)",
              "hint": "type Host string",
              "cards": [
                "Same type / Named types ★"
              ]
            },
            {
              "label": "Two connections or clients of the same type",
              "hint": "type PrimaryDB struct{ *sql.DB }",
              "cards": [
                "Same type / Wrapper structs ★"
              ]
            },
            {
              "label": "Values that always travel together",
              "hint": "type ServerOptions struct",
              "cards": [
                "Same type / One options struct"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Running Wire",
      "hint": "wire · wire check · wire diff",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Create the first injector file",
          "hint": "//go:build wireinject · wire.Build",
          "cards": [
            "Generate & check / Injector file with a build tag ★"
          ]
        },
        {
          "label": "Generate the wire_gen.go code",
          "hint": "wire · wire ./... · go generate",
          "q": "How many packages?",
          "options": [
            {
              "label": "Just one package",
              "hint": "wire",
              "cards": [
                "Generate & check / wire"
              ]
            },
            {
              "label": "Many packages (server, worker, CLI)",
              "hint": "wire ./...",
              "cards": [
                "Generate & check / wire ./..."
              ]
            },
            {
              "label": "Automatically with go generate for the whole project",
              "hint": "go generate ./...",
              "cards": [
                "Generate & check / go generate ./... ★"
              ]
            }
          ]
        },
        {
          "label": "Checking the graph",
          "hint": "wire check · wire diff",
          "q": "What is the check for?",
          "options": [
            {
              "label": "Quick check that the graph is still valid",
              "hint": "wire check ./...",
              "cards": [
                "Generate & check / wire check ./..."
              ]
            },
            {
              "label": "In CI, fail if wire_gen.go is out of date",
              "hint": "wire diff ./...",
              "cards": [
                "Generate & check / wire diff ./... ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Testing code",
      "hint": "NewFake... · wire.Bind · wire.NewSet",
      "q": "What kind of test?",
      "options": [
        {
          "label": "A plain unit test",
          "hint": "NewX(NewFakeRepo())",
          "cards": [
            "Testing / Plain unit test without Wire ★"
          ]
        },
        {
          "label": "Integration test of handler and service with fakes",
          "hint": "Initialize... + wire.Build",
          "cards": [
            "Testing / Test injector with a parameter"
          ]
        },
        {
          "label": "Many tests sharing the same fake graph",
          "hint": "TestSet · wire.Bind · NewFake...",
          "cards": [
            "Testing / Test set with a different Bind"
          ]
        }
      ]
    }
  ]
}
```

## Types used

```go
type DatabaseConfig struct{ DSN string }
type ServerConfig struct{ Addr string }

type Config struct {
	Database DatabaseConfig
	Server   ServerConfig
}

type User struct {
	ID   int
	Name string
}

type UserRepository interface {
	FindByID(ctx context.Context, id int) (User, error)
}

type UserRepositoryImpl struct{ db *sql.DB }

func (r *UserRepositoryImpl) FindByID(ctx context.Context, id int) (User, error) { ... }

type UserService struct{ repo UserRepository }
type UserHandler struct{ svc *UserService } // has a ServeHTTP method

type App struct {
	Server *http.Server
	DB     *sql.DB
}

func LoadConfig() (*Config, error) { ... }
func NewDB(cfg DatabaseConfig) (*sql.DB, func(), error) { ... } // cleanup = db.Close
func NewUserRepository(db *sql.DB) *UserRepositoryImpl { ... }
func NewUserService(repo UserRepository) *UserService { ... }
func NewUserHandler(svc *UserService) *UserHandler { ... }
func NewServer(cfg ServerConfig, h *UserHandler) *http.Server { ... }

// the user feature set, used in many cards (sets and Bind are explained below)
var UserSet = wire.NewSet(
	NewUserRepository,
	wire.Bind(new(UserRepository), new(*UserRepositoryImpl)),
	NewUserService,
	NewUserHandler,
)
```

Each card shows the provider or injector you write, followed by a `// wire_gen.go:` comment with the code Wire generates. Injectors always live in a file that starts with `//go:build wireinject` (see the "Generate & check" section).

## Provider shapes

**What it's for:** writing constructors Wire can use, from ones that never fail (services, handlers) to ones that open a connection (database, Redis) and must be closed when the app stops.

**Input:** `dbCfg` = `DatabaseConfig`, `addr` = the Redis address (string).

<div class="versions">

#### Plain ★

A provider is an ordinary function. **Parameters** = what it needs, **return value** = what it provides.

- Wire only looks at the parameter and return **types**. Function and parameter names do not matter.
- Variable names in `wire_gen.go` come from the type name: `*UserRepositoryImpl` becomes `userRepositoryImpl`.
- Wire works out the call order itself: dependencies are built first.

**Use it when:** building services, handlers, or repositories that do not open connections and cannot fail.

**Watch out:** the second return value may only be `error` or `func()`. A `(*Thing, bool)` function is rejected with `wrong signature for provider NewThing: second return type is bool; must be error or func()`.

```go
func NewUserService(
	repo UserRepository,
) *UserService {
	return &UserService{repo: repo}
}

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// userService :=
//   NewUserService(userRepositoryImpl)
// userHandler :=
//   NewUserHandler(userService)
```

#### Can fail (T, error) ★

When a provider returns an `error`, Wire adds an `if err != nil` check right after the call.

- On error the injector stops and returns that error. Later providers are not called.
- On success the injector returns `nil` as the error at the end.

**Use it when:** reading config, parsing a URL, or building something that can fail but does not need closing.

**Watch out:** the injector must return an `error` too. Otherwise Wire refuses with `inject InitializeServer: provider for *database/sql.DB returns error but injection not allowed to fail`.

```go
func NewDB(
	cfg DatabaseConfig,
) (*sql.DB, error) {
	return sql.Open("postgres", cfg.DSN)
}

// wire_gen.go:
// db, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, err
// }
// ...
// return server, nil
```

#### With cleanup (T, func())

A second `func()` return value is a **cleanup**: a function that closes the resource. Wire merges every cleanup into one function that the injector returns.

- Wire never calls the cleanup for you. You call it, usually with `defer cleanup()` in `main`.

**Use it when:** a resource needs closing but creating it cannot fail, such as a Redis client (`redis.NewClient` returns no error).

**Watch out:**

- The injector must return a `func()` too. Otherwise: `inject InitializeRedis: provider for *github.com/redis/go-redis/v9.Client returns cleanup but injection does not return cleanup function`.
- The type must be exactly `func()`. `func() error` is rejected: `second return type is func() error; must be error or func()`.

```go
func NewRedis(
	addr string,
) (*redis.Client, func()) {
	rdb := redis.NewClient(
		&redis.Options{Addr: addr},
	)
	return rdb, func() { rdb.Close() }
}

// wire_gen.go:
// client, cleanup := NewRedis(addr)
// return client, func() {
// 	cleanup()
// }
```

#### Fail + cleanup (T, func(), error) ★

The two previous shapes combined. The order must be **value, cleanup, error**.

- If this provider fails, the injector returns the error right away. The failing provider's cleanup is **not** called, so return `nil` for it.
- If a **later** provider fails, Wire first calls the cleanups it already has, then returns the error (see the `(T, func(), error)` injector card).

**Use it when:** databases, message broker connections, or files. This is the standard shape for resources.

**Watch out:** on the error path, close whatever you already opened inside the provider yourself before `return nil, nil, err`.

```go
func NewDB(
	cfg DatabaseConfig,
) (*sql.DB, func(), error) {
	db, err := sql.Open("postgres", cfg.DSN)
	if err != nil {
		return nil, nil, err
	}
	return db, func() { db.Close() }, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, nil, err
// }
// ...
// return server, func() {
// 	cleanup()
// }, nil
```

#### Panic on failure

The provider hides the error behind a `panic`, so to Wire it is a plain provider. The injector needs no `error` return.

**Use it when:** small scripts or tests where crashing straight away is fine.

**Watch out:** in a real app the program dies with a stack trace instead of a clean error message, and existing cleanups are not called. Returning an `error` is better.

```go
func NewDB(cfg DatabaseConfig) *sql.DB {
	db, err := sql.Open("postgres", cfg.DSN)
	if err != nil {
		panic(err)
	}
	return db
}

// wire_gen.go:
// db := NewDB(dbCfg)
```

</div>

**Recommendation:** the plain shape for services and handlers, `(T, error)` for things that can fail, and `(T, func(), error)` for resources that must be closed. Details in [Providers & Injectors](#wire--provider-injector) and [Errors, Cleanup & Injector Parameters](#wire--error-cleanup).

## Injector shapes

**What it's for:** writing an empty function whose body Wire generates, such as `InitializeServer`, called once in `main` to assemble the whole app.

**Input:** `db` = `*sql.DB`, `dbCfg` = `DatabaseConfig`, `srvCfg` = `ServerConfig`, `ctx` = `context.Context`.

<div class="versions">

#### Return a zero value ★

An injector is a function that calls `wire.Build(...)` with a list of providers. When you run `wire`, the whole body is replaced with code that calls the providers one by one.

- `return nil` is only there so the file compiles. The value is never used.
- The injector's **parameters** are inputs. Its **return type** decides what has to be built.

**Use it when:** almost always. This is the most common shape in the Wire docs.

**Watch out:** this file must start with `//go:build wireinject`. Without it, the function clashes with the version in `wire_gen.go` (see the "Generate & check" section).

```go
func InitializeHandler(
	db *sql.DB,
) *UserHandler {
	wire.Build(UserSet)
	return nil
}

// wire_gen.go:
// func InitializeHandler(db *sql.DB)
//   *UserHandler {
// 	userRepositoryImpl :=
// 	  NewUserRepository(db)
// 	userService :=
// 	  NewUserService(userRepositoryImpl)
// 	userHandler :=
// 	  NewUserHandler(userService)
// 	return userHandler
// }
```

#### panic(wire.Build(...))

The short form: wrap `wire.Build` in `panic`, so no `return` is needed. The generated code is **identical** to the `return nil` version.

**Use it when:** the zero value of the return type is long to write, such as a large struct or an injector with three return values.

**Watch out:** the panic never runs, because the injector file is not part of the build (it has the `wireinject` tag). Do not put any other code in the function; Wire replaces all of it.

```go
func InitializeHandler(
	db *sql.DB,
) *UserHandler {
	panic(wire.Build(UserSet))
}

// wire_gen.go: identical to the return nil
// version
```

#### (T, error)

Required when any provider returns an `error`. Here `NewDB` has the shape `(*sql.DB, error)`.

- Every provider that can fail gets `if err != nil { return nil, err }`.
- At the end the injector returns `server, nil`.

**Use it when:** some providers can fail but none has a cleanup.

**Watch out:** as soon as one provider has a cleanup, the injector must change to `(T, func(), error)`.

```go
func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil
}

// wire_gen.go:
// db, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, err
// }
// ...
// server := NewServer(srvCfg, userHandler)
// return server, nil
```

#### (T, func(), error) ★

The full shape for real apps. Every provider's cleanup is merged into one function.

- Cleanups run in **reverse** order: the last thing built is closed first. Test output: `open db, open repo, close repo, close db`.
- If a provider in the middle fails, the existing cleanups run first (`cleanup2(); cleanup()`), then the injector returns a `nil` cleanup and the error.
- In `main`: `srv, cleanup, err := InitializeServer(dbCfg, srvCfg)`, check `err`, and only then `defer cleanup()`.

**Use it when:** the app's main injector opens a database or other connections.

**Watch out:** do not `defer cleanup()` before checking `err`. On error the cleanup is `nil`, and calling it panics.

```go
func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, nil, err
// }
// ...
// return server, func() {
// 	cleanup()
// }, nil
```

#### With context & parameters

Every injector parameter counts as a provider for its type. So `ctx` is passed automatically to any provider that asks for a `context.Context`.

**Use it when:** a provider needs `ctx` (for example, pinging the database with a timeout), or a value only known at runtime (config, command-line flags).

**Watch out:** two parameters of the same type (say, two `string`s) are rejected with `multiple bindings for string`. See the "Same type" section.

```go
func NewDB(
	ctx context.Context,
	cfg DatabaseConfig,
) (*sql.DB, func(), error) { ... }

func InitializeServer(
	ctx context.Context,
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(ctx, dbCfg)
```

</div>

**Recommendation:** `(T, func(), error)` for the main injector in `main`, with `defer cleanup()` after the error check. Pick `return nil` or `panic(wire.Build(...))` by taste; the output is the same. Details in [Providers & Injectors](#wire--provider-injector).

## Grouping providers

**What it's for:** organising providers so injectors stay short, and one group can be reused by several injectors (HTTP server, worker, tests).

<div class="versions">

#### Directly in wire.Build

Every provider is listed one by one in `wire.Build`. The generated code is **identical** to the versions that use sets. Sets only tidy up the code you write.

**Use it when:** a small app with one injector and a few providers.

**Watch out:** a provider listed directly in `wire.Build` that nothing needs is an error: `inject InitializeServer: unused provider "app.NewLogger"`. Remove it or use its result.

```go
wire.Build(
	NewDB,
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService,
	NewUserHandler,
	NewServer,
)

// wire_gen.go: identical to the set
// versions
```

#### One set per layer

Providers grouped by layer: all repositories in one set, all services in another, and so on.

**Use it when:** the team is used to folders per layer (`repository/`, `service/`, `handler/`), and each set lives in its layer's package.

**Watch out:** adding a feature means editing several sets at once. The generated code is still the same as the other versions.

```go
var RepositorySet = wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
)
var ServiceSet = wire.NewSet(NewUserService)
var HandlerSet = wire.NewSet(NewUserHandler)

wire.Build(
	NewDB,
	RepositorySet,
	ServiceSet,
	HandlerSet,
	NewServer,
)

// wire_gen.go: identical to the direct
// version
```

#### One set per feature ★

One set holds everything a feature needs: repository, interface `Bind`, service, and handler.

- New feature = one new set, then add that set to `wire.Build`.
- Providers inside a set that the injector does not need are **ignored without an error**.

**Use it when:** almost always. One feature, one place to change.

**Watch out:** do not put the same provider in two sets that are used together. Wire refuses with `multiple bindings for *database/sql.DB`, followed by `current:` and `previous:` blocks pointing at both sets.

```go
var UserSet = wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService,
	NewUserHandler,
)

wire.Build(NewDB, UserSet, NewServer)
```

#### Sets inside sets

`wire.NewSet` can contain other sets. For example, an `InfraSet` for connections and an `AppSet` that combines everything.

- `NewLogger` inside `InfraSet` is not needed by anything, so it is not called and causes no error.
- The generated code is still identical to the direct version.

**Use it when:** a large app with many injectors that share the same base.

**Watch out:**

- A set that is completely unused in `wire.Build` is still an error: `unused provider set "LogSet"`.
- Nested sets make duplicate providers easier to add by accident. Read the `previous:` block in the error message to find which set clashes.

```go
var InfraSet = wire.NewSet(NewDB, NewLogger)
var AppSet = wire.NewSet(
	InfraSet,
	UserSet,
	NewServer,
)

wire.Build(AppSet)

// wire_gen.go: identical; NewLogger is not
// called
```

</div>

**Recommendation:** one set per feature (`UserSet`, `OrderSet`), plus one infrastructure set if needed. Details in [Provider Sets](#wire--provider-set).

## Interfaces

**What it's for:** services depend on interfaces so they are easy to mock in tests, but Wire has to be told which struct to use for each interface.

<div class="versions">

#### wire.Bind ★

`wire.Bind(new(Interface), new(*Struct))` means: whenever something needs a `UserRepository`, use the `*UserRepositoryImpl`.

- First argument: a pointer to the interface (`new(UserRepository)`).
- Second argument: the **exact** type the provider returns (`new(*UserRepositoryImpl)` because the provider returns a pointer).
- There is no conversion in `wire_gen.go`. The struct value is passed straight to the interface parameter.

**Use it when:** the standard way. Providers keep returning structs, as is idiomatic in Go.

**Watch out:**

- Without `Bind`: `no provider found for app.UserRepository`, followed by `needed by *app.UserService in provider "NewUserService"`.
- A `Bind` that nothing uses is also an error: `unused interface binding to type app.UserRepository`.
- If the methods use a pointer receiver but the provider returns a value (`UserRepositoryImpl`, not a pointer) and the `Bind` uses `new(UserRepositoryImpl)`, you get `app.UserRepositoryImpl does not implement app.UserRepository`.

```go
wire.NewSet(
	// returns *UserRepositoryImpl
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService, // needs UserRepository
)

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// userService :=
//   NewUserService(userRepositoryImpl)
```

#### Provider returns the interface

The provider returns the interface directly, so no `Bind` is needed. Wire sees the `UserRepository` return type and uses it as is.

**Use it when:** the struct really should not be used outside its package (for example, a small unexported struct).

**Watch out:** other providers that need the concrete struct (`*UserRepositoryImpl`) can no longer get it. The Go convention is "accept interfaces, return structs", so the `Bind` version is usually better.

```go
func NewUserRepository(
	db *sql.DB,
) UserRepository {
	return &UserRepositoryImpl{db: db}
}

// wire_gen.go:
// userRepository := NewUserRepository(db)
```

#### One struct, two interfaces

One struct can be bound to several interfaces. Here `UserRepositoryImpl` also has a `Create` method, so it satisfies both `UserReader` and `UserWriter`.

- `NewUserRepository` is called only **once**. The result goes to both services (tested: called 1 time).

**Use it when:** splitting read and write interfaces, so each service only sees the methods it needs.

**Watch out:** every `Bind` must be used by at least one provider. Otherwise you get an `unused interface binding` error.

```go
type UserReader interface {
	FindByID(
		ctx context.Context,
		id int,
	) (User, error)
}
type UserWriter interface {
	Create(
		ctx context.Context,
		u User,
	) error
}

wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserReader),
		new(*UserRepositoryImpl),
	),
	wire.Bind(
		new(UserWriter),
		new(*UserRepositoryImpl),
	),
	NewReportService, // needs UserReader
	NewSignupService, // needs UserWriter
)

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// reportService :=
//   NewReportService(userRepositoryImpl)
// signupService :=
//   NewSignupService(userRepositoryImpl)
```

#### Standard library interface

`Bind` also works for standard library interfaces such as `http.Handler`. Here `NewServer` takes an `http.Handler` instead of a `*UserHandler`.

**Use it when:** `NewServer` should accept any handler (a router, middleware), not one specific handler.

**Watch out:** `wire.Value(os.Stdout)` does **not** satisfy `io.Writer`. For a fixed value that must be an interface, use `wire.InterfaceValue` (see the "Fixed values" section).

```go
func NewServer(
	cfg ServerConfig,
	h http.Handler,
) *http.Server {
	return &http.Server{
		Addr: cfg.Addr,
		Handler: h,
	}
}

wire.Build(
	UserSet,
	wire.Bind(
		new(http.Handler),
		new(*UserHandler),
	),
	NewServer,
)

// wire_gen.go:
// server := NewServer(cfg, userHandler)
```

</div>

**Recommendation:** providers return structs (pointers), with `wire.Bind` in the feature set. Details in [Binding Interfaces](#wire--binding-interface).

## Structs without a constructor

**What it's for:** filling a struct that only gathers dependencies (such as `App` or an options struct) without writing a constructor yourself.

**Result:** `*App` from the types above.

<div class="versions">

#### Plain constructor

An ordinary `NewApp` function that sets each field. Wire treats it like any other provider.

**Use it when:** the struct has logic at creation time (validation, defaults) or unexported fields.

**Watch out:** every new field means changing `NewApp`'s parameters and body.

```go
func NewApp(
	srv *http.Server,
	db *sql.DB,
) *App {
	return &App{Server: srv, DB: db}
}

// wire_gen.go:
// app := NewApp(server, db)
```

#### wire.Struct with named fields

`wire.Struct(new(App), "Server", "DB")` creates a provider that fills the named fields, with no function of your own.

- `new(App)` provides both `*App` **and** `App`. If the injector returns `App` (not a pointer), you get `app := App{...}` and the error path `return App{}, nil, err`.
- Fields that are not named keep their zero value.

**Use it when:** only some fields come from dependencies.

**Watch out:** field names are written as strings. If a field is renamed, update the string too and run `wire` again.

```go
wire.Struct(new(App), "Server", "DB")

// wire_gen.go:
// app := &App{
// 	Server: server,
// 	DB:     db,
// }
```

#### wire.Struct "*" ★

`"*"` means fill **every** field. The generated code is the same as naming each field.

**Use it when:** structs like `App` that contain nothing but dependencies.

**Watch out:** new fields are filled automatically. If there is no provider for the type, `wire` fails with `no provider found`. Tag fields that must not be filled with `wire:"-"`.

```go
wire.Struct(new(App), "*")

// wire_gen.go:
// app := &App{
// 	Server: server,
// 	DB:     db,
// }
```

#### "*" + wire:"-" tag

Fields tagged `wire:"-"` are skipped by `"*"`. Good for mutexes, internal caches, or fields set later.

**Use it when:** a struct holds dependencies plus a few internal fields.

**Watch out:** a field tagged `wire:"-"` cannot be named directly. `wire.Struct(new(App), "mu")` is rejected with `"mu" is prevented from injecting by wire`.

```go
type App struct {
	Server *http.Server
	DB     *sql.DB
	mu     sync.Mutex `wire:"-"`
}

wire.Struct(new(App), "*")

// wire_gen.go: the mu field is not set
```

#### Options struct

When a constructor has many parameters, gather them in a `ServiceDeps` struct and fill it with `wire.Struct`.

**Use it when:** constructors with five or more parameters, so the parameter order is not confusing.

**Watch out:** dependencies are less visible in the function signature. For two or three parameters, plain parameters are clearer.

```go
type ServiceDeps struct {
	Repo   UserRepository
	Logger *slog.Logger
}

func NewUserService(
	deps ServiceDeps,
) *UserService { ... }

wire.Struct(new(ServiceDeps), "*")

// wire_gen.go:
// serviceDeps := ServiceDeps{
// 	Repo:   userRepositoryImpl,
// 	Logger: logger,
// }
// userService :=
//   NewUserService(serviceDeps)
```

</div>

**Recommendation:** `wire.Struct(new(App), "*")` for structs that only hold dependencies, a plain constructor when there is logic. Details in [Struct Providers, Values & FieldsOf](#wire--struct-value).

## Fixed values

**What it's for:** putting simple values into the graph, such as a timeout, the app name, or `os.Stdout` as the log writer.

**Input:** `Timeout` = `type Timeout time.Duration`, `NewHTTPClient(t Timeout) *http.Client`.

<div class="versions">

#### wire.Value ★

`wire.Value(x)` provides the value `x` for its type. Wire copies the expression into a package-level variable in `wire_gen.go`.

- The value is created **once** when the program starts, then shared by every injector call.

**Use it when:** an obvious constant, such as `Timeout(5 * time.Second)`.

**Watch out:** the expression must be simple. `wire.Value(Secret(os.Getenv("SECRET")))` is rejected with `argument to Value is too complex`. For values that need computing, use a provider function.

```go
wire.Value(Timeout(5 * time.Second))

// wire_gen.go:
// timeout := _wireTimeoutValue
// client := NewHTTPClient(timeout)
// ...
// var (
// 	_wireTimeoutValue = Timeout(5 *
// 	  time.Second)
// )
```

#### Provider function

An ordinary function that returns the value. It is called every time the injector runs.

**Use it when:** the value comes from env, a file, or needs logic (`os.Getenv`, parsing).

**Watch out:** use a named type (`Timeout`), not `time.Duration` directly, so it does not clash with other durations.

```go
func NewTimeout() Timeout {
	return Timeout(5 * time.Second)
}

// wire_gen.go:
// timeout := NewTimeout()
```

#### Injector parameter

The caller of the injector passes the value in. Wire forwards that parameter to whichever provider needs it.

**Use it when:** the value is only known at runtime, for example from a command-line flag or a config already read in `main`.

**Watch out:** parameters no provider uses make the code harder to read. Only add what is really needed.

```go
func InitializeClient(
	t Timeout,
) *http.Client {
	wire.Build(NewHTTPClient)
	return nil
}

// wire_gen.go:
// client := NewHTTPClient(t)
```

#### wire.InterfaceValue

Like `wire.Value`, but the value is provided as an **interface**. Here `os.Stdout` is provided as an `io.Writer` for `NewLogger(w io.Writer)`.

**Use it when:** a provider needs an interface and you want to give it a fixed value, such as `os.Stdout` for logging.

**Watch out:** `wire.Value(os.Stdout)` only provides `*os.File`, not `io.Writer`. The result is `no provider found for io.Writer`, followed by `needed by *log/slog.Logger in provider "NewLogger"`.

```go
wire.InterfaceValue(
	new(io.Writer),
	os.Stdout,
)

// wire_gen.go:
// writer := _wireFileValue
// ...
// var (
// 	_wireFileValue = os.Stdout
// )
```

</div>

**Recommendation:** `wire.Value` for constants, a provider function for values from env, `wire.InterfaceValue` when an interface is needed. Details in [Struct Providers, Values & FieldsOf](#wire--struct-value).

## Parts of a config

**What it's for:** reading config once from a file or env, then giving each constructor only the part it needs (`DatabaseConfig` for the database, `ServerConfig` for the server).

**Input:** `LoadConfig() (*Config, error)` from the types above.

<div class="versions">

#### The whole *Config

Every constructor takes the whole `*Config` and picks out the fields it needs.

**Use it when:** a very small app with little config.

**Watch out:** every constructor depends on the entire config. To test `NewDB` you must build a full `Config`, even though only `DSN` is used.

```go
func NewDB(
	cfg *Config,
) (*sql.DB, func(), error) {
	// uses cfg.Database.DSN
	...
}

// wire_gen.go:
// config, err := LoadConfig()
// ...
// db, cleanup, err := NewDB(config)
```

#### wire.FieldsOf ★

`wire.FieldsOf(new(*Config), "Database", "Server")` turns the `Database` and `Server` fields into providers.

- Use `new(*Config)` because `LoadConfig` returns `*Config`. If the provider returns a value, use `new(Config)`.
- From a `*Config`, Wire can also provide pointers to the fields (`*DatabaseConfig`), generating `databaseConfig := &config.Database`.

**Use it when:** the standard way. Constructors keep taking small types (`DatabaseConfig`) and stay easy to test.

**Watch out:** field names are written as strings. After renaming a field, update the string and run `wire` again.

```go
wire.Build(
	LoadConfig,
	wire.FieldsOf(
		new(*Config),
		"Database",
		"Server",
	),
	NewDB, UserSet, NewServer,
)

// wire_gen.go:
// serverConfig := config.Server
// databaseConfig := config.Database
```

#### Small provider per field

Tiny functions that each return one field. The result is the same as `FieldsOf`, just written by hand.

**Use it when:** the value needs processing first, such as filling in a default when the field is empty.

**Watch out:** one function per field. If all it does is copy the field, `FieldsOf` is shorter.

```go
func DatabaseConfigOf(
	cfg *Config,
) DatabaseConfig {
	return cfg.Database
}
func ServerConfigOf(
	cfg *Config,
) ServerConfig {
	return cfg.Server
}

// wire_gen.go:
// serverConfig := ServerConfigOf(config)
// databaseConfig :=
//   DatabaseConfigOf(config)
```

</div>

**Recommendation:** `wire.FieldsOf` to split the config, small providers when logic is needed. Details in [Struct Providers, Values & FieldsOf](#wire--struct-value).

## Same type

**What it's for:** handling two values of the same Go type, such as host and port (`string`), or a primary and a replica database (`*sql.DB`). Wire picks by type, so the types have to differ.

<div class="versions">

#### Two string parameters (rejected)

Wire cannot tell two `string`s apart, so this provider is rejected outright.

**Use it when:** never. This card shows the error messages you will see.

**Watch out:**

- A provider with two `string` parameters: `provider has multiple parameters of type string`.
- An injector with two `string` parameters: `multiple bindings for string`, with `current: <- argument port to injector function InitializeServer` and `previous: <- argument host ...`.
- Two providers that both return `*sql.DB`: `multiple bindings for *database/sql.DB`.

```go
func NewServer(
	host string,
	port string,
) *http.Server { ... }

// wire: provider has multiple parameters of
// type string
```

#### Named types ★

Create new types from `string`: `Host` and `Port`. To Wire they are different types.

**Use it when:** simple values (strings, ints, durations) that mean different things.

**Watch out:** convert when you use the value, for example `string(host)`.

```go
type Host string
type Port string

func NewServer(
	host Host,
	port Port,
) *http.Server { ... }

// wire_gen.go:
// server := NewServer(host, port)
```

#### Wrapper structs ★

Wrap `*sql.DB` in new structs: `PrimaryDB` and `ReplicaDB`. The `*sql.DB` methods can still be called directly thanks to embedding.

- Cleanup for both connections stays correct: if `NewReplicaDB` fails, the primary's `cleanup()` runs first.

**Use it when:** two connections or clients of the same type (primary/replica databases, two Redis clients).

**Watch out:** when calling a function that needs the real `*sql.DB`, pass the field: `w.DB`.

```go
type PrimaryDB struct{ *sql.DB }
type ReplicaDB struct{ *sql.DB }

func NewPrimaryDB() (
	PrimaryDB,
	func(),
	error,
) { ... }
func NewReplicaDB() (
	ReplicaDB,
	func(),
	error,
) { ... }
func NewUserRepo(
	w PrimaryDB,
	r ReplicaDB,
) *UserRepo { ... }

// wire_gen.go:
// primaryDB, cleanup, err := NewPrimaryDB()
// ...
// replicaDB, cleanup2, err :=
//   NewReplicaDB()
// if err != nil {
// 	cleanup()
// 	return nil, nil, err
// }
// userRepo := NewUserRepo(primaryDB,
//   replicaDB)
```

#### One options struct

Gather the same-typed values into one struct and pass that struct as a single parameter.

**Use it when:** the values are always used together, like a server's host and port.

**Watch out:** there can only be one `ServerOptions` in the graph. With two servers, make two options types.

```go
type ServerOptions struct {
	Host string
	Port string
}

func NewServer(
	opt ServerOptions,
) *http.Server { ... }

// wire_gen.go:
// server := NewServer(opt)
```

</div>

**Recommendation:** named types for simple values, wrapper structs for connections. Details in [Duplicate Types, Error Messages & Syntax Summary](#wire--kesalahan-checklist).

## Generate & check

**What it's for:** creating `wire_gen.go` from the injector file, regenerating it after providers change, and making sure in CI that `wire_gen.go` is not out of date.

<div class="versions">

#### Injector file with a build tag ★

The injector file starts with `//go:build wireinject`. This means only `wire` reads it; `go build` leaves it out.

- The `wire_gen.go` that Wire writes starts with `//go:build !wireinject`, the opposite. So exactly one version of `InitializeServer` is ever compiled.
- Before `wire` has run for the first time, `go build` fails with `undefined: app.InitializeServer`.

**Use it when:** always. The file is usually called `wire.go`.

**Watch out:** without the build tag, `go build` fails: `InitializeServer redeclared in this block` and `other declaration of InitializeServer`.

```go
//go:build wireinject

package app

import "github.com/google/wire"

func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}
```

#### wire

Run `wire` in the folder of the package that holds the injector. Wire writes `wire_gen.go` into the same folder.

- File header: `// Code generated by Wire. DO NOT EDIT.`, then `//go:generate go run -mod=mod github.com/google/wire/cmd/wire` and `//go:build !wireinject`.

**Use it when:** creating an injector for the first time, or working on a single package.

**Watch out:** never edit `wire_gen.go` by hand. Your changes are lost the next time `wire` runs.

```bash
go install github.com/google/wire/cmd/wire@latest

cd internal/app
wire
# wire: example.com/myapp/internal/app:
# wrote .../internal/app/wire_gen.go
```

#### wire ./...

From the module root, `wire ./...` processes every package that has an injector in one go.

**Use it when:** several packages have injectors (server, worker, CLI).

**Watch out:** if one package fails, the output ends with `wire: at least one generate failure`. Read the lines above it for the package and the faulty line.

```bash
wire ./...
```

#### go generate ./... ★

`wire_gen.go` contains a `//go:generate` line, so `go generate ./...` reruns Wire for every package.

**Use it when:** every time a provider or injector changes. The team does not need to remember a Wire-specific command.

**Watch out:** the `//go:generate` line only exists after `wire` has run once. For a new injector, run `wire` once first.

```bash
go generate ./...
```

#### wire check ./...

Checks that the injectors are valid (every provider exists, nothing clashes) without writing any files.

- With a broken injector: `inject InitializeServer: no provider found for *net/http.Server, output of injector`, then exit code 1.
- `wire show ./app` lists the contents of every set and the injectors, which helps when hunting for a provider.

**Use it when:** you want a quick check that the graph is still correct.

**Watch out:** `wire check` does **not** detect a stale `wire_gen.go`. After changing `NewUserHandler`'s signature, `wire check` still exits 0, while `go build` fails with `not enough arguments in call to NewUserHandler`.

```bash
wire check ./...
```

#### wire diff ./... ★

Compares the existing `wire_gen.go` with freshly generated output. Exit code 1 when they differ, 0 when they match.

Example output after `NewUserHandler` gets a new parameter:

- `-	userHandler := NewUserHandler(userService)`
- `+	userHandler := NewUserHandler(userService, srvCfg)`

**Use it when:** in CI, so a pull request that forgot to run `go generate` fails straight away.

**Watch out:** `wire diff` only compares; it does not fix anything. Run `go generate ./...` and commit `wire_gen.go`.

```bash
wire diff ./... || {
  echo "run go generate ./...";
  exit 1;
}
```

</div>

**Recommendation:** `go generate ./...` whenever providers change, `wire diff ./...` in CI. Commit `wire_gen.go` to the repository. Details in [What Is Wire & Dependency Injection](#wire--pengantar) and [Duplicate Types, Error Messages & Syntax Summary](#wire--kesalahan-checklist).

## Testing

**What it's for:** testing services and handlers with a fake repository, with or without Wire.

**Input:** `FakeUserRepository` = a fake struct with a `FindByID` method, `NewFakeUserRepository() *FakeUserRepository`.

<div class="versions">

#### Plain unit test without Wire ★

Wire only generates code that calls constructors. In tests, call the constructors yourself with fakes.

**Use it when:** almost every unit test. The test code is clear and needs no extra `wire_gen.go`.

**Watch out:** if a constructor has many dependencies, the test gets long. That is a sign the constructor is too big, not a sign you need Wire in tests.

```go
func TestUserService(t *testing.T) {
	svc := NewUserService(
		NewFakeUserRepository(),
	)
	// ... call svc and check the result
}
```

#### Test injector with a parameter

A test-only injector that takes a `UserRepository` as a parameter. Wire builds the rest.

**Use it when:** integration-testing handler + service with a fake created inside the test.

**Watch out:** this injector still needs the `wireinject` build tag and its own `wire_gen.go`, like any injector.

```go
func InitializeTestHandler(
	repo UserRepository,
) *UserHandler {
	wire.Build(
		NewUserService,
		NewUserHandler,
	)
	return nil
}

// wire_gen.go:
// userService := NewUserService(repo)
```

#### Test set with a different Bind

A separate set that binds `UserRepository` to `*FakeUserRepository` instead of the real implementation.

**Use it when:** many tests need the same graph with fakes.

**Watch out:** do not combine `UserSet` with a new `Bind` to override it. Wire does not allow overrides: `multiple bindings for app.UserRepository`, with `previous:` pointing at `provider set "UserSet"`. Make a separate test set without `UserSet`.

```go
var TestSet = wire.NewSet(
	NewFakeUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*FakeUserRepository),
	),
	NewUserService,
	NewUserHandler,
)

// wire_gen.go:
// fakeUserRepository :=
//   NewFakeUserRepository()
// userService :=
//   NewUserService(fakeUserRepository)
```

</div>

**Recommendation:** unit tests without Wire. Use a test injector only for integration tests that need the full graph. Details in [Binding Interfaces](#wire--binding-interface) and [Simple Template](#wire--template-simple).
