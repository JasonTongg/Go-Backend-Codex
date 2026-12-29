Saat `c.ShouldBindJSON` gagal, ada dua kemungkinan yang sangat berbeda: **body-nya rusak** (bukan JSON, terpotong, salah tipe, terlalu besar), atau **body-nya terbaca tapi isinya melanggar aturan** di tag `binding`. Bab ini menjelaskan cara membedakan keduanya, mengubah error validasi menjadi map `field → pesan` yang rapi, dan membalas dengan status yang tepat.

Semua status dan body JSON di bab ini diukur dengan Gin v1.12.0 dan validator v10.30.1 (versi yang ikut terpasang bersama Gin).

Bentuk balasan yang dipakai di seluruh koleksi ini:

| Kasus | Status | Body |
| --- | --- | --- |
| Gagal validasi | `422` | `{"errors": {"<field json>": "<pesan>"}}` |
| Body rusak atau kosong | `400` | `{"message": "..."}` |
| Body terlalu besar | `413` | `{"message": "..."}` |
| Bug di kode kita | `500` | `{"message": "internal server error"}` |

## Struct yang dipakai

```go
type RegisterRequest struct {
	Name     string `json:"name" binding:"required,min=3,max=100"`
	Email    string `json:"email" binding:"required,email"`
	Age      int    `json:"age" binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

type ListUsersQuery struct {
	Page    int    `form:"page" binding:"omitempty,min=1"`
	PerPage int    `form:"per_page" binding:"omitempty,min=1,max=100"`
	Sort    string `form:"sort" binding:"omitempty,oneof=name created_at"`
}
```

`ListUsersQuery` dibaca dari query string dengan `c.ShouldBindQuery`, jadi tag namanya `form`, bukan `json` (lihat bab [Tag binding & Sumber Data](#gin-validation--binding-sumber)).

## Error bawaan Gin

**Kegunaan:** tahu persis apa yang dikirim ke client kalau error dari `ShouldBindJSON` langsung dibalas tanpa diolah, supaya jelas kenapa perlu dirapikan.

Handler paling sederhana membalas `err.Error()` apa adanya:

```go
func RegisterRaw(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.Status(http.StatusCreated)
}
```

Dengan body `{"name":"Jo","email":"jo@","age":15,"password":"123"}`, balasannya `400`:

```json
{"error":"Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag\nKey: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag\nKey: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag\nKey: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"}
```

Masalahnya:

- **Nama field memakai nama Go** (`Name`, `Email`), padahal frontend mengenal nama JSON (`name`, `email`).
- **Pesannya teknis**, bukan kalimat untuk user.
- **Semua error digabung jadi satu string**, jadi frontend tidak bisa menaruh pesan merah di bawah input yang tepat.
- **Statusnya selalu 400**, baik untuk JSON rusak maupun gagal validasi.

Validator tidak berhenti di field pertama. Semua field yang gagal dilaporkan sekaligus, tapi setiap field hanya melaporkan **aturan pertama** yang gagal (`Name` gagal `min`, jadi `max` tidak dicek lagi).

## Isi error validasi: ValidationErrors dan FieldError

**Kegunaan:** mengambil informasi per field (nama, aturan, parameter, nilai) untuk menyusun pesan sendiri, menulis log, atau memilih status.

Kalau yang gagal adalah validasi, error dari `ShouldBindJSON` bertipe `validator.ValidationErrors`, yaitu daftar (slice) `validator.FieldError`. Satu item untuk satu field yang gagal. Ambil dengan `errors.As`:

```go
func LogValidation(err error) {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return // bukan error validasi: JSON rusak, body kosong, dll.
	}
	for _, fe := range verrs {
		log.Printf("field=%s tag=%s param=%s", fe.StructNamespace(), fe.Tag(), fe.Param())
	}
}
```

`errors.As(err, &x)` artinya "kalau error ini jenisnya sama dengan `x`, isi `x` lalu kembalikan `true`". Jangan pakai `err.(validator.ValidationErrors)` tanpa cek `ok`: kalau error-nya ternyata JSON rusak, program **panic**.

Hasil setiap method untuk `CreateOrderRequest` dengan body `{"items":[{"product_id":"p1","qty":2},{"product_id":"p2","qty":0}]}` (barang kedua gagal `gte=1`). Kolom kanan setelah `RegisterTagNameFunc` dipasang (bagian berikutnya):

| Method | Tanpa `RegisterTagNameFunc` | Dengan `RegisterTagNameFunc` |
| --- | --- | --- |
| `Field()` | `Qty` | `qty` |
| `StructField()` | `Qty` | `Qty` |
| `Namespace()` | `CreateOrderRequest.Items[1].Qty` | `CreateOrderRequest.items[1].qty` |
| `StructNamespace()` | `CreateOrderRequest.Items[1].Qty` | `CreateOrderRequest.Items[1].Qty` |
| `Tag()` | `gte` | `gte` |
| `Param()` | `"1"` (selalu string) | `"1"` |
| `Value()` | `0` | `0` |
| `Kind()` | `int` | `int` |
| `Error()` | `Key: 'CreateOrderRequest.Items[1].Qty' Error:Field validation for 'Qty' failed on the 'gte' tag` | `Key: 'CreateOrderRequest.items[1].qty' Error:Field validation for 'qty' failed on the 'gte' tag` |

Yang paling sering dipakai:

- `Namespace()` untuk nama field di respons. `Field()` cuma `qty`, tidak jelas barang yang mana. `Namespace()` berisi jalur lengkapnya, `items[1].qty`.
- `Tag()` dan `Param()` untuk menyusun pesan: `gte` + `1` → "qty minimal 1".
- `StructNamespace()` untuk log, karena nama Go lebih mudah dicari di kode.

**Jebakan:** `Value()` berisi apa pun yang dikirim user, termasuk password. Sembunyikan dulu sebelum ditulis ke log.

## Nama field mengikuti JSON

**Kegunaan:** frontend mencocokkan error dengan input form lewat nama JSON (`email`, `items[1].qty`). Nama Go (`Email`, `Items[1].Qty`) tidak dikenal frontend.

Validator Gin bisa diambil lewat `binding.Validator.Engine()`. Hasilnya bertipe `any`, jadi diubah dulu ke `*validator.Validate`, lalu daftarkan `RegisterTagNameFunc`:

```go
package main

