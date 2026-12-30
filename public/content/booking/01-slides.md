Di slide ini kita membuat **API Booking Tiket** dari nol sampai menjadi API proper. Contohnya: konser "Konser Senja" dengan 100 kursi, harga tiket 150000. Pembeli memilih nomor kursi, kursinya ditahan 10 menit, lalu dibayar lewat payment gateway. Kita mulai dari versi yang sangat sederhana, lalu memperbaikinya sedikit demi sedikit.

Bedanya dengan [API Toko Online](#dari-nol--slides): di sistem booking, **barangnya terbatas dan diperebutkan**. Seratus orang bisa menekan tombol "pesan" di detik yang sama untuk 10 kursi terakhir. API yang kelihatannya benar saat dicoba sendirian bisa menjual tiket lebih banyak dari kursinya. Sebagian besar slide ini membahas cara mencegah hal itu.

Setiap langkah punya pola yang sama:

1. **Masalah:** apa yang kurang dari versi sebelumnya.
2. **Perubahan:** kode baru, atau `diff`. Di `diff`, baris berawalan `+` adalah baris yang ditambah, dan baris berawalan `-` adalah baris yang dihapus.
3. **Jalankan dan coba:** perintah untuk mengecek, hasil aslinya, dan bagian mana dari hasil itu yang membuktikan kodenya bekerja.
4. **Tapi masih ada kekurangan:** kita coba hal yang belum ditangani, lihat hasilnya, lalu tentukan apa yang ditambah di langkah berikutnya.
5. **Sekarang API kita bisa ...:** ringkasan satu kalimat.

Semua kode di slide ini sudah dijalankan, dan semua hasil yang ditampilkan adalah hasil asli. Kode lengkap tiap langkah ada di folder `examples/booking-dari-nol/step01` sampai `step28` di repo docs ini.

Pindah slide dengan tombol panah, atau tombol ← → di keyboard.

> **Kapan membaca slide ini?** Setelah slide [API Toko Online](#dari-nol--slides). Dasar-dasar yang sudah dibahas di sana (Gin, lapisan handler/service/repository, GORM, goose, Viper, JWT, middleware, Wire) di sini hanya diulang singkat. Yang baru dan dibahas pelan-pelan: transaksi, penguncian baris, kursi yang tidak boleh dobel, waktu tahan, worker, pembayaran yang aman diulang, webhook, dan state machine.

## Kata-kata yang sering muncul

| Istilah | Artinya | Contoh di slide ini |
| --- | --- | --- |
| **event** | acara yang tiketnya dijual | Konser Senja, kuota 100 |
| **quota** | jumlah tiket yang dijual untuk satu event | `"quota":100` |
| **sold** | jumlah tiket yang sudah terjual | `"sold":13` |
| **booking** | satu pesanan: event, nomor kursi, status | booking 7, kursi `[11, 12]` |
| **race condition** | dua request berjalan bersamaan dan saling menimpa, sehingga hasilnya salah | 100 tiket terjual dari kuota 10 |
| **transaksi** | beberapa perintah database yang berhasil semua atau batal semua | simpan booking + kursi |
| **lock** (kunci) | tanda di database: "baris ini sedang dipakai, tunggu" | `SELECT ... FOR UPDATE` |
| **idempotent** | dikirim dua kali hasilnya sama dengan dikirim sekali | tombol bayar diklik dua kali |
| **webhook** | request dari layanan lain ke API kita untuk memberi kabar | "pembayaran 3 berhasil" |

`curl` adalah program di terminal untuk mengirim request. Kita memakainya sebagai client di sepanjang slide ini.

## Peta perjalanan

| Langkah | Yang ditambah | Kenapa |
| --- | --- | --- |
| 1 | Daftar event di memori | titik nol: API Gin paling sederhana |
| 2 | Lapisan + validasi | rapi seperti API Toko Online, input salah ditolak |
| 3 | PostgreSQL + GORM + goose | data tidak hilang saat server mati |
| 4 | Viper + cek config | alamat database dan port tidak ditulis di kode |
| 5 | Booking pertama | pembeli bisa memesan tiket |
| 6 | Transaksi + `FOR UPDATE` | tiket tidak terjual melebihi kuota |
| 7 | Satu `UPDATE` bersyarat | sama aman, lebih sedikit menunggu |
| 8 | Kolom `version` | dua admin tidak saling menimpa saat mengedit event |
| 9 | `CHECK` di database | aturan kuota dijaga database sendiri |
| 10 | Nomor kursi + `UNIQUE` | satu kursi tidak bisa dijual dua kali |
| 11 | Beberapa kursi sekaligus | semua kursi didapat, atau tidak sama sekali |
| 12 | Status `pending` + batas waktu | kursi ditahan selama pembeli membayar |
| 13 | Worker + graceful shutdown | kursi yang tidak dibayar dilepas otomatis |
| 14 | `FOR UPDATE SKIP LOCKED` | dua server tidak melepas kursi yang sama |
| 15 | Bayar (simulasi) | booking bisa menjadi `paid` |
| 16 | `Idempotency-Key` | klik dua kali tidak membayar dua kali |
| 17 | Webhook + tanda tangan HMAC | hasil bayar datang dari payment gateway, tidak bisa dipalsukan |
| 18 | State machine | webhook dobel atau terlambat tidak merusak status |
| 19 | Satu pembayaran aktif | dua tab tidak membuat dua pembayaran |
| 20 | Register, login, JWT | setiap booking punya pemilik |
| 21 | Role admin + pemilik | hanya pemilik yang melihat bookingnya, hanya admin yang mengubah event |
| 22 | Redis cache | detail event cepat, database lebih ringan |
| 23 | Rate limit per user | satu user tidak bisa memborong kursi dengan skrip |
| 24 | Request ID + `slog` + error terpusat | setiap error bisa dilacak di log |
| 25 | Wire + `App` | `main.go` pendek, semua komponen dirakit otomatis |
| 26 | `/healthz` dan `/readyz` | load balancer tahu kapan server siap |
| 27 | Test dengan database sungguhan | perebutan kursi dicek otomatis |
| 28 | Test service dengan repository palsu | aturan bisnis dicek otomatis, cepat, tanpa database |

Yang kamu butuhkan: Go 1.26 ke atas, curl, PostgreSQL (mulai langkah 3), dan Redis (mulai langkah 22). Catatan: output di slide ini memakai port 18080 (API), 15434 (PostgreSQL), dan 16391 (Redis), karena percobaannya dijalankan di server terpisah. Di komputermu, pakai port bawaan 8080, 5432, dan 6379 seperti di `config.yaml`.

## Langkah 1: daftar event di memori

Di langkah ini kamu akan membuat API yang menampilkan daftar event dan menambah event baru.

**Kegunaan:** titik awal yang paling sederhana. Semua di satu file `main.go`, datanya di memori. Kalau Gin masih asing, baca dulu langkah 1 sampai 4 di [API Toko Online](#dari-nol--slides) atau [Golang Gin: Pengantar](#gin--pengantar).

```bash
mkdir booking && cd booking
go mod init booking
go get github.com/gin-gonic/gin
```

```go
package main

import (
	"net/http"
	"strconv"
	"sync"
	"time"

	"github.com/gin-gonic/gin"
)

// Event: satu acara, misalnya konser, dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
}

var (
	mu     sync.Mutex // menjaga events dan nextID
	nextID int64      = 3
	events            = []Event{
		{ID: 1, Name: "Konser Senja", StartsAt: time.Date(2027, 3, 1, 19, 0, 0, 0, time.UTC), Price: 150000, Quota: 100},
		{ID: 2, Name: "Stand Up Malam", StartsAt: time.Date(2027, 3, 8, 20, 0, 0, 0, time.UTC), Price: 75000, Quota: 50},
	}
)
```

- `Event` adalah data satu acara. Tag `json:"starts_at"` menentukan nama field di JSON.
- `Quota` adalah jumlah tiket yang dijual. Angka inilah yang nanti diperebutkan.
- `mu` (mutex) menjaga slice `events` supaya dua request tidak menulisnya bersamaan.

## Langkah 1: route

```go
func main() {
	r := gin.Default()

	r.GET("/events", func(c *gin.Context) {
		mu.Lock()
		defer mu.Unlock()
		c.JSON(http.StatusOK, events)
	})

	r.GET("/events/:id", func(c *gin.Context) {
		id, _ := strconv.ParseInt(c.Param("id"), 10, 64)
		mu.Lock()
		defer mu.Unlock()
		for _, e := range events {
			if e.ID == id {
				c.JSON(http.StatusOK, e)
				return
			}
		}
		c.JSON(http.StatusNotFound, gin.H{"error": "event not found"})
	})

	r.POST("/events", func(c *gin.Context) {
		var e Event
		if err := c.ShouldBindJSON(&e); err != nil {
			c.JSON(http.StatusBadRequest, gin.H{"error": "invalid JSON"})
			return
		}
		mu.Lock()
		defer mu.Unlock()
		e.ID = nextID
		nextID++
		events = append(events, e)
		c.JSON(http.StatusCreated, e)
	})

	r.Run(":8080")
}
```

- `GET /events` mengirim semua event. `GET /events/:id` mencari satu event, atau menjawab 404.
- `POST /events` membaca JSON dari body dengan `c.ShouldBindJSON`, memberi id, lalu menyimpannya.

## Langkah 1: jalankan dan coba

```bash
go run .
curl -i localhost:8080/events/2
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 92

{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00Z","price":75000,"quota":50}
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /events` | 200 | `[{"id":1,"name":"Konser Senja",...},{"id":2,"name":"Stand Up Malam",...}]` |
| `GET /events/9` | 404 | `{"error":"event not found"}` |

`200 OK` dan JSON event nomor 2 membuktikan route dan pencariannya bekerja.

## Langkah 1: tapi masih ada kekurangan

Kita coba kirim event yang jelas salah: kuota minus, lalu event yang hampir kosong.

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` `{"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":-5}` | 201 | `{"id":3,"name":"Teater Anak",...,"quota":-5}` |
| `POST /events` `{"price":-1}` | 201 | `{"id":4,"name":"","starts_at":"0001-01-01T00:00:00Z","price":-1,"quota":0}` |

Keduanya **diterima** dengan `201`. Sekarang ada event dengan kuota `-5`, dan event tanpa nama dengan harga `-1`. Tidak ada yang memeriksa input.

Kekurangan kedua: semua kode di satu file. Begitu booking dan pembayaran ditambah, `main.go` akan sangat panjang.

Di langkah 2 kita menambah validasi dan memecah kode menjadi lapisan, seperti di API Toko Online.

**Sekarang API kita bisa** menampilkan dan menambah event.

## Langkah 2: lapisan dan validasi

Di langkah ini kamu akan memecah `main.go` menjadi lapisan, dan menolak input yang salah.

**Masalah:** event dengan kuota `-5` diterima, dan semua kode menumpuk di satu file.

Susunan foldernya sama dengan [API Toko Online](#dari-nol--slides) (langkah 5 sampai 8 di sana):

```text
booking/
├── cmd/api/main.go            merakit semuanya, lalu menyalakan server
└── internal/
    ├── model/event.go         bentuk data + aturan input
    ├── repository/            menyimpan dan membaca data
    ├── service/event.go       aturan bisnis
    └── handler/               HTTP: membaca request, menulis response
```

```go
package model

import (
	"errors"
	"time"
)

// Event: satu acara dengan jumlah tiket terbatas (Quota)
type Event struct {
	ID       int64     `json:"id"`
	Name     string    `json:"name"`
	StartsAt time.Time `json:"starts_at"`
	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
	Quota    int       `json:"quota"` // jumlah tiket yang dijual
}

// EventInput: field yang boleh dikirim client, lengkap dengan aturannya
type EventInput struct {
	Name     string    `json:"name" binding:"required,max=100"`
	StartsAt time.Time `json:"starts_at" binding:"required"`
	Price    int64     `json:"price" binding:"gte=0"`
	Quota    int       `json:"quota" binding:"required,gt=0,lte=100000"`
}

var ErrNotFound = errors.New("not found")
```

- `Event` adalah data yang disimpan. `EventInput` hanya berisi field yang boleh dikirim client, lengkap dengan aturannya di tag `binding`.
- `required` artinya wajib diisi, `gt=0` lebih dari 0, `gte=0` 0 atau lebih, `lte=100000` paling banyak 100000, `max=100` paling banyak 100 huruf. Daftar lengkapnya ada di [Validasi Gin: Tag Bawaan](#gin-validation--tag-bawaan).

## Langkah 2: repository dan service

```go
package repository

import (
	"context"

	"booking/internal/model"
)

// EventRepository: semua cara menyimpan dan membaca event.
// Service hanya kenal interface ini, tidak peduli datanya di memori atau di database.
type EventRepository interface {
	List(ctx context.Context) ([]model.Event, error)
	Get(ctx context.Context, id int64) (model.Event, error)
	Create(ctx context.Context, e *model.Event) error
	Update(ctx context.Context, e *model.Event) error
}
```

Interface `EventRepository` adalah daftar kemampuan penyimpanan. Untuk sekarang yang memenuhinya adalah `Memory` (slice di memori, file `memory.go`). Di langkah 3 kita menggantinya dengan PostgreSQL tanpa mengubah service.

```go
// EventService: aturan bisnis event. Tidak tahu apa-apa soal HTTP.
type EventService struct {
	repo repository.EventRepository
}

func NewEventService(repo repository.EventRepository) *EventService {
	return &EventService{repo: repo}
}

func (s *EventService) List(ctx context.Context) ([]model.Event, error) {
	return s.repo.List(ctx)
}

func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
	return s.repo.Get(ctx, id)
}

func (s *EventService) Create(ctx context.Context, in model.EventInput) (model.Event, error) {
	e := model.Event{Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Create(ctx, &e)
	return e, err
}

func (s *EventService) Update(ctx context.Context, id int64, in model.EventInput) (model.Event, error) {
	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota}
	err := s.repo.Update(ctx, &e)
	return e, err
}
```

Service merapikan nama dengan `strings.TrimSpace` dan tidak tahu apa-apa soal HTTP.

## Langkah 2: satu bentuk error

```go
// writeError: semua error memakai bentuk yang sama {"error": {"code", "message"}}
func writeError(c *gin.Context, status int, code, message string) {
	c.JSON(status, gin.H{"error": gin.H{"code": code, "message": message}})
}

// failBind: JSON rusak atau input gagal validasi -> 400
func failBind(c *gin.Context, err error) {
	var ve validator.ValidationErrors
	if !errors.As(err, &ve) {
		writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
		return
	}
	fields := gin.H{}
	for _, fe := range ve {
		rule := fe.Tag() // contoh: "required", atau "gt" + "=0"
		if fe.Param() != "" {
			rule += "=" + fe.Param()
		}
		fields[fe.Field()] = rule
	}
	c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
		"code": "validation_failed", "message": "input is not valid", "fields": fields,
	}})
}

