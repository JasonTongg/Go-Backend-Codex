Bab ini membahas cara menyusun folder dan kode supaya API tetap rapi saat sudah punya puluhan endpoint. Tidak ada satu struktur yang wajib. Yang dibahas di sini adalah susunan yang sederhana dan sering dipakai: **handler, service, repository**.

Contohnya API task kecil yang dijalankan dan dites dengan Fiber v2.52.9. Module-nya bernama `belajar-fiber-app`.

## Tiga lapisan

**Kegunaan:** supaya kode HTTP, aturan bisnis, dan akses database tidak bercampur di satu fungsi handler. Akibatnya aturan bisnis bisa dites tanpa HTTP, dan database bisa diganti tanpa menyentuh handler.

| Lapisan | Tugas | Tidak boleh |
| --- | --- | --- |
| **handler** | baca request (param, body), validasi input, panggil service, tulis response | berisi aturan bisnis, memanggil database langsung |
| **service** | aturan bisnis (misalnya "judul tidak boleh kembar"), menggabungkan beberapa repository | mengenal `*fiber.Ctx`, status HTTP, atau JSON |
| **repository** | baca dan tulis data (SQL, Redis, memori) | berisi aturan bisnis |

Arah panggilannya satu arah: handler → service → repository. Lapisan bawah tidak pernah mengimpor lapisan atas.

Ada satu package tambahan, **domain**, berisi tipe data dan error bisnis (`Task`, `ErrNotFound`). Semua lapisan boleh mengimpornya.

## Susunan folder

**Kegunaan:** memberi tempat yang jelas untuk setiap jenis kode, sehingga orang baru tahu ke mana harus melihat.

```text
belajar-fiber-app/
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
      task_test.go
    handler/
      router.go        ← NewApp: middleware dan semua route
      task.go          ← handler endpoint task
      errors.go        ← ErrorHandler: error jadi status HTTP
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

Perhatikan: `ErrNotFound` tidak bilang "404". Memutuskan status HTTP adalah tugas `ErrorHandler`.

## Repository

**Kegunaan:** satu-satunya tempat yang tahu cara menyimpan data. Mengganti memori dengan PostgreSQL berarti menulis repository baru, tanpa mengubah service atau handler.

`internal/repository/memory.go`:

```go
package repository

