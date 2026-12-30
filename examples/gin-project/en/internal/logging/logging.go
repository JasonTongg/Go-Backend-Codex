package logging

import (
	"context"
	"log/slog"
)

type ctxKey struct{}

// With stores the logger in the context. Any code that receives this ctx can use it.
func With(ctx context.Context, l *slog.Logger) context.Context {
	return context.WithValue(ctx, ctxKey{}, l)
}

// From takes the logger out of the context. If there is none, it uses the default logger (slog.Default).
func From(ctx context.Context) *slog.Logger {
	if l, ok := ctx.Value(ctxKey{}).(*slog.Logger); ok {
		return l
	}
	return slog.Default()
}
