Kenapa sebuah fungsi mengembalikan `*Product` untuk satu data, tapi `[]Product` (tanpa `*`) untuk daftar? Karena **slice dan map sudah bekerja seperti pointer dari sananya**.

## Slice itu kertas kecil berisi alamat

Slice tidak menyimpan datanya sendiri. Slice hanya **kertas kecil** yang mencatat tiga hal: alamat data, panjang, dan kapasitas. Datanya disimpan di tempat lain.

```
slice (kertas kecil, 24 byte)
┌──────────────────────────┐
│ alamat data ─────────────┼──► [ {1 Minuman} {2 Makanan} ... ]  ← data asli
│ panjang: 2               │
│ kapasitas: 2             │
└──────────────────────────┘
```

Buktinya:

```go
type Category struct {
	ID   int64
	Name string
}

kecil := []Category{{1, "Minuman"}}
besar := make([]Category, 10000)
fmt.Println(unsafe.Sizeof(kecil), unsafe.Sizeof(besar))  // 24 24
```

Slice berisi 1 data dan slice berisi 10.000 data **sama-sama 24 byte**. Saat slice dikirim atau dikembalikan, yang disalin hanya kertas kecil itu, bukan datanya.

## Mengubah isi slice di fungsi: tidak perlu `&`

Kertas salinan tetap membawa alamat data yang sama, jadi fungsi bisa langsung mengubah isinya:

```go
func ubahNama(cs []Category) {
	cs[0].Name = "DIUBAH"
}

ubahNama(kecil)
fmt.Println(kecil[0].Name)  // DIUBAH
```

## Slice sudah bisa `nil`

Slice yang belum diisi bernilai `nil` dengan panjang 0. Untuk daftar, "tidak ada data" cukup ditandai dengan slice kosong:

```go
var kosong []Category
fmt.Println(kosong == nil, len(kosong))  // true 0
```

Dua alasan memakai pointer untuk struct, yaitu bisa `nil` dan tidak menyalin seluruh data, **sudah dipenuhi oleh slice**. Karena itu `*[]Category` hampir tidak pernah dipakai.

## Jebakan: `append` di dalam fungsi

Mengubah **isi** slice terlihat oleh pemanggil. Tapi `append` bisa membuat kertas baru dengan panjang baru, dan kertas baru itu hanya ada di dalam fungsi:

```go
func tambahSalah(cs []Category, c Category) {
	cs = append(cs, c)          // hanya mengubah kertas salinan
}

func tambah(cs []Category, c Category) []Category {
	return append(cs, c)        // kembalikan kertas yang baru
}

func tambahPointer(cs *[]Category, c Category) {
	*cs = append(*cs, c)        // ganti kertas milik pemanggil
}

list := []Category{{1, "Minuman"}}
tambahSalah(list, Category{2, "Makanan"})
fmt.Println(len(list))
list = tambah(list, Category{2, "Makanan"})
fmt.Println(len(list))
tambahPointer(&list, Category{3, "Snack"})
fmt.Println(len(list))
```

Output:

```
1
2
3
```

- `tambahSalah`: panjang `list` tetap 1. Kertas baru hasil `append` hilang begitu fungsi selesai.
- `tambah`: kertas baru dikembalikan, lalu disimpan lagi ke `list`. Cara ini yang paling umum, dan sama seperti cara kerja `append` itu sendiri.
- `tambahPointer`: fungsi menerima alamat kertasnya, jadi bisa mengganti kertas milik pemanggil. Ini salah satu dari sedikit kasus `*[]T` dipakai.

```anim
{
  "title": "append di dalam fungsi: kertas baru hilang kecuali dikembalikan",
  "layout": "flow",
  "nodes": [
    {"id": "salah", "label": "`tambahSalah`"},
    {"id": "list", "label": "`list`", "sub": "panjang 1"},
    {"id": "tambah", "label": "`tambah`"}
  ],
  "edges": [
    {"from": "list", "to": "salah", "label": "salinan kertas"},
    {"from": "list", "to": "tambah", "label": "salinan kertas"},
    {"from": "tambah", "to": "list", "label": "kertas baru"}
  ],
  "steps": [
    {"nodes": ["list"], "text": "`list` berisi 1 data, jadi panjangnya 1."},
    {"nodes": ["salah"], "edges": ["list>salah"], "token": {"edge": "list>salah", "label": "kertas"}, "text": "`tambahSalah(list, ...)`: fungsi menerima salinan kertasnya."},
    {"nodes": ["salah"], "text": "`append` membuat kertas baru dengan panjang baru, tapi kertas itu hanya ada di dalam fungsi."},
    {"nodes": ["list"], "text": "Fungsi selesai dan kertas baru hilang: `len(list)` tetap 1."},
    {"nodes": ["tambah"], "edges": ["list>tambah"], "token": {"edge": "list>tambah", "label": "kertas"}, "text": "`tambah(list, ...)` juga menerima salinan kertas, lalu memanggil `append`."},
    {"nodes": ["list"], "edges": ["tambah>list"], "token": {"edge": "tambah>list", "label": "kertas baru"}, "text": "Kertas baru dikembalikan, lalu disimpan lagi ke `list`: `len(list)` menjadi 2."}
  ]
}
```

## Map juga begitu

Map juga berisi alamat ke datanya, jadi perubahan di dalam fungsi terlihat dari luar tanpa `&`:

```go
func ubahMap(m map[string]int) {
	m["kopi"] = 99
}

stok := map[string]int{"kopi": 10}
ubahMap(stok)
fmt.Println(stok["kopi"])  // 99
```

## Ringkasnya

| Tipe | Pakai `*`? | Alasan |
| --- | --- | --- |
| struct (`Product`) | sering | supaya bisa `nil`, berbagi satu objek, atau diubah fungsi lain |
| slice (`[]Category`) | jarang | sudah berisi alamat data dan sudah bisa `nil` |
| map (`map[string]int`) | hampir tidak pernah | sudah berisi alamat data |

Pengecualian untuk slice: kalau fungsi perlu **mengganti kertasnya sendiri** (panjang atau alamat datanya), misalnya karena `append`, kembalikan slice yang baru atau terima `*[]T`.
