The validator's default error messages are technical and in English, for example `Key: 'User.Email' Error:Field validation for 'Email' failed on the 'email' tag`. A message like this is not suitable to show to users.

Luckily, the validator has built-in translation packages for more than 20 languages, including Indonesian (`id`) and English (`en`). With these packages, every error can be turned into a sentence ready to show, for example `email must be a valid email address`.

First install the two supporting libraries:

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

	// first argument = fallback, the rest = supported languages
	uni = ut.New(en.New(), en.New(), id.New())

	transID, _ := uni.GetTranslator("id")
	transEN, _ := uni.GetTranslator("en")

	id_translations.RegisterDefaultTranslations(validate, transID)
	en_translations.RegisterDefaultTranslations(validate, transEN)
}
```

### Where do `en` and `id` come from?

`en` and `id` are **package names** from the `import` lines above, not variables. In Go, a package name comes from the last part of the import path:

| Import line | Package name | Used as |
| --- | --- | --- |
| `import "github.com/go-playground/locales/en"` | `en` | `en.New()` |
| `import "github.com/go-playground/locales/id"` | `id` | `id.New()` |

`en.New()` and `id.New()` create the "language rules" for English and Indonesian. The results are passed into `ut.New(...)`.

There are two other packages whose last folder is **also** named `en` and `id`:

```text
github.com/go-playground/validator/v10/translations/en
github.com/go-playground/validator/v10/translations/id
```

If imported as is, their names would clash with `en` and `id` from `locales`. That is why they get **another name** (an alias) when imported:

| Import line | Used as | What it holds |
| --- | --- | --- |
| `"github.com/go-playground/locales/en"` | `en.New()` | English language rules (numbers, dates, plurals) |
| `"github.com/go-playground/locales/id"` | `id.New()` | Indonesian language rules |
| `ut "github.com/go-playground/universal-translator"` | `ut.New(...)` | the translator collection. Aliased as `ut` to keep it short |
| `en_translations "github.com/go-playground/validator/v10/translations/en"` | `en_translations.RegisterDefaultTranslations(...)` | the validator's error sentences in English |
| `id_translations "github.com/go-playground/validator/v10/translations/id"` | `id_translations.RegisterDefaultTranslations(...)` | the validator's error sentences in Indonesian |

So there are two kinds of package per language: `locales/...` holds the language rules, while `translations/...` holds the validator's error sentences. You need both.

`locales/en` and `locales/id` come from `go get github.com/go-playground/locales` above. `translations/en` and `translations/id` are already part of `github.com/go-playground/validator/v10`.

Several parts work together here:

| Part | What it does |
| --- | --- |
| `locales/id`, `locales/en` | The basic rules of each language: how to write numbers, plurals, dates |
| `ut.New(fallback, supported...)` | A collection of translators for several languages |
| `uni.GetTranslator("id")` | Gets the translator for one language. If the language is not registered, the second value (`found`) is `false` and the fallback translator is returned |
| `RegisterDefaultTranslations(v, trans)` | Registers translated sentences for all built-in tags |

### What fallback means

**Fallback** means the **backup language**: the language used when the requested one is not available. You can think of it as the "default language".

```go
uni = ut.New(en.New(), en.New(), id.New())
//           ^^^^^^^^  ^^^^^^^^^^^^^^^^^^
//           fallback  supported languages
```

A real example: the app only supports Indonesian and English, and a user from Japan has a browser asking for `ja`. Since `ja` is not available, the error message is sent in the fallback language (English), instead of being empty or failing.

Test results with the setup above:

| Requested language | Found? (`found`) | Translator used | Message for `required` |
| --- | --- | --- | --- |
| `"id"` | `true` | id | `Email wajib diisi` |
| `"en"` | `true` | en | `Email is a required field` |
| `"ja"` | `false` | en (fallback) | `Email is a required field` |
| `"fr-FR"` | `false` | en (fallback) | `Email is a required field` |
| `""` (empty header) | `false` | en (fallback) | `Email is a required field` |

So `GetTranslator` and `FindTranslator` **never return nil**. If the language is not available, they return the fallback, and the second value (`found`) is `false`.

### Why `en.New()` is written twice

The first argument only sets the backup language. For English to also be registered as a **supported** language, it has to be written again in the list after it. The difference shows when `en` is written only once:

| Setup | `GetTranslator("en")` |
| --- | --- |
| `ut.New(en.New(), en.New(), id.New())` | `found = true` |
| `ut.New(en.New(), id.New())` | `found = false` (you still get the English translator, but through the fallback path) |

When written twice, the fallback and the `"en"` translator are **the same object**. So the sentences registered with `en_translations.RegisterDefaultTranslations(validate, transEN)` are also used automatically when the fallback kicks in.

**Gotcha: the fallback language needs its sentences registered too.** Fallback only picks which translator to use. If the sentences for that language were never registered (`RegisterDefaultTranslations`), the message falls back to the technical one. For example, if the fallback is `id` but only `en_translations` was registered:

```anim
{
  "title": "Falling back to a language with no registered sentences",
  "layout": "flow",
  "nodes": [
    {"id": "get", "label": "`GetTranslator(\"ja\")`"},
    {"id": "fb", "label": "fallback `id`", "sub": "no sentences"},
    {"id": "msg", "label": "technical message"}
  ],
  "edges": [
    {"from": "get", "to": "fb"},
    {"from": "fb", "to": "msg"}
  ],
  "steps": [
    {"nodes": ["get"], "text": "The requested language, `\"ja\"`, is not registered."},
    {"nodes": ["fb"], "edges": ["get>fb"], "token": {"edge": "get>fb", "label": "ja"}, "text": "Fallback only picks the translator: here `id`, but only `en_translations` was registered."},
    {"nodes": ["msg"], "edges": ["fb>msg"], "text": "The `id` sentences were never registered, so the message falls back to the technical one: `Key: 'Login.Email' Error:Field validation for 'Email' failed on the 'required' tag`."}
  ]
}
```

## Using translations

```go
err := validate.Struct(req)

