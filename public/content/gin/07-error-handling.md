Handler Gin tidak mengembalikan `error`. Tiap handler harus menulis jawabannya sendiri, jadi tanpa aturan, kode error tersebar di mana-mana: ada yang `c.JSON(500, gin.H{"error": err.Error()})`, ada yang `c.String(400, ...)`, dan pesan database bisa ikut bocor ke client. Bab ini membangun **satu tempat** yang mengubah semua error menjadi response seragam.

Semua status dan body di bab ini diukur dengan Gin v1.12.0 lewat `httptest`.

> **Sebelum mulai:** contoh di bab ini menyebut GORM dan Redis. Kamu belum perlu bisa keduanya, karena yang dibahas di sini hanya error yang mereka kembalikan. Cukup tahu dua hal: `gorm.ErrRecordNotFound` adalah error dari GORM saat data yang dicari tidak ada, dan Redis adalah cache, jadi kalau Redis gagal, request masih bisa lanjut ke database. GORM dipelajari di tahap 3 ([GORM](#gorm--ringkasan)), Redis di tahap 4 ([Redis](#redis--setup)).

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

```anim
{
  "title": "GET /products/3: dua error dicatat, client menerima satu jawaban",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "mw", "label": "Error Middleware"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "`GET /products/3`"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"id": "redis", "from": "h", "to": "h", "label": "c.Error: redis gagal, lanjut"},
    {"id": "nf", "from": "h", "to": "h", "label": "c.Error: tidak ditemukan, return"},
    {"from": "h", "to": "mw", "label": "kembali", "dashed": true},
    {"id": "log", "from": "mw", "to": "mw", "label": "log 2 error"},
    {"id": "last", "from": "mw", "to": "mw", "label": "`c.Errors.Last()`"},
    {"from": "mw", "to": "client", "label": "`404`"}
  ],
  "steps": [
    {"nodes": ["mw"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "Request `GET /products/3` masuk ke `ErrorMiddleware`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Langkah 1: middleware memanggil `c.Next()`, jadi handler jalan dulu."},
    {"nodes": ["h"], "edges": ["redis"], "text": "Redis gagal: handler mencatat `redis: connection refused` dengan `c.Error`, lalu tetap lanjut ke database."},
    {"nodes": ["h"], "edges": ["nf"], "text": "Produk 3 tidak ada: handler mencatat `produk tidak ditemukan` dengan `c.Error`, lalu `return`."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "2 error"}, "text": "Handler selesai tanpa menulis response; jalannya kembali ke middleware sesudah `c.Next()`."},
    {"nodes": ["mw"], "edges": ["log"], "text": "Langkah 2: middleware mencatat kedua error ke log lewat `range c.Errors`."},
    {"nodes": ["mw"], "edges": ["last"], "text": "Langkah 3 tidak berhenti karena belum ada response dan ada error; langkah 4 memakai error terakhir, `c.Errors.Last()`."},
    {"nodes": ["client"], "edges": ["mw>client"], "token": {"edge": "mw>client", "label": "404"}, "text": "`errors.Is(last, ErrNotFound)` cocok, jadi client hanya menerima satu jawaban: `404 {\"error\":\"produk tidak ditemukan\"}`."}
  ]
}
```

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

### Masalahnya

User meminta `GET /products/99`, padahal produk 99 tidak ada:

```anim
{
  "title": "Masalahnya: produk 99 tidak ada, siapa yang memutuskan 404?",
  "layout": "flow",
  "nodes": [
    {"id": "h", "label": "handler"},
    {"id": "svc", "label": "service"},
    {"id": "repo", "label": "repository"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "db"},
    {"from": "db", "to": "repo", "label": "tidak ada data", "dashed": true},
    {"from": "repo", "to": "svc", "label": "error", "dashed": true},
    {"from": "svc", "to": "h", "label": "error", "dashed": true}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "id 99"}, "text": "User meminta `GET /products/99`; handler memanggil service."},
    {"nodes": ["svc"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "id 99"}, "text": "Service memanggil repository."},
    {"nodes": ["repo"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "query"}, "text": "Repository bertanya ke database."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "kosong"}, "text": "Database menjawab \"tidak ada data\": produk 99 tidak ada."},
    {"nodes": ["repo"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "Repository tidak boleh menulis `c.JSON(404, ...)`, karena tugasnya hanya database; ia cukup mengembalikan error."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "Error sampai ke lapisan HTTP, dan di sanalah diputuskan \"ini artinya 404\", bukan \"database mati\"."}
  ]
}
```

Repository tahu datanya tidak ada, tapi repository **tidak boleh** menulis `c.JSON(404, ...)`. Tugasnya hanya mengurus database. Jadi repository cukup **mengembalikan error**, lalu lapisan HTTP yang memutuskan "ini artinya 404".

Pertanyaannya: bagaimana lapisan HTTP tahu error itu artinya "tidak ditemukan", dan bukan "database mati"? Ada dua cara: **sentinel error** dan **`AppError`**.

### Cara 1: sentinel error, yaitu error yang diberi nama

Sentinel adalah error dengan **nama tetap** yang dibuat sekali dengan `errors.New`:

```go
var ErrNotFound = errors.New("not found")
```

Repository mengembalikannya, lalu lapisan HTTP **mengenalinya** dengan `errors.Is`:

```go
if errors.Is(err, ErrNotFound) {
	// jawab 404
}
```

Sentinel itu seperti **label di kotak**: repository menempelkan label "NOT FOUND", dan lapisan HTTP membaca labelnya.

Kalau ingin menambah keterangan, bungkus dengan `%w`. Pesannya bertambah panjang, tapi labelnya tetap ada di dalam:

| Cara membuat error | `errors.Is(err, ErrNotFound)` |
| --- | --- |
| `return ErrNotFound` | `true` |
| `fmt.Errorf("cari produk %d: %w", id, ErrNotFound)` | `true`, labelnya ikut terbungkus |
| `fmt.Errorf("cari produk %d: %v", id, ErrNotFound)` | `false`, hanya teksnya yang disalin |
| `errors.New("not found")` (error baru dengan teks sama) | `false`, objeknya berbeda |

### Cara 2: `AppError`, yaitu error yang membawa status sendiri

Sentinel hanya berupa label, jadi lapisan HTTP tetap harus punya daftar "label ini berarti status sekian". `AppError` adalah error yang **sudah membawa jawabannya sendiri**: status, kode, dan pesan.

```go
type AppError struct {
	Status  int    // status HTTP, misalnya 409
	Code    string // kode untuk dibaca program client, misalnya "email_taken"
	Message string // pesan untuk dibaca manusia
	Err     error  // penyebab asli, hanya untuk log
}

