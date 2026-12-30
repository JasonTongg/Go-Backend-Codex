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
var files embed.FS // every .sql file in this folder is built into the program

// Up runs the migrations that have not run yet, from the lowest number.
// goose records the ones that ran in the goose_db_version table.
func Up(ctx context.Context, db *sql.DB) error {
	// a lock in PostgreSQL: if two servers start at once, only one migrates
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
		log.Printf("migrate: %s", r) // e.g.: OK up 00001_create_products.sql (5.1ms)
	}
	return err
}
