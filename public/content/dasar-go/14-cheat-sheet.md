Ringkasan syntax dasar Go untuk dicari cepat. Setiap bagian menampilkan beberapa bentuk syntax dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah bentuk yang paling sering dipakai. Penjelasan lengkapnya ada di bab masing-masing.

Semua kode di halaman ini dikompilasi dengan Go 1.26, dan perilaku yang disebut di bagian **Hati-hati** dicoba langsung.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Variabel dan perulangan",
      "hint": ":= · const · iota · for · range",
      "q": "Soal apa?",
      "options": [
        {
          "label": "Membuat variabel",
          "hint": ":= · var",
          "cards": [
            "Variabel dan konstanta / Variabel baru: := ★",
            "Variabel dan konstanta / var dan nilai nol"
          ]
        },
        {
          "label": "Konstanta dan daftar status",
          "hint": "const · iota",
          "cards": [
            "Variabel dan konstanta / const dan iota"
          ]
        },
        {
          "label": "Mengulang n kali",
          "hint": "for i := range n",
          "cards": [
            "Perulangan / for klasik dan range angka"
          ]
        },
        {
          "label": "Setiap isi slice atau map",
          "hint": "for i, v := range",
          "cards": [
            "Perulangan / range slice dan map ★"
          ]
        },
        {
          "label": "Loop sampai berhasil",
          "hint": "for { break }",
          "cards": [
            "Perulangan / Loop tanpa akhir"
          ]
        }
      ]
    },
    {
      "label": "Fungsi",
      "hint": "(T, error) · ... · closure · defer",
      "q": "Fungsi seperti apa?",
      "options": [
        {
          "label": "Bisa gagal",
          "hint": "(T, error)",
          "cards": [
            "Fungsi / Hasil + error ★"
          ]
        },
        {
          "label": "Jumlah argumen bebas",
          "hint": "...int · s...",
          "cards": [
            "Fungsi / Variadic"
          ]
        },
        {
          "label": "Mengembalikan fungsi",
          "hint": "func() func() int",
          "cards": [
            "Fungsi / Closure"
          ]
        },
        {
          "label": "Beres-beres di akhir",
          "hint": "defer",
          "cards": [
            "Fungsi / defer untuk beres-beres ★"
          ]
        }
      ]
    },
    {
      "label": "Slice dan map",
      "hint": "append · make · v, ok · delete",
      "q": "Soal apa?",
      "options": [
        {
          "label": "Menambah isi slice",
          "hint": "append · make",
          "cards": [
            "Slice dan map / append dan make ★"
          ]
        },
        {
          "label": "Memotong atau menyalin",
          "hint": "s[a:b] · slices.Clone",
          "cards": [
            "Slice dan map / Potong dan salin"
          ]
        },
        {
          "label": "Ambil dari map",
          "hint": "v, ok := m[k] · delete",
          "cards": [
            "Slice dan map / Map: ambil dengan ok ★"
          ]
        },
        {
          "label": "Map dengan urutan tetap",
          "hint": "slices.Sorted(maps.Keys)",
          "cards": [
            "Slice dan map / Key map terurut"
          ]
        }
      ]
    },
    {
      "label": "Struct dan interface",
      "hint": "struct · *T receiver · interface",
      "q": "Soal apa?",
      "options": [
        {
          "label": "Membuat struct",
          "hint": "struct · NewXxx",
          "cards": [
            "Struct dan method / Struct + constructor ★"
          ]
        },
        {
          "label": "Method yang mengubah data",
          "hint": "func (p *Product)",
          "cards": [
            "Struct dan method / Pointer receiver ★"
          ]
        },
        {
          "label": "Field bersama",
          "hint": "embedding",
          "cards": [
            "Struct dan method / Embedding"
          ]
        },
        {
          "label": "Membuat interface",
          "hint": "interface · var _ I = (*T)(nil)",
          "cards": [
            "Interface / Interface + cek compile ★"
          ]
        },
        {
          "label": "Mengeluarkan nilai dari any",
          "hint": "v.(T) · switch v.(type)",
          "cards": [
            "Interface / Type assertion aman",
            "Interface / Type switch"
          ]
        }
      ]
    },
    {
      "label": "Error",
      "hint": "errors.Is · %w · errors.As · recover",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Mengenali jenis error",
          "hint": "var ErrX · errors.Is",
          "cards": [
            "Error / Sentinel + errors.Is ★"
          ]
        },
        {
          "label": "Menambah keterangan",
          "hint": "fmt.Errorf %w",
          "cards": [
            "Error / Bungkus dengan %w ★"
          ]
        },
        {
          "label": "Error dengan data",
          "hint": "Error() string · errors.As",
          "cards": [
            "Error / Tipe error + errors.As"
          ]
        },
        {
          "label": "Menangkap panic",
          "hint": "defer · recover",
          "cards": [
            "Error / recover di tepi program"
          ]
        }
      ]
    },
    {
      "label": "Goroutine dan channel",
      "hint": "wg.Go · chan · select · Mutex",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Jalankan bersamaan, tunggu semua",
          "hint": "sync.WaitGroup · wg.Go",
          "cards": [
            "Goroutine dan channel / WaitGroup.Go ★"
          ]
        },
        {
          "label": "Kirim data antar goroutine",
          "hint": "chan · close · range",
          "cards": [
            "Goroutine dan channel / Channel: kirim, tutup, range"
          ]
        },
        {
          "label": "Batas waktu menunggu",
          "hint": "select · time.After",
          "cards": [
            "Goroutine dan channel / select dengan timeout"
          ]
        },
        {
          "label": "Data bersama aman",
          "hint": "sync.Mutex · Lock · Unlock",
          "cards": [
            "Goroutine dan channel / Mutex untuk data bersama ★"
          ]
        }
      ]
    },
    {
      "label": "Context",
      "hint": "WithTimeout · ctx.Done · WithValue",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Batas waktu",
          "hint": "WithTimeout · defer cancel",
          "cards": [
            "Context / WithTimeout + defer cancel ★"
          ]
        },
        {
          "label": "Berhenti saat dibatalkan",
          "hint": "select · ctx.Done · ctx.Err",
          "cards": [
            "Context / Berhenti saat ctx.Done"
          ]
        },
        {
          "label": "Titip data request",
          "hint": "WithValue · ctx.Value",
          "cards": [
            "Context / WithValue"
          ]
        }
      ]
    },
    {
      "label": "JSON",
      "hint": "Marshal · Decoder · map[string]any",
      "q": "Arah mana?",
      "options": [
        {
          "label": "Struct ke JSON",
          "hint": "json.Marshal · omitempty",
          "cards": [
            "JSON / Marshal struct ★"
          ]
        },
        {
          "label": "JSON ke struct",
          "hint": "NewDecoder · DisallowUnknownFields",
          "cards": [
            "JSON / Decode body ketat ★"
          ]
        },
        {
          "label": "JSON bentuk bebas",
          "hint": "map[string]any · float64",
          "cards": [
            "JSON / JSON bebas: map[string]any"
          ]
        }
      ]
    },
    {
      "label": "Testing",
      "hint": "t.Run · t.Errorf · t.Fatalf",
      "q": "Mau apa?",
      "options": [
        {
          "label": "Banyak kasus sekaligus",
          "hint": "table-driven · t.Run",
          "cards": [
            "Testing / Table-driven test ★"
          ]
        },
        {
          "label": "Tes fungsi yang mengembalikan error",
          "hint": "t.Fatalf · errors.Is",
          "cards": [
            "Testing / Fatalf untuk error"
          ]
        }
      ]
    }
  ]
}
```

## Yang dipakai di halaman ini

**Kegunaan:** tahu nama apa yang sudah dianggap ada di setiap kartu, supaya kodenya pendek.

Kecuali disebut lain:

- kode kartu ada **di dalam fungsi**; kartu yang menulis `func ...`, `type ...`, atau `var ...` di baris pertama adalah kode di tingkat file;
- `Product` adalah `struct { ID int; Name string; Price int; Stock int }`;
- `kirimEmail`, `panggilAPI`, `find`, dan `repo` adalah fungsi dan variabel milikmu;
- import yang dibutuhkan (`fmt`, `errors`, `strconv`, `os`, `sync`, `time`, `context`, `encoding/json`, `slices`, `maps`) tidak ditulis di kartu.

## Variabel dan konstanta

**Kegunaan:** menyimpan data (harga, stok, nama) dan nilai tetap (batas, daftar status).

**Input:** tidak ada.

<div class="versions">

#### Variabel baru: := ★

- `:=` membuat variabel baru dan menebak tipenya dari nilai di kanan.
- Beberapa variabel sekaligus: `a, b := 1, 2`.
- `=` (tanpa titik dua) mengganti isi variabel yang sudah ada.
- `:=` boleh dipakai lagi kalau minimal satu variabel di kiri masih baru, seperti `err` di baris kedua.

**Pakai kalau:** hampir selalu, di dalam fungsi.

**Hati-hati:** `:=` hanya bisa di dalam fungsi. Di tingkat file, Go menolak dengan `syntax error: non-declaration statement outside function body`.

```go
nama := "Kopi"
harga, stok := 25000, 10
stok = stok - 3

