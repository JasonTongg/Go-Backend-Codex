Pesan error bawaan validator Gin berbentuk teknis dan berbahasa Inggris, misalnya `Key: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag`. Pesan seperti ini tidak cocok ditampilkan ke user.

Validator di dalam Gin (go-playground/validator v10) punya paket terjemahan untuk lebih dari 20 bahasa, termasuk Indonesia (`id`) dan Inggris (`en`). Dengan paket ini setiap error bisa diubah menjadi kalimat yang siap ditampilkan, misalnya `email harus berupa alamat email yang valid`, dan bahasanya bisa dipilih per request.

Versi yang dipakai di bab ini: Gin v1.12.0, validator v10.30.1, universal-translator v0.18.1, locales v0.14.1. Tiga library terakhir sudah ikut terpasang saat `go get github.com/gin-gonic/gin@v1.12.0` (sebagai dependency tidak langsung). Setelah menulis `import` di bawah, jalankan:

```bash
go mod tidy
```

Bab ini melanjutkan kode dari dua bab sebelumnya: `SetupValidator`, `fieldPath`, `FieldErrors`, dan `BindError` dari bab [Error Handling](#gin-validation--error-handling), serta aturan `username`, `digits`, dan alias `password` dari bab [Aturan Sendiri](#gin-validation--custom). Yang ditambahkan di sini hanya penerjemahnya.

Bentuk respons sama dengan bab lain: **422** `{"errors": {...}}` untuk gagal validasi dan **400** `{"message": "..."}` untuk body yang rusak.

## Struct yang dipakai

```go
type RegisterRequest struct {
	Name     string `json:"name" binding:"required,min=3,max=50"`
	Email    string `json:"email" binding:"required,email"`
	Age      int    `json:"age" binding:"required,gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

type ProfileRequest struct {
	Username string `json:"username" binding:"required,username"` // aturan sendiri
	Pin      string `json:"pin" binding:"required,digits=6"`       // aturan sendiri + parameter
	Password string `json:"password" binding:"password"`           // alias
}
```

`username`, `digits`, dan `password` bukan aturan bawaan. Ketiganya didaftarkan oleh `SetupValidator` di bab [Aturan Sendiri](#gin-validation--custom). Bab ini menambahkan kalimat terjemahannya di bagian **Pesan untuk aturan sendiri**.

## Pasang penerjemah di validator Gin

**Kegunaan:** API yang dipakai aplikasi mobile atau web untuk user Indonesia dan luar negeri. Form daftar, checkout, atau edit profil bisa langsung menampilkan pesan dari server di bawah input yang salah, dalam bahasa user.

Gin menyimpan validatornya di variabel `binding.Validator`. Objek `*validator.Validate` di dalamnya diambil lewat `binding.Validator.Engine()`. Ke objek itulah kalimat terjemahan didaftarkan, karena error dari `ShouldBindJSON` dibuat oleh objek yang sama. `SetupValidator` dari bab sebelumnya juga mendaftar ke objek ini, jadi terjemahan cukup ditambahkan sebagai fungsi kedua, `SetupTranslator`:

```go
import (
	"errors"
	"log"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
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

// SetupTranslator dipanggil sekali di main, SETELAH SetupValidator
// (bab Error Handling dan Aturan Sendiri), sebelum router dibuat.
func SetupTranslator() error {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return errors.New("validator Gin bukan *validator.Validate")
	}

	// 1. dua bahasa; argumen pertama = fallback
	uni = ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")

	// 2. kalimat untuk semua aturan bawaan
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return err
	}

	// 3. kalimat untuk aturan sendiri dan alias dari bab Aturan Sendiri
	for tag, msg := range translatedMessages {
		if err := addMessage(v, tag, msg); err != nil {
			return err
		}
	}
	return nil
}
```

`translatedMessages` dan `addMessage` ada di bagian **Pesan untuk aturan sendiri** di bawah. Kalau belum punya aturan sendiri, langkah 3 boleh dihapus.

Lalu di `main`:

```go
func main() {
	SetupValidator() // nama JSON + aturan sendiri (bab Error Handling, Aturan Sendiri)
	if err := SetupTranslator(); err != nil {
		log.Fatal(err)
	}
	log.Fatal(newRouter().Run(":8080"))
}
```

`SetupValidator` tidak mengembalikan error, sedangkan `SetupTranslator` mengembalikan error. Alasannya, `RegisterDefaultTranslations` dan `RegisterTranslation` bisa gagal (lihat jebakan urutan di akhir bab), dan kegagalan itu harus menghentikan program sebelum server menerima request.

Hal yang perlu diketahui:

- **`SetupValidator` dulu.** `RegisterTagNameFunc` di dalamnya membuat `{0}` di kalimat terisi nama JSON (`email`), bukan nama Go (`Email`).
- **Panggil sebelum request pertama.** Validator menyimpan cache per struct. `RegisterTagNameFunc` yang dipanggil sesudah sebuah struct pernah divalidasi tidak berlaku untuk struct itu (sudah dites: nama field tetap `Email`). Dokumentasi validator juga menyebut semua fungsi `Register...` tidak aman dipanggil saat validasi sedang berjalan.
- **Kalau validator Gin sudah diganti** dengan validator sendiri (bab [Mengganti Validator Gin](#gin-validation--validator-sendiri)), `Engine()` mengembalikan validator milikmu, jadi `SetupTranslator` otomatis mendaftarkan terjemahan ke sana.

### Dari mana `en` dan `id`?

`en` dan `id` adalah **nama package** dari baris `import`, bukan variabel. Di Go, nama package diambil dari bagian terakhir path import.

Ada dua package lain yang folder terakhirnya **juga** bernama `en` dan `id` (di dalam validator). Supaya tidak bentrok, keduanya diberi nama lain (alias) saat di-import:

| Baris import | Dipakai sebagai | Isinya |
| --- | --- | --- |
| `"github.com/go-playground/locales/en"` | `en.New()` | aturan bahasa Inggris (angka, tanggal, bentuk jamak) |
| `"github.com/go-playground/locales/id"` | `id.New()` | aturan bahasa Indonesia |
| `ut "github.com/go-playground/universal-translator"` | `ut.New(...)` | pengumpul translator, diberi alias `ut` supaya pendek |
| `en_translations ".../validator/v10/translations/en"` | `en_translations.RegisterDefaultTranslations(...)` | kalimat error validator dalam bahasa Inggris |
| `id_translations ".../validator/v10/translations/id"` | `id_translations.RegisterDefaultTranslations(...)` | kalimat error validator dalam bahasa Indonesia |

Jadi per bahasa ada dua package: `locales/...` berisi aturan bahasanya, `translations/...` berisi kalimat pesan error. Keduanya dibutuhkan.

Bagian-bagian yang bekerja sama:

| Bagian | Fungsinya |
| --- | --- |
| `ut.New(fallback, supported...)` | Kumpulan translator untuk beberapa bahasa |
| `uni.GetTranslator("id")` | Mengambil translator satu bahasa. Kalau bahasanya tidak terdaftar, nilai kedua (`found`) bernilai `false` dan yang dikembalikan translator fallback |
| `uni.FindTranslator("fr", "id")` | Mencoba beberapa bahasa berurutan, mengembalikan yang pertama cocok |
| `RegisterDefaultTranslations(v, trans)` | Mendaftarkan kalimat untuk semua aturan bawaan ke validator `v` |

### Apa itu fallback

**Fallback** artinya **bahasa cadangan**: bahasa yang dipakai kalau bahasa yang diminta tidak ada.

```go
uni = ut.New(en.New(), en.New(), id.New())
//           ^^^^^^^^  ^^^^^^^^^^^^^^^^^^
//           fallback  bahasa yang didukung
```

Hasil tes dengan setup di atas:

| Bahasa yang diminta | `found` | Translator yang dipakai |
| --- | --- | --- |
| `"id"` | `true` | id |
| `"en"` | `true` | en |
| `"ja"` | `false` | en (fallback) |
| `"fr-FR"` | `false` | en (fallback) |
| `"id-ID"` | `false` | en (fallback) |
| `""` | `false` | en (fallback) |

- `GetTranslator` dan `FindTranslator` **tidak pernah mengembalikan nil**. Kalau bahasanya tidak ada, yang dikembalikan fallback.
- `"id-ID"` tidak cocok dengan `"id"`. Karena itu helper di bagian Accept-Language di bawah juga mencoba bagian sebelum tanda minus.

### Kenapa `en.New()` ditulis dua kali

Argumen pertama hanya menentukan bahasa cadangan. Supaya Inggris juga terdaftar sebagai bahasa yang **didukung**, ia harus ditulis lagi:

| Setup | `GetTranslator("en")` |
| --- | --- |
| `ut.New(en.New(), en.New(), id.New())` | `found = true` |
| `ut.New(en.New(), id.New())` | `found = false` (tetap dapat translator Inggris, tapi lewat jalur fallback) |

**Jebakan: bahasa fallback juga harus didaftarkan kalimatnya.** Fallback hanya memilih translator. Kalau fallback-nya `id` tapi yang didaftarkan hanya `en_translations`, permintaan `"ja"` jatuh ke `id` yang belum punya kalimat, dan pesannya kembali teknis:

```anim
{
  "title": "Fallback ke bahasa yang kalimatnya belum didaftarkan",
  "layout": "flow",
  "nodes": [
    {"id": "get", "label": "`GetTranslator(\"ja\")`"},
    {"id": "fb", "label": "fallback `id`", "sub": "belum punya kalimat"},
    {"id": "msg", "label": "pesan teknis"}
  ],
  "edges": [
    {"from": "get", "to": "fb"},
    {"from": "fb", "to": "msg"}
  ],
  "steps": [
    {"nodes": ["get"], "text": "Bahasa yang diminta, `\"ja\"`, tidak terdaftar."},
    {"nodes": ["fb"], "edges": ["get>fb"], "token": {"edge": "get>fb", "label": "ja"}, "text": "Fallback memilih translator `id`, padahal yang didaftarkan hanya `en_translations`."},
    {"nodes": ["msg"], "edges": ["fb>msg"], "text": "`id` belum punya kalimat, jadi pesannya kembali teknis: `Key: 'X.A' Error:Field validation for 'A' failed on the 'required' tag`."}
  ]
}
```

## Menerjemahkan error di handler

**Kegunaan:** setiap endpoint yang membalas 422. Client cukup menampilkan isi `errors` apa adanya, tanpa menyusun kalimat sendiri.

Bab [Error Handling](#gin-validation--error-handling) membuat helper `FieldErrors(err)` yang mengubah error validasi menjadi map `nama field → pesan`. Versi di bawah sama, tapi pesannya diambil dari translator:

```go
// TranslateErrors sama seperti FieldErrors (bab Error Handling),
// tapi pesannya diambil dari translator trans.
func TranslateErrors(err error, trans ut.Translator) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		// fieldPath dari bab Error Handling: items[0].qty
		out[fieldPath(fe)] = fe.Translate(trans)
	}
	return out
}
```

- Key-nya dibuat oleh `fieldPath` dari bab Error Handling, jadi sama persis dengan key `FieldErrors`. Yang berbeda hanya kalimatnya.
- `fe.Translate(trans)` mengambil kalimat untuk tag yang gagal dalam bahasa `trans`, lalu mengisi nama field dan parameternya.
- Hasilnya `nil` kalau `err` bukan error validasi (misalnya JSON rusak). Itu tanda untuk membalas 400.

Handler pertama, selalu dalam bahasa Indonesia:

```go
func registerID(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "body JSON tidak valid"})
			return
		}
		trans, _ := uni.GetTranslator("id")
		c.JSON(http.StatusUnprocessableEntity, gin.H{
			"errors": TranslateErrors(err, trans),
		})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "terdaftar"})
}
```

**Data:**

| Body | Keterangan |
| --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` | semua field salah |
| `{}` | semua field kosong |
| `{"name":` | JSON terpotong |

