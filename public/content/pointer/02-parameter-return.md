Halaman ini menjawab kebingungan yang sering muncul setelah paham `&` dan `*`: *"Kalau kirim alamat pakai `&`, dan buka isinya pakai `*`, kenapa di parameter dan return malah ditulis `*Product`?"*

Supaya tidak tercampur, halaman ini memakai kata **alamat** saja.

## Pegang satu aturan ini dulu

**`*Product` yang ditulis di tempat tipe artinya "alamat dari sebuah Product".** Artinya bukan "buka loker".

`*` punya dua arti, tergantung di mana ditulis:

| Di mana `*` ditulis | Artinya |
| --- | --- |
| di **tipe** (parameter, return, `var`) | "isinya alamat" |
| di depan **variabel** di dalam kode (`*p`) | "buka alamat itu, ambil isinya" |

Contoh kedua arti itu dalam kode:

```go
kopi := Product{Name: "Kopi", Price: 25000}

var p *Product = &kopi    // * di tipe var: p berisi alamat Product
isi := *p                 // * di depan variabel: buka alamat, ambil isinya
fmt.Println(isi.Name)     // Kopi
```

Jadi:

- `p *Product` artinya: `p` berisi **alamat** sebuah Product.
- `func cari(...) *Product` artinya: fungsi ini mengembalikan **alamat** sebuah Product.
- `&kopi` artinya: **ambil alamat** dari `kopi`.

## Contoh 1: mengirim alamat MASUK ke fungsi

```go
func naikkanHarga(p *Product) {
	p.Price = 30000
}

kopi := Product{Name: "Kopi", Price: 25000}
naikkanHarga(&kopi)
```

Urutan kejadiannya:

1. `kopi` dibuat, harganya 25000.
2. `&kopi` mengambil alamat `kopi`.
3. Alamat itu dikirim ke fungsi dan disimpan di `p`. Karena itu tipe `p` ditulis `*Product`, yaitu "alamat Product".
4. `p.Price = 30000` berarti: pergi ke alamat itu, lalu ubah harganya.
5. Karena alamat itu milik `kopi`, harga `kopi` yang asli berubah jadi 30000.

Pengirim dan penerima menulis hal yang berbeda karena perannya berbeda:

```
pengirim                           penerima
────────                           ────────
naikkanHarga(&kopi)    ───────►    func naikkanHarga(p *Product)
             ▲                                         ▲
     ambil alamat kopi                   "p berisi alamat Product"
       (ini nilai)                           (ini tipe)
```

Go tidak punya tipe `&Product`. Penulisan tipe untuk "alamat dari Product" selalu `*Product`. `&` hanya dipakai untuk **mengambil** alamat dari sebuah variabel.

## Contoh 2: mengirim alamat KELUAR dari fungsi

```go
func cari(id int) *Product {
	p := Product{Name: "Kopi", Price: 25000}
	return &p
}

hasil := cari(42)
```

Urutan kejadiannya:

1. Di dalam `cari`, dibuat `p`, harganya 25000.
2. `&p` mengambil alamat `p`.
3. Alamat itu dikembalikan. Karena itu tipe return ditulis `*Product`, yaitu "alamat Product".
4. Di luar, `hasil` menerima alamat itu.
5. `hasil.Name` berarti: pergi ke alamat itu, lalu lihat namanya.

Di Go, mengembalikan alamat variabel lokal seperti `&p` itu aman. Go otomatis menjaga datanya tetap ada selama masih ada yang memegang alamatnya.

## Buktinya: alamatnya sama persis

Program di bawah mencetak alamat di setiap langkah dengan `%p`:

```go
func naikkanHarga(p *Product) {
	fmt.Printf("p di dalam fungsi    = %p\n", p)
	p.Price = 30000
}

func cari(id int) *Product {
	p := Product{Name: "Kopi", Price: 25000}
	fmt.Printf("alamat p di dalam cari = %p\n", &p)
	return &p
}

kopi := Product{Name: "Kopi", Price: 25000}
fmt.Printf("alamat kopi          = %p\n", &kopi)
naikkanHarga(&kopi)
fmt.Println("harga kopi sekarang  =", kopi.Price)

hasil := cari(42)
fmt.Printf("hasil                  = %p\n", hasil)
fmt.Println(hasil.Name, hasil.Price)
```

Output:

```
alamat kopi          = 0x24d62831e030
p di dalam fungsi    = 0x24d62831e030
harga kopi sekarang  = 30000
alamat p di dalam cari = 0x24d62831e048
hasil                  = 0x24d62831e048
Kopi 25000
```

- **Contoh 1:** `p` di dalam fungsi berisi alamat yang **sama persis** dengan `kopi`. Karena itu mengubah `p.Price` berarti mengubah `kopi`.
- **Contoh 2:** `hasil` berisi alamat yang **sama persis** dengan `p` di dalam `cari`. Jadi data yang dibuat di dalam fungsi bisa dipakai di luar lewat alamatnya.

## Lalu kapan isinya "dibuka"?

Saat kamu memakai hasilnya. Untuk struct, Go membuka alamatnya secara otomatis:

```go
hasil := cari(42)            // hasil bertipe *Product (alamat)
fmt.Println(hasil.Name)      // Go otomatis membuka alamatnya → Kopi
fmt.Println((*hasil).Name)   // sama saja, ditulis manual → Kopi
```

## Ringkasnya

| | Masuk (parameter) | Keluar (return) |
| --- | --- | --- |
| Siapa yang menulis `&` | pemanggil: `naikkanHarga(&kopi)` | fungsi: `return &p` |
| Siapa yang menulis `*Product` | fungsi, di parameter: `p *Product` | fungsi, di tipe return: `) *Product` |
| Yang berpindah | alamat `kopi` | alamat `p` |

Di kedua contoh, `*Product` hanya **label tipe** yang berarti "di sini isinya alamat". Yang benar-benar mengambil alamat selalu `&`.