n, err := strconv.Atoi("42")
m, err := strconv.Atoi("7")
fmt.Println(nama, harga, stok, n+m, err)
```

#### var dan nilai nol

- `var x T` membuat variabel berisi **nilai nol** tipenya: `0`, `""`, `false`, atau `nil`.
- Tipe bisa ditulis atau ditebak: `var harga = 25000`.
- Bisa dipakai di tingkat file, untuk variabel package.

**Pakai kalau:** variabel akan diisi nanti (misalnya di dalam `if`), atau variabel di tingkat package.

**Hati-hati:** map dari `var m map[string]int` bernilai `nil`. Membacanya aman, tapi menulis ke dalamnya panic: `assignment to entry in nil map`.

```go
var total int
var nama string
var m map[string]int

fmt.Println(total, nama == "", m == nil)
m = map[string]int{}
m["kopi"] = 1
```

#### const dan iota

- `const` membuat nilai yang tidak bisa diubah.
- `type Status int` membuat tipe sendiri untuk status.
- `iota` mulai dari 0 dan naik 1 setiap baris di blok `const (...)`.

**Pakai kalau:** batas tetap, nama aplikasi, daftar status pesanan atau peran user.

**Hati-hati:** nilai pertama `iota` adalah 0, yang juga nilai nol. Status yang lupa diisi akan terbaca sebagai `Draft`. Kalau itu berbahaya, mulai dari `iota + 1`.

```go
const MaxItem = 100

