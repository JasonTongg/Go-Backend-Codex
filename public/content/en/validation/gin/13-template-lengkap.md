This chapter is a **ready-to-use template** for validating API input. It is a small project you can run right away:

- a `validation` package that sets up the validator: field names follow the `json` tag, error messages in **two languages** (English and Indonesian, with English as the fallback), plus custom rules and aliases;
- a `BindJSON` helper that reads the JSON body, validates it, and replies with errors in the language asked for in the `Accept-Language` header;
- examples of the most common requests: new data (create), a struct inside a struct (nested), a list of items (slice), and a partial update (PATCH).

If one language and the built-in tags are enough for you, use the shorter Simple Template chapter.

All code in this chapter was run with Gin v1.12.0 and validator v10.30.1 (the validator version that comes with Gin v1.12.0). The responses shown are real `curl` output (the JSON is only reformatted to make it easier to read).

## Folder structure

```text
toko-api/
├── validation/
│   ├── validation.go   ← validator + language setup (written only once)
│   └── gin.go          ← SetupGin and the BindJSON helper
├── go.mod
└── main.go             ← request structs + handlers
```

## Setup

```bash
go get github.com/gin-gonic/gin github.com/go-playground/validator/v10 github.com/go-playground/locales github.com/go-playground/universal-translator
```

- `gin`: the HTTP framework.
- `validator`: the validation library. Gin itself uses validator v10 too.
- `locales` and `universal-translator`: used for error messages in English and Indonesian (see the Error Messages & Translation chapter).

## `validation/validation.go`

You only write this once. After that, every new rule is just a few more lines in `init()`.

```go
package validation

import (
	"errors"
	"reflect"
	"regexp"
	"strings"

	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

// V is the validator used across the whole app.
var V *validator.Validate

// uni holds every supported language.
var uni *ut.UniversalTranslator

// Msg holds the error message sentence for each language. {0} is replaced with the field name.
type Msg struct {
	EN string
	ID string
}

func init() {
	// 1. create the validator only once
	V = validator.New(validator.WithRequiredStructEnabled())

	// 2. field names in error messages use the json tag
	V.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})

	// 3. two languages: English and Indonesian, English is the fallback
	uni = ut.New(en.New(), en.New(), id.New())
	enTrans, _ := uni.GetTranslator("en")
	idTrans, _ := uni.GetTranslator("id")
	en_translations.RegisterDefaultTranslations(V, enTrans)
	id_translations.RegisterDefaultTranslations(V, idTrans)

	// 4. custom rules + their messages
	addRule("username", validUsername, Msg{
		EN: "{0} may only contain lowercase letters, numbers, and _ (3-20 characters)",
		ID: "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)",
	})

	// 5. alias: several rules under one name + its message
	addAlias("password", "required,min=8,max=72", Msg{
		EN: "{0} is required, 8-72 characters",
		ID: "{0} wajib diisi, 8-72 karakter",
	})
}

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// addRule registers a new rule together with its error message.
func addRule(tag string, fn validator.Func, msg Msg) {
	V.RegisterValidation(tag, fn)
	addMessage(tag, msg)
}

// addAlias registers an alias together with its error message.
// The message is required: without it, an alias failing on "required" gives a technical message.
func addAlias(alias, tags string, msg Msg) {
	V.RegisterAlias(alias, tags)
	addMessage(alias, msg)
}

// addMessage registers the message sentence for every language.
// If the Indonesian sentence is empty, the English one is used.
func addMessage(tag string, msg Msg) {
	if msg.ID == "" {
		msg.ID = msg.EN
	}
	for lang, text := range map[string]string{"en": msg.EN, "id": msg.ID} {
		trans, _ := uni.GetTranslator(lang)
		V.RegisterTranslation(tag, trans,
			func(ut ut.Translator) error {
				return ut.Add(tag, text, true)
			},
			func(ut ut.Translator, fe validator.FieldError) string {
				m, _ := ut.T(tag, fe.Field())
				return m
			},
		)
	}
}

// Translator picks the language from the Accept-Language header,
// for example "id-ID,id;q=0.9,en;q=0.8". If nothing matches, it returns English.
func Translator(acceptLanguage string) ut.Translator {
	var langs []string
	for _, part := range strings.Split(acceptLanguage, ",") {
		lang := strings.TrimSpace(strings.SplitN(part, ";", 2)[0]) // drop ";q=0.9"
		if lang == "" {
			continue
		}
		langs = append(langs, lang, strings.SplitN(lang, "-", 2)[0]) // "id-ID" is also tried as "id"
	}
	trans, _ := uni.FindTranslator(langs...)
	return trans
}

// Errors turns a validation error into a field → message map in trans's language.
// It returns nil if err is not a validation error.
func Errors(err error, trans ut.Translator) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace()
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // drop the struct name: RegisterRequest.email → email
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}
```

