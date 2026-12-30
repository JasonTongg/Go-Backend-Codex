**Kegunaan:** menjalankan semua file migration `.sql` di folder ini saat server start. `NewDB` di `platform/platform.go` memanggil `Up`, jadi tabel sudah benar sebelum request pertama datang.

| Bagian | Tugas |
|---|---|
| `//go:embed *.sql` | memasukkan semua file `.sql` ke dalam program saat build, jadi file SQL tidak perlu dikirim terpisah |
| `lock.NewPostgresSessionLocker` | kunci di PostgreSQL: kalau dua server start bersamaan, server kedua menunggu sampai yang pertama selesai |
| `goose.NewProvider` | menyiapkan goose untuk PostgreSQL, dengan file dari `files` |
| `p.Up(ctx)` | menjalankan file yang belum pernah jalan, urut dari nomor terkecil. Yang sudah tercatat di `goose_db_version` dilewati |

- Setiap file yang baru saja jalan dicetak ke log, misalnya `migrate: OK    up 00001_create_products.sql (6.2ms)`. Saat restart tanpa file baru, tidak ada baris `migrate:` sama sekali.
- `log.Printf` di sini ikut ditulis lewat `slog`, karena `NewLogger` sudah memasang logger bawaan lebih dulu.
- Kalau satu file gagal, `Up` mengembalikan error dan server tidak jalan.

**Di slide:** dibuat di langkah 10 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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
		log.Printf("migrate: %s", r) // contoh: OK up 00001_create_products.sql (5.1ms)
	}
	return err
}
```
