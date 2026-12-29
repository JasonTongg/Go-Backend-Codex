Fungsi membungkus satu pekerjaan dengan nama, supaya bisa dipanggil berkali-kali: hitung total, cari produk, validasi input. Di Go, fungsi juga yang membawa pola terpenting: **mengembalikan hasil dan error**.

## Fungsi dasar

**Kegunaan:** memecah program menjadi bagian kecil yang punya nama jelas, seperti `totalHarga` atau `kirimEmail`, supaya mudah dibaca dan dites.

```go
func sapa(nama string) {
	fmt.Println("Halo,", nama)
}

func tambah(a, b int) int {
	return a + b
}

func totalHarga(harga int, jumlah int, diskon float64) float64 {
	return float64(harga*jumlah) * (1 - diskon)
}

func main() {
	sapa("Andi")
	hasil := tambah(2, 3)
	fmt.Println(hasil)
	fmt.Println(totalHarga(25000, 2, 0.1))
}
```

Output:

```
Halo, Andi
5
45000
```

Bentuknya: `func nama(parameter tipe) tipeHasil { ... }`.

- Tipe ditulis **sesudah** nama: `harga int`, bukan `int harga`.
- Parameter bertipe sama boleh digabung: `a, b int`.
- Fungsi tanpa hasil (seperti `sapa`) tidak menulis tipe hasil.
- `return` mengembalikan nilai dan langsung keluar dari fungsi.

