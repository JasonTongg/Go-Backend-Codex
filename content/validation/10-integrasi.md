Bab ini menunjukkan cara memasang validator di aplikasi sungguhan, baik dengan `net/http` bawaan Go maupun framework Gin, Echo, dan Fiber.

Polanya sama di semua framework:

```text
baca body JSON → validasi → gagal? balas daftar error per field
                          → lolos? lanjut ke service
```

## Kumpulkan setup di satu package

Semua pengaturan validator (nama JSON, aturan sendiri, alias, terjemahan) sebaiknya ditaruh di **satu tempat**. Dengan begitu semua handler memakai validator yang sama, dan validator cukup dibuat sekali (lihat bab Pengantar & Setup).

Simpan sebagai `validation/validation.go`. Kode ini lengkap dan bisa langsung dipakai, termasuk aturan `username` dari bab Alias & Custom Validation:

```go
package validation

import (
	"errors"
	"reflect"
	"regexp"
	"strings"

	"github.com/go-playground/locales/id"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	id_translations "github.com/go-playground/validator/v10/translations/id"
)

var (
	V     *validator.Validate
	trans ut.Translator
)

// aturan username: huruf kecil, angka, dan _, panjang 3-20 (dari bab Alias & Custom Validation)
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func ValidUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

// JSONTagName membuat nama field di error mengikuti tag json.
func JSONTagName(f reflect.StructField) string {
	name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	if name == "-" {
		return ""
	}
	return name
}

func init() {
	V = validator.New(validator.WithRequiredStructEnabled())

	V.RegisterTagNameFunc(JSONTagName)
	V.RegisterValidation("username", ValidUsername)
	V.RegisterAlias("password", "required,min=8,max=72")

	uni := ut.New(id.New(), id.New())
	trans, _ = uni.GetTranslator("id")
	id_translations.RegisterDefaultTranslations(V, trans)

	// aturan buatan sendiri belum punya kalimat terjemahan, jadi didaftarkan manual
	V.RegisterTranslation("username", trans,
		func(ut ut.Translator) error {
			return ut.Add("username", "{0} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)", true)
		},
		func(ut ut.Translator, fe validator.FieldError) string {
			msg, _ := ut.T("username", fe.Field())
			return msg
		},
	)

	// alias juga butuh kalimat sendiri, lihat penjelasan di bawah
	V.RegisterTranslation("password", trans,
		func(ut ut.Translator) error {
			return ut.Add("password", "{0} wajib diisi, 8-72 karakter", true)
		},
		func(ut ut.Translator, fe validator.FieldError) string {
			msg, _ := ut.T("password", fe.Field())
			return msg
		},
	)
}

// Errors mengubah error validasi menjadi map field → pesan.
func Errors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		ns := fe.Namespace()
		if i := strings.IndexByte(ns, '.'); i >= 0 {
			ns = ns[i+1:] // buang nama struct
		}
		out[ns] = fe.Translate(trans)
	}
	return out
}
```

Isi package ini:

- `ValidUsername` dan `JSONTagName` ditulis sebagai fungsi biasa (bukan di dalam `init()`), dan diawali huruf besar supaya bisa dipakai dari package lain. Contohnya untuk Gin di bawah.
- `init()` jalan otomatis sekali saat program mulai. Di dalamnya validator dibuat, lalu semua pengaturan didaftarkan.
- `RegisterTranslation("username", ...)` perlu karena terjemahan bawaan hanya untuk tag bawaan. Tanpa ini, error `username` keluar sebagai pesan teknis `Key: '...' Error:Field validation for 'username' failed on the 'username' tag`.
- `RegisterTranslation("password", ...)` perlu untuk alias. Tanpa ini, alias `password` yang gagal di `required` (password kosong) juga keluar sebagai pesan teknis. Kalimat bawaan hanya terpakai otomatis kalau yang gagal adalah tag ukuran seperti `min` atau `max` (lihat bab Pesan Error & Terjemahan).
- `V` adalah validator yang dipakai semua handler (`validation.V`).
- `Errors(err)` mengubah error validasi menjadi map `field → pesan` dalam bahasa Indonesia. Nama struct di depan jalur field dibuang, jadi `CreateUserRequest.email` menjadi `email`.

Contoh hasil `validation.Errors` untuk data yang salah:

```go
type CreateUserRequest struct {
	Username string `json:"username" validate:"required,username"`
	Email    string `json:"email"    validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

err := validation.V.Struct(CreateUserRequest{Username: "Jason!", Email: "jo@", Password: "abc"})
fmt.Println(validation.Errors(err))
```

```text
map[email:email harus berupa alamat email yang valid password:password wajib diisi, 8-72 karakter username:username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)]
```

## net/http (bawaan Go)

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func (h *Handler) CreateUser(w http.ResponseWriter, r *http.Request) {
	var req CreateUserRequest

	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"message": "body tidak valid"})
		return
	}

	if err := validation.V.StructCtx(r.Context(), req); err != nil {
		writeJSON(w, http.StatusUnprocessableEntity, map[string]any{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
		return
	}

	// lanjut ke service
}
```

Langkah di handler ini:

1. **Baca body JSON** ke struct `req`. Dua pengaman tambahan:
   - `http.MaxBytesReader(w, r.Body, 1<<20)` membatasi ukuran body maksimal 1 MB (`1<<20` = 1.048.576 byte), supaya server tidak dibanjiri body raksasa.
   - `dec.DisallowUnknownFields()` menolak JSON yang berisi field yang tidak ada di struct.
