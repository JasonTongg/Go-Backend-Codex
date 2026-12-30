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
var files embed.FS // semua file .sql di folder ini ikut masuk ke dalam program

// Up menjalankan migration yang belum pernah dijalankan, urut dari nomor terkecil.
// goose mencatat yang sudah jalan di tabel goose_db_version.
func Up(ctx context.Context, db *sql.DB) error {
	// kunci di PostgreSQL: kalau dua server start bersamaan, hanya satu yang migrate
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
		log.Printf("migrate: %s", r) // contoh: OK up 00001_create_products.sql (5.1ms)
	}
	return err
}
