**Validasi** artinya mengecek data dari user **sebelum** dipakai. Contohnya: nama tidak boleh kosong, email harus berformat email, umur minimal 17. Kalau datanya salah, request langsung ditolak di awal, jadi kode setelahnya (simpan ke database, kirim email, dll.) tidak perlu khawatir datanya aneh.

Gin sudah membawa validator sendiri. Di dalam package `github.com/gin-gonic/gin/binding` ada library `github.com/go-playground/validator/v10` yang sudah terpasang. Jadi di Gin cukup dua hal:

1. Tulis aturan di tag **`binding`** di samping field struct.
2. Panggil **`c.ShouldBindJSON(&req)`**. Method ini membaca body JSON **dan** memvalidasinya sekaligus.

Versi yang dipakai di seluruh koleksi ini:

| Komponen | Versi |
| --- | --- |
| Gin (`github.com/gin-gonic/gin`) | v1.12.0 |
| validator (`github.com/go-playground/validator/v10`) | v10.30.1, ikut terpasang bersama Gin |
| Go | 1.25 atau lebih baru (syarat minimal Gin v1.12.0) |

## Setup

**Kegunaan:** memulai project API baru dengan Gin, atau menambahkan validasi ke project Gin yang sudah ada. Tidak perlu install library validasi terpisah.

```bash
mkdir belajar-gin-validation && cd belajar-gin-validation
go mod init belajar-gin-validation
go get github.com/gin-gonic/gin@v1.12.0
```

Validator ikut terunduh sebagai dependency Gin. Cek versinya:

```bash
go list -m github.com/go-playground/validator/v10
```

```text
github.com/go-playground/validator/v10 v10.30.1
```

Package validator baru perlu di-import sendiri kalau kode kita memakai tipenya, misalnya `validator.ValidationErrors` untuk membaca error. Setelah menambah import, jalankan `go mod tidy` supaya `go.mod` ikut rapi.

## Struct yang dipakai

**Kegunaan:** contoh yang sama dipakai di semua bab, jadi tidak perlu mempelajari struct baru setiap kali pindah bab.

```go
// pendaftaran akun: dipakai di hampir semua bab
type RegisterRequest struct {
	Name     string `json:"name"     binding:"required,min=3,max=100"`
	Email    string `json:"email"    binding:"required,email"`
	Age      int    `json:"age"      binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

// alamat: dipakai di bab Slice, Map & Struct Bertingkat
type Address struct {
	City    string `json:"city"     binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

// pesanan berisi beberapa item
type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty"        binding:"gte=1,lte=100"`
}
```

Setiap field punya dua tag:

- **`json:"..."`**: nama field di body JSON yang dikirim client.
- **`binding:"..."`**: aturan validasinya, dipisah koma. **Semua** aturan harus terpenuhi.

Arti aturan di `RegisterRequest`:

| Field | Aturan | Artinya |
| --- | --- | --- |
| `Name` | `required,min=3,max=100` | wajib diisi, 3 sampai 100 karakter |
| `Email` | `required,email` | wajib diisi, harus berformat email |
| `Age` | `gte=17,lte=120` | angka 17 sampai 120 (`gte` = lebih besar atau sama dengan, `lte` = lebih kecil atau sama dengan) |
| `Password` | `required,min=8` | wajib diisi, minimal 8 karakter |

`dive` di `CreateOrderRequest` artinya "cek juga setiap item di dalam slice". Field yang tipenya struct lain (misalnya `Address`) dicek otomatis tanpa tag apa pun, tetapi isi slice dan map hanya dicek kalau ada `dive`. Penjelasannya ada di [bab Slice, Map & Struct Bertingkat](#gin-validation--nested).

## Handler pertama

**Kegunaan:** endpoint yang menerima body JSON dari client, misalnya `POST /register`, `POST /login`, atau `POST /orders`.

Buat `main.go`:

```go
package main

import (
	"log"
	"net/http"

	"github.com/gin-gonic/gin"
)

