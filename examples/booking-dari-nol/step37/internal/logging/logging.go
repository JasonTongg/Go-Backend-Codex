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
