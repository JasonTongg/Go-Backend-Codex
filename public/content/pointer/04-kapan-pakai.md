Apakah setiap fungsi harus menerima dan mengembalikan pointer? **Tidak.** Malah sebaliknya: **defaultnya kirim dan kembalikan nilai biasa (tanpa pointer)**. Pointer hanya dipakai kalau ada alasannya.

Banyak fungsi bawaan Go tidak memakai pointer sama sekali:

```go
fmt.Println(strings.ToUpper("kopi"), strconv.Itoa(42))  // KOPI 42
fmt.Printf("%T\n", time.Now())                          // time.Time
```

`strings.ToUpper` menerima dan mengembalikan `string`. `time.Now()` mengembalikan `time.Time`, bukan `*time.Time`.

## Kapan PARAMETER pakai pointer

Pakai pointer kalau salah satu ini benar:

**1. Fungsi perlu mengubah atau mengisi variabel milik pemanggil.**

```go
func naikkanHarga(p *Product) { p.Price = 30000 }
naikkanHarga(&kopi)
```

Kalau parameter bertipe `*Product` dan kamu lupa `&`, Go langsung menolak saat compile:

```
cannot use kopi (variable of struct type Product) as *Product value in argument to naikkanHarga
```

Hati-hati dengan fungsi yang parameternya bertipe `any`, seperti `fmt.Sscan`. Compiler **tidak** menegur kalau kamu lupa `&`. Errornya baru muncul saat program berjalan:

```go
var umur int
_, err := fmt.Sscan("25", umur)
fmt.Println(umur, err)
_, err = fmt.Sscan("25", &umur)
fmt.Println(umur, err)
```

Output:

```
0 type not a pointer: int
25 <nil>
```

**2. Objeknya harus dipakai bersama.** Contohnya gudang di halaman sebelumnya: semua kasir harus memegang gudang yang sama, bukan salinannya. Hal yang sama berlaku untuk objek yang menyimpan koneksi atau state lain.

Selain dua kasus itu, kirim **nilai biasa**: angka, string, bool, `time.Time`, `time.Duration`, slice, map, atau struct kecil yang hanya dibaca.

```go
func hitungTotal(harga int, jumlah int) int      // nilai biasa semua
func cetakProduk(p Product)                       // hanya membaca, salinan cukup
func naikkanHarga(p *Product)                     // mengubah → pointer
```

## Kapan RETURN pakai pointer

Pakai pointer kalau salah satu ini benar:

**1. Constructor untuk objek yang dipakai bersama.**

```go
func NewGudang(stok int) *Gudang {
	return &Gudang{stok: stok}  // buat struct, lalu kembalikan alamatnya
}
```

`&Gudang{...}` artinya: buat struct baru, lalu langsung ambil alamatnya. Siapa pun yang menerima hasilnya akan berbagi gudang yang sama.

**2. Hasilnya bisa "tidak ada".** Pointer bisa `nil`, sedangkan struct biasa tidak bisa.

```go
func cari(id int) (*Product, error) {
	if id != 42 {
		return nil, ErrNotFound
	}
	return &Product{Name: "Kopi", Price: 25000}, nil
}
```

Selain dua kasus itu, kembalikan **nilai biasa**: `string`, `int`, `bool`, slice, map, atau struct kecil hasil hitungan.

## Pointer juga ada risikonya: `nil`

Nilai biasa tidak pernah `nil`. Pointer bisa `nil`, dan kalau lupa dicek, program panic:

```go
p, err := cari(99)
if err != nil {
	fmt.Println("error:", err)
}
fmt.Println(p == nil)
fmt.Println(p.Name)   // p nil → panic
```

Output:

```
error: produk tidak ditemukan
true
panic: runtime error: invalid memory address or nil pointer dereference
```

Kodenya mencetak error, tapi tetap lanjut memakai `p`. Yang benar: kalau `err != nil`, langsung `return` dan jangan sentuh `p`. Risiko ini salah satu alasan untuk tidak memakai pointer di mana-mana.

## Konsisten dengan receiver

Kalau sebuah struct punya method dengan receiver pointer, misalnya `(g *Gudang) Ambil(...)`, pakai struct itu sebagai pointer di semua tempat. Simpan sebagai `*Gudang`, kirim sebagai `*Gudang`, dan kembalikan sebagai `*Gudang`. Mencampur salinan dan pointer untuk tipe yang sama gampang menimbulkan bug seperti stok yang tidak sinkron.

## Patokan cepat

| Situasi | Pakai |
| --- | --- |
| angka, string, bool, `time.Time`, `time.Duration` | nilai biasa |
| slice dan map | nilai biasa (lihat halaman berikutnya) |
| struct kecil yang hanya dibaca | nilai biasa |
| fungsi perlu mengubah atau mengisi variabel pemanggil | pointer (`&x` waktu kirim) |
| objek yang dipakai bersama (menyimpan state atau koneksi) | pointer |
| hasil yang bisa "tidak ditemukan" | pointer (bisa `nil`) |

Jadi pertanyaannya bukan "harus pakai pointer atau tidak", tapi **"apakah ada alasan untuk pakai pointer?"** Kalau tidak ada, pakai nilai biasa.
