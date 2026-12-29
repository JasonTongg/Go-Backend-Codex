This chapter covers four classic problems that show up when many requests hit the cache at once. The causes differ, but the ending is the same: the database suddenly gets far more traffic than usual, then slows down or falls over.

| Problem | What happens | Main fix |
| --- | --- | --- |
| **Stampede** (thundering herd) | a hot key expires; hundreds of requests miss together and all query the DB | singleflight, lock, refresh-ahead |
| **Penetration** | requests for data that **doesn't exist** are always a miss | cache "not found", validate input |
| **Avalanche** | many keys expire at once, or Redis restarts empty | TTL jitter, gradual warm-up, HA Redis |
| **Hot key** | one key gets a huge share of traffic | local cache in front of Redis |

(**Hot key** = a key that is read very often.)

## Stampede

A *stampede* is a herd running all at once. It happens when one hot key expires and many requests arrive at the same moment.

Example: the homepage key expires at 12:00:00. In the next 200 ms, 500 requests arrive. All of them miss, and all of them run the same heavy query on the database. The database slows down, queries take longer to finish, and waiting requests pile up.

There are three fixes. Fix 1 is usually enough. A comparison and how to choose are in **Which one to pick?** at the end of this Stampede section.

### Fix 1: singleflight (inside one process)

The `golang.org/x/sync/singleflight` package merges calls that arrive at the same time for the same key. Only **one** actually runs. The others wait and get the same result.

An analogy: 10 people in an office want coffee from the same café. One person goes to buy it, the others wait and get theirs.

```go
import "golang.org/x/sync/singleflight"

var group singleflight.Group

func GetProduct(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	v, err, _ := group.Do(key, func() (any, error) {
		// the load keeps running even if the first caller cancels, but for 5 seconds at most
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
		defer cancel()

		return GetOrLoad(loadCtx, rdb, key, 30*time.Minute, func(ctx context.Context) (*Product, error) {
			return repo.FindByID(ctx, id)
		})
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}
```

**In short:**

- `group` is created **once**, outside the function, and shared by every request. If it were created inside `GetProduct`, every request would get its own `group` and nothing would be merged.
- `group.Do(key, ...)` runs the function inside only for the **first caller**. Other callers with the same key wait, then get exactly the same result.
- Inside is a normal cache-aside (`GetOrLoad`): check Redis, on a miss load from the database, store it for 30 minutes.
- `group.Do` returns three values: the result (`v`), the error, and `shared` (whether the result was shared). `shared` isn't used, so it's dropped with `_`.
- `v` has type `any`, because the package was written before Go had generics. `v.(*Product)` (a *type assertion*) turns it back into a `*Product`. Check `err` first: if there's an error, `v` is `nil`.

**Why `WithoutCancel`?** The function inside `group.Do` uses the first caller's `ctx`, yet everyone is waiting for its result. If the first caller closes their browser, their `ctx` is cancelled, the query is cancelled with it, and **every other caller fails too**. `context.WithoutCancel(ctx)` makes a new `ctx` that is not cancelled (the values inside it, a request ID for example, are kept). `WithTimeout` still sets a 5-second limit so the query doesn't hang if the database is stuck, and `defer cancel()` cleans up its timer.

**singleflight is not a cache.** It stores no results. Once the function finishes, the note for the key is removed, and the next caller runs the function again. That's why it's used together with Redis: Redis keeps the result for 30 minutes, singleflight guards the moment the cache is empty.

**Names from outside this snippet:**

- `productKey(id)`: builds the key name, `fmt.Sprintf("shop:product:v1:%d", id)`. Written in the Cache-Aside in Go chapter.
- `GetOrLoad`: the generic cache-aside helper from the Cache-Aside in Go chapter.
- `rdb`: the Redis client (`*redis.Client`).
- `repo.FindByID`: a function that loads the product from the database.
- `Product`: your product struct.

The flow:

```anim
{
  "title": "singleflight: 500 requests, the database is asked only once",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request 1"},
    {"id": "rn", "label": "requests 2 … 500"},
    {"id": "g", "label": "`group.Do`"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"}
  ],
  "edges": [
    {"from": "r1", "to": "g", "label": "`Do(key)`"},
    {"from": "rn", "to": "g", "label": "`Do(key)`"},
    {"from": "g", "to": "redis", "label": "check"},
    {"from": "redis", "to": "g", "label": "miss", "dashed": true},
    {"from": "g", "to": "db", "label": "query (1×)"},
    {"from": "db", "to": "g", "label": "`*Product`", "dashed": true},
    {"id": "save", "from": "g", "to": "redis", "label": "store"},
    {"from": "g", "to": "r1", "label": "`*Product`", "dashed": true},
    {"from": "g", "to": "rn", "label": "`*Product`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1"], "edges": ["r1>g"], "token": {"edge": "r1>g", "label": "key"}, "text": "500 requests arrive at once for product 1; request 1 calls `group.Do(\"shop:product:v1:1\")`."},
    {"nodes": ["rn"], "edges": ["rn>g"], "token": {"edge": "rn>g", "label": "key"}, "text": "Requests 2 to 500 call `group.Do` with the same key, but run nothing; they just wait."},
    {"nodes": ["g", "redis"], "edges": ["g>redis", "redis>g"], "token": {"edge": "redis>g", "label": "miss"}, "text": "Only the first caller runs the function: check Redis, and it's a miss."},
    {"nodes": ["db"], "edges": ["g>db", "db>g"], "token": {"edge": "db>g", "label": "*Product"}, "text": "The database is queried only **once**."},
    {"nodes": ["redis"], "edges": ["save"], "token": {"edge": "save", "label": "30 min"}, "text": "The result is stored in Redis for 30 minutes."},
    {"nodes": ["r1", "rn"], "edges": ["g>r1", "g>rn"], "token": {"edge": "g>rn", "label": "*Product"}, "text": "All 500 requests get exactly the same `*Product`."}
  ]
}
```

#### Proving it with a small program

This program sends 500 requests at once for the same product. Redis is left out so the focus stays on singleflight. The "database" pretends to take 100 ms. The first request is cancelled after 20 ms. The program tests two versions: with `WithoutCancel` and without.

```go
package main

