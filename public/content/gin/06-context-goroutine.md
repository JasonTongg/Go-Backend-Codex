Di Gin ada dua "context" yang mudah tertukar: `*gin.Context` (variabel `c`) dan `context.Context` milik request (`c.Request.Context()`). Keduanya punya tugas berbeda. Bab ini menjelaskan kapan memakai yang mana, bagaimana membatalkan kerja saat client pergi, bagaimana memberi batas waktu per request, dan bagaimana memakai goroutine tanpa data yang tertukar.

Semua hasil diukur dengan Gin v1.12.0. Tabel dan output berasal dari `httptest`, kecuali percobaan dengan server atau database sungguhan yang ditandai.

> **Sebelum mulai:** beberapa contoh di bab ini memakai GORM, library Go untuk menjalankan query database. Kamu belum perlu bisa GORM. Cukup tahu satu hal: `db.WithContext(ctx)` mengirim `ctx` ke query, jadi query ikut berhenti saat waktunya habis. Redis juga disebut sebagai contoh pemanggilan lain yang bisa lambat. GORM dipelajari di tahap 3 ([GORM](#gorm--ringkasan)), Redis di tahap 4 ([Redis](#redis--setup)).

## `c` dan `c.Request.Context()`

**Kegunaan:** memanggil database, HTTP client, atau Redis supaya query ikut berhenti kalau client sudah menutup koneksi atau waktunya habis, bukan terus jalan sia-sia.

| | `c` (`*gin.Context`) | `c.Request.Context()` (`context.Context`) |
| --- | --- | --- |
| Milik siapa | Gin; satu objek per request yang **dipakai ulang** untuk request berikutnya | standar Go (package `context`); dibuat `net/http` untuk tiap request |
| Tugas | alat kerja handler: membaca input, mengirim response, mengatur alur middleware, menyimpan nilai antar middleware | sinyal "request ini masih berlaku atau sudah batal", ditambah batas waktu |
| Contoh pakai | `c.Param`, `c.Query`, `c.ShouldBindJSON`, `c.JSON`, `c.Set`/`c.Get`, `c.Next`, `c.Abort` | dikirim ke service, DB, Redis, HTTP call: `db.WithContext(ctx)`, `rdb.Get(ctx, key)`, `http.NewRequestWithContext(ctx, ...)` |
| Dipakai di lapisan | hanya handler dan middleware | diteruskan sampai lapisan bawah (service, repository, client) |
| Kapan batal | tidak pernah pada pengaturan bawaan (`c.Done()` selalu `nil`, lihat di bawah) | otomatis saat client memutus koneksi atau handler selesai, atau saat timeout yang kamu pasang habis |
| Aman dipakai di goroutine | tidak, objeknya dipakai request lain (pakai `c.Copy()`) | ya, tapi ikut batal begitu request selesai |
| Cara mengakses | parameter handler: `func(c *gin.Context)` | `ctx := c.Request.Context()` |

Aturannya: **fungsi di lapisan bawah (repository, service, client) menerima `context.Context`, bukan `*gin.Context`.** Handler yang memanggilnya:

```go
func (h *Handler) Get(c *gin.Context) {
	user, err := h.service.Find(c.Request.Context(), c.Param("id"))
	if err != nil {
		c.Error(err)
		return
	}
	c.JSON(http.StatusOK, user)
}
```

Dengan begitu service tidak bergantung pada Gin dan mudah dites.

**Client pergi = context dibatalkan.** Percobaan dengan server sungguhan: client memanggil `/slow` (handler menunggu 2 detik) lalu membatalkan request setelah 100 ms.

| Sisi | Yang terjadi |
| --- | --- |
| Client | `context deadline exceeded` |
| Server (handler) | `c.Request.Context().Done()` tertutup, `Err()` = `context canceled` |

Handler yang memakai `select` pada `ctx.Done()` (atau memanggil fungsi yang memakainya) langsung berhenti.

**`c.Done()` dan `c.Err()` secara bawaan tidak berguna.** `*gin.Context` memang memenuhi interface `context.Context`, tetapi selama `ContextWithFallback` bernilai `false` (bawaan), `c.Done()` mengembalikan `nil` dan `c.Err()` selalu `nil`, walau context request sudah dibatalkan:

| Ekspresi | `ContextWithFallback = false` (bawaan) | `ContextWithFallback = true` |
| --- | --- | --- |
| `c.Done() == nil` | `true` | `false` |
| `c.Err()` (context sudah dibatalkan) | `nil` | `context canceled` |
| `c.Request.Context().Err()` | `context canceled` | `context canceled` |

Artinya `db.QueryContext(c, ...)` dengan `c` langsung **tidak akan pernah dibatalkan** pada pengaturan bawaan. Ada dua cara aman: selalu kirim `c.Request.Context()`, atau aktifkan fallback di awal program dengan `router.ContextWithFallback = true`. Cara pertama lebih jelas dibaca dan tidak bergantung pada pengaturan.

## Batas waktu per request

**Kegunaan:** mencegah satu query lambat menahan goroutine dan koneksi database tanpa batas. Lebih baik membalas `504` setelah 3 detik daripada membuat client menunggu semenit.

### Cara kerjanya: stopwatch yang dioper

Begitu request masuk, middleware memberinya **stopwatch** yang menghitung mundur, misalnya 2 detik. Di Go, stopwatch ini adalah `context.Context` yang punya batas waktu. Stopwatch itu **dioper dari tangan ke tangan** sampai ke bagian yang menunggu:

```anim
{
  "title": "Stopwatch (ctx dengan batas waktu) dioper dari middleware Timeout sampai database",
  "layout": "flow",
  "nodes": [
    {"id": "mw", "label": "middleware Timeout", "sub": "mulai stopwatch"},
    {"id": "h", "label": "handler", "sub": "oper"},
    {"id": "svc", "label": "service", "sub": "oper"},
    {"id": "repo", "label": "repository", "sub": "oper"},
    {"id": "db", "label": "database (GORM)", "sub": "menunggu sambil melihat stopwatch"}
  ],
  "edges": [
    {"from": "mw", "to": "h"},
    {"from": "h", "to": "svc"},
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "db"}
  ],
  "steps": [
    {"nodes": ["mw"], "text": "Request masuk; middleware Timeout membuat stopwatch, yaitu `ctx` dengan batas waktu (misalnya 2 detik)."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "Middleware menempelkan stopwatch ke request lalu memanggil `c.Next()`; handler mendapatkannya dari `c.Request.Context()`."},
    {"nodes": ["svc"], "edges": ["h>svc"], "token": {"edge": "h>svc", "label": "ctx"}, "text": "Handler mengoper stopwatch yang sama ke service."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "ctx"}, "text": "Service mengopernya lagi ke repository."},
    {"nodes": ["db"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "ctx"}, "text": "Repository memberikannya ke GORM lewat `WithContext(ctx)`."},
    {"nodes": ["db"], "text": "GORM menunggu jawaban database sambil terus melihat stopwatch."},
    {"nodes": ["db"], "text": "Begitu waktunya habis, GORM berhenti menunggu dan mengembalikan error yang membungkus `context.DeadlineExceeded`."}
  ]
}
```

Bagian yang paling lama menunggu biasanya database. Selama menunggu, GORM terus melihat stopwatch. Begitu waktunya habis, GORM **berhenti menunggu** dan mengembalikan error yang membungkus `context.DeadlineExceeded` ("waktunya habis").

"Per request" artinya setiap request punya stopwatch sendiri. Request A yang lambat tidak mengganggu stopwatch request B.

| Baris di middleware | Artinya |
| --- | --- |
| `ctx, cancel := context.WithTimeout(c.Request.Context(), d)` | buat stopwatch baru yang habis setelah `d`. Hasilnya dua: `ctx` (stopwatch-nya) dan `cancel` (tombol untuk mematikannya) |
| `defer cancel()` | saat request selesai, matikan stopwatch. Kalau lupa, timer tetap hidup sampai waktunya habis dan membuang memori |
| `c.Request = c.Request.WithContext(ctx)` | tempelkan stopwatch ke request. Mulai sekarang `c.Request.Context()` mengembalikan stopwatch ini |
| `c.Next()` | lanjut ke handler, yang berjalan sambil membawa stopwatch |

Contoh kejadian dengan batas 2 detik dan query yang butuh 5 detik:

| Waktu | Yang terjadi |
| --- | --- |
| 0 detik | request `GET /products` masuk, middleware membuat stopwatch 2 detik |
| 0 detik | handler → service → repository, stopwatch terus dioper |
| 0 detik | GORM mengirim query, lalu menunggu jawaban sambil melihat stopwatch |
| 2 detik | stopwatch habis, GORM berhenti menunggu dan mengembalikan error `DeadlineExceeded` |
| 2 detik | error naik ke handler, lalu dijawab **504 Gateway Timeout** |
| 2 detik | request selesai, `defer cancel()` mematikan stopwatch |

User mendapat jawaban di detik ke-2, bukan di detik ke-5 atau tidak sama sekali.

### Contoh lengkap

Cara yang benar adalah memasang deadline pada context request, lalu **kode yang lambat yang memeriksanya**:

```go
package main

import (
	"context"
	"errors"
	"net/http"
	"time"

	"github.com/gin-gonic/gin"
)

func Timeout(d time.Duration) gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx, cancel := context.WithTimeout(c.Request.Context(), d)
		defer cancel() // wajib: lepaskan timer
		c.Request = c.Request.WithContext(ctx)
		c.Next()
	}
}

// slowQuery meniru kerja yang menghormati context (seperti db.QueryContext).
func slowQuery(ctx context.Context, d time.Duration) (string, error) {
	select {
	case <-time.After(d):
		return "selesai", nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func main() {
	router := gin.New()
	router.Use(Timeout(50 * time.Millisecond))

	router.GET("/slow", func(c *gin.Context) {
		v, err := slowQuery(c.Request.Context(), 500*time.Millisecond)
		switch {
		case errors.Is(err, context.DeadlineExceeded):
			c.JSON(http.StatusGatewayTimeout, gin.H{"error": "timeout"})
			return
		case errors.Is(err, context.Canceled):
			c.Abort() // client sudah pergi, tidak ada yang membaca response
			return
		case err != nil:
			c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
			return
		}
		c.JSON(http.StatusOK, gin.H{"result": v})
	})
	router.Run(":8080")
}
```

Hasil percobaan (`slowQuery` dengan durasi berbeda):

| Request | Lama kerja | Status | Body | Waktu total |
| --- | --- | --- | --- | --- |
| `GET /fast` (10 ms) | 10 ms | 200 | `{"result":"selesai"}` | sekitar 10 ms |
| `GET /slow` (500 ms) | 500 ms | 504 | `{"error":"timeout"}` | sekitar 50 ms |
| `GET /slow`, client pergi setelah 20 ms | | (tidak ada yang menerima) | | sekitar 20 ms |

Request lambat berhenti di 50 ms, bukan 500 ms, karena `slowQuery` ikut berhenti saat `ctx.Done()` tertutup. Bedakan dua error: `DeadlineExceeded` artinya waktu habis (balas `504`), `Canceled` artinya client pergi (cukup berhenti).

**Batas waktu hanya memutus kerja yang mau mendengarkan.** Handler yang tidak memeriksa context tidak akan terhenti. Percobaan: timeout 20 ms, handler memakai `time.Sleep(100 * time.Millisecond)` tanpa memeriksa context.

| Yang diukur | Hasil |
| --- | --- |
| Waktu total | sekitar 100 ms |
| Status | 200, body `{"ok":true}` |
| `c.Request.Context().Err()` di akhir handler | `context deadline exceeded` |

Jadi middleware timeout tidak bisa "membunuh" handler. Ia hanya menandai context. Semua pemanggilan lambat (database, HTTP, Redis) harus memakai versi `...Context` dan meneruskan `c.Request.Context()`.

**Kenapa tidak membungkus handler dengan goroutine dan `select`?** Cara umum yang ditemukan di internet menjalankan handler di goroutine lain, lalu menjawab `504` dari goroutine utama saat waktu habis. Itu berbahaya di Gin: `*gin.Context` dipakai dari dua goroutine sekaligus, handler tetap jalan dan menulis ke response yang sudah selesai, dan `Context` dikembalikan ke pool saat goroutine lain masih memakainya. Pola di atas (deadline di context, kode lambat yang menghormatinya) tidak punya masalah itu.

Kalau hanya sebagian route yang butuh batas waktu berbeda (misalnya upload lebih lama), pasang `Timeout(...)` di grup atau route itu, bukan global.

### Menangani error timeout di project berlapis

Contoh di atas menjawab `504` langsung di handler. Di project yang memakai lapisan handler, service, dan repository (seperti langkah 36 di slide [API Toko Online: Dari Nol](#dari-nol--slides)), error **naik ke atas** sampai ke satu tempat yang menjawab:

```anim
{
  "title": "Error timeout naik dari GORM sampai ErrorHandler, lalu dijawab 504",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "gorm", "label": "GORM", "sub": "stopwatch habis → error"},
    {"id": "repo", "label": "repository", "sub": "langsung return err"},
    {"id": "svc", "label": "service", "sub": "langsung return err"},
    {"id": "h", "label": "handler", "sub": "`c.Error(err); return`"},
    {"id": "eh", "label": "ErrorHandler", "sub": "`errors.Is(err, context.DeadlineExceeded)`"},
    {"id": "client", "label": "client", "sub": "menerima 504"}
  ],
  "edges": [
    {"from": "gorm", "to": "repo", "label": "`return err`"},
    {"from": "repo", "to": "svc", "label": "`return err`"},
    {"from": "svc", "to": "h", "label": "`return err`"},
    {"from": "h", "to": "eh", "label": "`c.Error(err)`"},
    {"from": "eh", "to": "client", "label": "504"}
  ],
  "steps": [
    {"nodes": ["gorm"], "text": "Stopwatch habis: GORM berhenti menunggu dan membuat error yang membungkus `context.DeadlineExceeded`."},
    {"nodes": ["repo"], "edges": ["gorm>repo"], "token": {"edge": "gorm>repo", "label": "err"}, "text": "GORM mengembalikan error itu ke repository."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "Repository tidak mengecek apa-apa, langsung `return err` ke service."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "err"}, "text": "Service juga langsung `return err` ke handler."},
    {"nodes": ["h"], "edges": ["h>eh"], "token": {"edge": "h>eh", "label": "err"}, "text": "Handler tidak menulis 504 sendiri; ia mencatat error dengan `c.Error(err)` lalu `return`."},
    {"nodes": ["eh"], "text": "ErrorHandler mengenali timeout dengan `errors.Is(err, context.DeadlineExceeded)`, karena GORM membungkus error-nya."},
    {"nodes": ["client"], "edges": ["eh>client"], "token": {"edge": "eh>client", "label": "504"}, "text": "ErrorHandler menjawab `504 Gateway Timeout`, jadi user mendapat jawaban begitu batas waktunya habis."}
  ]
}
```

**1. Repository dan service hanya mengoper.** `WithContext(ctx)` membuat GORM ikut melihat stopwatch. Saat waktunya habis, `err` sudah berisi error timeout, jadi tidak perlu dicek di sini:

```go
func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}
```

**2. Handler mencatat, lalu `return`.** Handler tidak menulis `504` sendiri. Dengan begitu semua error punya bentuk yang sama dan tidak ada handler yang lupa:

```go
out, err := h.svc.List(c.Request.Context(), q)
if err != nil {
	c.Error(err) // ErrorHandler yang menjawab
	return
}
c.JSON(http.StatusOK, out)
```

**3. ErrorHandler memilih jawabannya.** Satu cabang di `switch` middleware error (lihat [Error Handling](#gin--error-handling)) mengenali timeout:

```go
case errors.Is(last.Err, model.ErrNotFound):
	writeError(c, http.StatusNotFound, "not_found", "product not found")
case errors.Is(last.Err, context.DeadlineExceeded): // batas waktu habis
	writeError(c, http.StatusGatewayTimeout, "timeout", "server took too long to respond")
default:
	log.Error("request failed", "error", last.Err) // detail hanya ke log
	writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
```

**Kenapa `errors.Is`, bukan `==`?** GORM tidak mengembalikan `context.DeadlineExceeded` apa adanya, tetapi membungkusnya dengan keterangan lain.

| Cara cek | Hasil untuk error yang dibungkus |
| --- | --- |
| `err == context.DeadlineExceeded` | `false`, hanya melihat bungkus luarnya |
| `errors.Is(err, context.DeadlineExceeded)` | `true`, membuka bungkusnya satu per satu sampai ketemu |

Hasil dengan PostgreSQL sungguhan (batas waktu 2 detik, tabel `products` dikunci dari `psql`):

| Kejadian | Status | Waktu | Body |
| --- | --- | --- | --- |
| `GET /products` saat tabel dikunci | 504 | 2,00 detik | `{"error":{"code":"timeout","message":"server took too long to respond"}}` |
| `GET /products` setelah kunci dilepas | 200 | 4,7 ms | daftar produk |

Tanpa middleware Timeout, request yang sama tidak mendapat jawaban apa pun: curl menyerah setelah 6 detik dengan status `000`.

Cara mengetesnya tanpa database: buat error yang dibungkus dengan `%w`, sama seperti yang dilakukan GORM, lalu pastikan jawabannya `504`. Satu baris di tabel test `ErrorHandler`:

```go
{"timeout",
	fmt.Errorf("query: %w", context.DeadlineExceeded), 504,
	`{"error":{"code":"timeout","message":"server took too long to respond"}}`},
```

Hasilnya `--- PASS: TestErrorHandler/timeout`.

## Meneruskan nilai lewat context

**Kegunaan:** membawa data request (user yang login, request ID) sampai ke lapisan bawah yang hanya menerima `context.Context`, misalnya untuk dicatat di log repository.

Ada dua tempat menyimpan nilai, dan keduanya berbeda:

| | `c.Set(key, v)` | `context.WithValue` pada `c.Request` |
| --- | --- | --- |
| Dibaca lewat | `c.Get`, `c.GetString`, `c.MustGet` | `c.Request.Context().Value(key)` |
| Terlihat oleh service yang hanya menerima `context.Context` | tidak | ya |
| Tipe key | biasanya `string` | tipe sendiri (disarankan) |

```go
type ctxKey string

const userKey ctxKey = "user"

func WithUser() gin.HandlerFunc {
	return func(c *gin.Context) {
		ctx := context.WithValue(c.Request.Context(), userKey, "jason")
		c.Request = c.Request.WithContext(ctx)
		c.Set("user", "jason") // untuk kode yang memegang *gin.Context
		c.Next()
	}
}
```

Hasil pembacaan di handler:

| Ekspresi | Hasil (bawaan) | Hasil dengan `ContextWithFallback = true` |
| --- | --- | --- |
| `c.Request.Context().Value(userKey)` | `jason` | `jason` |
| `c.Value("user")` (string key, dari `c.Set`) | `jason` | `jason` |
| `c.Value(userKey)` (key dari `WithValue`) | `nil` | `jason` |

Gunakan tipe key milik sendiri (`ctxKey`), bukan `string` polos, supaya tidak bentrok dengan paket lain. Simpan di context hanya data yang berlaku per request; jangan menyimpan dependency (database, logger) di sana.

## Goroutine: wajib `c.Copy()`

**Kegunaan:** pekerjaan sampingan di dalam handler, misalnya menulis audit log atau mengirim notifikasi, tanpa membuat client menunggu.

Gin **memakai ulang** objek `*gin.Context` untuk request berikutnya (lewat `sync.Pool`). Begitu handler selesai, `c` dikembalikan ke pool dan diisi data request lain. Goroutine yang masih memegang `c` akan membaca data milik request yang salah.

```go
router.GET("/bad", func(c *gin.Context) {
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", c.Query("id"), "path =", c.Request.URL.Path) // SALAH: c sudah dipakai request lain
	}()
	c.String(200, "ok")
})
```

Percobaan: `GET /bad?id=1` lalu langsung `GET /other?id=2` (handler `/other` berjalan lebih lama). Goroutine milik request pertama mencetak:

```text
[bad] goroutine membaca id = 2 path = /other
```

Request pertama membaca `id=2` dan path `/other`, padahal ia dipanggil dengan `id=1` di `/bad`. Bug ini muncul acak: bergantung pada waktu dan pada isi pool, jadi bisa saja kelihatan benar saat dites (percobaan yang sama dengan `-race` mencetak `id = 1`, karena mode itu sering membuang objek dari pool) lalu salah di produksi. Perbaikannya:

```go
router.GET("/good", func(c *gin.Context) {
	cp := c.Copy() // salinan yang aman dipakai di luar request
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", cp.Query("id"), "path =", cp.Request.URL.Path, "route =", cp.FullPath())
	}()
	c.String(200, "ok")
})
```

```text
[good] goroutine membaca id = 1 path = /good fullpath = /good
```

Hal yang perlu diketahui tentang `c.Copy()`:

- Salinan membawa request, param, dan isi `c.Keys` **saat dipanggil**. `c.Set` yang dilakukan sesudahnya tidak ikut (percobaan: salinan membaca `v`, aslinya sudah `baru`).
- Salinan hanya untuk **membaca**. Menulis response lewat salinan (`cp.JSON(...)`) gagal dengan nil pointer panic, karena response writer aslinya tidak dibawa.
- `cp.IsAborted()` selalu `true` supaya salinan tidak pernah menjalankan handler berikutnya.
- Cara yang lebih bersih: jangan bawa `c` sama sekali. Ambil nilai yang dibutuhkan ke variabel biasa sebelum `go`:

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")
	email := c.PostForm("email")
	go sendReceipt(reqID, email) // hanya string, tidak ada *gin.Context
	c.Status(http.StatusAccepted)
})
```

`func sendReceipt(reqID, email string)` mudah dites dan tidak bergantung pada Gin. Pakai `c.Copy()` hanya kalau kode di goroutine memang butuh `*gin.Context` (misalnya memanggil fungsi yang menerimanya).

### Kenapa `c.String` di handler aman, tapi `c` di goroutine tidak?

Masalahnya bukan pada method tertentu (`Query`, `String`, `JSON`, dan seterusnya). Masalahnya ada pada **kapan** baris itu dijalankan. Di contoh `/bad`:

| Baris | Kapan jalan | `c` masih milik request ini? |
| --- | --- | --- |
| `c.String(200, "ok")` | sekarang, sebelum handler selesai | ya |
| `c.Query("id")` di dalam `go func()` | 50 ms kemudian, sesudah handler selesai | belum tentu, mungkin sudah dipakai request lain |

Urutan waktunya:

```anim
{
  "title": "Kenapa c di dalam go func() membaca data request lain",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request 1", "sub": "`/bad?id=1`"},
    {"id": "c", "label": "`c`", "sub": "objek dari pool"},
    {"id": "g", "label": "goroutine"},
    {"id": "r2", "label": "request 2", "sub": "`?id=2`"}
  ],
  "edges": [
    {"from": "c", "to": "r1", "label": "Gin memberikan c"},
    {"from": "r1", "to": "g", "label": "`go func()`"},
    {"from": "r1", "to": "c", "label": "`c.String(200, \"ok\")`"},
    {"id": "back", "from": "r1", "to": "c", "label": "selesai: c kembali ke pool", "dashed": true},
    {"id": "reuse", "from": "c", "to": "r2", "label": "objek c yang sama"},
    {"from": "g", "to": "c", "label": "`c.Query(\"id\")`"},
    {"id": "read", "from": "c", "to": "g", "label": "`\"2\"`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1", "c"], "edges": ["c>r1"], "token": {"edge": "c>r1", "label": "c"}, "text": "0 ms: request `/bad?id=1` masuk, Gin memberikan `c`."},
    {"nodes": ["g"], "edges": ["r1>g"], "token": {"edge": "r1>g", "label": "go"}, "text": "0 ms: goroutine dibuat, tapi isinya belum jalan (masih tidur 50 ms)."},
    {"nodes": ["r1"], "edges": ["r1>c"], "text": "0 ms: `c.String(200, \"ok\")` jalan; `c` masih milik request ini."},
    {"nodes": ["c"], "edges": ["back"], "token": {"edge": "back", "label": "c"}, "text": "0 ms: handler selesai, Gin mengambil kembali `c` ke pool."},
    {"nodes": ["r2"], "edges": ["reuse"], "token": {"edge": "reuse", "label": "c"}, "text": "10 ms: request lain `?id=2` masuk, Gin memberikan objek `c` yang sama dengan isi baru."},
    {"nodes": ["g"], "edges": ["g>c"], "token": {"edge": "g>c", "label": "Query"}, "text": "50 ms: goroutine bangun dan memanggil `c.Query(\"id\")`."},
    {"nodes": ["g"], "edges": ["read"], "token": {"edge": "read", "label": "2"}, "text": "Hasilnya `2`, milik request lain; `c.Copy()` sama dengan memotret isi `c` sebelum diambil kembali."}
  ]
}
```

Bayangkan `c` sebagai nampan di restoran. Begitu kamu selesai, nampan langsung dipakai untuk pelanggan berikutnya. Teman yang baru melihat nampan itu belakangan akan melihat pesanan orang lain. `c.Copy()` sama dengan memotret isi nampan sebelum nampan itu diambil.

Aturannya berlaku untuk **semua** method `c`. Kebalikan dari contoh di atas juga berlaku: `c.Query` langsung di handler aman, sedangkan `c.String` di dalam `go func()` bermasalah.

> Selama masih di dalam handler (belum `return`), `c` boleh dipakai sebebasnya. Di dalam `go func()`, jangan pakai `c`.

### Kalau tidak pakai `c`, pakai apa?

| Goroutine butuh | Pakai |
| --- | --- |
| data request (id, email, user ID) | **variabel biasa** yang diambil sebelum `go`, cara yang paling disarankan |
| fungsi yang parameternya `*gin.Context` | `cp := c.Copy()`, hanya untuk membaca |
| `ctx` untuk database, Redis, atau HTTP client | context baru: `context.WithoutCancel(c.Request.Context())` atau `context.Background()`, ditambah `context.WithTimeout`. Jangan pakai `c.Request.Context()` langsung karena ikut batal begitu request selesai (lihat bagian berikutnya) |
| mengirim response ke client | **tidak bisa**. Response harus dikirim di handler, bukan di goroutine |

Contoh yang menggabungkan semuanya: data diambil ke variabel, response dikirim di handler, dan goroutine memakai context baru untuk menyimpan cache di Redis:

```go
router.GET("/products/:id", func(c *gin.Context) {
	id := c.Param("id")            // 1. ambil data selagi masih di handler
	product := findProduct(id)
	data, _ := json.Marshal(product) // disimpan sebagai JSON

	c.JSON(http.StatusOK, product) // 2. response dikirim di handler

	go func() {                    // 3. goroutine hanya memakai variabel biasa
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		defer cancel()
		rdb.Set(ctx, "product:"+id, data, 10*time.Minute)
	}()
})
```

## Pekerjaan sesudah response

**Kegunaan:** membalas client secepatnya, lalu mengerjakan hal berat di belakang. Contohnya user checkout: order disimpan, lalu server harus mengirim email konfirmasi yang butuh sekitar 2 detik.

| Cara | Yang dirasakan user |
| --- | --- |
| kirim email dulu, baru balas | menunggu 2 detik |
| balas dulu, email dikirim di goroutine | langsung dapat jawaban |

Untuk cara kedua, handler membalas `202 Accepted` ("permintaan diterima, sedang diproses"), lalu pekerjaan berat dijalankan di goroutine.

### Masalahnya: context request ikut mati

`sendEmail` butuh `ctx` untuk memanggil API email atau database. Kalau goroutine memakai `c.Request.Context()`, pekerjaannya gagal:

```go
router.POST("/bad", func(c *gin.Context) {
	ctx := c.Request.Context()
	c.JSON(http.StatusAccepted, gin.H{"status": "diterima"})
	go func() {
		time.Sleep(5 * time.Millisecond)
		sendEmail(ctx, "...") // ❌ ctx sudah batal
	}()
})
```

Context request **dibatalkan begitu handler selesai**, walaupun client tidak membatalkan apa pun:

```anim
{
  "title": "Context request ikut mati begitu handler selesai",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler", "sub": "`/bad`"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "h", "to": "client", "label": "`202`"},
    {"from": "h", "to": "g", "label": "`go func()` + ctx request"},
    {"from": "h", "to": "h", "label": "selesai: ctx dibatalkan"},
    {"from": "g", "to": "g", "label": "`ctx.Err(): context canceled`"}
  ],
  "steps": [
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "202"}, "text": "0 ms: handler membalas `202`."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "ctx"}, "text": "Goroutine dijalankan dengan `ctx := c.Request.Context()`; isinya baru jalan 5 ms kemudian."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "0 ms: handler selesai, dan context request dibatalkan, walaupun client tidak membatalkan apa pun."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "5 ms: goroutine mulai bekerja, tapi `ctx.Err()` sudah `context canceled`, jadi panggilan database atau HTTP langsung gagal."}
  ]
}
```

Percobaan dengan server sungguhan (`httptest.NewServer`) mencetak `ctx.Err() = context canceled` di goroutine 5 ms sesudah response diterima client.

### Solusinya: `context.WithoutCancel` + batas waktu sendiri

Go 1.21 menyediakan `context.WithoutCancel`: context baru yang **tidak ikut batal** saat request selesai.

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")                   // 1. ambil data
	parent := context.WithoutCancel(c.Request.Context()) // 2. ctx yang tidak ikut batal

	c.JSON(http.StatusAccepted, gin.H{"status": "diterima"}) // 3. balas client

	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // 4. batas waktu sendiri
		defer cancel()
		sendEmail(ctx, reqID)
	}()
})
```

