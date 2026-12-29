Bab terakhir ini membahas masalah yang paling sering muncul saat memakai Wire:

1. dua dependency dengan tipe yang sama,
2. cara membaca pesan error Wire,
3. provider variadic dan lupa generate ulang,
4. testing,
5. checklist dan ringkasan syntax.

## Dua dependency dengan tipe yang sama

Ingat, Wire mencocokkan **berdasarkan tipe**, bukan nama parameter. Akibatnya, dua nilai bertipe sama tidak bisa dibedakan. Contoh: `host` dan `port` sama-sama `string`.

```go
func NewServer(host string, port string) *Server // ✘ Wire tidak tahu string mana yang mana
```

```text
provider has multiple parameters of type string
```

Bagi Wire, `NewServer` hanya butuh "string" dan "string". Wire tidak tahu string mana yang host dan mana yang port.

**Solusi 1: buat tipe baru (named type).** Ini cara yang disarankan dokumentasi Wire. Kamu memberi "label" berbeda untuk setiap nilai, supaya tipenya berbeda.

```go
type Host string
type Port string

func NewHost(cfg *Config) Host { return Host(cfg.Server.Host) }
func NewPort(cfg *Config) Port { return Port(cfg.Server.Port) }

func NewServer(host Host, port Port) *Server { ... }
```

Sekarang `Host` dan `Port` adalah dua tipe berbeda, jadi Wire bisa membedakannya.

Contoh lain: dua koneksi database, satu untuk menulis (primary) dan satu untuk membaca (replica). Keduanya `*sql.DB`, jadi dibungkus dengan struct yang namanya berbeda:

```go
type PrimaryDB struct{ *sql.DB }
type ReplicaDB struct{ *sql.DB }

func NewPrimaryDB(cfg DatabaseConfig) (PrimaryDB, func(), error) { ... }
func NewReplicaDB(cfg DatabaseConfig) (ReplicaDB, func(), error) { ... }

func NewUserRepository(w PrimaryDB, r ReplicaDB) *UserRepositoryImpl { ... }
```

Karena `*sql.DB` di-embed (ditaruh tanpa nama field), struct ini tetap bisa dipakai seperti `*sql.DB` biasa, misalnya `w.QueryContext(...)`.

**Solusi 2: kirim struct config.** Daripada beberapa `string` terpisah, provider menerima satu struct config yang berisi semuanya (lihat `wire.FieldsOf` di bab Struct Provider, Value & FieldsOf).

## Membaca pesan error

Pesan error Wire kadang terlihat menakutkan, tapi polanya sedikit. Cari pesan yang mirip di kolom pertama:

| Pesan | Artinya | Perbaikan |
| --- | --- | --- |
| `no provider found for X` + `needed by Y in provider "NewY"` | `NewY` butuh `X` tapi tidak ada yang menyediakan | tambah provider `X`, atau `wire.Bind` kalau `X` interface |
| `multiple bindings for X` + `current:` / `previous:` | dua sumber menyediakan `X` (provider, parameter injector, atau set yang dobel) | hapus salah satu, atau buat named type |
| `unused provider "pkg.NewX"` | provider di `wire.Build` tidak dibutuhkan hasil akhir | hapus dari `wire.Build` |
| `unused provider set "XSet"` | seluruh isi set tidak terpakai | hapus set dari `wire.Build` |
| `unused interface binding to type X` | `wire.Bind` untuk interface yang tidak dipakai siapa pun | hapus binding |
| `cycle for X` | lingkaran: A butuh B, B butuh A | pecah dependency, biasanya dengan interface yang lebih kecil |
| `X does not implement Y` | tipe di `wire.Bind` tidak punya semua method interface | cek method dan receiver (pointer vs value) |
| `provider for X returns error but injection not allowed to fail` | injector tidak punya return `error` | tambah `error` di return injector |
| `... returns cleanup but injection does not return cleanup function` | injector tidak punya return `func()` | tambah `func()` di return injector |
| `argument to Value is too complex` | `wire.Value` berisi pemanggilan fungsi | ganti dengan provider |
| `undefined: InitializeX` saat `go build` | `wire_gen.go` belum dibuat | jalankan `wire` |
| `InitializeX redeclared` | file injector tidak punya build tag `wireinject` | tambah `//go:build wireinject` di baris pertama |