import (
	"reflect"
	"strings"

	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
)

// SetupValidator dipanggil sekali di main, sebelum router dibuat.
func SetupValidator() {
	v, ok := binding.Validator.Engine().(*validator.Validate)
	if !ok {
		return // validator Gin sudah diganti (lihat bab Mengganti Validator Gin)
	}
	v.RegisterTagNameFunc(fieldName)
}

// fieldName memilih nama yang dikenal client:
// tag json dulu, lalu form (query), uri, header.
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
	return "" // tidak ada tag: pakai nama Go
}
```

Cara kerjanya:

- `binding.Validator` adalah validator yang dipakai semua `ShouldBind...`. `Engine()` mengembalikan `*validator.Validate` di dalamnya (validator v10 yang dibuat Gin dengan tag `binding`).
- `ok` bernilai `false` kalau `binding.Validator` sudah diganti dengan validator lain yang `Engine()`-nya bukan `*validator.Validate`.
- `fieldName` dipanggil sekali per field. Hasilnya dipakai di `Field()` dan `Namespace()`. Karena tag `json` dicek dulu lalu `form`, struct body (`json:"per_page"`) dan struct query (`form:"per_page"`) sama-sama menghasilkan `per_page`.
- `json:"-"` atau tidak ada tag sama sekali: fungsinya mengembalikan `""`, lalu validator memakai nama Go.
- Parameter aturan tetap nama Go. Misalnya `eqfield=Password` tetap ditulis `Password`.

**Panggil sebelum request pertama.** Validator menyimpan (cache) informasi setiap struct saat struct itu pertama kali divalidasi. Kalau `RegisterTagNameFunc` dipanggil setelah sebuah struct pernah divalidasi, struct itu **tetap** memakai nama Go (sudah dites: `Field()` tetap `Qty`). Cache-nya per tipe struct: kalau `Item` sudah pernah divalidasi sendiri (misalnya lewat endpoint bulk yang menerima `[]Item`) sebelum `RegisterTagNameFunc` dipasang, error `CreateOrderRequest` sesudahnya menjadi campuran, `items[1].Qty` (juga sudah dites). Karena itu panggil `SetupValidator()` di `main`, sebelum router dibuat.

## FieldErrors: dari ValidationErrors ke map field → pesan

**Kegunaan:** satu fungsi yang dipakai semua handler untuk membuat body `422`, supaya bentuk error di seluruh API sama.

Simpan sebagai `errors.go`:

```go
package main

