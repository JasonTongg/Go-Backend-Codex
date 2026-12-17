**Validasi** artinya mengecek data dari user **sebelum** dipakai. Contohnya: nama tidak boleh kosong, email harus berformat email, umur minimal 17. Kalau datanya salah, langsung ditolak di awal, jadi kode setelahnya (simpan ke database, dll.) tidak perlu khawatir datanya aneh.

Di Go, library yang paling sering dipakai untuk ini adalah `github.com/go-playground/validator/v10`. Fiber v2 tidak membawa validator sendiri, jadi library ini dipasang terpisah dan dipanggil dari handler (contohnya di bagian akhir bab ini).

## Setup

Buat project baru dan install library-nya:

```bash
mkdir belajar-validation && cd belajar-validation
go mod init belajar-validation
go get github.com/go-playground/validator/v10
```

Buat `main.go`:

```go
package main

import (
	"fmt"

	"github.com/go-playground/validator/v10"
)

type RegisterRequest struct {
	Name     string `validate:"required,min=3,max=100"`
	Email    string `validate:"required,email"`
	Age      int    `validate:"gte=17,lte=120"`
	Password string `validate:"required,min=8"`
}

// dibuat sekali, dipakai ulang di seluruh aplikasi
var validate = validator.New(validator.WithRequiredStructEnabled())

func main() {
	req := RegisterRequest{Name: "Jo", Email: "jo@", Age: 15, Password: "123"}

	err := validate.Struct(req)
	if err != nil {
		for _, e := range err.(validator.ValidationErrors) {
			fmt.Printf("%s gagal di aturan '%s' (param: %s)\n", e.Field(), e.Tag(), e.Param())
		}
		return
	}

	fmt.Println("data valid")
}
```

Jalankan:

```bash
go run .
```

```text
Name gagal di aturan 'min' (param: 3)
Email gagal di aturan 'email' (param: )
Age gagal di aturan 'gte' (param: 17)
Password gagal di aturan 'min' (param: 8)
```

Semua field gagal karena datanya memang sengaja dibuat salah. Coba ganti `req` dengan data yang benar:

```go
req := RegisterRequest{Name: "Jason", Email: "jason@mail.com", Age: 25, Password: "rahasia123"}
```

Outputnya menjadi `data valid`.

Jadi cara pakainya cuma 3 langkah:

1. **Tulis aturan** di samping field struct (bagian `validate:"..."`).
2. **Buat validator** satu kali (`validator.New`).
3. **Cek datanya** dengan `validate.Struct(data)`.

Bagian-bagian di bawah menjelaskan setiap langkah.

## Langkah 1: menulis aturan dengan tag `validate`

Tulisan di antara tanda backtick di samping field disebut **tag**. Aturan validasi ditulis di tag `validate`, dipisah koma. **Semua** aturan harus terpenuhi.

```go
Name string `validate:"required,min=3,max=100"`
//                     ^^^^^^^^ ^^^^^ ^^^^^^^
//                     wajib    min 3 maks 100 karakter
```

Arti aturan di contoh setup:

| Field | Aturan | Artinya |
| --- | --- | --- |
| `Name` | `required,min=3,max=100` | wajib diisi, 3 sampai 100 huruf |
| `Email` | `required,email` | wajib diisi, harus berformat email |
| `Age` | `gte=17,lte=120` | angka 17 sampai 120 (`gte` = lebih besar atau sama dengan, `lte` = lebih kecil atau sama dengan) |
| `Password` | `required,min=8` | wajib diisi, minimal 8 huruf |

Arti `min` dan `max` tergantung tipe datanya:

- untuk **teks** (string): jumlah huruf
- untuk **angka**: nilai angkanya
- untuk **slice/map**: jumlah isinya

**Jebakan:** `Age` tidak punya `required`, tapi kalau tidak diisi nilainya otomatis `0`, dan `0` tetap gagal di `gte=17`. Kalau umur memang boleh dikosongkan, tambahkan `omitempty` di depan: `omitempty,gte=17,lte=120`. Artinya "kalau kosong, lewati saja".

Penjelasan lengkap cara menulis tag ada di bab Syntax Tag, dan daftar semua aturan ada di bab Tag Bawaan.

## Langkah 2: membuat validator dengan `validator.New`

```go
var validate = validator.New(validator.WithRequiredStructEnabled())
```

Aturan penting: **buat satu kali saja, lalu pakai terus.**