### What `init()` does

`init()` runs by itself once when the program starts. It has five steps:

1. **Create the validator only once.** `WithRequiredStructEnabled()` makes `required` work properly on struct fields.
2. **Field names follow the `json` tag.** Error messages use `email`, not `Email`, so they match the field names the frontend sends.
3. **Set up two languages.**
   - `ut.New(en.New(), en.New(), id.New())`: the first argument is the **fallback**, the language used when the requested language is not available. The rest is the list of supported languages: English and Indonesian. `en.New()` appears twice because English is the fallback **and** one of the supported languages (explained in the Error Messages & Translation chapter).
   - Get the translator for each language, then register the built-in sentences for both. For example `required` becomes `email is a required field` and `email wajib diisi`.
4. **Custom rules** through `addRule`: the tag name, the check function, and the message in two languages.
5. **Aliases** through `addAlias`: `password` means `required,min=8,max=72`, with its message in two languages.

### `Msg`: one message, two languages

```go
Msg{
	EN: "{0} is required, 8-72 characters",
	ID: "{0} wajib diisi, 8-72 karakter",
}
```

`{0}` is replaced with the field name. If `ID` is left empty, the `EN` sentence is used for Indonesian too, so a technical message never shows up.

### Helper functions

- **`addRule`** registers a new rule (`RegisterValidation`) and its message. Without a message, errors for a custom rule come out as a technical message.
- **`addAlias`** registers an alias (`RegisterAlias`) and its message. The message is **required**. Without it, an alias that fails on `required` (an empty password) comes out as the technical message `Key: '...' Error:Field validation for 'password' failed on the 'password' tag`. The explanation is in the Error Messages & Translation chapter.
- **`addMessage`** registers the sentence with the English **and** Indonesian translators at once. You can also use it to replace a built-in tag's sentence.
- **`Translator`** picks the language from the `Accept-Language` header. Explained in the next section.
- **`Errors`** turns a validation error into a `field → message` map in the chosen language. The struct name at the front is dropped, so `RegisterRequest.address.city` becomes `address.city`. If `err` is not a validation error, it returns `nil`.

## How the language is chosen

The frontend (browser, mobile app) tells the server which language it wants through the **`Accept-Language`** header. Browsers send it automatically, for example `id-ID,id;q=0.9,en;q=0.8`.

The `Translator` function reads that header like this:

1. Split on commas, then drop the `;q=...` part. The example above becomes `id-ID`, `id`, `en`.
2. Each language is also tried without the country code: `id-ID` is tried as `id-ID` and then `id`.
3. `uni.FindTranslator(...)` takes the **first** supported language. Upper or lower case does not matter.
4. If nothing matches, or the header is not sent, the result is the **fallback**: English.

Test results:

| `Accept-Language` header | Message language |
| --- | --- |
| `id` | Indonesian |
| `ID` | Indonesian |
| `id-ID,id;q=0.9,en;q=0.8` (from a browser) | Indonesian |
| `en` | English |
| not sent | English (fallback) |
| `fr-FR` (not supported) | English (fallback) |
| `fr-FR,fr;q=0.9,id;q=0.8` | Indonesian (first supported language) |

## `validation/gin.go`

