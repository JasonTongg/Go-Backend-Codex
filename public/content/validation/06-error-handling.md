Saat validasi gagal, validator tidak berhenti di field pertama. Error-nya berisi **semua** field yang gagal sekaligus. Untuk setiap field, kita bisa tahu nama field-nya, aturan (tag) yang gagal, dan parameternya. Bab ini menjelaskan cara membaca error itu, lalu mengubahnya menjadi respons API yang rapi untuk frontend.

## Dua jenis error

Error dari `validate.Struct` bisa berasal dari dua hal yang sangat berbeda:

| Tipe | Kapan muncul | Artinya |
| --- | --- | --- |
| `validator.ValidationErrors` | Ada field yang gagal aturan | Input user salah → balas status 400/422 |
| `*validator.InvalidValidationError` | `Struct(nil)`, `Struct(5)`, atau argumennya bukan struct | Ada bug di kode kita → balas status 500 |

Yang pertama salah user. Yang kedua salah programmer. Karena itu keduanya perlu dibedakan:

```go
err := validate.Struct(req)
if err != nil {
	var invalid *validator.InvalidValidationError
	if errors.As(err, &invalid) {
		return err // bug di kode kita sendiri, bukan salah user
	}

	var verrs validator.ValidationErrors
	if errors.As(err, &verrs) {
		for _, fe := range verrs {
			fmt.Println(fe.Field(), fe.Tag(), fe.Param())
		}
	}
}
```

Penjelasan:

- **`InvalidValidationError` = bug di kode kita sendiri.** Error ini muncul kalau kode kita salah memanggil `validate.Struct`, yaitu memberi sesuatu yang bukan struct. User tidak bisa memicunya lewat input apa pun. Contoh penyebabnya:

```go
validate.Struct(nil)            // lupa memberi data

var req *RegisterRequest        // pointer yang belum diisi (nil)
validate.Struct(req)

ids := []int{1, 2}
validate.Struct(ids)            // slice, bukan struct. Untuk ini pakai validate.Var
```

  Karena itu error-nya langsung dikembalikan (`return err`) supaya nanti dibalas `500` dan dicatat di log, bukan dikirim ke user sebagai "input salah".
- `ValidationErrors` sebenarnya adalah `[]FieldError`, yaitu daftar (slice). Setiap item mewakili satu field yang gagal.
- `errors.As(err, &x)` artinya "kalau error ini jenisnya sama dengan `x`, isi `x` dengan error itu, lalu kembalikan `true`".

**Kenapa pakai `errors.As`, bukan `err.(validator.ValidationErrors)`?** Cara kedua (disebut *type assertion*) langsung memaksa error dianggap `ValidationErrors`. Kalau ternyata error-nya `InvalidValidationError`, program **panic** (crash). `errors.As` hanya mengembalikan `false`, jadi aman.

## Informasi yang bisa diambil dari setiap error (method FieldError)

Setiap item di daftar error punya beberapa method untuk mengambil informasinya. Contoh di bawah memakai field ini, diisi `"abc"`, dan `RegisterTagNameFunc` sudah dipasang supaya nama field mengikuti JSON (lihat bagian berikutnya):

```go
type RegisterRequest struct {
	Password string `json:"password" validate:"required,min=8"`
}
```

| Method | Hasil | Keterangan |
| --- | --- | --- |
| `Tag()` | `min` | Aturan yang gagal. Kalau memakai alias, isinya nama alias |
| `ActualTag()` | `min` | Aturan asli yang gagal. Hanya beda dengan `Tag()` kalau memakai alias |
| `Param()` | `8` | Parameter aturan, selalu berupa `string` |
| `Field()` | `password` | Nama field. Pakai nama JSON kalau `RegisterTagNameFunc` dipasang |
| `StructField()` | `Password` | Nama field di Go, selalu |
| `Namespace()` | `RegisterRequest.password` | Jalur lengkap field, memakai nama dari `RegisterTagNameFunc` |
| `StructNamespace()` | `RegisterRequest.Password` | Jalur lengkap field, memakai nama Go |
| `Value()` | `"abc"` | Nilai yang gagal, bertipe `interface{}` (bisa tipe apa saja) |
| `Kind()` | `string` | Jenis dasar tipe datanya (`reflect.Kind`), misalnya string, int, slice |
| `Type()` | `string` | Tipe data lengkapnya (`reflect.Type`) |
| `Error()` | `Key: 'RegisterRequest.password' Error:Field validation for 'password' failed on the 'min' tag` | Pesan bawaan. Cocok untuk log, **bukan** untuk ditampilkan ke user |
| `Translate(trans)` | `panjang minimal password adalah 8 karakter` | Pesan dari translator (lihat bab Pesan Error & Terjemahan) |

