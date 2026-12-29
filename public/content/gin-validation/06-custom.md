Aturan bawaan sudah banyak, tapi kadang tetap tidak cukup. Contohnya username "hanya huruf kecil, angka, dan garis bawah", kode OTP "tepat 6 digit", atau "tanggal check-out harus setelah check-in". Validator di dalam Gin bisa ditambah aturan sendiri, dan semuanya didaftarkan lewat `binding.Validator.Engine()`.

Semua hasil di bab ini diukur dengan Gin v1.12.0, validator v10.30.1 (versi yang ikut terpasang bersama Gin), dan `github.com/shopspring/decimal` v1.3.1, lewat `httptest` dan `router.ServeHTTP`. Helper `BindError`, `FieldErrors`, dan `customMessages` berasal dari bab [Error Handling](#gin-validation--error-handling).

| Cara | Dipakai untuk | Contoh di bab ini |
| --- | --- | --- |
| `RegisterAlias` | Memberi nama untuk gabungan aturan yang sudah ada | `password` = `required,min=8,max=72` |
| `RegisterValidation` | Aturan baru untuk satu field | `username`, `digits=6`, `eqignorecase=Email` |
| `RegisterStructValidation` | Aturan yang melibatkan beberapa field sekaligus | check-out setelah check-in, maksimal 30 malam |
| `RegisterCustomTypeFunc` | Tipe khusus yang perlu "dibuka" dulu sebelum dicek | `decimal.Decimal` untuk harga |

## Tempat mendaftarkan: SetupValidator

**Kegunaan:** semua aturan sendiri ada di satu fungsi, dipanggil sekali di `main`, sehingga semua handler memakai aturan dan pesan yang sama.

Ini versi lengkap `SetupValidator` dari bab [Error Handling](#gin-validation--error-handling), ditambah semua aturan di bab ini:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
	"github.com/shopspring/decimal"
)

// SetupValidator dipanggil sekali di main, sebelum router dibuat.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return // validator Gin sudah diganti
	}
	v.RegisterTagNameFunc(fieldName)

	// 1. alias
	v.RegisterAlias("password", "required,min=8,max=72")
	customMessages["password"] = "{field} wajib diisi, 8-72 karakter"

	// 2. aturan baru
	v.RegisterValidation("username", validUsername)
	customMessages["username"] = "{field} hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"

	v.RegisterValidation("digits", digits)
	customMessages["digits"] = "{field} harus tepat {param} digit angka"

	v.RegisterValidation("eqignorecase", eqIgnoreCase)
	customMessages["eqignorecase"] = "{field} harus sama dengan {param}"

	// 3. aturan level struct
	v.RegisterStructValidation(bookingRule, BookingRequest{})
	customMessages["after_check_in"] = "{field} harus setelah check_in"
	customMessages["max_nights"] = "maksimal {param} malam"

	// 4. tipe khusus
	v.RegisterCustomTypeFunc(decimalValue, decimal.Decimal{})
}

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
	return ""
}
```

Cara kerjanya:

- `binding.Validator.Engine()` mengembalikan validator yang dipakai semua `ShouldBind...`. Semua `Register...` di sini mengubah validator itu, jadi langsung berlaku di tag `binding`.
- Setiap aturan baru diberi pesan di `customMessages`. Tanpa itu, `FieldErrors` membalas `"<field> tidak valid"`.
- Pesan boleh memakai `{field}` dan `{param}`: `digits=6` menghasilkan `code harus tepat 6 digit angka`.

### Membaca `SetupValidator` blok per blok

Bayangkan validator sebagai **satpam yang memegang buku aturan**. Aturan bawaannya sudah banyak (`required`, `email`, `min`, …). `SetupValidator` menambah halaman baru di buku itu. Hampir setiap blok terdiri dari dua baris:

| Baris | Artinya |
| --- | --- |
| `v.Register...(...)` | tambah halaman baru di buku aturan |
| `customMessages["nama"] = "..."` | kalimat yang diucapkan satpam kalau aturan itu dilanggar |

`{field}` dan `{param}` di pesan diisi otomatis oleh `FieldErrors`:

| Tag di struct | `{field}` | `{param}` | Pesan jadinya |
| --- | --- | --- | --- |
| `Code string` `json:"code" binding:"digits=6"` | `code` | `6` | `code harus tepat 6 digit angka` |

Isi tiap blok (penjelasan lengkap dan hasil tesnya ada di bagian dengan nama yang sama di bawah):

| Blok | Method | Untuk | Contoh | Butuh pesan? |
| --- | --- | --- | --- | --- |
| 1 | `RegisterAlias` | nama untuk gabungan aturan yang sudah ada | `binding:"password"` = `required,min=8,max=72` | ya, satu pesan untuk alias-nya |
| 2 | `RegisterValidation` | aturan baru untuk **satu field**, berupa fungsi yang menjawab `true` (valid) atau `false` | `username`, `digits=6`, `eqignorecase=Email` | ya |
| 3 | `RegisterStructValidation` | aturan yang melibatkan **beberapa field** sekaligus | `check_out` harus setelah `check_in`, maksimal 30 malam | ya, untuk setiap label di `ReportError` |
| 4 | `RegisterCustomTypeFunc` | **tipe khusus** yang perlu dibuka dulu menjadi nilai biasa | `decimal.Decimal` dibuka menjadi `float64` | tidak |

Tiga aturan di blok 2 menunjukkan tiga bentuk yang berbeda:

| Aturan | Mengecek | Yang spesial | Contoh hasil |
| --- | --- | --- | --- |
| `username` | huruf kecil, angka, `_`, panjang 3-20 | bentuk paling sederhana | `username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)` |
| `digits` | tepat N digit angka | punya **parameter** (`6`), dibaca dengan `fl.Param()` | `code harus tepat 6 digit angka` |
| `eqignorecase` | sama dengan field lain, huruf besar dan kecil diabaikan | membandingkan dengan **field lain** (`Email`) | `confirm_email harus sama dengan Email` |

Dua hal yang sering membingungkan:

- **`after_check_in` dan `max_nights` di blok 3 bukan aturan yang didaftarkan.** Keduanya hanya **label** yang ditulis sendiri di `sl.ReportError(...)` di dalam `bookingRule`. Label itu dipakai untuk memilih kalimat dari `customMessages`, dan angka `"30"` di `ReportError` mengisi `{param}`, sehingga hasilnya `maksimal 30 malam`.
- **Blok 4 tidak punya `customMessages`** karena tidak membuat aturan baru. Yang dipakai tetap aturan bawaan (`required`, `gt`, `lte`) dengan pesan bawaannya, misalnya `price harus lebih dari 0`. Tanpa blok ini, `gt=0` pada `decimal.Decimal` membuat panic (`Bad field type decimal.Decimal`).

### Kapan mendaftarkan: sebelum request pertama

**Kegunaan:** menghindari panic dan aturan yang "kadang jalan kadang tidak" karena didaftarkan terlambat.

Panggil `SetupValidator()` di `main`, **sebelum** router menerima request. Alasannya:

- **Tag yang belum terdaftar membuat panic.** Struct dengan `binding:"required,username"` yang divalidasi sebelum `username` didaftarkan langsung panic: `Undefined validation function 'username' on field 'Username'`. Dengan `gin.Default()` (ada Recovery), client menerima `500` dengan body kosong (sudah dites).
- **Validator menyimpan cache per struct.** Informasi struct (termasuk nama field dari `RegisterTagNameFunc`) disimpan saat struct itu pertama kali divalidasi. Pengaturan yang dipasang sesudahnya tidak berlaku untuk struct yang sudah tersimpan.
- **`Register...` tidak aman dipanggil bersamaan dengan validasi.** Fungsi-fungsi ini mengubah map di dalam validator tanpa kunci (lock). Memanggilnya di handler, saat request lain sedang divalidasi, adalah data race.

```anim
{
  "title": "SetupValidator dipanggil di main, sebelum request pertama",
  "layout": "flow",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "setup", "label": "`SetupValidator()`", "sub": "`Register...`"},
    {"id": "router", "label": "router", "sub": "mulai menerima request"},
    {"id": "bind", "label": "`ShouldBind...`", "sub": "validasi struct"}
  ],
  "edges": [
    {"from": "main", "to": "setup"},
    {"from": "setup", "to": "router"},
    {"from": "router", "to": "bind"}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["main>setup"], "text": "Program mulai, dan `main` memanggil `SetupValidator()` sebelum router menerima request."},
    {"nodes": ["setup"], "text": "`SetupValidator` menambah halaman baru di buku aturan validator, lewat `RegisterAlias`, `RegisterValidation`, dan teman-temannya."},
    {"nodes": ["router"], "edges": ["setup>router"], "text": "Baru setelah itu router mulai menerima request."},
    {"nodes": ["bind"], "edges": ["router>bind"], "token": {"edge": "router>bind", "label": "request"}, "text": "Request masuk dan `ShouldBind...` memvalidasi struct; tag seperti `username` sudah terdaftar."},
    {"nodes": ["bind"], "text": "Informasi struct disimpan saat struct itu pertama kali divalidasi; pengaturan yang dipasang sesudahnya tidak berlaku untuk struct itu."},
    {"nodes": ["bind"], "text": "Kalau `username` belum terdaftar saat struct divalidasi, terjadi panic, dan dengan `gin.Default()` client menerima `500`."}
  ]
}
```

## RegisterAlias: nama untuk gabungan aturan

**Kegunaan:** aturan password yang sama dipakai di form daftar, ganti password, dan reset password. Kalau aturannya berubah (misalnya minimal 10 karakter), cukup ubah di satu tempat.

```text
v.RegisterAlias("password", "required,min=8,max=72")
```

Setelah itu `binding:"password"` sama artinya dengan `binding:"required,min=8,max=72"`. Lihat field `Password` di `SignupRequest` (bagian berikutnya).

Kalau alias gagal, isi `FieldError`-nya (sudah dites):

| Body `password` | `Tag()` | `ActualTag()` | `Param()` |
| --- | --- | --- | --- |
| `"abc"` | `password` | `min` | `8` |
| tidak dikirim | `password` | `required` | (kosong) |

- `Tag()` berisi nama alias. Karena `message` di `FieldErrors` memilih pesan dari `Tag()`, alias butuh pesan sendiri di `customMessages`. Di sini `"{field} wajib diisi, 8-72 karakter"`, yang cocok untuk semua aturan di dalamnya.
- `ActualTag()` berisi aturan asli yang gagal. Berguna untuk log.

## RegisterValidation: aturan baru untuk satu field

**Kegunaan:** format yang tidak ada di aturan bawaan, misalnya username, kode voucher, nomor HP lokal, atau slug URL.

Aturan sendiri berupa fungsi `func(fl validator.FieldLevel) bool`: kembalikan `true` kalau valid, `false` kalau tidak. Simpan sebagai `username.go`:

```go
package main

