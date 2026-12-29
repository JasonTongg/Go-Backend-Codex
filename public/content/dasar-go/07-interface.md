Interface adalah daftar method yang **harus dimiliki** sebuah tipe. Fungsi yang meminta interface tidak peduli tipe aslinya apa, asal method-nya ada. Inilah yang membuat project Go bisa mengganti database dengan versi palsu saat tes, atau mengganti email dengan SMS tanpa mengubah kode pemanggilnya.

## Interface pertama

**Kegunaan:** satu fungsi bisa bekerja dengan banyak tipe. Contohnya `KirimStruk` bisa mengirim lewat email atau SMS, dan service bisa memakai repository database atau repository di memori.

```go
type Notifier interface {
	Send(to, msg string) error
}

type EmailNotifier struct{}

func (EmailNotifier) Send(to, msg string) error {
	fmt.Println("email ke", to+":", msg)
	return nil
}

type SMSNotifier struct {
	Sender string
}

func (s SMSNotifier) Send(to, msg string) error {
	fmt.Println("SMS dari", s.Sender, "ke", to+":", msg)
	return nil
}

func KirimStruk(n Notifier, to string) {
	n.Send(to, "terima kasih sudah belanja")
}

func main() {
	KirimStruk(EmailNotifier{}, "andi@mail.com")
	KirimStruk(SMSNotifier{Sender: "TOKO"}, "0812")

	semua := []Notifier{EmailNotifier{}, SMSNotifier{Sender: "TOKO"}}
	for _, n := range semua {
		n.Send("budi", "promo hari ini")
	}
}
```

Output:

```
email ke andi@mail.com: terima kasih sudah belanja
SMS dari TOKO ke 0812: terima kasih sudah belanja
email ke budi: promo hari ini
SMS dari TOKO ke budi: promo hari ini
```

- `type Notifier interface { Send(to, msg string) error }` artinya: "tipe apa pun yang punya method `Send(string, string) error` adalah `Notifier`".
- `EmailNotifier` dan `SMSNotifier` **tidak menulis** "implements Notifier". Cukup punya method-nya. Ini disebut **implementasi implisit**.
- `KirimStruk` hanya tahu `Notifier`. Ia tidak tahu, dan tidak perlu tahu, apakah yang dikirim email atau SMS.
- Slice `[]Notifier` boleh berisi tipe yang berbeda-beda.

## Pola di project sungguhan: repository

**Kegunaan:** service tidak terikat ke satu database. Saat program jalan, service memakai repository PostgreSQL; saat tes, memakai repository palsu di memori yang cepat dan tidak butuh database.

```go
type ProductRepository interface {
	FindByID(id int) (Product, error)
}

type MemoryRepo struct {
	data map[int]Product
}

func (r MemoryRepo) FindByID(id int) (Product, error) {
	p, ok := r.data[id]
	if !ok {
		return Product{}, errors.New("produk tidak ditemukan")
	}
	return p, nil
}

type FakeRepo struct{}

func (FakeRepo) FindByID(id int) (Product, error) {
	return Product{ID: id, Name: "Palsu"}, nil
}

type ProductService struct {
	repo ProductRepository
}

func (s ProductService) NamaProduk(id int) string {
	p, err := s.repo.FindByID(id)
	if err != nil {
		return "error: " + err.Error()
	}
	return p.Name
}

var _ ProductRepository = MemoryRepo{}

func main() {
	mem := MemoryRepo{data: map[int]Product{1: {ID: 1, Name: "Kopi"}}}
	svc := ProductService{repo: mem}
	fmt.Println(svc.NamaProduk(1))
	fmt.Println(svc.NamaProduk(2))

	svc = ProductService{repo: FakeRepo{}}
	fmt.Println(svc.NamaProduk(2))
}
```

Output:

```
Kopi
error: produk tidak ditemukan
Palsu
```