Yang paling sering dipakai: `Field()` (field mana), `Tag()` (aturan apa), dan `Param()` (angkanya).

### Contoh memakai semua method

Program di bawah sengaja membuat 3 error sekaligus, lalu mencetak hasil setiap method. Ketiganya dipilih supaya perbedaan antar method kelihatan:

- `Password`: error biasa
- `Phone`: memakai **alias** `phone_id` (alias = nama singkat untuk gabungan beberapa aturan, lihat bab Alias & Custom Validation)
- `Items[1].Qty`: field di dalam **slice**, jadi jalurnya panjang

```go
package main

import (
	"errors"
	"fmt"
	"reflect"
	"strings"

	"github.com/go-playground/locales/en"
	ut "github.com/go-playground/universal-translator"
	"github.com/go-playground/validator/v10"
	en_translations "github.com/go-playground/validator/v10/translations/en"
)

type Item struct {
	Qty int `json:"qty" validate:"gte=1"`
}

type RegisterRequest struct {
	Password string `json:"password" validate:"required,min=8"`
	Phone    string `json:"phone"    validate:"phone_id"`
	Items    []Item `json:"items"    validate:"dive"`
}

func main() {
	validate := validator.New(validator.WithRequiredStructEnabled())
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
		if name == "-" {
			return ""
		}
		return name
	})
	// alias: phone_id = nomor HP Indonesia diawali 08, 10-13 digit
	validate.RegisterAlias("phone_id", "startswith=08,numeric,min=10,max=13")

	// translator bahasa Inggris (penjelasan di bab Pesan Error & Terjemahan)
	enLocale := en.New()
	uni := ut.New(enLocale, enLocale)
	trans, _ := uni.GetTranslator("en")
	en_translations.RegisterDefaultTranslations(validate, trans)

	req := RegisterRequest{
		Password: "abc",                      // kurang dari 8 huruf
		Phone:    "0812",                     // kurang dari 10 digit
		Items:    []Item{{Qty: 2}, {Qty: 0}}, // barang kedua qty-nya 0
	}

	err := validate.Struct(req)
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return
	}
	for _, fe := range verrs {
		fmt.Println("----")
		fmt.Printf("Tag()             = %s\n", fe.Tag())
		fmt.Printf("ActualTag()       = %s\n", fe.ActualTag())
		fmt.Printf("Param()           = %q\n", fe.Param())
		fmt.Printf("Field()           = %s\n", fe.Field())
		fmt.Printf("StructField()     = %s\n", fe.StructField())
		fmt.Printf("Namespace()       = %s\n", fe.Namespace())
		fmt.Printf("StructNamespace() = %s\n", fe.StructNamespace())
		fmt.Printf("Value()           = %#v\n", fe.Value())
		fmt.Printf("Kind()            = %s\n", fe.Kind())
		fmt.Printf("Type()            = %s\n", fe.Type())
		fmt.Printf("Error()           = %s\n", fe.Error())
		fmt.Printf("Translate(trans)  = %s\n", fe.Translate(trans))
	}
}
```

Output:

```text
----
Tag()             = min
ActualTag()       = min
Param()           = "8"
Field()           = password
StructField()     = Password
Namespace()       = RegisterRequest.password
StructNamespace() = RegisterRequest.Password
Value()           = "abc"
Kind()            = string
Type()            = string
Error()           = Key: 'RegisterRequest.password' Error:Field validation for 'password' failed on the 'min' tag
Translate(trans)  = password must be at least 8 characters in length
----
Tag()             = phone_id
ActualTag()       = min
Param()           = "10"
Field()           = phone
StructField()     = Phone
Namespace()       = RegisterRequest.phone
StructNamespace() = RegisterRequest.Phone
Value()           = "0812"
Kind()            = string
Type()            = string
Error()           = Key: 'RegisterRequest.phone' Error:Field validation for 'phone' failed on the 'phone_id' tag
Translate(trans)  = phone must be at least 10 characters in length
----
Tag()             = gte
ActualTag()       = gte
Param()           = "1"
Field()           = qty
StructField()     = Qty
Namespace()       = RegisterRequest.items[1].qty
StructNamespace() = RegisterRequest.Items[1].Qty
Value()           = 0
Kind()            = int
Type()            = int
Error()           = Key: 'RegisterRequest.items[1].qty' Error:Field validation for 'qty' failed on the 'gte' tag
Translate(trans)  = qty must be 1 or greater
```