**Hasil:**

| Body | Status | Response |
| --- | --- | --- |
| semua field salah | 422 | `{"errors":{"age":"age harus 17 atau lebih besar","email":"email harus berupa alamat email yang valid","name":"panjang minimal name adalah 3 karakter","password":"panjang minimal password adalah 8 karakter"}}` |
| `{}` | 422 | `{"errors":{"age":"age wajib diisi","email":"email wajib diisi","name":"name wajib diisi","password":"password wajib diisi"}}` |
| `{"name":` | 400 | `{"message":"body JSON tidak valid"}` |

## Pesan per aturan

**Kegunaan:** tahu kalimat apa yang akan dilihat user untuk setiap aturan, supaya bisa memutuskan mana yang cukup dan mana yang perlu ditimpa dengan kalimat sendiri.

Struct untuk tes ini (hanya untuk melihat pesan):

```go
type RuleDemo struct {
	Role            string   `json:"role" binding:"oneof=admin user"`
	Website         string   `json:"website" binding:"url"`
	Phone           string   `json:"phone" binding:"e164"`
	ZipCode         string   `json:"zip_code" binding:"numeric"`
	Password        string   `json:"password"`
	ConfirmPassword string   `json:"confirm_password" binding:"eqfield=Password"`
	Tags            []string `json:"tags" binding:"unique"`
	BirthDate       string   `json:"birth_date" binding:"datetime=2006-01-02"`
	Nickname        string   `json:"nickname" binding:"max=10"`
	Code            string   `json:"code" binding:"len=5"`
	Qty             int      `json:"qty" binding:"lte=100"`
}
```

