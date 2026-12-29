Bab ini berisi **template siap pakai** untuk validasi input di API. Isinya project kecil yang bisa langsung dijalankan:

- package `validation` yang menyiapkan validator: nama field ikut tag `json`, pesan error dalam **dua bahasa** (Inggris dan Indonesia, fallback Inggris), aturan buatan sendiri, dan alias;
- helper `BindJSON` yang membaca body JSON dan memvalidasinya, plus `ErrorHandler` Fiber yang membalas error dalam bahasa yang diminta lewat header `Accept-Language`;
- contoh request yang paling sering dipakai: data baru (create), struct di dalam struct (nested), daftar item (slice), dan update sebagian (PATCH).

Kalau kamu cukup memakai satu bahasa dan tag bawaan saja, pakai bab Template Simple yang lebih pendek.

Semua kode di bab ini sudah dijalankan dengan Fiber v2.52.9 dan validator v10.30.6. Response yang ditampilkan adalah hasil asli dari `curl` (JSON-nya hanya dirapikan supaya mudah dibaca).

## Struktur folder

```text
toko-api/
├── validation/
│   ├── validation.go   ← setup validator + bahasa (cukup dibuat sekali)
│   └── fiber.go        ← BindJSON, ErrorHandler, dan StrictJSON
├── go.mod
└── main.go             ← request struct + handler
```

## Setup

```bash
go get github.com/gofiber/fiber/v2 github.com/go-playground/validator/v10 github.com/go-playground/locales github.com/go-playground/universal-translator
```

- `fiber`: framework HTTP-nya (Fiber v2).
- `validator`: library validasinya. Fiber v2 tidak membawa validator sendiri, jadi validasinya kita panggil sendiri.
- `locales` dan `universal-translator`: dipakai untuk pesan error dalam bahasa Inggris dan Indonesia (lihat bab Pesan Error & Terjemahan).

## `validation/validation.go`

Bagian ini cukup ditulis sekali. Setelah itu, setiap kali butuh aturan baru, kamu hanya menambah beberapa baris di `init()`.

