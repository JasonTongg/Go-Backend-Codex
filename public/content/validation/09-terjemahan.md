Pesan error bawaan validator berbentuk teknis dan berbahasa Inggris, misalnya `Key: 'User.Email' Error:Field validation for 'Email' failed on the 'email' tag`. Pesan seperti ini tidak cocok ditampilkan ke user.

Untungnya validator punya paket terjemahan bawaan untuk lebih dari 20 bahasa, termasuk Indonesia (`id`) dan Inggris (`en`). Dengan paket ini, setiap error bisa diubah menjadi kalimat yang siap ditampilkan, misalnya `email harus berupa alamat email yang valid`.

Install dua library pendukungnya dulu:

```bash
go get github.com/go-playground/universal-translator
go get github.com/go-playground/locales
```

## Setup

```go
import (
	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

var (
	validate *validator.Validate
	uni      *ut.UniversalTranslator
)

func setup() {
	validate = validator.New(validator.WithRequiredStructEnabled())

	// argumen pertama = fallback, sisanya = bahasa yang didukung
	uni = ut.New(en.New(), en.New(), id.New())

	transID, _ := uni.GetTranslator("id")
	transEN, _ := uni.GetTranslator("en")

	id_translations.RegisterDefaultTranslations(validate, transID)
	en_translations.RegisterDefaultTranslations(validate, transEN)
}
```

### Dari mana `en` dan `id`?

`en` dan `id` adalah **nama package** dari baris `import` di atas, bukan variabel. Di Go, nama package diambil dari bagian terakhir path import:

| Baris import | Nama package | Dipakai sebagai |
| --- | --- | --- |
| `import "github.com/go-playground/locales/en"` | `en` | `en.New()` |
| `import "github.com/go-playground/locales/id"` | `id` | `id.New()` |

`en.New()` dan `id.New()` membuat "aturan bahasa" untuk Inggris dan Indonesia. Hasilnya dimasukkan ke `ut.New(...)`.

Ada dua package lain yang folder terakhirnya **juga** bernama `en` dan `id`:

```text
github.com/go-playground/validator/v10/translations/en
github.com/go-playground/validator/v10/translations/id
```

Kalau di-import begitu saja, namanya bentrok dengan `en` dan `id` dari `locales`. Karena itu keduanya diberi **nama lain** (alias) saat di-import:

| Baris import | Dipakai sebagai | Isinya |
| --- | --- | --- |
| `"github.com/go-playground/locales/en"` | `en.New()` | aturan bahasa Inggris (angka, tanggal, bentuk jamak) |
| `"github.com/go-playground/locales/id"` | `id.New()` | aturan bahasa Indonesia |
| `ut "github.com/go-playground/universal-translator"` | `ut.New(...)` | pengumpul translator. Diberi alias `ut` supaya pendek |
| `en_translations "github.com/go-playground/validator/v10/translations/en"` | `en_translations.RegisterDefaultTranslations(...)` | kalimat error validator dalam bahasa Inggris |
| `id_translations "github.com/go-playground/validator/v10/translations/id"` | `id_translations.RegisterDefaultTranslations(...)` | kalimat error validator dalam bahasa Indonesia |

Jadi ada dua jenis package per bahasa: `locales/...` berisi aturan bahasanya, sedangkan `translations/...` berisi kalimat-kalimat pesan error validator. Keduanya dibutuhkan.

`locales/en` dan `locales/id` ikut terpasang lewat `go get github.com/go-playground/locales` di atas. `translations/en` dan `translations/id` sudah termasuk di dalam `github.com/go-playground/validator/v10`.

Ada beberapa bagian yang bekerja sama di sini:

| Bagian | Fungsinya |
| --- | --- |
| `locales/id`, `locales/en` | Aturan dasar setiap bahasa: cara menulis angka, bentuk jamak, tanggal |
| `ut.New(fallback, supported...)` | Kumpulan translator (penerjemah) untuk beberapa bahasa |
| `uni.GetTranslator("id")` | Mengambil translator untuk satu bahasa. Kalau bahasanya tidak terdaftar, nilai kedua (`found`) bernilai `false` dan yang dikembalikan translator fallback |
| `RegisterDefaultTranslations(v, trans)` | Mendaftarkan kalimat terjemahan untuk semua tag bawaan |

### Apa itu fallback