**Data** (dikirim lewat `ShouldBindJSON`):

| Field | Nilai |
| --- | --- |
| `role` | `"owner"` |
| `website` | `"bukan-url"` |
| `phone` | `"0812"` |
| `zip_code` | `"12a"` |
| `password` / `confirm_password` | `"rahasia123"` / `"rahasia"` |
| `tags` | `["a","a"]` |
| `birth_date` | `"17-08-1990"` |
| `nickname` | `"namanya-panjang"` |
| `code` | `"123"` |
| `qty` | `101` |

**Hasil** (ditambah pesan dari contoh `RegisterRequest` dan `CreateOrderRequest`):

| Tag | Pesan `id` | Pesan `en` |
| --- | --- | --- |
| `required` | `product_id wajib diisi` | `product_id is a required field` |
| `email` | `email harus berupa alamat email yang valid` | `email must be a valid email address` |
| `min=3` (string) | `panjang minimal name adalah 3 karakter` | `name must be at least 3 characters in length` |
| `max=10` (string) | `panjang maksimal nickname adalah 10 karakter` | `nickname must be a maximum of 10 characters in length` |
| `len=5` (string) | `panjang code harus 5 karakter` | `code must be 5 characters in length` |
| `gte=17` (angka) | `age harus 17 atau lebih besar` | `age must be 17 or greater` |
| `gte=1` (angka) | `qty harus 1 atau lebih besar` | `qty must be 1 or greater` |
| `lte=100` (angka) | `qty harus 100 atau kurang` | `qty must be 100 or less` |
| `min=1` (slice) | `items harus berisi minimal 1 item` | `items must contain at least 1 item` |
| `oneof=admin user` | `role harus berupa salah satu dari [admin user]` | `role must be one of [admin user]` |
| `url` | `website harus berupa URL yang valid` | `website must be a valid URL` |
| `e164` | `phone harus berupa nomor telepon format E.164 yang valid` | `phone must be a valid E.164 formatted phone number` |
| `numeric` | `zip_code harus berupa nilai numerik yang valid` | `zip_code must be a valid numeric value` |
| `eqfield=Password` | `confirm_password harus sama dengan Password` | `confirm_password must be equal to Password` |
| `unique` | `tags harus berisi nilai yang unik` | `tags must contain unique values` |
| `datetime=2006-01-02` | `birth_date tidak sesuai dengan format 2006-01-02` | `birth_date does not match the 2006-01-02 format` |

