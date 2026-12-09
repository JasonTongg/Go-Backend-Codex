Providers in a real app aren't always as smooth as the `NewMessage` example. Two things happen a lot:

1. **A provider can fail.** Example: the database connection is refused because the password is wrong.
2. **A provider opens something that must be closed again.** Example: a database connection, a Redis connection, a file. If it isn't closed when the app stops, the resource "leaks".

Wire can handle both, as long as the provider uses the right return shape.

## Providers that return an error

A provider that can fail just returns an `error` as its second value, like any normal Go function:

```go
func NewDB(cfg DatabaseConfig) (*sql.DB, error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, err
	}
	if err := db.Ping(); err != nil {
		return nil, fmt.Errorf("ping database: %w", err)
	}
	return db, nil
}
```

**Important rule:** if **even one** provider returns an error, **the injector must also return an error**. The logic: if an ingredient can fail to be made, then the finished product can fail to be made too.

```go
func InitializeServer(cfg *Config) (*http.Server, error) {
	wire.Build(NewDB, NewUserRepository, NewUserService, NewServer)
	return nil, nil
}
```

Wire automatically writes an `if err != nil` check after every provider that can fail:

```go
func InitializeServer(cfg *Config) (*http.Server, error) {
	db, err := NewDB(cfg.Database)
	if err != nil {
		return nil, err
	}
	userRepository := NewUserRepository(db)
	// ...
	return server, nil
}
```

If you forget to give the injector an `error` return, Wire rejects it:

```text
inject InitializeServer: provider for *sql.DB returns error but injection not allowed to fail
```

Meaning: "the `*sql.DB` provider can fail, but the injector isn't allowed to fail". The fix: add `error` to the injector's return.

**What about `panic`?** If a provider panics on failure (for example through a `PanicIfError(err)` helper), the injector indeed doesn't need to return an error. But the app will crash with a messy message. For new code, return the error instead.

## Cleanup function

A **cleanup function** is a "tidy up" function that closes a resource. A provider that opens a resource can return this function as an extra value. It's like borrowing something and being handed a note on how to return it.

```go
func NewDB(cfg DatabaseConfig) (*sql.DB, func(), error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() {
		if err := db.Close(); err != nil {
			log.Println("close db:", err)
		}
	}
	return db, cleanup, nil
}

func NewRedis(cfg RedisConfig) (*redis.Client, func()) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	return rdb, func() { _ = rdb.Close() }
}
```

- `NewDB` returns three things: the connection, a function to close it, and an error.
- `NewRedis` can't fail, so it only returns the connection and its closing function.

The injector also returns a `func()`. This function combines every cleanup from every provider:

```go
func InitializeApp(cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

In `main`, call that cleanup with `defer`, so it runs automatically when `main` ends:

```go
func main() {
	app, cleanup, err := InitializeApp(cfg)
	if err != nil {
		log.Fatal(err)
	}
	defer cleanup() // closes Redis and the DB

	app.Run()
}
```

Cleanup rules:

- **Its shape must be `func()`**: no parameters and no return.
- **The order is the reverse of creation.** What was created last is closed first. Wire guarantees a provider's cleanup runs **before** the cleanup of its dependencies. Example: the repository is created after the DB, so the repository is tidied up first, then the DB is closed. That makes sense, because the repository still uses the DB.
- **If a provider fails partway through**, Wire automatically calls the cleanup of every provider that **already** succeeded, then returns the error. So no resources leak.
- **If any provider has a cleanup, the injector must return `func()`.** Otherwise Wire rejects it with the error `provider for *sql.DB returns cleanup but injection does not return cleanup function`.

A snippet of the code Wire generates. Note the `if err != nil` block after `NewApp`: if `NewApp` fails, Redis (`cleanup2`) and the DB (`cleanup`) are closed before the error is returned:

```go
func InitializeApp(cfg *Config) (*App, func(), error) {
	db, cleanup, err := NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	client, cleanup2 := NewRedis(cfg.Redis)
	userRepository := NewUserRepository(db)
	app, err := NewApp(userRepository, client)
	if err != nil {
		cleanup2()
		cleanup()
		return nil, nil, err
	}
	return app, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

## Allowed injector shapes

Pick the injector's return shape based on the providers it uses:

| Injector return | When |
| --- | --- |
| `T` | no provider can fail and none has a cleanup |
| `(T, error)` | some provider returns an error |
| `(T, func())` | some provider has a cleanup, none can fail |
| `(T, func(), error)` | there are both errors and cleanups |

An example of each form (the `(T, error)` form is `InitializeServer` above):

```go
// T: no provider can fail and none has a cleanup
func InitializeEvent() Event {
	wire.Build(NewMessage, NewGreeter, NewEvent)
	return Event{}
}

// (T, func()): NewRedis has a cleanup and cannot fail
func InitializeRedis(cfg RedisConfig) (*redis.Client, func()) {
	wire.Build(NewRedis)
	return nil, nil
}

// (T, func(), error): NewDB can fail; NewDB and NewRedis have cleanups
func InitializeApp(cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

## Clean shutdown for an HTTP server

**Graceful shutdown** means turning the server off politely: stop accepting new requests, wait for the requests in progress to finish, then stop. Wire's cleanup pairs well with this:

```go
func main() {
	srv, cleanup, err := InitializeServer(cfg)
	if err != nil {
		log.Fatal(err)
	}
	defer cleanup()

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	<-ctx.Done()

	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	_ = srv.Shutdown(shutdownCtx) // wait for in-flight requests to finish, then cleanup closes the DB
}
```

The flow:

```text
server running → user presses Ctrl+C (or Kubernetes sends SIGTERM)
→ srv.Shutdown: wait for running requests to finish (at most 10 seconds)
→ main ends → defer cleanup() closes Redis and the DB
```

This order matters: the DB is closed only **after** all requests finish, so no request suddenly fails because its connection disappeared.

## Context as a parameter

A `context.Context` can be passed as an injector parameter. Providers that need a context (for example, to ping the database with a time limit) receive it, just like any other injector parameter:

```go
func NewDB(ctx context.Context, cfg DatabaseConfig) (*sql.DB, func(), error) {
	// ... db.PingContext(ctx)
}

func InitializeApp(ctx context.Context, cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewApp)
	return nil, nil, nil
}
```
