Provider di aplikasi sungguhan tidak selalu semulus contoh `NewMessage`. Ada dua hal yang sering terjadi:

1. **Provider bisa gagal.** Contoh: koneksi database ditolak karena password salah.
2. **Provider membuka sesuatu yang harus ditutup lagi.** Contoh: koneksi database, koneksi Redis, file. Kalau tidak ditutup saat aplikasi berhenti, resource-nya "bocor".

Wire bisa menangani keduanya, asal provider memakai bentuk return yang tepat.

## Provider yang mengembalikan error

**Kegunaan:** provider yang bisa gagal saat aplikasi start, misalnya membuka koneksi database (password salah, host mati), membaca file config, atau memuat kunci JWT dari file.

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
func InitializeServer(dbCfg DatabaseConfig) (*http.Server, error) {
	wire.Build(NewDB, NewUserRepository, NewUserService, NewUserController, NewRouter, NewServer)
	return nil, nil
}
```

- `dbCfg` adalah config database yang sudah dibaca sebelumnya (misalnya lewat Viper). Setiap parameter injector otomatis menjadi bahan untuk provider yang butuh tipe itu, jadi `NewDB` menerima `dbCfg`.
- Hasil akhirnya `*http.Server`. `NewRouter` membuat `*gin.Engine`, lalu `NewServer` membungkusnya dengan `http.Server`. Bungkus ini dipakai karena `router.Run` tidak bisa dihentikan dari luar, sedangkan `http.Server` punya method `Shutdown` untuk graceful shutdown (lihat bagian di bawah):

```go
func NewRouter(user *UserController) *gin.Engine {
	router := gin.Default()
	router.GET("/users", user.FindAll)
	return router
}

