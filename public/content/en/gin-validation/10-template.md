This chapter is a **full template** of a Gin API that uses everything covered in this collection. It is one small project you can run and test right away:

- `SetupValidator()`, which prepares **Gin's built-in validator**: field names that match what the client sent, error messages in **two languages** (English and Indonesian, English as the fallback), one custom rule, and rejection of unknown JSON fields;
- the helpers from earlier chapters in one place: `FieldErrors` and `BindError` ([Error Handling](#gin-validation--error-handling)), `MaxBodyBytes`, plus `translatorFor`, `Lang`, `TranslateErrors`, and `addMessage` ([Error Messages & Translation](#gin-validation--terjemahan));
- five endpoints: register (JSON body + nested struct), user detail (path parameter), partial update (PATCH), product list (query string), and order (slice of structs);
- a table test with `httptest` for every flow, plus `curl` examples.

Every struct uses the **`binding`** tag, and validation is run by Gin itself through `ShouldBind...`. If you want your own validator with the `validate` tag instead, see [Replacing Gin's Validator](#gin-validation--validator-sendiri).

All code in this chapter was run with Go 1.26, Gin v1.12.0, and validator v10.30.1 (the version Gin v1.12.0 pulls in). The status codes and JSON shown are real output from `httptest` tests and from `curl` against the running binary.

## Folder structure

**What it is for:** a starting point for a new API project, or an example of how to split files if your current project still validates inside every handler.

```text
toko-api/
├── validator.go      ← SetupValidator, fieldName, addMessage, translatorFor
├── errors.go         ← TranslateErrors, FieldErrors
├── bind.go           ← MaxBodyBytes, Lang, BindError
├── store.go          ← in-memory database (replace with a real repository)
├── handler.go        ← request structs + handlers
├── main.go           ← router + main
├── main_test.go      ← table test of every flow
└── go.mod
```

Every file is in package `main`, like the examples in the earlier chapters, so the helper names match one to one. In a bigger project, the first three files can move to their own package (for example `validation`), with exported function names.

| File | Contents | How often it changes |
| --- | --- | --- |
| `validator.go` | validator settings, once at program start | when you add a rule or message |
| `errors.go`, `bind.go` | turn errors into status + JSON | almost never |
| `handler.go` | request structs with `binding` tags, handlers | every new endpoint |
| `main_test.go` | list of requests and expected responses | every new endpoint |

## Setup

**What it is for:** installing the libraries you need, at the same versions as this chapter.

```bash
go mod init toko-api
go get github.com/gin-gonic/gin@v1.12.0 github.com/go-playground/locales github.com/go-playground/universal-translator
go mod tidy
```

- `gin`: the HTTP framework. Gin already brings validator v10, so there is no separate `go get` for the validator.
- `locales` and `universal-translator`: for error messages in English and Indonesian (see [Error Messages & Translation](#gin-validation--terjemahan)).
- `go mod tidy` makes the validator a direct dependency, because `validator.go` imports it.

The result in `go.mod`:

```text
require (
	github.com/gin-gonic/gin v1.12.0
	github.com/go-playground/locales v0.14.2
	github.com/go-playground/universal-translator v0.18.2
	github.com/go-playground/validator/v10 v10.30.1
)
```

## `validator.go`

**What it is for:** every validator setting lives in one place, so every handler automatically uses the same field names, languages, and rules.

```go
package main

import (
	"reflect"
	"regexp"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/locales/en"
	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

// uni holds the translators for every supported language.
var uni *ut.UniversalTranslator

// SetupValidator is called once in main, before the router is built.
// An error here is a bug in the code, so the program stops right away.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		panic("Gin's validator is not *validator.Validate")
	}

	// 1. reject unknown JSON fields
	binding.EnableDecoderDisallowUnknownFields = true

	// 2. field names in errors: json → form → uri → header
	v.RegisterTagNameFunc(fieldName)

	// 3. two languages; the first argument = fallback
	uni = ut.New(en.New(), en.New(), id.New())
	transEN, _ := uni.GetTranslator("en")
	transID, _ := uni.GetTranslator("id")
	must(en_translations.RegisterDefaultTranslations(v, transEN))
	must(id_translations.RegisterDefaultTranslations(v, transID))

	// 4. a custom rule + its message (after the built-in messages)
	must(v.RegisterValidation("username", validUsername))
	must(addMessage(v, "username", Msg{
		EN: "{0} may only contain lowercase letters, numbers and _ (3-20 characters)",
		ID: "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)",
	}))
}

func must(err error) {
	if err != nil {
		panic(err)
	}
}

// fieldName picks the name the client knows:
// the json tag first, then form (query), uri, header.
func fieldName(f reflect.StructField) string {
	for _, key := range []string{"json", "form", "uri", "header"} {
		name := strings.SplitN(f.Tag.Get(key), ",", 2)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return "" // no tag: use the Go name
}

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// Msg holds a message per language. {0} = field name, {1} = tag parameter.
type Msg struct {
	EN string
	ID string
}

// addMessage registers the message of one tag in every language.
// Call it AFTER RegisterDefaultTranslations.
func addMessage(v *validator.Validate, tag string, msg Msg) error {
	for lang, text := range map[string]string{"en": msg.EN, "id": msg.ID} {
		trans, _ := uni.GetTranslator(lang)
		err := v.RegisterTranslation(tag, trans,
			func(t ut.Translator) error {
				return t.Add(tag, text, true)
			},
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

// translatorFor picks the translator from the Accept-Language header,
// for example "id-ID,id;q=0.9,en;q=0.8". Every language is tried in order.
// When nothing matches, the result is the fallback (en).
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

### What `SetupValidator()` does

`SetupValidator()` is called once in `main`. It has four steps:

1. **Reject unknown JSON fields.** By default Gin accepts any field (`binding.EnableDecoderDisallowUnknownFields` is `false`). With `true`, the body `{"role":"admin"}` is rejected with 400.
2. **Field names follow the client.** `fieldName` tries the `json` tag, then `form` (query string), `uri` (path parameter), and `header`. So the error for `ListProductsQuery.PerPage` comes out as `per_page`, and for `UserURI.ID` as `id`.
3. **Two languages.** `ut.New(en.New(), en.New(), id.New())`: the first argument is the fallback, the rest are the supported languages. English is written twice because it is the fallback **and** a supported language. `RegisterDefaultTranslations` registers sentences for every built-in tag, in each language.
4. **A custom rule.** `RegisterValidation` registers the `username` rule, then `addMessage` registers its message in both languages. `addMessage` is called **after** `RegisterDefaultTranslations`, so it is not overwritten.

Every step works on the object from `binding.Validator.Engine()`, which is the validator every `ShouldBind...` uses, so the `binding` tags in your structs recognize it right away.

`SetupValidator()` returns no error. An error while registering (an empty tag name, for example) is a bug in the code, so `must` stops the program with a `panic` at startup, before any request is served.

### What Gin has already set

Gin's validator is created by Gin itself. From `binding/default_validator.go` in Gin v1.12.0:

```go
v.validate = validator.New()
v.validate.SetTagName("binding")
```

This means:

| Setting | Value in Gin v1.12.0 | Effect in this template |
| --- | --- | --- |
| tag name | `binding` | every request struct uses `binding:"..."`. The `validate` tag is ignored |
| `WithRequiredStructEnabled` | not set | `required` on a struct-typed field (not a pointer) has no effect. That is why `Address` in `RegisterRequest` has no `required` |
| validator created | on first use (`Engine()` or the first request) | `SetupValidator()` calls `Engine()`, so the validator is created there |

Options like `WithRequiredStructEnabled` can only be set in `validator.New(...)`. If you need that option, replace Gin's validator ([Replacing Gin's Validator](#gin-validation--validator-sendiri)).

### How the language is chosen

Browsers and mobile apps send the language they want in the `Accept-Language` header, for example `id-ID,id;q=0.9,en;q=0.8`. `translatorFor` splits it on commas, drops `;q=...`, tries each language with and without the country code (`id-ID`, then `id`), and uses the **first** supported language.

Results of `TestTranslator`:

| `Accept-Language` header | Message language |
| --- | --- |
| `id` | Indonesian |
| `ID` | Indonesian (letter case does not matter) |
| `id-ID,id;q=0.9,en;q=0.8` | Indonesian |
| `en` | English |
| not sent | English (fallback) |
| `fr-FR` | English (fallback) |
| `fr-FR,fr;q=0.9,id;q=0.8` | Indonesian (first supported language) |

The `q` values are not weighed, only the order counts. Browsers always put the main language first, so this is safe for normal use.

## `errors.go`

**What it is for:** turning a validation error into a `field → message` map for the 422 body.

```go
package main

import (
	"errors"
	"strings"

	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
)

// TranslateErrors turns a validation error into a field → message map
// in the language of trans. It returns nil when err is not a validation error.
func TranslateErrors(err error, trans ut.Translator) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace() // CreateOrderRequest.items[1].qty
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // drop the struct name → items[1].qty
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}

// FieldErrors: the same signature as in the Error Handling chapter,
// with messages from the fallback translator (English).
func FieldErrors(err error) map[string]string {
	return TranslateErrors(err, translatorFor(""))
}
```

- `TranslateErrors(err, trans)` is the same as in [Error Messages & Translation](#gin-validation--terjemahan): the messages come from the translator `trans`. When `err` is not a validation error, it returns `nil`.
- The struct name at the front of the namespace is dropped: `RegisterRequest.address.city` becomes `address.city`, and `CreateOrderRequest.items[1].qty` becomes `items[1].qty`.
- `FieldErrors(err)` has the same signature as in [Error Handling](#gin-validation--error-handling). In this template its sentences come from the fallback translator (English), because every message already goes through the translation package. Use it where there is no request, such as logs or workers.

## `bind.go`

**What it is for:** one place that decides the status code and response body for each kind of input error, so a handler only calls `BindError(c, err)`.

```go
package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
	ut "github.com/go-playground/universal-translator"
)

// MaxBodyBytes limits the body size for every route below it.
func MaxBodyBytes(limit int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, limit)
		c.Next()
	}
}

// Lang puts the translator that fits this request into the Gin context.
func Lang() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Set("trans", translatorFor(c.GetHeader("Accept-Language")))
		c.Next()
	}
}