```anim
{
  "title": "ProductService memanggil interface, implementasinya bisa ditukar",
  "layout": "graph",
  "nodes": [
    {"id": "svc", "label": "ProductService", "sub": "`s.repo.FindByID(id)`"},
    {"id": "repo", "label": "ProductRepository", "sub": "interface"},
    {"id": "mem", "label": "MemoryRepo", "sub": "data di map"},
    {"id": "fake", "label": "FakeRepo", "sub": "selalu Palsu"}
  ],
  "edges": [
    {"from": "svc", "to": "repo"},
    {"from": "repo", "to": "mem"},
    {"from": "repo", "to": "fake"}
  ],
  "steps": [
    {"nodes": ["svc"], "text": "`ProductService` hanya punya field `repo ProductRepository`. Ia tidak tahu tipe aslinya."},
    {"nodes": ["repo", "mem"], "edges": ["svc>repo", "repo>mem"], "token": {"edge": "repo>mem", "label": "id 1"}, "text": "Diisi `MemoryRepo`: panggilan `FindByID(1)` sampai ke map dan mengembalikan Kopi."},
    {"nodes": ["repo", "fake"], "edges": ["svc>repo", "repo>fake"], "token": {"edge": "repo>fake", "label": "id 2"}, "text": "Diisi `FakeRepo`: kode `ProductService` sama persis, tapi hasilnya Palsu."},
    {"nodes": ["repo"], "text": "Di project Gin, isinya repository GORM saat program jalan dan repository palsu saat tes."}
  ]
}
```

- `var _ ProductRepository = MemoryRepo{}` adalah **cek saat compile**: kalau `MemoryRepo` kehilangan method `FindByID`, baris ini langsung error. `_` membuang nilainya, jadi tidak ada biaya saat program jalan.
- Interface sebaiknya kecil: satu sampai beberapa method yang benar-benar dipakai pemanggilnya.
- Interface biasanya ditulis di sisi **pemakai** (service), bukan di sisi pembuat (repository).