// fail: error dari service -> status HTTP. Satu tempat untuk semua handler.
func fail(c *gin.Context, err error) {
	switch {
	case errors.Is(err, model.ErrNotFound):
		writeError(c, http.StatusNotFound, "not_found", "not found")
	default:
		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}

// parseID membaca :id dari path. Kalau bukan angka, langsung menjawab 400.
func parseID(c *gin.Context) (int64, bool) {
	id, err := strconv.ParseInt(c.Param("id"), 10, 64)
	if err != nil || id < 1 {
		writeError(c, http.StatusBadRequest, "bad_request", "id must be a positive number")
		return 0, false
	}
	return id, true
}
```

- Semua error dikirim dengan bentuk yang sama: `{"error":{"code":"...","message":"..."}}`. Client cukup membaca `code`.
- `failBind` mengubah error validasi menjadi daftar field yang salah, misalnya `{"quota":"gt=0"}`.
- `fail` menerjemahkan error dari service menjadi status HTTP. Error yang tidak dikenal menjadi 500, dan detailnya hanya ditulis ke log.

Handler-nya (`internal/handler/event.go`) hanya membaca input, memanggil service, lalu memanggil `c.JSON`, `failBind`, atau `fail`.

## Langkah 2: jalankan dan coba

```bash
go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` kuota `-5` | 400 | `{"error":{"code":"validation_failed","fields":{"quota":"gt=0"},"message":"input is not valid"}}` |
| `POST /events` `{"price":-1}` | 400 | `{"error":{"code":"validation_failed","fields":{"name":"required","price":"gte=0","quota":"required","starts_at":"required"},"message":"input is not valid"}}` |
| `POST /events` body `{rusak` | 400 | `{"error":{"code":"bad_request","message":"invalid JSON body"}}` |
| `POST /events` Teater Anak, kuota 40 | 201 | `{"id":3,"name":"Teater Anak","starts_at":"2027-04-01T10:00:00Z","price":50000,"quota":40}` |
| `PUT /events/3` harga 60000 | 200 | `{"id":3,...,"price":60000,"quota":40}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |
| `GET /events/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

Dua baris pertama adalah buktinya: event yang salah sekarang ditolak dengan `400`, dan `fields` menyebut setiap field yang salah beserta aturannya.

## Langkah 2: tapi masih ada kekurangan

Matikan server dengan Ctrl+C, nyalakan lagi, lalu cari event "Teater Anak" yang baru saja dibuat:

```bash
curl localhost:8080/events/3
```

```text
{"error":{"code":"not_found","message":"not found"}}
```

**Event nomor 3 hilang.** Datanya hanya di memori, jadi ikut hilang saat server mati. Untuk sistem booking ini fatal: pesanan pembeli juga akan hilang.

Di langkah 3 kita menyimpan data di **PostgreSQL**.

**Sekarang API kita bisa** menolak input yang salah dengan pesan yang jelas, dan kodenya tersusun per lapisan.

## Langkah 3: PostgreSQL, GORM, dan goose

Di langkah ini kamu akan menyimpan event di PostgreSQL.

**Masalah:** data hilang setiap server mati.

Alatnya sama dengan API Toko Online (langkah 9 dan 10 di sana): **GORM** untuk membaca dan menulis tabel dari Go, dan **goose** untuk membuat tabel lewat file migration. Penjelasan lengkapnya ada di [GORM: Koneksi](#gorm--koneksi).

```bash
go get gorm.io/gorm gorm.io/driver/postgres github.com/pressly/goose/v3
```

Migration pertama, `internal/migrations/00001_create_events.sql`:

```sql
-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
```

- `-- +goose Up` adalah perintah untuk membuat tabel. `-- +goose Down` untuk membatalkannya.
- `BIGSERIAL` membuat id otomatis 1, 2, 3, dan seterusnya. `TIMESTAMPTZ` menyimpan waktu beserta zona waktunya.

## Langkah 3: repository GORM

`memory.go` dihapus. `internal/repository/event.go` sekarang berisi interface yang sama, ditambah `EventGorm`:

```go
// EventGorm menyimpan event di PostgreSQL lewat GORM
type EventGorm struct {
	db *gorm.DB
}

func NewEventGorm(db *gorm.DB) *EventGorm {
	return &EventGorm{db: db}
}

func (r *EventGorm) List(ctx context.Context) ([]model.Event, error) {
	var events []model.Event
	err := r.db.WithContext(ctx).Order("id").Find(&events).Error
	return events, err
}

func (r *EventGorm) Get(ctx context.Context, id int64) (model.Event, error) {
	var e model.Event
	err := r.db.WithContext(ctx).First(&e, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return e, model.ErrNotFound
	}
	return e, err
}

func (r *EventGorm) Create(ctx context.Context, e *model.Event) error {
	return r.db.WithContext(ctx).Create(e).Error
}

func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(&model.Event{ID: e.ID}).
		Select("name", "starts_at", "price", "quota").Updates(e)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

- `First(&e, id)` mencari satu baris. Kalau tidak ada, GORM mengembalikan `gorm.ErrRecordNotFound`, yang kita ubah menjadi `model.ErrNotFound` (service tidak perlu tahu soal GORM).
- `Select(...).Updates(e)` hanya mengubah empat kolom itu. `RowsAffected == 0` artinya id-nya tidak ada.

## Langkah 3: menjalankan migration saat start

```go
//go:embed *.sql
var files embed.FS // semua file .sql di folder ini ikut masuk ke dalam program

// Up menjalankan migration yang belum pernah dijalankan, urut dari nomor terkecil.
// goose mencatat yang sudah jalan di tabel goose_db_version.
func Up(ctx context.Context, db *sql.DB) error {
	// kunci di PostgreSQL: kalau dua server start bersamaan, hanya satu yang migrate
	locker, err := lock.NewPostgresSessionLocker()
	if err != nil {
		return err
	}
	p, err := goose.NewProvider(goose.DialectPostgres, db, files, goose.WithSessionLocker(locker))
	if err != nil {
		return err
	}
	results, err := p.Up(ctx)
	for _, r := range results {
		log.Printf("migrate: %s", r) // contoh: OK up 00001_create_events.sql (5.1ms)
	}
	return err
}
```

- `//go:embed *.sql` memasukkan semua file `.sql` ke dalam program, jadi server tidak butuh folder migration saat dijalankan.
- `NewPostgresSessionLocker` mengunci migration: kalau dua server start bersamaan, hanya satu yang menjalankannya.

## Langkah 3: main.go

```go
func main() {
	dsn := os.Getenv("DATABASE_URL")
	if dsn == "" {
		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
	})
	if err != nil {
		log.Fatalf("open database: %v", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		log.Fatalf("database: %v", err)
	}
	sqlDB.SetMaxOpenConns(20) // paling banyak 20 koneksi ke PostgreSQL sekaligus
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		log.Fatalf("migrate: %v", err)
	}

	events := handler.NewEventHandler(service.NewEventService(repository.NewEventGorm(db)))

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	r.Run(":8080")
}
```

- `TranslateError: true` membuat error PostgreSQL bisa dicek dengan `errors.Is`, misalnya `gorm.ErrDuplicatedKey`. Ini penting mulai langkah 10.
- `SetMaxOpenConns(20)`: paling banyak 20 koneksi ke PostgreSQL. Penjelasannya ada di API Toko Online langkah 12.

## Langkah 3: jalankan dan coba

```bash
export DATABASE_URL="postgres://booking:booking@127.0.0.1:15434/booking?sslmode=disable"
go run ./cmd/api
```

Baris pertama di log menunjukkan migration berjalan:

```text
2026/12/29 15:12:34 migrate: OK    up 00001_create_events.sql (13.09ms)
```

Setelah membuat dua event, server dimatikan lalu dinyalakan lagi. `GET /events` masih menjawab:

```text
[{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100},{"id":2,"name":"Stand Up Malam","starts_at":"2027-03-08T20:00:00+07:00","price":75000,"quota":50}]
```

Data selamat setelah restart. (Jam `+07:00`: PostgreSQL di percobaan ini memakai zona waktu Asia/Jakarta.)

## Langkah 3: tapi masih ada kekurangan

Alamat database masih ditulis di kode (`localhost:5432` sebagai cadangan), begitu juga port `:8080`. Lalu coba nyalakan server kedua saat yang pertama masih jalan:

```text
[GIN-debug] Listening and serving HTTP on :18080
[GIN-debug] [ERROR] listen tcp :18080: bind: address already in use
```

Server kedua gagal, tapi program **selesai dengan exit code 0**, kode untuk "berhasil". Penyebabnya: error dari `r.Run(...)` tidak pernah dicek. Skrip deploy akan mengira server sudah jalan.

Di langkah 4 kita pindahkan pengaturan ke file config, memeriksanya saat start, dan mengecek error `r.Run`.

**Sekarang API kita bisa** menyimpan event di PostgreSQL, dan tabelnya dibuat otomatis oleh migration.

## Langkah 4: config dengan Viper

Di langkah ini kamu akan membaca alamat server dan database dari `config.yaml`, yang bisa ditimpa dengan environment variable.

**Masalah:** pengaturan ditulis di kode, dan server yang gagal start tidak memberi tanda.

Caranya sama dengan API Toko Online langkah 14 dan 15. Penjelasan lengkap Viper ada di [Viper: Pengantar](#viper--pengantar).

```yaml
server:
  addr: ":8080"
database:
  dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
  max_open_conns: 20 # paling banyak 20 koneksi ke PostgreSQL sekaligus
```

```go
// Load membaca file config, lalu env APP_... menimpa nilai yang sama.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // semua env diawali APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, fmt.Errorf("invalid config:\n%w", err) // server tidak jalan dengan config yang salah
	}
	return &cfg, nil
}

// Validate memeriksa setiap nilai. Semua kesalahan dikumpulkan dulu,
// supaya bisa diperbaiki sekaligus, bukan satu per satu.
func (c *Config) Validate() error {
	var errs []error
	check := func(ok bool, format string, args ...any) {
		if !ok {
			errs = append(errs, fmt.Errorf(format, args...))
		}
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```

- `SetEnvPrefix("APP")` + `AutomaticEnv()`: env `APP_SERVER_ADDR` menimpa `server.addr`, `APP_DATABASE_DSN` menimpa `database.dsn`.
- `Validate` mengumpulkan **semua** kesalahan dengan `errors.Join`, supaya bisa diperbaiki sekaligus.

## Langkah 4: main.go

```diff
 
 func main() {
-	dsn := os.Getenv("DATABASE_URL")
-	if dsn == "" {
-		dsn = "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
+	cfg, err := config.Load("config.yaml")
+	if err != nil {
+		log.Fatalf("config: %v", err)
 	}
-	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
+	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
 		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
 	})
@@ ... @@
 		log.Fatalf("database: %v", err)
 	}
-	sqlDB.SetMaxOpenConns(20) // paling banyak 20 koneksi ke PostgreSQL sekaligus
+	sqlDB.SetMaxOpenConns(cfg.Database.MaxOpenConns)
 	if err := migrations.Up(context.Background(), sqlDB); err != nil {
 		log.Fatalf("migrate: %v", err)
@@ ... @@
 	r := gin.Default()
 	events.Register(r)
-	r.Run(":8080")
+	if err := r.Run(cfg.Server.Addr); err != nil {
+		log.Fatalf("listen: %v", err) // contoh: port sudah dipakai program lain
+	}
 }
```

`r.Run` sekarang dicek. Kalau gagal, `log.Fatalf` menulis errornya lalu keluar dengan exit code 1.

## Langkah 4: jalankan dan coba

Server kedua di port yang sudah dipakai:

```text
2026/12/29 15:13:37 listen: listen tcp :18080: bind: address already in use
exit=1
```

Config yang salah (`addr: ""` di `config.yaml`, dan `APP_DATABASE_MAX_OPEN_CONNS=0`):

```text
2026/12/29 15:13:37 config: invalid config:
server.addr is required
database.max_open_conns must be at least 1 (got 0)
exit=1
```

Kedua kesalahan muncul bersamaan, dan server menolak jalan. Dengan `APP_SERVER_ADDR=:19090`, server jalan di port 19090 tanpa mengubah file:

```text
[GIN-debug] Listening and serving HTTP on :19090
```

## Langkah 4: tapi masih ada kekurangan

API kita sudah rapi, tapi belum bisa dipakai untuk tujuan utamanya. Coba memesan tiket:

```bash
curl -i -X POST localhost:8080/events/1/bookings
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 18

404 page not found
```

Belum ada route untuk memesan. Di langkah 5 kita membuat booking pertama.

**Sekarang API kita bisa** membaca pengaturan dari `config.yaml` dan env, dan menolak jalan kalau config-nya salah.

## Langkah 5: booking pertama

Di langkah ini kamu akan membuat `POST /events/:id/bookings`: memesan beberapa tiket untuk satu event.

**Masalah:** event sudah ada, tapi belum ada yang bisa memesan.

**Kegunaan:** inilah inti sistem booking. Kita mulai dengan cara yang paling mudah dipikirkan: baca sisa tiket, cek, lalu simpan.

Migration baru, `00002_create_bookings.sql`. Event mendapat kolom `sold` (tiket terjual), dan ada tabel `bookings`:

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN sold INTEGER NOT NULL DEFAULT 0;

CREATE TABLE bookings (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT      NOT NULL REFERENCES events (id),
    quantity   INTEGER     NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE bookings;
ALTER TABLE events DROP COLUMN sold;
```

`REFERENCES events (id)` adalah **foreign key**: booking hanya bisa menunjuk event yang benar-benar ada.

```go
package model

import (
	"errors"
	"time"
)

// Booking: satu pesanan tiket untuk satu event
type Booking struct {
	ID        int64     `json:"id"`
	EventID   int64     `json:"event_id"`
	Quantity  int       `json:"quantity"` // jumlah tiket di pesanan ini
	CreatedAt time.Time `json:"created_at"`
}

// BookingInput: yang dikirim client saat memesan
type BookingInput struct {
	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
}

var ErrSoldOut = errors.New("not enough tickets left")
```

Satu pesanan paling banyak 10 tiket (`lte=10`).

## Langkah 5: service Book

```go
// Book: versi paling sederhana. Baca sisa tiket, cek, lalu simpan.
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	// 1. baca event: berapa kuota dan berapa yang sudah terjual
	e, err := s.events.Get(ctx, eventID)
	if err != nil {
		return model.Booking{}, err
	}
	// 2. cek: masih cukup?
	if e.Sold+in.Quantity > e.Quota {
		return model.Booking{}, model.ErrSoldOut
	}
	// 3. simpan booking
	b := model.Booking{EventID: eventID, Quantity: in.Quantity}
	if err := s.bookings.Create(ctx, &b); err != nil {
		return model.Booking{}, err
	}
	// 4. tulis jumlah terjual yang baru
	if err := s.events.SetSold(ctx, eventID, e.Sold+in.Quantity); err != nil {
		return model.Booking{}, err
	}
	return b, nil
}
```

Empat langkah yang masuk akal: baca event, cek sisa tiket, simpan booking, tulis `sold` yang baru. `SetSold` adalah method baru di `EventRepository` (satu `UPDATE events SET sold = ?`), dan `BookingRepository.Create` menyimpan satu baris booking.

Handler-nya (`internal/handler/booking.go`) sama seperti handler event: `parseID`, `ShouldBindJSON`, panggil service, lalu `201`. Di `fail`, error baru diberi status:

```diff
 	case errors.Is(err, model.ErrNotFound):
 		writeError(c, http.StatusNotFound, "not_found", "not found")
+	case errors.Is(err, model.ErrSoldOut):
+		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
 	default:
 		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
```

**409 Conflict** artinya request-nya benar, tapi bertabrakan dengan keadaan data saat ini (tiketnya sudah habis).

## Langkah 5: jalankan dan coba

Event "Promo Kilat" punya kuota 10. Kita pesan 8, lalu 3, lalu 2, lalu 1:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/3/bookings` `{"quantity":8}` | 201 | `{"id":3,"event_id":3,"quantity":8,...}` |
| `POST /events/3/bookings` `{"quantity":3}` | 409 | `{"error":{"code":"sold_out","message":"not enough tickets left"}}` |
| `POST /events/3/bookings` `{"quantity":2}` | 201 | `{"id":4,"event_id":3,"quantity":2,...}` |
| `POST /events/3/bookings` `{"quantity":1}` | 409 | `{"error":{"code":"sold_out",...}}` |
| `GET /events/3` | 200 | `{"id":3,"name":"Promo Kilat",...,"quota":10,"sold":10}` |
| `POST /events/2/bookings` `{"quantity":0}` | 400 | `{"error":{"code":"validation_failed","fields":{"quantity":"required"},...}}` |
| `POST /events/2/bookings` `{"quantity":49}` | 400 | `{"error":{"code":"validation_failed","fields":{"quantity":"lte=10"},...}}` |
| `POST /events/9/bookings` `{"quantity":1}` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

8 + 2 = 10 tiket terjual, dan sisanya ditolak. `{"quantity":0}` dijawab `required`, bukan `gt=0`: untuk validator, angka 0 sama dengan "tidak diisi". Kalau dicoba satu per satu, semuanya benar.

## Langkah 5: tapi masih ada kekurangan

Di dunia nyata, pembeli tidak datang satu per satu. Kita buat event "Flash Sale" berkuota 10 (id 4), lalu mengirim **100 request bersamaan**, masing-masing memesan 1 tiket. Tanda `&` menjalankan curl di belakang, jadi seratus curl berjalan sekaligus:

```bash
{ for i in $(seq 100); do
    curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
      -H 'Content-Type: application/json' -d '{"quantity":1}' &
  done; wait; } | sort | uniq -c
```

```text
    100 201
```

**Seratus request mendapat `201`.** Cek database:

```text
 bookings | tickets
----------+---------
      100 |     100

 quota | sold
-------+------
    10 |    2
```

Ada 100 booking untuk event yang hanya punya 10 kursi, dan kolom `sold` bahkan hanya `2`. Ini disebut **race condition**. Kalau ini konser sungguhan, 90 orang datang tanpa kursi.

## Langkah 5: kenapa bisa terjadi?

```anim
{
  "title": "Dua request membaca sisa tiket yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "PostgreSQL", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ra", "label": "baca: sold 9"},
    {"from": "b", "to": "db", "id": "rb", "label": "baca: sold 9"},
    {"from": "a", "to": "db", "id": "wa", "label": "booking + sold = 10"},
    {"from": "b", "to": "db", "id": "wb", "label": "booking + sold = 10"},
    {"from": "db", "to": "db", "id": "res", "label": "2 booking, sold 10"}
  ],
  "steps": [
    {"nodes": ["a", "b"], "text": "Gin menjalankan setiap request di goroutine sendiri, jadi A dan B berjalan bersamaan."},
    {"nodes": ["a", "db"], "edges": ["ra"], "token": {"edge": "ra", "label": "A"}, "text": "A membaca event: kuota 10, terjual 9. Masih ada 1, jadi lolos pengecekan."},
    {"nodes": ["b", "db"], "edges": ["rb"], "token": {"edge": "rb", "label": "B"}, "text": "B membaca event sebelum A sempat menulis: juga terjual 9, juga lolos."},
    {"nodes": ["a", "db"], "edges": ["wa"], "token": {"edge": "wa", "label": "A"}, "text": "A menyimpan booking dan menulis sold = 9 + 1 = 10."},
    {"nodes": ["b", "db"], "edges": ["wb"], "token": {"edge": "wb", "label": "B"}, "text": "B juga menyimpan booking dan menulis sold = 10, menimpa tulisan A."},
    {"nodes": ["db"], "edges": ["res"], "text": "Hasilnya 2 booking untuk 1 kursi terakhir, dan sold hanya naik 1. Dengan 100 request, celah ini terjadi berkali-kali."}
  ]
}
```

Masalahnya ada di **celah antara membaca dan menulis**. Selama celah itu, request lain bisa membaca angka yang sama. Di langkah 6 kita menutup celah itu dengan **transaksi** dan **kunci baris**.

**Sekarang API kita bisa** menerima pesanan tiket, asalkan pembelinya datang satu per satu.

## Langkah 6: transaksi dan SELECT ... FOR UPDATE

Di langkah ini kamu akan membuat baca, cek, dan tulis menjadi satu kesatuan yang tidak bisa diselip request lain.

**Masalah:** 100 request bersamaan mendapat 100 booking untuk 10 kursi.

**Kegunaan:** dua alat dari PostgreSQL:

- **Transaksi** (`BEGIN ... COMMIT`): beberapa perintah dianggap satu. Kalau ada yang gagal, semuanya dibatalkan (**ROLLBACK**).
- **`SELECT ... FOR UPDATE`**: membaca baris sambil **menguncinya**. Transaksi lain yang ingin mengunci baris yang sama harus menunggu sampai kita COMMIT atau ROLLBACK.

Seperti antrean satu kasir: siapa pun yang memegang baris event, yang lain menunggu di belakangnya. Penjelasan lengkapnya ada di [PostgreSQL: Transaction & Lock](#postgresql--transaction-lock) dan [GORM: Transaction](#gorm--transaction).

## Langkah 6: Book di repository

Karena transaksi adalah urusan database, `Book` pindah ke repository:

```go
// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan qty tiket untuk satu event: cek sisa tiket dan simpan, dalam satu transaksi
	Book(ctx context.Context, eventID int64, qty int) (model.Booking, error)
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

// Book: semua langkah di dalam SATU transaksi, dan baris event dikunci dulu.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. SELECT ... FOR UPDATE: kunci baris event ini.
		//    Request lain untuk event yang sama menunggu di sini sampai transaksi kita selesai.
		var e model.Event
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&e, eventID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// 2. cek: masih cukup? (angka sold pasti terbaru, karena barisnya kita kunci)
		if e.Sold+qty > e.Quota {
			return model.ErrSoldOut // return error = ROLLBACK
		}
		// 3. simpan booking
		b = model.Booking{EventID: eventID, Quantity: qty}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 4. tulis jumlah terjual yang baru
		return tx.Model(&e).Update("sold", e.Sold+qty).Error // return nil = COMMIT, kunci dilepas
	})
	return b, err
}
```

- `Transaction(func(tx) error)`: GORM membuka transaksi. Fungsi mengembalikan `nil` = COMMIT, mengembalikan error = ROLLBACK. Semua perintah di dalamnya harus memakai `tx`, bukan `r.db`.
- `clause.Locking{Strength: "UPDATE"}` menambahkan `FOR UPDATE` di akhir `SELECT`.
- `SetSold` di `EventRepository` dihapus, karena sekarang ditulis di dalam transaksi.

## Langkah 6: service jadi pendek

```go
// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
}

func NewBookingService(bookings repository.BookingRepository) *BookingService {
	return &BookingService{bookings: bookings}
}

// Book: cek dan simpan sekarang terjadi di repository, di dalam satu transaksi
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	return s.bookings.Book(ctx, eventID, in.Quantity)
}
```

Service tidak lagi membaca event sendiri. Pengecekan dan penyimpanan harus terjadi di dalam transaksi yang sama, dan transaksi ada di repository.

```anim
{
  "title": "FOR UPDATE membuat request kedua menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "request A"},
    {"id": "db", "label": "baris event", "sub": "sold = 9"},
    {"id": "b", "label": "request B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "la", "label": "FOR UPDATE: dapat"},
    {"from": "b", "to": "db", "id": "lb", "label": "FOR UPDATE: tunggu"},
    {"from": "a", "to": "db", "id": "ca", "label": "sold = 10, COMMIT"},
    {"from": "db", "to": "b", "id": "gb", "label": "baca: sold 10", "dashed": true},
    {"from": "b", "to": "b", "id": "no", "label": "409 sold_out"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["la"], "token": {"edge": "la", "label": "A"}, "text": "A membuka transaksi dan mengunci baris event dengan FOR UPDATE. Terbaca: terjual 9."},
    {"nodes": ["b", "db"], "edges": ["lb"], "token": {"edge": "lb", "label": "B"}, "text": "B ingin mengunci baris yang sama. PostgreSQL menyuruhnya menunggu."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A menyimpan booking, menulis sold = 10, lalu COMMIT. Kuncinya dilepas."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "10"}, "text": "Baru sekarang B mendapat kunci, dan membaca angka terbaru: terjual 10."},
    {"nodes": ["b"], "edges": ["no"], "text": "Tidak ada sisa, jadi B ROLLBACK dan client-nya menerima 409 sold_out."}
  ]
}
```

## Langkah 6: jalankan dan coba

Percobaan yang sama: event baru berkuota 10 (id 5), 100 request bersamaan.

```text
     10 201
     90 409
```

```text
 bookings | tickets
----------+---------
       10 |      10
```

Tepat 10 berhasil, 90 mendapat `409 sold_out`, dan `GET /events/5` menunjukkan `"quota":10,"sold":10`. Tidak ada lagi tiket yang terjual melebihi kuota.

Ini log PostgreSQL untuk satu booking (dengan `log_statement = all`), urutannya persis seperti kode kita:

```text
statement: begin
SELECT * FROM "events" WHERE "events"."id" = $1 ORDER BY "events"."id" LIMIT $2 FOR UPDATE
INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
UPDATE "events" SET "sold"=$1 WHERE "id" = $2
statement: commit
```

## Langkah 6: tapi masih ada kekurangan

Kode ini **sudah benar**. Kekurangannya soal kecepatan: kunci dipegang sejak `SELECT ... FOR UPDATE` sampai `COMMIT`, yaitu **empat perintah**, dan setiap perintah adalah satu kali bolak-balik antara aplikasi dan database. Selama itu, semua pembeli event yang sama menunggu.

Di komputer yang sama, bolak-balik itu hampir tanpa jeda. Di production, aplikasi dan database biasanya di mesin berbeda, dan setiap bolak-balik memakan waktu. Kita mengukurnya dengan `pgbench` (alat ukur bawaan PostgreSQL): 20 client memesan event yang sama selama 8 detik, lewat proxy yang menambah jeda 0,5 ms setiap arah, seperti jaringan:

| Cara | Transaksi per detik | Rata-rata waktu |
| --- | --- | --- |
| `SELECT ... FOR UPDATE` lalu `UPDATE` | 87 | 230 ms |

Di langkah 7 kita coba cara yang lebih sedikit bolak-baliknya, lalu membandingkannya.

**Sekarang API kita bisa** menjual tiket tanpa melebihi kuota, walaupun 100 pembeli memesan di detik yang sama.

## Langkah 7: satu UPDATE yang mengecek dan menambah

Di langkah ini kamu akan menggabungkan "cek sisa tiket" dan "tambah sold" menjadi satu perintah SQL.

**Masalah:** kunci baris dipegang selama empat kali bolak-balik ke database.

**Kegunaan:** PostgreSQL bisa mengecek syarat dan mengubah baris dalam **satu perintah**:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 4 AND sold + 1 <= quota;
```

Kalau tiketnya cukup, barisnya berubah (1 baris). Kalau tidak cukup, tidak ada baris yang berubah (0 baris). Selama perintah itu berjalan, PostgreSQL mengunci barisnya sendiri, jadi tidak ada celah di antara cek dan tulis. Perintah seperti ini disebut **atomik**: terjadi seluruhnya, atau tidak sama sekali.

## Langkah 7: Book versi baru

```go
// Book: satu UPDATE yang mengecek dan menambah sekaligus, lalu simpan booking.
func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
		//    PostgreSQL mengecek dan menambah dalam satu perintah, jadi tidak ada celah di antaranya.
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota", eventID, qty).
			Update("sold", gorm.Expr("sold + ?", qty))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // tidak ada baris yang berubah: event tidak ada, atau tiket kurang
			return r.whyNot(tx, eventID)
		}
		// 2. simpan booking; kalau gagal, UPDATE di atas ikut dibatalkan (ROLLBACK)
		b = model.Booking{EventID: eventID, Quantity: qty}
		return tx.Create(&b).Error
	})
	return b, err
}

// whyNot membedakan "event tidak ada" (404) dan "tiket habis" (409)
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64) error {
	var n int64
	if err := tx.Model(&model.Event{}).Where("id = ?", eventID).Count(&n).Error; err != nil {
		return err
	}
	if n == 0 {
		return model.ErrNotFound
	}
	return model.ErrSoldOut
}
```

- `gorm.Expr("sold + ?", qty)` membuat SQL `sold = sold + 1`. PostgreSQL menghitungnya dari angka terbaru di tabel, bukan dari angka yang dibaca Go sebelumnya.
- `RowsAffected == 0`: tidak ada baris yang berubah. `whyNot` menghitung apakah event-nya ada, untuk membedakan 404 dan 409.
- Masih di dalam transaksi: kalau `INSERT` booking gagal, `UPDATE` sold ikut dibatalkan.

## Langkah 7: jalankan dan coba

Percobaan 100 request bersamaan (event baru berkuota 10, id 18):

```text
     10 201
     90 409
```

Hasilnya sama benarnya dengan langkah 6. Log PostgreSQL untuk satu booking sekarang hanya berisi dua perintah di antara `begin` dan `commit`:

```text
statement: begin
UPDATE "events" SET "sold"=sold + $1 WHERE id = $2 AND sold + $3 <= quota
INSERT INTO "bookings" ("event_id","quantity","created_at") VALUES ($1,$2,$3) RETURNING "id"
statement: commit
```

Perbandingan dengan `pgbench` (20 client, 8 detik, event yang sama):

| Cara | Langsung: transaksi/detik | Lewat jeda 0,5 ms: transaksi/detik | Lewat jeda: rata-rata |
| --- | --- | --- | --- |
| `FOR UPDATE` (langkah 6) | 282 | 87 | 230 ms |
| `UPDATE` bersyarat (langkah 7) | 315 | 117 | 170 ms |

Di komputer yang sama bedanya kecil (282 dan 315). Begitu ada jeda jaringan, `UPDATE` bersyarat melayani sekitar 35% lebih banyak pesanan, karena kunci dipegang lebih singkat.

## Langkah 7: tapi masih ada kekurangan

Booking sudah aman. Sekarang lihat sisi admin. Dua admin membuka event 1 bersamaan, keduanya membaca harga 150000:

| Siapa | Request | Response |
| --- | --- | --- |
| Admin A | `PUT /events/1` harga 175000 | `{"id":1,"name":"Konser Senja",...,"price":175000,...}` |
| Admin B | `PUT /events/1` nama "Konser Senja Spesial", harga lama 150000 | `{"id":1,"name":"Konser Senja Spesial",...,"price":150000,...}` |
| | `GET /events/1` | `{"id":1,"name":"Konser Senja Spesial",...,"price":150000,...}` |

Kenaikan harga dari admin A **hilang tanpa jejak**. Admin B tidak tahu bahwa data yang ia kirim sudah basi. Ini disebut **lost update**.

Kita tidak bisa memakai `FOR UPDATE` di sini: admin membaca data, lalu berpikir beberapa menit sebelum menyimpan. Kunci database tidak boleh dipegang selama itu.

**Sekarang API kita bisa** menjual tiket dengan aman dan lebih cepat, dengan satu `UPDATE` bersyarat.

## Langkah 8: kolom version untuk mengedit event

Di langkah ini kamu akan menolak perubahan yang dibuat dari data yang sudah basi.

**Masalah:** dua admin mengedit event bersamaan, dan perubahan yang pertama hilang.

**Kegunaan:** setiap event punya nomor `version`. Client mengirim nomor versi yang ia baca. Server hanya menyimpan kalau versinya masih sama, lalu menaikkannya. Kalau sudah berubah, server menjawab **409** dan client harus membaca ulang. Cara ini disebut **optimistic locking**: tidak ada kunci yang dipegang, kita hanya memeriksa saat menyimpan.

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- +goose Down
ALTER TABLE events DROP COLUMN version;
```

```diff
 	Name     string    `json:"name"`
 	StartsAt time.Time `json:"starts_at"`
-	Price    int64     `json:"price"` // harga satu tiket, dalam rupiah
-	Quota    int       `json:"quota"` // jumlah tiket yang dijual
-	Sold     int       `json:"sold"`  // jumlah tiket yang sudah dipesan
+	Price    int64     `json:"price"`                    // harga satu tiket, dalam rupiah
+	Quota    int       `json:"quota"`                    // jumlah tiket yang dijual
+	Sold     int       `json:"sold"`                     // jumlah tiket yang sudah dipesan
+	Version  int       `json:"version" gorm:"default:1"` // naik 1 setiap kali event diubah; event baru mulai dari 1
 }
 
@@ ... @@
 }
 
-var ErrNotFound = errors.New("not found")
+// EventUpdate: untuk PUT. Version = versi event yang terakhir dibaca client.
+type EventUpdate struct {
+	EventInput
+	Version int `json:"version" binding:"required,gt=0"`
+}
+
+var (
+	ErrNotFound = errors.New("not found")
+	ErrConflict = errors.New("changed by someone else")
+)
```

- `gorm:"default:1"`: tanpa ini, GORM mengirim `0` saat membuat event baru (nilai kosong `int`), bukan memakai `DEFAULT 1` dari tabel.
- `EventUpdate` = `EventInput` + `Version`. Field `EventInput` ikut menjadi field `EventUpdate` (**embedding**), jadi JSON-nya tetap datar.

## Langkah 8: Update yang memeriksa version

```go
// Update hanya berhasil kalau versinya masih sama dengan yang dibaca client.
// UPDATE events SET ..., version = version + 1 WHERE id = ? AND version = ? RETURNING *
func (r *EventGorm) Update(ctx context.Context, e *model.Event) error {
	res := r.db.WithContext(ctx).Model(e).Clauses(clause.Returning{}).
		Where("version = ?", e.Version).
		Updates(map[string]any{
			"name": e.Name, "starts_at": e.StartsAt, "price": e.Price, "quota": e.Quota,
			"version": gorm.Expr("version + 1"),
		})
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // id tidak ada, atau versinya sudah berubah
		if _, err := r.Get(ctx, e.ID); err != nil {
			return err // model.ErrNotFound
		}
		return model.ErrConflict
	}
	return nil
}
```

- `Where("version = ?", e.Version)`: hanya ubah kalau versinya masih yang dibaca client.
- `"version": gorm.Expr("version + 1")`: setiap perubahan menaikkan versi.
- `clause.Returning{}` menambah `RETURNING *`, jadi `e` langsung berisi data terbaru (termasuk `sold` dan `version` baru).
- `RowsAffected == 0`: id-nya tidak ada (404), atau versinya sudah berubah (409 `version_conflict`).

Service dan handler hanya mengganti `EventInput` menjadi `EventUpdate`, dan `fail` mendapat satu baris untuk `ErrConflict`:

```diff
 	case errors.Is(err, model.ErrNotFound):
 		writeError(c, http.StatusNotFound, "not_found", "not found")
+	case errors.Is(err, model.ErrConflict):
+		writeError(c, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry")
 	case errors.Is(err, model.ErrSoldOut):
 		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
```

## Langkah 8: jalankan dan coba

Kedua admin membaca event 1 dengan `"version":1`:

| Siapa | Request | Status | Response |
| --- | --- | --- | --- |
| Admin A | `PUT /events/1` harga 175000, `"version":1` | 200 | `{...,"price":175000,...,"version":2}` |
| Admin B | `PUT /events/1` nama baru, `"version":1` | 409 | `{"error":{"code":"version_conflict","message":"changed by someone else, read it again and retry"}}` |
| Admin B | `GET /events/1` | 200 | `{...,"price":175000,...,"version":2}` |
| Admin B | `PUT /events/1` nama baru, harga 175000, `"version":2` | 200 | `{"id":1,"name":"Konser Senja Spesial",...,"price":175000,...,"version":3}` |
| | `PUT` tanpa `version` | 400 | `{"error":{"code":"validation_failed","fields":{"version":"required"},...}}` |

Admin B ditolak, membaca ulang, melihat harga baru, lalu menyimpan lagi. Hasil akhirnya membawa **kedua** perubahan: nama baru dan harga 175000.

## Langkah 8: kenapa booking tidak memakai version?

Kalau version bagus, kenapa memesan tiket tidak memakainya juga? Kami mencobanya di folder `try-optimistic` (bukan bagian dari langkah): `Book` membaca event tanpa kunci, lalu `UPDATE ... WHERE version = ?`.

```diff
 }
 
-// Book: satu UPDATE yang mengecek dan menambah sekaligus, lalu simpan booking.
+// Book (PERCOBAAN): optimistic locking untuk memesan tiket.
+// Baca tanpa kunci, lalu UPDATE hanya kalau version belum diubah orang lain.
 func (r *BookingGorm) Book(ctx context.Context, eventID int64, qty int) (model.Booking, error) {
 	var b model.Booking
 	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
-		// 1. UPDATE events SET sold = sold + qty WHERE id = ? AND sold + qty <= quota
-		//    PostgreSQL mengecek dan menambah dalam satu perintah, jadi tidak ada celah di antaranya.
+		var e model.Event
+		if err := tx.First(&e, eventID).Error; err != nil {
+			return err
+		}
+		if e.Sold+qty > e.Quota {
+			return model.ErrSoldOut
+		}
 		res := tx.Model(&model.Event{}).
-			Where("id = ? AND sold + ? <= quota", eventID, qty).
-			Update("sold", gorm.Expr("sold + ?", qty))
+			Where("id = ? AND version = ?", eventID, e.Version).
+			Updates(map[string]any{"sold": e.Sold + qty, "version": gorm.Expr("version + 1")})
 		if res.Error != nil {
 			return res.Error
 		}
-		if res.RowsAffected == 0 { // tidak ada baris yang berubah: event tidak ada, atau tiket kurang
-			return r.whyNot(tx, eventID)
+		if res.RowsAffected == 0 { // ada request lain yang lebih dulu mengubah event ini
+			return model.ErrConflict
 		}
-		// 2. simpan booking; kalau gagal, UPDATE di atas ikut dibatalkan (ROLLBACK)
 		b = model.Booking{EventID: eventID, Quantity: qty}
 		return tx.Create(&b).Error
```

100 request bersamaan untuk event berkuota **50**:

```text
     10 201
     90 409
```

```text
{"id":21,"name":"Coba Optimistic",...,"quota":50,"sold":10,"version":11}
```

