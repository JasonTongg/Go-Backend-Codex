Satu produk punya beberapa data: ID, nama, harga, stok. Daripada menyimpannya di empat variabel terpisah, Go mengelompokkannya menjadi satu **struct**. Struct juga bisa punya fungsi sendiri, disebut **method**.

## Membuat struct

**Kegunaan:** setiap "benda" di aplikasi menjadi struct: `Product`, `User`, `Order`, request body, response JSON, konfigurasi, dan model tabel database.

```go
type Product struct {
	ID    int
	Name  string
	Price int
	Stock int
}

func main() {
	kopi := Product{ID: 1, Name: "Kopi", Price: 25000, Stock: 10}
	fmt.Println(kopi)
	fmt.Printf("%+v\n", kopi)

	fmt.Println(kopi.Name, kopi.Price)
	kopi.Stock -= 3
	fmt.Println(kopi.Stock)

	var kosong Product
	fmt.Printf("%+v\n", kosong)

	teh := Product{Name: "Teh"}
	fmt.Printf("%+v\n", teh)

	a := Product{ID: 1, Name: "Kopi"}
	b := Product{ID: 1, Name: "Kopi"}
	fmt.Println(a == b)
}
```

Output:

```
{1 Kopi 25000 10}
{ID:1 Name:Kopi Price:25000 Stock:10}
Kopi 25000
7
{ID:0 Name: Price:0 Stock:0}
{ID:0 Name:Teh Price:0 Stock:0}
true
```

- `type Product struct { ... }` membuat tipe baru. Setiap baris di dalamnya adalah **field**: nama lalu tipe.
- `Product{ID: 1, Name: "Kopi"}` membuat nilainya. Field yang tidak ditulis berisi nilai nol.
- Field dibaca dan diubah dengan titik: `kopi.Name`, `kopi.Stock -= 3`.
- `%+v` mencetak nama field, sangat membantu saat mencari bug.
- Dua struct bisa dibandingkan dengan `==` kalau semua field-nya bisa dibandingkan (struct yang berisi slice atau map tidak bisa).

Selalu tulis nama field (`Name: "Kopi"`). Bentuk tanpa nama (`Product{1, "Kopi", 25000, 10}`) rusak diam-diam kalau urutan field berubah.

## Slice berisi struct

**Kegunaan:** daftar produk, hasil query, isi keranjang: hampir selalu berbentuk `[]Product`.

```go
products := []Product{
	{Name: "Kopi", Price: 25000},
	{Name: "Teh", Price: 15000},
}
products = append(products, Product{Name: "Susu", Price: 18000})

total := 0
for _, p := range products {
	total += p.Price
}
fmt.Println(len(products), total)

for _, p := range products {
	p.Price = 0
}
fmt.Println(products[0].Price)

for i := range products {
	products[i].Price += 1000
}
fmt.Println(products[0].Price)
```

Output:

```
3 58000
25000
26000
```

- Di dalam `[]Product{...}`, nama tipe boleh tidak ditulis ulang: cukup `{Name: "Kopi", ...}`.
- `for _, p := range products` memberi **salinan** setiap produk. Mengubah `p.Price` tidak mengubah isi slice.
- Untuk mengubah isinya, pakai index: `products[i].Price += 1000`.