**Fallback** artinya **bahasa cadangan**: bahasa yang dipakai kalau bahasa yang diminta tidak ada. Bisa dibilang ini "bahasa default".

```go
uni = ut.New(en.New(), en.New(), id.New())
//           ^^^^^^^^  ^^^^^^^^^^^^^^^^^^
//           fallback  bahasa yang didukung
```

Contoh nyata: aplikasi hanya mendukung Indonesia dan Inggris, lalu ada user dari Jepang yang browser-nya meminta bahasa `ja`. Karena `ja` tidak ada, pesan error dikirim dalam bahasa fallback (Inggris), bukan kosong atau error.

Hasil tes dengan setup di atas:

| Bahasa yang diminta | Ketemu? (`found`) | Translator yang dipakai | Pesan untuk `required` |
| --- | --- | --- | --- |
| `"id"` | `true` | id | `Email wajib diisi` |
| `"en"` | `true` | en | `Email is a required field` |
| `"ja"` | `false` | en (fallback) | `Email is a required field` |
| `"fr-FR"` | `false` | en (fallback) | `Email is a required field` |
| `""` (header kosong) | `false` | en (fallback) | `Email is a required field` |

Jadi `GetTranslator` dan `FindTranslator` **tidak pernah mengembalikan nil**. Kalau bahasanya tidak ada, yang dikembalikan fallback, dan nilai kedua (`found`) bernilai `false`.

### Kenapa `en.New()` ditulis dua kali

Argumen pertama hanya menentukan bahasa cadangan. Supaya Inggris juga terdaftar sebagai bahasa yang **didukung**, ia harus ditulis lagi di daftar sesudahnya. Bedanya terlihat kalau `en` hanya ditulis sekali:

| Setup | `GetTranslator("en")` |
| --- | --- |
| `ut.New(en.New(), en.New(), id.New())` | `found = true` |
| `ut.New(en.New(), id.New())` | `found = false` (tetap dapat translator Inggris, tapi lewat jalur fallback) |

Kalau ditulis dua kali, fallback dan translator `"en"` adalah **objek yang sama**. Jadi kalimat yang didaftarkan lewat `en_translations.RegisterDefaultTranslations(validate, transEN)` otomatis juga dipakai saat fallback terjadi.

**Jebakan: bahasa fallback juga harus didaftarkan kalimatnya.** Fallback hanya memilih translator mana yang dipakai. Kalau kalimat untuk bahasa itu tidak pernah didaftarkan (`RegisterDefaultTranslations`), pesannya kembali ke pesan teknis. Contohnya kalau fallback-nya `id`, tapi yang didaftarkan hanya `en_translations`:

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
    {"nodes": ["fb"], "edges": ["get>fb"], "token": {"edge": "get>fb", "label": "ja"}, "text": "Fallback hanya memilih translator: di sini `id`, padahal yang didaftarkan hanya `en_translations`."},
    {"nodes": ["msg"], "edges": ["fb>msg"], "text": "Kalimat `id` tidak pernah didaftarkan, jadi pesannya kembali teknis: `Key: 'Login.Email' Error:Field validation for 'Email' failed on the 'required' tag`."}
  ]
}
```

## Memakai terjemahan

```go
err := validate.Struct(req)

