**Kegunaan:** menitipkan logger lewat `context.Context`, supaya kode di mana pun (service, middleware) bisa menulis log yang otomatis membawa `request_id` dari request yang sedang dilayani.

| Fungsi | Tugas |
|---|---|
| `With(ctx, l)` | menyimpan logger `l` di dalam context. Dipanggil middleware `Logger` dengan logger yang sudah berisi `request_id` |
| `From(ctx)` | mengambil logger dari context. Kalau tidak ada (misalnya di test atau saat start), pakai `slog.Default()` |

- `ctxKey struct{}` adalah tipe kunci milik package ini sendiri, jadi tidak mungkin bentrok dengan kunci package lain di context yang sama.
- Contoh pemakaian: `logging.From(ctx).Warn("cache get failed", ...)` di `service/product.go`. Service tidak tahu apa-apa soal HTTP, tapi barisnya tetap membawa `request_id`.

Hasil asli saat Redis mati: `level=WARN msg="cache get failed" request_id=0aab733d85afdc01 key=toko:product:v1:3 error="dial tcp ...: connect: connection refused"`, dengan `request_id` yang sama seperti baris `msg=request` milik request itu. Jadi semua log satu request bisa dicari dengan satu ID.

**Di slide:** dibuat di langkah 23 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
