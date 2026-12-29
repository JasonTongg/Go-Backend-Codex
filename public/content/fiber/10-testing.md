Handler Fiber bisa dites **tanpa menjalankan server**. Tidak perlu port, tidak perlu `curl`. Kita cukup membuat request palsu, memberikannya ke aplikasi dengan `app.Test`, lalu memeriksa response yang kembali. Tesnya cepat (milidetik) dan jalan di mana saja, termasuk di CI.

Semua kode di bab ini dijalankan dengan Fiber v2.52.9. Selain Fiber, hanya package `testing` dan `net/http/httptest` dari standard library yang dipakai.

## Alat dasar: app.Test

**Kegunaan:** mengecek status, header, dan body dari endpoint setiap kali kode berubah, sehingga bug ketahuan sebelum deploy.

Fiber menyediakan `app.Test(req, timeout...)`. Ia menerima `*http.Request` biasa, menjalankannya lewat router dan middleware seperti server asli, dan mengembalikan `*http.Response`.

| Bagian | Fungsi |
| --- | --- |
| `httptest.NewRequest(method, path, body)` | membuat `*http.Request` palsu |
| `app.Test(req)` | menjalankan request lewat aplikasi, mengembalikan `(*http.Response, error)` |
| `resp.StatusCode`, `resp.Header` | status dan header |
| `io.ReadAll(resp.Body)` | isi body. Jangan lupa `resp.Body.Close()` |

```anim
{
  "title": "Tes tanpa server: request palsu, app.Test, lalu periksa *http.Response",
  "layout": "flow",
  "nodes": [
    {"id": "t", "label": "tes", "sub": "`httptest`"},
    {"id": "app", "label": "app", "sub": "`app.Test`"},
    {"id": "resp", "label": "response", "sub": "`*http.Response`"}
  ],
  "edges": [
    {"from": "t", "to": "app", "label": "request palsu"},
    {"from": "app", "to": "resp"},
    {"from": "resp", "to": "t", "label": "`resp.StatusCode`"}
  ],
  "steps": [
    {"nodes": ["t"], "text": "Tes membuat `*http.Request` palsu dengan `httptest.NewRequest`."},
    {"nodes": ["app"], "edges": ["t>app"], "token": {"edge": "t>app", "label": "req"}, "text": "`app.Test(req)` menjalankannya lewat router dan middleware seperti server asli, tanpa memanggil `Listen`."},
    {"nodes": ["resp"], "edges": ["app>resp"], "token": {"edge": "app>resp", "label": "resp"}, "text": "Hasilnya kembali sebagai `*http.Response`; di Fiber tidak ada recorder."},
    {"nodes": ["t"], "edges": ["resp>t"], "token": {"edge": "resp>t", "label": "resp"}, "text": "Tes memeriksa `resp.StatusCode` dan `resp.Header`, lalu membaca body dengan `io.ReadAll(resp.Body)` dan `resp.Body.Close()`."}
  ]
}
```

Perbedaan dengan framework yang memakai `httptest.NewRecorder`: di Fiber tidak ada recorder. Response kembali sebagai `*http.Response`, jadi body dibaca dari `resp.Body`.

Hal kecil tetapi penting, semuanya hasil percobaan:

| Hal | Hasil |
| --- | --- |
| `c.IP()` di dalam tes | `0.0.0.0` (bukan `192.0.2.1` seperti `httptest` biasa) |
| timeout bawaan `app.Test` | 1000 ms. Handler yang lebih lambat menghasilkan error `test: timeout error 1000ms` |
| `app.Test(req, 100)` | timeout 100 ms: error `test: timeout error 100ms` |
| `app.Test(req, -1)` | tanpa batas waktu |
| banner startup | tidak tercetak, karena `Listen` tidak dipanggil |

Argumen kedua adalah **milidetik** (bertipe `int`), bukan `time.Duration`. Jangan menulis `app.Test(req, time.Second)`, karena itu berarti 1 miliar milidetik.

## Fungsi NewApp

**Kegunaan:** supaya aplikasi bisa dibuat berkali-kali dengan dependency berbeda: database asli di `main`, fake di tes.

Kunci tes yang mudah adalah memisahkan **membuat aplikasi** dari **menjalankan server**. Buat fungsi `NewApp` yang menerima dependency, dan `main` hanya memanggilnya. Dependency berupa **interface kecil** supaya mudah diganti fake.