```go
package validation

import (
	"errors"
	"reflect"
	"regexp"
	"strings"

	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

// V adalah validator yang dipakai di seluruh aplikasi.
var V *validator.Validate

// uni menyimpan semua bahasa yang didukung.
var uni *ut.UniversalTranslator

// Msg berisi kalimat pesan error per bahasa. {0} akan diganti nama field.
type Msg struct {
	EN string
	ID string
}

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

	// 3. dua bahasa: Inggris dan Indonesia, fallback Inggris
	uni = ut.New(en.New(), en.New(), id.New())
	enTrans, _ := uni.GetTranslator("en")
	idTrans, _ := uni.GetTranslator("id")
	en_translations.RegisterDefaultTranslations(V, enTrans)
	id_translations.RegisterDefaultTranslations(V, idTrans)

	// 4. aturan buatan sendiri + pesannya
	addRule("username", validUsername, Msg{
		EN: "{0} may only contain lowercase letters, numbers, and _ (3-20 characters)",
		ID: "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)",
	})

	// 5. alias: gabungan beberapa aturan dengan satu nama + pesannya
	addAlias("password", "required,min=8,max=72", Msg{
		EN: "{0} is required, 8-72 characters",
		ID: "{0} wajib diisi, 8-72 karakter",
	})
}

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// addRule mendaftarkan aturan baru sekaligus pesan error-nya.
func addRule(tag string, fn validator.Func, msg Msg) {
	V.RegisterValidation(tag, fn)
	addMessage(tag, msg)
}

// addAlias mendaftarkan alias sekaligus pesan error-nya.
// Pesan wajib ada: tanpa ini, alias yang gagal di "required" keluar sebagai pesan teknis.
func addAlias(alias, tags string, msg Msg) {
	V.RegisterAlias(alias, tags)
	addMessage(alias, msg)
}

// addMessage mendaftarkan kalimat pesan untuk setiap bahasa.
// Kalau kalimat Indonesia kosong, kalimat Inggris yang dipakai.
func addMessage(tag string, msg Msg) {
	if msg.ID == "" {
		msg.ID = msg.EN
	}
	for lang, text := range map[string]string{"en": msg.EN, "id": msg.ID} {
		trans, _ := uni.GetTranslator(lang)
		V.RegisterTranslation(tag, trans,
			func(ut ut.Translator) error {
				return ut.Add(tag, text, true)
			},
			func(ut ut.Translator, fe validator.FieldError) string {
				m, _ := ut.T(tag, fe.Field())
				return m
			},
		)
	}
}

// Translator memilih bahasa dari header Accept-Language,
// misalnya "id-ID,id;q=0.9,en;q=0.8". Kalau tidak ada yang cocok, hasilnya bahasa Inggris.
func Translator(acceptLanguage string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(acceptLanguage, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // buang ";q=0.9"
		if lang == "" {
			continue
		}
		langs = append(langs, lang, strings.SplitN(lang, "-", 2)[0]) // "id-ID" juga dicoba sebagai "id"
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}

// Errors mengubah error validasi menjadi map field → pesan dalam bahasa trans.
// Hasilnya nil kalau err bukan error validasi.
func Errors(err error, trans ut.Translator) map[string]string {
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

### Isi `init()`

`init()` jalan otomatis sekali saat program mulai. Isinya lima langkah:

1. **Buat validator sekali saja.** `WithRequiredStructEnabled()` membuat `required` bekerja dengan benar untuk field bertipe struct.
2. **Nama field ikut tag `json`.** Pesan error memakai `email`, bukan `Email`, jadi cocok dengan nama field yang dikirim frontend.
3. **Siapkan dua bahasa.**
   - `ut.New(en.New(), en.New(), id.New())`: argumen pertama adalah **fallback**, yaitu bahasa yang dipakai kalau bahasa yang diminta tidak ada. Sisanya adalah daftar bahasa yang didukung: Inggris dan Indonesia. `en.New()` ditulis dua kali karena Inggris adalah fallback **dan** salah satu bahasa yang didukung (penjelasannya di bab Pesan Error & Terjemahan).
   - Ambil translator untuk masing-masing bahasa, lalu daftarkan kalimat bawaan untuk keduanya. Misalnya `required` menjadi `email is a required field` dan `email wajib diisi`.
4. **Aturan buatan sendiri** lewat `addRule`: nama tag, fungsi pengecek, dan kalimat pesannya dalam dua bahasa.
5. **Alias** lewat `addAlias`: `password` berarti `required,min=8,max=72`, lengkap dengan pesannya dalam dua bahasa.

### `Msg`: satu pesan, dua bahasa

```go
Msg{
	EN: "{0} is required, 8-72 characters",
	ID: "{0} wajib diisi, 8-72 karakter",
}
```

`{0}` akan diganti nama field. Kalau `ID` dikosongkan, kalimat `EN` dipakai juga untuk bahasa Indonesia, jadi tidak pernah muncul pesan teknis.

### Fungsi pembantu

- **`addRule`** mendaftarkan aturan baru (`RegisterValidation`) dan pesannya. Tanpa pesan, error untuk aturan buatan sendiri keluar sebagai pesan teknis.
- **`addAlias`** mendaftarkan alias (`RegisterAlias`) dan pesannya. Pesan ini **wajib**. Tanpa pesan, alias yang gagal di `required` (password kosong) keluar sebagai pesan teknis `Key: '...' Error:Field validation for 'password' failed on the 'password' tag`. Penjelasannya ada di bab Pesan Error & Terjemahan.
- **`addMessage`** mendaftarkan kalimat ke translator Inggris **dan** Indonesia sekaligus. Fungsi ini juga bisa dipakai untuk mengganti kalimat tag bawaan.
- **`Translator`** memilih bahasa dari isi header `Accept-Language`. Penjelasannya di bagian berikut.
- **`Errors`** mengubah error validasi menjadi map `field → pesan` dalam bahasa yang dipilih. Nama struct di depan dibuang, jadi `RegisterRequest.address.city` menjadi `address.city`. Kalau `err` bukan error validasi, hasilnya `nil`.

## Cara bahasa dipilih

Frontend (browser, aplikasi mobile) memberi tahu bahasa yang diinginkan lewat header **`Accept-Language`**. Browser mengirimnya otomatis, misalnya `id-ID,id;q=0.9,en;q=0.8`.

Fungsi `Translator` membaca header itu seperti ini:

1. Pisahkan berdasarkan koma, lalu buang bagian `;q=...`. Contoh di atas menjadi `id-ID`, `id`, `en`.
2. Setiap bahasa juga dicoba tanpa kode negara: `id-ID` dicoba sebagai `id-ID` lalu `id`.
3. `uni.FindTranslator(...)` mengambil bahasa **pertama** yang didukung. Huruf besar-kecil tidak berpengaruh.
4. Kalau tidak ada yang cocok, atau header-nya tidak dikirim, hasilnya **fallback**: bahasa Inggris.

```anim
{
  "title": "Fungsi Translator memilih bahasa dari Accept-Language",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "h", "label": "header", "sub": "`id-ID,id;q=0.9,en;q=0.8`"},
    {"id": "split", "label": "pisah koma, buang `;q`", "sub": "`id-ID`, `id`, `en`"},
    {"id": "base", "label": "coba tanpa kode negara", "sub": "`id-ID` → `id`"},
    {"id": "find", "label": "`uni.FindTranslator(...)`", "sub": "pertama yang didukung"},
    {"id": "res", "label": "bahasa pesan"}
  ],
  "edges": [
    {"from": "h", "to": "split"},
    {"from": "split", "to": "base"},
    {"from": "base", "to": "find"},
    {"from": "find", "to": "res"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "Browser mengirim header `Accept-Language` otomatis, misalnya `id-ID,id;q=0.9,en;q=0.8`."},
    {"nodes": ["split"], "edges": ["h>split"], "text": "Pisahkan berdasarkan koma, lalu buang bagian `;q=...`: hasilnya `id-ID`, `id`, `en`."},
    {"nodes": ["base"], "edges": ["split>base"], "text": "Setiap bahasa juga dicoba tanpa kode negara: `id-ID` dicoba sebagai `id-ID` lalu `id`."},
    {"nodes": ["find"], "edges": ["base>find"], "text": "`uni.FindTranslator(...)` mengambil bahasa pertama yang didukung; huruf besar-kecil tidak berpengaruh."},
    {"nodes": ["res"], "edges": ["find>res"], "token": {"edge": "find>res", "label": "id"}, "text": "Untuk header ini, pesannya bahasa Indonesia."},
    {"nodes": ["res"], "text": "Kalau tidak ada yang cocok, atau header tidak dikirim, hasilnya fallback: bahasa Inggris."}
  ]
}
```

Hasil tes:

| Header `Accept-Language` | Bahasa pesan |
| --- | --- |
| `id` | Indonesia |
| `ID` | Indonesia |
| `id-ID,id;q=0.9,en;q=0.8` (dari browser) | Indonesia |
| `en` | Inggris |
| tidak dikirim | Inggris (fallback) |
| `fr-FR` (tidak didukung) | Inggris (fallback) |
| `fr-FR,fr;q=0.9,id;q=0.8` | Indonesia (bahasa pertama yang didukung) |

## `validation/fiber.go`

```go
package validation

