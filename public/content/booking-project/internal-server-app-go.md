```go
package server

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"sync"
	"time"

	"github.com/gin-gonic/gin"

	"booking/internal/config"
	"booking/internal/worker"
)

// NewHTTPServer: http.Server dengan batas waktu, supaya client yang lambat
// atau nakal tidak bisa menahan koneksi selamanya.
func NewHTTPServer(cfg config.ServerConfig, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 5 * time.Second,  // batas membaca header request
		ReadTimeout:       10 * time.Second, // batas membaca seluruh request
		WriteTimeout:      15 * time.Second, // batas menulis response
		IdleTimeout:       60 * time.Second, // koneksi keep-alive yang menganggur
	}
}

// App: semua yang berjalan terus selama aplikasi hidup: server HTTP dan worker
type App struct {
	HTTP    *http.Server
	Expirer *worker.Expirer
}

func NewApp(srv *http.Server, expirer *worker.Expirer) *App {
	return &App{HTTP: srv, Expirer: expirer}
}

// Run menjalankan server dan worker sampai ctx batal (Ctrl+C / SIGTERM), lalu berhenti dengan rapi:
// berhenti menerima request baru, tunggu request yang sedang berjalan, tunggu worker selesai.
func (a *App) Run(ctx context.Context) error {
	ctx, stop := context.WithCancel(ctx) // supaya worker juga bisa dihentikan saat server gagal jalan
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { a.Expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	errc := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", a.HTTP.Addr)
		if err := a.HTTP.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			errc <- err // contoh: port sudah dipakai
		}
	}()

	var err error
	select {
	case <-ctx.Done(): // sinyal berhenti
	case err = <-errc: // server gagal jalan
	}
	slog.Info("shutting down")
	stop() // worker ikut berhenti, apa pun penyebabnya
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if serr := a.HTTP.Shutdown(shutdownCtx); serr != nil {
		slog.Error("shutdown", "error", serr)
	}
	wg.Wait() // tunggu worker
	return err
}
```

**Kegunaan:** menjalankan dan menghentikan dengan rapi semua yang hidup terus selama aplikasi berjalan: server HTTP dan worker `Expirer` yang melepas kursi tidak dibayar. `main.go` cukup memanggil `app.Run(ctx)`.

`NewHTTPServer` membuat `http.Server` dengan batas waktu. Tanpa batas ini, client yang lambat atau nakal (misalnya mengirim header sangat pelan) bisa menahan koneksi selamanya, sampai server kehabisan koneksi:

| Batas | Nilai | Untuk |
|---|---|---|
| `ReadHeaderTimeout` | 5 detik | membaca header request |
| `ReadTimeout` | 10 detik | membaca seluruh request |
| `WriteTimeout` | 15 detik | menulis response |
| `IdleTimeout` | 60 detik | koneksi keep-alive yang menganggur |

`App` hanya menampung `HTTP` dan `Expirer`. Injector Wire mengembalikan satu nilai, jadi keduanya dibungkus satu struct. Alur `Run`:

