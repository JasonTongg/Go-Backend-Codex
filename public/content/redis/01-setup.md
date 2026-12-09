Catatan ini merangkum semua materi Redis dengan Go dari `main_test.go`: setup, 7 tipe data, pipeline, transaction, stream, dan pub/sub. Setiap bagian berisi: kegunaan, syntax dari kode yang sudah dipraktikkan, dan catatan penting.

Library yang dipakai: `github.com/redis/go-redis/v9` dan `github.com/stretchr/testify/assert`.

## 1. Setup dan pola dasar

Buat satu `client` dan satu `ctx`, lalu pakai keduanya di semua perintah.

```go
import (
	"context"
	"github.com/redis/go-redis/v9"
)

var client = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
	DB:   0,
})

var ctx = context.Background()

// cek koneksi
result, err := client.Ping(ctx).Result() // result = "PONG"

// .Val(): ambil nilainya saja, error diabaikan
pong := client.Ping(ctx).Val() // "PONG"

// .Err(): ambil error saja, hasil Set tidak dipakai
err = client.Set(ctx, "name", "Eko", 0).Err()
```

Setiap perintah mengembalikan objek `Cmd`. Ada 3 cara mengambil hasilnya:

| Method | Hasil | Kapan dipakai |
| --- | --- | --- |
| `.Result()` | nilai + error | kode sungguhan, error perlu dicek |
| `.Val()` | nilai saja | test atau contoh singkat |
| `.Err()` | error saja | perintah yang hasilnya tidak dipakai (Set, Del) |

Cara menjalankan satu test:

```bash
go test -run TestString -v
```

**Hati-hati:** `TestConnection` memanggil `client.Close()`. Kalau semua test dijalankan sekaligus, test sesudahnya gagal dengan `redis: client is closed`.
