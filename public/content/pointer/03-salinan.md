Kenapa pointer dibutuhkan? Jawabannya ada di satu sifat Go: **setiap kali kamu mengirim atau menyimpan sebuah nilai, yang berpindah adalah salinannya (fotokopi), bukan aslinya.**

## Fungsi menerima salinan

```go
type Product struct {
	Name  string
	Price int
}

func naikkanHargaCopy(p Product) {   // terima salinan
	p.Price = 30000
}

func naikkanHarga(p *Product) {      // terima alamat
	p.Price = 30000
}

kopi := Product{Name: "Kopi", Price: 25000}

naikkanHargaCopy(kopi)
fmt.Println(kopi.Price)

naikkanHarga(&kopi)
fmt.Println(kopi.Price)
```

Output:

```
25000
30000
```

- **Tanpa pointer:** fungsi mengubah fotokopinya. Harga `kopi` yang asli tetap 25000.
- **Dengan pointer:** fungsi menerima alamatnya, jadi yang diubah adalah `kopi` yang asli.

```anim
{
  "title": "Salinan vs alamat: hanya naikkanHarga yang mengubah kopi asli",
  "layout": "flow",
  "nodes": [
    {"id": "cp", "label": "`naikkanHargaCopy`", "sub": "terima salinan"},
    {"id": "kopi", "label": "`kopi`", "sub": "Price 25000"},
    {"id": "pt", "label": "`naikkanHarga`", "sub": "terima alamat"}
  ],
  "edges": [
    {"from": "kopi", "to": "cp", "label": "salinan"},
    {"from": "kopi", "to": "pt", "label": "`&kopi`"}
  ],
  "steps": [
    {"nodes": ["kopi"], "text": "`kopi` dibuat dengan `Price: 25000`."},
    {"nodes": ["cp"], "edges": ["kopi>cp"], "token": {"edge": "kopi>cp", "label": "fotokopi"}, "text": "`naikkanHargaCopy(kopi)`: yang berpindah adalah salinannya (fotokopi), bukan aslinya."},
    {"nodes": ["cp"], "text": "Fungsi mengubah fotokopinya: `p.Price = 30000`."},
    {"nodes": ["kopi"], "text": "Harga `kopi` yang asli tetap 25000, jadi output pertama `25000`."},
    {"nodes": ["pt"], "edges": ["kopi>pt"], "token": {"edge": "kopi>pt", "label": "alamat"}, "text": "`naikkanHarga(&kopi)`: fungsi menerima alamatnya."},
    {"nodes": ["pt", "kopi"], "text": "Yang diubah adalah `kopi` yang asli, jadi output kedua `30000`."}
  ]
}
```

## Method juga menerima salinan

Aturan yang sama berlaku untuk method. Receiver tanpa `*` menerima salinan struct-nya.

```go
type Counter struct {
	n int
}

func (c Counter) TambahCopy() { c.n++ }  // receiver salinan
func (c *Counter) Tambah()    { c.n++ }  // receiver pointer

var c Counter
c.TambahCopy()
c.TambahCopy()
fmt.Println(c.n)

c.Tambah()
c.Tambah()
fmt.Println(c.n)
```

Output:

```
0
2
```

`TambahCopy` menambah salinan, jadi `c.n` yang asli tetap 0. `Tambah` memakai receiver pointer, jadi `c.n` yang asli bertambah.

Saat memanggil `c.Tambah()`, kamu tidak perlu menulis `(&c).Tambah()`. Go mengambil alamatnya secara otomatis.

## Menyimpan di struct lain juga menyalin

Sifat "menyalin" juga terjadi saat sebuah nilai disimpan di field struct lain. Ini penting untuk objek yang harus **dipakai bersama**.

Contoh: dua kasir mengambil barang dari gudang yang sama.

```go
type Gudang struct {
	stok int
}

func (g *Gudang) Ambil(n int) { g.stok -= n }

type Kasir struct {
	gudang *Gudang       // menyimpan alamat gudang
}

type KasirSalinan struct {
	gudang Gudang        // menyimpan salinan gudang
}

g := &Gudang{stok: 10}
a := Kasir{gudang: g}
b := Kasir{gudang: g}
a.gudang.Ambil(3)
b.gudang.Ambil(2)
fmt.Println("pakai pointer:", g.stok, a.gudang.stok, b.gudang.stok)

g2 := Gudang{stok: 10}
c := KasirSalinan{gudang: g2}
d := KasirSalinan{gudang: g2}
c.gudang.Ambil(3)
d.gudang.Ambil(2)
fmt.Println("pakai salinan:", g2.stok, c.gudang.stok, d.gudang.stok)
```

Output:

```
pakai pointer: 5 5 5
pakai salinan: 10 7 8
```

- **Pakai pointer:** kedua kasir memegang alamat gudang yang sama. Stok berkurang 3 lalu 2, jadi semuanya melihat angka 5.
- **Pakai salinan:** setiap kasir punya gudang fotokopinya sendiri. Gudang asli tetap 10, kasir c melihat 7, dan kasir d melihat 8. Stoknya jadi tidak sinkron.

Inilah alasan objek yang menyimpan data atau koneksi bersama hampir selalu disimpan dan dikirim sebagai pointer.

## Ringkasnya

| Yang terjadi | Tanpa pointer | Dengan pointer |
| --- | --- | --- |
| kirim ke fungsi | fungsi mengubah salinan | fungsi mengubah aslinya |
| method | method mengubah salinan | method mengubah aslinya |
| simpan di struct lain | setiap pemilik punya salinan sendiri | semua pemilik berbagi satu objek |

Kapan sebaiknya memakai pointer dan kapan cukup nilai biasa dijelaskan di halaman berikutnya.
