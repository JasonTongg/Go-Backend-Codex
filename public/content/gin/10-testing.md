Handler Gin bisa dites **tanpa menjalankan server**. Tidak perlu port, tidak perlu `curl`. Kita cukup membuat request palsu, memberikannya ke router, lalu memeriksa response yang tercatat. Tesnya cepat (milidetik) dan jalan di mana saja, termasuk di CI.

Semua kode di bab ini dijalankan dengan Gin v1.12.0, hanya memakai package `testing` dan `net/http/httptest` dari standard library.

## Alat dasar

**Kegunaan:** mengecek status, header, dan body dari endpoint setiap kali kode berubah, sehingga bug ketahuan sebelum deploy.

Tiga bagian yang selalu dipakai:

| Bagian | Fungsi |
| --- | --- |
| `httptest.NewRequest(method, path, body)` | membuat `*http.Request` palsu |
| `httptest.NewRecorder()` | penampung response: `w.Code`, `w.Header()`, `w.Body` |
| `router.ServeHTTP(w, req)` | menjalankan request lewat router, persis seperti server asli |

```anim
{
  "title": "Tes tanpa server: request palsu, router.ServeHTTP, lalu periksa recorder",
  "layout": "flow",
  "nodes": [
    {"id": "t", "label": "tes", "sub": "`httptest`"},
    {"id": "r", "label": "router", "sub": "`ServeHTTP`"},
    {"id": "w", "label": "recorder", "sub": "`w`"}
  ],
  "edges": [
    {"from": "t", "to": "r", "label": "request palsu"},
    {"from": "r", "to": "w", "label": "response"},
    {"from": "w", "to": "t", "label": "`w.Code`, `w.Body`"}
  ],
  "steps": [
    {"nodes": ["t", "w"], "text": "Tes membuat request palsu dengan `httptest.NewRequest` dan penampung response dengan `httptest.NewRecorder()`."},
    {"nodes": ["r"], "edges": ["t>r"], "token": {"edge": "t>r", "label": "req"}, "text": "`router.ServeHTTP(w, req)` menjalankan request lewat router, persis seperti server asli, tanpa port dan tanpa `curl`."},
    {"nodes": ["w"], "edges": ["r>w"], "token": {"edge": "r>w", "label": "response"}, "text": "Response yang ditulis lewat router tercatat di recorder `w`."},
    {"nodes": ["t"], "edges": ["w>t"], "token": {"edge": "w>t", "label": "w"}, "text": "Tes memeriksa `w.Code`, `w.Header()`, dan `w.Body`, dalam hitungan milidetik."}
  ]
}
```

Dua hal kecil tetapi penting:

- `httptest.NewRequest` memakai alamat client `192.0.2.1:1234`, jadi `c.ClientIP()` di tes bernilai `192.0.2.1`.
- Panggil `gin.SetMode(gin.TestMode)` sekali di `TestMain`. Tanpa itu, setiap `gin.New()` mencetak log debug ke output tes.

Output tes tanpa `TestMode` (mode debug):

```text
[GIN-debug] [WARNING] Running in "debug" mode. Switch to "release" mode in production.
 - using env:	export GIN_MODE=release
 - using code:	gin.SetMode(gin.ReleaseMode)

[GIN-debug] GET    /api/tasks/:id            --> belajar-gin-test.NewRouter.getTask.func2 (3 handlers)
[GIN-debug] POST   /api/tasks                --> belajar-gin-test.NewRouter.createTask.func3 (3 handlers)
```

Dengan `gin.TestMode`, baris-baris itu hilang.

```go
func TestMain(m *testing.M) {
	gin.SetMode(gin.TestMode)
	m.Run()
}
```

## Fungsi NewRouter

**Kegunaan:** supaya router bisa dibuat berkali-kali dengan dependency berbeda: database asli di `main`, fake di tes.

Kunci tes yang mudah adalah memisahkan **membuat router** dari **menjalankan server**. Buat fungsi `NewRouter` yang menerima dependency, dan `main` hanya memanggilnya. Dependency berupa **interface kecil** supaya mudah diganti fake.

