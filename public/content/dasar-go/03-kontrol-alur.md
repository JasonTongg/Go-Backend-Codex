Program toko perlu membuat keputusan ("stok habis atau tidak?") dan mengulang pekerjaan ("hitung total semua item di keranjang"). Go hanya punya tiga alat untuk itu: `if`, `for`, dan `switch`.

## `if`, `else if`, `else`

**Kegunaan:** menjalankan kode hanya kalau syarat terpenuhi: tolak pesanan kalau stok habis, beri diskon kalau total di atas 100 ribu, kirim error kalau input kosong.

```go
stok := 3
if stok == 0 {
	fmt.Println("habis")
} else if stok < 5 {
	fmt.Println("hampir habis")
} else {
	fmt.Println("tersedia")
}
```

Output:

```
hampir habis
```

- Syarat tidak memakai tanda kurung, tapi kurung kurawal `{ }` wajib, walaupun isinya satu baris.
- Syarat diperiksa dari atas. Begitu satu benar, sisanya dilewati.

```anim
{
  "title": "if / else if / else dengan stok = 3: syarat pertama yang benar menang",
  "layout": "graph",
  "nodes": [
    {"id": "in", "label": "`stok := 3`"},
    {"id": "nol", "label": "`stok == 0`?", "kind": "decision"},
    {"id": "habis", "label": "habis", "kind": "end"},
    {"id": "lima", "label": "`stok < 5`?", "kind": "decision"},
    {"id": "hampir", "label": "hampir habis", "kind": "end"},
    {"id": "ada", "label": "tersedia", "kind": "end"}
  ],
  "edges": [
    {"from": "in", "to": "nol"},
    {"from": "nol", "to": "habis", "label": "ya", "beside": true},
    {"from": "nol", "to": "lima", "label": "tidak"},
    {"from": "lima", "to": "hampir", "label": "ya", "beside": true},
    {"from": "lima", "to": "ada", "label": "tidak (else)"}
  ],
  "steps": [
    {"nodes": ["in"], "text": "Nilai `stok` adalah 3."},
    {"nodes": ["nol"], "edges": ["in>nol"], "text": "Syarat pertama: `stok == 0`? Tidak, karena 3 bukan 0."},
    {"nodes": ["lima"], "edges": ["nol>lima"], "text": "Lanjut ke `else if`: `stok < 5`? Ya."},
    {"nodes": ["hampir"], "edges": ["lima>hampir"], "text": "Blok ini dijalankan dan mencetak hampir habis."},
    {"nodes": ["ada"], "text": "Blok `else` dilewati, karena sudah ada syarat yang benar di atasnya."}
  ]
}
```

### Menggabungkan syarat: `&&`, `||`, `!`

```go
umur, punyaKTP := 20, true
if umur >= 17 && punyaKTP {
	fmt.Println("boleh daftar")
}
if !punyaKTP || umur < 17 {
	fmt.Println("tidak boleh")
}
```

Output:

```
boleh daftar
```

| Tulis | Artinya |
| --- | --- |
| `a && b` | dan: benar kalau keduanya benar |
| `a \|\| b` | atau: benar kalau salah satu benar |
| `!a` | bukan: membalik `true` jadi `false` |
| `==`, `!=`, `<`, `<=`, `>`, `>=` | sama, tidak sama, dan perbandingan |

### `if` dengan pernyataan awal

**Kegunaan:** pola paling sering di kode Go: panggil fungsi, lalu langsung cek error-nya, dalam satu baris `if`.

`if` boleh diawali satu pernyataan, dipisah titik koma, sebelum syaratnya:

```go
for _, input := range []string{"5", "lima"} {
	if n, err := strconv.Atoi(input); err != nil {
		fmt.Println("bukan angka:", err)
	} else {
		fmt.Println("angka:", n*2)
	}
}
```

Output:

```
angka: 10
bukan angka: strconv.Atoi: parsing "lima": invalid syntax
```

Variabel yang dibuat di pernyataan awal (`n` dan `err`) hanya hidup di dalam `if` dan `else`-nya. Memakainya di luar ditolak:

```go
if n, err := strconv.Atoi("5"); err == nil {
	fmt.Println(n)
}
fmt.Println(n)
```

```
./main.go:12:14: undefined: n
```

Ini disengaja: `err` dari satu langkah tidak "bocor" dan tercampur dengan langkah berikutnya. Bentuk yang akan sering kamu lihat:

```go
if err := simpan(p); err != nil {
	return err
}
```

Kalau hasilnya masih dipakai sesudah `if`, buat variabelnya di baris sendiri:

```go
n, err := strconv.Atoi(input)
if err != nil {
	return err
}
fmt.Println(n) // n masih bisa dipakai di sini
```

## `for`: satu-satunya perulangan

**Kegunaan:** mengulang pekerjaan: menjumlah harga semua item, mencoba ulang koneksi database, memproses setiap baris file.

Go tidak punya `while` atau `do-while`. Semuanya ditulis dengan `for`:

```go
for i := 0; i < 3; i++ {
	fmt.Print(i, " ")
}
fmt.Println()

n := 1
for n < 100 {
	n *= 2
}
fmt.Println(n)

percobaan := 0
for {
	percobaan++
	if percobaan == 3 {
		break
	}
}
fmt.Println("berhenti di percobaan", percobaan)

for i := 1; i <= 6; i++ {
	if i%2 == 0 {
		continue
	}
	fmt.Print(i, " ")
}
fmt.Println()
```

Output:

```
0 1 2 
128
berhenti di percobaan 3
1 3 5 
```