import (
	"errors"
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/validator/v10"
)

// FieldErrors mengubah error validasi menjadi map field → pesan.
// Hasilnya nil kalau err bukan error validasi.
func FieldErrors(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fieldPath(fe)] = message(fe)
	}
	return out
}

// "CreateOrderRequest.items[1].qty" → "items[1].qty"
func fieldPath(fe validator.FieldError) string {
	ns := fe.Namespace()
	if i := strings.IndexByte(ns, '.'); i >= 0 {
		return ns[i+1:]
	}
	return ns
}

func message(fe validator.FieldError) string {
	f, p := fe.Field(), fe.Param()
	switch fe.Tag() {
	case "required":
		return f + " wajib diisi"
	case "email":
		return f + " harus berupa email yang valid"
	case "min", "max", "len":
		return sizeMessage(fe)
	case "gte":
		return fmt.Sprintf("%s minimal %s", f, p)
	case "lte":
		return fmt.Sprintf("%s maksimal %s", f, p)
	case "gt":
		return fmt.Sprintf("%s harus lebih dari %s", f, p)
	case "lt":
		return fmt.Sprintf("%s harus kurang dari %s", f, p)
	case "oneof":
		return fmt.Sprintf("%s harus salah satu dari: %s", f, p)
	case "unique":
		return f + " tidak boleh ada yang kembar"
	default:
		if msg, ok := customMessages[fe.Tag()]; ok {
			return strings.NewReplacer("{field}", f, "{param}", p).Replace(msg)
		}
		return f + " tidak valid"
	}
}

// customMessages: pesan untuk aturan buatan sendiri (bab Aturan Sendiri).
// {field} diganti nama field, {param} diganti parameter aturan.
var customMessages = map[string]string{}

// arti min/max/len tergantung tipe field
func sizeMessage(fe validator.FieldError) string {
	word := map[string]string{"min": "minimal", "max": "maksimal", "len": "harus tepat"}[fe.Tag()]
	switch fe.Kind() {
	case reflect.String:
		return fmt.Sprintf("%s %s %s karakter", fe.Field(), word, fe.Param())
	case reflect.Slice, reflect.Array, reflect.Map:
		return fmt.Sprintf("%s %s %s item", fe.Field(), word, fe.Param())
	default:
		return fmt.Sprintf("%s %s %s", fe.Field(), word, fe.Param())
	}
}
```

Cara kerjanya:

- `FieldErrors` mengembalikan `nil` kalau `err` bukan error validasi. Handler bisa memakainya sebagai pengecekan: `nil` = bukan salah aturan, berarti body-nya yang rusak.
- `fieldPath` membuang nama struct di depan jalur: `CreateOrderRequest.items[1].qty` menjadi `items[1].qty`. Frontend tidak perlu tahu nama struct Go kita.
- `message` menyusun kalimat dari `Tag()` dan `Param()`. Untuk `min`, `max`, dan `len`, artinya tergantung tipe (`Kind()`): string → jumlah karakter, slice/map → jumlah item, angka → nilainya.
- `customMessages` kosong dulu. Aturan buatan sendiri (bab [Aturan Sendiri](#gin-validation--custom)) menambah pesannya di sini. Aturan yang tidak dikenal jatuh ke `"<field> tidak valid"`.

Pesan dalam beberapa bahasa (Accept-Language) dibahas di bab [Pesan Error & Terjemahan](#gin-validation--terjemahan). Bentuk `FieldErrors(err) map[string]string`-nya tetap sama.

Contoh hasil dari data yang salah:

| Body | Hasil `FieldErrors` |
| --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | `age`: `age minimal 17`, `email`: `email harus berupa email yang valid`, `name`: `name minimal 3 karakter`, `password`: `password minimal 8 karakter` |
| `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | `items[1].product_id`: `product_id wajib diisi`, `items[1].qty`: `qty minimal 1` |
| `{"items":[]}` | `items`: `items minimal 1 item` |
| `{}` (ke `CreateOrderRequest`) | `items`: `items wajib diisi` |