| Langkah | Kenapa |
| --- | --- |
| 1. `reqID` diambil di handler | jangan pakai `c` di dalam `go func()` (lihat bagian goroutine di atas) |
| 2. `WithoutCancel` dibuat di handler | alasannya sama, karena `c.Request` ada di dalam `c`. Context baru ini tidak ikut batal |
| 3. balas client | user langsung dapat jawaban |
| 4. `WithTimeout` di goroutine | supaya pekerjaan tidak menggantung selamanya kalau server email lambat |

```anim
{
  "title": "Pekerjaan sesudah response dengan WithoutCancel dan batas waktu sendiri",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "h", "label": "handler", "sub": "`/orders`"},
    {"id": "g", "label": "goroutine"},
    {"id": "api", "label": "API email"}
  ],
  "edges": [
    {"from": "h", "to": "h", "label": "`WithoutCancel(...)`"},
    {"from": "h", "to": "client", "label": "`202`"},
    {"from": "h", "to": "g", "label": "`go func()` + parent"},
    {"id": "done", "from": "h", "to": "h", "label": "selesai: ctx request batal"},
    {"from": "g", "to": "g", "label": "`WithTimeout(parent, ...)`"},
    {"from": "g", "to": "api", "label": "`sendEmail(ctx, reqID)`"}
  ],
  "steps": [
    {"nodes": ["h"], "edges": ["h>h"], "text": "1-2. Di handler: ambil `reqID`, lalu buat `parent := context.WithoutCancel(c.Request.Context())`, context yang tidak ikut batal."},
    {"nodes": ["client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "202"}, "text": "3. Handler membalas `202`, jadi user langsung dapat jawaban."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "parent"}, "text": "Goroutine hanya membawa `parent` dan `reqID`, tidak membawa `c`."},
    {"nodes": ["h"], "edges": ["done"], "text": "Handler selesai dan context request dibatalkan, tetapi `parent` tidak ikut batal."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "4. Goroutine memberi batas waktu sendiri dengan `context.WithTimeout`, supaya tidak menggantung selamanya kalau server email lambat."},
    {"nodes": ["api"], "edges": ["g>api"], "token": {"edge": "g>api", "label": "ctx"}, "text": "`sendEmail(ctx, reqID)` jalan dengan `ctx.Err()` = `nil`, jadi pekerjaannya tetap lanjut."}
  ]
}
```