```go
package validation

import (
	"errors"
	"net/http"
	"reflect"

	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
)

// SetupGin plugs V into Gin. Call it once in main, before creating the routes.
func SetupGin() {
	binding.Validator = ginValidator{}                // ShouldBind... uses V and the validate tag
	binding.EnableDecoderDisallowUnknownFields = true // reject unknown fields
}

// ginValidator connects V to Gin (the binding.StructValidator interface).
type ginValidator struct{}

func (ginValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map or array: not validated, wrap it in a struct
	}
	return V.Struct(obj)
}

func (ginValidator) Engine() any { return V }

// BindJSON reads the JSON body into dst (must be a pointer to a struct), then validates it.
// On failure, the error response is sent right away and it returns false.
func BindJSON(c *gin.Context, dst any) bool {
	c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 1<<20) // body at most 1 MB

	err := c.ShouldBindJSON(dst) // read the JSON + validate in one step
	if err == nil {
		return true
	}

	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) { // not a validation error: the JSON itself is wrong
		c.AbortWithStatusJSON(http.StatusBadRequest, gin.H{
			"message": "invalid JSON body",
		})
		return false
	}

	trans := Translator(c.GetHeader("Accept-Language"))
	c.AbortWithStatusJSON(http.StatusUnprocessableEntity, gin.H{
		"message": "validation failed",
		"errors":  Errors(err, trans),
	})
	return false
}
```

What this file contains:

- **`SetupGin`** is called once in `main`. Gin calls the validator through the `binding.Validator` variable. By default that is Gin's own validator, which uses the `binding` tag and knows nothing about `V` (custom rules, aliases, translations). `SetupGin` replaces it with `ginValidator`, so `ShouldBindJSON` uses `V` and the `validate` tag. The second line rejects unknown JSON fields, because Gin accepts them by default.
- **`ginValidator`** satisfies the `binding.StructValidator` interface: `ValidateStruct` passes on to `V.Struct`, `Engine` returns `V`. The rule from Gin's interface: anything that is not a struct (map, array) is not validated and the result is `nil`.
- **`BindJSON`** uses `c.ShouldBindJSON`, which reads the JSON **and** validates it in one step. On failure, `errors.As` decides the kind of error: not `ValidationErrors` means the JSON is wrong (400), `ValidationErrors` means the content is wrong (422). `AbortWithStatusJSON` sends the response and stops the next handlers.

`BindJSON` replies with one of two status codes:

| Situation | Status | Meaning |
| --- | --- | --- |
| broken JSON, an empty body, an unknown field, or a body over 1 MB | **400** Bad Request | the shape of the request is wrong |
| valid JSON whose content fails validation | **422** Unprocessable Entity | the content is wrong, the list is in `errors` |

Things to know:

- If it returns `false`, the response has already been sent. The handler just `return`s. `AbortWithStatusJSON` only stops the **next** handlers, not the function that is running, so the `return` is still required.
- **Only the per-field messages (`errors`) follow the language.** The top-level `message` is always English (`validation failed`), because usually only developers read it. What users see is the content of `errors`.
- **`dst` must be a pointer to a struct.** If `dst` points to a map, Gin validates nothing and `BindJSON` returns `true` (tested: status 201). A body that is an array is not validated either, so wrap it in a struct like `CreateOrderRequest` below.

## `main.go`

```go
package main

import (
	"log"
	"net/http"

	"github.com/gin-gonic/gin"

	"toko-api/validation"
)

// ---------- request ----------

type Address struct {
	City    string `json:"city" validate:"required"`
	ZipCode string `json:"zip_code" validate:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Username string  `json:"username" validate:"required,username"`
	Email    string  `json:"email" validate:"required,email"`
	Password string  `json:"password" validate:"password"`
	Age      int     `json:"age" validate:"omitempty,gte=17,lte=100"`
	Address  Address `json:"address"`
}