**Catatan:** kalau body berupa array JSON langsung (`[{...}]`) dan di-bind ke slice, error-nya `binding.SliceValidationError`, bukan `ValidationErrors`, jadi `FieldErrors` mengembalikan `nil`. Bungkus array di dalam objek (`{"items": [...]}`), lihat bab [Slice, Map & Struct Bertingkat](#gin-validation--nested).

## 400 atau 422: membedakan jenis error

**Kegunaan:** frontend dan aplikasi mobile perlu tahu apakah yang salah adalah isi form (tampilkan pesan per field) atau request-nya sendiri rusak (bug di client, tampilkan pesan umum).

Error selain validasi berasal dari decoder JSON (`encoding/json`, yang dipakai Gin secara bawaan) atau dari pengubahan string query ke angka. Masing-masing punya tipe sendiri:

| Penyebab | Contoh input | Tipe error | Status |
| --- | --- | --- | --- |
| Gagal aturan `binding` | `{"name":"Jo"}` | `validator.ValidationErrors` | 422 |
| Body kosong | (tidak ada body) | `io.EOF` | 400 |
| JSON terpotong | `{"name":"Budi"` | `io.ErrUnexpectedEOF` | 400 |
| JSON rusak | `{"name":}` | `*json.SyntaxError` | 400 |
| Tipe salah | `{"age":"dua puluh"}` | `*json.UnmarshalTypeError` | 400 |
| Field tidak dikenal | `{"role":"admin"}` | error biasa, teks `json: unknown field "role"` | 400 |
| Format waktu salah | `{"check_in":"2026-12-20"}` ke `time.Time` | `*time.ParseError` | 400 |
| Query bukan angka | `?page=abc` | `*strconv.NumError` | 400 |
| Body terlalu besar | lebih dari batas `MaxBytesReader` | `*http.MaxBytesError` | 413 |
| Lupa `&` di `ShouldBindJSON(req)` | (apa saja) | `*json.InvalidUnmarshalError` | 500 |

Simpan sebagai `bind.go`:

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
)

