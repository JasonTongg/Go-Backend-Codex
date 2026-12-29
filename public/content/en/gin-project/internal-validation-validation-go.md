**What it is for:** turns validation errors into sentences, in English or Indonesian depending on the `Accept-Language` header.

| Function | Job |
|---|---|
| `Setup` | called once (by Wire): takes Gin's validator, registers `fieldName`, creates the `en` and `id` translators, then installs the validator's built-in sentences for both languages |
| `fieldName` | the field name from the `json` tag, then `form`: `Price` becomes `price`, `Limit` (`form:"limit,default=10"`) becomes `limit` |
| `Translator` | picks the language from `Accept-Language`, for example `id-ID,id;q=0.9,en;q=0.8` becomes `id`. An unsupported language falls back to `en` |

Real results for the password `"123"` (from [docs/curl.md](#gin-project--docs-curl-md)):

| `Accept-Language` | `fields.password` |
|---|---|
| (not sent) | `password must be at least 8 characters in length` |
| `id` | `panjang minimal password adalah 8 karakter` |

Tests: `validation_test.go` (for `fieldName`) and `TestValidationLanguage` in `server/router_test.go`. See [Error Messages & Translation](#gin-validation--terjemahan).

**In the slides:** created in step 32, `fieldName` added in step 33 ([Online Shop API: From Zero](#dari-nol--slides)).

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
```