type OrderItem struct {
	ProductID int `json:"product_id" validate:"required,gt=0"`
	Qty       int `json:"qty" validate:"required,gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []OrderItem `json:"items" validate:"required,min=1,dive"`
	Note  string      `json:"note" validate:"max=200"`
}

type UpdateProfileRequest struct {
	Bio     *string `json:"bio" validate:"omitnil,min=3,max=160"`
	Website *string `json:"website" validate:"omitnil,url"`
}

// ---------- handler ----------

func register(c *gin.Context) {
	var req RegisterRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "user created", "username": req.Username})
}

func createOrder(c *gin.Context) {
	var req CreateOrderRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusCreated, gin.H{"message": "order created", "items": len(req.Items)})
}

func updateProfile(c *gin.Context) {
	var req UpdateProfileRequest
	if !validation.BindJSON(c, &req) {
		return
	}
	c.JSON(http.StatusOK, gin.H{"message": "profile updated"})
}

func main() {
	validation.SetupGin() // before creating the routes

	router := gin.Default()
	router.POST("/register", register)
	router.POST("/orders", createOrder)
	router.PATCH("/profile", updateProfile)

	log.Fatal(router.Run(":8080"))
}
```

Every handler follows the same three-line pattern:

```go
var req RegisterRequest
if !validation.BindJSON(c, &req) {
	return
}
// from here on, req is guaranteed to be valid
```

What the tags in each request mean:

- **`RegisterRequest`** (new data):
  - `username` uses a custom rule, `password` uses an alias.
  - `age` uses `omitempty`: it may be left out, but if it is sent it must be 17-100.
  - `Address` is a struct inside a struct. Its fields are checked automatically, no `dive` needed.
- **`CreateOrderRequest`** (list of items): `required,min=1` requires at least 1 item, then `dive` checks every item using the tags on `OrderItem`.
- **`UpdateProfileRequest`** (PATCH): the fields are pointers with `omitnil`. A field that is not sent is `nil` and is skipped. A field that is sent is still checked. See the Tag Syntax chapter, required vs optional section.

## Try it

```bash
go run .
```

Then open another terminal and send requests with `curl`.

**Successful register:**

```bash
curl -X POST localhost:8080/register -d '{"username":"jason_t","email":"jason@mail.com","password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}'
```

```json
{
  "message": "user created",
  "username": "jason_t"
}
```

Status `201`.

**Register with lots of wrong data, no `Accept-Language` header:**

```bash
curl -X POST localhost:8080/register -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
```

```json
{
  "errors": {
    "address.city": "city is a required field",
    "address.zip_code": "zip_code must be a valid numeric value",
    "age": "age must be 17 or greater",
    "email": "email must be a valid email address",
    "password": "password is required, 8-72 characters",
    "username": "username may only contain lowercase letters, numbers, and _ (3-20 characters)"
  },
  "message": "validation failed"
}
```

Status `422`. Every wrong field is reported at once, including nested fields (`address.city`). No header was sent, so the fallback is used: English. The result is exactly the same with `Accept-Language: en` or an unsupported language such as `fr-FR`.

**The same data, asking for Indonesian:**

```bash
curl -X POST localhost:8080/register -H 'Accept-Language: id' -d '{"username":"Jason!","email":"jason@","password":"abc","age":12,"address":{"city":"","zip_code":"12a"}}'
```

```json
{
  "errors": {
    "address.city": "city wajib diisi",
    "address.zip_code": "zip_code harus berupa nilai numerik yang valid",
    "age": "age harus 17 atau lebih besar",
    "email": "email harus berupa alamat email yang valid",
    "password": "password wajib diisi, 8-72 karakter",
    "username": "username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"
  },
  "message": "validation failed"
}
```

**Register with an empty body `{}`:**

```json
{
  "errors": {
    "address.city": "city is a required field",
    "address.zip_code": "zip_code is a required field",
    "email": "email is a required field",
    "password": "password is required, 8-72 characters",
    "username": "username is a required field"
  },
  "message": "validation failed"
}
```

Status `422`. `password` uses the sentence from `addAlias`, not a technical message. `age` is missing because it uses `omitempty`.

**Broken JSON** (`{"username":`) or **an unknown field** (`{"username":"jason_t","role":"admin"}`):

```json
{
  "message": "invalid JSON body"
}
```

Status `400`. The `role` field is rejected because of `binding.EnableDecoderDisallowUnknownFields = true` in `SetupGin`. This stops people from slipping in fields such as `role` or `is_admin`.

**Order with wrong items:**

```bash
curl -X POST localhost:8080/orders -d '{"items":[{"product_id":1,"qty":2},{"product_id":0,"qty":500}]}'
```

```json
{
  "errors": {
    "items[1].product_id": "product_id is a required field",
    "items[1].qty": "qty must be 100 or less"
  },
  "message": "validation failed"
}
```

Status `422`. The error says which item is wrong: `items[1]` is the second item, because counting starts at 0.

**PATCH with an empty body** (`{}`): status `200`, because every field is `nil` and skipped.

```json
{
  "message": "profile updated"
}
```

**PATCH with wrong content:**

```bash
curl -X PATCH localhost:8080/profile -d '{"bio":"hi","website":"bukan-url"}'
```

```json
{
  "errors": {
    "bio": "bio must be at least 3 characters in length",
    "website": "website must be a valid URL"
  },
  "message": "validation failed"
}
```

Status `422`.

## Adding a new rule

Every new rule and alias goes into `init()`. For example, a rule for Indonesian mobile numbers:

```go
// in init()
addRule("phone_id", validPhoneID, Msg{
	EN: "{0} must be an Indonesian mobile number, for example 081234567890",
	ID: "{0} harus nomor HP Indonesia, contoh 081234567890",
})

// outside init()
var phoneRe = regexp.MustCompile(`^08[0-9]{8,11}$`)

func validPhoneID(fl validator.FieldLevel) bool {
	return phoneRe.MatchString(fl.Field().String())
}
```

Then use it in any struct:

```go
type R struct {
	Phone string `json:"phone" validate:"required,phone_id"`
}
```

Test result with `phone: "12345"`:

| Language | Message |
| --- | --- |
| `en` / fallback | `phone must be an Indonesian mobile number, for example 081234567890` |
| `id` | `phone harus nomor HP Indonesia, contoh 081234567890` |

In short:

| Need | Add to `init()` |
| --- | --- |
| a new rule (your own format check) | `addRule("tag_name", checkFunc, Msg{EN: "...", ID: "..."})` |
| a combination of tags you repeat often | `addAlias("alias_name", "tag1,tag2", Msg{EN: "...", ID: "..."})` |
| change a built-in tag's sentence | `addMessage("required", Msg{EN: "{0} must not be empty", ID: "{0} tidak boleh kosong"})` |

All three rows in the table were tested. For example, after `addMessage("required", ...)`, an empty field gives `name must not be empty` (en) and `name tidak boleh kosong` (id).

For rules that compare several fields at once, for example an end date that must come after the start date, use struct-level validation (see the Struct-Level Validation & Custom Types chapter).

## Adding a third language

Say you want to add Japanese (`ja`):

1. Import `github.com/go-playground/locales/ja` and `github.com/go-playground/validator/v10/translations/ja`.
2. Add `ja.New()` to `ut.New(...)`, then register its built-in sentences as in step 3.
3. Add a `JA` field to `Msg`, then put it into the map in `addMessage`.

First check that a `translations/<language>` folder exists in the validator. Not every language has built-in translations.

## Gotchas

- **Always pass a pointer: `BindJSON(c, &req)`.** If you forget the `&`, the result is **always** 400 `invalid JSON body`, even when the JSON is correct. So a bug in our code looks like the user's mistake. Tested.
- **Every alias needs a message.** That is why this template uses `addAlias`, not `RegisterAlias` directly.
- **Messages must be registered for every language.** `addMessage` already does this. If you call `V.RegisterTranslation` yourself for only one translator, the other language shows a technical message.
- **`q` values are not weighed.** `Translator` uses the order of languages in the header, not the `q` numbers. Browsers always put the most wanted language first, so this is fine for normal use.
- **`required` on a number rejects `0`.** In the order example, `product_id: 0` is reported as `product_id is a required field`, not "must be greater than 0". If `0` is a valid value, such as stock or a discount, don't use `required`, or use a pointer (`*int`).
- **Each field stops at its first failing rule.** `zip_code: "12a"` only gets the `numeric` error, not `len` as well.
- **Don't create a new validator on every request.** The validator caches struct information, so `validation.V` is created once in `init()` and shared. The same goes for the translators.
- **Format validation is not business validation.** The validator only checks the shape of the data. Things like "email already registered" or "enough stock" are checked in the service, because they need the database.
- **`binding` tags are ignored.** After `SetupGin`, Gin only reads the `validate` tag. A struct copied from the Gin docs with `binding:"required"` passes without being checked (tested). Change the tag to `validate`.
- **Call `SetupGin` before the first request.** Put it at the start of `main`, before creating the routes. The full explanation of Gin's validator is in the Integrating with net/http, Gin, Echo & Fiber chapter.
