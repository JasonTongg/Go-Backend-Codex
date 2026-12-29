This continues the [Cache Template](#/caching/template) chapter. This template adds protection against the problems from [Stampede, Penetration & Avalanche](#/caching/masalah-klasik) and [Memory & Eviction](#/caching/memori-eviction).

All the protection lives in **one helper**, `cache.GetOrLoad`, in its own package (`internal/cache`). So from any usecase, when you need caching, you call that one function, much like using a library.

| Problem | What happens | Solution in the template |
| --- | --- | --- |
| Stampede | a hot key expires, hundreds of requests run the same query | 1. one load per key |
| Penetration | an ID that doesn't exist is requested over and over, always hitting the database | 2. remember "doesn't exist" |
| Avalanche | many keys miss at once, or Redis goes down | 3. jitter + database queue + Redis timeout |
| Memory | Redis gets full | 4. required TTL + size limit + `maxmemory` |

The flow:

```anim
{
  "title": "The cache.GetOrLoad flow: hit, \"not found\", or load from the database",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "`GetOrLoad`"},
    {"id": "r", "label": "what's in Redis?", "kind": "decision"},
    {"id": "hit", "label": "return the value", "kind": "end"},
    {"id": "nf", "label": "answer \"not found\"", "sub": "no database", "kind": "end"},
    {"id": "one", "label": "one load per key", "sub": "the others wait"},
    {"id": "slot", "label": "queue for a database slot", "sub": "max 20"},
    {"id": "db", "label": "fetch from the database", "kind": "decision"},
    {"id": "saveNf", "label": "store `__notfound__`", "sub": "1 minute", "kind": "end"},
    {"id": "save", "label": "store, then return", "sub": "TTL + jitter", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "r", "label": "`Get`"},
    {"from": "r", "to": "hit", "label": "hit"},
    {"from": "r", "to": "nf", "label": "`__notfound__`"},
    {"from": "r", "to": "one", "label": "miss"},
    {"from": "one", "to": "slot"},
    {"from": "slot", "to": "db"},
    {"from": "db", "to": "saveNf", "label": "not there"},
    {"from": "db", "to": "save", "label": "found"}
  ],
  "steps": [
    {"nodes": ["req", "r"], "edges": ["req>r"], "token": {"edge": "req>r", "label": "Get"}, "text": "`GetOrLoad` reads Redis first."},
    {"nodes": ["hit"], "edges": ["r>hit"], "token": {"edge": "r>hit", "label": "hit"}, "text": "Hit: returned right away."},
    {"nodes": ["nf"], "edges": ["r>nf"], "token": {"edge": "r>nf", "label": "__notfound__"}, "text": "It holds the `__notfound__` marker: answered \"not found\" right away, without going to the database."},
    {"nodes": ["one"], "edges": ["r>one"], "token": {"edge": "r>one", "label": "miss"}, "text": "Miss: other requests for the same key wait along, so only one of them loads."},
    {"nodes": ["slot"], "edges": ["one>slot"], "token": {"edge": "one>slot", "label": "load"}, "text": "The one loading queues for a database slot, at most 20 loads at once."},
    {"nodes": ["db"], "edges": ["slot>db"], "token": {"edge": "slot>db", "label": "fetch"}, "text": "The data is fetched from the database."},
    {"nodes": ["saveNf"], "edges": ["db>saveNf"], "token": {"edge": "db>saveNf", "label": "1 minute"}, "text": "Not there: store the `__notfound__` marker for 1 minute."},
    {"nodes": ["save"], "edges": ["db>save"], "token": {"edge": "db>save", "label": "TTL + jitter"}, "text": "Found: store it in Redis with TTL + jitter (if it is not too big), then return it."}
  ]
}
```

## How to use it

1. Run `go get golang.org/x/sync`.
2. Create an `internal/cache` folder and copy **`cache.go`** from Full code into it.
3. In your database code, return `cache.ErrNotFound` when the data doesn't exist.
4. In each read function, call `cache.GetOrLoad` (see the **Usage** example).
5. Replace `NewRedis` with the version in **`redis.go`**, so it gives up fast when Redis has trouble.
6. Copy `model/error.go` and the `ErrorHandler` middleware from **Errors for Gin**, then register `router.Use(middleware.ErrorHandler())`.
7. Deleting the cache after commit stays the same as in the Cache Template chapter.

```text
internal/
  cache/
    cache.go        ← the helper from this chapter
  model/
    error.go        ← HTTP errors for Gin
  usecase/
    contact_usecase.go
    category_usecase.go
```

After that, any usecase needs just one call:

```go
import "golang-clean-architecture/internal/cache"

response, err := cache.GetOrLoad(ctx, c.Redis, key, 15*time.Minute,
	func(ctx context.Context) (*model.ContactResponse, error) {
		return c.loadContact(ctx, userId, id) // ← your database code
	})
```

- `c.Redis`: the Redis client the usecase already has.
- `key`, `15*time.Minute`: the key name and how long the cache lives.
- The last function: how to load the data from the database. It's only called when the cache is empty.

`GetOrLoad` is a plain function, not a method like `mycache.Once(...)`. The reason: up to Go 1.26, methods can't have their own type parameters (`[T any]`). That's why the Redis client is passed in as a parameter.

If the same file also uses the `go-redis/cache` library (chapter 10), the package names clash. Give one import an alias, for example `rediscache "github.com/go-redis/cache/v9"`.

## 1. Stampede: one load per key

```go
result, err, _ := loadGroup.Do(key, func() (any, error) {
	loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), loadTimeout)
	defer cancel()
	// ... load from the database, then store ...
})
```

**In short:**

- `loadGroup.Do` merges requests for the same key. Only one runs the function; the rest wait and share its result.
- `WithoutCancel` keeps the load running even if the first request is canceled, so the others don't fail with it.
- `WithTimeout` sets a 5-second limit, so nothing hangs if the database is stuck.

**Names from outside this snippet:**

- `loadGroup`: `var loadGroup singleflight.Group`, in `cache.go`.
- `loadTimeout`: `5 * time.Second`, in `cache.go`.
- `key`, `ctx`: parameters of `GetOrLoad`.

The result is shared by every request, so don't modify it in place.

## 2. Penetration: remember "doesn't exist"

If an ID isn't in the database, then without protection every request for it goes to the database. There are two steps.

**a. Reject IDs with the wrong format**, at the start of `Get`:

```go
if uuid.Validate(id) != nil {
	return nil, model.ErrNotFound
}
```

An ID that isn't a UUID can't exist, so it gets a 404 right away, without touching Redis or the database.

**b. The database code returns `ErrNotFound`** when the data doesn't exist:

```go
if errors.Is(err, gorm.ErrRecordNotFound) {
	return nil, cache.ErrNotFound
}
```

Then `GetOrLoad` stores a `"__notfound__"` marker for 1 minute:

```go
if errors.Is(err, ErrNotFound) {
	save(loadCtx, rdb, key, []byte(notFoundMarker), notFoundTTL)
	return nil, ErrNotFound
}
```

**In short:**

- While the marker exists, the same ID is answered "doesn't exist" without going to the database.
- Other errors (database down, timeout) are not stored, because they may clear up soon.
- `Get` in the usecase turns `ErrNotFound` into `model.ErrNotFound`, which the error middleware answers with 404 (see **Errors for Gin** in Full code).

**Names from outside this snippet:**

- `ErrNotFound` (from outside the package: `cache.ErrNotFound`): `errors.New("data not found")`, in `cache.go`.
- `notFoundMarker`, `notFoundTTL`: `"__notfound__"` and `time.Minute`, in `cache.go`.
- `save`: a small function in `cache.go` that stores in Redis with TTL + jitter.

## 3. Avalanche: jitter, database queue, Redis timeout

**a. Jitter.** `save` adds a random 0–10% to the TTL, so keys stored together don't expire together:

```go
ttl += rand.N(ttl / 10)
```

**b. Database queue.** At most 20 loads at a time:

```go
dbSlots <- struct{}{}        // join the queue
defer func() { <-dbSlots }() // leave when done
```

- `dbSlots` is like 20 seats. Entering means sitting down, finishing means standing up. When all seats are taken, newcomers wait.
- Pick a number smaller than the database connection limit (`database.pool.max` in the config).

**Names from outside this snippet:** `dbSlots`: `make(chan struct{}, 20)`, in `cache.go`.

**c. Redis timeout.** Set once on the Redis client (`redis.go`), not on every call:

```go
DialTimeout:   200 * time.Millisecond, // default 5 seconds
DialerRetries: 1,                      // default 5 connection attempts
ReadTimeout:   200 * time.Millisecond, // default 5 seconds
WriteTimeout:  200 * time.Millisecond, // default same as ReadTimeout
MaxRetries:    -1,                     // -1 = a failed command isn't retried (default 3)
```

Test results (the database query pretends to take 100 ms):

| Redis state | Time per request |
| --- | --- |
| can't be reached | 0.5 seconds (200 ms `Get` + 100 ms database + 200 ms `Set`) |
| stuck, not answering | 0.5 seconds |

With go-redis's default settings, one request can hang for more than 10 seconds when Redis can't be reached.

## 4. Memory: required TTL, size limit, `maxmemory`

**a. In `cache.go`**, two rules before storing:

```go
if err == nil && len(body) <= maxValueSize { // values that are too large are not stored
	save(loadCtx, rdb, key, body, ttl)
}
```

```go
if ttl <= 0 {
	return // data without a TTL is not stored
}
```

- Values over 512 KB (`maxValueSize`) waste memory and slow Redis down, so they aren't stored. The data is still returned to the user.
- A key without a TTL never goes away, so `save` refuses it.

**b. In Redis**, limit memory and choose an eviction policy:

```conf
maxmemory 256mb
maxmemory-policy allkeys-lfu
```

Redis uses at most 256 MB. When it's full, the least frequently used keys are evicted. If Redis also holds important data (sessions, locks), use `volatile-lru`.

**c. Check at startup**, in `main.go` after `NewRedis`:

```go
config.CheckRedisMemory(context.Background(), redis, log)
```

This function logs a warning if `maxmemory` isn't set or the policy is `noeviction`.

## Full code

### `internal/cache/cache.go`

Copy it as is. Only change the numbers in `const` and `dbSlots`.

```go
const (
	loadTimeout    = 5 * time.Second // time limit for one database load
	notFoundMarker = "__notfound__"  // value stored for data that doesn't exist
	notFoundTTL    = time.Minute     // lifetime of the "doesn't exist" marker
	maxValueSize   = 512 << 10       // values over 512 KB are not cached
)

var (
	ErrNotFound = errors.New("data not found") // returned by load when the data doesn't exist
	loadGroup   singleflight.Group             // merges loads for the same key
	dbSlots     = make(chan struct{}, 20)      // at most 20 database loads at the same time
)

// GetOrLoad reads the cache. On a miss, the data is loaded from the database and stored.
func GetOrLoad[T any](ctx context.Context, rdb *redis.Client, key string, ttl time.Duration,
	load func(ctx context.Context) (*T, error)) (*T, error) {

	// 1. read the cache
	body, err := rdb.Get(ctx, key).Bytes()
	if err == nil {
		if string(body) == notFoundMarker {
			return nil, ErrNotFound // already recorded as "doesn't exist"
		}
		value := new(T)
		if json.Unmarshal(body, value) == nil {
			return value, nil // HIT
		}
	} else if !errors.Is(err, redis.Nil) {
		log.Printf("cache get %s: %v", key, err) // Redis has a problem: go on to the database
	}

	// 2. miss: only one request per key goes to the database
	result, err, _ := loadGroup.Do(key, func() (any, error) {
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), loadTimeout)
		defer cancel()

		dbSlots <- struct{}{} // wait if 20 loads are already running
		defer func() { <-dbSlots }()

		value, err := load(loadCtx)
		if errors.Is(err, ErrNotFound) {
			save(loadCtx, rdb, key, []byte(notFoundMarker), notFoundTTL)
			return nil, ErrNotFound
		}
		if err != nil {
			return nil, err // other errors are not cached
		}

		body, err := json.Marshal(value)
		if err == nil && len(body) <= maxValueSize { // values that are too large are not stored
			save(loadCtx, rdb, key, body, ttl)
		}
		return value, nil
	})
	if err != nil {
		return nil, err
	}
	return result.(*T), nil
}

// save stores in Redis with TTL + 0–10% jitter.
func save(ctx context.Context, rdb *redis.Client, key string, body []byte, ttl time.Duration) {
	if ttl <= 0 {
		return // data without a TTL is not stored
	}
	ttl += rand.N(ttl / 10)
	if err := rdb.Set(ctx, key, body, ttl).Err(); err != nil {
		log.Printf("cache set %s: %v", key, err)
	}
}
```

- Part 1 (read the cache): a hit is returned right away; the `"__notfound__"` marker becomes `ErrNotFound`; a Redis error is just logged.
- Part 2 (miss): one load per key, wait for a database slot, store the result.
- `save`: requires a TTL, adds jitter, then `Set`.

### Usage

```go
const contactCacheTTL = 15 * time.Minute

func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}

func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	if uuid.Validate(id) != nil {
		return nil, model.ErrNotFound // an ID with the wrong format can't exist
	}

	response, err := cache.GetOrLoad(ctx, c.Redis, contactCacheKey(userId, id), contactCacheTTL,
		func(ctx context.Context) (*model.ContactResponse, error) {
			return c.loadContact(ctx, userId, id) // ← your database code
		})
	if errors.Is(err, cache.ErrNotFound) {
		return nil, model.ErrNotFound // 404 for the user
	}
	return response, err
}

func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← your update + commit code
		return err
	}
	if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // the TTL will fix it later
	}
	return nil
}
```

- `Get`: reject IDs that aren't UUIDs, load through `cache.GetOrLoad`, then turn `cache.ErrNotFound` into a 404.
- `Update`: after the commit, delete the key (a `"__notfound__"` marker is deleted too).
- For other data the pattern is the same: change the key name, TTL, data type, and database function.

### Database code

Examples of the `← your database code` functions. They know nothing about the cache.

```go
// loadContact: load one contact. Not found → ErrNotFound.
func (c *ContactUseCase) loadContact(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	contact := new(entity.Contact)
	err := c.ContactRepository.FindByIdAndUserId(c.DB.WithContext(ctx), contact, id, userId)
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, cache.ErrNotFound // means "really doesn't exist" → cached as __notfound__
	}
	if err != nil {
		return nil, err // other errors (lost connection, timeout) are not cached
	}
	return converter.ContactToResponse(contact), nil
}

// updateContact: validate, update, then commit. Nothing about the cache here.
func (c *ContactUseCase) updateContact(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.Validate.Struct(request); err != nil {
		return model.ErrBadRequest
	}

	tx := c.DB.WithContext(ctx).Begin()
	defer tx.Rollback() // has no effect once committed

	contact := new(entity.Contact)
	if err := c.ContactRepository.FindByIdAndUserId(tx, contact, request.ID, request.UserId); err != nil {
		return model.ErrNotFound
	}
	contact.FirstName = request.FirstName
	contact.LastName = request.LastName
	contact.Email = request.Email
	contact.Phone = request.Phone

	if err := c.ContactRepository.Update(tx, contact); err != nil {
		c.Log.WithError(err).Error("error updating contact")
		return model.ErrInternalServerError
	}
	return tx.Commit().Error
}
```

- `loadContact`: if not found, return `cache.ErrNotFound`.
- `updateContact`: must commit before returning.

### Errors for Gin

Gin handlers don't return an `error`, and Gin has no ready-made HTTP errors. So the usecase returns the application's own errors (`model.ErrNotFound` and friends), the handler records them with `c.Error(err)`, and one middleware picks the status and replies.

`internal/model/error.go`:

```go
package model

import "net/http"

// HTTPError is an error from the usecase that carries an HTTP status.
// Gin has no ready-made HTTP errors, so we write our own.
type HTTPError struct {
	Code    int
	Message string
}

func (e *HTTPError) Error() string { return e.Message }

var (
	ErrBadRequest          = &HTTPError{Code: http.StatusBadRequest, Message: "Bad Request"}
	ErrNotFound            = &HTTPError{Code: http.StatusNotFound, Message: "Not Found"}
	ErrInternalServerError = &HTTPError{Code: http.StatusInternalServerError, Message: "Internal Server Error"}
)
```

`internal/delivery/http/middleware/error_middleware.go`:

```go
package middleware

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"

	"golang-clean-architecture/internal/model"
)

// ErrorHandler answers the error a handler recorded with c.Error(err).
// Register it once: router.Use(middleware.ErrorHandler())
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // run the handler first
		if len(c.Errors) == 0 || c.Writer.Written() {
			return // no error, or the response was already sent
		}

		var httpErr *model.HTTPError
		if errors.As(c.Errors.Last().Err, &httpErr) {
			c.JSON(httpErr.Code, gin.H{"errors": httpErr.Message})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"errors": "Internal Server Error"}) // error details are not sent to the user
	}
}
```

The `Get` handler in the controller:

```go
func (h *ContactController) Get(c *gin.Context) {
	userId := c.GetString("userId") // set by the auth middleware
	response, err := h.UseCase.Get(c.Request.Context(), userId, c.Param("contactId"))
	if err != nil {
		c.Error(err) // ErrorHandler replies with 404 / 500
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": response})
}
```

- `c.Error(err)` only **records** the error in `c.Errors`, it sends nothing. You still need `return` after it.
- `ErrorHandler` calls `c.Next()` first, so its code runs **after** the handler is done. A `*model.HTTPError` is answered with its `Code`. Any other error (database down, timeout) is answered with 500 and no details.
- Register it with `router.Use(middleware.ErrorHandler())` before creating the routes.

Test results with a real Redis:

| Request | Status | Body |
| --- | --- | --- |
| ID that isn't a UUID (`/api/contacts/123`) | 404 | `{"errors":"Not Found"}` |
| existing ID | 200 | `{"data":{...}}` |
| missing ID, twice | 404, 404 | `{"errors":"Not Found"}`; the second request is answered from `"__notfound__"` without the database |
| database error | 500 | `{"errors":"Internal Server Error"}` |

### `internal/config/redis.go`

```go
func NewRedis(viper *viper.Viper) *redis.Client {
	return redis.NewClient(&redis.Options{
		Addr: viper.GetString("redis.host"),
		DB:   viper.GetInt("redis.database"),

		// if Redis is down or stuck, give up fast and go on to the database
		DialTimeout:   200 * time.Millisecond, // default 5 seconds
		DialerRetries: 1,                      // default 5 connection attempts
		ReadTimeout:   200 * time.Millisecond, // default 5 seconds
		WriteTimeout:  200 * time.Millisecond, // default same as ReadTimeout
		MaxRetries:    -1,                     // -1 = a failed command isn't retried (default 3)
	})
}

// CheckRedisMemory: call once when the app starts, after NewRedis
func CheckRedisMemory(ctx context.Context, rdb *redis.Client, log *logrus.Logger) {
	cfg, err := rdb.ConfigGet(ctx, "maxmemory*").Result()
	if err != nil {
		log.WithError(err).Warn("cannot read redis memory config") // managed services often block CONFIG
		return
	}
	if cfg["maxmemory"] == "0" {
		log.Warn("redis maxmemory is 0 (no limit): the cache can use all of the server's RAM")
	}
	if cfg["maxmemory-policy"] == "noeviction" {
		log.Warn("redis maxmemory-policy is noeviction: writes fail when memory is full")
	}
	log.WithField("maxmemory", cfg["maxmemory"]).
		WithField("policy", cfg["maxmemory-policy"]).
		Info("redis memory config")
}
```

- `NewRedis`: short timeouts, so it moves on to the database quickly when Redis has trouble.
- `CheckRedisMemory`: checks Redis's memory settings at startup.

## Test results

Tested against a real Redis, with the database query pretending to take 100 ms:

| Test | Database loads |
| --- | --- |
| 500 concurrent requests for the same contact | **1** |
| 500 requests for an ID that doesn't exist | **1**, then 0 |
| 500 requests with an ID that isn't a UUID | 0 |
| 100 concurrent requests, the first one canceled | 1, and all 100 requests still get the data |
| 100 different contacts missing at once | 100, at most 20 at a time (done in 510 ms) |
| Redis down or stuck | data still returned in 0.5 seconds |

## Checking with redis-cli

```bash
redis-cli CONFIG GET 'maxmemory*'                                      # memory limit and policy
redis-cli INFO stats | grep -E 'keyspace_(hits|misses)|evicted_keys'   # hits, misses, evicted keys
redis-cli GET 'golang-redis-cache:contact:v1:user=USER_ID:CONTACT_ID'  # "__notfound__" = the doesn't-exist marker
```

If `evicted_keys` keeps rising, `maxmemory` is too small.

## If this isn't enough

A lock across instances, refresh-ahead, Bloom filters, and warm-up are covered in [Stampede, Penetration & Avalanche](#/caching/masalah-klasik). A local cache in front of Redis is in [Layered Cache](#/caching/multi-level) and [go-redis/cache Library](#/caching/library).

## Checklist

- Does the database code return `ErrNotFound` when the data doesn't exist?
- Is `ErrNotFound` turned into `model.ErrNotFound` (404), and is `ErrorHandler` registered?
- Are IDs with the wrong format rejected before `GetOrLoad`?
- Is the `GetOrLoad` result left unmodified (it's shared)?
- Is `dbSlots` smaller than the database connection limit?
- Does `NewRedis` use short timeouts?
- Are `maxmemory` and an eviction policy set in Redis?
- Is the cache still deleted after the commit in update and delete?
