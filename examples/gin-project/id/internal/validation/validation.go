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
