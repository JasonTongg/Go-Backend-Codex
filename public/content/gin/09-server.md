Sampai bab sebelumnya kita menjalankan server dengan `r.Run(":8080")`. Untuk belajar itu cukup. Untuk production ada tiga hal yang kurang: **timeout** (supaya client yang lambat tidak menahan koneksi selamanya), **graceful shutdown** (supaya request yang sedang jalan tidak terputus saat deploy), dan **health check** (supaya load balancer tahu kapan server siap).

Semua versi di bab ini dijalankan dengan Gin v1.12.0 dan Go 1.25 atau lebih baru.

## r.Run vs http.Server

**Kegunaan:** menentukan timeout koneksi, mematikan server dengan rapi, dan memberi `*http.Server` ke library lain. Semua itu tidak bisa dilakukan lewat `r.Run`.

`r.Run(addr)` hanya jalan pintas. Dari source Gin v1.12.0, isinya kira-kira begini:

```go
server := &http.Server{
	Addr:    address,
	Handler: engine.Handler(),
}
err = server.ListenAndServe()
```

Tidak ada timeout sama sekali, dan kita tidak punya variabel `server` untuk dipanggil `Shutdown`. Karena itu di production kita membuat `http.Server` sendiri dan mengisi `Handler` dengan router Gin (`*gin.Engine` memenuhi `http.Handler`):

```go
srv := &http.Server{
	Addr:              ":8080",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
	ReadTimeout:       10 * time.Second,
	WriteTimeout:      15 * time.Second,
	IdleTimeout:       60 * time.Second,
}
```

| Field | Artinya |
| --- | --- |
| `ReadHeaderTimeout` | batas waktu membaca header request. Ini yang paling penting: melawan client yang mengirim header sangat pelan (serangan Slowloris) |
| `ReadTimeout` | batas waktu membaca **seluruh** request, termasuk body |
| `WriteTimeout` | batas waktu dari request selesai dibaca sampai response selesai ditulis |
| `IdleTimeout` | berapa lama koneksi keep-alive boleh menganggur menunggu request berikutnya |

Angka di atas hanya contoh. Sesuaikan dengan API kita. Dua catatan:

- `WriteTimeout` memotong response yang lebih lama dari batasnya. Kalau ada endpoint upload besar, download besar, atau stream SSE (lihat [bab Response](#gin--response)), batas ini harus lebih longgar atau endpoint itu perlu server sendiri.
- Timeout di `http.Server` mengatur **koneksi**. Batas waktu untuk **logika handler** (query database yang lambat, memanggil API lain) diatur lewat context, lihat [bab Context, Goroutine & Timeout](#gin--context).

## Graceful shutdown

**Kegunaan:** deploy versi baru, restart container, atau Kubernetes mengirim `SIGTERM`. Tanpa graceful shutdown, proses mati seketika dan request yang sedang jalan (misalnya pembayaran yang baru setengah diproses) terputus.

Langkahnya:

1. Buat context yang batal saat proses menerima `SIGINT` (Ctrl+C) atau `SIGTERM`, dengan `signal.NotifyContext`.
2. Jalankan `srv.ListenAndServe()` di goroutine.
3. Tunggu sampai context batal (`<-ctx.Done()`).
4. Panggil `srv.Shutdown(ctx)` dengan batas waktu. `Shutdown` menutup listener (tidak menerima koneksi baru), lalu menunggu request yang sedang jalan selesai.

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
)

func main() {
	if os.Getenv("GIN_MODE") == "" {
		gin.SetMode(gin.ReleaseMode)
	}
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())
	if err := r.SetTrustedProxies(nil); err != nil {
		log.Fatal(err)
	}

	r.GET("/slow", func(c *gin.Context) {
		time.Sleep(3 * time.Second)
		c.String(http.StatusOK, "selesai")
	})

	srv := &http.Server{
		Addr:              ":18901",
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
		IdleTimeout:       60 * time.Second,
	}

	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM,
	)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("server: %v", err)
		}
	}()
	log.Println("server jalan di :18901")

	<-ctx.Done()
	stop()
	log.Println("shutdown dimulai")

	sctx, cancel := context.WithTimeout(
		context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(sctx); err != nil {
		log.Printf("shutdown paksa: %v", err)
	}
	log.Println("server berhenti")
}
```

Hal yang perlu diperhatikan:

- `ListenAndServe` selalu mengembalikan `http.ErrServerClosed` setelah `Shutdown` dipanggil. Itu bukan error, jadi harus disaring dengan `errors.Is`.
- `stop()` dipanggil setelah sinyal pertama. Sesudah itu, Ctrl+C kedua mematikan proses langsung (perilaku bawaan Go), berguna kalau shutdown macet.
- Context untuk `Shutdown` dibuat dari `context.Background()`, **bukan** dari `ctx` yang sudah batal. Kalau tidak, `Shutdown` langsung menyerah.
- Kalau batas waktu habis, `Shutdown` mengembalikan error `context deadline exceeded` dan request yang masih jalan tidak ditunggu lagi.

Hasil percobaan: program dijalankan, lalu `GET /slow` dikirim (butuh 3 detik). Satu detik kemudian proses diberi `SIGTERM`.

| Kejadian | Hasil |
| --- | --- |
| `GET /slow` yang sedang jalan saat `SIGTERM` | tetap selesai: status `200`, body `selesai` |
| Log | `shutdown dimulai`, lalu `server berhenti` setelah request tadi selesai |
| Request baru setelah `SIGTERM` | tidak dilayani lagi |
| Proses | berhenti sendiri setelah request terakhir selesai |

```anim
{
  "title": "Graceful shutdown: SIGTERM datang saat GET /slow masih berjalan",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "srv", "label": "server", "sub": "`srv`"},
    {"id": "main", "label": "main"},
    {"id": "os", "label": "OS"}
  ],
  "edges": [
    {"id": "notify", "from": "main", "to": "main", "label": "`signal.NotifyContext`"},
    {"from": "main", "to": "srv", "label": "`go srv.ListenAndServe()`"},
    {"from": "client", "to": "srv", "label": "GET /slow (3 detik)"},
    {"id": "wait", "from": "main", "to": "main", "label": "`<-ctx.Done()`"},
    {"from": "os", "to": "main", "label": "`SIGTERM`"},
    {"id": "shutdown", "from": "main", "to": "srv", "label": "`srv.Shutdown(sctx)`"},
    {"id": "new", "from": "client", "to": "srv", "label": "request baru", "dashed": true},
    {"from": "srv", "to": "client", "label": "200 selesai"},
    {"from": "srv", "to": "main", "label": "Shutdown selesai", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "edges": ["notify"], "text": "1. `main` membuat context yang batal saat proses menerima `SIGINT` atau `SIGTERM`, dengan `signal.NotifyContext`."},
    {"nodes": ["srv"], "edges": ["main>srv"], "token": {"edge": "main>srv", "label": "go"}, "text": "2. `srv.ListenAndServe()` dijalankan di goroutine."},
    {"nodes": ["client", "srv"], "edges": ["client>srv"], "token": {"edge": "client>srv", "label": "request"}, "text": "Client mengirim `GET /slow`, yang butuh 3 detik."},
    {"nodes": ["main"], "edges": ["wait"], "text": "3. `main` menunggu sampai context batal (`<-ctx.Done()`)."},
    {"nodes": ["os", "main"], "edges": ["os>main"], "token": {"edge": "os>main", "label": "SIGTERM"}, "text": "Satu detik kemudian proses menerima `SIGTERM`; context batal dan log mencetak `shutdown dimulai`."},
    {"nodes": ["srv"], "edges": ["shutdown"], "token": {"edge": "shutdown", "label": "Shutdown"}, "text": "4. `srv.Shutdown(sctx)` dipanggil dengan batas waktu dari `context.Background()`; listener ditutup, jadi tidak ada koneksi baru."},
    {"nodes": ["client"], "edges": ["new"], "text": "Request baru setelah `SIGTERM` tidak dilayani lagi."},
    {"nodes": ["srv", "client"], "edges": ["srv>client"], "token": {"edge": "srv>client", "label": "200"}, "text": "`Shutdown` menunggu request yang sedang jalan: `GET /slow` tetap selesai dengan status `200`, body `selesai`."},
    {"nodes": ["main"], "edges": ["srv>main"], "token": {"edge": "srv>main", "label": "selesai"}, "text": "Sesudah request terakhir selesai, `Shutdown` kembali, log mencetak `server berhenti`, dan proses berhenti sendiri."}
  ]
}
```

## Health dan readiness

**Kegunaan:** Kubernetes, Docker, dan load balancer perlu bertanya ke aplikasi "kamu hidup?" dan "kamu siap menerima traffic?". Dua pertanyaan itu berbeda, jadi biasanya ada dua endpoint.

| Endpoint | Pertanyaan | Isinya | Kalau gagal |
| --- | --- | --- | --- |
| `/healthz` (liveness) | proses masih hidup? | tidak mengecek apa-apa, cukup balas `200` | proses di-restart |
| `/readyz` (readiness) | siap melayani traffic? | cek dependency (database, cache), dan sedang shutdown atau tidak | traffic dialihkan ke instance lain, proses tidak di-restart |

Jangan taruh pengecekan database di liveness. Kalau database mati, semua instance akan di-restart terus padahal restart tidak memperbaiki apa-apa.

Trik penting untuk deploy tanpa error: saat menerima `SIGTERM`, ubah dulu readiness jadi `503`, tunggu sebentar supaya load balancer berhenti mengirim traffic, **baru** panggil `Shutdown`.

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os"
	"os/signal"
	"sync/atomic"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"
)

type Pinger interface {
	PingContext(ctx context.Context) error
}

type fakeDB struct{}

func (fakeDB) PingContext(ctx context.Context) error {
	return nil
}

func registerHealth(r *gin.Engine, db Pinger, ready *atomic.Bool) {
	r.GET("/healthz", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{"status": "ok"})
	})
	r.GET("/readyz", func(c *gin.Context) {
		if !ready.Load() {
			c.JSON(http.StatusServiceUnavailable,
				gin.H{"status": "shutting down"})
			return
		}
		ctx, cancel := context.WithTimeout(
			c.Request.Context(), time.Second)
		defer cancel()
		if err := db.PingContext(ctx); err != nil {
			c.JSON(http.StatusServiceUnavailable,
				gin.H{"status": "db down"})
			return
		}
		c.JSON(http.StatusOK, gin.H{"status": "ready"})
	})
}

func main() {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.Use(gin.Recovery())
	r.TrustedPlatform = gin.PlatformCloudflare
	if err := r.SetTrustedProxies(nil); err != nil {
		log.Fatal(err)
	}

	var ready atomic.Bool
	ready.Store(true)
	registerHealth(r, fakeDB{}, &ready)
	r.GET("/ip", func(c *gin.Context) {
		c.String(http.StatusOK, c.ClientIP())
	})

	srv := &http.Server{
		Addr:              ":18902",
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,
	}
	ctx, stop := signal.NotifyContext(
		context.Background(),
		os.Interrupt, syscall.SIGTERM)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	stop()
	ready.Store(false)
	log.Println("not ready, tunggu load balancer")
	time.Sleep(2 * time.Second)

	sctx, cancel := context.WithTimeout(
		context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(sctx); err != nil {
		log.Printf("shutdown paksa: %v", err)
	}
	log.Println("berhenti")
}
```