Dua yang paling sering:

- **`no provider found`**: ada bahan yang kurang. Baca bagian `needed by` untuk tahu siapa yang butuh.
- **`multiple bindings`**: ada bahan yang dobel. Baca bagian `current:` dan `previous:` untuk tahu dua sumbernya di mana.

## Provider variadic

**Variadic** adalah parameter dengan `...`, artinya boleh diisi nol, satu, atau banyak nilai. Contohnya `validator.New(options ...validator.Option)`. Saat dipanggil manual, kamu boleh menulis `validator.New()` tanpa argumen.

Tapi Wire tidak mengenal "boleh kosong". Bagi Wire, `...validator.Option` sama dengan slice `[]validator.Option` biasa, dan slice itu **wajib** punya provider:

```go
// validator.New(options ...validator.Option) *validator.Validate
wire.Build(validator.New) // ✘ no provider found for []validator.Option
```

Solusinya, bungkus dengan provider sendiri yang tidak variadic:

```go
func NewValidator() *validator.Validate {
	return validator.New()
}
```

Cara yang sama berlaku untuk constructor library lain yang memakai pola *functional options* (`func New(opts ...Option)`).

## Lupa generate ulang

Wire **tidak** berjalan otomatis setiap kali kamu mengubah kode. Contoh kejadian:

1. Kamu menambah parameter `logger` ke `NewUserService`.
2. Kamu lupa menjalankan `wire`.
3. `wire_gen.go` masih memanggil `NewUserService` dengan parameter lama.
4. `go build` gagal dengan error compile biasa di `wire_gen.go`: `not enough arguments in call to NewX`.

```anim
{
  "title": "Lupa generate ulang: wire_gen.go masih memakai parameter lama",
  "layout": "flow",
  "nodes": [
    {"id": "prov", "label": "`NewUserService`", "sub": "+ parameter `logger`"},
    {"id": "w", "label": "`wire`", "sub": "lupa dijalankan"},
    {"id": "gen", "label": "`wire_gen.go`", "sub": "panggilan lama"},
    {"id": "b", "label": "`go build`"}
  ],
  "edges": [
    {"from": "prov", "to": "w", "dashed": true},
    {"from": "w", "to": "gen", "dashed": true},
    {"from": "gen", "to": "b"}
  ],
  "steps": [
    {"nodes": ["prov"], "text": "Kamu menambah parameter `logger` ke `NewUserService`."},
    {"nodes": ["w"], "edges": ["prov>w"], "text": "Kamu lupa menjalankan `wire`; Wire tidak berjalan otomatis setiap kali kode berubah."},
    {"nodes": ["gen"], "edges": ["w>gen"], "text": "`wire_gen.go` masih memanggil `NewUserService` dengan parameter lama."},
    {"nodes": ["b"], "edges": ["gen>b"], "text": "`go build` gagal dengan error compile biasa di `wire_gen.go`: `not enough arguments in call to NewX`."},
    {"nodes": ["w"], "text": "Jalankan `wire` lagi, atau `go generate ./...`, supaya `wire_gen.go` sesuai kode terbaru."}
  ]
}
```

Kalau melihat error seperti ini di `wire_gen.go`, hampir pasti kamu lupa generate ulang. Kebiasaan yang membantu:

```bash
go generate ./...   # menjalankan //go:generate di wire_gen.go
wire diff ./...     # di CI: gagal kalau wire_gen.go tidak sesuai kode terbaru
```

