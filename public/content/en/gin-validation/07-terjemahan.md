The default error messages of Gin's validator are technical and in English, for example `Key: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag`. A message like this is not suitable to show to users.

The validator inside Gin (go-playground/validator v10) has translation packages for more than 20 languages, including Indonesian (`id`) and English (`en`). With these packages every error can be turned into a sentence ready to show, for example `email must be a valid email address`, and the language can be chosen per request.

Versions used in this chapter: Gin v1.12.0, validator v10.30.1, universal-translator v0.18.1, locales v0.14.1. The last three are already installed by `go get github.com/gin-gonic/gin@v1.12.0` (as indirect dependencies). After writing the `import` block below, run:

```bash
go mod tidy
```

This chapter builds on code from the two previous chapters: `SetupValidator`, `fieldPath`, `FieldErrors` and `BindError` from the [Error Handling](#gin-validation--error-handling) chapter, and the `username` and `digits` rules plus the `password` alias from the [Custom Rules](#gin-validation--custom) chapter. Only the translator is added here.

The response shapes are the same as in the other chapters: **422** `{"errors": {...}}` for validation failures and **400** `{"message": "..."}` for a broken body.

## Structs used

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
	Username string `json:"username" binding:"required,username"` // custom rule
	Pin      string `json:"pin" binding:"required,digits=6"`       // custom rule + parameter
	Password string `json:"password" binding:"password"`           // alias
}
```

`username`, `digits` and `password` are not built-in rules. All three are registered by `SetupValidator` in the [Custom Rules](#gin-validation--custom) chapter. This chapter adds their translated sentences in the **Messages for custom rules** section.

## Attach translators to Gin's validator

**What it is for:** an API used by mobile or web apps for users in Indonesia and abroad. Sign-up, checkout or edit-profile forms can show the server's message right under the wrong input, in the user's language.

Gin keeps its validator in the `binding.Validator` variable. The `*validator.Validate` inside it is reached through `binding.Validator.Engine()`. That is the object the translations are registered on, because the errors from `ShouldBindJSON` are created by that same object. `SetupValidator` from the previous chapters registers on this object too, so translation is simply added as a second function, `SetupTranslator`:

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

// uni holds the translators of every supported language.
var uni *ut.UniversalTranslator

// SetupTranslator is called once in main, AFTER SetupValidator
// (Error Handling and Custom Rules chapters), before the router is built.
func SetupTranslator() error {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return errors.New("Gin validator is not a *validator.Validate")
	}

	// 1. two languages; the first argument = fallback
	uni = ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")

	// 2. sentences for every built-in rule
	if err := en_translations.RegisterDefaultTranslations(v, transEN); err != nil {
		return err
	}
	if err := id_translations.RegisterDefaultTranslations(v, transID); err != nil {
		return err
	}

	// 3. sentences for the custom rules and aliases from the Custom Rules chapter
	for tag, msg := range translatedMessages {
		if err := addMessage(v, tag, msg); err != nil {
			return err
		}
	}
	return nil
}
```

`translatedMessages` and `addMessage` are in the **Messages for custom rules** section below. If you have no custom rules yet, step 3 can be removed.

Then in `main`:

```go
func main() {
	SetupValidator() // JSON names + custom rules (Error Handling, Custom Rules chapters)
	if err := SetupTranslator(); err != nil {
		log.Fatal(err)
	}
	log.Fatal(newRouter().Run(":8080"))
}
```

`SetupValidator` returns no error, while `SetupTranslator` does. The reason: `RegisterDefaultTranslations` and `RegisterTranslation` can fail (see the order trap at the end of the chapter), and such a failure must stop the program before the server accepts requests.

Things to know:

- **`SetupValidator` first.** The `RegisterTagNameFunc` inside it makes `{0}` in the sentence the JSON name (`email`), not the Go name (`Email`).
- **Call it before the first request.** The validator caches each struct. A `RegisterTagNameFunc` called after a struct has been validated once does not apply to that struct (tested: the field name stays `Email`). The validator's documentation also says none of the `Register...` functions are safe to call while validation is running.
- **If Gin's validator has been replaced** with your own (the [Replacing Gin's Validator](#gin-validation--validator-sendiri) chapter), `Engine()` returns your validator, so `SetupTranslator` registers the translations there automatically.

### Where do `en` and `id` come from?

`en` and `id` are **package names** from the `import` lines, not variables. In Go, a package name comes from the last part of its import path.

Two other packages also have a last folder named `en` and `id` (inside the validator). To avoid a clash, they get another name (an alias) when imported:

| Import line | Used as | Contents |
| --- | --- | --- |
| `"github.com/go-playground/locales/en"` | `en.New()` | English language rules (numbers, dates, plurals) |
| `"github.com/go-playground/locales/id"` | `id.New()` | Indonesian language rules |
| `ut "github.com/go-playground/universal-translator"` | `ut.New(...)` | the translator collection, aliased `ut` to keep it short |
| `en_translations ".../validator/v10/translations/en"` | `en_translations.RegisterDefaultTranslations(...)` | the validator's error sentences in English |
| `id_translations ".../validator/v10/translations/id"` | `id_translations.RegisterDefaultTranslations(...)` | the validator's error sentences in Indonesian |

So each language has two packages: `locales/...` holds the language rules, `translations/...` holds the error sentences. Both are needed.

The parts that work together:

| Part | What it does |
| --- | --- |
| `ut.New(fallback, supported...)` | A collection of translators for several languages |
| `uni.GetTranslator("id")` | Gets the translator for one language. If the language is not registered, the second value (`found`) is `false` and the fallback translator is returned |
| `uni.FindTranslator("fr", "id")` | Tries several languages in order and returns the first match |
| `RegisterDefaultTranslations(v, trans)` | Registers sentences for every built-in rule on validator `v` |

### What a fallback is

A **fallback** is a **backup language**: the language used when the requested one does not exist.

```go
uni = ut.New(en.New(), en.New(), id.New())
//           ^^^^^^^^  ^^^^^^^^^^^^^^^^^^
//           fallback  supported languages
```

Test results with the setup above:

| Requested language | `found` | Translator used |
| --- | --- | --- |
| `"id"` | `true` | id |
| `"en"` | `true` | en |
| `"ja"` | `false` | en (fallback) |
| `"fr-FR"` | `false` | en (fallback) |
| `"id-ID"` | `false` | en (fallback) |
| `""` | `false` | en (fallback) |

- `GetTranslator` and `FindTranslator` **never return nil**. If the language does not exist, the fallback is returned.
- `"id-ID"` does not match `"id"`. That is why the helper in the Accept-Language section below also tries the part before the dash.

### Why `en.New()` is written twice

The first argument only picks the backup language. For English to also be registered as a **supported** language, it has to be written again:

| Setup | `GetTranslator("en")` |
| --- | --- |
| `ut.New(en.New(), en.New(), id.New())` | `found = true` |
| `ut.New(en.New(), id.New())` | `found = false` (still gets the English translator, but through the fallback path) |

**Trap: the fallback language needs its sentences registered too.** The fallback only picks a translator. If the fallback is `id` but only `en_translations` is registered, a request for `"ja"` falls to `id`, which has no sentences, and the message turns technical again:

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
    {"nodes": ["fb"], "edges": ["get>fb"], "token": {"edge": "get>fb", "label": "ja"}, "text": "The fallback picks the `id` translator, but only `en_translations` was registered."},
    {"nodes": ["msg"], "edges": ["fb>msg"], "text": "`id` has no sentences, so the message turns technical again: `Key: 'X.A' Error:Field validation for 'A' failed on the 'required' tag`."}
  ]
}
```

## Translating errors in a handler

**What it is for:** every endpoint that answers 422. The client just shows the contents of `errors` as they are, without building sentences itself.

The [Error Handling](#gin-validation--error-handling) chapter builds the `FieldErrors(err)` helper, which turns a validation error into a `field name → message` map. The version below is the same, but the message comes from a translator:

```go
// TranslateErrors is the same as FieldErrors (Error Handling chapter),
// but the messages come from translator trans.
func TranslateErrors(err error, trans ut.Translator) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		// fieldPath from the Error Handling chapter: items[0].qty
		out[fieldPath(fe)] = fe.Translate(trans)
	}
	return out
}
```

- The key is built by `fieldPath` from the Error Handling chapter, so it is exactly the same as the `FieldErrors` key. Only the sentence differs.
- `fe.Translate(trans)` takes the sentence for the failed tag in the language of `trans` and fills in the field name and parameter.
- The result is `nil` when `err` is not a validation error (for example broken JSON). That is the signal to answer 400.

A first handler, always in Indonesian:

```go
func registerID(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "invalid JSON body"})
			return
		}
		trans, _ := uni.GetTranslator("id")
		c.JSON(http.StatusUnprocessableEntity, gin.H{
			"errors": TranslateErrors(err, trans),
		})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "registered"})
}
```

**Data:**

| Body | Note |
| --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` | every field wrong |
| `{}` | every field empty |
| `{"name":` | truncated JSON |

