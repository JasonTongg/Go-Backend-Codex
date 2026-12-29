This chapter covers two things that decide whether a cache works correctly: the **key name** and the **TTL** (how long data lives in the cache).

The short rules:

- A good key is predictable, contains **everything that changes the result**, and has a version number.
- Every cache key **must** have a TTL, even when that key is also deleted when the data changes.

## Naming keys

Tidy key names make it easier to find keys, delete them, and avoid collisions. The common convention: parts of the name are joined by `:`, from general to specific.

```text
<app>:<entity>:<version>:<id or parameters>

shop:product:v1:42
shop:categories:v1
shop:products:list:v1:cat=5:page=2:sort=price
shop:user:v1:1001:permissions
```

What each part means:

- **App prefix** (`shop:`): so several applications can share one Redis without their key names colliding.
- **Version** (`v1`): when the struct or JSON format changes, change it to `v2`. New code reads only `v2` keys. The old `v1` keys are left alone and expire on their own. The result: no decode errors (failing to read old-format JSON) during a deploy.
- **Every input** that changes the result: page, sort, filter, language, currency. Example: the product list for page 2 and page 3 must have different keys.

## The dangerous mistake: forgetting the user

If the result depends on **who** is asking, the user ID (or *tenant*, the customer/company in a multi-customer app) must be in the key.

```go
// WRONG: the first user's cart is shown to everyone
key := "shop:cart:v1"

// RIGHT
key := fmt.Sprintf("shop:cart:v1:user=%d", userID)
```

In the example above: without the user ID, the first user's cart that lands in the cache is shown to everyone.

This isn't just stale data. It's a **data leak**. Check this for every key that holds personal data, special prices per customer group, or data filtered by access rights (permissions).

## Long or complex parameters

A search with many filters makes a very long key. Another problem: the filters can come in a different order even when they are the same (e.g. tags `a,b` vs `b,a`), so the same search gets different keys.

The fix has two steps:

1. **Normalise**: tidy the parameters so the same search always produces the same text (e.g. sort the tags).
2. **Hash**: turn that text into a short code of fixed length.

```go
type ProductFilter struct {
	CategoryID int      `json:"c"`
	MinPrice   int      `json:"min"`
	MaxPrice   int      `json:"max"`
	Tags       []string `json:"t"`
	Page       int      `json:"p"`
}

func searchKey(f ProductFilter) string {
	sort.Strings(f.Tags)        // ["b","a"] and ["a","b"] are the same search
	b, _ := json.Marshal(f)     // struct fields always come out in the same order
	sum := sha256.Sum256(b)
	return "shop:products:search:v1:" + hex.EncodeToString(sum[:8])
}
```

## Choosing a TTL

The TTL answers the question "how old may this data be?".

The TTL is also a **safety net**. Sometimes an invalidation (deleting the key when data changes) is missed, for example because of a bug, a failed delete, or another service changing the database. With a TTL, that mistake fixes itself when the key expires.

| Data | Typical TTL |
| --- | --- |
| Settings, categories, feature flags | 1 h – 24 h (+ delete on change) |
| Product, article, profile | 5–30 min (+ delete on change) |
| Lists, search results | 1–5 min |
| Dashboard, reports, counts | 30 s – 5 min |
| External API result | as the provider allows |
| "Not found" (negative cache) | 30 s – 2 min |

**Gotcha:** never write `Set(ctx, key, value, 0)` for cache data. `0` means it never expires. As a result, forgetting to delete the key just once makes the data stale **forever**, and Redis memory keeps growing.

## TTL jitter

The problem: if 10,000 keys are written at the same moment with the same TTL (for example right after a deploy), they all expire at the same moment too. The database then gets 10,000 misses at once.

The fix: add a small random amount to the TTL. This is called *jitter*. That way the expiry times are spread out.

```go
import "math/rand/v2"

func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10) // ttl + 0–10%
}

rdb.Set(ctx, key, b, withJitter(30*time.Minute)) // expires somewhere in 30–33 min
```

`rand.N` works with `time.Duration` directly (Go 1.22+).

## Absolute vs sliding expiry

There are two ways to count when a key expires:

| Type | How | Use for |
| --- | --- | --- |
| Absolute | `Set(..., ttl)` once; expires ttl after it was written | cache data (the default) |
| Sliding | `GetEx(ctx, key, ttl)` on every read: the clock restarts | sessions: expire after N minutes **without activity** |

- **Absolute**: like milk with an expiry date. Whether you open it often or not, the date stays the same.
- **Sliding**: like a login that logs you out after 30 minutes of not using it. Every time you use it, the countdown starts again from zero.

