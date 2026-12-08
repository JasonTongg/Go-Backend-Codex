Sejauh ini semua provider adalah fungsi yang kamu tulis sendiri. Tapi ada beberapa kasus yang sering muncul, dan menulis fungsi untuk kasus itu terasa membuang waktu. Untuk itu Wire menyediakan beberapa **penanda** (fungsi khusus di dalam `wire.Build` atau `wire.NewSet`):

| Penanda | Masalah yang diselesaikan |
| --- | --- |
| `wire.Struct` | constructor yang isinya cuma memindahkan parameter ke field struct |
| `wire.Value`, `wire.InterfaceValue` | butuh nilai tetap, misalnya timeout 5 detik |
| `wire.FieldsOf` | butuh satu bagian dari struct besar, misalnya bagian `Database` dari config |

## `wire.Struct`: struct provider tanpa constructor

Banyak constructor isinya hanya memindahkan parameter ke field, tidak ada logika lain. `wire.Struct` membuat Wire mengisi field-field itu sendiri, jadi constructor-nya tidak perlu ditulis.

```go
type Handlers struct {
	User  *UserController
	Order *OrderController
}

// tanpa wire.Struct, harus menulis:
// func NewHandlers(u *UserController, o *OrderController) *Handlers { ... }

var Set = wire.NewSet(
	NewUserController,
	NewOrderController,
	wire.Struct(new(Handlers), "User", "Order"), // isi field yang disebut
)
```

Kamu menyebut nama field yang mau diisi (`"User"`, `"Order"`). Kalau mau semua field diisi, pakai `"*"`:

```go
wire.Struct(new(Handlers), "*") // isi SEMUA field
```

Kode yang dihasilkan Wire kira-kira seperti ini:

```go
handlers := &Handlers{
	User:  userController,
	Order: orderController,
}
```

Hal yang perlu diketahui:

- **Menyediakan dua tipe sekaligus.** `wire.Struct(new(S), ...)` menyediakan `S` dan `*S` (versi pointer). Injector boleh meminta yang mana saja.
- **Field yang tidak disebut dibiarkan kosong** (zero value).
- **Setiap field yang diisi harus punya provider** untuk tipenya. Dan tidak boleh ada dua field bertipe sama yang diisi, karena Wire memilih berdasarkan tipe.

### Mengecualikan field dengan tag `wire:"-"`

Kadang ada field yang tidak boleh diisi Wire, misalnya `sync.Mutex` (pengunci untuk akses bersamaan). Beri tag `wire:"-"`:

```go
type UserService struct {
	Repo  UserRepository
	Cache *redis.Client
	mu    sync.Mutex `wire:"-"` // tidak diisi Wire walaupun memakai "*"
}

wire.Struct(new(UserService), "*")
```

Dengan `"*"`, Wire mengisi `Repo` dan `Cache`, tapi melewati `mu`.

**Catatan:** menyebut field ber-tag `wire:"-"` secara langsung, misalnya `wire.Struct(new(UserService), "mu")`, adalah error.

### Pola "options struct"

Masalahnya: constructor dengan banyak parameter, misalnya `NewOrderService(db, cache, logger, clock)`. Setiap kali ada dependency baru, signature fungsinya berubah.

Panduan resmi Wire menyarankan: kumpulkan semua dependency dalam satu struct, lalu biarkan Wire mengisinya dengan `wire.Struct`:

```go
type ServiceDeps struct {
	DB     *sql.DB
	Cache  *redis.Client
	Logger *slog.Logger
	Clock  Clock
}

func NewOrderService(d ServiceDeps) *OrderService { ... }

var Set = wire.NewSet(
	wire.Struct(new(ServiceDeps), "*"),
	NewOrderService,
)
```

Sekarang, kalau ada dependency baru, cukup tambah satu field di `ServiceDeps`. Signature `NewOrderService` tidak berubah.

## `wire.Value`: nilai tetap

Kadang yang dibutuhkan bukan hasil fungsi, tapi nilai tetap. Contohnya timeout 5 detik untuk HTTP client. Daripada menulis provider `func NewTimeout() Timeout { return ... }`, pakai `wire.Value`:

```go
type Timeout time.Duration

func InitializeClient() *http.Client {
	wire.Build(
		wire.Value(Timeout(5*time.Second)),
		NewHTTPClient, // butuh Timeout
	)
	return nil
}
```

