Ini versi **paling simpel** dari template validasi:

- **satu bahasa** saja, yaitu Inggris, memakai kalimat terjemahan bawaan validator;
- **hanya tag bawaan** seperti `required`, `email`, `min`, dan `max`, tanpa aturan buatan sendiri dan tanpa alias;
- **tidak terikat HTTP**, jadi bisa dipakai di handler, service, CLI, atau di mana saja.

Kalau butuh pesan dalam dua bahasa, aturan buatan sendiri, alias, atau helper HTTP, lihat bab Template Lengkap.

Semua kode di bab ini sudah dijalankan dengan validator v10.30.6. Output yang ditampilkan adalah hasil asli.

## Struktur folder

```text
toko-api/
├── validation/
│   └── validation.go   ← setup validator (cukup dibuat sekali)
├── go.mod
└── main.go             ← contoh struct + cara pakai
```

## Setup

```bash
go get github.com/go-playground/validator/v10 github.com/go-playground/locales github.com/go-playground/universal-translator
```

`locales` dan `universal-translator` tetap dibutuhkan walaupun hanya satu bahasa. Paket terjemahan bawaan validator memerlukan sebuah *translator*, dan translator itu dibuat dari dua paket ini.

## `validation/validation.go`

```go
package validation

import (
	"errors"
	"reflect"
	"strings"

	"github.com/go-playground/locales/en"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
)

// V adalah validator yang dipakai di seluruh aplikasi.
var V *validator.Validate

var trans ut.Translator

func init() {
	// 1. buat validator sekali saja
	V = validator.New(validator.WithRequiredStructEnabled())

	// 2. nama field di pesan error pakai tag json
	V.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})

	// 3. pesan error bawaan bahasa Inggris
	uni := ut.New(en.New(), en.New())
	trans, _ = uni.GetTranslator("en")
	en_translations.RegisterDefaultTranslations(V, trans)
}

// Errors mengubah error validasi menjadi map field → pesan.
// Hasilnya nil kalau err bukan error validasi.
func Errors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace()
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // buang nama struct: RegisterRequest.email → email
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}
```

Isinya cuma dua bagian.

**1. `init()`**, jalan otomatis sekali saat program mulai:

- Buat validator sekali saja. `WithRequiredStructEnabled()` membuat `required` bekerja dengan benar untuk field bertipe struct.
- Nama field di pesan error ikut tag `json`. Jadi pesannya `email is a required field`, bukan `Email is a required field`.
- Pasang kalimat bawaan bahasa Inggris. `ut.New(en.New(), en.New())` artinya "fallback-nya Inggris, bahasa yang didukung juga Inggris". Lalu `RegisterDefaultTranslations` memasang kalimat untuk semua tag bawaan.

**2. `Errors`** mengubah error validasi menjadi map `field → pesan`:

- Nama struct di depan dibuang, jadi `RegisterRequest.address.city` menjadi `address.city`.
- Kalau `err` bukan error validasi (atau `nil`), hasilnya `nil`.

Package lain cukup memakai dua hal: **`validation.V`** untuk memvalidasi, dan **`validation.Errors`** untuk membaca hasilnya.

## Cara pakai

Polanya selalu sama:

```go
if err := validation.V.Struct(req); err != nil {
	errs := validation.Errors(err) // map[string]string: field → pesan
	// kirim errs ke user, misalnya sebagai response 422
	return
}
// di sini req sudah pasti valid
```

- `V.Struct(req)` mengecek semua field sesuai tag `validate`.
- Hasilnya `nil` kalau semua benar.
- Kalau ada yang salah, ubah dengan `validation.Errors(err)` supaya mudah dikirim ke user.

## `main.go`: contoh lengkap

Contoh ini memperlihatkan lima cara pakai yang paling sering: data benar, data salah, slice, PATCH, dan satu nilai lepas.

```go
package main

import (
	"fmt"
	"maps"
	"slices"

	"toko-api/validation"
)

type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Username string  `json:"username" validate:"required,alphanum,min=3,max=20"`
	Email    string  `json:"email" validate:"required,email"`
	Password string  `json:"password" validate:"required,min=8,max=72"`
	Age      int     `json:"age" validate:"omitempty,gte=17,lte=100"`
	Address  Address `json:"address"`
}

type OrderItem struct {
	ProductID int `json:"product_id" validate:"required,gt=0"`
	Qty       int `json:"qty" validate:"required,gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []OrderItem `json:"items" validate:"required,min=1,dive"`
}

type UpdateProfileRequest struct {
	Bio     *string `json:"bio" validate:"omitnil,min=3,max=160"`
	Website *string `json:"website" validate:"omitnil,url"`
}