type Status int

const (
	Draft Status = iota
	Aktif
	Arsip
)
```

</div>

**Rekomendasi:** pakai `:=` di dalam fungsi, `var` hanya kalau butuh nilai nol, dan tipe sendiri + `iota` untuk daftar status. Detail di [Variabel, Tipe & Konstanta](#dasar-go--variabel-tipe).

## Perulangan

**Kegunaan:** mengulang pekerjaan: menjumlah harga, memproses setiap item, mencoba ulang.

**Input:** `menu` = `[]string{"kopi", "teh"}`, `stok` = `map[string]int{"kopi": 10}`.

<div class="versions">

#### for klasik dan range angka

- `for i := 0; i < n; i++` adalah bentuk klasik: awal, syarat, langkah.
- `for i := range n` (Go 1.22+) sama dengan `i` = 0 sampai n-1.
- `for syarat { }` adalah pengganti `while`.

**Pakai kalau:** mengulang sejumlah kali yang sudah diketahui.

**Hati-hati:** Go tidak punya `while`; tulis `for syarat { }`.

```go
for i := 0; i < 3; i++ {
	fmt.Print(i, " ")
}
for i := range 3 {
	fmt.Print(i, " ")
}
n := 1
for n < 100 {
	n *= 2
}
```

#### range slice dan map ★

- `for i, v := range slice` memberi index dan isi.
- `_` membuang yang tidak dipakai.
- `for k, v := range m` memberi key dan value.
- Untuk mengubah isi slice, pakai index: `s[i] = ...`.

**Pakai kalau:** setiap isi daftar atau map.

**Hati-hati:** `v` adalah **salinan**; mengubah `v` tidak mengubah slice. Urutan `range` pada map **acak** setiap kali.

```go
for i, item := range menu {
	fmt.Println(i, item)
}
for _, item := range menu {
	fmt.Println(item)
}
for nama, n := range stok {
	fmt.Println(nama, n)
}
```

#### Loop tanpa akhir

- `for { }` berputar terus.
- `break` keluar dari loop, `continue` lanjut ke putaran berikutnya.
- `return` keluar dari fungsi sekaligus.

**Pakai kalau:** retry sampai berhasil, worker yang menunggu pekerjaan, server.

**Hati-hati:** tanpa `break` atau `return`, loop tidak pernah selesai dan baris sesudahnya tidak dijalankan.

```go
coba := 0
for {
	coba++
	if coba == 3 {
		break
	}
}
fmt.Println("berhenti di", coba)
```

</div>

**Rekomendasi:** `range` untuk daftar, `range n` untuk hitungan, `for { }` + `break` untuk retry. Detail di [Kontrol Alur](#dasar-go--kontrol-alur).

## Fungsi

**Kegunaan:** membungkus satu pekerjaan dengan nama, mengembalikan hasil dan error.

**Input:** tidak ada.

<div class="versions">

#### Hasil + error ★

- Beberapa hasil ditulis dalam kurung: `(int, error)`.
- `error` selalu hasil **terakhir**.
- Berhasil: `return nilai, nil`. Gagal: `return 0, err`.
- Pemanggil langsung mengecek `if err != nil`.

**Pakai kalau:** fungsi apa pun yang bisa gagal: database, file, input user, jaringan.

**Hati-hati:** jumlah variabel di kiri harus sama dengan jumlah hasil. `h := cariHarga("kopi")` ditolak: `assignment mismatch: 1 variable but cariHarga returns 2 values`.

```go
func cariHarga(nama string) (int, error) {
	if nama != "kopi" {
		return 0, errors.New("tidak ada")
	}
	return 25000, nil
}

func pakai() {
	h, err := cariHarga("kopi")
	if err != nil {
		return
	}
	fmt.Println(h)
}
```

#### Variadic

- `n ...int` menerima nol atau lebih `int`. Di dalam fungsi, `n` adalah `[]int`.
- Parameter variadic harus yang terakhir.
- Slice dikirim dengan `...`: `jumlah(harga...)`.

**Pakai kalau:** fungsi yang menerima "berapa pun" nilai, seperti `append` atau `fmt.Println`.

**Hati-hati:** lupa `...` saat mengirim slice ditolak: `cannot use harga (variable of type []int) as int value in argument to jumlah`.

```go
func jumlah(n ...int) int {
	total := 0
	for _, x := range n {
		total += x
	}
	return total
}

