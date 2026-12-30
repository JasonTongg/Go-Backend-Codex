**Kegunaan:** menjalankan semua file migration `.sql` di folder ini saat server start. `NewDB` di [platform/platform.go](#booking-project--internal-platform-platform-go) memanggil `Up`, jadi tabel sudah benar sebelum request pertama datang. Test di [repository/booking_test.go](#booking-project--internal-repository-booking-test-go) juga memanggil `Up` untuk database test.

| Bagian | Tugas |
|---|---|
| `//go:embed *.sql` | memasukkan semua file `.sql` ke dalam program saat build, jadi server tidak butuh folder migration saat dijalankan |
| `lock.NewPostgresSessionLocker` | kunci di PostgreSQL: kalau dua server start bersamaan, hanya satu yang menjalankan migration, yang lain menunggu |
| `goose.NewProvider` | menyiapkan goose untuk PostgreSQL, dengan file dari `files` |
| `p.Up(ctx)` | menjalankan file yang belum pernah jalan, urut dari nomor terkecil. Yang sudah tercatat di `goose_db_version` dilewati |

- Setiap file yang baru saja jalan dicetak ke log. Saat restart tanpa file baru, tidak ada baris `migrate:` sama sekali.
- Kalau satu file gagal, `Up` mengembalikan error dan server tidak jalan.
- `log.Printf` di sini ikut ditulis lewat `slog` (sejak langkah 31), karena `NewLogger` memasang `slog.SetDefault` sebelum `NewDB` berjalan.
- File ini tidak pernah berubah lagi setelah langkah 3. Setiap perubahan tabel berikutnya cukup file `.sql` baru dengan nomor lebih besar.

Hasil asli saat start pertama di langkah 3: `migrate: OK    up 00001_create_events.sql (13.09ms)`. Contoh gagal di langkah 9: `migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" ...`, dan server tidak jalan. Di langkah 36, database test yang kosong menjalankan ketiga belas file berurutan, sampai `migrate: OK    up 00013_add_user_role.sql (2.94ms)`.

**Di slide:** dibuat di langkah 3, dan sejak itu hanya file `.sql` di sebelahnya yang bertambah ([API Booking Tiket: Dari Nol](#booking--slides)).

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
		log.Printf("migrate: %s", r) // contoh: OK up 00001_create_events.sql (5.1ms)
	}
	return err
}
```
