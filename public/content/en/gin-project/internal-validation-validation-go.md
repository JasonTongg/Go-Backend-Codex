**What it is for:** sets up Gin's validator once at start: field names from the `json`/`form` tags, error sentences for every validation rule in English and Indonesian, plus the translations of our own error messages from `messages.go`. `Translator` picks the language from the `Accept-Language` header.

| Function | Job |
|---|---|
| `Setup` | called once (by Wire): take Gin's validator, register `fieldName`, make the `en` and `id` translators, install the validator's built-in sentences for both languages, then put the `indonesian` table from `messages.go` into the `id` translator |
| `fieldName` | the field name from the `json` tag, then `form`: `Price` becomes `price`, `AfterID` (`form:"after_id"`) becomes `after_id` |
| `Translator` | pick the language from `Accept-Language`, for example `id-ID,id;q=0.9,en;q=0.8` becomes `id`. An unsupported language falls back to `en` |

Real result for a register with `{"email":"budi","password":"123"}`:

| `Accept-Language` | `message` for the `password` field | main `message` |
|---|---|---|
| (not sent) | `password must be at least 8 characters in length` | `input is not valid` |
| `id` | `panjang minimal password adalah 8 karakter` | `input tidak valid` |

- The `rule` (`min`) and `param` (`8`) of each field are the same in every language, so a client program doesn't need to read the sentence (see `middleware/errors.go`).
- Error responses also carry a `Content-Language` header with the chosen language.

Tests: `validation_test.go` (for `fieldName`), `TestValidationLanguage` in `server/router_test.go`, and `TestErrorLanguage` in `middleware/errors_test.go`. See [Error Messages & Translation](#gin-validation--terjemahan).

**In the slides:** created in step 50, `fieldName` added in step 51, our own message table installed in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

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
```