// BindError membalas error dari ShouldBind... dengan status yang tepat.
func BindError(c *gin.Context, err error) {
	if errs := FieldErrors(err); errs != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs}) // 422
		return
	}
	status, msg := inputError(err)
	if status == http.StatusInternalServerError {
		_ = c.Error(err) // bug di kode kita: catat, jangan tunjukkan ke client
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
		return http.StatusRequestEntityTooLarge, fmt.Sprintf("body maksimal %d byte", tooBig.Limit)
	case errors.Is(err, io.EOF):
		return http.StatusBadRequest, "body kosong"
	case errors.Is(err, io.ErrUnexpectedEOF):
		return http.StatusBadRequest, "JSON tidak lengkap"
	case errors.As(err, &syntaxErr):
		return http.StatusBadRequest, fmt.Sprintf("JSON rusak di byte ke-%d", syntaxErr.Offset)
	case errors.As(err, &typeErr):
		return http.StatusBadRequest, fmt.Sprintf("%s harus bertipe %s", typeErr.Field, typeErr.Type)
	case strings.HasPrefix(err.Error(), "json: unknown field "):
		return http.StatusBadRequest, "field tidak dikenal: " + strings.TrimPrefix(err.Error(), "json: unknown field ")
	case errors.As(err, &timeErr):
		return http.StatusBadRequest, fmt.Sprintf("%q bukan format waktu RFC 3339 (contoh 2026-12-20T14:00:00+07:00)", timeErr.Value)
	case errors.As(err, &numErr):
		return http.StatusBadRequest, fmt.Sprintf("%q bukan angka", numErr.Num)
	case errors.As(err, &badTarget):
		return http.StatusInternalServerError, "internal server error"
	default:
		return http.StatusBadRequest, "input tidak valid"
	}
}
```

Cara kerjanya:

- `BindError` mencoba `FieldErrors` dulu. Kalau hasilnya bukan `nil`, berarti gagal validasi → `422` dengan map error.
- Selain itu, `inputError` memilih status dan pesan berdasarkan tipe error, dengan `errors.As` (untuk tipe pointer) dan `errors.Is` (untuk nilai tetap seperti `io.EOF`).
- `*http.MaxBytesError` dicek pertama, karena body yang terlalu besar juga membuat decoder berhenti di tengah.
- Field tidak dikenal tidak punya tipe khusus, jadi dicek dari awalan teks `json: unknown field `.
- `*json.InvalidUnmarshalError` muncul kalau kita lupa `&` (`c.ShouldBindJSON(req)`). Itu bug di kode kita, bukan salah client, jadi dibalas `500`. `c.Error(err)` menyimpan error-nya di context, dan middleware Logger bawaan `gin.Default()` mencetaknya: `Error #01: json: Unmarshal(non-pointer main.RegisterRequest)`.
- Isi `typeErr.Field` adalah jalur JSON tanpa nomor index. Untuk `{"items":[{"product_id":"p1","qty":"2"}]}` isinya `items.qty`.

```anim
{
  "title": "Urutan pengecekan di BindError",
  "layout": "graph",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`ShouldBindJSON` gagal"},
    {"id": "fe", "label": "`FieldErrors` bukan `nil`?", "sub": "gagal validasi", "kind": "decision"},
    {"id": "s422", "label": "422", "sub": "map error per field", "kind": "end"},
    {"id": "big", "label": "`*http.MaxBytesError`?", "sub": "body terlalu besar", "kind": "decision"},
    {"id": "s413", "label": "413", "kind": "end"},
    {"id": "known", "label": "error input yang dikenal?", "sub": "kosong, JSON rusak, tipe salah, …", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "pesan sesuai error", "kind": "end"},
    {"id": "bug", "label": "lupa `&`?", "sub": "`InvalidUnmarshalError`", "kind": "decision"},
    {"id": "s500", "label": "500", "sub": "`c.Error(err)` mencatatnya", "kind": "end"},
    {"id": "def", "label": "400", "sub": "`input tidak valid`", "kind": "end"}
  ],
  "edges": [
    {"from": "h", "to": "fe", "label": "`err`"},
    {"from": "fe", "to": "s422", "label": "ya", "beside": true},
    {"from": "fe", "to": "big", "label": "tidak"},
    {"from": "big", "to": "s413", "label": "ya", "beside": true},
    {"from": "big", "to": "known", "label": "tidak"},
    {"from": "known", "to": "s400", "label": "ya", "beside": true},
    {"from": "known", "to": "bug", "label": "tidak"},
    {"from": "bug", "to": "s500", "label": "ya", "beside": true},
    {"from": "bug", "to": "def", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["h", "fe"], "edges": ["h>fe"], "token": {"edge": "h>fe", "label": "err"}, "text": "`ShouldBindJSON` gagal, jadi handler memanggil `BindError(c, err)` lalu `return`."},
    {"nodes": ["fe", "s422"], "edges": ["fe>s422"], "token": {"edge": "fe>s422", "label": "422"}, "text": "`BindError` mencoba `FieldErrors` dulu; kalau hasilnya bukan `nil`, berarti gagal validasi → `422` dengan map error."},
    {"nodes": ["big", "s413"], "edges": ["fe>big", "big>s413"], "token": {"edge": "fe>big", "label": "err"}, "text": "Selain itu, `inputError` memilih status dari tipe error. `*http.MaxBytesError` dicek pertama (`413`), karena body yang terlalu besar juga membuat decoder berhenti di tengah."},
    {"nodes": ["known", "s400"], "edges": ["big>known", "known>s400"], "token": {"edge": "big>known", "label": "err"}, "text": "Body kosong, JSON terpotong atau rusak, tipe salah, field tidak dikenal, format waktu salah, atau query bukan angka dibalas `400`."},
    {"nodes": ["bug", "s500"], "edges": ["known>bug", "bug>s500"], "token": {"edge": "known>bug", "label": "err"}, "text": "`*json.InvalidUnmarshalError` (lupa `&`) adalah bug di kode kita: `c.Error(err)` mencatatnya, lalu dibalas `500`."},
    {"nodes": ["def"], "edges": ["bug>def"], "token": {"edge": "bug>def", "label": "400"}, "text": "Tidak ada yang cocok: cabang `default` membalas `400` dengan pesan `input tidak valid`."},
    {"nodes": ["s413", "s400", "s500", "def"], "text": "Selain `422`, client menerima status itu dengan body `{\"message\": \"...\"}`."}
  ]
}
```

Handler menjadi pendek:

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

func Register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	// lanjut ke service, pakai c.Request.Context()
	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}

func CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items)})
}

func ListUsers(c *gin.Context) {
	var q ListUsersQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		BindError(c, err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"page": q.Page, "per_page": q.PerPage, "sort": q.Sort})
}
```