1. `context.WithCancel` membuat `ctx` turunan dari `ctx` milik `main.go`, dengan fungsi `stop` untuk membatalkannya sendiri; worker dijalankan di goroutine lewat `wg.Go` dengan `ctx` itu;
2. `ListenAndServe` dijalankan di goroutine lain. `http.ErrServerClosed` bukan error (itu tanda `Shutdown` dipanggil); error lain, misalnya port sudah dipakai, dikirim ke `errc`;
3. `select` menunggu yang lebih dulu terjadi: `ctx` batal (Ctrl+C atau SIGTERM), atau server gagal jalan;
4. `stop()` membatalkan `ctx`, apa pun penyebab berhentinya. Ini penting saat server gagal jalan: tanpa `stop()`, `ctx` tidak pernah batal, worker tidak pernah berhenti, dan `wg.Wait()` menunggu selamanya;
5. `Shutdown` berhenti menerima koneksi baru dan menunggu request yang sedang berjalan, paling lama 10 detik;
6. `wg.Wait()` menunggu worker keluar. Worker berhenti sendiri saat `ctx` batal (lihat `Run` di [worker/expirer.go](#booking-project--internal-worker-expirer-go)), dan `App.Run` baru kembali setelah worker benar-benar keluar.

- `Shutdown` memakai context baru dari `context.Background()`, bukan `ctx`. `ctx` sudah batal, jadi kalau dipakai, `Shutdown` langsung menyerah tanpa menunggu request yang belum selesai.
- `errc` punya buffer 1, jadi goroutine server tidak macet saat mengirim error walaupun tidak ada yang sedang menunggu.
- `Run` mengembalikan error server (atau `nil` kalau berhenti karena sinyal), dan `main.go` keluar dengan exit code 1 kalau ada error.

```anim
{
  "title": "App.Run: jalan, lalu berhenti dengan rapi",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "main.go"},
    {"id": "app", "label": "App"},
    {"id": "http", "label": "server"},
    {"id": "worker", "label": "worker"}
  ],
  "edges": [
    {"from": "main", "to": "app", "id": "run", "label": "`app.Run(ctx)`"},
    {"from": "app", "to": "worker", "id": "go", "label": "`wg.Go`"},
    {"from": "app", "to": "http", "id": "listen", "label": "`ListenAndServe`"},
    {"from": "main", "to": "app", "id": "sig", "label": "Ctrl+C: ctx batal"},
    {"from": "app", "to": "http", "id": "shut", "label": "`Shutdown`, 10 dtk"},
    {"from": "http", "to": "app", "id": "done", "label": "request selesai", "dashed": true},
    {"from": "worker", "to": "app", "id": "exit", "label": "keluar", "dashed": true},
    {"from": "app", "to": "main", "id": "ret", "label": "`return nil`", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main", "app"], "edges": ["run"], "token": {"edge": "run", "label": "ctx"}, "text": "`main.go` membuat `ctx` yang batal saat Ctrl+C atau SIGTERM, lalu memanggil `app.Run(ctx)`."},
    {"nodes": ["app", "worker"], "edges": ["go"], "token": {"edge": "go", "label": "ctx"}, "text": "Worker `Expirer` dijalankan di goroutine dengan `ctx` yang sama, dan dicatat di `WaitGroup`."},
    {"nodes": ["app", "http"], "edges": ["listen"], "token": {"edge": "listen", "label": ":8080"}, "text": "Server HTTP mulai melayani request di goroutine lain, sementara `Run` menunggu di `select`."},
    {"nodes": ["main", "app"], "edges": ["sig"], "token": {"edge": "sig", "label": "SIGINT"}, "text": "Ctrl+C membatalkan `ctx`. `select` selesai menunggu, dan log menulis `shutting down`."},
    {"nodes": ["app", "http"], "edges": ["shut"], "token": {"edge": "shut", "label": "stop"}, "text": "`Shutdown` menutup pintu untuk koneksi baru, tapi request yang sedang berjalan boleh selesai, paling lama 10 detik."},
    {"nodes": ["http", "app"], "edges": ["done"], "token": {"edge": "done", "label": "ok"}, "text": "Setelah request terakhir dijawab, `Shutdown` kembali."},
    {"nodes": ["worker", "app"], "edges": ["exit"], "token": {"edge": "exit", "label": "ok"}, "text": "Worker melihat `ctx` batal, menulis `expirer stopped`, lalu keluar. `wg.Wait()` selesai."},
    {"nodes": ["app", "main"], "edges": ["ret"], "token": {"edge": "ret", "label": "nil"}, "text": "`Run` kembali tanpa error, `main.go` menulis `stopped`, lalu `cleanup` menutup Redis dan database."}
  ]
}
```

Hasil asli di slide (langkah 25): server melayani satu request, lalu dihentikan dengan Ctrl+C. Urutannya sama seperti diagram: berhenti menerima request, worker berhenti, baru program selesai:

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
time=2026-12-29T15:53:14.157+07:00 level=INFO msg=request request_id=OIOTYTS3AJLEZRTDAMZBKOVSHG method=GET path=/events/1 status=200 latency=2.458289ms
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="expirer stopped"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg=stopped
```

Lihat [Server, Graceful Shutdown & Konfigurasi](#gin--server).

Hasil asli saat port `:18080` sudah dipakai program lain: `level=INFO msg="shutting down"`, `level=INFO msg="expirer stopped"`, lalu `level=ERROR msg=server error="listen tcp :18080: bind: address already in use"` dan program keluar dengan `exit=1`.

**Di slide:** dibuat di langkah 25: graceful shutdown server dan worker yang sejak langkah 13 ada di `main.go` dipindah ke `App.Run`, dan `http.Server` mendapat batas waktu ([API Booking Tiket: Dari Nol](#booking--slides)).