func (e *AppError) Error() string {
	if e.Err != nil {
		return e.Code + ": " + e.Err.Error()
	}
	return e.Code
}

func (e *AppError) Unwrap() error { return e.Err }
```

- `Error()` wajib ada. Tanpa method ini, `AppError` tidak dianggap `error` oleh Go dan tidak bisa dikembalikan dari fungsi yang return `error`.
- `Unwrap()` membuat `errors.Is` dan `errors.As` bisa melihat error yang ada di dalam `Err`.

Lapisan HTTP membacanya dengan `errors.As`, yang artinya: "apakah error ini (atau yang dibungkusnya) bertipe `*AppError`? Kalau iya, ambilkan isinya."

```go
var appErr *AppError
if errors.As(err, &appErr) {
	// jawab dengan appErr.Status, appErr.Code, appErr.Message
}
```

Kalau sentinel itu label, `AppError` itu **surat lengkap**: "status 409, kode `email_taken`, pesan: email sudah terdaftar".

### Kapan pakai yang mana?

| | Sentinel (`ErrNotFound`) | `AppError` |
| --- | --- | --- |
| Isinya | hanya label | status, kode, dan pesan |
| Cara mengenali | `errors.Is` | `errors.As` |
| Cocok untuk | error umum dari repository atau service: tidak ditemukan, sudah ada | aturan bisnis dengan kode dan pesan sendiri, misalnya `email_taken` atau `stock_empty` |
| Tahu soal HTTP? | tidak | ya, membawa status |

Kalau satu error cocok dengan keduanya (misalnya `AppError` yang membungkus `ErrConflict`), `AppError` yang menang. Urutannya ada di tabel pemetaan pada bagian berikutnya.

### Didefinisikan di mana, dipakai di mana

Di project yang memakai lapisan handler, service, dan repository, error **didefinisikan di bawah**, **dibuat** di repository dan service, lalu **dibaca** di satu middleware:

```text
internal/
├── model/
│   └── errors.go        ← 1. definisi sentinel (errors.New)
├── apperror/
│   └── apperror.go      ← 2. definisi type AppError
├── repository/
│   └── product.go       ← 3. membuat ErrNotFound
├── service/
│   └── user.go          ← 4. meneruskan error atau membuat AppError
├── handler/
│   └── product.go       ← 5. cukup c.Error(err); return
└── middleware/
    └── error.go         ← 6. membaca error lalu menulis JSON