Hanya 10 yang berhasil (yang lain mendapat `409 version_conflict`), padahal **masih ada 40 kursi**. Setiap kali satu request berhasil, versi berubah, dan semua yang membaca versi lama ditolak. Optimistic locking cocok untuk data yang **jarang** diubah bersamaan, seperti mengedit event. Untuk perebutan tiket, `UPDATE` bersyarat dari langkah 7 jauh lebih baik.

## Langkah 8: tapi masih ada kekurangan

Event "Flash Sale 3" sudah terjual habis: kuota 10, terjual 10. Admin menurunkan kuotanya menjadi 5:

```bash
curl -X PUT localhost:8080/events/18 -H 'Content-Type: application/json' \
  -d '{"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"version":1}'
```

```text
{"id":18,"name":"Flash Sale 3","starts_at":"2027-05-03T19:00:00+07:00","price":50000,"quota":5,"sold":10,"version":2}
```

Diterima. Sekarang event itu terjual 10 dari kuota 5, data yang mustahil. Kode booking kita menjaga kuota, tapi kode edit event tidak. Setiap kode baru yang menyentuh `sold` atau `quota` harus ingat aturannya sendiri.

**Sekarang API kita bisa** menolak perubahan event yang dibuat dari data basi.

## Langkah 9: aturan di database dengan CHECK

Di langkah ini kamu akan menulis aturan "sold tidak boleh minus dan tidak boleh melebihi quota" langsung di tabel.

**Masalah:** aturan kuota hanya dijaga oleh sebagian kode Go.

**Kegunaan:** **CHECK constraint** adalah syarat yang diperiksa PostgreSQL setiap kali baris ditulis. Siapa pun yang menulis (kode kita, kode lain, admin lewat `psql`), baris yang melanggar ditolak. Ini penjaga terakhir.

```sql
-- +goose Up
-- penjaga terakhir: apa pun kodenya, sold tidak boleh minus atau melebihi quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
```

GORM mengubah error PostgreSQL ini (kode `23514`) menjadi `gorm.ErrCheckConstraintViolated`, karena kita memasang `TranslateError: true` di langkah 3:

```diff
 			"version": gorm.Expr("version + 1"),
 		})
+	if errors.Is(res.Error, gorm.ErrCheckConstraintViolated) { // PostgreSQL menolak: CHECK events_sold_check
+		return model.ErrQuotaBelowSold
+	}
 	if res.Error != nil {
 		return res.Error
```

`ErrQuotaBelowSold` adalah error baru di `model`, dan `fail` menjawabnya dengan `409 quota_below_sold`.

## Langkah 9: jalankan dan coba

Saat server dinyalakan, migration-nya **gagal**:

```text
2026/12/29 15:22:43 migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" of relation "events" is violated by some row (SQLSTATE 23514)
```

PostgreSQL tidak mau memasang aturan selama masih ada baris yang melanggarnya: event 18 dari slide sebelumnya. Data rusak harus dibereskan dulu:

```sql
SELECT id, name, quota, sold FROM events WHERE sold < 0 OR sold > quota;
UPDATE events SET quota = sold WHERE sold > quota;
```

```text
 id |     name     | quota | sold
----+--------------+-------+------
 18 | Flash Sale 3 |     5 |   10
```

Setelah itu server jalan: `migrate: OK    up 00004_add_event_sold_check.sql (6.38ms)`.

## Langkah 9: aturan dijaga di mana pun

Sekarang admin mencoba lagi menurunkan kuota event 18 menjadi 5 (`"version":2`):

```text
{"error":{"code":"quota_below_sold","message":"quota cannot be lower than tickets sold"}}
```

Event-nya tidak berubah: `"quota":10,"sold":10`. Bahkan dari `psql` langsung, tanpa lewat API:

```sql
UPDATE events SET sold = sold + 1 WHERE id = 18;
```

```text
ERROR:  new row for relation "events" violates check constraint "events_sold_check"
DETAIL:  Failing row contains (18, Flash Sale 3, 2027-05-03 19:00:00+07, 50000, 10, 11, 2).
```

Aturan di kode Go membuat pesan error yang ramah. Aturan di database memastikan data tidak pernah rusak, walaupun ada kode yang lupa.

## Langkah 9: tapi masih ada kekurangan

Konser punya kursi bernomor. Dua pembeli sama-sama ingin kursi nomor 7:

```bash
curl -X POST localhost:8080/events/1/bookings -H 'Content-Type: application/json' -d '{"quantity":1,"seat":7}'
```

```text
{"id":115,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.669485779+07:00"}
{"id":116,"event_id":1,"quantity":1,"created_at":"2026-12-29T15:23:49.682407335+07:00"}
```

Keduanya berhasil. Field `seat` diabaikan, karena API kita hanya menghitung **jumlah** tiket, bukan **kursi yang mana**. Di hari konser, dua orang akan memegang tiket untuk kursi yang sama.

**Sekarang API kita bisa** menjaga aturan kuota di database, sehingga tidak ada kode yang bisa merusaknya.

## Langkah 10: nomor kursi yang tidak boleh dobel

Di langkah ini kamu akan membuat pembeli memilih **nomor kursi**, dan memastikan satu kursi hanya bisa dipesan sekali.

**Masalah:** dua pembeli mendapat kursi nomor 7 yang sama.

**Kegunaan:** tabel baru `seats`. Satu baris = satu kursi yang sudah dipesan. Kuncinya ada di **UNIQUE constraint**: PostgreSQL menolak baris kedua dengan pasangan `(event_id, seat_no)` yang sama. Seperti `CHECK` di langkah 9, aturan ini dijaga database, jadi tetap benar walaupun 50 request datang bersamaan.

```sql
-- +goose Up
-- satu baris = satu kursi yang sudah dipesan
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- satu kursi di satu event hanya boleh muncul sekali
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
```

- `ON DELETE CASCADE`: kalau booking-nya dihapus, kursinya ikut terhapus.
- Nama constraint ditulis sendiri (`seats_event_id_seat_no_key`), supaya mudah dikenali di pesan error.

## Langkah 10: model

```diff
 	ID        int64     `json:"id"`
 	EventID   int64     `json:"event_id"`
-	Quantity  int       `json:"quantity"` // jumlah tiket di pesanan ini
+	Quantity  int       `json:"quantity"`       // jumlah tiket di pesanan ini
+	Seats     []int     `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
 	CreatedAt time.Time `json:"created_at"`
+}
+
+// Seat: satu kursi yang sudah dipesan
+type Seat struct {
+	ID        int64
+	EventID   int64
+	SeatNo    int
+	BookingID int64
 }
 
 // BookingInput: yang dikirim client saat memesan
 type BookingInput struct {
-	Quantity int `json:"quantity" binding:"required,gt=0,lte=10"`
+	Seat int `json:"seat" binding:"required,gt=0"` // nomor kursi, 1 sampai quota
 }
 
-var ErrSoldOut = errors.New("not enough tickets left")
+var (
+	ErrSoldOut     = errors.New("not enough tickets left")
+	ErrSeatTaken   = errors.New("seat is already taken")
+	ErrInvalidSeat = errors.New("seat does not exist")
+)
```

- `Seats []int` dengan `gorm:"-"`: ikut dikirim di JSON, tapi GORM tidak mencari kolom `seats` di tabel `bookings`.
- Untuk sementara satu booking = satu kursi. `BookingInput` sekarang berisi `seat`, bukan `quantity`.

## Langkah 10: Book dengan satu kursi

```go
func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil satu tiket, hanya kalau masih ada dan nomor kursinya tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
			Update("sold", gorm.Expr("sold + 1"))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, seat)
		}
		// 2. simpan booking
		b = model.Booking{EventID: eventID, Quantity: 1}
		if err := tx.Create(&b).Error; err != nil {
			return err
		}
		// 3. simpan kursinya; UNIQUE (event_id, seat_no) menolak kursi yang sudah dipesan
		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: sold dan booking di atas ikut dibatalkan
		}
		b.Seats = []int{seat}
		return err
	})
	return b, err
}

// whyNot: kenapa UPDATE tidak mengubah baris apa pun?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}
```

- `? <= quota` di `WHERE`: nomor kursi tidak boleh melebihi jumlah kursi.
- `gorm.ErrDuplicatedKey`: GORM menerjemahkan error UNIQUE dari PostgreSQL (kode `23505`). Kita mengubahnya menjadi `ErrSeatTaken`. Karena error dikembalikan, transaksi ROLLBACK: `sold` dan booking yang sudah ditulis ikut batal.
- `whyNot` sekarang membedakan tiga hal: event tidak ada (404), nomor kursi di luar kuota (400), atau tiket habis (409).

## Langkah 10: daftar kursi terisi

Client perlu tahu kursi mana yang masih kosong. Route baru `GET /events/:id/seats`:

```diff
 func (h *BookingHandler) Register(r *gin.Engine) {
 	r.POST("/events/:id/bookings", h.book)
+	r.GET("/events/:id/seats", h.seats)
 }
 
@@ ... @@
 	c.JSON(http.StatusCreated, b)
 }
+
+// seats: kursi yang sudah dipesan, supaya client bisa memilih yang masih kosong
+func (h *BookingHandler) seats(c *gin.Context) {
+	eventID, ok := parseID(c)
+	if !ok {
+		return
+	}
+	taken, err := h.svc.TakenSeats(c.Request.Context(), eventID)
+	if err != nil {
+		fail(c, err)
+		return
+	}
+	c.JSON(http.StatusOK, gin.H{"event_id": eventID, "taken": taken})
+}
```

`TakenSeats` di repository mengambil semua `seat_no` untuk satu event, urut dari kecil. Di `fail`, dua error baru:

```diff
 	case errors.Is(err, model.ErrSoldOut):
 		writeError(c, http.StatusConflict, "sold_out", "not enough tickets left")
+	case errors.Is(err, model.ErrSeatTaken):
+		writeError(c, http.StatusConflict, "seat_taken", "seat is already taken")
+	case errors.Is(err, model.ErrInvalidSeat):
+		writeError(c, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota")
 	default:
 		log.Printf("error: %v", err) // detail hanya untuk log, client menerima pesan umum
```

## Langkah 10: jalankan dan coba

Event "Teater Anak" (id 20, kuota 40):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/20/bookings` `{"seat":7}` | 201 | `{"id":117,"event_id":20,"quantity":1,"seats":[7],...}` |
| `POST /events/20/bookings` `{"seat":7}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `POST /events/20/bookings` `{"seat":41}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |
| `POST /events/20/bookings` `{"quantity":1}` (cara lama) | 400 | `{"error":{"code":"validation_failed","fields":{"seat":"required"},...}}` |
| `GET /events/20/seats` | 200 | `{"event_id":20,"taken":[7]}` |

Lalu **50 orang memesan kursi 12 bersamaan**:

```text
      1 201
     49 409
```

```text
{"event_id":20,"taken":[7,12]}
```

Satu orang mendapat kursi 12, 49 lainnya `409 seat_taken`. `sold` naik tepat 2 (kursi 7 dan 12), karena 49 transaksi yang gagal di-ROLLBACK.

## Langkah 10: tapi masih ada kekurangan

Satu keluarga ingin empat kursi berjajar: 20, 21, 22, 23. API kita hanya menerima satu kursi per request, jadi mereka memesan satu per satu. Di sela-sela itu, orang lain lebih dulu memesan kursi 22:

| Siapa | Request | Status | Response |
| --- | --- | --- | --- |
| Orang lain | `{"seat":22}` | 201 | `{"id":169,...,"seats":[22],...}` |
| Keluarga | `{"seat":20}` | 201 | `{"id":170,...,"seats":[20],...}` |
| Keluarga | `{"seat":21}` | 201 | `{"id":171,...,"seats":[21],...}` |
| Keluarga | `{"seat":22}` | 409 | `{"error":{"code":"seat_taken",...}}` |
| Keluarga | `{"seat":23}` | 201 | `{"id":173,...,"seats":[23],...}` |

Keluarga itu sekarang punya tiga kursi yang **terpisah** (20, 21, 23) dalam tiga booking. Mereka sebenarnya tidak mau kalau tidak dapat berempat, tapi kursinya sudah terlanjur dipesan.

**Sekarang API kita bisa** menjual kursi bernomor, dan satu kursi tidak pernah terjual dua kali.

## Langkah 11: beberapa kursi sekaligus

Di langkah ini kamu akan menerima beberapa kursi dalam satu booking: **semuanya didapat, atau tidak ada sama sekali**.

**Masalah:** kursi dipesan satu per satu, jadi bisa didapat sebagian.

**Kegunaan:** transaksi sudah memberi sifat "semua atau tidak sama sekali". Kita tinggal memasukkan semua kursi ke dalam satu transaksi. Satu saja yang sudah dipesan, seluruh transaksi ROLLBACK.

```diff
 // BookingInput: yang dikirim client saat memesan
 type BookingInput struct {
-	Seat int `json:"seat" binding:"required,gt=0"` // nomor kursi, 1 sampai quota
+	// 1 sampai 10 kursi, tidak boleh ada nomor yang sama, setiap nomor > 0
+	Seats []int `json:"seats" binding:"required,min=1,max=10,unique,dive,gt=0"`
 }
 
```

Aturan di tag `binding`, dibaca dari kiri ke kanan:

| Aturan | Artinya |
| --- | --- |
| `required,min=1,max=10` | wajib ada, 1 sampai 10 kursi |
| `unique` | tidak boleh ada nomor yang sama, misalnya `[5,5]` |
| `dive,gt=0` | `dive` = periksa setiap isi slice; setiap nomor harus lebih dari 0 |

## Langkah 11: Book dengan banyak kursi

```diff
 }
 
-func (r *BookingGorm) Book(ctx context.Context, eventID int64, seat int) (model.Booking, error) {
+func (r *BookingGorm) Book(ctx context.Context, eventID int64, seats []int) (model.Booking, error) {
 	var b model.Booking
+	n := len(seats)
 	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
-		// 1. ambil satu tiket, hanya kalau masih ada dan nomor kursinya tidak melebihi quota
+		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
 		res := tx.Model(&model.Event{}).
-			Where("id = ? AND sold + 1 <= quota AND ? <= quota", eventID, seat).
-			Update("sold", gorm.Expr("sold + 1"))
+			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
+			Update("sold", gorm.Expr("sold + ?", n))
 		if res.Error != nil {
 			return res.Error
 		}
 		if res.RowsAffected == 0 {
-			return r.whyNot(tx, eventID, seat)
+			return r.whyNot(tx, eventID, slices.Max(seats))
 		}
 		// 2. simpan booking
-		b = model.Booking{EventID: eventID, Quantity: 1}
+		b = model.Booking{EventID: eventID, Quantity: n}
 		if err := tx.Create(&b).Error; err != nil {
 			return err
 		}
-		// 3. simpan kursinya; UNIQUE (event_id, seat_no) menolak kursi yang sudah dipesan
-		err := tx.Create(&model.Seat{EventID: eventID, SeatNo: seat, BookingID: b.ID}).Error
+		// 3. simpan semua kursi dalam satu INSERT; satu saja yang sudah dipesan = semuanya batal
+		rows := make([]model.Seat, n)
+		for i, no := range seats {
+			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
+		}
+		err := tx.Create(&rows).Error
 		if errors.Is(err, gorm.ErrDuplicatedKey) {
-			return model.ErrSeatTaken // ROLLBACK: sold dan booking di atas ikut dibatalkan
+			return model.ErrSeatTaken // ROLLBACK: tidak ada kursi, booking, atau sold yang tersimpan
 		}
-		b.Seats = []int{seat}
+		b.Seats = seats
 		return err
 	})
```

- `n := len(seats)`: `sold` naik sebanyak jumlah kursi.
- `slices.Max(seats)`: cukup nomor terbesar yang dicek terhadap `quota`.
- `tx.Create(&rows)` dengan slice: GORM membuat **satu** `INSERT` berisi semua kursi. Kalau satu kursi bentrok dengan UNIQUE, seluruh `INSERT` gagal, lalu seluruh transaksi ROLLBACK.

## Langkah 11: jalankan dan coba

Event "Teater Keluarga" (id 22, kuota 40). Seseorang sudah memesan kursi 22:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/22/bookings` `{"seats":[20,21,22,23]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |
| `GET /events/22/seats` | 200 | `{"event_id":22,"taken":[22]}` |
| `POST /events/22/bookings` `{"seats":[30,31,32,33]}` | 201 | `{"id":176,"event_id":22,"quantity":4,"seats":[30,31,32,33],...}` |
| `POST /events/22/bookings` `{"seats":[5,5]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"unique"},...}}` |
| `POST /events/22/bookings` `{"seats":[]}` | 400 | `{"error":{"code":"validation_failed","fields":{"seats":"min=1"},...}}` |
| `POST /events/22/bookings` `{"seats":[39,40,41]}` | 400 | `{"error":{"code":"invalid_seat","message":"seat number must be between 1 and quota"}}` |

Baris pertama dan kedua adalah buktinya: permintaan empat kursi ditolak, dan kursi 20, 21, 23 **tidak** ikut terpesan. Yang terisi tetap hanya kursi 22. Setelah semuanya, event 22 menunjukkan `"sold":5` (kursi 22 + empat kursi 30 sampai 33).

## Langkah 11: urutan mengunci itu penting

Bayangkan A memesan `[1,2]` dan B memesan `[2,1]` di saat yang sama. Kalau setiap transaksi mengunci kursi satu per satu sesuai urutan dari client, bisa terjadi **deadlock**: dua transaksi saling menunggu selamanya.

```anim
{
  "title": "Deadlock: dua transaksi saling menunggu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "A: [1,2]"},
    {"id": "s1", "label": "kursi 1"},
    {"id": "s2", "label": "kursi 2"},
    {"id": "b", "label": "B: [2,1]"}
  ],
  "edges": [
    {"from": "a", "to": "s1", "id": "a1", "label": "pegang"},
    {"from": "b", "to": "s2", "id": "b2", "label": "pegang"},
    {"from": "a", "to": "s2", "id": "a2", "label": "tunggu B"},
    {"from": "b", "to": "s1", "id": "b1", "label": "tunggu A"},
    {"from": "b", "to": "b", "id": "kill", "label": "dibatalkan: 500"}
  ],
  "steps": [
    {"nodes": ["a", "s1"], "edges": ["a1"], "token": {"edge": "a1", "label": "A"}, "text": "A menyimpan kursi 1 lebih dulu, dan memegangnya sampai COMMIT."},
    {"nodes": ["b", "s2"], "edges": ["b2"], "token": {"edge": "b2", "label": "B"}, "text": "B menyimpan kursi 2 lebih dulu, dan memegangnya sampai COMMIT."},
    {"nodes": ["a", "s2"], "edges": ["a2"], "token": {"edge": "a2", "label": "A"}, "text": "A ingin kursi 2, tapi B memegangnya. A menunggu B selesai."},
    {"nodes": ["b", "s1"], "edges": ["b1"], "token": {"edge": "b1", "label": "B"}, "text": "B ingin kursi 1, tapi A memegangnya. B menunggu A selesai. Keduanya menunggu selamanya."},
    {"nodes": ["b"], "edges": ["kill"], "text": "Setelah sekitar 1 detik PostgreSQL mendeteksinya dan membatalkan salah satu transaksi: deadlock detected, client mendapat 500."}
  ]
}
```

## Langkah 11: kode kita aman dari deadlock

Kami mencobanya di folder `try-deadlock` (bukan bagian dari langkah): kursi disimpan dulu satu per satu sesuai urutan client, baru `sold` ditambah. 200 pasang request berlawanan urutan (`[1,2]` dan `[2,1]`, `[3,4]` dan `[4,3]`, dan seterusnya) dikirim bersamaan:

```text
    200 201
    198 409
      2 500
```

```text
ERROR:  deadlock detected
DETAIL:  Process 232365 waits for ShareLock on transaction 34656; blocked by process 232357.
	Process 232357 waits for ShareLock on transaction 34653; blocked by process 232365.
```

Kode langkah 11, dengan percobaan yang sama:

```text
    200 201
    200 409
```

Tidak ada deadlock. Rahasianya ada di urutan: setiap booking **selalu** mengubah baris event dulu (`UPDATE events ...`), baru menyimpan kursi. Siapa yang pertama mengubah baris event, dia yang lanjut. Yang lain menunggu di baris event, sebelum memegang kursi apa pun. Aturan umumnya: **kalau beberapa transaksi mengunci beberapa baris, kunci dengan urutan yang sama**.

## Langkah 11: tapi masih ada kekurangan

Event "Konser Kecil" punya 10 kursi. Satu orang memesan semuanya, lalu pergi tanpa membayar:

```text
{"id":1547,"event_id":28,"quantity":10,"seats":[1,2,3,4,5,6,7,8,9,10],...}
```

Pembeli berikutnya:

```text
{"error":{"code":"sold_out","message":"not enough tickets left"}}
```

Konsernya **habis**, padahal belum ada satu rupiah pun yang masuk. Booking kita langsung dianggap final, tanpa pembayaran dan tanpa batas waktu. Siapa pun bisa mengunci semua kursi selamanya.

**Sekarang API kita bisa** memesan beberapa kursi sekaligus: semuanya didapat, atau tidak ada yang terpesan.

## Langkah 12: kursi ditahan, menunggu dibayar

Di langkah ini kamu akan memberi setiap booking **status** dan **batas waktu bayar**.

**Masalah:** booking langsung final, jadi kursi bisa dikunci tanpa pernah dibayar.

**Kegunaan:** begitulah cara kerja situs tiket sungguhan. Setelah memilih kursi, kursinya **ditahan** untuk kamu selama beberapa menit (status `pending`). Kalau dibayar, statusnya menjadi `paid`. Kalau tidak, kursinya dilepas untuk orang lain. Di langkah ini kita membuat bagian "ditahan" dulu.

```sql
-- +goose Up
-- booking lama (dibuat sebelum ada hold) dianggap sudah lunas
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- booking baru mulai sebagai pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- batas waktu bayar; NULL untuk booking lama
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
```

Perhatikan trik dua baris pertama. Kolom baru diisi `'paid'` untuk semua booking yang **sudah ada** (dibuat sebelum ada fitur bayar, jadi dianggap lunas). Lalu nilai bawaannya diganti `'pending'` untuk booking **baru**.

## Langkah 12: config dan model

Lama penahanan diatur di config:

```diff
   dsn: "postgres://booking:booking@localhost:5432/booking?sslmode=disable"
   max_open_conns: 20 # paling banyak 20 koneksi ke PostgreSQL sekaligus
+booking:
+  hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
```

```diff
 	DSN          string `mapstructure:"dsn"`
 	MaxOpenConns int    `mapstructure:"max_open_conns"`
+}
+
+type BookingConfig struct {
+	HoldTTL time.Duration `mapstructure:"hold_ttl"` // "10m" otomatis menjadi 10 * time.Minute
 }
 
@@ ... @@
 	check(c.Database.DSN != "", "database.dsn is required")
 	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
+	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
 	return errors.Join(errs...) // nil kalau tidak ada kesalahan
 }
```

Viper mengubah teks `"10m"` menjadi `time.Duration` 10 menit secara otomatis. Model booking mendapat dua field:

```diff
 )
 
+// Status booking
+const (
+	StatusPending = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
+	StatusPaid    = "paid"
+)
+
 // Booking: satu pesanan tiket untuk satu event
 type Booking struct {
-	ID        int64     `json:"id"`
-	EventID   int64     `json:"event_id"`
-	Quantity  int       `json:"quantity"`       // jumlah tiket di pesanan ini
-	Seats     []int     `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
-	CreatedAt time.Time `json:"created_at"`
+	ID        int64      `json:"id"`
+	EventID   int64      `json:"event_id"`
+	Quantity  int        `json:"quantity"`       // jumlah tiket di pesanan ini
+	Seats     []int      `json:"seats" gorm:"-"` // nomor kursi; disimpan di tabel seats, bukan di bookings
+	Status    string     `json:"status"`
+	ExpiresAt *time.Time `json:"expires_at"` // batas waktu bayar; nil untuk booking lama
+	CreatedAt time.Time  `json:"created_at"`
 }
 
```

`ExpiresAt` berupa pointer (`*time.Time`), karena booking lama tidak punya batas waktu (`NULL` di database, `null` di JSON).

## Langkah 12: service mengisi batas waktu

```go
// BookingService: aturan memesan tiket
type BookingService struct {
	bookings repository.BookingRepository
	holdTTL  time.Duration // berapa lama kursi ditahan sebelum dibayar
}

func NewBookingService(bookings repository.BookingRepository, cfg config.BookingConfig) *BookingService {
	return &BookingService{bookings: bookings, holdTTL: cfg.HoldTTL}
}

// Book: booking baru berstatus pending, dan kursinya ditahan sampai ExpiresAt
func (s *BookingService) Book(ctx context.Context, eventID int64, in model.BookingInput) (model.Booking, error) {
	expires := time.Now().Add(s.holdTTL)
	b := model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
	err := s.bookings.Book(ctx, &b, in.Seats)
	return b, err
}
```

Service yang menentukan aturan bisnis "pending selama `holdTTL`". Repository hanya menyimpan: `Book` sekarang menerima `*model.Booking` yang sudah diisi service, lalu melengkapi `ID` dan `Quantity`.

Repository juga mendapat `Get` untuk route baru `GET /bookings/:id`:

```diff
 }
 
+// Get: satu booking beserta nomor kursinya
+func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
+	var b model.Booking
+	err := r.db.WithContext(ctx).First(&b, id).Error
+	if errors.Is(err, gorm.ErrRecordNotFound) {
+		return b, model.ErrNotFound
+	}
+	if err != nil {
+		return b, err
+	}
+	err = r.db.WithContext(ctx).Model(&model.Seat{}).
+		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
+	return b, err
+}
+
 func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
 	seats := []int{}
```

`Pluck("seat_no", &b.Seats)` mengambil satu kolom saja dari tabel `seats` ke dalam slice.

## Langkah 12: jalankan dan coba

Database lama berisi 825 booking dari percobaan sebelumnya. Setelah migration:

```text
 status | count | with_expiry
--------+-------+-------------
 paid   |   825 |           0
