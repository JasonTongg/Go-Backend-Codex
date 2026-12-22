Handler Gin tidak mengembalikan `error`. Tiap handler harus menulis jawabannya sendiri, jadi tanpa aturan, kode error tersebar di mana-mana: ada yang `c.JSON(500, gin.H{"error": err.Error()})`, ada yang `c.String(400, ...)`, dan pesan database bisa ikut bocor ke client. Bab ini membangun **satu tempat** yang mengubah semua error menjadi response seragam.

Semua status dan body di bab ini diukur dengan Gin v1.12.0 lewat `httptest`.

Bentuk response error yang dipakai di seluruh koleksi ini:

```json
{"error": {"code": "not_found", "message": "data tidak ditemukan"}}
```

`code` untuk dibaca program client, `message` untuk dibaca manusia.

## `c.Error` dan `c.Errors`

**Kegunaan:** mencatat error di handler lalu menyerahkan urusan response ke middleware, tanpa menulis `c.JSON(...)` di setiap tempat gagal.

`c.Error(err)` menambahkan error ke daftar `c.Errors` milik request. Ia **tidak** menulis response dan **tidak** menghentikan handler. Jadi tetap perlu `return`:

```go
router.GET("/products/:id", func(c *gin.Context) {
	product, err := findProduct(c.Param("id"))
	if err != nil {
		c.Error(err) // catat saja
		return       // wajib, c.Error tidak menghentikan fungsi
	}
	c.JSON(http.StatusOK, product)
})
```

`c.Errors` adalah daftar yang bisa dibaca middleware sesudah `c.Next()`. Dengan dua error yang dicatat (`pertama` dan `kedua` yang diberi tipe `ErrorTypePublic` dan meta `{"field":"name"}`):

| Ekspresi | Hasil |
| --- | --- |
| `len(c.Errors)` | `2` |
| `c.Errors.Last()` | error `kedua` |
| `c.Errors.Errors()` | `[pertama kedua]` |
| `c.Errors.ByType(gin.ErrorTypePublic)` | hanya `kedua` |
| `c.Errors.String()` | `Error #01: pertama`, `Error #02: kedua`, dan baris `Meta: map[field:name]` |
| `c.Errors.JSON()` (2 error) | `[{"error":"pertama"},{"error":"kedua","field":"name"}]` |
| `c.Errors.JSON()` (1 error) | objek tunggal: `{"error":"hanya satu"}` |

Hal-hal lain yang terukur:

- Bentuk `c.Errors.JSON()` berubah antara objek (1 error) dan array (lebih dari 1), jadi jangan dipakai langsung sebagai kontrak response API.
- `c.Error(nil)` **panic** dengan pesan `err is nil`.
- `c.Error` mengembalikan `*gin.Error` yang membungkus error asli dan mendukung `errors.Is` dan `errors.As`, jadi `errors.Is(c.Error(fmt.Errorf("w: %w", ErrNotFound)), ErrNotFound)` bernilai `true`.
- Tipe error: `ErrorTypePrivate` (bawaan), `ErrorTypePublic`, `ErrorTypeBind` (dipasang oleh `c.Bind...` saat gagal), dan `ErrorTypeRender`. Tipe bisa diubah dengan `.SetType(...)`, dan data tambahan dipasang dengan `.SetMeta(...)`.
- `c.AbortWithError(418, err)` sama dengan `AbortWithStatus(418)` ditambah `c.Error(err)`: status terkirim, body kosong, dan error tercatat di `c.Errors`. Berbeda dengan dugaan, ia tidak menulis pesan error ke client.

### Contoh pemakaian `c.Errors`: catat semua, jawab satu

**Kegunaan:** satu request bisa mengalami lebih dari satu error. Contohnya Redis mati (error kecil, request tetap lanjut ke database), lalu produknya tidak ada di database (error besar). Semua error perlu masuk log, tapi client cukup menerima satu jawaban.

Handler mencatat setiap error dengan `c.Error`. Error kecil tidak menghentikan handler, sedangkan error besar diikuti `return`:

```go
router.GET("/products/:id", func(c *gin.Context) {
	id := c.Param("id")
	if err := readCache(id); err != nil {
		c.Error(err) // error kecil: cache gagal, tetap lanjut ke database
	}
	product, err := findProduct(id)
	if err != nil {
		c.Error(err) // error besar: berhenti
		return
	}
	c.JSON(http.StatusOK, product)
})
```