import (
	"bytes"
	"encoding/json"
	"errors"

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"
)

// BindJSON membaca body JSON ke dst (harus pointer ke struct), lalu memvalidasinya.
// Kalau gagal, error-nya dikembalikan dan dibalas oleh ErrorHandler.
func BindJSON(c *fiber.Ctx, dst any) error {
	if !c.Is("json") { // Content-Type harus application/json
		return fiber.NewError(fiber.StatusBadRequest, "invalid JSON body")
	}
	if err := c.BodyParser(dst); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "invalid JSON body")
	}
	return V.StructCtx(c.UserContext(), dst)
}

// ErrorHandler mengubah setiap error dari handler menjadi response JSON.
func ErrorHandler(c *fiber.Ctx, err error) error {
	var verrs validator.ValidationErrors
	if errors.As(err, &verrs) { // isi request tidak lolos validasi
		trans := Translator(c.Get(fiber.HeaderAcceptLanguage))
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"message": "validation failed",
			"errors":  Errors(err, trans),
		})
	}

	var fe *fiber.Error
	if errors.As(err, &fe) { // 400 dari BindJSON, 404, 413, dll.
		return c.Status(fe.Code).JSON(fiber.Map{"message": fe.Message})
	}

	// bukan salah user, tapi bug di kode kita
	return c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{
		"message": "internal server error",
	})
}