func pakaiJumlah() {
	harga := []int{10, 20}
	fmt.Println(jumlah(1, 2))
	fmt.Println(jumlah(harga...))
}
```

#### Closure

- Fungsi di dalam fungsi bisa memakai variabel fungsi luarnya.
- Variabel itu tetap hidup selama fungsi dalamnya masih dipakai.
- Setiap panggilan fungsi luar membuat variabel baru.

**Pakai kalau:** penghitung, fungsi dengan pengaturan yang "dikunci", middleware Gin yang menerima pengaturan.

**Hati-hati:** `a := penghitung()` dan `b := penghitung()` punya `n` sendiri-sendiri; `b()` mulai lagi dari 1.

```go
func penghitung() func() int {
	n := 0
	return func() int {
		n++
		return n
	}
}

func pakaiPenghitung() {
	a := penghitung()
	fmt.Println(a(), a(), a()) // 1 2 3
}
```

#### defer untuk beres-beres ★

- `defer f()` menjalankan `f` saat fungsi selesai, lewat `return`, akhir fungsi, atau panic.
- Beberapa `defer` jalan terbalik: terakhir didaftarkan, pertama dijalankan.
- Argumen `defer` dihitung saat baris `defer` dijalankan.

**Pakai kalau:** menutup file atau koneksi, `Unlock`, `cancel()`, mencatat lama proses.

**Hati-hati:** `defer` di dalam loop baru jalan saat **fungsi** selesai, bukan di akhir setiap putaran. `defer fmt.Println(x)` mencetak nilai `x` saat `defer` ditulis, bukan nilai terakhir.

```go
func baca(path string) error {
	f, err := os.Open(path)
	if err != nil {
		return err
	}
	defer f.Close()
	// pakai f di sini
	return nil
}
```

</div>

**Rekomendasi:** `(T, error)` untuk semua yang bisa gagal, dan `defer` tepat di bawah baris yang membuka sesuatu. Detail di [Fungsi](#dasar-go--fungsi).

## Slice dan map

**Kegunaan:** menyimpan banyak data: daftar produk, stok per nama, hasil query.

**Input:** `menu` = `[]string{"kopi", "teh", "susu"}`.

<div class="versions">

#### append dan make ★

- `append(s, x)` menambah di akhir dan mengembalikan slice baru.
- `make([]T, 0, n)` menyiapkan tempat untuk `n` isi.
- `len` = jumlah isi, `cap` = tempat yang tersedia.

**Pakai kalau:** mengumpulkan hasil di dalam loop.

**Hati-hati:** hasil `append` wajib disimpan: `s = append(s, x)`. Menulis `append(s, 1)` saja ditolak: `append(s, 1) (value of type []int) is not used`.

```go
hasil := make([]string, 0, len(menu))
for _, m := range menu {
	hasil = append(hasil, "es "+m)
}
fmt.Println(hasil, len(hasil), cap(hasil))
```

#### Potong dan salin

- `s[a:b]` mengambil index `a` sampai sebelum `b`.
- Potongan **berbagi isi** dengan slice aslinya.
- `slices.Clone(s)` membuat salinan terpisah.

**Pakai kalau:** pagination, mengambil sebagian daftar.

**Hati-hati:** mengubah potongan ikut mengubah aslinya: setelah `bagian[0] = "x"`, `menu[1]` juga menjadi `"x"`.

```go
bagian := menu[1:3]
salinan := slices.Clone(menu)

bagian[0] = "x"
fmt.Println(menu)    // [kopi x susu]
fmt.Println(salinan) // [kopi teh susu]
```

#### Map: ambil dengan ok ★

- `m[k] = v` menambah atau mengganti.
- `v, ok := m[k]`: `ok` bernilai `false` kalau key tidak ada.
- `delete(m, k)` menghapus; key yang tidak ada tidak error.

**Pakai kalau:** mencari data lewat kunci: stok per nama, cache per ID.

**Hati-hati:** key yang tidak ada menghasilkan nilai nol, jadi stok `0` dan "tidak dijual" sama-sama terbaca `0` tanpa `ok`.

```go
stok := map[string]int{"teh": 0}
stok["kopi"] = 10

