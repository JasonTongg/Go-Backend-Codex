package migrations

import (
	"context"
	"database/sql"
	"embed"
	"log"

	"github.com/pressly/goose/v3"
	"github.com/pressly/goose/v3/lock"
)

//go:embed *.sql
var files embed.FS // all .sql files in this folder are embedded into the program

// Up runs the migrations that have not run yet, from the lowest number up.
// goose records the ones that have run in the goose_db_version table.
func Up(ctx context.Context, db *sql.DB) error {
	// PostgreSQL lock: if two servers start at the same time, only one migrates
	locker, err := lock.NewPostgresSessionLocker()
	if err != nil {
		return err
	}
	p, err := goose.NewProvider(goose.DialectPostgres, db, files, goose.WithSessionLocker(locker))
	if err != nil {
		return err
	}
	results, err := p.Up(ctx)
	for _, r := range results {
		log.Printf("migrate: %s", r) // example: OK up 00001_create_events.sql (5.1ms)
	}
	return err
}