Middleware membaca `c.Errors` **sesudah** `c.Next()`, yaitu sesudah handler selesai:

```go
func ErrorMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. catat SEMUA error ke log
		for _, e := range c.Errors {
			log.Printf("error di %s: %v", c.FullPath(), e.Err)
		}

		// 3. kalau handler sudah menulis response atau tidak ada error, selesai
		if c.Writer.Written() || len(c.Errors) == 0 {
			return
		}

		// 4. jawab client berdasarkan error TERAKHIR
		last := c.Errors.Last()
		if errors.Is(last, ErrNotFound) {
			c.JSON(http.StatusNotFound, gin.H{"error": last.Error()})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
	}
}

router.Use(ErrorMiddleware())
```

Data percobaan: Redis gagal untuk produk `2` dan `3`, dan produk `3` tidak ada di database.

| Request | Isi `c.Errors` | Log | Response |
| --- | --- | --- | --- |
| `GET /products/1` | kosong | tidak ada | `200 {"id":"1","name":"Kopi"}` |
| `GET /products/2` | `redis: connection refused` | 1 baris | `200 {"id":"2","name":"Kopi"}` |
| `GET /products/3` | `redis: connection refused`, `produk tidak ditemukan` | 2 baris | `404 {"error":"produk tidak ditemukan"}` |

Ada tiga hal yang perlu diperhatikan dari tabel itu:

- **Produk `2` tetap mendapat 200.** Error cache tercatat di log, tapi handler sudah menulis response sendiri, jadi langkah 3 menghentikan middleware sebelum menulis apa pun.
- **Produk `3` punya dua error.** Keduanya masuk log lewat `range c.Errors`, tapi client hanya menerima satu jawaban dari `c.Errors.Last()`, yaitu error yang membuat handler berhenti.
- **`errors.Is` bisa dipakai langsung pada `*gin.Error`**, karena `*gin.Error` membungkus error aslinya.

### Memilih error untuk client dengan `ByType`

**Kegunaan:** memisahkan pesan yang aman ditampilkan ke client dari pesan teknis yang hanya boleh masuk log, misalnya pesan dari database.

Tandai error yang boleh dilihat client dengan `.SetType(gin.ErrorTypePublic)`. Error tanpa tanda bertipe `ErrorTypePrivate`:

```go
router.Use(func(c *gin.Context) {
	c.Next()
	if len(c.Errors) == 0 {
		return
	}
	for _, e := range c.Errors.ByType(gin.ErrorTypePrivate) {
		log.Printf("private: %v", e.Err) // pesan teknis hanya ke log
	}
	c.JSON(http.StatusBadRequest, gin.H{"errors": c.Errors.ByType(gin.ErrorTypePublic).Errors()})
})

router.POST("/register", func(c *gin.Context) {
	c.Error(errors.New("email sudah dipakai")).SetType(gin.ErrorTypePublic)
	c.Error(errors.New("username terlalu pendek")).SetType(gin.ErrorTypePublic)
	c.Error(errors.New(`pq: duplicate key value violates unique constraint "users_email_key"`)) // private
})
```

| Yang diukur | Hasil |
| --- | --- |
| Response | `400 {"errors":["email sudah dipakai","username terlalu pendek"]}` |
| Log | `private: pq: duplicate key value violates unique constraint "users_email_key"` |

Pesan dari PostgreSQL tidak pernah sampai ke client. Di project sungguhan, pola yang lebih rapi adalah memakai tipe error sendiri (`AppError`) seperti di bagian berikutnya, lalu satu middleware terpusat yang memetakannya ke status code.

## Error domain dan `AppError`

**Kegunaan:** service dan repository tidak tahu apa itu HTTP. Mereka mengembalikan error biasa ("tidak ditemukan", "sudah ada"), dan lapisan HTTP yang memutuskan itu jadi `404` atau `409`.

Dua cara menyatakan error yang bisa dikenali:

```go
package main

import "errors"

// 1. Sentinel error: dibuat di service/repository, dibungkus dengan %w.
var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("conflict")
)

// 2. AppError: error yang sudah tahu status dan kodenya.
type AppError struct {
	Status  int
	Code    string
	Message string
	Err     error // penyebab asli, hanya untuk log
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code
}

func (e *AppError) Unwrap() error { return e.Err }
```