if n, ok := stok["teh"]; ok {
	fmt.Println("ada, stok", n)
}
if _, ok := stok["jus"]; !ok {
	fmt.Println("tidak dijual")
}
delete(stok, "teh")
```

#### Key map terurut

- `maps.Keys(m)` memberi semua key.
- `slices.Sorted(...)` mengurutkannya menjadi slice.
- Lalu `range` slice itu untuk urutan tetap.

**Pakai kalau:** output, laporan, atau tes yang butuh urutan yang sama setiap kali.

**Hati-hati:** `for k := range m` urutannya acak setiap kali, walaupun `fmt.Println(m)` terlihat terurut.

```go
harga := map[string]int{
	"teh":  15000,
	"kopi": 25000,
}
keys := slices.Sorted(maps.Keys(harga))
for _, k := range keys {
	fmt.Println(k, harga[k])
}
```

</div>

**Rekomendasi:** `make` + `append` untuk mengumpulkan, `v, ok :=` setiap membaca map dari data luar. Detail di [Array, Slice & Map](#dasar-go--slice-map).

## Struct dan method

**Kegunaan:** satu tipe untuk satu "benda" (produk, user, pesanan) beserta logikanya.

**Input:** tidak ada.

<div class="versions">

#### Struct + constructor ★

- `type Product struct { ... }` membuat tipe dengan field.
- `NewProduct` adalah fungsi biasa yang memvalidasi lalu membuat struct.
- `&Product{...}` mengembalikan alamat struct.

**Pakai kalau:** struct harus selalu dibuat dalam keadaan benar; dipakai di setiap layer project (`NewProductService`).

**Hati-hati:** saat `err != nil`, `p` bernilai `nil`; memakai `p.Name` membuat panic `invalid memory address or nil pointer dereference`. Cek `err` dulu.

```go
func NewProduct(
	name string, price int,
) (*Product, error) {
	if name == "" {
		return nil, errors.New("nama wajib")
	}
	return &Product{
		Name:  name,
		Price: price,
	}, nil
}
```

#### Pointer receiver ★

- `(p *Product)` menerima alamat produk asli, jadi perubahannya tersimpan.
- `(p Product)` menerima salinan; cocok untuk method yang hanya membaca.
- `kopi.Kurangi(3)` ditulis biasa; Go mengirim `&kopi` otomatis.

**Pakai kalau:** method yang mengubah field (stok, status), atau struct yang besar.

**Hati-hati:** dengan value receiver, `p.Stock -= n` hanya mengubah salinan: stok tetap 10.

```go
func (p *Product) Kurangi(n int) {
	p.Stock -= n
}

func (p Product) Tersedia() bool {
	return p.Stock > 0
}
```

#### Embedding

- Menulis nama tipe tanpa nama field menempelkan semua field dan method-nya.
- `p.ID` sama dengan `p.Base.ID`.
- Saat membuat nilai, tulis `Base: Base{...}`.

**Pakai kalau:** field bersama seperti `ID` dan `CreatedAt` di banyak struct (mirip `gorm.Model`).

**Hati-hati:** ini bukan pewarisan. Fungsi yang meminta `Base` tidak menerima `Product`: `cannot use p (variable of struct type Product) as Base value`.

```go
type Base struct {
	ID        int
	CreatedAt time.Time
}

type User struct {
	Base
	Email string
}
```

</div>

**Rekomendasi:** constructor `NewXxx` yang mengembalikan `(*T, error)`, dan pointer receiver untuk semua method tipe yang punya method pengubah. Detail di [Struct & Method](#dasar-go--struct-method).

## Interface

**Kegunaan:** kode yang tidak peduli tipe aslinya: repository asli atau palsu, email atau SMS.

**Input:** `v` = `any` berisi `"kopi"`.

<div class="versions">

#### Interface + cek compile ★

- Interface adalah daftar method.
- Tipe memenuhinya cukup dengan punya method-nya; tanpa kata `implements`.
- `var _ I = (*T)(nil)` membuat compile gagal kalau `*T` kehilangan method.

**Pakai kalau:** service yang memakai repository, notifier, apa pun yang perlu bisa ditukar saat tes.

**Hati-hati:** method dengan pointer receiver hanya membuat `*T` (pointer) memenuhi interface; `T{}` ditolak dengan `method ... has pointer receiver`.

```go
type ProductRepo interface {
	FindByID(id int) (Product, error)
}

type MemRepo struct {
	data map[int]Product
}

func (r *MemRepo) FindByID(
	id int,
) (Product, error) {
	return r.data[id], nil
}

