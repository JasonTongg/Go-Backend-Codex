Bab ini membahas dua hal. Pertama, cara menulis aturan di tag `binding`: simbol apa yang dipakai dan jebakannya. Kedua, dari mana data dibaca: body JSON, query string, path, header, atau form, lengkap dengan method `ShouldBind...` untuk masing-masing. Di akhir ada perbedaan `Bind` dan `ShouldBind`.

Semua hasil di bab ini diukur dengan Gin v1.12.0 (validator v10.30.1). Handler contoh memakai bentuk balasan dari [bab Pengantar & Setup](#gin-validation--pengantar): 422 `{"errors": {...}}` untuk gagal validasi dan 400 `{"message": "..."}` untuk data yang tidak bisa dibaca. Isi `errors` di sini masih berupa `field Go → nama aturan` dari helper sementara `fieldTags`. Versi dengan pesan yang rapi ada di [bab Error Handling](#gin-validation--error-handling).

## Bentuk tag `binding`

**Kegunaan:** menulis semua aturan satu field dalam satu baris, misalnya "wajib dan harus email", "boleh kosong tapi kalau diisi minimal 3 huruf", atau "email atau nomor telepon".

```go
Field Type `binding:"aturan1,aturan2=param,aturan3|aturan4"`
```

| Simbol | Arti | Contoh |
| --- | --- | --- |
| `,` | **DAN**: semua aturan harus lolos, dicek dari kiri ke kanan | `required,email` |
| `=` | memberi parameter ke aturan | `min=3` |
| `\|` | **ATAU**: cukup salah satu yang lolos | `email\|e164` |
| spasi di dalam parameter | pemisah kalau parameternya berisi beberapa nilai | `oneof=admin user guest` |
| `omitempty` (di depan) | kalau kosong, lewati semua aturan sesudahnya | `omitempty,min=3` |
| `-` | jangan cek field ini sama sekali | `binding:"-"` |
| `0x2C` / `0x7C` | cara menulis karakter `,` / `\|` di dalam parameter | `excludesall=0x2C` |

Contoh semua simbol dalam satu struct:

```go
type SignupForm struct {
	Contact string `json:"contact" binding:"required,email|e164"`
	Role    string `json:"role"    binding:"omitempty,oneof=admin user guest"`
	Nick    string `json:"nick"    binding:"omitempty,min=3"`
	Tags    string `json:"tags"    binding:"excludesall=0x2C"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"contact":"budi@mail.com","tags":"a b"}` | 200 | lolos |
| `{"contact":"+628123456789","role":"admin"}` | 200 | lolos (nomor telepon diterima lewat `e164`) |
| `{"contact":"0812","role":"root","nick":"ab","tags":"a,b"}` | 422 | `{"Contact":"email\|e164","Nick":"min","Role":"oneof","Tags":"excludesall"}` |
| `{"contact":"budi@mail.com","nick":""}` | 200 | lolos (`nick` kosong dilewati `omitempty`) |

Dari tabel ini:

- Kalau aturan ATAU gagal, nama aturannya dilaporkan utuh: `email|e164`.
- `0x2C` adalah kode untuk karakter koma. Ditulis begitu karena `,` sudah berarti DAN. `"a,b"` ditolak, `"a b"` lolos.

### Urutan aturan

Aturan dicek dari kiri ke kanan. Begitu satu aturan gagal, field itu **berhenti dicek**, jadi satu field paling banyak menghasilkan satu error.

Dengan `RegisterRequest` dari bab Pengantar, body `{"name":"","email":"","age":20,"password":""}` menghasilkan:

```json
{"errors":{"Email":"required","Name":"required","Password":"required"}}
```

`Name` gagal di `required`, bukan di `min=3`, karena `min` tidak sempat dicek. Karena itu `required` atau `omitempty` selalu ditaruh **paling depan**.

```anim
{
  "title": "Aturan dicek dari kiri ke kanan dan berhenti di aturan pertama yang gagal",
  "layout": "flow",
  "nodes": [
    {"id": "v", "label": "`Name`", "sub": "isi `\"\"`"},
    {"id": "req", "label": "`required`"},
    {"id": "min", "label": "`min=3`"}
  ],
  "edges": [
    {"from": "v", "to": "req"},
    {"from": "req", "to": "min", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v"], "edges": ["v>req"], "token": {"edge": "v>req", "label": "\"\""}, "text": "Nilai `Name` yang kosong masuk ke aturan paling kiri, `required`."},
    {"nodes": ["req"], "text": "`required` gagal, jadi `Name` berhenti dicek dan hanya punya satu error: `required`."},
    {"nodes": ["min"], "edges": ["req>min"], "text": "`min=3` tidak sempat dicek; karena itu `required` atau `omitempty` selalu ditaruh paling depan."}
  ]
}
```

### `-`: lewati field

Untuk field biasa (string, angka), `binding:"-"` sama saja dengan tidak menulis tag `binding`. Bedanya terasa pada field bertipe **struct**. Gin selalu ikut mengecek aturan di dalam struct bertingkat, kecuali field itu diberi `-`:

```go
type Shipment struct {
	From Address `json:"from"`
	To   Address `json:"to" binding:"-"`
}
```

Body `{}` menghasilkan error hanya dari `From`:

```text
Key: 'Shipment.From.City' Error:Field validation for 'City' failed on the 'required' tag
Key: 'Shipment.From.ZipCode' Error:Field validation for 'ZipCode' failed on the 'required' tag
```

Aturan `City` dan `ZipCode` di dalam `To` tidak dicek sama sekali.

### Tiga jebakan

- **Jangan beri spasi setelah koma.** `binding:"required, email"` dibaca sebagai aturan `" email"` (dengan spasi di depan).
- **Huruf besar dan kecil dibedakan.** `Required` tidak sama dengan `required`.
- **Aturan yang tidak dikenal membuat panic, bukan error.** Validator tidak mengembalikan `err`, tapi langsung panic.

Hasil tes dua jebakan pertama dengan `gin.Recovery()` terpasang:

| Tag | Status | Pesan panic di log |
| --- | --- | --- |
| `binding:"required, email"` | 500 | `Undefined validation function ' email' on field 'Email'` |
| `binding:"Required,email"` | 500 | `Undefined validation function 'Required' on field 'Email'` |

Panic ini muncul saat struct itu **pertama kali divalidasi**, bukan saat program mulai. Program tetap bisa jalan, lalu endpoint-nya gagal saat dipanggil. Dengan `gin.New()` tanpa `Recovery`, client bahkan tidak mendapat balasan sama sekali (lihat bab Pengantar). Cara paling aman: setiap endpoint punya minimal satu test yang mengirim request sungguhan.

## Tag nama dan tag aturan

**Kegunaan:** membaca data dari tempat yang benar. Satu endpoint bisa mengambil ID dari path, filter dari query string, token dari header, dan data utama dari body.

Setiap field butuh dua jenis tag:

- **tag nama**: nama data di request yang dibaca ke field ini. Jenis tag-nya tergantung sumber data.
- **tag `binding`**: aturan validasinya. Sama untuk semua sumber.

| Sumber data | Method | Tag nama | Contoh request |
| --- | --- | --- | --- |
| body JSON | `ShouldBindJSON` | `json` | `{"email":"budi@mail.com"}` |
| query string | `ShouldBindQuery` | `form` | `/products?page=2` |
| path (route) | `ShouldBindUri` | `uri` | `/users/:id` |
| header | `ShouldBindHeader` | `header` | `X-Request-ID: ...` |
| form HTML / upload file | `ShouldBind` | `form` | `email=budi%40mail.com` |
| otomatis menurut `Content-Type` | `ShouldBind` | `json` atau `form` | lihat bagian `ShouldBind` |

Semua method di atas melakukan dua langkah yang sama: **isi struct dari request, lalu jalankan aturan `binding`**. Kalau langkah pertama gagal (misalnya `page=abc` tidak bisa jadi angka), langkah kedua tidak jalan dan error-nya bukan `validator.ValidationErrors`.

```anim
{
  "title": "Dua langkah di setiap ShouldBind...: isi struct, lalu jalankan aturan binding",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request"},
    {"id": "fill", "label": "1. isi struct", "sub": "`json` / `form` / `uri`"},
    {"id": "rules", "label": "2. aturan `binding`"},
    {"id": "h", "label": "handler", "sub": "`err == nil`"}
  ],
  "edges": [
    {"from": "req", "to": "fill"},
    {"from": "fill", "to": "rules"},
    {"from": "rules", "to": "h"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>fill"], "token": {"edge": "req>fill", "label": "request"}, "text": "Request masuk, lalu handler memanggil salah satu method `ShouldBind...`."},
    {"nodes": ["fill"], "text": "Langkah 1: isi struct dari request, memakai tag nama (`json`, `form`, `uri`, `header`)."},
    {"nodes": ["fill"], "text": "Kalau langkah 1 gagal (misalnya `page=abc` tidak bisa jadi angka), langkah 2 tidak jalan dan error-nya bukan `validator.ValidationErrors`."},
    {"nodes": ["rules"], "edges": ["fill>rules"], "token": {"edge": "fill>rules", "label": "struct"}, "text": "Langkah 2: jalankan aturan di tag `binding`, sama untuk semua sumber."},
    {"nodes": ["h"], "edges": ["rules>h"], "token": {"edge": "rules>h", "label": "err == nil"}, "text": "Kalau `err == nil`, data sudah lolos semua aturan dan handler boleh lanjut."}
  ]
}
```

Kalau tag nama tidak ditulis, Gin memakai **nama field Go apa adanya**. Contohnya untuk query:

```go
type SearchQuery struct {
	Search string // tanpa tag form
}
```

| URL | Isi `Search` |
| --- | --- |
| `/search?Search=kopi` | `"kopi"` |
| `/search?search=kopi` | `""` (huruf kecil tidak cocok) |

Jadi selalu tulis tag nama secara eksplisit.

## Query string: `ShouldBindQuery` dan tag `form`

**Kegunaan:** halaman daftar dengan paging, sort, dan filter, misalnya `/products?page=2&per_page=20&sort=-created_at&tag=promo`.

```go
type ListQuery struct {
	Page    int      `form:"page"                json:"page"     binding:"omitempty,min=1"`
	PerPage int      `form:"per_page,default=20" json:"per_page" binding:"min=1,max=100"`
	Sort    string   `form:"sort"                json:"sort"     binding:"omitempty,oneof=name created_at -created_at"`
	Tags    []string `form:"tag"                 json:"tags"     binding:"omitempty,max=3"`
}

