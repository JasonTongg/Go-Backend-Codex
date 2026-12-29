Wire (`github.com/google/wire`) adalah tool untuk **dependency injection** (DI) di Go. Wire bekerja dengan **code generation**: kamu menulis daftar constructor, lalu perintah `wire` membuatkan file Go biasa (`wire_gen.go`) yang memanggil constructor-constructor itu dengan urutan yang benar.

Kalau istilah "dependency injection" masih asing, tenang. Bagian di bawah menjelaskannya dari nol.

**Dipakai untuk:** merakit aplikasi yang punya banyak lapisan (config → database → repository → service → controller → router `*fiber.App`) tanpa menulis kode perakitan itu dengan tangan.

> **Status proyek:** repository `google/wire` sudah ditandai *no longer maintained* (tidak dirawat lagi) oleh Google. Tool-nya tetap berfungsi (versi terakhir v0.7.0) dan masih banyak dipakai. Hasil Wire adalah kode Go biasa, jadi aplikasi tidak butuh Wire saat berjalan. Kalau suatu hari Wire tidak dipakai lagi, `wire_gen.go` tinggal dirawat manual seperti kode biasa.

## Apa itu dependency dan dependency injection

**Dependency** artinya "sesuatu yang dibutuhkan sebuah kode supaya bisa bekerja". Contoh di aplikasi toko:

- `UserService` butuh `UserRepository` untuk membaca data user dari database.
- `UserRepository` butuh koneksi database (`*sql.DB`).
- Koneksi database butuh config (alamat, user, password).

Jadi `UserRepository` adalah dependency dari `UserService`, dan `*sql.DB` adalah dependency dari `UserRepository`.

Ada dua cara sebuah service mendapatkan dependency-nya:

| | Cara 1: bikin sendiri di dalam | Cara 2: diberi dari luar (DI) |
| --- | --- | --- |
| Gambaran | service membuat repository-nya sendiri di dalam constructor | repository dikirim lewat parameter constructor: `NewUserService(repo)` |
| Mau ganti ke repository palsu untuk test | susah, harus ubah kode service | gampang, kirim repository palsu saja |
| Mau pakai satu koneksi database bersama | susah, tiap bagian bisa membuat koneksi sendiri | gampang, satu koneksi dikirim ke semua yang butuh |

**Dependency injection** adalah cara 2: setiap bagian **menerima** apa yang dibutuhkannya lewat parameter, bukan membuatnya sendiri.

Analogi: seorang koki (service) tidak pergi belanja sendiri. Bahan masakan (repository, database) disiapkan dan diberikan kepadanya. Akibatnya, kalau mau mencoba resep dengan bahan lain (misalnya database palsu untuk test), kokinya tidak perlu diubah.

## Masalah yang diselesaikan Wire

DI punya satu konsekuensi: **harus ada yang membuat semua bagian dan menyambungkannya** dengan urutan yang benar. Biasanya ini dilakukan di `main.go`. Tanpa tool DI, isinya seperti ini:

```go
func main() {
	cfg := config.Load()
	db := database.NewDB(cfg)
	validate := validator.New()

	userRepo := repository.NewUserRepository(db)
	userService := service.NewUserService(userRepo, validate)
	userController := controller.NewUserController(userService)

	orderRepo := repository.NewOrderRepository(db)
	orderService := service.NewOrderService(orderRepo, userRepo, validate)
	orderController := controller.NewOrderController(orderService)

	router := app.NewRouter(userController, orderController)
	log.Fatal(router.Listen(cfg.Addr))
}
```

`app.NewRouter` mendaftarkan semua route lalu mengembalikan `*fiber.App`. Di Fiber, `*fiber.App` sudah sekaligus router dan server, jadi langsung dijalankan dengan `Listen`.

Perhatikan urutannya. `db` harus dibuat sebelum `userRepo`, `userRepo` sebelum `userService`, dan seterusnya. Ini seperti menyusun lego: bagian bawah harus dipasang dulu.

