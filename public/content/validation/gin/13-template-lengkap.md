Bab ini berisi **template siap pakai** untuk validasi input di API. Isinya project kecil yang bisa langsung dijalankan:

- package `validation` yang menyiapkan validator: nama field ikut tag `json`, pesan error dalam **dua bahasa** (Inggris dan Indonesia, fallback Inggris), aturan buatan sendiri, dan alias;
- helper `BindJSON` yang membaca body JSON, memvalidasinya, lalu langsung membalas error dalam bahasa yang diminta lewat header `Accept-Language`;
- contoh request yang paling sering dipakai: data baru (create), struct di dalam struct (nested), daftar item (slice), dan update sebagian (PATCH).

Kalau kamu cukup memakai satu bahasa dan tag bawaan saja, pakai bab Template Simple yang lebih pendek.

Semua kode di bab ini sudah dijalankan dengan Gin v1.12.0 dan validator v10.30.1 (versi validator yang dibawa Gin v1.12.0). Response yang ditampilkan adalah hasil asli dari `curl` (JSON-nya hanya dirapikan supaya mudah dibaca).

## Struktur folder

```text
toko-api/
├── validation/
│   ├── validation.go   ← setup validator + bahasa (cukup dibuat sekali)
│   └── gin.go          ← SetupGin dan helper BindJSON
├── go.mod
└── main.go             ← request struct + handler
```

## Setup

```bash
go get github.com/gin-gonic/gin github.com/go-playground/validator/v10 github.com/go-playground/locales github.com/go-playground/universal-translator
```

- `gin`: framework HTTP-nya.
- `validator`: library validasinya. Gin sendiri juga memakai validator v10.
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

## `validation/gin.go`

```go
package validation

import (
	"errors"
	"net/http"
	"reflect"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
)

// SetupGin memasang V ke Gin. Panggil sekali di main, sebelum route dibuat.
func SetupGin() {
	binding.Validator = ginValidator{}                // ShouldBind... memakai V dan tag validate
	binding.EnableDecoderDisallowUnknownFields = true // tolak field yang tidak dikenal
}

// ginValidator menghubungkan V ke Gin (interface binding.StructValidator).
type ginValidator struct{}

func (ginValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map atau array: tidak divalidasi, bungkus dalam struct
	}
	return V.Struct(obj)
}

func (ginValidator) Engine() any { return V }

// BindJSON membaca body JSON ke dst (harus pointer ke struct), lalu memvalidasinya.
// Kalau gagal, response error langsung dikirim dan hasilnya false.
func BindJSON(c *gin.Context, dst any) bool {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 1<<20) // body maksimal 1 MB

	err := c.ShouldBindJSON(dst) // baca JSON + validasi sekaligus
	if err == nil {
		return true
	}

	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) { // bukan error validasi: JSON-nya yang salah
		c.AbortWithStatusJSON(http.StatusBadRequest, gin.H{
			"message": "invalid JSON body",
		})
		return false
	}

	trans := Translator(c.GetHeader("Accept-Language"))
	c.AbortWithStatusJSON(http.StatusUnprocessableEntity, gin.H{
		"message": "validation failed",
		"errors":  Errors(err, trans),
	})
	return false
}
```

Isi file ini:

- **`SetupGin`** dipanggil sekali di `main`. Gin memanggil validator lewat variabel `binding.Validator`. Bawaannya adalah validator milik Gin sendiri yang memakai tag `binding` dan tidak tahu apa pun soal `V` (aturan sendiri, alias, terjemahan). `SetupGin` menggantinya dengan `ginValidator`, jadi `ShouldBindJSON` memakai `V` dan tag `validate`. Baris kedua menolak field JSON yang tidak dikenal, karena bawaan Gin menerimanya.
- **`ginValidator`** memenuhi interface `binding.StructValidator`: `ValidateStruct` meneruskan ke `V.Struct`, `Engine` mengembalikan `V`. Aturan dari interface Gin: yang bukan struct (map, array) tidak divalidasi dan hasilnya `nil`.
- **`BindJSON`** memakai `c.ShouldBindJSON`, yang membaca JSON **dan** memvalidasi sekaligus. Kalau gagal, `errors.As` menentukan jenis error-nya: bukan `ValidationErrors` berarti JSON-nya salah (400), `ValidationErrors` berarti isinya salah (422). `AbortWithStatusJSON` mengirim response dan menghentikan handler berikutnya.

`BindJSON` membalas dengan dua kemungkinan status code:

| Keadaan | Status | Artinya |
| --- | --- | --- |
| JSON rusak, body kosong, ada field yang tidak dikenal, atau body lebih dari 1 MB | **400** Bad Request | bentuk request-nya salah |
| JSON benar tapi isinya tidak lolos validasi | **422** Unprocessable Entity | isinya salah, daftar error ada di `errors` |