func listProducts(c *gin.Context) {
	var q ListQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, q)
}
```

Isi tag `form` di sini:

- `form:"page"`: parameter `page` di URL masuk ke `Page`. Teks `"2"` otomatis diubah menjadi angka `2`.
- `form:"per_page,default=20"`: kalau `per_page` tidak dikirim atau kosong, isinya `20`. Nilai default dipasang **sebelum** validasi, jadi `min=1` di `PerPage` tidak pernah gagal karena parameter tidak dikirim.
- `form:"tag"` pada slice: `?tag=promo&tag=baru` menjadi `["promo","baru"]`.

Tag `json` hanya untuk balasan `c.JSON(..., q)` di contoh ini, tidak dipakai untuk membaca query.

| URL | Status | Balasan |
| --- | --- | --- |
| `/products?page=2&per_page=50&sort=-created_at&tag=promo&tag=baru` | 200 | `{"page":2,"per_page":50,"sort":"-created_at","tags":["promo","baru"]}` |
| `/products` | 200 | `{"page":0,"per_page":20,"sort":"","tags":null}` |
| `/products?per_page=` | 200 | `{"page":0,"per_page":20,"sort":"","tags":null}` |
| `/products?page=0&per_page=500&sort=price&tag=a&tag=b&tag=c&tag=d` | 422 | `{"errors":{"PerPage":"max","Sort":"oneof","Tags":"max"}}` |
| `/products?page=abc` | 400 | `{"message":"strconv.ParseInt: parsing \"abc\": invalid syntax"}` |

Dari tabel ini:

- `page=0` lolos karena `omitempty`: angka `0` dianggap kosong.
- `max=3` pada slice artinya maksimal 3 item. Empat `tag` ditolak.
- `page=abc` dibalas 400, bukan 422. Teks `abc` gagal diubah jadi angka, jadi validasi tidak sempat jalan.

### Tanggal di query

Field `time.Time` butuh tag `time_format` berisi layout tanggal Go. Tambahkan `time_utc:"1"` supaya tanggal dibaca sebagai UTC. Tanpa tag itu, tanggal dibaca dengan zona waktu lokal server.

```go
type ReportQuery struct {
	From time.Time `form:"from" time_format:"2006-01-02" time_utc:"1" binding:"required"`
	To   time.Time `form:"to"   time_format:"2006-01-02" time_utc:"1" binding:"required,gtfield=From"`
}
```

| URL | Status | Balasan |
| --- | --- | --- |
| `/reports?from=2026-01-01&to=2026-01-31` | 200 | `{"From":"2026-01-01T00:00:00Z","To":"2026-01-31T00:00:00Z"}` |
| `/reports?from=2026-01-31&to=2026-01-01` | 422 | `{"errors":{"To":"gtfield"}}` |
| `/reports?from=2026-01-31` | 422 | `{"errors":{"To":"required"}}` |
| `/reports?from=31-01-2026&to=2026-02-01` | 400 | `{"message":"parsing time \"31-01-2026\" as \"2006-01-02\": cannot parse \"31-01-2026\" as \"2006\""}` |

`gtfield=From` artinya `To` harus setelah `From`. Aturan pembanding antar field dibahas di [bab Aturan Bawaan](#gin-validation--tag-bawaan).

#### Kenapa isinya `2006-01-02`?

`2006-01-02` bukan tanggal sungguhan, tetapi **contoh format**. Go tidak memakai kode seperti `YYYY-MM-DD`. Go memakai satu **tanggal patokan** yang sudah ditentukan, lalu kamu menulis tanggal patokan itu dalam bentuk yang kamu mau:

```text
Mon Jan 2 15:04:05 MST 2006
```

Angka-angkanya sengaja dibuat urut 1 sampai 7:

| Bagian | Kode di layout | Angka patokan |
| --- | --- | --- |
| bulan | `01`, `1`, atau `Jan` | 1 |
| hari | `02` atau `2` | 2 |
| jam | `15` (24 jam) atau `03` (12 jam) | 3 (sore) |
| menit | `04` | 4 |
| detik | `05` | 5 |
| tahun | `2006` atau `06` | 6 |
| zona waktu | `-0700` | 7 |

Jadi `time_format:"2006-01-02"` artinya "tahun 4 digit, strip, bulan 2 digit, strip, hari 2 digit". Go tidak membaca `2006` sebagai tahun 2006, tetapi sebagai "taruh tahunnya di sini".

Percobaan dengan Go 1.26, memformat tanggal 24 Desember 2026 jam 09:05:07:

| Layout | Hasil |
| --- | --- |
| `2006-01-02` | `2026-12-24` |
| `02/01/2006` | `24/12/2026` |
| `02-01-2006 15:04` | `24-12-2026 09:05` |
| `2 Jan 2006` | `24 Dec 2026` |
| `YYYY-MM-DD` | `YYYY-MM-DD` (tidak dikenali, keluar apa adanya) |
| `2026-27-03` | `24246-247-09` (kacau) |

Layout `2026-27-03` kacau karena Go membaca setiap potongan sebagai kode, bukan angka biasa:

| Potongan | Dibaca sebagai | Hasil |
| --- | --- | --- |
| `2` | hari | `24` |
| `02` | hari 2 digit | `24` |
| `6` | bukan kode, ditulis apa adanya | `6` |
| `-` | strip | `-` |
| `2` | hari | `24` |
| `7` | bukan kode, ditulis apa adanya | `7` |
| `-` | strip | `-` |
| `03` | jam (12 jam) | `09` |

Untuk membaca input, layout yang salah langsung menghasilkan error:

| Layout | Input | Hasil |
| --- | --- | --- |
| `2006-01-02` | `2026-01-31` | 31 Januari 2026 |
| `02-01-2006` | `31-01-2026` | 31 Januari 2026 |
| `2006-01-02` | `31-01-2026` | error `cannot parse "31-01-2026" as "2006"` |
| `2026-27-03` | `2026-01-31` | error `cannot parse "-01-31" as "6-"` |

Baris ketiga adalah penyebab balasan 400 di tabel `/reports` di atas: urutan input tidak cocok dengan layout.

Cara memakainya: tulis **tanggal patokan Go** dalam bentuk input yang kamu terima.

- Input `2026-12-24` → `time_format:"2006-01-02"`.
- Input `24/12/2026` → `time_format:"02/01/2006"`.

Urutan yang perlu diingat: **01/02 03:04:05 PM '06 -0700**. Go juga punya nama siap pakai, misalnya `time.DateOnly` (`"2006-01-02"`) dan `time.RFC3339` (`"2006-01-02T15:04:05Z07:00"`).

## Path: `ShouldBindUri` dan tag `uri`

**Kegunaan:** endpoint detail, ubah, atau hapus yang membawa ID di path, misalnya `GET /users/:id` atau `DELETE /orders/:id`.

Nama di tag `uri` harus sama dengan nama parameter di route (`:id` → `uri:"id"`).

```go
type UserURI struct {
	ID string `uri:"id" binding:"required,uuid"`
}

