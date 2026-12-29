Di Fiber ada beberapa "context" yang mudah tertukar: `*fiber.Ctx` (variabel `c`), `*fasthttp.RequestCtx` (`c.Context()`), dan `context.Context` standar Go (`c.UserContext()`). Masing-masing punya tugas berbeda. Bab ini menjelaskan kapan memakai yang mana, kenapa Fiber **tidak** membatalkan context saat client pergi, bagaimana memberi batas waktu per request, dan bagaimana memakai goroutine tanpa data yang tertukar atau server yang mati.

Semua hasil diukur dengan Fiber v2.52.9 (fasthttp v1.51.0). Tabel dan output berasal dari `app.Test(...)`, kecuali percobaan yang ditandai memakai server sungguhan dan `curl`.

## Tiga context di Fiber

**Kegunaan:** memanggil database, HTTP client, atau Redis dengan `context.Context` yang benar, dan tahu context mana yang tidak boleh dilempar ke lapisan bawah.

| | `c` (`*fiber.Ctx`) | `c.Context()` | `c.UserContext()` |
| --- | --- | --- | --- |
| Tipe | milik Fiber, dipakai ulang antar request | `*fasthttp.RequestCtx` | `context.Context` standar |
| Memenuhi `context.Context` | tidak | ya, tetapi tidak berguna (lihat bawah) | ya |
| Bawaan | | | `context.Background()` |
| Bisa dibatalkan atau diberi deadline | tidak | tidak | ya, lewat `c.SetUserContext(ctx)` |
| Dipakai untuk | param, query, body, `c.JSON`, `c.Locals` | fungsi khusus fasthttp (streaming, `SetBodyStreamWriter`) | `db.QueryContext`, `http.NewRequestWithContext`, `redis.Get(ctx, ...)` |

Hasil percobaan di handler yang membaca `c.UserContext()` tanpa middleware apa pun:

| Ekspresi | Hasil |
| --- | --- |
| `fmt.Sprintf("%T", c.Context())` | `*fasthttp.RequestCtx` |
| `fmt.Sprintf("%T", c.UserContext())` | `context.backgroundCtx` |
| `c.UserContext().Done() == nil` | `true` (tidak pernah dibatalkan) |
| `c.UserContext().Err()` | `nil` |
| `*fiber.Ctx` memenuhi `context.Context`? | tidak (`false`) |

`*fiber.Ctx` tidak bisa langsung dipakai sebagai `context.Context`, jadi kesalahan "kirim `c` ke `db.QueryContext`" ditolak compiler. Aturannya: **fungsi di lapisan bawah (repository, service, client) menerima `context.Context`, bukan `*fiber.Ctx`.** Handler yang memanggilnya:

```go
func (h *Handler) Get(c *fiber.Ctx) error {
	user, err := h.service.Find(c.UserContext(), c.Params("id"))
	if err != nil {
		return err
	}
	return c.JSON(user)
}
```

Dengan begitu service tidak bergantung pada Fiber dan mudah dites.

**Jangan lempar `c.Context()` sebagai `context.Context`.** Walau tipenya memenuhi interface, `Done()`-nya hanya tertutup saat **server dimatikan** (kata dokumentasi fasthttp: membuat channel baru per request terlalu mahal). Nilai yang dibaca lewat `Value(key)` sama dengan `c.Locals(key)`.

## Client pergi: tidak terdeteksi

**Kegunaan:** tahu bahwa query berat tidak otomatis berhenti saat client menutup koneksi, sehingga batas waktu harus dipasang sendiri.

Di `net/http`, context request dibatalkan saat client pergi. **Fiber tidak punya itu.** Percobaan dengan server sungguhan: handler `/slow` berputar 2 detik sambil memeriksa `c.UserContext().Done()` dan `c.Context().Done()`, lalu `curl -m 0.1` memutus koneksi setelah 100 ms.

| Sisi | Yang terjadi |
| --- | --- |
| Client (`curl`) | keluar dengan kode 28 (timeout) setelah 0,1 detik |
| Server | handler jalan penuh 2 detik, lalu menulis response ke koneksi yang sudah tutup |
| `c.UserContext().Done()` | tidak pernah tertutup (`false`) |
| `c.Context().Done()` | tidak pernah tertutup (`false`) |

