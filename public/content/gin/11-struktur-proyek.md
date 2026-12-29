Bab ini membahas cara menyusun folder dan kode supaya API tetap rapi saat sudah punya puluhan endpoint. Tidak ada satu struktur yang wajib. Yang dibahas di sini adalah susunan yang sederhana dan sering dipakai: **handler, service, repository**.

Contohnya API task kecil yang dijalankan dan dites dengan Gin v1.12.0. Module-nya bernama `belajar-gin-app`.

## Tiga lapisan

**Kegunaan:** supaya kode HTTP, aturan bisnis, dan akses database tidak bercampur di satu fungsi handler. Akibatnya aturan bisnis bisa dites tanpa HTTP, dan database bisa diganti tanpa menyentuh handler.

| Lapisan | Tugas | Tidak boleh |
| --- | --- | --- |
| **handler** | baca request (param, JSON), validasi input, panggil service, tulis response | berisi aturan bisnis, memanggil database langsung |
| **service** | aturan bisnis (misalnya "judul tidak boleh kembar"), menggabungkan beberapa repository | mengenal `*gin.Context`, status HTTP, atau JSON |
| **repository** | baca dan tulis data (SQL, Redis, memori) | berisi aturan bisnis |

Arah panggilannya satu arah: handler → service → repository. Lapisan bawah tidak pernah mengimpor lapisan atas.

Ada satu package tambahan, **domain**, berisi tipe data dan error bisnis (`Task`, `ErrNotFound`). Semua lapisan boleh mengimpornya.

## Susunan folder

**Kegunaan:** memberi tempat yang jelas untuk setiap jenis kode, sehingga orang baru tahu ke mana harus melihat.

```text
belajar-gin-app/
  go.mod
  cmd/
    api/
      main.go          ← merakit semua, menjalankan server
  internal/
    config/
      config.go        ← membaca environment
    domain/
      task.go          ← tipe data dan error bisnis
    repository/
      memory.go        ← penyimpanan (di sini: memori)
    service/
      task.go          ← aturan bisnis
    handler/
      router.go        ← NewRouter: semua route
      task.go          ← handler endpoint task
      errors.go        ← error bisnis jadi status HTTP
      task_test.go
```

Penjelasan:

- `cmd/api/main.go`: satu folder per program. Kalau nanti ada worker, buat `cmd/worker/`.
- `internal/`: aturan Go. Package di dalamnya tidak bisa diimpor dari module lain, jadi kode kita aman dari pemakaian tak sengaja.
- Mulai kecil. Untuk API dengan 3 endpoint, satu package `handler` dengan satu file per resource sudah cukup. Pecah lagi hanya kalau memang terasa sempit.

## Domain: tipe dan error bisnis

**Kegunaan:** error bisnis seperti "tidak ditemukan" didefinisikan sekali, lalu dipakai oleh repository, service, dan handler tanpa ada yang tahu soal HTTP.

`internal/domain/task.go`:

```go
package domain

import "errors"

type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
	Done  bool   `json:"done"`
}

// error bisnis: tidak tahu apa-apa soal HTTP
var (
	ErrNotFound = errors.New("task tidak ditemukan")
	ErrConflict = errors.New("judul task sudah ada")
)
```

Perhatikan: `ErrNotFound` tidak bilang "404". Memutuskan status HTTP adalah tugas handler.

## Repository

**Kegunaan:** satu-satunya tempat yang tahu cara menyimpan data. Mengganti memori dengan PostgreSQL berarti menulis repository baru, tanpa mengubah service atau handler.

`internal/repository/memory.go`:

```go
package repository

import (
	"context"
	"sync"

	"belajar-gin-app/internal/domain"
)

type MemoryTaskRepo struct {
	mu    sync.Mutex
	next  int
	tasks map[int]domain.Task
}

func NewMemoryTaskRepo() *MemoryTaskRepo {
	return &MemoryTaskRepo{next: 1, tasks: map[int]domain.Task{}}
}

func (r *MemoryTaskRepo) FindByID(
	ctx context.Context, id int,
) (domain.Task, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	t, ok := r.tasks[id]
	if !ok {
		return domain.Task{}, domain.ErrNotFound
	}
	return t, nil
}

func (r *MemoryTaskRepo) ExistsByTitle(
	ctx context.Context, title string,
) (bool, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, t := range r.tasks {
		if t.Title == title {
			return true, nil
		}
	}
	return false, nil
}

func (r *MemoryTaskRepo) Insert(
	ctx context.Context, t domain.Task,
) (domain.Task, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	t.ID = r.next
	r.next++
	r.tasks[t.ID] = t
	return t, nil
}
```

Setiap method menerima `context.Context` sebagai parameter pertama, supaya query database nanti ikut batal saat client pergi (lihat [bab Context, Goroutine & Timeout](#gin--context)). Repository di memori ini mengabaikannya, tetapi tanda tangannya sudah siap.

## Service dan interface di sisi pemakai

**Kegunaan:** menaruh aturan bisnis di satu tempat yang bisa dites tanpa HTTP dan tanpa database.

`internal/service/task.go`:

```go
package service

import (
	"context"

	"belajar-gin-app/internal/domain"
)

// interface ditulis di sisi yang memakai (service)
type TaskRepository interface {
	FindByID(ctx context.Context, id int) (domain.Task, error)
	ExistsByTitle(ctx context.Context, title string) (bool, error)
	Insert(ctx context.Context, t domain.Task) (domain.Task, error)
}

type TaskService struct {
	repo TaskRepository
}

func NewTaskService(repo TaskRepository) *TaskService {
	return &TaskService{repo: repo}
}

func (s *TaskService) Get(
	ctx context.Context, id int,
) (domain.Task, error) {
	return s.repo.FindByID(ctx, id)
}

func (s *TaskService) Create(
	ctx context.Context, title string,
) (domain.Task, error) {
	exists, err := s.repo.ExistsByTitle(ctx, title)
	if err != nil {
		return domain.Task{}, err
	}
	if exists {
		return domain.Task{}, domain.ErrConflict
	}
	return s.repo.Insert(ctx, domain.Task{Title: title})
}
```

Perhatikan di mana `TaskRepository` ditulis: **di package service**, yaitu di sisi yang memakainya, bukan di package repository. Ini kebiasaan Go: *"accept interfaces, return structs"*.

- Interface hanya berisi method yang benar-benar dipakai service, jadi kecil dan mudah dibuat fake.
- `repository.MemoryTaskRepo` tidak perlu tahu interface itu ada. Ia memenuhinya otomatis karena method-nya cocok.
- `NewTaskService` menerima interface, tetapi mengembalikan `*TaskService` (struct konkret).

Aturan "judul tidak boleh kembar" ada di service, bukan di handler. Kalau suatu hari ada pintu masuk lain (misalnya consumer Kafka), aturan itu ikut berlaku.

## Handler dengan dependency

**Kegunaan:** handler membutuhkan service. Daripada memakai variabel global, kita simpan service di struct dan jadikan handler sebagai method.

`internal/handler/task.go`:

```go
package handler

import (
	"context"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

// interface ditulis di sisi yang memakai (handler)
type TaskService interface {
	Get(ctx context.Context, id int) (domain.Task, error)
	Create(ctx context.Context, title string) (domain.Task, error)
}

type TaskHandler struct {
	svc TaskService
}

func NewTaskHandler(svc TaskService) *TaskHandler {
	return &TaskHandler{svc: svc}
}

type createTaskRequest struct {
	Title string `json:"title" binding:"required,min=3,max=100"`
}

func (h *TaskHandler) Get(c *gin.Context) {
	id, err := strconv.Atoi(c.Param("id"))
	if err != nil {
		c.JSON(http.StatusBadRequest,
			gin.H{"error": "id harus angka"})
		return
	}
	task, err := h.svc.Get(c.Request.Context(), id)
	if err != nil {
		respondError(c, err)
		return
	}
	c.JSON(http.StatusOK, task)
}

func (h *TaskHandler) Create(c *gin.Context) {
	var req createTaskRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest,
			gin.H{"error": "data tidak valid"})
		return
	}
	task, err := h.svc.Create(c.Request.Context(), req.Title)
	if err != nil {
		respondError(c, err)
		return
	}
	c.JSON(http.StatusCreated, task)
}
```

Pola yang dipakai:

- `TaskHandler` menyimpan dependency-nya (`svc`). Method seperti `h.Get` cocok dengan `gin.HandlerFunc`, jadi bisa langsung dipasang ke route: `v1.GET("/tasks/:id", h.Task.Get)`.
- Interface `TaskService` ditulis di package handler, lagi-lagi di sisi pemakai. Di tes handler, kita cukup membuat fake service.
- Handler memakai `c.Request.Context()` saat memanggil service, bukan `c` itu sendiri.
- Input yang salah (id bukan angka, JSON tidak valid) dijawab `400` langsung di handler. Detail validasi ada di [Golang Gin Validation](#gin-validation--pengantar).

## Di mana error dipetakan ke status HTTP

**Kegunaan:** satu tempat yang menentukan "error ini jadi status berapa", supaya semua endpoint konsisten dan error internal tidak bocor ke client.

`internal/handler/errors.go`:

```go
package handler

import (
	"errors"
	"log"
	"net/http"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

// satu-satunya tempat error bisnis diubah jadi status HTTP
func respondError(c *gin.Context, err error) {
	switch {
	case errors.Is(err, domain.ErrNotFound):
		c.JSON(http.StatusNotFound, gin.H{"error": err.Error()})
	case errors.Is(err, domain.ErrConflict):
		c.JSON(http.StatusConflict, gin.H{"error": err.Error()})
	default:
		log.Printf("error tak terduga: %v", err)
		c.JSON(http.StatusInternalServerError,
			gin.H{"error": "terjadi kesalahan"})
	}
}
```

| Error dari service | Status | Body |
| --- | --- | --- |
| `domain.ErrNotFound` | 404 | pesan error-nya |
| `domain.ErrConflict` | 409 | pesan error-nya |
| lainnya | 500 | `terjadi kesalahan` (pesan asli hanya masuk log) |

`errors.Is` dipakai karena service bisa membungkus error dengan `fmt.Errorf("...: %w", err)`. Untuk pendekatan yang lebih rapi dengan middleware pusat, lihat [bab Error Handling](#gin--error-handling).

## Router

**Kegunaan:** semua route terkumpul di satu fungsi, sehingga mudah dibaca, dan mudah dipakai di tes.

`internal/handler/router.go`:

```go
package handler

import "github.com/gin-gonic/gin"

type Handlers struct {
	Task *TaskHandler
}

func NewRouter(h Handlers) *gin.Engine {
	r := gin.New()
	r.Use(gin.Logger(), gin.Recovery())

	r.GET("/healthz", func(c *gin.Context) {
		c.JSON(200, gin.H{"status": "ok"})
	})

	v1 := r.Group("/api/v1")
	{
		v1.GET("/tasks/:id", h.Task.Get)
		v1.POST("/tasks", h.Task.Create)
	}
	return r
}
```

`NewRouter` menerima semua handler lewat struct `Handlers`. Saat ada resource baru, tambahkan satu field. Fungsi ini tidak memanggil `Run`, jadi tes bisa memakainya langsung (lihat [bab Testing](#gin--testing)). Group `/api/v1` menyiapkan tempat untuk versi API berikutnya.

## Config

**Kegunaan:** alamat, mode, dan timeout berubah antar lingkungan. Dibaca sekali di awal, lalu dikirim ke bagian yang butuh.

`internal/config/config.go`:

```go
package config

import (
	"os"
	"time"
)

type Config struct {
	Addr            string
	GinMode         string
	ShutdownTimeout time.Duration
}

func Load() Config {
	return Config{
		Addr:            getenv("ADDR", ":8080"),
		GinMode:         getenv("GIN_MODE", "release"),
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

Untuk project yang lebih besar, bagian ini bisa diganti library config atau file `.env`. Bentuknya tetap sama: satu struct, dibaca di `main`.

## main: merakit semuanya

**Kegunaan:** satu-satunya tempat yang tahu semua implementasi konkret. Di sinilah dependency disambungkan (*constructor injection*).

`cmd/api/main.go`:

```go
package main

import (
	"context"
	"errors"
	"log"
	"net/http"
	"os/signal"
	"syscall"
	"time"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/config"
	"belajar-gin-app/internal/handler"
	"belajar-gin-app/internal/repository"
	"belajar-gin-app/internal/service"
)

func main() {
	cfg := config.Load()
	gin.SetMode(cfg.GinMode)

	// rakit dari bawah ke atas
	repo := repository.NewMemoryTaskRepo()
	taskSvc := service.NewTaskService(repo)
	taskHandler := handler.NewTaskHandler(taskSvc)
	router := handler.NewRouter(handler.Handlers{Task: taskHandler})

	srv := &http.Server{
		Addr:              cfg.Addr,
		Handler:           router,
		ReadHeaderTimeout: 5 * time.Second,
	}

	ctx, stop := signal.NotifyContext(
		context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	go func() {
		err := srv.ListenAndServe()
		if err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	sctx, cancel := context.WithTimeout(
		context.Background(), cfg.ShutdownTimeout)
	defer cancel()
	_ = srv.Shutdown(sctx)
}
```

Rakitan dibuat dari bawah ke atas: repository → service → handler → router. Tidak ada variabel global dan tidak ada `init()` yang diam-diam mengatur sesuatu. Kalau mau pindah ke PostgreSQL, satu baris berubah di sini: `repository.NewMemoryTaskRepo()` diganti repository baru. Detail server (timeout, graceful shutdown) ada di [bab Server](#gin--server).

```anim
{
  "title": "main merakit dari bawah ke atas: repository, service, handler, router",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "router", "label": "router"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "`repo`"},
    {"from": "svc", "to": "h", "label": "`taskSvc`"},
    {"from": "h", "to": "router", "label": "`taskHandler`"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "`main` membuat lapisan paling bawah dulu: `repository.NewMemoryTaskRepo()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "Repository dimasukkan ke service lewat constructor: `service.NewTaskService(repo)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "taskSvc"}, "text": "Service dimasukkan ke handler: `handler.NewTaskHandler(taskSvc)`."},
    {"nodes": ["router"], "edges": ["h>router"], "token": {"edge": "h>router", "label": "taskHandler"}, "text": "Handler dimasukkan ke router: `handler.NewRouter(...)`; tidak ada variabel global."},
    {"nodes": ["repo"], "text": "Mau pindah ke PostgreSQL? Satu baris berubah: `repository.NewMemoryTaskRepo()` diganti repository baru."}
  ]
}
```

## Hasil percobaan

Dijalankan dengan `ADDR=:18905 ./api`, lalu diuji dengan `curl`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `POST /api/v1/tasks` `{"title":"belajar gin"}` | 201 | `{"id":1,"title":"belajar gin","done":false}` |
| `POST /api/v1/tasks` `{"title":"belajar gin"}` (kedua kali) | 409 | `{"error":"judul task sudah ada"}` |
| `GET /api/v1/tasks/1` | 200 | `{"id":1,"title":"belajar gin","done":false}` |
| `GET /api/v1/tasks/9` | 404 | `{"error":"task tidak ditemukan"}` |
| `GET /api/v1/tasks/abc` | 400 | `{"error":"id harus angka"}` |
| `POST /api/v1/tasks` `{"title":"a"}` | 400 | `{"error":"data tidak valid"}` |

## Tes per lapisan

**Kegunaan:** setiap lapisan dites dengan fake lapisan di bawahnya, sehingga tes cepat dan fokus.

| Lapisan yang dites | Fake yang dipakai | Cara |
| --- | --- | --- |
| handler | fake `TaskService` | `httptest` + `router.ServeHTTP` |
| service | fake `TaskRepository` | panggil method langsung, tanpa Gin |
| repository | database sungguhan (atau yang setara) | tes integrasi |

Contoh tes handler: fake service mengembalikan error tertentu, lalu kita cek status yang keluar.

`internal/handler/task_test.go`:

```go
package handler

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/gin-gonic/gin"

	"belajar-gin-app/internal/domain"
)

type fakeService struct{ err error }

func (f fakeService) Get(
	ctx context.Context, id int,
) (domain.Task, error) {
	return domain.Task{ID: id, Title: "x"}, f.err
}

func (f fakeService) Create(
	ctx context.Context, title string,
) (domain.Task, error) {
	return domain.Task{ID: 1, Title: title}, f.err
}

func TestGetMapsErrors(t *testing.T) {
	gin.SetMode(gin.TestMode)
	tests := []struct {
		name   string
		err    error
		status int
	}{
		{"ok", nil, 200},
		{"tidak ada", domain.ErrNotFound, 404},
		{"bentrok", domain.ErrConflict, 409},
		{"lain-lain", context.DeadlineExceeded, 500},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			r := NewRouter(Handlers{
				Task: NewTaskHandler(fakeService{err: tc.err}),
			})
			w := httptest.NewRecorder()
			r.ServeHTTP(w, httptest.NewRequest(
				http.MethodGet, "/api/v1/tasks/1", nil))
			if w.Code != tc.status {
				t.Errorf("status = %d, mau %d", w.Code, tc.status)
			}
		})
	}
}
```

```text
--- PASS: TestGetMapsErrors (0.00s)
    --- PASS: TestGetMapsErrors/ok (0.00s)
    --- PASS: TestGetMapsErrors/tidak_ada (0.00s)
    --- PASS: TestGetMapsErrors/bentrok (0.00s)
    --- PASS: TestGetMapsErrors/lain-lain (0.00s)
PASS
ok  	belajar-gin-app/internal/handler	0.005s
```

Tes ini tidak butuh service asli, repository asli, ataupun database. Pembahasan tes yang lebih lengkap ada di [bab Testing](#gin--testing).

## Jangan terlalu dogmatis

Struktur di atas adalah alat, bukan aturan. Beberapa pegangan:

- **API kecil:** handler yang langsung memanggil repository juga boleh. Tambahkan service ketika mulai ada aturan bisnis yang layak dites sendiri.
- **Jangan buat interface "untuk jaga-jaga".** Buat interface saat ada dua implementasi (asli dan fake), atau saat ingin memutus ketergantungan antar package.
- **Jangan bocorkan tipe HTTP ke service.** `*gin.Context` hanya boleh ada di package handler dan middleware.
- **Jangan bocorkan tipe database ke handler.** Handler tidak perlu tahu soal `sql.ErrNoRows`; repository menerjemahkannya menjadi `domain.ErrNotFound`.
- **Pisahkan struct request dari struct domain** kalau bentuknya mulai berbeda (misalnya `createTaskRequest` tidak punya `ID`).

Versi lengkap dari struktur ini, dengan middleware, pagination, dan tes, ada di [bab Template Lengkap](#gin--template).

## Ringkasan

| Hal | Letak |
| --- | --- |
| Tipe data dan error bisnis | `internal/domain` |
| Aturan bisnis | `internal/service` |
| Akses data | `internal/repository` |
| Request, response, status HTTP | `internal/handler` |
| Pemetaan error ke status | satu fungsi di `internal/handler` |
| Semua route | `NewRouter(handlers)` |
| Perakitan dependency | `cmd/api/main.go` |
| Config | `internal/config`, dibaca sekali di `main` |
| Interface | ditulis di sisi yang memakai |

**Gampangnya:** handler urus HTTP, service urus aturan bisnis, repository urus data. Interface ditulis di sisi pemakai, dependency dirakit di `main` lewat constructor, dan error bisnis dipetakan ke status HTTP di satu tempat.
