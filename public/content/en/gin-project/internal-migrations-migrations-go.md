**What it is for:** runs every `.sql` migration file in this folder when the server starts. `NewDB` in `platform/platform.go` calls `Up`, so the tables are right before the first request arrives.

| Part | Job |
|---|---|
| `//go:embed *.sql` | builds every `.sql` file into the program, so the SQL files don't have to be shipped separately |
| `lock.NewPostgresSessionLocker` | a lock in PostgreSQL: if two servers start at once, the second waits until the first is done |
| `goose.NewProvider` | sets goose up for PostgreSQL, with the files from `files` |
| `p.Up(ctx)` | runs the files that haven't run yet, from the lowest number. Those already recorded in `goose_db_version` are skipped |

- Every file that just ran is printed to the log, for example `migrate: OK    up 00001_create_products.sql (6.2ms)`. On a restart with no new file there is no `migrate:` line at all.
- The `log.Printf` here also goes through `slog`, because `NewLogger` has already set the default logger.
- If one file fails, `Up` returns an error and the server doesn't run.

**In the slides:** created in step 10 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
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
```