import (
	"context"
	"fmt"
	"sync"
	"sync/atomic"
	"time"

	"golang.org/x/sync/singleflight"
)

type Product struct {
	ID   int64
	Name string
}

var group singleflight.Group
var dbQueries atomic.Int32 // how many times the "database" was called

// a pretend database query that takes 100 ms
func findByID(ctx context.Context, id int64) (*Product, error) {
	dbQueries.Add(1)
	time.Sleep(100 * time.Millisecond)
	if ctx.Err() != nil {
		return nil, ctx.Err() // the request was cancelled
	}
	return &Product{ID: id, Name: "Coffee"}, nil
}

// right version: the load uses a ctx detached from the first caller
func getProduct(ctx context.Context, id int64) (*Product, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	v, err, _ := group.Do(key, func() (any, error) {
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
		defer cancel()
		return findByID(loadCtx, id)
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}

// wrong version: the load uses the first caller's ctx as is
func getProductWrong(ctx context.Context, id int64) (*Product, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	v, err, _ := group.Do(key, func() (any, error) {
		return findByID(ctx, id)
	})
	if err != nil {
		return nil, err
	}
	return v.(*Product), nil
}

// test sends 500 requests at once for product 1
func test(name string, get func(context.Context, int64) (*Product, error)) {
	dbQueries.Store(0)
	var ok, failed atomic.Int32
	var wg sync.WaitGroup

	request := func(ctx context.Context) {
		defer wg.Done()
		if _, err := get(ctx, 1); err != nil {
			failed.Add(1)
		} else {
			ok.Add(1)
		}
	}

	// the first request: cancelled after 20 ms (the user closes the browser, say)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Millisecond)
	defer cancel()
	wg.Add(1)
	go request(ctx)

	// 499 other requests arrive 5 ms later, while the first query is still running
	time.Sleep(5 * time.Millisecond)
	for i := 0; i < 499; i++ {
		wg.Add(1)
		go request(context.Background())
	}

	wg.Wait()
	fmt.Printf("%s db queries=%d  ok=%d  failed=%d\n",
		name, dbQueries.Load(), ok.Load(), failed.Load())
}

func main() {
	test("with WithoutCancel:   ", getProduct)
	test("without WithoutCancel:", getProductWrong)
}
```

**In short:**

- `getProduct` and `getProductWrong` are identical except for the `loadCtx` line.
- `test` takes one of those functions as its `get` parameter, then runs 500 goroutines: 1 that is cancelled after 20 ms, and 499 normal ones.
- `findByID` sleeps 100 ms, then checks `ctx.Err()`. If the `ctx` was cancelled, it returns an error, like a real database query that was cancelled.
- `atomic.Int32` is used for the counters because many goroutines add to them at once.

Output when run:

```
with WithoutCancel:    db queries=1  ok=500  failed=0
without WithoutCancel: db queries=1  ok=0  failed=500
```

How to read it:

- **`db queries=1` on both lines.** 500 requests, but the database is called only **once**. That is what singleflight does.
- **With `WithoutCancel`:** all 500 succeed. The first request was cancelled, but its query keeps running for everyone else.
- **Without `WithoutCancel`:** all 500 fail. The query uses the first request's `ctx`, so it gets cancelled, and that error is shared with everyone.

#### The limit: only inside one process

singleflight only works inside one process. So with 10 application instances, at most 10 queries reach the database instead of 500. That is usually enough.

### Fix 2: a lock in Redis (across instances, advanced)

When even one query per instance is too many, use a *lock* in Redis that applies to all instances. Only the process that manages to hold the lock loads the data from the database. The others wait a moment, then read the cache again.

```go
// delete the lock only if it still holds our token
var unlockScript = redis.NewScript(`
if redis.call("GET", KEYS[1]) == ARGV[1] then
	return redis.call("DEL", KEYS[1])
end
return 0
`)

func GetWithLock(ctx context.Context, key string, ttl time.Duration,
	load func(context.Context) ([]byte, error)) ([]byte, error) {

	lockKey := "lock:" + key

	for i := 0; i < 20; i++ {
		// 1. is the cache there already? done
		val, err := rdb.Get(ctx, key).Bytes()
		if err == nil {
			return val, nil
		}
		if !errors.Is(err, redis.Nil) {
			return load(ctx) // Redis error: go straight to the database
		}

		// 2. try to take the lock (only succeeds if lockKey doesn't exist yet)
		token := uuid.NewString()
		gotLock, err := rdb.SetNX(ctx, lockKey, token, 10*time.Second).Result()
		if err != nil {
			return load(ctx)
		}

		// 3. got the lock: we load from the database
		if gotLock {
			defer unlockScript.Run(context.Background(), rdb, []string{lockKey}, token)

			// check once more: another process may have just filled the cache
			if val, err := rdb.Get(ctx, key).Bytes(); err == nil {
				return val, nil
			}
			val, err := load(ctx)
			if err != nil {
				return nil, err
			}
			rdb.Set(ctx, key, val, ttl)
			return val, nil
		}

		// 4. didn't get the lock: wait 50 ms, then repeat from step 1
		time.Sleep(50 * time.Millisecond)
		if ctx.Err() != nil {
			return nil, ctx.Err() // the caller has given up
		}
	}

	// waited about 1 second already: just load it ourselves
	return load(ctx)
}
```

**In short:**

- Steps 1–4 in the comments are the flow. The loop runs at most 20 times × 50 ms, so it waits about 1 second at most.
- `SetNX` only succeeds if `lockKey` doesn't exist yet. So out of all instances, only one gets `gotLock = true`.
- The lock lives for 10 seconds, so it can't stay locked forever if the process dies halfway.
- `defer unlockScript.Run(...)` releases the lock when the function returns. It uses `context.Background()` so the lock is released even if `ctx` was already cancelled.
- If Redis errors, go straight to the database (*fail open*): a broken cache must not make the app fail too.

**Why the token and the Lua script?** If `load` runs for more than 10 seconds, our lock expires and another process can take it. If we then used a plain `Del`, we would delete **the other process's** lock. The Lua script deletes the lock only if it still holds our token, and the check + delete happen in one atomic step (no other process can sneak in between).

```anim
{
  "title": "Redis lock: one instance loads, the others wait and read the cache",
  "layout": "sequence",
  "nodes": [
    {"id": "db", "label": "database"},
    {"id": "a", "label": "instance A"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "instance B"}
  ],
  "edges": [
    {"id": "a1", "from": "a", "to": "redis", "label": "`GET`: miss"},
    {"id": "a2", "from": "a", "to": "redis", "label": "`SETNX`"},
    {"from": "redis", "to": "a", "label": "`true`", "dashed": true},
    {"id": "b2", "from": "b", "to": "redis", "label": "`SETNX`"},
    {"from": "redis", "to": "b", "label": "`false`", "dashed": true},
    {"id": "bwait", "from": "b", "to": "b", "label": "wait 50 ms"},
    {"from": "a", "to": "db", "label": "`load`"},
    {"from": "db", "to": "a", "label": "data", "dashed": true},
    {"id": "aset", "from": "a", "to": "redis", "label": "`SET`"},
    {"id": "unlock", "from": "a", "to": "redis", "label": "release lock"},
    {"id": "b3", "from": "b", "to": "redis", "label": "`GET`: hit"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a1"], "token": {"edge": "a1", "label": "GET"}, "text": "Instance A checks the cache with `GET`: a miss."},
    {"nodes": ["a"], "edges": ["a2", "redis>a"], "token": {"edge": "redis>a", "label": "true"}, "text": "A tries `SetNX` with a random token; it only succeeds if `lockKey` doesn't exist, so A gets the lock."},
    {"nodes": ["b"], "edges": ["b2", "redis>b"], "token": {"edge": "redis>b", "label": "false"}, "text": "Instance B also misses and tries `SetNX`, but A already holds the lock, so B fails."},
    {"nodes": ["b"], "edges": ["bwait"], "text": "B didn't get the lock: wait 50 ms, then repeat from step 1 (about 1 second at most)."},
    {"nodes": ["a", "db"], "edges": ["a>db", "db>a"], "token": {"edge": "db>a", "label": "data"}, "text": "A loads the data from the database."},
    {"nodes": ["redis"], "edges": ["aset"], "token": {"edge": "aset", "label": "SET"}, "text": "A stores the result in the cache."},
    {"nodes": ["redis"], "edges": ["unlock"], "token": {"edge": "unlock", "label": "Lua"}, "text": "A releases the lock with the Lua script, which deletes it only if it still holds A's token."},
    {"nodes": ["b"], "edges": ["b3"], "token": {"edge": "b3", "label": "hit"}, "text": "B repeats from step 1: the cache is there now, so B gets the data right away."}
  ]
}
```

**Names from outside this snippet:**

- `rdb`: the Redis client (`*redis.Client`).
- `uuid.NewString()`: from the `github.com/google/uuid` package, makes a unique random string to use as the token.
- `load`: your function that reads the data from the database and returns it as `[]byte` (JSON, for example).

### Fix 3: refresh-ahead

For a few very hot keys, reload the data in the background **before** it expires. That way users never hit a miss.

```go
val, err := rdb.Get(ctx, key).Bytes()
if err == nil {
	// less than 10% of its life left? refresh in the background
	left := rdb.PTTL(ctx, key).Val()
	if left > 0 && left < ttl/10 {
		// SetNX: only one process may refresh
		gotLock, _ := rdb.SetNX(ctx, "refresh:"+key, 1, 30*time.Second).Result()
		if gotLock {
			go refresh(key)
		}
	}
	return val, nil
}
```

**In short:**

- On a cache hit, check how much life the key has left with `PTTL`.
- If less than 10% of the TTL remains, one process (the one whose `SetNX` succeeds) runs `refresh` in a separate goroutine. The user still gets `val` right away.
- The `"refresh:"+key` key lives for 30 seconds, so nobody refreshes twice in a short time.

```anim
{
  "title": "Refresh-ahead: the user gets the value right away, the refresh runs in the background",
  "layout": "sequence",
  "nodes": [
    {"id": "user", "label": "user"},
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis"},
    {"id": "bg", "label": "`refresh`", "sub": "goroutine"}
  ],
  "edges": [
    {"from": "user", "to": "app", "label": "request"},
    {"from": "app", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "app", "label": "hit", "dashed": true},
    {"id": "pttl", "from": "app", "to": "redis", "label": "`PTTL`"},
    {"id": "nx", "from": "app", "to": "redis", "label": "`SETNX refresh:key`"},
    {"from": "app", "to": "bg", "label": "`go refresh(key)`"},
    {"from": "app", "to": "user", "label": "`val`", "dashed": true},
    {"from": "bg", "to": "redis", "label": "`Set` full TTL"}
  ],
  "steps": [
    {"nodes": ["user", "app"], "edges": ["user>app", "app>redis"], "token": {"edge": "app>redis", "label": "GET"}, "text": "A user asks for data, and the app reads the key from Redis."},
    {"nodes": ["app"], "edges": ["redis>app"], "token": {"edge": "redis>app", "label": "hit"}, "text": "Hit: the value is in the cache."},
    {"nodes": ["app"], "edges": ["pttl"], "token": {"edge": "pttl", "label": "PTTL"}, "text": "On a hit, the app checks how much life the key has left with `PTTL`."},
    {"nodes": ["redis"], "edges": ["nx"], "token": {"edge": "nx", "label": "SETNX"}, "text": "Less than 10% of the TTL is left: the one process whose `SetNX` succeeds may refresh; this key lives 30 seconds."},
    {"nodes": ["bg"], "edges": ["app>bg"], "token": {"edge": "app>bg", "label": "go"}, "text": "That process runs `refresh` in a separate goroutine."},
    {"nodes": ["user"], "edges": ["app>user"], "token": {"edge": "app>user", "label": "val"}, "text": "The user still gets `val` right away, without waiting for the refresh."},
    {"nodes": ["bg", "redis"], "edges": ["bg>redis"], "token": {"edge": "bg>redis", "label": "Set"}, "text": "`refresh` loads the data from the database and `Set`s it in Redis again with the full TTL."}
  ]
}
```

**Names from outside this snippet:**

- `key`, `ttl`: the key name and its normal TTL (30 minutes, for example).
- `refresh(key)`: your function that loads the data from the database and `Set`s it in Redis again with the full TTL.

*(Advanced, fine to skip for now.)* A more advanced variant is called **probabilistic early expiration** (XFetch). Each reader has a small chance of refreshing early, and that chance grows as the key gets close to expiry. The result: hot keys get refreshed, while rarely-read keys don't.

### Which one to pick?

**The recommendation: start with singleflight (Fix 1).** Add Fix 2 or Fix 3 only when there is a problem that singleflight can't solve.

Why:

- **It's the simplest.** Just wrap `GetOrLoad` in `group.Do(...)`. No lock, token, or Lua script in Redis.
- **It already does most of the work.** 500 queries drop to at most 1 query per instance.
- **There are almost no traps.** A Redis lock has many things that can go wrong: the lock expiring while `load` is still running, deleting another process's lock, how long to wait, and what to do when Redis errors.

The three side by side, using the example of 500 requests at once across 10 application instances:

| | Fix 1: singleflight | Fix 2: Redis lock | Fix 3: refresh-ahead |
| --- | --- | --- | --- |
| Complexity | low | high | medium |
| What it needs | a Go package only | Redis + token + Lua script | Redis + a background goroutine |
| Queries to the database | at most 10 (1 per instance) | 1 | 1, in the background |
| Do users feel a delay? | yes, now and then (waiting for 1 query) | yes, now and then (waiting, rechecking every 50 ms) | no, as long as the key is read before it expires |
| Use it for | every key | keys with a very heavy query | a few very hot keys only |

When to add another fix:

| Situation | Add |
| --- | --- |
| The app runs on 1 to a dozen or so instances | nothing, singleflight is enough |
| Very many instances (dozens to hundreds) **and** a very heavy query, so even 1 query per instance strains the database | Fix 2: Redis lock |
| A key whose users must never see a delay, e.g. the homepage | Fix 3: refresh-ahead, for that key only |

The three can be combined, and usually are. A common setup: singleflight for **every** key, plus refresh-ahead for the homepage key.

Why does refresh-ahead still need singleflight? Refresh-ahead only runs if someone reads the key while it has little life left. If nobody happens to read it in that window, the key still expires and a stampede can happen again. singleflight is the safety net for that case.

The practical order:

1. Use singleflight everywhere you call `GetOrLoad`.
2. Watch the number of database queries when a hot key expires (see the Monitoring, Testing & Checklist chapter).
3. If it still spikes because you have many instances, add a Redis lock.
4. If a key must never miss, add refresh-ahead for that key only.

## Penetration

*Penetration* means requests "punch through" the cache straight to the database.

Example: a bot requests `/products/999999`, `/products/-1`, or random IDs. The data doesn't exist in the database, so it never gets cached. As a result, every request always misses and always reaches the database.

### Cache "not found" (negative caching)

The fix: also store the answer "this data doesn't exist" in the cache, using a special marker. The code below is the `Get` from the Cache-Aside in Go chapter, plus that marker.

```go
const notFound = "__notfound__" // marker: "this product doesn't exist"

func (c *ProductCache) Get(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	// 1. check Redis
	raw, err := c.rdb.Get(ctx, key).Bytes()
	if err == nil {
		if string(raw) == notFound {
			return nil, ErrProductNotFound // already known not to exist: the database isn't touched
		}
		var p Product
		if json.Unmarshal(raw, &p) == nil {
			return &p, nil
		}
	}

	// 2. miss: ask the database
	var p Product
	err = c.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		c.rdb.Set(ctx, key, notFound, time.Minute) // remember "doesn't exist", short TTL
		return nil, ErrProductNotFound
	}
	if err != nil {
		return nil, err // other errors: don't store them
	}

	// 3. found: store it like a plain cache-aside
	data, _ := json.Marshal(p)
	c.rdb.Set(ctx, key, data, 30*time.Minute)
	return &p, nil
}
```

**In short:**

- `"__notfound__"` is just an ordinary string we chose as the "doesn't exist" marker. Real product data is stored as JSON (`{"ID":1,...}`), so it can never match.
- **Step 1:** if Redis holds the marker, answer "not found" right away **without touching the database**. That's the heart of the fix. If it holds product JSON, return the product. If the JSON is broken, carry on to the database.
- **Step 2:** `First(&p, id)` looks for the product with primary key `id`. If it isn't there, GORM returns `gorm.ErrRecordNotFound`, and we store the marker for **1 minute**. It uses `err =` (not `:=`) because `err` was already declared above.
- **Other errors** (the database is down, for example) are **not** stored. If they were, a brief outage would keep answering "doesn't exist" to everyone.
- **Step 3:** the product exists, so store its JSON for 30 minutes as usual.

**Names from outside this snippet:**

- `ProductCache`: the struct from the Cache-Aside in Go chapter, holding `rdb *redis.Client` and `db *gorm.DB`.
- `productKey(id)`: builds the key name, `fmt.Sprintf("shop:product:v1:%d", id)`.
- `ErrProductNotFound`: your own error, e.g. `errors.New("product not found")`.

The flow:

```anim
{
  "title": "Negative caching: \"not found\" is stored in Redis too",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request", "sub": "id 999"},
    {"id": "r", "label": "what's in Redis?", "kind": "decision"},
    {"id": "nfOut", "label": "answer \"not found\"", "sub": "no database", "kind": "end"},
    {"id": "jsOut", "label": "return the product", "kind": "end"},
    {"id": "q", "label": "look in the database", "sub": "`First(&p, id)`", "kind": "decision"},
    {"id": "saveNf", "label": "store `__notfound__`", "sub": "1 minute", "kind": "end"},
    {"id": "errOut", "label": "return the error", "sub": "don't store it", "kind": "end"},
    {"id": "saveJs", "label": "store the JSON", "sub": "30 minutes", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "r"},
    {"from": "r", "to": "nfOut", "label": "`__notfound__`"},
    {"from": "r", "to": "jsOut", "label": "product JSON"},
    {"from": "r", "to": "q", "label": "empty / broken"},
    {"from": "q", "to": "saveNf", "label": "not there"},
    {"from": "q", "to": "errOut", "label": "other error"},
    {"from": "q", "to": "saveJs", "label": "found"}
  ],
  "steps": [
    {"nodes": ["req", "r"], "edges": ["req>r"], "token": {"edge": "req>r", "label": "id 999"}, "text": "A request for id 999 arrives, and the app checks Redis first."},
    {"nodes": ["nfOut"], "edges": ["r>nfOut"], "token": {"edge": "r>nfOut", "label": "__notfound__"}, "text": "If it holds the `__notfound__` marker, answer \"not found\" right away without touching the database."},
    {"nodes": ["jsOut"], "edges": ["r>jsOut"], "token": {"edge": "r>jsOut", "label": "JSON"}, "text": "If it holds product JSON, return the product."},
    {"nodes": ["q"], "edges": ["r>q"], "token": {"edge": "r>q", "label": "query"}, "text": "If it is empty, or the JSON is broken, go on to the database: `First(&p, id)` looks up the product by primary key `id`."},
    {"nodes": ["saveNf"], "edges": ["q>saveNf"], "token": {"edge": "q>saveNf", "label": "1 minute"}, "text": "Not there (`gorm.ErrRecordNotFound`): store `__notfound__` for 1 minute, then answer \"not found\"."},
    {"nodes": ["errOut"], "edges": ["q>errOut"], "token": {"edge": "q>errOut", "label": "error"}, "text": "Another error (for example the database is down): return the error, and do **not** store it."},
    {"nodes": ["saveJs"], "edges": ["q>saveJs"], "token": {"edge": "q>saveJs", "label": "30 min"}, "text": "Found: store its JSON for 30 minutes like plain cache-aside, then return the product."}
  ]
}
```

#### The trap: a new product stays "hidden"

Say Redis already holds `__notfound__` for ID 999, and then an admin creates product 999. While the marker is still there, users keep getting "not found", even though the product now exists in the database.

That's why there are two rules:

1. **Keep the marker's TTL short** (30 seconds to 2 minutes). Even if you forget to delete it, the new product is only hidden briefly.
2. **When the product is created, delete its key** with `rdb.Del(ctx, productKey(id))`, so the product shows up right away.

#### Proving it with a small program

This program compares a plain cache-aside (`getPlain`) with negative caching (`getNegative`). To keep it short, the "database" is a `map` from ID to product name, and Redis just stores the product name (not JSON). The program needs Redis running at `127.0.0.1:6390`.

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/redis/go-redis/v9"
)

const notFound = "__notfound__"

var ErrNotFound = errors.New("product not found")

var rdb = redis.NewClient(&redis.Options{Addr: "127.0.0.1:6390"})

var db = map[int64]string{1: "Coffee"} // a pretend database: id -> product name
var dbQueries = 0                      // how many times the "database" was asked

// without negative caching: the answer "doesn't exist" is not stored
func getPlain(ctx context.Context, id int64) (string, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	if name, err := rdb.Get(ctx, key).Result(); err == nil {
		return name, nil
	}

	dbQueries++
	name, exists := db[id]
	if !exists {
		return "", ErrNotFound
	}
	rdb.Set(ctx, key, name, 30*time.Minute)
	return name, nil
}

// with negative caching: the answer "doesn't exist" is stored for 1 minute
func getNegative(ctx context.Context, id int64) (string, error) {
	key := fmt.Sprintf("shop:product:v1:%d", id)
	if name, err := rdb.Get(ctx, key).Result(); err == nil {
		if name == notFound {
			return "", ErrNotFound
		}
		return name, nil
	}

	dbQueries++
	name, exists := db[id]
	if !exists {
		rdb.Set(ctx, key, notFound, time.Minute)
		return "", ErrNotFound
	}
	rdb.Set(ctx, key, name, 30*time.Minute)
	return name, nil
}

func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)
	key := "shop:product:v1:999"

	for i := 0; i < 100; i++ {
		getPlain(ctx, 999)
	}
	fmt.Println("without negative caching: 100 requests for id 999 -> db queries =", dbQueries)

	dbQueries = 0
	for i := 0; i < 100; i++ {
		getNegative(ctx, 999)
	}
	fmt.Println("with negative caching: 100 requests for id 999 -> db queries =", dbQueries)
	fmt.Println("in Redis:", rdb.Get(ctx, key).Val(), "| TTL left:", rdb.TTL(ctx, key).Val())

	db[999] = "Tea" // an admin creates product 999
	_, err := getNegative(ctx, 999)
	fmt.Println("after creating, before deleting the key:", err)

	rdb.Del(ctx, key)
	name, err := getNegative(ctx, 999)
	fmt.Println("after deleting the key:", name, err)
}
```

**In short:**

- `getPlain` and `getNegative` differ in only two places: `getNegative` checks for the `notFound` marker, and stores that marker when the product doesn't exist.
- `dbQueries` counts how many times the "database" was asked.
- `.Result()` returns the key's value as a `string`, so it can be compared with `notFound` directly.

Output when run:

```
without negative caching: 100 requests for id 999 -> db queries = 100
with negative caching: 100 requests for id 999 -> db queries = 1
in Redis: __notfound__ | TTL left: 1m0s
after creating, before deleting the key: product not found
after deleting the key: Tea <nil>
```

How to read it:

- **Line 1:** without negative caching, 100 requests for a product that doesn't exist = 100 database queries. Every one punches through the cache.
- **Line 2:** with negative caching, only the first request goes to the database. The other 99 are answered by Redis.
- **Line 3:** what's stored in Redis is the `__notfound__` marker, living for 1 minute.
- **Line 4:** product 999 was created, but the answer is still "not found" because the marker is still there. That's the trap.
- **Line 5:** after the key is deleted, product 999 shows up right away.

### Other defences

- **Validate input** before touching the cache. Example: an ID must be a positive number, a slug must match the allowed pattern.
- **Rate limit** per IP or per user, i.e. cap the number of requests in a given period.
- **Bloom filter** *(advanced)*: a memory-saving data structure that can answer "definitely not there" or "maybe there". Load all valid IDs into it, then reject any ID that gets "definitely not there". Redis has it as `BF.ADD` / `BF.EXISTS` (Redis Stack, built into Redis 8).

## Avalanche

An *avalanche* happens when many keys expire at once (for example, all written by a warm-up job with the same TTL), or Redis restarts empty. The database suddenly gets all the traffic the cache normally answers.

The difference from a stampede: a stampede is **one** hot key expiring, while an avalanche is **many** keys at once.

How to prevent it:

| Technique | What it prevents |
| --- | --- |
| TTL jitter | many keys expiring in the same second |
| Gradual warm-up | the database being flooded while the cache refills after a deploy or restart |
| Highly available Redis | Redis dying or restarting empty |
| Protect the database | the database falling over if everything above still lets traffic through |

### TTL jitter

If 1000 keys are written together with a 30-minute TTL, all 1000 also expire **in the same second**, 30 minutes later. The fix: add a little randomness to the TTL so the expiry times spread out.

```go
import "math/rand/v2"

func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10) // ttl + 0–10%
}
```

**In short:**

- `rand.N(ttl/10)` gives a random number from 0 up to 10% of the TTL. For a 30-minute TTL, that's 0–3 minutes.
- So each key expires somewhere between minute 30 and minute 33, not all together.
- `rand.N` works directly with `time.Duration` (since Go 1.22).

Use `withJitter(...)` on **every** `rdb.Set`, not just in one place. There's more in the Key & TTL Design chapter.

### Gradual warm-up

After a deploy or a Redis restart, the cache is empty. *Warming up* means filling the cache before users arrive. But if 10,000 keys are filled at once, the warm-up itself floods the database. So fill at a **limited rate**, starting with the most important keys.

```go
// WarmUp fills the cache for ids, at most perSecond keys every second.
// Sort ids from most important to least (best sellers first, for example).
func WarmUp(ctx context.Context, ids []int64, perSecond int,
	load func(context.Context, int64) ([]byte, error)) {

	gap := time.Second / time.Duration(perSecond) // perSecond = 10 -> a 100 ms gap

	for _, id := range ids {
		time.Sleep(gap) // wait for our turn
		if ctx.Err() != nil {
			return // the warm-up was cancelled
		}

		val, err := load(ctx, id)
		if err != nil {
			continue // one failure: skip it, move on to the next id
		}
		rdb.Set(ctx, productKey(id), val, withJitter(30*time.Minute))
	}
}
```

**In short:**

- **`gap`**: with `perSecond = 10`, the keys are spaced 100 ms apart. The result: at most 10 database queries per second.
- **`ctx.Err() != nil`**: if `ctx` is cancelled (the app is shutting down, for example), the warm-up stops.
- **`continue` on error**: one product failing to load doesn't stop the warm-up. That key will be filled later by the normal cache-aside when someone asks for it.
- **`withJitter(...)`**: warm-up keys are written close together, so jitter is a must. Without it, the warm-up itself creates an avalanche 30 minutes later.

**Names from outside this snippet:**

- `rdb`: the Redis client (`*redis.Client`).
- `productKey(id)`: builds the key name, `fmt.Sprintf("shop:product:v1:%d", id)`.
- `withJitter`: the function from the TTL jitter section above.

Example use at app start, in its own goroutine so it doesn't delay the server:

```go
go WarmUp(context.Background(), bestSellers, 50, loadProductJSON)
```

`bestSellers` and `loadProductJSON` are your own: a list of the most important IDs, and a function that reads the data from the database and turns it into JSON.

### Highly available Redis

If Redis is a single server and that server dies, the whole cache is gone at once. *High availability* means Redis has a backup:

- **Replica**: a copy of Redis that always follows the main server (the master).
- **Sentinel**: a watchdog program. If the master dies, Sentinel promotes one of the replicas to be the new master.

In Go, replace `redis.NewClient` with `redis.NewFailoverClient`:

```go
rdb := redis.NewFailoverClient(&redis.FailoverOptions{
	MasterName:    "mymaster", // the master name Sentinel watches
	SentinelAddrs: []string{"sentinel-1:26379", "sentinel-2:26379", "sentinel-3:26379"},
})
```

This client asks Sentinel "who is the master now?", and switches to the new master automatically when there's a failover. The rest of your code (`rdb.Get`, `rdb.Set`) doesn't change.

The Sentinel servers and replicas are set up on the server side (usually by an infrastructure team, or by using Redis from a cloud provider). The Go code only connects to them.

### Protect the database

This is the last line of defence: even if the cache is empty, the database must not fall over. There are two things you can set up in Go.

**1. Limit the connection pool**

```go
sqlDB, err := db.DB() // the *sql.DB behind GORM
if err != nil {
	return err
}
sqlDB.SetMaxOpenConns(20)                  // at most 20 active connections to the database
sqlDB.SetMaxIdleConns(10)                  // keep 10 connections ready for reuse
sqlDB.SetConnMaxLifetime(30 * time.Minute) // replace a connection after 30 minutes
```

With `SetMaxOpenConns(20)`, even if 5000 requests miss at once, at most 20 actually query the database at the same time. The rest **queue up** waiting for a free connection. The database stays alive, even though some requests get slower. (`db` here is your `*gorm.DB`.)

**2. Give every query a time limit**

```go
func findProduct(ctx context.Context, db *gorm.DB, id int64) (*Product, error) {
	ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()

	var p Product
	if err := db.WithContext(ctx).First(&p, id).Error; err != nil {
		return nil, err // including when it takes longer than 2 seconds
	}
	return &p, nil
}
```

Without a time limit, queued requests can wait a very long time and keep piling up. With a 2-second limit, requests that take too long give up and return an error. That's better than everything hanging.

*(Advanced.)* There's also the **circuit breaker**: if the database keeps failing, the next requests are rejected immediately for a few seconds without trying the database, so it has time to recover. One library for this is `sony/gobreaker`.

### Proving TTL jitter and warm-up

This program uses `withJitter` and `WarmUp` from above (plus `rdb` and `productKey`), and needs Redis at `127.0.0.1:6390`.

```go
func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)

	// 1. write 1000 keys: same TTL vs jittered TTL
	for i := 0; i < 1000; i++ {
		rdb.Set(ctx, fmt.Sprintf("same:%d", i), "x", 30*time.Minute)
		rdb.Set(ctx, fmt.Sprintf("jitter:%d", i), "x", withJitter(30*time.Minute))
	}
	fmt.Println("same TTL     -> expires", expiryRange(ctx, "same:"))
	fmt.Println("jittered TTL -> expires", expiryRange(ctx, "jitter:"))

	// 2. warm up 20 products, at most 10 keys per second
	ids := []int64{1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20}
	start := time.Now()
	WarmUp(ctx, ids, 10, func(ctx context.Context, id int64) ([]byte, error) {
		return []byte(fmt.Sprintf(`{"ID":%d}`, id)), nil // a pretend database
	})
	keys, _ := rdb.Keys(ctx, "shop:product:v1:*").Result()
	fmt.Printf("warm-up: %d keys filled in %v\n", len(keys), time.Since(start).Round(100*time.Millisecond))
}

// expiryRange finds the shortest and the longest TTL left across 1000 keys,
// rounded to the minute so it is easy to read
func expiryRange(ctx context.Context, prefix string) string {
	shortest := time.Hour
	longest := time.Duration(0)
	for i := 0; i < 1000; i++ {
		ttl := rdb.TTL(ctx, fmt.Sprintf("%s%d", prefix, i)).Val().Round(time.Minute)
		shortest = min(shortest, ttl)
		longest = max(longest, ttl)
	}
	return fmt.Sprintf("between %v and %v from now", shortest, longest)
}
```

**In short:**

- Part 1 writes 1000 keys with a plain 30-minute TTL, and 1000 other keys with `withJitter`.
- `expiryRange` reads the TTL left on each key, rounds it to the minute, then finds the shortest and the longest (`min` and `max` are built into Go 1.21+).
- Part 2 runs `WarmUp` for 20 products with a limit of 10 per second, then counts the filled keys and how long it took.

Output when run:

```
same TTL     -> expires between 30m0s and 30m0s from now
jittered TTL -> expires between 30m0s and 33m0s from now
warm-up: 20 keys filled in 2s
```

How to read it:

- **Same TTL:** all 1000 keys expire **together**, exactly 30 minutes from now. That's an avalanche.
- **Jittered TTL:** the expiry times spread over about **3 minutes** (10% of 30 minutes).
- **Warm-up:** 20 keys at a limit of 10 per second finish in **2 seconds**. The pace is controlled, not all at once.

## Hot key

One key (the homepage, a viral product, global settings) can get a huge share of traffic.

In Redis Cluster, a key lives on only **one** node (server). So that node is overloaded while the other nodes are idle. Even without Cluster, 10,000 calls per second to one key still weigh on the network and on Redis.

There are two ways to deal with it.

### Way 1: a local cache in front of Redis

Keep a copy of the hot key in the **application's memory** for a few seconds. While that copy is still valid, the app doesn't need to ask Redis.

```go
// HotCache keeps a copy of one hot key in the application's memory.
type HotCache struct {
	rdb *redis.Client
	key string
	ttl time.Duration // the local TTL, short (1–5 seconds, for example)

	mu      sync.Mutex
	val     []byte    // the copy of the key's value
	expires time.Time // when that copy expires
}

func (h *HotCache) Get(ctx context.Context) ([]byte, error) {
	h.mu.Lock()
	defer h.mu.Unlock()

	// the copy is still valid: answer from memory, without going to Redis
	if h.val != nil && time.Now().Before(h.expires) {
		return h.val, nil
	}

	// it has expired: fetch it from Redis again
	val, err := h.rdb.Get(ctx, h.key).Bytes()
	if err != nil {
		return nil, err
	}
	h.val = val
	h.expires = time.Now().Add(h.ttl)
	return val, nil
}
```

**In short:**

- If the copy in memory hasn't expired, it's returned right away. This is very fast because there's no network.
- If it has expired, fetch it from Redis again, store it in memory, and set `expires` = now + the local TTL.
- `h.mu` (a `sync.Mutex`) makes it safe for many goroutines. The lock is held until the end, including during the trip to Redis. So if 100 goroutines arrive just as the copy expires, only one goes to Redis, and the others wait and use its result. It's like singleflight, but just for this one key.
- If the key isn't in Redis, `Get` returns the `redis.Nil` error. Handle it like a normal cache-aside: load from the database.

How to use it:

```go
var homeCache = &HotCache{rdb: rdb, key: "home:v1", ttl: 2 * time.Second}

val, err := homeCache.Get(ctx)
```

**The trade-off:** the data in memory can be **stale** for up to the local TTL. If the homepage in Redis changes, an instance still holding the old copy only sees the change once its local TTL runs out. That's why the local TTL is kept short (1–5 seconds).

`HotCache` is for one key only. For a local cache that holds many keys, see the Layered Cache (Local + Redis) chapter.

### Way 2: copy into several keys

Store the same value under several keys: `home:v1#0`, `home:v1#1`, … `home:v1#7`. When reading, pick one at random. In Redis Cluster, different key names usually live on different nodes, so the load is shared.

```go
const copies = 8

// copyKey("home:v1", 3) -> "home:v1#3"
func copyKey(key string, i int) string {
	return fmt.Sprintf("%s#%d", key, i)
}

// SetHot writes the same value to every copy.
func SetHot(ctx context.Context, key string, val []byte, ttl time.Duration) error {
	pipe := rdb.Pipeline()
	for i := 0; i < copies; i++ {
		pipe.Set(ctx, copyKey(key, i), val, ttl)
	}
	_, err := pipe.Exec(ctx)
	return err
}

// GetHot reads one copy, picked at random.
func GetHot(ctx context.Context, key string) ([]byte, error) {
	i := rand.IntN(copies) // a random number 0–7
	return rdb.Get(ctx, copyKey(key, i)).Bytes()
}

// DelHot deletes every copy (used for invalidation).
func DelHot(ctx context.Context, key string) error {
	pipe := rdb.Pipeline()
	for i := 0; i < copies; i++ {
		pipe.Del(ctx, copyKey(key, i))
	}
	_, err := pipe.Exec(ctx)
	return err
}
```

**In short:**

- **`SetHot`** writes to **every** copy. `Pipeline` sends the 8 commands together, not as 8 round trips to Redis.
- **`GetHot`** picks one copy at random, so the read load is spread over 8 keys.
- **`DelHot`** deletes **every** copy when the data changes. If one is missed, some users still see old data.

**Names from outside this snippet:**

- `rdb`: the Redis client. In Redis Cluster, this is a `*redis.ClusterClient` from `redis.NewClusterClient`; the code stays the same.
- `rand.IntN`: from the `math/rand/v2` package.

Two things to watch in Redis Cluster:

1. **Don't use a hash tag** like `{home}:v1#0`. The `{...}` forces every key into the same slot, which puts all the copies back on one node.
2. **Delete through a pipeline, not `rdb.Del(ctx, k0, k1, ...)`.** In Cluster, a single `DEL` with many keys in different slots is rejected with a `CROSSSLOT` error.

The price: 8 times the memory for that key, and every write becomes 8 commands. So this is only for a few truly hot keys.

### Which one to pick?

Start with **way 1** (the local cache). It's the simplest and has the biggest effect: 10,000 reads become just 1 Redis call per instance each time the local TTL runs out (every few seconds). Use **way 2** only when a single Redis node is still overwhelmed, for example because you run very many app instances. The two can also be combined.

### Proving both ways

This program uses `HotCache`, `copies`, `copyKey`, `SetHot`, `GetHot`, and `DelHot` from above (plus `rdb`), and needs Redis at `127.0.0.1:6390`. The number of `GET`s comes from Redis's own statistics (`INFO commandstats`).

```go
func main() {
	ctx := context.Background()
	rdb.FlushDB(ctx)

	// --- 1. a local cache in front of Redis ---
	rdb.Set(ctx, "home:v1", "version 1", 0)
	hot := &HotCache{rdb: rdb, key: "home:v1", ttl: time.Second}

	rdb.ConfigResetStat(ctx) // reset the command counters in Redis
	var wg sync.WaitGroup
	for g := 0; g < 100; g++ { // 100 goroutines x 100 reads = 10,000 reads
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := 0; i < 100; i++ {
				hot.Get(ctx)
			}
		}()
	}
	wg.Wait()
	fmt.Println("10000 reads -> GETs to Redis:", getCount(ctx))

	rdb.Set(ctx, "home:v1", "version 2", 0) // the value in Redis changes
	v, _ := hot.Get(ctx)
	fmt.Println("right after the change:", string(v))
	time.Sleep(1100 * time.Millisecond) // wait for the local TTL (1 second) to run out
	v, _ = hot.Get(ctx)
	fmt.Println("after 1 second:", string(v))
	fmt.Println("total GETs to Redis:", getCount(ctx))

	// --- 2. copy into several keys ---
	SetHot(ctx, "home:v1", []byte("homepage content"), 30*time.Minute)
	keys, _ := rdb.Keys(ctx, "home:v1#*").Result()
	fmt.Println("after SetHot:", len(keys), "copies")

	// test only: fill each copy with its number, so we can see which copy was read
	for i := 0; i < copies; i++ {
		rdb.Set(ctx, copyKey("home:v1", i), i, 30*time.Minute)
	}
	reads := map[string]int{}
	for i := 0; i < 8000; i++ {
		v, _ := GetHot(ctx, "home:v1")
		reads[string(v)]++
	}
	fmt.Println("8000 reads, count per copy:", reads)

	DelHot(ctx, "home:v1")
	keys, _ = rdb.Keys(ctx, "home:v1#*").Result()
	fmt.Println("after DelHot:", len(keys), "copies")
}

// getCount reads how many times the GET command ran in Redis.
// INFO commandstats has a line like "cmdstat_get:calls=2,usec=..."
func getCount(ctx context.Context) string {
	info := rdb.Info(ctx, "commandstats").Val()
	_, rest, _ := strings.Cut(info, "cmdstat_get:calls=")
	calls, _, _ := strings.Cut(rest, ",")
	return calls
}
```

**In short:**

- Part 1: 100 goroutines each read `home:v1` through `HotCache` 100 times. Then the value in Redis is changed to show the delay.
- Part 2: `SetHot` creates the copies, then each copy is filled with its number (`0`–`7`) so `reads` can count which copy was picked.
- `getCount` cuts the `INFO commandstats` text with `strings.Cut`: take the text after `cmdstat_get:calls=`, then the number before the comma.

Output when run:

```
10000 reads -> GETs to Redis: 1
right after the change: version 1
after 1 second: version 2
total GETs to Redis: 2
after SetHot: 8 copies
8000 reads, count per copy: map[0:1040 1:909 2:1006 3:1001 4:1003 5:1019 6:984 7:1038]
after DelHot: 0 copies
```

How to read it:

- **`10000 reads -> GETs to Redis: 1`**: 10,000 reads from 100 goroutines produce only 1 call to Redis. The rest are answered from memory.
- **`right after the change: version 1`**: the value in Redis has changed, but the local cache still gives the old value. That's the trade-off.
- **`after 1 second: version 2`**: once the local TTL (1 second) runs out, the new value is fetched. Total Redis calls become 2.
- **`after SetHot: 8 copies`**: `SetHot` creates 8 copies of the key (`home:v1#0` to `home:v1#7`).
- **`8000 reads, count per copy`**: each copy is read about 1000 times, so the load is spread evenly. The exact numbers differ slightly on each run, because the choice is random.
- **`after DelHot: 0 copies`**: every copy is deleted.
