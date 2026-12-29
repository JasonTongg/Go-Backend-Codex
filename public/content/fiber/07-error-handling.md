Handler Fiber **mengembalikan `error`**. Itu keuntungan besar dibanding framework yang mengharuskan setiap handler menulis jawabannya sendiri: handler cukup `return err`, dan satu fungsi pusat (`ErrorHandler`) yang memutuskan jawabannya. Tapi bawaan Fiber menulis **pesan error apa adanya** ke client, jadi tanpa `ErrorHandler` sendiri, pesan database bisa ikut bocor. Bab ini membangun **satu tempat** yang mengubah semua error menjadi response seragam.

Semua status dan body di bab ini diukur dengan Fiber v2.52.9 lewat `app.Test(...)`.

Bentuk response error yang dipakai di seluruh koleksi ini:

```json
{"error": {"code": "not_found", "message": "data tidak ditemukan"}}
```

`code` untuk dibaca program client, `message` untuk dibaca manusia.

## `ErrorHandler` bawaan

**Kegunaan:** tahu persis apa yang dilihat client kalau kita belum mengatur apa pun, supaya tahu apa yang harus diganti.

Handler mengembalikan error, dan Fiber memanggil `ErrorHandler` di ujung rantai. Bawaannya (`fiber.DefaultErrorHandler`) mengambil status dari `*fiber.Error` (kalau ada), memakai `500` untuk error lain, lalu menulis `err.Error()` sebagai teks polos. Hasil percobaan tanpa `ErrorHandler` sendiri:

| Handler mengembalikan | Status | Body (`text/plain`) |
| --- | --- | --- |
| `errors.New("pq: password authentication failed for user \"app\"")` | 500 | `pq: password authentication failed for user "app"` |
| `fiber.NewError(409, "sudah ada")` | 409 | `sudah ada` |
| `fiber.NewError(418)` (tanpa pesan) | 418 | `I'm a teapot` |
| `fiber.ErrNotFound` | 404 | `Not Found` |
| `fmt.Errorf("layer: %w", fiber.ErrBadRequest)` | 400 | `layer: Bad Request` |
| `c.BodyParser` pada body `{bad` | 500 | `invalid character 'b' looking for beginning of object key string` |
| `c.BodyParser` pada body `{"name":5}` | 500 | `json: cannot unmarshal number into Go struct field .name of type string` |
| `c.BodyParser` pada body kosong | 422 | `Unprocessable Entity` |
| `GET /zzz` (tidak ada route) | 404 | `Cannot GET /zzz` |
| `DELETE /fe` (hanya ada `GET`) | 405 | `Method Not Allowed`, header `Allow: GET, HEAD` |

Tiga hal yang perlu dicatat dari tabel itu:

- **Pesan internal bocor ke client.** Baris pertama menunjukkan pesan driver database (lengkap dengan nama user) terkirim apa adanya.
- **JSON rusak dari client menghasilkan `500`**, bukan `400`, karena `*json.SyntaxError` bukan `*fiber.Error`. Itu salah client, jadi harus kita petakan sendiri ke `400`.
- **Error yang dibungkus tetap dikenali.** `fmt.Errorf("...: %w", fiber.ErrBadRequest)` tetap menghasilkan `400`, karena Fiber memakai `errors.As`. Tetapi pesannya ikut membawa teks pembungkus.

Handler yang sudah menulis sebagian response lalu mengembalikan error juga aman: percobaan `c.Status(200).SendString("sebagian")` lalu `return errors.New("gagal")` menghasilkan `500` dengan body `gagal`. Body yang tadi ditulis digantikan.

## `*fiber.Error`

**Kegunaan:** menghentikan handler dengan status HTTP tertentu tanpa menulis `c.Status(...).JSON(...)` di setiap tempat gagal.

`fiber.NewError(code, message...)` membuat `*fiber.Error` yang berisi `Code` dan `Message`. Fiber juga menyediakan variabel siap pakai untuk semua status umum: `fiber.ErrBadRequest`, `fiber.ErrUnauthorized`, `fiber.ErrForbidden`, `fiber.ErrNotFound`, `fiber.ErrRequestTimeout`, dan seterusnya (pesannya teks standar status itu). Tanpa pesan, `NewError` memakai teks standar (`418` menjadi `I'm a teapot`).

```go
app.Get("/products/:id", func(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "id harus angka")
	}
	return c.JSON(fiber.Map{"id": id})
})
```

