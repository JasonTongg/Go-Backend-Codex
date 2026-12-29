Sampai bab sebelumnya kita menjalankan server dengan `app.Listen(":8080")`. Untuk belajar itu cukup. Untuk production ada tiga hal yang perlu diatur: **timeout** (supaya client yang lambat tidak menahan koneksi selamanya), **graceful shutdown** (supaya request yang sedang jalan tidak terputus saat deploy), dan **health check** (supaya load balancer tahu kapan server siap).

Semua versi di bab ini dijalankan dengan Fiber v2.52.9 dan Go 1.25 atau lebih baru. Fiber berjalan di atas fasthttp, jadi beberapa hal berbeda dari `net/http` (misalnya tidak ada `http.Server` yang kita pegang sendiri). Perbedaan itu dibahas di tiap bagian.

## app.Listen dan fiber.Config

**Kegunaan:** menentukan timeout koneksi, mematikan server dengan rapi, dan mengubah perilaku server tanpa menyentuh handler. Semuanya lewat satu tempat: `fiber.Config` di `fiber.New`.

Di Fiber tidak ada `http.Server` yang kita buat sendiri. Objek `*fiber.App` sudah membungkus server fasthttp, dan pengaturannya dikirim lewat `fiber.Config`. Jadi `app.Listen(addr)` bukan "jalan pintas tanpa timeout" seperti `r.Run` di framework lain: timeout-nya tetap bisa diatur, hanya saja lewat config.

`app.Listen(addr)` melakukan empat hal berurutan: membuka listener TCP, menjalankan hook `OnListen`, mencetak banner (kecuali `DisableStartupMessage: true`), lalu melayani koneksi. Fungsi ini **memblokir** sampai server dimatikan. Karena itu, kalau kita ingin menunggu sinyal di `main`, `Listen` dijalankan di goroutine.

Isi bawaan yang penting, dibaca dari `fiber.New().Config()`:

| Field | Nilai bawaan | Artinya |
| --- | --- | --- |
| `ReadTimeout` | `0` (tanpa batas) | waktu membaca seluruh request |
| `WriteTimeout` | `0` (tanpa batas) | waktu menulis response |
| `IdleTimeout` | `0` (tanpa batas) | lama koneksi keep-alive boleh menganggur |
| `ReadBufferSize` | `4096` | buffer per koneksi, sekaligus batas ukuran header |
| `BodyLimit` | `4194304` (4 MB) | ukuran body maksimum |
| `Prefork` | `false` | satu proses saja |
| `ProxyHeader` | kosong | `c.IP()` tidak membaca header proxy |
| `EnableTrustedProxyCheck` | `false` | semua koneksi dianggap proxy tepercaya (kalau `ProxyHeader` diisi) |

Penting: **bawaan Fiber tidak punya timeout sama sekali**. Server yang langsung dibuka ke internet dengan config bawaan bisa ditahan oleh client yang sengaja lambat. Isi minimal `ReadTimeout` dan `IdleTimeout`.

## Timeout

**Kegunaan:** membuang koneksi dari client yang lambat atau macet, supaya koneksi dan memori server tidak habis oleh client seperti itu.

```go
app := fiber.New(fiber.Config{
	ReadTimeout:  10 * time.Second,
	WriteTimeout: 15 * time.Second,
	IdleTimeout:  60 * time.Second,
})
```

| Field | Yang dibatasi |
| --- | --- |
| `ReadTimeout` | waktu membaca request (header dan body) sampai selesai. Melawan client yang mengirim data sangat pelan (serangan Slowloris) |
| `WriteTimeout` | waktu **menulis** response ke client |
| `IdleTimeout` | berapa lama koneksi keep-alive boleh menganggur menunggu request berikutnya. Kalau 0, Fiber memakai nilai `ReadTimeout` |

Angka di atas hanya contoh. Percobaan nyata dengan `ReadTimeout: 1s` dan `IdleTimeout: 2s`, memakai koneksi TCP mentah:

| Percobaan | Hasil |
| --- | --- |
| kirim header request setengah, lalu diam | server menjawab `408 Request Timeout` dan menutup koneksi setelah 1,0 detik |
| kirim satu request lengkap, lalu diam (keep-alive) | koneksi ditutup server setelah 2,0 detik |

`WriteTimeout` sering disalahpahami. Ia **tidak** membatasi lama handler. Percobaan dengan `WriteTimeout: 1s`:

| Endpoint | Perilaku | Hasil |
| --- | --- | --- |
| handler tidur 2 detik lalu `c.SendString("selesai")` | handler lambat, tetapi menulis response cepat | `200`, body `selesai`, selesai dalam 2,0 detik |
| `c.Send` 50 MB ke client yang dibatasi 10 MB/detik | penulisan response yang lama | terpotong: client hanya menerima sekitar 20 MB, lalu koneksi ditutup (curl exit 18) |

Jadi: `WriteTimeout` memotong **penulisan** yang lambat. Kalau ada endpoint download besar atau stream SSE (lihat [bab Response](#fiber--response)), batas ini harus longgar. Batas waktu untuk **logika handler** (query lambat, memanggil API lain) diatur lewat context, lihat [bab Context, Goroutine & Timeout](#fiber--context).

## Graceful shutdown

**Kegunaan:** deploy versi baru, restart container, atau Kubernetes mengirim `SIGTERM`. Tanpa graceful shutdown, proses mati seketika dan request yang sedang jalan (misalnya pembayaran yang baru setengah diproses) terputus.

Langkahnya:

1. Buat context yang batal saat proses menerima `SIGINT` (Ctrl+C) atau `SIGTERM`, dengan `signal.NotifyContext`.
2. Jalankan `app.Listen` di goroutine.
3. Tunggu sampai context batal (`<-ctx.Done()`).
4. Panggil `app.ShutdownWithTimeout(...)`. Ia menutup listener (tidak menerima koneksi baru), menutup koneksi yang menganggur, lalu menunggu request yang sedang jalan selesai.

```go
package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gofiber/fiber/v2"
)

func main() {
	app := fiber.New(fiber.Config{
		ReadTimeout:  10 * time.Second,
		WriteTimeout: 15 * time.Second,
		IdleTimeout:  60 * time.Second,
	})

	app.Get("/slow", func(c *fiber.Ctx) error {
		time.Sleep(3 * time.Second)
		return c.SendString("selesai")
	})

	app.Hooks().OnListen(func(d fiber.ListenData) error {
		log.Printf("hook: listen di %s:%s tls=%v",
			d.Host, d.Port, d.TLS)
		return nil
	})
	app.Hooks().OnShutdown(func() error {
		log.Println("hook: OnShutdown jalan")
		return nil
	})

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM,
	)
	defer stop()

	go func() {
		if err := app.Listen(":18921"); err != nil {
			log.Fatalf("server: %v", err)
		}
		log.Println("Listen selesai")
	}()

	<-ctx.Done()
	stop()
	log.Println("shutdown dimulai")

	err := app.ShutdownWithTimeout(10 * time.Second)
	if err != nil {
		log.Printf("shutdown paksa: %v", err)
	}
	log.Println("server berhenti")
}
```

Hal yang perlu diperhatikan:

- Berbeda dengan `http.Server`, `app.Listen` mengembalikan **`nil`** (bukan `ErrServerClosed`) setelah shutdown. Jadi `if err != nil` sudah cukup, tidak perlu `errors.Is`.
- `Listen` kembali **segera** saat shutdown dimulai, sedangkan `ShutdownWithTimeout` masih menunggu request yang jalan. Karena itu `main` harus menunggu `ShutdownWithTimeout` selesai, bukan menunggu `Listen`. Pada program di atas itu terjadi otomatis, karena `main` memanggilnya langsung.
- `stop()` dipanggil setelah sinyal pertama. Sesudah itu, Ctrl+C kedua mematikan proses langsung (perilaku bawaan Go), berguna kalau shutdown macet.
- Kalau batas waktu habis, `ShutdownWithTimeout` memutus koneksi yang masih aktif dan mengembalikan error.
- Pilihan lain: `app.Shutdown()` (menunggu tanpa batas) dan `app.ShutdownWithContext(ctx)` (batasnya dari context).

Hasil percobaan: program dijalankan, lalu `GET /slow` dikirim (butuh 3 detik). Satu detik kemudian proses diberi `SIGTERM`.

| Kejadian | Hasil |
| --- | --- |
| `GET /slow` yang sedang jalan saat `SIGTERM` | tetap selesai: status `200`, body `selesai` |
| Request baru setelah `SIGTERM` | tidak dilayani (curl menunggu sampai timeout 1 detik, tanpa response) |
| Koneksi keep-alive yang sedang menganggur saat `SIGTERM` | langsung ditutup, proses selesai dalam sekitar 1 detik |
| Urutan log | `hook: listen di 0.0.0.0:18921 tls=false`, `shutdown dimulai`, `Listen selesai`, lalu setelah request tadi selesai `hook: OnShutdown jalan` dan `server berhenti` |

```anim
{
  "title": "Graceful shutdown: SIGTERM datang saat GET /slow masih berjalan",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "srv", "label": "server", "sub": "`app`"},
    {"id": "main", "label": "main"},
    {"id": "os", "label": "OS"}
  ],
  "edges": [
    {"id": "notify", "from": "main", "to": "main", "label": "`signal.NotifyContext`"},
    {"from": "main", "to": "srv", "label": "`go app.Listen(...)`"},
    {"from": "client", "to": "srv", "label": "GET /slow (3 detik)"},
    {"id": "wait", "from": "main", "to": "main", "label": "`<-ctx.Done()`"},
    {"from": "os", "to": "main", "label": "`SIGTERM`"},
    {"id": "shutdown", "from": "main", "to": "srv", "label": "`ShutdownWithTimeout`"},
    {"id": "new", "from": "client", "to": "srv", "label": "request baru", "dashed": true},
    {"from": "srv", "to": "client", "label": "200 selesai"},
    {"from": "srv", "to": "main", "label": "selesai", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["notify"], "text": "1. `main` membuat context yang batal saat proses menerima `SIGINT` atau `SIGTERM`, dengan `signal.NotifyContext`."},
    {"nodes": ["srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "go"}, "text": "2. `app.Listen` dijalankan di goroutine."},
    {"nodes": ["client", "srv"], "edges": ["client>srv"], "token": {"edge": "client>srv", "label": "request"}, "text": "Client mengirim `GET /slow`, yang butuh 3 detik."},
    {"nodes": ["main"], "edges": ["wait"], "text": "3. `main` menunggu sampai context batal (`<-ctx.Done()`)."},
    {"nodes": ["os", "main"], "edges": ["os>main"], "token": {"edge": "os>main", "label": "SIGTERM"}, "text": "Satu detik kemudian proses menerima `SIGTERM`; context batal dan log mencetak `shutdown dimulai`."},
    {"nodes": ["srv"], "edges": ["shutdown"], "token": {"edge": "shutdown", "label": "Shutdown"}, "text": "4. `app.ShutdownWithTimeout(10 * time.Second)` menutup listener dan koneksi yang menganggur; `Listen` langsung kembali."},
    {"nodes": ["client"], "edges": ["new"], "text": "Request baru setelah `SIGTERM` tidak dilayani: curl menunggu sampai timeout, tanpa response."},
    {"nodes": ["srv", "client"], "edges": ["srv>client"], "token": {"edge": "srv>client", "label": "200"}, "text": "`ShutdownWithTimeout` menunggu request yang sedang jalan: `GET /slow` tetap selesai dengan status `200`, body `selesai`."},
    {"nodes": ["main"], "edges": ["srv>main"], "token": {"edge": "srv>main", "label": "selesai"}, "text": "Sesudah request itu selesai, log mencetak `hook: OnShutdown jalan` dan `server berhenti`."}
  ]
}
```

Dokumentasi Fiber menyebut bahwa shutdown "tidak menutup koneksi keep-alive". Pada percobaan ini koneksi yang menganggur ditutup langsung. Yang bisa menahan shutdown adalah koneksi yang sedang **membaca** request tanpa selesai. Percobaan: client mengirim header setengah, lalu proses diberi `SIGTERM` dengan `ShutdownWithTimeout(3 * time.Second)`.

| Kejadian | Hasil |
| --- | --- |
| proses berhenti | setelah 3 detik, bukan segera |
| `ShutdownWithTimeout` | mengembalikan `context deadline exceeded` dan memutus koneksi itu |

Jadi batas waktu di `ShutdownWithTimeout` adalah jaring pengaman yang nyata: tanpanya (`app.Shutdown()`), client macet seperti itu bisa menahan deploy sampai `ReadTimeout` habis, atau selamanya kalau `ReadTimeout` kosong.

## Hooks

**Kegunaan:** menjalankan kode pada momen tertentu siklus hidup server: membuka koneksi database sebelum server siap, atau menutup koneksi itu setelah server berhenti.

Dua hook yang paling sering dipakai sudah ada di program di atas:

| Hook | Kapan jalan | Isi yang diterima |
| --- | --- | --- |
| `OnListen` | setelah listener terbuka, sebelum menerima request | `fiber.ListenData` dengan `Host`, `Port`, `TLS` |
| `OnShutdown` | **setelah** `Shutdown` selesai (request terakhir sudah tuntas) | tidak ada |

Karena `OnShutdown` jalan di akhir, di sanalah tempat yang aman untuk menutup resource yang masih dipakai handler (database, client cache). Hook lain: `OnRoute`, `OnName`, `OnGroup`, `OnMount`, dan `OnFork` (untuk Prefork).

## Health dan readiness

**Kegunaan:** Kubernetes, Docker, dan load balancer perlu bertanya ke aplikasi "kamu hidup?" dan "kamu siap menerima traffic?". Dua pertanyaan itu berbeda, jadi biasanya ada dua endpoint.

| Endpoint | Pertanyaan | Isinya | Kalau gagal |
| --- | --- | --- | --- |
| `/healthz` (liveness) | proses masih hidup? | tidak mengecek apa-apa, cukup balas `200` | proses di-restart |
| `/readyz` (readiness) | siap melayani traffic? | cek dependency (database, cache), dan sedang shutdown atau tidak | traffic dialihkan ke instance lain, proses tidak di-restart |

Jangan taruh pengecekan database di liveness. Kalau database mati, semua instance akan di-restart terus padahal restart tidak memperbaiki apa-apa.

Fiber punya middleware `healthcheck` di `github.com/gofiber/fiber/v2/middleware/healthcheck`. Ia memasang dua endpoint `GET` dengan fungsi probe `func(*fiber.Ctx) bool`. Nama bawaannya `/livez` dan `/readyz`; di contoh ini `/livez` diganti menjadi `/healthz`.

Trik penting untuk deploy tanpa error: saat menerima `SIGTERM`, ubah dulu readiness jadi `503`, tunggu sebentar supaya load balancer berhenti mengirim traffic, **baru** panggil `ShutdownWithTimeout`.

```go
package main

import (
	"context"
	"log"
	"os"
	"os/signal"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/healthcheck"
)

type Pinger interface {
	PingContext(ctx context.Context) error
}

type fakeDB struct{}

func (fakeDB) PingContext(ctx context.Context) error {
	return nil
}

func newApp(db Pinger, ready *atomic.Bool) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
	})

	app.Use(healthcheck.New(healthcheck.Config{
		LivenessEndpoint:  "/healthz",
		ReadinessEndpoint: "/readyz",
		ReadinessProbe: func(c *fiber.Ctx) bool {
			if !ready.Load() {
				return false
			}
			ctx, cancel := context.WithTimeout(
				c.UserContext(), time.Second)
			defer cancel()
			return db.PingContext(ctx) == nil
		},
	}))

	return app
}

func main() {
	var ready atomic.Bool
	ready.Store(true)
	app := newApp(fakeDB{}, &ready)

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		if err := app.Listen(":18923"); err != nil {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	stop()
	ready.Store(false)
	log.Println("not ready, tunggu load balancer")
	time.Sleep(2 * time.Second)

	err := app.ShutdownWithTimeout(10 * time.Second)
	if err != nil {
		log.Printf("shutdown paksa: %v", err)
	}
	log.Println("berhenti")
}
```

`Pinger` adalah interface kecil, jadi `*sql.DB` atau client Redis bisa dipakai langsung, dan di tes cukup diganti fake (lihat [bab Testing](#fiber--testing)). Di contoh ini `fakeDB` selalu sehat. Jeda `time.Sleep(2 * time.Second)` hanya contoh. Di Kubernetes biasanya disesuaikan dengan `periodSeconds` readiness probe.

Hasil percobaan:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `OK` |
| `GET /readyz` | 200 | `OK` |
| `GET /readyz` setelah `SIGTERM` | 503 | `Service Unavailable` |
| `GET /healthz` setelah `SIGTERM` | 200 | `OK` |

Body-nya hanya teks status standar, bukan JSON. Cukup untuk Kubernetes yang hanya melihat status code. Kalau perlu body JSON berisi detail dependency, tulis handler sendiri dengan `app.Get("/readyz", ...)` seperti biasa. Perhatikan juga bahwa liveness tetap `200` selama shutdown: prosesnya memang masih hidup.

## Proxy tepercaya

**Kegunaan:** `c.IP()` dipakai untuk rate limit per IP, log audit, dan blokir IP. Kalau nilainya bisa dipalsukan, semua fitur itu bisa dilewati.

Aplikasi biasanya berada di belakang proxy (Nginx, load balancer, Cloudflare). Alamat koneksi yang dilihat server adalah alamat proxy, sedangkan IP asli client dikirim proxy lewat header seperti `X-Forwarded-For`. Tiga field `fiber.Config` mengatur ini:

| Field | Fungsi |
| --- | --- |
| `ProxyHeader` | nama header yang dibaca `c.IP()`, misalnya `fiber.HeaderXForwardedFor` |
| `EnableTrustedProxyCheck` | kalau `true`, header dibaca hanya bila koneksi datang dari proxy di `TrustedProxies` |
| `TrustedProxies` | daftar IP atau CIDR proxy yang dipercaya |
| `EnableIPValidation` | kalau `true`, nilai header diperiksa sebagai IP, dan hanya IP pertama yang dipakai |

Hasil percobaan dengan binary asli dan curl dari `localhost` (alamat koneksi `127.0.0.1`). Tiap baris adalah satu konfigurasi. Kolom hasil adalah `c.IP()`.

| Konfigurasi | Tanpa header | Dengan `X-Forwarded-For: 9.9.9.9, 8.8.8.8` |
| --- | --- | --- |
| bawaan (tanpa `ProxyHeader`) | `127.0.0.1` | `127.0.0.1` |
| `ProxyHeader: X-Forwarded-For` | `""` (string kosong) | `9.9.9.9, 8.8.8.8` (seluruh isi header) |
| ditambah `EnableTrustedProxyCheck` dan `TrustedProxies: 10.0.0.1` | `127.0.0.1` | `127.0.0.1` |
| `EnableTrustedProxyCheck` dan `TrustedProxies: 127.0.0.1` | `""` | `9.9.9.9, 8.8.8.8` |
| `EnableTrustedProxyCheck` tanpa `TrustedProxies` | `127.0.0.1` | `127.0.0.1` |
| `ProxyHeader` dan `EnableIPValidation: true` | `127.0.0.1` | `9.9.9.9` |

Pelajaran dari tabel:

- Bawaan Fiber aman untuk `c.IP()`: header proxy diabaikan. Tetapi begitu `ProxyHeader` diisi **tanpa** `EnableTrustedProxyCheck`, client mana pun bisa memalsukan IP-nya hanya dengan mengirim header.
- Kalau `ProxyHeader` diisi dan header tidak ada, `c.IP()` mengembalikan string kosong, bukan alamat koneksi. Handler yang memakai IP sebagai kunci harus siap dengan nilai kosong.
- Tanpa `EnableIPValidation`, `c.IP()` mengembalikan **seluruh isi header**, termasuk daftar `9.9.9.9, 8.8.8.8`. Aktifkan validasi supaya hasilnya satu IP yang sah, dan kembali ke alamat koneksi kalau header bukan IP.
- `EnableTrustedProxyCheck` dengan `TrustedProxies` kosong sama dengan tidak mempercayai siapa pun: hasilnya selalu alamat koneksi.
- `c.IPs()` **selalu** membaca `X-Forwarded-For`, apa pun isi config. Pada konfigurasi bawaan, `c.IPs()` mengembalikan `["9.9.9.9","8.8.8.8"]` untuk header palsu tadi. Jangan pakai `c.IPs()` untuk keputusan keamanan.

Konfigurasi yang disarankan di belakang proxy dengan alamat tetap:

```go
app := fiber.New(fiber.Config{
	ProxyHeader:             fiber.HeaderXForwardedFor,
	EnableTrustedProxyCheck: true,
	TrustedProxies:          []string{"10.0.0.0/8", "127.0.0.1"},
	EnableIPValidation:      true,
})
```

Di belakang Cloudflare, `ProxyHeader` diisi `CF-Connecting-IP`. Pastikan server hanya bisa dijangkau lewat proxy itu. Bacaan tentang `c.IP()` ada di [bab Membaca Request](#fiber--request), dan pemakaiannya untuk rate limit ada di [Rate Limit Middleware](#rate-limit--middleware).

## Prefork

**Kegunaan:** memakai semua core CPU untuk server yang sangat sibuk, dengan menjalankan beberapa proses yang berbagi satu port.

```go
app := fiber.New(fiber.Config{Prefork: true})
```

Dengan `Prefork: true`, proses utama membuat banyak proses anak (sebanyak `runtime.GOMAXPROCS`), dan semuanya mendengarkan port yang sama lewat `SO_REUSEPORT`. Kernel membagi koneksi ke proses-proses itu. Di mesin percobaan (12 core) banner menunjukkan `Processes ... 12` dan 12 `Child PIDs`.

Yang sering dilupakan: proses anak adalah **proses terpisah dengan memori sendiri**. Percobaan: handler menaikkan variabel global `counter` lalu mengembalikan `pid` dan nilainya. 12 request berturut-turut:

| Yang diamati | Hasil |
| --- | --- |
| 12 request berturut-turut | dilayani 8 PID berbeda, tiap PID punya `counter` sendiri dan nilai tertingginya hanya 2 |

Tidak ada satu pun PID yang `counter`-nya melewati 2, padahal ada 12 request. Artinya:

- State di memori (cache `map`, counter, session in-memory, rate limiter in-memory) **tidak dibagi** antar proses. Simpan di Redis atau database.
- Jangan pakai Prefork kalau aplikasi berjalan di container dengan batas CPU kecil, atau kalau sudah ada banyak replika di Kubernetes. Replika sudah memberi paralelisme yang sama, dan Go sudah memakai semua core dalam satu proses.
- Hal yang hanya boleh jalan sekali (cron, migrasi) harus dijaga dengan `fiber.IsChild()`: nilainya `false` di proses utama.
- Graceful shutdown dan debugging lebih rumit. Pakai Prefork hanya setelah benchmark menunjukkan manfaatnya.

Default yang tepat untuk hampir semua API: **tanpa Prefork**.

## HTTPS

**Kegunaan:** menjalankan HTTPS langsung dari aplikasi, misalnya di server kecil tanpa Nginx atau untuk jaringan internal. Kalau sudah ada load balancer yang mengurus TLS, lewati bagian ini.

```go
err := app.ListenTLS(":8443", "cert.pem", "key.pem")
```

Untuk percobaan lokal, sertifikat bisa dibuat dengan `openssl`:

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem \
  -days 2 -subj /CN=localhost
```

Hasil percobaan dengan handler yang mengembalikan `c.Protocol()`, `c.Secure()`, dan versi HTTP dari request:

| Perintah | Hasil |
| --- | --- |
| `curl -k https://localhost:18926/` | `{"http_ver":"HTTP/1.1","proto":"https","secure":true}` |
| `curl -k --http2 https://localhost:18926/` | sama: curl melaporkan versi `1.1` |

Fiber (fasthttp) **tidak melayani HTTP/2**. Walaupun client menawarkan HTTP/2, koneksinya turun ke HTTP/1.1. Kalau butuh HTTP/2 untuk client, taruh Nginx atau load balancer di depan, yang berbicara HTTP/2 ke client dan HTTP/1.1 ke Fiber. Sertifikat buatan sendiri butuh `-k` di curl. Di production pakai sertifikat dari CA, misalnya Let's Encrypt. Variasi lain: `ListenTLSWithCertificate` (sertifikat dari memori) dan `ListenMutualTLS` (client juga memakai sertifikat).

## Konfigurasi dari environment

**Kegunaan:** alamat dan timeout berbeda antara lokal, staging, dan production. Jangan ditulis mati di kode.

Cukup satu struct yang dibaca sekali di `main`, lalu dikirim ke bagian yang membutuhkan:

```go
type Config struct {
	Addr            string
	ShutdownTimeout time.Duration
}

func Load() Config {
	return Config{
		Addr:            getenv("ADDR", ":8080"),
		ShutdownTimeout: 10 * time.Second,
	}
}

func getenv(key, def string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return def
}
```

Fiber tidak punya "mode debug/release" seperti framework lain, jadi tidak ada variabel environment khusus yang perlu diatur. Untuk log, atur lewat middleware logger (lihat [bab Middleware](#fiber--middleware)). Cara menyusun config ke dalam folder project ada di [bab Struktur Proyek](#fiber--struktur-proyek).

## Ringkasan

| Hal | Pilihan untuk production |
| --- | --- |
| Timeout | isi `ReadTimeout` dan `IdleTimeout` di `fiber.Config` (bawaan: tanpa batas) |
| Menjalankan server | `app.Listen` di goroutine |
| Mematikan server | `signal.NotifyContext` + `app.ShutdownWithTimeout` |
| Setelah shutdown | `Listen` kembali `nil`, `OnShutdown` jalan di akhir |
| Health check | middleware `healthcheck`: liveness dan readiness terpisah |
| Deploy tanpa error | readiness jadi `503` dulu, tunggu, baru shutdown |
| IP client | `ProxyHeader` + `EnableTrustedProxyCheck` + `TrustedProxies`, dan `EnableIPValidation` |
| Prefork | jangan, kecuali sudah diukur manfaatnya dan tanpa state memori bersama |
| HTTPS | `ListenTLS` (hanya HTTP/1.1), atau serahkan ke load balancer |
| Rate limit per IP | [Rate Limit Middleware](#rate-limit--middleware), setelah `c.IP()` aman |

**Gampangnya:** isi `ReadTimeout` dan `IdleTimeout`, matikan dengan `signal.NotifyContext` dan `app.ShutdownWithTimeout`, sediakan `/healthz` dan `/readyz`, dan jangan mengisi `ProxyHeader` tanpa `EnableTrustedProxyCheck`.