Log server: `handler selesai setelah 2s userDone=false fasthttpDone=false`. Konsekuensinya: tanpa batas waktu, request yang ditinggal client tetap menghabiskan goroutine, koneksi database, dan CPU sampai selesai. Obatnya adalah deadline pada context, di bagian berikut.

## Batas waktu per request

**Kegunaan:** mencegah satu query lambat menahan goroutine dan koneksi database tanpa batas. Lebih baik membalas `504` setelah 3 detik daripada membuat client menunggu semenit.

Cara yang benar: pasang deadline pada `UserContext`, lalu **kode lambat yang memeriksanya**.

```go
package main

import (
	"context"
	"errors"
	"log"
	"time"

	"github.com/gofiber/fiber/v2"
)

func Timeout(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		ctx, cancel := context.WithTimeout(c.UserContext(), d)
		defer cancel() // wajib: lepaskan timer
		c.SetUserContext(ctx)
		return c.Next()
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

func query(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		v, err := slowQuery(c.UserContext(), d)
		switch {
		case errors.Is(err, context.DeadlineExceeded):
			return c.Status(fiber.StatusGatewayTimeout).JSON(fiber.Map{"error": "timeout"})
		case errors.Is(err, context.Canceled):
			return nil // dibatalkan dari dalam aplikasi, tidak ada yang perlu dijawab
		case err != nil:
			return err
		}
		return c.JSON(fiber.Map{"result": v})
	}
}

func main() {
	app := fiber.New()
	app.Use(Timeout(50 * time.Millisecond))
	app.Get("/fast", query(10*time.Millisecond))
	app.Get("/slow", query(500*time.Millisecond))
	log.Fatal(app.Listen(":8080"))
}
```

Hasil percobaan:

| Request | Lama kerja | Status | Body | Waktu total |
| --- | --- | --- | --- | --- |
| `GET /fast` | 10 ms | 200 | `{"result":"selesai"}` | sekitar 10 ms |
| `GET /slow` | 500 ms | 504 | `{"error":"timeout"}` | sekitar 50 ms |

Request lambat berhenti di 50 ms, bukan 500 ms, karena `slowQuery` ikut berhenti saat `ctx.Done()` tertutup. Karena di Fiber tidak ada sinyal client pergi, `context.Canceled` praktis hanya muncul kalau kita sendiri memanggil `cancel()`. Yang sering muncul adalah `DeadlineExceeded` (balas `504`).

**Batas waktu hanya memutus kerja yang mau mendengarkan.** Handler yang tidak memeriksa context tidak akan terhenti. Percobaan: timeout 50 ms, handler memakai `time.Sleep(100 * time.Millisecond)` tanpa memeriksa context.

| Yang diukur | Hasil |
| --- | --- |
| Waktu total | sekitar 100 ms |
| Status | 200, body `{"ctxErr":"context deadline exceeded","ok":true}` |

Middleware timeout tidak bisa "membunuh" handler. Ia hanya menandai context. Semua pemanggilan lambat (database, HTTP, Redis) harus memakai versi `...Context` dan meneruskan `c.UserContext()`.

**`timeout.NewWithContext` dari Fiber.** Paket `middleware/timeout` punya versi yang bekerja dengan cara yang sama (deadline di `UserContext`), tanpa goroutine tambahan. Berbeda dengan `Use`, ia membungkus satu handler:

```go
app.Get("/slow", timeout.NewWithContext(func(c *fiber.Ctx) error {
	_, err := slowQuery(c.UserContext(), 500*time.Millisecond)
	return err
}, 50*time.Millisecond))
```

| Handler | Hasil |
| --- | --- |
| `slowQuery` 500 ms, batas 50 ms | `408 Request Timeout` setelah sekitar 50 ms |
| handler cepat (`c.SendString("cepat")`) | 200 `cepat` |
| handler mengembalikan `errDB`, dan `errDB` didaftarkan sebagai argumen ketiga | `408 Request Timeout` |
| handler tidur 100 ms tanpa memeriksa context, batas 20 ms | 200 `selesai` setelah 100 ms |