**Result:**

| Body | Status | Response |
| --- | --- | --- |
| every field wrong | 422 | `{"errors":{"age":"age harus 17 atau lebih besar","email":"email harus berupa alamat email yang valid","name":"panjang minimal name adalah 3 karakter","password":"panjang minimal password adalah 8 karakter"}}` |
| `{}` | 422 | `{"errors":{"age":"age wajib diisi","email":"email wajib diisi","name":"name wajib diisi","password":"password wajib diisi"}}` |
| `{"name":` | 400 | `{"message":"invalid JSON body"}` |

## Message per rule

**What it is for:** knowing which sentence the user will see for each rule, so you can decide which ones are fine and which ones need your own sentence.

The struct for this test (only to see the messages):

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

**Data** (sent through `ShouldBindJSON`):

| Field | Value |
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

**Result** (plus messages from the `RegisterRequest` and `CreateOrderRequest` examples):

| Tag | `id` message | `en` message |
| --- | --- | --- |
| `required` | `product_id wajib diisi` | `product_id is a required field` |
| `email` | `email harus berupa alamat email yang valid` | `email must be a valid email address` |
| `min=3` (string) | `panjang minimal name adalah 3 karakter` | `name must be at least 3 characters in length` |
| `max=10` (string) | `panjang maksimal nickname adalah 10 karakter` | `nickname must be a maximum of 10 characters in length` |
| `len=5` (string) | `panjang code harus 5 karakter` | `code must be 5 characters in length` |
| `gte=17` (number) | `age harus 17 atau lebih besar` | `age must be 17 or greater` |
| `gte=1` (number) | `qty harus 1 atau lebih besar` | `qty must be 1 or greater` |
| `lte=100` (number) | `qty harus 100 atau kurang` | `qty must be 100 or less` |
| `min=1` (slice) | `items harus berisi minimal 1 item` | `items must contain at least 1 item` |
| `oneof=admin user` | `role harus berupa salah satu dari [admin user]` | `role must be one of [admin user]` |
| `url` | `website harus berupa URL yang valid` | `website must be a valid URL` |
| `e164` | `phone harus berupa nomor telepon format E.164 yang valid` | `phone must be a valid E.164 formatted phone number` |
| `numeric` | `zip_code harus berupa nilai numerik yang valid` | `zip_code must be a valid numeric value` |
| `eqfield=Password` | `confirm_password harus sama dengan Password` | `confirm_password must be equal to Password` |
| `unique` | `tags harus berisi nilai yang unik` | `tags must contain unique values` |
| `datetime=2006-01-02` | `birth_date tidak sesuai dengan format 2006-01-02` | `birth_date does not match the 2006-01-02 format` |

Things to notice in the table:

- **`min`, `max`, `len` have a different sentence per type.** For a string they mean the number of characters, for a slice the number of items, for a number the value.
- **`eqfield` mixes names.** Its parameter stays the Go name (`Password`), so the sentence reads `confirm_password ... Password`. If that bothers you, override the sentence (see the section below).
- **`datetime` shows the Go layout** (`2006-01-02`), which confuses users. This sentence is also a candidate for overriding, for example `{0} must use the YYYY-MM-DD format`.

### Fields inside a slice

**Data:**

| Body | Contents |
| --- | --- |
| `{"items":[{"product_id":"P-1","qty":0},{"qty":500}]}` | item 0 has qty 0, item 1 has no product_id and qty 500 |

**Result (`Accept-Language: id`):**

| Key | Message |
| --- | --- |
| `items[0].qty` | `qty harus 1 atau lebih besar` |
| `items[1].product_id` | `product_id wajib diisi` |
| `items[1].qty` | `qty harus 100 atau kurang` |

The key is the full path (`items[0].qty`), but `{0}` in the sentence is only the last field name (`qty`). The client uses the key to put the message on the right row.