type RegisterRequest struct {
	Name     string `json:"name"     binding:"required,min=3,max=100"`
	Email    string `json:"email"    binding:"required,email"`
	Age      int    `json:"age"      binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}

	// data sudah valid: simpan ke database, dll.
	c.JSON(http.StatusCreated, gin.H{"name": req.Name, "email": req.Email})
}

func main() {
	router := gin.Default()
	router.POST("/register", register)
	log.Fatal(router.Run(":8080"))
}
```

Jalankan dengan `go run .`, lalu kirim data yang benar dari terminal lain:

```bash
curl -X POST localhost:8080/register \
  -d '{"name":"Jason","email":"jason@mail.com","age":25,"password":"rahasia123"}'
```

```text
{"email":"jason@mail.com","name":"Jason"}
```

Status `201`. Sekarang kirim data yang sengaja dibuat salah:

```bash
curl -X POST localhost:8080/register \
  -d '{"name":"Jo","email":"jo@","age":15,"password":"123"}'
```

```text
{"error":"Key: 'RegisterRequest.Name' Error:Field validation for 'Name' failed on the 'min' tag\nKey: 'RegisterRequest.Email' Error:Field validation for 'Email' failed on the 'email' tag\nKey: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag\nKey: 'RegisterRequest.Password' Error:Field validation for 'Password' failed on the 'min' tag"}
```

Status `400`. Keempat field gagal, dan keempatnya dilaporkan sekaligus.

Hal yang perlu diketahui dari handler ini:

- **Tidak ada langkah validasi terpisah.** `ShouldBindJSON` membaca JSON ke `req`, lalu langsung menjalankan aturan di tag `binding`. Kalau `err == nil`, data sudah lolos semua aturan.
- **`ShouldBindJSON` tidak peduli header `Content-Type`.** Contoh `curl` di atas tidak mengirim `Content-Type: application/json`, dan body tetap dibaca sebagai JSON.
- **Setelah membalas error, handler harus `return`.** Gin tidak berhenti sendiri. Tanpa `return`, kode di bawahnya tetap jalan dan membalas dua kali.

## Apa yang dibalas kalau gagal

**Kegunaan:** menentukan balasan API saat input salah, supaya frontend tahu field mana yang harus diperbaiki dan bisa membedakan "datanya salah" dari "request-nya rusak".

`ShouldBindJSON` **tidak membalas apa pun sendiri**. Method ini hanya mengembalikan `error`, dan handler kita yang memutuskan status serta isi balasannya. Handler di atas memakai `err.Error()` apa adanya. Hasilnya untuk berbagai body (diukur dengan handler di atas):

| Body yang dikirim | Status | Isi `error` |
| --- | --- | --- |
| `{"name":"Jason","email":"jason@mail.com","password":"rahasia123"}` | 400 | `Key: 'RegisterRequest.Age' Error:Field validation for 'Age' failed on the 'gte' tag` |
| `{"name":"Jason"` | 400 | `unexpected EOF` |
| (kosong) | 400 | `EOF` |
| `{"name":"Jason","age":"25"}` | 400 | `json: cannot unmarshal string into Go struct field RegisterRequest.age of type int` |

Dari tabel ini:

- **Baris pertama adalah jebakan.** `Age` tidak dikirim, jadi nilainya `0`, dan `0` gagal di `gte=17`. Field tanpa `required` tetap dicek kalau tidak memakai `omitempty`. Penjelasannya ada di [bab Aturan Bawaan](#gin-validation--tag-bawaan).
- **Baris 2 sampai 4 bukan error validasi.** Body-nya rusak, kosong, atau tipenya salah, jadi JSON gagal dibaca dan validasi **tidak sempat jalan**. Di baris terakhir, `email` dan `password` juga tidak ada, tapi yang dilaporkan hanya soal tipe `age`.
- **Pesan bawaannya teknis.** Nama field-nya nama Go (`Name`, bukan `name`), dan kalimatnya tidak cocok untuk ditampilkan ke user.

### Bentuk balasan di koleksi ini

Semua bab memakai bentuk balasan yang sama:

| Keadaan | Status | Body |
| --- | --- | --- |
| gagal validasi | 422 | `{"errors": {"<field json>": "<pesan>"}}` |
| body rusak atau kosong | 400 | `{"message": "..."}` |
| body terlalu besar | 413 | dibahas di bab Error Handling |

Untuk membedakan keduanya, cek apakah error-nya bertipe `validator.ValidationErrors` dengan `errors.As`:

```go
package main

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// fieldTags: field yang gagal → nama aturannya.
// Versi sementara; versi lengkap dengan pesan
// dan nama JSON ada di bab Error Handling.
func fieldTags(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil // bukan error validasi
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fe.Field()] = fe.Tag()
	}
	return out
}

func register(c *gin.Context) {
	var req RegisterRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}
```

Hasilnya:

| Body yang dikirim | Status | Balasan |
| --- | --- | --- |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"errors":{"Age":"gte","Email":"email","Name":"min","Password":"min"}}` |
| `{"name":"Jason"` | 400 | `{"message":"unexpected EOF"}` |
| (kosong) | 400 | `{"message":"EOF"}` |

Setiap item di `validator.ValidationErrors` mewakili satu field yang gagal. Dari setiap item bisa diambil `fe.Field()` (nama field), `fe.Tag()` (aturan yang gagal), dan `fe.Param()` (parameter aturan, misalnya `3` dari `min=3`).

Nama field di sini masih nama Go (`Name`) dan isinya masih nama aturan, bukan kalimat. Helper `FieldErrors` di [bab Error Handling](#gin-validation--error-handling) mengubahnya menjadi `{"name": "..."}` dengan pesan yang bisa dibaca user, dan [bab Pesan Error & Terjemahan](#gin-validation--terjemahan) membuat pesannya dalam bahasa Indonesia atau Inggris.

## Di balik layar: validator milik Gin

**Kegunaan:** memahami dari mana aturan `binding` dijalankan. Ini perlu saat menambah aturan sendiri, mengubah nama field di error, atau memasang terjemahan, karena semuanya didaftarkan ke validator yang sama.

Gin menyimpan validator-nya di variabel `binding.Validator`. Isi bawaannya dibuat di file `binding/default_validator.go` milik Gin, **sekali saja** saat pertama kali dipakai:

```go
// kode Gin v1.12.0 (binding/default_validator.go)
func (v *defaultValidator) lazyinit() {
	v.once.Do(func() {
		v.validate = validator.New()
		v.validate.SetTagName("binding")
	})
}
```

Dua baris itu punya akibat langsung:

| Kode Gin | Akibatnya |
| --- | --- |
| `SetTagName("binding")` | aturan dibaca dari tag `binding`. Tag `validate` **diabaikan** |
| `validator.New()` tanpa option | `required` pada field bertipe struct **tidak berlaku** (option `WithRequiredStructEnabled` tidak dipasang) |
| `once.Do` | satu validator dipakai semua request. Pengaturan tambahan cukup didaftarkan sekali di `main` |

Contoh tag `validate` yang diabaikan:

```go
type WrongTag struct {
	Name string `json:"name" validate:"required"`
}
```

Body `{}` untuk struct ini lolos `ShouldBindJSON` tanpa error (`err` bernilai `nil`), padahal `Name` kosong. Kalau menyalin struct dari contoh di luar Gin, ganti dulu `validate:` menjadi `binding:`.

Contoh `required` pada struct yang tidak berlaku:

```go
type Profile struct {
	Name    string  `json:"name"    binding:"required"`
	Address Address `json:"address" binding:"required"`
}
```

Body `{"name":"Jason"}` (tanpa `address`) gagal, tapi bukan di `Address`:

```text
Key: 'Profile.Address.City' Error:Field validation for 'City' failed on the 'required' tag
Key: 'Profile.Address.ZipCode' Error:Field validation for 'ZipCode' failed on the 'required' tag
```

`required` di `Address` dilewati, dan error-nya datang dari aturan di dalam `Address`. Cara menangani ini ada di [bab Slice, Map & Struct Bertingkat](#gin-validation--nested).

Validator Gin bisa diambil lewat `binding.Validator.Engine()`. Hasilnya bertipe `any`, jadi diubah dulu ke `*validator.Validate`:

```go
if v, ok := binding.Validator.Engine().(*validator.Validate); ok {
	// daftarkan pengaturan tambahan ke v di sini
	_ = v
}
```

Pola ini dipakai di bab-bab berikutnya: nama field JSON di error ([Error Handling](#gin-validation--error-handling)), aturan sendiri ([Aturan Sendiri](#gin-validation--custom)), dan terjemahan ([Pesan Error & Terjemahan](#gin-validation--terjemahan)). Kalau ingin mengganti validator Gin seluruhnya, lihat [bab Mengganti Validator Gin](#gin-validation--validator-sendiri).

## `gin.New` vs `gin.Default`, dan mode release

**Kegunaan:** menyiapkan router untuk production: log yang tidak terlalu ramai, dan server yang tidak memutus koneksi saat ada panic (misalnya karena salah ketik aturan di tag `binding`).

| | `gin.Default()` | `gin.New()` |
| --- | --- | --- |
| Middleware yang terpasang | `Logger` dan `Recovery` | tidak ada |
| Log setiap request | ya | tidak |
| Handler panic | dibalas 500, stack trace dicetak ke log | koneksi diputus, client tidak dapat balasan (`curl: (52) Empty reply from server`) |

Panic penting untuk validasi: aturan yang salah tulis (misalnya `binding:"required, email"` dengan spasi) membuat validator **panic** saat request pertama, bukan mengembalikan error. Penjelasannya ada di [bab Tag binding & Sumber Data](#gin-validation--binding-sumber). Jadi kalau memakai `gin.New()`, pasang `Recovery` sendiri:

```go
router := gin.New()
router.Use(gin.Logger(), gin.Recovery())
```

### Mode debug dan release

Secara bawaan Gin jalan di mode **debug**. Saat program mulai, Gin mencetak peringatan dan daftar route:

```text
[GIN-debug] [WARNING] Creating an Engine instance with the Logger and Recovery middleware already attached.

[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] POST   /register                 --> main.register (3 handlers)
[GIN-debug] [WARNING] You trusted all proxies, this is NOT safe. We recommend you to set a value.
Please check https://github.com/gin-gonic/gin/blob/master/docs/doc.md#dont-trust-all-proxies for details.
[GIN-debug] Listening and serving HTTP on :8080
```

Untuk production, pindah ke mode **release** dengan salah satu cara:

```bash
GIN_MODE=release go run .
```

```go
gin.SetMode(gin.ReleaseMode) // panggil sebelum gin.New() / gin.Default()
```

Di mode release semua baris `[GIN-debug]` hilang. Peringatan soal proxy juga hilang kalau memanggil `router.SetTrustedProxies(nil)` (artinya: tidak ada proxy yang dipercaya).

Validasi bekerja sama persis di kedua mode. Bedanya hanya satu: peringatan `[WARNING] Headers were already written` (muncul kalau status balasan ditimpa, dibahas di bab berikutnya) hanya dicetak di mode debug.

## Peta koleksi

**Kegunaan:** menemukan bab yang tepat untuk masalah yang sedang dihadapi.

| Bab | Isi |
| --- | --- |
| [Pengantar & Setup](#gin-validation--pengantar) | bab ini: handler pertama, balasan bawaan, validator milik Gin |
| [Tag binding & Sumber Data](#gin-validation--binding-sumber) | cara menulis tag `binding`; membaca dari JSON, query, path, header, form; `Bind` vs `ShouldBind` |
| [Aturan Bawaan](#gin-validation--tag-bawaan) | daftar aturan siap pakai: `required`, `min`, `oneof`, `email`, `eqfield`, `required_if`, dan lainnya |
| [Slice, Map & Struct Bertingkat](#gin-validation--nested) | `dive`, key map, struct di dalam struct |
| [Error Handling](#gin-validation--error-handling) | helper `FieldErrors`, nama field JSON, 400 vs 422, field tak dikenal, batas ukuran body |
| [Aturan Sendiri](#gin-validation--custom) | membuat aturan baru, alias, validasi level struct |
| [Pesan Error & Terjemahan](#gin-validation--terjemahan) | pesan bahasa Indonesia dan Inggris |
| [Opsional, Pointer & PATCH](#gin-validation--opsional-patch) | field opsional, pointer, endpoint PATCH |
| [Mengganti Validator Gin](#gin-validation--validator-sendiri) | memasang validator sendiri ke Gin |
| [Template Lengkap](#gin-validation--template) | project API lengkap yang memakai semuanya |
| [Cheat Sheet](#gin-validation--cheat-sheet) | ringkasan syntax dalam bentuk kartu |

## Ringkasan

| Yang perlu diingat | Keterangan |
| --- | --- |
| Tag aturan | `binding:"..."`, bukan `validate:"..."` |
| Membaca + memvalidasi | `c.ShouldBindJSON(&req)`, satu langkah |
| Lolos | `err == nil` |
| Gagal validasi | `err` berisi `validator.ValidationErrors`, balas 422 |
| Body rusak atau kosong | error lain (`EOF`, `unexpected EOF`, ...), balas 400 |
| Validator Gin | `binding.Validator.Engine().(*validator.Validate)`, dibuat dengan `validator.New()` + `SetTagName("binding")` |

**Apa yang dicek di sini, apa yang tidak:**

- **Dicek oleh validator:** bentuk data, misalnya wajib diisi, panjang teks, format email, angka positif.
- **Tidak dicek oleh validator:** hal yang perlu melihat database, misalnya "email sudah terdaftar" atau "stok cukup". Itu dicek di service, setelah validasi lolos.
- **Tetap butuh aturan di database** seperti `UNIQUE`. Kalau dua orang mendaftar dengan email yang sama di detik yang sama, keduanya bisa lolos pengecekan di kode. Hanya `UNIQUE` di database yang pasti menolak salah satunya.