func NewServer(router *gin.Engine) *http.Server {
	return &http.Server{Addr: ":8080", Handler: router}
}
```

Wire otomatis menulis pengecekan `if err != nil` setelah setiap provider yang bisa gagal:

```go
func InitializeServer(dbCfg DatabaseConfig) (*http.Server, error) {
	db, err := NewDB(dbCfg)
	if err != nil {
		return nil, err
	}
	userRepository := NewUserRepository(db)
	userService := NewUserService(userRepository)
	userController := NewUserController(userService)
	engine := NewRouter(userController)
	server := NewServer(engine)
	return server, nil
}
```

Kalau injector lupa diberi return `error`, Wire menolak:

```text
inject InitializeServer: provider for *database/sql.DB returns error but injection not allowed to fail
```

Artinya: "provider `*sql.DB` bisa gagal, tapi injector-nya tidak boleh gagal" (Wire menulis tipe lengkap dengan path package-nya, `*database/sql.DB`). Solusinya, tambahkan `error` di return injector.

**Bagaimana dengan `panic`?** Kalau provider memakai `panic` saat gagal (misalnya lewat helper `PanicIfError(err)`), injector memang tidak perlu return error. Tapi aplikasi akan crash dengan pesan yang berantakan. Untuk kode baru, lebih baik kembalikan error.

## Cleanup function

**Kegunaan:** menutup koneksi database, koneksi Redis, file log, atau consumer message queue saat aplikasi berhenti, tanpa harus mengingat satu per satu di `main`.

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
func InitializeApp(dbCfg DatabaseConfig, redisCfg RedisConfig) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

Di `main`, panggil cleanup itu dengan `defer`, supaya jalan otomatis saat `main` selesai:

```go
func main() {
	app, cleanup, err := InitializeApp(dbCfg, redisCfg)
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
- **Kalau ada satu provider dengan cleanup, injector wajib mengembalikan `func()`.** Kalau tidak, Wire menolak dengan error `provider for *database/sql.DB returns cleanup but injection does not return cleanup function` (satu baris untuk setiap provider yang punya cleanup, jadi `NewRedis` juga ikut disebut).

Potongan kode yang dihasilkan Wire. Perhatikan blok `if err != nil` setelah `NewApp`: kalau `NewApp` gagal, Redis (`cleanup2`) dan DB (`cleanup`) ditutup dulu sebelum error dikembalikan:

```go
func InitializeApp(dbCfg DatabaseConfig, redisCfg RedisConfig) (*App, func(), error) {
	db, cleanup, err := NewDB(dbCfg)
	if err != nil {
		return nil, nil, err
	}
	userRepository := NewUserRepository(db)
	client, cleanup2 := NewRedis(redisCfg)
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

```anim
{
  "title": "Urutan di wire_gen.go: dibuat maju, ditutup mundur",
  "layout": "flow",
  "frame": "InitializeApp di wire_gen.go",
  "nodes": [
    {"id": "db", "label": "`NewDB`", "sub": "`cleanup`"},
    {"id": "repo", "label": "`NewUserRepository`"},
    {"id": "rd", "label": "`NewRedis`", "sub": "`cleanup2`"},
    {"id": "app", "label": "`NewApp`"}
  ],
  "edges": [
    {"from": "db", "to": "repo"},
    {"from": "repo", "to": "rd"},
    {"from": "rd", "to": "app"}
  ],
  "steps": [
    {"nodes": ["db"], "text": "`NewDB` dipanggil pertama dan mengembalikan `cleanup`, yang menutup DB."},
    {"nodes": ["repo"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "db"}, "text": "`NewUserRepository(db)` memakai DB itu."},
    {"nodes": ["rd"], "edges": ["repo>rd"], "text": "`NewRedis` mengembalikan `cleanup2`, yang menutup Redis."},
    {"nodes": ["app"], "edges": ["rd>app"], "text": "`NewApp(userRepository, client)` dipanggil terakhir."},
    {"nodes": ["app", "rd", "db"], "text": "Kalau `NewApp` gagal, Redis (`cleanup2`) dan DB (`cleanup`) ditutup dulu, baru error dikembalikan."},
    {"nodes": ["app"], "text": "Kalau berhasil, injector mengembalikan satu `func()` gabungan semua cleanup, dan `main` memanggilnya dengan `defer`."},
    {"nodes": ["rd"], "edges": ["rd>app"], "token": {"edge": "rd>app", "label": "cleanup2()", "back": true}, "text": "Saat `main` selesai, urutannya terbalik dari pembuatan: `cleanup2()` menutup Redis duluan."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "cleanup()", "back": true}, "text": "Baru `cleanup()` menutup DB, yang dibuat paling awal."}
  ]
}
```

## Bentuk injector yang diizinkan

**Kegunaan:** memilih return injector yang pas, misalnya injector kecil untuk test (`T`) atau injector utama aplikasi yang membuka database (`(T, func(), error)`).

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
func InitializeApp(dbCfg DatabaseConfig, redisCfg RedisConfig) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

## Shutdown yang rapi untuk server HTTP

**Kegunaan:** deploy ulang atau restart di Kubernetes tanpa memutus request yang sedang jalan, misalnya checkout atau pembayaran yang sedang diproses.

**Graceful shutdown** artinya mematikan server dengan sopan: berhenti menerima request baru, menunggu request yang sedang diproses selesai, baru mati. Cleanup dari Wire cocok dipadukan dengan ini.

Di sini injector `InitializeServer` memakai `NewDB` versi dengan cleanup, jadi return-nya `(*http.Server, func(), error)`. `srv` adalah `http.Server` dari `NewServer` yang membungkus `*gin.Engine`. Penjelasan tiap bagian ada di bawah kode.

```go
func main() {
	srv, cleanup, err := InitializeServer(dbCfg)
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

- `srv.ListenAndServe` terus berjalan selama server hidup, jadi dijalankan di goroutine supaya `main` bisa lanjut menunggu sinyal.
- `srv.Shutdown` menutup listener (request baru ditolak), lalu menunggu request yang sedang diproses selesai, paling lama sampai `shutdownCtx` habis (10 detik).
- Setelah shutdown, `ListenAndServe` mengembalikan `http.ErrServerClosed`. Itu tanda berhenti normal, bukan error, jadi dikecualikan dari `log.Fatal`.
- Ini alasan contoh di bab ini memakai `http.Server`: `router.Run` tidak punya cara untuk dihentikan dengan rapi.

Hasil uji: sebuah request yang butuh 2 detik sedang berjalan saat Ctrl+C ditekan. Request itu tetap selesai dengan status `200`, `Shutdown` baru kembali setelahnya, lalu `defer cleanup()` jalan. Request baru setelah shutdown ditolak (`connection refused`).

Alurnya:

```anim
{
  "title": "Graceful shutdown: request selesai dulu, baru DB ditutup",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "run", "label": "server jalan", "sub": "`srv.ListenAndServe`"},
    {"id": "sig", "label": "Ctrl+C / SIGTERM"},
    {"id": "sd", "label": "`srv.Shutdown`", "sub": "maksimal 10 detik"},
    {"id": "mn", "label": "`main` selesai"},
    {"id": "cl", "label": "`defer cleanup()`", "sub": "menutup DB"}
  ],
  "edges": [
    {"from": "run", "to": "sig"},
    {"from": "sig", "to": "sd"},
    {"from": "sd", "to": "mn"},
    {"from": "mn", "to": "cl"}
  ],
  "steps": [
    {"nodes": ["run"], "text": "`srv.ListenAndServe` jalan di goroutine selama server hidup, jadi `main` bisa menunggu sinyal."},
    {"nodes": ["sig"], "edges": ["run>sig"], "text": "User menekan Ctrl+C, atau Kubernetes mengirim SIGTERM."},
    {"nodes": ["sd"], "edges": ["sig>sd"], "text": "`srv.Shutdown` menutup listener, jadi request baru ditolak."},
    {"nodes": ["sd"], "text": "Lalu ia menunggu request yang sedang diproses selesai, paling lama sampai `shutdownCtx` habis (10 detik)."},
    {"nodes": ["sd"], "text": "Hasil uji: request 2 detik yang sedang jalan saat Ctrl+C tetap selesai dengan status `200`."},
    {"nodes": ["mn"], "edges": ["sd>mn"], "text": "`Shutdown` baru kembali setelah itu, lalu `main` selesai."},
    {"nodes": ["cl"], "edges": ["mn>cl"], "text": "`defer cleanup()` jalan dan menutup DB, setelah semua request selesai."}
  ]
}
```

Urutan ini penting: DB baru ditutup **setelah** semua request selesai, jadi tidak ada request yang tiba-tiba gagal karena koneksinya hilang.

## Context sebagai parameter

**Kegunaan:** ping database dengan batas waktu saat aplikasi start, supaya aplikasi tidak menggantung kalau database tidak menjawab.

`context.Context` bisa dikirim sebagai parameter injector. Provider yang butuh context (misalnya untuk ping database dengan batas waktu) akan menerimanya, sama seperti parameter injector lain:

```go
func NewDB(ctx context.Context, cfg DatabaseConfig) (*sql.DB, func(), error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, nil, err
	}
	pingCtx, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()
	if err := db.PingContext(pingCtx); err != nil {
		_ = db.Close()
		return nil, nil, fmt.Errorf("ping database: %w", err)
	}
	return db, func() { _ = db.Close() }, nil
}

func InitializeApp(ctx context.Context, dbCfg DatabaseConfig, redisCfg RedisConfig) (*App, func(), error) {
	wire.Build(NewDB, NewRedis, NewUserRepository, NewApp)
	return nil, nil, nil
}
```

Di `wire_gen.go`, `ctx` diteruskan apa adanya:

```go
db, cleanup, err := NewDB(ctx, dbCfg)
```