Contoh yang dipakai di bab ini: API task sederhana dengan satu middleware API key, `ErrorHandler` sendiri, dan `recover`. Buat `router.go`:

```go
package main

import (
	"errors"
	"strconv"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/recover"
)

type Task struct {
	ID    int    `json:"id"`
	Title string `json:"title"`
}

var ErrNotFound = errors.New("task tidak ditemukan")

// interface kecil: yang dibutuhkan handler saja
type TaskStore interface {
	Get(id int) (Task, error)
	Create(title string) Task
}

type Deps struct {
	Tasks  TaskStore
	APIKey string
}

type createTaskRequest struct {
	Title string `json:"title"`
}

func NewApp(d Deps) *fiber.App {
	app := fiber.New(fiber.Config{
		DisableStartupMessage: true,
		ErrorHandler:          errorHandler,
	})
	app.Use(recover.New())

	api := app.Group("/api", APIKeyAuth(d.APIKey))
	api.Get("/tasks/:id", getTask(d.Tasks))
	api.Post("/tasks", createTask(d.Tasks))
	api.Get("/panic", func(c *fiber.Ctx) error {
		panic("sengaja")
	})
	return app
}

func errorHandler(c *fiber.Ctx, err error) error {
	code := fiber.StatusInternalServerError
	msg := "terjadi kesalahan"

	var fe *fiber.Error
	switch {
	case errors.Is(err, ErrNotFound):
		code, msg = fiber.StatusNotFound, err.Error()
	case errors.As(err, &fe):
		code, msg = fe.Code, fe.Message
	}
	return c.Status(code).JSON(fiber.Map{"error": msg})
}

func APIKeyAuth(key string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if c.Get("X-API-Key") != key {
			return fiber.NewError(
				fiber.StatusUnauthorized, "api key salah")
		}
		return c.Next()
	}
}

func getTask(s TaskStore) fiber.Handler {
	return func(c *fiber.Ctx) error {
		id, err := strconv.Atoi(c.Params("id"))
		if err != nil {
			return fiber.NewError(
				fiber.StatusBadRequest, "id harus angka")
		}
		t, err := s.Get(id)
		if err != nil {
			return err
		}
		return c.JSON(t)
	}
}

func createTask(s TaskStore) fiber.Handler {
	return func(c *fiber.Ctx) error {
		var req createTaskRequest
		if err := c.BodyParser(&req); err != nil || len(req.Title) < 3 {
			return fiber.NewError(
				fiber.StatusBadRequest, "data tidak valid")
		}
		return c.Status(fiber.StatusCreated).JSON(s.Create(req.Title))
	}
}

func main() {
	app := NewApp(Deps{Tasks: newMemStore(), APIKey: "rahasia"})
	_ = app.Listen(":18928")
}
```

Dan `store.go` (penyimpanan di memori):

```go
package main

import "sync"

type memStore struct {
	mu    sync.Mutex
	next  int
	tasks map[int]Task
}

func newMemStore() *memStore {
	return &memStore{next: 1, tasks: map[int]Task{}}
}

func (m *memStore) Get(id int) (Task, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	t, ok := m.tasks[id]
	if !ok {
		return Task{}, ErrNotFound
	}
	return t, nil
}

func (m *memStore) Create(title string) Task {
	m.mu.Lock()
	defer m.mu.Unlock()
	t := Task{ID: m.next, Title: title}
	m.tasks[t.ID] = t
	m.next++
	return t
}
```