var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	trans, _ := uni.GetTranslator("id")

	// satu per satu
	for _, fe := range verrs {
		fmt.Println(fe.Translate(trans))
	}

	// atau sekaligus: map[namespace]pesan
	msgs := verrs.Translate(trans)
	// map[RegisterRequest.email:email harus berupa alamat email yang valid ...]
}
```

Ada dua cara:

- **Satu per satu:** `fe.Translate(trans)` untuk setiap error.
- **Sekaligus:** `verrs.Translate(trans)` menghasilkan map. Key-nya jalur lengkap field (misalnya `RegisterRequest.email`), isinya pesan.

Contoh hasil dalam bahasa Indonesia (nama field sudah mengikuti JSON lewat `RegisterTagNameFunc`):

| Tag | Pesan |
| --- | --- |
| `required` | `email wajib diisi` |
| `email` | `email harus berupa alamat email yang valid` |
| `min=8` (string) | `panjang minimal password adalah 8 karakter` |
| `min=17` (angka) | `age harus 17 atau lebih besar` |
| `oneof=admin user` | `role harus berupa salah satu dari [admin user]` |
| `eqfield=Password` | `confirm_password harus sama dengan Password` |
| `unique` | `tags harus berisi nilai yang unik` |

Struct yang menghasilkan pesan-pesan di atas:

```go
type RegisterRequest struct {
	Email           string   `json:"email" validate:"required,email"`              // kosong → required, salah format → email
	Password        string   `json:"password" validate:"required,min=8"`           // min=8 untuk string: jumlah karakter
	Age             int      `json:"age" validate:"min=17"`                        // min=17 untuk angka: nilainya
	Role            string   `json:"role" validate:"oneof=admin user"`             // hanya boleh admin atau user
	ConfirmPassword string   `json:"confirm_password" validate:"eqfield=Password"` // harus sama dengan Password (nama Go)
	Tags            []string `json:"tags" validate:"unique"`                       // isi slice tidak boleh kembar
}
```

**Jebakan di `eqfield`:** parameternya tetap nama Go (`Password`), jadi kalimatnya campur: `confirm_password` (nama JSON) tapi `Password` (nama Go). Kalau ini mengganggu, timpa terjemahannya dengan kalimat sendiri (caranya di bawah).

## Memilih bahasa sesuai request

Browser mengirim header `Accept-Language` yang berisi bahasa pilihan user, misalnya `id-ID,id;q=0.9,en;q=0.8` (urutan dari yang paling diinginkan). Dari situ kita bisa memilih translator yang sesuai:

```go
func translatorFrom(c *fiber.Ctx) ut.Translator {
	lang := c.Get("Accept-Language") // "id-ID,id;q=0.9,en;q=0.8"
	trans, _ := uni.FindTranslator(strings.Split(strings.Split(lang, ",")[0], "-")[0])
	return trans
}
```

Cara kerjanya dengan contoh header di atas:

```anim
{
  "title": "translatorFrom memproses header id-ID,id;q=0.9,en;q=0.8",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "h", "label": "header", "sub": "`id-ID,id;q=0.9,en;q=0.8`"},
    {"id": "comma", "label": "sebelum koma pertama", "sub": "`\"id-ID\"`"},
    {"id": "dash", "label": "sebelum tanda minus", "sub": "`\"id\"`"},
    {"id": "find", "label": "`FindTranslator(\"id\")`"}
  ],
  "edges": [
    {"from": "h", "to": "comma"},
    {"from": "comma", "to": "dash"},
    {"from": "dash", "to": "find"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "Browser mengirim `id-ID,id;q=0.9,en;q=0.8`, urut dari yang paling diinginkan."},
    {"nodes": ["comma"], "edges": ["h>comma"], "text": "Ambil bagian sebelum koma pertama: `\"id-ID\"`."},
    {"nodes": ["dash"], "edges": ["comma>dash"], "text": "Ambil bagian sebelum tanda minus: `\"id\"`."},
    {"nodes": ["find"], "edges": ["dash>find"], "token": {"edge": "dash>find", "label": "id"}, "text": "`FindTranslator(\"id\")` mengembalikan translator pertama yang cocok; kalau tidak ada yang cocok, yang dikembalikan fallback."},
    {"nodes": ["comma"], "text": "Hanya bahasa pertama yang dicoba: dengan `fr-FR,id;q=0.8`, `fr` tidak didukung, jadi langsung fallback ke Inggris."}
  ]
}
```

`FindTranslator(locales...)` mengembalikan translator pertama yang cocok. Kalau tidak ada yang cocok, yang dikembalikan fallback.

### Dipakai di handler

Di handler Fiber, header dibaca dengan `c.Get`. Contoh pemakaiannya:

```go
type LoginRequest struct {
	Email string `json:"email" validate:"required,email"`
}