// BindError answers an error from ShouldBind... with the right status:
// 422 + translated messages, or 400/413/500 + message.
func BindError(c *gin.Context, err error) {
	trans := c.MustGet("trans").(ut.Translator)
	if errs := TranslateErrors(err, trans); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs}) // 422
		return
	}
	status, msg := inputError(err)
	if status == http.StatusInternalServerError {
		_ = c.Error(err) // a bug in our code: log it, don't show it to the client
	}
	c.JSON(status, gin.H{"message": msg})
}

func inputError(err error) (int, string) {
	var (
		tooBig    *http.MaxBytesError
		syntaxErr *json.SyntaxError
		typeErr   *json.UnmarshalTypeError
		numErr    *strconv.NumError
		timeErr   *time.ParseError
		badTarget *json.InvalidUnmarshalError
	)
	switch {
	case errors.As(err, &tooBig):
		return http.StatusRequestEntityTooLarge, fmt.Sprintf("body must be at most %d bytes", tooBig.Limit)
	case errors.Is(err, io.EOF):
		return http.StatusBadRequest, "body is empty"
	case errors.Is(err, io.ErrUnexpectedEOF):
		return http.StatusBadRequest, "JSON is incomplete"
	case errors.As(err, &syntaxErr):
		return http.StatusBadRequest, fmt.Sprintf("malformed JSON at byte %d", syntaxErr.Offset)
	case errors.As(err, &typeErr) && typeErr.Field == "":
		return http.StatusBadRequest, "body must be a JSON object" // for example [1,2]
	case errors.As(err, &typeErr):
		return http.StatusBadRequest, fmt.Sprintf("%s must be of type %s", typeErr.Field, typeErr.Type)
	case strings.HasPrefix(err.Error(), "json: unknown field "):
		return http.StatusBadRequest, "unknown field: " + strings.TrimPrefix(err.Error(), "json: unknown field ")
	case errors.As(err, &timeErr):
		return http.StatusBadRequest, fmt.Sprintf("%q is not an RFC 3339 time (example 2026-12-20T14:00:00+07:00)", timeErr.Value)
	case errors.As(err, &numErr):
		return http.StatusBadRequest, fmt.Sprintf("%q is not a number", numErr.Num)
	case errors.As(err, &badTarget):
		return http.StatusInternalServerError, "internal server error"
	default:
		return http.StatusBadRequest, "invalid input"
	}
}
```

### Middleware

- **`MaxBodyBytes(1<<20)`** wraps the body in `http.MaxBytesReader`. Gin itself does not limit the body size. A body over 1 MB makes `ShouldBindJSON` fail with `*http.MaxBytesError`.
- **`Lang()`** picks the translator once per request from `Accept-Language` and stores it in the Gin context under the key `"trans"`.

### Status codes from `BindError`

`BindError` combines `BindError` from [Error Handling](#gin-validation--error-handling) with `BindErrorLang` from [Error Messages & Translation](#gin-validation--terjemahan): a 422 uses translated messages, everything else goes through `inputError`. One addition compared with the Error Handling chapter: an array body (`[1,2]`) gets its own message, because its `typeErr.Field` is empty.

| Error from `ShouldBind...` | Example input | Status | Body |
| --- | --- | --- | --- |
| `validator.ValidationErrors` | `{"email":"budi@"}` | **422** | `{"errors":{"email":"..."}}` |
| `*http.MaxBytesError` | a 1,100,000-byte body | **413** | `{"message":"body must be at most 1048576 bytes"}` |
| `io.EOF` | empty body | **400** | `{"message":"body is empty"}` |
| `io.ErrUnexpectedEOF` | `{"name":` | **400** | `{"message":"JSON is incomplete"}` |
| `*json.SyntaxError` | `{"name":}` | **400** | `{"message":"malformed JSON at byte 9"}` |
| `*json.UnmarshalTypeError` without a field | `[1,2]` | **400** | `{"message":"body must be a JSON object"}` |
| `*json.UnmarshalTypeError` | `{"age":"tiga puluh"}` | **400** | `{"message":"age must be of type int"}` |
| `json: unknown field ...` | `{"role":"admin"}` | **400** | `{"message":"unknown field: \"role\""}` |
| `*strconv.NumError` | `/users/abc`, `?page=abc` | **400** | `{"message":"\"abc\" is not a number"}` |
| `*json.InvalidUnmarshalError` | a bug in the code: missing `&` | **500** | `{"message":"internal server error"}` |
| anything else | | **400** | `{"message":"invalid input"}` |

The `message` texts are the same as `inputError` in the Error Handling chapter.

Things to know:

- **`ValidationErrors` is checked first** (through `TranslateErrors`). Only this error means "the shape is right, the values are wrong" (422).
- **400, 413, and 500 messages are not translated.** They are usually read only by frontend developers. What users see is the `errors` content of a 422, and that follows the language.
- **`c.MustGet("trans")` panics when `Lang()` is missing.** With Recovery, the client gets a 500. This is on purpose, so the mistake shows up during development.

Handlers use `ShouldBind...`, not `Bind...`. `Bind...` writes a status itself and locks it, so a 422 can no longer be sent (see [The binding Tag & Data Sources](#gin-validation--binding-sumber)).

## `store.go`

**What it is for:** simple data storage so the example runs without a database. In a real project, this part is replaced by a repository (GORM, sqlx, and so on).

```go
package main

import (
	"context"
	"sync"
)

// Store is an in-memory database so the example runs as is.
// In a real project, replace it with a repository for your database.
type Store struct {
	mu       sync.Mutex
	users    map[int]User
	nextID   int
	products []Product
}

type User struct {
	ID       int     `json:"id"`
	Name     string  `json:"name"`
	Username string  `json:"username"`
	Email    string  `json:"email"`
	Age      int     `json:"age"`
	Address  Address `json:"address"`
}

type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func NewStore() *Store {
	return &Store{
		users: map[int]User{
			1: {ID: 1, Name: "Andi", Username: "andi", Email: "andi@mail.com", Age: 25,
				Address: Address{City: "Bandung", ZipCode: "40111"}},
		},
		nextID: 2,
		products: []Product{
			{ID: 1, Name: "Kopi Susu", Price: 18000},
			{ID: 2, Name: "Teh Tarik", Price: 15000},
			{ID: 3, Name: "Kopi Hitam", Price: 12000},
			{ID: 4, Name: "Roti Bakar", Price: 20000},
		},
	}
}

func (s *Store) CreateUser(ctx context.Context, u User) User {
	s.mu.Lock()
	defer s.mu.Unlock()
	u.ID = s.nextID
	s.nextID++
	s.users[u.ID] = u
	return u
}

func (s *Store) GetUser(ctx context.Context, id int) (User, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	u, ok := s.users[id]
	return u, ok
}

func (s *Store) SaveUser(ctx context.Context, u User) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.users[u.ID] = u
}