type OrderURI struct {
	ID int `uri:"id" binding:"required,gt=0"`
}

// router.GET("/users/:id", ...)  → c.ShouldBindUri(&UserURI{})
// router.GET("/orders/:id", ...) → c.ShouldBindUri(&OrderURI{})
```

| URL | Status | Balasan |
| --- | --- | --- |
| `/users/550e8400-e29b-41d4-a716-446655440000` | 200 | `{"ID":"550e8400-e29b-41d4-a716-446655440000"}` |
| `/users/42` | 422 | `{"errors":{"ID":"uuid"}}` |
| `/orders/42` | 200 | `{"ID":42}` |
| `/orders/0` | 422 | `{"errors":{"ID":"required"}}` |
| `/orders/abc` | 400 | `{"message":"strconv.ParseInt: parsing \"abc\": invalid syntax"}` |

`/orders/0` gagal di `required`, bukan di `gt=0`, karena `0` adalah nilai kosong untuk `int`.

Untuk path, banyak API memilih membalas **404** untuk semua ID yang tidak valid (baik 400 maupun 422), karena dari sisi client artinya sama: "data itu tidak ada". Contohnya ada di bagian Gabungan di bawah.

## `uri` atau `form`?

**Kegunaan:** memilih tag yang benar saat ID atau nilai lain bisa datang dari URL. Keduanya terlihat "membaca URL", tetapi bagian URL yang dibaca berbeda.

```text
POST /orders/42?id=99
     └───┬────┘ └─┬─┘
       path     query string

