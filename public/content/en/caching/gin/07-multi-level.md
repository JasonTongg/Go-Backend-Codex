Caches can be stacked in **layers**, like several filters in a row. A request is checked at the first layer. If the data isn't there, it moves on to the next layer. The request stops at the first layer that has the data.

The rule: a layer closer to the front is faster, but less shared (used by only one browser or one application instance).

| Order | Layer | Notes |
| --- | --- | --- |
| 1 | Browser / CDN | controlled with HTTP headers |
| 2 | L1: process memory | ~100 ns, per instance |
| 3 | L2: Redis | ~0.5 ms, shared between instances |
| 4 | Database | source of truth |

A request is checked starting from layer 1. On a **miss** it moves on to the next layer, all the way to the database.

| Layer | Speed | Shared between instances | Survives a restart | Invalidation |
| --- | --- | --- | --- | --- |
| Browser / CDN | no request reaches you at all | — | yes | hard: wait for `max-age` or purge the CDN |
| L1: memory in the Go process | ~100 ns | **no**, each instance has its own copy | no | must notify every instance |
| L2: Redis | ~0.2–1 ms | yes | depends on persistence | one `Del` |
| Database | 1 ms – seconds | yes | yes | — |

Terms:

- **L1 / L2**: layer 1 and layer 2 (*level 1, level 2*).
- **Instance**: one running copy of the application. Bigger apps usually run several instances at once.
- **CDN**: a network of servers in many locations that keeps copies of responses close to users.
- **Purge**: a command to clear the CDN's cache.

## When to add an L1 (local) cache

An L1 cache lives in the Go application's own memory, so there's no network involved at all. It fits:

- **Very hot** keys (read very often): settings, feature flags, the category tree, the homepage.
- **Small** values that **rarely change**.
- Data that may differ by a few seconds between instances.

Keep the L1 TTL **short** (5–60 s). The reason: with 10 instances there are 10 separate copies, and each may be out of date in a different way.

## A minimal local cache

The code below is the simplest in-memory cache: a `map` guarded by a `sync.RWMutex` (a lock that makes it safe for many goroutines at once), where every entry has an expiry time.

```go
type entry struct {
	val     []byte
	expires time.Time
}

type LocalCache struct {
	mu   sync.RWMutex
	data map[string]entry
}

func NewLocalCache() *LocalCache {
	return &LocalCache{data: map[string]entry{}}
}

func (c *LocalCache) Get(key string) ([]byte, bool) {
	c.mu.RLock()
	e, ok := c.data[key]
	c.mu.RUnlock()
	if !ok || time.Now().After(e.expires) {
		return nil, false
	}
	return e.val, true
}

func (c *LocalCache) Set(key string, val []byte, ttl time.Duration) {
	c.mu.Lock()
	c.data[key] = entry{val: val, expires: time.Now().Add(ttl)}
	c.mu.Unlock()
}

func (c *LocalCache) Delete(key string) {
	c.mu.Lock()
	delete(c.data, key)
	c.mu.Unlock()
}
```

**Warning:** this code is for learning only. It has **no size limit**, and expired entries are never removed from the `map`. As a result, memory keeps growing.

In production, use a library with a size limit and *eviction* (automatically dropping old entries when full). For example: `hashicorp/golang-lru/v2` (its `expirable` package), `dgraph-io/ristretto`, or `maypok86/otter`.

## Reading through both layers

This function combines L1 and L2. The order: check local memory, then Redis, then the database.

```go
type TwoLevel struct {
	local *LocalCache
	rdb   *redis.Client
}

func (c *TwoLevel) Get(ctx context.Context, key string,
	load func(context.Context) ([]byte, error)) ([]byte, error) {

	if v, ok := c.local.Get(key); ok {
		return v, nil // L1 hit: no network at all
	}
	if v, err := c.rdb.Get(ctx, key).Bytes(); err == nil {
		c.local.Set(key, v, 30*time.Second)
		return v, nil // L2 hit: fill L1 for the next reads
	}
	// a miss in both (or a Redis error): load from the source
	v, err := load(ctx)
	if err != nil {
		return nil, err
	}
	c.rdb.Set(ctx, key, v, 30*time.Minute)
	c.local.Set(key, v, 30*time.Second)
	return v, nil
}
```

The flow:

1. In L1? Return it right away, no network at all.
2. In L2 (Redis)? Also store it in L1 for the next reads, then return it.
3. In neither (or a Redis error)? Load from the database, store it in L2 and L1.

```anim
{
  "title": "Reading through two layers: L1, then Redis, then the database",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "l1", "label": "L1", "sub": "memory"},
    {"id": "l2", "label": "L2", "sub": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "app", "to": "l1", "label": "check"},
    {"id": "l1hit", "from": "l1", "to": "app", "label": "hit", "dashed": true},
    {"from": "app", "to": "l2", "label": "`GET`"},
    {"id": "l2hit", "from": "l2", "to": "app", "label": "hit", "dashed": true},
    {"id": "fill1", "from": "app", "to": "l1", "label": "store 30 s"},
    {"from": "app", "to": "db", "label": "`load`"},
    {"from": "db", "to": "app", "label": "data", "dashed": true},
    {"id": "fill2", "from": "app", "to": "l2", "label": "store 30 min"},
    {"id": "fill3", "from": "app", "to": "l1", "label": "store 30 s"}
  ],
  "steps": [
    {"nodes": ["app", "l1"], "edges": ["app>l1", "l1hit"], "token": {"edge": "l1hit", "label": "hit"}, "text": "In L1? Return it right away, no network at all."},
    {"nodes": ["l2"], "edges": ["app>l2"], "token": {"edge": "app>l2", "label": "GET"}, "text": "Not in L1: the app asks L2 (Redis)."},
    {"nodes": ["app", "l1"], "edges": ["l2hit", "fill1"], "token": {"edge": "fill1", "label": "30 s"}, "text": "In L2? Also store it in L1 for the next reads, then return it."},
    {"nodes": ["db"], "edges": ["app>db", "db>app"], "token": {"edge": "db>app", "label": "data"}, "text": "In neither (or a Redis error)? Load from the database."},
    {"nodes": ["l1", "l2"], "edges": ["fill2", "fill3"], "token": {"edge": "fill2", "label": "30 min"}, "text": "Store it in L2 for 30 minutes and in L1 for 30 seconds."},
    {"nodes": ["l1"], "text": "The L1 TTL is much shorter, because each instance's memory can't see changes made elsewhere."}
  ]
}
```

The L1 TTL (30 s) is much shorter than the L2 TTL (30 min). The reason: Redis has a single copy shared by every instance, so one `Del` is enough to fix it. Each instance's memory, on the other hand, can't see changes made elsewhere.

## Invalidating every instance with Pub/Sub

The problem: `Del` in Redis only removes the copy in Redis. The copies in other instances' memory are not removed.

