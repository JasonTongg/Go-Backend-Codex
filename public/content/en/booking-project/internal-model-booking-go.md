**What it is for:** the shape of a booking and its seats, the input rules for booking, and the rules for moving a booking from one status to another (**state machine**).

| Struct | Used for |
|---|---|
| `Booking` | a row of the `bookings` table, and what is sent to the client |
| `Seat` | a row of the `seats` table (one booked seat); only used in the repository, has no `json` tags |
| `BookingInput` | the body of `POST /events/:id/bookings`, for example `{"seats":[30,31]}` |

- `Seats []int` with `gorm:"-"`: sent in the JSON, but GORM doesn't look for a `seats` column in the `bookings` table. The seat numbers are stored in the `seats` table.
- `UserID` and `ExpiresAt` are pointers, because old bookings may be `NULL` in the database (`null` in JSON).
- `Quantity` isn't sent by the client: the repository fills it with the number of seats.

The rules in the `binding` tag of `BookingInput`, read from left to right:

| Rule | Meaning |
|---|---|
| `required,min=1,max=10` | must be there, 1 to 10 seats |
| `unique` | no repeated numbers, for example `[5,5]` |
| `dive,gt=0` | `dive` = check every item of the slice; each number must be more than 0 |

`bookingFlow` has only one row: from `pending` a booking may go to `paid`, `expired`, or `cancelled`. Other statuses aren't in the map, so `bookingFlow[from]` is empty and `CanMove` is always `false`. That makes `paid`, `expired`, and `cancelled` final statuses without writing them out one by one.

| Error | HTTP answer | When |
|---|---|---|
| `ErrSoldOut` | 409 `sold_out` | fewer tickets left than seats asked for |
| `ErrSeatTaken` | 409 `seat_taken` | one of the seats is already booked (UNIQUE in the `seats` table) |
| `ErrInvalidSeat` | 400 `invalid_seat` | a seat number is larger than `quota` |
| `ErrInvalidTransition` | 409 `invalid_transition` | a move not in `bookingFlow`, for example cancelling a `paid` booking |

```anim
{
  "title": "The booking state machine in bookingFlow",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "seats held"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"},
    {"id": "cancelled", "label": "cancelled", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "id": "toPaid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "id": "toExpired", "label": "worker"},
    {"from": "pending", "to": "cancelled", "id": "toCancelled", "label": "buyer cancels"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "The service always creates a new booking with `StatusPending`, and its seats are held until `ExpiresAt`."},
    {"nodes": ["pending", "paid"], "edges": ["toPaid"], "text": "When a `succeeded` webhook arrives, `CanMove(pending, paid)` is true, so the booking becomes `paid`."},
    {"nodes": ["pending", "expired"], "edges": ["toExpired"], "text": "Once `ExpiresAt` has passed, the worker changes it to `expired` and releases its seats."},
    {"nodes": ["pending", "cancelled"], "edges": ["toCancelled"], "text": "While it is still `pending`, its owner may cancel it, and its seats are released too."},
    {"nodes": ["paid", "expired", "cancelled"], "text": "These three statuses aren't in `bookingFlow`, so `CanMove` is always false: cancelling a `paid` booking gets `ErrInvalidTransition`."},
    {"nodes": ["expired"], "text": "Money that arrives after a booking is `expired` doesn't make it `paid`: the payment is marked `refund_needed`."}
  ]
}
```

Real result: `{"seats":[5,5]}` gets `400` with `"fields":{"seats":"unique"}`, and `{"seats":[]}` gets `"fields":{"seats":"min=1"}` (step 11). Cancelling booking 12 a second time gets `409` `{"error":{"code":"invalid_transition",...}}` (step 22). `CanMove` is covered by a table test in [model/booking_test.go](#booking-project--internal-model-booking-test-go).

**In the slides:** created in step 5 (`Booking` with `Quantity`, `ErrSoldOut`), `Seat`, `Seats`, `ErrSeatTaken`, and `ErrInvalidSeat` in step 10, `BookingInput` with several seats in step 11, `Status` and `ExpiresAt` in step 12, `StatusExpired` in step 13, `bookingFlow` and `CanMove` in step 21, `StatusCancelled` and `ErrInvalidTransition` in step 22, `UserID` in step 25 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package model

import (
	"errors"
	"slices"
	"time"
)

// Booking status
const (
	StatusPending   = "pending" // seats held, waiting for payment until ExpiresAt
	StatusPaid      = "paid"
	StatusExpired   = "expired"   // not paid in time; its seats have been released
	StatusCancelled = "cancelled" // canceled by the buyer; its seats have been released
)

// bookingFlow: which statuses a booking may move to from each status (state machine).
// paid, expired, and cancelled are final statuses: they cannot move anywhere.
var bookingFlow = map[string][]string{
	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
}

// CanMove: may a booking move from status from to status to?
func CanMove(from, to string) bool {
	return slices.Contains(bookingFlow[from], to)
}

// Booking: one ticket booking for one event
type Booking struct {
	ID        int64      `json:"id"`
	EventID   int64      `json:"event_id"`
	UserID    *int64     `json:"user_id"`        // booking owner; nil for old bookings
	Quantity  int        `json:"quantity"`       // number of tickets in this booking
	Seats     []int      `json:"seats" gorm:"-"` // seat numbers; stored in the seats table, not in bookings
	Status    string     `json:"status"`
	ExpiresAt *time.Time `json:"expires_at"` // payment deadline; nil for old bookings
	CreatedAt time.Time  `json:"created_at"`
}

// Seat: one booked seat
type Seat struct {
	ID        int64
	EventID   int64
	SeatNo    int
	BookingID int64
}

// BookingInput: what the client sends when booking
type BookingInput struct {
	// 1 to 10 seats, no duplicate numbers, every number > 0
	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
}

var (
	ErrSoldOut     = errors.New("not enough tickets left")
	ErrSeatTaken   = errors.New("seat is already taken")
	ErrInvalidSeat = errors.New("seat does not exist")
	// ErrInvalidTransition: a status change that is not in bookingFlow, e.g. paid -> cancelled
	ErrInvalidTransition = errors.New("status change not allowed")
)
```