2. Kalau JSON-nya rusak, balas **400**.
3. **Validasi** dengan `StructCtx`. Kalau gagal, balas **422** beserta daftar error dari `validation.Errors`.
4. Kalau lolos, lanjut ke service.

Supaya tidak menulis ulang langkah 1 dan 3 di setiap handler, bisa dibungkus jadi helper generik. `[T any]` artinya fungsi ini bisa dipakai untuk struct request apa saja:

```go
func DecodeAndValidate[T any](r *http.Request) (T, error) {
	var v T
	if err := json.NewDecoder(r.Body).Decode(&v); err != nil {
		return v, err
	}
	return v, validation.V.StructCtx(r.Context(), v)
}
```

## Gin

Gin sudah memakai validator v10 di dalamnya. Bedanya, nama tag-nya **`binding`**, bukan `validate`.

```go
type LoginRequest struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8"`
}

func Login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}
}
```

Hal yang perlu diketahui:

- **Pakai `ShouldBind...`, bukan `Bind...`.** `ShouldBindJSON` mengembalikan error dan kita yang memutuskan balasannya. `BindJSON` (tanpa "Should") langsung membalas 400 sendiri dan sulit diatur.
- **Error dari `ShouldBindJSON` ada dua kemungkinan:** error karena JSON-nya rusak, **atau** `ValidationErrors` karena gagal validasi. `errors.As` bisa membedakannya (lihat bab Error Handling).
- **Mendaftarkan aturan sendiri ke validator milik Gin:** ambil validator-nya lewat `binding.Validator.Engine()`, lalu daftarkan seperti biasa:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	v.RegisterValidation("username", validation.ValidUsername)
	v.RegisterTagNameFunc(validation.JSONTagName)
}
```

## Echo

Echo tidak membawa validator sendiri. Kita perlu memasangnya lewat interface `echo.Validator`, yaitu cukup membuat struct yang punya method `Validate`:

```go
type EchoValidator struct{ v *validator.Validate }

func (ev *EchoValidator) Validate(i interface{}) error {
	return ev.v.Struct(i)
}

e := echo.New()
e.Validator = &EchoValidator{v: validation.V}

func Create(c echo.Context) error {
	var req CreateUserRequest
	if err := c.Bind(&req); err != nil {
		return echo.NewHTTPError(http.StatusBadRequest, "body tidak valid")
	}
	if err := c.Validate(&req); err != nil {
		return c.JSON(http.StatusUnprocessableEntity, map[string]any{"errors": validation.Errors(err)})
	}
	return c.NoContent(http.StatusCreated)
}
```

Setelah dipasang di `e.Validator`, kita bisa memanggil `c.Validate(&req)` di handler mana pun.

## Fiber

Sama seperti `net/http`: baca body dulu (`BodyParser`), lalu panggil validator sendiri.

```go
func Create(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "body tidak valid"})
	}
	if err := validation.V.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{"errors": validation.Errors(err)})
	}
	return c.SendStatus(fiber.StatusCreated)
}
```

## Validasi query string dan path parameter

Data dari URL (misalnya `/products?page=2&sort=name`) juga bisa dibaca ke struct. Ada dua tag yang bekerja bersama:

- tag `form` (Gin) atau `query` (Echo): menentukan **nama parameter** di URL yang dibaca ke field itu
- tag `validate` atau `binding`: **aturan** untuk field itu

```go
type ListQuery struct {
	Page    int    `form:"page" binding:"omitempty,min=1"`
	PerPage int    `form:"per_page" binding:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" binding:"omitempty,oneof=name created_at -created_at"`
}
```

Contohnya `/products?page=2&per_page=20&sort=-created_at`: `page` masuk ke `Page`, `per_page` ke `PerPage`, dan `sort` ke `Sort`. Lalu masing-masing dicek dengan aturan di `binding`.

Untuk satu path parameter saja (misalnya `id` di `/users/{id}`), tidak perlu struct. `validate.Var(id, "required,uuid4")` sudah cukup.

## Rapikan input sebelum divalidasi

Validator hanya **memeriksa**, tidak mengubah data. Contohnya `"  budi@example.com "` (ada spasi di depan dan belakang) akan gagal di aturan `email` karena spasinya. Jadi bersihkan dulu sebelum validasi:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

Kode ini bisa ditaruh di method `Normalize()` pada struct request, lalu dipanggil sebelum `validate.Struct`.

## Pisahkan struct request dari model database

```go
type CreateUserRequest struct { /* tag json + validate */ }
type UpdateUserRequest struct { /* field pointer, omitempty */ }
type User struct { /* tag gorm/db */ }
```

Alasannya:

- **Aturan create dan update biasanya berbeda.** Saat create, banyak field wajib. Saat update, user boleh mengirim sebagian field saja (makanya pakai pointer dan `omitempty`).
- **Tag tidak tercampur.** Tag validasi (`json`, `validate`) ada di struct request, tag database (`gorm`, `db`) ada di model. Masing-masing lebih mudah dibaca.

**Gampangnya:** buat satu package validasi, pakai di semua handler, rapikan input dulu, lalu balas 400 untuk JSON rusak dan 422 untuk gagal validasi.
