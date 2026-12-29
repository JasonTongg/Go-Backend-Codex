A cache template with go-redis v9 that you can use in any project. The template is split into parts: copy the parts you need into a function you already have, then change the key name, the TTL, and the data type.

In this template `c.Redis` is a `*redis.Client` and `c.Log` is a logger. Rename them to match your code.

| What you need | Template part |
| --- | --- |
| Decide the key name and how long the cache lives | 1. Key and TTL |
| Read the cache | 2. Read ready-to-send data, or 3. Read into a struct |
| Store in the cache | 4. Store in the cache |
| Keep keys from expiring together | 5. Jitter |
| Remove the cache when data changes | 6. Delete after commit |

They are always used in the same order:

```anim
{
  "title": "The order of the template parts",
  "layout": "sequence",
  "nodes": [
    {"id": "fn", "label": "your function"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "fn", "to": "redis", "label": "2/3. read"},
    {"id": "hit", "from": "redis", "to": "fn", "label": "hit", "dashed": true},
    {"id": "miss", "from": "redis", "to": "fn", "label": "miss / error", "dashed": true},
    {"from": "fn", "to": "db", "label": "query"},
    {"from": "db", "to": "fn", "label": "data", "dashed": true},
    {"id": "save", "from": "fn", "to": "redis", "label": "4. store"},
    {"id": "commit", "from": "fn", "to": "db", "label": "commit"},
    {"id": "del", "from": "fn", "to": "redis", "label": "6. delete"}
  ],
  "steps": [
    {"nodes": ["fn"], "edges": ["fn>redis"], "token": {"edge": "fn>redis", "label": "GET"}, "text": "Part 2 or 3 at the start of the function reads the cache."},
    {"nodes": ["fn"], "edges": ["hit"], "token": {"edge": "hit", "label": "hit"}, "text": "Hit: `return` right away."},
    {"nodes": ["fn"], "edges": ["miss"], "token": {"edge": "miss", "label": "miss"}, "text": "Miss or a Redis error: continue to the database."},
    {"nodes": ["db"], "edges": ["fn>db", "db>fn"], "token": {"edge": "db>fn", "label": "data"}, "text": "Load from the database with your existing code."},
    {"nodes": ["redis"], "edges": ["save"], "token": {"edge": "save", "label": "SET"}, "text": "Part 4 stores the result in the cache right before `return`."},
    {"nodes": ["db"], "edges": ["commit"], "token": {"edge": "commit", "label": "commit"}, "text": "When the data changes: commit the database first."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "After the commit succeeds, part 6 deletes the cache."}
  ]
}
```

## How to use the template

1. Copy **Imports** and part **5. Jitter** once per package.
2. Decide the key name and TTL with part **1**.
3. In a function that reads data: paste part **2** or **3** at the start, and part **4** right before the `return`.
4. In every function that changes data: paste part **6** after the commit.
5. Try it with `redis-cli`, then go through the **Checklist** at the end of the page.

Want to see all the parts put together into complete code? See **Full code** below.

## Imports

```go
import (
	"encoding/json"
	"errors"
	"math/rand/v2"
	"time"

	"github.com/redis/go-redis/v9"
)
```

## 1. Key and TTL

Put these at the top of the file so the key name and lifetime live in one place:

```go
const (
	categoriesCacheKey = "golang-redis-cache:categories:v1" // app:data:version
	categoriesCacheTTL = time.Hour
)
```

If the key differs per item or per user, use a function:

```go
const contactCacheTTL = 15 * time.Minute

// userId is required: user A's contact must never be read by user B
func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}
```

## 2. Read ready-to-send data

For a cache that already holds the final JSON (for example the category list response). On a hit the bytes are returned as they are, with no decoding.

```go
cached, err := c.Redis.Get(ctx, categoriesCacheKey).Bytes()
if err == nil {
	return cached, nil // HIT
}
if !errors.Is(err, redis.Nil) {
	// Redis has a problem: log it, don't fail the request
	c.Log.WithError(err).Warn("failed to read cache, loading from database")
}
// MISS or Redis error: continue to the database code below
```

## 3. Read into a struct

For a cache that holds a struct as JSON, for example `*model.ContactResponse`.

```go
key := contactCacheKey(request.UserId, request.ID)

cached, err := c.Redis.Get(ctx, key).Bytes()
if err == nil {
	response := new(model.ContactResponse)
	if err := json.Unmarshal(cached, response); err == nil {
		return response, nil // HIT
	}
	// can't decode (old format?): treat it as a miss
} else if !errors.Is(err, redis.Nil) {
	c.Log.WithError(err).Warn("failed to read cache, loading from database")
}
// MISS or Redis error: continue to the database code below
```

The three possible results of `Get`, and what parts 2 and 3 do:

| Result of `Get` | Meaning | What happens |
| --- | --- | --- |
| `err == nil` | hit | `return` right away |
| `errors.Is(err, redis.Nil)` | miss, the key doesn't exist yet | continue to the database |
| any other `err` | Redis is down or timed out | warning, continue to the database |

## 4. Store in the cache

Put this **after** the data was loaded from the database successfully, before the `return`.

If the value is already `[]byte` (final JSON):

```go
if err := c.Redis.Set(ctx, categoriesCacheKey, body, withJitter(categoriesCacheTTL)).Err(); err != nil {
	c.Log.WithError(err).Warn("failed to save cache") // don't return the error
}
```