var _ ProductRepo = (*MemRepo)(nil)
```

#### Type assertion aman

- `v.(T)` mengeluarkan nilai bertipe `T` dari `any` atau interface.
- Bentuk `x, ok := v.(T)` tidak pernah panic; `ok` bernilai `false` kalau tipenya salah.

**Pakai kalau:** membaca nilai dari `map[string]any`, `ctx.Value`, atau `c.Get` di Gin.

**Hati-hati:** bentuk satu nilai panic kalau tipenya salah: `interface conversion: interface {} is int, not string`.

```go
s, ok := v.(string)
if !ok {
	return
}
fmt.Println(len(s))
```

#### Type switch

- `switch x := v.(type)` memeriksa tipe `v`.
- Di dalam setiap `case`, `x` sudah bertipe sesuai `case` itu.
- `default` untuk tipe lain.

**Pakai kalau:** menangani beberapa kemungkinan tipe sekaligus.

**Hati-hati:** di `case int, int64:` (lebih dari satu tipe), `x` tetap `any`, jadi `x * 2` ditolak: `mismatched types any and untyped int`.

```go
switch x := v.(type) {
case int:
	fmt.Println("int", x*2)
case string:
	fmt.Println("string", len(x))
default:
	fmt.Printf("lain: %T\n", x)
}
```

</div>

**Rekomendasi:** interface kecil di sisi pemakai, cek compile `var _`, dan selalu `x, ok :=` untuk data dari luar. Detail di [Interface](#dasar-go--interface).

## Error

**Kegunaan:** memberi tahu pemanggil apa yang gagal, menambah keterangan, dan mengenali jenis error.

**Input:** tidak ada.

<div class="versions">

#### Sentinel + errors.Is ★

- `var ErrNotFound = errors.New(...)` adalah error yang diberi nama, di tingkat package.
- `errors.Is(err, ErrNotFound)` mengenalinya walaupun sudah dibungkus.

**Pakai kalau:** jenis kegagalan menentukan reaksi: tidak ada → 404, stok habis → 409.

**Hati-hati:** jangan membandingkan pesan. `errors.New("not found") == errors.New("not found")` bernilai `false`, dan `err.Error() == "..."` rusak begitu pesannya diubah.

```go
var ErrNotFound = errors.New(
	"produk tidak ditemukan",
)

func cek(err error) int {
	if errors.Is(err, ErrNotFound) {
		return 404
	}
	return 500
}
```

#### Bungkus dengan %w ★

- `fmt.Errorf("...: %w", err)` menambah keterangan dan menyimpan error asli di dalamnya.
- Pesannya tersambung: `service get product 7: not found`.
- `errors.Is` dan `errors.As` membuka bungkusnya.

**Pakai kalau:** meneruskan error ke lapis atas (repository → service → handler).

**Hati-hati:** `%v` menghasilkan pesan yang sama persis, tapi error aslinya hilang: `errors.Is` menjadi `false`.

```go
func get(id int) error {
	err := find(id)
	if err != nil {
		return fmt.Errorf(
			"get product %d: %w", id, err,
		)
	}
	return nil
}
```

#### Tipe error + errors.As

- Tipe apa pun dengan method `Error() string` adalah error, dan bisa membawa data.
- `errors.As(err, &ve)` mencari error bertipe itu di dalam bungkus dan mengisi `ve`.
- Go 1.26: `ve, ok := errors.AsType[*ValidationError](err)`.

**Pakai kalau:** error yang membawa data, misalnya nama field yang salah untuk response validasi.

**Hati-hati:** `errors.As` butuh **alamat**. `errors.As(err, ve)` panic dengan `errors: target must be a non-nil pointer`, dan `go vet` menegurnya.

```go
type ValidationError struct {
	Field string
}

func (e *ValidationError) Error() string {
	return e.Field + " tidak valid"
}

func field(err error) string {
	var ve *ValidationError
	if errors.As(err, &ve) {
		return ve.Field
	}
	return ""
}
```

#### recover di tepi program

- `recover()` di dalam fungsi `defer` menghentikan panic.
- Hasil bernama `(err error)` bisa diubah oleh `defer`, jadi panic berubah menjadi error.

**Pakai kalau:** menjaga satu request atau satu job yang panic supaya tidak mematikan seluruh program (seperti `gin.Recovery()`).

**Hati-hati:** `recover()` yang dipanggil di luar fungsi `defer` selalu `nil`, dan panic tetap jalan. Untuk kegagalan biasa, kembalikan `error`, jangan `panic`.

```go
func aman(f func()) (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("panic: %v", r)
		}
	}()
	f()
	return nil
}
```

</div>

**Rekomendasi:** sentinel + `errors.Is` untuk jenis error, `%w` di setiap lapis, tipe error sendiri hanya kalau butuh data. Detail di [Error](#dasar-go--error).

## Goroutine dan channel

**Kegunaan:** menjalankan pekerjaan bersamaan dengan aman: kirim email paralel, worker, batas waktu.

**Input:** `users` = `[]string{"andi", "budi"}`.

<div class="versions">

#### WaitGroup.Go ★

- `wg.Go(f)` (Go 1.25+) menjalankan `f` di goroutine baru dan mencatatnya.
- `wg.Wait()` menunggu semua yang dicatat selesai.
- Sebelum Go 1.25: `wg.Add(1)`, `go func() { defer wg.Done(); ... }()`.

**Pakai kalau:** beberapa pekerjaan bersamaan, lalu tunggu semuanya.

**Hati-hati:** tanpa `Wait`, `main` bisa selesai duluan dan goroutine ikut berhenti. Fungsi di `wg.Go` tidak boleh panic: panic-nya tetap mematikan program.

```go
var wg sync.WaitGroup
for _, u := range users {
	wg.Go(func() {
		kirimEmail(u)
	})
}
wg.Wait()
```

#### Channel: kirim, tutup, range

- `make(chan T)` membuat channel; `ch <- v` kirim, `v := <-ch` terima.
- `close(ch)` menandai "tidak ada data lagi"; hanya pengirim yang menutup.
- `for v := range ch` menerima sampai channel ditutup.

**Pakai kalau:** memindahkan hasil atau pekerjaan antar goroutine.

**Hati-hati:** mengirim ke channel yang sudah ditutup panic: `send on closed channel`. Mengirim ke channel unbuffered tanpa penerima di goroutine lain: `all goroutines are asleep - deadlock!`.

```go
ch := make(chan int)
go func() {
	for i := 1; i <= 3; i++ {
		ch <- i * 10
	}
	close(ch)
}()
for v := range ch {
	fmt.Println(v)
}
```

#### select dengan timeout

- `select` menunggu beberapa channel dan menjalankan yang pertama siap.
- `time.After(d)` adalah channel yang siap setelah `d`.
- Channel hasil diberi buffer 1, supaya goroutine yang terlambat tetap bisa mengirim lalu selesai.

**Pakai kalau:** menunggu hasil dengan batas waktu.

**Hati-hati:** dengan channel tanpa buffer, setiap timeout meninggalkan satu goroutine yang macet selamanya (dicoba: 10 timeout → 10 goroutine tertinggal; dengan buffer 1 → 0).

```go
ch := make(chan string, 1)
go func() { ch <- panggilAPI() }()