## Testing

Kabar baiknya: provider adalah fungsi biasa. Jadi **unit test tidak butuh Wire sama sekali**. Panggil constructor langsung, dan kirim dependency palsu:

```go
func TestUserService(t *testing.T) {
	repo := &fakeUserRepository{}
	svc := service.NewUserService(repo, validator.New())
	// ...
}
```

Inilah manfaat DI yang dijelaskan di bab pertama: karena `UserService` menerima repository dari luar, kita bisa memberinya repository palsu tanpa database.

Untuk **test integrasi** yang butuh hampir seluruh aplikasi tapi dengan sebagian dependency palsu, buat injector khusus test. Ada dua cara:

**Cara A: kirim dependency palsu lewat parameter injector.**

```go
//go:build wireinject

func InitializeTestServer(repo repository.UserRepository) *http.Server {
	wire.Build(service.NewUserService, controller.NewUserController, NewRouter, NewServer)
	return nil
}
```

Repository datang dari parameter, jadi test bisa mengirim repository palsu. Sisanya (service, controller, router, server) tetap dirakit Wire seperti biasa.

**Cara B: buat set khusus test yang memakai binding lain.**

```go
var testSet = wire.NewSet(
	NewFakeUserRepository,
	wire.Bind(new(repository.UserRepository), new(*FakeUserRepository)),
	service.NewUserService,
)
```

Di sini binding-nya diarahkan ke `*FakeUserRepository`, bukan ke repository sungguhan.

**Saran:** simpan injector khusus test di package terpisah (misalnya `internal/testwire`). Dengan begitu tidak tercampur dengan injector production, dan tidak mungkin ikut terpanggil dari `main`.

## Checklist

- [ ] Provider mengembalikan tipe konkret (struct), dan binding ke interface diatur dengan `wire.Bind`.
- [ ] Setiap tipe hanya punya satu provider. Nilai sejenis dibedakan dengan named type.
- [ ] Provider yang bisa gagal mengembalikan `error`, bukan `panic`.
- [ ] Resource (DB, Redis, file) mengembalikan cleanup, dan `main` memanggil `defer cleanup()`.
- [ ] File injector diawali `//go:build wireinject`.
- [ ] `wire_gen.go` di-commit dan dicek di CI dengan `wire diff` atau `wire check`.
- [ ] Unit test memanggil constructor langsung, tanpa Wire.

## Ringkasan syntax

| Kebutuhan | Syntax |
| --- | --- |
| install tool | `go install github.com/google/wire/cmd/wire@latest` |
| library | `go get github.com/google/wire` |
| tag file injector | `//go:build wireinject` |
| injector | `func Init() (*App, func(), error) { wire.Build(...); return nil, nil, nil }` |
| injector singkat | `func Init() *App { panic(wire.Build(...)) }` |
| generate | `wire` / `wire ./...` / `go generate ./...` |
| cek tanpa menulis | `wire check ./...` |
| cek di CI | `wire diff ./...` |
| lihat isi set | `wire show ./...` |
| kelompokkan provider | `var Set = wire.NewSet(NewA, NewB, OtherSet)` |
| interface → struct | `wire.Bind(new(Iface), new(*Impl))` |
| isi field struct | `wire.Struct(new(S), "A", "B")` / `wire.Struct(new(S), "*")` |
| abaikan field | `` field T `wire:"-"` `` |
| nilai tetap | `wire.Value(Timeout(5 * time.Second))` |
| nilai sebagai interface | `wire.InterfaceValue(new(io.Writer), os.Stdout)` |
| field jadi provider | `wire.FieldsOf(new(*Config), "Database", "Server")` |
| provider yang bisa gagal | `func NewX(...) (X, error)` |
| provider dengan cleanup | `func NewX(...) (X, func(), error)` |

Versi kartu, dengan beberapa cara menulis setiap bagian dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#wire--cheat-sheet).
