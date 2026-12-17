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

Gin sudah memakai validator v10 di dalamnya. Ada dua bedanya dengan bagian sebelumnya:

- Nama tag-nya **`binding`**, bukan `validate`.
- `c.ShouldBindJSON(&req)` membaca body JSON **dan** langsung memvalidasinya. Tidak ada langkah `validate.Struct` terpisah.

```go
type LoginRequest struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8"`
}

func Login(c *gin.Context) {
	var req LoginRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "body tidak valid"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}

	// lanjut ke service
}
```

Hal yang perlu diketahui:

- **Pakai `ShouldBind...`, bukan `Bind...`.** `ShouldBindJSON` mengembalikan error dan kita yang memutuskan balasannya. `BindJSON` (tanpa "Should") langsung memanggil `c.AbortWithError(400, err)`, jadi status 400 sudah terkunci. Kalau setelah itu kita memanggil `c.JSON(422, ...)`, status-nya tetap 400 dan Gin mencetak `[WARNING] Headers were already written. Wanted to override status code 400 with 422`.
- **Error dari `ShouldBindJSON` ada dua kemungkinan:** error karena JSON-nya rusak (misalnya `unexpected EOF`, atau `EOF` untuk body kosong), **atau** `validator.ValidationErrors` karena gagal validasi. `errors.As` membedakannya: yang pertama dibalas 400, yang kedua 422 (lihat bab Error Handling).
- **Gin tidak menolak field yang tidak dikenal.** `{"email":"jo@mail.com","password":"rahasia123","role":"admin"}` tetap lolos. Kalau ingin ditolak seperti `DisallowUnknownFields` di `net/http`, set `binding.EnableDecoderDisallowUnknownFields = true` sekali di `main`. Pengaturan ini berlaku untuk semua `ShouldBindJSON`.
- **Gin tidak membatasi ukuran body.** Kalau perlu, pasang `c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, 1<<20)` sebelum `ShouldBindJSON`. Body yang terlalu besar menjadi error JSON biasa (400).

### Validator Gin bukan `validation.V`

Gin membuat validator-nya **sendiri** (`validator.New()` lalu `SetTagName("binding")`). Validator ini tidak tahu apa pun soal pengaturan di package `validation`: tidak ada nama JSON, aturan `username`, alias `password`, atau terjemahan.

Contohnya, handler `Login` di atas dengan `{"email":"jo@","password":"abc"}` membalas 422 seperti ini:

```json
{
  "errors": {
    "Email": "Key: 'LoginRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag",
    "Password": "Key: 'LoginRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"
  }
}
```

Nama field-nya `Email` (bukan `email`) dan pesannya teknis. `validation.Errors` memang menerjemahkan, tapi kalimat terjemahan hanya terdaftar di `validation.V`, sedangkan error ini dibuat oleh validator milik Gin.

Ada tiga cara memakai pengaturan sendiri di Gin:

| Cara | Tag di struct | Aturan & alias sendiri | Pesan terjemahan |
| --- | --- | --- | --- |
| 1. Daftarkan ke validator Gin | `binding` | harus didaftarkan ulang | tidak (pesan teknis) |
| 2. Ganti nama tag validator Gin | `validate` | harus didaftarkan ulang | tidak (pesan teknis) |
| 3. Pasang `validation.V` ke Gin | `validate` | ikut semua | ya |

**Cara 1: daftarkan ke validator Gin.** Ambil validator-nya lewat `binding.Validator.Engine()`, lalu daftarkan seperti biasa:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	v.RegisterValidation("username", validation.ValidUsername)
	v.RegisterTagNameFunc(validation.JSONTagName)
}
```

Setelah ini nama field di error menjadi `email` dan tag `binding:"username"` bisa dipakai. Tapi pesannya tetap teknis, misalnya `Key: 'SignupRequest.email' Error:Field validation for 'email' failed on the 'email' tag`. Kalau ingin pesan terjemahan, semua `RegisterTranslation` juga harus diulang untuk validator ini.

**Cara 2: ganti nama tag.** `v.SetTagName("validate")` pada validator yang sama membuat Gin membaca tag `validate`. Hati-hati: aturan dan alias dari `validation.V` tetap tidak ada di sini. Struct `CreateUserRequest` (yang memakai `validate:"password"`) langsung **panic** saat request pertama: `Undefined validation function 'password' on field 'Password'`. Dengan `gin.Default()`, middleware Recovery mengubahnya jadi 500.