Dua catatan: statusnya `408` (bukan `504` seperti buatan kita di atas), dan baris terakhir menunjukkan hal yang sama dengan percobaan sebelumnya, yaitu handler yang tidak mendengarkan context tidak akan dipotong. Argumen ketiga (`tErrs ...error`) mendaftarkan error tambahan, misalnya error driver database, yang juga dianggap timeout. Kalau butuh `504` atau body JSON, pakai middleware buatan sendiri di atas, atau petakan `context.DeadlineExceeded` di `ErrorHandler` ([bab Error Handling](#fiber--error-handling)).

**Jangan memakai `timeout.New`** (versi tanpa `WithContext`) yang menjalankan handler di goroutine lain: Fiber sendiri mencatat peringatan data race dan handler yang masih jalan menyentuh `c` yang sudah dikembalikan ke pool (lihat [bab Middleware](#fiber--middleware)).

Kalau hanya sebagian route yang butuh batas waktu berbeda (misalnya upload lebih lama), pasang `Timeout(...)` di grup atau route itu, bukan global.

## Meneruskan nilai lewat context

**Kegunaan:** membawa data request (user yang login, request ID) sampai ke lapisan bawah yang hanya menerima `context.Context`, misalnya untuk dicatat di log repository.

Ada dua tempat menyimpan nilai, dan keduanya terpisah:

| | `c.Locals(key, v)` | `context.WithValue` pada `UserContext` |
| --- | --- | --- |
| Dibaca lewat | `c.Locals(key)` | `c.UserContext().Value(key)` |
| Terlihat oleh service yang hanya menerima `context.Context` | tidak | ya |
| Tipe key | biasanya `string` | tipe sendiri (disarankan) |

```go
type ctxKey string

const userKey ctxKey = "user"

func WithUser() fiber.Handler {
	return func(c *fiber.Ctx) error {
		c.Locals("user", "jason") // untuk kode yang memegang *fiber.Ctx
		ctx := context.WithValue(c.UserContext(), userKey, "jason")
		c.SetUserContext(ctx) // untuk kode yang hanya menerima context.Context
		return c.Next()
	}
}
```

Hasil pembacaan di handler:

| Ekspresi | Hasil |
| --- | --- |
| `c.Locals("user")` | `jason` |
| `c.UserContext().Value(userKey)` | `jason` |
| `c.UserContext().Value("user")` (key `string` polos) | `nil` |

Key `string` polos tidak sama dengan `ctxKey("user")`, jadi gunakan tipe key milik sendiri supaya tidak bentrok dengan paket lain. Simpan di context hanya data yang berlaku per request; jangan menyimpan dependency (database, logger) di sana.

## Goroutine: jangan pegang `c`

**Kegunaan:** pekerjaan sampingan di dalam handler, misalnya menulis audit log atau mengirim notifikasi, tanpa membuat client menunggu.

Fiber **memakai ulang** objek `*fiber.Ctx` dan `fasthttp.RequestCtx` untuk request berikutnya (lewat `sync.Pool`). Begitu handler selesai, `c` dikembalikan ke pool. Ada dua akibat yang terukur, dan Fiber **tidak punya `c.Copy()`**.

**Akibat 1: server mati.** Goroutine yang membaca `c` sesudah handler selesai bisa menemui pointer yang sudah `nil`:

```go
app.Get("/bad", func(c *fiber.Ctx) error {
	go func() {
		time.Sleep(50 * time.Millisecond)
		log.Println("id =", c.Query("id"), "path =", c.Path()) // SALAH: c sudah dikembalikan ke pool
	}()
	return c.SendString("ok")
})
```

Percobaan dengan server sungguhan, goroutine dibungkus `recover` supaya pesannya terlihat:

| Request | Yang dicetak goroutine |
| --- | --- |
| `GET /bad?id=1` sendirian | panic: `invalid memory address or nil pointer dereference` |
| `GET /bad?id=1` lalu langsung `GET /other?id=2` | `id = 2 path = /other` (data request lain) |

Tanpa `recover`, panic di goroutine **mematikan seluruh program**, dan `recover.New()` tidak bisa menolong karena middleware itu hanya melindungi goroutine request. Percobaan: handler `go func() { panic("goroutine meledak") }()` dengan `recover.New()` terpasang.

| Langkah | Hasil |
| --- | --- |
| `GET /panic` | 200 `ok` (response terkirim dulu) |
| request berikutnya | koneksi ditolak (`curl` exit 7) |
| log | `panic: goroutine meledak` dan stack trace, proses berhenti |

**Akibat 2: string yang berubah diam-diam.** Ini jebakan fasthttp yang lebih halus. `c.Query`, `c.Params`, `c.Get`, `c.Body()` dan kawan-kawannya mengembalikan string/slice yang **menunjuk ke buffer milik fasthttp**, bukan salinan. Buffer itu ditulis ulang oleh request berikutnya. Percobaan: handler menyimpan `id := c.Query("id")` ke variabel biasa, lalu goroutine membaca `id` 30 ms kemudian. 400 request berurutan lewat satu koneksi:

| Cara menyimpan nilai | Goroutine membaca nilai yang salah |
| --- | --- |
| `id := c.Query("id")` | 399 dari 400 |
| `id := utils.CopyString(c.Query("id"))` | 0 dari 400 |
| `id := c.Query("id")` dengan `fiber.Config{Immutable: true}` | 0 dari 400 |

Contoh yang salah dibaca, dari percobaan yang sama dengan 10 request berurutan (harapan lawan nilai yang dibaca goroutine):

```text
harapan=user-1-abcdefghij dibaca=user-10-abcdefghi
harapan=user-3-abcdefghij dibaca=user-10-abcdefghi
```

Goroutine membaca isi request **terakhir** (ke-10), dipotong sepanjang string aslinya. Tidak ada panic, tidak ada pesan, hanya data yang salah, dan bug ini hanya muncul saat ada banyak request. Aturan yang aman:

- **Ambil semua nilai yang dibutuhkan dari `c` ke variabel biasa sebelum `go`, dan salin string-nya.** Jangan kirim `c` ke goroutine.
- Untuk string, pakai `utils.CopyString` (`github.com/gofiber/fiber/v2/utils`) atau `strings.Clone`. Untuk `[]byte`, pakai `append([]byte(nil), b...)`.
- Atau set `Immutable: true` di `fiber.Config` supaya semua nilai dari `c` otomatis disalin. Harganya sedikit alokasi memori tambahan per request. Detail ada di [bab Membaca Request](#fiber--request).

```go
app.Post("/orders", func(c *fiber.Ctx) error {
	reqID := utils.CopyString(c.Get("X-Request-ID"))
	email := utils.CopyString(c.FormValue("email"))
	go sendReceipt(reqID, email) // hanya string, tidak ada *fiber.Ctx
	return c.SendStatus(fiber.StatusAccepted)
})
```

`func sendReceipt(reqID, email string)` mudah dites dan tidak bergantung pada Fiber. Nilai di `c.Locals` yang kita taruh sendiri (bukan hasil `c.Query` dan sejenisnya) aman dibaca di goroutine selama diambil **sebelum** `go`.

## Pekerjaan sesudah response

**Kegunaan:** membalas `202 Accepted` secepatnya, lalu mengerjakan hal berat (kirim email, resize gambar) di belakang.

Masalahnya: kalau ada middleware timeout seperti di atas, context-nya **dibatalkan begitu handler selesai** (`defer cancel()`). Goroutine yang memakai `c.UserContext()` langsung ikut terputus. Go 1.21 menyediakan `context.WithoutCancel`: context baru yang tetap membawa nilainya tetapi tidak ikut dibatalkan.

```go
g.Post("/benar", func(c *fiber.Ctx) error {
	reqID := "benar"
	parent := context.WithoutCancel(c.UserContext()) // lepas dari pembatalan request
	go func() {
		ctx, cancel := context.WithTimeout(parent, 2*time.Second) // tetap beri batas sendiri
		defer cancel()
		sendEmail(ctx, reqID)
	}()
	return c.SendStatus(fiber.StatusAccepted)
})
```

Percobaan dengan server sungguhan, `sendEmail` menunggu 100 ms lalu mencatat `ctx.Err()`. `/t` adalah grup dengan middleware `Timeout(2 * time.Second)`.

| Route | Goroutine memakai | `ctx.Err()` di goroutine |
| --- | --- | --- |
| `POST /orders` (tanpa middleware timeout) | `c.UserContext()` | `nil` |
| `POST /t/naif` | `c.UserContext()` | `context canceled` |
| `POST /t/benar` | `WithoutCancel` + `WithTimeout` baru | `nil` |

```anim
{
  "title": "Pekerjaan sesudah response di grup /t: context request batal, WithoutCancel tidak",
  "layout": "sequence",
  "nodes": [
    {"id": "mw", "label": "middleware Timeout"},
    {"id": "h", "label": "handler"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "h", "label": "`WithoutCancel(...)`"},
    {"from": "h", "to": "g", "label": "`go func()` + parent"},
    {"from": "h", "to": "mw", "label": "`202`", "dashed": true},
    {"from": "mw", "to": "mw", "label": "`defer cancel()`"},
    {"from": "g", "to": "g", "label": "naif: `context canceled`"},
    {"id": "ok", "from": "g", "to": "g", "label": "benar: `nil`"}
  ],
  "steps": [
    {"nodes": ["mw", "h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "Middleware `Timeout` memasang context dengan batas waktu lewat `c.SetUserContext(ctx)`, lalu memanggil `c.Next()`."},
    {"nodes": ["h"], "edges": ["h>h"], "text": "Handler membuat `parent := context.WithoutCancel(c.UserContext())`: tetap membawa nilainya, tetapi tidak ikut dibatalkan."},
    {"nodes": ["g"], "edges": ["h>g"], "token": {"edge": "h>g", "label": "parent"}, "text": "Goroutine dijalankan dengan `parent`, lalu memberi batas sendiri dengan `context.WithTimeout(parent, 2*time.Second)`."},
    {"nodes": ["mw"], "edges": ["h>mw"], "token": {"edge": "h>mw", "label": "202"}, "text": "Handler membalas `202` lalu selesai, dan jalannya kembali ke middleware."},
    {"nodes": ["mw"], "edges": ["mw>mw"], "text": "`defer cancel()` di middleware membatalkan context request begitu handler selesai."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "Goroutine yang memakai `c.UserContext()` langsung (`/t/naif`) ikut terputus: `ctx.Err()` = `context canceled`."},
    {"nodes": ["g"], "edges": ["ok"], "text": "Goroutine dengan `WithoutCancel` + `WithTimeout` baru (`/t/benar`) tetap jalan: `ctx.Err()` = `nil`."}
  ]
}
```

Jadi tanpa middleware timeout `UserContext` memang tidak pernah dibatalkan, tetapi begitu seseorang menambahkan middleware timeout, kode "naif" mulai gagal. Pola `WithoutCancel` aman di kedua keadaan. Tiga catatan:

- Beri **batas waktu sendiri** (`WithTimeout`) pada context baru, kalau tidak, kerja bisa menggantung selamanya.
- Goroutine seperti ini tidak ikut `app.Shutdown`. Saat server dimatikan, kerja yang sedang jalan bisa terputus. Untuk pekerjaan yang tidak boleh hilang, kirim ke antrean (misalnya lewat message broker) dan kerjakan di worker terpisah. Shutdown yang rapi dibahas di [bab Server & Graceful Shutdown](#fiber--server).
- **Tangkap panic di goroutine sendiri** (`defer recover()`), seperti terbukti di atas: `recover.New()` hanya melindungi goroutine request, bukan goroutine yang kita buat.

## Ringkasan

| Kebutuhan | Pakai |
| --- | --- |
| Memanggil database, HTTP, Redis | `c.UserContext()` |
| Batas waktu per request | `context.WithTimeout` + `c.SetUserContext(ctx)` |
| Deteksi client pergi | tidak tersedia, pakai deadline |
| Bawa nilai ke service | `context.WithValue` dengan tipe key sendiri |
| Goroutine butuh data request | ambil dan salin nilainya dulu (`utils.CopyString`) |
| Kerja sesudah response | `context.WithoutCancel` + `WithTimeout` baru, dan `recover` sendiri |
| `c.Context()` sebagai `context.Context` | hindari, `Done()` hanya tertutup saat server mati |

Selanjutnya: [Error Handling](#fiber--error-handling) membahas cara mengubah error (termasuk `DeadlineExceeded`) menjadi response yang konsisten.
