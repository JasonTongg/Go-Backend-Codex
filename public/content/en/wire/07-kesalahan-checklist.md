This last chapter covers the problems that come up most often with Wire:

1. two dependencies of the same type,
2. how to read Wire's error messages,
3. variadic providers and forgetting to regenerate,
4. testing,
5. a checklist and a syntax summary.

## Two dependencies of the same type

Remember, Wire matches **by type**, not by parameter name. As a result, two values of the same type can't be told apart. Example: `host` and `port` are both `string`.

```go
func NewServer(host string, port string) *Server // ✘ Wire cannot tell which string is which
```

```text
provider has multiple parameters of type string
```

To Wire, `NewServer` just needs "a string" and "a string". Wire doesn't know which string is the host and which is the port.

**Solution 1: create a new type (named type).** This is the approach the Wire documentation recommends. You give each value a different "label", so their types differ.

```go
type Host string
type Port string

func NewHost(cfg *Config) Host { return Host(cfg.Server.Host) }
func NewPort(cfg *Config) Port { return Port(cfg.Server.Port) }

func NewServer(host Host, port Port) *Server { ... }
```

Now `Host` and `Port` are two different types, so Wire can tell them apart.

Another example: two database connections, one for writing (primary) and one for reading (replica). Both are `*sql.DB`, so they are wrapped in structs with different names:

```go
type PrimaryDB struct{ *sql.DB }
type ReplicaDB struct{ *sql.DB }

func NewPrimaryDB(cfg DatabaseConfig) (PrimaryDB, func(), error) { ... }
func NewReplicaDB(cfg DatabaseConfig) (ReplicaDB, func(), error) { ... }

func NewUserRepository(w PrimaryDB, r ReplicaDB) *UserRepositoryImpl { ... }
```

Because `*sql.DB` is embedded (placed without a field name), these structs can still be used like a normal `*sql.DB`, for example `w.QueryContext(...)`.

**Solution 2: pass a config struct.** Instead of several separate `string` values, the provider takes one config struct that holds everything (see `wire.FieldsOf` in the Struct Providers, Values & FieldsOf chapter).

## Reading error messages

Wire's error messages can look scary, but there are only a few patterns. Find the message that looks similar in the first column:

| Message | Meaning | Fix |
| --- | --- | --- |
| `no provider found for X` + `needed by Y in provider "NewY"` | `NewY` needs `X` but nothing provides it | add a provider for `X`, or `wire.Bind` if `X` is an interface |
| `multiple bindings for X` + `current:` / `previous:` | two sources provide `X` (a provider, an injector parameter, or a duplicated set) | remove one, or create a named type |
| `unused provider "pkg.NewX"` | a provider in `wire.Build` is not needed by the final result | remove it from `wire.Build` |
| `unused provider set "XSet"` | nothing in the set is used | remove the set from `wire.Build` |
| `unused interface binding to type X` | a `wire.Bind` for an interface nobody uses | remove the binding |
| `cycle for X` | a loop: A needs B, B needs A | break the dependency, usually with a smaller interface |
| `X does not implement Y` | the type in `wire.Bind` doesn't have every method of the interface | check the methods and receivers (pointer vs value) |
| `provider for X returns error but injection not allowed to fail` | the injector does not return `error` | add `error` to the injector's return |
| `... returns cleanup but injection does not return cleanup function` | the injector does not return `func()` | add `func()` to the injector's return |
| `argument to Value is too complex` | `wire.Value` contains a function call | replace it with a provider |
| `undefined: InitializeX` during `go build` | `wire_gen.go` has not been generated | run `wire` |
| `InitializeX redeclared` | the injector file lacks the `wireinject` build tag | add `//go:build wireinject` on the first line |

The two most common:

- **`no provider found`**: an ingredient is missing. Read the `needed by` part to see who needs it.
- **`multiple bindings`**: an ingredient is duplicated. Read the `current:` and `previous:` parts to see where the two sources are.

## Variadic providers

A **variadic** parameter is one with `...`, meaning it accepts zero, one, or many values. For example `validator.New(options ...validator.Option)`. When you call it by hand, you can write `validator.New()` with no arguments.

But Wire has no idea of "may be empty". To Wire, `...validator.Option` is the same as a plain `[]validator.Option` slice, and that slice **must** have a provider:

```go
// validator.New(options ...validator.Option) *validator.Validate
wire.Build(validator.New) // ✘ no provider found for []validator.Option
```

The fix: wrap it in your own non-variadic provider:

```go
func NewValidator() *validator.Validate {
	return validator.New()
}
```

The same applies to other library constructors that use the *functional options* pattern (`func New(opts ...Option)`).

## Forgetting to regenerate

Wire does **not** run automatically every time you change code. A typical sequence:

1. You add a `logger` parameter to `NewUserService`.
2. You forget to run `wire`.
3. `wire_gen.go` still calls `NewUserService` with the old parameters.
4. `go build` fails with a normal compile error in `wire_gen.go`: `not enough arguments in call to NewX`.