`qty` has no `required`, so `qty: 0` is caught by `gte=1` with the sentence `qty harus 1 atau lebih besar`. If `qty` had `required`, `0` would be reported as `qty wajib diisi`, because `required` treats `0` as "not filled in" (see the [Optional, Pointers & PATCH](#gin-validation--opsional-patch) chapter).

## Choosing the language from Accept-Language

**What it is for:** one API for apps with a language setting. The app or browser sends the user's language in a header, and the server answers in that language without separate endpoints.

Browsers send an `Accept-Language` header, for example `id-ID,id;q=0.9,en;q=0.8`. The order goes from most to least wanted. This helper tries **every** language in the header, in order:

```go
// translatorFor picks a translator from the Accept-Language header,
// for example "id-ID,id;q=0.9,en;q=0.8". Every language is tried in order.
// If nothing matches, the result is the fallback (en).
func translatorFor(header string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(header, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // drop ";q=0.9"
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

How it works with the header `fr-FR,id;q=0.8`:

```anim
{
  "title": "translatorFor working through the header fr-FR,id;q=0.8",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "h", "label": "header", "sub": "`fr-FR,id;q=0.8`"},
    {"id": "split", "label": "split on commas", "sub": "`\"fr-FR\", \"id;q=0.8\"`"},
    {"id": "q", "label": "drop \";q=...\"", "sub": "`\"fr-FR\", \"id\"`"},
    {"id": "base", "label": "add the part before \"-\"", "sub": "`\"fr-FR\", \"fr\", \"id\", \"id\"`"},
    {"id": "find", "label": "`FindTranslator(...)`", "sub": "`\"id\"`"}
  ],
  "edges": [
    {"from": "h", "to": "split"},
    {"from": "split", "to": "q"},
    {"from": "q", "to": "base"},
    {"from": "base", "to": "find"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "The `Accept-Language` header holds `fr-FR,id;q=0.8`, ordered from the most wanted."},
    {"nodes": ["split"], "edges": ["h>split"], "text": "The header is split on commas: `\"fr-FR\"` and `\"id;q=0.8\"`."},
    {"nodes": ["q"], "edges": ["split>q"], "text": "The `;q=...` part is dropped: `\"fr-FR\"` and `\"id\"`; the `q` value is not used for ordering."},
    {"nodes": ["base"], "edges": ["q>base"], "text": "Each language is also tried without its country code, so the list is `\"fr-FR\"`, `\"fr\"`, `\"id\"`, `\"id\"`."},
    {"nodes": ["find"], "edges": ["base>find"], "token": {"edge": "base>find", "label": "4 languages"}, "text": "`FindTranslator` tries them in order and returns `\"id\"`, the first registered one."},
    {"nodes": ["find"], "text": "Since `fr` is not supported, the helper moves on to the next language, so the message is in Indonesian."}
  ]
}
```

The `q` values are not used for sorting. Browsers already send languages from most to least wanted, so the order in the header is enough.

### Middleware: choose once per request

So that each handler does not read the header itself, pick the translator in a middleware and store it in the Gin context:

```go
// Lang puts the right translator for this request in the Gin context.
func Lang() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Set("trans", translatorFor(c.GetHeader("Accept-Language")))
		c.Next()
	}
}