import (
	"net/http"
	"regexp"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// username: huruf kecil, angka, dan _, panjang 3-20
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

type SignupRequest struct {
	Username     string `json:"username" binding:"required,username"`
	Email        string `json:"email" binding:"required,email"`
	ConfirmEmail string `json:"confirm_email" binding:"required,eqignorecase=Email"`
	Password     string `json:"password" binding:"password"`
}

func Signup(c *gin.Context) {
	var req SignupRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"username": req.Username})
}
```

Langkahnya:

1. Tulis fungsinya (`validUsername`).
2. Daftarkan dengan nama tag: `v.RegisterValidation("username", validUsername)` (di `SetupValidator`).
3. Pakai nama itu di tag `binding`, sama seperti aturan bawaan.

Hasil tesnya (`POST /api/signup`):

| Body | Status | Body balasan |
| --- | --- | --- |
| `{"username":"budi_01","email":"budi@example.com","confirm_email":"Budi@Example.com","password":"rahasia123"}` | 201 | `{"username":"budi_01"}` |
| `{"username":"Budi!","email":"budi@example.com","confirm_email":"budi@mail.com","password":"abc"}` | 422 | `{"errors":{"confirm_email":"confirm_email harus sama dengan Email","password":"password wajib diisi, 8-72 karakter","username":"username hanya boleh huruf kecil, angka, dan _ (3-20 karakter)"}}` |
| `{"username":"","email":"budi@example.com","confirm_email":"budi@example.com","password":""}` | 422 | `{"errors":{"password":"password wajib diisi, 8-72 karakter","username":"username wajib diisi"}}` |

Username kosong gagal di `required`, bukan di `username`, karena aturan dicek dari kiri dan berhenti di aturan pertama yang gagal.

Aturan saat mendaftarkan (sudah dites):

- **Nama kosong** → `RegisterValidation` mengembalikan error `function Key cannot be empty`.
- **Nama berisi `,` `|` `=`, atau sama dengan tag khusus** (`required`, `omitempty`, `dive`, `keys`, dan sejenisnya) → **panic**: `Tag 'required' either contains restricted characters or is the same as a restricted tag needed for normal operation`. Karena itu daftarkan saat program mulai, supaya kesalahan nama langsung ketahuan.
- Aturan bawaan lain, misalnya `email`, boleh ditimpa dengan fungsi sendiri.

**Jebakan soal nilai kosong:**

- Kalau field-nya pointer dan nilainya `nil` (tidak dikirim atau `null`), fungsinya **tidak dipanggil** dan field langsung dianggap gagal. Tambahkan `omitempty` kalau field-nya opsional (sudah dites: `*string` dengan `binding:"omitempty,username"` dan `nil` lolos tanpa memanggil fungsi).
- Kalau nilainya `""` atau `0`, fungsinya **tetap dipanggil**. Untuk field opsional, tambahkan `omitempty` supaya nilai kosong tidak ikut dicek.

### Informasi yang ada di `fl` (method FieldLevel)

| Method | Hasil |
| --- | --- |
| `Field()` | Nilai field yang dicek, sebagai `reflect.Value`. Pointer sudah dibuka otomatis |
| `Param()` | Parameter tag sebagai string: `digits=6` → `"6"` |
| `FieldName()` | Nama field (nama JSON, karena `RegisterTagNameFunc` dipasang) |
| `StructFieldName()` | Nama field Go |
| `GetTag()` | Nama tag yang sedang dijalankan |
| `Parent()` | Struct yang berisi field ini |
| `Top()` | Struct paling luar yang sedang dicek |
| `GetStructFieldOK2()` | Nilai field lain, yang namanya ditulis di `Param()` |

Untuk mengambil nilai dari `fl.Field()`, panggil method sesuai tipenya: `.String()`, `.Int()`, `.Uint()`, `.Float()`, `.Bool()`, `.Len()`. `.Int()`, `.Float()`, dan `.Bool()` **panic** kalau tipenya tidak cocok, jadi cek `fl.Field().Kind()` dulu kalau aturanmu bisa dipakai di beberapa tipe.

## Aturan dengan parameter

**Kegunaan:** satu aturan untuk beberapa ukuran, misalnya OTP 6 digit dan PIN 4 digit, tanpa membuat dua fungsi.

Parameter diambil dengan `fl.Param()`, yang selalu string, jadi diubah ke angka dulu. Simpan sebagai `digits.go`:

```go
package main