Hal yang perlu diperhatikan dari tabel:

- **`min`, `max`, `len` punya kalimat berbeda per tipe.** Untuk string artinya jumlah karakter, untuk slice jumlah item, untuk angka nilainya.
- **`eqfield` mencampur nama.** Parameternya tetap nama Go (`Password`), jadi kalimatnya `confirm_password ... Password`. Kalau mengganggu, timpa kalimatnya (lihat bagian di bawah).
- **`datetime` menampilkan layout Go** (`2006-01-02`), yang membingungkan bagi user. Kalimat ini juga kandidat untuk ditimpa, misalnya `{0} harus berformat YYYY-MM-DD`.

### Field di dalam slice

**Data:**

| Body | Isi |
| --- | --- |
| `{"items":[{"product_id":"P-1","qty":0},{"qty":500}]}` | item ke-0 qty 0, item ke-1 tanpa product_id dan qty 500 |

**Hasil (`Accept-Language: id`):**

| Key | Pesan |
| --- | --- |
| `items[0].qty` | `qty harus 1 atau lebih besar` |
| `items[1].product_id` | `product_id wajib diisi` |
| `items[1].qty` | `qty harus 100 atau kurang` |

Key-nya jalur lengkap (`items[0].qty`), tapi `{0}` di kalimat hanya nama field terakhir (`qty`). Client memakai key untuk menaruh pesan di baris yang benar.