Kenapa `range` memberi salinan dijelaskan di [Go Selalu Menyalin](#pointer--salinan).

## Fungsi pembuat (constructor)

**Kegunaan:** memastikan struct selalu dibuat dalam keadaan benar, misalnya nama tidak kosong dan harga lebih dari 0, sebelum dipakai di bagian lain program.

Go tidak punya constructor khusus. Kebiasaannya adalah fungsi biasa bernama `NewXxx`:

```go
func NewProduct(name string, price int) (*Product, error) {
	if name == "" {
		return nil, errors.New("nama wajib diisi")
	}
	if price <= 0 {
		return nil, errors.New("harga harus lebih dari 0")
	}
	return &Product{Name: name, Price: price}, nil
}

func main() {
	p, err := NewProduct("Kopi", 25000)
	fmt.Println(p.Name, err)

	_, err = NewProduct("Teh", 0)
	fmt.Println(err)
}
```

Output:

```
Kopi <nil>
harga harus lebih dari 0
```

`&Product{...}` membuat struct dan mengembalikan alamatnya (pointer). Kapan mengembalikan pointer dan kapan nilai biasa dibahas di [Kapan Pakai Pointer](#pointer--kapan-pakai). Pola `NewXxx` ini dipakai di setiap layer project Gin, misalnya `NewProductService(repo)`.

## Struct di dalam struct (embedding)

**Kegunaan:** field yang dipakai banyak struct, misalnya `ID` dan `CreatedAt`, ditulis sekali lalu ditempel ke `Product`, `User`, dan `Order`. GORM memakai cara ini untuk `gorm.Model`.

```go
type Base struct {
	ID        int
	CreatedAt time.Time
}

type Product struct {
	Base
	Name  string
	Price int
}

type User struct {
	Base
	Email string
}

func main() {
	p := Product{
		Base:  Base{ID: 7},
		Name:  "Kopi",
		Price: 25000,
	}
	fmt.Println(p.ID, p.Base.ID, p.Name)

	u := User{Base: Base{ID: 1}, Email: "andi@mail.com"}
	fmt.Println(u.ID, u.Email, u.CreatedAt.IsZero())
}
```

Output:

```
7 7 Kopi
1 andi@mail.com true
```

- Menulis nama tipe saja (`Base`) tanpa nama field disebut **embedding**.
- Field milik `Base` bisa diakses langsung: `p.ID` sama dengan `p.Base.ID`.
- Saat membuat nilainya, field yang ditempel ditulis dengan nama tipenya: `Base: Base{ID: 7}`.
- `CreatedAt` yang belum diisi bernilai waktu nol; `IsZero()` mengeceknya.

Method milik `Base` juga ikut "naik" ke `Product`. Embedding bukan pewarisan seperti di Java: `Product` tetap bukan `Base`, ia hanya **berisi** `Base`.

## Method

**Kegunaan:** fungsi yang menempel pada tipe, supaya logika yang berhubungan dengan produk tinggal bersama datanya: `p.Total(3)`, `p.Tersedia()`, `order.Bayar()`.

```go
type Product struct {
	Name  string
	Price int
	Stock int
}

func (p Product) Total(jumlah int) int {
	return p.Price * jumlah
}

func (p Product) Tersedia() bool {
	return p.Stock > 0
}

func main() {
	kopi := Product{Name: "Kopi", Price: 25000, Stock: 2}
	fmt.Println(kopi.Total(3))
	fmt.Println(kopi.Tersedia())
}
```

Output:

```
75000
true
```

`(p Product)` sebelum nama fungsi disebut **receiver**. Di dalam method, `p` adalah produk yang dipanggil, seperti `this` atau `self` di bahasa lain.

### Value receiver vs pointer receiver

**Kegunaan:** method yang **mengubah** data (kurangi stok, ganti status pesanan) wajib memakai pointer receiver, kalau tidak perubahannya hilang.

```go
type Product struct {
	Name  string
	Stock int
}

func (p Product) KurangiSalah(n int) {
	p.Stock -= n
}

func (p *Product) Kurangi(n int) {
	p.Stock -= n
}

func main() {
	kopi := Product{Name: "Kopi", Stock: 10}

	kopi.KurangiSalah(3)
	fmt.Println(kopi.Stock)

	kopi.Kurangi(3)
	fmt.Println(kopi.Stock)
}
```

Output:

```
10
7
```

| Receiver | Method menerima | Perubahan |
| --- | --- | --- |
| `(p Product)` | **salinan** produk | hilang setelah method selesai |
| `(p *Product)` | alamat produk asli | tersimpan di produk asli |

- `kopi.Kurangi(3)` tetap ditulis biasa. Go otomatis mengirim `&kopi` karena method-nya meminta pointer.
- Kebiasaan: kalau satu method sebuah tipe memakai pointer receiver, buat semua method tipe itu pointer receiver juga, supaya konsisten.

Penjelasan lengkap dengan gambar loker ada di [Go Selalu Menyalin](#pointer--salinan) dan [Kapan Pakai Pointer](#pointer--kapan-pakai). Pilihan receiver juga menentukan apakah sebuah tipe memenuhi interface; itu dibahas di [Interface](#dasar-go--interface).

## Struct tag: label untuk library lain

**Kegunaan:** memberi tahu library cara memperlakukan setiap field: nama key di JSON (`json:"name"`), aturan validasi di Gin (`binding:"required"`), nama kolom di GORM (`gorm:"column:name"`), nama key di file config Viper (`mapstructure:"port"`).

Tag ditulis dengan backtick di belakang tipe field:

```go
type ProductTanpaTag struct {
	ID    int
	Name  string
	Price int
}

type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func main() {
	a, _ := json.Marshal(ProductTanpaTag{ID: 1, Name: "Kopi", Price: 25000})
	fmt.Println(string(a))

	b, _ := json.Marshal(Product{ID: 1, Name: "Kopi", Price: 25000})
	fmt.Println(string(b))
}
```

Output:

```
{"ID":1,"Name":"Kopi","Price":25000}
{"id":1,"name":"Kopi","price":25000}
```

- Tanpa tag, JSON memakai nama field Go apa adanya (`Name`).
- Dengan `json:"name"`, key-nya menjadi `name`, gaya yang biasa dipakai API.
- Satu field boleh punya beberapa tag, dipisah spasi: `` `json:"name" binding:"required"` ``.
- Tag hanya teks. Go sendiri tidak memakainya; library seperti `encoding/json`, Gin, dan GORM yang membacanya.

Detail tag JSON (`omitempty`, `-`) ada di [JSON](#dasar-go--json). Tag validasi Gin ada di [Gin Validation](#gin-validation--pengantar), dan tag GORM di [GORM Model & Tag](#gorm--model-tag).

## Struct tanpa nama

**Kegunaan:** struct sekali pakai yang tidak perlu nama tipe, terutama untuk daftar kasus di tes ([Testing Dasar](#dasar-go--testing)) dan untuk body JSON kecil.

```go
titik := struct {
	X, Y int
}{X: 3, Y: 4}
fmt.Println(titik.X, titik.Y)

kasus := []struct {
	input string
	mau   int
}{
	{"1", 1},
	{"20", 20},
}
fmt.Println(len(kasus), kasus[1].input)
```

Output:

```
3 4
2 20
```

## Ringkasan

| Mau | Tulis |
| --- | --- |
| tipe baru | `type Product struct { Name string; Price int }` |
| buat nilai | `p := Product{Name: "Kopi", Price: 25000}` |
| buat + validasi | `func NewProduct(...) (*Product, error)` |
| tempel field bersama | `type Product struct { Base; Name string }` |
| method yang hanya membaca | `func (p Product) Total() int` |
| method yang mengubah | `func (p *Product) Kurangi(n int)` |
| nama key JSON | `` Name string `json:"name"` `` |

Halaman berikutnya: membuat kode yang tidak peduli tipe aslinya dengan [Interface](#dasar-go--interface).