func (s *Store) Products(ctx context.Context) []Product {
	s.mu.Lock()
	defer s.mu.Unlock()
	return append([]Product(nil), s.products...)
}
```

Every method takes `ctx` from `c.Request.Context()`, just like a real repository that passes the context on to its database queries.

Starting data:

`users`

| id | name | username | email | age | address.city | address.zip_code |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Andi | andi | andi@mail.com | 25 | Bandung | 40111 |

`products`

| id | name | price |
| --- | --- | --- |
| 1 | Kopi Susu | 18000 |
| 2 | Teh Tarik | 15000 |
| 3 | Kopi Hitam | 12000 |
| 4 | Roti Bakar | 20000 |

## `handler.go`

**What it is for:** the home of the request structs (with validation rules in the `binding` tag) and the handlers. Each new endpoint adds one struct and one handler here.

```go
package main

import (
	"net/http"
	"sort"
	"strings"

	"github.com/gin-gonic/gin"
)

// ---------- request ----------

type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type RegisterRequest struct {
	Name     string  `json:"name" binding:"required,min=3,max=50"`
	Username string  `json:"username" binding:"required,username"`
	Email    string  `json:"email" binding:"required,email"`
	Age      int     `json:"age" binding:"omitempty,gte=17,lte=120"`
	Password string  `json:"password" binding:"required,min=8,max=72"`
	Address  Address `json:"address"`
}