`qty` tidak memakai `required`, jadi `qty: 0` ditangkap oleh `gte=1` dengan kalimat `qty harus 1 atau lebih besar`. Kalau `qty` diberi `required`, `0` akan dilaporkan sebagai `qty wajib diisi`, karena `required` menganggap `0` sebagai "tidak diisi" (lihat bab [Opsional, Pointer & PATCH](#gin-validation--opsional-patch)).

## Memilih bahasa dari Accept-Language

**Kegunaan:** satu API untuk aplikasi dengan pilihan bahasa. Aplikasi atau browser mengirim bahasa user di header, server membalas dengan bahasa itu tanpa endpoint terpisah.

Browser mengirim header `Accept-Language`, misalnya `id-ID,id;q=0.9,en;q=0.8`. Urutannya dari yang paling diinginkan. Helper ini mencoba **semua** bahasa di header, berurutan:

```go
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

Cara kerjanya dengan header `fr-FR,id;q=0.8`:

```anim
{
  "title": "translatorFor memproses header fr-FR,id;q=0.8",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "h", "label": "header", "sub": "`fr-FR,id;q=0.8`"},
    {"id": "split", "label": "potong per koma", "sub": "`\"fr-FR\", \"id;q=0.8\"`"},
    {"id": "q", "label": "buang \";q=...\"", "sub": "`\"fr-FR\", \"id\"`"},
    {"id": "base", "label": "tambah bagian sebelum -", "sub": "`\"fr-FR\", \"fr\", \"id\", \"id\"`"},
    {"id": "find", "label": "`FindTranslator(...)`", "sub": "`\"id\"`"}
  ],
  "edges": [
    {"from": "h", "to": "split"},
    {"from": "split", "to": "q"},
    {"from": "q", "to": "base"},
    {"from": "base", "to": "find"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "Header `Accept-Language` berisi `fr-FR,id;q=0.8`, urut dari yang paling diinginkan."},
    {"nodes": ["split"], "edges": ["h>split"], "text": "Header dipotong per koma: `\"fr-FR\"` dan `\"id;q=0.8\"`."},
    {"nodes": ["q"], "edges": ["split>q"], "text": "Bagian `;q=...` dibuang: `\"fr-FR\"` dan `\"id\"`; nilai `q` tidak dipakai untuk mengurutkan."},
    {"nodes": ["base"], "edges": ["q>base"], "text": "Setiap bahasa juga dicoba tanpa kode negara, jadi daftarnya `\"fr-FR\"`, `\"fr\"`, `\"id\"`, `\"id\"`."},
    {"nodes": ["find"], "edges": ["base>find"], "token": {"edge": "base>find", "label": "4 bahasa"}, "text": "`FindTranslator` mencoba berurutan dan mengembalikan `\"id\"`, yang pertama terdaftar."},
    {"nodes": ["find"], "text": "Karena `fr` tidak didukung, helper lanjut ke bahasa berikutnya, jadi pesannya bahasa Indonesia."}
  ]
}
```

Nilai `q` tidak dipakai untuk mengurutkan. Browser sudah mengirim bahasa dari yang paling diinginkan, jadi urutan di header cukup.

### Middleware: pilih sekali per request

Supaya setiap handler tidak membaca header sendiri, pilih translator di middleware dan simpan di context Gin:

```go
// Lang menaruh translator yang cocok untuk request ini di context Gin.
func Lang() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Set("trans", translatorFor(c.GetHeader("Accept-Language")))
		c.Next()
	}
}

