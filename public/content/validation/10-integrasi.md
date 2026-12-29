Bab ini menunjukkan cara memasang validator di aplikasi Fiber v2 (`github.com/gofiber/fiber/v2`): package setup bersama, handler dengan `BodyParser` dan `validation.V.Struct`, membedakan body rusak dan gagal validasi, helper dan `ErrorHandler` terpusat, batas ukuran body, query string, path parameter, sampai merapikan input.

**Kegunaan:** setiap endpoint yang menerima input dari client, misalnya daftar akun, login, checkout, atau filter daftar produk. Semua memakai pola yang sama:

```text
baca body JSON → validasi → gagal? balas daftar error per field
                          → lolos? lanjut ke service
```

```anim
{
  "title": "Pola setiap endpoint: validasi, lalu balas error atau lanjut",
  "layout": "graph",
  "nodes": [
    {"id": "body", "label": "baca body JSON"},
    {"id": "v", "label": "lolos validasi?", "kind": "decision"},
    {"id": "bad", "label": "daftar error per field", "kind": "end"},
    {"id": "svc", "label": "service"}
  ],
  "edges": [
    {"from": "body", "to": "v"},
    {"from": "v", "to": "bad", "label": "gagal"},
    {"from": "v", "to": "svc", "label": "lolos"}
  ],
  "steps": [
    {"nodes": ["body", "v"], "edges": ["body>v"], "token": {"edge": "body>v", "label": "JSON"}, "text": "Handler membaca body JSON, lalu memvalidasinya."},
    {"nodes": ["bad"], "edges": ["v>bad"], "token": {"edge": "v>bad", "label": "errors"}, "text": "Gagal: balas daftar error per field."},
    {"nodes": ["svc"], "edges": ["v>svc"], "token": {"edge": "v>svc", "label": "OK"}, "text": "Lolos: lanjut ke service."}
  ]
}
```

## Kumpulkan setup di satu package

**Kegunaan:** aplikasi dengan banyak handler yang semuanya harus memakai aturan, nama field, dan pesan error yang sama.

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

- `ValidUsername` dan `JSONTagName` ditulis sebagai fungsi biasa (bukan di dalam `init()`), dan diawali huruf besar supaya bisa dipakai dari package lain, misalnya dari unit test.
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

## Handler Fiber: `BodyParser` lalu `V.Struct`

**Kegunaan:** endpoint yang menerima body JSON, misalnya `POST /register` atau `POST /users`.

Fiber v2 tidak membawa validator. `c.BodyParser(&req)` hanya **membaca** body ke struct. Validasinya kita panggil sendiri dengan `validation.V.Struct`, jadi tag-nya tetap `validate`.

```go
type CreateUserRequest struct {
	Name     string `json:"name" validate:"required,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Password string `json:"password" validate:"password"`
}