Penting: `NewApp` tidak memanggil `Listen`, tidak membaca environment, dan tidak membuka koneksi. Isinya hanya merakit middleware dan route. Handler tidak menulis JSON error sendiri: handler mengembalikan `error`, dan `errorHandler` yang mengubahnya menjadi status dan body (lihat [bab Error Handling](#fiber--error-handling)). Itu membuat handler pendek dan tesnya bisa mengecek seluruh jalur error.

## Fake untuk dependency

**Kegunaan:** menguji handler tanpa database, dan memaksa kondisi yang sulit dibuat dengan database asli (error koneksi, data tidak ada).

Fake adalah struct kecil di file tes yang memenuhi interface. Contoh `fakeStore` memakai field fungsi, sehingga tiap tes bisa mengatur perilakunya sendiri:

```go
type fakeStore struct {
	getFn func(id int) (Task, error)
}

func (f fakeStore) Get(id int) (Task, error) { return f.getFn(id) }
func (f fakeStore) Create(title string) Task {
	return Task{ID: 99, Title: title}
}
```

Helper `do` merapikan pembuatan request supaya tidak diulang di setiap tes. Ia mengembalikan status dan body sebagai string:

```go
func do(t *testing.T, app *fiber.App, method, path, body string) (int, string) {
	t.Helper()
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-API-Key", "rahasia")
	resp, err := app.Test(req)
	if err != nil {
		t.Fatal(err)
	}
	defer resp.Body.Close()
	b, err := io.ReadAll(resp.Body)
	if err != nil {
		t.Fatal(err)
	}
	return resp.StatusCode, string(b)
}
```

Perhatikan `t.Helper()`: kalau `do` gagal, pesan error menunjuk baris di tes yang memanggilnya, bukan baris di dalam `do`.

## Table-driven test

**Kegunaan:** menguji satu endpoint dengan banyak kasus (sukses, tidak ada, input salah, error server) tanpa menulis ulang kodenya.

Satu tes, satu tabel kasus, `t.Run` untuk tiap baris:

```go
func TestGetTask(t *testing.T) {
	store := fakeStore{getFn: func(id int) (Task, error) {
		switch id {
		case 1:
			return Task{ID: 1, Title: "belajar fiber"}, nil
		case 2:
			return Task{}, ErrNotFound
		}
		return Task{}, errors.New("koneksi db putus")
	}}
	app := NewApp(Deps{Tasks: store, APIKey: "rahasia"})

	tests := []struct {
		name   string
		path   string
		status int
		body   string
	}{
		{"ada", "/api/tasks/1", 200, `{"id":1,"title":"belajar fiber"}`},
		{"tidak ada", "/api/tasks/2", 404, `{"error":"task tidak ditemukan"}`},
		{"id bukan angka", "/api/tasks/abc", 400, `{"error":"id harus angka"}`},
		{"error store", "/api/tasks/3", 500, `{"error":"terjadi kesalahan"}`},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			status, body := do(t, app, http.MethodGet, tc.path, "")
			if status != tc.status {
				t.Errorf("status = %d, mau %d", status, tc.status)
			}
			if body != tc.body {
				t.Errorf("body = %s, mau %s", body, tc.body)
			}
		})
	}
}
```

Hasil `go test -v` (tabelnya sama persis dengan kode di atas):

| Kasus | Request | Status | Body |
| --- | --- | --- | --- |
| ada | `GET /api/tasks/1` | 200 | `{"id":1,"title":"belajar fiber"}` |
| tidak ada | `GET /api/tasks/2` | 404 | `{"error":"task tidak ditemukan"}` |
| id bukan angka | `GET /api/tasks/abc` | 400 | `{"error":"id harus angka"}` |
| error store | `GET /api/tasks/3` | 500 | `{"error":"terjadi kesalahan"}` |

Kasus terakhir penting: `fakeStore` mengembalikan error `koneksi db putus`, tetapi body hanya berisi `terjadi kesalahan`. Tes ini membuktikan error internal tidak bocor ke client.

Kalau ada kasus yang gagal, pesannya menunjuk baris yang salah. Contoh setelah `id harus angka` diubah jadi `id salah` di tabel:

```text
--- FAIL: TestGetTask (0.00s)
    --- FAIL: TestGetTask/id_bukan_angka (0.00s)
        router_test.go:72: body = {"error":"id harus angka"}, mau {"error":"id salah"}
FAIL
```

Jalankan satu kasus saja dengan `go test -run 'TestGetTask/tidak_ada'`. Spasi di nama kasus diganti `_`.

## Membaca JSON response

**Kegunaan:** body yang urutan field-nya bisa berubah, atau berisi nilai yang tidak bisa diduga (waktu, ID acak), tidak cocok dibandingkan sebagai string.

Cara termudah: `json.Unmarshal` ke struct, lalu bandingkan field yang penting.

```go
func TestCreateTask(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	status, body := do(t, app, http.MethodPost, "/api/tasks", `{"title":"tulis tes"}`)
	if status != http.StatusCreated {
		t.Fatalf("status = %d", status)
	}
	var got Task
	if err := json.Unmarshal([]byte(body), &got); err != nil {
		t.Fatal(err)
	}
	if got.ID != 99 || got.Title != "tulis tes" {
		t.Errorf("got = %+v", got)
	}

	status, _ = do(t, app, http.MethodPost, "/api/tasks", `{"title":"a"}`)
	if status != http.StatusBadRequest {
		t.Errorf("status = %d, mau 400", status)
	}
}
```

| Request | Status | Yang dicek |
| --- | --- | --- |
| `POST /api/tasks` `{"title":"tulis tes"}` | 201 | `id` = 99, `title` = `tulis tes` |
| `POST /api/tasks` `{"title":"a"}` | 400 | judul kurang dari 3 huruf ditolak |

Gunakan `t.Fatalf` untuk pengecekan yang kalau gagal membuat sisa tes tidak berarti (status salah, JSON tidak bisa dibaca), dan `t.Errorf` untuk sisanya.

Untuk body yang ingin dibandingkan utuh, string dari `do` sudah cukup, seperti di table-driven test di atas. `c.JSON` tidak menambah baris baru di akhir, jadi tidak perlu `strings.TrimSpace`. Untuk memeriksa header, pakai `resp.Header.Get("Content-Type")` langsung dari `*http.Response`.

## Menguji middleware

**Kegunaan:** memastikan middleware menolak request yang salah **dan** meneruskan request yang benar, tanpa bergantung pada route aplikasi.

Dua cara:

1. **Lewat aplikasi lengkap.** Mudah, dan sekalian menguji bahwa middleware terpasang di group yang benar.
2. **Sendirian.** Buat `fiber.New()` mini berisi satu middleware dan satu handler penanda.

```go
func TestAPIKeyAuth(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	req := httptest.NewRequest(http.MethodGet, "/api/tasks/1", nil)
	req.Header.Set("X-API-Key", "salah")
	resp, err := app.Test(req)
	if err != nil {
		t.Fatal(err)
	}
	if resp.StatusCode != http.StatusUnauthorized {
		t.Errorf("status = %d, mau 401", resp.StatusCode)
	}
}

// middleware dites sendirian, tanpa NewApp
func TestAPIKeyAuthSendiri(t *testing.T) {
	called := false
	app := fiber.New()
	app.Use(APIKeyAuth("k"))
	app.Get("/ping", func(c *fiber.Ctx) error {
		called = true
		return c.SendStatus(fiber.StatusNoContent)
	})

	resp, _ := app.Test(httptest.NewRequest("GET", "/ping", nil))
	if resp.StatusCode != 401 || called {
		t.Errorf("code=%d called=%v", resp.StatusCode, called)
	}

	req := httptest.NewRequest("GET", "/ping", nil)
	req.Header.Set("X-API-Key", "k")
	resp, _ = app.Test(req)
	if resp.StatusCode != 204 || !called {
		t.Errorf("code=%d called=%v", resp.StatusCode, called)
	}
}
```

| Request ke `/ping` | Status | `called` |
| --- | --- | --- |
| tanpa header `X-API-Key` | 401 | `false`: handler tidak pernah jalan |
| `X-API-Key: k` | 204 | `true` |

Pada tes mini, `fiber.New()` memakai `ErrorHandler` bawaan. Middleware mengembalikan `fiber.NewError(401, "api key salah")`, dan handler bawaan Fiber menghormati `*fiber.Error`: status `401`, body teks `api key salah`. Variabel `called` membuktikan bahwa mengembalikan error tanpa memanggil `c.Next()` benar-benar menghentikan rantai handler. Penjelasan rantai middleware ada di [bab Middleware](#fiber--middleware).

## Menguji ErrorHandler dan panic

**Kegunaan:** `ErrorHandler` adalah satu tempat yang menentukan bentuk semua error API. Kalau ia salah, semua endpoint ikut salah, jadi layak dites sendiri.

Pasang `ErrorHandler` pada `fiber.New` mini, daftarkan route yang sengaja mengembalikan error tertentu, lalu cek hasilnya:

```go
func TestErrorHandler(t *testing.T) {
	app := fiber.New(fiber.Config{ErrorHandler: errorHandler})
	app.Get("/teapot", func(c *fiber.Ctx) error {
		return fiber.NewError(418, "aku teko")
	})
	app.Get("/boom", func(c *fiber.Ctx) error {
		return errors.New("rahasia internal")
	})

	tests := []struct {
		path   string
		status int
		body   string
	}{
		{"/teapot", 418, `{"error":"aku teko"}`},
		{"/boom", 500, `{"error":"terjadi kesalahan"}`},
		{"/tidak-ada", 404, `{"error":"Cannot GET /tidak-ada"}`},
	}
	for _, tc := range tests {
		status, body := do(t, app, "GET", tc.path, "")
		if status != tc.status || body != tc.body {
			t.Errorf("%s: %d %s", tc.path, status, body)
		}
	}
}

func TestPanic(t *testing.T) {
	app := NewApp(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})
	status, body := do(t, app, "GET", "/api/panic", "")
	if status != 500 {
		t.Errorf("status = %d, body = %s", status, body)
	}
}
```

| Request | Status | Body |
| --- | --- | --- |
| `GET /teapot` (`fiber.NewError(418, ...)`) | 418 | `{"error":"aku teko"}` |
| `GET /boom` (`errors.New("rahasia internal")`) | 500 | `{"error":"terjadi kesalahan"}` |
| `GET /tidak-ada` (route tidak ada) | 404 | `{"error":"Cannot GET /tidak-ada"}` |
| `GET /api/panic` (handler `panic`, ada `recover`) | 500 | `{"error":"terjadi kesalahan"}` |

Dua hal yang terlihat dari tabel. Pertama, pesan `rahasia internal` tidak bocor. Kedua, route yang tidak ada juga lewat `ErrorHandler`: Fiber membuatnya sebagai `*fiber.Error` 404 dengan pesan `Cannot GET /tidak-ada`. Tes panic memastikan middleware `recover` benar-benar terpasang, dan karena panic berubah menjadi error biasa, `ErrorHandler` tetap yang menjawab.

## Menguji timeout

**Kegunaan:** memastikan tes tidak menggantung selamanya kalau handler macet, dan memastikan handler yang lambat memang dianggap gagal.

```go
func TestTimeout(t *testing.T) {
	app := fiber.New()
	app.Get("/lambat", func(c *fiber.Ctx) error {
		time.Sleep(300 * time.Millisecond)
		return c.SendString("ok")
	})
	_, err := app.Test(httptest.NewRequest("GET", "/lambat", nil), 100)
	if err == nil {
		t.Error("harusnya timeout")
	}
}
```

`app.Test(req, 100)` mengembalikan error `test: timeout error 100ms` untuk handler yang butuh 300 ms. Itu berguna untuk menguji kode yang dibatasi waktunya, misalnya handler dengan `context.WithTimeout` (lihat [bab Context, Goroutine & Timeout](#fiber--context)). Sebaliknya, kalau tes memang sengaja memanggil endpoint yang lambat (misalnya upload besar), naikkan batasnya atau pakai `-1`.

## Menjalankan tes

Seluruh tes di bab ini lulus:

```bash
go test -v ./...
```

```text
--- PASS: TestGetTask (0.00s)
    --- PASS: TestGetTask/ada (0.00s)
    --- PASS: TestGetTask/tidak_ada (0.00s)
    --- PASS: TestGetTask/id_bukan_angka (0.00s)
    --- PASS: TestGetTask/error_store (0.00s)
--- PASS: TestCreateTask (0.00s)
--- PASS: TestAPIKeyAuth (0.00s)
--- PASS: TestAPIKeyAuthSendiri (0.00s)
--- PASS: TestErrorHandler (0.00s)
--- PASS: TestPanic (0.00s)
--- PASS: TestTimeout (0.10s)
PASS
```

Perintah yang sering dipakai:

| Perintah | Fungsi |
| --- | --- |
| `go test ./...` | semua tes di semua package |
| `go test -run TestGetTask` | hanya tes yang namanya cocok |
| `go test -race ./...` | mendeteksi data race (penting kalau ada goroutine dan state bersama) |
| `go test -count=1 ./...` | tanpa cache hasil tes |
| `go test -cover ./...` | menampilkan persentase cakupan (di bab ini 68,1%) |

## Ringkasan

| Hal | Cara |
| --- | --- |
| Membuat request | `httptest.NewRequest` |
| Menjalankan | `app.Test(req)` (timeout bawaan 1000 ms, argumen kedua dalam milidetik) |
| Membaca response | `resp.StatusCode`, `io.ReadAll(resp.Body)` |
| Aplikasi yang bisa dites | `NewApp(deps)` |
| Dependency | interface kecil + fake di file tes |
| Banyak kasus | table-driven dengan `t.Run` |
| Middleware | lewat aplikasi lengkap, atau `fiber.New()` mini sendiri |
| ErrorHandler | route pemicu error di `fiber.New` mini |
| Panic | middleware `recover` terpasang di `NewApp` |

**Gampangnya:** pisahkan `NewApp(deps)` dari `main`, ganti dependency dengan fake, kirim request lewat `httptest.NewRequest` dan `app.Test`, lalu cek `resp.StatusCode` dan body dalam table-driven test.