// BindErrorLang seperti BindError (bab Error Handling),
// tapi error validasi dibalas dengan pesan terjemahan.
func BindErrorLang(c *gin.Context, err error) {
	trans := c.MustGet("trans").(ut.Translator)
	if errs := TranslateErrors(err, trans); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
		return
	}
	BindError(c, err) // body rusak: 400/413/500 seperti biasa
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindErrorLang(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "terdaftar"})
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.Use(Lang()) // sebelum semua route
	router.POST("/register", register)
	router.POST("/orders", createOrder)
	router.PUT("/profile", updateProfile)
	return router
}
```

Error yang bukan error validasi (JSON rusak, body terlalu besar, tipe salah) diteruskan ke `BindError`, jadi status dan pesannya sama dengan bab Error Handling.

`createOrder` dan `updateProfile` bentuknya sama dengan `register`, hanya struct-nya `CreateOrderRequest` dan `ProfileRequest`.

`c.MustGet` panic kalau key `"trans"` tidak ada. Itu hanya terjadi kalau middleware `Lang()` lupa dipasang, jadi panic di sini justru membantu menemukan kesalahan itu saat development.

```anim
{
  "title": "Lang() memilih translator sekali per request, BindErrorLang memakainya",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`Accept-Language`"},
    {"id": "lang", "label": "`Lang()`", "sub": "`c.Set(\"trans\", ...)`"},
    {"id": "h", "label": "`register`", "sub": "`ShouldBindJSON`"},
    {"id": "be", "label": "`BindErrorLang`", "sub": "`c.MustGet(\"trans\")`"},
    {"id": "c", "label": "client"}
  ],
  "edges": [
    {"from": "req", "to": "lang"},
    {"from": "lang", "to": "h"},
    {"from": "h", "to": "be"},
    {"from": "be", "to": "c"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>lang"], "token": {"edge": "req>lang", "label": "request"}, "text": "Request masuk dengan header `Accept-Language`, misalnya `fr-FR,id;q=0.8`."},
    {"nodes": ["lang"], "text": "Middleware `Lang()` memanggil `translatorFor`, lalu menyimpan translator-nya di context Gin dengan key `\"trans\"`."},
    {"nodes": ["h"], "edges": ["lang>h"], "token": {"edge": "lang>h", "label": "trans"}, "text": "`c.Next()` meneruskan request ke handler `register`, yang memanggil `ShouldBindJSON`."},
    {"nodes": ["be"], "edges": ["h>be"], "token": {"edge": "h>be", "label": "err"}, "text": "Kalau gagal, handler memanggil `BindErrorLang`, yang mengambil translator dengan `c.MustGet(\"trans\")`."},
    {"nodes": ["be"], "text": "Error validasi diterjemahkan dengan `TranslateErrors`; error lain (JSON rusak, body terlalu besar, tipe salah) diteruskan ke `BindError`."},
    {"nodes": ["c"], "edges": ["be>c"], "token": {"edge": "be>c", "label": "422"}, "text": "Client menerima `422` dengan pesan dalam bahasa yang dipilih, misalnya `email harus berupa alamat email yang valid`."},
    {"nodes": ["lang"], "text": "Kalau `Lang()` lupa dipasang, `c.MustGet` panic, jadi kesalahan itu ketahuan saat development."}
  ]
}
```

**Data:** body `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` dikirim dengan header berbeda-beda.

**Hasil:**

| Header `Accept-Language` | Bahasa | Pesan untuk `email` |
| --- | --- | --- |
| `id-ID,id;q=0.9,en;q=0.8` | id | `email harus berupa alamat email yang valid` |
| `id` | id | `email harus berupa alamat email yang valid` |
| `ID` | id | `email harus berupa alamat email yang valid` |
| `en-US,en;q=0.9` | en | `email must be a valid email address` |
| `fr-FR,id;q=0.8` | id | `email harus berupa alamat email yang valid` |
| `ja` | en (fallback) | `email must be a valid email address` |
| kosong / tidak dikirim | en (fallback) | `email must be a valid email address` |

Semua baris di atas berstatus 422. Contoh body lengkap untuk `en-US,en;q=0.9`:

```json
{
  "errors": {
    "age": "age must be 17 or greater",
    "email": "email must be a valid email address",
    "name": "name must be at least 3 characters in length",
    "password": "password must be at least 8 characters in length"
  }
}
```

- `ID` (huruf besar) tetap cocok, karena `FindTranslator` tidak membedakan huruf besar dan kecil.
- `fr-FR,id;q=0.8` menjadi Indonesia karena `fr` tidak didukung dan helper lanjut ke bahasa berikutnya. Helper yang hanya membaca bahasa pertama akan langsung jatuh ke fallback.

## Pesan untuk aturan sendiri

**Kegunaan:** aturan khusus bisnis seperti username, PIN, kode pos, atau kode voucher. Tanpa kalimat terjemahan, aturan ini tetap menampilkan pesan teknis walaupun aturan bawaan sudah rapi.

Aturan yang didaftarkan dengan `RegisterValidation` atau `RegisterAlias` belum punya kalimat terjemahan. Pesan di `customMessages` (bab Error Handling dan Aturan Sendiri) hanya dipakai oleh `FieldErrors`, bukan oleh `fe.Translate`. Hasil tes `ProfileRequest` setelah `SetupValidator` dan `RegisterDefaultTranslations`, **tanpa** langkah 3:

**Data:**

| Field | Nilai | Aturan |
| --- | --- | --- |
| `username` | `"Budi!"` | `username` (huruf kecil, angka, `_`, 3-20 karakter) |
| `pin` | `"12a"` | `digits=6` |
| `password` | `""` | alias `password` = `required,min=8,max=72` |

**Hasil (`Accept-Language: id`), 422:**

| Key | Pesan |
| --- | --- |
| `username` | `Key: 'ProfileRequest.username' Error:Field validation for 'username' failed on the 'username' tag` |
| `pin` | `Key: 'ProfileRequest.pin' Error:Field validation for 'pin' failed on the 'digits' tag` |
| `password` | `Key: 'ProfileRequest.password' Error:Field validation for 'password' failed on the 'password' tag` |

Kalimat didaftarkan dengan `RegisterTranslation`, yang butuh dua fungsi:

1. Fungsi pertama menyimpan **template** kalimat. `{0}`, `{1}` adalah **placeholder**, tempat kosong yang nanti diisi.
2. Fungsi kedua **mengisi placeholder** dengan data dari error: `{0}` nama field, `{1}` parameter tag (misalnya `6` dari `digits=6`). Perannya sama dengan `{field}` dan `{param}` di `customMessages`.

Helper berikut mendaftarkan satu kalimat untuk semua bahasa sekaligus:

```go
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
			// 1. simpan template kalimat; true = boleh menimpa
			func(t ut.Translator) error {
				return t.Add(tag, text, true)
			},
			// 2. isi {0} dan {1} dari error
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
```

Kalimatnya dikumpulkan di satu map, yang dibaca langkah 3 `SetupTranslator`:

```go
// translatedMessages: kalimat per bahasa untuk aturan sendiri dan alias.
// {0} = nama field, {1} = parameter tag.
var translatedMessages = map[string]Msg{
	"username": {
		EN: "{0} may only contain lowercase letters, numbers and _ (3-20 characters)",
		ID: "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)",
	},
	"digits": {
		EN: "{0} must be exactly {1} digits",
		ID: "{0} harus tepat {1} digit angka",
	},
	"password": {
		EN: "{0} is required, 8-72 characters",
		ID: "{0} wajib diisi, 8-72 karakter",
	},
}
```

Setiap aturan baru di `SetupValidator` sebaiknya langsung diberi dua pesan: satu di `customMessages` (untuk `FieldErrors`) dan satu di `translatedMessages` (untuk `TranslateErrors`). Kalau aplikasi sudah sepenuhnya memakai `TranslateErrors`, `customMessages` boleh dikosongkan.

**Hasil** dengan data yang sama, 422:

| Key | `Accept-Language: id` | `Accept-Language: en` |
| --- | --- | --- |
| `username` | `username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)` | `username may only contain lowercase letters, numbers and _ (3-20 characters)` |
| `pin` | `pin harus tepat 6 digit angka` | `pin must be exactly 6 digits` |
| `password` | `password wajib diisi, 8-72 karakter` | `password is required, 8-72 characters` |

Body `{"username":"budi_01","pin":"123456","password":"rahasia123"}` lolos dengan 200 `{"message":"profil disimpan"}`.

### Alias selalu butuh kalimat sendiri

Saat alias gagal, terjemahan dicari dengan nama alias (`password`). Untuk sebagian aturan, kalimat bawaan dari aturan aslinya masih terpakai, untuk sebagian lagi tidak. Hasil tes alias `password` = `required,min=8,max=72` **tanpa** kalimat sendiri:

| `password` | Aturan asli yang gagal | Pesan |
| --- | --- | --- |
| `"abc"` | `min` | `panjang minimal password adalah 8 karakter` (normal) |
| `""` | `required` | `Key: 'ProfileRequest.password' Error:Field validation for 'password' failed on the 'password' tag` |

Untuk kasus kedua validator juga mencetak log `warning: error translating FieldError: ...`. Jadi **daftarkan kalimat untuk setiap alias**. Dengan entri `"password"` di `translatedMessages`, kedua kasus menampilkan `password wajib diisi, 8-72 karakter`.

### Menimpa kalimat bawaan

Argumen `true` di `t.Add(tag, text, true)` artinya boleh menimpa kalimat yang sudah ada. Jadi `addMessage` juga bisa dipakai untuk mengganti kalimat bawaan:

```go
// tambahkan ke translatedMessages
"required": {
	EN: "{0} must not be empty",
	ID: "{0} tidak boleh kosong",
},
```

Body `{}` ke `/register` setelah itu:

| Header | Response (422) |
| --- | --- |
| `id` | `{"errors":{"age":"age tidak boleh kosong","email":"email tidak boleh kosong","name":"name tidak boleh kosong","password":"password tidak boleh kosong"}}` |
| `en` | `{"errors":{"age":"age must not be empty","email":"email must not be empty","name":"name must not be empty","password":"password must not be empty"}}` |

**Jebakan urutan.** Kalimat sendiri harus didaftarkan **setelah** `RegisterDefaultTranslations`. Kalau terbalik, kalimat bawaan (yang tidak boleh menimpa) bentrok dengan kalimatmu:

```text
error: conflicting key 'required' rule 'Unknown' with text '{0} wajib diisi' for locale 'id', value being ignored
```

Lebih buruk lagi, `RegisterDefaultTranslations` **berhenti** di tag yang bentrok. Tag yang ada di daftar sesudahnya (misalnya `unique`) tidak pernah didaftarkan, jadi pesannya kembali teknis: `Key: 'X.T' Error:Field validation for 'T' failed on the 'unique' tag`. Karena itu `SetupTranslator` mendaftarkan kalimat bawaan dulu (langkah 2), baru `translatedMessages` (langkah 3), dan memeriksa error dari setiap langkah.

## Tanpa paket terjemahan

**Kegunaan:** API internal atau aplikasi kecil yang hanya memakai satu bahasa.

Kalau hanya butuh satu bahasa dan jenis aturannya sedikit, `FieldErrors` dari bab [Error Handling](#gin-validation--error-handling), yang menyusun kalimat dengan `switch fe.Tag()` dan `customMessages`, sudah cukup dan tidak butuh library tambahan.

| Kebutuhan | Pakai |
| --- | --- |
| Satu bahasa, aturan sedikit | `FieldErrors` dengan `switch` dan `customMessages` |
| Dua bahasa atau lebih | paket terjemahan + `TranslateErrors` |
| Ingin kalimat lengkap untuk semua aturan bawaan tanpa menulis sendiri | paket terjemahan, walaupun satu bahasa |

**Gampangnya:** panggil `SetupValidator()` lalu `SetupTranslator()` di `main`. `SetupTranslator` mengambil validator Gin lewat `binding.Validator.Engine()`, mendaftarkan `RegisterDefaultTranslations` untuk `en` dan `id`, lalu kalimat aturan sendiri dan alias dari `translatedMessages`. Pilih translator per request dari `Accept-Language` di middleware, lalu balas 422 dengan `TranslateErrors` lewat `BindErrorLang`.
