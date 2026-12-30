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

// Setup registers English and Indonesian error sentences with Gin's validator.
// Called once, before the router receives its first request.
func Setup() (*ut.UniversalTranslator, error) {
	// the validator every ShouldBind... uses
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return nil, errors.New("gin validator is not *validator.Validate")
	}

	// 0. field names come from the json/form tag, not the Go name
	v.RegisterTagNameFunc(fieldName)

	// 1. two languages; the first argument = the backup language (fallback)
	uni := ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")

	// 2. sentences for every built-in rule, per language
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return nil, err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return nil, err
	}

	// 3. our own error messages (see messages.go); English needs no table
	for en, id := range indonesian {
		if err := transID.Add(en, id, false); err != nil {
			return nil, err
		}
	}
	return uni, nil
}

// fieldName: the name the client knows. The json tag first (body), then form (query string).
// Example: `json:"name"` -> "name", `form:"limit,default=10"` -> "limit".
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0] // drop ",default=10"
		if name == "-" {
			return "" // json:"-": use the Go name
		}
		if name != "" {
			return name
		}
	}
	return "" // no tag: use the Go name
}

// Translator picks the language from the Accept-Language header, for example "id-ID,id;q=0.9,en;q=0.8".
// Every language in the header is tried in order; if none is supported, the result is English.
func Translator(uni *ut.UniversalTranslator, header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // drop ";q=0.9"
		if lang == "" {
			continue
		}
		base := strings.SplitN(lang, "-", 2)[0] // "id-ID" -> "id"
		langs = append(langs, lang, base)
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}
