**What it is for:** the event routes. The list and the details can be opened by anyone (the page buyers open most); creating and editing are for admins only.

| Route | Middleware | Service | Success |
|---|---|---|---|
| `GET /events` | (open) | `List` | 200 |
| `GET /events/:id` | (open) | `Get` | 200, `X-Cache` header |
| `POST /events` | `login`, `admin` | `Create` | 201 |
| `PUT /events/:id` | `login`, `admin` | `Update` | 200 |

- `get` adds the header `X-Cache: HIT` (from Redis) or `MISS` (from the database), from the `hit` value returned by `EventService.Get`. With this header we can see the cache working without opening the log.
- `update` reads an `EventUpdate`: the event fields plus the `version` the client last read. If another admin saved first, the service answers `ErrConflict` → `409 version_conflict`, instead of quietly overwriting someone else's change.
- `login, admin`: the order matters, because `RequireAdmin` reads the `role` that `RequireLogin` fills in.
- The input rules (`required`, `gt=0`, `lte=100000`, ...) are in the `binding` tags of the model. Failure → `badInput` → 400 `validation_failed`.

Real results from the slides:

| Step | Request | Status | Result |
|---|---|---|---|
| 8 | admin B `PUT /events/1` with the old `"version":1` | 409 | `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| 21 | `POST /events` with ani's token (not an admin) | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| 22 | `GET /events/1` | 200 | `X-Cache: MISS`, `"sold":12` |
| 22 | `GET /events/1` again | 200 | `X-Cache: HIT`, `"sold":12` |

The cache logic lives in [service/event.go](#booking-project--internal-service-event-go) and [service/cache.go](#booking-project--internal-service-cache-go). See [Cache-Aside in Go](#caching--cache-aside).

**In the slides:** created in step 2 (list, details, create, and edit events), `EventUpdate` with `version` in step 8, admin only in step 27, the `X-Cache` header in step 28, then `c.Error` in step 32 ([Ticket Booking API: From Zero](#booking--slides)).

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

// Register: anyone may read events; only admins may create and update them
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
	source := "MISS" // from the database
	if hit {
		source = "HIT" // from Redis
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
