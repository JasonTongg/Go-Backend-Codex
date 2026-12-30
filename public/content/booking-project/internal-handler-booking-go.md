**Kegunaan:** route untuk memesan kursi, melihat kursi yang sudah terisi, melihat booking sendiri, dan membatalkan. Keputusan yang penting (kursinya masih kosong? booking ini milikmu?) diambil service dan database; handler hanya menerjemahkan HTTP.

| Route | Middleware | Service | Sukses |
|---|---|---|---|
| `POST /events/:id/bookings` | `auth`, `limit` | `Book` | 201 |
| `GET /events/:id/seats` | (terbuka) | `TakenSeats` | 200 `{"event_id":...,"taken":[...]}` |
| `GET /bookings` | `auth` | `ListMine` | 200 |
| `GET /bookings/:id` | `auth` | `Get` | 200 |
| `POST /bookings/:id/cancel` | `auth` | `Cancel` | 200 |

- `Register` menerima middleware dari router (`auth` = `RequireLogin`, `limit` = `RateLimitPerUser`), jadi handler tidak perlu tahu cara membuatnya. Urutan `auth, limit` penting: rate limit butuh id user.
- `GET /events/:id/seats` sengaja tanpa login: siapa saja boleh melihat kursi kosong sebelum memutuskan membeli.
- `middleware.UserID(c)` diteruskan ke setiap service. `Book` mencatatnya sebagai pemilik, sedangkan `Get` dan `Cancel` menjawab booking milik orang lain dengan `404` (bukan 403), supaya orang lain tidak tahu nomor booking itu ada.
- `BookingInput` berisi `seats`: 1 sampai 10 nomor kursi, tidak boleh dobel (`unique`), semuanya lebih dari 0. Input yang salah ditolak sebelum menyentuh database.
- Setiap error diteruskan dengan `c.Error(err)`, lalu `ErrorHandler` yang menjawab: `sold_out`, `seat_taken`, `invalid_seat`, `invalid_transition`, atau `not_found`.

Hasil asli di langkah 27, ani memesan kursi 5 dan 6 (booking 17):

| Request | Status | Response |
|---|---|---|
| `GET /bookings` token ani | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` token budi | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` token budi | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` token ani | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

Untuk budi, booking ani seolah-olah tidak ada, dan booking itu tetap utuh.

**Di slide:** dibuat di langkah 5 (`POST /events/:id/bookings`), `GET /events/:id/seats` di langkah 10, `GET /bookings/:id` di langkah 12, `POST /bookings/:id/cancel` di langkah 22, wajib login di langkah 25, `GET /bookings` dan id user untuk cek pemilik di langkah 26, rate limit di langkah 30, lalu `c.Error` di langkah 32 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package handler

import (
	"net/http"

	"github.com/gin-gonic/gin"

	"booking/internal/middleware"
	"booking/internal/model"
	"booking/internal/service"
)

type BookingHandler struct {
	svc *service.BookingService
}

func NewBookingHandler(svc *service.BookingService) *BookingHandler {
	return &BookingHandler{svc: svc}
}

// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth).
// Memesan juga dibatasi per user (middleware limit).
func (h *BookingHandler) Register(r *gin.Engine, auth, limit gin.HandlerFunc) {
	r.POST("/events/:id/bookings", auth, limit, h.book)
	r.GET("/events/:id/seats", h.seats)
	r.GET("/bookings", auth, h.listMine)
	r.GET("/bookings/:id", auth, h.get)
	r.POST("/bookings/:id/cancel", auth, h.cancel)
}

func (h *BookingHandler) book(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	var in model.BookingInput
	if err := c.ShouldBindJSON(&in); err != nil {
		badInput(c, err)
		return
	}
	b, err := h.svc.Book(c.Request.Context(), middleware.UserID(c), eventID, in)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, b)
}

func (h *BookingHandler) get(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	b, err := h.svc.Get(c.Request.Context(), middleware.UserID(c), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, b)
}

// listMine: booking milik user yang login
func (h *BookingHandler) listMine(c *gin.Context) {
	list, err := h.svc.ListMine(c.Request.Context(), middleware.UserID(c))
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, list)
}

func (h *BookingHandler) cancel(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	b, err := h.svc.Cancel(c.Request.Context(), middleware.UserID(c), id)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, b)
}

// seats: kursi yang sudah dipesan, supaya client bisa memilih yang masih kosong
func (h *BookingHandler) seats(c *gin.Context) {
	eventID, ok := parseID(c)
	if !ok {
		return
	}
	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
}
```