type UserURI struct {
	ID int `uri:"id" binding:"gt=0"`
}

type UpdateUserRequest struct {
	Name  *string `json:"name" binding:"omitnil,min=3,max=50"`
	Email *string `json:"email" binding:"omitnil,email"`
	Age   *int    `json:"age" binding:"omitnil,gte=17,lte=120"`
}

type ListProductsQuery struct {
	Q       string `form:"q" binding:"max=50"`
	Page    int    `form:"page,default=1" binding:"min=1"`
	PerPage int    `form:"per_page,default=10" binding:"min=1,max=100"`
	Sort    string `form:"sort,default=name" binding:"oneof=name price -price"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

// ---------- handler ----------

type Handler struct {
	store *Store
}

func NewHandler(s *Store) *Handler { return &Handler{store: s} }

// POST /users
func (h *Handler) Register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	// req is guaranteed valid here
	u := h.store.CreateUser(c.Request.Context(), User{
		Name:     req.Name,
		Username: req.Username,
		Email:    req.Email,
		Age:      req.Age,
		Address:  req.Address,
	})
	c.JSON(http.StatusCreated, u)
}

// GET /users/:id
func (h *Handler) GetUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		BindError(c, err)
		return
	}
	u, ok := h.store.GetUser(c.Request.Context(), uri.ID)
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	c.JSON(http.StatusOK, u)
}

// PATCH /users/:id: only the fields that were sent change
func (h *Handler) UpdateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		BindError(c, err)
		return
	}
	var req UpdateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}

	ctx := c.Request.Context()
	u, ok := h.store.GetUser(ctx, uri.ID)
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user not found"})
		return
	}
	if req.Name != nil {
		u.Name = *req.Name
	}
	if req.Email != nil {
		u.Email = *req.Email
	}
	if req.Age != nil {
		u.Age = *req.Age
	}
	h.store.SaveUser(ctx, u)
	c.JSON(http.StatusOK, u)
}

// GET /products?q=kopi&page=1&per_page=10&sort=price
func (h *Handler) ListProducts(c *gin.Context) {
	var q ListProductsQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		BindError(c, err)
		return
	}

	var list []Product
	for _, p := range h.store.Products(c.Request.Context()) {
		if strings.Contains(strings.ToLower(p.Name), strings.ToLower(q.Q)) {
			list = append(list, p)
		}
	}
	sort.SliceStable(list, func(i, j int) bool {
		switch q.Sort {
		case "price":
			return list[i].Price < list[j].Price
		case "-price":
			return list[i].Price > list[j].Price
		default:
			return list[i].Name < list[j].Name
		}
	})

	total := len(list)
	start := min((q.Page-1)*q.PerPage, total)
	end := min(start+q.PerPage, total)
	c.JSON(http.StatusOK, gin.H{
		"page":     q.Page,
		"per_page": q.PerPage,
		"sort":     q.Sort,
		"total":    total,
		"data":     append([]Product{}, list[start:end]...),
	})
}

// POST /orders
func (h *Handler) CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	qty := 0
	for _, it := range req.Items {
		qty += it.Qty
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items), "total_qty": qty})
}
```

Every handler follows the same pattern:

```go
var req RegisterRequest
if err := c.ShouldBindJSON(&req); err != nil {
	BindError(c, err)
	return
}
// req is guaranteed valid here
```

### What the tags in each struct mean

- **`RegisterRequest`** (JSON body):
  - `username` uses the custom rule from `SetupValidator()`.
  - `age` uses `omitempty`: it may be left out, but if sent it must be 17-120.
  - `Address` is a nested struct **without** a `binding` tag. The fields inside it are still checked automatically (see [Slices, Maps & Nested Structs](#gin-validation--nested)).
- **`UserURI`** (path parameter): the `uri:"id"` tag reads `:id` from the route. The `int` type makes `abc` fail before validation (400). `gt=0` rejects `0` (422).
- **`UpdateUserRequest`** (PATCH): every field is a pointer with `omitnil`. A field that is not sent (or sent as `null`) is `nil` and skipped. A field that is sent is still checked, including `""` (see [Optional, Pointers & PATCH](#gin-validation--opsional-patch)).
- **`ListProductsQuery`** (query string): `form:"page,default=1"` gives the value `1` when `page` is missing or empty. The default value is validated too, so the rule is just `min=1` without `omitempty`.
- **`CreateOrderRequest`** (slice): `required,min=1,max=50` checks the number of items, then `dive` checks each `Item`. `Qty` uses `gte=1` without `required`, so `0` gets the message "must be 1 or greater", not "required".

### Why PATCH uses pointers

| JSON sent | `Name string` | `Name *string` | PATCH result in the template |
| --- | --- | --- | --- |
| `{}` | `""` | `nil` | `name` unchanged |
| `{"name":null}` | `""` | `nil` | `name` unchanged |
| `{"name":""}` | `""` | pointer to `""` | 422, `panjang minimal name adalah 3 karakter` |
| `{"name":"Budi"}` | `"Budi"` | pointer to `"Budi"` | `name` becomes `Budi` |

With a plain `string`, the first three rows are all `""`, so the handler cannot tell "leave it alone" from "clear it".

## `main.go`

**What it is for:** building the router and making sure `SetupValidator()` runs before the first request.

```go
package main

import (
	"log"
	"os"

	"github.com/gin-gonic/gin"
)

func newRouter(h *Handler) *gin.Engine {
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())
	r.Use(MaxBodyBytes(1<<20), Lang()) // body at most 1 MB, language per request

	r.POST("/users", h.Register)
	r.GET("/users/:id", h.GetUser)
	r.PATCH("/users/:id", h.UpdateUser)
	r.GET("/products", h.ListProducts)
	r.POST("/orders", h.CreateOrder)
	return r
}

func main() {
	SetupValidator() // before the router is built

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	r := newRouter(NewHandler(NewStore()))
	log.Fatal(r.Run(":" + port))
}
```

- `newRouter` is separate from `main` so tests can build the same router without opening a port.
- `MaxBodyBytes` and `Lang` are added before every route, so they apply to every handler.
- `SetupValidator()` is called **before** the router is built. The validator caches each struct: a struct that has already been validated does not pick up a `RegisterTagNameFunc` registered afterwards.
- The port comes from the `PORT` env var, default `8080`.

## Try it

**What it is for:** seeing the response of every flow yourself before you connect a frontend.

```bash
go run .
```

Then open another terminal. The examples below use port `8080`. The output was taken from the binary running on a different `PORT`, with the same content. The JSON is only reformatted for readability.

`curl -d` sends the header `Content-Type: application/x-www-form-urlencoded`. That is fine, because `ShouldBindJSON` always reads the body as JSON without looking at `Content-Type`.

**Successful register:**

```bash
curl -X POST localhost:8080/users -d '{"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com","age":30,"password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}'
```

Status `201`:

```json
{
  "id": 2,
  "name": "Budi Santoso",
  "username": "budi_s",
  "email": "budi@mail.com",
  "age": 30,
  "address": {
    "city": "Jakarta",
    "zip_code": "12345"
  }
}
```

**Register with many invalid values, in Indonesian:**

```bash
curl -X POST localhost:8080/users -H 'Accept-Language: id' -d '{"name":"Bu","username":"Budi!","email":"budi@","age":12,"password":"abc","address":{"city":"","zip_code":"12a"}}'
```

Status `422`:

```json
{
  "errors": {
    "address.city": "city wajib diisi",
    "address.zip_code": "zip_code harus berupa nilai numerik yang valid",
    "age": "age harus 17 atau lebih besar",
    "email": "email harus berupa alamat email yang valid",
    "name": "panjang minimal name adalah 3 karakter",
    "password": "panjang minimal password adalah 8 karakter",
    "username": "username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"
  }
}
```

Every invalid field is reported at once, nested fields (`address.city`) included. Each field gets only one message: `zip_code` `"12a"` stops at `numeric` and never reaches `len=5`.

**The same data without an `Accept-Language` header:** status `422`, the messages use the English fallback.

```json
{
  "errors": {
    "address.city": "city is a required field",
    "address.zip_code": "zip_code must be a valid numeric value",
    "age": "age must be 17 or greater",
    "email": "email must be a valid email address",
    "name": "name must be at least 3 characters in length",
    "password": "password must be at least 8 characters in length",
    "username": "username may only contain lowercase letters, numbers and _ (3-20 characters)"
  }
}
```

**Broken, empty, or oversized body:**

```bash
curl -X POST localhost:8080/users -d '{"name":'
curl -X POST localhost:8080/users -d '{"name":"Budi Santoso","role":"admin"}'
curl -X POST localhost:8080/users -d '{"age":"tiga puluh"}'
curl -X POST localhost:8080/users

# a 1,100,000-byte body
head -c 1100000 /dev/zero | tr '\0' 'a' | sed 's/^/{"name":"/; s/$/"}/' > big.json
curl -X POST localhost:8080/users --data-binary @big.json
```

| Request | Status | Body |
| --- | --- | --- |
| `{"name":` | 400 | `{"message":"JSON is incomplete"}` |
| `{"name":"Budi Santoso","role":"admin"}` | 400 | `{"message":"unknown field: \"role\""}` |
| `{"age":"tiga puluh"}` | 400 | `{"message":"age must be of type int"}` |
| no body | 400 | `{"message":"body is empty"}` |
| `big.json` | 413 | `{"message":"body must be at most 1048576 bytes"}` |

**User detail (path parameter):**

```bash
curl localhost:8080/users/2
curl localhost:8080/users/99
curl -H 'Accept-Language: id' localhost:8080/users/0
curl localhost:8080/users/abc
```

| Request | Status | Body |
| --- | --- | --- |
| `/users/2` | 200 | the newly created user Budi |
| `/users/99` | 404 | `{"message":"user not found"}` |
| `/users/0` + `id` | 422 | `{"errors":{"id":"id harus lebih besar dari 0"}}` |
| `/users/abc` | 400 | `{"message":"\"abc\" is not a number"}` |

**Partial update (PATCH):**

```bash
curl -X PATCH localhost:8080/users/2 -d '{"age":31}'
curl -X PATCH localhost:8080/users/2 -H 'Accept-Language: id' -d '{"name":"","email":"bukan-email"}'
curl -X PATCH localhost:8080/users/2 -d '{}'
```

| Request | Status | Result |
| --- | --- | --- |
| `{"age":31}` | 200 | only `age` changes to `31`, the other fields stay |
| `{"name":"","email":"bukan-email"}` + `id` | 422 | `name`: `panjang minimal name adalah 3 karakter`, `email`: `email harus berupa alamat email yang valid` |
| `{}` | 200 | nothing changes (`age` stays `31`) |

**Product list (query string):**

```bash
curl 'localhost:8080/products?q=kopi&sort=-price&per_page=1&page=2'
curl -H 'Accept-Language: id' 'localhost:8080/products?page=0&per_page=500&sort=stok'
curl 'localhost:8080/products?page=abc'
```

Result of the first request, status `200`:

```json
{
  "data": [
    {
      "id": 3,
      "name": "Kopi Hitam",
      "price": 12000
    }
  ],
  "page": 2,
  "per_page": 1,
  "sort": "-price",
  "total": 2
}
```

Two products contain "kopi". Sorted from the highest price, page 2 with 1 product per page holds Kopi Hitam.

| Request | Status | Body |
| --- | --- | --- |
| `?page=0&per_page=500&sort=stok` + `id` | 422 | `page`: `page harus 1 atau lebih besar`, `per_page`: `per_page harus 100 atau kurang`, `sort`: `sort harus berupa salah satu dari [name price -price]` |
| `?page=abc` | 400 | `{"message":"\"abc\" is not a number"}` |
| no query | 200 | 4 products sorted by name, `page` 1, `per_page` 10, `sort` `name` (from `default=`) |

`page=0` is rejected even with `default=1`, because the default is only used when the parameter is missing or empty (`?page=`).

**Order (slice of structs):**

```bash
curl -X POST localhost:8080/orders -d '{"items":[{"product_id":"P-1","qty":2},{"product_id":"P-3","qty":1}]}'
curl -X POST localhost:8080/orders -H 'Accept-Language: id' -d '{"items":[{"product_id":"P-1","qty":2},{"product_id":"","qty":500}]}'
```

| Request | Status | Body |
| --- | --- | --- |
| two valid items | 201 | `{"items":2,"total_qty":3}` |
| second item invalid + `id` | 422 | `{"errors":{"items[1].product_id":"product_id wajib diisi","items[1].qty":"qty harus 100 atau kurang"}}` |

`items[1]` is the second item, because numbering starts at 0. In the tests, `qty: 0` gives `qty harus 1 atau lebih besar`, and `"qty":"2"` (text) gives a 400 `items.qty must be of type int`.

## Tests: `main_test.go`

**What it is for:** making sure every flow still answers with the same status and JSON after you change the code, without running a server.

```go
package main

import (
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"reflect"
	"strings"
	"testing"

	"github.com/gin-gonic/gin"
)

func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	gin.DefaultWriter = io.Discard // silence request logs during tests
	SetupValidator()
	os.Exit(m.Run())
}

// do sends one request to the router through httptest (no port opened).
func do(r http.Handler, method, path, lang, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	if lang != "" {
		req.Header.Set("Accept-Language", lang)
	}
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	return w
}

// sameJSON compares two JSON documents, ignoring key order and spacing.
func sameJSON(t *testing.T, got, want string) {
	t.Helper()
	var g, w any
	if err := json.Unmarshal([]byte(got), &g); err != nil {
		t.Fatalf("response is not JSON: %q", got)
	}
	if err := json.Unmarshal([]byte(want), &w); err != nil {
		t.Fatalf("want is not JSON: %q", want)
	}
	if !reflect.DeepEqual(g, w) {
		t.Errorf("body\n got: %s\nwant: %s", got, want)
	}
}

const validUser = `{"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com",` +
	`"age":30,"password":"rahasia123","address":{"city":"Jakarta","zip_code":"12345"}}`

const badUser = `{"name":"Bu","username":"Budi!","email":"budi@","age":12,` +
	`"password":"abc","address":{"city":"","zip_code":"12a"}}`

func TestAPI(t *testing.T) {
	tests := []struct {
		name   string
		method string
		path   string
		lang   string // header Accept-Language
		body   string
		status int
		want   string
	}{
		// ---------- POST /users ----------
		{"register ok", "POST", "/users", "", validUser, 201,
			`{"id":2,"name":"Budi Santoso","username":"budi_s","email":"budi@mail.com","age":30,` +
				`"address":{"city":"Jakarta","zip_code":"12345"}}`},
		{"register invalid, id", "POST", "/users", "id", badUser, 422,
			`{"errors":{"address.city":"city wajib diisi",` +
				`"address.zip_code":"zip_code harus berupa nilai numerik yang valid",` +
				`"age":"age harus 17 atau lebih besar",` +
				`"email":"email harus berupa alamat email yang valid",` +
				`"name":"panjang minimal name adalah 3 karakter",` +
				`"password":"panjang minimal password adalah 8 karakter",` +
				`"username":"username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"}}`},
		{"register invalid, no header", "POST", "/users", "", badUser, 422,
			`{"errors":{"address.city":"city is a required field",` +
				`"address.zip_code":"zip_code must be a valid numeric value",` +
				`"age":"age must be 17 or greater",` +
				`"email":"email must be a valid email address",` +
				`"name":"name must be at least 3 characters in length",` +
				`"password":"password must be at least 8 characters in length",` +
				`"username":"username may only contain lowercase letters, numbers and _ (3-20 characters)"}}`},
		{"register empty, id browser", "POST", "/users", "id-ID,id;q=0.9,en;q=0.8", `{}`, 422,
			`{"errors":{"address.city":"city wajib diisi","address.zip_code":"zip_code wajib diisi",` +
				`"email":"email wajib diisi","name":"name wajib diisi",` +
				`"password":"password wajib diisi","username":"username wajib diisi"}}`},
		{"empty body", "POST", "/users", "", ``, 400, `{"message":"body is empty"}`},
		{"broken JSON", "POST", "/users", "", `{"name":`, 400, `{"message":"JSON is incomplete"}`},
		{"broken JSON, byte", "POST", "/users", "", `{"name":}`, 400, `{"message":"malformed JSON at byte 9"}`},
		{"unknown field", "POST", "/users", "", `{"name":"Budi Santoso","role":"admin"}`, 400,
			`{"message":"unknown field: \"role\""}`},
		{"wrong type", "POST", "/users", "", `{"age":"tiga puluh"}`, 400,
			`{"message":"age must be of type int"}`},
		{"not an object", "POST", "/users", "", `[1,2]`, 400,
			`{"message":"body must be a JSON object"}`},
		{"body > 1 MB", "POST", "/users", "", `{"name":"` + strings.Repeat("a", 1<<20) + `"}`, 413,
			`{"message":"body must be at most 1048576 bytes"}`},

		// ---------- GET /users/:id ----------
		{"get ok", "GET", "/users/1", "", ``, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"get missing", "GET", "/users/99", "", ``, 404, `{"message":"user not found"}`},
		{"get id 0", "GET", "/users/0", "id", ``, 422, `{"errors":{"id":"id harus lebih besar dari 0"}}`},
		{"get id letters", "GET", "/users/abc", "", ``, 400, `{"message":"\"abc\" is not a number"}`},

		// ---------- PATCH /users/:id ----------
		{"patch empty", "PATCH", "/users/1", "", `{}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch age only", "PATCH", "/users/1", "", `{"age":31}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":31,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch null = unchanged", "PATCH", "/users/1", "", `{"name":null}`, 200,
			`{"id":1,"name":"Andi","username":"andi","email":"andi@mail.com","age":25,` +
				`"address":{"city":"Bandung","zip_code":"40111"}}`},
		{"patch invalid values", "PATCH", "/users/1", "id", `{"name":"","email":"bukan-email"}`, 422,
			`{"errors":{"email":"email harus berupa alamat email yang valid",` +
				`"name":"panjang minimal name adalah 3 karakter"}}`},
		{"patch missing", "PATCH", "/users/99", "", `{"age":40}`, 404, `{"message":"user not found"}`},

		// ---------- GET /products ----------
		{"list default", "GET", "/products", "", ``, 200,
			`{"data":[{"id":3,"name":"Kopi Hitam","price":12000},{"id":1,"name":"Kopi Susu","price":18000},` +
				`{"id":4,"name":"Roti Bakar","price":20000},{"id":2,"name":"Teh Tarik","price":15000}],` +
				`"page":1,"per_page":10,"sort":"name","total":4}`},
		{"list filter + sort + page", "GET", "/products?q=kopi&sort=-price&per_page=1&page=2", "", ``, 200,
			`{"data":[{"id":3,"name":"Kopi Hitam","price":12000}],"page":2,"per_page":1,"sort":"-price","total":2}`},
		{"list invalid query", "GET", "/products?page=0&per_page=500&sort=stok", "id", ``, 422,
			`{"errors":{"page":"page harus 1 atau lebih besar","per_page":"per_page harus 100 atau kurang",` +
				`"sort":"sort harus berupa salah satu dari [name price -price]"}}`},
		{"list page letters", "GET", "/products?page=abc", "", ``, 400, `{"message":"\"abc\" is not a number"}`},

		// ---------- POST /orders ----------
		{"order ok", "POST", "/orders", "", `{"items":[{"product_id":"P-1","qty":2},{"product_id":"P-3","qty":1}]}`, 201,
			`{"items":2,"total_qty":3}`},
		{"order invalid item", "POST", "/orders", "id", `{"items":[{"product_id":"P-1","qty":2},{"product_id":"","qty":500}]}`, 422,
			`{"errors":{"items[1].product_id":"product_id wajib diisi","items[1].qty":"qty harus 100 atau kurang"}}`},
		{"order empty items", "POST", "/orders", "id", `{"items":[]}`, 422,
			`{"errors":{"items":"items harus berisi minimal 1 item"}}`},
		{"order without items", "POST", "/orders", "", `{}`, 422, `{"errors":{"items":"items is a required field"}}`},
		{"order qty 0", "POST", "/orders", "id", `{"items":[{"product_id":"P-1","qty":0}]}`, 422,
			`{"errors":{"items[0].qty":"qty harus 1 atau lebih besar"}}`},
		{"order qty as text", "POST", "/orders", "", `{"items":[{"product_id":"P-1","qty":"2"}]}`, 400,
			`{"message":"items.qty must be of type int"}`},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			r := newRouter(NewHandler(NewStore())) // the same starting data for every case
			w := do(r, tt.method, tt.path, tt.lang, tt.body)
			if w.Code != tt.status {
				t.Fatalf("status = %d, want %d (body %s)", w.Code, tt.status, w.Body)
			}
			sameJSON(t, w.Body.String(), tt.want)
		})
	}
}

// TestUserFlow: create → get → patch → get, on one shared store.
func TestUserFlow(t *testing.T) {
	r := newRouter(NewHandler(NewStore()))

	if w := do(r, "POST", "/users", "", validUser); w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body)
	}
	if w := do(r, "PATCH", "/users/2", "", `{"email":"budi.s@mail.com"}`); w.Code != 200 {
		t.Fatalf("patch: %d %s", w.Code, w.Body)
	}
	w := do(r, "GET", "/users/2", "", "")
	sameJSON(t, w.Body.String(),
		`{"id":2,"name":"Budi Santoso","username":"budi_s","email":"budi.s@mail.com","age":30,`+
			`"address":{"city":"Jakarta","zip_code":"12345"}}`)
}