var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	trans, _ := uni.GetTranslator("id")

	// one by one
	for _, fe := range verrs {
		fmt.Println(fe.Translate(trans))
	}

	// or all at once: map[namespace]message
	msgs := verrs.Translate(trans)
	// map[RegisterRequest.email:email harus berupa alamat email yang valid ...]
}
```

There are two ways:

- **One by one:** `fe.Translate(trans)` for each error.
- **All at once:** `verrs.Translate(trans)` returns a map. The key is the full path of the field (for example `RegisterRequest.email`), and the value is the message.

Example output in Indonesian (field names already follow JSON through `RegisterTagNameFunc`):

| Tag | Message |
| --- | --- |
| `required` | `email wajib diisi` |
| `email` | `email harus berupa alamat email yang valid` |
| `min=8` (string) | `panjang minimal password adalah 8 karakter` |
| `min=17` (number) | `age harus 17 atau lebih besar` |
| `oneof=admin user` | `role harus berupa salah satu dari [admin user]` |
| `eqfield=Password` | `confirm_password harus sama dengan Password` |
| `unique` | `tags harus berisi nilai yang unik` |

The struct that produces the messages above:

```go
type RegisterRequest struct {
	Email           string   `json:"email" validate:"required,email"`              // empty → required, bad format → email
	Password        string   `json:"password" validate:"required,min=8"`           // min=8 on a string: number of characters
	Age             int      `json:"age" validate:"min=17"`                        // min=17 on a number: the value itself
	Role            string   `json:"role" validate:"oneof=admin user"`             // only admin or user is allowed
	ConfirmPassword string   `json:"confirm_password" validate:"eqfield=Password"` // must equal Password (the Go name)
	Tags            []string `json:"tags" validate:"unique"`                       // the slice items must not repeat
}
```

**Gotcha with `eqfield`:** the parameter stays the Go name (`Password`), so the sentence mixes names: `confirm_password` (JSON name) but `Password` (Go name). If that bothers you, override the translation with your own sentence (how to do it is below).

## Choosing the language per request

The browser sends an `Accept-Language` header with the user's preferred languages, for example `id-ID,id;q=0.9,en;q=0.8` (ordered from most wanted). From that you can pick the matching translator:

```go
func translatorFrom(c *fiber.Ctx) ut.Translator {
	lang := c.Get("Accept-Language") // "id-ID,id;q=0.9,en;q=0.8"
	trans, _ := uni.FindTranslator(strings.Split(strings.Split(lang, ",")[0], "-")[0])
	return trans
}
```

How it works with the example header above:

```anim
{
  "title": "translatorFrom working through the header id-ID,id;q=0.9,en;q=0.8",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "h", "label": "header", "sub": "`id-ID,id;q=0.9,en;q=0.8`"},
    {"id": "comma", "label": "before the first comma", "sub": "`\"id-ID\"`"},
    {"id": "dash", "label": "before the dash", "sub": "`\"id\"`"},
    {"id": "find", "label": "`FindTranslator(\"id\")`"}
  ],
  "edges": [
    {"from": "h", "to": "comma"},
    {"from": "comma", "to": "dash"},
    {"from": "dash", "to": "find"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "The browser sends `id-ID,id;q=0.9,en;q=0.8`, ordered from the most wanted."},
    {"nodes": ["comma"], "edges": ["h>comma"], "text": "Take the part before the first comma: `\"id-ID\"`."},
    {"nodes": ["dash"], "edges": ["comma>dash"], "text": "Take the part before the dash: `\"id\"`."},
    {"nodes": ["find"], "edges": ["dash>find"], "token": {"edge": "dash>find", "label": "id"}, "text": "`FindTranslator(\"id\")` returns the first translator that matches; if nothing matches, it returns the fallback."},
    {"nodes": ["comma"], "text": "Only the first language is tried: with `fr-FR,id;q=0.8`, `fr` is not supported, so it falls straight back to English."}
  ]
}
```

`FindTranslator(locales...)` returns the first translator that matches. If none matches, the fallback is returned.

### Using it in a handler

In a Fiber handler, the header is read with `c.Get`. An example of using it:

```go
type LoginRequest struct {
	Email string `json:"email" validate:"required,email"`
}