```

Semua booking lama menjadi `paid` tanpa batas waktu, sesuai rencana. Untuk percobaan berikutnya kami memakai database kosong, dan menahan kursi hanya 20 detik supaya tidak perlu menunggu 10 menit:

```bash
APP_BOOKING_HOLD_TTL=20s go run ./cmd/api
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[1,2]}` | 201 | `{"id":1,"event_id":1,"quantity":2,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209531+07:00",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209+07:00",...}` |
| `GET /bookings/99` | 404 | `{"error":{"code":"not_found","message":"not found"}}` |

Booking dibuat pukul 15:27:44, dan `expires_at` 20 detik kemudian: 15:28:04.

## Langkah 12: tapi masih ada kekurangan

Kita tunggu 25 detik, sampai batas waktunya lewat (jam menunjukkan 15:28:07), lalu cek lagi:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[1,2],"status":"pending","expires_at":"2026-12-29T15:28:04.828209+07:00",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[1,2]}` |
| `POST /events/1/bookings` `{"seats":[2]}` | 409 | `{"error":{"code":"seat_taken","message":"seat is already taken"}}` |

Batas waktunya sudah lewat, tapi booking masih `pending` dan kursi 1 dan 2 masih terisi. `expires_at` hanya **tulisan**. Tidak ada yang bertindak saat waktunya habis.

**Sekarang API kita bisa** mencatat bahwa sebuah booking sedang menunggu dibayar, dan sampai kapan.

## Langkah 13: worker yang melepas kursi

Di langkah ini kamu akan membuat **worker**: kode yang berjalan sendiri di belakang layar setiap beberapa detik, untuk melepas kursi dari booking yang lewat waktu.

**Masalah:** booking yang lewat batas waktu tetap menahan kursinya.

**Kegunaan:** tidak semua pekerjaan dipicu oleh request. Melepas kursi harus terjadi walaupun tidak ada yang membuka API. Di Go, cukup sebuah **goroutine** dengan **ticker** (jam yang berdetak setiap sekian detik).

```diff
 booking:
   hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
+  expire_every: 30s # seberapa sering worker mencari booking yang kedaluwarsa
```

`StatusExpired = "expired"` ditambahkan di `model`, dan `ExpireEvery` di `BookingConfig` (dengan cek `>= 1s`).

## Langkah 13: melepas booking yang lewat waktu

Di repository, versi paling sederhana dulu:

```go
// ExpireDue (versi sederhana): cari booking yang lewat waktu, lalu lepas satu per satu
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).
		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
	if err != nil {
		return 0, err
	}
	for _, b := range due {
		if err := r.release(ctx, b); err != nil {
			return 0, err
		}
	}
	return len(due), nil
}

// release: kembalikan tiket, hapus kursi, tandai expired; dalam satu transaksi.
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
		if err != nil {
			return err
		}
		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
			return err
		}
		return tx.Model(&b).Update("status", model.StatusExpired).Error
	})
}
```

- `ExpireDue` mencari semua booking `pending` yang `expires_at`-nya sudah lewat, lalu melepasnya satu per satu.
- `release`: kurangi `sold`, hapus kursinya, tandai `expired`, dalam satu transaksi.
- Urutannya sama dengan `Book`: baris event dulu, baru kursi. Ingat pelajaran deadlock di langkah 11.

## Langkah 13: worker Expirer

```go
// Expirer: pekerja di belakang layar yang melepas kursi dari booking yang tidak dibayar
type Expirer struct {
	bookings repository.BookingRepository
	every    time.Duration
}

func NewExpirer(bookings repository.BookingRepository, cfg config.BookingConfig) *Expirer {
	return &Expirer{bookings: bookings, every: cfg.ExpireEvery}
}

// Run bekerja setiap x.every, sampai ctx dibatalkan (saat server berhenti)
func (x *Expirer) Run(ctx context.Context) {
	ticker := time.NewTicker(x.every)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done(): // server berhenti: keluar dari loop
			log.Println("expirer: stopped")
			return
		case <-ticker.C: // waktunya bekerja
			n, err := x.bookings.ExpireDue(ctx, time.Now())
			if err != nil {
				log.Printf("expirer: %v", err)
			} else if n > 0 {
				log.Printf("expirer: released %d booking(s)", n)
			}
		}
	}
}
```

- `time.NewTicker(x.every)` mengirim sinyal ke `ticker.C` setiap `every` (30 detik).
- `select` menunggu salah satu dari dua hal: sinyal ticker (kerjakan), atau `ctx.Done()` (server berhenti, keluar dari loop).
- Error tidak menghentikan worker. Ia mencatatnya, lalu mencoba lagi di detik berikutnya.

## Langkah 13: graceful shutdown

Sekarang ada dua hal yang berjalan: server HTTP dan worker. Saat server dimatikan (Ctrl+C, atau deploy versi baru), keduanya harus berhenti dengan rapi: tidak memutus request di tengah jalan, dan tidak memutus worker di tengah transaksi. Ini disebut **graceful shutdown** (penjelasan lengkap ada di [Golang Gin: Server](#gin--server)).

```go
	eventRepo := repository.NewEventGorm(db)
	bookingRepo := repository.NewBookingGorm(db)
	events := handler.NewEventHandler(service.NewEventService(eventRepo))
	bookings := handler.NewBookingHandler(service.NewBookingService(bookingRepo, cfg.Booking))
	expirer := worker.NewExpirer(bookingRepo, cfg.Booking)

	handler.JSONFieldNames()
	r := gin.Default()
	events.Register(r)
	bookings.Register(r)
	srv := &http.Server{Addr: cfg.Server.Addr, Handler: r}

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	var wg sync.WaitGroup
	wg.Go(func() { expirer.Run(ctx) }) // worker berhenti sendiri saat ctx batal

	go func() {
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			log.Fatalf("listen: %v", err)
		}
	}()

	<-ctx.Done() // tunggu sinyal berhenti
	log.Println("shutting down...")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := srv.Shutdown(shutdownCtx); err != nil { // tunggu request yang sedang berjalan
		log.Printf("shutdown: %v", err)
	}
	wg.Wait() // tunggu worker selesai
	log.Println("stopped")
}
```

- `signal.NotifyContext`: `ctx` dibatalkan saat Ctrl+C (SIGINT) atau SIGTERM (sinyal yang dikirim platform saat mematikan aplikasi).
- `wg.Go(...)` (Go 1.25 ke atas) menjalankan worker di goroutine dan mencatatnya di `WaitGroup`.
- `srv.Shutdown` berhenti menerima request baru dan menunggu request yang sedang berjalan, paling lama 10 detik. `wg.Wait()` menunggu worker keluar.

## Langkah 13: jalankan dan coba

Server dijalankan dengan `APP_BOOKING_HOLD_TTL=10s` dan `APP_BOOKING_EXPIRE_EVERY=2s`. Booking 1 dari slide sebelumnya masih tertahan. Kita pesan kursi 3 dan 4, lalu menunggu 14 detik:

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[3,4]}` | 201 | `{"id":3,...,"seats":[3,4],"status":"pending",...}` |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...,"sold":4,...}` |
| (14 detik kemudian) `GET /bookings/1` | 200 | `{"id":1,"event_id":1,"quantity":2,"seats":[],"status":"expired",...}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[]}` |
| `GET /events/1` | 200 | `{"id":1,...,"sold":0,...}` |
| `POST /events/1/bookings` `{"seats":[2]}` | 201 | `{"id":4,...,"seats":[2],"status":"pending",...}` |

Booking 1 menjadi `expired` tanpa kursi, `sold` kembali 0, dan kursi 2 bisa dipesan orang lain. Lalu Ctrl+C. Log server (hanya baris dari worker dan shutdown):

```text
2026/12/29 15:29:06 expirer: released 1 booking(s)
2026/12/29 15:29:08 expirer: released 1 booking(s)
2026/12/29 15:29:10 shutting down...
2026/12/29 15:29:10 expirer: stopped
2026/12/29 15:29:10 stopped
```

Worker melepas booking 1, lalu booking 3. Saat Ctrl+C, server berhenti menerima request, worker keluar, dan baru setelah itu program selesai.

## Langkah 13: tapi masih ada kekurangan

Di production biasanya ada **dua server atau lebih** di belakang load balancer, supaya tetap jalan kalau satu mati. Setiap server menjalankan worker-nya sendiri. Kita coba: dua server (port 18080 dan 18081, keduanya `APP_BOOKING_HOLD_TTL=20s APP_BOOKING_EXPIRE_EVERY=1s`), event berkuota 1000, 30 booking sudah dibayar (diubah lewat `psql` menjadi `paid`), dan 500 booking `pending` yang akan lewat waktu bersamaan.

Setelah 30 detik:

```text
A released: 363
B released:
```

```text
2026/12/29 15:31:02 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
2026/12/29 15:31:03 expirer: violates check constraint: ERROR: new row for relation "events" violates check constraint "events_sold_check" (SQLSTATE 23514)
```

```text
 sold | seats_taken
------+-------------
    0 |          66
```

```text
 status  | count
---------+-------
 expired |   464
 paid    |    30
 pending |    36
```

Kacau. Kedua worker menemukan booking yang sama dan sama-sama mengurangi `sold`. Hasilnya `sold` menjadi 0 padahal 66 kursi masih terisi (30 di antaranya sudah dibayar!). Lalu `CHECK` dari langkah 9 menolak `sold` menjadi minus, sehingga 36 booking tidak pernah bisa dilepas, dan log terus berisi error setiap detik.

**Sekarang API kita bisa** melepas kursi yang tidak dibayar secara otomatis, dan berhenti dengan rapi, asalkan hanya ada satu server.

## Langkah 14: FOR UPDATE SKIP LOCKED

Di langkah ini kamu akan membuat beberapa worker membagi pekerjaan tanpa pernah memproses booking yang sama.

**Masalah:** dua worker melepas booking yang sama, dan `sold` dikurangi dua kali.

**Kegunaan:** di langkah 13, worker membaca daftar booking **tanpa kunci**, lalu baru melepasnya. Di antara membaca dan melepas, worker lain membaca daftar yang sama. Masalah yang sama dengan langkah 5, sekarang di worker.

Solusinya `SELECT ... FOR UPDATE SKIP LOCKED`:

- `FOR UPDATE` mengunci baris booking yang diambil, seperti langkah 6.
- `SKIP LOCKED`: baris yang sedang dikunci transaksi lain **dilewati**, bukan ditunggu. Worker kedua langsung mengambil booking lain yang belum dipegang siapa pun.

Seperti dua kasir yang mengambil nomor antrean: yang sudah dipanggil kasir satu tidak akan dipanggil kasir dua.

## Langkah 14: ExpireDue versi baru

```diff
 }
 
-// ExpireDue (versi sederhana): cari booking yang lewat waktu, lalu lepas satu per satu
+// ExpireDue mengambil paling banyak 100 booking yang lewat waktu, lalu melepasnya, dalam satu transaksi.
+// FOR UPDATE SKIP LOCKED: baris yang sedang dikunci worker lain dilewati, jadi dua worker
+// tidak pernah memproses booking yang sama, dan tidak saling menunggu.
 func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) (int, error) {
 	var due []model.Booking
-	err := r.db.WithContext(ctx).
-		Where("status = ? AND expires_at < ?", model.StatusPending, now).Find(&due).Error
+	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
+		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
+			Where("status = ? AND expires_at < ?", model.StatusPending, now).
+			Order("event_id, id"). // event dikunci urut dari id kecil: dua worker tidak saling deadlock
+			Limit(100).Find(&due).Error
+		if err != nil {
+			return err
+		}
+		for _, b := range due {
+			if err := release(tx, b); err != nil {
+				return err
+			}
+		}
+		return nil
+	})
 	if err != nil {
 		return 0, err
-	}
-	for _, b := range due {
-		if err := r.release(ctx, b); err != nil {
-			return 0, err
-		}
 	}
 	return len(due), nil
 }
 
-// release: kembalikan tiket, hapus kursi, tandai expired; dalam satu transaksi.
+// release: kembalikan tiket, hapus kursi, tandai expired.
 // Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
-func (r *BookingGorm) release(ctx context.Context, b model.Booking) error {
-	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
-		err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
-			Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
-		if err != nil {
-			return err
-		}
-		if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
-			return err
-		}
-		return tx.Model(&b).Update("status", model.StatusExpired).Error
-	})
+func release(tx *gorm.DB, b model.Booking) error {
+	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
+		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
+	if err != nil {
+		return err
+	}
+	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
+		return err
+	}
+	return tx.Model(&b).Update("status", model.StatusExpired).Error
 }
```

- Mencari dan melepas sekarang terjadi di **satu transaksi**, jadi kuncinya dipegang sampai semua booking itu selesai dilepas.
- `Limit(100)`: paling banyak 100 booking per putaran, supaya transaksinya tidak terlalu lama. Sisanya diambil di putaran berikutnya.
- `Order("event_id, id")`: semua worker mengunci dengan urutan yang sama (pelajaran langkah 11).
- `release` sekarang menerima `tx`, bukan membuka transaksi sendiri.

```anim
{
  "title": "Dua worker membagi booking dengan SKIP LOCKED",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "worker A"},
    {"id": "db", "label": "booking lewat waktu", "sub": "500 baris"},
    {"id": "b", "label": "worker B"}
  ],
  "edges": [
    {"from": "a", "to": "db", "id": "ta", "label": "ambil 100, kunci"},
    {"from": "b", "to": "db", "id": "tb", "label": "lewati yang terkunci"},
    {"from": "db", "to": "b", "id": "gb", "label": "100 yang lain", "dashed": true},
    {"from": "a", "to": "db", "id": "ca", "label": "lepas, COMMIT"},
    {"from": "b", "to": "db", "id": "cb", "label": "lepas, COMMIT"}
  ],
  "steps": [
    {"nodes": ["a", "db"], "edges": ["ta"], "token": {"edge": "ta", "label": "A"}, "text": "Worker A mengambil 100 booking pertama dan menguncinya dengan FOR UPDATE."},
    {"nodes": ["b", "db"], "edges": ["tb"], "token": {"edge": "tb", "label": "B"}, "text": "Worker B mencari di saat yang sama. SKIP LOCKED membuatnya melewati 100 baris yang dipegang A, tanpa menunggu."},
    {"nodes": ["db", "b"], "edges": ["gb"], "token": {"edge": "gb", "label": "100"}, "text": "B mendapat 100 booking berikutnya. Tidak ada satu pun yang sama dengan milik A."},
    {"nodes": ["a", "db"], "edges": ["ca"], "token": {"edge": "ca", "label": "A"}, "text": "A melepas kursinya dan COMMIT. Booking-nya sekarang expired, jadi tidak akan terambil lagi."},
    {"nodes": ["b", "db"], "edges": ["cb"], "token": {"edge": "cb", "label": "B"}, "text": "B juga selesai. Setiap booking dilepas tepat satu kali, dan sold dikurangi tepat satu kali."}
  ]
}
```

## Langkah 14: jalankan dan coba

Percobaan yang sama persis: dua server, 30 booking `paid`, 500 booking `pending` yang lewat waktu bersamaan.

```text
A released: 355
B released: 145
```

```text
 sold | seats_taken
------+-------------
   30 |          30
```

```text
 status  | count
---------+-------
 expired |   500
 paid    |    30
```

355 + 145 = 500: setiap booking dilepas tepat sekali, dibagi oleh dua worker. `sold` sama dengan jumlah kursi terisi (30, milik booking yang sudah dibayar), dan tidak ada satu pun error di log. Potongan log server A:

```text
2026/12/29 15:32:09 expirer: released 100 booking(s)
2026/12/29 15:32:14 expirer: released 4 booking(s)
2026/12/29 15:32:15 expirer: released 100 booking(s)
```

## Langkah 14: tapi masih ada kekurangan

Kursi sekarang ditahan dan dilepas dengan benar. Tapi pembeli yang **ingin** membayar tidak bisa:

```bash
curl -i -X POST localhost:8080/bookings/1/pay
```

```text
HTTP/1.1 404 Not Found
Content-Type: text/plain
Content-Length: 18

404 page not found
```

Belum ada cara membayar. Setiap booking pasti berakhir `expired`.

**Sekarang API kita bisa** menjalankan banyak server sekaligus, dan worker-nya membagi pekerjaan tanpa bentrok.

## Langkah 15: membayar booking (simulasi)

Di langkah ini kamu akan membuat `POST /bookings/:id/pay`, yang mengubah booking menjadi `paid`.

**Masalah:** tidak ada cara membayar, jadi setiap booking berakhir `expired`.

**Kegunaan:** kita mulai dengan **simulasi**: uangnya dianggap langsung diterima. Payment gateway sungguhan (layanan yang memproses kartu atau transfer, misalnya Midtrans atau Xendit) baru masuk di langkah 17. Yang penting sekarang: ada tabel pembayaran dan alurnya.

```sql
-- +goose Up
CREATE TABLE payments (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    amount     BIGINT      NOT NULL,
    status     TEXT        NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE payments;
```

```go
// Status pembayaran
const (
	PaymentSucceeded = "succeeded" // uang sudah diterima
)

// Payment: satu pembayaran untuk satu booking
type Payment struct {
	ID        int64     `json:"id"`
	BookingID int64     `json:"booking_id"`
	Amount    int64     `json:"amount"` // harga tiket x jumlah kursi, dalam rupiah
	Status    string    `json:"status"`
	CreatedAt time.Time `json:"created_at"`
}

// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
var ErrNotPayable = errors.New("booking cannot be paid")
```

## Langkah 15: service Pay

```go
// Pay (versi sederhana): cek booking, "tarik" uangnya, lalu tandai lunas.
// Uangnya pura-pura: belum ada payment gateway sungguhan.
func (s *PaymentService) Pay(ctx context.Context, bookingID int64) (model.Payment, error) {
	// 1. booking harus masih pending dan belum lewat batas waktu
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, model.ErrNotPayable
	}
	// 2. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, err
	}
	// 3. simulasi: anggap uangnya langsung diterima
	p := model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	if err := s.payments.Create(ctx, &p); err != nil {
		return model.Payment{}, err
	}
	// 4. booking lunas
	return p, s.bookings.SetStatus(ctx, b.ID, model.StatusPaid)
}
```

- Booking hanya bisa dibayar kalau masih `pending` dan belum lewat `expires_at`.
- Total dihitung dari harga event dikali jumlah kursi. Harga **selalu** diambil dari database, tidak pernah dari request (client bisa saja mengirim harga palsu).
- `SetStatus` adalah method baru di `BookingRepository`. Handler-nya hanya `parseID`, panggil `Pay`, lalu `201`. `ErrNotPayable` dijawab `409 not_payable`.

## Langkah 15: jalankan dan coba

Database baru. Booking 1 berisi kursi 10 dan 11 di Konser Senja (2 x 150000):

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/1/pay` | 201 | `{"id":1,"booking_id":1,"amount":300000,"status":"succeeded",...}` |
| `GET /bookings/1` | 200 | `{"id":1,...,"seats":[10,11],"status":"paid",...}` |
| `POST /bookings/1/pay` | 409 | `{"error":{"code":"not_payable","message":"booking is not pending or its hold has expired"}}` |

Pembayaran 300000 tersimpan, booking menjadi `paid`, dan membayar lagi ditolak.

## Langkah 15: tapi masih ada kekurangan

Pembeli dengan sinyal lemah menekan tombol "Bayar" dua kali. Dua request untuk booking 2 (kursi 20) berangkat hampir bersamaan:

```bash
{ curl -s -X POST localhost:8080/bookings/2/pay &
  curl -s -X POST localhost:8080/bookings/2/pay & wait; }
```

```text
{"id":2,"booking_id":2,"amount":150000,"status":"succeeded",...} [201]
{"id":3,"booking_id":2,"amount":150000,"status":"succeeded",...} [201]
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  2 |          2 | 150000 | succeeded
  3 |          2 | 150000 | succeeded
```

**Uang pembeli ditarik dua kali** untuk satu kursi. Kedua request membaca booking yang masih `pending` sebelum salah satunya sempat mengubahnya. Masalah baca-cek-tulis lagi, kali ini dengan uang.

**Sekarang API kita bisa** menerima pembayaran, dan booking yang dibayar menjadi `paid`.

## Langkah 16: Idempotency-Key

Di langkah ini kamu akan membuat request bayar yang dikirim berkali-kali tetap hanya membayar **satu kali**.

**Masalah:** klik dua kali atau retry otomatis membuat dua pembayaran.

**Kegunaan:** client membuat satu **key** unik untuk satu niat membayar (misalnya UUID), lalu mengirimnya di header `Idempotency-Key`. Klik ulang dan retry memakai key yang **sama**. Server mencatat key itu bersama pembayarannya. Request berikutnya dengan key yang sama tidak membayar lagi, tapi menerima **salinan jawaban pertama**. Request seperti ini disebut **idempotent**. Pola ini dipakai Stripe dan banyak payment gateway lain.

```sql
-- +goose Up
-- satu baris = satu Idempotency-Key yang pernah dipakai, dan pembayaran yang dibuatnya
CREATE TABLE idempotency_keys (
    key        TEXT PRIMARY KEY,
    booking_id BIGINT      NOT NULL REFERENCES bookings (id),
    payment_id BIGINT      REFERENCES payments (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- +goose Down
DROP TABLE idempotency_keys;
```

`key TEXT PRIMARY KEY`: satu key hanya bisa disimpan sekali. Inilah yang menjaga dari request bersamaan.

## Langkah 16: menyimpan key dan pembayaran bersama

```go
func (r *PaymentGorm) CreateWithKey(ctx context.Context, key string, p *model.Payment) (bool, error) {
	replayed := false
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT key ... ON CONFLICT DO NOTHING.
		//    Kalau transaksi lain baru saja memasukkan key yang sama, PostgreSQL menunggu sampai transaksi itu selesai.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key sudah ada: kembalikan pembayaran yang dibuat request itu
			old, found, err := findByKey(tx, key)
			if err != nil {
				return err
			}
			if !found {
				return model.ErrKeyReused
			}
			*p, replayed = old, true
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini
		if err := tx.Create(p).Error; err != nil {
			return err
		}
		if err := tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error; err != nil {
			return err
		}
		// 3. booking lunas
		return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
	})
	return replayed, err
}
```

- `clause.OnConflict{DoNothing: true}` membuat `INSERT ... ON CONFLICT DO NOTHING`: kalau key sudah ada, tidak error, hanya `RowsAffected == 0`.
- Kalau dua transaksi memasukkan key yang sama bersamaan, PostgreSQL membuat yang kedua **menunggu** sampai yang pertama selesai. Setelah itu, yang kedua melihat key sudah ada, lalu mengambil pembayaran yang dibuat transaksi pertama.
- Key, pembayaran, dan status `paid` disimpan dalam **satu transaksi**. Tidak mungkin ada key tanpa pembayaran, atau pembayaran tanpa key.

## Langkah 16: service dan handler

```go
// Pay membayar booking satu kali untuk satu key. Request ulang dengan key yang sama
// mendapat pembayaran yang sama (replayed = true), tanpa membayar lagi.
func (s *PaymentService) Pay(ctx context.Context, key string, bookingID int64) (model.Payment, bool, error) {
	// 1. key ini pernah dipakai? kirim ulang hasil pertama
	p, found, err := s.payments.FindByKey(ctx, key)
	if err != nil {
		return model.Payment{}, false, err
	}
	if found {
		return sameBooking(p, bookingID, true)
	}
	// 2. booking harus masih pending dan belum lewat batas waktu
	b, err := s.bookings.Get(ctx, bookingID)
	if err != nil {
		return model.Payment{}, false, err
	}
	if b.Status != model.StatusPending || time.Now().After(*b.ExpiresAt) {
		return model.Payment{}, false, model.ErrNotPayable
	}
	// 3. hitung total: harga tiket x jumlah kursi
	e, err := s.events.Get(ctx, b.EventID)
	if err != nil {
		return model.Payment{}, false, err
	}
	// 4. simulasi: anggap uangnya langsung diterima; key, pembayaran, dan status lunas disimpan bersama
	p = model.Payment{BookingID: b.ID, Amount: e.Price * int64(b.Quantity), Status: model.PaymentSucceeded}
	replayed, err := s.payments.CreateWithKey(ctx, key, &p)
	if err != nil {
		return model.Payment{}, false, err
	}
	return sameBooking(p, bookingID, replayed)
}

// sameBooking: satu key hanya untuk satu booking
func sameBooking(p model.Payment, bookingID int64, replayed bool) (model.Payment, bool, error) {
	if p.BookingID != bookingID {
		return model.Payment{}, false, model.ErrKeyReused
	}
	return p, replayed, nil
}
```

- Langkah 1 adalah jalan cepat: key sudah pernah dipakai, langsung kirim hasil lamanya.
- `sameBooking`: satu key hanya untuk satu booking. Key yang dipakai untuk booking lain dijawab `422 idempotency_key_reused`.

```go
func (h *PaymentHandler) pay(c *gin.Context) {
	id, ok := parseID(c)
	if !ok {
		return
	}
	// key unik buatan client (misalnya UUID); klik ulang atau retry memakai key yang sama
	key := c.GetHeader("Idempotency-Key")
	if key == "" || len(key) > 100 {
		writeError(c, http.StatusBadRequest, "idempotency_key_required", "header Idempotency-Key (1-100 characters) is required")
		return
	}
	p, replayed, err := h.svc.Pay(c.Request.Context(), key, id)
	if err != nil {
		fail(c, err)
		return
	}
	if replayed {
		c.Header("Idempotent-Replayed", "true") // jawaban ini salinan dari request pertama
	}
	c.JSON(http.StatusCreated, p)
}
```

Header `Idempotent-Replayed: true` memberi tahu client bahwa jawaban ini salinan, bukan pembayaran baru.

```anim
{
  "title": "Klik dua kali dengan Idempotency-Key yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "c1", "label": "klik 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "c2", "label": "klik 2"}
  ],
  "edges": [
    {"from": "c1", "to": "db", "id": "k1", "label": "INSERT key"},
    {"from": "c2", "to": "db", "id": "k2", "label": "INSERT key: tunggu"},
    {"from": "c1", "to": "db", "id": "p1", "label": "bayar, COMMIT"},
    {"from": "db", "to": "c2", "id": "r2", "label": "key ada: pembayaran 4", "dashed": true},
    {"from": "c2", "to": "c2", "id": "same", "label": "201, Replayed: true"}
  ],
  "steps": [
    {"nodes": ["c1", "db"], "edges": ["k1"], "token": {"edge": "k1", "label": "key"}, "text": "Klik pertama memasukkan key 7f3a9c1e-klik di dalam transaksi."},
    {"nodes": ["c2", "db"], "edges": ["k2"], "token": {"edge": "k2", "label": "key"}, "text": "Klik kedua memasukkan key yang sama. Karena PRIMARY KEY, PostgreSQL menyuruhnya menunggu transaksi pertama."},
    {"nodes": ["c1", "db"], "edges": ["p1"], "token": {"edge": "p1", "label": "Rp"}, "text": "Klik pertama menyimpan pembayaran 4, mencatatnya di key, lalu COMMIT."},
    {"nodes": ["db", "c2"], "edges": ["r2"], "token": {"edge": "r2", "label": "4"}, "text": "Klik kedua lanjut: key sudah ada (0 baris), jadi ia mengambil pembayaran 4, bukan membuat yang baru."},
    {"nodes": ["c2"], "edges": ["same"], "text": "Kedua klik menerima pembayaran yang sama. Uang hanya ditarik satu kali."}
  ]
}
```

## Langkah 16: jalankan dan coba

Booking 3 (kursi 30). Dua klik bersamaan dengan key yang sama:

```bash
{ curl -s -X POST localhost:8080/bookings/3/pay -H 'Idempotency-Key: 7f3a9c1e-klik' &
  curl -s -X POST localhost:8080/bookings/3/pay -H 'Idempotency-Key: 7f3a9c1e-klik' & wait; }
