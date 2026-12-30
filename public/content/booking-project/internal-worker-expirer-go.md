**Kegunaan:** pekerja di belakang layar yang setiap `booking.expire_every` (30 detik) melepas kursi dari booking `pending` yang sudah lewat `expires_at`, yaitu pembeli yang tidak membayar dalam `booking.hold_ttl` (10 menit). Tanpa worker ini kursinya tertahan selamanya, karena `expires_at` hanya data: tidak ada yang bertindak saat waktunya habis.

- `time.NewTicker(x.every)` mengirim sinyal ke `ticker.C` setiap `every`. `defer ticker.Stop()` melepas ticker saat `Run` selesai.
- `select` menunggu salah satu dari dua hal: sinyal ticker (waktunya bekerja) atau `ctx.Done()` (server berhenti, keluar dari loop). `App.Run` di [server/app.go](#booking-project--internal-server-app-go) menjalankan `Run` di goroutine lewat `wg.Go`, lalu `wg.Wait()` menunggu worker keluar, supaya worker tidak terputus di tengah transaksi.
- Error tidak menghentikan worker: dicatat, lalu `continue`, dan dicoba lagi di putaran berikutnya.
- Pekerjaan sebenarnya ada di `ExpireDue` ([repository/booking.go](#booking-project--internal-repository-booking-go)): paling banyak 100 booking per putaran, dikunci dengan `FOR UPDATE SKIP LOCKED`, dan dilepas dalam satu transaksi. Kalau API berjalan di dua server, kedua worker membagi pekerjaan dan tidak pernah melepas booking yang sama dua kali.
- Setelah booking dilepas, `sold` event-nya berubah, jadi `x.cache.Forget` menghapus salinan event itu di Redis. Tanpa ini, halaman event menampilkan `sold` yang lama sampai TTL cache (5 detik) habis.
- Log memakai `slog` langsung, bukan `logging.From`: worker tidak berjalan di dalam request, jadi tidak ada `request_id`. `platform.NewLogger` memasang logger aplikasi sebagai `slog.Default()`, jadi bentuk lognya tetap sama.

```anim
{
  "title": "Satu putaran Expirer",
  "layout": "sequence",
  "nodes": [
    {"id": "tick", "label": "`ticker.C`", "sub": "setiap 30 dtk"},
    {"id": "w", "label": "worker", "sub": "`Expirer.Run`"},
    {"id": "db", "label": "database"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "tick", "to": "w", "id": "t1", "label": "waktunya bekerja"},
    {"from": "w", "to": "db", "id": "lock", "label": "100 booking, SKIP LOCKED"},
    {"from": "w", "to": "db", "id": "rel", "label": "lepas kursi, COMMIT"},
    {"from": "db", "to": "w", "id": "back", "label": "booking yang dilepas", "dashed": true},
    {"from": "w", "to": "redis", "id": "forget", "label": "`Forget(event_id)`"},
    {"from": "w", "to": "w", "id": "stop", "label": "`ctx.Done()`: keluar"}
  ],
  "steps": [
    {"nodes": ["tick", "w"], "edges": ["t1"], "token": {"edge": "t1", "label": "tik"}, "text": "Setiap `every` (30 detik), ticker mengirim sinyal ke `ticker.C`, dan `select` memilih cabang kerja."},
    {"nodes": ["w", "db"], "edges": ["lock"], "token": {"edge": "lock", "label": "FOR UPDATE"}, "text": "`ExpireDue` mengambil paling banyak 100 booking `pending` yang lewat `expires_at` dan menguncinya. Baris yang dipegang worker server lain dilewati, bukan ditunggu."},
    {"nodes": ["w", "db"], "edges": ["rel"], "token": {"edge": "rel", "label": "tx"}, "text": "Di transaksi yang sama, setiap booking dilepas: `sold` dikurangi, kursinya dihapus, statusnya menjadi `expired`, lalu COMMIT."},
    {"nodes": ["db", "w"], "edges": ["back"], "token": {"edge": "back", "label": "released"}, "text": "`ExpireDue` mengembalikan booking yang dilepas, dan worker mencatat jumlahnya di log."},
    {"nodes": ["w", "redis"], "edges": ["forget"], "token": {"edge": "forget", "label": "DEL"}, "text": "Untuk setiap booking, `cache.Forget` menghapus salinan event-nya di Redis, karena `sold` sudah berubah."},
    {"nodes": ["w"], "edges": ["stop"], "text": "Saat server berhenti, `ctx.Done()` yang terpilih: worker menulis `expirer stopped` lalu keluar, dan `App.Run` selesai menunggu."}
  ]
}
```

Hasil asli dari slide:

- Langkah 14 (kursi ditahan 10 detik, worker setiap 2 detik): setelah ditunggu 14 detik, `GET /bookings/1` menjawab `{"id":1,"event_id":1,"quantity":2,"seats":[],"status":"expired",...}` dan `GET /events/1/seats` menjawab `{"event_id":1,"taken":[]}`.
- Langkah 15, dua server dengan 500 booking yang lewat waktu bersamaan: `A released: 355` dan `B released: 145`. 355 + 145 = 500, setiap booking dilepas tepat sekali.
- Langkah 34, Ctrl+C: server berhenti menerima request, worker keluar, baru program selesai. Ketiga baris log ditulis pada `15:53:14.160` yang sama: `msg="shutting down"`, `msg="expirer stopped"`, lalu `msg=stopped`.

Lihat [PostgreSQL: Transaction, MVCC & Locking](#postgresql--transaction-lock) dan [Dasar Golang: Goroutine & Channel](#dasar-go--goroutine-channel).

**Di slide:** dibuat di langkah 13 (ticker, `select`, berhenti lewat `ctx`), menghapus cache event lewat `cache.Forget` di langkah 29, lalu log `slog` di langkah 31; `SKIP LOCKED` dari langkah 15 ada di repository, file ini tidak berubah di langkah itu ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package worker

import (
	"context"
	"log/slog"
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
			slog.Info("expirer stopped")
			return
		case <-ticker.C: // waktunya bekerja
			released, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				slog.Error("expire failed", "error", err)
				continue
			}
			if len(released) > 0 {
				slog.Info("expired bookings released", "count", len(released))
				for _, b := range released {
					x.cache.Forget(ctx, b.EventID) // sold event ini berubah
				}
			}
		}
	}
}
```