func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"message": "body tidak valid"})
	}

	if err := validation.V.Struct(req); err != nil {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"message": "validation failed",
			"errors":  validation.Errors(err),
		})
	}

	// lanjut ke service
	return c.SendStatus(fiber.StatusCreated)
}
```

Langkah di handler ini:

1. **Baca body** ke struct `req` dengan `BodyParser`. Selalu kirim pointer (`&req`).
2. Kalau body tidak bisa dibaca, balas **400**.
3. **Validasi** dengan `validation.V.Struct`. Kalau gagal, balas **422** beserta daftar error dari `validation.Errors`.
4. Kalau lolos, lanjut ke service.

```anim
{
  "title": "Langkah di handler CreateUser: BodyParser, lalu V.Struct",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "body JSON"},
    {"id": "bp", "label": "`BodyParser(&req)`", "sub": "baca body"},
    {"id": "vs", "label": "`validation.V.Struct`", "sub": "validasi"},
    {"id": "svc", "label": "service"}
  ],
  "edges": [
    {"from": "req", "to": "bp"},
    {"from": "bp", "to": "vs"},
    {"from": "vs", "to": "svc"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>bp"], "token": {"edge": "req>bp", "label": "body"}, "text": "Request masuk dengan body JSON, misalnya ke `POST /users`."},
    {"nodes": ["bp"], "text": "`BodyParser` membaca body ke struct `req`; selalu kirim pointer (`&req`)."},
    {"nodes": ["bp"], "text": "Kalau body tidak bisa dibaca (JSON terpotong, salah tipe, `Content-Type` salah), dibalas `400`."},
    {"nodes": ["vs"], "edges": ["bp>vs"], "token": {"edge": "bp>vs", "label": "req"}, "text": "`validation.V.Struct` memvalidasi; kalau gagal, dibalas `422` beserta daftar error dari `validation.Errors`."},
    {"nodes": ["svc"], "edges": ["vs>svc"], "token": {"edge": "vs>svc", "label": "req"}, "text": "Kalau lolos, lanjut ke service."}
  ]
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

### Apa yang dilakukan `BodyParser`

`BodyParser` memilih cara membaca body dari header `Content-Type`:

- Kalau `Content-Type` diakhiri `json` (misalnya `application/json` atau `application/json; charset=utf-8`), body dibaca dengan `json.Unmarshal` dari `encoding/json`.
- Untuk form (`application/x-www-form-urlencoded`, `multipart/form-data`) dan XML ada pembacanya sendiri.
- Selain itu, termasuk kalau header `Content-Type` tidak dikirim, `BodyParser` mengembalikan `fiber.ErrUnprocessableEntity` (status 422, teks `Unprocessable Entity`).

Hasil tes handler `CreateUser` di atas (body yang benar: `{"name":"Budi","email":"budi@example.com","password":"rahasia123"}`):

| Request | Status | Isi response | Error dari `BodyParser` |
| --- | --- | --- | --- |
| body benar, `application/json` | 201 | `Created` | - |
| body benar, `application/json; charset=utf-8` | 201 | `Created` | - |
| body benar + `"role":"admin"` | 201 | `Created` | - (field tidak dikenal diabaikan) |
| `{"name":"Budi",` (JSON terpotong) | 400 | `{"message":"body tidak valid"}` | `unexpected end of JSON input` |
| body kosong, `application/json` | 400 | `{"message":"body tidak valid"}` | `unexpected end of JSON input` |
| `{"name":123}` (salah tipe) | 400 | `{"message":"body tidak valid"}` | `json: cannot unmarshal number into Go struct field CreateUserRequest.name of type string` |
| body benar, tanpa `Content-Type` | 400 | `{"message":"body tidak valid"}` | `Unprocessable Entity` |
| body benar, `text/plain` | 400 | `{"message":"body tidak valid"}` | `Unprocessable Entity` |

Hal yang perlu diketahui:

- **Salah tipe termasuk 400, bukan 422.** `{"name":123}` gagal di `json.Unmarshal`, jadi tidak pernah sampai ke validator.
- **Fiber tidak menolak field yang tidak dikenal.** `"role":"admin"` diam-diam diabaikan. Cara menolaknya ada di bagian Field tidak dikenal dan batas ukuran body.
- **Content-Type yang salah juga kita balas 400.** Kalau error dari `BodyParser` dikembalikan apa adanya, client mendapat 422 `Unprocessable Entity`, kode yang sama dengan gagal validasi. Client jadi tidak bisa membedakan keduanya.

## Helper `BindJSON` dan `ErrorHandler` terpusat

**Kegunaan:** aplikasi dengan banyak endpoint, supaya blok 400/422 tidak ditulis ulang di setiap handler dan semua error punya bentuk JSON yang sama.

Handler Fiber mengembalikan `error`. Error yang di-`return` dikirim ke **ErrorHandler** milik aplikasi. ErrorHandler bawaan Fiber hanya mengenal `*fiber.Error`. Error lain dibalas 500 dengan isi `err.Error()` dalam bentuk teks biasa. Contohnya handler yang langsung `return err`:

```go
func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := c.BodyParser(&req); err != nil {
		return err
	}
	return validation.V.Struct(req)
}
```

| Request | Status | Isi response |
| --- | --- | --- |
| tanpa `Content-Type` | 422 | `Unprocessable Entity` |
| `{"name":"Budi",` (JSON terpotong) | 500 | `unexpected end of JSON input` |
| `{"name":"","email":"jo@","password":"abc"}` | 500 | `Key: 'CreateUserRequest.name' Error:Field validation for 'name' failed on the 'required' tag` (dan dua baris lagi untuk `email` dan `password`) |

Salah input dari user malah menjadi 500, dan pesan teknisnya terlihat oleh client. Jadi kita buat dua hal di package `validation`: helper `BindJSON` untuk handler, dan `ErrorHandler` sendiri untuk aplikasi. Simpan sebagai `validation/fiber.go`:

```go
package validation

import (
	"errors"

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"
)

// BindJSON membaca body JSON ke out, lalu memvalidasinya dengan V.
// out harus pointer ke struct.
func BindJSON(c *fiber.Ctx, out any) error {
	if err := c.BodyParser(out); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "body tidak valid")
	}
	return V.Struct(out)
}

// ErrorHandler mengubah error dari handler menjadi response JSON.
func ErrorHandler(c *fiber.Ctx, err error) error {
	var verrs validator.ValidationErrors
	if errors.As(err, &verrs) {
		return c.Status(fiber.StatusUnprocessableEntity).JSON(fiber.Map{
			"message": "validation failed",
			"errors":  Errors(err),
		})
	}

	var fe *fiber.Error
	if errors.As(err, &fe) {
		return c.Status(fe.Code).JSON(fiber.Map{"message": fe.Message})
	}

	return c.Status(fiber.StatusInternalServerError).JSON(fiber.Map{"message": "internal server error"})
}
```

- `BindJSON` mengubah semua error `BodyParser` menjadi `fiber.NewError(400, ...)`. Error validasi dari `V.Struct` dikembalikan apa adanya.
- `ErrorHandler` mengecek jenis error dengan `errors.As` (lihat bab Error Handling): `validator.ValidationErrors` menjadi 422 dengan daftar field, `*fiber.Error` memakai kode dan pesannya sendiri, sisanya 500.
- Untuk 500, pesan asli error (misalnya error database) tidak dikirim ke client.

```anim
{
  "title": "Error dari handler dikirim ke ErrorHandler, yang memilih statusnya",
  "layout": "graph",
  "nodes": [
    {"id": "bj", "label": "`BindJSON`", "sub": "`BodyParser` + `V.Struct`"},
    {"id": "h", "label": "handler", "sub": "`return err`"},
    {"id": "ve", "label": "`ValidationErrors`?", "sub": "`errors.As`", "kind": "decision"},
    {"id": "s422", "label": "422", "sub": "daftar field", "kind": "end"},
    {"id": "fe", "label": "`*fiber.Error`?", "sub": "`errors.As`", "kind": "decision"},
    {"id": "feS", "label": "kode dan pesannya sendiri", "sub": "misalnya 400", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "tanpa pesan asli error", "kind": "end"}
  ],
  "edges": [
    {"from": "bj", "to": "h", "label": "`err`"},
    {"from": "h", "to": "ve"},
    {"from": "ve", "to": "s422", "label": "ya", "beside": true},
    {"from": "ve", "to": "fe", "label": "tidak"},
    {"from": "fe", "to": "feS", "label": "ya", "beside": true},
    {"from": "fe", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["bj"], "text": "`BindJSON` membaca body; semua error `BodyParser` diubah menjadi `fiber.NewError(400, ...)`."},
    {"nodes": ["bj"], "text": "Error validasi dari `V.Struct` dikembalikan apa adanya."},
    {"nodes": ["h", "ve"], "edges": ["bj>h", "h>ve"], "token": {"edge": "h>ve", "label": "err"}, "text": "Handler cukup `return err`; error itu dikirim ke `ErrorHandler` milik aplikasi."},
    {"nodes": ["ve", "s422"], "edges": ["ve>s422"], "token": {"edge": "ve>s422", "label": "422"}, "text": "`ErrorHandler` mengecek jenisnya dengan `errors.As`: `validator.ValidationErrors` menjadi `422` dengan daftar field."},
    {"nodes": ["fe", "feS"], "edges": ["ve>fe", "fe>feS"], "token": {"edge": "ve>fe", "label": "err"}, "text": "`*fiber.Error` memakai kode dan pesannya sendiri, misalnya `400` dari `BindJSON`."},
    {"nodes": ["s500"], "edges": ["fe>s500"], "token": {"edge": "fe>s500", "label": "500"}, "text": "Sisanya `500`; pesan asli error (misalnya error database) tidak dikirim ke client."},
    {"nodes": ["s422", "feS", "s500"], "text": "Client menerima JSON; 404 dan 405 ikut berbentuk JSON karena Fiber juga mengirim error routing ke `ErrorHandler`."}
  ]
}
```

Pasang `ErrorHandler` saat membuat aplikasi:

```go
func main() {
	app := fiber.New(fiber.Config{
		ErrorHandler: validation.ErrorHandler,
	})
	app.Post("/users", CreateUser)
	log.Fatal(app.Listen(":8080"))
}
```

Handler-nya sekarang pendek:

```go
func CreateUser(c *fiber.Ctx) error {
	var req CreateUserRequest
	if err := validation.BindJSON(c, &req); err != nil {
		return err
	}

	// lanjut ke service
	return c.SendStatus(fiber.StatusCreated)
}
```

Hasil tes:

| Request | Status | Isi response |
| --- | --- | --- |
| `POST /users` `{"name":"","email":"jo@","password":"abc"}` | 422 | sama dengan JSON 422 di atas |
| `POST /users` `{"name":"Budi",` | 400 | `{"message":"body tidak valid"}` |
| `POST /users` tanpa `Content-Type` | 400 | `{"message":"body tidak valid"}` |
| `GET /nope` (route tidak ada) | 404 | `{"message":"Cannot GET /nope"}` |
| `PUT /users` (method salah) | 405 | `{"message":"Method Not Allowed"}` |
| handler yang `return errors.New("db down")` | 500 | `{"message":"internal server error"}` |

404 dan 405 ikut berbentuk JSON karena Fiber juga mengirim error routing-nya ke `ErrorHandler`.

**Jebakan:** selalu kirim pointer, `validation.BindJSON(c, &req)`. Kalau lupa `&`, hasilnya **selalu** 400 `body tidak valid`, walaupun JSON-nya benar (sudah dites). Bug di kode kita jadi terlihat seperti salah user.

## Field tidak dikenal dan batas ukuran body

**Kegunaan:** menolak client yang mengirim field yang tidak boleh diisi sendiri (misalnya `"role":"admin"`), dan menjaga server dari body raksasa.

**Field tidak dikenal.** `BodyParser` membaca JSON lewat fungsi di `fiber.Config{JSONDecoder}`, yang default-nya `json.Unmarshal`. Ganti dengan fungsi yang memakai `DisallowUnknownFields`. Tambahkan di `validation/fiber.go` (import `bytes` dan `encoding/json`):

```go
// StrictJSON seperti json.Unmarshal, tapi menolak field yang tidak ada di struct.
func StrictJSON(data []byte, v any) error {
	dec := json.NewDecoder(bytes.NewReader(data))
	dec.DisallowUnknownFields()
	return dec.Decode(v)
}
```

**Batas ukuran body.** Fiber sudah membatasi ukuran body lewat `fiber.Config{BodyLimit}`. Kalau tidak diisi, batasnya `fiber.DefaultBodyLimit` = 4 MB (`4 * 1024 * 1024` = 4.194.304 byte). Body yang lebih besar ditolak **sebelum** handler jalan, dengan status 413.

Keduanya dipasang di `fiber.New`:

```go
app := fiber.New(fiber.Config{
	ErrorHandler: validation.ErrorHandler,
	JSONDecoder:  validation.StrictJSON, // tolak field yang tidak dikenal
	BodyLimit:    1 << 20,               // maksimal 1 MB (1.048.576 byte)
})
```

Hasil tes dengan konfigurasi ini:

| Request | Status | Isi response |
| --- | --- | --- |
| body benar + `"role":"admin"` | 400 | `{"message":"body tidak valid"}` |
| body benar tanpa field tambahan | 201 | `Created` |
| body kosong | 400 | `{"message":"body tidak valid"}` |
| body sedikit di bawah 1 MB | 201 | `Created` |
| body sedikit di atas 1 MB | 413 | `{"message":"Request Entity Too Large"}` |

- `JSONDecoder` berlaku untuk semua `BodyParser` JSON di aplikasi itu, jadi cukup dipasang sekali.
- Error 413 juga lewat `ErrorHandler`, makanya berbentuk JSON. Dengan ErrorHandler bawaan, isinya teks `Request Entity Too Large`.
- Saat menulis unit test, `app.Test(req)` tidak mengembalikan response 413 untuk body yang terlalu besar. Yang didapat adalah error `body size exceeds the given limit`. Hasil 413 di tabel diukur dengan server sungguhan.

## Validasi query string dan path parameter

**Kegunaan:** halaman daftar dengan filter, sort, dan paging (`/products?page=2&sort=name`), atau endpoint detail seperti `/users/:id`.

Data dari URL dibaca ke struct dengan `c.QueryParser`, lalu divalidasi dengan `validation.V.Struct`. Ada dua tag yang bekerja bersama:

- tag `query`: menentukan **nama parameter** di URL yang dibaca ke field itu
- tag `validate`: **aturan** untuk field itu

```go
type ListQuery struct {
	Page    int    `query:"page" json:"page" validate:"omitempty,min=1"`
	PerPage int    `query:"per_page" json:"per_page" validate:"omitempty,min=1,max=100"`
	Sort    string `query:"sort" json:"sort" validate:"omitempty,oneof=name created_at -created_at"`
}

func ListProducts(c *fiber.Ctx) error {
	var q ListQuery
	if err := c.QueryParser(&q); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "query tidak valid")
	}
	if err := validation.V.Struct(q); err != nil {
		return err // ErrorHandler membalas 422
	}
	return c.JSON(q)
}
```

Contohnya `/products?page=2&per_page=20&sort=-created_at`: `page` masuk ke `Page`, `per_page` ke `PerPage`, dan `sort` ke `Sort`. Lalu masing-masing dicek dengan aturan di `validate`.

Tag `json` ikut ditulis supaya nama field di pesan error sama dengan nama parameternya. `JSONTagName` membaca tag `json`, bukan `query`. Tanpa tag `json`, error-nya keluar sebagai `{"PerPage":"PerPage harus 100 atau kurang"}`.

Hasil tes (dengan `ErrorHandler` dari bagian sebelumnya):

| URL | Status | Isi response |
| --- | --- | --- |
| `?page=2&per_page=20&sort=-created_at` | 200 | `{"page":2,"per_page":20,"sort":"-created_at"}` |
| tanpa query | 200 | `{"page":0,"per_page":0,"sort":""}` |
| `?page=0&per_page=500&sort=price` | 422 | `per_page harus 100 atau kurang`, `sort harus berupa salah satu dari [name created_at -created_at]` |
| `?page=abc` | 400 | `query tidak valid` (`abc` gagal diubah jadi angka, bukan error validasi) |

`page=0` lolos karena `omitempty`: angka `0` dianggap kosong. Error dari `QueryParser` untuk `page=abc` adalah `failed to decode: schema: error converting value for "page"`.

Untuk satu path parameter saja (misalnya `id` di `/users/:id`), tidak perlu struct. Ambil dengan `c.Params`, lalu cek dengan `validation.V.Var`:

```go
func GetUser(c *fiber.Ctx) error {
	id := c.Params("id")
	if err := validation.V.Var(id, "required,uuid4"); err != nil {
		return fiber.NewError(fiber.StatusNotFound, "user tidak ditemukan")
	}

	// lanjut ke service
	return c.JSON(fiber.Map{"id": id})
}
```

Kalau ID-nya angka (misalnya `/orders/:id`), pakai `c.ParamsInt`. Fungsi ini mengubah teks jadi `int` dan mengembalikan error kalau bukan angka. Angka `0` dan negatif tetap lolos, jadi cek sendiri:

```go
func GetOrder(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil || id < 1 {
		return fiber.NewError(fiber.StatusNotFound, "order tidak ditemukan")
	}

	// lanjut ke service
	return c.JSON(fiber.Map{"id": id})
}
```

| URL | Status | Isi response |
| --- | --- | --- |
| `/users/0b8f6c1e-3b5a-4c2d-9e7f-1a2b3c4d5e6f` | 200 | `{"id":"0b8f6c1e-3b5a-4c2d-9e7f-1a2b3c4d5e6f"}` |
| `/users/123` | 404 | `{"message":"user tidak ditemukan"}` |
| `/orders/42` | 200 | `{"id":42}` |
| `/orders/abc` | 404 | `{"message":"order tidak ditemukan"}` (`ParamsInt` error: `failed to convert: strconv.Atoi: parsing "abc": invalid syntax`) |
| `/orders/0` | 404 | `{"message":"order tidak ditemukan"}` (`ParamsInt` mengembalikan `0` tanpa error) |

## Rapikan input sebelum divalidasi

**Kegunaan:** email yang tidak sengaja diketik dengan spasi atau huruf besar, nama dengan spasi berlebih, kode voucher yang harus huruf besar.

Validator hanya **memeriksa**, tidak mengubah data. Contohnya `"  budi@example.com "` (ada spasi di depan dan belakang) akan gagal di aturan `email` karena spasinya. Jadi bersihkan dulu sebelum validasi:

```go
req.Email = strings.ToLower(strings.TrimSpace(req.Email))
req.Name = strings.TrimSpace(req.Name)
```

Di Fiber, membaca body (`BodyParser`) dan validasi (`V.Struct`) adalah dua langkah terpisah. Jadi ada celah untuk merapikan input di antaranya. Supaya tidak lupa di setiap handler, taruh kode di atas di method `Normalize()` pada struct request, lalu minta `BindJSON` memanggilnya. Tambahkan tiga baris di `validation/fiber.go`:

```go
func BindJSON(c *fiber.Ctx, out any) error {
	if err := c.BodyParser(out); err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "body tidak valid")
	}
	if n, ok := out.(interface{ Normalize() }); ok {
		n.Normalize() // rapikan input dulu, baru divalidasi
	}
	return V.Struct(out)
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

Hasil tes dengan `{"name":"  Budi ","email":"  Budi@Example.com "}`:

| Cara | Status | Hasil |
| --- | --- | --- |
| `BodyParser` lalu langsung `V.Struct` | 422 | `email harus berupa alamat email yang valid` |
| `validation.BindJSON` dengan `Normalize` | 201 | `req` berisi `Name: "Budi"`, `Email: "budi@example.com"` |

- Ini jalan karena `BindJSON` menerima pointer yang sama (`&req`). Jadi `Normalize` mengubah `req` milik handler.
- Struct yang tidak punya method `Normalize` tetap divalidasi seperti biasa.

## Pisahkan struct request dari model database

**Kegunaan:** endpoint create dan update untuk data yang sama, misalnya `POST /users` dan `PATCH /users/:id`.

```go
type CreateUserRequest struct { /* tag json + validate */ }
type UpdateUserRequest struct { /* field pointer, omitempty */ }
type User struct { /* tag gorm/db */ }
```

Alasannya:

- **Aturan create dan update biasanya berbeda.** Saat create, banyak field wajib. Saat update, user boleh mengirim sebagian field saja (makanya pakai pointer dan `omitempty`).
- **Tag tidak tercampur.** Tag validasi (`json`, `validate`) ada di struct request, tag database (`gorm`, `db`) ada di model. Masing-masing lebih mudah dibaca.

**Gampangnya:** buat satu package validasi, baca body dengan `validation.BindJSON(c, &req)`, pasang `ErrorHandler` di `fiber.Config`, tulis aturan di tag `validate`, rapikan input lewat `Normalize()`, lalu balas 400 untuk body rusak dan 422 untuk gagal validasi.
