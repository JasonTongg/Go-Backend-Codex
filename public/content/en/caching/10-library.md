`github.com/go-redis/cache/v9` is a cache library from the same organization as go-redis and `redis_rate`. It wraps the cache-aside flow from [Cache-Aside in Go](#/caching/cache-aside) into one function, `Once`.

Install:

```bash
go get github.com/go-redis/cache/v9
```

## Creating the cache

```go
mycache := cache.New(&cache.Options{
	Redis:      rdb,
	LocalCache: cache.NewTinyLFU(1000, time.Minute), // optional: a local cache in the app's memory
})
```

- Create it once when the app starts, then keep it in your usecase struct, for example as a `Cache *cache.Cache` field.
- `Redis`: your existing go-redis client.
- `LocalCache` is optional. If set, up to 1000 keys are also kept in the app's memory for 1 minute, in front of Redis. Good for keys that are read very often.

## Reading with Once

```go
func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	response := new(model.ContactResponse)

	err := c.Cache.Once(&cache.Item{
		Ctx:   ctx,
		Key:   contactCacheKey(userId, id),
		Value: response, // the result is written here
		TTL:   15 * time.Minute,
		Do: func(*cache.Item) (any, error) {
			return c.loadContact(ctx, userId, id) // only called on a miss
		},
	})
	if err != nil {
		return nil, err
	}
	return response, nil
}
```

**In short:**

- `Once` does the whole cache-aside flow: check the cache, call `Do` on a miss, store the result, then fill `Value`.
- `Value` must be a pointer. The result, from the cache or from `Do`, is written there.
- `Do` is only called on a miss. If 100 requests for the same key arrive at once, `Do` runs only once.
- A `TTL` left empty (0) is replaced with 1 hour by the library.

**Names from outside this snippet:**

- `c.Cache`: the result of `cache.New` from the previous step.
- `contactCacheKey`: the key-name function from [Cache Template](#/caching/template).
- `c.loadContact`: your own database code; there's an example in [Advanced Cache Template](#/caching/template-lanjutan).

## Deleting after the data changes

```go
func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← your update + commit code
		return err
	}
	if err := c.Cache.Delete(ctx, contactCacheKey(request.UserId, request.ID)); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // the TTL will fix it later
	}
	return nil
}
```

`Delete` removes the key from Redis **and** from the local cache.

If you use the local cache, remember that every app instance has its own local cache. `Delete` only clears the local cache of the instance that runs it. Other instances keep the old value until their local cache entry expires (1 minute in the example above). So only use the local cache for data that may be slightly stale. It's explained in [Layered Cache](#/caching/multi-level).

## Other functions

| Function | Use |
| --- | --- |
| `Set(&cache.Item{Key, Value, TTL})` | store directly, without `Do` |
| `Get(ctx, key, &value)` | read only; error `cache.ErrCacheMiss` if missing |
| `Exists(ctx, key)` | check whether it exists |
| `Delete(ctx, key)` | delete from Redis and the local cache |

Examples of the items in the table above:

```go
key := contactCacheKey(userId, id)

// Set: store directly, without Do
err := mycache.Set(&cache.Item{
	Ctx:   ctx,
	Key:   key,
	Value: response, // *model.ContactResponse
	TTL:   15 * time.Minute,
})

// Get: read only, ErrCacheMiss if the key is missing
var cached model.ContactResponse
if err := mycache.Get(ctx, key, &cached); errors.Is(err, cache.ErrCacheMiss) {
	// miss: load from the database
}

// Exists: true if the key exists
ada := mycache.Exists(ctx, key)

// Delete: remove from Redis and the local cache
err = mycache.Delete(ctx, key)
```

## Is it safe from the problems in chapters 06 and 08?

Only partly. Test results against a real Redis (the database query pretends to take 100 ms):

| Problem | What the library has | Test result |
| --- | --- | --- |
| **Stampede** | ⚠️ built-in singleflight, but it uses the first caller's `ctx` | 500 concurrent requests → 1 query ✅. But if the first caller cancels its request, **100 out of 100** requests fail ❌ |
| **Penetration** | ❌ no "doesn't exist" cache | an ID that doesn't exist, 5 requests in a row → 5 queries |
| **Avalanche** | ❌ no jitter in Redis, no limit on database queries | 3 keys with a 30-minute TTL expire in the same millisecond |
| **Memory** | ⚠️ every key always has a TTL, values ≥ 64 bytes are compressed | a 2 MB value that can't be compressed is still stored |

What is already safe:

- Redis down → the data still comes from `Do` (fail open).
- Errors from `Do` are not cached.
- Every key in Redis always has a TTL.

## The trap: one request is canceled, everyone fails

`Once` uses the `Ctx` of the **first** request to read Redis and run `Do`. Other requests for the same key just wait for its result. If the first request is canceled (for example, the user closes the browser), everyone waiting gets an error too.

The fix: pass a `ctx` that is never canceled, but still has a time limit.

```go
func (c *ContactUseCase) GetSafe(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	response := new(model.ContactResponse)

	// a ctx that is never canceled, but still has a time limit
	lctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
	defer cancel()

	err := c.Cache.Once(&cache.Item{
		Ctx:   lctx,
		Key:   contactCacheKey(userId, id),
		Value: response,
		TTL:   15 * time.Minute,
		Do: func(item *cache.Item) (any, error) {
			return c.loadContact(item.Context(), userId, id)
		},
	})
	if err != nil {
		return nil, err
	}
	return response, nil
}
```

**In short:**

- `context.WithoutCancel(ctx)`: a new `ctx` that isn't canceled even if the request is.
- `context.WithTimeout(..., 5*time.Second)`: there's still a 5-second limit, so nothing hangs if the database is stuck.
- `item.Context()`: `Do` uses the item's `ctx`, which is `lctx` above.

Test results, 100 concurrent requests with the first one canceled after 20 ms:

| Version | Succeeded | Failed | Database queries |
| --- | --- | --- | --- |
| plain `Get` | 0 | **100** | 1 |
| `GetSafe` | **100** | 0 | 1 |

The downside: a request that was already canceled still waits until the load finishes (at most 5 seconds), because `Once` can't stop waiting halfway.

## Other things to know

- **Binary format.** Data is stored as msgpack, not JSON. In `redis-cli` it looks like `"\x82\xa2ID\xa11\xa9FirstName\xa4Budi..."`, which is hard to read when debugging.
- **A TTL under 1 second** is replaced with 1 hour (with a log message). **A negative TTL** means it isn't stored in Redis at all.
- **No new release since v9.0.0 (January 2023).** Problems like the `ctx` one above are unlikely to be fixed.

## Library or template?

|  | `go-redis/cache` | [Cache Template](#/caching/template) | [Advanced Cache Template](#/caching/template-lanjutan) |
| --- | --- | --- | --- |
| Amount of code | the least | little | medium (1 helper file) |
| Stampede | ⚠️ yes, needs `GetSafe` | ❌ | ✅ |
| Penetration | ❌ | ❌ | ✅ |
| Avalanche | ❌ | jitter only | ✅ |
| Value size limit | ❌ | ❌ | ✅ |
| Local cache | ✅ | ❌ | ❌ |
| Format in Redis | msgpack (binary) | JSON | JSON |

**In short:**

- For this project: use the **Advanced Cache Template**. It already handles all four problems and has been tested.
- Use `go-redis/cache` if you want a local cache and compression without writing them yourself. Use the `GetSafe` version, and add penetration protection, jitter, and a size limit yourself if you need them.