Hal yang perlu diketahui:

- Kalau hasilnya `false`, response sudah dikirim. Handler cukup `return`. `AbortWithStatusJSON` hanya menghentikan handler **berikutnya**, bukan fungsi yang sedang jalan, jadi `return` tetap wajib.
- **Hanya pesan per field (`errors`) yang mengikuti bahasa.** `message` di level atas selalu bahasa Inggris (`validation failed`), karena biasanya hanya dibaca developer. Yang ditampilkan ke user adalah isi `errors`.
- **`dst` harus pointer ke struct.** Kalau `dst` pointer ke map, Gin tidak memvalidasi apa pun dan `BindJSON` mengembalikan `true` (sudah dites: status 201). Body yang berupa array juga tidak divalidasi, jadi bungkus dalam struct seperti `CreateOrderRequest` di bawah.

## `main.go`

```go
package main

import (
	"log"
	"net/http"

	"github.com/gin-gonic/gin"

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

func register(c *gin.Context) {
	var req RegisterRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "user created", "username": req.Username})
}

func createOrder(c *gin.Context) {
	var req CreateOrderRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "order created", "items": len(req.Items)})
}

func updateProfile(c *gin.Context) {
	var req UpdateProfileRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusOK, gin.H{"message": "profile updated"})
}

func main() {
	validation.SetupGin() // sebelum route dibuat

	router := gin.Default()
	router.POST("/register", register)
	router.POST("/orders", createOrder)
	router.PATCH("/profile", updateProfile)

	log.Fatal(router.Run(":8080"))
}
```

Setiap handler polanya sama, cuma tiga baris:

```go
var req RegisterRequest
if !validation.BindJSON(c, &req) {
	return
}
// di sini req sudah pasti valid
```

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

Lalu buka terminal lain dan kirim request dengan `curl`.

**Register berhasil:**

```bash
curl -X POST localhost:8080/register -d '{"username":"jason_t","email":"jason@mail.com","password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}'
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
curl -X POST localhost:8080/register -H 'Accept-Language: id' -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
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
curl -X POST localhost:8080/register -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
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

**JSON rusak** (`{"username":`) atau **field yang tidak dikenal** (`{"username":"jason_t","role":"admin"}`):

```json
{
  "message": "invalid JSON body"
}
```

Status `400`. Field `role` ditolak karena `binding.EnableDecoderDisallowUnknownFields = true` di `SetupGin`. Ini mencegah orang menyelipkan field seperti `role` atau `is_admin`.

**Order dengan item yang salah, bahasa Indonesia:**

```bash
curl -X POST localhost:8080/orders -H 'Accept-Language: id' -d '{"items":[{"product_id":1,"qty":2},{"product_id":0,"qty":500}]}'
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
curl -X PATCH localhost:8080/profile -H 'Accept-Language: id' -d '{"bio":"hi","website":"bukan-url"}'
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
- **Setiap alias butuh pesan.** Karena itu template ini memakai `addAlias`, bukan `RegisterAlias` langsung.
- **Pesan harus didaftarkan untuk setiap bahasa.** `addMessage` sudah melakukannya. Kalau kamu memanggil `V.RegisterTranslation` sendiri hanya untuk satu translator, bahasa lainnya akan menampilkan pesan teknis.
- **Nilai `q` tidak dihitung.** `Translator` memakai urutan bahasa di header, bukan angka `q`. Browser selalu menulis bahasa yang paling diinginkan di depan, jadi ini aman untuk pemakaian biasa.
- **`required` pada angka menolak `0`.** Di contoh order, `product_id: 0` dilaporkan sebagai `product_id wajib diisi`, bukan "harus lebih besar dari 0". Kalau `0` adalah nilai yang sah, misalnya stok atau diskon, jangan pakai `required`, atau pakai pointer (`*int`).
- **Pesan berhenti di aturan pertama yang gagal per field.** `zip_code: "12a"` hanya mendapat error `numeric`, tidak sekaligus `len`.
- **Jangan buat validator baru di setiap request.** Validator menyimpan cache struct, jadi `validation.V` dibuat sekali di `init()` dan dipakai bersama. Begitu juga translator-nya.
- **Validasi format bukan validasi bisnis.** Validator hanya mengecek bentuk data. Hal seperti "email sudah terdaftar" atau "stok cukup" dicek di service, karena butuh database.
- **Tag `binding` diabaikan.** Setelah `SetupGin`, Gin hanya membaca tag `validate`. Struct yang disalin dari dokumentasi Gin dengan `binding:"required"` akan lolos tanpa dicek (sudah dites). Ganti tag-nya jadi `validate`.
- **Panggil `SetupGin` sebelum request pertama.** Taruh di awal `main`, sebelum route dibuat. Penjelasan lengkap soal validator Gin ada di bab Integrasi HTTP, Gin, Echo & Fiber.
