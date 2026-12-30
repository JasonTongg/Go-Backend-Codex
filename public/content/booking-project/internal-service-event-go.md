**Kegunaan:** aturan bisnis event: daftar event, detail satu event (lewat cache Redis), membuat event, dan mengedit event. Service tidak tahu apa-apa soal HTTP atau Gin; ia hanya memanggil `EventRepository` dan `EventCache`.

| Method | Route | Yang dilakukan |
|---|---|---|
| `List` | `GET /events` | langsung ke repository, tanpa cache |
| `Get` | `GET /events/:id` | cache-aside: Redis dulu, kalau MISS baca database lalu simpan ke Redis |
| `Create` | `POST /events` (admin) | rapikan nama dengan `strings.TrimSpace`, lalu simpan |
| `Update` | `PUT /events/:id` (admin) | simpan dengan pemeriksaan `version`, lalu buang cache |

- `Get` mengembalikan nilai kedua, `hit`: `true` kalau data datang dari Redis. Handler memakainya untuk header `X-Cache: HIT` atau `MISS`, supaya dari luar kelihatan dari mana jawabannya.
- Event yang tidak ada tidak disimpan ke cache: errornya (`model.ErrNotFound`) langsung dikembalikan. Karena itu `Create` tidak perlu menghapus apa pun.
- `Update` meneruskan `Version` dari client ke repository. Kalau admin lain sudah menyimpan lebih dulu, repository menjawab `model.ErrConflict` (409 `version_conflict`), dan cache **tidak** dihapus karena tidak ada yang berubah.
- Cache dihapus **setelah** database berhasil diubah. Kalau dibalik, request lain bisa membaca data lama dari database dan menyimpannya lagi ke Redis sebelum perubahan selesai.
- Admin atau bukan, itu diperiksa middleware `RequireAdmin` yang dipasang di route admin, bukan di service.

Hasil asli di slide langkah 29 (`curl -s -D - localhost:8080/events/1`):

| Urutan | `X-Cache` | `sold` |
| --- | --- | --- |
| `GET /events/1` | MISS | 12 |
| `GET /events/1` | HIT | 12 |
| ani memesan kursi 7 (201) | | |
| `GET /events/1` | MISS | 13 |
| `GET /events/1` | HIT | 13 |

Setelah booking, `BookingService` memanggil `cache.Forget`, jadi request berikutnya MISS dan membaca `sold` yang baru. Lihat juga [service/cache.go](#booking-project--internal-service-cache-go) dan [Cache-Aside di Go](#caching--cache-aside).

**Di slide:** dibuat di langkah 2 (semua method langsung ke repository), `Update` dengan `EventUpdate` dan `version` di langkah 8, lalu cache Redis di `Get` di langkah 28, dan `Forget` di `Update` di langkah 29 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package service

import (
	"context"
	"strings"

	"booking/internal/model"
	"booking/internal/repository"
)

// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo  repository.EventRepository
	cache *EventCache
}

func NewEventService(repo repository.EventRepository, cache *EventCache) *EventService {
	return &EventService{repo: repo, cache: cache}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

// Get: cek Redis dulu (hit = true), kalau tidak ada baru ke database lalu disimpan ke Redis
func (s *EventService) Get(ctx context.Context, id int64) (e model.Event, hit bool, err error) {
	if cached, ok := s.cache.Get(ctx, id); ok {
		return cached, true, nil
	}
	e, err = s.repo.Get(ctx, id)
	if err != nil {
		return e, false, err
	}
	s.cache.Set(ctx, e)
	return e, false, nil
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
	if err := s.repo.Update(ctx, &e); err != nil {
		return e, err
	}
	s.cache.Forget(ctx, id) // isi event berubah: salinan lama dibuang
	return e, nil
}
```
