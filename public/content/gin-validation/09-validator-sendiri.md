Secara default, `ShouldBind...` di Gin memakai validator milik Gin sendiri dengan tag `binding`. Bab ini menunjukkan cara **mengganti** validator itu dengan `*validator.Validate` milikmu: satu objek yang dipakai bersama oleh handler dan service, dengan tag `validate`. Juga dibahas jalan pintas `SetTagName`, jebakan-jebakannya, dan kapan penggantian ini sebenarnya tidak perlu.

Versi yang dipakai: Gin v1.12.0 dengan validator v10.30.1. Semua fakta tentang validator bawaan di bawah diambil dari source Gin (`binding/binding.go` dan `binding/default_validator.go`) dan dicek dengan request sungguhan.

Bentuk respons sama dengan bab lain: **422** `{"errors": {...}}` lewat `FieldErrors` dari bab [Error Handling](#gin-validation--error-handling), **400** `{"message": "..."}` untuk body rusak. Di tabel hasil, error 422 ditulis sebagai nama field dan aturan yang gagal, misalnya `email` (`email`).

## Validator bawaan Gin dari dalam

**Kegunaan:** memahami apa yang sebenarnya diganti, supaya tahu perilaku mana yang ikut berubah (nama tag, option validator, cara slice divalidasi).

Gin memanggil validator lewat satu variabel global di package `binding`:

```go
// dari binding/binding.go (Gin v1.12.0)
var Validator StructValidator = &defaultValidator{}

func validate(obj any) error {
	if Validator == nil {
		return nil
	}
	return Validator.ValidateStruct(obj)
}
```

Setiap `ShouldBindJSON`, `ShouldBindQuery`, `ShouldBindUri`, dan teman-temannya memanggil `validate(obj)` setelah data dibaca ke struct. Isi `defaultValidator` (dari `binding/default_validator.go`):

| Hal | Perilaku bawaan |
| --- | --- |
| Kapan objek validator dibuat | saat pertama dipakai (`sync.Once`), di `ValidateStruct` atau `Engine()` |
| Cara membuat | `validator.New()` lalu `SetTagName("binding")` |
| Option validator | **tidak ada**. `WithRequiredStructEnabled` tidak dipasang |
| Yang divalidasi | struct dan pointer ke struct |
| Slice/array | setiap elemen divalidasi, error digabung jadi `binding.SliceValidationError` |
| Map, string, angka | dilewati, hasilnya `nil` |
| `Engine()` | mengembalikan `*validator.Validate` di dalamnya |

Dua akibat yang langsung terasa:

```go
type BindingTags struct {
	Email string `json:"email" binding:"required,email"`
}

type ValidateTags struct {
	Email string `json:"email" validate:"required,email"`
}
```

**Data:** body `{"email":"jo@"}` dikirim ke kedua struct lewat `ShouldBindJSON`.

**Hasil:**

| Struct | Status | Field yang gagal |
| --- | --- | --- |
| `BindingTags` | 422 | `email` (`email`) |
| `ValidateTags` | 200 | tidak ada. Tag `validate` tidak dibaca sama sekali |

Dan kalau `binding.Validator = nil`, validasi mati total: `BindingTags` dengan `{"email":"jo@"}` juga lolos dengan 200.

## Interface `binding.StructValidator`

**Kegunaan:** syarat yang harus dipenuhi kalau ingin memasang validator sendiri ke Gin.

```go
// dari binding/binding.go (Gin v1.12.0)
type StructValidator interface {
	ValidateStruct(any) error
	Engine() any
}
```

Komentar di source Gin menjelaskan kontraknya:

| Method | Aturan |
| --- | --- |
| `ValidateStruct(obj)` | tidak boleh panic. Struct atau pointer ke struct: divalidasi. Slice/array: setiap elemen divalidasi. Tipe lain: dilewati dan mengembalikan `nil` |
| `Engine()` | mengembalikan mesin validator di baliknya. Kode lain memakainya untuk mendaftarkan aturan, misalnya `binding.Validator.Engine().(*validator.Validate)` |

Jadi validator apa pun bisa dipasang, asalkan dibungkus struct kecil yang punya dua method ini.

## Adapter di atas validator milikmu

**Kegunaan:** aplikasi yang memvalidasi data **bukan hanya** di handler HTTP: service yang dipanggil dari worker antrean, job terjadwal, perintah CLI, atau consumer Kafka. Semuanya memakai aturan, aturan sendiri, dan nama field yang sama, dari satu objek validator.

### Struct yang dipakai

Setelah validator diganti, tag-nya `validate`:

```go
type RegisterRequest struct {
	Name     string `json:"name" validate:"required,min=3,max=50"`
	Email    string `json:"email" validate:"required,email"`
	Age      int    `json:"age" validate:"required,gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

// RegisterInput dipakai service. Bisa datang dari HTTP,
// worker antrean, atau perintah CLI.
type RegisterInput struct {
	Name  string `json:"name" validate:"required,min=3,max=50"`
	Email string `json:"email" validate:"required,email"`
	Age   int    `json:"age" validate:"required,gte=17,lte=120"`
}
```

### Package `validation`

Struktur project:

```text
toko-api/
├── go.mod            module toko-api
├── main.go
└── validation/
    ├── validation.go
    └── gin.go
```

`validation/validation.go` berisi satu-satunya validator di aplikasi:

```go
package validation

import (
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// V adalah satu-satunya validator di aplikasi:
// dipakai handler (lewat Gin) dan service.
var V = newValidator()

func newValidator() *validator.Validate {
	v := validator.New(validator.WithRequiredStructEnabled())
	v.RegisterTagNameFunc(jsonName) // nama field di error = nama JSON
	return v
}

func jsonName(f reflect.StructField) string {
	for _, key := range []string{"json", "form", "uri", "header"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return ""
}
```

- Nama tag default `validator.New()` adalah `validate`, jadi tidak perlu `SetTagName`.
- `WithRequiredStructEnabled()` bisa dipasang karena kita yang memanggil `validator.New`. Validator bawaan Gin tidak memakainya (lihat tabel di bawah).
- Aturan sendiri (`RegisterValidation`), alias, dan terjemahan didaftarkan ke `V` di sini juga, sebelum request pertama.

`validation/gin.go` berisi adapter-nya:

```go
package validation

import (
	"reflect"

	"github.com/gin-gonic/gin/binding"
)

// GinValidator membuat ShouldBind... memakai V (tag validate).
// Pasang sekali: binding.Validator = validation.GinValidator{}
type GinValidator struct{}

// pastikan GinValidator memenuhi interface Gin
var _ binding.StructValidator = GinValidator{}

func (g GinValidator) ValidateStruct(obj any) error {
	rv := reflect.Indirect(reflect.ValueOf(obj))
	switch rv.Kind() {
	case reflect.Struct:
		return V.Struct(obj)
	case reflect.Slice, reflect.Array:
		// sama seperti Gin: setiap elemen dicek
		var errs binding.SliceValidationError
		for i := range rv.Len() {
			if err := g.ValidateStruct(rv.Index(i).Interface()); err != nil {
				errs = append(errs, err)
			}
		}
		if len(errs) > 0 {
			return errs
		}
	}
	return nil // map, string, angka: tidak divalidasi
}

func (GinValidator) Engine() any { return V }
```

- `reflect.Indirect` membuka pointer, jadi `&req` dan `req` sama-sama sampai ke `case reflect.Struct`. Pointer `nil` menjadi nilai kosong dan jatuh ke `return nil`, jadi tidak panic.
- Bagian slice meniru Gin, supaya perilaku `ShouldBindJSON(&[]Item{})` tidak berubah.
- `Engine()` mengembalikan `V`. Kode yang memanggil `binding.Validator.Engine()` sesudah penggantian otomatis mendaftarkan ke `V`.

### Pasang di `main`, lalu pakai di handler dan service

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"

	"toko-api/validation"
)

type UserService struct{}

var ErrEmailTaken = errors.New("email sudah terdaftar")

func (s *UserService) Register(ctx context.Context, in RegisterInput) error {
	// validator yang sama dengan handler
	if err := validation.V.StructCtx(ctx, in); err != nil {
		return err
	}
	if in.Email == "budi@mail.com" {
		return ErrEmailTaken
	}
	return nil // simpan ke database
}

func registerHandler(svc *UserService) gin.HandlerFunc {
	return func(c *gin.Context) {
		var req RegisterRequest
		if err := c.ShouldBindJSON(&req); err != nil {
			if errs := FieldErrors(err); errs != nil {
				c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
				return
			}
			c.JSON(http.StatusBadRequest, gin.H{"message": "body JSON tidak valid"})
			return
		}

		in := RegisterInput{Name: req.Name, Email: req.Email, Age: req.Age}
		err := svc.Register(c.Request.Context(), in)
		switch {
		case errors.Is(err, ErrEmailTaken):
			c.JSON(http.StatusConflict, gin.H{"message": err.Error()})
		case FieldErrors(err) != nil:
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": FieldErrors(err)})
		case err != nil:
			c.JSON(http.StatusInternalServerError, gin.H{"message": "internal server error"})
		default:
			c.JSON(http.StatusCreated, gin.H{"message": "terdaftar"})
		}
	}
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.POST("/register", registerHandler(&UserService{}))
	return router
}

func main() {
	binding.Validator = validation.GinValidator{} // sebelum router dibuat

	log.Fatal(newRouter().Run(":8080"))
}
```

`FieldErrors` dari bab [Error Handling](#gin-validation--error-handling) tidak perlu diubah. Ia hanya membaca `validator.ValidationErrors`, dan tipe error itu sama persis, baik dibuat oleh validator Gin maupun oleh `V`.

**Data:**

| Body ke `POST /register` |
| --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` |
| `{"name":"Budi","email":"budi@mail.com","age":25,"password":"rahasia123"}` |
| `{"name":"Sari","email":"sari@mail.com","age":22,"password":"rahasia123"}` |
| `{"name":` |

**Hasil** (binary sungguhan + curl):

| Body | Status | Response / field yang gagal |
| --- | --- | --- |
| Jo, `jo@`, 15, `abc` | 422 | `name` (`min`), `email` (`email`), `age` (`gte`), `password` (`min`) |
| Budi, `budi@mail.com` | 409 | `{"message":"email sudah terdaftar"}` |
| Sari, `sari@mail.com` | 201 | `{"message":"terdaftar"}` |
| `{"name":` | 400 | `{"message":"body JSON tidak valid"}` |

### Service dipanggil tanpa HTTP

Worker antrean memanggil service yang sama, tanpa Gin:

```go
err := svc.Register(ctx, RegisterInput{Name: "Jo", Email: "x"})
if errs := FieldErrors(err); errs != nil {
	log.Printf("pesan antrean ditolak: %v", errs)
}
```

**Hasil:** `errs` berisi `name` (`min`), `email` (`email`), `age` (`required`). Key-nya nama JSON, sama dengan respons HTTP, karena keduanya memakai `V` dengan `RegisterTagNameFunc` yang sama.

### Yang berubah setelah diganti

| Hal | Validator bawaan Gin | `GinValidator` di atas `V` |
| --- | --- | --- |
| Tag yang dibaca | `binding` | `validate` |
| `BindingTags` dengan `{"email":"jo@"}` | 422 `email` (`email`) | **200, lolos** (tag `binding` diabaikan) |
| `ValidateTags` dengan `{"email":"jo@"}` | 200, lolos | 422 `email` (`email`) |
| `binding.Validator.Engine()` | validator milik Gin | `V` |
| `required` pada field struct (`Address Address`) dengan `{}` | diabaikan, field di dalamnya tetap dicek: `address.city` (`required`), `address.zip_code` (`required`) | `address` (`required`) |
| Bisa dipakai service tanpa Gin | lewat `Engine()`, tag `binding` | ya, langsung `validation.V` |

Struct untuk baris `required` pada struct (di kolom validator bawaan, tag-nya `binding` dengan isi yang sama):

```go
type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type WithAddress struct {
	Address Address `json:"address" validate:"required"`
}
```

Baris itu terjadi karena `V` memakai `WithRequiredStructEnabled()`. Detail perilaku `required` pada struct bertingkat ada di bab [Slice, Map & Struct Bertingkat](#gin-validation--nested).

Setup yang mendaftar lewat `binding.Validator.Engine()`, yaitu `SetupValidator` (bab [Error Handling](#gin-validation--error-handling) dan [Aturan Sendiri](#gin-validation--custom)) dan `SetupTranslator` (bab [Pesan Error & Terjemahan](#gin-validation--terjemahan)), tetap bisa dipakai **asalkan dipanggil sesudah** `binding.Validator` diganti. Karena `Engine()` sekarang mengembalikan `V`, semua aturan, alias, dan terjemahannya masuk ke `V`. Sudah dites: `RegisterDefaultTranslations` lewat `Engine()` setelah penggantian menghasilkan `email harus berupa alamat email yang valid` untuk `ValidateTags`. Urutan di `main` menjadi:

```go
binding.Validator = validation.GinValidator{} // 1. ganti dulu
SetupValidator()                              // 2. aturan sendiri → V
if err := SetupTranslator(); err != nil {     // 3. terjemahan → V
	log.Fatal(err)
}
```

Ingat: tag di struct sekarang `validate`, jadi `binding:"required,username"` di bab Aturan Sendiri ditulis `validate:"required,username"`.

### Jebakan

**1. Lupa mengganti tag `binding`.** Setelah penggantian, struct lama yang masih memakai `binding:"..."` meloloskan semua data tanpa error (tabel di atas). Tidak ada peringatan. Cari semua `binding:"` di project dan ganti menjadi `validate:"`.

**2. Aturan yang didaftarkan ke validator lama hilang.** Kalau ada kode yang mendaftarkan aturan lewat `binding.Validator.Engine()` **sebelum** penggantian, aturan itu masuk ke validator milik Gin, bukan `V`:

```go
gv := binding.Validator.Engine().(*validator.Validate)
// validUsername: dari bab Aturan Sendiri
gv.RegisterValidation("username", validUsername) // masuk ke validator Gin

binding.Validator = validation.GinValidator{} // mulai sekarang V yang dipakai
```

Struct dengan `validate:"required,username"` lalu panic di request pertama:

```text
panic: Undefined validation function 'username' on field 'Username'
```

Dengan `gin.New()` tanpa Recovery, panic ini menjatuhkan request. Dengan `gin.Default()` (ada middleware Recovery), client menerima **500** tanpa body. Daftarkan semua aturan langsung ke `validation.V`, atau ganti `binding.Validator` paling awal di `main`.

**3. Urutan `RegisterTagNameFunc`.** Hal yang sama berlaku untuk nama field. Kalau `RegisterTagNameFunc` hanya pernah dipanggil di validator Gin (sebelum penggantian) dan `V` tidak memanggilnya sendiri, error kembali memakai nama Go: `ValidateTags` dengan `{"email":"jo@"}` menghasilkan key `Email`, bukan `email`. Karena itu `newValidator()` di atas memanggil `RegisterTagNameFunc` sendiri.

**4. Body berupa array di level teratas.** `ShouldBindJSON(&items)` dengan `items []Item` (`Item{ProductID string; Qty int}` dengan tag `validate:"required"` dan `validate:"gte=1,lte=100"`) menghasilkan `binding.SliceValidationError`, baik dengan validator bawaan maupun dengan adapter di atas. Tipe ini bukan `validator.ValidationErrors`, jadi `FieldErrors` mengembalikan `nil` dan handler membalas 400, padahal masalahnya validasi:

| Body | Status | `err.Error()` |
| --- | --- | --- |
| `[{"product_id":"P-1","qty":0},{"qty":2}]` | 400 | `[0]: Key: 'Item.qty' Error:Field validation for 'qty' failed on the 'gte' tag`<br>`[1]: Key: 'Item.product_id' Error:Field validation for 'product_id' failed on the 'required' tag` |

Bungkus array di dalam struct, misalnya `CreateOrderRequest{Items []Item}` dengan `validate:"required,min=1,max=50,dive"`. Hasilnya `ValidationErrors` biasa dengan key `items[0].qty` (lihat bab [Slice, Map & Struct Bertingkat](#gin-validation--nested)).

## `SetTagName`: jalan pintas dan jebakannya

**Kegunaan:** project yang ingin menulis tag `validate` (misalnya struct-nya dipakai bersama dengan kode non-Gin) tapi tidak ingin membuat adapter.

Validator milik Gin bisa diminta membaca tag lain:

```go
v := binding.Validator.Engine().(*validator.Validate)
v.SetTagName("validate")
```

Kalau dipanggil di `main` sebelum request pertama, ini bekerja: `ValidateTags` dengan `{"email":"jo@"}` menghasilkan 422 `email` (`email`). Tapi ada beberapa jebakan:

**1. Terlambat dipanggil = tidak berlaku untuk struct yang sudah pernah divalidasi.** Validator menyimpan cache aturan per struct. Hasil tes, berurutan dalam satu proses:

| Langkah | Request | Hasil |
| --- | --- | --- |
| 1 | `ValidateTags` dengan `{"email":"jo@"}` (tag masih `binding`) | 200, lolos |
| 2 | `v.SetTagName("validate")` | |
| 3 | `ValidateTags` lagi, body sama | **200, masih lolos** (cache dari langkah 1) |
| 4 | struct baru `ValidateTags2` (isi sama) | 422 `email` (`email`) |
| 5 | `BindingTags` dengan `{"email":"jo@"}` | 200, lolos (tag `binding` sekarang diabaikan) |

**2. Satu validator hanya membaca satu nama tag.** Tidak bisa sebagian struct memakai `binding` dan sebagian `validate`. Yang tidak sesuai akan lolos tanpa dicek (langkah 5).

**3. Option tetap milik Gin.** `SetTagName` tidak bisa menambah `WithRequiredStructEnabled`, karena option hanya bisa dipasang saat `validator.New(...)`, dan objek itu dibuat oleh Gin.

**4. Jangan dipanggil saat server sudah melayani request.** Dokumentasi validator menyebut fungsi pengaturan seperti ini tidak aman dipanggil bersamaan dengan validasi.

`SetTagName` juga bisa dipakai ke arah sebaliknya: `V.SetTagName("binding")` pada validator milikmu (di `newValidator`, sebelum dipakai), supaya struct lama dengan tag `binding` tetap berlaku setelah memasang adapter. Sudah dites: `BindingTags` dengan `{"email":"jo@"}` kembali 422 `email` (`email`), dan `ValidateTags` lolos. Konsekuensinya, struct di service juga harus memakai tag `binding`.

## Pilihan lain: berbagi validator Gin ke service

**Kegunaan:** ingin satu validator untuk handler dan service, tapi tidak ingin mengganti apa pun di Gin.

Validator milik Gin bisa diambil dan dipakai langsung oleh service:

```go
var V = binding.Validator.Engine().(*validator.Validate)
```

Struct di service lalu memakai tag `binding`:

```go
type In struct {
	Email string `json:"email" binding:"required,email"`
}
```

Sudah dites: `V.Struct(In{Email: "x"})` menghasilkan `email` (`email`) lewat `FieldErrors`, dengan nama JSON dari `RegisterTagNameFunc` yang dipasang ke validator Gin. Kekurangannya: tag `binding` di package service terasa "bocor" dari Gin, dan option `WithRequiredStructEnabled` tetap tidak bisa dipasang.

## Kapan diganti, kapan tidak

**Kegunaan:** memutuskan cara yang paling sederhana untuk project yang sedang dikerjakan.

| Cara | Tag | Option sendiri | Dipakai service | Usaha |
| --- | --- | --- | --- | --- |
| A. Validator bawaan Gin (default) | `binding` | tidak | lewat `Engine()` | nol |
| B. Berbagi validator Gin ke service | `binding` | tidak | ya | 1 baris |
| C. `SetTagName("validate")` di validator Gin | `validate` | tidak | lewat `Engine()` | 1 baris, ada jebakan cache |
| D. `GinValidator` di atas `V` milikmu | `validate` | ya | ya, langsung | 2 file kecil |

| Situasi | Pilihan |
| --- | --- |
| Validasi hanya di handler, aturan bawaan cukup | A |
| Butuh aturan sendiri dan terjemahan, tetap hanya di handler | A, daftarkan lewat `Engine()` (bab [Aturan Sendiri](#gin-validation--custom) dan [Pesan Error & Terjemahan](#gin-validation--terjemahan)) |
| Service juga memvalidasi (worker, CLI, consumer) | D, atau B kalau tidak keberatan dengan tag `binding` |
| Butuh `WithRequiredStructEnabled` atau option validator lain | D |
| Struct request dipakai bersama package lain yang sudah memakai tag `validate` | D |
| Project sudah besar dengan ratusan tag `binding` | A atau B. Mengganti semua tag berisiko struct terlewat dan diam-diam tidak tervalidasi |

**Gampangnya:** kalau validasi hanya terjadi di handler, tetap pakai validator bawaan Gin dan tag `binding`. Kalau service juga butuh validasi atau butuh option sendiri, buat `validation.V`, bungkus dengan `GinValidator`, pasang `binding.Validator = validation.GinValidator{}` paling awal di `main`, daftarkan semua aturan langsung ke `V`, dan ganti semua tag `binding` menjadi `validate`.
