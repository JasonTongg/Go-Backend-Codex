**Kegunaan:** menyiapkan validator Gin sekali saat start: nama field dari tag `json`/`form`, kalimat error untuk semua aturan validasi dalam bahasa Inggris dan Indonesia, ditambah terjemahan pesan error kita sendiri dari `messages.go`. `Translator` memilih bahasa dari header `Accept-Language`.

| Fungsi | Tugas |
|---|---|
| `Setup` | dipanggil sekali (oleh Wire): ambil validator milik Gin, daftarkan `fieldName`, buat translator `en` dan `id`, pasang kalimat bawaan validator untuk kedua bahasa, lalu masukkan tabel `indonesian` dari `messages.go` ke translator `id` |
| `fieldName` | nama field dari tag `json`, lalu `form`: `Price` menjadi `price`, `AfterID` (`form:"after_id"`) menjadi `after_id` |
| `Translator` | pilih bahasa dari `Accept-Language`, misalnya `id-ID,id;q=0.9,en;q=0.8` menjadi `id`. Bahasa yang tidak didukung jatuh ke `en` |

Hasil asli untuk register dengan `{"email":"budi","password":"123"}`:

| `Accept-Language` | `message` untuk field `password` | `message` utama |
|---|---|---|
| (tidak dikirim) | `password must be at least 8 characters in length` | `input is not valid` |
| `id` | `panjang minimal password adalah 8 karakter` | `input tidak valid` |

- `rule` (`min`) dan `param` (`8`) di setiap field sama di semua bahasa, jadi program client tidak perlu membaca kalimatnya (lihat `middleware/errors.go`).
- Response error juga membawa header `Content-Language` berisi bahasa yang dipilih.

Test: `validation_test.go` (untuk `fieldName`), `TestValidationLanguage` di `server/router_test.go`, dan `TestErrorLanguage` di `middleware/errors_test.go`. Lihat [Pesan Error & Terjemahan](#gin-validation--terjemahan).

**Di slide:** dibuat di langkah 50, `fieldName` ditambah di langkah 51, tabel pesan kita sendiri dipasang di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package validation

import (
	"errors"
	"reflect"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

// Setup memasang kalimat error bahasa Inggris dan Indonesia ke validator Gin.
// Dipanggil sekali, sebelum router menerima request pertama.
func Setup() (*ut.UniversalTranslator, error) {
	// validator yang dipakai semua ShouldBind...
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return nil, errors.New("gin validator is not *validator.Validate")
	}

	// 0. nama field diambil dari tag json/form, bukan nama Go
	v.RegisterTagNameFunc(fieldName)

	// 1. dua bahasa; argumen pertama = bahasa cadangan (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")

	// 2. kalimat untuk semua aturan bawaan, per bahasa
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return nil, err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return nil, err
	}

	// 3. pesan error kita sendiri (lihat messages.go); bahasa Inggris tidak perlu tabel
	for en, id := range indonesian {
		if err := transID.Add(en, id, false); err != nil {
			return nil, err
		}
	}
	return uni, nil
}

// fieldName: nama yang dikenal client. Tag json dulu (body), lalu form (query string).
// Contoh: `json:"name"` -> "name", `form:"limit,default=10"` -> "limit".
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0] // buang ",default=10"
		if name == "-" {
			return "" // json:"-": pakai nama Go
		}
		if name != "" {
			return name
		}
	}
	return "" // tidak ada tag: pakai nama Go
}

// Translator memilih bahasa dari header Accept-Language, misalnya "id-ID,id;q=0.9,en;q=0.8".
// Semua bahasa di header dicoba berurutan; kalau tidak ada yang didukung, hasilnya bahasa Inggris.
func Translator(uni *ut.UniversalTranslator, header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // buang ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" -> "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
```
