Pointer adalah bagian Go yang paling sering bikin bingung, terutama simbol `&` dan `*`. Halaman ini menjelaskannya pelan-pelan dengan angka biasa dulu, tanpa struct.

## Bayangkan loker

Setiap variabel disimpan di sebuah **loker** di memori komputer. Setiap loker punya **nomor**.

```go
x := 10
```

Artinya: ada loker bernama `x`, isinya `10`.

```
 loker nomor 0xef35d47e120
┌──────┐
│  10  │  ← ini x
└──────┘
```

## `&` = "nomor lokernya berapa?"

```go
fmt.Println(x)   // isi loker
fmt.Println(&x)  // nomor loker
```

Output:

```
10
0xef35d47e120
```

Nomor loker akan berbeda setiap kali program dijalankan, dan itu normal.

- `x` = **isinya**
- `&x` = **nomor lokernya**

## `*` punya 2 arti

Ini yang paling bikin bingung: `*` dipakai untuk dua hal yang berbeda, tergantung letaknya.

### Arti 1: `*` di depan **tipe** = "kertas berisi nomor loker"

```go
var p *int
```

Baca: *"`p` adalah kertas untuk mencatat nomor loker yang isinya int."*

`p` sendiri tidak berisi angka 10. `p` hanya berisi **nomor loker**.

```go
p = &x          // catat nomor loker x di kertas p
fmt.Println(p)  // 0xef35d47e120
```

### Arti 2: `*` di depan **variabel** = "buka lokernya"

```go
fmt.Println(*p)  // 10
```

Baca: *"pergi ke loker yang nomornya tertulis di `p`, lalu lihat isinya."*

## Kenapa ini berguna: bisa mengganti isi loker

Kalau kamu punya nomor lokernya, kamu bisa **mengganti isinya**:

```go
*p = 20          // buka loker nomor p, ganti isinya jadi 20
fmt.Println(x)   // 20  ← x ikut berubah!
```

`x` berubah karena `p` menunjuk ke **loker yang sama** dengan `x`.

Semuanya digabung:

```go
x := 10          // loker x isinya 10
var p *int       // p = kertas untuk nomor loker
p = &x           // tulis nomor loker x di kertas p
fmt.Println(*p)  // buka loker → 10
*p = 20          // buka loker, ganti isinya → 20
fmt.Println(x)   // 20
```

```anim
{
  "title": "p menyimpan nomor loker x, lalu *p mengganti isinya",
  "layout": "flow",
  "nodes": [
    {"id": "p", "label": "`p`", "sub": "kertas nomor loker"},
    {"id": "x", "label": "`x`", "sub": "loker"}
  ],
  "edges": [
    {"from": "p", "to": "x", "label": "`&x`"}
  ],
  "steps": [
    {"nodes": ["x"], "text": "`x := 10`: loker `x` isinya 10."},
    {"nodes": ["p"], "text": "`var p *int`: `p` adalah kertas untuk nomor loker."},
    {"nodes": ["p"], "edges": ["p>x"], "text": "`p = &x`: tulis nomor loker `x` di kertas `p`."},
    {"nodes": ["x"], "edges": ["p>x"], "token": {"edge": "p>x", "label": "buka"}, "text": "`fmt.Println(*p)`: buka loker yang nomornya tertulis di `p`, isinya 10."},
    {"nodes": ["x"], "edges": ["p>x"], "token": {"edge": "p>x", "label": "20"}, "text": "`*p = 20`: buka loker, ganti isinya jadi 20."},
    {"nodes": ["x"], "text": "`fmt.Println(x)` mencetak 20: `x` ikut berubah karena `p` menunjuk ke loker yang sama."}
  ]
}
```

## `*p` hanya bisa kalau `p` itu pointer

Kamu hanya bisa "membuka loker" kalau yang kamu pegang itu **kertas berisi nomor loker**. Kalau yang kamu pegang langsung isinya, tidak ada loker yang bisa dibuka.

```go
x := 10
fmt.Println(*x)  // ❌ x bertipe int, bukan pointer
```

Go langsung menolak saat compile:

```
invalid operation: cannot indirect x (variable of type int)
```

"Cannot indirect" artinya "tidak bisa dibuka seperti pointer".

`&` dan `*` saling membalik:

| Variabel bertipe | Bisa ditulis | Hasilnya |
| --- | --- | --- |
| `int` (misal `x`) | `&x` | nomor lokernya, tipenya `*int` |
| `*int` (misal `p`) | `*p` | isinya, tipenya `int` |

## Kenapa `p := &x` langsung bertipe `*int`?

Karena `:=` membuat Go **menebak tipe dari nilai di sebelah kanan**, sama seperti biasanya:

```go
a := 10        // kanan angka bulat        → a bertipe int
b := "halo"    // kanan teks                → b bertipe string
p := &x        // kanan nomor loker dari int → p bertipe *int
```

Aturannya tetap: **`&` dari tipe apa pun menghasilkan `*` + tipe itu**.

| `x` bertipe | `&x` bertipe |
| --- | --- |
| `int` | `*int` |
| `string` | `*string` |
| `Product` | `*Product` |

Jadi `p := &x` sama saja dengan menulis tipenya lengkap:

```go
var p *int = &x
```

Untuk memastikan tipe sebuah variabel, cetak dengan `%T`:

```go
q := &x
fmt.Printf("%T %T\n", x, q)

s := "halo"
kopi := Product{Name: "Kopi", Price: 25000}
fmt.Printf("%T %T\n", &s, &kopi)
```

Output:

```
int *int
*string *main.Product
```

## Pointer ke struct: tidak perlu menulis `*`

Untuk struct, Go membuka lokernya secara otomatis saat kamu mengakses field. Dua baris ini sama:

```go
pk := &kopi
fmt.Println(pk.Price, (*pk).Price)  // 25000 25000
```

Karena itu di kode sehari-hari kamu jarang melihat `(*p).Price`. Cukup tulis `p.Price`.

## Pointer kosong: `nil`

Pointer yang belum diisi nomor loker apa pun bernilai `nil`, artinya "kertasnya masih kosong". Kalau kamu mencoba membuka loker dari kertas kosong, program langsung berhenti (*panic*):

```go
var p *int
fmt.Println(p)        // <nil>
fmt.Println(p == nil) // true
fmt.Println(*p)       // panic!
```

Output:

```
<nil>
true
panic: runtime error: invalid memory address or nil pointer dereference
```

Ini error yang sangat sering muncul di Go. Biasanya penyebabnya adalah fungsi yang mengembalikan `nil` (misalnya data tidak ditemukan), lalu hasilnya langsung dipakai tanpa dicek. Selalu cek `err` atau `p == nil` sebelum memakai pointer.

## Cara mengingat

| Kamu lihat | Baca sebagai |
| --- | --- |
| `&x` | "nomor loker x" |
| `*int`, `*Product` | "kertas berisi nomor loker" (ini **tipe**) |
| `*p` | "buka loker nomor p" |
| `nil` | "kertasnya masih kosong" |

Kapan harus memakai `&` dan pointer di kode sungguhan dijelaskan di halaman berikutnya.