// BindErrorLang is like BindError (Error Handling chapter),
// but validation errors are answered with translated messages.
func BindErrorLang(c *gin.Context, err error) {
	trans := c.MustGet("trans").(ut.Translator)
	if errs := TranslateErrors(err, trans); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
		return
	}
	BindError(c, err) // broken body: 400/413/500 as usual
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindErrorLang(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "registered"})
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.Use(Lang()) // before every route
	router.POST("/register", register)
	router.POST("/orders", createOrder)
	router.PUT("/profile", updateProfile)
	return router
}
```

Errors that are not validation errors (broken JSON, body too large, wrong type) are passed on to `BindError`, so their status and message are the same as in the Error Handling chapter.

`createOrder` and `updateProfile` have the same shape as `register`, only with the `CreateOrderRequest` and `ProfileRequest` structs.

`c.MustGet` panics if the `"trans"` key is missing. That only happens when the `Lang()` middleware was not attached, so a panic here actually helps you find that mistake during development.

```anim
{
  "title": "Lang() picks the translator once per request, BindErrorLang uses it",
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
    {"nodes": ["req"], "edges": ["req>lang"], "token": {"edge": "req>lang", "label": "request"}, "text": "A request comes in with an `Accept-Language` header, for example `fr-FR,id;q=0.8`."},
    {"nodes": ["lang"], "text": "The `Lang()` middleware calls `translatorFor`, then stores the translator in the Gin context under the key `\"trans\"`."},
    {"nodes": ["h"], "edges": ["lang>h"], "token": {"edge": "lang>h", "label": "trans"}, "text": "`c.Next()` passes the request on to the `register` handler, which calls `ShouldBindJSON`."},
    {"nodes": ["be"], "edges": ["h>be"], "token": {"edge": "h>be", "label": "err"}, "text": "If it fails, the handler calls `BindErrorLang`, which gets the translator with `c.MustGet(\"trans\")`."},
    {"nodes": ["be"], "text": "Validation errors are translated with `TranslateErrors`; other errors (broken JSON, a body that is too big, a wrong type) go on to `BindError`."},
    {"nodes": ["c"], "edges": ["be>c"], "token": {"edge": "be>c", "label": "422"}, "text": "The client gets `422` with messages in the chosen language, for example `email harus berupa alamat email yang valid`."},
    {"nodes": ["lang"], "text": "If `Lang()` was not attached, `c.MustGet` panics, so that mistake shows up during development."}
  ]
}
```

**Data:** the body `{"name":"Jo","email":"jo@","age":15,"password":"abc"}` sent with different headers.

**Result:**

| `Accept-Language` header | Language | Message for `email` |
| --- | --- | --- |
| `id-ID,id;q=0.9,en;q=0.8` | id | `email harus berupa alamat email yang valid` |
| `id` | id | `email harus berupa alamat email yang valid` |
| `ID` | id | `email harus berupa alamat email yang valid` |
| `en-US,en;q=0.9` | en | `email must be a valid email address` |
| `fr-FR,id;q=0.8` | id | `email harus berupa alamat email yang valid` |
| `ja` | en (fallback) | `email must be a valid email address` |
| empty / not sent | en (fallback) | `email must be a valid email address` |

Every row above has status 422. The full body for `en-US,en;q=0.9`:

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

- `ID` (upper case) still matches, because `FindTranslator` ignores letter case.
- `fr-FR,id;q=0.8` becomes Indonesian because `fr` is not supported and the helper moves on to the next language. A helper that only reads the first language would fall straight to the fallback.

## Messages for custom rules

**What it is for:** business-specific rules such as username, PIN, zip code or voucher code. Without translated sentences, these rules still show technical messages even when the built-in rules are tidy.

Rules registered with `RegisterValidation` or `RegisterAlias` have no translated sentence yet. The messages in `customMessages` (Error Handling and Custom Rules chapters) are only used by `FieldErrors`, not by `fe.Translate`. Test result for `ProfileRequest` after `SetupValidator` and `RegisterDefaultTranslations`, **without** step 3:

**Data:**

| Field | Value | Rule |
| --- | --- | --- |
| `username` | `"Budi!"` | `username` (lower-case letters, digits, `_`, 3-20 characters) |
| `pin` | `"12a"` | `digits=6` |
| `password` | `""` | alias `password` = `required,min=8,max=72` |

**Result (`Accept-Language: id`), 422:**

| Key | Message |
| --- | --- |
| `username` | `Key: 'ProfileRequest.username' Error:Field validation for 'username' failed on the 'username' tag` |
| `pin` | `Key: 'ProfileRequest.pin' Error:Field validation for 'pin' failed on the 'digits' tag` |
| `password` | `Key: 'ProfileRequest.password' Error:Field validation for 'password' failed on the 'password' tag` |

Sentences are registered with `RegisterTranslation`, which needs two functions:

1. The first stores the sentence **template**. `{0}`, `{1}` are **placeholders**, empty spots that get filled later.
2. The second **fills the placeholders** with data from the error: `{0}` the field name, `{1}` the tag parameter (for example `6` from `digits=6`). They play the same role as `{field}` and `{param}` in `customMessages`.

This helper registers one sentence for every language at once:

```go
// Msg holds the sentence per language. {0} = field name, {1} = tag parameter.
type Msg struct {
	EN string
	ID string
}