Hasil percobaan:

| Yang diukur | Hasil |
| --- | --- |
| Response ke client | `202 {"status":"diterima"}` |
| `ctx.Err()` di goroutine `/bad` (memakai `c.Request.Context()`) | `context canceled` |
| `ctx.Err()` di goroutine `/orders` (memakai `WithoutCancel`) | `nil`, pekerjaan tetap lanjut |
| `ctx.Err()` di goroutine `/orders`, sesudah client membatalkan koneksi | `nil` |

### `context.Background()` atau `context.WithoutCancel`?

Keduanya sama-sama tidak ikut batal. Bedanya ada pada nilai yang dibawa:

| | `context.Background()` | `context.WithoutCancel(c.Request.Context())` |
| --- | --- | --- |
| Ikut batal saat request selesai? | tidak | tidak |
| Membawa nilai yang disimpan di context request (lewat `context.WithValue`, misalnya request ID atau trace)? | tidak, kosong | ya |

Nilai yang disimpan dengan `c.Set` **tidak** ada di `c.Request.Context()`, jadi `WithoutCancel` juga tidak membawanya. Itu sebabnya `reqID` di contoh diambil dengan `c.GetString` dan dikirim sebagai parameter. Kalau tidak ada nilai yang disimpan di context request, kedua cara itu sama saja.

