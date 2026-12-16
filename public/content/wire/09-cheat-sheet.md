Ringkasan syntax Google Wire untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua potongan `wire_gen.go` dan pesan error di halaman ini adalah hasil asli `wire` v0.7.0 dengan Go 1.26. Kode yang tidak penting disingkat dengan `...`, dan nama package di pesan error diganti `app`.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Membuat constructor (provider)",
      "hint": "func New... · (T, func(), error)",
      "q": "Constructor-nya seperti apa?",
      "options": [
        {
          "label": "Tidak pernah gagal dan tidak membuka koneksi",
          "hint": "func NewX(dep) *X",
          "cards": [
            "Bentuk provider / Biasa ★"
          ]
        },
        {
          "label": "Bisa gagal, tapi tidak perlu ditutup",
          "hint": "(T, error)",
          "cards": [
            "Bentuk provider / Bisa gagal (T, error) ★"
          ]
        },
        {
          "label": "Tidak bisa gagal, tapi harus ditutup",
          "hint": "(T, func())",
          "cards": [
            "Bentuk provider / Dengan cleanup (T, func())"
          ]
        },
        {
          "label": "Bisa gagal dan harus ditutup",
          "hint": "(T, func(), error)",
          "cards": [
            "Bentuk provider / Gagal + cleanup (T, func(), error) ★"
          ]
        },
        {
          "label": "Langsung crash saja kalau gagal",
          "hint": "panic(err)",
          "cards": [
            "Bentuk provider / Panic saat gagal"
          ]
        },
        {
          "label": "Bandingkan semua bentuk provider",
          "hint": "(T, error) · (T, func()) · panic",
          "cards": [
            "Bentuk provider / Biasa ★",
            "Bentuk provider / Bisa gagal (T, error) ★",
            "Bentuk provider / Dengan cleanup (T, func())",
            "Bentuk provider / Gagal + cleanup (T, func(), error) ★",
            "Bentuk provider / Panic saat gagal"
          ]
        }
      ]
    },
    {
      "label": "Membuat fungsi penyambung (injector)",
      "hint": "wire.Build · return nil · (T, func(), error)",
      "q": "Injector-nya perlu apa?",
      "options": [
        {
          "label": "Sederhana, tidak ada error",
          "hint": "wire.Build · return nil · panic(wire.Build)",
          "cards": [
            "Bentuk injector / Return nilai kosong ★",
            "Bentuk injector / panic(wire.Build(...))"
          ]
        },
        {
          "label": "Ada provider yang bisa gagal",
          "hint": "(T, error) + wire.Build",
          "cards": [
            "Bentuk injector / (T, error)"
          ]
        },
        {
          "label": "Ada koneksi yang harus ditutup",
          "hint": "(T, func(), error) + wire.Build",
          "cards": [
            "Bentuk injector / (T, func(), error) ★"
          ]
        },
        {
          "label": "Butuh context atau nilai dari luar",
          "hint": "ctx context.Context + wire.Build",
          "cards": [
            "Bentuk injector / Dengan context & parameter"
          ]
        }
      ]
    },
    {
      "label": "Merapikan banyak provider",
      "hint": "wire.NewSet · wire.Build",
      "q": "Bagaimana ingin menatanya?",
      "options": [
        {
          "label": "Aplikasi kecil, tulis semua di satu tempat",
          "hint": "wire.Build",
          "cards": [
            "Mengelompokkan provider / Langsung di wire.Build"
          ]
        },
        {
          "label": "Dikelompokkan per lapisan (repository, service, handler)",
          "hint": "wire.NewSet · RepositorySet · ServiceSet",
          "cards": [
            "Mengelompokkan provider / Set per lapisan"
          ]
        },
        {
          "label": "Dikelompokkan per fitur",
          "hint": "wire.NewSet · UserSet",
          "cards": [
            "Mengelompokkan provider / Set per fitur ★"
          ]
        },
        {
          "label": "Banyak injector memakai dasar yang sama",
          "hint": "wire.NewSet(InfraSet, UserSet)",
          "cards": [
            "Mengelompokkan provider / Set di dalam set"
          ]
        }
      ]
    },
    {
      "label": "Memakai interface",
      "hint": "wire.Bind · new(Interface) · new(*Impl)",
      "q": "Situasinya yang mana?",
      "options": [
        {
          "label": "Ingin menyambungkan interface ke struct-nya",
          "hint": "wire.Bind(new(I), new(*Impl))",
          "cards": [
            "Interface / wire.Bind ★"
          ]
        },
        {
          "label": "Struct tidak boleh dipakai di luar package",
          "hint": "func NewX() Interface",
          "cards": [
            "Interface / Provider mengembalikan interface"
          ]
        },
        {
          "label": "Satu struct dipakai sebagai dua interface",
          "hint": "wire.Bind · new(*Impl)",
          "cards": [
            "Interface / Satu struct, dua interface"
          ]
        },
        {
          "label": "Menerima interface bawaan Go (misalnya http.Handler)",
          "hint": "wire.Bind · http.Handler",
          "cards": [
            "Interface / Interface standard library"
          ]
        }
      ]
    },
    {
      "label": "Mengisi struct",
      "hint": "wire.Struct · \"*\" · wire:\"-\"",
      "q": "Struct-nya punya logika saat dibuat?",
      "options": [
        {
          "label": "Ya, ada validasi, nilai default, atau field private",
          "hint": "func NewX(...) *X",
          "cards": [
            "Struct tanpa constructor / Constructor biasa"
          ]
        },
        {
          "label": "Tidak, Wire boleh mengisi field langsung",
          "hint": "wire.Struct · \"*\" · wire:\"-\"",
          "q": "Field mana yang diisi Wire?",
          "options": [
            {
              "label": "Hanya beberapa field yang saya sebut",
              "hint": "wire.Struct(new(T), \"A\", \"B\")",
              "cards": [
                "Struct tanpa constructor / wire.Struct, field disebut"
              ]
            },
            {
              "label": "Semua field, struct isinya dependency saja",
              "hint": "wire.Struct(new(T), \"*\")",
              "cards": [
                "Struct tanpa constructor / wire.Struct \"*\" ★"
              ]
            },
            {
              "label": "Hampir semua, kecuali field internal",
              "hint": "wire.Struct \"*\" + wire:\"-\"",
              "cards": [
                "Struct tanpa constructor / \"*\" + tag wire:\"-\""
              ]
            }
          ]
        },
        {
          "label": "Constructor punya banyak parameter (5 atau lebih)",
          "hint": "Options struct + wire.Struct \"*\"",
          "cards": [
            "Struct tanpa constructor / Options struct"
          ]
        }
      ]
    },
    {
      "label": "Memberi nilai tetap",
      "hint": "wire.Value · wire.InterfaceValue",
      "q": "Nilainya dari mana?",
      "options": [
        {
          "label": "Konstanta yang jelas",
          "hint": "wire.Value",
          "cards": [
            "Nilai tetap / wire.Value ★"
          ]
        },
        {
          "label": "Dihitung dari env atau file",
          "hint": "func NewX() T",
          "cards": [
            "Nilai tetap / Provider fungsi"
          ]
        },
        {
          "label": "Baru diketahui saat program jalan",
          "hint": "parameter injector",
          "cards": [
            "Nilai tetap / Parameter injector"
          ]
        },
        {
          "label": "Nilai tetap untuk sebuah interface (misalnya os.Stdout)",
          "hint": "wire.InterfaceValue",
          "cards": [
            "Nilai tetap / wire.InterfaceValue"
          ]
        }
      ]
    },
    {
      "label": "Memisah config atau dua nilai bertipe sama",
      "hint": "wire.FieldsOf · named type",
      "q": "Masalahnya yang mana?",
      "options": [
        {
          "label": "Config besar, bagian-bagiannya dipakai provider berbeda",
          "hint": "wire.FieldsOf · *Config",
          "q": "Mau mengambil berapa banyak?",
          "options": [
            {
              "label": "Seluruh config diberikan apa adanya",
              "hint": "*Config",
              "cards": [
                "Bagian dari config / Seluruh *Config"
              ]
            },
            {
              "label": "Ambil beberapa field saja",
              "hint": "wire.FieldsOf",
              "cards": [
                "Bagian dari config / wire.FieldsOf ★"
              ]
            },
            {
              "label": "Field perlu diolah dulu",
              "hint": "func XOf(cfg *Config) T",
              "cards": [
                "Bagian dari config / Provider kecil per field"
              ]
            }
          ]
        },
        {
          "label": "Dua nilai bertipe sama (dua string, dua database)",
          "hint": "named type · struct pembungkus",
          "q": "Nilainya seperti apa?",
          "options": [
            {
              "label": "Mau lihat dulu errornya",
              "hint": "host string, port string",
              "cards": [
                "Tipe yang sama / Dua parameter string (ditolak)"
              ]
            },
            {
              "label": "Nilai sederhana (string, int, durasi)",
              "hint": "type Host string",
              "cards": [
                "Tipe yang sama / Named type ★"
              ]
            },
            {
              "label": "Dua koneksi atau client bertipe sama",
              "hint": "type PrimaryDB struct{ *sql.DB }",
              "cards": [
                "Tipe yang sama / Struct pembungkus ★"
              ]
            },
            {
              "label": "Nilai yang selalu dipakai bersama",
              "hint": "type ServerOptions struct",
              "cards": [
                "Tipe yang sama / Satu struct options"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menjalankan Wire",
      "hint": "wire · wire check · wire diff",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Membuat file injector pertama",
          "hint": "//go:build wireinject · wire.Build",
          "cards": [
            "Generate & cek / File injector dengan build tag ★"
          ]
        },
        {
          "label": "Menghasilkan kode wire_gen.go",
          "hint": "wire · wire ./... · go generate",
          "q": "Berapa package yang dikerjakan?",
          "options": [
            {
              "label": "Satu package saja",
              "hint": "wire",
              "cards": [
                "Generate & cek / wire"
              ]
            },
            {
              "label": "Banyak package (server, worker, CLI)",
              "hint": "wire ./...",
              "cards": [
                "Generate & cek / wire ./..."
              ]
            },
            {
              "label": "Otomatis lewat go generate untuk seluruh proyek",
              "hint": "go generate ./...",
              "cards": [
                "Generate & cek / go generate ./... ★"
              ]
            }
          ]
        },
        {
          "label": "Mengecek graph",
          "hint": "wire check · wire diff",
          "q": "Untuk apa cek-nya?",
          "options": [
            {
              "label": "Cek cepat apakah graph masih benar",
              "hint": "wire check ./...",
              "cards": [
                "Generate & cek / wire check ./..."
              ]
            },
            {
              "label": "Di CI, gagal kalau wire_gen.go belum diperbarui",
              "hint": "wire diff ./...",
              "cards": [
                "Generate & cek / wire diff ./... ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Menguji kode",
      "hint": "NewFake... · wire.Bind · wire.NewSet",
      "q": "Test-nya jenis apa?",
      "options": [
        {
          "label": "Unit test biasa",
          "hint": "NewX(NewFakeRepo())",
          "cards": [
            "Testing / Unit test langsung tanpa Wire ★"
          ]
        },
        {
          "label": "Test integrasi handler dan service dengan fake",
          "hint": "Initialize... + wire.Build",
          "cards": [
            "Testing / Injector test dengan parameter"
          ]
        },
        {
          "label": "Banyak test memakai graph fake yang sama",
          "hint": "TestSet · wire.Bind · NewFake...",
          "cards": [
            "Testing / Set test dengan Bind lain"
          ]
        }
      ]
    }
  ]
}
```

## Tipe yang dipakai

```go
type DatabaseConfig struct{ DSN string }
type ServerConfig struct{ Addr string }

type Config struct {
	Database DatabaseConfig
	Server   ServerConfig
}

type User struct {
	ID   int
	Name string
}

type UserRepository interface {
	FindByID(ctx context.Context, id int) (User, error)
}

type UserRepositoryImpl struct{ db *sql.DB }

func (r *UserRepositoryImpl) FindByID(ctx context.Context, id int) (User, error) { ... }

type UserService struct{ repo UserRepository }
type UserHandler struct{ svc *UserService } // punya method ServeHTTP

type App struct {
	Server *http.Server
	DB     *sql.DB
}

func LoadConfig() (*Config, error) { ... }
func NewDB(cfg DatabaseConfig) (*sql.DB, func(), error) { ... } // cleanup = db.Close
func NewUserRepository(db *sql.DB) *UserRepositoryImpl { ... }
func NewUserService(repo UserRepository) *UserService { ... }
func NewUserHandler(svc *UserService) *UserHandler { ... }
func NewServer(cfg ServerConfig, h *UserHandler) *http.Server { ... }

// set fitur user, dipakai di banyak kartu (set dan Bind dijelaskan di bawah)
var UserSet = wire.NewSet(
	NewUserRepository,
	wire.Bind(new(UserRepository), new(*UserRepositoryImpl)),
	NewUserService,
	NewUserHandler,
)
```

Kartu menampilkan isi provider atau injector, lalu komentar `// wire_gen.go:` berisi kode yang dibuat Wire. Injector selalu ditulis di file dengan `//go:build wireinject` (lihat bagian "Generate & cek").

## Bentuk provider

**Kegunaan:** menulis constructor yang bisa dipakai Wire, dari yang tidak pernah gagal (service, handler) sampai yang membuka koneksi (database, Redis) dan harus ditutup saat aplikasi berhenti.

**Input:** `dbCfg` = `DatabaseConfig`, `addr` = alamat Redis (string).

<div class="versions">

#### Biasa ★

Provider adalah fungsi biasa. **Parameter** = apa yang dibutuhkan, **hasil** = apa yang disediakan.

- Wire hanya melihat **tipe** parameter dan tipe hasil. Nama fungsi dan nama parameter tidak penting.
- Nama variabel di `wire_gen.go` diambil dari nama tipe: `*UserRepositoryImpl` jadi `userRepositoryImpl`.
- Wire mengurutkan pemanggilan sendiri: yang dibutuhkan dibuat lebih dulu.

**Pakai kalau:** membuat service, handler, atau repository yang tidak membuka koneksi dan tidak bisa gagal.

**Hati-hati:** hasil kedua hanya boleh `error` atau `func()`. Fungsi `(*Thing, bool)` ditolak dengan pesan `wrong signature for provider NewThing: second return type is bool; must be error or func()`.

```go
func NewUserService(
	repo UserRepository,
) *UserService {
	return &UserService{repo: repo}
}

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// userService :=
//   NewUserService(userRepositoryImpl)
// userHandler :=
//   NewUserHandler(userService)
```

#### Bisa gagal (T, error) ★

Kalau provider mengembalikan `error`, Wire menambahkan pengecekan `if err != nil` tepat setelah pemanggilannya.

- Kalau error, injector langsung berhenti dan mengembalikan error itu. Provider sesudahnya tidak dipanggil.
- Kalau berhasil, injector mengembalikan `nil` sebagai error di akhir.

**Pakai kalau:** membaca config, parsing URL, atau membuat objek yang bisa gagal tapi tidak perlu ditutup.

**Hati-hati:** injector juga harus punya hasil `error`. Kalau tidak, Wire menolak dengan `inject InitializeServer: provider for *database/sql.DB returns error but injection not allowed to fail`.

```go
func NewDB(
	cfg DatabaseConfig,
) (*sql.DB, error) {
	return sql.Open("postgres", cfg.DSN)
}

// wire_gen.go:
// db, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, err
// }
// ...
// return server, nil
```

#### Dengan cleanup (T, func())

Hasil kedua `func()` adalah **cleanup**: fungsi untuk menutup resource. Wire menggabungkan semua cleanup menjadi satu fungsi yang dikembalikan injector.

- Cleanup tidak dipanggil oleh Wire. Kamu yang memanggilnya, biasanya dengan `defer cleanup()` di `main`.

**Pakai kalau:** resource yang perlu ditutup tapi pembuatannya tidak bisa gagal, seperti client Redis (`redis.NewClient` tidak mengembalikan error).

**Hati-hati:**

- Injector juga harus mengembalikan `func()`. Kalau tidak: `inject InitializeRedis: provider for *github.com/redis/go-redis/v9.Client returns cleanup but injection does not return cleanup function`.
- Tipenya harus persis `func()`. `func() error` ditolak: `second return type is func() error; must be error or func()`.

```go
func NewRedis(
	addr string,
) (*redis.Client, func()) {
	rdb := redis.NewClient(
		&redis.Options{Addr: addr},
	)
	return rdb, func() { rdb.Close() }
}

// wire_gen.go:
// client, cleanup := NewRedis(addr)
// return client, func() {
// 	cleanup()
// }
```

#### Gagal + cleanup (T, func(), error) ★

Gabungan dua bentuk sebelumnya. Urutannya harus **nilai, cleanup, error**.

- Kalau provider ini error, injector langsung mengembalikan error. Cleanup dari provider yang gagal **tidak** dipanggil, jadi kembalikan `nil` untuk cleanup.
- Kalau provider **sesudahnya** yang gagal, Wire memanggil cleanup yang sudah ada dulu, baru mengembalikan error (lihat kartu injector `(T, func(), error)`).

**Pakai kalau:** database, koneksi message broker, atau file. Ini bentuk standar untuk resource.

**Hati-hati:** di jalur error, tutup sendiri apa yang sudah terbuka di dalam provider sebelum `return nil, nil, err`.

```go
func NewDB(
	cfg DatabaseConfig,
) (*sql.DB, func(), error) {
	db, err := sql.Open("postgres", cfg.DSN)
	if err != nil {
		return nil, nil, err
	}
	return db, func() { db.Close() }, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, nil, err
// }
// ...
// return server, func() {
// 	cleanup()
// }, nil
```

#### Panic saat gagal

Provider menyembunyikan error dengan `panic`, jadi bagi Wire ini provider biasa. Injector tidak perlu hasil `error`.

**Pakai kalau:** script kecil atau test, di mana crash langsung tidak masalah.

**Hati-hati:** di aplikasi sungguhan, aplikasi berhenti dengan stack trace, bukan pesan error yang rapi, dan cleanup yang sudah ada tidak dipanggil. Lebih baik kembalikan `error`.

```go
func NewDB(cfg DatabaseConfig) *sql.DB {
	db, err := sql.Open("postgres", cfg.DSN)
	if err != nil {
		panic(err)
	}
	return db
}

// wire_gen.go:
// db := NewDB(dbCfg)
```

</div>

**Rekomendasi:** pakai bentuk biasa untuk service dan handler, `(T, error)` untuk yang bisa gagal, dan `(T, func(), error)` untuk resource yang harus ditutup. Detail di [Provider & Injector](#wire--provider-injector) dan [Error, Cleanup & Parameter Injector](#wire--error-cleanup).

## Bentuk injector

**Kegunaan:** menulis fungsi kosong yang isinya dibuat Wire, misalnya `InitializeServer` yang dipanggil sekali di `main` untuk merakit seluruh aplikasi.

**Input:** `db` = `*sql.DB`, `dbCfg` = `DatabaseConfig`, `srvCfg` = `ServerConfig`, `ctx` = `context.Context`.

<div class="versions">

#### Return nilai kosong ★

Injector adalah fungsi yang memanggil `wire.Build(...)` dengan daftar provider. Saat `wire` dijalankan, seluruh isi fungsi diganti dengan kode yang memanggil provider satu per satu.

- `return nil` hanya supaya file bisa di-compile. Nilainya tidak pernah dipakai.
- **Parameter** injector menjadi input. **Hasil** injector menentukan apa yang harus dibuat.

**Pakai kalau:** hampir selalu. Ini bentuk yang paling umum di dokumentasi Wire.

**Hati-hati:** file ini harus punya baris `//go:build wireinject` di paling atas. Tanpa baris itu, fungsi ini bentrok dengan versi di `wire_gen.go` (lihat bagian "Generate & cek").

```go
func InitializeHandler(
	db *sql.DB,
) *UserHandler {
	wire.Build(UserSet)
	return nil
}

// wire_gen.go:
// func InitializeHandler(db *sql.DB)
//   *UserHandler {
// 	userRepositoryImpl :=
// 	  NewUserRepository(db)
// 	userService :=
// 	  NewUserService(userRepositoryImpl)
// 	userHandler :=
// 	  NewUserHandler(userService)
// 	return userHandler
// }
```

#### panic(wire.Build(...))

Versi pendek: `wire.Build` dibungkus `panic`, jadi tidak perlu menulis `return`. Hasil generate-nya **sama persis** dengan versi `return nil`.

**Pakai kalau:** nilai kosong dari tipe hasil panjang ditulis, misalnya struct besar atau injector dengan tiga hasil.

**Hati-hati:** panic ini tidak pernah jalan, karena file injector tidak ikut di-build (ada tag `wireinject`). Jangan tambahkan kode lain di dalam fungsi; semuanya diganti Wire.

```go
func InitializeHandler(
	db *sql.DB,
) *UserHandler {
	panic(wire.Build(UserSet))
}

// wire_gen.go: sama persis dengan versi
// return nil
```

#### (T, error)

Wajib dipakai kalau ada provider yang mengembalikan `error`. Di sini `NewDB` berbentuk `(*sql.DB, error)`.

- Setiap provider yang bisa gagal mendapat `if err != nil { return nil, err }`.
- Di akhir, injector mengembalikan `server, nil`.

**Pakai kalau:** ada provider yang bisa gagal tapi tidak ada yang punya cleanup.

**Hati-hati:** begitu satu provider punya cleanup, injector harus berubah ke `(T, func(), error)`.

```go
func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil
}

// wire_gen.go:
// db, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, err
// }
// ...
// server := NewServer(srvCfg, userHandler)
// return server, nil
```

#### (T, func(), error) ★

Bentuk lengkap untuk aplikasi sungguhan. Cleanup semua provider digabung menjadi satu fungsi.

- Cleanup dipanggil dengan urutan **terbalik**: yang dibuat terakhir ditutup duluan. Hasil uji: `open db, open repo, close repo, close db`.
- Kalau provider di tengah gagal, cleanup yang sudah ada dipanggil dulu (`cleanup2(); cleanup()`), lalu injector mengembalikan cleanup `nil` dan error.
- Di `main`: `srv, cleanup, err := InitializeServer(dbCfg, srvCfg)`, cek `err`, baru `defer cleanup()`.

**Pakai kalau:** injector utama aplikasi yang membuka database atau koneksi lain.

**Hati-hati:** jangan `defer cleanup()` sebelum mengecek `err`. Saat error, cleanup bernilai `nil` dan memanggilnya membuat panic.

```go
func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(dbCfg)
// if err != nil {
// 	return nil, nil, err
// }
// ...
// return server, func() {
// 	cleanup()
// }, nil
```

#### Dengan context & parameter

Setiap parameter injector dianggap sebagai provider untuk tipenya. Jadi `ctx` otomatis diteruskan ke provider yang meminta `context.Context`.

**Pakai kalau:** provider butuh `ctx` (misalnya ping database dengan timeout), atau nilai yang baru diketahui saat runtime (config, flag command line).

**Hati-hati:** dua parameter dengan tipe yang sama (misalnya dua `string`) ditolak dengan `multiple bindings for string`. Lihat bagian "Tipe yang sama".

```go
func NewDB(
	ctx context.Context,
	cfg DatabaseConfig,
) (*sql.DB, func(), error) { ... }

func InitializeServer(
	ctx context.Context,
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}

// wire_gen.go:
// db, cleanup, err := NewDB(ctx, dbCfg)
```

</div>

**Rekomendasi:** `(T, func(), error)` untuk injector utama di `main`, dengan `defer cleanup()` setelah cek error. Pilih `return nil` atau `panic(wire.Build(...))` sesuai selera; hasilnya sama. Detail di [Provider & Injector](#wire--provider-injector).

## Mengelompokkan provider

**Kegunaan:** menyusun provider supaya injector tetap pendek, dan satu kelompok bisa dipakai ulang di beberapa injector (server HTTP, worker, test).

<div class="versions">

#### Langsung di wire.Build

Semua provider ditulis satu per satu di `wire.Build`. Hasil generate-nya **sama persis** dengan versi yang memakai set. Set hanya merapikan kode yang kamu tulis.

**Pakai kalau:** aplikasi kecil dengan satu injector dan sedikit provider.

**Hati-hati:** provider yang ditulis langsung di `wire.Build` tapi tidak dibutuhkan dianggap error: `inject InitializeServer: unused provider "app.NewLogger"`. Hapus provider itu atau pakai hasilnya.

```go
wire.Build(
	NewDB,
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService,
	NewUserHandler,
	NewServer,
)

// wire_gen.go: sama persis dengan versi set
```

#### Set per lapisan

Provider dikelompokkan berdasarkan lapisan: semua repository di satu set, semua service di set lain, dan seterusnya.

**Pakai kalau:** tim terbiasa dengan folder per lapisan (`repository/`, `service/`, `handler/`), dan setiap set ditaruh di package lapisannya.

**Hati-hati:** saat fitur baru ditambah, kamu harus mengubah beberapa set sekaligus. Hasil generate tetap sama dengan versi lain.

```go
var RepositorySet = wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
)
var ServiceSet = wire.NewSet(NewUserService)
var HandlerSet = wire.NewSet(NewUserHandler)

wire.Build(
	NewDB,
	RepositorySet,
	ServiceSet,
	HandlerSet,
	NewServer,
)

// wire_gen.go: sama persis dengan versi
// langsung
```

#### Set per fitur ★

Satu set berisi semua yang dibutuhkan satu fitur: repository, `Bind` interface, service, dan handler.

- Fitur baru = satu set baru, lalu tambahkan set itu ke `wire.Build`.
- Provider di dalam set yang tidak dibutuhkan injector **diabaikan tanpa error**.

**Pakai kalau:** hampir selalu. Satu fitur, satu tempat yang perlu diubah.

**Hati-hati:** jangan taruh provider yang sama di dua set yang dipakai bersama. Wire menolak dengan `multiple bindings for *database/sql.DB`, lalu menampilkan blok `current:` dan `previous:` yang menunjuk kedua set.

```go
var UserSet = wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService,
	NewUserHandler,
)

wire.Build(NewDB, UserSet, NewServer)
```

#### Set di dalam set

`wire.NewSet` bisa berisi set lain. Misalnya `InfraSet` untuk koneksi dan `AppSet` yang menggabungkan semuanya.

- `NewLogger` di dalam `InfraSet` tidak dibutuhkan siapa pun, jadi tidak dipanggil dan tidak error.
- Hasil generate tetap sama persis dengan versi langsung.

**Pakai kalau:** aplikasi besar dengan banyak injector yang memakai dasar yang sama.

**Hati-hati:**

- Set yang seluruhnya tidak terpakai di `wire.Build` tetap error: `unused provider set "LogSet"`.
- Set bertingkat membuat provider ganda lebih mudah terjadi tanpa sadar. Baca blok `previous:` di pesan error untuk menemukan set mana yang bentrok.

```go
var InfraSet = wire.NewSet(NewDB, NewLogger)
var AppSet = wire.NewSet(
	InfraSet,
	UserSet,
	NewServer,
)

wire.Build(AppSet)

// wire_gen.go: sama persis; NewLogger tidak
// dipanggil
```

</div>

**Rekomendasi:** satu set per fitur (`UserSet`, `OrderSet`), ditambah satu set untuk infrastruktur kalau perlu. Detail di [Provider Set](#wire--provider-set).

## Interface

**Kegunaan:** service bergantung pada interface supaya mudah di-mock di test, tapi Wire harus diberi tahu struct mana yang dipakai untuk interface itu.

<div class="versions">

#### wire.Bind ★

`wire.Bind(new(Interface), new(*Struct))` artinya: kalau ada yang butuh `UserRepository`, pakai `*UserRepositoryImpl`.

- Argumen pertama: pointer ke interface (`new(UserRepository)`).
- Argumen kedua: tipe yang **persis** dikembalikan provider (`new(*UserRepositoryImpl)` karena provider mengembalikan pointer).
- Di `wire_gen.go` tidak ada konversi. Nilai struct langsung dikirim ke parameter interface.

**Pakai kalau:** cara standar. Provider tetap mengembalikan struct, sesuai kebiasaan Go.

**Hati-hati:**

- Tanpa `Bind`: `no provider found for app.UserRepository`, diikuti `needed by *app.UserService in provider "NewUserService"`.
- `Bind` yang tidak dipakai siapa pun juga error: `unused interface binding to type app.UserRepository`.
- Kalau method memakai pointer receiver tapi provider mengembalikan nilai (`UserRepositoryImpl`, bukan pointer) dan `Bind` memakai `new(UserRepositoryImpl)`, hasilnya `app.UserRepositoryImpl does not implement app.UserRepository`.

```go
wire.NewSet(
	// mengembalikan *UserRepositoryImpl
	NewUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*UserRepositoryImpl),
	),
	NewUserService, // butuh UserRepository
)

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// userService :=
//   NewUserService(userRepositoryImpl)
```

#### Provider mengembalikan interface

Provider langsung mengembalikan interface, jadi tidak perlu `Bind`. Wire melihat tipe hasil `UserRepository` dan langsung memakainya.

**Pakai kalau:** struct-nya memang tidak boleh dipakai langsung di luar package (misalnya struct kecil yang tidak diekspor).

**Hati-hati:** provider lain yang butuh struct aslinya (`*UserRepositoryImpl`) tidak bisa mendapatkannya lagi. Kebiasaan Go adalah "terima interface, kembalikan struct", jadi versi `Bind` biasanya lebih baik.

```go
func NewUserRepository(
	db *sql.DB,
) UserRepository {
	return &UserRepositoryImpl{db: db}
}

// wire_gen.go:
// userRepository := NewUserRepository(db)
```

#### Satu struct, dua interface

Satu struct bisa di-`Bind` ke beberapa interface. Di sini `UserRepositoryImpl` juga punya method `Create`, jadi memenuhi `UserReader` dan `UserWriter`.

- `NewUserRepository` hanya dipanggil **sekali**. Hasilnya dikirim ke kedua service (diuji: dipanggil 1 kali).

**Pakai kalau:** memisahkan interface baca dan tulis, supaya setiap service hanya melihat method yang dia butuhkan.

**Hati-hati:** setiap `Bind` harus dipakai minimal satu provider. Kalau tidak, muncul error `unused interface binding`.

```go
type UserReader interface {
	FindByID(
		ctx context.Context,
		id int,
	) (User, error)
}
type UserWriter interface {
	Create(
		ctx context.Context,
		u User,
	) error
}

wire.NewSet(
	NewUserRepository,
	wire.Bind(
		new(UserReader),
		new(*UserRepositoryImpl),
	),
	wire.Bind(
		new(UserWriter),
		new(*UserRepositoryImpl),
	),
	NewReportService, // butuh UserReader
	NewSignupService, // butuh UserWriter
)

// wire_gen.go:
// userRepositoryImpl :=
//   NewUserRepository(db)
// reportService :=
//   NewReportService(userRepositoryImpl)
// signupService :=
//   NewSignupService(userRepositoryImpl)
```

#### Interface standard library

`Bind` juga bisa untuk interface dari standard library, misalnya `http.Handler`. Di sini `NewServer` menerima `http.Handler`, bukan `*UserHandler`.

**Pakai kalau:** `NewServer` ingin menerima handler apa pun (router, middleware), tidak terikat ke satu handler.

**Hati-hati:** `wire.Value(os.Stdout)` **tidak** memenuhi `io.Writer`. Untuk nilai tetap yang harus jadi interface, pakai `wire.InterfaceValue` (lihat bagian "Nilai tetap").

```go
func NewServer(
	cfg ServerConfig,
	h http.Handler,
) *http.Server {
	return &http.Server{
		Addr: cfg.Addr,
		Handler: h,
	}
}

wire.Build(
	UserSet,
	wire.Bind(
		new(http.Handler),
		new(*UserHandler),
	),
	NewServer,
)

// wire_gen.go:
// server := NewServer(cfg, userHandler)
```

</div>

**Rekomendasi:** provider mengembalikan struct (pointer), lalu `wire.Bind` di set fitur. Detail di [Binding Interface](#wire--binding-interface).

## Struct tanpa constructor

**Kegunaan:** mengisi struct yang hanya mengumpulkan dependency (misalnya `App` atau struct options) tanpa menulis constructor sendiri.

**Hasil:** `*App` dari tipe di atas.

<div class="versions">

#### Constructor biasa

Fungsi `NewApp` biasa yang mengisi field satu per satu. Wire memperlakukannya seperti provider lain.

**Pakai kalau:** struct punya logika saat dibuat (validasi, nilai default) atau field yang tidak diekspor.

**Hati-hati:** setiap field baru berarti mengubah parameter dan isi `NewApp`.

```go
func NewApp(
	srv *http.Server,
	db *sql.DB,
) *App {
	return &App{Server: srv, DB: db}
}

// wire_gen.go:
// app := NewApp(server, db)
```

#### wire.Struct, field disebut

`wire.Struct(new(App), "Server", "DB")` membuat provider yang mengisi field yang disebut, tanpa fungsi buatan sendiri.

- `new(App)` menyediakan `*App` **dan** `App`. Kalau injector mengembalikan `App` (bukan pointer), hasilnya `app := App{...}` dan jalur error `return App{}, nil, err`.
- Field yang tidak disebut dibiarkan bernilai nol.

**Pakai kalau:** hanya sebagian field yang diisi dari dependency.

**Hati-hati:** nama field ditulis sebagai string. Kalau field diganti nama, ubah string ini juga lalu jalankan `wire` lagi.

```go
wire.Struct(new(App), "Server", "DB")

// wire_gen.go:
// app := &App{
// 	Server: server,
// 	DB:     db,
// }
```

#### wire.Struct "*" ★

`"*"` artinya isi **semua** field. Hasil generate sama dengan versi yang menyebut field satu per satu.

**Pakai kalau:** struct seperti `App` yang memang hanya berisi dependency.

**Hati-hati:** field baru otomatis ikut diisi. Kalau tidak ada provider untuk tipenya, `wire` gagal dengan `no provider found`. Field yang tidak boleh diisi diberi tag `wire:"-"`.

```go
wire.Struct(new(App), "*")

// wire_gen.go:
// app := &App{
// 	Server: server,
// 	DB:     db,
// }
```

#### "*" + tag wire:"-"

Field dengan tag `wire:"-"` dilewati oleh `"*"`. Cocok untuk mutex, cache internal, atau field yang diisi belakangan.

**Pakai kalau:** struct berisi dependency ditambah beberapa field internal.

**Hati-hati:** field bertanda `wire:"-"` tidak boleh disebut langsung. `wire.Struct(new(App), "mu")` ditolak dengan `"mu" is prevented from injecting by wire`.

```go
type App struct {
	Server *http.Server
	DB     *sql.DB
	mu     sync.Mutex `wire:"-"`
}

wire.Struct(new(App), "*")

// wire_gen.go: field mu tidak diisi
```

#### Options struct

Kalau constructor punya banyak parameter, kumpulkan dalam struct `ServiceDeps` lalu isi dengan `wire.Struct`.

**Pakai kalau:** constructor dengan lima parameter atau lebih, supaya urutan parameter tidak membingungkan.

**Hati-hati:** dependency jadi kurang terlihat dari tanda tangan fungsi. Untuk dua atau tiga parameter, parameter biasa lebih jelas.

```go
type ServiceDeps struct {
	Repo   UserRepository
	Logger *slog.Logger
}

func NewUserService(
	deps ServiceDeps,
) *UserService { ... }

wire.Struct(new(ServiceDeps), "*")

// wire_gen.go:
// serviceDeps := ServiceDeps{
// 	Repo:   userRepositoryImpl,
// 	Logger: logger,
// }
// userService :=
//   NewUserService(serviceDeps)
```

</div>

**Rekomendasi:** `wire.Struct(new(App), "*")` untuk struct yang hanya berisi dependency, constructor biasa kalau ada logika. Detail di [Struct Provider, Value & FieldsOf](#wire--struct-value).

## Nilai tetap

**Kegunaan:** memasukkan nilai sederhana ke graph, seperti timeout, nama aplikasi, atau `os.Stdout` sebagai writer log.

**Input:** `Timeout` = `type Timeout time.Duration`, `NewHTTPClient(t Timeout) *http.Client`.

<div class="versions">

#### wire.Value ★

`wire.Value(x)` menyediakan nilai `x` untuk tipenya. Wire menyalin ekspresinya ke variabel package di `wire_gen.go`.

- Nilai dibuat **sekali** saat program mulai, lalu dipakai bersama oleh semua pemanggilan injector.

**Pakai kalau:** konstanta yang jelas, seperti `Timeout(5 * time.Second)`.

**Hati-hati:** ekspresi harus sederhana. `wire.Value(Secret(os.Getenv("SECRET")))` ditolak dengan `argument to Value is too complex`. Untuk nilai yang perlu dihitung, pakai provider fungsi.

```go
wire.Value(Timeout(5 * time.Second))

// wire_gen.go:
// timeout := _wireTimeoutValue
// client := NewHTTPClient(timeout)
// ...
// var (
// 	_wireTimeoutValue = Timeout(5 *
// 	  time.Second)
// )
```

#### Provider fungsi

Fungsi biasa yang mengembalikan nilainya. Dipanggil setiap kali injector dijalankan.

**Pakai kalau:** nilai berasal dari env, file, atau perlu logika (`os.Getenv`, parsing).

**Hati-hati:** pakai named type (`Timeout`), bukan `time.Duration` langsung, supaya tidak bentrok dengan durasi lain.

```go
func NewTimeout() Timeout {
	return Timeout(5 * time.Second)
}

// wire_gen.go:
// timeout := NewTimeout()
```

#### Parameter injector

Nilai dikirim oleh pemanggil injector. Wire meneruskan parameter itu ke provider yang membutuhkan.

**Pakai kalau:** nilai baru diketahui saat runtime, misalnya dari flag command line atau config yang sudah dibaca di `main`.

**Hati-hati:** parameter yang tidak dipakai provider mana pun membuat kode lebih sulit dibaca. Hanya tambahkan yang benar-benar dibutuhkan.

```go
func InitializeClient(
	t Timeout,
) *http.Client {
	wire.Build(NewHTTPClient)
	return nil
}

// wire_gen.go:
// client := NewHTTPClient(t)
```

#### wire.InterfaceValue

Seperti `wire.Value`, tapi nilainya disediakan sebagai **interface**. Di sini `os.Stdout` disediakan sebagai `io.Writer` untuk `NewLogger(w io.Writer)`.

**Pakai kalau:** provider butuh interface dan kamu ingin memberi nilai tetap, misalnya `os.Stdout` untuk log.

**Hati-hati:** `wire.Value(os.Stdout)` hanya menyediakan `*os.File`, bukan `io.Writer`. Hasilnya `no provider found for io.Writer`, diikuti `needed by *log/slog.Logger in provider "NewLogger"`.

```go
wire.InterfaceValue(
	new(io.Writer),
	os.Stdout,
)

// wire_gen.go:
// writer := _wireFileValue
// ...
// var (
// 	_wireFileValue = os.Stdout
// )
```

</div>

**Rekomendasi:** `wire.Value` untuk konstanta, provider fungsi untuk nilai dari env, `wire.InterfaceValue` kalau yang dibutuhkan interface. Detail di [Struct Provider, Value & FieldsOf](#wire--struct-value).

## Bagian dari config

**Kegunaan:** config dibaca sekali dari file atau env, lalu setiap constructor hanya menerima bagian yang dia butuhkan (`DatabaseConfig` untuk database, `ServerConfig` untuk server).

**Input:** `LoadConfig() (*Config, error)` dari tipe di atas.

<div class="versions">

#### Seluruh *Config

Setiap constructor menerima `*Config` utuh dan mengambil field yang dia perlu sendiri.

**Pakai kalau:** aplikasi sangat kecil dengan config yang sedikit.

**Hati-hati:** setiap constructor bergantung pada seluruh config. Untuk test `NewDB`, kamu harus membuat `Config` lengkap, padahal hanya `DSN` yang dipakai.

```go
func NewDB(
	cfg *Config,
) (*sql.DB, func(), error) {
	// pakai cfg.Database.DSN
	...
}

// wire_gen.go:
// config, err := LoadConfig()
// ...
// db, cleanup, err := NewDB(config)
```

#### wire.FieldsOf ★

`wire.FieldsOf(new(*Config), "Database", "Server")` menjadikan field `Database` dan `Server` sebagai provider.

- Pakai `new(*Config)` karena `LoadConfig` mengembalikan `*Config`. Kalau provider mengembalikan nilai, pakai `new(Config)`.
- Dari `*Config`, Wire juga bisa menyediakan pointer ke field (`*DatabaseConfig`), hasilnya `databaseConfig := &config.Database`.

**Pakai kalau:** cara standar. Constructor tetap menerima tipe kecil (`DatabaseConfig`) dan mudah di-test.

**Hati-hati:** nama field ditulis sebagai string. Setelah mengganti nama field, ubah string-nya dan jalankan `wire` lagi.

```go
wire.Build(
	LoadConfig,
	wire.FieldsOf(
		new(*Config),
		"Database",
		"Server",
	),
	NewDB, UserSet, NewServer,
)

// wire_gen.go:
// serverConfig := config.Server
// databaseConfig := config.Database
```

#### Provider kecil per field

Fungsi kecil yang mengambil satu field. Hasilnya sama dengan `FieldsOf`, hanya ditulis manual.

**Pakai kalau:** nilainya perlu diolah dulu, misalnya memberi nilai default kalau field kosong.

**Hati-hati:** satu fungsi untuk setiap field. Kalau hanya menyalin field, `FieldsOf` lebih pendek.

```go
func DatabaseConfigOf(
	cfg *Config,
) DatabaseConfig {
	return cfg.Database
}
func ServerConfigOf(
	cfg *Config,
) ServerConfig {
	return cfg.Server
}

// wire_gen.go:
// serverConfig := ServerConfigOf(config)
// databaseConfig :=
//   DatabaseConfigOf(config)
```

</div>

**Rekomendasi:** `wire.FieldsOf` untuk memecah config, provider kecil kalau perlu logika. Detail di [Struct Provider, Value & FieldsOf](#wire--struct-value).

## Tipe yang sama

**Kegunaan:** menangani dua nilai dengan tipe Go yang sama, misalnya host dan port (`string`), atau database primary dan replica (`*sql.DB`). Wire memilih berdasarkan tipe, jadi tipenya harus dibuat berbeda.

<div class="versions">

#### Dua parameter string (ditolak)

Wire tidak bisa membedakan dua `string`, jadi provider ini langsung ditolak.

**Pakai kalau:** jangan. Kartu ini menunjukkan pesan error yang akan kamu lihat.

**Hati-hati:**

- Provider dengan dua parameter `string`: `provider has multiple parameters of type string`.
- Injector dengan dua parameter `string`: `multiple bindings for string`, dengan `current: <- argument port to injector function InitializeServer` dan `previous: <- argument host ...`.
- Dua provider yang sama-sama mengembalikan `*sql.DB`: `multiple bindings for *database/sql.DB`.

```go
func NewServer(
	host string,
	port string,
) *http.Server { ... }

// wire: provider has multiple parameters of
// type string
```

#### Named type ★

Buat tipe baru dari `string`: `Host` dan `Port`. Bagi Wire, keduanya tipe yang berbeda.

**Pakai kalau:** nilai sederhana (string, int, durasi) yang punya arti berbeda.

**Hati-hati:** konversi saat memakai nilainya, misalnya `string(host)`.

```go
type Host string
type Port string

func NewServer(
	host Host,
	port Port,
) *http.Server { ... }

// wire_gen.go:
// server := NewServer(host, port)
```

#### Struct pembungkus ★

Bungkus `*sql.DB` dalam struct baru: `PrimaryDB` dan `ReplicaDB`. Method `*sql.DB` tetap bisa dipanggil langsung karena embedding.

- Cleanup kedua koneksi tetap rapi: kalau `NewReplicaDB` gagal, `cleanup()` dari primary dipanggil dulu.

**Pakai kalau:** dua koneksi atau client dengan tipe yang sama (database primary/replica, dua client Redis).

**Hati-hati:** saat memanggil fungsi yang butuh `*sql.DB` asli, kirim field-nya: `w.DB`.

```go
type PrimaryDB struct{ *sql.DB }
type ReplicaDB struct{ *sql.DB }

func NewPrimaryDB() (
	PrimaryDB,
	func(),
	error,
) { ... }
func NewReplicaDB() (
	ReplicaDB,
	func(),
	error,
) { ... }
func NewUserRepo(
	w PrimaryDB,
	r ReplicaDB,
) *UserRepo { ... }

// wire_gen.go:
// primaryDB, cleanup, err := NewPrimaryDB()
// ...
// replicaDB, cleanup2, err :=
//   NewReplicaDB()
// if err != nil {
// 	cleanup()
// 	return nil, nil, err
// }
// userRepo := NewUserRepo(primaryDB,
//   replicaDB)
```

#### Satu struct options

Gabungkan nilai-nilai yang tipenya sama ke dalam satu struct, lalu kirim struct itu sebagai satu parameter.

**Pakai kalau:** nilai-nilai itu selalu dipakai bersama, seperti host dan port server.

**Hati-hati:** struct `ServerOptions` sendiri hanya boleh ada satu di graph. Kalau ada dua server, buat dua tipe options.

```go
type ServerOptions struct {
	Host string
	Port string
}

func NewServer(
	opt ServerOptions,
) *http.Server { ... }

// wire_gen.go:
// server := NewServer(opt)
```

</div>

**Rekomendasi:** named type untuk nilai sederhana, struct pembungkus untuk koneksi. Detail di [Tipe Kembar, Pesan Error & Ringkasan Syntax](#wire--kesalahan-checklist).

## Generate & cek

**Kegunaan:** membuat `wire_gen.go` dari file injector, membuatnya ulang setelah provider berubah, dan memastikan di CI bahwa `wire_gen.go` tidak ketinggalan.

<div class="versions">

#### File injector dengan build tag ★

File injector diawali `//go:build wireinject`. Artinya file ini hanya dibaca oleh `wire`, tidak ikut di-build oleh `go build`.

- `wire_gen.go` yang dibuat Wire diawali `//go:build !wireinject`, kebalikannya. Jadi selalu hanya satu versi `InitializeServer` yang di-compile.
- Sebelum `wire` pertama kali dijalankan, `go build` gagal dengan `undefined: app.InitializeServer`.

**Pakai kalau:** selalu. Biasanya file ini bernama `wire.go`.

**Hati-hati:** tanpa build tag, `go build` gagal: `InitializeServer redeclared in this block` dan `other declaration of InitializeServer`.

```go
//go:build wireinject

package app

import "github.com/google/wire"

func InitializeServer(
	dbCfg DatabaseConfig,
	srvCfg ServerConfig,
) (*http.Server, func(), error) {
	wire.Build(NewDB, UserSet, NewServer)
	return nil, nil, nil
}
```

#### wire

Jalankan `wire` di folder package yang berisi injector. Wire menulis `wire_gen.go` di folder yang sama.

- Header file: `// Code generated by Wire. DO NOT EDIT.`, lalu `//go:generate go run -mod=mod github.com/google/wire/cmd/wire` dan `//go:build !wireinject`.

**Pakai kalau:** pertama kali membuat injector, atau saat mengerjakan satu package saja.

**Hati-hati:** jangan edit `wire_gen.go` dengan tangan. Perubahan hilang saat `wire` dijalankan lagi.

```bash
go install github.com/google/wire/cmd/wire@latest

cd internal/app
wire
# wire: example.com/myapp/internal/app:
# wrote .../internal/app/wire_gen.go
```

#### wire ./...

Dari root module, `wire ./...` memproses semua package yang punya injector sekaligus.

**Pakai kalau:** ada beberapa package dengan injector (server, worker, CLI).

**Hati-hati:** kalau satu package gagal, pesannya diakhiri `wire: at least one generate failure`. Baca baris di atasnya untuk package dan baris yang salah.

```bash
wire ./...
```

#### go generate ./... ★

`wire_gen.go` berisi baris `//go:generate`, jadi `go generate ./...` menjalankan Wire lagi untuk semua package.

**Pakai kalau:** setiap kali provider atau injector berubah. Tim tidak perlu ingat perintah khusus Wire.

**Hati-hati:** baris `//go:generate` baru ada setelah `wire` dijalankan pertama kali. Untuk injector baru, jalankan `wire` sekali dulu.

```bash
go generate ./...
```

#### wire check ./...

Memeriksa apakah injector valid (semua provider ada, tidak ada yang bentrok) tanpa menulis file.

- Kalau injector rusak: `inject InitializeServer: no provider found for *net/http.Server, output of injector`, lalu exit code 1.
- `wire show ./app` menampilkan isi setiap set dan daftar injector, berguna untuk mencari provider.

**Pakai kalau:** ingin cek cepat apakah graph masih benar.

**Hati-hati:** `wire check` **tidak** mendeteksi `wire_gen.go` yang ketinggalan. Setelah tanda tangan `NewUserHandler` diubah, `wire check` tetap exit 0, padahal `go build` gagal dengan `not enough arguments in call to NewUserHandler`.

```bash
wire check ./...
```

#### wire diff ./... ★

Membandingkan `wire_gen.go` yang ada dengan hasil generate baru. Exit code 1 kalau berbeda, 0 kalau sama.

Contoh output saat `NewUserHandler` mendapat parameter baru:

- `-	userHandler := NewUserHandler(userService)`
- `+	userHandler := NewUserHandler(userService, srvCfg)`

**Pakai kalau:** di CI, supaya pull request yang lupa menjalankan `go generate` langsung gagal.

**Hati-hati:** `wire diff` hanya membandingkan, tidak memperbaiki. Jalankan `go generate ./...` lalu commit `wire_gen.go`.

```bash
wire diff ./... || {
  echo "jalankan go generate ./...";
  exit 1;
}
```

</div>

**Rekomendasi:** `go generate ./...` setiap provider berubah, `wire diff ./...` di CI. Commit `wire_gen.go` ke repository. Detail di [Apa itu Wire & Dependency Injection](#wire--pengantar) dan [Tipe Kembar, Pesan Error & Ringkasan Syntax](#wire--kesalahan-checklist).

## Testing

**Kegunaan:** mengetes service dan handler dengan repository palsu (fake), dengan atau tanpa Wire.

**Input:** `FakeUserRepository` = struct palsu dengan method `FindByID`, `NewFakeUserRepository() *FakeUserRepository`.

<div class="versions">

#### Unit test langsung tanpa Wire ★

Wire hanya membuat kode yang memanggil constructor. Di test, panggil constructor sendiri dengan fake.

**Pakai kalau:** hampir semua unit test. Kode test jelas dan tidak perlu `wire_gen.go` tambahan.

**Hati-hati:** kalau constructor punya banyak dependency, test jadi panjang. Itu tanda constructor terlalu besar, bukan tanda harus pakai Wire di test.

```go
func TestUserService(t *testing.T) {
	svc := NewUserService(
		NewFakeUserRepository(),
	)
	// ... panggil svc dan cek hasilnya
}
```

#### Injector test dengan parameter

Injector khusus test yang menerima `UserRepository` sebagai parameter. Wire membangun sisanya.

**Pakai kalau:** ingin test integrasi handler + service dengan fake yang dibuat di dalam test.

**Hati-hati:** injector ini tetap butuh build tag `wireinject` dan `wire_gen.go` sendiri seperti injector biasa.

```go
func InitializeTestHandler(
	repo UserRepository,
) *UserHandler {
	wire.Build(
		NewUserService,
		NewUserHandler,
	)
	return nil
}

// wire_gen.go:
// userService := NewUserService(repo)
```

#### Set test dengan Bind lain

Set terpisah yang mengikat `UserRepository` ke `*FakeUserRepository`, bukan ke implementasi asli.

**Pakai kalau:** banyak test yang butuh graph yang sama dengan fake.

**Hati-hati:** jangan gabungkan `UserSet` dengan `Bind` baru untuk menimpanya. Wire tidak mengizinkan override: `multiple bindings for app.UserRepository`, dengan `previous:` menunjuk `provider set "UserSet"`. Buat set test sendiri tanpa `UserSet`.

```go
var TestSet = wire.NewSet(
	NewFakeUserRepository,
	wire.Bind(
		new(UserRepository),
		new(*FakeUserRepository),
	),
	NewUserService,
	NewUserHandler,
)

// wire_gen.go:
// fakeUserRepository :=
//   NewFakeUserRepository()
// userService :=
//   NewUserService(fakeUserRepository)
```

</div>

**Rekomendasi:** unit test tanpa Wire. Pakai injector test hanya untuk test integrasi yang butuh graph lengkap. Detail di [Binding Interface](#wire--binding-interface) dan [Template Simple](#wire--template-simple).
