Di Gin ada dua "context" yang mudah tertukar: `*gin.Context` (variabel `c`) dan `context.Context` milik request (`c.Request.Context()`). Keduanya punya tugas berbeda. Bab ini menjelaskan kapan memakai yang mana, bagaimana membatalkan kerja saat client pergi, bagaimana memberi batas waktu per request, dan bagaimana memakai goroutine tanpa data yang tertukar.

Semua hasil diukur dengan Gin v1.12.0. Tabel dan output berasal dari `httptest`, kecuali satu percobaan dengan server sungguhan yang ditandai.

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

## Pekerjaan sesudah response

**Kegunaan:** membalas `202 Accepted` secepatnya, lalu mengerjakan hal berat (kirim email, resize gambar) di belakang.

Masalahnya: context request **dibatalkan begitu handler selesai** dan response terkirim. Kalau goroutine memakai `c.Request.Context()` langsung untuk memanggil database atau HTTP client, kerjanya ikut terputus. Go 1.21 menyediakan `context.WithoutCancel`: context baru yang tetap membawa nilainya (request ID dan lain-lain) tetapi tidak ikut dibatalkan.

```go
router.POST("/orders", func(c *gin.Context) {
	reqID := c.GetString("request_id")
	parent := context.WithoutCancel(c.Request.Context()) // lepas dari pembatalan request

	c.JSON(http.StatusAccepted, gin.H{"status": "diterima"})

	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // tetap beri batas sendiri
		defer cancel()
		sendEmail(ctx, reqID)
	}()
})
```

Percobaan: client membatalkan request setelah menerima response.

| Yang diukur | Hasil |
| --- | --- |
| Response ke client | `202 {"status":"diterima"}` |
| `ctx.Err()` di goroutine, sesudah client membatalkan | `nil` (kerja tetap lanjut) |

Tiga catatan:

- Beri **batas waktu sendiri** (`WithTimeout`) pada context baru, kalau tidak, kerja bisa menggantung selamanya.
- Goroutine seperti ini tidak ikut `srv.Shutdown`. Saat server dimatikan, kerja yang sedang jalan bisa terputus. Untuk pekerjaan yang tidak boleh hilang, kirim ke antrean (misalnya lewat message broker) dan kerjakan di worker terpisah. Shutdown yang rapi dibahas di [bab Server & Graceful Shutdown](#gin--server).
- Tangkap panic di goroutine sendiri (`defer recover()`): `gin.Recovery()` hanya melindungi goroutine request, bukan goroutine yang kita buat.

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