Yang bisa dilihat dari output ini:

- **`Tag()` vs `ActualTag()`** (error kedua): `Tag()` berisi nama alias yang kita tulis (`phone_id`). `ActualTag()` berisi aturan asli di dalam alias yang benar-benar gagal (`min`). `Param()` ikut aturan asli itu (`10`). Untuk tag biasa, keduanya sama.
- **`Field()` vs `Namespace()`** (error ketiga): `Field()` cuma `qty`, tidak jelas barang yang mana. `Namespace()` berisi jalur lengkap `items[1].qty`, jadi jelas barang kedua (index mulai dari 0).
- **Versi `Struct...`** selalu memakai nama Go (`Password`, `Items[1].Qty`), walaupun `RegisterTagNameFunc` dipasang.
- **`Value()`** berisi nilai yang dikirim user, dengan tipe aslinya: `"abc"` (string) dan `0` (int).
- **`Error()`** juga memakai nama dari `RegisterTagNameFunc` (`password`), dan untuk alias menyebut nama alias (`phone_id`).

### Dipakai untuk apa saja

Dalam praktik, method-method ini dipakai untuk dua hal: **pesan untuk user** dan **log untuk developer**.

| Method | Dipakai untuk | Contoh pemakaian |
| --- | --- | --- |
| `Namespace()` | nama field di respons API | `"items[1].qty"` supaya frontend tahu input mana yang merah |
| `Translate(trans)` | pesan siap pakai untuk user | `"qty must be 1 or greater"` |
| `Tag()` + `Param()` | menyusun pesan sendiri lewat `switch` | `case "min": "minimal " + fe.Param()` (lihat bagian di bawah) |
| `Kind()` | memilih kalimat yang pas untuk `min`/`max` | string: "minimal 8 karakter", int: "minimal 17" |
| `StructNamespace()` | log untuk developer | nama Go lebih mudah dicari di kode |
| `StructField()` | mengenali field tertentu di kode Go | menyembunyikan nilai `Password` di log |
| `Value()` | log nilai yang salah | membantu mencari tahu input apa yang dikirim user |
| `ActualTag()` | tahu aturan asli di balik alias | log: `phone_id` gagal karena `min` |
| `Error()` | log cepat tanpa format | `log.Println(fe.Error())` |
| `Type()` | jarang dipakai | membedakan tipe khusus seperti `time.Time` |

Contoh memakai beberapa method sekaligus: satu untuk balasan ke user, satu untuk log.

```go
for _, fe := range verrs {
	// 1. untuk user: nama field JSON + pesan yang mudah dibaca
	resp = append(resp, FieldErr{
		Field:   fieldPath(fe),       // dari Namespace(): "items[1].qty"
		Message: fe.Translate(trans), // "qty must be 1 or greater"
	})

	// 2. untuk developer: nama Go + aturan asli + nilainya
	value := fe.Value()
	if fe.StructField() == "Password" {
		value = "***" // jangan pernah menulis password ke log
	}
	log.Printf("validasi gagal: field=%s tag=%s actual=%s param=%s value=%v",
		fe.StructNamespace(), fe.Tag(), fe.ActualTag(), fe.Param(), value)
}
```

**Jebakan:** `Value()` berisi apa pun yang dikirim user, termasuk password, nomor kartu, atau token. Sembunyikan dulu sebelum ditulis ke log, seperti contoh di atas.

## Nama field di error mengikuti JSON

Secara bawaan, `Field()` berisi nama field Go (`Password`). Padahal frontend mengenal nama JSON-nya (`password`). Kalau server membalas `Password`, frontend tidak bisa mencocokkannya dengan input di form.

Solusinya: daftarkan fungsi ini **sekali** saat setup (penjelasan lengkap baris per baris ada di bab Pengantar & Setup):

```go
validate.RegisterTagNameFunc(func(f reflect.StructField) string {
	name := strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	if name == "-" {
		return ""
	}
	return name
})
```

Hal yang perlu diingat:

- **Panggil sebelum validasi pertama.** Validator menyimpan (cache) informasi setiap struct yang sudah pernah dicek. Struct yang sudah tersimpan tidak ikut berubah kalau fungsi ini dipasang belakangan.
- **Kalau fungsinya mengembalikan `""`**, nama Go yang dipakai. Atau, kalau memakai option `WithTagNameFuncBlankOmit()`, field itu dihilangkan dari jalur lengkap (`Namespace()`).
- **Parameter tag tetap nama Go.** Misalnya `eqfield=Password` tetap ditulis `Password`, bukan `password`.

