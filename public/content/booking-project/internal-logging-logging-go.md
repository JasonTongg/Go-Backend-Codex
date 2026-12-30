**Kegunaan:** menitipkan logger lewat `context.Context`, supaya kode yang tidak tahu apa-apa soal HTTP (cache di service, handler health, `ErrorHandler`) tetap menulis log yang membawa `request_id` dari request yang sedang dilayani.

| Fungsi | Tugas |
|---|---|
| `With(ctx, l)` | menyimpan logger `l` di context. Dipanggil middleware `Logger` dengan logger yang sudah berisi `request_id` |
| `From(ctx)` | mengambil logger itu kembali. Kalau tidak ada (di worker, di test, saat start), pakai `slog.Default()` |

- `ctxKey struct{}` adalah tipe kunci milik package ini saja, jadi tidak mungkin bentrok dengan kunci package lain di context yang sama.
- `From` dipakai di `service/cache.go` (Redis bermasalah), `handler/health.go`, `handler/payment.go` (webhook ditolak), `middleware/ratelimit.go`, dan `middleware/errors.go` (error 500 dan panic).
- Saat `Expirer` memanggil `cache.Forget`, context-nya bukan milik request, jadi `From` memberi `slog.Default()` dan barisnya tanpa `request_id`. Tidak error, hanya tanpa ID.

Hasil asli di langkah 35, Redis dimatikan lalu `/readyz` dipanggil:

- `time=2026-12-29T15:54:52.039+07:00 level=WARN msg="readiness: redis" request_id=PNGTAY7D4I2FJVKCEYPSNJO22F error="dial tcp 127.0.0.1:16391: connect: connection refused"`
- `time=2026-12-29T15:54:52.039+07:00 level=INFO msg=request request_id=PNGTAY7D4I2FJVKCEYPSNJO22F method=GET path=/readyz status=200 latency=422.786611ms`

Baris pertama ditulis `handler/health.go` lewat `logging.From(ctx)`, baris kedua oleh middleware `Logger`. Keduanya membawa `request_id` yang sama, jadi bisa dicari bersama. Lihat [Dasar Golang: Context](#dasar-go--context).

**Di slide:** dibuat di langkah 31 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package logging

import (
	"context"
	"log/slog"
)

type ctxKey struct{}

// With menitipkan logger ke context. Semua kode yang menerima ctx ini bisa memakainya.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From mengambil logger dari context. Kalau tidak ada, pakai logger bawaan (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
```
