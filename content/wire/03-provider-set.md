Bayangkan aplikasi dengan 30 provider. Kalau semuanya ditulis satu per satu di `wire.Build`, daftarnya panjang sekali. Lebih repot lagi kalau ada dua injector (misalnya satu untuk server HTTP, satu untuk worker) yang memakai provider yang hampir sama: daftarnya harus ditulis dua kali.

Solusinya: **provider set**, yaitu kumpulan provider yang diberi nama dan dibuat dengan `wire.NewSet`. Bayangkan satu kotak berisi beberapa provider. Di `wire.Build`, kamu cukup menyebut nama kotaknya.

- Satu set bisa dipakai di beberapa injector.
- Satu set boleh berisi set lain.

## `wire.NewSet`

Contoh: semua provider repository dikumpulkan di package `repository`, dan semua provider service di package `service`.

```go
package repository

import "github.com/google/wire"

var Set = wire.NewSet(
	NewUserRepository,
	NewOrderRepository,
)
```

```go
package service

var Set = wire.NewSet(
	NewUserService,
	NewOrderService,
)
```

Di injector, cukup sebut nama set-nya. Satu baris `repository.Set` mewakili semua provider repository:

```go
func InitializeServer() (*http.Server, error) {
	wire.Build(
		config.Load,
		database.NewDB,
		repository.Set,
		service.Set,
		controller.Set,
		NewRouter,
		NewServer,
	)
	return nil, nil
}
```

Kalau nanti ada repository baru, kamu cukup menambahkannya ke `repository.Set`. Injector-nya tidak perlu diubah.

## Set di dalam set

Set boleh berisi set lain. Contoh: satu set per fitur (user, order), lalu satu set besar `AppSet` yang menggabungkan semuanya.

```go
var UserSet = wire.NewSet(
	repository.NewUserRepository,
	service.NewUserService,
	controller.NewUserController,
)

var OrderSet = wire.NewSet(
	repository.NewOrderRepository,
	service.NewOrderService,
	controller.NewOrderController,
)

var AppSet = wire.NewSet(
	UserSet,
	OrderSet,
	NewRouter,
)
```

Isi `wire.NewSet` boleh dicampur: provider, set lain, `wire.Bind`, `wire.Struct`, `wire.Value`, `wire.InterfaceValue`, dan `wire.FieldsOf`. (Semua ini dibahas di bab-bab berikutnya.)

## Aturan provider set

- **Set harus dideklarasikan di level package**, yaitu di luar fungsi: `var X = wire.NewSet(...)`. Tidak boleh di dalam fungsi.
- **Set boleh "belum lengkap".** Misalnya `repository.Set` butuh `*sql.DB`, tapi `*sql.DB` tidak ada di dalam set itu. Tidak apa-apa. Wire baru mengecek kelengkapannya saat set dipakai di `wire.Build`, dan saat itu `*sql.DB` bisa datang dari provider lain.
- **Tidak boleh ada dua provider untuk tipe yang sama** setelah semua set digabung. Contoh: `UserSet` dan `AppSet` sama-sama memasukkan `NewDB`. Hasilnya error `multiple bindings for *sql.DB`. Solusinya, taruh provider yang dipakai bersama (seperti `NewDB`) di **satu** set saja.
- **Provider yang tidak terpakai.** Kalau ditulis langsung di `wire.Build` dan tidak terpakai, hasilnya error. Kalau berada di dalam set, provider yang tidak terpakai **tidak** error. Tapi kalau **seluruh** isi set tidak ada yang terpakai, tetap error (`unused provider set`).

## Cara mengorganisir set

Ada beberapa cara mengelompokkan provider. Pilih yang sesuai struktur folder project kamu:

| Pola | Contoh | Cocok untuk |
| --- | --- | --- |
| per lapisan | `repository.Set`, `service.Set`, `controller.Set` | aplikasi CRUD dengan struktur folder per lapisan |
| per fitur/domain | `user.Set`, `order.Set`, `payment.Set` | aplikasi besar dengan folder per fitur |
| infrastruktur | `InfraSet = wire.NewSet(NewDB, NewRedis, NewLogger)` | koneksi yang dipakai bersama |

Contoh set per fitur yang juga berisi binding interface. `wire.Bind` di sini artinya "kalau ada yang butuh interface ini, berikan struct ini". Penjelasan lengkapnya ada di bab Binding Interface.

```go
var userSet = wire.NewSet(
	repository.NewUserRepository,
	wire.Bind(new(repository.UserRepository), new(*repository.UserRepositoryImpl)),
	service.NewUserService,
	wire.Bind(new(service.UserService), new(*service.UserServiceImpl)),
	controller.NewUserController,
	wire.Bind(new(controller.UserController), new(*controller.UserControllerImpl)),
)
```

## Provider set di library (lanjutan, boleh dilewati dulu)

Bagian ini hanya relevan kalau kamu membuat **library** yang mengekspor provider set untuk dipakai orang lain. Masalahnya: kalau isi set itu berubah, kode pemakai bisa tiba-tiba gagal di-generate. Panduan resmi Wire:

- **Aman:** mengganti provider dengan provider lain yang tipe hasilnya sama, atau menghapus dependency.
- **Tidak aman:**
  - menambah tipe hasil baru ke set. Bisa bentrok dengan provider milik pemakai untuk tipe yang sama.
  - menambah dependency baru yang belum disediakan pemakai. Injector mereka jadi kurang satu bahan.
- **Saran:** buat set library sekecil mungkin. Jangan masukkan provider untuk tipe umum seperti `*sql.DB` atau `*http.Client`, karena pemakai kemungkinan besar sudah punya provider sendiri untuk tipe itu.