## Membuat respons API

Bentuk balasan yang umum: satu map `field → pesan`, atau daftar (array) objek berisi field dan pesannya. Contoh di bawah memakai bentuk array:

```go
type FieldErr struct {
	Field   string `json:"field"`
	Message string `json:"message"`
}

func toFieldErrors(err error) []FieldErr {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make([]FieldErr, 0, len(verrs))
	for _, fe := range verrs {
		out = append(out, FieldErr{Field: fieldPath(fe), Message: message(fe)})
	}
	return out
}

// "RegisterRequest.items[0].qty" → "items[0].qty"
func fieldPath(fe validator.FieldError) string {
	ns := fe.Namespace()
	if i := strings.IndexByte(ns, '.'); i >= 0 {
		return ns[i+1:]
	}
	return ns
}
```

Cara kerjanya:

- `toFieldErrors` mengubah error validasi menjadi daftar `FieldErr`. Kalau error-nya bukan error validasi, hasilnya `nil`.
- `fieldPath` membuang nama struct di depan. `RegisterRequest.items[0].qty` menjadi `items[0].qty`, karena frontend tidak perlu tahu nama struct Go kita.
- `message` membuat kalimat untuk user (contohnya ada di bagian berikutnya).

Hasil JSON yang dikirim ke frontend:

```json
{
  "message": "validation failed",
  "errors": [
    { "field": "email", "message": "email harus berupa alamat email yang valid" },
    { "field": "items[0].qty", "message": "qty minimal 1" }
  ]
}
```

**Kenapa pakai `Namespace()`, bukan `Field()`?** Untuk data bertingkat (struct di dalam struct, atau slice), `Field()` hanya berisi `qty`. Frontend tidak tahu `qty` di barang yang mana. `Namespace()` berisi jalur lengkapnya, `items[0].qty`, jadi jelas yang salah adalah barang pertama.

## Membuat pesan sendiri dengan switch

Kalau tidak memakai translator (bab Pesan Error & Terjemahan), pesan bisa disusun sendiri dari `Tag()` dan `Param()`:

```go
func message(fe validator.FieldError) string {
	switch fe.Tag() {
	case "required":
		return fe.Field() + " wajib diisi"
	case "email":
		return fe.Field() + " harus berupa email yang valid"
	case "min":
		if fe.Kind() == reflect.String {
			return fmt.Sprintf("%s minimal %s karakter", fe.Field(), fe.Param())
		}
		return fmt.Sprintf("%s minimal %s", fe.Field(), fe.Param())
	case "max":
		return fmt.Sprintf("%s maksimal %s", fe.Field(), fe.Param())
	case "oneof":
		return fmt.Sprintf("%s harus salah satu dari: %s", fe.Field(), fe.Param())
	case "eqfield":
		return fe.Field() + " tidak sama dengan " + fe.Param()
	default:
		return fe.Field() + " tidak valid"
	}
}
```

Kenapa `min` mengecek `Kind()` dulu? Karena arti `min` berbeda tergantung tipenya:

- string: jumlah karakter ("minimal 8 karakter")
- angka: nilainya ("minimal 17")
- slice: jumlah isinya

## Status HTTP yang dipakai

| Kasus | Status |
| --- | --- |
| Body bukan JSON yang valid, atau gagal dibaca (decode) | `400 Bad Request` |
| JSON-nya valid, tapi gagal validasi | `422 Unprocessable Entity` (atau `400`, yang penting konsisten di seluruh API) |
| `InvalidValidationError` | `500`, dan dicatat di log karena ini bug |

Contoh di handler, satu status untuk setiap baris tabel di atas:

```go
var req RegisterRequest
if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
	http.Error(w, "body bukan JSON yang valid", http.StatusBadRequest) // 400
	return
}

err := validate.Struct(req)
var invalid *validator.InvalidValidationError
switch {
case errors.As(err, &invalid):
	log.Printf("bug: salah memanggil validate.Struct: %v", err) // catat di log
	http.Error(w, "internal server error", http.StatusInternalServerError) // 500
	return
case err != nil:
	// input user salah: kirim daftar field yang salah
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusUnprocessableEntity) // 422
	json.NewEncoder(w).Encode(map[string]any{
		"message": "validation failed",
		"errors":  toFieldErrors(err),
	})
	return
}
```

**Gampangnya:** pisahkan error karena bug (500) dari error karena input user (400/422). Untuk input user, kirim daftar field yang salah beserta pesannya, pakai `Namespace()` supaya frontend tahu persis field mana yang salah.