Masalahnya muncul saat aplikasi berkembang:

- Setiap kali satu constructor menambah parameter (misalnya `NewUserService` sekarang juga butuh logger), kode ini harus diubah manual.
- Dengan puluhan constructor, `main.go` jadi panjang dan mudah salah urut.

**Dengan Wire**, kamu cukup memberi daftar constructor. Wire menghitung sendiri siapa butuh apa, lalu menuliskan kode seperti di atas untukmu. Kamu tidak perlu mengatur urutannya.

## Konsep dasar

Empat istilah ini akan muncul terus di bab-bab berikutnya:

| Istilah | Artinya (versi sederhana) | Contoh |
| --- | --- | --- |
| **Provider** | fungsi biasa yang **membuat satu barang**. Parameternya adalah barang yang dibutuhkan (dependency), return-nya adalah barang yang dibuat. Bayangkan "pabrik kecil". | `func NewUserService(repo UserRepository) *UserService` membuat `*UserService`, butuh `UserRepository` |
| **Injector** | fungsi yang menghasilkan **barang jadi** (misalnya server). Kamu hanya menulis "kepala" fungsinya dan daftar provider dengan `wire.Build(...)`. **Isi** fungsinya ditulis oleh Wire. | `func InitializeServer() *fiber.App` |
| **Provider set** | **kumpulan provider** yang dikelompokkan dengan `wire.NewSet(...)`, supaya bisa dipakai ulang. Bayangkan satu kotak berisi beberapa pabrik. | satu set untuk semua provider bagian user |
| **Binding** | **aturan tambahan** untuk Wire, misalnya "kalau ada yang butuh interface `X`, berikan `*Y`" (`wire.Bind`). | "yang butuh `UserRepository`, beri `*UserRepositoryImpl`" |

Cara Wire mencocokkan: **berdasarkan tipe**, bukan nama parameter. Kalau sebuah provider butuh `*sql.DB`, Wire mencari provider lain yang return-nya `*sql.DB`. Nama parameternya (`db`, `conn`, atau apa pun) tidak berpengaruh.

Contoh alurnya untuk `UserService`:

```anim
{
  "title": "Wire menelusuri kebutuhan ke bawah, lalu memanggil provider dari bawah ke atas",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "svc", "label": "`NewUserService`", "sub": "`*UserService`"},
    {"id": "repo", "label": "`NewUserRepository`", "sub": "`UserRepository`"},
    {"id": "db", "label": "`NewDB`", "sub": "`*sql.DB`"},
    {"id": "cfg", "label": "`config.Load`", "sub": "config"}
  ],
  "edges": [
    {"from": "svc", "to": "repo", "label": "butuh"},
    {"from": "repo", "to": "db", "label": "butuh"},
    {"from": "db", "to": "cfg", "label": "butuh"},
    {"from": "cfg", "to": "db"},
    {"from": "db", "to": "repo"},
    {"from": "repo", "to": "svc"}
  ],
  "steps": [
    {"nodes": ["svc"], "text": "Yang diminta: `*UserService`, dibuat oleh provider `NewUserService`."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "butuh"}, "text": "`NewUserService` butuh `UserRepository`; Wire mencari provider yang return-nya bertipe itu."},
    {"nodes": ["db"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "butuh"}, "text": "`NewUserRepository` butuh `*sql.DB`, yang dibuat oleh `NewDB`."},
    {"nodes": ["cfg"], "edges": ["db>cfg"], "token": {"edge": "db>cfg", "label": "butuh"}, "text": "`NewDB` butuh config, dan `config.Load` tidak butuh apa-apa."},
    {"nodes": ["cfg"], "text": "Wire memanggil dari bawah ke atas, dimulai dari `config.Load`."},
    {"nodes": ["db"], "edges": ["cfg>db"], "token": {"edge": "cfg>db", "label": "config"}, "text": "Config diberikan ke `NewDB`."},
    {"nodes": ["repo"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "*sql.DB"}, "text": "`*sql.DB` diberikan ke `NewUserRepository`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "`UserRepository` diberikan ke `NewUserService`, dan `*UserService` jadi."}
  ]
}
```

