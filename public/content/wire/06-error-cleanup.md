Provider di aplikasi sungguhan tidak selalu semulus contoh `NewMessage`. Ada dua hal yang sering terjadi:

1. **Provider bisa gagal.** Contoh: koneksi database ditolak karena password salah.
2. **Provider membuka sesuatu yang harus ditutup lagi.** Contoh: koneksi database, koneksi Redis, file. Kalau tidak ditutup saat aplikasi berhenti, resource-nya "bocor".

Wire bisa menangani keduanya, asal provider memakai bentuk return yang tepat.

## Provider yang mengembalikan error

Provider yang bisa gagal cukup mengembalikan `error` sebagai return kedua, seperti fungsi Go biasa:

```go
func NewDB(cfg DatabaseConfig) (*sql.DB, error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, err
	}
	if err := db.Ping(); err != nil {
		return nil, fmt.Errorf("ping database: %w", err)
	}
	return db, nil
}
```

**Aturan penting:** kalau ada **satu saja** provider yang mengembalikan error, **injector juga harus mengembalikan error**. Logikanya: kalau ada bahan yang bisa gagal dibuat, maka barang jadinya juga bisa gagal dibuat.

```go
func InitializeServer(cfg *Config) (*http.Server, error) {
	wire.Build(NewDB, NewUserRepository, NewUserService, NewServer)
	return nil, nil
}
```

Wire otomatis menulis pengecekan `if err != nil` setelah setiap provider yang bisa gagal:

```go
func InitializeServer(cfg *Config) (*http.Server, error) {
	db, err := NewDB(cfg.Database)
	if err != nil {
		return nil, err
	}
	userRepository := NewUserRepository(db)
	// ...
	return server, nil
}
```

Kalau injector lupa diberi return `error`, Wire menolak:

```text
inject InitializeServer: provider for *sql.DB returns error but injection not allowed to fail
```

Artinya: "provider `*sql.DB` bisa gagal, tapi injector-nya tidak boleh gagal". Solusinya, tambahkan `error` di return injector.

**Bagaimana dengan `panic`?** Kalau provider memakai `panic` saat gagal (misalnya lewat helper `PanicIfError(err)`), injector memang tidak perlu return error. Tapi aplikasi akan crash dengan pesan yang berantakan. Untuk kode baru, lebih baik kembalikan error.

## Cleanup function

**Cleanup function** adalah fungsi "beres-beres" yang menutup resource. Provider yang membuka resource bisa mengembalikan fungsi ini sebagai return tambahan. Analoginya seperti meminjam barang lalu diberi catatan cara mengembalikannya.

```go
func NewDB(cfg DatabaseConfig) (*sql.DB, func(), error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() {
		if err := db.Close(); err != nil {
			log.Println("tutup db:", err)
		}
	}
	return db, cleanup, nil
}

func NewRedis(cfg RedisConfig) (*redis.Client, func()) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr})
	return rdb, func() { _ = rdb.Close() }
}
```

- `NewDB` mengembalikan tiga hal: koneksi, fungsi untuk menutupnya, dan error.
- `NewRedis` tidak bisa gagal, jadi hanya mengembalikan koneksi dan fungsi penutupnya.

Injector juga mengembalikan `func()`. Fungsi ini adalah gabungan semua cleanup dari semua provider:

```go
func InitializeApp(cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

Di `main`, panggil cleanup itu dengan `defer`, supaya jalan otomatis saat `main` selesai:

```go
func main() {
	app, cleanup, err := InitializeApp(cfg)
	if err != nil {
		log.Fatal(err)
	}
	defer cleanup() // menutup Redis dan DB

	app.Run()
}
```

Aturan cleanup:

- **Bentuknya harus `func()`**: tanpa parameter dan tanpa return.
- **Urutannya terbalik dari pembuatan.** Yang dibuat terakhir ditutup duluan. Wire menjamin cleanup sebuah provider jalan **sebelum** cleanup dependency-nya. Contoh: repository dibuat setelah DB, jadi repository dibereskan dulu, baru DB ditutup. Masuk akal, karena repository masih memakai DB.
- **Kalau ada provider yang gagal di tengah jalan**, Wire otomatis memanggil cleanup semua provider yang **sudah** berhasil, lalu mengembalikan error. Jadi tidak ada resource yang bocor.
- **Kalau ada satu provider dengan cleanup, injector wajib mengembalikan `func()`.** Kalau tidak, Wire menolak dengan error `provider for *sql.DB returns cleanup but injection does not return cleanup function`.

Potongan kode yang dihasilkan Wire. Perhatikan blok `if err != nil` setelah `NewApp`: kalau `NewApp` gagal, Redis (`cleanup2`) dan DB (`cleanup`) ditutup dulu sebelum error dikembalikan:

```go
func InitializeApp(cfg *Config) (*App, func(), error) {
	db, cleanup, err := NewDB(cfg.Database)
	if err != nil {
		return nil, nil, err
	}
	client, cleanup2 := NewRedis(cfg.Redis)
	userRepository := NewUserRepository(db)
	app, err := NewApp(userRepository, client)
	if err != nil {
		cleanup2()
		cleanup()
		return nil, nil, err
	}
	return app, func() {
		cleanup2()
		cleanup()
	}, nil
}
```

## Bentuk injector yang diizinkan

Pilih bentuk return injector sesuai provider yang dipakainya:

| Return injector | Kapan |
| --- | --- |
| `T` | semua provider tidak bisa gagal dan tidak punya cleanup |
| `(T, error)` | ada provider yang mengembalikan error |
| `(T, func())` | ada provider dengan cleanup, tidak ada yang bisa gagal |
| `(T, func(), error)` | ada error dan cleanup |

Contoh tiap bentuk (bentuk `(T, error)` sudah ada di `InitializeServer` di atas):

```go
// T: provider tidak bisa gagal dan tidak punya cleanup
func InitializeEvent() Event {
	wire.Build(NewMessage, NewGreeter, NewEvent)
	return Event{}
}

// (T, func()): NewRedis punya cleanup dan tidak bisa gagal
func InitializeRedis(cfg RedisConfig) (*redis.Client, func()) {
	wire.Build(NewRedis)
	return nil, nil
}

// (T, func(), error): NewDB bisa gagal, NewDB dan NewRedis punya cleanup
func InitializeApp(cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

## Shutdown yang rapi untuk server HTTP

**Graceful shutdown** artinya mematikan server dengan sopan: berhenti menerima request baru, menunggu request yang sedang diproses selesai, baru mati. Cleanup dari Wire cocok dipadukan dengan ini:

```go
func main() {
	srv, cleanup, err := InitializeServer(cfg)
	if err != nil {
		log.Fatal(err)
	}
	defer cleanup()

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	<-ctx.Done()

	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	_ = srv.Shutdown(shutdownCtx) // tunggu request berjalan selesai, lalu cleanup menutup DB
}
```

Alurnya:

```text
server jalan → user menekan Ctrl+C (atau Kubernetes mengirim SIGTERM)
→ srv.Shutdown: tunggu request yang sedang jalan selesai (maksimal 10 detik)
→ main selesai → defer cleanup() menutup Redis dan DB
```

Urutan ini penting: DB baru ditutup **setelah** semua request selesai, jadi tidak ada request yang tiba-tiba gagal karena koneksinya hilang.

## Context sebagai parameter

`context.Context` bisa dikirim sebagai parameter injector. Provider yang butuh context (misalnya untuk ping database dengan batas waktu) akan menerimanya, sama seperti parameter injector lain:

```go
func NewDB(ctx context.Context, cfg DatabaseConfig) (*sql.DB, func(), error) {
	// ... db.PingContext(ctx)
}

func InitializeApp(ctx context.Context, cfg *Config) (*App, func(), error) {
	wire.Build(NewDB, NewApp)
	return nil, nil, nil
}
```