import (
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// digits=6 → tepat 6 digit angka
func digits(fl validator.FieldLevel) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		panic("digits: parameter harus angka") // salah tulis tag = bug
	}
	s := fl.Field().String()
	if len(s) != n {
		return false
	}
	for _, r := range s {
		if r < '0' || r > '9' {
			return false
		}
	}
	return true
}

type VerifyOTPRequest struct {
	Code string `json:"code" binding:"required,digits=6"`
}

func VerifyOTP(c *gin.Context) {
	var req VerifyOTPRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"verified": true})
}
```

Kenapa `panic` kalau parameternya bukan angka? Karena itu berarti tag-nya salah tulis di kode (misalnya `digits=abc`). Itu bug programmer, bukan input user yang salah. Dengan Recovery, client menerima `500`.

Hasil tesnya (`POST /api/otp/verify`):

| Body | Status | Body balasan |
| --- | --- | --- |
| `{"code":"12345"}` | 422 | `{"errors":{"code":"code harus tepat 6 digit angka"}}` |
| `{"code":"12a456"}` | 422 | `{"errors":{"code":"code harus tepat 6 digit angka"}}` |
| `{"code":"123456"}` | 200 | `{"verified":true}` |

Parameter diolah ulang **setiap kali** validasi jalan. Untuk `strconv.Atoi` ini tidak masalah, tapi hindari pekerjaan berat seperti `regexp.MustCompile` di dalam fungsi aturan. Compile sekali di variabel package, seperti `usernameRe`.

## Aturan yang membandingkan dengan field lain

**Kegunaan:** konfirmasi email atau password, yang harus sama dengan field lain tapi dengan cara yang tidak ada di aturan bawaan (misalnya huruf besar dan kecil dianggap sama).

Parameter diisi **nama field Go** yang mau dibandingkan, lalu nilainya diambil dengan `GetStructFieldOK2`. Simpan sebagai `eqignorecase.go`:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// eqignorecase=Email → sama dengan field Email, huruf besar/kecil diabaikan
func eqIgnoreCase(fl validator.FieldLevel) bool {
	other, kind, _, ok := fl.GetStructFieldOK2()
	if !ok || kind != reflect.String {
		return false // nama field di parameter salah tulis, atau bukan string
	}
	return strings.EqualFold(fl.Field().String(), other.String())
}
```