func login(c *fiber.Ctx) error {
	var req LoginRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "body tidak valid"})
	}

	var verrs validator.ValidationErrors
	if errors.As(validate.Struct(req), &verrs) {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"errors": verrs.Translate(translatorFrom(c)),
		})
	}
	return c.SendStatus(fiber.StatusOK)
}
```

`c.BodyParser` hanya membaca body. Validasinya tetap memakai `validate` kita sendiri, lalu pesan error diterjemahkan dengan translator dari `translatorFrom(c)`.

Hasil tes dengan body `{"email":""}`:

| Header `Accept-Language` | Status | Response |
| --- | --- | --- |
| `id-ID,id;q=0.9,en;q=0.8` | 422 | `{"errors":{"LoginRequest.Email":"Email wajib diisi"}}` |
| `en` | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |
| tidak dikirim (fallback) | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |
| `fr-FR,id;q=0.8` | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |

- Nama `Email` dan key `LoginRequest.Email` muncul apa adanya karena setup di atas belum memakai `RegisterTagNameFunc`.
- Baris terakhir menunjukkan batas `translatorFrom`: hanya bahasa **pertama** di header yang dicoba. `fr` tidak didukung, jadi langsung fallback ke Inggris, walaupun `id` ada di urutan kedua. Bab Template Lengkap punya versi yang mencoba semua bahasa di header.

## Menambah atau menimpa terjemahan

Tag buatan sendiri (custom validation) belum punya kalimat terjemahan. Kalau belum didaftarkan, `fe.Translate()` hanya mengembalikan `fe.Error()`, yaitu pesan teknis bahasa Inggris.

Mendaftarkan terjemahan butuh dua fungsi:

1. Fungsi pertama mendaftarkan **template** kalimat. `{0}`, `{1}`, dan seterusnya adalah **placeholder**, yaitu tempat kosong yang nanti diisi.
2. Fungsi kedua **mengisi placeholder** itu dengan data dari error (nama field, parameter, dll.).

```go
validate.RegisterTranslation("username", transID,
	// 1. daftarkan template; {0}, {1} = placeholder
	func(ut ut.Translator) error {
		return ut.Add("username", "{0} hanya boleh huruf kecil, angka, dan _", true)
	},
	// 2. isi placeholder dari FieldError
	func(ut ut.Translator, fe validator.FieldError) string {
		msg, _ := ut.T("username", fe.Field())
		return msg
	},
)
```

Di sini `{0}` diisi `fe.Field()`. Hasilnya misalnya `username hanya boleh huruf kecil, angka, dan _`.

Contoh dengan parameter, di mana `{1}` diisi `fe.Param()`:

```go
validate.RegisterTranslation("digits", transID,
	func(ut ut.Translator) error {
		return ut.Add("digits", "{0} harus berisi tepat {1} digit angka", true)
	},
	func(ut ut.Translator, fe validator.FieldError) string {
		msg, _ := ut.T("digits", fe.Field(), fe.Param())
		return msg
	},
)
```

Untuk field `code` dengan tag `digits=6`, hasilnya `code harus berisi tepat 6 digit angka`.

Hal yang perlu diingat:

- **Argumen `true` di `ut.Add`** artinya boleh menimpa terjemahan yang sudah ada. Pakai ini untuk mengganti kalimat bawaan, misalnya `required` diganti menjadi `"{0} tidak boleh kosong"`.
- **Daftarkan terjemahan sendiri setelah `RegisterDefaultTranslations`.** Kalau urutannya terbalik, terjemahan bawaan (yang tidak diizinkan menimpa) akan bentrok dengan kalimatmu dan mengembalikan error.
- **Tag alias perlu terjemahan sendiri.** Terjemahan dicari dengan nama alias dulu (`fe.Tag()`), lalu dengan tag aslinya (`fe.ActualTag()`). Tapi kalimat bawaan untuk tag aslinya **tidak selalu** bisa dipakai. Hasil tes alias tanpa terjemahan sendiri:

  | Tag asli yang gagal | Pesan |
  | --- | --- |
  | `min`, `max`, `len`, `gte` | normal, misalnya `panjang minimal password adalah 8 karakter` |
  | `required`, `email`, `url`, `numeric`, `oneof` | pesan teknis `Key: '...' Error:Field validation for '...' failed on the '<alias>' tag` |

  Penyebabnya: kalimat bawaan `required` dan kawan-kawannya diambil memakai `fe.Tag()`, yang isinya nama alias, bukan `required`. Jadi **selalu daftarkan terjemahan untuk setiap alias**, misalnya `"{0} wajib diisi, 8-72 karakter"` untuk alias `password`.

## Tanpa paket terjemahan

Kalau aplikasimu hanya memakai satu bahasa dan jenis pesannya sedikit, `switch fe.Tag()` seperti di bab Error Handling sudah cukup. Cara itu juga tidak butuh library tambahan.

**Gampangnya:** satu bahasa dan pesan sedikit, pakai `switch`. Banyak bahasa atau ingin pesan lengkap untuk semua tag bawaan, pakai paket terjemahan.