## Field yang tidak dikenal

**Kegunaan:** menolak field yang tidak seharusnya dikirim, misalnya `"role":"admin"` di form daftar, atau typo nama field di client (`"emial"`) yang kalau tidak ditolak akan diam-diam diabaikan.

Secara bawaan Gin **tidak** menolak field yang tidak dikenal. Body `{"name":"Budi","email":"budi@example.com","age":20,"password":"rahasia123","role":"admin"}` ke `RegisterRaw` dibalas `201`, dan `role` dibuang begitu saja.

Untuk menolaknya, nyalakan sekali di `main`:

```go
func StrictJSON() {
	binding.EnableDecoderDisallowUnknownFields = true
}
```

Setelah itu body yang sama dibalas `400` `{"message":"field tidak dikenal: \"role\""}` (lewat `BindError`).

Hal yang perlu diketahui:

- **Berlaku global**, untuk semua `ShouldBindJSON`, `BindJSON`, dan `ShouldBindBodyWithJSON` di seluruh aplikasi. Tidak bisa per route.
- **Hanya untuk struct.** Kalau target bind-nya `map[string]any`, semua key tetap diterima (sudah dites: `role` tetap ada di map).
- **Hanya untuk JSON.** Query string tidak terpengaruh: `/api/users?page=1&foo=bar` tetap `200`, `foo` diabaikan.
- **Pasang sebelum router jalan.** Ini variabel biasa, tidak aman diubah saat request sedang diproses.

## Batas ukuran body (413)

**Kegunaan:** mencegah client mengirim body raksasa (sengaja atau tidak) yang menghabiskan memori server, misalnya array 1 juta item ke `POST /orders`.

Gin tidak membatasi ukuran body JSON. Body 5 MB ke `ShouldBindJSON` tanpa pembatas tetap dibaca seluruhnya (sudah dites). Batasnya dipasang sendiri dengan `http.MaxBytesReader` dari library standar, lewat middleware:

```go
package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

// MaxBodyBytes membatasi ukuran body untuk semua route di bawahnya.
func MaxBodyBytes(limit int64) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, limit)
		c.Next()
	}
}
```

Cara kerjanya:

- `http.MaxBytesReader` membungkus body. Begitu sudah lebih dari `limit` byte yang dibaca, pembacaan berikutnya gagal dengan `*http.MaxBytesError`.
- Error itu sampai ke handler lewat `ShouldBindJSON`, lalu `BindError` membalas `413` `{"message":"body maksimal 1048576 byte"}`.
- Body yang pas di bawah batas lolos seperti biasa (sudah dites dengan body 1.048.549 byte dan batas 1 MB → `201`).
- Middleware ini dipasang di group, jadi bisa dibuat berbeda per group. Misalnya 1 MB untuk API JSON dan lebih besar untuk route upload.