body (form):  id=7
```

| Tag | Membaca dari | Contoh | Method |
| --- | --- | --- | --- |
| `uri` | **path**, bagian yang ada di route (`:id`) | `/orders/`**`42`** | `ShouldBindUri` |
| `form` | **query string**, bagian setelah `?` | `/orders/42?`**`id=99`** | `ShouldBindQuery` |
| `form` | **body form** dari form HTML (`application/x-www-form-urlencoded` atau upload file) | body **`id=7`** | `ShouldBind` |

Nama `form` memang menyesatkan. Nama itu berasal dari form HTML, tetapi di Go query string dan body form disimpan di tempat yang sama (`Request.Form`), jadi Gin memakai satu tag untuk keduanya. Hanya `uri` yang membaca path.

Percobaan: route `/orders/:id` dengan dua struct berikut, dibaca dengan tiga method.

```go
type ByURI struct {
	ID int `uri:"id"`
}

type ByForm struct {
	ID int `form:"id"`
}
```

| Request | `ShouldBindUri` (`uri`) | `ShouldBindQuery` (`form`) | `ShouldBind` (`form`) |
| --- | --- | --- | --- |
| `GET /orders/42` | 42 | 0 | 0 |
| `GET /orders/42?id=99` | 42 | 99 | 99 |
| `POST /orders/42`, body `id=7` | 42 | 0 | 7 |
| `POST /orders/42?id=99`, body `id=7` | 42 | 99 | 7 |

Dari tabel ini:

- `uri` selalu `42`. Ia hanya melihat `/orders/42`, sedangkan `?id=99` dan body tidak dibaca.
- `ShouldBindQuery` hanya membaca bagian setelah `?`. Di `/orders/42` tanpa `?id=...` hasilnya `0`, walaupun path berisi `42`.
- `ShouldBind` dengan tag `form` membaca query dan body. Kalau keduanya ada, nilai dari body yang dipakai (`7`, bukan `99`).

| Datanya ada di | Contoh | Tag dan method |
| --- | --- | --- |
| route, sebagai penunjuk data | `GET /users/:id`, `DELETE /orders/:id` | `uri` + `ShouldBindUri` |
| filter atau paging | `/products?page=2&sort=name` | `form` + `ShouldBindQuery` |
| form HTML atau upload | form login, upload avatar | `form` + `ShouldBind` |
| body JSON | `{"name":"Kopi"}` | `json` + `ShouldBindJSON` |

Cara mudah mengingatnya: ada titik dua (`:id`) di route, pakai `uri`. Ada tanda tanya (`?`) atau form HTML, pakai `form`.

## Header: `ShouldBindHeader` dan tag `header`

**Kegunaan:** header wajib dari client, misalnya `X-Request-ID` untuk tracing, versi aplikasi, atau jenis client.

```go
type ClientHeader struct {
	RequestID string `header:"X-Request-ID" binding:"required,uuid"`
	Client    string `header:"X-Client"     binding:"omitempty,oneof=web android ios"`
}
```

| Header yang dikirim | Status | Balasan |
| --- | --- | --- |
| `X-Request-ID: 550e8400-e29b-41d4-a716-446655440000`, `X-Client: android` | 200 | `{"RequestID":"550e8400-e29b-41d4-a716-446655440000","Client":"android"}` |
| (tidak ada) | 422 | `{"errors":{"RequestID":"required"}}` |
| `x-request-id: 550e8400-e29b-41d4-a716-446655440000`, `x-client: desktop` | 422 | `{"errors":{"Client":"oneof"}}` |

Baris ketiga menunjukkan nama header **tidak membedakan huruf besar dan kecil**: `x-request-id` tetap terbaca. Gin menyamakan nama header sebelum dicocokkan.

## `ShouldBind`: pilih otomatis menurut `Content-Type`

**Kegunaan:** satu endpoint yang menerima JSON dari aplikasi mobile **dan** form HTML biasa dari website, misalnya `POST /login`.

`ShouldBind` melihat method dan header `Content-Type`, lalu memilih cara membaca yang cocok. Struct-nya perlu tag `json` **dan** `form`:

```go
type LoginForm struct {
	Email    string `form:"email"    json:"email"    binding:"required,email"`
	Password string `form:"password" json:"password" binding:"required,min=8"`
}
```

| Request | Dibaca sebagai | Status | Hasil |
| --- | --- | --- | --- |
| `POST`, `Content-Type: application/json`, body JSON | JSON | 200 | lolos |
| `POST`, `Content-Type: application/x-www-form-urlencoded`, `email=budi%40mail.com&password=rahasia123` | form | 200 | lolos |
| `GET /login?email=budi%40mail.com&password=rahasia123` (body JSON ikut dikirim) | query | 200 | lolos, body diabaikan |
| `POST` tanpa `Content-Type`, body JSON | form | 422 | `{"Email":"required","Password":"required"}` |
| `POST`, `Content-Type: text/plain`, body JSON | form | 422 | `{"Email":"required","Password":"required"}` |

Dari tabel ini:

- **Request `GET` selalu dibaca dari query string**, apa pun `Content-Type`-nya.
- **`Content-Type` yang tidak dikenal atau kosong dibaca sebagai form.** Body JSON-nya tidak dibaca, jadi semua field kosong. Ini beda dengan `ShouldBindJSON` yang tidak peduli `Content-Type`.
- **Lupa tag `form` membuat form selalu gagal.** Struct yang hanya punya tag `json` menerima form `email=...&password=...` dengan hasil 422 `{"Email":"required","Password":"required"}`, karena Gin mencari parameter bernama `Email` dan `Password` (nama field Go).

Kalau endpoint hanya menerima JSON, pakai `ShouldBindJSON`. Lebih jelas dan tidak bergantung pada header dari client.

## Form dan upload file

**Kegunaan:** form upload foto profil, lampiran dokumen, atau bukti transfer.

Body `multipart/form-data` dibaca dengan `ShouldBind`. File dibaca ke field bertipe `*multipart.FileHeader`, dan `required` memastikan file-nya ada:

```go
type AvatarForm struct {
	Name   string                `form:"name"   binding:"required"`
	Avatar *multipart.FileHeader `form:"avatar" binding:"required"`
}

