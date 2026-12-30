**Kegunaan:** salinan detail event di Redis, supaya calon pembeli yang terus membuka `GET /events/:id` saat penjualan dibuka tidak semuanya mengantre di PostgreSQL, yang juga sedang sibuk melayani booking. `EventCache` dipakai `EventService` (baca dan simpan) serta `BookingService` dan worker `Expirer` (hapus).

| Method | Yang dilakukan |
|---|---|
| `Get` | ambil salinan event; `ok = false` artinya MISS |
| `Set` | simpan event sebagai JSON selama `cache.event_ttl` |
| `Forget` | hapus salinan satu atau beberapa event dalam satu `DEL` |

- Pola **cache-aside**: yang mengatur alurnya (cek cache, kalau MISS baca database, lalu simpan) adalah `EventService.Get`. File ini hanya bicara dengan Redis.
- Key: `booking:event:v1:<id>`. Awalan nama app supaya tidak bentrok dengan app lain di Redis yang sama. `v1` adalah versi bentuk data: kalau struct `Event` berubah, ganti ke `v2`, dan salinan lama otomatis tidak terbaca lagi.
- TTL dibuat **pendek** (`cache.event_ttl`, 5 detik), karena `sold` berubah setiap kali ada booking. Selain itu `Forget` dipanggil setiap kali `sold` atau isi event berubah: booking dibuat, dibatalkan, dilepas worker, atau event diedit admin.
- Cache hanya untuk **menampilkan**. Keputusan "masih ada kursi?" tetap diambil database di dalam `UPDATE` bersyarat, jadi salinan yang basi tidak akan pernah membuat tiket terjual melebihi kuota.
- Redis bermasalah tidak membuat request gagal: `Get` menganggapnya MISS, `Set` dan `Forget` hanya mencatat lewat `logging.From(ctx)` (jadi baris log ikut membawa `request_id`). `redis.Nil` artinya key memang belum ada, itu normal dan tidak dicatat.
- Isi cache yang tidak bisa dibaca sebagai JSON juga dianggap MISS (`json.Unmarshal(...) == nil`), jadi data dibaca ulang dari database.

Hasil asli di slide langkah 29: setelah request pertama, `redis-cli GET booking:event:v1:1` berisi `{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":12,"version":1}`, dan `TTL`-nya `5`. Setelah ani memesan, `EXISTS booking:event:v1:1` menjawab `0`: key-nya sudah dihapus `Forget`. Hitungan baca tabel `events` di PostgreSQL:

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 894 |
| setelah 200 kali `GET /events/1` | 895 |

Sebelum ada cache (langkah 27), 200 request yang sama membaca database 200 kali. Lihat [Cache-Aside di Go](#caching--cache-aside), [Desain Key & TTL](#caching--key-ttl), dan [Invalidasi](#caching--invalidasi).

**Di slide:** dibuat di langkah 28, lalu log memakai `logging.From(ctx)` (bukan `log.Printf`) di langkah 31 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
```