func main() {
	// 1. data benar: err bernilai nil
	req := RegisterRequest{
		Username: "jason123",
		Email:    "jason@mail.com",
		Password: "rahasia123",
		Address:  Address{City: "Jakarta", ZipCode: "12345"},
	}
	err := validation.V.Struct(req)
	fmt.Println("1. register benar:", err)

	// 2. data salah: ubah error menjadi map field → pesan
	req = RegisterRequest{
		Username: "jason_t!",
		Email:    "jason@",
		Password: "abc",
		Age:      12,
		Address:  Address{ZipCode: "12a"},
	}
	err = validation.V.Struct(req)
	fmt.Println("2. register salah:")
	printErrors(err)

	// 3. slice: setiap item dicek karena ada dive
	order := CreateOrderRequest{Items: []OrderItem{
		{ProductID: 1, Qty: 2},
		{ProductID: 0, Qty: 500},
	}}
	fmt.Println("3. order salah:")
	printErrors(validation.V.Struct(order))

	// 4. PATCH: field nil dilewati, field yang diisi tetap dicek
	fmt.Println("4. patch kosong:", validation.V.Struct(UpdateProfileRequest{}))
	bio := "hi"
	fmt.Println("   patch bio terlalu pendek:")
	printErrors(validation.V.Struct(UpdateProfileRequest{Bio: &bio}))

	// 5. satu nilai lepas (tanpa struct): pakai V.Var
	email := "jason@"
	if err := validation.V.Var(email, "required,email"); err != nil {
		fmt.Println("5. email tidak valid:", email)
	}
}

// printErrors mencetak error validasi, diurutkan berdasarkan nama field.
func printErrors(err error) {
	errs := validation.Errors(err)
	for _, field := range slices.Sorted(maps.Keys(errs)) {
		fmt.Printf("   %s: %s\n", field, errs[field])
	}
}
```

Output:

```text
1. register benar: <nil>
2. register salah:
   address.city: city is a required field
   address.zip_code: zip_code must be a valid numeric value
   age: age must be 17 or greater
   email: email must be a valid email address
   password: password must be at least 8 characters in length
   username: username can only contain alphanumeric characters
3. order salah:
   items[1].product_id: product_id is a required field
   items[1].qty: qty must be 100 or less
4. patch kosong: <nil>
   patch bio terlalu pendek:
   bio: bio must be at least 3 characters in length
5. email tidak valid: jason@
```

Penjelasan setiap contoh:

1. **Data benar.** `V.Struct` mengembalikan `nil`.
2. **Data salah.** Semua field yang salah dilaporkan sekaligus, termasuk field di dalam struct `Address` (`address.city`). Semua kalimatnya berasal dari terjemahan bawaan, tidak ada yang ditulis sendiri. `age` dicek karena diisi `12`. Kalau tidak diisi, `age` dilewati karena memakai `omitempty`.
3. **Slice.** Karena ada `dive`, setiap item di `Items` dicek memakai tag di `OrderItem`. `items[1]` adalah item kedua, karena nomornya dimulai dari 0.
4. **PATCH.** Field pointer dengan `omitnil` yang tidak diisi (`nil`) dilewati, jadi struct kosong lolos. Field yang diisi tetap dicek.
5. **Satu nilai lepas.** Untuk nilai yang tidak ada di struct, misalnya query string `?email=...`, pakai `V.Var(nilai, "tag")`. Cukup cek apakah `err` bernilai `nil`.

## Mengirim error sebagai response API

Map dari `validation.Errors` bisa langsung dimasukkan ke response JSON. Contoh hasil `json.Marshal` untuk struct login dengan email salah dan password kosong:

```go
errs := validation.Errors(err)
b, _ := json.Marshal(map[string]any{"message": "validation failed", "errors": errs})
```

```json
{
  "errors": {
    "email": "email must be a valid email address",
    "password": "password is a required field"
  },
  "message": "validation failed"
}
```

Frontend tinggal membaca `errors.email` untuk menampilkan pesan di bawah kolom email.

## Jebakan

- **Jangan pakai `Errors` untuk hasil `V.Var`.** `V.Var` tidak punya nama field, jadi hasilnya aneh. Hasil tes: `map["":" must be a valid email address"]`, dengan key kosong dan pesan tanpa nama field. Untuk `V.Var`, cukup cek `err != nil` lalu tulis pesannya sendiri.
- **`alphanum` menolak `_`.** `jason_t` dianggap tidak valid. Kalau username boleh memakai `_`, tag bawaan tidak cukup, jadi pakai aturan buatan sendiri seperti di bab Template Lengkap.
- **`required` pada angka menolak `0`.** `product_id: 0` dilaporkan sebagai `product_id is a required field`. Kalau `0` adalah nilai yang sah, misalnya stok atau diskon, jangan pakai `required`.
- **Pesan berhenti di aturan pertama yang gagal per field.** `zip_code: "12a"` hanya mendapat error `numeric`, tidak sekaligus `len`.
- **Jangan buat validator baru setiap kali validasi.** Validator menyimpan cache struct, jadi pakai `validation.V` yang dibuat sekali di `init()`.
- **Validasi format bukan validasi bisnis.** Hal seperti "email sudah terdaftar" dicek di service, karena butuh database.