func uploadAvatar(c *gin.Context) {
	var form AvatarForm
	if err := c.ShouldBind(&form); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, gin.H{
		"name":     form.Name,
		"filename": form.Avatar.Filename,
		"size":     form.Avatar.Size,
	})
}
```

```bash
curl -X POST localhost:8080/avatar -F name=Budi -F avatar=@budi.png
```

| Isi form | Status | Balasan |
| --- | --- | --- |
| `name=Budi`, file `budi.png` (10 byte) | 200 | `{"filename":"budi.png","name":"Budi","size":10}` |
| `name=Budi`, tanpa file | 422 | `{"errors":{"Avatar":"required"}}` |

Validator hanya bisa mengecek **ada atau tidaknya** file. Ukuran dan jenis file (misalnya hanya PNG, maksimal 2 MB) dicek sendiri di handler dari `form.Avatar.Size` dan isi file-nya.

## Gabungan: path, query, dan body sekaligus

**Kegunaan:** endpoint seperti `POST /orders/:id/items?dry_run=true` yang mengambil ID dari path, opsi dari query, dan data dari body.

Buat **satu struct untuk setiap sumber**, lalu bind satu per satu:

```go
type ItemURI struct {
	OrderID int `uri:"id" binding:"required,gt=0"`
}

type ItemQuery struct {
	DryRun bool `form:"dry_run"`
}