Kenapa ada tipe `Timeout` sendiri, bukan langsung `time.Duration`? Karena Wire memilih berdasarkan tipe. Tipe khusus membuat jelas bahwa nilai ini adalah timeout, dan tidak bentrok dengan `time.Duration` lain di aplikasi.

Hasil generate:

```go
func InitializeClient() *http.Client {
	timeout := _wireTimeoutValue
	client := NewHTTPClient(timeout)
	return client
}

var (
	_wireTimeoutValue = Timeout(5 * time.Second)
)
```

Hal yang perlu diketahui:

- **Dihitung sekali saja.** Ekspresi di `wire.Value` disalin ke variabel level package (lihat `_wireTimeoutValue`), dan dihitung **satu kali** saat package dimuat.
- **Tidak boleh memanggil fungsi atau membaca dari channel.** `wire.Value(time.Now())` atau `wire.Value(os.Getenv("X"))` ditolak dengan error `argument to Value is too complex`. Untuk nilai seperti itu, tulis provider biasa.

## `wire.InterfaceValue`: nilai untuk tipe interface

Masalahnya: `wire.Value(os.Stdin)` menyediakan tipe aslinya, yaitu `*os.File`. Kalau provider butuh `io.Reader` (interface), Wire tidak akan mencocokkannya. Pakai `wire.InterfaceValue` untuk menyediakan nilai sebagai interface:

```go
func InitializeApp() *App {
	wire.Build(
		wire.InterfaceValue(new(io.Reader), os.Stdin),
		wire.InterfaceValue(new(io.Writer), os.Stdout),
		NewApp, // butuh io.Reader dan io.Writer
	)
	return nil
}
```

Artinya: "sediakan `os.Stdin` sebagai `io.Reader`, dan `os.Stdout` sebagai `io.Writer`".

## `wire.FieldsOf`: field struct sebagai provider

Masalahnya: kamu punya satu provider yang mengembalikan struct besar, misalnya `Config` yang berisi bagian `Database`, `Server`, dan `Redis`. Tapi `NewDB` hanya butuh bagian `Database`, dan `NewServer` hanya butuh bagian `Server`.

Daripada memberi seluruh config ke setiap constructor, `wire.FieldsOf` memecah struct itu: setiap field yang disebut menjadi provider sendiri.

```go
type Config struct {
	Database DatabaseConfig
	Server   ServerConfig
	Redis    RedisConfig
}

func LoadConfig() (*Config, error) { ... }

func NewDB(c DatabaseConfig) (*sql.DB, error)       { ... }
func NewServer(c ServerConfig, h http.Handler) *http.Server { ... }

func InitializeServer() (*http.Server, error) {
	wire.Build(
		LoadConfig,
		wire.FieldsOf(new(*Config), "Database", "Server"),
		NewDB,
		NewServer,
		// ...
	)
	return nil, nil
}
```

Hasil generate:

```go
config, err := LoadConfig()
if err != nil {
	return nil, err
}
databaseConfig := config.Database
serverConfig := config.Server
```

Hal yang perlu diketahui:

- **Argumen pertama mengikuti tipe yang dikembalikan provider.** `LoadConfig` mengembalikan `*Config`, jadi ditulis `new(*Config)`. Kalau provider mengembalikan `Config` (bukan pointer), tulis `new(Config)`.
- **Bonus pointer.** Kalau provider menyediakan pointer ke struct (`new(*Config)`), Wire juga menyediakan pointer ke field-nya (misalnya `*DatabaseConfig`).
- **Kenapa berguna:** constructor hanya menerima bagian yang benar-benar dibutuhkan. `NewDB` tidak perlu tahu ada config Redis atau Server.

## Ringkasan

| Penanda | Menyediakan | Dipakai saat |
| --- | --- | --- |
| `wire.Struct(new(S), "A", "B")` | `S` dan `*S` | constructor hanya mengisi field |
| `wire.Struct(new(S), "*")` | `S` dan `*S` | isi semua field (kecuali `wire:"-"`) |
| `wire.Value(expr)` | tipe dari `expr` | nilai tetap tanpa pemanggilan fungsi |
| `wire.InterfaceValue(new(I), expr)` | interface `I` | nilai tetap sebagai interface |
| `wire.FieldsOf(new(S), "A")` | tipe field `A` | memecah struct config menjadi bagian |