```

**1. `internal/model/errors.go`**: definisi sentinel. Semua lapisan boleh import `model`, jadi semuanya memakai `ErrNotFound` yang sama persis.

```go
package model

import "errors"

var (
	ErrNotFound = errors.New("not found")
	ErrConflict = errors.New("conflict")
)
```

**2. `internal/apperror/apperror.go`**: definisi `AppError` (isi `Error()` dan `Unwrap()` seperti di atas), ditambah helper supaya service tidak perlu menulis struct panjang. Package-nya terpisah supaya service dan middleware bisa sama-sama import tanpa saling bergantung.

```go
package apperror

type AppError struct {
	Status  int
	Code    string
	Message string
	Err     error
}

// Error() dan Unwrap() seperti di atas

func New(status int, code, message string) *AppError {
	return &AppError{Status: status, Code: code, Message: message}
}
```

**3. `internal/repository/product.go`**: mengganti error milik GORM dengan error milik kita, supaya lapisan di atas tidak perlu tahu GORM.

```go
func (r *ProductRepository) FindByID(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return p, model.ErrNotFound // error GORM diganti error kita
	}
	return p, err // error lain (misalnya koneksi putus) diteruskan apa adanya
}
```

**4. `internal/service/user.go`**: meneruskan error dari repository, atau membuat `AppError` untuk aturan bisnis.

```go
func (s *UserService) Register(ctx context.Context, email string) error {
	exists, err := s.repo.EmailExists(ctx, email)
	if err != nil {
		return err // error database: teruskan saja
	}
	if exists {
		return apperror.New(http.StatusConflict, "email_taken", "email sudah terdaftar")
	}
	// ... simpan user
	return nil
}