// StrictJSON seperti json.Unmarshal, tapi menolak field yang tidak ada di struct.
func StrictJSON(data []byte, v any) error {
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	return dec.Decode(v)
}
```

Isi file ini:

- **`BindJSON`** dipanggil di setiap handler. Pertama dicek header `Content-Type` dengan `c.Is("json")`, supaya hanya body JSON yang diterima. Lalu `c.BodyParser` membaca body ke `dst`. Semua error dari dua langkah ini diubah menjadi `fiber.NewError(400, ...)`. Terakhir `V.StructCtx` memvalidasi isinya. Error validasi dikembalikan apa adanya.
- **`ErrorHandler`** dipasang sekali di `fiber.Config`. Handler Fiber mengembalikan `error`, dan semua error yang di-`return` dikirim ke fungsi ini. `errors.As` menentukan jenisnya: `validator.ValidationErrors` menjadi 422 dengan pesan dalam bahasa dari header `Accept-Language`, `*fiber.Error` memakai kode dan pesannya sendiri, sisanya 500.
- **`StrictJSON`** dipasang di `fiber.Config{JSONDecoder}`. `BodyParser` memakai fungsi ini untuk membaca JSON. Bedanya dengan `json.Unmarshal` (bawaan Fiber): field yang tidak dikenal ditolak.

Batas ukuran body tidak perlu ditulis di sini. Fiber sudah membatasinya lewat `fiber.Config{BodyLimit}`, dan body yang terlalu besar ditolak **sebelum** handler jalan.

Kemungkinan status code yang dibalas:

| Keadaan | Status | Artinya |
| --- | --- | --- |
| JSON rusak, body kosong, ada field yang tidak dikenal, atau `Content-Type` bukan `application/json` | **400** Bad Request | bentuk request-nya salah |
| body lebih dari 1 MB | **413** Request Entity Too Large | ditolak Fiber lewat `BodyLimit` |
| JSON benar tapi isinya tidak lolos validasi | **422** Unprocessable Entity | isinya salah, daftar error ada di `errors` |
| error yang bukan error validasi | **500** Internal Server Error | bug di kode kita, misalnya `dst` pointer ke map, bukan ke struct |

Hal yang perlu diketahui:

- Kalau `BindJSON` mengembalikan error, handler cukup `return err`. Response-nya dibuat oleh `ErrorHandler`.
- **Hanya pesan per field (`errors`) yang mengikuti bahasa.** `message` di level atas selalu bahasa Inggris (`validation failed`), karena biasanya hanya dibaca developer. Yang ditampilkan ke user adalah isi `errors`.
- Route yang tidak ada (404) dan method yang salah (405) juga lewat `ErrorHandler`, jadi ikut berbentuk JSON, misalnya `{"message":"Cannot GET /nope"}`.

## `main.go`

```go
package main

import (
	"log"

	"github.com/gofiber/fiber/v2"

	"toko-api/validation"
)

// ---------- request ----------

type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Username string  `json:"username" validate:"required,username"`
	Email    string  `json:"email" validate:"required,email"`
	Password string  `json:"password" validate:"password"`
	Age      int     `json:"age" validate:"omitempty,gte=17,lte=100"`
	Address  Address `json:"address"`
}

