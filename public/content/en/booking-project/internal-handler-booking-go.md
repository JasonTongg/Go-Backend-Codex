**What it is for:** the routes to book seats, see which seats are taken, see your own bookings, and cancel. The important decisions (is the seat still free? is this booking yours?) are made by the service and the database; the handler only translates HTTP.

| Route | Middleware | Service | Success |
|---|---|---|---|
| `POST /events/:id/bookings` | `auth`, `limit` | `Book` | 201 |
| `GET /events/:id/seats` | (open) | `TakenSeats` | 200 `{"event_id":...,"taken":[...]}` |
| `GET /bookings` | `auth` | `ListMine` | 200 |
| `GET /bookings/:id` | `auth` | `Get` | 200 |
| `POST /bookings/:id/cancel` | `auth` | `Cancel` | 200 |

- `Register` receives the middleware from the router (`auth` = `RequireLogin`, `limit` = `RateLimitPerUser`), so the handler doesn't need to know how they are built. The order `auth, limit` matters: the rate limit needs the user id.
- `GET /events/:id/seats` is open on purpose: anyone may see the free seats before deciding to buy.
- `middleware.UserID(c)` is passed to every service. `Book` records it as the owner, while `Get` and `Cancel` answer someone else's booking with `404` (not 403), so others can't tell that booking number exists.
- `BookingInput` holds `seats`: 1 to 10 seat numbers, no duplicates (`unique`), all greater than 0. Bad input is rejected before it touches the database.
- Every error is passed on with `c.Error(err)`, and `ErrorHandler` answers it: `sold_out`, `seat_taken`, `invalid_seat`, `invalid_transition`, or `not_found`.

Real result in step 21, ani booked seats 5 and 6 (booking 17):

| Request | Status | Response |
|---|---|---|
| `GET /bookings` with ani's token | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` with budi's token | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` with budi's token | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` with ani's token | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

For budi, ani's booking seems not to exist, and the booking stays intact.

**In the slides:** created in step 5 (`POST /events/:id/bookings`), `GET /events/:id/seats` in step 10, `GET /bookings/:id` in step 12, `POST /bookings/:id/cancel` in step 18, login required in step 20, `GET /bookings` and the user id for the owner check in step 21, the rate limit in step 23, then `c.Error` in step 24 ([Ticket Booking API: From Zero](#booking--slides)).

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

// Register: booking, viewing, and canceling bookings require login (auth middleware).
// Booking is also limited per user (limit middleware).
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

// listMine: bookings owned by the logged-in user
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

// seats: seats already booked, so the client can pick ones still free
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
