A cache you can't watch is a cache you can't trust. You need to know whether the cache is really helping, and what happens when the cache has a problem.

This chapter covers three things: what to measure, how to test a cache, and a checklist before you ship.

## What to measure

These numbers tell you whether the cache is healthy. The last column shows the warning signs.

| Metric | Where | Watch out when |
| --- | --- | --- |
| Hit ratio per cache | counters in your application | it drops or stays low |
| Redis call latency (p99) | application metrics | it's close to the database query time |
| Redis errors and timeouts | logs / metrics | they rise: you're running on the database alone |
| `evicted_keys` | `INFO stats` | it rises fast: memory is too small |
| `used_memory` | `INFO memory` | close to `maxmemory` |
| Database queries per second | the database | it jumps when a key expires (stampede) |

Terms:

- **Hit ratio**: the percentage of reads whose data was in the cache.
- **Latency**: how long one command takes to finish.
- **p99**: 99% of commands finish under this number. So it measures the slowest commands, not the average.

## Counters in the application

The most precise way to measure the hit ratio is to count it yourself in the application. Count **per cache name** (e.g. "product", "category"), so you know **which** cache is really helping.

An example with Prometheus (a popular metrics collector):

```go
var cacheResults = prometheus.NewCounterVec(
	prometheus.CounterOpts{Name: "cache_requests_total"},
	[]string{"cache", "result"}, // result = hit | miss | error
)

// in GetOrLoad
cacheResults.WithLabelValues("product", "hit").Inc()
```

Then the hit ratio for the "product" cache is:

```text
hit ratio product = hit / (hit + miss + error)
```

## Server-wide numbers from INFO

Redis itself also records hits and misses for the whole server. You can read them with the `INFO` command:

```go
info := rdb.Info(ctx, "stats").Val()
stats := map[string]string{}
for _, line := range strings.Split(info, "\r\n") {
	if k, v, ok := strings.Cut(line, ":"); ok {
		stats[k] = v
	}
}
hits, _ := strconv.ParseFloat(stats["keyspace_hits"], 64)
misses, _ := strconv.ParseFloat(stats["keyspace_misses"], 64)
fmt.Printf("hit ratio %.1f%%\n", hits/(hits+misses)*100) // hit ratio 94.3%
```

The downside: these numbers count **every** read in that Redis, including non-cache keys (such as sessions). So use them only as a rough check. The application counters are more precise.

## An X-Cache header for debugging

A simple trick for checking by hand: add a response header that says whether the data came from the cache.

```go
c.Set("X-Cache", "HIT") // or "MISS"
```

Then try it with `curl -i` (the `-i` option shows the headers). You can see right away whether a response came from the cache:

```text
$ curl -i localhost:8080/products/42
HTTP/1.1 200 OK
X-Cache: HIT
...
```

## Testing

To test cache code, you don't need a real Redis server. The `github.com/alicebob/miniredis/v2` library runs a fake Redis inside the test:

```go
func TestProductCache(t *testing.T) {
	mr := miniredis.RunT(t)
	rdb := redis.NewClient(&redis.Options{Addr: mr.Addr()})
	// ...
}
```

Cases worth testing:

| Case | Expectation |
| --- | --- |
| First read | miss → database is queried → key exists in Redis |
| Second read | hit → database is **not** queried |
| After an update | key is gone → next read returns the new value |
| TTL passes | `mr.FastForward(31 * time.Minute)` → miss again |
| Redis is down | `mr.Close()` → the request still **succeeds** from the database |
| Record not found | not-found sentinel is stored with a short TTL |

Two tricks in the table: `mr.FastForward` moves the fake Redis "clock" forward so the TTL runs out without really waiting, and `mr.Close()` shuts down the fake Redis to simulate Redis being down.

## Checklist

Go through this list before shipping a feature that uses a cache.

**Before caching**

1. Has the query been measured, and is it actually slow or busy?
2. How stale may this data be? That's your TTL.
3. Is this data safe to show slightly out of date? (No for balances and stock at checkout.)

**Keys**

1. Has a prefix + version (`shop:product:v1:42`).
2. Includes every input that changes the result, **including the user or tenant** for personal data.
3. Values under ~100 KB.

**Reading**

1. `redis.Nil` (miss) is handled differently from other errors.
2. If Redis errors, fall back to the database (fail open).
3. Short timeouts, `ContextTimeoutEnabled: true`.
4. Errors are not cached. "Not found" is cached only on purpose, with a short TTL.
5. Hot keys are protected from stampedes (singleflight, lock).

**Writing**

1. Database first, then `Del` the key, **after** commit.
2. Every key affected by the change is listed (detail, lists, search).
3. A TTL exists on every key as a safety net, with jitter.

**Operations**

1. `maxmemory` is set, and the policy is `allkeys-lfu` / `allkeys-lru` for a cache-only Redis.
2. Hit ratio, latency, errors, and evictions are visible on a dashboard.
3. There's a way to clear one key or one group by hand.

## Common mistakes

A summary of the most common mistakes, with their effect and how to fix them:

| Mistake | Effect | Fix |
| --- | --- | --- |
| No TTL (`Set(..., 0)`) | stale forever after one missed delete; memory only grows | always set a TTL |
| User ID missing from a personal key | one user sees another's data | put every input in the key |
| Redis error returns HTTP 500 | Redis down = the whole app is down | fail open to the database |
| Caching error results | a short glitch is served for the whole TTL | don't cache errors |
| Delete before the DB write, or inside the transaction | old value is cached again | DB → commit → delete |
| `KEYS *` in production | Redis freezes | `SCAN` + `UNLINK`, or a version counter |
| The same TTL for everything | keys expire together (avalanche) | add jitter |
| Values of several MB | slow, fills the network | smaller parts, compress |
| `noeviction` on a cache | writes fail when memory is full | `allkeys-lfu` |
| Caching a query that is already fast | more code and stale data, no gain | measure first |

A card version, with several ways to write each pattern and a recommendation of which to use, is in the [Cheat Sheet](#caching--cheat-sheet).