## Wire vs cara DI lain

Wire bukan satu-satunya cara. Perbandingannya:

| | Wire | Uber `dig` / `fx` | Manual |
| --- | --- | --- | --- |
| Kapan dependency dirakit | saat generate kode (sebelum compile) | saat program jalan (memeriksa tipe saat runtime dengan reflection) | ditulis tangan |
| Kalau ada dependency yang kurang | ketahuan saat `wire` dijalankan | baru ketahuan saat aplikasi start | ketahuan saat compile |
| Hasil | kode Go biasa yang bisa dibaca | container di memori | kode Go biasa |
| Butuh langkah tambahan | ya, jalankan `wire` setiap ada perubahan | tidak | tidak |
| Cocok untuk | aplikasi menengah sampai besar | aplikasi besar dengan lifecycle (fx) | aplikasi kecil |

**Gampangnya:** untuk aplikasi kecil dengan lima sampai sepuluh constructor, merakit manual di `main.go` sering sudah cukup dan lebih sederhana. Wire mulai terasa manfaatnya saat constructor-nya banyak dan sering berubah.

## Install

Wire terdiri dari dua bagian: library (dipakai di kode) dan command line tool (dipakai untuk generate).

```bash
# 1. library: berisi fungsi penanda wire.Build, wire.NewSet, dll.
go get github.com/google/wire

# 2. command line tool untuk generate kode
go install github.com/google/wire/cmd/wire@latest
```

Pastikan folder `$(go env GOPATH)/bin` ada di `PATH` (supaya perintah `wire` bisa dipanggil dari terminal), lalu cek:

```bash
wire help
```

## Alur kerja

1. Tulis **provider** (constructor biasa).
2. Tulis **injector** di file dengan build tag `wireinject` (biasanya bernama `injector.go` atau `wire.go`).
3. Jalankan `wire` di folder package tersebut.
4. Wire membuat file `wire_gen.go`. File ini ikut di-commit, dan fungsi di dalamnya dipanggil dari `main`.
5. Setiap kali provider atau injector berubah, jalankan `wire` lagi (atau `go generate ./...`).

```anim
{
  "title": "Alur kerja Wire",
  "layout": "flow",
  "nodes": [
    {"id": "prov", "label": "provider", "sub": "constructor biasa"},
    {"id": "inj", "label": "injector", "sub": "`wireinject`"},
    {"id": "wire", "label": "`wire`"},
    {"id": "gen", "label": "`wire_gen.go`"},
    {"id": "main", "label": "`main`"}
  ],
  "edges": [
    {"from": "prov", "to": "inj"},
    {"from": "inj", "to": "wire"},
    {"from": "wire", "to": "gen"},
    {"from": "gen", "to": "main"}
  ],
  "steps": [
    {"nodes": ["prov"], "text": "Tulis provider, yaitu constructor biasa."},
    {"nodes": ["inj"], "edges": ["prov>inj"], "text": "Tulis injector di file dengan build tag `wireinject`, biasanya `injector.go` atau `wire.go`."},
    {"nodes": ["wire"], "edges": ["inj>wire"], "text": "Jalankan `wire` di folder package tersebut."},
    {"nodes": ["gen"], "edges": ["wire>gen"], "text": "Wire membuat file `wire_gen.go`, yang ikut di-commit."},
    {"nodes": ["main"], "edges": ["gen>main"], "text": "Fungsi di dalam `wire_gen.go` dipanggil dari `main`."},
    {"nodes": ["wire"], "text": "Setiap kali provider atau injector berubah, jalankan `wire` lagi (atau `go generate ./...`)."}
  ]
}
```

Detail setiap langkah ada di bab Provider & Injector.