**Pasang sekali di awal program.** Cara 1 dan 2 harus jalan di `main` sebelum request pertama. Validator menyimpan cache per struct. Kalau sebuah struct sudah pernah divalidasi, `RegisterTagNameFunc` dan `SetTagName` yang dipanggil sesudahnya tidak berlaku untuk struct itu (sudah dites: nama field tetap `Email`).

### Cara 3 (disarankan): pakai `validation.V` di Gin

Gin memanggil validator lewat variabel `binding.Validator`, yang bertipe interface `binding.StructValidator` dengan dua method: `ValidateStruct(any) error` dan `Engine() any`. Kita cukup membuat struct kecil yang meneruskan panggilan itu ke `validation.V`. Simpan sebagai `validation/gin.go`:

```go
package validation

import "reflect"

// GinValidator membuat ShouldBind... di Gin memakai V:
// tag validate, aturan sendiri, alias, dan terjemahan dari package ini.
type GinValidator struct{}

func (GinValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map atau array: tidak divalidasi
	}
	return V.Struct(obj)
}

func (GinValidator) Engine() any { return V }
```

- `ValidateStruct` dipanggil Gin setelah JSON dibaca. Isinya hanya `V.Struct(obj)`, jadi hasilnya sama persis dengan memanggil `validation.V.Struct` sendiri.
- Aturan dari interface Gin: kalau yang di-bind bukan struct (misalnya `map[string]any`), validasi dilewati dan hasilnya `nil`. Karena itu ada pengecekan `reflect` di awal.
- `Engine()` mengembalikan `V`. Kode lain yang memanggil `binding.Validator.Engine()` (cara 1) sekarang ikut mendaftarkan ke `V`.

Lalu pasang di `main`, **sebelum** route dibuat:

```go
func main() {
	binding.Validator = validation.GinValidator{}     // ShouldBind... memakai validation.V
	binding.EnableDecoderDisallowUnknownFields = true // tolak field yang tidak dikenal

	router := gin.Default()
	router.POST("/users", CreateUser)
	router.Run(":8080")
}
```

Sekarang struct request memakai tag `validate`, sama seperti di `net/http`:

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func CreateUser(c *gin.Context) {
	var req CreateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "body tidak valid"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
		return
	}

	// lanjut ke service
	c.Status(http.StatusCreated)
}
```

Dengan `{"name":"","email":"jo@","password":"abc"}` hasilnya 422:

```json
{
  "errors": {
    "email": "email harus berupa alamat email yang valid",
    "name": "name wajib diisi",
    "password": "password wajib diisi, 8-72 karakter"
  },
  "message": "validation failed"
}
```

Nama field mengikuti tag `json`, aturan `password` dikenali, dan pesannya bahasa Indonesia.

**Jebakan:** setelah `binding.Validator` diganti, tag `binding:"..."` **diabaikan**. Struct `LoginRequest` di awal bagian ini akan meloloskan `{"email":"jo@","password":"abc"}` tanpa error. Jadi ganti semua tag `binding` menjadi `validate`.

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

Data dari URL (misalnya `/products?page=2&sort=name`) juga bisa dibaca ke struct dengan `c.ShouldBindQuery`. Ada dua tag yang bekerja bersama:

- tag `form`: menentukan **nama parameter** di URL yang dibaca ke field itu
- tag `validate` (karena sudah memasang `GinValidator`; tanpa itu tag-nya `binding`): **aturan** untuk field itu

```go
type ListQuery struct {
	Page    int    `form:"page" json:"page" validate:"omitempty,min=1"`
	PerPage int    `form:"per_page" json:"per_page" validate:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" json:"sort" validate:"omitempty,oneof=name created_at -created_at"`
}

func ListProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		var verrs validator.ValidationErrors
		if !errors.As(err, &verrs) {
			c.JSON(http.StatusBadRequest, gin.H{"message": "query tidak valid"})
			return
		}
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": validation.Errors(err)})
		return
	}
	c.JSON(http.StatusOK, q)
}
```

Contohnya `/products?page=2&per_page=20&sort=-created_at`: `page` masuk ke `Page`, `per_page` ke `PerPage`, dan `sort` ke `Sort`. Lalu masing-masing dicek dengan aturan di `validate`.

Tag `json` ikut ditulis supaya nama field di pesan error sama dengan nama parameternya. `JSONTagName` membaca tag `json`, bukan `form`. Tanpa tag `json`, error-nya keluar sebagai `PerPage`.

Hasil tes:

| URL | Status | Isi response |
| --- | --- | --- |
| `?page=2&per_page=20&sort=-created_at` | 200 | `{"page":2,"per_page":20,"sort":"-created_at"}` |
| `?page=0&per_page=500&sort=price` | 422 | `per_page harus 100 atau kurang`, `sort harus berupa salah satu dari [name created_at -created_at]` |
| `?page=abc` | 400 | `query tidak valid` (`abc` gagal diubah jadi angka, bukan error validasi) |

`page=0` lolos karena `omitempty`: angka `0` dianggap kosong.

Untuk satu path parameter saja (misalnya `id` di `/users/:id`), tidak perlu struct. Ambil dengan `c.Param`, lalu cek dengan `validation.V.Var`:

```go
func GetUser(c *gin.Context) {
	id := c.Param("id")
	if err := validation.V.Var(id, "required,uuid4"); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "user tidak ditemukan"})
		return
	}

	// lanjut ke service
}
```

## Rapikan input sebelum divalidasi

Validator hanya **memeriksa**, tidak mengubah data. Contohnya `"  budi@example.com "` (ada spasi di depan dan belakang) akan gagal di aturan `email` karena spasinya. Jadi bersihkan dulu sebelum validasi:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

Di Gin ada masalah: `ShouldBindJSON` membaca **dan** memvalidasi sekaligus, jadi tidak ada celah untuk merapikan input di antaranya. Dengan `GinValidator` biasa, `{"email":"  budi@example.com "}` langsung gagal dengan `email harus berupa alamat email yang valid`.

Solusinya, taruh kode di atas di method `Normalize()` pada struct request, lalu minta `GinValidator` memanggilnya sebelum validasi. Tambahkan tiga baris di `validation/gin.go`:

```go
func (GinValidator) ValidateStruct(obj any) error {
	if reflect.Indirect(reflect.ValueOf(obj)).Kind() != reflect.Struct {
		return nil // map atau array: tidak divalidasi
	}
	if n, ok := obj.(interface{ Normalize() }); ok {
		n.Normalize() // rapikan input dulu, baru divalidasi
	}
	return V.Struct(obj)
}
```

```go
type CreateUserRequest struct {
	Name  string `json:"name" validate:"required,max=100"`
	Email string `json:"email" validate:"required,email"`
}

// Normalize memakai pointer receiver, supaya perubahannya tersimpan di req.
func (r *CreateUserRequest) Normalize() {
	r.Email = strings.ToLower(strings.TrimSpace(r.Email))
	r.Name = strings.TrimSpace(r.Name)
}
```

Sekarang `{"name":"  Budi ","email":"  Budi@Example.com "}` lolos validasi, dan `req` berisi `Name: "Budi"`, `Email: "budi@example.com"`.

- Ini jalan karena Gin meneruskan pointer yang sama (`&req`) ke `ValidateStruct`. Jadi `Normalize` mengubah `req` milik handler.
- Struct yang tidak punya method `Normalize` tetap divalidasi seperti biasa.

## Pisahkan struct request dari model database

```go
type CreateUserRequest struct { /* tag json + validate */ }
type UpdateUserRequest struct { /* field pointer, omitempty */ }
type User struct { /* tag gorm/db */ }
```

Alasannya:

- **Aturan create dan update biasanya berbeda.** Saat create, banyak field wajib. Saat update, user boleh mengirim sebagian field saja (makanya pakai pointer dan `omitempty`).
- **Tag tidak tercampur.** Tag validasi (`json`, `validate`) ada di struct request, tag database (`gorm`, `db`) ada di model. Masing-masing lebih mudah dibaca.

**Gampangnya:** buat satu package validasi, pasang ke Gin lewat `binding.Validator = validation.GinValidator{}`, tulis aturan di tag `validate`, rapikan input lewat `Normalize()`, lalu balas 400 untuk JSON rusak dan 422 untuk gagal validasi.