func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, error) {
	return s.repo.FindByID(ctx, id) // model.ErrNotFound diteruskan apa adanya
}
```

**5. `internal/handler/product.go`**: handler tidak perlu tahu error itu 404 atau 500.

```go
func (h *ProductHandler) Get(c *gin.Context) {
	id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
	p, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		c.Error(err) // catat saja
		return
	}
	c.JSON(http.StatusOK, p)
}
```

**6. `internal/middleware/error.go`**: satu tempat yang menerjemahkan error menjadi response. Versi singkatnya:

```go
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}
		err := c.Errors.Last().Err

		var appErr *apperror.AppError
		switch {
		case errors.As(err, &appErr): // AppError: sudah membawa status sendiri
			c.JSON(appErr.Status, gin.H{"error": gin.H{"code": appErr.Code, "message": appErr.Message}})
		case errors.Is(err, model.ErrNotFound): // sentinel
			c.JSON(http.StatusNotFound, gin.H{"error": gin.H{"code": "not_found", "message": "data tidak ditemukan"}})
		default: // selain itu: detail hanya masuk log
			log.Println("internal error:", err)
			c.JSON(http.StatusInternalServerError, gin.H{"error": gin.H{"code": "internal", "message": "something went wrong"}})
		}
	}
}
```

Versi lengkapnya, dengan `ErrConflict`, timeout, error binding, dan log `slog`, ada di bagian berikutnya. Contoh di sana ditulis dalam satu file `package main` supaya ringkas, jadi namanya `AppError` dan `ErrNotFound`. Di project berlapis, namanya menjadi `apperror.AppError` dan `model.ErrNotFound`.

Siapa import siapa:

| Package | Import | Tugas soal error |
| --- | --- | --- |
| `model` | `errors` | **definisi** sentinel |
| `apperror` | (tidak ada) | **definisi** `AppError` |
| `repository` | `model` | **membuat** `model.ErrNotFound` dari error GORM |
| `service` | `model`, `apperror` | **meneruskan** error, atau **membuat** `AppError` |
| `handler` | `service` | **mencatat** dengan `c.Error(err)` |
| `middleware` | `model`, `apperror` | **membaca** error dan menulis JSON |

`model` dan `apperror` tidak import package project lain, jadi tidak akan terjadi *import cycle*.

```anim
{
  "title": "Jalur error GET /products/99: dari GORM sampai ErrorHandler, lalu 404",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "db", "label": "GORM", "sub": "`First`"},
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "eh", "label": "ErrorHandler", "sub": "middleware"},
    {"id": "client", "label": "client"}
  ],
  "edges": [
    {"from": "db", "to": "repo", "label": "`gorm.ErrRecordNotFound`"},
    {"from": "repo", "to": "svc", "label": "`model.ErrNotFound`"},
    {"from": "svc", "to": "h", "label": "`return err`"},
    {"from": "h", "to": "eh", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "client", "label": "404"}
  ],
  "steps": [
    {"nodes": ["db", "repo"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "err"}, "text": "Produk 99 tidak ada, jadi `First` milik GORM mengembalikan `gorm.ErrRecordNotFound` ke repository."},
    {"nodes": ["repo"], "text": "Repository mengganti error GORM dengan error milik kita, `model.ErrNotFound`, supaya lapisan di atas tidak perlu tahu GORM."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "Repository mengembalikan `model.ErrNotFound` ke service."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "Service meneruskan error itu apa adanya ke handler."},
    {"nodes": ["h", "eh"], "edges": ["h>eh"], "token": {"edge": "h>eh", "label": "err"}, "text": "Handler tidak perlu tahu ini 404 atau 500; ia cukup `c.Error(err)` lalu `return`."},
    {"nodes": ["eh"], "text": "`ErrorHandler` membaca error terakhir di `c.Errors`, dan `errors.Is(err, model.ErrNotFound)` cocok."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "404"}, "text": "Client menerima `404` dengan body `{\"error\":{\"code\":\"not_found\",\"message\":\"data tidak ditemukan\"}}`."}
  ]
}
```

Hasil percobaan dengan susunan di atas (repository palsu yang meniru `First` GORM: hanya produk `1` yang ada, dan email `budi@mail.com` sudah terdaftar):

| Request | Jalur error | Status | Body |
| --- | --- | --- | --- |
| `GET /products/1` | tidak ada error | 200 | `{"id":1,"name":"Kopi"}` |
| `GET /products/99` | repository: `gorm.ErrRecordNotFound` → `model.ErrNotFound` → middleware `errors.Is` | 404 | `{"error":{"code":"not_found","message":"data tidak ditemukan"}}` |
| `POST /register` `email=budi@mail.com` | service: `apperror.New(409, ...)` → middleware `errors.As` | 409 | `{"error":{"code":"email_taken","message":"email sudah terdaftar"}}` |
| `POST /register` `email=ani@mail.com` | tidak ada error | 201 | `{"status":"ok"}` |
| `GET /products/1` saat database mati | repository: error koneksi diteruskan → middleware `default` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |

Pada baris terakhir, pesan asli `dial tcp 127.0.0.1:5432: connect: connection refused` hanya muncul di log, tidak pernah dikirim ke client.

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

```anim
{
  "title": "toResponse: dibaca dari atas, yang cocok pertama menang",
  "layout": "graph",
  "nodes": [
    {"id": "err", "label": "`c.Errors.Last()`", "sub": "error terakhir"},
    {"id": "app", "label": "`*AppError`?", "kind": "decision"},
    {"id": "appS", "label": "`Status` milik error itu", "sub": "`Code` milik error itu", "kind": "end"},
    {"id": "nf", "label": "membungkus `ErrNotFound`?", "kind": "decision"},
    {"id": "s404", "label": "404", "sub": "`not_found`", "kind": "end"},
    {"id": "cf", "label": "membungkus `ErrConflict`?", "kind": "decision"},
    {"id": "s409", "label": "409", "sub": "`conflict`", "kind": "end"},
    {"id": "dl", "label": "membungkus `DeadlineExceeded`?", "kind": "decision"},
    {"id": "s504", "label": "504", "sub": "`timeout`", "kind": "end"},
    {"id": "bind", "label": "bertipe `ErrorTypeBind`?", "kind": "decision"},
    {"id": "s400", "label": "400", "sub": "`invalid_request`", "kind": "end"},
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
    {"from": "dl", "to": "bind", "label": "tidak"},
    {"from": "bind", "to": "s400", "label": "ya", "beside": true},
    {"from": "bind", "to": "s500", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["err", "app"], "edges": ["err>app"], "token": {"edge": "err>app", "label": "err"}, "text": "`ErrorHandler` memberikan error terakhir di `c.Errors` ke `toResponse`; aturannya dibaca dari atas ke bawah, yang cocok pertama menang."},
    {"nodes": ["app", "appS"], "edges": ["app>appS"], "token": {"edge": "app>appS", "label": "AppError"}, "text": "`*AppError`: status dan `code` diambil dari error itu sendiri. `AppError` yang membungkus `ErrConflict` juga berhenti di sini, jadi `AppError` yang menang."},
    {"nodes": ["nf", "s404"], "edges": ["app>nf", "nf>s404"], "token": {"edge": "app>nf", "label": "err"}, "text": "Bukan `AppError`, tapi membungkus `ErrNotFound`: `404` dengan code `not_found`."},
    {"nodes": ["cf", "s409"], "edges": ["nf>cf", "cf>s409"], "token": {"edge": "nf>cf", "label": "err"}, "text": "Membungkus `ErrConflict`: `409` dengan code `conflict`."},
    {"nodes": ["dl", "s504"], "edges": ["cf>dl", "dl>s504"], "token": {"edge": "cf>dl", "label": "err"}, "text": "Membungkus `context.DeadlineExceeded`: `504` dengan code `timeout`."},
    {"nodes": ["bind", "s400"], "edges": ["dl>bind", "bind>s400"], "token": {"edge": "dl>bind", "label": "err"}, "text": "Bertipe `ErrorTypeBind`: `400` dengan code `invalid_request`."},
    {"nodes": ["s500"], "edges": ["bind>s500"], "token": {"edge": "bind>s500", "label": "500"}, "text": "Tidak ada yang cocok: cabang `default` adalah pengaman, error yang tidak dikenal selalu menjadi `500` dengan pesan generik."}
  ]
}
```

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

```anim
{
  "title": "Panic di handler: Recovery menangkap, ErrorHandler yang menjawab",
  "layout": "flow",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "eh", "label": "ErrorHandler"},
    {"id": "rec", "label": "Recovery"},
    {"id": "h", "label": "handler"}
  ],
  "edges": [
    {"from": "client", "to": "eh"},
    {"from": "eh", "to": "rec", "label": "`c.Next()`"},
    {"from": "rec", "to": "h"},
    {"from": "h", "to": "rec", "label": "panic", "dashed": true},
    {"from": "rec", "to": "eh", "label": "`c.Error`", "dashed": true},
    {"from": "eh", "to": "client", "label": "500"}
  ],
  "steps": [
    {"nodes": ["eh"], "edges": ["client>eh"], "token": {"edge": "client>eh", "label": "request"}, "text": "`ErrorHandler` dipasang lebih dulu, jadi ia lapisan luar: request masuk ke sana dulu."},
    {"nodes": ["rec"], "edges": ["eh>rec"], "token": {"edge": "eh>rec", "label": "request"}, "text": "`ErrorHandler` memanggil `c.Next()`; Recovery berada di dalamnya."},
    {"nodes": ["h"], "edges": ["rec>h"], "token": {"edge": "rec>h", "label": "request"}, "text": "Handler jalan, lalu panic karena nil map."},
    {"nodes": ["rec"], "edges": ["h>rec"], "token": {"edge": "h>rec", "label": "panic"}, "text": "Recovery menangkap panic itu dan mencatatnya sebagai error dengan `c.Error(fmt.Errorf(\"panic: %v\", recovered))`, lalu `c.Abort()`."},
    {"nodes": ["eh"], "edges": ["rec>eh"], "token": {"edge": "rec>eh", "label": "err"}, "text": "Kembali di `ErrorHandler`, sesudah `c.Next()`: error itu dibaca dan menjadi 500."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "500"}, "text": "Client menerima `500 {\"error\":{\"code\":\"internal\",\"message\":\"internal server error\"}}`, dan log memuat `panic: assignment to entry in nil map`."}
  ]
}
```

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