Handler lalu **mengembalikan** error, tidak menulis response sendiri. Tidak ada `c.Error()` seperti di framework lain, dan tidak perlu `return` terpisah sesudahnya: `return fiber.NewError(...)` sudah menghentikan fungsi.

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

## `ErrorHandler` terpusat

**Kegunaan:** satu fungsi yang menentukan jawaban untuk setiap error. Mengubah format response error cukup di satu tempat.

`ErrorHandler` dipasang lewat `fiber.Config`, jadi **berlaku untuk seluruh aplikasi**: handler, middleware, dan error 404/405 buatan Fiber sendiri. Di sini `NewErrorHandler` mengembalikan `fiber.ErrorHandler` (fungsi `func(c *fiber.Ctx, err error) error`) supaya bisa menerima logger:

```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"

	"github.com/gofiber/fiber/v2"
)

type errBody struct {
	Code    string `json:"code"`
	Message string `json:"message"`
}

func NewErrorHandler(log *slog.Logger) fiber.ErrorHandler {
	return func(c *fiber.Ctx, err error) error {
		status, body := toResponse(err)
		if status >= 500 {
			// error asli hanya masuk log, tidak pernah ke client
			log.Error("request gagal",
				"method", c.Method(), "path", c.Path(), "error", err)
		}
		return c.Status(status).JSON(fiber.Map{"error": body})
	}
}

func toResponse(err error) (int, errBody) {
	var appErr *AppError
	var fe *fiber.Error
	var syntaxErr *json.SyntaxError
	var typeErr *json.UnmarshalTypeError
	switch {
	case errors.As(err, &appErr):
		return appErr.Status, errBody{appErr.Code, appErr.Message}
	case errors.Is(err, ErrNotFound):
		return http.StatusNotFound, errBody{"not_found", "data tidak ditemukan"}
	case errors.Is(err, ErrConflict):
		return http.StatusConflict, errBody{"conflict", "data sudah ada"}
	case errors.Is(err, context.DeadlineExceeded):
		return http.StatusGatewayTimeout, errBody{"timeout", "server terlalu lama menjawab"}
	case errors.As(err, &syntaxErr), errors.As(err, &typeErr):
		return http.StatusBadRequest, errBody{"invalid_request", "body request tidak valid"}
	case errors.As(err, &fe) && fe.Code < 500:
		return fe.Code, errBody{codeOf(fe.Code), fe.Message}
	default:
		return http.StatusInternalServerError, errBody{"internal", "internal server error"}
	}
}

func codeOf(status int) string {
	switch status {
	case http.StatusBadRequest:
		return "bad_request"
	case http.StatusNotFound:
		return "not_found"
	case http.StatusMethodNotAllowed:
		return "method_not_allowed"
	case http.StatusRequestEntityTooLarge:
		return "payload_too_large"
	case http.StatusUnprocessableEntity:
		return "unprocessable_entity"
	default:
		return "client_error"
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
| `*json.SyntaxError` atau `*json.UnmarshalTypeError` (body JSON rusak) | 400 | `invalid_request` |
| `*fiber.Error` dengan kode di bawah 500 | kode error itu | sesuai `codeOf` |
| lainnya | 500 | `internal` |

Cabang `default` adalah pengaman: error yang tidak dikenal (misalnya pesan driver database) selalu menjadi `500` dengan pesan generik. Kita tidak pernah menulis `err.Error()` ke response. `*fiber.Error` dengan kode `5xx` juga jatuh ke `default`, jadi pesannya tidak bocor. Kalau mau mendelegasikan error yang tidak dikenal ke bawaan Fiber, panggil `return fiber.DefaultErrorHandler(c, err)` di cabang itu, tetapi itu mengembalikan pesan aslinya.

```anim
{
  "title": "toResponse: dibaca dari atas, yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "`err`", "sub": "dari handler, middleware, atau Fiber"},
    {"id": "app", "label": "`*AppError`?", "kind": "decision"},
    {"id": "appS", "label": "`Status` milik error itu", "sub": "`Code` milik error itu", "kind": "end"},
    {"id": "nf", "label": "membungkus `ErrNotFound`?", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "cf", "label": "membungkus `ErrConflict`?", "kind": "decision"},
    {"id": "s409", "label": "409", "sub": "`conflict`", "kind": "end"},
    {"id": "dl", "label": "membungkus `DeadlineExceeded`?", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "js", "label": "body JSON rusak?", "sub": "`SyntaxError` atau `UnmarshalTypeError`", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "`invalid_request`", "kind": "end"},
    {"id": "fe", "label": "`*fiber.Error` di bawah 500?", "kind": "decision"},
    {"id": "feS", "label": "kode error itu", "sub": "code dari `codeOf`", "kind": "end"},
    {"id": "s500", "label": "500", "sub": "`internal`", "kind": "end"}
  ],
  "edges": [
    {"from": "err", "to": "app"},
    {"from": "app", "to": "appS", "label": "ya", "beside": true},
    {"from": "app", "to": "nf", "label": "tidak"},
    {"from": "nf", "to": "s404", "label": "ya", "beside": true},
    {"from": "nf", "to": "cf", "label": "tidak"},
    {"from": "cf", "to": "s409", "label": "ya", "beside": true},
    {"from": "cf", "to": "dl", "label": "tidak"},
    {"from": "dl", "to": "s504", "label": "ya", "beside": true},
    {"from": "dl", "to": "js", "label": "tidak"},
    {"from": "js", "to": "s400", "label": "ya", "beside": true},
    {"from": "js", "to": "fe", "label": "tidak"},
    {"from": "fe", "to": "feS", "label": "ya", "beside": true},
    {"from": "fe", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["err", "app"], "edges": ["err>app"], "token": {"edge": "err>app", "label": "err"}, "text": "`ErrorHandler` memberikan error ke `toResponse`; aturannya dibaca dari atas ke bawah, yang cocok pertama menang."},
    {"nodes": ["app", "appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`*AppError`: status dan `code` diambil dari error itu sendiri."},
    {"nodes": ["nf", "s404"], "edges": ["app>nf", "nf>s404"], "token": {"edge": "app>nf", "label": "err"}, "text": "Membungkus `ErrNotFound`: `404` dengan code `not_found`."},
    {"nodes": ["cf", "s409"], "edges": ["nf>cf", "cf>s409"], "token": {"edge": "nf>cf", "label": "err"}, "text": "Membungkus `ErrConflict`: `409` dengan code `conflict`."},
    {"nodes": ["dl", "s504"], "edges": ["cf>dl", "dl>s504"], "token": {"edge": "cf>dl", "label": "err"}, "text": "Membungkus `context.DeadlineExceeded`: `504` dengan code `timeout`."},
    {"nodes": ["js", "s400"], "edges": ["dl>js", "js>s400"], "token": {"edge": "dl>js", "label": "err"}, "text": "`*json.SyntaxError` atau `*json.UnmarshalTypeError` (body JSON rusak): `400` dengan code `invalid_request`."},
    {"nodes": ["fe", "feS"], "edges": ["js>fe", "fe>feS"], "token": {"edge": "js>fe", "label": "err"}, "text": "`*fiber.Error` dengan kode di bawah 500 (misalnya 404 dan 405 buatan Fiber): kode error itu, dengan code dari `codeOf`."},
    {"nodes": ["s500"], "edges": ["fe>s500"], "token": {"edge": "fe>s500", "label": "500"}, "text": "Lainnya, termasuk `*fiber.Error` dengan kode `5xx`: cabang `default` menjawab `500` dengan pesan generik, jadi pesan aslinya tidak bocor."}
  ]
}
```

`errors.As` dan `errors.Is` bisa menemukan error asli walau sudah dibungkus berlapis (`fmt.Errorf("...: %w", err)`).

Pemasangan dan route yang memakainya:

```go
package main