// addMessage registers the sentence for one tag in every language.
// Call it AFTER RegisterDefaultTranslations.
func addMessage(v *validator.Validate, tag string, msg Msg) error {
	for lang, text := range map[string]string{"en": msg.EN, "id": msg.ID} {
		trans, _ := uni.GetTranslator(lang)
		err := v.RegisterTranslation(tag, trans,
			// 1. store the sentence template; true = may override
			func(t ut.Translator) error {
				return t.Add(tag, text, true)
			},
			// 2. fill {0} and {1} from the error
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

The sentences are collected in one map, which step 3 of `SetupTranslator` reads:

```go
// translatedMessages: sentences per language for custom rules and aliases.
// {0} = field name, {1} = tag parameter.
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

Every new rule in `SetupValidator` should get two messages right away: one in `customMessages` (for `FieldErrors`) and one in `translatedMessages` (for `TranslateErrors`). Once the app uses `TranslateErrors` everywhere, `customMessages` can be left empty.

**Result** with the same data, 422:

| Key | `Accept-Language: id` | `Accept-Language: en` |
| --- | --- | --- |
| `username` | `username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)` | `username may only contain lowercase letters, numbers and _ (3-20 characters)` |
| `pin` | `pin harus tepat 6 digit angka` | `pin must be exactly 6 digits` |
| `password` | `password wajib diisi, 8-72 karakter` | `password is required, 8-72 characters` |

The body `{"username":"budi_01","pin":"123456","password":"rahasia123"}` passes with 200 `{"message":"profile saved"}`.

### Aliases always need their own sentence

When an alias fails, the translation is looked up by the alias name (`password`). For some rules the built-in sentence of the original rule is still used, for others it is not. Test result for alias `password` = `required,min=8,max=72` **without** its own sentence:

| `password` | Original rule that failed | Message |
| --- | --- | --- |
| `"abc"` | `min` | `panjang minimal password adalah 8 karakter` (normal) |
| `""` | `required` | `Key: 'ProfileRequest.password' Error:Field validation for 'password' failed on the 'password' tag` |

For the second case the validator also prints the log line `warning: error translating FieldError: ...`. So **register a sentence for every alias**. With the `"password"` entry in `translatedMessages`, both cases show `password wajib diisi, 8-72 karakter`.

### Overriding built-in sentences

The `true` argument in `t.Add(tag, text, true)` means an existing sentence may be overridden. So `addMessage` can also replace built-in sentences:

```go
// add to translatedMessages
"required": {
	EN: "{0} must not be empty",
	ID: "{0} tidak boleh kosong",
},
```

The body `{}` to `/register` after that:

| Header | Response (422) |
| --- | --- |
| `id` | `{"errors":{"age":"age tidak boleh kosong","email":"email tidak boleh kosong","name":"name tidak boleh kosong","password":"password tidak boleh kosong"}}` |
| `en` | `{"errors":{"age":"age must not be empty","email":"email must not be empty","name":"name must not be empty","password":"password must not be empty"}}` |

**Order trap.** Your own sentences must be registered **after** `RegisterDefaultTranslations`. The other way around, the built-in sentence (which may not override) clashes with yours:

```text
error: conflicting key 'required' rule 'Unknown' with text '{0} wajib diisi' for locale 'id', value being ignored
```

Worse, `RegisterDefaultTranslations` **stops** at the clashing tag. Tags that come after it in its list (for example `unique`) are never registered, so their messages turn technical again: `Key: 'X.T' Error:Field validation for 'T' failed on the 'unique' tag`. That is why `SetupTranslator` registers the built-in sentences first (step 2), then `translatedMessages` (step 3), and checks the error of every step.

## Without the translation packages

**What it is for:** an internal API or a small app that uses only one language.

If you only need one language and only a few rules, `FieldErrors` from the [Error Handling](#gin-validation--error-handling) chapter, which builds sentences with `switch fe.Tag()` and `customMessages`, is enough and needs no extra library.

| Need | Use |
| --- | --- |
| One language, few rules | `FieldErrors` with `switch` and `customMessages` |
| Two or more languages | translation packages + `TranslateErrors` |
| Full sentences for every built-in rule without writing them yourself | translation packages, even for one language |

**In short:** call `SetupValidator()` then `SetupTranslator()` in `main`. `SetupTranslator` gets Gin's validator through `binding.Validator.Engine()`, registers `RegisterDefaultTranslations` for `en` and `id`, then the sentences for custom rules and aliases from `translatedMessages`. Pick the translator per request from `Accept-Language` in a middleware, then answer 422 with `TranslateErrors` through `BindErrorLang`.
