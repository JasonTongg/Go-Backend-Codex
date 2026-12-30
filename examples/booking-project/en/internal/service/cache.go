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