### Tiga hal yang wajib diperhatikan

1. **Selalu pakai `WithTimeout`.** Tanpa batas waktu, goroutine bisa menggantung selamanya.
2. **Goroutine bisa hilang saat server dimatikan.** Goroutine seperti ini tidak ikut ditunggu `srv.Shutdown`. Kalau server di-restart sebelum email terkirim, pekerjaannya hilang. Untuk pekerjaan yang **tidak boleh hilang** (pembayaran, invoice), jangan pakai goroutine. Simpan ke antrean (misalnya Kafka atau Redis queue), lalu kerjakan di worker terpisah. Shutdown yang rapi dibahas di [bab Server & Graceful Shutdown](#gin--server).
3. **Pasang `recover` sendiri di goroutine.** `gin.Recovery()` hanya melindungi goroutine request. Kalau goroutine buatanmu panic tanpa `recover`, **seluruh server mati**:

```go
go func() {
	defer func() {
		if r := recover(); r != nil {
			log.Println("panic di goroutine:", r)
		}
	}()
	ctx, cancel := context.WithTimeout(parent, 2*time.Second)
	defer cancel()
	sendEmail(ctx, reqID)
}()
```

## Ringkasan

| Kebutuhan | Pakai |
| --- | --- |
| Memanggil database, HTTP, Redis | `c.Request.Context()` |
| Batas waktu per request | `context.WithTimeout` + `c.Request = c.Request.WithContext(ctx)` |
| Bawa nilai ke service | `context.WithValue` dengan tipe key sendiri |
| Goroutine butuh data request | ambil nilainya dulu, atau `c.Copy()` |
| Kerja sesudah response | `context.WithoutCancel` + `WithTimeout` baru |
| `c` langsung sebagai `context.Context` | hindari, kecuali `ContextWithFallback = true` |

Selanjutnya: [Error Handling](#gin--error-handling) membahas cara mengubah error (termasuk `DeadlineExceeded`) menjadi response yang konsisten.