Alasannya, validator "mengingat" aturan setiap struct yang pernah dicek, supaya pengecekan berikutnya lebih cepat. Kalau validator dibuat baru setiap ada request, ingatan itu hilang terus dan semuanya diproses dari nol lagi.

Satu validator juga aman dipakai banyak request sekaligus, jadi tidak perlu membuat lebih dari satu.

```go
// SALAH: validator baru di setiap request
func handlerSalah(c *fiber.Ctx) error {
	v := validator.New()
	return v.Struct(req)
}

// BENAR: pakai variabel yang sama
func handlerBenar(c *fiber.Ctx) error {
	return validate.Struct(req)
}
```

Isi kurung `validator.New(...)` adalah **option**, yaitu pengaturan tambahan. Ada dua yang perlu diketahui.

### Option `WithRequiredStructEnabled()`: selalu pasang

Option ini membuat `required` juga berlaku untuk field yang isinya struct lain. Tanpa option ini, `required` di field seperti itu **diam-diam diabaikan**. Di versi berikutnya (v11) option ini akan aktif otomatis, jadi pasang saja sekarang.

```go
type Address struct {
	City string `validate:"required"`
}
type User struct {
	Name    string  `validate:"required"`
	Address Address `validate:"required"`
}

u := User{Name: "Jason"} // Address tidak diisi

validator.New().Struct(u)
// Key: 'User.Address.City' Error:Field validation for 'City' failed on the 'required' tag

validator.New(validator.WithRequiredStructEnabled()).Struct(u)
// Key: 'User.Address' Error:Field validation for 'Address' failed on the 'required' tag
```

- **Tanpa option:** `required` di `Address` diabaikan. Error-nya baru muncul dari `City` di dalamnya.
- **Dengan option:** `Address` langsung dianggap kosong dan gagal di `required`, sesuai yang kita tulis.

### Option `WithPrivateFieldValidation()`: jarang dipakai

Di Go, field yang diawali **huruf kecil** (misalnya `pin`) dianggap "pribadi", dan validator melewatinya. Option ini membuat field huruf kecil ikut dicek.

```go
type Account struct {
	Username string `validate:"required"`
	pin      string `validate:"len=6,numeric"`
}

a := Account{Username: "jason", pin: "12ab"}

validator.New().Struct(a)
// <nil>  ← pin tidak dicek

validator.New(validator.WithPrivateFieldValidation()).Struct(a)
// Key: 'Account.pin' Error:Field validation for 'pin' failed on the 'len' tag
```

Untuk API biasanya tidak perlu, karena data JSON juga tidak bisa masuk ke field huruf kecil.

## Langkah 3: mengecek data dengan `validate.Struct`

```go
err := validate.Struct(req)
```

Cara membaca hasilnya:

- **`err == nil`**: semua aturan terpenuhi, data aman dipakai.
- **`err != nil`**: ada yang gagal. Isinya daftar kesalahan, satu item untuk setiap aturan yang gagal. Dari setiap item bisa diambil:
  - `e.Field()`: nama field yang salah, misalnya `Name`
  - `e.Tag()`: aturan yang gagal, misalnya `min`
  - `e.Param()`: angka di aturan itu, misalnya `3` dari `min=3`

Bagian `err.(validator.ValidationErrors)` di setup artinya "anggap error ini sebagai daftar kesalahan validasi", supaya bisa di-loop dengan `for`.

Catatan kecil:

- `validate.Struct(req)` dan `validate.Struct(&req)` (pakai `&`) hasilnya sama.
- `Struct` hanya untuk struct. Kalau diisi yang lain, misalnya `validate.Struct(42)`, program akan **crash (panic)** di baris `err.(validator.ValidationErrors)`. Ini salah kode kita, bukan salah input user. Cara membaca error yang lebih aman ada di bab Error Handling.

## Nama field di error mengikuti JSON: `RegisterTagNameFunc` (opsional)

Bagian ini **hanya perlu kalau membuat API** yang mengirim nama field yang salah ke frontend. Kalau belum sampai ke situ, lewati saja. Bagian ini tidak memengaruhi apakah validasinya jalan atau tidak.

### Setiap field punya dua nama

```go
Email string `json:"email" validate:"required,email"`
//^^^         ^^^^^^^^^^^^
//nama Go     nama JSON
```

- **`Email`**: nama di kode Go. Wajib diawali huruf besar.
- **`email`**: nama di data JSON yang dikirim frontend, diatur lewat tag `json:"email"`.

Saat validasi gagal, validator menyebut **nama Go** (`Email`).

### Kenapa ini jadi masalah: contoh form login

Di website ada form:

```html
<input name="email">      ← user mengetik "jo@"
<input name="password">   ← user mengosongkan
```

Frontend mengirim `{"email": "jo@", "password": ""}` ke server. Validasi gagal, server membalas daftar field yang salah, lalu frontend mencari input dengan nama itu untuk menampilkan pesan merah di bawahnya.

| | Balasan server | Hasil di frontend |
| --- | --- | --- |
| tanpa `RegisterTagNameFunc` | `{"errors":[{"field":"Email"},{"field":"Password"}]}` | mencari input `Email` (E besar), padahal yang ada `email`. **Tidak ketemu**, pesan error tidak muncul |
| dengan `RegisterTagNameFunc` | `{"errors":[{"field":"email"},{"field":"password"}]}` | input `email` ketemu, pesan error muncul di tempat yang benar |

`RegisterTagNameFunc` adalah cara bilang ke validator: **"jangan pakai nama Go, pakai nama yang ada di tag `json`"**.

### Template (copy-paste apa adanya)

Kode ini adalah template standar, sama persis dengan contoh resmi dari library validator. Tidak perlu dihafal dan tidak perlu diubah. Taruh **sekali**, tepat setelah validator dibuat:

```go
package main

import (
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

type LoginRequest struct {
	Email    string `json:"email"    validate:"required,email"`
	Password string `json:"password" validate:"required"`
}

var validate = validator.New(validator.WithRequiredStructEnabled())

// template: copy-paste apa adanya
func init() {
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})
}

func main() {
	req := LoginRequest{Email: "jo@", Password: ""}

	err := validate.Struct(req)
	for _, e := range err.(validator.ValidationErrors) {
		fmt.Println(e.Field(), "gagal di", e.Tag())
	}
}
```

| | Output |
| --- | --- |
| tanpa `init()` di atas | `Email gagal di email`<br>`Password gagal di required` |
| dengan `init()` di atas | `email gagal di email`<br>`password gagal di required` |

`init()` adalah fungsi khusus di Go yang **otomatis jalan sendiri** satu kali sebelum `main()`. Tidak perlu (dan tidak bisa) dipanggil manual. Jadi template ini pasti sudah terpasang sebelum validasi pertama.

### Apa yang dilakukan template ini (kalau penasaran)

Validator menjalankan fungsi di dalamnya **satu kali untuk setiap field**. Untuk field `Email`:

1. `f.Tag.Get("json")` mengambil tulisan di dalam `json:"..."`, yaitu `"email"`.
2. `strings.SplitN(..., ",", 2)[0]` mengambil bagian sebelum koma. Gunanya kalau tag-nya `json:"email,omitempty"`, hasilnya tetap `"email"`.
3. `if name == "-"`: tag `json:"-"` artinya field ini tidak ikut di JSON, jadi tidak punya nama JSON. Kalau begitu, pakai nama Go saja.
4. `return name`: nama inilah yang nanti muncul di `e.Field()`.

### Satu-satunya yang mungkin diubah

Kalau data datang dari form HTML dan field memakai tag `form:"email"`, ganti `"json"` di `f.Tag.Get("json")` menjadi `"form"`. Selain itu biarkan saja.

### Catatan

- Nama Go aslinya masih bisa diambil dengan `e.StructField()` (hasilnya `Email`).
- Template harus dipasang **sebelum** validasi pertama. Kalau dipasang setelahnya, struct yang sudah pernah dicek tetap memakai nama lama. Karena itu taruh di `init()` atau tepat setelah `validator.New`.
- Ada option `WithTagNameFuncBlankOmit()` yang mengatur field `json:"-"` di path error (misalnya `Order.Customer.name` menjadi `Order.name`). Jarang dibutuhkan, boleh diabaikan.

## `Var`: mengecek satu nilai saja

Tidak semua data dari user datang sebagai JSON. Kadang datanya ikut di **alamat URL**, dan biasanya cuma satu nilai:

| Request | Nilai yang dibawa |
| --- | --- |
| `GET /users/42` | `id` = `"42"` |
| `GET /products?page=2&search=mouse` | `page` = `"2"`, `search` = `"mouse"` |

Di handler Fiber, nilai itu diambil satu per satu:

```go
id := c.Params("id")        // dari route /users/:id
search := c.Query("search") // dari ?search=...
```

Untuk mengecek **satu nilai** seperti ini, tidak perlu membuat struct. Pakai `validate.Var(nilai, "aturan")`. Aturannya sama persis dengan yang biasa ditulis di tag:

```go
// app.Get("/users/:id", getUser)
func getUser(c *fiber.Ctx) error {
	id := c.Params("id")
	if err := validate.Var(id, "required,numeric"); err != nil {
		return c.Status(fiber.StatusBadRequest).SendString("id harus angka")
	}
	return c.JSON(fiber.Map{"id": id})
}
```

Hasilnya:

- `GET /users/42`: lolos, status 200, `{"id":"42"}`
- `GET /users/abc`: ditolak, status 400, `id harus angka`

Bandingkan kalau harus pakai `Struct`. Kita terpaksa membuat struct khusus hanya untuk satu nilai:

```go
// ribet: struct cuma untuk satu nilai
type GetUserParam struct {
	ID string `validate:"required,numeric"`
}
validate.Struct(GetUserParam{ID: c.Params("id")})

// simpel: langsung cek nilainya
validate.Var(c.Params("id"), "required,numeric")
```

`Var` bisa dipakai untuk variabel apa saja, bukan cuma dari URL:

```go
email := "jason@"
if err := validate.Var(email, "required,email"); err != nil {
	fmt.Println("email tidak valid")
}
```

Error dari `Var` tidak menyebut nama field (karena memang tidak ada struct), jadi pesan error-nya ditulis sendiri seperti contoh di atas.

**Gampangnya:**

- data **banyak field** (body JSON): pakai struct + `validate.Struct`
- data **satu nilai** (dari URL atau variabel biasa): pakai `validate.Var`

## `VarWithValue`: membandingkan dua nilai

Mirip `Var`, tapi untuk **membandingkan dua nilai**. Contohnya: konfirmasi password harus sama dengan password, atau tanggal akhir harus setelah tanggal awal.

Urutannya: `VarWithValue(nilai yang dicek, nilai pembanding, "aturan")`.

```go
pw, confirm := "rahasia123", "rahasia12"
if err := validate.VarWithValue(confirm, pw, "eqfield"); err != nil {
	fmt.Println("konfirmasi password tidak sama")
}

from := time.Date(2026, 2, 1, 0, 0, 0, 0, time.UTC)
to := time.Date(2026, 1, 31, 0, 0, 0, 0, time.UTC)
if err := validate.VarWithValue(to, from, "gtfield"); err != nil { // to harus > from
	fmt.Println("tanggal akhir harus setelah tanggal awal")
}

// nefield: password baru harus beda dari password lama
oldPw, newPw := "rahasia123", "rahasia123"
if err := validate.VarWithValue(newPw, oldPw, "nefield"); err != nil {
	fmt.Println("password baru harus beda dari yang lama")
}

// gtefield, ltefield, ltfield: harga promo vs harga normal
price, promo := 100000, 100000
validate.VarWithValue(price, promo, "gtefield") // <nil>: 100000 >= 100000
validate.VarWithValue(promo, price, "ltefield") // <nil>: 100000 <= 100000
validate.VarWithValue(promo, price, "ltfield")  // gagal: harus < 100000
```

| Aturan | Artinya |
| --- | --- |
| `eqfield` | harus **sama** dengan pembanding |
| `nefield` | harus **beda** dari pembanding |
| `gtfield` / `gtefield` | harus **lebih besar** (atau sama dengan) pembanding |
| `ltfield` / `ltefield` | harus **lebih kecil** (atau sama dengan) pembanding |

Kalau kedua nilai ada di struct yang sama, tidak perlu `VarWithValue`. Cukup tulis di tag: `` ConfirmPassword string `validate:"eqfield=Password"` ``.

## Versi `...Ctx` (lanjutan, boleh dilewati dulu)

Ada versi lain dari setiap fungsi: `StructCtx`, `VarCtx`, dan `VarWithValueCtx`. Cara kerjanya sama, bedanya bisa **menitipkan data tambahan** (lewat `context`) ke aturan buatan sendiri.

Contohnya: aturan `not_banned` yang menolak username tertentu, dan daftar username terlarangnya dititipkan lewat context:

```go
type ctxKey string

validate.RegisterValidationCtx("not_banned", func(ctx context.Context, fl validator.FieldLevel) bool {
	banned, _ := ctx.Value(ctxKey("banned")).([]string)
	for _, b := range banned {
		if fl.Field().String() == b {
			return false
		}
	}
	return true
})

ctx := context.WithValue(context.Background(), ctxKey("banned"), []string{"admin", "root"})

validate.VarCtx(ctx, "root", "required,not_banned")   // gagal di 'not_banned'
validate.VarCtx(ctx, "jason", "required,not_banned")  // <nil>
validate.Var("root", "required,not_banned")           // <nil>, tanpa ctx daftarnya kosong
```

