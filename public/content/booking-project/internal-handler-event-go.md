**Kegunaan:** route untuk event. Daftar dan detail boleh dibuka siapa saja (halaman yang paling sering dibuka calon pembeli); membuat dan mengubah hanya untuk admin.

| Route | Middleware | Service | Sukses |
|---|---|---|---|
| `GET /events` | (terbuka) | `List` | 200 |
| `GET /events/:id` | (terbuka) | `Get` | 200, header `X-Cache` |
| `POST /events` | `login`, `admin` | `Create` | 201 |
| `PUT /events/:id` | `login`, `admin` | `Update` | 200 |

- `get` menambah header `X-Cache: HIT` (dari Redis) atau `MISS` (dari database), dari nilai `hit` yang dikembalikan `EventService.Get`. Dengan header ini kita bisa melihat cache bekerja tanpa membuka log.
- `update` membaca `EventUpdate`: isi event ditambah `version` yang terakhir dibaca client. Kalau admin lain sudah menyimpan duluan, service menjawab `ErrConflict` → `409 version_conflict`, bukan diam-diam menimpa perubahan orang lain.
- `login, admin`: urutannya penting, karena `RequireAdmin` membaca `role` yang diisi `RequireLogin`.
- Aturan input (`required`, `gt=0`, `lte=100000`, ...) ada di tag `binding` di model. Gagal → `badInput` → 400 `validation_failed`.

Hasil asli dari slide:

| Langkah | Request | Status | Hasil |
|---|---|---|---|
| 8 | admin B `PUT /events/1` dengan `"version":1` yang sudah lama | 409 | `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| 21 | `POST /events` token ani (bukan admin) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| 22 | `GET /events/1` | 200 | `X-Cache: MISS`, `"sold":12` |
| 22 | `GET /events/1` lagi | 200 | `X-Cache: HIT`, `"sold":12` |

Logika cache ada di [service/event.go](#booking-project--internal-service-event-go) dan [service/cache.go](#booking-project--internal-service-cache-go). Lihat [Cache-Aside di Go](#caching--cache-aside).

**Di slide:** dibuat di langkah 2 (daftar, detail, membuat, dan mengubah event), `EventUpdate` dengan `version` di langkah 8, hanya admin di langkah 27, header `X-Cache` di langkah 28, lalu `c.Error` di langkah 32 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/model"
	"booking/internal/service"
)

type EventHandler struct {
	svc *service.EventService
}

func NewEventHandler(svc *service.EventService) *EventHandler {
	return &EventHandler{svc: svc}
}

// Register: membaca event boleh siapa saja; membuat dan mengubah hanya admin
func (h *EventHandler) Register(r *gin.Engine, login, admin gin.HandlerFunc) {
	r.GET("/events", h.list)
	r.GET("/events/:id", h.get)
	r.POST("/events", login, admin, h.create)
	r.PUT("/events/:id", login, admin, h.update)
}

func (h *EventHandler) list(c *gin.Context) {
	events, err := h.svc.List(c.Request.Context())
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, events)
}

func (h *EventHandler) get(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	e, hit, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	source := "MISS" // dari database
	if hit {
		source = "HIT" // dari Redis
	}
	c.Header("X-Cache", source)
	c.JSON(http.StatusOK, e)
}

func (h *EventHandler) create(c *gin.Context) {
	var in model.EventInput
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	e, err := h.svc.Create(c.Request.Context(), in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, e)
}

func (h *EventHandler) update(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	var in model.EventUpdate
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	e, err := h.svc.Update(c.Request.Context(), id, in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, e)
}
```
