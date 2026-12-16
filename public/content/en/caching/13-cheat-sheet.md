A quick-lookup summary of caching patterns. Each section shows several ways to solve the same problem as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every number on this page was measured with go-redis v9.24 against Redis 7.0. The database query is faked to take 100 ms.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Reading data from the cache",
      "hint": "Get · Set · Once · redis.Nil",
      "q": "Which one do you want?",
      "options": [
        {
          "label": "Understand the three possible results of a read (found, missing, error)",
          "hint": "Get · redis.Nil · errors.Is",
          "cards": [
            "Reading from the cache / Three results of Get ★"
          ]
        },
        {
          "label": "Write the cache flow by hand in one or two places",
          "hint": "Get + Set · json.Unmarshal",
          "cards": [
            "Reading from the cache / Manual cache-aside"
          ]
        },
        {
          "label": "One helper function for many kinds of data",
          "hint": "GetOrLoad[T] · Get + Set",
          "cards": [
            "Reading from the cache / Read-through: GetOrLoad helper ★"
          ]
        },
        {
          "label": "Use a ready-made library instead of writing the flow",
          "hint": "cache.Once · cache.Item",
          "cards": [
            "Reading from the cache / go-redis/cache library (Once)"
          ]
        },
        {
          "label": "Keep the app working when Redis is slow or down",
          "hint": "ReadTimeout · DialTimeout",
          "cards": [
            "Reading from the cache / Short client timeouts ★",
            "Reading from the cache / Fail when Redis errors (don't)"
          ]
        }
      ]
    },
    {
      "label": "Changing data without leaving the cache stale",
      "hint": "Del · Set · Incr",
      "q": "What are you sorting out?",
      "options": [
        {
          "label": "Choosing a write pattern",
          "hint": "Del · Set · TTL",
          "q": "What should the cache do after the data changes?",
          "options": [
            {
              "label": "Just delete it and reload later (the standard way)",
              "hint": "UPDATE + Del",
              "cards": [
                "Write patterns / Delete on write ★"
              ]
            },
            {
              "label": "Fill it with the new value right away",
              "hint": "UPDATE + Set",
              "cards": [
                "Write patterns / Write-through"
              ]
            },
            {
              "label": "Data is written very often and may lose a little (counters, views)",
              "hint": "Incr · flush berkala",
              "cards": [
                "Write patterns / Write-behind"
              ]
            },
            {
              "label": "Leave it alone, it may be late until the TTL ends",
              "hint": "Set + TTL",
              "cards": [
                "Write patterns / TTL only (write-around)"
              ]
            }
          ]
        },
        {
          "label": "Order of the database and cache steps",
          "hint": "Del · Set · time.AfterFunc",
          "q": "Which order do you want to see?",
          "options": [
            {
              "label": "The safe order",
              "hint": "UPDATE lalu Del",
              "cards": [
                "Write order and races / Database first, then Del ★"
              ]
            },
            {
              "label": "The wrong order, so you can recognise it",
              "hint": "Del lalu UPDATE",
              "cards": [
                "Write order and races / Del first, then database (wrong)"
              ]
            },
            {
              "label": "Setting the new value in the cache after the database changes",
              "hint": "UPDATE lalu Set",
              "cards": [
                "Write order and races / Set on write (update)"
              ]
            },
            {
              "label": "Data is read often and must not stay stale until the TTL ends",
              "hint": "Del + time.AfterFunc",
              "cards": [
                "Write order and races / Delayed double delete"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Naming the keys",
      "hint": "prefix:v1:id · fmt.Sprintf · sha256",
      "q": "What kind of data is the key for?",
      "options": [
        {
          "label": "Every key, as the basic rule",
          "hint": "app:v1:entity:id",
          "cards": [
            "Key design / Prefix + version ★"
          ]
        },
        {
          "label": "The result is different for each user",
          "hint": "user:{id}:...",
          "cards": [
            "Key design / Per-user data ★"
          ]
        },
        {
          "label": "A list with a few parameters (page, sort order)",
          "hint": "page · size · sort",
          "cards": [
            "Key design / List with parameters"
          ]
        },
        {
          "label": "A search with many free-form filters",
          "hint": "sha256 · json.Marshal",
          "cards": [
            "Key design / Hash of the filter"
          ]
        }
      ]
    },
    {
      "label": "Removing many keys at once",
      "hint": "Del · Incr · Scan + Unlink",
      "q": "Do you already know the key names?",
      "options": [
        {
          "label": "Yes, just a few known keys",
          "hint": "Del(key1, key2)",
          "cards": [
            "Invalidating many keys / Del several keys"
          ]
        },
        {
          "label": "No, all lists and search results must count as stale",
          "hint": "Incr versi + Get versi",
          "cards": [
            "Invalidating many keys / Group version counter ★"
          ]
        },
        {
          "label": "An occasional cleanup by name pattern",
          "hint": "Scan MATCH · Unlink",
          "cards": [
            "Invalidating many keys / SCAN + UNLINK",
            "Invalidating many keys / KEYS (don't)"
          ]
        }
      ]
    },
    {
      "label": "Setting how long data lives (TTL)",
      "hint": "Set + TTL · GetEx · rand",
      "q": "What kind of lifetime do you want?",
      "options": [
        {
          "label": "A simple fixed lifetime",
          "hint": "Set(key, v, 30*time.Minute)",
          "cards": [
            "TTL / Fixed TTL"
          ]
        },
        {
          "label": "A slightly random lifetime so keys do not expire together",
          "hint": "Set + rand.Int63n",
          "cards": [
            "TTL / TTL + jitter ★"
          ]
        },
        {
          "label": "Extended every time it is used (sessions)",
          "hint": "GetEx",
          "cards": [
            "TTL / Sliding (GetEx)"
          ]
        },
        {
          "label": "No lifetime, and why that is dangerous",
          "hint": "Set(key, v, 0)",
          "cards": [
            "TTL / No TTL (don't)"
          ]
        }
      ]
    },
    {
      "label": "Keeping the database from being overwhelmed",
      "hint": "singleflight · SetNX · Bloom filter",
      "q": "What is the problem?",
      "options": [
        {
          "label": "Many requests ask for the same data when its cache expires",
          "hint": "singleflight.Do · SetNX",
          "q": "Which protection?",
          "options": [
            {
              "label": "No protection, just to see the problem",
              "hint": "Get + query DB",
              "cards": [
                "Stampede / No protection"
              ]
            },
            {
              "label": "Merge identical requests inside one app (the simplest)",
              "hint": "singleflight.Group · Do",
              "cards": [
                "Stampede / singleflight ★"
              ]
            },
            {
              "label": "The same, but keeps working if the first request is cancelled",
              "hint": "singleflight + context.WithoutCancel",
              "cards": [
                "Stampede / singleflight + WithoutCancel ★"
              ]
            },
            {
              "label": "Only one instance across all servers may load",
              "hint": "SetNX + Del",
              "cards": [
                "Stampede / SET NX lock (across instances)"
              ]
            },
            {
              "label": "Reload before it expires, for a few very hot keys",
              "hint": "TTL · SetNX + go func",
              "cards": [
                "Stampede / Refresh-ahead"
              ]
            },
            {
              "label": "Reload early for many hot keys",
              "hint": "XFetch · rand · TTL",
              "cards": [
                "Stampede / Probabilistic refresh (XFetch)"
              ]
            }
          ]
        },
        {
          "label": "Requests keep asking for data that does not exist",
          "hint": "redis.Nil · Bloom filter",
          "q": "Where do you want to stop them?",
          "options": [
            {
              "label": "Remember the \"not found\" answer for a short time",
              "hint": "Set + TTL pendek",
              "cards": [
                "Penetration and avalanche / Cache \"not found\" ★"
              ]
            },
            {
              "label": "Reject IDs whose format is clearly wrong",
              "hint": "validasi ID",
              "cards": [
                "Penetration and avalanche / Input validation ★"
              ]
            },
            {
              "label": "A huge number of random IDs",
              "hint": "Bloom filter",
              "cards": [
                "Penetration and avalanche / Bloom filter"
              ]
            }
          ]
        },
        {
          "label": "Many keys expire together or Redis just restarted",
          "hint": "Set · jitter · rate.Limiter",
          "q": "How do you want to handle it?",
          "options": [
            {
              "label": "Fill the cache ahead of time after a deploy or restart",
              "hint": "Set · time.Sleep",
              "cards": [
                "Penetration and avalanche / Gradual warm-up"
              ]
            },
            {
              "label": "Queue the loads so the database is not flooded",
              "hint": "chan struct{} · semaphore",
              "cards": [
                "Penetration and avalanche / Database queue"
              ]
            },
            {
              "label": "Stop keys expiring together with a randomised lifetime",
              "hint": "Set + rand.Int63n",
              "cards": [
                "TTL / TTL + jitter ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Making the cache faster in app memory",
      "hint": "local.Get · Publish · Subscribe",
      "q": "What are you sorting out?",
      "options": [
        {
          "label": "Keep a copy in app memory in front of Redis",
          "hint": "local.Get + rdb.Get · local.Set",
          "cards": [
            "Multi-level cache / L1 memory + L2 Redis ★"
          ]
        },
        {
          "label": "Copies on all instances must be refreshed too",
          "hint": "Publish · Subscribe",
          "cards": [
            "Multi-level cache / L1 invalidation via Pub/Sub ★"
          ]
        },
        {
          "label": "Use a library that already has a local cache",
          "hint": "cache.New · LocalCache",
          "cards": [
            "Multi-level cache / go-redis/cache with LocalCache"
          ]
        },
        {
          "label": "One hot key overloads a single Redis node",
          "hint": "key:{n} · rand",
          "cards": [
            "Multi-level cache / Hot key copies"
          ]
        }
      ]
    },
    {
      "label": "Choosing how to store values",
      "hint": "json.Marshal · HSet · msgpack",
      "q": "What does the data look like?",
      "options": [
        {
          "label": "The default choice for most data",
          "hint": "json.Marshal · Set · Get",
          "cards": [
            "Value format / JSON in a String ★"
          ]
        },
        {
          "label": "The same response for every user, sent as is",
          "hint": "Get · c.Send",
          "cards": [
            "Value format / Ready-to-send JSON"
          ]
        },
        {
          "label": "An object whose fields change on their own often",
          "hint": "HSet · HGetAll · HIncrBy",
          "cards": [
            "Value format / Hash per field"
          ]
        },
        {
          "label": "Very high traffic and the data size must shrink",
          "hint": "msgpack.Marshal",
          "cards": [
            "Value format / msgpack"
          ]
        }
      ]
    },
    {
      "label": "Handling a Redis that runs out of memory",
      "hint": "maxmemory · maxmemory-policy",
      "q": "What is the Redis used for?",
      "options": [
        {
          "label": "Holds important data, an error is better than silent loss",
          "hint": "noeviction",
          "cards": [
            "Memory and eviction / noeviction (default)"
          ]
        },
        {
          "label": "Cache only, drop what was used longest ago",
          "hint": "allkeys-lru",
          "cards": [
            "Memory and eviction / allkeys-lru"
          ]
        },
        {
          "label": "Cache only, keep the most popular keys",
          "hint": "allkeys-lfu",
          "cards": [
            "Memory and eviction / allkeys-lfu ★"
          ]
        },
        {
          "label": "Shared between cache and important data",
          "hint": "volatile-lru",
          "cards": [
            "Memory and eviction / volatile-lru"
          ]
        }
      ]
    }
  ]
}
```

## Setup used

```go
import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"math/rand/v2"
	"time"

	"github.com/redis/go-redis/v9"
	"golang.org/x/sync/singleflight"
)

var ctx = context.Background()

var rdb = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

type Product struct {
	ID    int64  `json:"id"`
	Name  string `json:"name"`
	Price int64  `json:"price"`
}

var ErrNotFound = errors.New("product not found")

// key name: <app>:<entity>:<version>:<id>
func productKey(id int64) string {
	return fmt.Sprintf("shop:product:v1:%d", id)
}

// TTL + 0–10% random so keys do not expire together
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}

// your database code, knows nothing about the cache
var (
	findProduct func(ctx context.Context, id int64) (*Product, error) // SELECT; ErrNotFound if missing
	saveProduct func(ctx context.Context, p *Product) error           // UPDATE + commit
)
```

`GetOrLoad` is the generic helper from the [Cache-Aside in Go](#caching--cache-aside) chapter: check Redis, call `load` on a miss, then store the result as JSON with a TTL. The `// ...` comments below the code show the measured results.

## Reading from the cache

**What it is for:** speeding up data that is read often (product details, profiles, the category list) without taking the app down when Redis has a problem.

**Input:** `id` = product ID, `key` = cache key name, `addr` = Redis address.

<div class="versions">

#### Three results of Get ★

`Get(...).Bytes()` has **three** possible results, not two.

- `err == nil`: a **hit**. `raw` holds the JSON, ready to decode.
- `errors.Is(err, redis.Nil)`: a **miss**, the key does not exist yet. This is normal, not an error.
- Any other error: Redis is down or timed out. Log it, then still load from the database. This is called *fail open*.

**Use it when:** every time you read the cache, including inside a helper.

**Watch out:** a miss and a dead Redis both give `err != nil`. If both are handled the same way, one of them is handled wrong.

```go
raw, err := rdb.Get(ctx, key).Bytes()
switch {
case err == nil:
	// hit: raw =
	// {"id":42,"name":"Kopi","price":25000}
case errors.Is(err, redis.Nil):
	// miss: err = redis: nil → load from
	// the database
default:
	// Redis problem: err = dial tcp ...:
	// i/o timeout → log, load from the
	// database
}
```

#### Manual cache-aside

The cache-aside flow is written directly inside the function that reads the data.

- Check Redis first. On a hit with valid JSON, return it straight away.
- On a miss, load from the database with `findProduct`. A database error goes back to the caller and is **not** stored in the cache.
- Store the JSON with TTL + jitter. If `Set` fails, the user still gets correct data.

**Use it when:** only one or two places are cached, or the flow needs a special step.

**Watch out:** the same flow is easily copied into many functions. Once there are three or more places, move it into a helper (read-through).

```go
key := productKey(id)
if raw, err := rdb.Get(ctx, key).Bytes();
	err == nil {
	var p Product
	if json.Unmarshal(raw, &p) == nil {
		return &p, nil // HIT
	}
}
p, err := findProduct(ctx, id)
if err != nil {
	// database errors are not cached
	return nil, err
}
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
return p, nil
```

#### Read-through: GetOrLoad helper ★

The check, load and store steps are wrapped in **one generic function**. The caller only passes the key, the TTL and how to load the data.

- `load` is called only on a miss. Test: 3 calls in a row, `load` ran once.
- The result type is inferred from `load`. Here `p` is a `*Product`.
- If `load` fails, the error is returned and no key is stored (`Exists` = 0).
- If Redis is down, `GetOrLoad` still returns the data from the database.

**Use it when:** many entities are cached with the same flow.

**Watch out:** this basic helper is not stampede-safe yet. When the key is empty, 500 concurrent requests give 500 queries. Add singleflight (see the Stampede section).

```go
p, err := GetOrLoad(
	ctx,
	rdb,
	productKey(id),
	30*time.Minute,
	func(
		ctx context.Context,
	) (*Product, error) {
		// only called on a miss
		return findProduct(ctx, id)
	},
)
// 3 calls in a row → findProduct ran once
```

#### go-redis/cache library (Once)

`Once` from `github.com/go-redis/cache/v9` does the whole cache-aside flow in one call.

- `cache.New`: created once at startup, wraps your existing Redis client.
- `Value`: must be a pointer. The result is written there, whether it comes from the cache or from `Do`.
- `Do`: called only on a miss. It has built-in singleflight: 100 concurrent requests, `Do` ran once.
- An empty `TTL` becomes 1 hour. Values are stored as msgpack (binary), not JSON.

**Use it when:** you want a local cache and compression without writing them yourself.

**Watch out:** `Once` uses the `Ctx` of the first request. Test: the first request was cancelled, 100 out of 100 requests failed. With `context.WithoutCancel` + a timeout, 100 out of 100 succeeded. The library has had no new release since v9.0.0 (2023).

```go
// once at startup
mycache := cache.New(&cache.Options{
	Redis: rdb,
})

var p Product
err := mycache.Once(&cache.Item{
	Ctx:   ctx,
	Key:   productKey(id),
	Value: &p, // the result is written here
	TTL:   30 * time.Minute,
	Do: func(*cache.Item) (any, error) {
		// only on a miss
		return findProduct(ctx, id)
	},
})
// 100 concurrent requests → Do ran once
```

#### Fail when Redis errors (don't)

This version returns an error to the user when Redis has a problem. This is *fail closed*.

- Test with Redis down: this version gives `dial tcp ...: i/o timeout`, so the request fails.
- Under the same conditions, `GetOrLoad` (fail open) still returns the product from the database.

**Use it when:** never for a cache. Only for data that is **stored** in Redis (sessions, OTPs) and has no copy in the database.

**Watch out:** Redis down means the whole app is down, even though the database is healthy.

```go
raw, err := rdb.Get(ctx, key).Bytes()
if err != nil &&
	!errors.Is(err, redis.Nil) {
	// WRONG for a cache: Redis down → HTTP
	// 500
	return nil, err
}
// Redis down: this version err = dial tcp
// ...: i/o timeout
// GetOrLoad (fail open) still returns the
// product from the database
```

#### Short client timeouts ★

These options make the client give up quickly when Redis has a problem, so the request moves on to the database.

- `DialTimeout` and `DialerRetries`: the defaults are 5 seconds × 5 connection attempts. Test against a host that does not answer: one `Get` took **25.4 seconds**. With these settings: 200 ms.
- `ReadTimeout` and `WriteTimeout`: the default is 5 seconds. Test against a stuck Redis (connection open but no reply): 5 seconds, with these settings 200 ms.
- `MaxRetries: -1`: failed commands are not retried (the default is 3 retries).
- `ContextTimeoutEnabled: true`: without it, a `ctx` with a 50 ms deadline is ignored (still 5 seconds). With it, the call stops at 50 ms.

**Use it when:** every Redis client used for caching.

**Watch out:** do not make them so small that normal commands time out. Check Redis p99 latency first (usually under 1–2 ms on the same network).

```go
rdb := redis.NewClient(&redis.Options{
	Addr: addr,
	DialTimeout: 200 * time.Millisecond,
	DialerRetries: 1,
	ReadTimeout: 200 * time.Millisecond,
	WriteTimeout: 200 * time.Millisecond,
	MaxRetries: -1,
	ContextTimeoutEnabled: true,
})
// Redis not answering: default 25.4 seconds
// per Get, with these settings 200 ms
```

</div>

**Recommendation:** `GetOrLoad` (read-through) that tells hit, miss and error apart, plus short client timeouts. Redis errors are only logged and the request is still served from the database. Details in [Cache-Aside in Go](#caching--cache-aside) and [go-redis/cache Library](#caching--library).

## Write patterns

**What it is for:** keeping the cache in line with the database when data changes, for example an admin changing a price, a user saving a profile, or an article getting a new view.

**Input:** `p` = the changed `*Product`, `addViews` = your database function (`UPDATE articles SET views = views + n`).

<div class="versions">

#### Delete on write ★

Change the database first, then **delete** the key. The next read misses and loads the new value.

- `saveProduct`: UPDATE + commit. If it fails, the cache is left alone.
- `Del`: throws away the old copy. A delete can never put a wrong value into the cache.
- If `Del` fails, just log it. The TTL fixes it later.

**Use it when:** almost all data. This is the standard partner of cache-aside.

**Watch out:** the first read after a write always misses. Test: 1 extra load after every change.

```go
// UPDATE + commit
if err := saveProduct(ctx, p); err != nil {
	return err
}
if err := rdb.Del(
	ctx,
	productKey(p.ID),
).Err(); err != nil {
	// do not fail: the TTL fixes it
	log.Printf("cache del: %v", err)
}
// next read: miss → loads the new price
```

#### Write-through

After the database changes, the cache is **filled** with the new value instead of deleted.

- The next read hits the new value straight away. Test: price 30000 was read without a database load.
- A TTL is still set as a safety net.

**Use it when:** data is read again right after it is written, for example a user saves a profile and the page reloads.

**Watch out:** two writers can finish in reverse order and leave the old value in the cache. Test with 2000 random runs: 28.8% ended stale. Do not use `Set(..., 0)` here, because TTL 0 removes the old TTL (the result is TTL -1, never expires).

```go
if err := saveProduct(ctx, p); err != nil {
	return err
}
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	productKey(p.ID),
	b,
	withJitter(15*time.Minute),
)
// next read: hits the new price, no load
```

#### Write-behind

Write to Redis now and copy to the database **later** in batches.

- `Incr`: each view is a single Redis command, no database.
- `GetDel`: the worker reads the number and resets the key in one atomic step. Test: 1000 concurrent `Incr`, `GetDel` = 1000, key gone.
- If the database update fails, `IncrBy` puts the number back to retry later.
- If the key is empty, `GetDel` returns `redis.Nil`, so `n = 0` and the database is not touched.

**Use it when:** counters that are written very often (views, likes) where losing a few is acceptable.

**Watch out:** numbers not yet copied are lost if Redis loses its data (a crash without persistence). Never for money or stock.

```go
// each view: no database
rdb.Incr(ctx, "views:article:42")

// worker, every minute:
n, err := rdb.GetDel(
	ctx,
	"views:article:42",
).Int64()
if err == nil && n > 0 {
	if err := addViews(ctx, 42, n);
		err != nil {
		// put it back, retry later
		rdb.IncrBy(
			ctx,
			"views:article:42",
			n,
		)
	}
}
// 1000 concurrent Incr → n = 1000
```

#### TTL only (write-around)

Write to the database only. The cache is not touched, and the old value disappears when the TTL runs out.

- The simplest option: no invalidation code.
- Test with a 1-second TTL: right after the write it still read 35000 (old), after 1.1 seconds it read 40000 (new).

**Use it when:** data that may lag for the whole TTL: dashboards, reports, rates from an external API.

**Watch out:** data can be stale for up to the full TTL. Not for data users expect to change immediately.

```go
// write the database only, the cache is not
// touched
err := saveProduct(ctx, p)
// next read: old value until the TTL runs
// out
// test with 1-second TTL: right away 35000
// (old), after 1.1 seconds 40000
```

</div>

**Recommendation:** delete on write for almost all data, TTL only for data that may lag, and write-behind only for counters. Use write-through only when data must be fresh immediately, and still with a TTL. Details in [Caching Patterns](#caching--pola).

## Write order and races

**What it is for:** stopping the cache from being filled with an old value when writers and readers run at the same time, for example a price changes while the product page is busy.

**Input:** `p` = the changed `*Product`, `key` = `productKey(p.ID)`.

<div class="versions">

#### Database first, then Del ★

The safe order: **UPDATE + commit**, then delete the key.

- After the commit, every reader that misses is sure to load the new value.
- Inside a transaction, delete **after** the commit. Before the commit, other connections still see the old data.
- Test with 2000 random orderings (2 writers, 3 readers): the cache ended stale 7 times (**0.3%**). The rest comes from a slow reader that read the old value before the update and wrote it to the cache after the `Del`.

**Use it when:** every change to cached data.

**Watch out:** that remaining 0.3% only disappears when the TTL runs out. If data must never be stale, add a delayed double delete.

```go
// 1. UPDATE + commit first
err := saveProduct(ctx, p)
if err == nil {
	rdb.Del(ctx, key) // 2. then delete
}
// test with 2000 random runs: cache stale 7
// times (0.3%)
```

#### Del first, then database (wrong)

The key is deleted **before** the database changes.

- Between the `Del` and the commit, a reader can miss, load the **old** value, and put it back in the cache.
- Fixed-order test: the cache holds `lama` (old), the database holds `baru` (new).
- Test with 2000 random runs: **68.7%** ended stale.

**Use it when:** never.

**Watch out:** the same mistake happens if `Del` is called inside a transaction before the commit.

```go
// WRONG: deleted first
rdb.Del(ctx, key)
// a reader can load the old value meanwhile
err := saveProduct(ctx, p)
// test with 2000 random runs: cache stale
// 68.7%
```

#### Set on write (update)

After the database changes, the new value is `Set` into the cache.

- Two writers A and B: database gets A, then B. B writes the cache, then the slow A writes the cache last.
- Fixed-order test: the cache holds `A`, the database holds `B`. With `Del` in the same order, the cache is empty and then filled with `B`.
- Test with 2000 random runs: **28.8%** ended stale.

**Use it when:** write-through, and only with a short TTL.

**Watch out:** this race happens whenever there are two writers for the same key. `Del` does not have this problem, because a delete can never put a wrong value in.

```go
err := saveProduct(ctx, p)
if err == nil {
	b, _ := json.Marshal(p)
	// a slow writer can overwrite the new
	// value
	rdb.Set(ctx, key, b, 15*time.Minute)
}
// test with 2000 random runs: cache stale
// 28.8%
```

#### Delayed double delete

Delete the key once after the commit, then **once more** a moment later.

- First `Del`: throws away the old copy as usual.
- `time.AfterFunc`: the second `Del` cleans up an old value written by a slow reader in between.
- `context.Background()` is used because the request `ctx` may already be finished when the second `Del` runs.
- Test with 2000 random runs (20 ms delay, slowest reader 3 ms): the cache ended stale **0** times.

**Use it when:** data that is read often and must not stay stale until the TTL runs out.

**Watch out:** the delay must be longer than the slowest reader's load. Every write becomes two `Del` commands, plus one extra miss after the second `Del`.

```go
err := saveProduct(ctx, p)
if err == nil {
	rdb.Del(ctx, key)
	time.AfterFunc(time.Second, func() {
		// clean up an old value from a slow
		// reader
		rdb.Del(context.Background(), key)
	})
}
// test with 2000 random runs: cache stale 0
// times
```

</div>

**Recommendation:** database + commit first, then `Del`, with a TTL as a safety net. Add a delayed double delete only for data that must not be stale. Details in [Invalidation](#caching--invalidasi).

## Key design

**What it is for:** naming keys so they do not clash, do not leak data between users, and can be replaced when the data format changes.

**Input:** `userID` = logged-in user ID, `catID`, `page`, `sortBy` = list parameters, `f` = `ProductFilter` from the [Key Design & TTL](#caching--key-ttl) chapter.

<div class="versions">

#### Prefix + version ★

The format `<app>:<entity>:<version>:<id>`, from general to specific.

- `shop:`: several apps can share one Redis without clashing.
- `v1`: when the struct shape changes, switch to `v2`. New code only reads `v2` keys, and `v1` keys disappear when their TTL runs out.
- Test: old-format JSON (`"price":"25000"`) failed to decode into the new struct, while the `v2` key was just a normal miss (`redis: nil`).

**Use it when:** every cache key.

**Watch out:** forgetting to bump the version when the struct changes means every hit fails to decode until the TTL runs out.

```go
// "shop:product:v1:42"
key := productKey(42)
// struct changed → switch to
// "shop:product:v2:42"
```

#### Per-user data ★

If the result depends on **who** is asking, the user (or tenant) ID must be in the key.

- Without the user ID, the cached data of the first user is shown to everyone.
- Test: without `user=`, user 2 saw user 1's cart (`kopi`). With `user=`, user 2 saw their own (`teh`).

**Use it when:** carts, profiles, permissions, group pricing, data filtered by access rights.

**Watch out:** this is not just stale data, it is a **data leak**. Check every key that holds personal data.

```go
key := fmt.Sprintf(
	"shop:cart:v1:user=%d",
	userID,
)
// without user=...: user 1's cart ("kopi")
// is also shown to user 2
```

#### List with parameters

Every input that changes the result goes into the key.

- Page, category, sort order, language, currency: each one gives a different key.
- Result: `shop:products:list:v1:cat=5:page=2:sort=price`.

**Use it when:** lists with a few known parameters.

**Watch out:** a forgotten parameter makes page 2 and page 3 share the same cache. For lists, invalidate with a version counter (see the next section).

```go
key := fmt.Sprintf(
	"shop:products:list:v1:cat=%d:page=%d:sort=%s",
	catID,
	page,
	sortBy,
)
// "shop:products:list:v1:cat=5:page=2:sort=price"
```

#### Hash of the filter

For searches with many filters, normalize the parameters first, then turn them into a short code.

- `sort.Strings`: tags `["b","a"]` and `["a","b"]` are the same search, so sort them first.
- `json.Marshal` of a struct: fields always come out in the same order.
- First 8 bytes of `sha256`: the key is always 40 characters, however long the filter is.
- Test: with `sort.Strings` the key was the same (`...:642a94cdc45f561d`). Without it, the keys differed.

**Use it when:** searches with free filters, tags or price ranges.

**Watch out:** a hashed key is not human-readable and cannot be deleted per filter. Delete the group with a version counter or a short TTL.

```go
// ["b","a"] and ["a","b"] = the same search
sort.Strings(f.Tags)
b, _ := json.Marshal(f)
sum := sha256.Sum256(b)
key := "shop:products:search:v1:" +
	hex.EncodeToString(sum[:8])
// tags sorted: same key; without
// sort.Strings: different key
```

</div>

**Recommendation:** every key gets a prefix + version, personal data must include the user ID, and searches with many filters use a hash of the normalized filter. Details in [Key Design & TTL](#caching--key-ttl).

## Invalidating many keys

**What it is for:** throwing away every cache entry affected by one change, for example a product edit that must refresh its details, lists and search results.

**Input:** `catID`, `page` = list parameters.

<div class="versions">

#### Del several keys

`Del` accepts many keys in one command.

- The result is the number of keys **actually** deleted. Test: `Del` of 4 keys, 3 of which existed, returned 3.
- Missing keys are ignored, not an error.

**Use it when:** the affected key names are known (product details + category list).

**Watch out:** in Redis Cluster, a `Del` with keys in different slots is rejected (`CROSSSLOT`). Use a pipeline, one `Del` per key.

```go
n, err := rdb.Del(
	ctx,
	productKey(42),
	"shop:categories:v1",
).Result()
// n = number of keys actually deleted
```

#### Group version counter ★

Keep one version number for the group, and put that number into every key of the group.

- Read: get the version first. If it does not exist yet, `Int64()` returns 0 (with `redis.Nil`).
- Change: `Incr` the version. All old keys stop being read, because the code now looks for keys with the new number.
- Test: after `Incr`, key `...:v1:1:cat=5:page=1` was a miss. The old-version key was still there with its TTL and disappears on its own.

**Use it when:** lists and search results, where you cannot know which pages contain the product.

**Watch out:** one extra `Get` on every read. Combine it with `MGet` or a pipeline, or keep the version in memory for a few seconds. Old keys must have a TTL, because they are never deleted by hand.

```go
// 0 if it does not exist
ver, _ := rdb.Get(
	ctx,
	"shop:products:ver",
).Int64()
key := fmt.Sprintf(
	"shop:products:list:v1:%d:cat=%d:page=%d",
	ver,
	catID,
	page,
)

// a product changed: every product list is
// outdated with one command
rdb.Incr(ctx, "shop:products:ver")
```

#### SCAN + UNLINK

Find keys by pattern a little at a time, then delete them in batches.

- `Scan(..., 500)`: takes about 500 keys per step without locking Redis for long.
- `Unlink`: deletes the keys and frees their memory in the background.
- Test: 1234 keys deleted with 3 `Unlink` calls. While SCAN ran over 300,000 keys, a `PING` from another client did not wait (0 ms).

**Use it when:** occasional cleanup, for example an admin endpoint or after a migration.

**Watch out:** SCAN over 300,000 keys took 445 ms, much longer than a version counter. Do not use it on every write.

```go
iter := rdb.Scan(
	ctx,
	0,
	"shop:product:v1:*",
	500,
).Iterator()
batch := make([]string, 0, 500)
for iter.Next(ctx) {
	batch = append(batch, iter.Val())
	if len(batch) == 500 {
		rdb.Unlink(ctx, batch...)
		batch = batch[:0]
	}
}
if len(batch) > 0 {
	rdb.Unlink(ctx, batch...)
}
// 1234 keys → 3 Unlink calls
```

#### KEYS (don't)

`Keys` checks **all** keys in a single command.

- Redis runs commands one at a time, so while `KEYS` runs, every other client waits.
- Test with 300,000 keys: `KEYS` took 165 ms, and a `PING` from another client had to wait 89 ms.

**Use it when:** only on a local Redis for debugging.

**Watch out:** in production with millions of keys, Redis can stop responding for several seconds.

```go
keys := rdb.Keys(
	ctx,
	"shop:product:v1:*",
).Val()
// 300,000 keys: 165 ms, other clients wait
// 89 ms
```

</div>

**Recommendation:** `Del` for keys whose names you know, a version counter for lists and searches, and SCAN + UNLINK only for occasional cleanup. Never `KEYS` in production. Details in [Key Design & TTL](#caching--key-ttl) and [Invalidation](#caching--invalidasi).

## TTL

**What it is for:** deciding how long data may lag, and acting as a safety net when an invalidation is missed.

**Input:** `key`, `b` = product JSON, `sessionKey` = session key.

<div class="versions">

#### Fixed TTL

Each key lives exactly as long as the TTL from the moment it is written.

- Easy to predict: `TTL` shows 30 minutes.
- Test: 1000 keys written together with a 30-minute TTL all expired in the same second (0 seconds apart).

**Use it when:** keys written one at a time at random moments, for example by normal cache-aside.

**Watch out:** keys written together (warm-up, after a deploy) also expire together. That is an avalanche.

```go
rdb.Set(ctx, key, b, 30*time.Minute)
// 1000 keys written together → expire in
// the same second
```

#### TTL + jitter ★

Add 0–10% random time to the TTL with `withJitter`.

- `rand.N(ttl/10)`: for 30 minutes, that is 0–3 extra minutes.
- Test with 1000 keys: expiry was spread from minute 30 to minute 33, about 150–180 keys per 30 seconds.

**Use it when:** every cache `Set`.

**Watch out:** jitter must be used in **every** place that writes the cache, including warm-up and write-through.

```go
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
// 1000 keys → expiry spread between 30 and
// 33 minutes
```

#### No TTL (don't)

`Set` with TTL `0` stores the key **forever**.

- Test: `TTL` = -1, meaning the key never expires.
- Forgetting one delete means the data is stale forever.
- Redis memory keeps growing. With `volatile-lru`, keys without a TTL are never evicted.

**Use it when:** never for a cache. Only for permanent data such as configuration.

**Watch out:** `Set(..., 0)` on a key that already has a TTL also **removes** its old TTL.

```go
rdb.Set(ctx, key, b, 0)
// TTL = -1: never expires
```

#### Sliding (GetEx)

`GetEx` reads the value and resets its TTL at the same time. The key expires after N minutes **without activity**.

- Test with a 2-second TTL and a read every second: after 3 seconds, the key read with plain `Get` was gone, the key read with `GetEx` was still there with a 2-second TTL.
- After 2.1 seconds without reads, the `GetEx` key was gone too.
- A missing key: `redis.Nil`, the same as `Get`.

**Use it when:** login sessions that log out automatically after 30 minutes of no use.

**Watch out:** not for cached data. A popular key keeps getting extended and is never reloaded, so a missed invalidation is never fixed.

```go
val, err := rdb.GetEx(
	ctx,
	sessionKey,
	30*time.Minute,
).Result()
// every read: the 30-minute countdown
// starts again from zero
```

</div>

**Recommendation:** TTL + jitter on every cache key, with the TTL matched to how long the data may lag. Sliding only for sessions. Never TTL 0 for a cache. Details in [Key Design & TTL](#caching--key-ttl).

## Stampede

**What it is for:** stopping hundreds of requests from running the same heavy query when a hot key (homepage, viral product) expires.

**Input:** `id` = product ID, `key` = key name, `ttl` = normal TTL, `token` = random string (`uuid.NewString()`), `refresh` = your function that reloads and `Set`s again, `delta` = duration of the last load, `beta` = 1.0.

<div class="versions">

#### No protection

Plain cache-aside (`GetOrLoad`) with nothing added.

- When the key is empty, every request arriving together misses and goes to the database.
- Test: 500 concurrent requests, 100 ms query, gave **500** queries.

**Use it when:** keys that are rarely read at the same moment, or light queries.

**Watch out:** the database slows down, queries take longer, and requests pile up.

```go
p, err := GetOrLoad(
	ctx,
	rdb,
	productKey(id),
	30*time.Minute,
	func(
		ctx context.Context,
	) (*Product, error) {
		return findProduct(ctx, id)
	},
)
// 500 concurrent requests on an empty key →
// 500 queries
```

#### singleflight ★

`group.Do` merges calls for the same key inside one process. Only one runs; the rest wait and share the same result.

- `group`: created **once** outside the function and shared by all requests.
- Test: 500 concurrent requests, **1** query. The third value (`shared`) was `true` for all 500 callers, including the one that ran the function.
- With 10 app instances: 500 requests, 10 queries (1 per instance).
- singleflight is not a cache: 3 sequential calls without Redis still gave 3 queries.

**Use it when:** every `GetOrLoad` call. It is the first and simplest guard.

**Watch out:** the function inside `Do` uses the first caller's `ctx`. Use `WithoutCancel` (next card).

```go
// once, outside the function
var group singleflight.Group

v, err, _ := group.Do(
	productKey(id),
	func() (any, error) {
		return GetOrLoad(
			ctx,
			rdb,
			productKey(id),
			30*time.Minute,
			func(
				ctx context.Context,
			) (*Product, error) {
				return findProduct(ctx, id)
			},
		)
	},
)
// 500 concurrent requests → 1 query
```

#### singleflight + WithoutCancel ★

The load uses a `ctx` that is not cancelled even if the first request is cancelled, but still has a deadline.

- `context.WithoutCancel(ctx)`: a new `ctx` that is not cancelled. Its values (request ID) are kept.
- `WithTimeout(..., 5*time.Second)`: still a limit, so it does not hang if the database is stuck.
- `v.(*Product)`: `Do` returns `any`. Check `err` first, because `v` is `nil` on error.
- Test: the first request was cancelled after 20 ms, 499 others were waiting. With `WithoutCancel`: 500 succeeded. Without: **500 failed**. Still 1 query.

**Use it when:** every singleflight called from an HTTP request.

**Watch out:** a request that was already cancelled still waits until the load finishes (at most 5 seconds).

```go
v, err, _ := group.Do(
	productKey(id),
	func() (any, error) {
		loadCtx, cancel :=
			context.WithTimeout(
				context.WithoutCancel(ctx),
				5*time.Second,
			)
		defer cancel()
		return findProduct(loadCtx, id)
	},
)
if err != nil {
	return nil, err // v = nil on error
}
return v.(*Product), nil
// first request cancelled: with
// WithoutCancel 500 succeed, without 500
// fail
```

#### SET NX lock (across instances)

A lock in Redis that applies to **all** instances. Only the lock holder loads from the database.

- `SetNX`: succeeds only if `lockKey` does not exist yet. The lock lives 10 seconds so it is not stuck forever if the process dies.
- Those without the lock wait 50 ms, then read the cache again.
- `unlockScript`: the Lua script from the [Stampede, Penetration & Avalanche](#caching--masalah-klasik) chapter. It only deletes the lock if it still holds our token. Test: unlocking with another token returned 0, and the other owner's lock stayed.
- Test: 10 clients × 50 concurrent requests gave **1** query. The longest wait was 240 ms.

**Use it when:** there are very many instances **and** the query is very heavy, so even 1 query per instance overloads the database.

**Watch out:** many things can go wrong: the lock expiring while the load is still running, deleting another process's lock, how long to wait, and Redis errors (which must go straight to the database).

```go
gotLock, err := rdb.SetNX(
	ctx,
	"lock:"+key,
	token,
	10*time.Second,
).Result()
if err == nil && gotLock {
	defer unlockScript.Run(
		context.Background(),
		rdb,
		[]string{"lock:" + key},
		token,
	)
	// check the cache once more, then load
	// from the database and Set
} else {
	// then read the cache again
	time.Sleep(50 * time.Millisecond)
}
// 10 clients × 50 requests → 1 query,
// longest wait 240 ms
```

#### Refresh-ahead

Hot keys are reloaded in the background **before** they expire, so users never hit a miss.

- `PTTL`: on a hit, check the key's remaining lifetime.
- If less than 10% of the TTL is left, the process that wins `SetNX` runs `refresh` in a goroutine. The user still gets `val` immediately.
- Test: 100 readers with 0.9 seconds left (10-second TTL): all 100 were served straight away, `refresh` ran **once**, and the TTL went back to 10 seconds.

**Use it when:** a few very hot keys, for example the homepage.

**Watch out:** it only works if someone reads the key while little lifetime is left. If nobody does, the key still expires, so keep singleflight too.

```go
if sisa := rdb.PTTL(ctx, key).Val();
	sisa > 0 &&
	sisa < ttl/10 {
	if ok, _ := rdb.SetNX(
		ctx,
		"refresh:"+key,
		1,
		30*time.Second,
	).Result(); ok {
		// the user does not wait
		go refresh(key)
	}
}
// 100 readers near expiry → all served
// straight away, refresh ran once
```

#### Probabilistic refresh (XFetch)

Each reader has a small chance to refresh early, and the chance grows as the key gets closer to expiring.

- Formula: refresh if `remaining < -delta × beta × ln(random)`. The chance is e^(-remaining/delta).
- Test with `delta` 100 ms (200,000 draws): 1 second left → 0.006%, 300 ms left → 5%, 100 ms left → 37%, 10 ms left → 90%.
- No lock needed. Rarely read keys are rarely refreshed.

**Use it when:** many hot keys, where a refresh lock feels like too much.

**Watch out:** several readers can be picked at the same moment. Pair it with singleflight inside `refresh`. `delta` must be measured from the real load time.

```go
sisa := rdb.PTTL(ctx, key).Val()
if float64(sisa) < -float64(
	delta,
)*beta*math.Log(rand.Float64()) {
	// the closer to expiry, the higher the
	// chance
	go refresh(key)
}
// delta 100 ms: 1 s left → 0.006%, 300 ms →
// 5%, 100 ms → 37%, 10 ms → 90%
```

</div>

**Recommendation:** singleflight + `WithoutCancel` on every `GetOrLoad` call. A SET NX lock only with very many instances and very heavy queries. Refresh-ahead only for a few keys that must never miss. Details in [Stampede, Penetration & Avalanche](#caching--masalah-klasik).

## Penetration and avalanche

**What it is for:** protecting the database from requests for data that does not exist (bots asking for random IDs), and from a flood of queries when the cache is empty (after a deploy or a Redis restart).

**Input:** `id` = product ID from the URL, `ids` = the most important IDs for warm-up, `perDetik` = keys per second limit, `loadJSON` = your function that loads a product as JSON.

<div class="versions">

#### Cache "not found" ★

The "does not exist" answer is stored too, with a special marker and a short TTL.

- A hit holding `__notfound__`: answer `ErrNotFound` straight away without the database.
- `ErrNotFound` from the database: store the marker for 1 minute.
- Other errors (database down) are **not** stored.
- Test: 100 requests for ID 999, which does not exist. Without the marker: 100 queries. With the marker: **1** query.

**Use it when:** detail endpoints whose ID comes from the URL.

**Watch out:** a newly created product stays "not found" while the marker exists. Test: product 999 was created and still returned `product not found`; after `Del` it showed up immediately. So delete the key on create.

```go
raw, err := rdb.Get(
	ctx,
	productKey(id),
).Result()
if err == nil && raw == "__notfound__" {
	// database not touched
	return nil, ErrNotFound
}
p, err := findProduct(ctx, id)
if errors.Is(err, ErrNotFound) {
	// short TTL
	rdb.Set(
		ctx,
		productKey(id),
		"__notfound__",
		time.Minute,
	)
}
// 100 requests for a missing ID: without
// marker 100 queries, with marker 1
```

#### Input validation ★

Reject IDs whose format is surely wrong **before** touching Redis or the database.

- Numeric IDs: must be positive. UUID IDs: `uuid.Validate(id)` returns an error for a bad format (`invalid UUID length: 3`).
- Test: 100 requests for ID -1 gave 0 queries and no key in Redis.

**Use it when:** always, at the start of the handler or use case.

**Watch out:** validation only rejects bad formats. A well-formed ID that does not exist still needs the "not found" cache.

```go
if id <= 0 {
	// no Redis, no database
	return nil, ErrNotFound
}
// 100 requests for ID -1 → 0 queries
```

#### Bloom filter

A memory-saving data structure that answers "surely not there" or "maybe there".

- `BFAdd`: add every valid ID, at startup and on create.
- `BFExists`: `false` means surely not there, so reject without the database.
- Needs Redis Stack or Redis 8 (built in).

**Use it when:** a huge number of random IDs, where one marker per ID uses too much memory.

**Watch out:** on plain Redis 7.0 the command does not exist: `ERR unknown command 'BF.ADD'`. A Bloom filter cannot remove IDs, and now and then answers "maybe there" for an ID that does not exist.

```go
// when a product is created
rdb.BFAdd(ctx, "shop:product:ids", id)
ada, err := rdb.BFExists(
	ctx,
	"shop:product:ids",
	id,
).Result()
// ada = false → surely not there, reject
// without the database
// Redis 7.0 without the module: err = ERR
// unknown command 'BF.ADD'
```

#### Gradual warm-up

Fill the cache before users arrive, but at a **limited speed**.

- `jeda` (delay): with `perDetik` = 10, each key is 100 ms apart.
- `withJitter`: required, because warm-up keys are written close together.
- A failed ID is skipped. Normal cache-aside fills that key later.
- Test: 20 IDs at 10 per second finished in 2 seconds.

**Use it when:** after a deploy or Redis restart, for the most important keys (best sellers, homepage).

**Watch out:** without jitter, warm-up itself creates an avalanche 30 minutes later. Run it in a goroutine so the server is not delayed.

```go
jeda := time.Second / time.Duration(
	perDetik,
)
for _, id := range ids {
	time.Sleep(jeda)
	if b, err := loadJSON(ctx, id);
		err == nil {
		rdb.Set(
			ctx,
			productKey(id),
			b,
			withJitter(30*time.Minute),
		)
	}
}
// 20 IDs, 10 per second → done in 2 seconds
```

#### Database queue

A channel with capacity N limits how many loads may hit the database at once.

- `dbSlots <- struct{}{}`: join the queue. If all 20 slots are taken, newcomers wait.
- `<-dbSlots`: leave after finishing.
- Test: 100 different loads × 100 ms, at most **20** at once, finished in 500 ms.

**Use it when:** many different keys miss together (Redis restart), which singleflight cannot merge.

**Watch out:** pick a number below the database connection limit (`SetMaxOpenConns`). Queued requests get slower, so keep a timeout.

```go
// once, at package level
dbSlots := make(chan struct{}, 20)

// join the queue
dbSlots <- struct{}{}
// leave after finishing
defer func() { <-dbSlots }()
// 100 loads × 100 ms → at most 20 at once,
// done in 500 ms
```

</div>

**Recommendation:** input validation + "not found" cache for penetration. For avalanche: jitter on every `Set`, gradual warm-up, and a database queue. A Bloom filter only when there are very many random IDs and your Redis supports it. Details in [Stampede, Penetration & Avalanche](#caching--masalah-klasik) and [Advanced Cache Template](#caching--template-lanjutan).

## Multi-level cache

**What it is for:** answering very hot keys (settings, feature flags, homepage) from app memory without going to Redis every time.

**Input:** `local` = `LocalCache` from the [Multi-Level Cache](#caching--multi-level) chapter, `key` = key name, `copies` = 8, `copyKey` = function giving `"key#i"`.

<div class="versions">

#### L1 memory + L2 Redis ★

Check local memory first, then Redis, then the database.

- L1 hit: no network at all.
- L2 hit: also store in L1 for the next read.
- The L1 TTL (30 seconds) is much shorter than L2 (30 minutes), because each instance has its own copy that does not know about changes elsewhere.
- Test: 10 goroutines × 1000 reads gave **10** `GET`s to Redis (one per goroutine while L1 was still empty).

**Use it when:** small keys that are read very often and rarely change.

**Watch out:** L1 data lags by up to the L1 TTL. Test: the value in Redis was changed, L1 still returned `versi 1`, and only returned `versi 2` after the L1 TTL (1 second) ran out.

```go
if v, ok := local.Get(key); ok {
	return v, nil // L1 hit: no network
}
if v, err := rdb.Get(ctx, key).Bytes();
	err == nil {
	// short L1 TTL
	local.Set(key, v, 30*time.Second)
	return v, nil
}
// 10 goroutines × 1000 reads → 10 GETs to
// Redis
```

#### L1 invalidation via Pub/Sub ★

A `Del` in Redis does not remove the copies in other instances' memory. Send a message to every instance with [Pub/Sub](#redis--pubsub).

- The instance that changed the data: `Del`, then `Publish` the key name.
- Every instance, once at startup: `Subscribe`, then delete the key from L1 for each message.
- Test: the other instance's L1 was cleared 0.6 ms after `Publish`. Without Pub/Sub, the other instance kept reading `lama` (old) after the `Del` in Redis.

**Use it when:** every use of L1 for data that can change.

**Watch out:** Pub/Sub does not store messages. An instance that is reconnecting misses the message, so L1 still needs a short TTL.

```go
// the instance that changed the data, after
// commit
rdb.Del(ctx, key)
rdb.Publish(ctx, "cache:invalidate", key)

// every instance, once at startup
go func() {
	for msg := range rdb.Subscribe(
		ctx,
		"cache:invalidate",
	).Channel() {
		local.Delete(msg.Payload)
	}
}()
// other instance cleared 0.6 ms after
// Publish
```

#### go-redis/cache with LocalCache

`LocalCache: cache.NewTinyLFU(...)` adds a local cache in front of Redis without writing one yourself.

- `NewTinyLFU(1000, time.Minute)`: at most 1000 keys in memory, 1 minute each.
- Test: 1000 `Once` calls for the same key gave 1 `GET` and 1 `SET` to Redis.
- `Delete` removes the key from Redis **and** from that instance's local cache.

**Use it when:** you already use go-redis/cache and the data may lag by the local TTL.

**Watch out:** there is no invalidation across instances. Test: instance A did `Set` with price 30000 and then `Delete`, and instance B still read 25000 from its memory.

```go
mycache := cache.New(&cache.Options{
	Redis:      rdb,
	LocalCache: cache.NewTinyLFU(
		1000,
		time.Minute,
	),
})
// 1000 Once calls → 1 GET to Redis
// Delete on instance A does not clear
// instance B's memory
```

#### Hot key copies

The same value is stored under several keys (`home:v1#0` … `home:v1#7`), and each read picks one at random.

- In Redis Cluster, different key names usually live on different nodes, so the load is spread.
- Test: 8000 reads, each copy was read 975–1022 times.

**Use it when:** one Redis node is still overloaded even with L1.

**Watch out:** 8× the memory, and every write or delete must hit **all** copies (use a pipeline). Do not use a hash tag `{...}`, because then all copies land in one slot.

```go
i := rand.IntN(copies) // 0–7
v, err := rdb.Get(
	ctx,
	copyKey(key, i),
).Bytes()
// 8000 reads → each copy 975–1022 times
```

</div>

**Recommendation:** L1 with a short TTL + Pub/Sub invalidation for very hot keys. Key copies only when one Redis node is still overloaded. Details in [Multi-Level Cache](#caching--multi-level).

## Value format

**What it is for:** choosing the data shape in Redis that fits best: easy to debug, sent straight to the client, changeable per field, or smallest.

**Input:** `p` = `*Product`, `body` = finished JSON response (`[]byte`), `key` = key name.

<div class="versions">

#### JSON in a String ★

The struct is turned into JSON with `json.Marshal`, then stored as a String.

- Readable directly in `redis-cli`.
- The sample product: 52 bytes.
- A struct cannot be `Set` directly. Test: `redis: can't marshal main.Product (implement encoding.BinaryMarshaler)`.
- Broken or old-format JSON fails to decode. Treat it as a miss and load from the database.

**Use it when:** the default choice.

**Watch out:** the whole object is read and written every time, even if only one field changed.

```go
b, _ := json.Marshal(p)
rdb.Set(
	ctx,
	key,
	b,
	withJitter(30*time.Minute),
)
// {"id":42,"name":"Kopi Susu Gula
// Aren","price":25000} = 52 bytes
```

#### Ready-to-send JSON

The final API response is stored as is. On a hit, the bytes are sent straight away without decoding.

- No `Unmarshal` on a hit. Test: the bytes from Redis were exactly the JSON that was stored.
- A good fit for lists that are the same for everyone, for example categories.

**Use it when:** one endpoint whose response is the same for all users.

**Watch out:** tied to one API format. If the response changes, bump the key version.

```go
cached, err := rdb.Get(
	ctx,
	"shop:categories:v1",
).Bytes()
if err == nil {
	// sent straight away, no decoding
	return cached, nil
}
```

#### Hash per field

Each field is stored as a Hash field, so it can be read or changed one at a time.

- `HSet` with field-value pairs, `HIncrBy` changes one number. Test: price 25000 → 26000.
- `HGetAll(...).Scan(&u)` fills a struct that has `redis:"..."` tags.
- `MemoryUsage` test: the Hash and the JSON for the sample product were both 112 bytes.

**Use it when:** objects with counters or fields that change on their own.

**Watch out:** `HSet` with a struct without `redis` tags fails (`ERR wrong number of arguments for 'hset' command`). Fields must be flat, and the TTL applies to the whole key (`Expire`), not per field.

```go
rdb.HSet(
	ctx,
	key,
	"id",
	42,
	"name",
	"Kopi",
	"price",
	25000,
)
// TTL for the whole Hash
rdb.Expire(ctx, key, 30*time.Minute)
// 26000
rdb.HIncrBy(ctx, key, "price", 1000)
```

#### msgpack

A binary format, used by go-redis/cache. Package `github.com/vmihailenco/msgpack/v5`.

- Default `msgpack.Marshal`: the sample product is 53 bytes, **not** smaller than JSON (52 bytes). `int64` numbers are written as a full 9 bytes, and field names are still included.
- With `UseCompactInts(true)`: 39 bytes. For 100 products: JSON 5291, default msgpack 5303, compact 3903 bytes (26% smaller).
- go-redis/cache uses the default `Marshal`, then compresses values of 64 bytes or more with s2.

**Use it when:** very high traffic and you have measured the size. Use an encoder with `UseCompactInts(true)`.

**Watch out:** not readable in `redis-cli` (`"\x83\xa2ID\xd3..."`). msgpack uses Go field names (`ID`), not the `json` tags.

```go
var buf bytes.Buffer
enc := msgpack.NewEncoder(&buf)
enc.UseCompactInts(true)
err := enc.Encode(p)
// JSON 52 bytes, default msgpack 53 bytes,
// compact 39 bytes
```

</div>

**Recommendation:** JSON in a String for almost all data, ready-to-send JSON for responses that are the same for everyone, and Hash for objects with counters. msgpack only after measuring the size, and with compact ints. Details in [Cache-Aside in Go](#caching--cache-aside).

## Memory and eviction

**What it is for:** deciding what happens when Redis is full: reject writes, or throw away the least useful cache keys.

**Input:** a 5 MB `maxmemory` limit, filled with 10,000 keys × 1 KB (about 10 MB). Every test in this section ran on a separate Redis used only for experiments.

<div class="versions">

#### noeviction (default)

When memory is full, Redis **rejects** every new write with an OOM error.

- This is Redis's default, together with `maxmemory` = 0 (no limit).
- Test: `Set` failed at key 3054 (`OOM command not allowed when used memory > 'maxmemory'`). The first key was still there, the last key never got in, `evicted_keys` = 0.

**Use it when:** a Redis that only holds important data (queues, Streams), where an error is better than data silently disappearing.

**Watch out:** this is wrong for a cache. A full cache makes the app fail, even though cached data may be thrown away at any time.

```go
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"noeviction",
)
// Set failed at key 3054: OOM command not
// allowed ...
```

#### allkeys-lru

When full, Redis evicts the key **unused for the longest time**, from all keys.

- Test: all 10,000 `Set`s succeeded, the newest 3053 keys remained, `evicted_keys` = 6983.
- One-pass test: 200 hot keys (each read 50 times), then 10,000 new keys written once. Hot keys left: **2 of 200**.

**Use it when:** a cache-only Redis with evenly spread access.

**Watch out:** a job that reads or writes many keys once (an import, a report) can push out popular keys.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"allkeys-lru",
)
// 200 hot keys + 10,000 one-pass keys → hot
// keys left 2/200
```

#### allkeys-lfu ★

When full, Redis evicts the key **used least often**, from all keys.

- Full-fill test: same as LRU, 3053 keys left, `evicted_keys` = 6983.
- The same one-pass test: hot keys left **200 of 200**.

**Use it when:** a cache-only Redis. Usually the best choice, because popular keys survive.

**Watch out:** `CONFIG SET` only lasts until Redis restarts. Also set it in `redis.conf` or in the parameter group of a managed service.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"allkeys-lfu",
)
// 200 hot keys + 10,000 one-pass keys → hot
// keys left 200/200
```

#### volatile-lru

When full, Redis only evicts keys that **have a TTL**. Keys without a TTL are never evicted.

- Test: 1000 sessions without a TTL + 10,000 cache keys with a TTL. Every write succeeded, sessions left **1000 of 1000**.
- With `allkeys-lru` under the same conditions, sessions left 0 of 1000.
- If cache keys are missing their TTL: `Set` failed at key 3150 (OOM), just like `noeviction`.

**Use it when:** one Redis must be shared by the cache and important data (sessions, locks, queues).

**Watch out:** **every** cache key must have a TTL, and permanent keys must not. Better still: a separate Redis for the cache.

```go
rdb.ConfigSet(
	ctx,
	"maxmemory-policy",
	"volatile-lru",
)
// sessions without TTL: 1000/1000 left
// (allkeys-lru: 0/1000)
// cache without TTL: Set failed at key 3150
// (OOM)
```

</div>

**Recommendation:** set `maxmemory`, then use `allkeys-lfu` for a cache-only Redis. Use `volatile-lru` only when the cache and important data must share a Redis, with a TTL on every cache key. Watch `evicted_keys` in `INFO stats`. Details in [Memory & Eviction](#caching--memori-eviction).