import (
	"context"
	"sync"

	"belajar-fiber-app/internal/domain"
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

Setiap method menerima `context.Context` sebagai parameter pertama, supaya query database nanti ikut batal saat waktunya habis (lihat [bab Context, Goroutine & Timeout](#fiber--context)). Repository di memori ini mengabaikannya, tetapi tanda tangannya sudah siap.

## Service dan interface di sisi pemakai

**Kegunaan:** menaruh aturan bisnis di satu tempat yang bisa dites tanpa HTTP dan tanpa database.

`internal/service/task.go`:

```go
package service

import (
	"context"

	"belajar-fiber-app/internal/domain"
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

	"github.com/go-playground/validator/v10"
	"github.com/gofiber/fiber/v2"

	"belajar-fiber-app/internal/domain"
)

// interface ditulis di sisi yang memakai (handler)
type TaskService interface {
	Get(ctx context.Context, id int) (domain.Task, error)
	Create(ctx context.Context, title string) (domain.Task, error)
}

type TaskHandler struct {
	svc      TaskService
	validate *validator.Validate
}

func NewTaskHandler(svc TaskService) *TaskHandler {
	return &TaskHandler{svc: svc, validate: validator.New()}
}

type createTaskRequest struct {
	Title string `json:"title" validate:"required,min=3,max=100"`
}

func (h *TaskHandler) Get(c *fiber.Ctx) error {
	id, err := c.ParamsInt("id")
	if err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "id harus angka")
	}
	task, err := h.svc.Get(c.UserContext(), id)
	if err != nil {
		return err
	}
	return c.JSON(task)
}

func (h *TaskHandler) Create(c *fiber.Ctx) error {
	var req createTaskRequest
	if err := c.BodyParser(&req); err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "data tidak valid")
	}
	if err := h.validate.Struct(req); err != nil {
		return fiber.NewError(
			fiber.StatusBadRequest, "data tidak valid")
	}
	task, err := h.svc.Create(c.UserContext(), req.Title)
	if err != nil {
		return err
	}
	return c.Status(fiber.StatusCreated).JSON(task)
}
```

Pola yang dipakai:

- `TaskHandler` menyimpan dependency-nya (`svc` dan `validate`). Method seperti `h.Get` bertipe `func(*fiber.Ctx) error`, sama dengan `fiber.Handler`, jadi bisa langsung dipasang ke route: `v1.Get("/tasks/:id", h.Task.Get)`.
- Interface `TaskService` ditulis di package handler, lagi-lagi di sisi pemakai. Di tes handler, kita cukup membuat fake service.
- Handler memakai `c.UserContext()` saat memanggil service, bukan `c` itu sendiri: `*fiber.Ctx` hanya hidup selama handler berjalan dan dipakai ulang oleh request lain, jadi tidak boleh dibawa ke lapisan bawah (lihat [bab Context, Goroutine & Timeout](#fiber--context)).
- Handler **mengembalikan error**, tidak menulis JSON error sendiri. Input yang salah dijawab dengan `fiber.NewError(400, ...)`, dan error dari service dikembalikan apa adanya. Semuanya diterjemahkan di satu tempat, lihat bagian berikutnya.
- Validator dibuat sekali di `NewTaskHandler` dan dipakai ulang. Detail validasi ada di [Golang Fiber Validation](#validation--pengantar).

## Di mana error dipetakan ke status HTTP

**Kegunaan:** satu tempat yang menentukan "error ini jadi status berapa", supaya semua endpoint konsisten dan error internal tidak bocor ke client.

Di Fiber tempat itu adalah `ErrorHandler` di `fiber.Config`. `internal/handler/errors.go`:

```go
package handler

import (
	"errors"
	"log"

	"github.com/gofiber/fiber/v2"

	"belajar-fiber-app/internal/domain"
)

// satu-satunya tempat error diubah jadi status HTTP
func ErrorHandler(c *fiber.Ctx, err error) error {
	var fe *fiber.Error
	switch {
	case errors.Is(err, domain.ErrNotFound):
		return c.Status(fiber.StatusNotFound).
			JSON(fiber.Map{"error": err.Error()})
	case errors.Is(err, domain.ErrConflict):
		return c.Status(fiber.StatusConflict).
			JSON(fiber.Map{"error": err.Error()})
	case errors.As(err, &fe):
		return c.Status(fe.Code).
			JSON(fiber.Map{"error": fe.Message})
	default:
		log.Printf("error tak terduga: %v", err)
		return c.Status(fiber.StatusInternalServerError).
			JSON(fiber.Map{"error": "terjadi kesalahan"})
	}
}
```

| Error yang dikembalikan | Status | Body |
| --- | --- | --- |
| `domain.ErrNotFound` | 404 | pesan error-nya |
| `domain.ErrConflict` | 409 | pesan error-nya |
| `*fiber.Error` (misalnya dari `fiber.NewError(400, ...)`) | kode di error itu | `Message` dari error itu |
| lainnya | 500 | `terjadi kesalahan` (pesan asli hanya masuk log) |

`errors.Is` dipakai karena service bisa membungkus error dengan `fmt.Errorf("...: %w", err)`. Urutan `case` penting: error bisnis dicek lebih dulu, `*fiber.Error` kedua, dan `default` terakhir sebagai jaring pengaman. Pendekatan ini dibahas lengkap di [bab Error Handling](#fiber--error-handling).

## Aplikasi dan router

**Kegunaan:** semua middleware dan route terkumpul di satu fungsi, sehingga mudah dibaca, dan mudah dipakai di tes.

`internal/handler/router.go`:

```go
package handler

import (
	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/logger"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

type Handlers struct {
	Task *TaskHandler
}

func NewApp(h Handlers) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
		ErrorHandler:          ErrorHandler,
	})
	app.Use(recover.New(), logger.New())

	app.Get("/healthz", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"status": "ok"})
	})

	v1 := app.Group("/api/v1")
	v1.Get("/tasks/:id", h.Task.Get)
	v1.Post("/tasks", h.Task.Create)
	return app
}
```

`NewApp` menerima semua handler lewat struct `Handlers`. Saat ada resource baru, tambahkan satu field. Fungsi ini tidak memanggil `Listen`, jadi tes bisa memakainya langsung (lihat [bab Testing](#fiber--testing)). `ErrorHandler` dipasang di sini, jadi tes yang memakai `NewApp` ikut menguji pemetaan error. Group `/api/v1` menyiapkan tempat untuk versi API berikutnya.

## Config

**Kegunaan:** alamat dan timeout berubah antar lingkungan. Dibaca sekali di awal, lalu dikirim ke bagian yang butuh.

`internal/config/config.go`:

```go
package config

import (
	"os"
	"time"
)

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

Untuk project yang lebih besar, bagian ini bisa diganti library config atau file `.env`. Bentuknya tetap sama: satu struct, dibaca di `main`.

## main: merakit semuanya

**Kegunaan:** satu-satunya tempat yang tahu semua implementasi konkret. Di sinilah dependency disambungkan (*constructor injection*).

`cmd/api/main.go`:

```go
package main

import (
	"context"
	"log"
	"os/signal"
	"syscall"

	"belajar-fiber-app/internal/config"
	"belajar-fiber-app/internal/handler"
	"belajar-fiber-app/internal/repository"
	"belajar-fiber-app/internal/service"
)

func main() {
	cfg := config.Load()

	// rakit dari bawah ke atas
	repo := repository.NewMemoryTaskRepo()
	taskSvc := service.NewTaskService(repo)
	taskHandler := handler.NewTaskHandler(taskSvc)
	app := handler.NewApp(handler.Handlers{Task: taskHandler})

	ctx, stop := signal.NotifyContext(
		context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()

	go func() {
		if err := app.Listen(cfg.Addr); err != nil {
			log.Fatal(err)
		}
	}()

	<-ctx.Done()
	_ = app.ShutdownWithTimeout(cfg.ShutdownTimeout)
}
```

Rakitan dibuat dari bawah ke atas: repository → service → handler → app. Tidak ada variabel global dan tidak ada `init()` yang diam-diam mengatur sesuatu. Kalau mau pindah ke PostgreSQL, satu baris berubah di sini: `repository.NewMemoryTaskRepo()` diganti repository baru. `main` ini sengaja dibuat singkat. Timeout koneksi, health check, dan proxy tepercaya ada di [bab Server](#fiber--server).

```anim
{
  "title": "main merakit dari bawah ke atas: repository, service, handler, app",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "repository"},
    {"id": "svc", "label": "service"},
    {"id": "h", "label": "handler"},
    {"id": "app", "label": "app"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "`repo`"},
    {"from": "svc", "to": "h", "label": "`taskSvc`"},
    {"from": "h", "to": "app", "label": "`taskHandler`"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "`main` membuat lapisan paling bawah dulu: `repository.NewMemoryTaskRepo()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "repo"}, "text": "Repository dimasukkan ke service lewat constructor: `service.NewTaskService(repo)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "taskSvc"}, "text": "Service dimasukkan ke handler: `handler.NewTaskHandler(taskSvc)`."},
    {"nodes": ["app"], "edges": ["h>app"], "token": {"edge": "h>app", "label": "taskHandler"}, "text": "Handler dimasukkan ke aplikasi: `handler.NewApp(...)`; tidak ada variabel global."},
    {"nodes": ["repo"], "text": "Mau pindah ke PostgreSQL? Satu baris berubah: `repository.NewMemoryTaskRepo()` diganti repository baru."}
  ]
}
```

## Hasil percobaan

Dijalankan dengan `ADDR=:18929 ./api`, lalu diuji dengan `curl`:

| Request | Status | Body |
| --- | --- | --- |
| `GET /healthz` | 200 | `{"status":"ok"}` |
| `POST /api/v1/tasks` `{"title":"belajar fiber"}` | 201 | `{"id":1,"title":"belajar fiber","done":false}` |
| `POST /api/v1/tasks` `{"title":"belajar fiber"}` (kedua kali) | 409 | `{"error":"judul task sudah ada"}` |
| `GET /api/v1/tasks/1` | 200 | `{"id":1,"title":"belajar fiber","done":false}` |
| `GET /api/v1/tasks/9` | 404 | `{"error":"task tidak ditemukan"}` |
| `GET /api/v1/tasks/abc` | 400 | `{"error":"id harus angka"}` |
| `POST /api/v1/tasks` `{"title":"a"}` | 400 | `{"error":"data tidak valid"}` |
| `POST /api/v1/tasks` `{bad` (JSON rusak) | 400 | `{"error":"data tidak valid"}` |

## Tes per lapisan

**Kegunaan:** setiap lapisan dites dengan fake lapisan di bawahnya, sehingga tes cepat dan fokus.

| Lapisan yang dites | Fake yang dipakai | Cara |
| --- | --- | --- |
| handler | fake `TaskService` | `httptest` + `app.Test` |
| service | fake `TaskRepository` | panggil method langsung, tanpa Fiber |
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

	"belajar-fiber-app/internal/domain"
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
			app := NewApp(Handlers{
				Task: NewTaskHandler(fakeService{err: tc.err}),
			})
			req := httptest.NewRequest(
				http.MethodGet, "/api/v1/tasks/1", nil)
			resp, err := app.Test(req)
			if err != nil {
				t.Fatal(err)
			}
			if resp.StatusCode != tc.status {
				t.Errorf("status = %d, mau %d",
					resp.StatusCode, tc.status)
			}
		})
	}
}
```

Contoh tes service, tanpa Fiber dan tanpa HTTP sama sekali. `internal/service/task_test.go`:

```go
package service

import (
	"context"
	"errors"
	"testing"

	"belajar-fiber-app/internal/domain"
)

type fakeRepo struct{ exists bool }

func (f fakeRepo) FindByID(
	ctx context.Context, id int,
) (domain.Task, error) {
	return domain.Task{}, domain.ErrNotFound
}

func (f fakeRepo) ExistsByTitle(
	ctx context.Context, title string,
) (bool, error) {
	return f.exists, nil
}

func (f fakeRepo) Insert(
	ctx context.Context, t domain.Task,
) (domain.Task, error) {
	t.ID = 1
	return t, nil
}

func TestCreateRejectsDuplicate(t *testing.T) {
	svc := NewTaskService(fakeRepo{exists: true})
	_, err := svc.Create(context.Background(), "belajar fiber")
	if !errors.Is(err, domain.ErrConflict) {
		t.Errorf("err = %v, mau ErrConflict", err)
	}

	svc = NewTaskService(fakeRepo{exists: false})
	task, err := svc.Create(context.Background(), "belajar fiber")
	if err != nil || task.ID != 1 {
		t.Errorf("task = %+v, err = %v", task, err)
	}
}
```

```text
ok  	belajar-fiber-app/internal/handler	0.004s
ok  	belajar-fiber-app/internal/service	0.002s
```

Dua tes ini tidak butuh repository asli atau database. Karena `NewApp` memasang `logger.New()`, tes handler ikut mencetak satu baris log per request ke output tes. Itu tidak mengganggu hasil. Kalau terasa berisik, buat middleware logger bisa dimatikan lewat parameter `NewApp`. Pembahasan tes yang lebih lengkap ada di [bab Testing](#fiber--testing).

## Jangan terlalu dogmatis

Struktur di atas adalah alat, bukan aturan. Beberapa pegangan:

- **API kecil:** handler yang langsung memanggil repository juga boleh. Tambahkan service ketika mulai ada aturan bisnis yang layak dites sendiri.
- **Jangan buat interface "untuk jaga-jaga".** Buat interface saat ada dua implementasi (asli dan fake), atau saat ingin memutus ketergantungan antar package.
- **Jangan bocorkan tipe HTTP ke service.** `*fiber.Ctx` hanya boleh ada di package handler dan middleware. Selain tidak rapi, `*fiber.Ctx` dipakai ulang setelah handler selesai, jadi menyimpannya di service atau goroutine adalah bug.
- **Jangan bocorkan tipe database ke handler.** Handler tidak perlu tahu soal `sql.ErrNoRows`; repository menerjemahkannya menjadi `domain.ErrNotFound`.
- **Pisahkan struct request dari struct domain** kalau bentuknya mulai berbeda (misalnya `createTaskRequest` tidak punya `ID`).

Versi lengkap dari struktur ini, dengan middleware, pagination, dan tes, ada di [bab Template Lengkap](#fiber--template).

## Ringkasan

| Hal | Letak |
| --- | --- |
| Tipe data dan error bisnis | `internal/domain` |
| Aturan bisnis | `internal/service` |
| Akses data | `internal/repository` |
| Request, response | `internal/handler` |
| Pemetaan error ke status | `ErrorHandler` di `fiber.Config` |
| Middleware dan semua route | `NewApp(handlers)` |
| Perakitan dependency | `cmd/api/main.go` |
| Config | `internal/config`, dibaca sekali di `main` |
| Interface | ditulis di sisi yang memakai |

**Gampangnya:** handler urus HTTP, service urus aturan bisnis, repository urus data. Interface ditulis di sisi pemakai, dependency dirakit di `main` lewat constructor, dan error dipetakan ke status HTTP di satu `ErrorHandler`.
