package worker

import (
	"context"
	"log/slog"
	"time"

	"booking/internal/config"
	"booking/internal/repository"
	"booking/internal/service"
)

// Expirer: a background worker that releases the seats of unpaid bookings
type Expirer struct {
	bookings repository.BookingRepository
	cache    *service.EventCache
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cache *service.EventCache, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, cache: cache, every: cfg.ExpireEvery}
}

// Run works every x.every, until ctx is canceled (when the server stops)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server stopping: leave the loop
			slog.Info("expirer stopped")
			return
		case <-ticker.C: // time to work
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				slog.Error("expire failed", "error", err)
				continue
			}
			if len(released) > 0 {
				slog.Info("expired bookings released", "count", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // this event's sold changed
				}
			}
		}
	}
}