func TestTranslator(t *testing.T) {
	tests := []struct {
		header string
		want   string // locale that is used
	}{
		{"id", "id"},
		{"ID", "id"},
		{"id-ID,id;q=0.9,en;q=0.8", "id"},
		{"en", "en"},
		{"", "en"},
		{"fr-FR", "en"},
		{"fr-FR,fr;q=0.9,id;q=0.8", "id"},
	}
	for _, tt := range tests {
		if got := translatorFor(tt.header).Locale(); got != tt.want {
			t.Errorf("Accept-Language %q: locale %q, want %q", tt.header, got, tt.want)
		}
	}
}
```

How it works:

- **`TestMain`** runs once before all tests: it silences Gin's log and calls `SetupValidator()`, just like `main`.
- **`do`** sends a request to the router through `httptest.NewRecorder` and `r.ServeHTTP`. No port is opened.
- **`sameJSON`** compares JSON without caring about key order, so `want` can be written in any order.
- **`TestAPI`** is the table test. Each row holds a request and the expected response. Each case uses a fresh `NewStore()`, so the results do not depend on order.
- **`TestUserFlow`** tests a chained flow on one store: create, then PATCH the email, then GET to make sure the change was saved.
- **`TestTranslator`** tests choosing the language from the header.

Run it:

```bash
go test ./...
```

```text
ok  	toko-api	0.014s
```

Summary of the cases in `TestAPI`:

| Endpoint | Case | Status |
| --- | --- | --- |
| `POST /users` | valid data | 201 |
| `POST /users` | many invalid fields, `id` / no header | 422 |
| `POST /users` | `{}` from an Indonesian browser | 422 |
| `POST /users` | empty body, incomplete JSON, broken JSON, unknown field, wrong type, array | 400 |
| `POST /users` | body over 1 MB | 413 |
| `GET /users/:id` | exists / missing | 200 / 404 |
| `GET /users/:id` | `0` / `abc` | 422 / 400 |
| `PATCH /users/:id` | `{}`, one field, `null` | 200 |
| `PATCH /users/:id` | invalid values / missing user | 422 / 404 |
| `GET /products` | defaults, filter + sort + page | 200 |
| `GET /products` | rules broken / `page=abc` | 422 / 400 |
| `POST /orders` | valid | 201 |
| `POST /orders` | invalid item, `[]`, no `items`, `qty` 0 | 422 |
| `POST /orders` | `qty` as text | 400 |

## Adding rules and endpoints

**What it is for:** the project grows and needs a new format (phone number, voucher code) or a new endpoint.

### A new rule

Add it at the end of `SetupValidator()`. Here is an Indonesian mobile number rule, plus a replacement for the built-in `required` sentence:

```go
// in SetupValidator(), after the username rule
must(v.RegisterValidation("phone_id", validPhoneID))
must(addMessage(v, "phone_id", Msg{
	EN: "{0} must be an Indonesian mobile number, e.g. 081234567890",
	ID: "{0} harus nomor HP Indonesia, contoh 081234567890",
}))