func login(c *fiber.Ctx) error {
	var req LoginRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "invalid body"})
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

`c.BodyParser` only reads the body. Validation still uses our own `validate`, then the error messages are translated with the translator from `translatorFrom(c)`.

Test results with the body `{"email":""}`:

| `Accept-Language` header | Status | Response |
| --- | --- | --- |
| `id-ID,id;q=0.9,en;q=0.8` | 422 | `{"errors":{"LoginRequest.Email":"Email wajib diisi"}}` |
| `en` | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |
| not sent (fallback) | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |
| `fr-FR,id;q=0.8` | 422 | `{"errors":{"LoginRequest.Email":"Email is a required field"}}` |

- The name `Email` and the key `LoginRequest.Email` appear as they are because the setup above does not use `RegisterTagNameFunc` yet.
- The last row shows the limit of `translatorFrom`: only the **first** language in the header is tried. `fr` is not supported, so it falls back to English right away, even though `id` comes second. The Full Template chapter has a version that tries every language in the header.

## Adding or overriding translations

Tags you write yourself (custom validation) don't have a translated sentence yet. Until you register one, `fe.Translate()` just returns `fe.Error()`, the technical English message.

Registering a translation takes two functions:

1. The first function registers the sentence **template**. `{0}`, `{1}`, and so on are **placeholders**, empty slots that get filled in later.
2. The second function **fills the placeholders** with data from the error (the field name, the parameter, etc.).

```go
validate.RegisterTranslation("username", transID,
	// 1. register the template; {0}, {1} = placeholders
	func(ut ut.Translator) error {
		return ut.Add("username", "{0} hanya boleh huruf kecil, angka, dan _", true)
	},
	// 2. fill the placeholders from the FieldError
	func(ut ut.Translator, fe validator.FieldError) string {
		msg, _ := ut.T("username", fe.Field())
		return msg
	},
)
```

Here `{0}` is filled with `fe.Field()`. The result is for example `username hanya boleh huruf kecil, angka, dan _`.

An example with a parameter, where `{1}` is filled with `fe.Param()`:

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

For a field named `code` with the tag `digits=6`, the result is `code harus berisi tepat 6 digit angka`.

Things to remember:

- **The `true` argument in `ut.Add`** means it may override an existing translation. Use it to replace a built-in sentence, for example changing `required` to `"{0} tidak boleh kosong"`.
- **Register your own translations after `RegisterDefaultTranslations`.** If the order is reversed, the built-in translations (which are not allowed to override) clash with your sentences and return an error.
- **Alias tags need their own translation.** The translation is looked up by the alias name first (`fe.Tag()`), then by the original tag (`fe.ActualTag()`). But the built-in sentence for the original tag **cannot always** be used. Test results for an alias without its own translation:

  | Original tag that failed | Message |
  | --- | --- |
  | `min`, `max`, `len`, `gte` | normal, for example `panjang minimal password adalah 8 karakter` |
  | `required`, `email`, `url`, `numeric`, `oneof` | technical message `Key: '...' Error:Field validation for '...' failed on the '<alias>' tag` |

  The reason: the built-in sentences for `required` and similar tags are fetched using `fe.Tag()`, which holds the alias name, not `required`. So **always register a translation for every alias**, for example `"{0} wajib diisi, 8-72 karakter"` for the `password` alias.

## Without a translation package

If your application uses only one language and has few kinds of messages, a `switch fe.Tag()` as in the Error Handling chapter is enough. It also needs no extra library.

**In short:** one language and few messages, use a `switch`. Many languages, or you want full messages for every built-in tag, use the translation package.
