The application, the cache, and the database can be arranged in several ways. These ways are called **caching patterns**. This chapter covers five common ones.

The good news: **cache-aside** is the default choice with Redis, and it covers most cases. The other patterns are only for specific problems.

A summary of the five patterns:

| Pattern | Read | Write | Freshness | Use for |
| --- | --- | --- | --- | --- |
| Cache-aside | app checks cache, loads DB on miss | write DB, **delete** cache | stale at most until TTL or delete | almost everything |
| Read-through | app asks the cache layer only; it loads on miss | like cache-aside | same as cache-aside | the same, wrapped in a library |
| Write-through | from cache | write DB **and** cache together | fresh after every write | data that is read right after it's written |
| Write-behind | from cache | write cache now, DB **later** | DB lags behind | counters, views, likes |
| Refresh-ahead | from cache | any | hot keys never go cold | very hot keys that are expensive to load |

Quick terms: **miss** = the data is not in the cache. **Stale** = the copy in the cache no longer matches the database. **Hot key** = a key that is read very often.

## Cache-aside (lazy loading)

This is the most basic pattern. The application manages the cache itself: check the cache first, and only if the data isn't there, load it from the database.

It's called *lazy loading* because data enters the cache only **when someone asks for it**, not prepared in advance.

```anim
{
  "title": "Cache-aside: read (hit or miss), then write",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"}
  ],
  "edges": [
    {"from": "app", "to": "redis", "label": "`GET key`"},
    {"id": "hit", "from": "redis", "to": "app", "label": "hit: value", "dashed": true},
    {"id": "miss", "from": "redis", "to": "app", "label": "miss: `nil`", "dashed": true},
    {"from": "app", "to": "db", "label": "`SELECT`"},
    {"from": "db", "to": "app", "label": "value", "dashed": true},
    {"id": "set", "from": "app", "to": "redis", "label": "`SET key value EX ttl`"},
    {"id": "upd", "from": "app", "to": "db", "label": "`UPDATE`"},
    {"id": "del", "from": "app", "to": "redis", "label": "`DEL key`"}
  ],
  "steps": [
    {"nodes": ["app"], "edges": ["app>redis"], "token": {"edge": "app>redis", "label": "GET"}, "text": "Read: the app asks Redis for the key first with `GET`."},
    {"nodes": ["app"], "edges": ["hit"], "token": {"edge": "hit", "label": "value"}, "text": "If it's there (hit), Redis sends the value and the app returns it right away."},
    {"nodes": ["app"], "edges": ["miss"], "token": {"edge": "miss", "label": "nil"}, "text": "If it's not there (miss), Redis answers `nil`, so the app has to go to the database."},
    {"nodes": ["db"], "edges": ["app>db"], "token": {"edge": "app>db", "label": "SELECT"}, "text": "The app fetches the data from the database with `SELECT`."},
    {"nodes": ["app"], "edges": ["db>app"], "token": {"edge": "db>app", "label": "value"}, "text": "The database sends the value back to the app."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "SET"}, "text": "The app stores it in Redis with a TTL, then returns it."},
    {"nodes": ["db"], "edges": ["upd"], "token": {"edge": "upd", "label": "UPDATE"}, "text": "Write: the app changes the database first with `UPDATE`."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "Then the app deletes the key in Redis, so the next read misses and loads the new value."}
  ]
}
```

How to read the diagram above:

- **Read:** the app asks Redis. If the data is there (hit), return it. If not (miss), load it from the database, store it in Redis with a TTL, then return it.
- **Write:** the app updates the database, then **deletes** the key in Redis. The next read misses and loads the new value.

Pros and cons:

- Only data that is actually read gets cached, so memory isn't wasted.
- If Redis dies, reads still work from the database.
- The first read after a change is always a miss, so it is a bit slower.

**Why delete the key instead of writing the new value into it?**

Imagine two processes changing the same data at almost the same time. They can finish in the wrong order: the process carrying the old value writes to the cache last. The result is a cache holding the old value.

With a delete, that can't happen. A delete never puts wrong data in. The next read simply loads the latest data from the database. The full explanation is in the Invalidation chapter.

## Read-through

The flow is exactly the same as cache-aside. The difference is that all the steps are **hidden inside one function or library**.

The calling code only asks the cache. The cache itself knows how to load the data from the database on a miss.