```

```text
{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474543+07:00"} [201]
{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474+07:00"} [201]
```

Keduanya pembayaran **nomor 4**. Retry beberapa saat kemudian, dengan `curl -i`:

```text
HTTP/1.1 201 Created
Content-Type: application/json; charset=utf-8
Idempotent-Replayed: true
Content-Length: 108

{"id":4,"booking_id":3,"amount":150000,"status":"succeeded","created_at":"2026-12-29T15:34:58.556474+07:00"}
```

```text
 id | booking_id | amount |  status
----+------------+--------+-----------
  4 |          3 | 150000 | succeeded

      key      | booking_id | payment_id
---------------+------------+------------
 7f3a9c1e-klik |          3 |          4
```

| Request | Status | Response |
| --- | --- | --- |
| `POST /bookings/3/pay` tanpa header | 400 | `{"error":{"code":"idempotency_key_required","message":"header Idempotency-Key (1-100 characters) is required"}}` |
| `POST /bookings/4/pay` key `7f3a9c1e-klik` | 422 | `{"error":{"code":"idempotency_key_reused","message":"this Idempotency-Key was used for another booking"}}` |
| `POST /bookings/3/pay` key `key-baru` | 409 | `{"error":{"code":"not_payable",...}}` |

## Langkah 16: tapi masih ada kekurangan

Pembayaran kita masih **pura-pura**. Pembeli dengan kartu tanpa saldo membayar booking 4:

```bash
curl -X POST localhost:8080/bookings/4/pay -H 'Idempotency-Key: kartu-kosong-1'
```

```text
{"id":5,"booking_id":4,"amount":150000,"status":"succeeded",...}
```

Langsung `succeeded`, dan booking 4 menjadi `paid`. Di dunia nyata, API kita tidak tahu apakah uangnya masuk. Yang tahu adalah payment gateway, dan jawabannya sering datang **beberapa detik atau menit kemudian** (misalnya setelah pembeli transfer lewat m-banking).

**Sekarang API kita bisa** menerima klik ganda dan retry tanpa pernah menarik uang dua kali.

## Langkah 17: webhook dari payment gateway

Di langkah ini kamu akan menerima hasil pembayaran dari payment gateway lewat **webhook**, dan memastikan webhook itu tidak bisa dipalsukan.

**Masalah:** API kita memutuskan sendiri bahwa pembayaran berhasil.

**Kegunaan:** alurnya menjadi dua tahap:

1. `POST /bookings/:id/pay` membuat pembayaran berstatus `pending`. (Di aplikasi sungguhan, di sini kita juga meminta payment gateway membuat tagihan.)
2. Saat uang masuk atau ditolak, payment gateway memanggil `POST /webhooks/payments` di API kita: "pembayaran 6 `succeeded`".

Masalahnya: alamat webhook bisa dipanggil **siapa saja**. Orang iseng bisa mengirim "pembayaran 6 succeeded" tanpa membayar. Karena itu setiap webhook membawa **tanda tangan**.

## Langkah 17: tanda tangan HMAC

**HMAC-SHA256** adalah cara membuat tanda tangan dari sebuah teks dengan sebuah **secret** (rahasia) yang hanya diketahui payment gateway dan API kita. Tanpa secret itu, tanda tangan yang benar tidak bisa dibuat. Satu huruf saja di body diubah, tanda tangannya berubah total.

```go
// Sign membuat tanda tangan webhook: HMAC-SHA256(secret, timestamp + "." + body), ditulis sebagai hex.
// Hanya yang tahu secret yang bisa membuatnya. Dipakai payment gateway (dan cmd/fakepay).
func Sign(secret, timestamp string, body []byte) string {
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(timestamp + "."))
	mac.Write(body)
	return hex.EncodeToString(mac.Sum(nil))
}

// Verify dipakai API kita: tanda tangan harus cocok, dan timestamp tidak boleh terlalu lama
// (supaya webhook lama yang direkam orang tidak bisa dikirim ulang).
func Verify(secret, timestamp, signature string, body []byte, now time.Time, tolerance time.Duration) error {
	sec, err := strconv.ParseInt(timestamp, 10, 64)
	if err != nil {
		return fmt.Errorf("%w: bad timestamp", model.ErrBadSignature)
	}
	if age := now.Sub(time.Unix(sec, 0)); age > tolerance || age < -tolerance {
		return fmt.Errorf("%w: timestamp too old or in the future", model.ErrBadSignature)
	}
	want := Sign(secret, timestamp, body)
	// hmac.Equal membandingkan dengan waktu yang sama panjang, jadi tidak membocorkan berapa huruf yang cocok
	if !hmac.Equal([]byte(want), []byte(signature)) {
		return fmt.Errorf("%w: signature mismatch", model.ErrBadSignature)
	}
	return nil
}
```

- Yang ditandatangani: `timestamp + "." + body`. Timestamp ikut ditandatangani, jadi tidak bisa diganti.
- Webhook yang lebih tua (atau lebih "masa depan") dari `tolerance` ditolak. Tanpa ini, orang yang pernah menyadap satu webhook bisa mengirimnya ulang kapan saja (**replay attack**).
- `hmac.Equal`, bukan `==`: `==` berhenti di huruf pertama yang berbeda, jadi lama prosesnya membocorkan berapa huruf yang sudah cocok.

## Langkah 17: config secret

```diff
   hold_ttl: 10m # kursi ditahan 10 menit; lewat dari itu booking kedaluwarsa
   expire_every: 30s # seberapa sering worker mencari booking yang kedaluwarsa
+payment:
+  webhook_secret: "ganti-dengan-rahasia-webhook-panjang" # di production isi lewat env APP_PAYMENT_WEBHOOK_SECRET
+  webhook_tolerance: 5m # webhook yang lebih tua dari ini ditolak
```

```diff
 	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
 	check(c.Booking.ExpireEvery >= time.Second, "booking.expire_every must be at least 1s (got %s)", c.Booking.ExpireEvery)
+	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
+	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
+	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
 	return errors.Join(errs...) // nil kalau tidak ada kesalahan
 }
```

Server **menolak jalan** kalau secret masih contoh dari `config.yaml` atau terlalu pendek. Secret asli diisi lewat env, tidak pernah ditulis di file yang masuk git. Membuat secret acak: `openssl rand -hex 32`.

## Langkah 17: handler webhook

```go
// webhook: cek tanda tangan dulu, baru percaya isinya
func (h *PaymentHandler) webhook(c *gin.Context) {
	// tanda tangan dihitung dari byte body yang persis, jadi body dibaca mentah dulu (maks. 64 KiB)
	body, err := io.ReadAll(io.LimitReader(c.Request.Body, 64<<10))
	if err != nil {
		writeError(c, http.StatusBadRequest, "bad_request", "cannot read body")
		return
	}
	err = payment.Verify(h.cfg.WebhookSecret, c.GetHeader("X-Webhook-Timestamp"),
		c.GetHeader("X-Webhook-Signature"), body, time.Now(), h.cfg.WebhookTolerance)
	if err != nil {
		log.Printf("webhook rejected: %v", err)
		writeError(c, http.StatusUnauthorized, "bad_signature", "invalid webhook signature")
		return
	}
	var ev model.WebhookEvent
	if err := binding.JSON.BindBody(body, &ev); err != nil { // JSON + validasi tag binding
		failBind(c, err)
		return
	}
	p, err := h.svc.HandleWebhook(c.Request.Context(), ev)
	if err != nil {
		fail(c, err)
		return
	}
	c.JSON(http.StatusOK, p)
}
```

- Body dibaca **mentah** dulu dengan `io.ReadAll`, karena tanda tangan dihitung dari byte yang persis. `io.LimitReader` membatasinya 64 KiB.
- Baru setelah tanda tangan cocok, body diubah menjadi struct dengan `binding.JSON.BindBody` (JSON + validasi tag `binding`).
- Tanda tangan salah dijawab `401`, dan alasannya hanya ditulis di log.

```diff
 }
 
+// WebhookEvent: isi webhook dari payment gateway
+type WebhookEvent struct {
+	PaymentID int64  `json:"payment_id" binding:"required,gt=0"`
+	Status    string `json:"status" binding:"required,oneof=succeeded failed"`
+}
+
 var (
 	// ErrNotPayable: booking tidak bisa dibayar, misalnya sudah lunas atau sudah kedaluwarsa
```

`oneof=succeeded failed`: status selain dua itu ditolak validasi.

## Langkah 17: Confirm dan payment gateway palsu

`Pay` sekarang membuat pembayaran `pending`, dan `CreateWithKey` tidak lagi mengubah booking menjadi `paid`. Yang mengubahnya adalah `Confirm`, versi paling sederhana dulu:

```go
// Confirm (versi sederhana): langsung ikuti isi webhook
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.Payment, error) {
	var p model.Payment
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.First(&p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if err := tx.Model(&p).Update("status", status).Error; err != nil {
			return err
		}
		if status == model.PaymentSucceeded { // uang masuk: booking lunas
			return tx.Model(&model.Booking{ID: p.BookingID}).Update("status", model.StatusPaid).Error
		}
		return nil
	})
	return p, err
}
```

Untuk mencoba tanpa payment gateway sungguhan, kita membuat program kecil `cmd/fakepay` yang mengirim webhook bertanda tangan, persis seperti payment gateway:

```go
func main() {
	url := flag.String("url", "http://localhost:8080/webhooks/payments", "alamat webhook API")
	id := flag.Int64("payment", 0, "id pembayaran")
	status := flag.String("status", "succeeded", "succeeded atau failed")
	age := flag.Duration("age", 0, "buat webhook seolah-olah dikirim selama ini yang lalu, contoh 10m")
	flag.Parse()
	secret := os.Getenv("APP_PAYMENT_WEBHOOK_SECRET") // secret yang sama dengan API

	body, _ := json.Marshal(map[string]any{"payment_id": *id, "status": *status})
	ts := strconv.FormatInt(time.Now().Add(-*age).Unix(), 10)

	req, _ := http.NewRequest(http.MethodPost, *url, strings.NewReader(string(body)))
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-Webhook-Timestamp", ts)
	req.Header.Set("X-Webhook-Signature", payment.Sign(secret, ts, body))
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()
	answer, _ := io.ReadAll(resp.Body)
	fmt.Printf("sent %s -> %d %s\n", body, resp.StatusCode, answer)
}
```

`-age 10m` membuat webhook seolah-olah dikirim 10 menit lalu, untuk mencoba penolakan webhook lama.

## Langkah 17: jalankan dan coba

Tanpa secret, server menolak jalan:

```text
2026/12/29 15:36:16 config: invalid config:
payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET
exit status 1
```

Dengan secret (`export APP_PAYMENT_WEBHOOK_SECRET=$(openssl rand -hex 32)`, di terminal server dan terminal fakepay). Booking 5 (kursi 40 dan 41):

| Langkah | Hasil |
| --- | --- |
| `POST /bookings/5/pay` key `bayar-5` | 201 `{"id":6,"booking_id":5,"amount":300000,"status":"pending",...}` |
| `GET /bookings/5` | 200 `{"id":5,...,"status":"pending",...}` |
| `go run ./cmd/fakepay -payment 6 -status succeeded` | `sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,...,"status":"succeeded",...}` |
| `GET /bookings/5` | 200 `{"id":5,...,"seats":[40,41],"status":"paid",...}` |

Booking baru menjadi `paid` setelah webhook datang. Lalu dua percobaan curang:

| Percobaan | Hasil |
| --- | --- |
| curl dengan `X-Webhook-Signature: 1234abcd` | 401 `{"error":{"code":"bad_signature","message":"invalid webhook signature"}}` |
| `fakepay -payment 6 -status failed -age 10m` | `sent {"payment_id":6,"status":"failed"} -> 401 {"error":{"code":"bad_signature",...}}` |

```text
2026/12/29 15:36:18 webhook rejected: invalid webhook signature: signature mismatch
2026/12/29 15:36:18 webhook rejected: invalid webhook signature: timestamp too old or in the future
```

## Langkah 17: tapi masih ada kekurangan (1/2)

Payment gateway sungguhan **sering mengirim webhook lebih dari sekali** (kalau jawaban kita lambat, mereka mengirim ulang), dan urutannya **tidak dijamin**. Kita kirim ulang "succeeded" untuk pembayaran 6, lalu "failed" yang datang terlambat:

```text
sent {"payment_id":6,"status":"succeeded"} -> 200 {"id":6,"booking_id":5,"amount":300000,"status":"succeeded",...}
sent {"payment_id":6,"status":"failed"} -> 200 {"id":6,"booking_id":5,"amount":300000,"status":"failed",...}
```

```text
{"id":5,...,"seats":[40,41],"status":"paid",...}
```

```text
 id | booking_id | status
----+------------+--------
  6 |          5 | failed
```

Booking `paid`, tapi pembayarannya `failed`. Data kita bertentangan sendiri: uangnya sudah diterima, tapi tercatat gagal.

## Langkah 17: tapi masih ada kekurangan (2/2)

Kasus kedua, server dijalankan dengan kursi ditahan 5 detik (`APP_BOOKING_HOLD_TTL=5s APP_BOOKING_EXPIRE_EVERY=1s`). Pembeli memesan kursi 60 (booking 8) dan membayar (pembayaran 8), tapi uangnya baru masuk setelah batas waktu:

| Urutan | Hasil |
| --- | --- |
| booking 8, kursi 60, bayar | pembayaran 8 `pending` |
| 8 detik kemudian, `GET /bookings/8` | `{"id":8,...,"seats":[],"status":"expired",...}` |
| orang lain memesan kursi 60 | `{"id":9,...,"seats":[60],"status":"pending",...}` |
| `fakepay -payment 8 -status succeeded` | `-> 200 {"id":8,...,"status":"succeeded",...}` |
| `GET /bookings/8` | `{"id":8,...,"seats":[],"status":"paid",...}` |
| `GET /bookings/9` | `{"id":9,...,"seats":[60],"status":"pending",...}` |

Booking 8 menjadi `paid` **tanpa kursi**, karena kursi 60 sudah milik booking 9. Pembeli pertama membayar dan tidak mendapat apa-apa. `Confirm` mengikuti isi webhook begitu saja, tanpa melihat status saat ini.

**Sekarang API kita bisa** menerima hasil pembayaran dari payment gateway, dan menolak webhook palsu atau lama.

## Langkah 18: state machine

Di langkah ini kamu akan menulis **aturan perpindahan status**: dari status mana ke status mana yang boleh.

**Masalah:** webhook dobel, terlambat, atau datang setelah booking expired merusak status.

**Kegunaan:** booking dan pembayaran adalah **state machine** (mesin status): setiap status hanya boleh pindah ke status tertentu. Booking `paid` tidak boleh kembali ke apa pun. Pembayaran `failed` tidak boleh menjadi `succeeded`. Semua perubahan status lewat satu pemeriksaan yang sama.

```anim
{
  "title": "Status booking dan perpindahannya",
  "layout": "graph",
  "nodes": [
    {"id": "pending", "label": "pending", "sub": "kursi ditahan"},
    {"id": "paid", "label": "paid", "kind": "end"},
    {"id": "expired", "label": "expired", "kind": "end"},
    {"id": "cancelled", "label": "cancelled", "kind": "end"}
  ],
  "edges": [
    {"from": "pending", "to": "paid", "label": "webhook succeeded"},
    {"from": "pending", "to": "expired", "label": "worker"},
    {"from": "pending", "to": "cancelled", "label": "pembeli batal"}
  ],
  "steps": [
    {"nodes": ["pending"], "text": "Booking baru selalu pending: kursinya ditahan sampai expires_at."},
    {"nodes": ["pending", "paid"], "edges": ["pending>paid"], "text": "Webhook succeeded memindahkannya ke paid."},
    {"nodes": ["pending", "expired"], "edges": ["pending>expired"], "text": "Kalau tidak dibayar tepat waktu, worker memindahkannya ke expired dan melepas kursinya."},
    {"nodes": ["pending", "cancelled"], "edges": ["pending>cancelled"], "text": "Pembeli bisa membatalkan sendiri selama masih pending."},
    {"nodes": ["paid", "expired", "cancelled"], "text": "Tiga status ini adalah status akhir: tidak ada panah keluar, jadi tidak bisa berubah lagi."}
  ]
}
```

## Langkah 18: aturan di model

```diff
 // Status booking
 const (
-	StatusPending = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
-	StatusPaid    = "paid"
-	StatusExpired = "expired" // tidak dibayar tepat waktu; kursinya sudah dilepas
+	StatusPending   = "pending" // kursi ditahan, menunggu dibayar sampai ExpiresAt
+	StatusPaid      = "paid"
+	StatusExpired   = "expired"   // tidak dibayar tepat waktu; kursinya sudah dilepas
+	StatusCancelled = "cancelled" // dibatalkan pembeli; kursinya sudah dilepas
 )
+
+// bookingFlow: ke status mana booking boleh pindah dari setiap status (state machine).
+// paid, expired, dan cancelled adalah status akhir: tidak bisa pindah ke mana pun.
+var bookingFlow = map[string][]string{
+	StatusPending: {StatusPaid, StatusExpired, StatusCancelled},
+}
+
+// CanMove: bolehkah booking pindah dari status from ke status to?
+func CanMove(from, to string) bool {
+	return slices.Contains(bookingFlow[from], to)
+}
 
 // Booking: satu pesanan tiket untuk satu event
@@ ... @@
 	ErrSeatTaken   = errors.New("seat is already taken")
 	ErrInvalidSeat = errors.New("seat does not exist")
+	// ErrInvalidTransition: perpindahan status yang tidak ada di bookingFlow, misalnya paid -> cancelled
+	ErrInvalidTransition = errors.New("status change not allowed")
 )
```

Pembayaran mendapat aturan yang sama, ditambah status `refund_needed`: uang sudah masuk, tapi booking-nya sudah expired atau dibatalkan, jadi uangnya harus dikembalikan.

```diff
 	PaymentSucceeded = "succeeded" // uang sudah diterima
 	PaymentFailed    = "failed"    // ditolak, misalnya saldo kurang
+	// PaymentRefundNeeded: uang masuk, tapi bookingnya sudah expired atau cancelled: uang harus dikembalikan
+	PaymentRefundNeeded = "refund_needed"
 )
+
+// paymentFlow: state machine pembayaran. Hanya pending yang boleh berubah.
+var paymentFlow = map[string][]string{
+	PaymentPending: {PaymentSucceeded, PaymentFailed, PaymentRefundNeeded},
+}
+
+// CanMovePayment: bolehkah pembayaran pindah dari status from ke status to?
+func CanMovePayment(from, to string) bool {
+	return slices.Contains(paymentFlow[from], to)
+}
 
 // Payment: satu pembayaran untuk satu booking
@@ ... @@
 }
 
+// WebhookResult: jawaban untuk payment gateway. Result "ignored" = webhook ulangan atau terlambat.
+type WebhookResult struct {
+	Result  string  `json:"result"`
+	Payment Payment `json:"payment"`
+}
+
 // WebhookEvent: isi webhook dari payment gateway
 type WebhookEvent struct {
```

## Langkah 18: Confirm mengikuti state machine

```go
// Confirm mengikuti state machine. Baris pembayaran dan booking dikunci (FOR UPDATE),
// jadi dua webhook untuk pembayaran yang sama diproses satu per satu.
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error) {
	var out model.WebhookResult
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		p := &out.Payment
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// webhook ulangan, atau datang setelah status akhir: tidak mengubah apa pun
		if !model.CanMovePayment(p.Status, status) {
			out.Result = "ignored"
			return nil
		}
		if status == model.PaymentSucceeded {
			var b model.Booking
			if err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, p.BookingID).Error; err != nil {
				return err
			}
			if !model.CanMove(b.Status, model.StatusPaid) {
				status = model.PaymentRefundNeeded // booking sudah expired/cancelled: kursinya mungkin sudah milik orang lain
			} else if err := tx.Model(&b).Update("status", model.StatusPaid).Error; err != nil {
				return err
			}
		}
		out.Result = "updated"
		return tx.Model(p).Update("status", status).Error
	})
	return out, err
}
```

- Baris pembayaran dikunci `FOR UPDATE`. Dua webhook untuk pembayaran yang sama diproses **satu per satu**, dan yang kedua melihat status yang sudah diubah yang pertama.
- `CanMovePayment` gagal (misalnya `succeeded` → `succeeded`, atau `succeeded` → `failed`): tidak ada yang diubah, jawabannya `"ignored"`. Tetap `200`, supaya payment gateway berhenti mengirim ulang.
- Uang masuk untuk booking yang tidak bisa lagi menjadi `paid`: pembayaran ditandai `refund_needed`, bukan `succeeded`. Booking-nya tidak disentuh.

## Langkah 18: batal, dan CHECK untuk status

Pembeli sekarang bisa membatalkan booking `pending` sendiri (`POST /bookings/:id/cancel`):

```go
// Cancel: kunci booking, cek state machine, lalu lepas kursinya
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // misalnya sudah paid atau expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: kembalikan tiket, hapus kursi, lalu ganti status (expired atau cancelled).
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
```

`release` sekarang menerima status tujuan, jadi dipakai bersama oleh worker (`expired`) dan pembatalan (`cancelled`). `ErrInvalidTransition` dijawab `409 invalid_transition`. Seperti langkah 9, database juga ikut menjaga:

```sql
-- +goose Up
-- penjaga terakhir: status hanya boleh salah satu dari daftar ini
ALTER TABLE bookings
    ADD CONSTRAINT bookings_status_check CHECK (status IN ('pending', 'paid', 'expired', 'cancelled'));
ALTER TABLE payments
    ADD CONSTRAINT payments_status_check CHECK (status IN ('pending', 'succeeded', 'failed', 'refund_needed'));