select {
case v := <-ch:
	fmt.Println(v)
case <-time.After(200 * time.Millisecond):
	fmt.Println("timeout")
}
```

#### Mutex untuk data bersama ★

- `mu.Lock()` membuat goroutine lain menunggu sampai `mu.Unlock()`.
- `defer mu.Unlock()` memastikan kunci selalu dilepas.
- Mutex disimpan bersama data yang dijaganya, dan method-nya pointer receiver.

**Pakai kalau:** beberapa goroutine membaca dan mengubah data yang sama (penghitung, cache di memori).

**Hati-hati:** value receiver menyalin mutex-nya; `go vet` menegur `passes lock by value`. Tanpa mutex, 1000 goroutine `views++` menghasilkan 999 atau 993; cek dengan `go run -race .`.

```go
type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.n++
}
```

</div>

**Rekomendasi:** `wg.Go` untuk menunggu, channel untuk memindahkan data, mutex untuk data bersama, dan `-race` di setiap tes. Detail di [Goroutine & Channel](#dasar-go--goroutine-channel).

## Context

**Kegunaan:** membawa batas waktu dan sinyal batal dari handler sampai ke database.

**Input:** `ctx` = context dari pemanggil (di Gin: `c.Request.Context()`).

<div class="versions">

#### WithTimeout + defer cancel ★

- `context.WithTimeout(ctx, d)` membuat context yang batal sendiri setelah `d`.
- `defer cancel()` melepas timernya walaupun pekerjaan selesai lebih cepat.
- Kenali timeout dengan `errors.Is(err, context.DeadlineExceeded)`.

**Pakai kalau:** query database, panggilan API luar, apa pun yang tidak boleh menggantung.

**Hati-hati:** membuang `cancel` (`ctx, _ :=`) ditegur `go vet`: `the cancel function returned by context.WithTimeout should be called, not discarded`.

```go
ctx, cancel := context.WithTimeout(
	ctx, 2*time.Second,
)
defer cancel()

p, err := repo.FindByID(ctx, id)
timeout := errors.Is(
	err, context.DeadlineExceeded,
)
if timeout {
	fmt.Println("timeout")
}
fmt.Println(p)
```

#### Berhenti saat ctx.Done

- `ctx.Done()` adalah channel yang ditutup saat context batal atau waktunya habis.
- `ctx.Err()` menjelaskan alasannya: `context.Canceled` atau `context.DeadlineExceeded`.
- `ctx` selalu parameter pertama.

**Pakai kalau:** menulis fungsi sendiri yang menunggu atau berulang lama.

**Hati-hati:** `time.Sleep` tidak peduli context: dengan batas 100 ms, `time.Sleep(300ms)` tetap tidur 300 ms. Tunggu lewat `select`.

```go
func tunggu(
	ctx context.Context, d time.Duration,
) error {
	select {
	case <-time.After(d):
		return nil
	case <-ctx.Done():
		return ctx.Err()
	}
}
```

#### WithValue

- `context.WithValue(ctx, key, v)` menitipkan satu nilai.
- `ctx.Value(key)` mengembalikan `any`; keluarkan dengan `v, ok := ....(T)`.
- Key memakai tipe sendiri supaya tidak bertabrakan dengan package lain.

**Pakai kalau:** request ID untuk log, ID user yang sudah login.

**Hati-hati:** key yang tidak ada menghasilkan `nil`; assertion satu nilai panic: `interface conversion: interface {} is nil, not string`.

```go
type ctxKey string

const reqIDKey ctxKey = "request_id"