import (
	"context"
	"errors"
	"fmt"
	"log"
	"log/slog"
	"os"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

func find(id string) error {
	switch id {
	case "0":
		return fmt.Errorf("find product %s: %w", id, ErrNotFound)
	case "db":
		return fmt.Errorf("query: %w", errors.New(`pq: password authentication failed for user "app"`))
	case "slow":
		return fmt.Errorf("query: %w", context.DeadlineExceeded)
	}
	return nil
}

func newApp(logger *slog.Logger) *fiber.App {
	app := fiber.New(fiber.Config{ErrorHandler: NewErrorHandler(logger)})
	app.Use(recover.New())

	app.Get("/products/:id", func(c *fiber.Ctx) error {
		if err := find(c.Params("id")); err != nil {
			return err
		}
		return c.JSON(fiber.Map{"id": c.Params("id")})
	})

	app.Post("/products", func(c *fiber.Ctx) error {
		var req struct {
			Name string `json:"name"`
		}
		if err := c.BodyParser(&req); err != nil {
			return err
		}
		switch req.Name {
		case "dup":
			return fmt.Errorf("create %q: %w", req.Name, ErrConflict)
		case "teapot":
			return &AppError{Status: 422, Code: "teapot", Message: "nama tidak boleh teapot", Err: ErrConflict}
		}
		return c.Status(fiber.StatusCreated).JSON(req)
	})

	app.Get("/boom", func(c *fiber.Ctx) error {
		var m map[string]int
		m["a"] = 1 // panic: assignment to entry in nil map
		return nil
	})
	return app
}

func main() {
	logger := slog.New(slog.NewTextHandler(os.Stdout, nil))
	log.Fatal(newApp(logger).Listen(":8080"))
}
```

Hasil percobaan (`find` mengembalikan error sesuai id):

| Request | Error yang dikembalikan handler | Status | Body |
| --- | --- | --- | --- |
| `GET /products/7` | (tidak ada) | 200 | `{"id":"7"}` |
| `GET /products/0` | `ErrNotFound` dibungkus | 404 | `{"error":{"code":"not_found","message":"data tidak ditemukan"}}` |
| `GET /products/db` | `pq: password authentication failed...` | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |
| `GET /products/slow` | `DeadlineExceeded` dibungkus | 504 | `{"error":{"code":"timeout","message":"server terlalu lama menjawab"}}` |
| `POST /products` `{"name":"dup"}` | `ErrConflict` dibungkus | 409 | `{"error":{"code":"conflict","message":"data sudah ada"}}` |
| `POST /products` `{"name":"teapot"}` | `*AppError` 422 (membungkus `ErrConflict`) | 422 | `{"error":{"code":"teapot","message":"nama tidak boleh teapot"}}` |
| `POST /products` `{bad` | `*json.SyntaxError` | 400 | `{"error":{"code":"invalid_request","message":"body request tidak valid"}}` |
| `POST /products` `{"name":5}` | `*json.UnmarshalTypeError` | 400 | `{"error":{"code":"invalid_request","message":"body request tidak valid"}}` |
| `POST /products` (body kosong) | `*fiber.Error` 422 | 422 | `{"error":{"code":"unprocessable_entity","message":"Unprocessable Entity"}}` |
| `GET /boom` | panic (nil map) | 500 | `{"error":{"code":"internal","message":"internal server error"}}` |

Baris `GET /products/db` menunjukkan inti bab ini: pesan asli database (yang memuat nama user) hanya masuk log:

```text
level=ERROR msg="request gagal" method=GET path=/products/db error="query: pq: password authentication failed for user \"app\""
```

Client hanya menerima `internal server error`. Baris `teapot` menunjukkan `AppError` menang atas sentinel yang dibungkusnya.

Kalau `ErrorHandler` sendiri mengembalikan error, Fiber menyerah dan membalas `500` dengan body `Internal Server Error` (percobaan: `ErrorHandler` yang selalu `return errors.New("handler rusak")`). Jadi `ErrorHandler` sebaiknya selalu menulis response dan tidak pernah gagal.

## Panic dan error

**Kegunaan:** membedakan kegagalan yang **diharapkan** (data tidak ada, input salah) dari **bug** (nil map, index di luar batas), karena penanganannya berbeda.

Panic ditangkap oleh middleware `recover` (dipasang di `newApp` di atas). Ia mengubah panic menjadi error biasa, lalu jalurnya sama dengan error lain: sampai di `ErrorHandler`, tidak cocok dengan apa pun, jadi menjadi `500` generik.

```anim
{
  "title": "Panic: recover mengubahnya jadi error, lalu ErrorHandler menjawab 500",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "handler", "sub": "`/boom`"},
    {"id": "rec", "label": "recover", "sub": "middleware"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "h", "to": "rec", "label": "panic"},
    {"from": "rec", "to": "eh", "label": "error"},
    {"from": "eh", "to": "client", "label": "500"}
  ],
  "steps": [
    {"nodes": ["h"], "text": "Handler panic: `assignment to entry in nil map`."},
    {"nodes": ["rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "Middleware `recover` menangkap panic itu dan mengubahnya menjadi error biasa."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "Lalu jalurnya sama dengan error lain: error itu sampai di `ErrorHandler`."},
    {"nodes": ["eh"], "text": "Error itu tidak cocok dengan apa pun, jadi menjadi `500` generik, dan pesan aslinya hanya masuk log."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "500"}, "text": "Client menerima `500 {\"error\":{\"code\":\"internal\",\"message\":\"internal server error\"}}`."}
  ]
}
```

| | Error | Panic |
| --- | --- | --- |
| Contoh | produk tidak ada, email sudah dipakai | `m["a"] = 1` pada nil map |
| Cara melaporkan | `return err` | tidak perlu, `recover` menangkap |
| Status | sesuai jenis error (4xx) | 500 |
| Dilaporkan ke client | pesan aman yang kita tulis | pesan generik |
| Masuk log | hanya kalau 5xx | lewat log `ErrorHandler` (5xx), stack trace hanya kalau diaktifkan |

Tanpa `ErrorHandler` sendiri, panic `assignment to entry in nil map` terkirim ke client apa adanya (`500` dengan body `assignment to entry in nil map`). Dengan `ErrorHandler` di atas, pesan itu hanya muncul di log:

```text
level=ERROR msg="request gagal" method=GET path=/boom error="assignment to entry in nil map"
```

`recover.New(recover.Config{EnableStackTrace: true})` mencetak `panic: ...` dan stack trace lengkap ke stderr. Tanpa itu, log hanya memuat pesannya, tidak ada baris kode mana yang panic, jadi aktifkan di produksi. Jangan memakai `panic` untuk alur normal: `recover` adalah jaring pengaman untuk bug, bukan cara mengembalikan error. Panic di goroutine yang kita buat sendiri **tidak** tertangkap, lihat [bab Context, Goroutine & Timeout](#fiber--context).

## 404 dan 405 dalam JSON

**Kegunaan:** client API mengharapkan JSON di semua kasus, termasuk saat salah alamat. Halaman `Cannot GET /zzz` berupa teks polos merusak parser mereka.

Kabar baiknya: karena `ErrorHandler` berlaku untuk seluruh aplikasi, 404 dan 405 buatan Fiber **sudah otomatis** menjadi JSON. Percobaan dengan aplikasi di atas:

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"not_found","message":"Cannot GET /nope"}}` |
| `DELETE /products/7` (hanya ada `GET`) | 405 | `{"error":{"code":"method_not_allowed","message":"Method Not Allowed"}}`, header `Allow: GET, HEAD` |

Header `Allow` diisi Fiber otomatis. Kalau mau pesan 404 sendiri, pasang satu middleware di **paling akhir**, sesudah semua route (urutan pendaftaran menentukan, lihat [bab Middleware](#fiber--middleware)):

```go
app.Use(func(c *fiber.Ctx) error {
	return &AppError{Status: 404, Code: "route_not_found", Message: "route tidak ada"}
})
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /nope` | 404 | `{"error":{"code":"route_not_found","message":"route tidak ada"}}` |
| `DELETE /products/7` | **404** | `{"error":{"code":"route_not_found","message":"route tidak ada"}}`, tanpa header `Allow` |

Ada harganya: `app.Use` tanpa path cocok dengan **semua** method, jadi handler terakhir ini juga menangkap request yang seharusnya `405`. Kalau 405 dan header `Allow` penting, jangan pasang penangkap ini, dan biarkan `ErrorHandler` yang menjawab 404 dan 405 bawaan Fiber. Detail 404 dan 405 ada di [bab Routing](#fiber--routing).

## Error input: 400 dan 422

Kesalahan input dari client (body bukan JSON, field kurang, email tidak valid) adalah jenis error tersendiri dan punya bab sendiri. Di bab ini kita hanya memetakan JSON rusak ke `400 invalid_request`. Untuk membedakan `400` (body rusak) dari `422` (isi melanggar aturan) dengan pesan per field, lihat [Validasi: Error Handling](#validation--error-handling). Kedua bab ini bisa digabung: tambahkan satu cabang di `toResponse` yang memanggil `errors.As` untuk `validator.ValidationErrors`.

## Aturan praktis

- Handler: `return err` (atau `return fiber.NewError(...)`). Jangan menulis `err.Error()` ke client.
- Service dan repository: kembalikan error biasa, bungkus dengan `%w` dan konteks.
- Satu `ErrorHandler` di `fiber.Config` yang memetakan error ke status dan menulis log untuk 5xx.
- Default selalu `500` dengan pesan generik.
- `recover.New()` di app, dengan `EnableStackTrace: true` di produksi.
- Middleware yang memanggil `c.Next()` harus mengembalikan hasilnya (`return c.Next()`), kalau tidak error hilang di tengah jalan ([bab Middleware](#fiber--middleware)).

Selanjutnya: [Upload, File & Static](#fiber--file-static).