type OrderItem struct {
	ProductID int `json:"product_id" validate:"required,gt=0"`
	Qty       int `json:"qty" validate:"required,gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []OrderItem `json:"items" validate:"required,min=1,dive"`
	Note  string      `json:"note" validate:"max=200"`
}

type UpdateProfileRequest struct {
	Bio     *string `json:"bio" validate:"omitnil,min=3,max=160"`
	Website *string `json:"website" validate:"omitnil,url"`
}

// ---------- handler ----------

func register(c *fiber.Ctx) error {
	var req RegisterRequest
	if err := validation.BindJSON(c, &req); err != nil {
		return err
	}
	return c.Status(fiber.StatusCreated).JSON(fiber.Map{"message": "user created", "username": req.Username})
}

func createOrder(c *fiber.Ctx) error {
	var req CreateOrderRequest
	if err := validation.BindJSON(c, &req); err != nil {
		return err
	}
	return c.Status(fiber.StatusCreated).JSON(fiber.Map{"message": "order created", "items": len(req.Items)})
}

func updateProfile(c *fiber.Ctx) error {
	var req UpdateProfileRequest
	if err := validation.BindJSON(c, &req); err != nil {
		return err
	}
	return c.Status(fiber.StatusOK).JSON(fiber.Map{"message": "profile updated"})
}

func main() {
	app := fiber.New(fiber.Config{
		ErrorHandler: validation.ErrorHandler, // semua error dibalas sebagai JSON
		JSONDecoder:  validation.StrictJSON,   // tolak field yang tidak dikenal
		BodyLimit:    1 << 20,                 // body maksimal 1 MB
	})

	app.Post("/register", register)
	app.Post("/orders", createOrder)
	app.Patch("/profile", updateProfile)

	log.Fatal(app.Listen(":8080"))
}
```

Setiap handler polanya sama, cuma empat baris:

```go
var req RegisterRequest
if err := validation.BindJSON(c, &req); err != nil {
	return err // ErrorHandler yang membalas 400 atau 422
}
// di sini req sudah pasti valid
```

Tiga pengaturan di `fiber.Config` berlaku untuk seluruh aplikasi, jadi cukup ditulis sekali di `main`:

- `ErrorHandler`: mengubah error dari handler menjadi JSON (400, 413, 422, 500).
- `JSONDecoder`: fungsi yang dipakai `BodyParser` untuk membaca JSON. `StrictJSON` menolak field yang tidak dikenal.
- `BodyLimit`: ukuran body maksimal. Kalau tidak diisi, bawaannya `fiber.DefaultBodyLimit` (4 MB).

Arti tag di setiap request:

- **`RegisterRequest`** (data baru):
  - `username` memakai aturan buatan sendiri, `password` memakai alias.
  - `age` memakai `omitempty`: boleh tidak dikirim, tapi kalau dikirim harus 17-100.
  - `Address` adalah struct di dalam struct. Field di dalamnya ikut dicek otomatis, tidak perlu `dive`.
- **`CreateOrderRequest`** (daftar item): `required,min=1` mewajibkan minimal 1 item, lalu `dive` mengecek setiap item memakai tag di `OrderItem`.
- **`UpdateProfileRequest`** (PATCH): field-nya pointer dengan `omitnil`. Field yang tidak dikirim bernilai `nil` dan dilewati. Field yang dikirim tetap dicek. Lihat bab Syntax Tag, bagian wajib atau opsional.

## Coba jalankan

```bash
go run .
```

Lalu buka terminal lain dan kirim request dengan `curl`. Setiap request menyertakan `-H 'Content-Type: application/json'`. Tanpa header itu, `curl -d` mengirim `Content-Type` form, dan `BindJSON` membalas 400.

**Register berhasil:**

```bash
curl -X POST localhost:8080/register -H 'Content-Type: application/json' -d '{"username":"jason_t","email":"jason@mail.com","password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}'
```

```json
{
  "message": "user created",
  "username": "jason_t"
}
```

Status `201`.

**Register dengan banyak data salah, minta bahasa Indonesia:**

```bash
curl -X POST localhost:8080/register -H 'Content-Type: application/json' -H 'Accept-Language: id' -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
```

```json
{
  "errors": {
    "address.city": "city wajib diisi",
    "address.zip_code": "zip_code harus berupa nilai numerik yang valid",
    "age": "age harus 17 atau lebih besar",
    "email": "email harus berupa alamat email yang valid",
    "password": "password wajib diisi, 8-72 karakter",
    "username": "username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"
  },
  "message": "validation failed"
}
```

Status `422`. Semua field yang salah dilaporkan sekaligus, termasuk field nested (`address.city`).

**Data yang sama, tanpa header `Accept-Language`:**

```bash
curl -X POST localhost:8080/register -H 'Content-Type: application/json' -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
```

```json
{
  "errors": {
    "address.city": "city is a required field",
    "address.zip_code": "zip_code must be a valid numeric value",
    "age": "age must be 17 or greater",
    "email": "email must be a valid email address",
    "password": "password is required, 8-72 characters",
    "username": "username may only contain lowercase letters, numbers, and _ (3-20 characters)"
  },
  "message": "validation failed"
}
```

Karena header tidak dikirim, pesan memakai fallback: bahasa Inggris. Hasilnya sama persis kalau dikirim `Accept-Language: en` atau bahasa yang tidak didukung seperti `fr-FR`.

**Register dengan body kosong `{}`, bahasa Indonesia:**

```json
{
  "errors": {
    "address.city": "city wajib diisi",
    "address.zip_code": "zip_code wajib diisi",
    "email": "email wajib diisi",
    "password": "password wajib diisi, 8-72 karakter",
    "username": "username wajib diisi"
  },
  "message": "validation failed"
}
```

Status `422`. `password` memakai kalimat dari `addAlias`, bukan pesan teknis. `age` tidak muncul karena memakai `omitempty`.

**JSON rusak** (`{"username":`), **field yang tidak dikenal** (`{"username":"jason_t","role":"admin"}`), atau **tanpa header `Content-Type: application/json`**:

```json
{
  "message": "invalid JSON body"
}
```

Status `400`. Field `role` ditolak karena `StrictJSON` (dipasang di `fiber.Config{JSONDecoder}`) memakai `DisallowUnknownFields`. Ini mencegah orang menyelipkan field seperti `role` atau `is_admin`. Request tanpa `Content-Type` JSON ditolak oleh `c.Is("json")` di `BindJSON`, walaupun body-nya JSON yang benar.

**Body lebih dari 1 MB:**

```json
{
  "message": "Request Entity Too Large"
}
```

Status `413`. Fiber menolaknya lewat `BodyLimit` sebelum handler jalan. Response-nya tetap JSON karena error ini juga lewat `ErrorHandler`.

**Order dengan item yang salah, bahasa Indonesia:**

```bash
curl -X POST localhost:8080/orders -H 'Content-Type: application/json' -H 'Accept-Language: id' -d '{"items":[{"product_id":1,"qty":2},{"product_id":0,"qty":500}]}'
```

```json
{
  "errors": {
    "items[1].product_id": "product_id wajib diisi",
    "items[1].qty": "qty harus 100 atau kurang"
  },
  "message": "validation failed"
}
```

Status `422`. Error menyebut item ke berapa yang salah: `items[1]` adalah item kedua, karena nomornya dimulai dari 0.

**PATCH dengan body kosong** (`{}`): status `200`, karena semua field `nil` dan dilewati.

```json
{
  "message": "profile updated"
}
```

**PATCH dengan isi yang salah, bahasa Indonesia:**

```bash
curl -X PATCH localhost:8080/profile -H 'Content-Type: application/json' -H 'Accept-Language: id' -d '{"bio":"hi","website":"bukan-url"}'
```

```json
{
  "errors": {
    "bio": "panjang minimal bio adalah 3 karakter",
    "website": "website harus berupa URL yang valid"
  },
  "message": "validation failed"
}
```

Status `422`.

## Menambah aturan baru

Semua aturan dan alias baru cukup ditambah di `init()`. Contohnya aturan nomor HP Indonesia:

```go
// di init()
addRule("phone_id", validPhoneID, Msg{
	EN: "{0} must be an Indonesian mobile number, for example 081234567890",
	ID: "{0} harus nomor HP Indonesia, contoh 081234567890",
})

// di luar init()
var phoneRe = regexp.MustCompile(`^08[0-9]{8,11}$`)

func validPhoneID(fl validator.FieldLevel) bool {
	return phoneRe.MatchString(fl.Field().String())
}
```

Lalu pakai di struct mana saja:

```go
type R struct {
	Phone string `json:"phone" validate:"required,phone_id"`
}
```

Hasil tes dengan `phone: "12345"`:

| Bahasa | Pesan |
| --- | --- |
| `id` | `phone harus nomor HP Indonesia, contoh 081234567890` |
| `en` / fallback | `phone must be an Indonesian mobile number, for example 081234567890` |

Ringkasnya:

| Kebutuhan | Tambahkan di `init()` |
| --- | --- |
| aturan baru (cek format sendiri) | `addRule("nama_tag", fungsiCek, Msg{EN: "...", ID: "..."})` |
| gabungan tag yang sering diulang | `addAlias("nama_alias", "tag1,tag2", Msg{EN: "...", ID: "..."})` |
| ganti kalimat tag bawaan | `addMessage("required", Msg{EN: "{0} must not be empty", ID: "{0} tidak boleh kosong"})` |

Ketiga baris di tabel sudah dites. Contohnya, setelah `addMessage("required", ...)`, field kosong menghasilkan `name tidak boleh kosong` (id) dan `name must not be empty` (en).

Untuk aturan yang membandingkan beberapa field sekaligus, misalnya tanggal selesai harus setelah tanggal mulai, pakai struct level validation (lihat bab Struct Level & Custom Type).

## Menambah bahasa ketiga

Misalnya kamu ingin menambah bahasa Jepang (`ja`):

1. Import `github.com/go-playground/locales/ja` dan `github.com/go-playground/validator/v10/translations/ja`.
2. Tambahkan `ja.New()` di `ut.New(...)`, lalu daftarkan kalimat bawaannya seperti langkah 3.
3. Tambahkan field `JA` di `Msg`, lalu masukkan ke map di `addMessage`.

Cek dulu apakah folder `translations/<bahasa>` ada di validator. Tidak semua bahasa punya terjemahan bawaan.

## Jebakan

- **Selalu kirim pointer: `BindJSON(c, &req)`.** Kalau lupa `&`, hasilnya **selalu** 400 `invalid JSON body`, walaupun JSON-nya benar. Jadi bug di kode kita kelihatan seperti salah user. Sudah dites.
- **Pasang `ErrorHandler` di `fiber.Config`.** Tanpa itu, error dari `BindJSON` dibalas ErrorHandler bawaan Fiber: error validasi menjadi 500 dengan pesan teknis dalam teks biasa (sudah dites). Penjelasannya ada di bab Integrasi ke Framework Web.
- **Setiap alias butuh pesan.** Karena itu template ini memakai `addAlias`, bukan `RegisterAlias` langsung.
- **Pesan harus didaftarkan untuk setiap bahasa.** `addMessage` sudah melakukannya. Kalau kamu memanggil `V.RegisterTranslation` sendiri hanya untuk satu translator, bahasa lainnya akan menampilkan pesan teknis.
- **Nilai `q` tidak dihitung.** `Translator` memakai urutan bahasa di header, bukan angka `q`. Browser selalu menulis bahasa yang paling diinginkan di depan, jadi ini aman untuk pemakaian biasa.
- **`required` pada angka menolak `0`.** Di contoh order, `product_id: 0` dilaporkan sebagai `product_id wajib diisi`, bukan "harus lebih besar dari 0". Kalau `0` adalah nilai yang sah, misalnya stok atau diskon, jangan pakai `required`, atau pakai pointer (`*int`).
- **Pesan berhenti di aturan pertama yang gagal per field.** `zip_code: "12a"` hanya mendapat error `numeric`, tidak sekaligus `len`.
- **Jangan buat validator baru di setiap request.** Validator menyimpan cache struct, jadi `validation.V` dibuat sekali di `init()` dan dipakai bersama. Begitu juga translator-nya.
- **Validasi format bukan validasi bisnis.** Validator hanya mengecek bentuk data. Hal seperti "email sudah terdaftar" atau "stok cukup" dicek di service, karena butuh database.