Baris terakhir menunjukkan bedanya: tanpa `Ctx`, daftar larangannya tidak ikut terkirim, jadi `root` lolos.

Di handler Fiber, cukup ganti `validate.Struct(req)` menjadi `validate.StructCtx(c.UserContext(), req)`. `c.UserContext()` adalah context milik request di Fiber v2. Kalau belum diisi middleware lewat `c.SetUserContext`, isinya `context.Background()`. Cara membuat aturan sendiri dijelaskan di bab Alias & Custom Validation.

## Ringkasan

| Fungsi | Dipakai untuk | Contoh |
| --- | --- | --- |
| `Struct` | mengecek semua field di struct | `validate.Struct(req)` |
| `Var` | mengecek satu nilai | `validate.Var(id, "required,numeric")` |
| `VarWithValue` | membandingkan dua nilai | `validate.VarWithValue(confirm, pw, "eqfield")` |
| `StructCtx` / `VarCtx` / `VarWithValueCtx` | sama seperti di atas, plus titip data lewat context | `validate.StructCtx(c.UserContext(), req)` |

Contoh pemakaian dari tabel di atas:

```go
ctx := c.UserContext() // context milik request di Fiber

// setiap fungsi mengembalikan error; nil artinya lolos
validate.Struct(req)                                  // semua field di struct
validate.Var(id, "required,numeric")                  // satu nilai
validate.VarWithValue(confirm, pw, "eqfield")         // dua nilai
validate.StructCtx(ctx, req)                          // Struct + context
validate.VarCtx(ctx, id, "required,numeric")          // Var + context
validate.VarWithValueCtx(ctx, confirm, pw, "eqfield") // VarWithValue + context
```

## Contoh di handler Fiber

Di API, urutannya selalu: **baca JSON → validasi → kalau lolos, baru diproses**.

```go
type RegisterRequest struct {
	Name     string `json:"name"     validate:"required,min=3,max=100"`
	Email    string `json:"email"    validate:"required,email"`
	Age      int    `json:"age"      validate:"gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

func register(c *fiber.Ctx) error {
	var req RegisterRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).SendString("body bukan JSON yang valid")
	}

	if err := validate.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).SendString(err.Error())
	}

	// data sudah valid: simpan ke database, dll.
	return c.Status(fiber.StatusCreated).SendString("registrasi berhasil\n")
}

func main() {
	app := fiber.New()
	app.Post("/register", register)
	log.Fatal(app.Listen(":8080"))
}
```

- `c.BodyParser(&req)` hanya **membaca** body ke struct. Fiber v2 tidak memvalidasi apa pun, jadi `validate.Struct(req)` dipanggil sendiri.
- Handler Fiber mengembalikan `error`. Response dikirim lewat `c.Status(...).SendString(...)`, lalu hasilnya di-`return`.

Coba kirim data yang salah:

```bash
curl -X POST localhost:8080/register -H 'Content-Type: application/json' -d '{"name":"Jo","email":"jo@","age":15,"password":"123"}'
```

```text
Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag
Key: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag
Key: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag
Key: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag
```

Status `422`. Jangan lupa header `Content-Type: application/json`. `BodyParser` memilih cara membaca body dari header itu:

| `Content-Type` | Hasil untuk body di atas |
| --- | --- |
| `application/json` | 422, error seperti di atas |
| tidak dikirim | 400, `body bukan JSON yang valid` |
| `application/x-www-form-urlencoded` (bawaan `curl -d`) | 422, tapi `name`, `email`, dan `password` gagal di `required` (`age` di `gte`), karena body dibaca sebagai form dan semua field kosong |

Pesan bawaan ini cukup untuk belajar. Untuk API sungguhan, pesannya sebaiknya dirapikan jadi JSON (dibahas di bab Error Handling dan Pesan Error & Terjemahan).

**Apa yang dicek di sini, apa yang tidak:**

- **Dicek oleh validator:** bentuk data, misalnya wajib diisi, panjang teks, format email, angka positif.
- **Tidak dicek oleh validator:** hal yang perlu melihat database, misalnya "email sudah terdaftar" atau "stok cukup". Itu dicek di service, setelah validasi lolos.
- **Tetap butuh aturan di database** seperti `UNIQUE`. Kalau dua orang mendaftar dengan email yang sama di detik yang sama, keduanya bisa lolos pengecekan di kode. Hanya `UNIQUE` di database yang pasti menolak salah satunya.