-- +goose Down
ALTER TABLE payments DROP CONSTRAINT payments_status_check;
ALTER TABLE bookings DROP CONSTRAINT bookings_status_check;
```

## Langkah 18: jalankan dan coba

Server dengan kursi ditahan 8 detik. Booking 10 (kursi 70), pembayaran 9. Webhook yang sama dikirim dua kali, lalu "failed" yang terlambat:

```text
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"succeeded"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
sent {"payment_id":9,"status":"failed"} -> 200 {"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}
```

Hanya webhook pertama yang mengubah data. Booking 10 tetap `paid`, pembayaran 9 tetap `succeeded`.

Uang yang datang terlambat: booking 11 (kursi 71), pembayaran 10, lalu ditunggu 11 detik sampai booking-nya `expired`:

```text
sent {"payment_id":10,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":10,"booking_id":11,"amount":150000,"status":"refund_needed",...}}
```

Booking 11 tetap `expired` dengan `"seats":[]`. Pembayarannya ditandai `refund_needed`, jadi tim keuangan tahu uang siapa yang harus dikembalikan.

## Langkah 18: membatalkan

| Request | Status | Response |
| --- | --- | --- |
| `POST /events/1/bookings` `{"seats":[72,73]}` | 201 | `{"id":12,...,"seats":[72,73],"status":"pending",...}` |
| `POST /bookings/12/cancel` | 200 | `{"id":12,...,"seats":[],"status":"cancelled",...}` |
| `POST /bookings/12/cancel` | 409 | `{"error":{"code":"invalid_transition","message":"this booking cannot change to that status"}}` |
| `POST /bookings/10/cancel` (sudah `paid`) | 409 | `{"error":{"code":"invalid_transition",...}}` |
| `GET /events/1/seats` | 200 | `{"event_id":1,"taken":[10,11,20,30,31,40,41,70]}` |

Kursi 72 dan 73 kembali kosong. Dari `psql`, status yang tidak dikenal ditolak:

```sql
UPDATE bookings SET status = 'refunded' WHERE id = 10;
```

```text
ERROR:  new row for relation "bookings" violates check constraint "bookings_status_check"
```

## Langkah 18: tapi masih ada kekurangan

Pembeli membuka halaman bayar di **dua tab**. Setiap tab membuat Idempotency-Key sendiri (`tab-1` dan `tab-2`), jadi menurut langkah 16 keduanya permintaan berbeda:

```text
{"id":11,"booking_id":13,"amount":150000,"status":"pending",...} [201]
{"id":12,"booking_id":13,"amount":150000,"status":"pending",...} [201]
```

Pembeli membayar di kedua tab, dan payment gateway mengirim dua webhook:

```text
sent {"payment_id":11,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":11,...,"status":"succeeded",...}}
sent {"payment_id":12,"status":"succeeded"} -> 200 {"result":"updated","payment":{"id":12,...,"status":"refund_needed",...}}
```

```text
 id | booking_id | amount |    status
----+------------+--------+---------------
 11 |         13 | 150000 | succeeded
 12 |         13 | 150000 | refund_needed
```

State machine mencegah data rusak (pembayaran kedua ditandai `refund_needed`), tapi uangnya **sudah ditarik dua kali**. Lebih baik pembayaran kedua tidak pernah dibuat.

**Sekarang API kita bisa** menerima webhook dobel, terlambat, atau tidak berurutan tanpa merusak status, dan pembeli bisa membatalkan booking.

## Langkah 19: satu pembayaran aktif per booking

Di langkah ini kamu akan membuat database menolak pembayaran kedua selama yang pertama masih berjalan atau sudah berhasil.

**Masalah:** dua tab dengan dua key membuat dua pembayaran untuk satu booking.

**Kegunaan:** **partial unique index**: aturan UNIQUE yang hanya berlaku untuk sebagian baris. Di sini: `booking_id` harus unik **di antara pembayaran yang `pending` atau `succeeded`**. Pembayaran `failed` tidak dihitung, jadi pembeli tetap bisa mencoba lagi setelah gagal.

```sql
-- +goose Up
-- data lama: kalau satu booking punya lebih dari satu pembayaran aktif, yang pertama dibiarkan,
-- sisanya ditandai refund_needed (uangnya harus dikembalikan)
UPDATE payments p
SET status = 'refund_needed'
WHERE p.status IN ('pending', 'succeeded')
  AND EXISTS (
    SELECT 1 FROM payments q
    WHERE q.booking_id = p.booking_id AND q.status IN ('pending', 'succeeded') AND q.id < p.id
  );

-- satu booking hanya boleh punya satu pembayaran yang sedang berjalan atau sudah berhasil
CREATE UNIQUE INDEX payments_one_active_per_booking
    ON payments (booking_id) WHERE status IN ('pending', 'succeeded');

-- +goose Down
DROP INDEX payments_one_active_per_booking;
```

Bagian pertama membereskan data lama dulu (pelajaran dari langkah 9: index tidak bisa dibuat selama ada data yang melanggarnya).

## Langkah 19: menerjemahkan error

```diff
 			return nil
 		}
-		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini
-		if err := tx.Create(p).Error; err != nil {
+		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini.
+		//    Index payments_one_active_per_booking menolak pembayaran aktif kedua untuk booking yang sama.
+		err := tx.Create(p).Error
+		if errors.Is(err, gorm.ErrDuplicatedKey) {
+			return model.ErrPaymentExists // ROLLBACK: key ini juga batal, jadi boleh dipakai lagi
+		}
+		if err != nil {
 			return err
 		}
```

`ErrPaymentExists` dijawab `409 payment_exists`. Karena transaksinya ROLLBACK, key yang dipakai juga ikut batal, jadi boleh dipakai lagi nanti.

## Langkah 19: jalankan dan coba

Saat start, migration membereskan data lama: booking 2 dari langkah 15 punya dua pembayaran `succeeded`:

```text
 id | booking_id |    status
----+------------+---------------
  2 |          2 | succeeded
  3 |          2 | refund_needed
```

Dua tab untuk booking 14 (kursi 90):

| Langkah | Hasil |
| --- | --- |
| `POST /bookings/14/pay` key `tab-a` | 201 `{"id":13,"booking_id":14,"amount":150000,"status":"pending",...}` |
| `POST /bookings/14/pay` key `tab-b` | 409 `{"error":{"code":"payment_exists","message":"this booking already has a payment in progress or paid"}}` |
| `fakepay -payment 13 -status failed` | `-> 200 {"result":"updated","payment":{"id":13,...,"status":"failed",...}}` |
| `POST /bookings/14/pay` key `tab-b` | 201 `{"id":15,"booking_id":14,"amount":150000,"status":"pending",...}` |
| `fakepay -payment 15 -status succeeded` | `-> 200 {"result":"updated","payment":{"id":15,...,"status":"succeeded",...}}` |
| `GET /bookings/14` | 200 `{"id":14,...,"seats":[90],"status":"paid",...}` |

Tab kedua ditolak selama pembayaran pertama masih berjalan. Setelah pembayaran pertama gagal, mencoba lagi boleh, dan berhasil. (Nomor 14 terlewat karena `INSERT` yang di-ROLLBACK tetap memakai satu nomor dari `BIGSERIAL`.)

## Langkah 19: tapi masih ada kekurangan

Alur booking dan pembayaran sudah aman. Sekarang lihat **siapa** yang memakainya. Pembeli memesan kursi 95 dan 96 (booking 15). Orang lain, cukup dengan menebak nomor:

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings/15` | 200 | `{"id":15,...,"seats":[95,96],"status":"pending",...}` |
| `POST /bookings/15/cancel` | 200 | `{"id":15,...,"seats":[],"status":"cancelled",...}` |

Orang asing bisa melihat dan **membatalkan** booking milik orang lain. API kita tidak tahu siapa yang memesan. Siapa pun juga bisa membuat dan mengubah event.

**Sekarang API kita bisa** memastikan satu booking hanya punya satu pembayaran yang berjalan atau berhasil.

## Langkah 20: register, login, dan token JWT

Di langkah ini kamu akan membuat akun user, dan mewajibkan login untuk memesan.

**Masalah:** API tidak tahu siapa yang memesan, jadi siapa pun bisa melihat dan membatalkan booking orang lain.

**Kegunaan:** caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 29 sampai 32: password disimpan sebagai hash **bcrypt**, login menghasilkan token **JWT**, dan middleware memeriksa token di setiap request. Penjelasan lengkapnya ada di [JWT: Pengantar](#jwt--pengantar). Yang baru di sini: setiap booking mendapat **pemilik**.

```sql
-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- pemilik booking; NULL untuk booking lama yang dibuat sebelum ada login
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
DROP TABLE users;
```

`bookings.user_id` boleh `NULL`, untuk booking lama yang dibuat sebelum ada login.

```go
// User: akun pembeli
type User struct {
	ID           int64     `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
	CreatedAt    time.Time `json:"created_at"`
}

// RegisterInput: bcrypt hanya membaca 72 byte pertama, jadi password dibatasi 72
type RegisterInput struct {
	Email    string `json:"email" binding:"required,email,max=254"`
	Password string `json:"password" binding:"required,min=8,max=72"`
}

type LoginInput struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required"`
}

var (
	ErrEmailTaken = errors.New("email already registered")
	ErrBadLogin   = errors.New("wrong email or password")
)
```

`json:"-"`: hash password tidak pernah ikut dikirim ke client.

## Langkah 20: AuthService

```go
// Login mengembalikan token kalau email dan password cocok
func (s *AuthService) Login(ctx context.Context, in model.LoginInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(strings.TrimSpace(in.Email)))
	if errors.Is(err, model.ErrNotFound) {
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password)) // kerja yang sama, hasil dibuang
		return "", model.ErrBadLogin
	}
	if err != nil {
		return "", err
	}
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", model.ErrBadLogin
	}
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // id user
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
}

// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id user
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```

- Email yang tidak terdaftar tetap menjalankan `bcrypt` dengan hash palsu (`dummyHash`). Tanpa ini, login dengan email tidak terdaftar menjawab jauh lebih cepat, dan penyerang bisa menebak email mana yang terdaftar.
- Token berisi `sub` (id user) dan `exp` (kedaluwarsa, 15 menit), ditandatangani dengan HMAC-SHA256, sama seperti webhook di langkah 17.
- `WithValidMethods` menolak token dengan algoritma lain, `WithExpirationRequired` menolak token tanpa `exp`.

`auth.secret` diperiksa saat start seperti secret webhook: minimal 32 karakter, bukan contoh dari `config.yaml`. Isi lewat `APP_AUTH_SECRET`.

## Langkah 20: middleware RequireLogin

```go
// RequireLogin: route di belakangnya hanya untuk request dengan header Authorization: Bearer <token> yang valid
func RequireLogin(auth *service.AuthService) gin.HandlerFunc {
	return func(c *gin.Context) {
		token, ok := strings.CutPrefix(c.GetHeader("Authorization"), "Bearer ")
		id, err := auth.ParseToken(token)
		if !ok || err != nil {
			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
				"code": "unauthorized", "message": "login required: send a valid Bearer token",
			}})
			return
		}
		c.Set("userID", id) // dibaca handler lewat UserID(c)
		c.Next()
	}
}

// UserID: id user yang sedang login (diisi RequireLogin)
func UserID(c *gin.Context) int64 {
	return c.GetInt64("userID")
}
```

`c.Set("userID", id)` menitipkan id user ke context Gin, dan handler membacanya dengan `middleware.UserID(c)`. Route booking dan pembayaran sekarang dipasang di belakang middleware ini:

```diff
 }
 
-func (h *BookingHandler) Register(r *gin.Engine) {
-	r.POST("/events/:id/bookings", h.book)
+// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth)
+func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
+	r.POST("/events/:id/bookings", auth, h.book)
 	r.GET("/events/:id/seats", h.seats)
-	r.GET("/bookings/:id", h.get)
-	r.POST("/bookings/:id/cancel", h.cancel)
+	r.GET("/bookings/:id", auth, h.get)
+	r.POST("/bookings/:id/cancel", auth, h.cancel)
 }
 
@@ ... @@
 		return
 	}
-	b, err := h.svc.Book(c.Request.Context(), eventID, in)
+	b, err := h.svc.Book(c.Request.Context(), middleware.UserID(c), eventID, in)
 	if err != nil {
 		fail(c, err)
```

Service `Book` menerima `userID` dan mengisinya ke `Booking.UserID`. `GET /events/:id/seats` tetap terbuka: siapa saja boleh melihat kursi kosong.

## Langkah 20: jalankan dan coba

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/register` budi, `rahasia123` | 201 | `{"id":1,"email":"budi@example.com","created_at":"..."}` |
| `POST /auth/register` budi lagi | 409 | `{"error":{"code":"email_taken","message":"email is already registered"}}` |
| `POST /auth/register` ani, `pendek` | 400 | `{"error":{"code":"validation_failed","fields":{"password":"min=8"},...}}` |
| `POST /auth/register` ani, `rahasiaani` | 201 | `{"id":3,"email":"ani@example.com",...}` |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |
| `POST /events/1/bookings` tanpa token | 401 | `{"error":{"code":"unauthorized","message":"login required: send a valid Bearer token"}}` |
| `POST /events/1/bookings` token budi | 201 | `{"id":16,"event_id":1,"user_id":1,"quantity":1,"seats":[1],"status":"pending",...}` |
| `POST /events/1/bookings` token `xxx.yyy.zzz` | 401 | `{"error":{"code":"unauthorized",...}}` |

Booking 16 sekarang tercatat milik user 1 (`"user_id":1`). Id 2 terlewat karena `INSERT` budi yang kedua ditolak UNIQUE.

## Langkah 20: tapi masih ada kekurangan

Login saja tidak cukup. Ani login dengan akunnya sendiri, lalu membuka booking budi:

| Request (token ani) | Status | Response |
| --- | --- | --- |
| `GET /bookings/16` | 200 | `{"id":16,"event_id":1,"user_id":1,...,"seats":[1],"status":"pending",...}` |
| `POST /bookings/16/cancel` | 200 | `{"id":16,"event_id":1,"user_id":1,...,"seats":[],"status":"cancelled",...}` |

Ani **membatalkan booking budi**. Lalu tanpa token sama sekali, `POST /events` dengan `{"name":"Konser Palsu",...,"price":1,"quota":5}`:

```text
{"id":3,"name":"Konser Palsu","starts_at":"2027-06-01T19:00:00+07:00","price":1,"quota":5,"sold":0,"version":1} [201]
```

Siapa pun bisa membuat event. API kita tahu **siapa** user-nya, tapi belum memeriksa **apa yang boleh** ia lakukan.

**Sekarang API kita bisa** mendaftarkan user, memberi token saat login, dan mencatat pemilik setiap booking.

## Langkah 21: admin dan pemilik booking

Di langkah ini kamu akan membatasi dua hal: hanya **admin** yang boleh membuat dan mengubah event, dan hanya **pemilik** yang boleh melihat, membatalkan, dan membayar bookingnya.

**Masalah:** ani bisa membatalkan booking budi, dan siapa pun bisa membuat event.

**Kegunaan:** dua jenis pemeriksaan yang berbeda:

- **Role** (peran): apakah user ini admin? Diperiksa middleware, karena berlaku untuk seluruh route.
- **Kepemilikan**: apakah booking **ini** milik user ini? Diperiksa service, karena harus membaca booking-nya dulu.

```sql
-- +goose Up
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
    CONSTRAINT users_role_check CHECK (role IN ('customer', 'admin'));

-- +goose Down
ALTER TABLE users DROP COLUMN role;
```

```diff
 )
 
-// User: akun pembeli
+// Role user
+const (
+	RoleCustomer = "customer" // pembeli: hanya mengurus booking miliknya sendiri
+	RoleAdmin    = "admin"    // pengelola: boleh membuat dan mengubah event
+)
+
+// User: akun pembeli atau admin
 type User struct {
 	ID           int64     `json:"id"`
 	Email        string    `json:"email"`
+	Role         string    `json:"role" gorm:"default:customer"`
 	PasswordHash string    `json:"-"` // hash bcrypt; tidak pernah dikirim ke client
 	CreatedAt    time.Time `json:"created_at"`
```

## Langkah 21: role di dalam token

```diff
 	"booking/internal/repository"
 )
+
+// claims: isi token. Role ikut disimpan, jadi middleware tidak perlu bertanya ke database.
+type claims struct {
+	Role string `json:"role"`
+	jwt.RegisteredClaims
+}
 
 // AuthService: register, login, dan token JWT
@@ ... @@
 	}
 	now := time.Now()
-	claims := jwt.RegisteredClaims{
+	c := claims{Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{
 		Subject:   strconv.FormatInt(u.ID, 10), // id user
 		IssuedAt:  jwt.NewNumericDate(now),
 		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
-	}
-	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString(s.secret)
+	}}
+	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(s.secret)
 }
 
-// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id user
-func (s *AuthService) ParseToken(token string) (int64, error) {
-	var claims jwt.RegisteredClaims
-	_, err := jwt.ParseWithClaims(token, &claims, func(*jwt.Token) (any, error) { return s.secret, nil },
+// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id dan role user
+func (s *AuthService) ParseToken(token string) (int64, string, error) {
+	var c claims
+	_, err := jwt.ParseWithClaims(token, &c, func(*jwt.Token) (any, error) { return s.secret, nil },
 		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
 	if err != nil {
-		return 0, err
+		return 0, "", err
 	}
-	return strconv.ParseInt(claims.Subject, 10, 64)
+	id, err := strconv.ParseInt(c.Subject, 10, 64)
+	return id, c.Role, err
 }
```

Role ikut disimpan di token, jadi middleware tidak perlu membaca database di setiap request. Akibatnya: kalau role user diubah, token lamanya masih membawa role lama sampai ia login lagi.

```go
// RequireAdmin dipasang setelah RequireLogin: user yang bukan admin mendapat 403
func RequireAdmin() gin.HandlerFunc {
	return func(c *gin.Context) {
		if c.GetString("role") != model.RoleAdmin {
			c.AbortWithStatusJSON(http.StatusForbidden, gin.H{"error": gin.H{
				"code": "forbidden", "message": "admin only",
			}})
			return
		}
		c.Next()
	}
}
```

```diff
 }
 
-func (h *EventHandler) Register(r *gin.Engine) {
+// Register: membaca event boleh siapa saja; membuat dan mengubah hanya admin
+func (h *EventHandler) Register(r *gin.Engine, login, admin gin.HandlerFunc) {
 	r.GET("/events", h.list)
 	r.GET("/events/:id", h.get)
-	r.POST("/events", h.create)
-	r.PUT("/events/:id", h.update)
+	r.POST("/events", login, admin, h.create)
+	r.PUT("/events/:id", login, admin, h.update)
 }
 
```

Middleware dijalankan berurutan: `login` dulu (mengisi role), baru `admin` (memeriksanya).

## Langkah 21: kepemilikan di service

```diff
 }
 
-func (s *BookingService) Get(ctx context.Context, id int64) (model.Booking, error) {
-	return s.bookings.Get(ctx, id)
+// Get: booking milik orang lain dijawab "tidak ada" (404), supaya tidak bocor apakah id itu dipakai
+func (s *BookingService) Get(ctx context.Context, userID, id int64) (model.Booking, error) {
+	b, err := s.bookings.Get(ctx, id)
+	if err != nil {
+		return model.Booking{}, err
+	}
+	if b.UserID == nil || *b.UserID != userID {
+		return model.Booking{}, model.ErrNotFound
+	}
+	return b, nil
+}
+
+func (s *BookingService) ListMine(ctx context.Context, userID int64) ([]model.Booking, error) {
+	return s.bookings.ListByUser(ctx, userID)
 }
 
 // Cancel: hanya booking pending yang boleh dibatalkan (lihat model.CanMove)
-func (s *BookingService) Cancel(ctx context.Context, id int64) (model.Booking, error) {
+func (s *BookingService) Cancel(ctx context.Context, userID, id int64) (model.Booking, error) {
+	if _, err := s.Get(ctx, userID, id); err != nil { // hanya pemiliknya
+		return model.Booking{}, err
+	}
 	return s.bookings.Cancel(ctx, id)
 }
```

- Booking milik orang lain dijawab **404**, bukan 403. Dengan 403, penyerang tahu bahwa booking nomor itu ada.
- `Cancel` memanggil `Get` dulu, jadi aturan kepemilikannya hanya ditulis sekali.
- `Pay` di `PaymentService` mendapat pemeriksaan yang sama di langkah pertamanya.
- Route baru `GET /bookings`: daftar booking milik user yang login (`ListByUser` mengambil semua kursinya dalam satu query, bukan satu query per booking).

## Langkah 21: jalankan dan coba

Setelah migration, semua user menjadi `customer`. Budi dijadikan admin lewat `psql` (`UPDATE users SET role = 'admin' WHERE email = 'budi@example.com'`):

| Request | Status | Response |
| --- | --- | --- |
| `POST /events` token ani | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` tanpa token | 401 | `{"error":{"code":"unauthorized",...}}` |
| `POST /events` token lama budi | 403 | `{"error":{"code":"forbidden","message":"admin only"}}` |
| `POST /events` token budi setelah login lagi | 201 | `{"id":4,"name":"Festival Kopi",...,"quota":200,...}` |

Baris ketiga membuktikan catatan di slide sebelumnya: token lama budi masih membawa role `customer`.

Ani memesan kursi 5 dan 6 (booking 17):

| Request | Status | Response |
| --- | --- | --- |
| `GET /bookings` token ani | 200 | `[{"id":17,"event_id":1,"user_id":3,"quantity":2,"seats":[5,6],...}]` |
| `GET /bookings/17` token budi | 404 | `{"error":{"code":"not_found","message":"not found"}}` |
| `POST /bookings/17/cancel` token budi | 404 | `{"error":{"code":"not_found",...}}` |
| `POST /bookings/17/pay` token budi | 404 | `{"error":{"code":"not_found",...}}` |
| `GET /bookings/17` token ani | 200 | `{"id":17,...,"seats":[5,6],"status":"pending",...}` |

Untuk budi, booking ani seolah-olah tidak ada. Bookingnya tetap utuh.

## Langkah 21: tapi masih ada kekurangan

Halaman detail event dibuka terus oleh calon pembeli: setiap orang yang memilih kursi memanggil `GET /events/1` berkali-kali. Kita hitung berapa kali PostgreSQL membaca tabel `events` (statistik bawaan PostgreSQL):

```sql
SELECT seq_scan + coalesce(idx_scan, 0) AS total_reads FROM pg_stat_user_tables WHERE relname = 'events';
```

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 682 |
| setelah 200 kali `GET /events/1` | 882 |

200 request = **200 kali membaca database**, untuk data yang sama persis. Saat penjualan tiket dibuka, ribuan orang membuka halaman yang sama, dan semuanya mengantre di database yang juga sedang sibuk melayani booking.

**Sekarang API kita bisa** membedakan admin dan pembeli, dan menjaga setiap booking hanya untuk pemiliknya.

## Langkah 22: Redis cache untuk detail event

Di langkah ini kamu akan menyimpan salinan detail event di **Redis**, supaya request berikutnya tidak perlu ke database.

**Masalah:** setiap `GET /events/:id` membaca database.

**Kegunaan:** pola **cache-aside**, sama dengan [API Toko Online](#dari-nol--slides) langkah 16 sampai 18 (penjelasan lengkap di [Caching: Cache-Aside](#caching--cache-aside)). Bedanya ada di data yang di-cache: `sold` di event berubah **setiap kali ada booking**. Karena itu:

- TTL dibuat **pendek** (5 detik). Paling lama 5 detik, angka `sold` di halaman event boleh sedikit tertinggal.
- Salinan **dihapus** setiap kali `sold` berubah (booking, batal, expired) atau event diedit.
- Yang penting: cache hanya untuk **menampilkan**. Keputusan "masih ada kursi?" tetap diambil database di dalam `UPDATE` bersyarat. Cache yang basi tidak akan pernah membuat tiket terjual melebihi kuota.

```bash
go get github.com/redis/go-redis/v9
```

```diff
   secret: "ganti-dengan-rahasia-jwt-yang-panjang" # di production isi lewat env APP_AUTH_SECRET
   token_ttl: 15m # token berlaku 15 menit
+redis:
+  addr: "localhost:6379"
+cache:
+  event_ttl: 5s # pendek, karena jumlah tiket terjual terus berubah
```

## Langkah 22: EventCache

```go
// EventCache: salinan detail event di Redis (pola cache-aside).
// Umurnya pendek, dan dihapus setiap kali jumlah tiket terjual berubah.
type EventCache struct {
	rdb *redis.Client
	cfg config.CacheConfig
}

func NewEventCache(rdb *redis.Client, cfg config.CacheConfig) *EventCache {
	return &EventCache{rdb: rdb, cfg: cfg}
}

// key: awalan nama app + versi bentuk data, contoh "booking:event:v1:7"
func eventKey(id int64) string {
	return fmt.Sprintf("booking:event:v1:%d", id)
}

// Get: ok = false kalau tidak ada di cache (MISS). Redis bermasalah juga dianggap MISS.
func (c *EventCache) Get(ctx context.Context, id int64) (model.Event, bool) {
	var e model.Event
	data, err := c.rdb.Get(ctx, eventKey(id)).Bytes()
	if err != nil {
		if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
			log.Printf("cache get %d: %v", id, err)
		}
		return e, false
	}
	return e, json.Unmarshal(data, &e) == nil
}

func (c *EventCache) Set(ctx context.Context, e model.Event) {
	data, err := json.Marshal(e)
	if err == nil {
		err = c.rdb.Set(ctx, eventKey(e.ID), data, c.cfg.EventTTL).Err()
	}
	if err != nil {
		log.Printf("cache set %d: %v", e.ID, err) // cache gagal tidak membuat request gagal
	}
}

// Forget menghapus salinan event; dipanggil setiap kali sold atau isi event berubah
func (c *EventCache) Forget(ctx context.Context, ids ...int64) {
	keys := make([]string, len(ids))
	for i, id := range ids {
		keys[i] = eventKey(id)
	}
	if err := c.rdb.Del(ctx, keys...).Err(); err != nil {
		log.Printf("cache forget %v: %v", ids, err)
	}
}
```

- Key memakai awalan nama app dan versi (`booking:event:v1:7`). Kalau bentuk `Event` berubah, ganti ke `v2`, dan salinan lama otomatis tidak terbaca.
- Redis bermasalah = dianggap MISS dan dicatat di log. Request tetap dilayani dari database.

## Langkah 22: memakai cache

```diff
 }
 
-func (s *EventService) Get(ctx context.Context, id int64) (model.Event, error) {
-	return s.repo.Get(ctx, id)
+// Get: cek Redis dulu (hit = true), kalau tidak ada baru ke database lalu disimpan ke Redis
+func (s *EventService) Get(ctx context.Context, id int64) (e model.Event, hit bool, err error) {
+	if cached, ok := s.cache.Get(ctx, id); ok {
+		return cached, true, nil
+	}
+	e, err = s.repo.Get(ctx, id)
+	if err != nil {
+		return e, false, err
+	}
+	s.cache.Set(ctx, e)
+	return e, false, nil
 }
 
@@ ... @@
 func (s *EventService) Update(ctx context.Context, id int64, in model.EventUpdate) (model.Event, error) {
 	e := model.Event{ID: id, Name: strings.TrimSpace(in.Name), StartsAt: in.StartsAt, Price: in.Price, Quota: in.Quota, Version: in.Version}
-	err := s.repo.Update(ctx, &e)
-	return e, err
+	if err := s.repo.Update(ctx, &e); err != nil {
+		return e, err
+	}
+	s.cache.Forget(ctx, id) // isi event berubah: salinan lama dibuang
+	return e, nil
 }
```

Handler menambah header `X-Cache: HIT` atau `MISS`, supaya kita bisa melihat dari mana jawabannya. `BookingService` memanggil `cache.Forget` setelah `Book` dan `Cancel` berhasil:

```diff
 	expires := time.Now().Add(s.holdTTL)
 	b := model.Booking{EventID: eventID, UserID: &userID, Status: model.StatusPending, ExpiresAt: &expires}
-	err := s.bookings.Book(ctx, &b, in.Seats)
-	return b, err
+	if err := s.bookings.Book(ctx, &b, in.Seats); err != nil {
+		return model.Booking{}, err
+	}
+	s.cache.Forget(ctx, eventID) // sold berubah
+	return b, nil
 }
 
@@ ... @@
 		return model.Booking{}, err
 	}
-	return s.bookings.Cancel(ctx, id)
+	b, err := s.bookings.Cancel(ctx, id)
+	if err == nil {
+		s.cache.Forget(ctx, b.EventID) // sold berubah
+	}
+	return b, err
 }
 
```

Worker juga: `ExpireDue` sekarang mengembalikan booking yang dilepas, dan `Expirer` menghapus cache event-nya. Di `main.go`, client Redis dibuat dengan batas waktu pendek, lalu di-`Ping` saat start.

## Langkah 22: jalankan dan coba

```bash
curl -s -D - localhost:8080/events/1 | grep -E 'X-Cache|"id"'
```

| Urutan | `X-Cache` | `sold` |
| --- | --- | --- |
| `GET /events/1` | MISS | 12 |
| `GET /events/1` | HIT | 12 |
| ani memesan kursi 7 (201) | | |
| `GET /events/1` | MISS | 13 |
| `GET /events/1` | HIT | 13 |

Isi Redis setelah request pertama (`redis-cli GET booking:event:v1:1` dan `TTL`):

```text
{"id":1,"name":"Konser Senja","starts_at":"2027-03-01T19:00:00+07:00","price":150000,"quota":100,"sold":12,"version":1}
5
```

Setelah ani memesan, `EXISTS booking:event:v1:1` menjawab `0`: key-nya sudah dihapus, jadi request berikutnya membaca `sold` 13 yang baru. Hitungan baca database:

| Kapan | `total_reads` |
| --- | --- |
| sebelum | 894 |
| setelah 200 kali `GET /events/1` | 895 |

200 request, hanya **1 kali** membaca database.

## Langkah 22: tapi masih ada kekurangan

Event "Festival Kopi" (id 4) punya 200 kursi. Ani menulis skrip kecil yang mengirim 100 request booking, satu kursi per request, 10 sekaligus:

```bash
seq 1 100 | xargs -P 10 -I{} curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8080/events/4/bookings \
  -H "Authorization: Bearer $ANI" -H 'Content-Type: application/json' -d '{"seats":[{}]}' | sort | uniq -c