type AddItemRequest struct {
	ProductID int `json:"product_id" binding:"required,gt=0"`
	Qty       int `json:"qty"        binding:"required,min=1,max=99"`
}

// router.POST("/orders/:id/items", addItem)
func addItem(c *gin.Context) {
	var uri ItemURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "order tidak ditemukan"})
		return
	}

	var q ItemQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var item AddItemRequest
	if err := c.ShouldBindJSON(&item); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusCreated, gin.H{
		"order_id": uri.OrderID,
		"dry_run":  q.DryRun,
		"item":     item,
	})
}
```

| Request | Status | Balasan |
| --- | --- | --- |
| `POST /orders/7/items?dry_run=true`, `{"product_id":10,"qty":2}` | 201 | `{"dry_run":true,"item":{"product_id":10,"qty":2},"order_id":7}` |
| `POST /orders/0/items`, `{"product_id":10,"qty":2}` | 404 | `{"message":"order tidak ditemukan"}` |
| `POST /orders/abc/items`, `{"product_id":10,"qty":2}` | 404 | `{"message":"order tidak ditemukan"}` |
| `POST /orders/7/items?dry_run=maybe`, `{"product_id":10,"qty":2}` | 400 | `{"message":"strconv.ParseBool: parsing \"maybe\": invalid syntax"}` |
| `POST /orders/7/items`, `{"product_id":10,"qty":0}` | 422 | `{"errors":{"Qty":"required"}}` |
| `POST /orders/7/items`, `{"qty":100}` | 422 | `{"errors":{"ProductID":"required","Qty":"max"}}` |

Kenapa tidak satu struct dengan tag `uri`, `form`, dan `json` sekaligus? Karena setiap `ShouldBind...` menjalankan **semua** aturan di struct. Saat `ShouldBindUri` jalan, field dari body masih kosong dan langsung gagal di `required`.

### Satu request, empat sumber

**Kegunaan:** melihat dengan jelas **bagian request mana dibaca oleh method mana**. Contoh ini memakai keempat sumber sekaligus: path, query string, header, dan body JSON.

Request yang dikirim client:

```http
PUT /users/7?notify=true&tag=go&tag=sql
X-Request-Id: abc-123
Content-Type: application/json

{"name":"Ann","address":{"city":"Jakarta"}}
```

Satu struct untuk setiap sumber, lalu bind satu per satu:

```go
type UserURI struct {
	ID int `uri:"id" binding:"required,min=1"`
}

type UserQuery struct {
	Notify bool     `form:"notify"`
	Tags   []string `form:"tag"`
	Page   int      `form:"page,default=1"`
}

type UserHeader struct {
	RequestID string `header:"X-Request-Id"`
}

type UpdateUserRequest struct {
	Name    string `json:"name" binding:"required"`
	Address struct {
		City string `json:"city"`
	} `json:"address"`
}

// router.PUT("/users/:id", updateUser)
func updateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusNotFound, gin.H{"message": "user tidak ditemukan"})
		return
	}

	var q UserQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var h UserHeader
	if err := c.ShouldBindHeader(&h); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	var body UpdateUserRequest
	if err := c.ShouldBindJSON(&body); err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}

	c.JSON(http.StatusOK, gin.H{
		"id":         uri.ID,
		"notify":     q.Notify,
		"tags":       q.Tags,
		"page":       q.Page,
		"request_id": h.RequestID,
		"name":       body.Name,
		"city":       body.Address.City,
	})
}
```

Bagian request yang dibaca setiap method, dan isi struct sesudahnya:

| Method | Bagian request yang dibaca | Isi struct sesudah bind |
| --- | --- | --- |
| `ShouldBindUri(&uri)` | `7` dari `/users/7`, cocok dengan `:id` di route | `UserURI{ID: 7}` |
| `ShouldBindQuery(&q)` | `notify=true&tag=go&tag=sql` (sesudah `?`) | `UserQuery{Notify: true, Tags: ["go","sql"], Page: 1}` |
| `ShouldBindHeader(&h)` | baris `X-Request-Id: abc-123` | `UserHeader{RequestID: "abc-123"}` |
| `ShouldBindJSON(&body)` | body `{"name":"Ann","address":{"city":"Jakarta"}}` | `Name: "Ann"`, `Address.City: "Jakarta"` |

Setiap method **hanya melihat bagiannya sendiri**: `ShouldBindQuery` tidak membaca body, `ShouldBindJSON` tidak membaca URL, dan `ShouldBindUri` hanya membaca parameter yang ditulis dengan `:` di route. `Page` berisi `1` karena `page` tidak dikirim, jadi `default=1` dipakai.

Hasil untuk beberapa variasi request (semua dengan `Content-Type: application/json`):

| Request | Status | Balasan |
| --- | --- | --- |
| request di atas | 200 | `{"city":"Jakarta","id":7,"name":"Ann","notify":true,"page":1,"request_id":"abc-123","tags":["go","sql"]}` |
| `PUT /users/7`, tanpa header, `{"name":"Ann"}` | 200 | `{"city":"","id":7,"name":"Ann","notify":false,"page":1,"request_id":"","tags":null}` |
| `PUT /users/7?page=3`, `x-request-id: abc-123`, `{"name":"Ann","age":30}` | 200 | `{"city":"","id":7,"name":"Ann","notify":false,"page":3,"request_id":"abc-123","tags":null}` |
| `PUT /users/abc`, `{"name":"Ann"}` | 404 | `{"message":"user tidak ditemukan"}` |
| `PUT /users/0`, `{"name":"Ann"}` | 404 | `{"message":"user tidak ditemukan"}` |
| `PUT /users/7?notify=maybe`, `{"name":"Ann"}` | 400 | `{"message":"strconv.ParseBool: parsing \"maybe\": invalid syntax"}` |
| `PUT /users/7`, `{"address":{"city":"Jakarta"}}` | 422 | `{"errors":{"Name":"required"}}` |
| `PUT /users/7`, body kosong | 400 | `{"message":"EOF"}` |

Dari tabel ini:

- **Yang tidak dikirim tidak dianggap error**, kecuali field-nya punya `binding:"required"`. Header yang hilang membuat `request_id` kosong, dan `tag` yang hilang membuat `tags` jadi `null`.
- **Nilai default hanya dipakai kalau parameternya tidak dikirim.** `?page=3` tetap menghasilkan `3`.
- **Nama header tidak membedakan huruf besar dan kecil.** `x-request-id` tetap masuk ke `RequestID`.
- **Field JSON yang tidak ada di struct diabaikan.** `"age":30` tidak membuat error.
- **Teks yang tidak bisa diubah ke tipe field** (`abc` ke `int`, `maybe` ke `bool`) gagal sebelum validasi, jadi error-nya bukan error validasi. `/users/0` gagal di aturan `required` karena `0` adalah nilai kosong untuk `int`.
- **Body kosong** membuat `ShouldBindJSON` gagal dengan `EOF`.

## Membaca body dua kali: `ShouldBindBodyWith`

**Kegunaan:** body yang bentuknya bisa beberapa macam, misalnya pembayaran dengan `type` kartu atau transfer, dan masing-masing punya field wajib sendiri.

Body request hanya bisa dibaca **sekali**. `ShouldBindJSON` kedua di handler yang sama mendapat body yang sudah habis:

```go
type CardPayment struct {
	Type string `json:"type" binding:"required,eq=card"`
	Card string `json:"card" binding:"required,len=16"`
}