Pola ini dipakai di [Struktur Project Gin](#gin--struktur-proyek), dan Wire menyambungkan interface ke implementasinya di [Wire: Binding Interface](#wire--binding-interface).

## Pointer receiver dan interface

**Kegunaan:** memahami error compile yang sering muncul saat method memakai pointer receiver, misalnya repository yang menyimpan data di dalam struct-nya.

Kalau method dibuat dengan pointer receiver `(h *Hits)`, yang memenuhi interface adalah `*Hits` (pointer), bukan `Hits`:

```go
type Counter interface {
	Inc()
}

type Hits struct{ n int }

func (h *Hits) Inc() { h.n++ }

func main() {
	var c Counter = Hits{}
	c.Inc()
	fmt.Println(c)
}
```

```
./main.go:14:18: cannot use Hits{} (value of struct type Hits) as Counter value in variable declaration: Hits does not implement Counter (method Inc has pointer receiver)
```

Perbaikannya: kirim pointer.

```go
var _ Counter = (*Hits)(nil)

func main() {
	h := &Hits{}
	var c Counter = h
	c.Inc()
	c.Inc()
	fmt.Println(h.n)
}
```

Output:

```
2
```

`var _ Counter = (*Hits)(nil)` adalah cek compile yang sama seperti sebelumnya, versi pointer. Karena itu constructor di project biasanya mengembalikan pointer: `func NewProductRepo(db *gorm.DB) *ProductRepo`.

## `any`: tipe apa saja

**Kegunaan:** menyimpan nilai yang tipenya belum diketahui: hasil decode JSON yang bentuknya bebas, `gin.H{"data": ...}`, atau argumen `fmt.Println`.

```go
var v any
v = 42
fmt.Println(v)
v = "kopi"
fmt.Println(v)

data := map[string]any{
	"name":  "Kopi",
	"price": 25000,
	"aktif": true,
}
fmt.Println(data)
```

Output:

```
42
kopi
map[aktif:true name:Kopi price:25000]
```

`any` adalah nama lain untuk `interface{}`: interface tanpa method, jadi **semua** tipe memenuhinya. `gin.H` di Gin sebenarnya `map[string]any`.

Harga dari kebebasan ini: compiler tidak tahu isinya apa. Untuk memakai isinya sebagai `string` atau `int`, kamu harus mengeluarkannya dulu dengan **type assertion**.

## Type assertion: `v.(T)`

**Kegunaan:** mengambil nilai asli dari sebuah `any` atau interface, misalnya membaca `price` dari JSON yang di-decode ke map, atau mengambil nilai dari `c.Get("user")` di Gin.

```go
s, ok := v.(string)
fmt.Println(s, ok)

n, ok := v.(int)
fmt.Println(n, ok)
```

Output (dengan `v = "kopi"`):

```
kopi true
0 false
```

- `v.(string)` artinya "saya yakin isinya `string`, keluarkan".
- Dengan bentuk dua nilai (`s, ok :=`), kalau tebakannya salah, `ok` bernilai `false` dan `s` berisi nilai nol. Program tetap jalan.
- Dengan bentuk satu nilai, tebakan yang salah membuat **panic**:

```go
var v any = 42
s := v.(string)
```

```
panic: interface conversion: interface {} is int, not string
```

Selalu pakai bentuk `v, ok :=` untuk data yang datang dari luar.

## Type switch

**Kegunaan:** menangani beberapa kemungkinan tipe sekaligus, misalnya memformat nilai log, atau memilih status HTTP dari jenis error.

```go
func jelaskan(v any) string {
	switch x := v.(type) {
	case nil:
		return "kosong"
	case int:
		return fmt.Sprintf("int, dikali 2 = %d", x*2)
	case string:
		return fmt.Sprintf("string, panjang %d", len(x))
	case []string:
		return fmt.Sprintf("daftar berisi %d", len(x))
	default:
		return fmt.Sprintf("tipe lain: %T", x)
	}
}

func main() {
	fmt.Println(jelaskan(21))
	fmt.Println(jelaskan("kopi"))
	fmt.Println(jelaskan([]string{"a", "b"}))
	fmt.Println(jelaskan(3.5))
	fmt.Println(jelaskan(nil))
}
```

Output:

```
int, dikali 2 = 42
string, panjang 4
daftar berisi 2
tipe lain: float64
kosong
```

`switch x := v.(type)` memeriksa tipe `v`. Di dalam setiap `case`, `x` sudah bertipe sesuai `case` itu: di `case int`, `x` adalah `int` dan bisa dikali.

```anim
{
  "title": "Type switch dengan jelaskan(3.5): case diperiksa dari atas",
  "layout": "graph",
  "nodes": [
    {"id": "v", "label": "`v = 3.5`"},
    {"id": "isInt", "label": "`case int`?", "kind": "decision"},
    {"id": "rInt", "label": "dikali 2", "kind": "end"},
    {"id": "isStr", "label": "`case string`?", "kind": "decision"},
    {"id": "rStr", "label": "panjang", "kind": "end"},
    {"id": "def", "label": "`default`", "sub": "tipe lain: float64", "kind": "end"}
  ],
  "edges": [
    {"from": "v", "to": "isInt"},
    {"from": "isInt", "to": "rInt", "label": "ya", "beside": true},
    {"from": "isInt", "to": "isStr", "label": "tidak"},
    {"from": "isStr", "to": "rStr", "label": "ya", "beside": true},
    {"from": "isStr", "to": "def", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["v"], "text": "`jelaskan(3.5)`: isi `v` adalah `float64`."},
    {"nodes": ["isInt"], "edges": ["v>isInt"], "text": "Apakah `int`? Bukan."},
    {"nodes": ["isStr"], "edges": ["isInt>isStr"], "text": "Apakah `string`? Bukan. (`case nil` dan `[]string` juga dilewati dengan cara yang sama.)"},
    {"nodes": ["def"], "edges": ["isStr>def"], "text": "Tidak ada yang cocok, jadi `default` dijalankan: tipe lain: float64."}
  ]
}
```

## Interface yang dipakai setiap hari

**Kegunaan:** tiga interface kecil dari library standar muncul di hampir semua kode Go. Mengenalinya membuat dokumentasi library jauh lebih mudah dibaca.

| Interface | Method | Dipakai untuk |
| --- | --- | --- |
| `error` | `Error() string` | semua error di Go |
| `fmt.Stringer` | `String() string` | cara sebuah tipe dicetak oleh `fmt` |
| `io.Reader` | `Read(p []byte) (int, error)` | sumber data: file, body request, string |
| `io.Writer` | `Write(p []byte) (int, error)` | tujuan data: file, terminal, response |

### `error` dan `fmt.Stringer`

```go
type Status int

const (
	Draft Status = iota
	Aktif
)

func (s Status) String() string {
	switch s {
	case Draft:
		return "draft"
	case Aktif:
		return "aktif"
	}
	return "tidak dikenal"
}

type Rupiah int

func (r Rupiah) String() string {
	return fmt.Sprintf("Rp%d", int(r))
}

func main() {
	fmt.Println(Draft, Aktif)
	fmt.Println(Rupiah(25000))
	fmt.Printf("%v %d\n", Aktif, Aktif)

	var err error = errors.New("stok habis")
	fmt.Println(err.Error())
}
```

Output:

```
draft aktif
Rp25000
aktif 1
stok habis
```

- Tipe yang punya method `String() string` otomatis dicetak lewat method itu oleh `fmt.Println` dan `%v`. `%d` tetap mencetak angkanya.
- `error` hanyalah interface dengan satu method: `Error() string`. Karena itu kamu bisa membuat tipe error sendiri; caranya ada di [Error](#dasar-go--error).

### `io.Reader` dan `io.Writer`

```go
func hitungBaris(r io.Reader) int {
	sc := bufio.NewScanner(r)
	n := 0
	for sc.Scan() {
		n++
	}
	return n
}

func main() {
	r := strings.NewReader("baris 1\nbaris 2\nbaris 3")
	fmt.Println(hitungBaris(r))

	isi, _ := io.ReadAll(strings.NewReader(`{"name":"Kopi"}`))
	fmt.Println(string(isi), len(isi))

	var w io.Writer = os.Stdout
	fmt.Fprintln(w, "ditulis ke os.Stdout")

	var sb strings.Builder
	fmt.Fprintf(&sb, "ditulis ke %s", "strings.Builder")
	fmt.Println(sb.String())
}
```

Output:

```
3
{"name":"Kopi"} 15
ditulis ke os.Stdout
ditulis ke strings.Builder
```

- `hitungBaris` menerima `io.Reader`, jadi bisa dipakai untuk string (`strings.NewReader`), file (`os.Open`), atau body request HTTP, tanpa diubah.
- `io.ReadAll` membaca semua isi sebuah reader menjadi `[]byte`.
- `fmt.Fprintln` dan `fmt.Fprintf` menulis ke `io.Writer` apa saja: terminal, file, atau `strings.Builder`.

Body request di Gin (`c.Request.Body`) adalah `io.Reader`, dan `json.NewDecoder` membacanya. Lihat [JSON](#dasar-go--json).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| buat interface | `type Notifier interface { Send(to, msg string) error }` |
| memenuhi interface | punya semua method-nya (tanpa kata `implements`) |
| cek saat compile | `var _ Notifier = (*Email)(nil)` |
| tipe apa saja | `any` (= `interface{}`) |
| keluarkan nilai aman | `s, ok := v.(string)` |
| banyak kemungkinan tipe | `switch x := v.(type) { case int: ... }` |
| cara tipe dicetak | method `String() string` |

Halaman berikutnya: membuat, membungkus, dan memeriksa [Error](#dasar-go--error).