```

```text
    100 201
took .396859980 s
```

```text
{"id":4,"name":"Festival Kopi",...,"quota":200,"sold":100,"version":1}
```

Dalam **0,4 detik**, satu orang menahan **setengah** kursi konser. Semua booking sah (ia login, kursinya kosong), tapi pembeli lain tidak punya kesempatan. Inilah cara kerja calo dengan bot.

**Sekarang API kita bisa** melayani detail event dari Redis, tanpa membebani database.

## Langkah 23: rate limit per user

Di langkah ini kamu akan membatasi berapa kali satu user boleh memesan per menit.

**Masalah:** satu user dengan skrip bisa menahan ratusan kursi dalam hitungan detik.

**Kegunaan:** **rate limit**: paling banyak 10 request booking per menit per user. Kelebihannya dijawab **429 Too Many Requests**. Hitungannya disimpan di Redis (library `redis_rate`), jadi tetap benar walaupun API berjalan di beberapa server. Dasar-dasarnya sama dengan API Toko Online langkah 28 dan 34 ([Rate Limit: Middleware](#rate-limit--middleware)). Di sini limitnya **per user**, karena route booking sudah wajib login.

```bash
go get github.com/go-redis/redis_rate/v10
```

```diff
 cache:
   event_ttl: 5s # pendek, karena jumlah tiket terjual terus berubah
+rate:
+  book_per_minute: 10 # satu user paling banyak 10 request booking per menit
```

## Langkah 23: middleware RateLimitPerUser

```go
// RateLimitPerUser: satu user paling banyak perMinute request per menit untuk route ini.
// Dipasang setelah RequireLogin, karena butuh id user. Hitungannya disimpan di Redis,
// jadi tetap benar walaupun API berjalan di beberapa server.
func RateLimitPerUser(limiter *redis_rate.Limiter, name string, perMinute int) gin.HandlerFunc {
	return func(c *gin.Context) {
		key := fmt.Sprintf("booking:%s:user:%d", name, UserID(c)) // redis_rate menambah awalan "rate:"
		res, err := limiter.Allow(c.Request.Context(), key, redis_rate.PerMinute(perMinute))
		if err != nil {
			log.Printf("rate limit: %v", err) // Redis bermasalah: request tetap dilayani
			c.Next()
			return
		}
		c.Header("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			// Retry-After: berapa detik lagi boleh mencoba (dibulatkan ke atas)
			c.Header("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			c.AbortWithStatusJSON(http.StatusTooManyRequests, gin.H{"error": gin.H{
				"code": "rate_limited", "message": "too many requests, try again later",
			}})
			return
		}
		c.Next()
	}
}
```

- Key per route dan per user, misalnya `booking:book:user:3`.
- Redis bermasalah: request tetap dilayani (**fail-open**). Rate limit melindungi, tapi tidak boleh membuat seluruh booking mati hanya karena Redis.
- `X-RateLimit-Remaining` memberi tahu sisa jatah, `Retry-After` kapan boleh mencoba lagi.

Dipasang setelah `RequireLogin`, karena butuh id user:

```diff
 }
 
-// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth)
-func (h *BookingHandler) Register(r *gin.Engine, auth gin.HandlerFunc) {
-	r.POST("/events/:id/bookings", auth, h.book)
+// Register: memesan, melihat, dan membatalkan booking harus login (middleware auth).
+// Memesan juga dibatasi per user (middleware limit).
+func (h *BookingHandler) Register(r *gin.Engine, auth, limit gin.HandlerFunc) {
+	r.POST("/events/:id/bookings", auth, limit, h.book)
 	r.GET("/events/:id/seats", h.seats)
 	r.GET("/bookings", auth, h.listMine)
```

## Langkah 23: jalankan dan coba

Skrip yang sama, untuk event "Festival Teh" (id 5, 200 kursi):

```text
     10 201
     90 429
```

```text
{"id":5,"name":"Festival Teh",...,"quota":200,"sold":10,"version":1}
```

Ani hanya mendapat 10 kursi. Request berikutnya, dengan `curl -i`:

```text
HTTP/1.1 429 Too Many Requests
Content-Type: application/json; charset=utf-8
Retry-After: 6
X-Ratelimit-Remaining: 0
Content-Length: 80

{"error":{"code":"rate_limited","message":"too many requests, try again later"}}
```

Budi memesan di saat yang sama, dan tidak terpengaruh:

```text
HTTP/1.1 201 Created
X-Ratelimit-Remaining: 9
```

Key di Redis (`redis-cli --scan --pattern 'rate:*'`), satu per user. `redis_rate` menambah awalan `rate:` sendiri:

```text
rate:booking:book:user:1
rate:booking:book:user:3
```

## Langkah 23: tapi masih ada kekurangan

Fitur API kita sudah lengkap. Sekarang bayangkan pukul 2 pagi, database bermasalah, dan pembeli melapor "error". Kita matikan PostgreSQL sebentar, lalu dua pembeli membuka dua halaman (`GET /events/1` dan `GET /events`). Keduanya menerima:

```text
{"error":{"code":"internal","message":"something went wrong"}}
```

Log server:

```text
2026/12/29 15:48:22 /home/jason/golang-development/dari-nol-wip/booking/run/step23/internal/repository/event.go:39 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
2026/12/29 15:48:22 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/29 - 15:48:22 | 500 |   1.31ms |       127.0.0.1 | GET      "/events/1"
2026/12/29 15:48:22 /home/jason/golang-development/dari-nol-wip/booking/run/step23/internal/repository/event.go:33 failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
2026/12/29 15:48:22 error: failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused
[GIN] 2026/12/29 - 15:48:22 | 500 | 465.523µs |       127.0.0.1 | GET      "/events"
```

Masalahnya:

- Response ke pembeli tidak membawa nomor apa pun yang bisa ia laporkan.
- Baris log tidak punya penanda request. Dengan ratusan request per detik, mustahil tahu baris error mana milik pembeli yang mana.
- Tiga jenis log bercampur (GORM, `log.Printf`, Gin), masing-masing dengan bentuk sendiri, susah dicari dengan alat.
- Setiap handler memanggil `fail(...)` sendiri. Satu handler yang lupa, error-nya hilang.

**Sekarang API kita bisa** membatasi jumlah booking per user, sehingga bot tidak bisa memborong kursi.

## Langkah 24: request ID, slog, dan error di satu tempat

Di langkah ini kamu akan memberi setiap request sebuah **ID**, menulis semua log dalam satu bentuk, dan menjawab semua error di **satu** middleware.

**Masalah:** error 500 tidak bisa dilacak ke request mana, log bercampur dalam tiga bentuk, dan setiap handler mengurus error sendiri.

**Kegunaan:** ini gabungan tiga perbaikan yang sudah dibahas pelan-pelan di [API Toko Online](#dari-nol--slides) langkah 21 sampai 26. Di sini kita langsung memakai hasil akhirnya:

| Bagian | Tugasnya |
| --- | --- |
| `middleware.RequestID` | memberi ID (dari header `X-Request-ID` atau dibuat baru), dan mengirimnya di response |
| `middleware.Logger` + `internal/logging` | satu baris `slog` per request, dan logger yang membawa `request_id` dititipkan ke context |
| `middleware.ErrorHandler` + `internal/apperror` | handler cukup `c.Error(err)`, middleware yang memilih status dan JSON-nya |

## Langkah 24: request ID dan logger

```go
// validID: ID dari client hanya dipakai kalau pendek dan aman ditulis ke log
var validID = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// RequestID memberi setiap request satu ID. ID dari header X-Request-ID dipakai kalau ada
// (misalnya dari load balancer), kalau tidak dibuat baru. ID ikut dikirim di response.
func RequestID() gin.HandlerFunc {
	return func(c *gin.Context) {
		id := c.GetHeader("X-Request-ID")
		if !validID.MatchString(id) {
			id = rand.Text() // 26 huruf acak
		}
		c.Set("requestID", id)
		c.Header("X-Request-ID", id)
		c.Next()
	}
}
```

ID dari client hanya dipakai kalau aman ditulis ke log (huruf, angka, `_`, `-`, paling panjang 64). Kalau tidak, dibuat baru dengan `rand.Text()` (Go 1.24 ke atas).

```go
// Logger mencatat satu baris per request. Logger yang sudah membawa request_id dititipkan
// ke context request, jadi log dari service dan repository ikut membawa request_id yang sama.
func Logger(base *slog.Logger) gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		l := base.With("request_id", c.GetString("requestID"))
		c.Request = c.Request.WithContext(logging.With(c.Request.Context(), l))

		c.Next()

		l.Info("request",
			"method", c.Request.Method,
			"path", c.Request.URL.Path,
			"status", c.Writer.Status(),
			"latency", time.Since(start),
		)
	}
}
```

`logging.From(ctx)` (file `internal/logging/logging.go`) mengambil logger itu kembali di mana pun ada `ctx`: di service, di worker, di handler webhook. Semua baris log dari satu request membawa `request_id` yang sama.

## Langkah 24: ErrorHandler

```go
// known: error dari model, dan jawabannya untuk client. Yang cocok pertama dipakai.
var known = []struct {
	err     error
	status  int
	code    string
	message string
}{
	{model.ErrNotFound, http.StatusNotFound, "not_found", "not found"},
	{model.ErrEmailTaken, http.StatusConflict, "email_taken", "email is already registered"},
	{model.ErrBadLogin, http.StatusUnauthorized, "bad_login", "wrong email or password"},
	{model.ErrConflict, http.StatusConflict, "version_conflict", "changed by someone else, read it again and retry"},
	{model.ErrQuotaBelowSold, http.StatusConflict, "quota_below_sold", "quota cannot be lower than tickets sold"},
	{model.ErrSoldOut, http.StatusConflict, "sold_out", "not enough tickets left"},
	{model.ErrSeatTaken, http.StatusConflict, "seat_taken", "seat is already taken"},
	{model.ErrNotPayable, http.StatusConflict, "not_payable", "booking is not pending or its hold has expired"},
	{model.ErrPaymentExists, http.StatusConflict, "payment_exists", "this booking already has a payment in progress or paid"},
	{model.ErrKeyReused, http.StatusUnprocessableEntity, "idempotency_key_reused", "this Idempotency-Key was used for another booking"},
	{model.ErrInvalidTransition, http.StatusConflict, "invalid_transition", "this booking cannot change to that status"},
	{model.ErrInvalidSeat, http.StatusBadRequest, "invalid_seat", "seat number must be between 1 and quota"},
}

// ErrorHandler: satu tempat yang mengubah error menjadi response.
// Handler dan middleware lain cukup memanggil c.Error(err) lalu return (atau c.Abort()).
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // 1. jalankan handler dulu

		// 2. tidak ada error, atau response sudah ditulis
		if len(c.Errors) == 0 || c.Writer.Written() {
			return
		}

		// 3. pilih jawaban dari error terakhir
		last := c.Errors.Last()
		var appErr *apperror.AppError
		var ve validator.ValidationErrors
		switch {
		case errors.As(last.Err, &appErr):
			writeError(c, appErr.Status, appErr.Code, appErr.Message)
			return
		case errors.As(last.Err, &ve):
			c.JSON(http.StatusBadRequest, gin.H{"error": gin.H{
				"code": "validation_failed", "message": "input is not valid", "fields": fieldErrors(ve),
			}})
			return
		case last.IsType(gin.ErrorTypeBind): // JSON rusak, tipe salah, body kosong
			writeError(c, http.StatusBadRequest, "bad_request", "invalid JSON body")
			return
		}
		for _, k := range known {
			if errors.Is(last.Err, k.err) {
				writeError(c, k.status, k.code, k.message)
				return
			}
		}
		// 4. error lain: detailnya hanya ke log (request_id ikut otomatis), client menerima pesan umum
		logging.From(c.Request.Context()).Error("request failed", "error", last.Err)
		writeError(c, http.StatusInternalServerError, "internal", "something went wrong")
	}
}
```

- `known`: tabel error dari `model` dan jawabannya. Dulu isinya tersebar di `switch` panjang di `fail`. Menambah error baru = menambah satu baris.
- `AppError` untuk error yang lahir di sisi HTTP (token salah, header kurang, id bukan angka), lengkap dengan status dan code-nya.
- Error yang tidak dikenal: detailnya ditulis ke log **bersama request_id**, client hanya menerima pesan umum.

## Langkah 24: handler jadi lebih pendek

```diff
 	events, err := h.svc.List(c.Request.Context())
 	if err != nil {
-		fail(c, err)
+		_ = c.Error(err)
 		return
 	}
@@ ... @@
 	e, hit, err := h.svc.Get(c.Request.Context(), id)
 	if err != nil {
-		fail(c, err)
+		_ = c.Error(err)
 		return
 	}
```

`fail` dan `failBind` di `handler/response.go` dihapus. Yang tersisa hanya `JSONFieldNames`, `badInput`, dan `parseID`. Middleware auth juga ikut memakai jalur yang sama:

```diff
 		id, role, err := auth.ParseToken(token)
 		if !ok || err != nil {
-			c.AbortWithStatusJSON(http.StatusUnauthorized, gin.H{"error": gin.H{
-				"code": "unauthorized", "message": "login required: send a valid Bearer token",
-			}})
+			_ = c.Error(apperror.New(http.StatusUnauthorized, "unauthorized", "login required: send a valid Bearer token", err))
+			c.Abort()
 			return
 		}
