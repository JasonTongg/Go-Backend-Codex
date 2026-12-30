**What it is for:** runs all the `.sql` migration files in this folder when the server starts. `NewDB` in [platform/platform.go](#booking-project--internal-platform-platform-go) calls `Up`, so the tables are right before the first request arrives. The test in [repository/booking_test.go](#booking-project--internal-repository-booking-test-go) also calls `Up` for the test database.

| Part | Job |
|---|---|
| `//go:embed *.sql` | puts every `.sql` file inside the program at build time, so the server doesn't need the migration folder when it runs |
| `lock.NewPostgresSessionLocker` | a lock in PostgreSQL: if two servers start at once, only one runs the migrations, the other waits |
| `goose.NewProvider` | sets up goose for PostgreSQL, with the files from `files` |
| `p.Up(ctx)` | runs the files that haven't run yet, from the lowest number up. Those already recorded in `goose_db_version` are skipped |

- Every file that just ran is printed to the log. On a restart with no new file, there's no `migrate:` line at all.
- If one file fails, `Up` returns an error and the server doesn't start.
- `log.Printf` here is also written through `slog` (since step 31), because `NewLogger` sets `slog.SetDefault` before `NewDB` runs.
- This file never changed again after step 3. Every later table change is just a new `.sql` file with a higher number.

Real result at the first start in step 3: `migrate: OK    up 00001_create_events.sql (13.09ms)`. A failure in step 9: `migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" ...`, and the server didn't start. In step 36, the empty test database ran all thirteen files in order, up to `migrate: OK    up 00013_add_user_role.sql (2.94ms)`.

**In the slides:** created in step 3, and since then only the `.sql` files next to it have grown ([Ticket Booking API: From Zero](#booking--slides)).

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
```
