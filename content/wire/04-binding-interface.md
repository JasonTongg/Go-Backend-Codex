**Interface** di Go adalah daftar method yang harus dimiliki sebuah tipe, tanpa peduli tipe aslinya apa. Contoh: interface `UserRepository` hanya bilang "harus punya method `FindByID`". Struct apa pun yang punya method itu bisa dipakai sebagai `UserRepository`, entah yang membaca dari MySQL atau yang hanya menyimpan data di memori untuk test.

Kode yang rapi biasanya membuat service bergantung pada **interface**, bukan pada struct tertentu. Dengan begitu, isi repository bisa diganti tanpa mengubah service.

Masalahnya, Wire tidak bisa menebak struct mana yang harus dipakai untuk sebuah interface. Kamu harus memberi tahu Wire lewat **binding** dengan `wire.Bind`. Binding adalah aturan: "kalau ada yang butuh interface ini, berikan struct itu".

## Masalahnya

```go
type UserRepository interface {
	FindByID(ctx context.Context, id int) (User, error)
}

type UserRepositoryImpl struct{ db *sql.DB }

func NewUserRepository(db *sql.DB) *UserRepositoryImpl {
	return &UserRepositoryImpl{db: db}
}

// service butuh INTERFACE
func NewUserService(repo UserRepository) *UserServiceImpl {
	return &UserServiceImpl{repo: repo}
}
```

Lihat tipe-tipenya:

- `NewUserRepository` membuat `*UserRepositoryImpl` (struct).
- `NewUserService` butuh `UserRepository` (interface).

Kita tahu bahwa `*UserRepositoryImpl` bisa dipakai sebagai `UserRepository`. Tapi bagi Wire, itu **dua tipe yang berbeda**. Wire mencari provider yang return-nya persis `UserRepository`, tidak menemukannya, lalu error:

```text
inject InitializeServer: no provider found for app.UserRepository
needed by *app.UserServiceImpl in provider "NewUserService"
```

Pesan ini artinya: "tidak ada yang menyediakan `UserRepository`, padahal `NewUserService` membutuhkannya".

## `wire.Bind`

Solusinya, tambahkan binding:

```go
wire.Bind(new(UserRepository), new(*UserRepositoryImpl))
//        └─ pointer ke interface   └─ pointer ke tipe yang disediakan provider
```

Artinya: "kalau ada yang butuh `UserRepository`, berikan nilai `*UserRepositoryImpl`".

Biasanya binding ditaruh di provider set, bersebelahan dengan provider-nya:

```go
var userSet = wire.NewSet(
	NewUserRepository,                                       // menyediakan *UserRepositoryImpl
	wire.Bind(new(UserRepository), new(*UserRepositoryImpl)), // UserRepository ← *UserRepositoryImpl
	NewUserService,
)
```

Sekarang alurnya lengkap: `NewUserRepository` membuat `*UserRepositoryImpl` → binding meneruskannya sebagai `UserRepository` → `NewUserService` menerimanya.

Aturan menulis `wire.Bind`:

- **Argumen pertama:** `new(NamaInterface)`, yaitu pointer ke interface. `new(...)` di sini hanya cara menyebut tipe ke Wire.
- **Argumen kedua:** pointer ke tipe yang **benar-benar dikembalikan** provider.
  - Provider mengembalikan `*UserRepositoryImpl` → tulis `new(*UserRepositoryImpl)` (pointer ke pointer, jadi ada `*` di dalam).
  - Provider mengembalikan `UserRepositoryImpl` (bukan pointer) → tulis `new(UserRepositoryImpl)`.
- **Provider untuk struct-nya harus ada** di set yang sama atau di `wire.Build` yang sama. Binding hanya meneruskan, tidak membuat nilai.
- **Struct-nya wajib punya semua method interface.** Kalau tidak, Wire memberi error `... does not implement ...`.

## Kenapa provider sebaiknya mengembalikan struct, bukan interface

Di Go ada prinsip *accept interfaces, return structs*: parameter fungsi sebaiknya interface, tapi return-nya struct. Prinsip ini cocok dengan Wire:

```go
// ✔ return struct konkret, binding diatur di provider set
func NewUserRepository(db *sql.DB) *UserRepositoryImpl

// ✘ return interface langsung
func NewUserRepository(db *sql.DB) UserRepository
```

Kalau provider langsung mengembalikan interface, memang tidak perlu `wire.Bind`. Tapi ada kerugiannya:

- Nilai itu hanya tersedia sebagai interface tersebut. Tidak bisa sekaligus tersedia sebagai struct aslinya, atau sebagai interface lain.
- Akibatnya, struct yang sama tidak bisa dipakai untuk beberapa interface. Misalnya `*UserRepositoryImpl` punya method untuk membaca **dan** menulis, jadi cocok untuk interface `UserReader` maupun `UserWriter`.

Kalau provider mengembalikan struct, satu struct bisa di-bind ke beberapa interface sekaligus:

```go
wire.NewSet(
	NewUserRepository,
	wire.Bind(new(UserReader), new(*UserRepositoryImpl)),
	wire.Bind(new(UserWriter), new(*UserRepositoryImpl)),
)
```

Wire memanggil `NewUserRepository` **sekali saja**. Nilai yang sama lalu dikirim ke semua yang butuh `UserReader` atau `UserWriter`.

## Interface dari standard library

Cara yang sama berlaku untuk interface bawaan Go. Contoh: router `*httprouter.Router` dipakai sebagai `http.Handler`, karena server HTTP hanya butuh sesuatu yang bisa menangani request.

```go
wire.Build(
	NewRouter,                                            // *httprouter.Router
	wire.Bind(new(http.Handler), new(*httprouter.Router)),
	NewServer,                                            // butuh http.Handler
)
```

Contoh lain: `wire.Bind(new(io.Writer), new(*os.File))`, `wire.Bind(new(io.Reader), new(*bytes.Buffer))`.

## Mengganti implementasi

Inilah manfaat utama interface + binding: kamu bisa mengganti isi repository tanpa menyentuh service sama sekali. Contohnya, satu repository yang benar-benar memakai MySQL, dan satu lagi yang hanya menyimpan data di memori (cocok untuk test, karena tidak butuh database).

```go
var mysqlSet = wire.NewSet(
	NewMySQLUserRepository,
	wire.Bind(new(UserRepository), new(*MySQLUserRepository)),
)

var memorySet = wire.NewSet(
	NewMemoryUserRepository,
	wire.Bind(new(UserRepository), new(*MemoryUserRepository)),
)

// injector production pakai mysqlSet, injector test pakai memorySet
```

`UserService` tetap sama persis. Yang berubah hanya set mana yang dimasukkan ke `wire.Build`.

**Catatan:** kalau sebuah binding tidak dipakai oleh siapa pun di injector, Wire memberi error `unused interface binding to type …`.

**Gampangnya:** provider membuat struct, `wire.Bind` memberi tahu Wire bahwa struct itu boleh dipakai sebagai interface tertentu.