**Kalau memakai `BindJSON`** (tanpa "Should"): sejak Gin v1.12.0, `BindJSON` sendiri sudah membalas `413` untuk `*http.MaxBytesError` (di source: `MustBindWith`), dan `400` untuk error lain. Tapi status-nya langsung terkunci dan body-nya kosong, jadi tetap lebih fleksibel memakai `ShouldBindJSON` + `BindError`.

## Menyatukan semuanya

**Kegunaan:** urutan setup di `main` yang lengkap, untuk dicontoh di project sendiri.

```go
package main

import (
	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
)

func newRouter() *gin.Engine {
	SetupValidator()
	binding.EnableDecoderDisallowUnknownFields = true // tolak field yang tidak dikenal

	router := gin.Default()
	api := router.Group("/api", MaxBodyBytes(1<<20)) // body maksimal 1 MB
	api.POST("/register", Register)
	api.POST("/orders", CreateOrder)
	api.GET("/users", ListUsers)
	return router
}

func main() {
	newRouter().Run(":8080")
}
```

Urutannya penting: `SetupValidator()` dan `EnableDecoderDisallowUnknownFields` dipanggil **sebelum** router menerima request.

Hasil tes semua kasus (lewat `httptest` dan `router.ServeHTTP`):

| Request | Status | Body |
| --- | --- | --- |
| `POST /api/register` `{"name":"Budi","email":"budi@example.com","age":20,"password":"rahasia123"}` | 201 | `{"name":"Budi"}` |
| `POST /api/register` `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"errors":{"age":"age minimal 17","email":"email harus berupa email yang valid","name":"name minimal 3 karakter","password":"password minimal 8 karakter"}}` |
| `POST /api/register` (body kosong) | 400 | `{"message":"body kosong"}` |
| `POST /api/register` `{"name":"Budi"` | 400 | `{"message":"JSON tidak lengkap"}` |
| `POST /api/register` `{"name":}` | 400 | `{"message":"JSON rusak di byte ke-9"}` |
| `POST /api/register` `{"name":"Budi","age":"dua puluh"}` | 400 | `{"message":"age harus bertipe int"}` |
| `POST /api/register` data benar + `"role":"admin"` | 400 | `{"message":"field tidak dikenal: \"role\""}` |
| `POST /api/register` body lebih dari 1 MB | 413 | `{"message":"body maksimal 1048576 byte"}` |
| `POST /api/orders` `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | 422 | `{"errors":{"items[1].product_id":"product_id wajib diisi","items[1].qty":"qty minimal 1"}}` |
| `POST /api/orders` `{"items":[]}` | 422 | `{"errors":{"items":"items minimal 1 item"}}` |
| `POST /api/orders` `{"items":[{"product_id":"p1","qty":"2"}]}` | 400 | `{"message":"items.qty harus bertipe int"}` |
| `GET /api/users?page=2&per_page=20&sort=name` | 200 | `{"page":2,"per_page":20,"sort":"name"}` |
| `GET /api/users?page=0&per_page=500&sort=price` | 422 | `{"errors":{"per_page":"per_page maksimal 100","sort":"sort harus salah satu dari: name created_at"}}` |
| `GET /api/users?page=abc` | 400 | `{"message":"\"abc\" bukan angka"}` |

Yang bisa dilihat:

- `page=0` lolos karena `omitempty`: angka `0` dianggap kosong, jadi `min=1` tidak dicek.
- Nama field di query (`per_page`) berasal dari tag `form`, karena `fieldName` mencoba `form` setelah `json`.
- Tipe salah (`"qty":"2"`) adalah `400`, bukan `422`. Decoder JSON berhenti sebelum validasi sempat jalan, jadi error validasi lain di body yang sama belum diketahui.

**Gampangnya:** pasang `RegisterTagNameFunc` lewat `binding.Validator.Engine()` sebelum request pertama, pakai `FieldErrors` untuk membuat `422 {"errors": {...}}`, dan biarkan `BindError` memilih `400`, `413`, atau `500` untuk error selain validasi.