| Bentuk | Seperti | Dipakai untuk |
| --- | --- | --- |
| `for i := 0; i < 3; i++ { }` | for klasik | mengulang sejumlah kali |
| `for n < 100 { }` | `while` | mengulang selama syarat benar |
| `for { }` | loop tanpa akhir | server, worker, retry; keluar dengan `break` atau `return` |
| `for i := range 3 { }` | for klasik yang lebih pendek | `i` = 0, 1, 2 |
| `for i, v := range daftar { }` | foreach | setiap isi slice, map, string, atau channel |

- `break` keluar dari loop.
- `continue` melompat ke putaran berikutnya.

### `range`: setiap isi sebuah daftar

```go
menu := []string{"kopi", "teh", "susu"}
for i, item := range menu {
	fmt.Println(i, item)
}
for _, item := range menu {
	fmt.Print(item, " ")
}
fmt.Println()

for i := range 3 {
	fmt.Print(i, " ")
}
fmt.Println()
```

Output:

```
0 kopi
1 teh
2 susu
kopi teh susu 
0 1 2 
```

- `range` memberi dua nilai: posisi (index) dan isinya.
- Kalau index tidak dipakai, tulis `_`. Variabel yang dibuat tapi tidak dipakai ditolak compiler.
- `range 3` (angka) tersedia sejak Go 1.22.

### Urutan `range` pada map selalu acak

**Kegunaan:** menghindari bug "urutan JSON berubah-ubah" atau tes yang kadang lulus, kadang gagal.

```go
stok := map[string]int{"kopi": 10, "teh": 5, "susu": 0, "gula": 7}
for run := 1; run <= 3; run++ {
	for nama := range stok {
		fmt.Print(nama, " ")
	}
	fmt.Println()
}
```

Output (tiga putaran dalam satu kali jalan):

```
kopi teh susu gula 
susu gula kopi teh 
kopi teh susu gula 
```

Go sengaja mengacak urutan map. Kalau urutan penting, urutkan key-nya dulu. Caranya ada di [Array, Slice & Map](#dasar-go--slice-map).

### Keluar dari loop bertingkat: label

```go
rak := [][]string{{"teh", "kopi"}, {"susu", "gula"}}
cari:
	for i, baris := range rak {
		for j, item := range baris {
			if item == "susu" {
				fmt.Println("ketemu di", i, j)
				break cari
			}
		}
	}
```

Output:

```
ketemu di 1 0
```

`break` biasa hanya keluar dari loop terdalam. `break cari` keluar dari loop yang diberi label `cari:`. Jarang dipakai, tapi berguna saat mencari di data bertingkat.

## `switch`

**Kegunaan:** memilih satu dari banyak kemungkinan dengan rapi: aksi per HTTP method, status pesanan, kode error menjadi status HTTP.

```go
for _, method := range []string{"GET", "DELETE", "PATCH"} {
	switch method {
	case "GET":
		fmt.Println(method, "→ baca data")
	case "POST", "PUT":
		fmt.Println(method, "→ simpan data")
	case "DELETE":
		fmt.Println(method, "→ hapus data")
	default:
		fmt.Println(method, "→ tidak dikenal")
	}
}
```

Output:

```
GET → baca data
DELETE → hapus data
PATCH → tidak dikenal
```

- Satu `case` boleh berisi beberapa nilai: `case "POST", "PUT":`.
- Setelah satu `case` cocok, `switch` **selesai**. Tidak perlu `break` seperti di bahasa lain.
- `default` dijalankan kalau tidak ada yang cocok.

### `switch` tanpa nilai: pengganti `if` berantai

```go
for _, nilai := range []int{95, 72, 40} {
	switch {
	case nilai >= 90:
		fmt.Println(nilai, "A")
	case nilai >= 70:
		fmt.Println(nilai, "B")
	default:
		fmt.Println(nilai, "C")
	}
}
```

Output:

```
95 A
72 B
40 C
```

`switch` tanpa nilai sama dengan `switch true`: setiap `case` adalah syarat, dan yang pertama benar dijalankan. Bentuk ini lebih mudah dibaca daripada `if ... else if ...` yang panjang. Pola yang sama dipakai di middleware error Gin untuk memilih status HTTP: [Gin Error Handling](#gin--error-handling).

### `fallthrough`

```go
switch n := 1; n {
case 1:
	fmt.Println("satu")
	fallthrough
case 2:
	fmt.Println("dua")
case 3:
	fmt.Println("tiga")
}
```

Output:

```
satu
dua
```

`fallthrough` memaksa lanjut ke isi `case` berikutnya **tanpa** mengecek syaratnya. Hampir tidak pernah dipakai; cukup tahu artinya kalau bertemu.

`switch` juga bisa memeriksa **tipe** sebuah nilai (`switch v := x.(type)`). Bentuk itu dibahas di [Interface](#dasar-go--interface).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| cek syarat | `if stok == 0 { } else if stok < 5 { } else { }` |
| panggil lalu cek error | `if err := f(); err != nil { return err }` |
| ulang n kali | `for i := range n { }` atau `for i := 0; i < n; i++ { }` |
| ulang selama syarat benar | `for syarat { }` |
| ulang tanpa akhir | `for { ... break }` |
| setiap isi daftar | `for i, v := range daftar { }` |
| pilih dari banyak nilai | `switch x { case a, b: ... default: ... }` |
| pilih dari banyak syarat | `switch { case x > 90: ... }` |

Halaman berikutnya: membungkus kode menjadi [Fungsi](#dasar-go--fungsi).