```go
product, err := cache.GetOrLoad(ctx, "product:v1:42", 30*time.Minute, loadProductFromDB)
```

The calling code never talks to the database directly. The `GetOrLoad` helper in the next chapter is an example of read-through built on cache-aside.

## Write-through

Use this pattern when data must be fresh in the cache right after it changes. On every write, the database is updated first, then the cache is filled with the new value right away (not deleted).

```go
func (s *Service) UpdateProfile(ctx context.Context, p *Profile) error {
	if err := s.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	b, _ := json.Marshal(p)
	return s.rdb.Set(ctx, profileKey(p.UserID), b, 15*time.Minute).Err()
}
```

- Good when data is read again right after it is written. Example: the user saves their profile and the page reloads.
- Downsides: writes get slower, and data that is never read still takes memory.
- It still has the "two writers finish in the wrong order" problem described above. So keep a TTL as a safety net.

## Write-behind (write-back)

This pattern is for data that is written very often. How it works: write to Redis now, then copy to the database **later** in batches.

Writes become very fast. The risk: data not yet copied to the database **is lost** if Redis loses it (for example, Redis crashes). So only use this pattern where losing a little data is acceptable.

A common example: counting article views.

```go
// on every view: one fast Redis command, no database
rdb.Incr(ctx, "views:article:42")

// a worker, every minute: move the count into the database
n, err := rdb.GetDel(ctx, "views:article:42").Int64()
if err == nil && n > 0 {
	if err := db.Exec("UPDATE articles SET views = views + ? WHERE id = ?", n, 42).Error; err != nil {
		rdb.IncrBy(ctx, "views:article:42", n) // put it back, try again next minute
	}
}
```

`GetDel` reads the count and resets the key (deletes it) in one **atomic** step. Atomic means both steps happen together and no other process can sneak in between. So views that arrive between the "read" and the "reset" are not lost.

```anim
{
  "title": "Write-behind: views are counted in Redis, a worker moves them to the database",
  "layout": "sequence",
  "nodes": [
    {"id": "view", "label": "each view"},
    {"id": "redis", "label": "Redis"},
    {"id": "worker", "label": "worker", "sub": "every minute"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "view", "to": "redis", "label": "`INCR`"},
    {"from": "worker", "to": "redis", "label": "`GETDEL`"},
    {"from": "redis", "to": "worker", "label": "n", "dashed": true},
    {"from": "worker", "to": "db", "label": "`UPDATE`"},
    {"id": "back", "from": "worker", "to": "redis", "label": "`INCRBY n`"}
  ],
  "steps": [
    {"nodes": ["view"], "edges": ["view>redis"], "token": {"edge": "view>redis", "label": "INCR"}, "text": "On every view, the app runs a single `INCR` in Redis, with no database."},
    {"nodes": ["redis"], "text": "Writes are very fast, because the count only goes up in Redis."},
    {"nodes": ["worker"], "edges": ["worker>redis"], "token": {"edge": "worker>redis", "label": "GETDEL"}, "text": "Every minute, the worker reads the count and resets the key in one atomic step with `GetDel`."},
    {"nodes": ["worker"], "edges": ["redis>worker"], "token": {"edge": "redis>worker", "label": "n"}, "text": "Views that arrive between the read and the reset are not lost, because both happen together."},
    {"nodes": ["db"], "edges": ["worker>db"], "token": {"edge": "worker>db", "label": "UPDATE"}, "text": "The worker adds that number to the `views` column in the database."},
    {"nodes": ["redis"], "edges": ["back"], "token": {"edge": "back", "label": "INCRBY"}, "text": "If the `UPDATE` fails, the worker puts the number back with `IncrBy` and tries again next minute."},
    {"nodes": ["redis"], "text": "The risk: counts not yet copied to the database are lost if Redis loses them."}
  ]
}
```

## Refresh-ahead

This pattern reloads a key **before** it expires, in the background. The goal is that users never hit a miss.

It's only worth it for hot keys that are expensive to load. An example is in the Stampede, Penetration & Avalanche chapter.

## Which one to pick

Start with **cache-aside + delete the key on write + TTL**. Add the others only when you have a clear reason:

| Situation | Add |
| --- | --- |
| Many places repeat the same cache code | read-through helper |
| Users must see their own change right away | write-through for that data |
| Very many small writes (counters) | write-behind |
| A hot key whose miss is painful | refresh-ahead |