Contoh yang dipakai di bab ini: API task sederhana dengan satu middleware API key. Buat `router.go`:

```go
package main

import (
	"errors"
	"net/http"
	"strconv"

	"github.com/gin-gonic/gin"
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
	Title string `json:"title" binding:"required,min=3"`
}

func NewRouter(d Deps) *gin.Engine {
	r := gin.New()
	r.Use(gin.Recovery())

	api := r.Group("/api", APIKeyAuth(d.APIKey))
	api.GET("/tasks/:id", getTask(d.Tasks))
	api.POST("/tasks", createTask(d.Tasks))
	return r
}

func APIKeyAuth(key string) gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetHeader("X-API-Key") != key {
			c.AbortWithStatusJSON(http.StatusUnauthorized,
				gin.H{"error": "api key salah"})
			return
		}
		c.Next()
	}
}

func getTask(s TaskStore) gin.HandlerFunc {
	return func(c *gin.Context) {
		id, err := strconv.Atoi(c.Param("id"))
		if err != nil {
			c.JSON(http.StatusBadRequest,
				gin.H{"error": "id harus angka"})
			return
		}
		t, err := s.Get(id)
		if errors.Is(err, ErrNotFound) {
			c.JSON(http.StatusNotFound,
				gin.H{"error": err.Error()})
			return
		}
		if err != nil {
			c.JSON(http.StatusInternalServerError,
				gin.H{"error": "terjadi kesalahan"})
			return
		}
		c.JSON(http.StatusOK, t)
	}
}

func createTask(s TaskStore) gin.HandlerFunc {
	return func(c *gin.Context) {
		var req createTaskRequest
		if err := c.ShouldBindJSON(&req); err != nil {
			c.JSON(http.StatusBadRequest,
				gin.H{"error": "data tidak valid"})
			return
		}
		c.JSON(http.StatusCreated, s.Create(req.Title))
	}
}

func main() {
	r := NewRouter(Deps{Tasks: newMemStore(), APIKey: "rahasia"})
	_ = r.Run(":18904")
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

Penting: `NewRouter` tidak memanggil `Run`, tidak membaca environment, dan tidak membuka koneksi. Isinya hanya merakit route.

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

Helper `do` merapikan pembuatan request supaya tidak diulang di setiap tes:

```go
func do(r http.Handler, method, path, body string) *httptest.ResponseRecorder {
	req := httptest.NewRequest(method, path, strings.NewReader(body))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-API-Key", "rahasia")
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)
	return w
}
```

## Table-driven test

**Kegunaan:** menguji satu endpoint dengan banyak kasus (sukses, tidak ada, input salah, error server) tanpa menulis ulang kodenya.

Satu tes, satu tabel kasus, `t.Run` untuk tiap baris:

```go
func TestGetTask(t *testing.T) {
	store := fakeStore{getFn: func(id int) (Task, error) {
		switch id {
		case 1:
			return Task{ID: 1, Title: "belajar gin"}, nil
		case 2:
			return Task{}, ErrNotFound
		}
		return Task{}, errors.New("koneksi db putus")
	}}
	r := NewRouter(Deps{Tasks: store, APIKey: "rahasia"})

	tests := []struct {
		name   string
		path   string
		status int
		body   string
	}{
		{"ada", "/api/tasks/1", 200, `{"id":1,"title":"belajar gin"}`},
		{"tidak ada", "/api/tasks/2", 404, `{"error":"task tidak ditemukan"}`},
		{"id bukan angka", "/api/tasks/abc", 400, `{"error":"id harus angka"}`},
		{"error store", "/api/tasks/3", 500, `{"error":"terjadi kesalahan"}`},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			w := do(r, http.MethodGet, tc.path, "")
			if w.Code != tc.status {
				t.Errorf("status = %d, mau %d", w.Code, tc.status)
			}
			if w.Body.String() != tc.body {
				t.Errorf("body = %s, mau %s", w.Body, tc.body)
			}
		})
	}
}
```

Hasil `go test -v` (tabelnya sama persis dengan kode di atas):

| Kasus | Request | Status | Body |
| --- | --- | --- | --- |
| ada | `GET /api/tasks/1` | 200 | `{"id":1,"title":"belajar gin"}` |
| tidak ada | `GET /api/tasks/2` | 404 | `{"error":"task tidak ditemukan"}` |
| id bukan angka | `GET /api/tasks/abc` | 400 | `{"error":"id harus angka"}` |
| error store | `GET /api/tasks/3` | 500 | `{"error":"terjadi kesalahan"}` |

Kalau ada kasus yang gagal, pesannya menunjuk baris yang salah. Contoh setelah `id harus angka` diubah jadi `id salah` di tabel:

```text
--- FAIL: TestGetTask (0.00s)
    --- FAIL: TestGetTask/id_bukan_angka (0.00s)
        router_test.go:68: body = {"error":"id harus angka"}, mau {"error":"id salah"}