Avoid sliding expiry for cache data. A popular key would be extended forever and never reloaded from the database. So if an invalidation is missed, the stale data would never be fixed.

## Deleting many keys at once

Sometimes you need to delete many keys with similar names, for example all product keys.

Don't use `KEYS pattern`. It checks every key while locking Redis. In production, Redis can stop responding for several seconds.

Use these two commands together:

- `SCAN`: finds keys a little at a time, without locking Redis for long.
- `UNLINK`: deletes keys and frees their memory in the background.

```go
iter := rdb.Scan(ctx, 0, "shop:product:v1:*", 500).Iterator()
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
if err := iter.Err(); err != nil {
	log.Printf("scan: %v", err)
}
```

## Better: invalidating a group with a version counter

There is a simpler way than finding and deleting keys one by one: put a **group version number** inside the key name.

How it works:

1. Store one version number for the group, e.g. `shop:products:ver`.
2. On every read, put that number into the key name.
3. When something changes, increase the number. Every old key in that group is no longer read, because the code now looks for keys with the new number.
4. Old keys don't need to be deleted by hand. They disappear when their TTL runs out.

```go
// read: include the current version in the key
ver, _ := rdb.Get(ctx, "shop:products:ver").Int64() // 0 if it doesn't exist yet
key := fmt.Sprintf("shop:products:list:v1:%d:cat=%d:page=%d", ver, catID, page)

// a product changed: every product list becomes invalid with one command
rdb.Incr(ctx, "shop:products:ver")
```

An example flow:

| Event | Version | Key that is read |
| --- | --- | --- |
| Read the product list | 3 | `shop:products:list:v1:3:cat=5:page=1` |
| Product changes → `INCR` | 4 | (no read) |
| Read the list again | 4 | `shop:products:list:v1:4:cat=5:page=1`: not there yet → miss → load fresh |

```anim
{
  "title": "Version counter: bump the number, old keys are no longer read",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"id": "ver", "from": "app", "to": "redis", "label": "`GET shop:products:ver`"},
    {"id": "r3", "from": "redis", "to": "app", "label": "3", "dashed": true},
    {"id": "list3", "from": "app", "to": "redis", "label": "read the version-3 key"},
    {"id": "incr", "from": "app", "to": "redis", "label": "`INCR`"},
    {"id": "list4", "from": "app", "to": "redis", "label": "read the version-4 key"},
    {"id": "miss", "from": "redis", "to": "app", "label": "miss", "dashed": true}
  ],
  "steps": [
    {"nodes": ["app"], "edges": ["ver"], "token": {"edge": "ver", "label": "GET"}, "text": "On every read, the app first fetches the group version number `shop:products:ver`."},
    {"nodes": ["app"], "edges": ["r3"], "token": {"edge": "r3", "label": "3"}, "text": "The version is 3, so that number goes into the key name: `shop:products:list:v1:3:cat=5:page=1`."},
    {"nodes": ["redis"], "edges": ["list3"], "token": {"edge": "list3", "label": "v1:3"}, "text": "The app reads the product list from the version-3 key."},
    {"nodes": ["redis"], "edges": ["incr"], "token": {"edge": "incr", "label": "INCR"}, "text": "A product changes: the app bumps the version with `INCR`, now 4."},
    {"nodes": ["redis"], "edges": ["list4"], "token": {"edge": "list4", "label": "v1:4"}, "text": "The next read uses the key `shop:products:list:v1:4:cat=5:page=1`."},
    {"nodes": ["app"], "edges": ["miss"], "token": {"edge": "miss", "label": "miss"}, "text": "That key isn't there yet, so it misses and the data is loaded fresh."},
    {"nodes": ["redis"], "text": "Version-3 keys are no longer read and need no manual delete; they disappear when their TTL runs out."}
  ]
}
```

The cost: one extra `GET` on every read (to fetch the version number). You can avoid it with `MGet` or a pipeline (sending several commands at once), or by keeping the version number in local memory for a few seconds.

## Keep values small

Redis runs commands **one at a time**, like a single cashier serving a queue. If one value is 5 MB, every other client has to wait while it's sent, and the network fills up.

- Ideal: under ~100 KB per value.
- How to check the size: `rdb.MemoryUsage(ctx, key).Val()` (result in bytes), or `redis-cli --bigkeys`.
- If it's too big: cache smaller parts (one key per item, instead of the whole list in one key), store only the fields you need, or compress the data.