`Pinger` adalah interface kecil, jadi `*sql.DB` atau client Redis bisa dipakai langsung, dan di tes cukup diganti fake (lihat [bab Testing](#gin--testing)). Di contoh ini `fakeDB` selalu sehat. Jeda `time.Sleep(2 * time.Second)` di atas hanya contoh. Di Kubernetes biasanya disesuaikan dengan `periodSeconds` readiness probe.

Hasil percobaan:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `GET /readyz` | 200 | `{"status":"ready"}` |
| `GET /readyz` setelah `SIGTERM` | 503 | `{"status":"shutting down"}` |

## Proxy tepercaya dan TrustedPlatform

**Kegunaan:** `c.ClientIP()` dipakai untuk rate limit per IP, log audit, dan blokir IP. Kalau nilainya bisa dipalsukan, semua fitur itu bisa dilewati.

Aplikasi biasanya berada di belakang proxy (Nginx, load balancer, Cloudflare). Alamat koneksi yang dilihat Go adalah alamat proxy, sedangkan IP asli client dikirim proxy lewat header seperti `X-Forwarded-For`. Gin membaca header itu hanya kalau koneksinya datang dari proxy yang **dipercaya**.

**Bawaan Gin: semua proxy dipercaya.** Akibatnya, client mana pun bisa mengirim `X-Forwarded-For: 9.9.9.9` dan `c.ClientIP()` akan mengembalikan `9.9.9.9`. Karena itu `r.Run` di mode debug mencetak peringatan `You trusted all proxies, this is NOT safe`. Ada dua cara memperbaikinya.

**Cara 1: sebutkan proxy yang dipercaya.** Berlaku kalau kita punya proxy dengan alamat tetap.

```go
// tanpa proxy: abaikan semua header forwarded
r.SetTrustedProxies(nil)

// di belakang Nginx di jaringan internal
r.SetTrustedProxies([]string{"10.0.0.0/8", "127.0.0.1"})
```

`SetTrustedProxies` mengembalikan `error` (misalnya CIDR salah tulis), jadi hasilnya harus dicek. Panggil sebelum server menerima request.

**Cara 2: `TrustedPlatform`.** Berlaku kalau memakai platform yang selalu mengirim header IP-nya sendiri.

| Konstanta | Header yang dipercaya |
| --- | --- |
| `gin.PlatformCloudflare` | `CF-Connecting-IP` |
| `gin.PlatformGoogleAppEngine` | `X-Appengine-Remote-Addr` |
| `gin.PlatformFlyIO` | `Fly-Client-IP` |

Atau isi dengan nama header sendiri, misalnya `r.TrustedPlatform = "X-Client-IP"`. Perlu diingat: header itu dipercaya **tanpa memeriksa** asal koneksinya, jadi pastikan server hanya bisa dijangkau lewat platform tersebut.

Hasil percobaan dengan program di bagian sebelumnya (`SetTrustedProxies(nil)` dan `TrustedPlatform = gin.PlatformCloudflare`), koneksi dari `localhost`:

| Request ke `/ip` | Body |
| --- | --- |
| tanpa header | `::1` |
| `CF-Connecting-IP: 1.2.3.4` | `1.2.3.4` |
| `X-Forwarded-For: 9.9.9.9` | `::1` |

`X-Forwarded-For` dipalsukan diabaikan, sedangkan header platform dipakai. Bacaan lebih lengkap tentang `ClientIP` ada di [bab Membaca Request](#gin--request).

## Mode release di production

**Kegunaan:** menghilangkan log debug (daftar route, peringatan) yang tidak perlu ada di log production. Detail mode ada di [bab Pengantar](#gin--pengantar).

Ada dua cara memilih mode:

```bash
GIN_MODE=release ./api
```

```go
gin.SetMode(gin.ReleaseMode)
```

`SetMode` harus dipanggil **sebelum** `gin.New()` atau `gin.Default()`, karena beberapa log langsung dicetak saat router dibuat. Pola yang praktis: kode memakai `release` sebagai bawaan, tetapi `GIN_MODE=debug` di mesin lokal tetap berlaku. Itu yang dilakukan program graceful shutdown di atas:

```go
if os.Getenv("GIN_MODE") == "" {
	gin.SetMode(gin.ReleaseMode)
}
```

## HTTPS

**Kegunaan:** menjalankan HTTPS langsung dari aplikasi, misalnya di server kecil tanpa Nginx atau untuk jaringan internal. Kalau sudah ada load balancer yang mengurus TLS, lewati bagian ini.

```go
// jalan pintas Gin
err := r.RunTLS(":8443", "cert.pem", "key.pem")

// dengan http.Server sendiri (disarankan, bisa pakai timeout)
srv := &http.Server{
	Addr:              ":8443",
	Handler:           r,
	ReadHeaderTimeout: 5 * time.Second,
}
err := srv.ListenAndServeTLS("cert.pem", "key.pem")
```

Untuk percobaan lokal, sertifikat bisa dibuat dengan `openssl`:

```bash
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem \
  -days 2 -subj /CN=localhost
```

Hasil percobaan dengan `r.RunTLS` dan handler yang mencetak `c.Request.Proto`:

| Perintah | Body |
| --- | --- |
| `curl -k --http1.1 https://localhost:18903/` | `HTTP/1.1` |
| `curl -k https://localhost:18903/` | `HTTP/2.0` |

Jadi lewat TLS, Go otomatis melayani HTTP/2 kalau client mendukungnya. Sertifikat buatan sendiri butuh `-k` di curl. Di production pakai sertifikat dari CA, misalnya Let's Encrypt.

## H2C (HTTP/2 tanpa TLS)

**Kegunaan:** HTTP/2 tanpa TLS dipakai di balik proxy yang berbicara HTTP/2 ke aplikasi, misalnya gRPC gateway atau service mesh. Kebanyakan API tidak membutuhkannya.

Gin punya field `UseH2C`, tetapi field itu **hanya dibaca oleh `r.Handler()`**. Kalau `Handler` diisi `r` langsung, H2C tidak aktif:

```go
r.UseH2C = true
srv := &http.Server{
	Addr:    ":8080",
	Handler: r.Handler(),
}
```

Hasil percobaan dengan `curl --http2-prior-knowledge`:

| `Handler` di `http.Server` | Hasil |
| --- | --- |
| `r` | gagal (curl exit 56) |
| `r.Handler()` (dengan `UseH2C = true`) | berhasil, `c.Request.Proto` bernilai `HTTP/2.0` |

## Konfigurasi dari environment

**Kegunaan:** alamat, mode, dan timeout berbeda antara lokal, staging, dan production. Jangan ditulis mati di kode.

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

Cara menyusunnya ke dalam folder project ada di [bab Struktur Proyek](#gin--struktur-proyek).

## Ringkasan

| Hal | Pilihan untuk production |
| --- | --- |
| Menjalankan server | `http.Server{Handler: r}` dengan `ReadHeaderTimeout` minimal |
| Mematikan server | `signal.NotifyContext` + `srv.Shutdown` dengan batas waktu |
| Health check | `/healthz` (liveness) dan `/readyz` (readiness) terpisah |
| Deploy tanpa error | readiness jadi `503` dulu, tunggu, baru `Shutdown` |
| IP client | `SetTrustedProxies` atau `TrustedPlatform`, jangan biarkan bawaan |
| Mode | `GIN_MODE=release` |
| HTTPS | `ListenAndServeTLS`, atau serahkan ke load balancer |
| Rate limit per IP | [Rate Limit Middleware](#rate-limit--middleware), setelah `ClientIP` aman |

**Gampangnya:** buat `http.Server` sendiri dengan `ReadHeaderTimeout`, matikan dengan `signal.NotifyContext` dan `srv.Shutdown`, sediakan `/healthz` dan `/readyz`, dan jangan pernah membiarkan `ClientIP` mempercayai semua proxy.