Dipakai di `SignupRequest`: `binding:"required,eqignorecase=Email"`. Hasilnya, `Budi@Example.com` dianggap sama dengan `budi@example.com`, sedangkan `budi@mail.com` gagal (lihat tabel di bagian `username`).

- `GetStructFieldOK2` mengembalikan `(value, kind, nullable, found)`. `found = false` artinya nama field di parameter salah tulis, misalnya `eqignorecase=Emial`.
- Parameternya nama Go (`Email`), jadi `{param}` di pesan juga `Email`: `confirm_email harus sama dengan Email`. Kalau ingin nama JSON di pesan, tulis pesannya langsung tanpa `{param}`.

## Aturan dengan context: tidak dapat context request di Gin

**Kegunaan:** aturan yang butuh data dari request, misalnya daftar tenant yang boleh diakses user yang sedang login.

Validator punya `RegisterValidationCtx`, yang fungsinya menerima `context.Context`. Tapi Gin memanggil `Struct(obj)`, bukan `StructCtx(ctx, obj)` (di source: `binding/default_validator.go`). Akibatnya `ctx` yang diterima aturan **selalu** `context.Background()`, bukan `c.Request.Context()`.

```go
package main

import (
	"context"
	"net/http"
	"slices"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

type tenantsKey struct{}

// JANGAN dipakai dengan ShouldBind...: Gin memanggil Struct(), bukan StructCtx(),
// jadi ctx di sini selalu context.Background().
func registerTenantRule(v *validator.Validate) {
	v.RegisterValidationCtx("allowedtenant", func(ctx context.Context, fl validator.FieldLevel) bool {
		tenants, _ := ctx.Value(tenantsKey{}).([]string)
		return slices.Contains(tenants, fl.Field().String())
	})
}

type CreateReportRequest struct {
	TenantID string `json:"tenant_id" binding:"required"`
}

// Lebih baik: cek di handler (atau service) dengan c.Request.Context().
func CreateReport(c *gin.Context) {
	var req CreateReportRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	tenants, _ := c.Request.Context().Value(tenantsKey{}).([]string)
	if !slices.Contains(tenants, req.TenantID) {
		c.JSON(http.StatusForbidden, gin.H{"message": "tenant tidak boleh diakses"})
		return
	}
	c.Status(http.StatusCreated)
}
```

