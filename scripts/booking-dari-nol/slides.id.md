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

@@code step01/main.go 1-28@@

- `Event` adalah data satu acara. Tag `json:"starts_at"` menentukan nama field di JSON.
- `Quota` adalah jumlah tiket yang dijual. Angka inilah yang nanti diperebutkan.
- `mu` (mutex) menjaga slice `events` supaya dua request tidak menulisnya bersamaan.

## Langkah 1: route

@@code step01/main.go 30-67@@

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

@@code step02/internal/model/event.go@@

- `Event` adalah data yang disimpan. `EventInput` hanya berisi field yang boleh dikirim client, lengkap dengan aturannya di tag `binding`.
- `required` artinya wajib diisi, `gt=0` lebih dari 0, `gte=0` 0 atau lebih, `lte=100000` paling banyak 100000, `max=100` paling banyak 100 huruf. Daftar lengkapnya ada di [Validasi Gin: Tag Bawaan](#gin-validation--tag-bawaan).

## Langkah 2: repository dan service

@@code step02/internal/repository/event.go@@

Interface `EventRepository` adalah daftar kemampuan penyimpanan. Untuk sekarang yang memenuhinya adalah `Memory` (slice di memori, file `memory.go`). Di langkah 3 kita menggantinya dengan PostgreSQL tanpa mengubah service.

@@code step02/internal/service/event.go 11-38@@

Service merapikan nama dengan `strings.TrimSpace` dan tidak tahu apa-apa soal HTTP.

## Langkah 2: satu bentuk error

@@code step02/internal/handler/response.go 27-71@@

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

@@code step03/internal/migrations/00001_create_events.sql@@

- `-- +goose Up` adalah perintah untuk membuat tabel. `-- +goose Down` untuk membatalkannya.
- `BIGSERIAL` membuat id otomatis 1, 2, 3, dan seterusnya. `TIMESTAMPTZ` menyimpan waktu beserta zona waktunya.

## Langkah 3: repository GORM

`memory.go` dihapus. `internal/repository/event.go` sekarang berisi interface yang sama, ditambah `EventGorm`:

@@code step03/internal/repository/event.go 21-59@@

- `First(&e, id)` mencari satu baris. Kalau tidak ada, GORM mengembalikan `gorm.ErrRecordNotFound`, yang kita ubah menjadi `model.ErrNotFound` (service tidak perlu tahu soal GORM).
- `Select(...).Updates(e)` hanya mengubah empat kolom itu. `RowsAffected == 0` artinya id-nya tidak ada.

## Langkah 3: menjalankan migration saat start

@@code step03/internal/migrations/migrations.go 13-33@@

- `//go:embed *.sql` memasukkan semua file `.sql` ke dalam program, jadi server tidak butuh folder migration saat dijalankan.
- `NewPostgresSessionLocker` mengunci migration: kalau dua server start bersamaan, hanya satu yang menjalankannya.

## Langkah 3: main.go

@@code step03/cmd/api/main.go 18-44@@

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

@@code step04/config.yaml@@

@@code step04/internal/config/config.go 27-61@@

- `SetEnvPrefix("APP")` + `AutomaticEnv()`: env `APP_SERVER_ADDR` menimpa `server.addr`, `APP_DATABASE_DSN` menimpa `database.dsn`.
- `Validate` mengumpulkan **semua** kesalahan dengan `errors.Join`, supaya bisa diperbaiki sekaligus.

## Langkah 4: main.go

@@diff step03/cmd/api/main.go step04/cmd/api/main.go hunks=3-5@@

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

@@code step05/internal/migrations/00002_create_bookings.sql@@

`REFERENCES events (id)` adalah **foreign key**: booking hanya bisa menunjuk event yang benar-benar ada.

@@code step05/internal/model/booking.go@@

Satu pesanan paling banyak 10 tiket (`lte=10`).

## Langkah 5: service Book

@@code step05/internal/service/booking.go 20-41@@

Empat langkah yang masuk akal: baca event, cek sisa tiket, simpan booking, tulis `sold` yang baru. `SetSold` adalah method baru di `EventRepository` (satu `UPDATE events SET sold = ?`), dan `BookingRepository.Create` menyimpan satu baris booking.

Handler-nya (`internal/handler/booking.go`) sama seperti handler event: `parseID`, `ShouldBindJSON`, panggil service, lalu `201`. Di `fail`, error baru diberi status:

@@diff step04/internal/handler/response.go step05/internal/handler/response.go@@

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

@@code step06/internal/repository/booking.go 13-55@@

- `Transaction(func(tx) error)`: GORM membuka transaksi. Fungsi mengembalikan `nil` = COMMIT, mengembalikan error = ROLLBACK. Semua perintah di dalamnya harus memakai `tx`, bukan `r.db`.
- `clause.Locking{Strength: "UPDATE"}` menambahkan `FOR UPDATE` di akhir `SELECT`.
- `SetSold` di `EventRepository` dihapus, karena sekarang ditulis di dalam transaksi.

## Langkah 6: service jadi pendek

@@code step06/internal/service/booking.go 10-22@@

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

@@code step07/internal/repository/booking.go 26-58@@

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

@@code step08/internal/migrations/00003_add_event_version.sql@@

@@diff step07/internal/model/event.go step08/internal/model/event.go@@

- `gorm:"default:1"`: tanpa ini, GORM mengirim `0` saat membuat event baru (nilai kosong `int`), bukan memakai `DEFAULT 1` dari tabel.
- `EventUpdate` = `EventInput` + `Version`. Field `EventInput` ikut menjadi field `EventUpdate` (**embedding**), jadi JSON-nya tetap datar.

## Langkah 8: Update yang memeriksa version

@@code step08/internal/repository/event.go 50-69@@

- `Where("version = ?", e.Version)`: hanya ubah kalau versinya masih yang dibaca client.
- `"version": gorm.Expr("version + 1")`: setiap perubahan menaikkan versi.
- `clause.Returning{}` menambah `RETURNING *`, jadi `e` langsung berisi data terbaru (termasuk `sold` dan `version` baru).
- `RowsAffected == 0`: id-nya tidak ada (404), atau versinya sudah berubah (409 `version_conflict`).

Service dan handler hanya mengganti `EventInput` menjadi `EventUpdate`, dan `fail` mendapat satu baris untuk `ErrConflict`:

@@diff step07/internal/handler/response.go step08/internal/handler/response.go@@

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

@@diff step08/internal/repository/booking.go try-optimistic/internal/repository/booking.go@@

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

@@code step09/internal/migrations/00004_add_event_sold_check.sql@@

GORM mengubah error PostgreSQL ini (kode `23514`) menjadi `gorm.ErrCheckConstraintViolated`, karena kita memasang `TranslateError: true` di langkah 3:

@@diff step08/internal/repository/event.go step09/internal/repository/event.go@@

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

@@code step10/internal/migrations/00005_create_seats.sql@@

- `ON DELETE CASCADE`: kalau booking-nya dihapus, kursinya ikut terhapus.
- Nama constraint ditulis sendiri (`seats_event_id_seat_no_key`), supaya mudah dikenali di pesan error.

## Langkah 10: model

@@diff step09/internal/model/booking.go step10/internal/model/booking.go@@

- `Seats []int` dengan `gorm:"-"`: ikut dikirim di JSON, tapi GORM tidak mencari kolom `seats` di tabel `bookings`.
- Untuk sementara satu booking = satu kursi. `BookingInput` sekarang berisi `seat`, bukan `quantity`.

## Langkah 10: Book dengan satu kursi

@@code step10/internal/repository/booking.go 29-72@@

- `? <= quota` di `WHERE`: nomor kursi tidak boleh melebihi jumlah kursi.
- `gorm.ErrDuplicatedKey`: GORM menerjemahkan error UNIQUE dari PostgreSQL (kode `23505`). Kita mengubahnya menjadi `ErrSeatTaken`. Karena error dikembalikan, transaksi ROLLBACK: `sold` dan booking yang sudah ditulis ikut batal.
- `whyNot` sekarang membedakan tiga hal: event tidak ada (404), nomor kursi di luar kuota (400), atau tiket habis (409).

## Langkah 10: daftar kursi terisi

Client perlu tahu kursi mana yang masih kosong. Route baru `GET /events/:id/seats`:

@@diff step09/internal/handler/booking.go step10/internal/handler/booking.go@@

`TakenSeats` di repository mengambil semua `seat_no` untuk satu event, urut dari kecil. Di `fail`, dua error baru:

@@diff step09/internal/handler/response.go step10/internal/handler/response.go@@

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

@@diff step10/internal/model/booking.go step11/internal/model/booking.go@@

Aturan di tag `binding`, dibaca dari kiri ke kanan:

| Aturan | Artinya |
| --- | --- |
| `required,min=1,max=10` | wajib ada, 1 sampai 10 kursi |
| `unique` | tidak boleh ada nomor yang sama, misalnya `[5,5]` |
| `dive,gt=0` | `dive` = periksa setiap isi slice; setiap nomor harus lebih dari 0 |

## Langkah 11: Book dengan banyak kursi

@@diff step10/internal/repository/booking.go step11/internal/repository/booking.go hunks=3@@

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

@@code step12/internal/migrations/00006_add_booking_hold.sql@@

Perhatikan trik dua baris pertama. Kolom baru diisi `'paid'` untuk semua booking yang **sudah ada** (dibuat sebelum ada fitur bayar, jadi dianggap lunas). Lalu nilai bawaannya diganti `'pending'` untuk booking **baru**.

## Langkah 12: config dan model

Lama penahanan diatur di config:

@@diff step11/config.yaml step12/config.yaml@@

@@diff step11/internal/config/config.go step12/internal/config/config.go hunks=3-4@@

Viper mengubah teks `"10m"` menjadi `time.Duration` 10 menit secara otomatis. Model booking mendapat dua field:

@@diff step11/internal/model/booking.go step12/internal/model/booking.go@@

`ExpiresAt` berupa pointer (`*time.Time`), karena booking lama tidak punya batas waktu (`NULL` di database, `null` di JSON).

## Langkah 12: service mengisi batas waktu

@@code step12/internal/service/booking.go 12-28@@

Service yang menentukan aturan bisnis "pending selama `holdTTL`". Repository hanya menyimpan: `Book` sekarang menerima `*model.Booking` yang sudah diisi service, lalu melengkapi `ID` dan `Quantity`.

Repository juga mendapat `Get` untuk route baru `GET /bookings/:id`:

@@diff step11/internal/repository/booking.go step12/internal/repository/booking.go hunks=5@@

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

@@diff step12/config.yaml step13/config.yaml@@

`StatusExpired = "expired"` ditambahkan di `model`, dan `ExpireEvery` di `BookingConfig` (dengan cek `>= 1s`).

## Langkah 13: melepas booking yang lewat waktu

Di repository, versi paling sederhana dulu:

@@code step13/internal/repository/booking.go 105-135@@

- `ExpireDue` mencari semua booking `pending` yang `expires_at`-nya sudah lewat, lalu melepasnya satu per satu.
- `release`: kurangi `sold`, hapus kursinya, tandai `expired`, dalam satu transaksi.
- Urutannya sama dengan `Book`: baris event dulu, baru kursi. Ingat pelajaran deadlock di langkah 11.

## Langkah 13: worker Expirer

@@code step13/internal/worker/expirer.go 12-40@@

- `time.NewTicker(x.every)` mengirim sinyal ke `ticker.C` setiap `every` (30 detik).
- `select` menunggu salah satu dari dua hal: sinyal ticker (kerjakan), atau `ctx.Done()` (server berhenti, keluar dari loop).
- Error tidak menghentikan worker. Ia mencatatnya, lalu mencoba lagi di detik berikutnya.

## Langkah 13: graceful shutdown

Sekarang ada dua hal yang berjalan: server HTTP dan worker. Saat server dimatikan (Ctrl+C, atau deploy versi baru), keduanya harus berhenti dengan rapi: tidak memutus request di tengah jalan, dan tidak memutus worker di tengah transaksi. Ini disebut **graceful shutdown** (penjelasan lengkap ada di [Golang Gin: Server](#gin--server)).

@@code step13/cmd/api/main.go 47-81@@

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

@@diff step13/internal/repository/booking.go step14/internal/repository/booking.go hunks=2@@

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

@@code step15/internal/migrations/00007_create_payments.sql@@

@@code step15/internal/model/payment.go 8-23@@

## Langkah 15: service Pay

@@code step15/internal/service/payment.go 22-45@@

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

@@code step16/internal/migrations/00008_create_idempotency_keys.sql@@

`key TEXT PRIMARY KEY`: satu key hanya bisa disimpan sekali. Inilah yang menjaga dari request bersamaan.

## Langkah 16: menyimpan key dan pembayaran bersama

@@code step16/internal/repository/payment.go 48-80@@

- `clause.OnConflict{DoNothing: true}` membuat `INSERT ... ON CONFLICT DO NOTHING`: kalau key sudah ada, tidak error, hanya `RowsAffected == 0`.
- Kalau dua transaksi memasukkan key yang sama bersamaan, PostgreSQL membuat yang kedua **menunggu** sampai yang pertama selesai. Setelah itu, yang kedua melihat key sudah ada, lalu mengambil pembayaran yang dibuat transaksi pertama.
- Key, pembayaran, dan status `paid` disimpan dalam **satu transaksi**. Tidak mungkin ada key tanpa pembayaran, atau pembayaran tanpa key.

## Langkah 16: service dan handler

@@code step16/internal/service/payment.go 22-61@@

- Langkah 1 adalah jalan cepat: key sudah pernah dipakai, langsung kirim hasil lamanya.
- `sameBooking`: satu key hanya untuk satu booking. Key yang dipakai untuk booking lain dijawab `422 idempotency_key_reused`.

@@code step16/internal/handler/payment.go 23-43@@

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

@@code step17/internal/payment/signature.go 14-39@@

- Yang ditandatangani: `timestamp + "." + body`. Timestamp ikut ditandatangani, jadi tidak bisa diganti.
- Webhook yang lebih tua (atau lebih "masa depan") dari `tolerance` ditolak. Tanpa ini, orang yang pernah menyadap satu webhook bisa mengirimnya ulang kapan saja (**replay attack**).
- `hmac.Equal`, bukan `==`: `==` berhenti di huruf pertama yang berbeda, jadi lama prosesnya membocorkan berapa huruf yang sudah cocok.

## Langkah 17: config secret

@@diff step16/config.yaml step17/config.yaml@@

@@diff step16/internal/config/config.go step17/internal/config/config.go hunks=4@@

Server **menolak jalan** kalau secret masih contoh dari `config.yaml` atau terlalu pendek. Secret asli diisi lewat env, tidak pernah ditulis di file yang masuk git. Membuat secret acak: `openssl rand -hex 32`.

## Langkah 17: handler webhook

@@code step17/internal/handler/payment.go 54-80@@

- Body dibaca **mentah** dulu dengan `io.ReadAll`, karena tanda tangan dihitung dari byte yang persis. `io.LimitReader` membatasinya 64 KiB.
- Baru setelah tanda tangan cocok, body diubah menjadi struct dengan `binding.JSON.BindBody` (JSON + validasi tag `binding`).
- Tanda tangan salah dijawab `401`, dan alasannya hanya ditulis di log.

@@diff step16/internal/model/payment.go step17/internal/model/payment.go hunks=2@@

`oneof=succeeded failed`: status selain dua itu ditolak validasi.

## Langkah 17: Confirm dan payment gateway palsu

`Pay` sekarang membuat pembayaran `pending`, dan `CreateWithKey` tidak lagi mengubah booking menjadi `paid`. Yang mengubahnya adalah `Confirm`, versi paling sederhana dulu:

@@code step17/internal/repository/payment.go 80-100@@

Untuk mencoba tanpa payment gateway sungguhan, kita membuat program kecil `cmd/fakepay` yang mengirim webhook bertanda tangan, persis seperti payment gateway:

@@code step17/cmd/fakepay/main.go 21-43@@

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

@@diff step17/internal/model/booking.go step18/internal/model/booking.go hunks=2-3@@

Pembayaran mendapat aturan yang sama, ditambah status `refund_needed`: uang sudah masuk, tapi booking-nya sudah expired atau dibatalkan, jadi uangnya harus dikembalikan.

@@diff step17/internal/model/payment.go step18/internal/model/payment.go hunks=2-3@@

## Langkah 18: Confirm mengikuti state machine

@@code step18/internal/repository/payment.go 80-113@@

- Baris pembayaran dikunci `FOR UPDATE`. Dua webhook untuk pembayaran yang sama diproses **satu per satu**, dan yang kedua melihat status yang sudah diubah yang pertama.
- `CanMovePayment` gagal (misalnya `succeeded` → `succeeded`, atau `succeeded` → `failed`): tidak ada yang diubah, jawabannya `"ignored"`. Tetap `200`, supaya payment gateway berhenti mengirim ulang.
- Uang masuk untuk booking yang tidak bisa lagi menjadi `paid`: pembayaran ditandai `refund_needed`, bukan `succeeded`. Booking-nya tidak disentuh.

## Langkah 18: batal, dan CHECK untuk status

Pembeli sekarang bisa membatalkan booking `pending` sendiri (`POST /bookings/:id/cancel`):

@@code step18/internal/repository/booking.go 134-168@@

`release` sekarang menerima status tujuan, jadi dipakai bersama oleh worker (`expired`) dan pembatalan (`cancelled`). `ErrInvalidTransition` dijawab `409 invalid_transition`. Seperti langkah 9, database juga ikut menjaga:

@@code step18/internal/migrations/00009_add_status_checks.sql@@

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

@@code step19/internal/migrations/00010_one_active_payment.sql@@

Bagian pertama membereskan data lama dulu (pelajaran dari langkah 9: index tidak bisa dibuat selama ada data yang melanggarnya).

## Langkah 19: menerjemahkan error

@@diff step18/internal/repository/payment.go step19/internal/repository/payment.go@@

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

@@code step20/internal/migrations/00011_create_users.sql@@

`bookings.user_id` boleh `NULL`, untuk booking lama yang dibuat sebelum ada login.

@@code step20/internal/model/user.go 8-30@@

`json:"-"`: hash password tidak pernah ikut dikirim ke client.

## Langkah 20: AuthService

@@code step20/internal/service/auth.go 41-72@@

- Email yang tidak terdaftar tetap menjalankan `bcrypt` dengan hash palsu (`dummyHash`). Tanpa ini, login dengan email tidak terdaftar menjawab jauh lebih cepat, dan penyerang bisa menebak email mana yang terdaftar.
- Token berisi `sub` (id user) dan `exp` (kedaluwarsa, 15 menit), ditandatangani dengan HMAC-SHA256, sama seperti webhook di langkah 17.
- `WithValidMethods` menolak token dengan algoritma lain, `WithExpirationRequired` menolak token tanpa `exp`.

`auth.secret` diperiksa saat start seperti secret webhook: minimal 32 karakter, bukan contoh dari `config.yaml`. Isi lewat `APP_AUTH_SECRET`.

## Langkah 20: middleware RequireLogin

@@code step20/internal/middleware/auth.go 12-31@@

`c.Set("userID", id)` menitipkan id user ke context Gin, dan handler membacanya dengan `middleware.UserID(c)`. Route booking dan pembayaran sekarang dipasang di belakang middleware ini:

@@diff step19/internal/handler/booking.go step20/internal/handler/booking.go hunks=2-3@@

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

@@code step21/internal/migrations/00012_add_user_role.sql@@

@@diff step20/internal/model/user.go step21/internal/model/user.go@@

## Langkah 21: role di dalam token

@@diff step20/internal/service/auth.go step21/internal/service/auth.go@@

Role ikut disimpan di token, jadi middleware tidak perlu membaca database di setiap request. Akibatnya: kalau role user diubah, token lamanya masih membawa role lama sampai ia login lagi.

@@code step21/internal/middleware/auth.go 30-41@@

@@diff step20/internal/handler/event.go step21/internal/handler/event.go@@

Middleware dijalankan berurutan: `login` dulu (mengisi role), baru `admin` (memeriksanya).

## Langkah 21: kepemilikan di service

@@diff step20/internal/service/booking.go step21/internal/service/booking.go@@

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

@@diff step21/config.yaml step22/config.yaml@@

## Langkah 22: EventCache

@@code step22/internal/service/cache.go 16-64@@

- Key memakai awalan nama app dan versi (`booking:event:v1:7`). Kalau bentuk `Event` berubah, ganti ke `v2`, dan salinan lama otomatis tidak terbaca.
- Redis bermasalah = dianggap MISS dan dicatat di log. Request tetap dilayani dari database.

## Langkah 22: memakai cache

@@diff step21/internal/service/event.go step22/internal/service/event.go hunks=2-3@@

Handler menambah header `X-Cache: HIT` atau `MISS`, supaya kita bisa melihat dari mana jawabannya. `BookingService` memanggil `cache.Forget` setelah `Book` dan `Cancel` berhasil:

@@diff step21/internal/service/booking.go step22/internal/service/booking.go hunks=2-3@@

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

@@diff step22/config.yaml step23/config.yaml@@

## Langkah 23: middleware RateLimitPerUser

@@code step23/internal/middleware/ratelimit.go 14-37@@

- Key per route dan per user, misalnya `booking:book:user:3`.
- Redis bermasalah: request tetap dilayani (**fail-open**). Rate limit melindungi, tapi tidak boleh membuat seluruh booking mati hanya karena Redis.
- `X-RateLimit-Remaining` memberi tahu sisa jatah, `Retry-After` kapan boleh mencoba lagi.

Dipasang setelah `RequireLogin`, karena butuh id user:

@@diff step22/internal/handler/booking.go step23/internal/handler/booking.go hunks=1@@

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

@@code step24/internal/middleware/requestid.go 10-25@@

ID dari client hanya dipakai kalau aman ditulis ke log (huruf, angka, `_`, `-`, paling panjang 64). Kalau tidak, dibuat baru dengan `rand.Text()` (Go 1.24 ke atas).

@@code step24/internal/middleware/logger.go 12-29@@

`logging.From(ctx)` (file `internal/logging/logging.go`) mengambil logger itu kembali di mana pun ada `ctx`: di service, di worker, di handler webhook. Semua baris log dari satu request membawa `request_id` yang sama.

## Langkah 24: ErrorHandler

@@code step24/internal/middleware/errors.go 15-74@@

- `known`: tabel error dari `model` dan jawabannya. Dulu isinya tersebar di `switch` panjang di `fail`. Menambah error baru = menambah satu baris.
- `AppError` untuk error yang lahir di sisi HTTP (token salah, header kurang, id bukan angka), lengkap dengan status dan code-nya.
- Error yang tidak dikenal: detailnya ditulis ke log **bersama request_id**, client hanya menerima pesan umum.

## Langkah 24: handler jadi lebih pendek

@@diff step23/internal/handler/event.go step24/internal/handler/event.go hunks=1-2@@

`fail` dan `failBind` di `handler/response.go` dihapus. Yang tersisa hanya `JSONFieldNames`, `badInput`, dan `parseID`. Middleware auth juga ikut memakai jalur yang sama:

@@diff step23/internal/middleware/auth.go step24/internal/middleware/auth.go hunks=2@@

Di `main.go`, log GORM diarahkan ke `slog` (`gormlogger.NewSlogLogger`, hanya query error dan query lebih lambat dari 200 ms), dan `gin.Default()` diganti `gin.New()` dengan middleware kita sendiri:

@@code step24/cmd/api/main.go 45-51@@

@@code step24/cmd/api/main.go 85-89@@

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

@@code step25/internal/platform/platform.go 21-58@@

- `server.mode` (baru di config, `debug` atau `release`): saat `release`, log ditulis sebagai JSON, mudah diolah program pengumpul log.
- Provider yang membuka koneksi mengembalikan fungsi **cleanup** (menutup koneksi). Wire memanggil semuanya dengan urutan terbalik saat aplikasi berhenti.

## Langkah 25: App

@@code step25/internal/server/app.go 17-71@@

- Batas waktu di `http.Server`: client yang lambat atau nakal tidak bisa menahan koneksi selamanya.
- `Run` menunggu salah satu dari dua hal: sinyal berhenti, atau server gagal jalan (misalnya port terpakai). Setelah itu: `stop()` membatalkan `ctx` milik worker (tanpa ini, saat port terpakai worker tidak pernah berhenti dan `wg.Wait()` menunggu selamanya), `Shutdown`, lalu tunggu worker. Hasil asli saat port sudah dipakai: `level=ERROR msg=server error="listen tcp :18080: bind: address already in use"`, lalu program keluar dengan `exit=1`.

## Langkah 25: Wire

@@code step25/internal/di/wire.go 17-47@@

- `wire.FieldsOf`: setiap bagian `Config` menjadi bahan tersendiri, jadi provider cukup meminta bagian yang ia perlukan (`config.BookingConfig`, bukan seluruh `Config`).
- `wire.Bind`: service meminta interface `repository.BookingRepository`, dan Wire memberinya `*repository.BookingGorm`.

```bash
go run github.com/google/wire/cmd/wire@v0.7.0 ./internal/di
```

Perintah ini menulis `internal/di/wire_gen.go`, berisi pemanggilan semua provider dengan urutan yang benar, termasuk membatalkan koneksi yang sudah dibuka kalau provider berikutnya gagal.

## Langkah 25: main.go yang baru

@@code step25/cmd/api/main.go 14-37@@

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

@@code step26/internal/handler/health.go 15-65@@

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

@@code step27/internal/repository/booking_test.go 19-59@@

- `t.Skip`: test ditandai dilewati, bukan gagal.
- `gormlogger.Discard`: error yang memang sengaja dipancing (kursi bentrok) tidak perlu memenuhi layar.
- `SetMaxOpenConns(20)`: tanpa batas ini, 100 goroutine bisa membuka 100 koneksi, padahal PostgreSQL hanya menerima 100 (`max_connections`, beberapa disisihkan untuk superuser). Test jadi kadang gagal dengan `remaining connection slots are reserved` (hasil asli).
- `migrations.Up`: database test selalu punya tabel terbaru.
- `t.Helper()`: kalau gagal, Go menunjuk baris di test yang memanggil, bukan baris di dalam helper.

## Langkah 27: 100 goroutine memperebutkan 10 kursi

@@code step27/internal/repository/booking_test.go 61-98@@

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

@@diff step27/internal/repository/booking.go try-race-test/internal/repository/booking.go hunks=2@@

```text
--- FAIL: TestBookConcurrent (0.18s)
    booking_test.go:96: sold=1 seats=10, want 10 and 10
FAIL
```

`UNIQUE` masih menjaga kursi (10 kursi terisi), tapi `sold` hanya 1: sembilan tulisan saling menimpa. Test langsung menangkapnya.

## Langkah 27: tapi masih ada kekurangan

Test ini menjaga repository. Bagaimana dengan **aturan bisnis** di service? Di folder `try-pay-bug` (juga salinan langkah 27) pemeriksaan batas waktu di `PaymentService.Pay` dihapus:

@@diff step27/internal/service/payment.go try-pay-bug/internal/service/payment.go hunks=2@@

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

@@code step28/internal/model/booking_test.go 5-23@@

Satu baris di tabel = satu kasus. Menambah kasus cukup menambah satu baris. Pola ini disebut **table-driven test**, dan paling umum di Go.

@@code step28/internal/payment/signature_test.go 12-44@@

`t.Run(tt.name, ...)` membuat **subtest**: setiap kasus punya nama sendiri di output, dan bisa dijalankan sendirian dengan `go test -run TestVerify/too_old`.

## Langkah 28: repository palsu

@@code step28/internal/service/payment_test.go 13-51@@

Trik **embedding interface**: `fakeBookings` berisi `repository.BookingRepository` (bernilai nil), jadi otomatis memenuhi interface itu. Kita cukup menulis method yang benar-benar dipakai `Pay`. Kalau service memanggil method lain, test langsung panic, tanda test-nya perlu diperbarui.

## Langkah 28: test Pay

@@code step28/internal/service/payment_test.go 53-94@@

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
