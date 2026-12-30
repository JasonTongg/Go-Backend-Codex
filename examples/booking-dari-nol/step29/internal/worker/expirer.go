package worker

import (
	"context"
	"log"
	"time"

	"booking/internal/config"
	"booking/internal/repository"
	"booking/internal/service"
)

// Expirer: pekerja di belakang layar yang melepas kursi dari booking yang tidak dibayar
type Expirer struct {
	bookings repository.BookingRepository
	cache    *service.EventCache
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cache *service.EventCache, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, cache: cache, every: cfg.ExpireEvery}
}

// Run bekerja setiap x.every, sampai ctx dibatalkan (saat server berhenti)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server berhenti: keluar dari loop
			log.Println("expirer: stopped")
			return
		case <-ticker.C: // waktunya bekerja
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
				continue
			}
			if len(released) > 0 {
				log.Printf("expirer: released %d booking(s)", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // sold event ini berubah
				}
			}
		}
	}
}