Sudah dites: request dengan tenant `t1` di context, dan body `{"tenant_id":"t1"}`, tetap gagal di `allowedtenant` (hasil `FieldErrors`: `tenant_id tidak valid`), karena aturan itu tidak melihat isi context. `CreateReport` yang mengecek di handler membalas `201` untuk `t1` dan `403` `{"message":"tenant tidak boleh diakses"}` untuk `t2`.

**Jangan query database di dalam aturan validasi.** Fungsi aturan dipanggil per field dan hanya bisa mengembalikan `true`/`false`. Kalau database mati, user malah melihat "input tidak valid". Pengecekan seperti "email sudah terdaftar" atau "tenant boleh diakses" ditaruh di handler atau service, setelah `ShouldBindJSON` lolos, dengan `c.Request.Context()`.

## RegisterStructValidation: aturan untuk beberapa field sekaligus

**Kegunaan:** aturan yang tidak bisa ditulis per field, misalnya rentang tanggal (check-out setelah check-in, maksimal 30 malam), "minimal salah satu dari email atau telepon diisi", atau total diskon tidak boleh melebihi subtotal.

Caranya: tulis satu fungsi yang menerima seluruh struct, cek apa saja yang perlu, lalu laporkan kesalahan dengan `ReportError`. Simpan sebagai `booking.go`:

```go
package main

import (
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

type BookingRequest struct {
	RoomID   string    `json:"room_id" binding:"required"`
	CheckIn  time.Time `json:"check_in" binding:"required"`
	CheckOut time.Time `json:"check_out" binding:"required"`
}

func bookingRule(sl validator.StructLevel) {
	b := sl.Current().Interface().(BookingRequest)
	if b.CheckIn.IsZero() || b.CheckOut.IsZero() {
		return // sudah ditolak oleh tag required
	}
	if !b.CheckOut.After(b.CheckIn) {
		sl.ReportError(b.CheckOut, "check_out", "CheckOut", "after_check_in", "")
		return
	}
	if b.CheckOut.Sub(b.CheckIn) > 30*24*time.Hour {
		sl.ReportError(b.CheckOut, "check_out", "CheckOut", "max_nights", "30")
	}
}

func CreateBooking(c *gin.Context) {
	var req BookingRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	nights := int(req.CheckOut.Sub(req.CheckIn).Hours() / 24)
	c.JSON(http.StatusCreated, gin.H{"nights": nights})
}
```

Didaftarkan di `SetupValidator` dengan `v.RegisterStructValidation(bookingRule, BookingRequest{})`, artinya "jalankan `bookingRule` setiap kali ada `BookingRequest` yang divalidasi".

Cara kerjanya:

1. `sl.Current().Interface().(BookingRequest)` mengambil struct yang sedang dicek.
2. Fungsi ini jalan **setelah** tag di field-field struct itu dicek. Kalau `check_in` tidak dikirim, tag `required` sudah melaporkannya, jadi fungsi ini berhenti (`return`) supaya tidak ada error dobel.
3. `ReportError` menambah error ke `ValidationErrors` yang sama dengan error dari tag biasa, jadi `FieldErrors` menanganinya tanpa perubahan.

```text
sl.ReportError(field any, fieldName, structFieldName, tag, param string)
```

| Argumen | Isi di contoh | Muncul di |
| --- | --- | --- |
| `field` | `b.CheckOut` | `fe.Value()` |
| `fieldName` | `"check_out"` (nama JSON) | `fe.Field()`, `fe.Namespace()`, jadi kunci di `FieldErrors` |
| `structFieldName` | `"CheckOut"` | `fe.StructField()` |
| `tag` | `"after_check_in"` (bebas, tidak perlu didaftarkan) | `fe.Tag()`, dipakai untuk memilih pesan |
| `param` | `"30"` | `fe.Param()`, jadi `{param}` di pesan |

`fieldName` dipakai apa adanya. `RegisterTagNameFunc` tidak mengubahnya, jadi tulis langsung nama JSON-nya.

Hasil tesnya (`POST /api/bookings`, semua dengan `"room_id":"r1"`):

| `check_in` | `check_out` | Status | Body balasan |
| --- | --- | --- | --- |
| `2026-12-20T14:00:00+07:00` | `2026-12-22T14:00:00+07:00` | 201 | `{"nights":2}` |
| `2026-12-22T14:00:00+07:00` | `2026-12-20T14:00:00+07:00` | 422 | `{"errors":{"check_out":"check_out harus setelah check_in"}}` |
| `2026-12-01T14:00:00+07:00` | `2027-01-15T14:00:00+07:00` | 422 | `{"errors":{"check_out":"maksimal 30 malam"}}` |
| (tidak dikirim) | `2026-12-22T14:00:00+07:00` | 422 | `{"errors":{"check_in":"check_in wajib diisi"}}` |
| `2026-12-20` | `2026-12-22` | 400 | `{"message":"\"2026-12-20\" bukan format waktu RFC 3339 (contoh 2026-12-20T14:00:00+07:00)"}` |

Baris terakhir `400`, bukan `422`: `time.Time` hanya menerima format RFC 3339 dari JSON, jadi decoder JSON sudah gagal (`*time.ParseError`) sebelum validasi jalan.

`required` di `time.Time` berlaku walaupun `time.Time` adalah struct, karena validator menganggap `time.Time` sebagai nilai biasa, bukan struct bertingkat.