// replace the built-in required sentence
must(addMessage(v, "required", Msg{
	EN: "{0} must not be empty",
	ID: "{0} tidak boleh kosong",
}))
```

```go
// outside SetupValidator()
var phoneRe = regexp.MustCompile(`^08[0-9]{8,11}$`)

func validPhoneID(fl validator.FieldLevel) bool {
	return phoneRe.MatchString(fl.Field().String())
}
```

Then use it in any struct:

```go
type ContactRequest struct {
	Name  string `json:"name" binding:"required"`
	Phone string `json:"phone" binding:"required,phone_id"`
}
```

Test results with `{"name":"","phone":"12345"}`:

| Language | Status | `errors` |
| --- | --- | --- |
| `id` | 422 | `name`: `name tidak boleh kosong`, `phone`: `phone harus nomor HP Indonesia, contoh 081234567890` |
| `en` | 422 | `name`: `name must not be empty`, `phone`: `phone must be an Indonesian mobile number, e.g. 081234567890` |

With `{"name":"Andi","phone":"081234567890"}` the result is 201.

Rules that compare several fields at once (struct level), aliases, and custom types are covered in [Custom Rules](#gin-validation--custom).

### A new endpoint

1. Write the request struct in `handler.go` with `json`/`form`/`uri` and `binding` tags.
2. Write the handler: `if err := c.ShouldBindJSON(&req); err != nil { BindError(c, err); return }` (or `ShouldBindQuery` / `ShouldBindUri`).
3. Register the route in `newRouter`.
4. Add rows to `TestAPI`: at least one success case, one 422 case, and one 400 case.

## Pitfalls

**What it is for:** a list of mistakes already tested in this template, so they don't happen again in a real project.

- **Missing `&` in `c.ShouldBindJSON(req)`.** The result is always 500 `{"message":"internal server error"}`, even for valid JSON, because `encoding/json` cannot fill a struct that is not a pointer (`*json.InvalidUnmarshalError`). `BindError` logs it through `c.Error(err)`.
- **The `validate` tag is ignored.** Gin's validator only reads the `binding` tag. A struct with `validate:"required"` lets `{}` through without an error (tested).
- **`required` on a struct field has no effect.** With `Address Address \`binding:"required"\``, the body `{}` only produces `address.city` and `address.zip_code`, not `address`. If the whole object must be sent, use a pointer: `Address *Address \`binding:"required"\`` produces `address is a required field`.
- **An array body does not use `ValidationErrors`.** `ShouldBindJSON(&items)` with `items []Item` returns a `binding.SliceValidationError`, so `BindError` answers 400 `invalid input`. The number in its message is misleading too: when the second item is wrong it says `[0]: ...`, because Gin numbers the collected errors, not the item positions. Wrap the array in a struct like `CreateOrderRequest`.
- **A type error inside a slice does not name the item number.** `{"items":[{"product_id":"P-1","qty":"2"}]}` gives `items.qty must be of type int`, without `[0]`.
- **`required` rejects `0`.** That is why `Qty` uses only `gte=1`. When `0` is a valid value (stock, discount), use a pointer + `required` ([Optional, Pointers & PATCH](#gin-validation--opsional-patch)).
- **`SetupValidator()` must run before the first request.** Field names (`RegisterTagNameFunc`) are cached per struct the first time that struct is validated. That is why `SetupValidator()` sits at the start of `main` and in `TestMain`.
- **`Lang()` is required.** Without that middleware, `c.MustGet("trans")` in `BindError` panics and the client gets a 500.
- **Format validation is not business validation.** The validator only checks the shape of the data. "Email already registered" or "enough stock" is checked in the service, because it needs the database.