Sentinel dipakai di lapisan bawah dengan konteks tambahan: `fmt.Errorf("find product %s: %w", id, ErrNotFound)`. `AppError` dipakai untuk kasus yang spesifik di lapisan HTTP, misalnya aturan yang hanya berlaku di endpoint tertentu. Kalau butuh status khusus, `AppError` menang atas sentinel (lihat urutan di tabel pemetaan di bawah).

## Middleware error terpusat

**Kegunaan:** satu fungsi yang menentukan jawaban untuk setiap error. Mengubah format response error cukup di satu tempat.

Middleware ini jalan **sesudah** handler (`c.Next()` dulu), membaca `c.Errors`, lalu menulis response:

```go
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gin-gonic/gin"
)

type errBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func ErrorHandler(log *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()

		if len(c.Errors) == 0 || c.Writer.Written() {
			return // tidak ada error, atau handler sudah menjawab sendiri
		}
		last := c.Errors.Last()
		status, body := toResponse(last)
		if status >= 500 {
			// error asli hanya masuk log, tidak pernah ke client
			log.Error("request gagal",
				"method", c.Request.Method, "path", c.Request.URL.Path, "error", last.Err)
		}
		c.AbortWithStatusJSON(status, gin.H{"error": body})
	}
}

func toResponse(ge *gin.Error) (int, errBody) {
	err := ge.Err
	var appErr *AppError
	switch {
	case errors.As(err, &appErr):
		return appErr.Status, errBody{appErr.Code, appErr.Message}
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound, errBody{"not_found", "data tidak ditemukan"}
	case errors.Is(err, ErrConflict):
		return http.StatusConflict, errBody{"conflict", "data sudah ada"}
	case errors.Is(err, context.DeadlineExceeded):
		return http.StatusGatewayTimeout, errBody{"timeout", "server terlalu lama menjawab"}
	case ge.IsType(gin.ErrorTypeBind):
		return http.StatusBadRequest, errBody{"invalid_request", "body request tidak valid"}
	default:
		return http.StatusInternalServerError, errBody{"internal", "internal server error"}
	}
}
```

(`AppError`, `ErrNotFound`, dan `ErrConflict` dari bagian sebelumnya.) Aturan pemetaannya, dari atas ke bawah, **yang cocok pertama menang**:

| Error | Status | `code` |
| --- | --- | --- |
| `*AppError` | `Status` milik error itu | `Code` milik error itu |
| membungkus `ErrNotFound` | 404 | `not_found` |
| membungkus `ErrConflict` | 409 | `conflict` |
| membungkus `context.DeadlineExceeded` | 504 | `timeout` |
| bertipe `ErrorTypeBind` | 400 | `invalid_request` |
| lainnya | 500 | `internal` |

Cabang `default` adalah pengaman: error yang tidak dikenal (misalnya pesan driver database) selalu menjadi `500` dengan pesan generik. Kita tidak pernah menulis `err.Error()` ke response.

`errors.As` dan `errors.Is` bisa menemukan error asli walau sudah dibungkus berlapis (`fmt.Errorf("...: %w", err)`) dan walau sudah dibungkus `*gin.Error` oleh `c.Error`.

Pemasangan dan handler yang memakainya:

```go
router := gin.New()
router.Use(ErrorHandler(log), gin.CustomRecovery(func(c *gin.Context, recovered any) {
	c.Error(fmt.Errorf("panic: %v", recovered)) // jadi 500 lewat ErrorHandler
	c.Abort()
}))

router.GET("/products/:id", func(c *gin.Context) {
	if err := find(c.Param("id")); err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"id": c.Param("id")})
})

router.POST("/products", func(c *gin.Context) {
	var req struct {
		Name string `json:"name"`
	}
	if err := c.ShouldBindJSON(&req); err != nil {
		c.Error(err).SetType(gin.ErrorTypeBind)
		return
	}
	// ...
})
```

`ErrorHandler` dipasang **sebelum** Recovery, jadi Recovery berada di dalamnya: saat panic, Recovery menangkap dan mencatat error, lalu `ErrorHandler` yang menulis responsenya.

Hasil percobaan (fungsi `find` mengembalikan error sesuai id):