## RegisterCustomTypeFunc: tipe khusus

**Kegunaan:** tipe yang sebenarnya struct tapi mewakili satu nilai, misalnya `decimal.Decimal` untuk uang. Aturan seperti `gt=0` perlu melihat angkanya, bukan struct-nya.

Tanpa `RegisterCustomTypeFunc`, `decimal.Decimal` bermasalah di validator Gin (sudah dites):

| Tag pada `Price decimal.Decimal` | Body | Hasil |
| --- | --- | --- |
| `required` | `{}` | **lolos** (`required` pada struct diabaikan di Gin, lihat bab [Slice, Map & Struct Bertingkat](#gin-validation--nested)) |
| `required,gt=0` | `{"price":"5"}` | **panic** `Bad field type decimal.Decimal` → `500` |

`RegisterCustomTypeFunc` memberi fungsi yang **membuka** tipe itu menjadi nilai biasa. Nilai biasa itulah yang dicek dengan tag. Simpan sebagai `price.go`:

```go
package main

import (
	"net/http"
	"reflect"

	"github.com/gin-gonic/gin"
	"github.com/shopspring/decimal"
)

type CreateProductRequest struct {
	Name  string          `json:"name" binding:"required"`
	Price decimal.Decimal `json:"price" binding:"required,gt=0,lte=100000000"`
}

// decimalValue membuka decimal.Decimal menjadi float64 untuk divalidasi.
func decimalValue(v reflect.Value) any {
	d, ok := v.Interface().(decimal.Decimal)
	if !ok {
		return nil
	}
	f, _ := d.Float64()
	return f
}

func CreateProduct(c *gin.Context) {
	var req CreateProductRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"price": req.Price.StringFixed(2)})
}
```

Didaftarkan di `SetupValidator` dengan `v.RegisterCustomTypeFunc(decimalValue, decimal.Decimal{})`. Fungsi yang sama boleh didaftarkan untuk beberapa tipe sekaligus: `RegisterCustomTypeFunc(fn, A{}, B{})`.

Hasil tesnya (`POST /api/products`, semua dengan `"name":"Kopi"`):

| `price` | Status | Body balasan |
| --- | --- | --- |
| `"25000.50"` | 201 | `{"price":"25000.50"}` |
| `25000.5` (angka JSON) | 201 | `{"price":"25000.50"}` |
| `"0"` | 422 | `{"errors":{"price":"price wajib diisi"}}` |
| `-5` | 422 | `{"errors":{"price":"price harus lebih dari 0"}}` |
| (tidak dikirim) | 422 | `{"errors":{"price":"price wajib diisi"}}` |
| `"100000000.01"` | 422 | `{"errors":{"price":"price maksimal 100000000"}}` |
| `"abc"` | 400 | `{"message":"input tidak valid"}` |

- `"0"` gagal di `required`, bukan `gt`: setelah dibuka, nilainya `0.0`, dan `0` dianggap kosong.
- `"abc"` gagal saat decode JSON (`decimal` menolak string itu), jadi `400` sebelum validasi.
- Pengubahan ke `float64` hanya untuk **validasi**. `req.Price` tetap `decimal.Decimal` yang presisi untuk perhitungan.

## Kapan pakai yang mana

| Kebutuhan | Pakai |
| --- | --- |
| Gabungan aturan yang sering diulang | `RegisterAlias` |
| Format baru untuk satu field (regex, checksum) | `RegisterValidation` |
| Satu aturan untuk beberapa ukuran | `RegisterValidation` + `fl.Param()` |
| Membandingkan dua field | aturan bawaan `eqfield`, `gtfield`, ... atau `RegisterValidation` + `GetStructFieldOK2` |
| Aturan yang melibatkan banyak field | `RegisterStructValidation` |
| Tipe khusus (`decimal.Decimal`) | `RegisterCustomTypeFunc` |
| Butuh data request atau database | cek di handler/service dengan `c.Request.Context()`, bukan di validator |

**Gampangnya:** ambil validator Gin dengan `binding.Validator.Engine().(*validator.Validate)`, daftarkan semua aturan sendiri di `SetupValidator` sebelum request pertama, beri setiap aturan pesan di `customMessages`, dan taruh pengecekan yang butuh database atau context di service.