The fix: send a message to every instance through [Pub/Sub](#/redis/pubsub) (a Redis feature that sends a message to everyone "subscribed" to a channel). Each instance that receives the message deletes that key from its own memory.

```go
// the instance that changed the data, after the database commit
rdb.Del(ctx, key)
rdb.Publish(ctx, "cache:invalidate", key)

// EVERY instance, once at startup
go func() {
	sub := rdb.Subscribe(ctx, "cache:invalidate")
	defer sub.Close()
	for msg := range sub.Channel() {
		local.Delete(msg.Payload)
	}
}()
```

**Gotcha:** Pub/Sub doesn't store messages. If an instance is reconnecting to Redis when the message is sent, it misses the message and keeps its old copy. That's why L1 still needs a short TTL as a safety net.

```anim
{
  "title": "Invalidating L1 on every instance with Pub/Sub",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "instance A", "sub": "changes data"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "instance B"},
    {"id": "c", "label": "instance C", "sub": "reconnecting"}
  ],
  "edges": [
    {"from": "a", "to": "redis", "label": "`DEL key`"},
    {"id": "pub", "from": "a", "to": "redis", "label": "`PUBLISH`"},
    {"from": "redis", "to": "b", "label": "key", "dashed": true},
    {"id": "bdel", "from": "b", "to": "b", "label": "delete from L1"},
    {"id": "cmiss", "from": "c", "to": "c", "label": "message missed"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a>redis"], "token": {"edge": "a>redis", "label": "DEL"}, "text": "After the database commit, instance A deletes the key in Redis."},
    {"nodes": ["redis"], "edges": ["pub"], "token": {"edge": "pub", "label": "key"}, "text": "A sends that key name to the `cache:invalidate` channel with `Publish`."},
    {"nodes": ["b"], "edges": ["redis>b"], "token": {"edge": "redis>b", "label": "key"}, "text": "Every instance subscribed to that channel receives the message."},
    {"nodes": ["b"], "edges": ["bdel"], "text": "Instance B deletes that key from its own memory."},
    {"nodes": ["c"], "edges": ["cmiss"], "text": "Pub/Sub doesn't store messages: an instance that is reconnecting misses it and keeps its old copy."},
    {"nodes": ["c"], "text": "That's why L1 still needs a short TTL as a safety net."}
  ]
}
```

*(Advanced, fine to skip for now.)* There is a feature called **server-assisted client-side caching** (Redis 6+, `CLIENT TRACKING`) that does this automatically: Redis itself tells the client which keys changed. It needs support from the client library. For example, the `rueidis` client offers it through `DoCache`.

## HTTP caching: the outermost layer

For public data (the same for everyone), the fastest request is the one that never reaches the server. How: set HTTP headers so the browser or a CDN keeps the response.

```go
router.GET("/categories", func(c *gin.Context) {
	c.Header("Cache-Control", "public, max-age=60") // browser and CDN may reuse it for 60 s
	c.JSON(http.StatusOK, categories)
})

// private: only the user's browser may keep it (personal data)
router.GET("/me", func(c *gin.Context) {
	c.Header("Cache-Control", "private, max-age=60")
	c.JSON(http.StatusOK, user)
})

// no-store: never keep it (balance, sensitive data)
router.GET("/balance", func(c *gin.Context) {
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, balance)
})

// ETag + If-None-Match: answer 304 if the content has not changed
router.GET("/products", func(c *gin.Context) {
	body, _ := json.Marshal(products)
	etag := fmt.Sprintf(`"%x"`, sha256.Sum256(body)) // fingerprint of the response body
	c.Header("ETag", etag)
	if c.GetHeader("If-None-Match") == etag {
		c.Status(http.StatusNotModified) // 304, no body
		return
	}
	c.Data(http.StatusOK, "application/json; charset=utf-8", body)
})
```

| Header | Meaning |
| --- | --- |
| `Cache-Control: public, max-age=60` | anyone (browser, CDN) may store it for 60 s |
| `Cache-Control: private, max-age=60` | only the user's browser, not a CDN (personal data) |
| `Cache-Control: no-store` | never store it (balances, sensitive data) |
| `ETag` + `If-None-Match` | the client asks "changed?"; the server answers `304 Not Modified` with no body |

About the last row: an `ETag` is a kind of "fingerprint" of the response content. The browser sends that fingerprint back in `If-None-Match`. If the content hasn't changed, the server just answers `304` without sending the data again.

```anim
{
  "title": "ETag: the browser asks \"changed?\", the server answers 304",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser"},
    {"id": "srv", "label": "server"}
  ],
  "edges": [
    {"id": "g1", "from": "br", "to": "srv", "label": "`GET /products`"},
    {"id": "r1", "from": "srv", "to": "br", "label": "body + `ETag`", "dashed": true},
    {"id": "g2", "from": "br", "to": "srv", "label": "`If-None-Match`"},
    {"id": "cmp", "from": "srv", "to": "srv", "label": "same fingerprint?"},
    {"id": "r2", "from": "srv", "to": "br", "label": "304", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["g1"], "token": {"edge": "g1", "label": "GET"}, "text": "The browser asks for `/products`."},
    {"nodes": ["srv"], "edges": ["r1"], "token": {"edge": "r1", "label": "ETag"}, "text": "The server sends the content with an `ETag`, a kind of fingerprint of the response."},
    {"nodes": ["br"], "edges": ["g2"], "token": {"edge": "g2", "label": "ETag"}, "text": "Next time, the browser sends that fingerprint back in `If-None-Match`."},
    {"nodes": ["srv"], "edges": ["cmp"], "text": "The server compares that fingerprint with the current content."},
    {"nodes": ["br"], "edges": ["r2"], "token": {"edge": "r2", "label": "304"}, "text": "The content hasn't changed, so the server just answers `304 Not Modified` without sending the data again."}
  ]
}
```

**Gotcha:** once a response with `max-age` has left the server, you can't delete it from users' browsers. So keep `max-age` short for data that can change.
