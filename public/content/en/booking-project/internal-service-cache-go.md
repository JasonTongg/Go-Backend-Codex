**What it is for:** a copy of event details in Redis, so would-be buyers who keep opening `GET /events/:id` when sales open don't all queue at PostgreSQL, which is also busy serving bookings. `EventCache` is used by `EventService` (read and save) and by `BookingService` and the `Expirer` worker (delete).

| Method | What it does |
|---|---|
| `Get` | fetch the event's copy; `ok = false` means a MISS |
| `Set` | save the event as JSON for `cache.event_ttl` |
| `Forget` | delete the copy of one or more events in one `DEL` |

- The **cache-aside** pattern: the flow (check the cache, read the database on a MISS, then save) is run by `EventService.Get`. This file only talks to Redis.
- Key: `booking:event:v1:<id>`. The app name prefix keeps it from clashing with other apps on the same Redis. `v1` is the version of the data shape: if the `Event` struct changes, switch to `v2`, and the old copies are no longer read.
- The TTL is **short** (`cache.event_ttl`, 5 seconds), because `sold` changes with every booking. On top of that, `Forget` is called every time `sold` or the event's content changes: a booking is made, cancelled, released by the worker, or the event is edited by an admin.
- The cache is only for **displaying**. The decision "are there seats left?" is still made by the database inside the conditional `UPDATE`, so a stale copy can never make tickets sell beyond the quota.
- A Redis problem does not fail the request: `Get` treats it as a MISS, `Set` and `Forget` only log it through `logging.From(ctx)` (so the log line carries the `request_id`). `redis.Nil` means the key simply isn't there yet, which is normal and not logged.
- Cache content that can't be read as JSON is treated as a MISS too (`json.Unmarshal(...) == nil`), so the data is read again from the database.

Real result from the slides, step 22: after the first request, `redis-cli GET booking:event:v1:1` holds `{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":12,"version":1}`, and its `TTL` is `5`. After ani books, `EXISTS booking:event:v1:1` answers `0`: the key was deleted by `Forget`. The count of reads of the `events` table in PostgreSQL:

| When | `total_reads` |
| --- | --- |
| before | 894 |
| after 200 `GET /events/1` | 895 |

Before the cache (step 21), the same 200 requests read the database 200 times. See [Cache-Aside in Go](#caching--cache-aside), [Key & TTL Design](#caching--key-ttl), and [Invalidation](#caching--invalidasi).

**In the slides:** created in step 22, then logging through `logging.From(ctx)` (instead of `log.Printf`) in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package service

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"

	"github.com/redis/go-redis/v9"

	"booking/internal/config"
	"booking/internal/logging"
	"booking/internal/model"
)

// EventCache: a copy of event details in Redis (cache-aside pattern).
// It lives briefly, and is deleted every time the number of tickets sold changes.
type EventCache struct {
	rdb *redis.Client
	cfg config.CacheConfig
}

func NewEventCache(rdb *redis.Client, cfg config.CacheConfig) *EventCache {
	return &EventCache{rdb: rdb, cfg: cfg}
}

// key: app name prefix + data shape version, e.g. "booking:event:v1:7"
func eventKey(id int64) string {
	return fmt.Sprintf("booking:event:v1:%d", id)
}

// Get: ok = false if it is not in the cache (MISS). A Redis problem also counts as a MISS.
func (c *EventCache) Get(ctx context.Context, id int64) (model.Event, bool) {
	var e model.Event
	data, err := c.rdb.Get(ctx, eventKey(id)).Bytes()
	if err != nil {
		if !errors.Is(err, redis.Nil) { // redis.Nil = the key does not exist yet, that is normal
			logging.From(ctx).Warn("cache get failed", "event_id", id, "error", err)
		}
		return e, false
	}
	return e, json.Unmarshal(data, &e) == nil
}

func (c *EventCache) Set(ctx context.Context, e model.Event) {
	data, err := json.Marshal(e)
	if err == nil {
		err = c.rdb.Set(ctx, eventKey(e.ID), data, c.cfg.EventTTL).Err()
	}
	if err != nil {
		logging.From(ctx).Warn("cache set failed", "event_id", e.ID, "error", err) // a cache failure does not fail the request
	}
}

// Forget deletes the event copy; called every time sold or the event content changes
func (c *EventCache) Forget(ctx context.Context, ids ...int64) {
	keys := make([]string, len(ids))
	for i, id := range ids {
		keys[i] = eventKey(id)
	}
	if err := c.rdb.Del(ctx, keys...).Err(); err != nil {
		logging.From(ctx).Warn("cache forget failed", "event_ids", ids, "error", err)
	}
}
```