type TransferPayment struct {
	Type string `json:"type" binding:"required,eq=transfer"`
	Bank string `json:"bank" binding:"required"`
}

func twice(c *gin.Context) {
	var card CardPayment
	var transfer TransferPayment
	err1 := c.ShouldBindJSON(&card)
	err2 := c.ShouldBindJSON(&transfer) // body sudah habis dibaca
	c.JSON(http.StatusOK, gin.H{"err1": fmt.Sprint(err1), "err2": fmt.Sprint(err2)})
}
```

Dengan body `{"type":"transfer","bank":"BCA"}`, `err1` berisi error validasi `CardPayment` (wajar, karena ini transfer), tapi `err2` berisi `EOF`: body kosong, padahal datanya cocok untuk `TransferPayment`.

`ShouldBindBodyWithJSON` menyimpan body di context saat pertama kali dibaca, lalu memakai salinan itu untuk panggilan berikutnya:

```go
func pay(c *gin.Context) {
	var card CardPayment
	if err := c.ShouldBindBodyWithJSON(&card); err == nil {
		c.JSON(http.StatusOK, gin.H{"via": "card", "card": card.Card})
		return
	}

	var transfer TransferPayment
	if err := c.ShouldBindBodyWithJSON(&transfer); err == nil {
		c.JSON(http.StatusOK, gin.H{"via": "transfer", "bank": transfer.Bank})
		return
	}

	c.JSON(http.StatusUnprocessableEntity, gin.H{"message": "type harus card atau transfer"})
}
```

| Body | Status | Balasan |
| --- | --- | --- |
| `{"type":"card","card":"4111111111111111"}` | 200 | `{"card":"4111111111111111","via":"card"}` |
| `{"type":"transfer","bank":"BCA"}` | 200 | `{"bank":"BCA","via":"transfer"}` |
| `{"type":"cash"}` | 422 | `{"message":"type harus card atau transfer"}` |

`ShouldBindBodyWithJSON` sama dengan `ShouldBindBodyWith(&obj, binding.JSON)`. Ada juga versi XML, YAML, TOML, dan plain text. Kalau body hanya dibaca sekali, pakai `ShouldBindJSON` biasa karena tidak perlu menyalin body ke memori.

### Arti `required,eq=card` dan `required,len=16`

Satu tag `binding` boleh berisi beberapa aturan yang dipisah koma, dan **semuanya harus lolos**:

| Field | Aturan | Artinya |
| --- | --- | --- |
| `Type` | `required` | `type` wajib dikirim dan tidak boleh kosong |
| `Type` | `eq=card` | isinya harus persis `card` (`eq` = *equal*, sama dengan) |
| `Card` | `required` | `card` wajib dikirim dan tidak boleh kosong |
| `Card` | `len=16` | panjangnya harus tepat 16 karakter |

Hasil tes `CardPayment` saja (`ShouldBindJSON`, kolom kanan = field dan aturan yang gagal):

| Body | Status | Gagal di |
| --- | --- | --- |
| `{"type":"card","card":"4111111111111111"}` | 200 | lolos |
| `{"card":"4111111111111111"}` | 422 | `Type` (`required`) |
| `{"type":"","card":"4111111111111111"}` | 422 | `Type` (`required`) |
| `{"type":"transfer","card":"4111111111111111"}` | 422 | `Type` (`eq`) |
| `{"type":"Card","card":"4111111111111111"}` | 422 | `Type` (`eq`) |
| `{"type":"card","card":"411111111111"}` | 422 | `Card` (`len`) |
| `{"type":"card"}` | 422 | `Card` (`required`) |
| `{"type":"card","card":"abcdefghijklmnop"}` | 200 | lolos |
| `{"type":"transfer","bank":"BCA"}` | 422 | `Type` (`eq`), `Card` (`required`) |

Dari tabel ini:

- **`eq` membedakan huruf besar dan kecil.** `"Card"` ditolak.
- **Aturan dicek dari kiri ke kanan dan berhenti di yang pertama gagal.** `type` yang tidak dikirim atau kosong gagal di `required`. `type` yang dikirim tetapi isinya lain gagal di `eq`.
- **`len=16` hanya menghitung panjang**, tidak memeriksa isinya angka. `"abcdefghijklmnop"` (16 huruf) lolos.

Kalau nomor kartu harus angka, tambahkan `numeric`: `binding:"required,len=16,numeric"`.

| Body | Status | Gagal di |
| --- | --- | --- |
| `{"card":"4111111111111111"}` | 200 | lolos |
| `{"card":"abcdefghijklmnop"}` | 422 | `Card` (`numeric`) |
| `{"card":"411111111111"}` | 422 | `Card` (`len`) |

**Kenapa contoh ini memakai `eq`?** `eq=card` dan `eq=transfer` berfungsi sebagai **penanda jenis**. Body transfer pasti gagal di `CardPayment` karena `Type` gagal `eq` (baris terakhir tabel pertama), sehingga `pay` lanjut mencoba `TransferPayment`. Tanpa `eq`, body yang kebetulan punya field yang cocok bisa diterima oleh struct yang salah.

## `Bind` vs `ShouldBind`

**Kegunaan:** memilih method yang tidak mengunci status balasan, supaya kita bisa membalas 422 untuk gagal validasi dan 400 untuk body rusak.

Setiap `ShouldBind...` punya kembaran tanpa "Should": `Bind`, `BindJSON`, `BindQuery`, `BindUri`, `BindHeader`, dan seterusnya. Bedanya:

| | `ShouldBindJSON` | `BindJSON` |
| --- | --- | --- |
| Mengembalikan error | ya | ya |
| Membalas sendiri saat gagal | tidak | ya: `c.AbortWithError(400, err)` |
| Status saat body terlalu besar (`http.MaxBytesReader`) | kita yang menentukan | 413 |
| Handler setelahnya (middleware berikutnya) | tetap jalan | dihentikan (`Abort`) |

Masalahnya, `BindJSON` sudah menulis status 400 sebelum kita sempat memilih status lain:

```go
func registerWithBind(c *gin.Context) {
	var req RegisterRequest
	if err := c.BindJSON(&req); err != nil {
		c.JSON(http.StatusUnprocessableEntity, gin.H{"message": "validasi gagal"})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"name": req.Name})
}
```

Dengan body `{"name":"Jo"}`, client menerima status **400** (bukan 422) dengan body `{"message":"validasi gagal"}`, dan di mode debug Gin mencetak:

```text
[GIN-debug] [WARNING] Headers were already written. Wanted to override status code 400 with 422
```

Kalau handler langsung `return` setelah `BindJSON` gagal, client menerima status 400 dengan **body kosong**. Error-nya hanya tersimpan di `c.Errors` untuk dibaca middleware.

| Handler | Body | Status | Body balasan |
| --- | --- | --- | --- |
| `BindJSON` lalu `c.JSON(422, ...)` | `{"name":"Jo"}` | 400 | `{"message":"validasi gagal"}` |
| `BindJSON` lalu `return` | `{"name":"Jo"}` | 400 | (kosong) |
| `BindJSON` dengan `http.MaxBytesReader` 64 byte | body 211 byte | 413 | (kosong) |

**Gampangnya:** pakai `ShouldBind...` di semua handler. `Bind...` hanya cocok kalau balasan 400 kosong memang sudah cukup, atau ada middleware yang membaca `c.Errors` untuk membuat balasannya.

## Ringkasan

| Sumber | Method | Tag nama | Catatan |
| --- | --- | --- | --- |
| body JSON | `ShouldBindJSON` | `json` | tidak peduli `Content-Type` |
| query string | `ShouldBindQuery` | `form` | `default=...`, slice dari parameter berulang, `time_format` |
| path | `ShouldBindUri` | `uri` | nama sama dengan `:param` di route |
| header | `ShouldBindHeader` | `header` | nama tidak membedakan huruf besar/kecil |
| form / upload | `ShouldBind` | `form` | file: `*multipart.FileHeader` |
| otomatis | `ShouldBind` | `json` + `form` | `GET` → query; `Content-Type` tak dikenal → form |
| body dua kali | `ShouldBindBodyWithJSON` | `json` | body disimpan di context |

Bacaan berikutnya: daftar aturan yang bisa ditulis di tag `binding` ada di [bab Aturan Bawaan](#gin-validation--tag-bawaan).
