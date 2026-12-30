**What it is for:** the shape of an event, and the rules for client input when an admin creates or changes an event.

| Struct | Used for | Important tags |
|---|---|---|
| `Event` | a row of the `events` table, and what is sent to the client | `json`, plus `gorm:"default:1"` on `Version` |
| `EventInput` | the body of `POST /events` | `binding:"required,max=100"`, `gte=0`, `gt=0,lte=100000` |
| `EventUpdate` | the body of `PUT /events/:id` | `EventInput` + `version` with `required,gt=0` |

- `EventInput` deliberately has no `ID`, `Sold`, or `Version`: the client may not fill them in. `sold` is only changed by bookings.
- `Price` uses `gte=0`, not `required`: to the validator, the number 0 is the same as "not filled in", so `required` would reject free events.
- `gorm:"default:1"` on `Version`: without it, GORM sends `0` (the empty `int` value) when creating a new event, instead of using the table's `DEFAULT 1`.
- `EventUpdate` holds `EventInput` (**embedding**): its fields become fields of `EventUpdate`, so the JSON stays flat, plus the `version` the client last read.

| Error | HTTP answer | When |
|---|---|---|
| `ErrNotFound` | 404 `not_found` | the event (or booking, user) doesn't exist; used in every layer |
| `ErrConflict` | 409 `version_conflict` | the `version` sent is no longer the latest |
| `ErrQuotaBelowSold` | 409 `quota_below_sold` | the new `quota` is lower than `sold` (CHECK `events_sold_check`) |

Real result: `PUT` without `version` gets `400` with `"fields":{"version":"required"}` (step 8). Lowering the quota of event 18 below the tickets sold gets `{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}` (step 9).

See [Built-in Rules](#gin-validation--tag-bawaan) and [Models & Tags](#gorm--model-tag).

**In the slides:** created in step 2 (`Event`, `EventInput`, `ErrNotFound`), `Sold` added in step 5, `Version`, `EventUpdate`, and `ErrConflict` in step 8, `ErrQuotaBelowSold` in step 9 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package model

import (
	"errors"
	"time"
)

// Event: one event with a limited number of tickets (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"`                    // price of one ticket, in rupiah
	Quota    int       `json:"quota"`                    // number of tickets for sale
	Sold     int       `json:"sold"`                     // number of tickets already booked
	Version  int       `json:"version" gorm:"default:1"` // goes up by 1 every time the event changes; a new event starts at 1
}

// EventInput: the fields the client may send, with their rules
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

// EventUpdate: for PUT. Version = the event version the client last read.
type EventUpdate struct {
	EventInput
	Version int `json:"version" binding:"required,gt=0"`
}

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("changed by someone else")
	// ErrQuotaBelowSold: the new quota is less than the tickets already sold
	ErrQuotaBelowSold = errors.New("quota is below tickets sold")
)
```