If the value is a struct:

```go
if body, err := json.Marshal(response); err == nil {
	if err := c.Redis.Set(ctx, key, body, withJitter(contactCacheTTL)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to save cache") // don't return the error
	}
}
```

If the database query **failed**, never reach this part. Errors must not be stored in the cache.

## 5. Jitter

A small function used by part 4. Write it once in the package, for example in a `cache.go` file.

```go
// withJitter adds a random 0–10% so that many keys don't expire at the same moment.
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}
```

## 6. Delete after commit

In every function that **changes** the data (update, delete), put this **after** the commit succeeded:

```go
if err := tx.Commit().Error; err != nil {
	c.Log.WithError(err).Error("error updating contact")
	return nil, model.ErrInternalServerError
}

if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
	c.Log.WithError(err).Warn("failed to delete cache") // the TTL will fix it later
}
```

Gin has no ready-made HTTP errors. `model.ErrInternalServerError` is the application's own error, answered with 500 by an error middleware. Its definition is in the [Advanced Cache Template](#/caching/template-lanjutan) chapter, Full code section.

Several keys at once: `c.Redis.Del(ctx, key1, key2, key3)`.

| Situation | Delete the cache? |
| --- | --- |
| Update | yes, that item's key |
| Delete | yes, that item's key |
| Create | not for a per-ID key (it doesn't exist yet); yes if a cached **list** includes this item |
| Deleting **before** the commit | don't: another request can put the old data back in the cache |

## Full code

All the template parts above, put together into one complete piece of code, **covering only the cache**. The `── part N ──` comments show which template part is used.

Lines marked `← your ... code` are your own database code (queries, validation, transactions, commit). They have nothing to do with the cache, so each is shown as a single function call.

```go
package usecase

import (
	"context"
	"encoding/json"
	"errors"
	"math/rand/v2"
	"time"

	"golang-clean-architecture/internal/model"

	"github.com/redis/go-redis/v9"
)

// ── part 1: key and TTL ──
const (
	categoriesCacheKey = "golang-redis-cache:categories:v1" // app:data:version
	categoriesCacheTTL = time.Hour
	contactCacheTTL    = 15 * time.Minute
)

// userId is required: user A's contact must never be read by user B
func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}

// ── part 5: jitter ──
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}

// Caching a list that holds the final JSON (parts 2 + 4)
func (c *CategoryUseCase) List(ctx context.Context) ([]byte, error) {
	// ── part 2: read ready-to-send data ──
	cached, err := c.Redis.Get(ctx, categoriesCacheKey).Bytes()
	if err == nil {
		return cached, nil // HIT
	}
	if !errors.Is(err, redis.Nil) {
		c.Log.WithError(err).Warn("failed to read cache, loading from database")
	}

	// MISS: load from the database
	body, err := c.loadCategoriesJSON(ctx) // ← your database code, returns JSON ([]byte)
	if err != nil {
		return nil, err // errors are not cached
	}

	// ── part 4: store in the cache ──
	if err := c.Redis.Set(ctx, categoriesCacheKey, body, withJitter(categoriesCacheTTL)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to save cache") // don't return the error
	}

	return body, nil
}

// Caching one item by ID (parts 3 + 4)
func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	key := contactCacheKey(userId, id)

	// ── part 3: read into a struct ──
	cached, err := c.Redis.Get(ctx, key).Bytes()
	if err == nil {
		response := new(model.ContactResponse)
		if err := json.Unmarshal(cached, response); err == nil {
			return response, nil // HIT
		}
		// can't decode (old format?): treat it as a miss
	} else if !errors.Is(err, redis.Nil) {
		c.Log.WithError(err).Warn("failed to read cache, loading from database")
	}

	// MISS: load from the database
	response, err := c.loadContact(ctx, userId, id) // ← your database code
	if err != nil {
		return nil, err // errors are not cached
	}

	// ── part 4: store in the cache ──
	if body, err := json.Marshal(response); err == nil {
		if err := c.Redis.Set(ctx, key, body, withJitter(contactCacheTTL)).Err(); err != nil {
			c.Log.WithError(err).Warn("failed to save cache") // don't return the error
		}
	}

	return response, nil
}

// Deleting the cache when data changes (part 6). Delete works exactly the same.
func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← your update + commit code
		return err
	}

	// ── part 6: delete the cache after commit ──
	if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // the TTL will fix it later
	}

	return nil
}
```

## Checking with redis-cli

```bash
redis-cli GET golang-redis-cache:categories:v1      # what's cached
redis-cli TTL golang-redis-cache:categories:v1      # time left (seconds); -2 = doesn't exist
redis-cli DEL golang-redis-cache:categories:v1      # delete by hand, start empty
redis-cli --scan --pattern 'golang-redis-cache:*'   # the app's keys (safe, doesn't block)
```

## Checklist

| Check | The question |
| --- | --- |
| Key name | does it contain **everything** that changes the result (user, ID, page, filters)? |
| Key version | did you change `v1` → `v2` when the data's shape changed? |
| TTL | how stale may this data be? |
| Redis errors | only a warning, no `return err` because of Redis? |
| Database errors | kept out of the cache? |
| Deleting the cache | happens in **every** place that changes the data, and **after** the commit? |