Nama fungsi yang diawali **huruf besar** (`TotalHarga`) bisa dipakai dari package lain; huruf kecil (`totalHarga`) hanya di package-nya sendiri. Aturan ini dibahas di [Package & Module](#dasar-go--package-module).

## Mengembalikan lebih dari satu nilai

**Kegunaan:** fungsi yang bisa gagal mengembalikan hasilnya **dan** penjelasan kegagalannya sekaligus: `cariProduk` mengembalikan produk dan error, `strconv.Atoi` mengembalikan angka dan error.

```go
func bagi(a, b int) (int, int) {
	return a / b, a % b
}

func cariHarga(nama string) (int, error) {
	harga := map[string]int{"kopi": 25000, "teh": 15000}
	h, ada := harga[nama]
	if !ada {
		return 0, errors.New("produk tidak ditemukan")
	}
	return h, nil
}

func main() {
	hasil, sisa := bagi(7, 2)
	fmt.Println(hasil, sisa)

	hasil, _ = bagi(9, 4)
	fmt.Println(hasil)

	for _, nama := range []string{"kopi", "jus"} {
		h, err := cariHarga(nama)
		if err != nil {
			fmt.Println("gagal:", err)
			continue
		}
		fmt.Println(nama, h)
	}
}
```

Output:

```
3 1
2
kopi 25000
gagal: produk tidak ditemukan
```

- Beberapa tipe hasil ditulis dalam kurung: `(int, error)`.
- Nilai yang tidak dipakai dibuang dengan `_`.
- Jumlah variabel di kiri harus sama dengan jumlah hasil. `hasil := bagi(7, 2)` ditolak:

```
./main.go:10:11: assignment mismatch: 1 variable but bagi returns 2 values
```

### Pola `(nilai, error)`

Ini pola yang akan kamu lihat di hampir setiap fungsi Go yang menyentuh dunia luar (database, file, jaringan, input user):

```go
func cariHarga(nama string) (int, error)   // error selalu hasil terakhir

h, err := cariHarga(nama)
if err != nil {
	// gagal: tangani atau kembalikan err ke pemanggil
	return
}
// berhasil: h boleh dipakai
```

Aturannya:

1. `error` selalu menjadi hasil **terakhir**.
2. Kalau berhasil, `err` bernilai `nil`.
3. Kalau gagal, nilai lain biasanya nilai nol (`0`, `""`, `nil`) dan **tidak boleh dipakai**.
4. Cek `err` **segera** setelah memanggil fungsi.

Cara membuat, membungkus, dan memeriksa error dibahas lengkap di [Error](#dasar-go--error).

### Hasil bernama

```go
func luasKeliling(p, l int) (luas int, keliling int) {
	luas = p * l
	keliling = 2 * (p + l)
	return
}

fmt.Println(luasKeliling(4, 3))
```

Output:

```
12 14
```

Hasil boleh diberi nama. Variabelnya langsung tersedia dengan nilai nol, dan `return` kosong mengembalikan isinya. Berguna untuk dokumentasi di fungsi pendek, tapi di fungsi panjang `return` kosong membuat kode sulit dibaca. Satu kegunaan penting ada di bagian `recover` di [Error](#dasar-go--error).

## Variadic: jumlah argumen bebas

**Kegunaan:** fungsi yang menerima "berapa pun" nilai, seperti `fmt.Println(a, b, c)`, `append(s, x, y)`, atau `jumlah(1, 2, 3)`.

```go
func jumlah(angka ...int) int {
	total := 0
	for _, n := range angka {
		total += n
	}
	return total
}

func main() {
	fmt.Println(jumlah())
	fmt.Println(jumlah(1, 2, 3))

	harga := []int{10, 20, 30}
	fmt.Println(jumlah(harga...))
}
```

Output:

```
0
6
60
```

- `angka ...int` artinya nol atau lebih `int`. Di dalam fungsi, `angka` adalah slice `[]int`.
- Parameter variadic harus yang terakhir.
- Slice yang sudah ada dikirim dengan `...` di belakangnya: `jumlah(harga...)`.

## Fungsi sebagai nilai

**Kegunaan:** mengirim "cara mengerjakan sesuatu" ke fungsi lain. Contohnya `r.GET("/ping", handler)` di Gin: kamu mengirim fungsi handler, dan Gin yang memanggilnya saat request datang.

```go
func terapkan(daftar []string, ubah func(string) string) []string {
	hasil := []string{}
	for _, s := range daftar {
		hasil = append(hasil, ubah(s))
	}
	return hasil
}

func teriak(s string) string {
	return strings.ToUpper(s) + "!"
}

func main() {
	var op func(int, int) int
	op = func(a, b int) int { return a * b }
	fmt.Println(op(3, 4))

	menu := []string{"kopi", "teh"}
	fmt.Println(terapkan(menu, teriak))
	fmt.Println(terapkan(menu, func(s string) string {
		return "es " + s
	}))

	func() {
		fmt.Println("langsung dipanggil")
	}()
}
```

Output:

```
12
[KOPI! TEH!]
[es kopi es teh]
langsung dipanggil
```

- Fungsi punya tipe, misalnya `func(string) string` ("terima string, kembalikan string").
- Fungsi bisa disimpan di variabel, dikirim sebagai argumen, dan dikembalikan dari fungsi lain.
- Fungsi tanpa nama (**anonymous function**) ditulis langsung di tempat: `func(s string) string { ... }`.
- `func() { ... }()` membuat fungsi lalu langsung memanggilnya. Bentuk ini sering muncul bersama `go` dan `defer`.

Dipakai di Gin untuk setiap handler: `r.GET("/products", func(c *gin.Context) { ... })`. Lihat [Gin Routing](#gin--routing).

## Closure: fungsi yang mengingat variabel

**Kegunaan:** membuat fungsi yang membawa data sendiri: penghitung, fungsi dengan konfigurasi yang sudah "dikunci", dan **middleware** Gin yang menerima pengaturan lalu mengembalikan handler.

```go
func penghitung() func() int {
	n := 0
	return func() int {
		n++
		return n
	}
}

func pengali(x int) func(int) int {
	return func(y int) int { return x * y }
}

func main() {
	a := penghitung()
	fmt.Println(a(), a(), a())

	b := penghitung()
	fmt.Println(b())

	kaliDua := pengali(2)
	kaliTiga := pengali(3)
	fmt.Println(kaliDua(10), kaliTiga(10))
}
```

Output:

```
1 2 3
1
20 30
```

- Fungsi di dalam `penghitung` memakai `n` milik fungsi luarnya. Walaupun `penghitung` sudah selesai, `n` tetap hidup selama fungsi dalamnya masih dipakai.
- Setiap panggilan `penghitung()` membuat `n` baru. Karena itu `b()` mulai lagi dari 1.
- `pengali(2)` "mengunci" `x = 2` di dalam fungsi yang dikembalikan.

Bentuk `pengali` persis bentuk middleware Gin yang menerima pengaturan: `func Timeout(d time.Duration) gin.HandlerFunc { return func(c *gin.Context) { ... } }`. Lihat [Gin Middleware](#gin--middleware).

## `defer`: jalankan nanti, saat fungsi selesai

**Kegunaan:** pekerjaan "beres-beres" yang wajib jalan apa pun yang terjadi: menutup file, menutup koneksi, membuka kunci (`Unlock`), membatalkan context (`cancel()`), mencatat lama proses.

```go
func proses() {
	fmt.Println("1. buka koneksi")
	defer fmt.Println("tutup koneksi")

	fmt.Println("2. buka file")
	defer fmt.Println("tutup file")

	fmt.Println("3. kerjakan sesuatu")
}

func main() {
	proses()
	fmt.Println("kembali ke main")
}
```

Output:

```
1. buka koneksi
2. buka file
3. kerjakan sesuatu
tutup file
tutup koneksi
kembali ke main
```

- `defer` menunda pemanggilan sampai fungsi yang membungkusnya selesai (lewat `return`, sampai akhir, atau karena panic).
- Beberapa `defer` dijalankan **terbalik**: yang terakhir didaftarkan, pertama dijalankan. Seperti tumpukan piring.
- Karena itu kebiasaannya: buka sesuatu, lalu **langsung** tulis `defer` penutupnya di baris berikutnya.

```anim
{
  "title": "Urutan defer: didaftarkan dari atas, dijalankan dari bawah",
  "layout": "flow",
  "nodes": [
    {"id": "body", "label": "isi `proses()`", "sub": "berjalan dari atas"},
    {"id": "stack", "label": "tumpukan defer", "sub": "terakhir masuk, pertama keluar"},
    {"id": "out", "label": "output", "sub": "saat `proses()` selesai"}
  ],
  "edges": [
    {"from": "body", "to": "stack", "label": "`defer`"},
    {"from": "stack", "to": "out", "label": "dijalankan"}
  ],
  "steps": [
    {"nodes": ["body"], "text": "Mencetak 1. buka koneksi."},
    {"nodes": ["stack"], "edges": ["body>stack"], "token": {"edge": "body>stack", "label": "koneksi"}, "text": "`defer fmt.Println(\"tutup koneksi\")` belum dijalankan; ia ditaruh di tumpukan."},
    {"nodes": ["body"], "text": "Mencetak 2. buka file."},
    {"nodes": ["stack"], "edges": ["body>stack"], "token": {"edge": "body>stack", "label": "file"}, "text": "`defer fmt.Println(\"tutup file\")` ditaruh di atas tumpukan."},
    {"nodes": ["body"], "text": "Mencetak 3. kerjakan sesuatu, lalu fungsi sampai di akhir."},
    {"nodes": ["out"], "edges": ["stack>out"], "token": {"edge": "stack>out", "label": "file"}, "text": "Yang paling atas keluar duluan: tutup file."},
    {"nodes": ["out"], "edges": ["stack>out"], "token": {"edge": "stack>out", "label": "koneksi"}, "text": "Lalu tutup koneksi. Sesudah itu baru `proses()` benar-benar kembali ke `main`."}
  ]
}
```

### Argumen `defer` dihitung saat itu juga

```go
func cariProduk() string {
	mulai := time.Now()
	defer func() {
		fmt.Println("selesai, lama > 10ms:", time.Since(mulai) > 10*time.Millisecond)
	}()
	time.Sleep(20 * time.Millisecond)
	return "kopi"
}

func main() {
	x := 1
	defer fmt.Println("defer melihat x =", x)
	x = 2
	fmt.Println("x sekarang", x)

	for i := 1; i <= 3; i++ {
		defer fmt.Println("defer loop", i)
	}

	fmt.Println(cariProduk())
}
```

Output:

```
x sekarang 2
selesai, lama > 10ms: true
kopi
defer loop 3
defer loop 2
defer loop 1
defer melihat x = 1
```

- `defer fmt.Println("...", x)` menyimpan nilai `x` **saat baris `defer` dijalankan** (yaitu 1), bukan saat fungsi selesai.
- Untuk memakai nilai terbaru, bungkus dengan fungsi anonim: `defer func() { ... }()`. Di `cariProduk`, `time.Since(mulai)` baru dihitung saat fungsi selesai, jadi lamanya benar.
- `defer` di dalam loop baru jalan saat **fungsi** selesai, bukan di akhir setiap putaran. Hati-hati memakai `defer file.Close()` di loop yang membuka ribuan file.

Pola yang akan sering kamu temui:

```go
f, err := os.Open("config.yaml")
if err != nil {
	return err
}
defer f.Close()

mu.Lock()
defer mu.Unlock()

ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
defer cancel()
```

`Lock`/`Unlock` dibahas di [Goroutine & Channel](#dasar-go--goroutine-channel), `cancel()` di [Context](#dasar-go--context), dan `defer` bersama `recover` di [Error](#dasar-go--error).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| fungsi biasa | `func tambah(a, b int) int { return a + b }` |
| hasil + error | `func cari(id int) (Product, error)` |
| buang hasil | `_, err := cari(1)` |
| argumen bebas | `func jumlah(n ...int)` lalu `jumlah(s...)` |
| fungsi di variabel | `op := func(a, b int) int { return a * b }` |
| fungsi yang mengembalikan fungsi | `func pengali(x int) func(int) int` |
| beres-beres di akhir | `defer f.Close()` |

Halaman berikutnya: menyimpan banyak data sekaligus dengan [Array, Slice & Map](#dasar-go--slice-map).