```anim
{
  "title": "Forgot to regenerate: wire_gen.go still uses the old parameters",
  "layout": "flow",
  "nodes": [
    {"id": "prov", "label": "`NewUserService`", "sub": "+ `logger` parameter"},
    {"id": "w", "label": "`wire`", "sub": "not run"},
    {"id": "gen", "label": "`wire_gen.go`", "sub": "old call"},
    {"id": "b", "label": "`go build`"}
  ],
  "edges": [
    {"from": "prov", "to": "w", "dashed": true},
    {"from": "w", "to": "gen", "dashed": true},
    {"from": "gen", "to": "b"}
  ],
  "steps": [
    {"nodes": ["prov"], "text": "You add a `logger` parameter to `NewUserService`."},
    {"nodes": ["w"], "edges": ["prov>w"], "text": "You forget to run `wire`; Wire does not run automatically every time the code changes."},
    {"nodes": ["gen"], "edges": ["w>gen"], "text": "`wire_gen.go` still calls `NewUserService` with the old parameters."},
    {"nodes": ["b"], "edges": ["gen>b"], "text": "`go build` fails with a normal compile error in `wire_gen.go`: `not enough arguments in call to NewX`."},
    {"nodes": ["w"], "text": "Run `wire` again, or `go generate ./...`, so that `wire_gen.go` matches the latest code."}
  ]
}
```

If you see an error like this in `wire_gen.go`, you almost certainly forgot to regenerate. Helpful habits:

```bash
go generate ./...   # runs the //go:generate in wire_gen.go
wire diff ./...     # in CI: fails if wire_gen.go does not match the latest code
```

## Testing

The good news: providers are plain functions. So **unit tests don't need Wire at all**. Call the constructor directly, and pass in fake dependencies:

```go
func TestUserService(t *testing.T) {
	repo := &fakeUserRepository{}
	svc := service.NewUserService(repo, validator.New())
	// ...
}
```

This is the DI benefit explained in the first chapter: because `UserService` receives its repository from outside, we can give it a fake repository with no database.

For **integration tests** that need almost the whole app but with some fake dependencies, create a test-only injector. There are two ways:

**Option A: pass a fake dependency through an injector parameter.**

```go
//go:build wireinject

func InitializeTestServer(repo repository.UserRepository) *http.Server {
	wire.Build(service.NewUserService, controller.NewUserController, NewRouter, NewServer)
	return nil
}
```

The repository comes from the parameter, so the test can pass a fake one. Everything else (service, controller, router, server) is still assembled by Wire as usual.

**Option B: a test-only set that uses a different binding.**

```go
var testSet = wire.NewSet(
	NewFakeUserRepository,
	wire.Bind(new(repository.UserRepository), new(*FakeUserRepository)),
	service.NewUserService,
)
```

Here the binding points to `*FakeUserRepository`, not to the real repository.

**Advice:** keep test-only injectors in a separate package (for example `internal/testwire`). That way they don't mix with production injectors, and can never be called from `main`.

## Checklist

- [ ] Providers return concrete types (structs), and bindings to interfaces are set up with `wire.Bind`.
- [ ] Each type has only one provider. Values of the same kind are distinguished with named types.
- [ ] Providers that can fail return an `error`, not `panic`.
- [ ] Resources (DB, Redis, files) return a cleanup, and `main` calls `defer cleanup()`.
- [ ] Injector files start with `//go:build wireinject`.
- [ ] `wire_gen.go` is committed and checked in CI with `wire diff` or `wire check`.
- [ ] Unit tests call constructors directly, without Wire.

## Syntax summary

| Need | Syntax |
| --- | --- |
| install the tool | `go install github.com/google/wire/cmd/wire@latest` |
| library | `go get github.com/google/wire` |
| injector file tag | `//go:build wireinject` |
| injector | `func Init() (*App, func(), error) { wire.Build(...); return nil, nil, nil }` |
| short injector | `func Init() *App { panic(wire.Build(...)) }` |
| generate | `wire` / `wire ./...` / `go generate ./...` |
| check without writing | `wire check ./...` |
| check in CI | `wire diff ./...` |
| view set contents | `wire show ./...` |
| group providers | `var Set = wire.NewSet(NewA, NewB, OtherSet)` |
| interface → struct | `wire.Bind(new(Iface), new(*Impl))` |
| fill struct fields | `wire.Struct(new(S), "A", "B")` / `wire.Struct(new(S), "*")` |
| ignore a field | `` field T `wire:"-"` `` |
| fixed value | `wire.Value(Timeout(5 * time.Second))` |
| value as an interface | `wire.InterfaceValue(new(io.Writer), os.Stdout)` |
| field as a provider | `wire.FieldsOf(new(*Config), "Database", "Server")` |
| provider that can fail | `func NewX(...) (X, error)` |
| provider with cleanup | `func NewX(...) (X, func(), error)` |

A card version, with several ways to write each part and a recommendation of which to use, is in the [Cheat Sheet](#wire--cheat-sheet).
