Bab ini berisi **template lengkap** API Gin yang memakai semua yang dibahas di koleksi ini. Isinya satu project kecil yang bisa langsung dijalankan dan dites:

- `SetupValidator()` yang menyiapkan **validator bawaan Gin**: nama field mengikuti nama yang dikirim client, pesan error **dua bahasa** (Inggris dan Indonesia, fallback Inggris), satu aturan buatan sendiri, dan penolakan field JSON yang tidak dikenal;
- helper dari bab-bab sebelumnya dalam satu tempat: `FieldErrors` dan `BindError` ([Error Handling](#gin-validation--error-handling)), `MaxBodyBytes`, serta `translatorFor`, `Lang`, `TranslateErrors`, dan `addMessage` ([Pesan Error & Terjemahan](#gin-validation--terjemahan));
- lima endpoint: register (body JSON + struct bertingkat), detail user (path parameter), update sebagian (PATCH), daftar produk (query string), dan order (slice of struct);
- tes tabel dengan `httptest` untuk setiap alur, plus contoh `curl`.

Semua struct memakai tag **`binding`** dan validasinya dijalankan oleh Gin sendiri lewat `ShouldBind...`. Kalau kamu ingin memakai validator sendiri dengan tag `validate`, lihat bab [Mengganti Validator Gin](#gin-validation--validator-sendiri).

Semua kode di bab ini sudah dijalankan dengan Go 1.26, Gin v1.12.0, dan validator v10.30.1 (versi yang dibawa Gin v1.12.0). Status code dan JSON yang ditampilkan adalah hasil asli dari tes `httptest` dan dari `curl` ke binary yang sedang jalan.

## Struktur folder

**Kegunaan:** titik awal project API baru, atau contoh pembagian file kalau project lamamu masih menaruh validasi di setiap handler.

```text
toko-api/
├── validator.go      ← SetupValidator, fieldName, addMessage, translatorFor
├── errors.go         ← TranslateErrors, FieldErrors
├── bind.go           ← MaxBodyBytes, Lang, BindError
├── store.go          ← database di memori (ganti dengan repository asli)
├── handler.go        ← struct request + handler
├── main.go           ← router + main
├── main_test.go      ← tes tabel semua alur
└── go.mod
```

Semua file ada di package `main`, sama seperti contoh di bab-bab sebelumnya, jadi nama helper-nya bisa langsung dicocokkan. Di project yang lebih besar, tiga file pertama bisa dipindah ke package sendiri (misalnya `validation`) dan nama fungsinya diawali huruf besar.

| File | Isi | Seberapa sering diubah |
| --- | --- | --- |
| `validator.go` | pengaturan validator, sekali di awal program | saat menambah aturan atau pesan baru |
| `errors.go`, `bind.go` | mengubah error menjadi status + JSON | hampir tidak pernah |
| `handler.go` | struct request dengan tag `binding`, handler | setiap endpoint baru |
| `main_test.go` | daftar request dan response yang diharapkan | setiap endpoint baru |

## Setup

**Kegunaan:** memasang library yang dibutuhkan, dengan versi yang sama seperti di bab ini.

```bash
go mod init toko-api
go get github.com/gin-gonic/gin@v1.12.0 github.com/go-playground/locales github.com/go-playground/universal-translator
go mod tidy
```

- `gin`: framework HTTP-nya. Gin sudah membawa validator v10, jadi tidak perlu `go get` validator terpisah.
- `locales` dan `universal-translator`: untuk pesan error bahasa Inggris dan Indonesia (lihat bab [Pesan Error & Terjemahan](#gin-validation--terjemahan)).
- `go mod tidy` menjadikan validator dependency langsung, karena `validator.go` meng-import-nya.

Hasilnya di `go.mod`:

```text
require (
	github.com/gin-gonic/gin v1.12.0
	github.com/go-playground/locales v0.14.2
	github.com/go-playground/universal-translator v0.18.2
	github.com/go-playground/validator/v10 v10.30.1
)
```

## `validator.go`

**Kegunaan:** semua pengaturan validator ada di satu tempat, jadi setiap handler otomatis memakai nama field, bahasa, dan aturan yang sama.

```go
package main

import (
	"reflect"
	"regexp"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

// uni menyimpan translator semua bahasa yang didukung.
var uni *ut.UniversalTranslator

// SetupValidator dipanggil sekali di main, sebelum router dibuat.
// Error di sini adalah bug di kode, jadi program langsung berhenti.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		panic("validator Gin bukan *validator.Validate")
	}

	// 1. tolak field JSON yang tidak dikenal
	binding.EnableDecoderDisallowUnknownFields = true

	// 2. nama field di error: json → form → uri → header
	v.RegisterTagNameFunc(fieldName)

	// 3. dua bahasa; argumen pertama = fallback
	uni = ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")
	must(en_translations.RegisterDefaultTranslations(v, transEN))
	must(id_translations.RegisterDefaultTranslations(v, transID))

	// 4. aturan sendiri + kalimatnya (setelah kalimat bawaan)
	must(v.RegisterValidation("username", validUsername))
	must(addMessage(v, "username", Msg{
		EN: "{0} may only contain lowercase letters, numbers and _ (3-20 characters)",
		ID: "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)",
	}))
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

// fieldName memilih nama yang dikenal client:
// tag json dulu, lalu form (query), uri, header.
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form", "uri", "header"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return "" // tidak ada tag: pakai nama Go
}

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// Msg berisi kalimat per bahasa. {0} = nama field, {1} = parameter tag.
type Msg struct {
	EN string
	ID string
}

// addMessage mendaftarkan kalimat untuk satu tag di semua bahasa.
// Panggil SETELAH RegisterDefaultTranslations.
func addMessage(v *validator.Validate, tag string, msg Msg) error {
	for lang, text := range map[string]string{"en": msg.EN, "id": msg.ID} {
		trans, _ := uni.GetTranslator(lang)
		err := v.RegisterTranslation(tag, trans,
			func(t ut.Translator) error {
				return t.Add(tag, text, true)
			},
			func(t ut.Translator, fe validator.FieldError) string {
				s, _ := t.T(tag, fe.Field(), fe.Param())
				return s
			},
		)
		if err != nil {
			return err
		}
	}
	return nil
}

// translatorFor memilih translator dari header Accept-Language,
// misalnya "id-ID,id;q=0.9,en;q=0.8". Semua bahasa dicoba berurutan.
// Kalau tidak ada yang cocok, hasilnya fallback (en).
func translatorFor(header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // buang ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" → "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
```

### Isi `SetupValidator()`

`SetupValidator()` dipanggil sekali di `main`. Isinya empat langkah:

1. **Tolak field JSON yang tidak dikenal.** Bawaan Gin menerima field apa saja (`binding.EnableDecoderDisallowUnknownFields` bernilai `false`). Dengan `true`, body `{"role":"admin"}` ditolak 400.
2. **Nama field mengikuti client.** `fieldName` mencoba tag `json`, lalu `form` (query string), `uri` (path parameter), dan `header`. Jadi error untuk `ListProductsQuery.PerPage` keluar sebagai `per_page`, dan untuk `UserURI.ID` sebagai `id`.
3. **Dua bahasa.** `ut.New(en.New(), en.New(), id.New())`: argumen pertama adalah fallback, sisanya bahasa yang didukung. Inggris ditulis dua kali karena ia fallback **dan** bahasa yang didukung. `RegisterDefaultTranslations` mendaftarkan kalimat untuk semua tag bawaan, di setiap bahasa.
4. **Aturan sendiri.** `RegisterValidation` mendaftarkan aturan `username`, lalu `addMessage` mendaftarkan kalimatnya dalam dua bahasa. `addMessage` dipanggil **setelah** `RegisterDefaultTranslations`, supaya tidak tertimpa.

Semua langkah dilakukan ke objek dari `binding.Validator.Engine()`, yaitu validator yang dipakai semua `ShouldBind...`, jadi tag `binding` di struct langsung mengenalinya.

`SetupValidator()` tidak mengembalikan error. Error saat mendaftar (misalnya nama tag kosong) adalah bug di kode, jadi `must` menghentikan program dengan `panic` saat start, sebelum ada request yang dilayani.

### Yang sudah diatur Gin

Validator milik Gin dibuat oleh Gin sendiri. Isi `binding/default_validator.go` di Gin v1.12.0:

```go
v.validate = validator.New()
v.validate.SetTagName("binding")
```

Artinya:

| Pengaturan | Nilai di Gin v1.12.0 | Akibatnya di template ini |
| --- | --- | --- |
| nama tag | `binding` | semua struct request memakai `binding:"..."`. Tag `validate` diabaikan |
| `WithRequiredStructEnabled` | tidak dipasang | `required` pada field bertipe struct (bukan pointer) tidak berpengaruh. Karena itu `Address` di `RegisterRequest` tidak diberi `required` |
| validator dibuat | saat pertama dipakai (`Engine()` atau request pertama) | `SetupValidator()` memanggil `Engine()`, jadi validatornya dibuat di sini |

Option seperti `WithRequiredStructEnabled` hanya bisa dipasang saat `validator.New(...)`. Kalau kamu butuh option itu, ganti validator Gin (bab [Mengganti Validator Gin](#gin-validation--validator-sendiri)).

### Cara bahasa dipilih

Browser dan aplikasi mobile mengirim bahasa yang diinginkan lewat header `Accept-Language`, misalnya `id-ID,id;q=0.9,en;q=0.8`. `translatorFor` memecahnya per koma, membuang `;q=...`, mencoba setiap bahasa dengan dan tanpa kode negara (`id-ID` lalu `id`), lalu memakai bahasa **pertama** yang didukung.

Hasil `TestTranslator`:

| Header `Accept-Language` | Bahasa pesan |
| --- | --- |
| `id` | Indonesia |
| `ID` | Indonesia (huruf besar-kecil tidak berpengaruh) |
| `id-ID,id;q=0.9,en;q=0.8` | Indonesia |
| `en` | Inggris |
| tidak dikirim | Inggris (fallback) |
| `fr-FR` | Inggris (fallback) |
| `fr-FR,fr;q=0.9,id;q=0.8` | Indonesia (bahasa pertama yang didukung) |

Nilai `q` tidak dihitung, yang dipakai urutannya. Browser selalu menaruh bahasa utama di depan, jadi ini aman untuk pemakaian biasa.

## `errors.go`

**Kegunaan:** mengubah error validasi menjadi map `field → pesan` untuk body 422.

```go
package main

import (
	"errors"
	"strings"

	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
)

// TranslateErrors mengubah error validasi menjadi map field → pesan
// dalam bahasa trans. Hasilnya nil kalau err bukan error validasi.
func TranslateErrors(err error, trans ut.Translator) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace() // CreateOrderRequest.items[1].qty
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // buang nama struct → items[1].qty
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}

// FieldErrors: signature sama dengan bab Error Handling,
// pesannya dari translator fallback (bahasa Inggris).
func FieldErrors(err error) map[string]string {
	return TranslateErrors(err, translatorFor(""))
}
```

- `TranslateErrors(err, trans)` sama dengan bab [Pesan Error & Terjemahan](#gin-validation--terjemahan): pesannya diambil dari translator `trans`. Kalau `err` bukan error validasi, hasilnya `nil`.
- Nama struct di depan namespace dibuang: `RegisterRequest.address.city` menjadi `address.city`, dan `CreateOrderRequest.items[1].qty` menjadi `items[1].qty`.
- `FieldErrors(err)` memakai signature yang sama dengan bab [Error Handling](#gin-validation--error-handling). Di template ini kalimatnya diambil dari translator fallback (bahasa Inggris), karena semua pesan sudah lewat paket terjemahan. Pakai di tempat yang tidak punya request, misalnya log atau worker.

## `bind.go`

**Kegunaan:** satu tempat yang memutuskan status code dan isi response untuk setiap jenis error input, sehingga handler cukup memanggil `BindError(c, err)`.

```go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
)

// MaxBodyBytes membatasi ukuran body untuk semua route di bawahnya.
func MaxBodyBytes(limit int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, limit)
		c.Next()
	}
}

// Lang menaruh translator yang cocok untuk request ini di context Gin.
func Lang() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Set("trans", translatorFor(c.GetHeader("Accept-Language")))
		c.Next()
	}
}

// BindError membalas error dari ShouldBind... dengan status yang tepat:
// 422 + pesan terjemahan, atau 400/413/500 + message.
func BindError(c *gin.Context, err error) {
	trans := c.MustGet("trans").(ut.Translator)
	if errs := TranslateErrors(err, trans); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs}) // 422
		return
	}
	status, msg := inputError(err)
	if status == http.StatusInternalServerError {
		_ = c.Error(err) // bug di kode kita: catat, jangan tunjukkan ke client
	}
	c.JSON(status, gin.H{"message": msg})
}

func inputError(err error) (int, string) {
	var (
		tooBig    *http.MaxBytesError
		syntaxErr *json.SyntaxError
		typeErr   *json.UnmarshalTypeError
		numErr    *strconv.NumError
		timeErr   *time.ParseError
		badTarget *json.InvalidUnmarshalError
	)
	switch {
	case errors.As(err, &tooBig):
		return http.StatusRequestEntityTooLarge, fmt.Sprintf("body maksimal %d byte", tooBig.Limit)
	case errors.Is(err, io.EOF):
		return http.StatusBadRequest, "body kosong"
	case errors.Is(err, io.ErrUnexpectedEOF):
		return http.StatusBadRequest, "JSON tidak lengkap"
	case errors.As(err, &syntaxErr):
		return http.StatusBadRequest, fmt.Sprintf("JSON rusak di byte ke-%d", syntaxErr.Offset)
	case errors.As(err, &typeErr) && typeErr.Field == "":
		return http.StatusBadRequest, "body harus berupa objek JSON" // misalnya [1,2]
	case errors.As(err, &typeErr):
		return http.StatusBadRequest, fmt.Sprintf("%s harus bertipe %s", typeErr.Field, typeErr.Type)
	case strings.HasPrefix(err.Error(), "json: unknown field "):
		return http.StatusBadRequest, "field tidak dikenal: " + strings.TrimPrefix(err.Error(), "json: unknown field ")
	case errors.As(err, &timeErr):
		return http.StatusBadRequest, fmt.Sprintf("%q bukan format waktu RFC 3339 (contoh 2026-12-20T14:00:00+07:00)", timeErr.Value)
	case errors.As(err, &numErr):
		return http.StatusBadRequest, fmt.Sprintf("%q bukan angka", numErr.Num)
	case errors.As(err, &badTarget):
		return http.StatusInternalServerError, "internal server error"
	default:
		return http.StatusBadRequest, "input tidak valid"
	}
}
```

### Middleware

- **`MaxBodyBytes(1<<20)`** membungkus body dengan `http.MaxBytesReader`. Gin sendiri tidak membatasi ukuran body. Body yang lebih dari 1 MB membuat `ShouldBindJSON` gagal dengan `*http.MaxBytesError`.
- **`Lang()`** memilih translator sekali per request dari `Accept-Language` dan menyimpannya di context Gin dengan key `"trans"`.

### Status code dari `BindError`

`BindError` adalah gabungan `BindError` dari bab [Error Handling](#gin-validation--error-handling) dan `BindErrorLang` dari bab [Pesan Error & Terjemahan](#gin-validation--terjemahan): 422 memakai pesan terjemahan, sisanya memakai `inputError`. Satu tambahan dibanding bab Error Handling: body berupa array (`[1,2]`) mendapat pesan sendiri, karena `typeErr.Field`-nya kosong.

| Error dari `ShouldBind...` | Contoh input | Status | Body |
| --- | --- | --- | --- |
| `validator.ValidationErrors` | `{"email":"budi@"}` | **422** | `{"errors":{"email":"..."}}` |
| `*http.MaxBytesError` | body 1.100.000 byte | **413** | `{"message":"body maksimal 1048576 byte"}` |
| `io.EOF` | body kosong | **400** | `{"message":"body kosong"}` |
| `io.ErrUnexpectedEOF` | `{"name":` | **400** | `{"message":"JSON tidak lengkap"}` |
| `*json.SyntaxError` | `{"name":}` | **400** | `{"message":"JSON rusak di byte ke-9"}` |
| `*json.UnmarshalTypeError` tanpa field | `[1,2]` | **400** | `{"message":"body harus berupa objek JSON"}` |
| `*json.UnmarshalTypeError` | `{"age":"tiga puluh"}` | **400** | `{"message":"age harus bertipe int"}` |
| `json: unknown field ...` | `{"role":"admin"}` | **400** | `{"message":"field tidak dikenal: \"role\""}` |
| `*strconv.NumError` | `/users/abc`, `?page=abc` | **400** | `{"message":"\"abc\" bukan angka"}` |
| `*json.InvalidUnmarshalError` | bug di kode: lupa `&` | **500** | `{"message":"internal server error"}` |
| lainnya | | **400** | `{"message":"input tidak valid"}` |

Hal yang perlu diketahui:

- **`ValidationErrors` dicek paling awal** (lewat `TranslateErrors`). Hanya error ini yang berarti "bentuknya benar, isinya salah" (422).
- **Pesan 400, 413, dan 500 tidak diterjemahkan.** Biasanya hanya dibaca developer frontend. Yang ditampilkan ke user adalah isi `errors` dari 422, dan itu mengikuti bahasa.
- **`c.MustGet("trans")` panic kalau `Lang()` lupa dipasang.** Dengan Recovery, client menerima 500. Ini sengaja, supaya kesalahan itu ketahuan saat development.

Handler memakai `ShouldBind...`, bukan `Bind...`. `Bind...` langsung menulis status sendiri dan menguncinya, jadi 422 tidak bisa dikirim lagi (lihat bab [Tag binding & Sumber Data](#gin-validation--binding-sumber)).

## `store.go`

**Kegunaan:** penyimpanan data sederhana supaya contoh bisa langsung jalan tanpa database. Di project asli, bagian ini diganti repository (GORM, sqlx, dan sebagainya).

```go
package main

import (
	"context"
	"sync"
)

// Store adalah database di memori supaya contoh bisa langsung jalan.
// Di project asli, ganti dengan repository ke database.
type Store struct {
	mu       sync.Mutex
	users    map[int]User
	nextID   int
	products []Product
}

type User struct {
	ID       int     `json:"id"`
	Name     string  `json:"name"`
	Username string  `json:"username"`
	Email    string  `json:"email"`
	Age      int     `json:"age"`
	Address  Address `json:"address"`
}

type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func NewStore() *Store {
	return &Store{
		users: map[int]User{
			1: {ID: 1, Name: "Andi", Username: "andi", Email: "andi@mail.com", Age: 25,
				Address: Address{City: "Bandung", ZipCode: "40111"}},
		},
		nextID: 2,
		products: []Product{
			{ID: 1, Name: "Kopi Susu", Price: 18000},
			{ID: 2, Name: "Teh Tarik", Price: 15000},
			{ID: 3, Name: "Kopi Hitam", Price: 12000},
			{ID: 4, Name: "Roti Bakar", Price: 20000},
		},
	}
}

func (s *Store) CreateUser(ctx context.Context, u User) User {
	s.mu.Lock()
	defer s.mu.Unlock()
	u.ID = s.nextID
	s.nextID++
	s.users[u.ID] = u
	return u
}

func (s *Store) GetUser(ctx context.Context, id int) (User, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	u, ok := s.users[id]
	return u, ok
}

func (s *Store) SaveUser(ctx context.Context, u User) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.users[u.ID] = u
}

func (s *Store) Products(ctx context.Context) []Product {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]Product(nil), s.products...)
}
```

Setiap method menerima `ctx` dari `c.Request.Context()`, sama seperti repository asli yang meneruskan context ke query database.

Data awal:

`users`

| id | name | username | email | age | address.city | address.zip_code |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Andi | andi | andi@mail.com | 25 | Bandung | 40111 |

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi Susu | 18000 |
| 2 | Teh Tarik | 15000 |
| 3 | Kopi Hitam | 12000 |
| 4 | Roti Bakar | 20000 |

## `handler.go`

**Kegunaan:** tempat struct request (dengan aturan validasi di tag `binding`) dan handler. Setiap endpoint baru cukup menambah satu struct dan satu handler di sini.

```go
package main

import (
	"net/http"
	"sort"
	"strings"

	"github.com/gin-gonic/gin"
)

// ---------- request ----------

type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Name     string  `json:"name" binding:"required,min=3,max=50"`
	Username string  `json:"username" binding:"required,username"`
	Email    string  `json:"email" binding:"required,email"`
	Age      int     `json:"age" binding:"omitempty,gte=17,lte=120"`
	Password string  `json:"password" binding:"required,min=8,max=72"`
	Address  Address `json:"address"`
}

type UserURI struct {
	ID int `uri:"id" binding:"gt=0"`
}

type UpdateUserRequest struct {
	Name  *string `json:"name" binding:"omitnil,min=3,max=50"`
	Email *string `json:"email" binding:"omitnil,email"`
	Age   *int    `json:"age" binding:"omitnil,gte=17,lte=120"`
}

type ListProductsQuery struct {
	Q       string `form:"q" binding:"max=50"`
	Page    int    `form:"page,default=1" binding:"min=1"`
	PerPage int    `form:"per_page,default=10" binding:"min=1,max=100"`
	Sort    string `form:"sort,default=name" binding:"oneof=name price -price"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

// ---------- handler ----------

type Handler struct {
	store *Store
}

func NewHandler(s *Store) *Handler { return &Handler{store: s} }

// POST /users
func (h *Handler) Register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	// di sini req sudah pasti valid
	u := h.store.CreateUser(c.Request.Context(), User{
		Name:     req.Name,
		Username: req.Username,
		Email:    req.Email,
		Age:      req.Age,
		Address:  req.Address,
	})
	c.JSON(http.StatusCreated, u)
}

// GET /users/:id
func (h *Handler) GetUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		BindError(c, err)
		return
	}
	u, ok := h.store.GetUser(c.Request.Context(), uri.ID)
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	c.JSON(http.StatusOK, u)
}

// PATCH /users/:id: hanya field yang dikirim yang diubah
func (h *Handler) UpdateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		BindError(c, err)
		return
	}
	var req UpdateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}

	ctx := c.Request.Context()
	u, ok := h.store.GetUser(ctx, uri.ID)
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	if req.Name != nil {
		u.Name = *req.Name
	}
	if req.Email != nil {
		u.Email = *req.Email
	}
	if req.Age != nil {
		u.Age = *req.Age
	}
	h.store.SaveUser(ctx, u)
	c.JSON(http.StatusOK, u)
}

// GET /products?q=kopi&page=1&per_page=10&sort=price
func (h *Handler) ListProducts(c *gin.Context) {
	var q ListProductsQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		BindError(c, err)
		return
	}

	var list []Product
	for _, p := range h.store.Products(c.Request.Context()) {
		if strings.Contains(strings.ToLower(p.Name), strings.ToLower(q.Q)) {
			list = append(list, p)
		}
	}
	sort.SliceStable(list, func(i, j int) bool {
		switch q.Sort {
		case "price":
			return list[i].Price < list[j].Price
		case "-price":
			return list[i].Price > list[j].Price
		default:
			return list[i].Name < list[j].Name
		}
	})

	total := len(list)
	start := min((q.Page-1)*q.PerPage, total)
	end := min(start+q.PerPage, total)
	c.JSON(http.StatusOK, gin.H{
		"page":     q.Page,
		"per_page": q.PerPage,
		"sort":     q.Sort,
		"total":    total,
		"data":     append([]Product{}, list[start:end]...),
	})
}

// POST /orders
func (h *Handler) CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	qty := 0
	for _, it := range req.Items {
		qty += it.Qty
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items), "total_qty": qty})
}
```

Setiap handler memakai pola yang sama:

```go
var req RegisterRequest
if err := c.ShouldBindJSON(&req); err != nil {
	BindError(c, err)
	return
}
// di sini req sudah pasti valid
```

### Arti tag di setiap struct

- **`RegisterRequest`** (body JSON):
  - `username` memakai aturan buatan sendiri dari `SetupValidator()`.
  - `age` memakai `omitempty`: boleh tidak dikirim, tapi kalau dikirim harus 17-120.
  - `Address` adalah struct bertingkat **tanpa** tag `binding`. Field di dalamnya tetap dicek otomatis (lihat bab [Slice, Map & Struct Bertingkat](#gin-validation--nested)).
- **`UserURI`** (path parameter): tag `uri:"id"` membaca `:id` dari route. Tipe `int` membuat `abc` gagal sebelum validasi (400). `gt=0` menolak `0` (422).
- **`UpdateUserRequest`** (PATCH): semua field pointer dengan `omitnil`. Field yang tidak dikirim (atau dikirim `null`) bernilai `nil` dan dilewati. Field yang dikirim tetap dicek, termasuk `""` (lihat bab [Opsional, Pointer & PATCH](#gin-validation--opsional-patch)).
- **`ListProductsQuery`** (query string): `form:"page,default=1"` memberi nilai `1` kalau `page` tidak dikirim atau kosong. Nilai default ikut divalidasi, jadi aturannya cukup `min=1` tanpa `omitempty`.
- **`CreateOrderRequest`** (slice): `required,min=1,max=50` mengecek jumlah item, lalu `dive` mengecek setiap `Item`. `Qty` memakai `gte=1` tanpa `required`, jadi `0` mendapat pesan "harus 1 atau lebih besar", bukan "wajib diisi".

### Kenapa PATCH memakai pointer

| JSON yang dikirim | `Name string` | `Name *string` | Hasil PATCH di template |
| --- | --- | --- | --- |
| `{}` | `""` | `nil` | `name` tidak diubah |
| `{"name":null}` | `""` | `nil` | `name` tidak diubah |
| `{"name":""}` | `""` | pointer ke `""` | 422, `panjang minimal name adalah 3 karakter` |
| `{"name":"Budi"}` | `"Budi"` | pointer ke `"Budi"` | `name` menjadi `Budi` |

Dengan `string` biasa, tiga baris pertama sama-sama `""`, jadi handler tidak bisa membedakan "jangan diubah" dari "kosongkan".

## `main.go`

**Kegunaan:** menyusun router dan memastikan `SetupValidator()` jalan sebelum request pertama.

```go
package main

import (
	"log"
	"os"

	"github.com/gin-gonic/gin"
)

func newRouter(h *Handler) *gin.Engine {
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())
	r.Use(MaxBodyBytes(1<<20), Lang()) // body maksimal 1 MB, bahasa per request

	r.POST("/users", h.Register)
	r.GET("/users/:id", h.GetUser)
	r.PATCH("/users/:id", h.UpdateUser)
	r.GET("/products", h.ListProducts)
	r.POST("/orders", h.CreateOrder)
	return r
}

func main() {
	SetupValidator() // sebelum router dibuat

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	r := newRouter(NewHandler(NewStore()))
	log.Fatal(r.Run(":" + port))
}
```

- `newRouter` dipisah dari `main` supaya tes bisa membuat router yang sama tanpa membuka port.
- `MaxBodyBytes` dan `Lang` dipasang sebelum semua route, jadi berlaku untuk setiap handler.
- `SetupValidator()` dipanggil **sebelum** router dibuat. Validator menyimpan cache per struct: struct yang sudah pernah divalidasi tidak membaca ulang `RegisterTagNameFunc` yang didaftarkan sesudahnya.
- Port diambil dari env `PORT`, default `8080`.

## Coba jalankan

**Kegunaan:** melihat sendiri response setiap alur sebelum menyambungkan frontend.

```bash
go run .
```

Lalu buka terminal lain. Contoh di bawah memakai port `8080`. Hasilnya diambil dari binary yang dijalankan dengan `PORT` lain, isinya sama. JSON hanya dirapikan supaya mudah dibaca.

`curl -d` mengirim header `Content-Type: application/x-www-form-urlencoded`. Ini tidak masalah, karena `ShouldBindJSON` selalu membaca body sebagai JSON tanpa melihat `Content-Type`.

**Register berhasil:**

```bash
curl -X POST localhost:8080/users -d '{"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com","age":30,"password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}'
```

Status `201`:

```json
{
  "id": 2,
  "name": "Budi Santoso",
  "username": "budi_s",
  "email": "budi@mail.com",
  "age": 30,
  "address": {
    "city": "Jakarta",
    "zip_code": "12345"
  }
}
```

**Register dengan banyak data salah, bahasa Indonesia:**

```bash
curl -X POST localhost:8080/users -H 'Accept-Language: id' -d '{"name":"Bu","username":"Budi!","email":"budi@","age":12,"password":"abc","address":{"city":"","zip_code":"12a"}}'
```

Status `422`:

```json
{
  "errors": {
    "address.city": "city wajib diisi",
    "address.zip_code": "zip_code harus berupa nilai numerik yang valid",
    "age": "age harus 17 atau lebih besar",
    "email": "email harus berupa alamat email yang valid",
    "name": "panjang minimal name adalah 3 karakter",
    "password": "panjang minimal password adalah 8 karakter",
    "username": "username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"
  }
}
```

Semua field yang salah dilaporkan sekaligus, termasuk field bertingkat (`address.city`). Setiap field hanya mendapat satu pesan: `zip_code` `"12a"` berhenti di `numeric` dan tidak sampai ke `len=5`.

**Data yang sama tanpa header `Accept-Language`:** status `422`, pesan memakai fallback bahasa Inggris.

```json
{
  "errors": {
    "address.city": "city is a required field",
    "address.zip_code": "zip_code must be a valid numeric value",
    "age": "age must be 17 or greater",
    "email": "email must be a valid email address",
    "name": "name must be at least 3 characters in length",
    "password": "password must be at least 8 characters in length",
    "username": "username may only contain lowercase letters, numbers and _ (3-20 characters)"
  }
}
```

**Body rusak, kosong, atau terlalu besar:**

```bash
curl -X POST localhost:8080/users -d '{"name":'
curl -X POST localhost:8080/users -d '{"name":"Budi Santoso","role":"admin"}'
curl -X POST localhost:8080/users -d '{"age":"tiga puluh"}'
curl -X POST localhost:8080/users

# body 1.100.000 byte
head -c 1100000 /dev/zero | tr '\0' 'a' | sed 's/^/{"name":"/; s/$/"}/' > big.json
curl -X POST localhost:8080/users --data-binary @big.json
```

| Request | Status | Body |
| --- | --- | --- |
| `{"name":` | 400 | `{"message":"JSON tidak lengkap"}` |
| `{"name":"Budi Santoso","role":"admin"}` | 400 | `{"message":"field tidak dikenal: \"role\""}` |
| `{"age":"tiga puluh"}` | 400 | `{"message":"age harus bertipe int"}` |
| tanpa body | 400 | `{"message":"body kosong"}` |
| `big.json` | 413 | `{"message":"body maksimal 1048576 byte"}` |

**Detail user (path parameter):**

```bash
curl localhost:8080/users/2
curl localhost:8080/users/99
curl -H 'Accept-Language: id' localhost:8080/users/0
curl localhost:8080/users/abc
```

| Request | Status | Body |
| --- | --- | --- |
| `/users/2` | 200 | user Budi yang baru dibuat |
| `/users/99` | 404 | `{"message":"user not found"}` |
| `/users/0` + `id` | 422 | `{"errors":{"id":"id harus lebih besar dari 0"}}` |
| `/users/abc` | 400 | `{"message":"\"abc\" bukan angka"}` |

**Update sebagian (PATCH):**

```bash
curl -X PATCH localhost:8080/users/2 -d '{"age":31}'
curl -X PATCH localhost:8080/users/2 -H 'Accept-Language: id' -d '{"name":"","email":"bukan-email"}'
curl -X PATCH localhost:8080/users/2 -d '{}'
```

| Request | Status | Hasil |
| --- | --- | --- |
| `{"age":31}` | 200 | hanya `age` berubah menjadi `31`, field lain tetap |
| `{"name":"","email":"bukan-email"}` + `id` | 422 | `name`: `panjang minimal name adalah 3 karakter`, `email`: `email harus berupa alamat email yang valid` |
| `{}` | 200 | tidak ada yang berubah (`age` tetap `31`) |

**Daftar produk (query string):**

```bash
curl 'localhost:8080/products?q=kopi&sort=-price&per_page=1&page=2'
curl -H 'Accept-Language: id' 'localhost:8080/products?page=0&per_page=500&sort=stok'
curl 'localhost:8080/products?page=abc'
```

Hasil request pertama, status `200`:

```json
{
  "data": [
    {
      "id": 3,
      "name": "Kopi Hitam",
      "price": 12000
    }
  ],
  "page": 2,
  "per_page": 1,
  "sort": "-price",
  "total": 2
}
```

Ada dua produk yang mengandung "kopi". Diurutkan dari harga tertinggi, halaman 2 dengan 1 produk per halaman berisi Kopi Hitam.

| Request | Status | Body |
| --- | --- | --- |
| `?page=0&per_page=500&sort=stok` + `id` | 422 | `page`: `page harus 1 atau lebih besar`, `per_page`: `per_page harus 100 atau kurang`, `sort`: `sort harus berupa salah satu dari [name price -price]` |
| `?page=abc` | 400 | `{"message":"\"abc\" bukan angka"}` |
| tanpa query | 200 | 4 produk urut nama, `page` 1, `per_page` 10, `sort` `name` (dari `default=`) |

`page=0` ditolak walaupun ada `default=1`, karena default hanya dipakai kalau parameter tidak dikirim atau kosong (`?page=`).

**Order (slice of struct):**

```bash
curl -X POST localhost:8080/orders -d '{"items":[{"product_id":"P-1","qty":2},{"product_id":"P-3","qty":1}]}'
curl -X POST localhost:8080/orders -H 'Accept-Language: id' -d '{"items":[{"product_id":"P-1","qty":2},{"product_id":"","qty":500}]}'
```

| Request | Status | Body |
| --- | --- | --- |
| dua item benar | 201 | `{"items":2,"total_qty":3}` |
| item kedua salah + `id` | 422 | `{"errors":{"items[1].product_id":"product_id wajib diisi","items[1].qty":"qty harus 100 atau kurang"}}` |

`items[1]` adalah item kedua, karena nomornya dimulai dari 0. Di tes, `qty: 0` menghasilkan `qty harus 1 atau lebih besar`, dan `"qty":"2"` (teks) menghasilkan 400 `items.qty harus bertipe int`.

## Tes: `main_test.go`

**Kegunaan:** memastikan setiap alur tetap membalas status dan JSON yang sama setelah kode diubah, tanpa menjalankan server.

```go
package main

import (
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"reflect"
	"strings"
	"testing"

	"github.com/gin-gonic/gin"
)

func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	gin.DefaultWriter = io.Discard // matikan log request saat tes
	SetupValidator()
	os.Exit(m.Run())
}

// do mengirim satu request ke router lewat httptest (tanpa membuka port).
func do(r http.Handler, method, path, lang, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if lang != "" {
		req.Header.Set("Accept-Language", lang)
	}
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	return w
}

// sameJSON membandingkan dua JSON tanpa peduli urutan key dan spasi.
func sameJSON(t *testing.T, got, want string) {
	t.Helper()
	var g, w any
	if err := json.Unmarshal([]byte(got), &g); err != nil {
		t.Fatalf("response bukan JSON: %q", got)
	}
	if err := json.Unmarshal([]byte(want), &w); err != nil {
		t.Fatalf("want bukan JSON: %q", want)
	}
	if !reflect.DeepEqual(g, w) {
		t.Errorf("body\n got: %s\nwant: %s", got, want)
	}
}

const validUser = `{"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com",` +
	`"age":30,"password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}`

const badUser = `{"name":"Bu","username":"Budi!","email":"budi@","age":12,` +
	`"password":"abc","address":{"city":"","zip_code":"12a"}}`

func TestAPI(t *testing.T) {
	tests := []struct {
		name   string
		method string
		path   string
		lang   string // header Accept-Language
		body   string
		status int
		want   string
	}{
		// ---------- POST /users ----------
		{"register ok", "POST", "/users", "", validUser, 201,
			`{"id":2,"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com","age":30,` +
				`"address":{"city":"Jakarta","zip_code":"12345"}}`},
		{"register salah, id", "POST", "/users", "id", badUser, 422,
			`{"errors":{"address.city":"city wajib diisi",` +
				`"address.zip_code":"zip_code harus berupa nilai numerik yang valid",` +
				`"age":"age harus 17 atau lebih besar",` +
				`"email":"email harus berupa alamat email yang valid",` +
				`"name":"panjang minimal name adalah 3 karakter",` +
				`"password":"panjang minimal password adalah 8 karakter",` +
				`"username":"username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"}}`},
		{"register salah, tanpa header", "POST", "/users", "", badUser, 422,
			`{"errors":{"address.city":"city is a required field",` +
				`"address.zip_code":"zip_code must be a valid numeric value",` +
				`"age":"age must be 17 or greater",` +
				`"email":"email must be a valid email address",` +
				`"name":"name must be at least 3 characters in length",` +
				`"password":"password must be at least 8 characters in length",` +
				`"username":"username may only contain lowercase letters, numbers and _ (3-20 characters)"}}`},
		{"register kosong, browser id", "POST", "/users", "id-ID,id;q=0.9,en;q=0.8", `{}`, 422,
			`{"errors":{"address.city":"city wajib diisi","address.zip_code":"zip_code wajib diisi",` +
				`"email":"email wajib diisi","name":"name wajib diisi",` +
				`"password":"password wajib diisi","username":"username wajib diisi"}}`},
		{"body kosong", "POST", "/users", "", ``, 400, `{"message":"body kosong"}`},
		{"JSON rusak", "POST", "/users", "", `{"name":`, 400, `{"message":"JSON tidak lengkap"}`},
		{"JSON rusak, byte", "POST", "/users", "", `{"name":}`, 400, `{"message":"JSON rusak di byte ke-9"}`},
		{"field tidak dikenal", "POST", "/users", "", `{"name":"Budi Santoso","role":"admin"}`, 400,
			`{"message":"field tidak dikenal: \"role\""}`},
		{"tipe salah", "POST", "/users", "", `{"age":"tiga puluh"}`, 400,
			`{"message":"age harus bertipe int"}`},
		{"bukan object", "POST", "/users", "", `[1,2]`, 400,
			`{"message":"body harus berupa objek JSON"}`},
		{"body > 1 MB", "POST", "/users", "", `{"name":"` + strings.Repeat("a", 1<<20) + `"}`, 413,
			`{"message":"body maksimal 1048576 byte"}`},

		// ---------- GET /users/:id ----------
		{"get ok", "GET", "/users/1", "", ``, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"get tidak ada", "GET", "/users/99", "", ``, 404, `{"message":"user not found"}`},
		{"get id 0", "GET", "/users/0", "id", ``, 422, `{"errors":{"id":"id harus lebih besar dari 0"}}`},
		{"get id huruf", "GET", "/users/abc", "", ``, 400, `{"message":"\"abc\" bukan angka"}`},

		// ---------- PATCH /users/:id ----------
		{"patch kosong", "PATCH", "/users/1", "", `{}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch age saja", "PATCH", "/users/1", "", `{"age":31}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":31,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch null = tidak diubah", "PATCH", "/users/1", "", `{"name":null}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch isi salah", "PATCH", "/users/1", "id", `{"name":"","email":"bukan-email"}`, 422,
			`{"errors":{"email":"email harus berupa alamat email yang valid",` +
				`"name":"panjang minimal name adalah 3 karakter"}}`},
		{"patch tidak ada", "PATCH", "/users/99", "", `{"age":40}`, 404, `{"message":"user not found"}`},

		// ---------- GET /products ----------
		{"list default", "GET", "/products", "", ``, 200,
			`{"data":[{"id":3,"name":"Kopi Hitam","price":12000},{"id":1,"name":"Kopi Susu","price":18000},` +
				`{"id":4,"name":"Roti Bakar","price":20000},{"id":2,"name":"Teh Tarik","price":15000}],` +
				`"page":1,"per_page":10,"sort":"name","total":4}`},
		{"list filter + sort + page", "GET", "/products?q=kopi&sort=-price&per_page=1&page=2", "", ``, 200,
			`{"data":[{"id":3,"name":"Kopi Hitam","price":12000}],"page":2,"per_page":1,"sort":"-price","total":2}`},
		{"list query salah", "GET", "/products?page=0&per_page=500&sort=stok", "id", ``, 422,
			`{"errors":{"page":"page harus 1 atau lebih besar","per_page":"per_page harus 100 atau kurang",` +
				`"sort":"sort harus berupa salah satu dari [name price -price]"}}`},
		{"list page huruf", "GET", "/products?page=abc", "", ``, 400, `{"message":"\"abc\" bukan angka"}`},

		// ---------- POST /orders ----------
		{"order ok", "POST", "/orders", "", `{"items":[{"product_id":"P-1","qty":2},{"product_id":"P-3","qty":1}]}`, 201,
			`{"items":2,"total_qty":3}`},
		{"order item salah", "POST", "/orders", "id", `{"items":[{"product_id":"P-1","qty":2},{"product_id":"","qty":500}]}`, 422,
			`{"errors":{"items[1].product_id":"product_id wajib diisi","items[1].qty":"qty harus 100 atau kurang"}}`},
		{"order items kosong", "POST", "/orders", "id", `{"items":[]}`, 422,
			`{"errors":{"items":"items harus berisi minimal 1 item"}}`},
		{"order tanpa items", "POST", "/orders", "", `{}`, 422, `{"errors":{"items":"items is a required field"}}`},
		{"order qty 0", "POST", "/orders", "id", `{"items":[{"product_id":"P-1","qty":0}]}`, 422,
			`{"errors":{"items[0].qty":"qty harus 1 atau lebih besar"}}`},
		{"order qty teks", "POST", "/orders", "", `{"items":[{"product_id":"P-1","qty":"2"}]}`, 400,
			`{"message":"items.qty harus bertipe int"}`},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newRouter(NewHandler(NewStore())) // data awal yang sama untuk setiap kasus
			w := do(r, tt.method, tt.path, tt.lang, tt.body)
			if w.Code != tt.status {
				t.Fatalf("status = %d, want %d (body %s)", w.Code, tt.status, w.Body)
			}
			sameJSON(t, w.Body.String(), tt.want)
		})
	}
}

// TestUserFlow: create → get → patch → get, di satu store yang sama.
func TestUserFlow(t *testing.T) {
	r := newRouter(NewHandler(NewStore()))

	if w := do(r, "POST", "/users", "", validUser); w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body)
	}
	if w := do(r, "PATCH", "/users/2", "", `{"email":"budi.s@mail.com"}`); w.Code != 200 {
		t.Fatalf("patch: %d %s", w.Code, w.Body)
	}
	w := do(r, "GET", "/users/2", "", "")
	sameJSON(t, w.Body.String(),
		`{"id":2,"name":"Budi Santoso","username":"budi_s","email":"budi.s@mail.com","age":30,`+
			`"address":{"city":"Jakarta","zip_code":"12345"}}`)
}

func TestTranslator(t *testing.T) {
	tests := []struct {
		header string
		want   string // locale yang dipakai
	}{
		{"id", "id"},
		{"ID", "id"},
		{"id-ID,id;q=0.9,en;q=0.8", "id"},
		{"en", "en"},
		{"", "en"},
		{"fr-FR", "en"},
		{"fr-FR,fr;q=0.9,id;q=0.8", "id"},
	}
	for _, tt := range tests {
		if got := translatorFor(tt.header).Locale(); got != tt.want {
			t.Errorf("Accept-Language %q: locale %q, want %q", tt.header, got, tt.want)
		}
	}
}
```

Cara kerjanya:

- **`TestMain`** jalan sekali sebelum semua tes: mematikan log Gin dan memanggil `SetupValidator()`, sama seperti `main`.
- **`do`** mengirim request ke router lewat `httptest.NewRecorder` dan `r.ServeHTTP`. Tidak ada port yang dibuka.
- **`sameJSON`** membandingkan JSON tanpa peduli urutan key, jadi `want` bisa ditulis dalam urutan apa saja.
- **`TestAPI`** adalah tes tabel. Setiap baris berisi request dan response yang diharapkan. Setiap kasus memakai `NewStore()` baru, jadi hasilnya tidak bergantung urutan.
- **`TestUserFlow`** menguji alur bersambung di satu store: create, lalu PATCH email, lalu GET untuk memastikan perubahannya tersimpan.
- **`TestTranslator`** menguji pemilihan bahasa dari header.

Jalankan:

```bash
go test ./...
```

```text
ok  	toko-api	0.014s
```

Ringkasan kasus di `TestAPI`:

| Endpoint | Kasus | Status |
| --- | --- | --- |
| `POST /users` | data benar | 201 |
| `POST /users` | banyak field salah, `id` / tanpa header | 422 |
| `POST /users` | `{}` dari browser berbahasa Indonesia | 422 |
| `POST /users` | body kosong, JSON tidak lengkap, JSON rusak, field tidak dikenal, tipe salah, array | 400 |
| `POST /users` | body lebih dari 1 MB | 413 |
| `GET /users/:id` | ada / tidak ada | 200 / 404 |
| `GET /users/:id` | `0` / `abc` | 422 / 400 |
| `PATCH /users/:id` | `{}`, satu field, `null` | 200 |
| `PATCH /users/:id` | isi salah / user tidak ada | 422 / 404 |
| `GET /products` | default, filter + sort + page | 200 |
| `GET /products` | aturan dilanggar / `page=abc` | 422 / 400 |
| `POST /orders` | benar | 201 |
| `POST /orders` | item salah, `[]`, tanpa `items`, `qty` 0 | 422 |
| `POST /orders` | `qty` berupa teks | 400 |

## Menambah aturan dan endpoint

**Kegunaan:** project bertambah besar dan butuh format baru (nomor HP, kode voucher) atau endpoint baru.

### Aturan baru

Tambahkan di akhir `SetupValidator()`. Contoh aturan nomor HP Indonesia, plus mengganti kalimat bawaan `required`:

```go
// di SetupValidator(), setelah aturan username
must(v.RegisterValidation("phone_id", validPhoneID))
must(addMessage(v, "phone_id", Msg{
	EN: "{0} must be an Indonesian mobile number, e.g. 081234567890",
	ID: "{0} harus nomor HP Indonesia, contoh 081234567890",
}))

// ganti kalimat bawaan required
must(addMessage(v, "required", Msg{
	EN: "{0} must not be empty",
	ID: "{0} tidak boleh kosong",
}))
```

```go
// di luar SetupValidator()
var phoneRe = regexp.MustCompile(`^08[0-9]{8,11}$`)

func validPhoneID(fl validator.FieldLevel) bool {
	return phoneRe.MatchString(fl.Field().String())
}
```

Lalu pakai di struct mana saja:

```go
type ContactRequest struct {
	Name  string `json:"name" binding:"required"`
	Phone string `json:"phone" binding:"required,phone_id"`
}
```

Hasil tes dengan `{"name":"","phone":"12345"}`:

| Bahasa | Status | `errors` |
| --- | --- | --- |
| `id` | 422 | `name`: `name tidak boleh kosong`, `phone`: `phone harus nomor HP Indonesia, contoh 081234567890` |
| `en` | 422 | `name`: `name must not be empty`, `phone`: `phone must be an Indonesian mobile number, e.g. 081234567890` |

Dengan `{"name":"Andi","phone":"081234567890"}` hasilnya 201.

Aturan yang membandingkan beberapa field sekaligus (struct level), alias, dan tipe custom dibahas di bab [Aturan Sendiri](#gin-validation--custom).

### Endpoint baru

1. Tulis struct request di `handler.go` dengan tag `json`/`form`/`uri` dan `binding`.
2. Tulis handler: `if err := c.ShouldBindJSON(&req); err != nil { BindError(c, err); return }` (atau `ShouldBindQuery` / `ShouldBindUri`).
3. Daftarkan route di `newRouter`.
4. Tambahkan baris di `TestAPI`: minimal satu kasus berhasil, satu kasus 422, dan satu kasus 400.

## Jebakan

**Kegunaan:** daftar kesalahan yang sudah dites di template ini, supaya tidak terulang di project asli.

- **Lupa `&` di `c.ShouldBindJSON(req)`.** Hasilnya selalu 500 `{"message":"internal server error"}`, walaupun JSON-nya benar, karena `encoding/json` tidak bisa mengisi struct yang bukan pointer (`*json.InvalidUnmarshalError`). `BindError` mencatatnya lewat `c.Error(err)`.
- **Tag `validate` diabaikan.** Validator Gin hanya membaca tag `binding`. Struct dengan `validate:"required"` meloloskan `{}` tanpa error (sudah dites).
- **`required` pada field struct tidak berpengaruh.** Dengan `Address Address \`binding:"required"\``, body `{}` hanya menghasilkan `address.city` dan `address.zip_code`, bukan `address`. Kalau seluruh objek wajib dikirim, pakai pointer: `Address *Address \`binding:"required"\`` menghasilkan `address is a required field`.
- **Body berupa array tidak memakai `ValidationErrors`.** `ShouldBindJSON(&items)` dengan `items []Item` mengembalikan `binding.SliceValidationError`, sehingga `BindError` membalas 400 `input tidak valid`. Nomor di pesannya juga menyesatkan: untuk item kedua yang salah tertulis `[0]: ...`, karena Gin menomori error yang terkumpul, bukan posisi item. Bungkus array dalam struct seperti `CreateOrderRequest`.
- **Error tipe di dalam slice tidak menyebut nomor item.** `{"items":[{"product_id":"P-1","qty":"2"}]}` menghasilkan `items.qty harus bertipe int`, tanpa `[0]`.
- **`required` menolak `0`.** Karena itu `Qty` memakai `gte=1` saja. Kalau `0` adalah nilai yang sah (stok, diskon), pakai pointer + `required` (bab [Opsional, Pointer & PATCH](#gin-validation--opsional-patch)).
- **`SetupValidator()` harus jalan sebelum request pertama.** Nama field (`RegisterTagNameFunc`) disimpan di cache per struct saat struct itu pertama kali divalidasi. Karena itu `SetupValidator()` ada di awal `main` dan di `TestMain`.
- **`Lang()` wajib dipasang.** Tanpa middleware itu, `c.MustGet("trans")` di `BindError` panic dan client menerima 500.
- **Validasi format bukan validasi bisnis.** Validator hanya mengecek bentuk data. "Email sudah terdaftar" atau "stok cukup" dicek di service, karena butuh database.