```

Di `main.go`, log GORM diarahkan ke `slog` (`gormlogger.NewSlogLogger`, hanya query error dan query lebih lambat dari 200 ms), dan `gin.Default()` diganti `gin.New()` dengan middleware kita sendiri:

```go
	db, err := gorm.Open(postgres.Open(cfg.Database.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
```

```go
	handler.JSONFieldNames()
	r := gin.New()
	// urutan penting: RequestID dulu (Logger butuh ID-nya), ErrorHandler sebelum Recovery
	r.Use(middleware.RequestID(), middleware.Logger(logger), middleware.ErrorHandler(), middleware.Recovery())
	r.NoRoute(middleware.NotFound)
```

## Langkah 24: jalankan dan coba

```bash
curl -i localhost:8080/events/1
```

```text
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
X-Cache: MISS
X-Request-Id: 4AUVT4SZ7W2ADWOWUN3PJTT3GL
Content-Length: 119
```

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` dengan `X-Request-ID: dari-load-balancer-42` | 200 | header `X-Request-Id: dari-load-balancer-42` |
| `GET /tidak-ada` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |
| `POST /auth/login` `{"email":"x"}` | 400 | `{"error":{"code":"validation_failed","fields":{"email":"email","password":"required"},...}}` |
| `GET /events/abc` | 400 | `{"error":{"code":"bad_request","message":"id must be a positive number"}}` |

Lalu PostgreSQL dimatikan, dan `GET /events`:

```text
HTTP/1.1 500 Internal Server Error
X-Request-Id: S26XS5LNZBG2JUFG5XP7FBJY42

{"error":{"code":"internal","message":"something went wrong"}}
```

## Langkah 24: log yang bisa dilacak

Log server, satu bentuk `key=value`:

```text
time=2026-12-29T15:50:08.213+07:00 level=INFO msg=request request_id=4AUVT4SZ7W2ADWOWUN3PJTT3GL method=GET path=/events/1 status=200 latency=5.818802ms
time=2026-12-29T15:50:08.221+07:00 level=INFO msg=request request_id=dari-load-balancer-42 method=GET path=/events/1 status=200 latency=677.829µs
time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="SQL executed" trace.duration=0.190ms trace.sql="SELECT * FROM \"events\" ORDER BY id" trace.rows=0 trace.error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"
time=2026-12-29T15:50:08.358+07:00 level=ERROR msg="request failed" request_id=S26XS5LNZBG2JUFG5XP7FBJY42 error="FATAL: terminating connection due to administrator command (SQLSTATE 57P01)"
time=2026-12-29T15:50:08.358+07:00 level=INFO msg=request request_id=S26XS5LNZBG2JUFG5XP7FBJY42 method=GET path=/events status=500 latency=323.568µs
```

Pembeli melaporkan `S26XS5LNZBG2JUFG5XP7FBJY42`, dan kita langsung menemukan penyebabnya dengan `grep S26XS5LNZBG2JUFG5XP7FBJY42`: koneksi database diputus. Baris dari GORM (`SQL executed`) belum membawa `request_id`, karena GORM memakai logger-nya sendiri, tapi baris `request failed` tepat di bawahnya membawa.

## Langkah 24: tapi masih ada kekurangan

Lihat `main.go`:

```bash
wc -l cmd/api/main.go
```

```text
120 cmd/api/main.go
```

120 baris yang membuat logger, database, Redis, empat repository, lima service, empat handler, worker, router, dan server, **dengan urutan yang harus benar**. Setiap fitur baru menambah baris di sini, dan satu kesalahan urutan (misalnya service dibuat sebelum cache-nya) baru ketahuan saat program jalan.

**Sekarang API kita bisa** dilacak: setiap request punya ID, semua log satu bentuk, dan semua error dijawab di satu tempat.

## Langkah 25: Wire dan App

Di langkah ini kamu akan membiarkan **Wire** menulis kode perakitan, dan memindahkan "menjalankan server + worker + shutdown" ke satu tipe `App`.

**Masalah:** `main.go` 120 baris berisi perakitan manual yang mudah salah urutan.

**Kegunaan:** caranya sama dengan [API Toko Online](#dari-nol--slides) langkah 43 sampai 45 (penjelasan lengkap di [Wire: Pengantar](#wire--pengantar)). Setiap komponen punya fungsi pembuat (**provider**), dan Wire menyusun urutan pemanggilannya. Yang baru di sini: `App` juga menjalankan **worker**, dan shutdown menunggu keduanya.

Susunan baru:

```text
internal/
├── platform/platform.go   logger, database (+ migration), Redis, rate limiter
├── server/router.go       middleware global + semua route
├── server/app.go          http.Server dengan batas waktu, App.Run: server + worker + shutdown
└── di/wire.go             daftar provider untuk Wire (wire_gen.go dibuat otomatis)
```

## Langkah 25: platform

```go
// NewLogger: key=value saat debug, JSON saat release. Juga dipasang sebagai logger bawaan,
// jadi log.Printf ikut ditulis lewat logger ini.
func NewLogger(cfg config.ServerConfig) *slog.Logger {
	var h slog.Handler = slog.NewTextHandler(os.Stdout, nil)
	if cfg.Mode == "release" {
		h = slog.NewJSONHandler(os.Stdout, nil) // mudah diolah program pengumpul log
		gin.SetMode(gin.ReleaseMode)
	}
	logger := slog.New(h)
	slog.SetDefault(logger)
	return logger
}

// NewDB membuka PostgreSQL, mengatur pool, lalu menjalankan migration.
// Fungsi kedua (cleanup) dipanggil saat aplikasi berhenti.
func NewDB(cfg config.DatabaseConfig, logger *slog.Logger) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // error PostgreSQL -> error GORM yang bisa dicek dengan errors.Is
		// log GORM lewat slog juga: hanya query error dan query yang lebih lambat dari 200ms
		Logger: gormlogger.NewSlogLogger(logger, gormlogger.Config{
			LogLevel: gormlogger.Warn, SlowThreshold: 200 * time.Millisecond, IgnoreRecordNotFoundError: true,
		}),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB() // *sql.DB di balik GORM: pool koneksi, dipakai juga oleh goose
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { sqlDB.Close() }
	sqlDB.SetMaxOpenConns(cfg.MaxOpenConns)
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}
```

- `server.mode` (baru di config, `debug` atau `release`): saat `release`, log ditulis sebagai JSON, mudah diolah program pengumpul log.
- Provider yang membuka koneksi mengembalikan fungsi **cleanup** (menutup koneksi). Wire memanggil semuanya dengan urutan terbalik saat aplikasi berhenti.

## Langkah 25: App

```go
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

- Batas waktu di `http.Server`: client yang lambat atau nakal tidak bisa menahan koneksi selamanya.
- `Run` menunggu salah satu dari dua hal: sinyal berhenti, atau server gagal jalan (misalnya port terpakai). Setelah itu: `stop()` membatalkan `ctx` milik worker (tanpa ini, saat port terpakai worker tidak pernah berhenti dan `wg.Wait()` menunggu selamanya), `Shutdown`, lalu tunggu worker. Hasil asli saat port sudah dipakai: `level=ERROR msg=server error="listen tcp :18080: bind: address already in use"`, lalu program keluar dengan `exit=1`.

## Langkah 25: Wire

```go
// InitializeApp hanya daftar bahan. Perintah `wire` membaca file ini
// lalu menulis wire_gen.go: kode rakitan yang memanggil semuanya berurutan.
func InitializeApp(cfg *config.Config) (*server.App, func(), error) {
	wire.Build(
		// pecah Config menjadi bagian-bagiannya; tiap provider minta yang ia perlu saja
		wire.FieldsOf(new(*config.Config), "Server", "Database", "Booking", "Payment", "Auth", "Redis", "Cache", "Rate"),
		platform.NewLogger,
		platform.NewDB,
		platform.NewRedis,
		platform.NewLimiter,
		// repository: struct GORM dipakai sebagai interface-nya
		repository.NewEventGorm, wire.Bind(new(repository.EventRepository), new(*repository.EventGorm)),
		repository.NewBookingGorm, wire.Bind(new(repository.BookingRepository), new(*repository.BookingGorm)),
		repository.NewPaymentGorm, wire.Bind(new(repository.PaymentRepository), new(*repository.PaymentGorm)),
		repository.NewUserGorm, wire.Bind(new(repository.UserRepository), new(*repository.UserGorm)),
		service.NewEventCache,
		service.NewEventService,
		service.NewBookingService,
		service.NewPaymentService,
		service.NewAuthService,
		handler.NewEventHandler,
		handler.NewBookingHandler,
		handler.NewPaymentHandler,
		handler.NewAuthHandler,
		worker.NewExpirer,
		server.NewRouter,
		server.NewHTTPServer,
		server.NewApp,
	)
	return nil, nil, nil
}
```

- `wire.FieldsOf`: setiap bagian `Config` menjadi bahan tersendiri, jadi provider cukup meminta bagian yang ia perlukan (`config.BookingConfig`, bukan seluruh `Config`).
- `wire.Bind`: service meminta interface `repository.BookingRepository`, dan Wire memberinya `*repository.BookingGorm`.

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

Perintah ini menulis `internal/di/wire_gen.go`, berisi pemanggilan semua provider dengan urutan yang benar, termasuk membatalkan koneksi yang sudah dibuka kalau provider berikutnya gagal.

## Langkah 25: main.go yang baru

```go
func main() {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		slog.Error("config", "error", err)
		os.Exit(1)
	}
	app, cleanup, err := di.InitializeApp(cfg) // dibuat oleh Wire
	if err != nil {
		slog.Error("init", "error", err)
		os.Exit(1)
	}
	defer cleanup() // tutup koneksi (urutannya diatur wire_gen.go)

	// ctx batal saat Ctrl+C (SIGINT) atau saat platform mematikan app (SIGTERM)
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	if err := app.Run(ctx); err != nil {
		slog.Error("server", "error", err)
		cleanup()
		os.Exit(1)
	}
	slog.Info("stopped")
}
```

```text
  37 cmd/api/main.go
  64 internal/di/wire_gen.go
```

Dari 120 baris menjadi 37. Perakitannya (64 baris) ditulis Wire, dan berubah sendiri setiap kali `wire` dijalankan ulang.

## Langkah 25: jalankan dan coba

```text
time=2026-12-29T15:53:13.089+07:00 level=INFO msg=listening addr=:18080
time=2026-12-29T15:53:14.157+07:00 level=INFO msg=request request_id=OIOTYTS3AJLEZRTDAMZBKOVSHG method=GET path=/events/1 status=200 latency=2.458289ms
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="shutting down"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg="expirer stopped"
time=2026-12-29T15:53:14.160+07:00 level=INFO msg=stopped
```

Server jalan, melayani request, lalu Ctrl+C: berhenti menerima request, worker berhenti, baru program selesai. Dengan `APP_SERVER_MODE=release`, log yang sama dalam JSON:

```text
{"time":"2026-12-29T15:53:24.750679674+07:00","level":"INFO","msg":"listening","addr":":18080"}
{"time":"2026-12-29T15:53:25.796993434+07:00","level":"INFO","msg":"request","request_id":"KUTLT2WSM5PI2ADN42EQ6NFOMA","method":"GET","path":"/events/1","status":200,"latency":3555621}
```

Dengan `APP_SERVER_MODE=prod` (salah ketik), server menolak jalan:

```text
2026/12/29 15:53:29 ERROR config error="invalid config:\nserver.mode must be debug or release (got \"prod\")"
```

## Langkah 25: tapi masih ada kekurangan

Di production, **load balancer** membagi request ke beberapa server. Ia perlu tahu server mana yang sehat. Kita matikan PostgreSQL saat server jalan:

| Request | Status | Response |
| --- | --- | --- |
| `GET /events/1` | 200 | `{"id":1,"name":"Konser Senja",...}` (dari cache Redis) |
| `GET /events` | 500 | `{"error":{"code":"internal","message":"something went wrong"}}` |
| `GET /healthz` | 404 | `{"error":{"code":"not_found","message":"route not found"}}` |

Prosesnya tetap hidup dan port-nya tetap terbuka, jadi load balancer terus mengirim pembeli ke server ini, dan mereka mendapat 500. Tidak ada cara bagi load balancer untuk bertanya "kamu siap?".

**Sekarang API kita bisa** dirakit otomatis oleh Wire, dan `App` menjalankan server serta worker lalu menghentikan keduanya dengan rapi.

## Langkah 26: /healthz dan /readyz

Di langkah ini kamu akan membuat dua endpoint untuk load balancer dan orchestrator (misalnya Kubernetes).

**Masalah:** load balancer tidak bisa tahu server mana yang siap melayani.

**Kegunaan:** dua pertanyaan yang berbeda, dua endpoint:

| Endpoint | Pertanyaan | Kalau gagal |
| --- | --- | --- |
| `/healthz` (liveness) | "apakah prosesnya masih hidup?" | proses di-restart |
| `/readyz` (readiness) | "boleh dikirimi pembeli sekarang?" | tidak dikirimi request dulu, tapi tidak di-restart |

`/healthz` sengaja **tidak** mengecek database. Kalau database mati, me-restart semua server API tidak menolong, malah membuat semuanya restart bersamaan.

## Langkah 26: HealthHandler

```go
// HealthHandler menjawab pertanyaan load balancer / orchestrator:
// "apakah proses ini hidup?" (/healthz) dan "boleh dikirimi request?" (/readyz)
type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Register(r gin.IRouter) {
	r.GET("/healthz", h.live)
	r.GET("/readyz", h.ready)
}

// live: cukup "proses masih menjawab". Sengaja TIDAK mengecek database:
// kalau database mati, me-restart aplikasi tidak menolong.
func (h *HealthHandler) live(c *gin.Context) {
	c.JSON(http.StatusOK, gin.H{"status": "ok"})
}

// ready: cek ketergantungan dengan batas waktu pendek.
// Database wajib (tanpa itu semua request gagal) -> 503.
// Redis tidak wajib (cache dan rate limit sudah fail-open) -> tetap 200, status "degraded".
func (h *HealthHandler) ready(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), time.Second)
	defer cancel()
	log := logging.From(ctx)

	checks := gin.H{"database": "ok", "redis": "ok"}
	status, code := "ok", http.StatusOK

	sqlDB, err := h.db.DB()
	if err == nil {
		err = sqlDB.PingContext(ctx)
	}
	if err != nil {
		log.Error("readiness: database", "error", err) // detail hanya di log, bukan di response
		checks["database"] = "down"
		status, code = "unavailable", http.StatusServiceUnavailable
	}
	if err := h.rdb.Ping(ctx).Err(); err != nil {
		log.Warn("readiness: redis", "error", err)
		checks["redis"] = "down"
		if code == http.StatusOK {
			status = "degraded"
		}
	}
	c.JSON(code, gin.H{"status": status, "checks": checks})
}
```

- Database **wajib**: tanpa database hampir semua request gagal, jadi `503`.
- Redis **tidak wajib**: cache dan rate limit sudah fail-open (langkah 22 dan 23). Server tetap bisa melayani, hanya lebih lambat, jadi tetap `200` dengan status `degraded`.
- Detail error hanya ditulis ke log. Response hanya `ok` atau `down`, supaya tidak membocorkan alamat database ke publik.
- `context.WithTimeout(..., time.Second)`: pengecekan tidak boleh menggantung lebih dari 1 detik.

`NewHealthHandler` ditambahkan ke `wire.go`, dan `health.Register(r)` ke router.

## Langkah 26: jalankan dan coba

| Keadaan | `/healthz` | `/readyz` |
| --- | --- | --- |
| semua hidup | 200 `{"status":"ok"}` | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |
| Redis mati | | 200 `{"checks":{"database":"ok","redis":"down"},"status":"degraded"}` |
| PostgreSQL mati | 200 `{"status":"ok"}` | 503 `{"checks":{"database":"down","redis":"ok"},"status":"unavailable"}` |
| PostgreSQL hidup lagi | | 200 `{"checks":{"database":"ok","redis":"ok"},"status":"ok"}` |

Saat PostgreSQL mati, proses tetap dianggap hidup (tidak di-restart), tapi tidak siap (tidak dikirimi pembeli). Saat Redis mati, `GET /events/1` tetap menjawab dari database. Log-nya:

```text
time=2026-12-29T15:54:52.039+07:00 level=WARN msg="readiness: redis" request_id=PNGTAY7D4I2FJVKCEYPSNJO22F error="dial tcp 127.0.0.1:16391: connect: connection refused"
time=2026-12-29T15:54:53.618+07:00 level=ERROR msg="readiness: database" request_id=4ZFIIRCRN5NAKY6FUWAY3V6GI5 error="failed to connect to `user=booking database=booking`: 127.0.0.1:15434 (127.0.0.1): dial error: dial tcp 127.0.0.1:15434: connect: connection refused"
```

## Langkah 26: tapi masih ada kekurangan

Semua percobaan di slide ini kita lakukan dengan tangan: menjalankan curl, menghitung `201` dan `409`, membaca database. Kalau suatu hari ada yang "merapikan" `Book` dan tanpa sadar mengembalikan celah race condition dari langkah 5, tidak ada yang memberi tahu:

```bash
go test ./...
```

```text
?   	booking/cmd/api	[no test files]
?   	booking/internal/handler	[no test files]
?   	booking/internal/repository	[no test files]
?   	booking/internal/service	[no test files]
```

(dan 12 package lain, semuanya `[no test files]`). Kode yang paling berbahaya kalau rusak, yaitu perebutan kursi, tidak dijaga apa pun.

**Sekarang API kita bisa** memberi tahu load balancer kapan ia hidup, kapan ia siap, dan kapan ia berjalan tanpa Redis.

## Langkah 27: test dengan database sungguhan

Di langkah ini kamu akan menulis test yang menjalankan 100 booking bersamaan terhadap PostgreSQL sungguhan, persis seperti percobaan curl di langkah 5 sampai 11.

**Masalah:** perebutan kursi hanya dicek dengan tangan.

**Kegunaan:** race condition, `UNIQUE`, `CHECK`, dan transaksi adalah perilaku **database**. Test dengan repository palsu tidak bisa membuktikannya. Test seperti ini disebut **integration test**: kode kita diuji bersama database sungguhan. Penjelasan dasar testing di Go ada di [Dasar Go: Testing](#dasar-go--testing).

Aturannya:

- Database **khusus test** (`booking_test`), alamatnya dari env `APP_TEST_DATABASE_DSN`. Jangan pernah database development atau production.
- Tanpa env itu, test **dilewati** (`SKIP`), jadi `go test ./...` tetap jalan di laptop siapa pun.
- Setiap test membuat event sendiri, jadi test tidak saling mengganggu dan tidak perlu menghapus data.

## Langkah 27: persiapan test

```go
// testDB membuka database KHUSUS tes (jangan database development/production).
// Tanpa APP_TEST_DATABASE_DSN, tes dilewati (SKIP), jadi `go test ./...` tetap jalan di mana saja.
func testDB(t *testing.T) *gorm.DB {
	t.Helper()
	dsn := os.Getenv("APP_TEST_DATABASE_DSN")
	if dsn == "" {
		t.Skip("APP_TEST_DATABASE_DSN is not set")
	}
	db, err := gorm.Open(postgres.Open(dsn), &gorm.Config{
		TranslateError: true,
		Logger:         gormlogger.Discard, // error yang sengaja dipancing tidak perlu dicetak
	})
	if err != nil {
		t.Fatal(err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		t.Fatal(err)
	}
	sqlDB.SetMaxOpenConns(20) // seperti database.max_open_conns: 100 goroutine berbagi 20 koneksi
	t.Cleanup(func() { sqlDB.Close() })
	if err := migrations.Up(context.Background(), sqlDB); err != nil {
		t.Fatal(err)
	}
	return db
}

// newEvent: setiap tes membuat event sendiri, jadi tes tidak saling mengganggu
func newEvent(t *testing.T, db *gorm.DB, quota int) model.Event {
	t.Helper()
	e := model.Event{Name: t.Name(), StartsAt: time.Now().Add(24 * time.Hour), Price: 50000, Quota: quota}
	if err := NewEventGorm(db).Create(context.Background(), &e); err != nil {
		t.Fatal(err)
	}
	return e
}

func pending(eventID int64) *model.Booking {
	expires := time.Now().Add(10 * time.Minute)
	return &model.Booking{EventID: eventID, Status: model.StatusPending, ExpiresAt: &expires}
}
```

- `t.Skip`: test ditandai dilewati, bukan gagal.
- `gormlogger.Discard`: error yang memang sengaja dipancing (kursi bentrok) tidak perlu memenuhi layar.
- `SetMaxOpenConns(20)`: tanpa batas ini, 100 goroutine bisa membuka 100 koneksi, padahal PostgreSQL hanya menerima 100 (`max_connections`, beberapa disisihkan untuk superuser). Test jadi kadang gagal dengan `remaining connection slots are reserved` (hasil asli).
- `migrations.Up`: database test selalu punya tabel terbaru.
- `t.Helper()`: kalau gagal, Go menunjuk baris di test yang memanggil, bukan baris di dalam helper.

## Langkah 27: 100 goroutine memperebutkan 10 kursi

```go
// 100 request bersamaan memperebutkan 10 kursi (setiap kursi diincar 10 orang).
// Yang boleh terjadi: tepat 10 berhasil, sisanya ErrSeatTaken atau ErrSoldOut, dan sold = 10.
func TestBookConcurrent(t *testing.T) {
	db := testDB(t)
	repo := NewBookingGorm(db)
	e := newEvent(t, db, 10)

	var wg sync.WaitGroup
	var mu sync.Mutex
	ok, rejected := 0, 0
	for i := range 100 {
		wg.Go(func() {
			err := repo.Book(context.Background(), pending(e.ID), []int{i%10 + 1})
			mu.Lock()
			defer mu.Unlock()
			switch {
			case err == nil:
				ok++
			case errors.Is(err, model.ErrSeatTaken), errors.Is(err, model.ErrSoldOut):
				rejected++
			default:
				t.Errorf("unexpected error: %v", err)
			}
		})
	}
	wg.Wait()

	if ok != 10 || rejected != 90 {
		t.Errorf("ok=%d rejected=%d, want ok=10 rejected=90", ok, rejected)
	}
	var got model.Event
	db.First(&got, e.ID)
	var seats int64
	db.Model(&model.Seat{}).Where("event_id = ?", e.ID).Count(&seats)
	if got.Sold != 10 || seats != 10 {
		t.Errorf("sold=%d seats=%d, want 10 and 10", got.Sold, seats)
	}
}
```

- `wg.Go`: 100 goroutine memanggil `repo.Book` bersamaan. Setiap kursi diincar 10 goroutine.
- `mu` menjaga hitungan `ok` dan `rejected`, karena 100 goroutine menulisnya bersamaan.
- Yang diperiksa: tepat 10 berhasil, 90 ditolak dengan error yang **dikenal**, dan isi database cocok (`sold` = 10, kursi = 10).

`TestBookAllOrNothing` (di file yang sama) memeriksa langkah 11: memesan `[2,3]` saat kursi 2 sudah terisi harus gagal, dan kursi 3 tetap kosong.

## Langkah 27: jalankan dan coba

```bash
createdb booking_test
export APP_TEST_DATABASE_DSN="postgres://booking:booking@127.0.0.1:15434/booking_test?sslmode=disable"
go test ./internal/repository/ -v -count=1
```

```text
=== RUN   TestBookConcurrent
2026/12/30 09:16:20 migrate: OK    up 00001_create_events.sql (12.33ms)
...
2026/12/30 09:16:20 migrate: OK    up 00012_add_user_role.sql (2.44ms)
--- PASS: TestBookConcurrent (0.22s)
=== RUN   TestBookAllOrNothing
--- PASS: TestBookAllOrNothing (0.01s)
PASS
ok  	booking/internal/repository	0.242s
```

`-count=1` mematikan cache hasil test, jadi test benar-benar dijalankan. Dengan `go test -race` (detektor race condition di kode Go) juga lulus. Tanpa env:

```text
--- SKIP: TestBookConcurrent (0.00s)
    booking_test.go:64: APP_TEST_DATABASE_DSN is not set
```

## Langkah 27: test ini benar-benar menjaga

Untuk membuktikannya, di folder `try-race-test` (salinan langkah 27, bukan bagian dari langkah) `UPDATE` bersyarat di `Book` diganti dengan cara langkah 5: baca event, cek di Go, tulis `sold` baru.

```diff
 	eventID, n := b.EventID, len(seats)
 	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
-		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
-		res := tx.Model(&model.Event{}).
-			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
-			Update("sold", gorm.Expr("sold + ?", n))
-		if res.Error != nil {
-			return res.Error
+		// "disederhanakan": baca, cek di Go, lalu tulis (seperti langkah 5)
+		var e model.Event
+		if err := tx.First(&e, eventID).Error; err != nil {
+			return err
 		}
-		if res.RowsAffected == 0 {
-			return r.whyNot(tx, eventID, slices.Max(seats))
+		if e.Sold+n > e.Quota {
+			return model.ErrSoldOut
+		}
+		if err := tx.Model(&e).Update("sold", e.Sold+n).Error; err != nil {
+			return err
 		}
 		// 2. simpan booking
```

```text
--- FAIL: TestBookConcurrent (0.18s)
    booking_test.go:96: sold=1 seats=10, want 10 and 10
FAIL
```

`UNIQUE` masih menjaga kursi (10 kursi terisi), tapi `sold` hanya 1: sembilan tulisan saling menimpa. Test langsung menangkapnya.

## Langkah 27: tapi masih ada kekurangan

Test ini menjaga repository. Bagaimana dengan **aturan bisnis** di service? Di folder `try-pay-bug` (juga salinan langkah 27) pemeriksaan batas waktu di `PaymentService.Pay` dihapus:

```diff
 	}
 	// 3. booking harus masih bisa menjadi paid, dan belum lewat batas waktu
-	if !model.CanMove(b.Status, model.StatusPaid) || time.Now().After(*b.ExpiresAt) {
+	if !model.CanMove(b.Status, model.StatusPaid) {
 		return model.Payment{}, false, model.ErrNotPayable
 	}
```

Artinya booking yang sudah lewat waktu tetap bisa dibayar. Hasil test:

```text
ok  	booking/internal/repository	0.122s
```

**Lulus.** Tidak ada test yang memeriksa aturan "lewat batas waktu tidak boleh dibayar", juga "hanya pemilik yang boleh membayar", "satu key untuk satu booking", atau tanda tangan webhook. Menulis integration test untuk setiap aturan itu lambat dan butuh database.

**Sekarang API kita bisa** dibuktikan aman dari perebutan kursi secara otomatis, setiap kali test dijalankan.

## Langkah 28: test service dengan repository palsu

Di langkah ini kamu akan menguji aturan bisnis **tanpa database**, dengan repository palsu di memori.

**Masalah:** aturan di service dan model tidak dijaga test apa pun.

**Kegunaan:** inilah gunanya service bergantung pada **interface** repository sejak langkah 2. Di test, kita memberinya struct buatan sendiri yang menyimpan data di map. Test seperti ini disebut **unit test**: cepat (milidetik), tidak butuh apa pun selain Go, jadi bisa dijalankan setiap kali menyimpan file.

Tiga file test baru:

| File | Yang diuji |
| --- | --- |
| `internal/model/booking_test.go` | `CanMove`: perpindahan status yang boleh dan tidak |
| `internal/payment/signature_test.go` | `Verify`: tanda tangan benar, secret salah, body diubah, terlalu lama |
| `internal/service/payment_test.go` | `Pay`: pemilik, batas waktu, sudah lunas, key yang sama, key untuk booking lain |

## Langkah 28: test tabel

```go
// Tabel berisi semua kasus penting; satu baris = satu kasus
func TestCanMove(t *testing.T) {
	tests := []struct {
		from, to string
		want     bool
	}{
		{StatusPending, StatusPaid, true},
		{StatusPending, StatusExpired, true},
		{StatusPending, StatusCancelled, true},
		{StatusPaid, StatusCancelled, false}, // sudah lunas tidak bisa dibatalkan
		{StatusExpired, StatusPaid, false},   // pembayaran terlambat
		{StatusCancelled, StatusPending, false},
	}
	for _, tt := range tests {
		if got := CanMove(tt.from, tt.to); got != tt.want {
			t.Errorf("CanMove(%q, %q) = %v, want %v", tt.from, tt.to, got, tt.want)
		}
	}
}
```

Satu baris di tabel = satu kasus. Menambah kasus cukup menambah satu baris. Pola ini disebut **table-driven test**, dan paling umum di Go.

```go
func TestVerify(t *testing.T) {
	const secret = "rahasia-untuk-tes-saja-panjang-sekali"
	now := time.Unix(1_800_000_000, 0)
	ts := strconv.FormatInt(now.Unix(), 10)
	body := []byte(`{"payment_id":1,"status":"succeeded"}`)
	good := Sign(secret, ts, body)

	tests := []struct {
		name      string
		secret    string
		timestamp string
		signature string
		body      []byte
		wantErr   bool
	}{
		{"valid", secret, ts, good, body, false},
		{"wrong secret", "rahasia-lain", ts, good, body, true},
		{"body changed", secret, ts, good, []byte(`{"payment_id":2,"status":"succeeded"}`), true},
		{"too old", secret, strconv.FormatInt(now.Add(-6*time.Minute).Unix(), 10), good, body, true},
		{"not a number", secret, "kemarin", good, body, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := Verify(tt.secret, tt.timestamp, tt.signature, tt.body, now, 5*time.Minute)
			if tt.wantErr && !errors.Is(err, model.ErrBadSignature) {
				t.Errorf("err = %v, want ErrBadSignature", err)
			}
			if !tt.wantErr && err != nil {
				t.Errorf("err = %v, want nil", err)
			}
		})
	}
}
```

`t.Run(tt.name, ...)` membuat **subtest**: setiap kasus punya nama sendiri di output, dan bisa dijalankan sendirian dengan `go test -run TestVerify/too_old`.

## Langkah 28: repository palsu

```go
// Repository palsu di memori: tes service jadi cepat dan tidak butuh database.
// Interface-nya di-embed, jadi kita cukup menulis method yang dipakai Pay;
// method lain yang tidak ditulis akan panic kalau terpanggil (tanda tesnya salah).
type fakeBookings struct {
	repository.BookingRepository
	rows map[int64]model.Booking
}

func (f *fakeBookings) Get(_ context.Context, id int64) (model.Booking, error) {
	b, ok := f.rows[id]
	if !ok {
		return model.Booking{}, model.ErrNotFound
	}
	return b, nil
}

type fakeEvents struct {
	repository.EventRepository
}

func (f *fakeEvents) Get(_ context.Context, id int64) (model.Event, error) {
	return model.Event{ID: id, Price: 150000}, nil
}

type fakePayments struct {
	repository.PaymentRepository
	byKey map[string]model.Payment
}

func (f *fakePayments) FindByKey(_ context.Context, key string) (model.Payment, bool, error) {
	p, ok := f.byKey[key]
	return p, ok, nil
}

func (f *fakePayments) CreateWithKey(_ context.Context, key string, p *model.Payment) (bool, error) {
	p.ID = int64(len(f.byKey) + 1)
	f.byKey[key] = *p
	return false, nil
}
```

Trik **embedding interface**: `fakeBookings` berisi `repository.BookingRepository` (bernilai nil), jadi otomatis memenuhi interface itu. Kita cukup menulis method yang benar-benar dipakai `Pay`. Kalau service memanggil method lain, test langsung panic, tanda test-nya perlu diperbarui.

## Langkah 28: test Pay

```go
func TestPay(t *testing.T) {
	ani, budi := int64(1), int64(2)
	later, earlier := time.Now().Add(5*time.Minute), time.Now().Add(-time.Minute)
	bookings := &fakeBookings{rows: map[int64]model.Booking{
		10: {ID: 10, EventID: 1, UserID: &ani, Quantity: 2, Status: model.StatusPending, ExpiresAt: &later},
		11: {ID: 11, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPending, ExpiresAt: &earlier},
		12: {ID: 12, EventID: 1, UserID: &ani, Quantity: 1, Status: model.StatusPaid, ExpiresAt: &later},
	}}
	svc := NewPaymentService(bookings, &fakeEvents{}, &fakePayments{byKey: map[string]model.Payment{}})
	ctx := context.Background()

	// urutan baris penting: baris "same key again" memakai key dari baris pertama
	tests := []struct {
		name         string
		user         int64
		key          string
		booking      int64
		wantErr      error
		wantReplayed bool
	}{
		{"owner pays", ani, "key-1", 10, nil, false},
		{"same key again", ani, "key-1", 10, nil, true},
		{"same key, other booking", ani, "key-1", 12, model.ErrKeyReused, false},
		{"not the owner", budi, "key-2", 10, model.ErrNotFound, false},
		{"hold expired", ani, "key-3", 11, model.ErrNotPayable, false},
		{"already paid", ani, "key-4", 12, model.ErrNotPayable, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			p, replayed, err := svc.Pay(ctx, tt.user, tt.key, tt.booking)
			if !errors.Is(err, tt.wantErr) {
				t.Fatalf("err = %v, want %v", err, tt.wantErr)
			}
			if replayed != tt.wantReplayed {
				t.Errorf("replayed = %v, want %v", replayed, tt.wantReplayed)
			}
			if err == nil && p.Amount != 300000 { // 2 kursi x 150000
				t.Errorf("amount = %d, want 300000", p.Amount)
			}
		})
	}
}
```

Booking 10 masih bisa dibayar, booking 11 sudah lewat waktu, booking 12 sudah lunas. Baris "same key again" memakai key dari baris pertama, jadi urutan baris di tabel ini penting (tertulis di komentar).

## Langkah 28: jalankan dan coba

Tanpa database sama sekali:

```bash
go test ./... -count=1
```

```text
ok  	booking/internal/model	0.002s
ok  	booking/internal/payment	0.002s
ok  	booking/internal/repository	0.005s
ok  	booking/internal/service	0.005s
```

(`repository` lulus karena test database-nya `SKIP`.) Dengan `-v`:

```text
=== RUN   TestPay
--- PASS: TestPay (0.00s)
    --- PASS: TestPay/owner_pays (0.00s)
    --- PASS: TestPay/same_key_again (0.00s)
    --- PASS: TestPay/same_key,_other_booking (0.00s)
    --- PASS: TestPay/not_the_owner (0.00s)
    --- PASS: TestPay/hold_expired (0.00s)
    --- PASS: TestPay/already_paid (0.00s)
PASS
```

Dan perubahan yang sama seperti `try-pay-bug` (pemeriksaan batas waktu dihapus), sekarang di salinan langkah 28:

```text
--- FAIL: TestPay (0.00s)
    --- FAIL: TestPay/hold_expired (0.00s)
        payment_test.go:84: err = <nil>, want booking cannot be paid
FAIL
```

Tertangkap dalam 6 milidetik, dengan nama kasus yang langsung menjelaskan apa yang rusak. Semua test bersama database dan `-race` juga lulus.

**Sekarang API kita bisa** dijaga dua lapis test: integration test untuk perilaku database, unit test untuk aturan bisnis.

## Di mana setiap urusan tinggal

| Urusan | Di mana | Langkah |
| --- | --- | --- |
| Tiket tidak terjual melebihi kuota | `UPDATE ... WHERE sold + n <= quota` di `repository/booking.go` + `CHECK` di migration 00004 | 7, 9 |
| Satu kursi satu pembeli | `UNIQUE (event_id, seat_no)` di migration 00005 | 10 |
| Semua kursi atau tidak sama sekali | satu transaksi + satu `INSERT` banyak baris | 11 |
| Tidak deadlock | urutan kunci yang sama: baris event dulu, baru kursi | 11, 14 |
| Edit event tidak saling menimpa | kolom `version` | 8 |
| Kursi tidak ditahan selamanya | `pending` + `expires_at`, `worker/expirer.go` | 12, 13 |
| Beberapa server, satu pekerjaan | `FOR UPDATE SKIP LOCKED` | 14 |
| Klik dua kali bayar sekali | tabel `idempotency_keys` | 16 |
| Webhook tidak bisa dipalsukan | `payment/signature.go` (HMAC + timestamp) | 17 |
| Status tidak rusak | `CanMove` / `CanMovePayment` + `FOR UPDATE` + `CHECK` | 18 |
| Satu pembayaran aktif | partial unique index, migration 00010 | 19 |
| Siapa boleh apa | `middleware/auth.go` (role), service (pemilik) | 20, 21 |
| Cepat dan tahan bot | `service/cache.go`, `middleware/ratelimit.go` | 22, 23 |
| Bisa dilacak | `RequestID`, `Logger`, `ErrorHandler` | 24 |
| Dirakit dan dijalankan | `di/wire.go`, `server/app.go`, `/healthz`, `/readyz` | 25, 26 |
| Dijaga otomatis | `*_test.go` | 27, 28 |

Pola besarnya: **aturan yang menyangkut uang dan kursi selalu dijaga database** (`UPDATE` bersyarat, `UNIQUE`, `CHECK`, kunci baris). Kode Go membuat pesan error yang ramah, tapi tidak pernah menjadi satu-satunya penjaga.

## Dari langkah 1 ke langkah 28

| Percobaan | Langkah 5 | Langkah 28 |
| --- | --- | --- |
| 100 request bersamaan, kuota 10 | 100 berhasil, `sold` = 2 | 10 berhasil, 90 `409` |
| 50 orang, kursi yang sama | (belum ada kursi) | 1 berhasil, 49 `409 seat_taken` |
| kursi tidak dibayar | ditahan selamanya | dilepas worker setelah 10 menit |
| klik bayar dua kali | (belum ada bayar) | satu pembayaran, `Idempotent-Replayed: true` |
| webhook palsu | (belum ada webhook) | `401 bad_signature` |
| uang masuk setelah expired | (belum ada webhook) | `refund_needed`, kursi orang lain aman |
| bot 100 request | 100 kursi dalam 0,4 detik | 10 kursi, sisanya `429` |
| database mati | `500` tanpa jejak | `500` dengan `X-Request-Id`, `/readyz` `503` |
| `main.go` | 49 baris dirakit tangan (langkah 24: 120 baris) | 37 baris, perakitan oleh Wire |
| test | tidak ada | 4 package, termasuk 100 goroutine terhadap PostgreSQL |

## Langkah berikutnya

API ini sudah layak dipakai sungguhan. Kalau ingin melanjutkan sebagai latihan:

| Ide | Gunanya |
| --- | --- |
| Integrasi payment gateway sungguhan (mode sandbox) | ganti `cmd/fakepay` dengan webhook dari Midtrans atau Xendit |
| Worker pengembalian dana | proses pembayaran `refund_needed` secara otomatis, dengan pola `SKIP LOCKED` dari langkah 14 |
| Email tiket setelah `paid` (pola **outbox**) | catat "kirim email" di tabel dalam transaksi yang sama, lalu worker yang mengirimnya; email tidak hilang walaupun server mati |
| Refresh token + logout | seperti API Toko Online langkah 35 |
| Kategori kursi (VIP, reguler) dengan harga berbeda | tabel `seat_classes`, total dihitung per kursi |
| Metrics dan tracing (Prometheus, OpenTelemetry) | melihat berapa booking per detik dan query mana yang lambat |
| `/readyz` menjawab 503 saat shutdown dimulai | load balancer berhenti mengirim request sebelum server berhenti |

## Project jadi

Kode langkah 28 juga bisa dibaca **file demi file**, lengkap dengan penjelasan setiap file, popup untuk setiap nama di kode, dan diagram alurnya. Buka **[Project Jadi](#booking-project--readme-md)** di menu, di bawah "API Booking Tiket".

Di sana juga ada `docs/curl.md`: semua endpoint dengan contoh request dan response asli dari kode langkah 28.