FAIL
```

Jalankan satu kasus saja dengan `go test -run 'TestGetTask/tidak_ada'`. Spasi di nama kasus diganti `_`.

## Membaca JSON response

**Kegunaan:** body yang urutan field-nya bisa berubah, atau berisi nilai yang tidak bisa diduga (waktu, ID acak), tidak cocok dibandingkan sebagai string.

Cara termudah: `json.Unmarshal` ke struct, lalu bandingkan field yang penting.

```go
func TestCreateTask(t *testing.T) {
	r := NewRouter(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	w := do(r, http.MethodPost, "/api/tasks", `{"title":"tulis tes"}`)
	if w.Code != http.StatusCreated {
		t.Fatalf("status = %d", w.Code)
	}
	var got Task
	if err := json.Unmarshal(w.Body.Bytes(), &got); err != nil {
		t.Fatal(err)
	}
	if got.ID != 99 || got.Title != "tulis tes" {
		t.Errorf("got = %+v", got)
	}

	w = do(r, http.MethodPost, "/api/tasks", `{"title":"a"}`)
	if w.Code != http.StatusBadRequest {
		t.Errorf("status = %d, mau 400", w.Code)
	}
}
```

| Request | Status | Yang dicek |
| --- | --- | --- |
| `POST /api/tasks` `{"title":"tulis tes"}` | 201 | `id` = 99, `title` = `tulis tes` |
| `POST /api/tasks` `{"title":"a"}` | 400 | gagal validasi `min=3` |

Gunakan `t.Fatalf` untuk pengecekan yang kalau gagal membuat sisa tes tidak berarti (status salah, JSON tidak bisa dibaca), dan `t.Errorf` untuk sisanya.

Untuk body yang ingin dibandingkan utuh, `w.Body.String()` sudah cukup, seperti di table-driven test di atas. `c.JSON` tidak menambah baris baru di akhir, jadi tidak perlu `strings.TrimSpace`.

## Menguji middleware

**Kegunaan:** memastikan middleware menolak request yang salah **dan** meneruskan request yang benar, tanpa bergantung pada route aplikasi.

Dua cara:

1. **Lewat router aplikasi.** Mudah, dan sekalian menguji bahwa middleware terpasang di group yang benar.
2. **Sendirian.** Buat router mini berisi satu middleware dan satu handler penanda.

```go
func TestAPIKeyAuth(t *testing.T) {
	r := NewRouter(Deps{Tasks: fakeStore{}, APIKey: "rahasia"})

	req := httptest.NewRequest(http.MethodGet, "/api/tasks/1", nil)
	req.Header.Set("X-API-Key", "salah")
	w := httptest.NewRecorder()
	r.ServeHTTP(w, req)

	if w.Code != http.StatusUnauthorized {
		t.Errorf("status = %d, mau 401", w.Code)
	}
}

// middleware dites sendirian, tanpa router aplikasi
func TestAPIKeyAuthSendiri(t *testing.T) {
	called := false
	r := gin.New()
	r.Use(APIKeyAuth("k"))
	r.GET("/ping", func(c *gin.Context) {
		called = true
		c.Status(http.StatusNoContent)
	})

	w := httptest.NewRecorder()
	r.ServeHTTP(w, httptest.NewRequest("GET", "/ping", nil))
	if w.Code != 401 || called {
		t.Errorf("code=%d called=%v", w.Code, called)
	}

	req := httptest.NewRequest("GET", "/ping", nil)
	req.Header.Set("X-API-Key", "k")
	w = httptest.NewRecorder()
	r.ServeHTTP(w, req)
	if w.Code != 204 || !called {
		t.Errorf("code=%d called=%v", w.Code, called)
	}
}
```

| Request ke `/ping` | Status | `called` |
| --- | --- | --- |
| tanpa header `X-API-Key` | 401 | `false`: handler tidak pernah jalan |
| `X-API-Key: k` | 204 | `true` |

Variabel `called` membuktikan bahwa `AbortWithStatusJSON` + `return` benar-benar menghentikan rantai handler. Penjelasan `Abort` ada di [bab Middleware](#gin--middleware).

## gin.CreateTestContext

**Kegunaan:** menguji satu handler yang berdiri sendiri, tanpa routing, atau menguji fungsi helper yang menerima `*gin.Context`.

`gin.CreateTestContext(w)` mengembalikan `*gin.Context` siap pakai dan engine-nya. Karena tidak ada router yang berjalan, kita mengisi sendiri hal yang biasanya diisi router: `c.Request` dan `c.Params`.

```go
func TestHandlerLangsung(t *testing.T) {
	w := httptest.NewRecorder()
	c, _ := gin.CreateTestContext(w)
	c.Request = httptest.NewRequest("GET", "/api/tasks/1", nil)
	c.Params = gin.Params{{Key: "id", Value: "1"}}

	store := fakeStore{getFn: func(id int) (Task, error) {
		return Task{ID: id, Title: "x"}, nil
	}}
	getTask(store)(c)

	if w.Code != 200 {
		t.Errorf("status = %d", w.Code)
	}
}
```

Ini hanya mungkin karena handler dibuat lewat fungsi yang mengembalikan `gin.HandlerFunc` (`getTask(store)`), jadi bisa dipanggil langsung. Kalau handler memakai `c.Param`, `c.Request`, atau `c.Set`, isi dulu yang dibutuhkan. Yang tidak ikut dijalankan: middleware, urutan route, dan 404/405. Untuk yang itu, pakai `router.ServeHTTP`.

Sebagai aturan: pakai `router.ServeHTTP` untuk hampir semua tes. `CreateTestContext` untuk kasus khusus.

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
--- PASS: TestHandlerLangsung (0.00s)
PASS
```

Perintah yang sering dipakai:

| Perintah | Fungsi |
| --- | --- |
| `go test ./...` | semua tes di semua package |
| `go test -run TestGetTask` | hanya tes yang namanya cocok |
| `go test -race ./...` | mendeteksi data race (penting kalau ada goroutine dan state bersama) |
| `go test -count=1 ./...` | tanpa cache hasil tes |
| `go test -cover ./...` | menampilkan persentase cakupan |

## Ringkasan

| Hal | Cara |
| --- | --- |
| Mode | `gin.SetMode(gin.TestMode)` di `TestMain` |
| Membuat request | `httptest.NewRequest` |
| Menangkap response | `httptest.NewRecorder` |
| Menjalankan | `router.ServeHTTP(w, req)` |
| Router yang bisa dites | `NewRouter(deps)` |
| Dependency | interface kecil + fake di file tes |
| Banyak kasus | table-driven dengan `t.Run` |
| Middleware | lewat router aplikasi, atau router mini sendiri |
| Satu handler | `gin.CreateTestContext` |

**Gampangnya:** pisahkan `NewRouter(deps)` dari `main`, ganti dependency dengan fake, kirim request lewat `httptest` dan `router.ServeHTTP`, lalu cek `w.Code` dan `w.Body` dalam table-driven test.