| Request | Error yang dicatat | Status | Body |
| --- | --- | --- | --- |
| `GET /products/7` | (tidak ada) | 200 | `{"id":"7"}` |
| `GET /products/0` | `ErrNotFound` dibungkus | 404 | `{"error":{"code":"not_found","message":"data tidak ditemukan"}}` |
| `GET /products/db` | `pq: password authentication failed...` | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |
| `POST /products` `{"name":"dup"}` | `ErrConflict` dibungkus | 409 | `{"error":{"code":"conflict","message":"data sudah ada"}}` |
| `POST /products` `{"name":"teapot"}` | `*AppError` 422 (membungkus `ErrConflict`) | 422 | `{"error":{"code":"teapot","message":"nama tidak boleh teapot"}}` |
| `POST /products` `{bad` | error JSON, `ErrorTypeBind` | 400 | `{"error":{"code":"invalid_request","message":"body request tidak valid"}}` |
| `GET /timeout` | `DeadlineExceeded` dibungkus | 504 | `{"error":{"code":"timeout","message":"server terlalu lama menjawab"}}` |

Baris `GET /products/db` menunjukkan inti bab ini: pesan asli database (yang memuat nama user) hanya masuk log:

```text
level=ERROR msg="request gagal" method=GET path=/products/db error="pq: password authentication failed for user \"app\""
```

Client hanya menerima `internal server error`. Baris `teapot` menunjukkan `AppError` menang atas sentinel yang dibungkusnya.

## Panic dan error

**Kegunaan:** membedakan kegagalan yang **diharapkan** (data tidak ada, input salah) dari **bug** (nil map, index di luar batas), karena penanganannya berbeda.

| | Error | Panic |
| --- | --- | --- |
| Contoh | produk tidak ada, email sudah dipakai | `m["a"] = 1` pada nil map |
| Dicatat dengan | `c.Error(err)` | tidak perlu, `Recovery` menangkap |
| Status | sesuai jenis error (4xx) | 500 |
| Dilaporkan ke client | pesan aman yang kita tulis | pesan generik |
| Masuk log | hanya kalau 5xx | selalu, lengkap dengan stack trace |

Jangan memakai `panic` untuk alur normal. Recovery adalah jaring pengaman untuk bug, bukan cara mengembalikan error. Dengan `Recovery` seperti di atas, handler yang panic karena nil map menghasilkan `500 {"error":{"code":"internal","message":"internal server error"}}`, dan log memuat `panic: assignment to entry in nil map`.

## 404 dan 405 dalam JSON

**Kegunaan:** client API mengharapkan JSON di semua kasus, termasuk saat salah alamat. Halaman `404 page not found` berupa teks polos merusak parser mereka.

Bawaan Gin membalas teks polos. Ganti dengan handler yang memakai jalur error yang sama:

```go
router.HandleMethodNotAllowed = true // tanpa ini, 405 tidak pernah muncul (jadi 404)

router.NoRoute(func(c *gin.Context) {
	c.Error(&AppError{Status: 404, Code: "route_not_found", Message: "route tidak ada"})
})
router.NoMethod(func(c *gin.Context) {
	c.Error(&AppError{Status: 405, Code: "method_not_allowed", Message: "method tidak diizinkan"})
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route tidak ada"}}` |
| `DELETE /products` (hanya ada `POST`) | 405 | `{"error":{"code":"method_not_allowed","message":"method tidak diizinkan"}}`, header `Allow: POST` |

Header `Allow` diisi Gin otomatis. `NoRoute` dan `NoMethod` menjalankan middleware global, termasuk `ErrorHandler`, itulah sebabnya cukup memakai `c.Error`. Detail 404 vs 405 ada di [bab Routing](#gin--routing).

## Error input: 400 dan 422

Kesalahan input dari client (body bukan JSON, field kurang, email tidak valid) adalah jenis error tersendiri dan punya bab sendiri. Di bab ini kita hanya memetakan error bind apa pun ke `400 invalid_request` (`ErrorTypeBind`). Untuk membedakan `400` (body rusak) dari `422` (isi melanggar aturan) dengan pesan per field, lihat [Validasi: Error Handling](#gin-validation--error-handling). Kedua bab ini bisa digabung: tambahkan satu cabang di `toResponse` yang memanggil `errors.As` untuk `validator.ValidationErrors`.

## Aturan praktis

- Handler: `c.Error(err)` lalu `return`. Jangan menulis `err.Error()` ke client.
- Service dan repository: kembalikan error biasa, bungkus dengan `%w` dan konteks.
- Satu `ErrorHandler` global yang memetakan error ke status dan menulis log untuk 5xx.
- Default selalu `500` dengan pesan generik.
- Recovery paling dalam di bawah `ErrorHandler`, dan `NoRoute`/`NoMethod` memakai jalur yang sama.

Selanjutnya: [Upload, File & Static](#gin--file-static).
