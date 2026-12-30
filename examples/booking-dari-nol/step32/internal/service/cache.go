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

// EventCache: salinan detail event di Redis (pola cache-aside).
// Umurnya pendek, dan dihapus setiap kali jumlah tiket terjual berubah.
type EventCache struct {
	rdb *redis.Client
	cfg config.CacheConfig
}

func NewEventCache(rdb *redis.Client, cfg config.CacheConfig) *EventCache {
	return &EventCache{rdb: rdb, cfg: cfg}
}

// key: awalan nama app + versi bentuk data, contoh "booking:event:v1:7"
func eventKey(id int64) string {
	return fmt.Sprintf("booking:event:v1:%d", id)
}

// Get: ok = false kalau tidak ada di cache (MISS). Redis bermasalah juga dianggap MISS.
func (c *EventCache) Get(ctx context.Context, id int64) (model.Event, bool) {
	var e model.Event
	data, err := c.rdb.Get(ctx, eventKey(id)).Bytes()
	if err != nil {
		if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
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
		logging.From(ctx).Warn("cache set failed", "event_id", e.ID, "error", err) // cache gagal tidak membuat request gagal
	}
}

// Forget menghapus salinan event; dipanggil setiap kali sold atau isi event berubah
func (c *EventCache) Forget(ctx context.Context, ids ...int64) {
	keys := make([]string, len(ids))
	for i, id := range ids {
		keys[i] = eventKey(id)
	}
	if err := c.rdb.Del(ctx, keys...).Err(); err != nil {
		logging.From(ctx).Warn("cache forget failed", "event_ids", ids, "error", err)
	}
}