func reqID(ctx context.Context) string {
	id, _ := ctx.Value(reqIDKey).(string)
	return id
}
```

</div>

**Rekomendasi:** terima `ctx` sebagai parameter pertama, teruskan apa adanya, dan `WithTimeout` + `defer cancel()` di tepi (middleware). Detail di [Context](#dasar-go--context).

## JSON

**Kegunaan:** body request dan response API, data cache, file konfigurasi.

**Input:** `body` = `io.Reader` berisi `{"name":"Kopi","price":25000}` (di Gin: `c.Request.Body`).

<div class="versions">

#### Marshal struct ★

- Tag `json:"name"` menentukan nama key.
- `omitempty` membuang field bernilai nol; `json:"-"` tidak pernah ditulis.
- Hanya field huruf besar yang ditulis.

**Pakai kalau:** membuat body response, menyimpan ke Redis.

**Hati-hati:** `omitempty` juga membuang angka `0` yang bermakna (stok 0 hilang). Pakai `*int` untuk field opsional yang bisa 0. Slice `nil` menjadi `null`, bukan `[]`.

```go
type Item struct {
	Name  string `json:"name"`
	Note  string `json:"note,omitempty"`
	Token string `json:"-"`
}

b, err := json.Marshal(Item{Name: "Kopi"})
fmt.Println(string(b), err)
// {"name":"Kopi"} <nil>
```

#### Decode body ketat ★

- `json.NewDecoder(r)` membaca langsung dari `io.Reader`.
- `DisallowUnknownFields()` menolak key yang tidak ada di struct.
- `Decode(&v)` butuh alamat.

**Pakai kalau:** membaca body request yang harus persis sesuai kontrak.

**Hati-hati:** tanpa `DisallowUnknownFields`, `"is_admin": true` diam-diam diabaikan. Key dicocokkan tanpa membedakan huruf besar-kecil (`"NAME"` masuk ke `Name`).

```go
type Input struct {
	Name  string `json:"name"`
	Price int    `json:"price"`
}

var in Input
dec := json.NewDecoder(body)
dec.DisallowUnknownFields()
if err := dec.Decode(&in); err != nil {
	fmt.Println("400:", err)
}
```

#### JSON bebas: map[string]any

- Decode ke `map[string]any` kalau bentuknya tidak diketahui.
- Objek menjadi `map[string]any`, array `[]any`, angka `float64`.

**Pakai kalau:** webhook dari layanan lain, field metadata bebas.

**Hati-hati:** semua angka menjadi `float64`, termasuk `25000`; `data["price"].(int)` menghasilkan `ok = false`.

```go
var data map[string]any
err := json.NewDecoder(body).Decode(&data)
if err != nil {
	return
}
price, ok := data["price"].(float64)
fmt.Println(int(price), ok)
```

</div>

**Rekomendasi:** struct dengan tag untuk semua JSON yang bentuknya diketahui, `DisallowUnknownFields` untuk body request, `map[string]any` hanya untuk yang benar-benar bebas. Detail di [JSON](#dasar-go--json).

## Testing

**Kegunaan:** memastikan fungsi tetap benar setelah diubah, dengan satu perintah `go test ./...`.

**Input:** fungsi `Rupiah(n int) string` dan `ParseHarga(s string) (int, error)` di package yang sama.

<div class="versions">

#### Table-driven test ★

- File `xxx_test.go`, fungsi `TestXxx(t *testing.T)`.
- Satu slice struct berisi semua kasus; menambah kasus = menambah satu baris.
- `t.Run(tt.name, ...)` membuat subtest yang namanya muncul di output.

**Pakai kalau:** hampir semua tes fungsi.

**Hati-hati:** hasil yang sama ditampilkan `(cached)` kalau kode tidak berubah; pakai `-count=1` untuk memaksa jalan ulang.

```go
func TestRupiah(t *testing.T) {
	tests := []struct {
		name string
		in   int
		want string
	}{
		{"ribuan", 25000, "Rp25.000"},
		{"negatif", -5000, "-Rp5.000"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := Rupiah(tt.in)
			if got != tt.want {
				t.Errorf("got %q, want %q",
					got, tt.want)
			}
		})
	}
}
```

#### Fatalf untuk error

- `t.Fatalf` menandai gagal dan **berhenti**; `t.Errorf` menandai gagal lalu lanjut.
- Error dicek dengan `errors.Is`, bukan dengan pesan.

**Pakai kalau:** hasil berikutnya tidak bisa dipercaya kalau `err` tidak `nil`.

**Hati-hati:** tanpa `t.Run`, `t.Fatalf` di dalam loop menghentikan **semua** kasus sisanya (dicoba: kasus ketiga tidak pernah jalan). Di dalam `t.Run`, hanya subtest itu yang berhenti.

```go
func TestParseHarga(t *testing.T) {
	got, err := ParseHarga("Rp25.000")
	if err != nil {
		t.Fatalf("error: %v", err)
	}
	if got != 25000 {
		t.Errorf("got %d", got)
	}
}
```

</div>

**Rekomendasi:** table-driven + `t.Run` sebagai bentuk standar, `t.Fatalf` untuk error yang membuat sisa tes tidak berarti, dan `go test -race ./...` sebelum commit. Detail di [Testing Dasar](#dasar-go--testing).
