Koleksi ini mengajarkan Go dari nol, sebelum masuk ke Gin, database, Redis, dan Wire. Semua contoh kecil, satu ide per bagian, dan setiap output di sini adalah hasil asli dari menjalankan kodenya dengan Go 1.26.

Contoh yang dipakai sepanjang koleksi adalah **toko online kecil**: produk, harga, stok, dan pesanan. Tema yang sama dipakai lagi nanti di [API Toko Online](#dari-nol--slides).

## Cek instalasi Go

**Kegunaan:** memastikan Go sudah terpasang dan versinya cukup baru, sebelum menulis kode apa pun.

Buka terminal, lalu jalankan:

```bash
go version
```

Output:

```
go version go1.26.0 linux/amd64
```

Artinya Go versi 1.26.0 sudah terpasang, di Linux 64-bit. Di Windows atau macOS bagian akhirnya berbeda (misalnya `windows/amd64` atau `darwin/arm64`), dan itu normal.

Kalau muncul `command not found`, berarti Go belum terpasang atau belum masuk `PATH`. Unduh installer dari [go.dev/dl](https://go.dev/dl), pasang, lalu buka terminal baru.

## Membuat project: `go mod init`

**Kegunaan:** setiap project Go butuh satu file `go.mod`. File ini memberi nama project (disebut **module**) dan mencatat library apa saja yang dipakai.

Buat folder, masuk ke dalamnya, lalu jalankan `go mod init` dengan nama module:

```bash
mkdir toko
cd toko
go mod init toko
```

Output:

```
go: creating new go.mod: module toko
```

Isi `go.mod` yang dibuat:

```
module toko

go 1.25.0
```

- `module toko` adalah nama module. Nama ini dipakai saat meng-import folder lain di project yang sama, misalnya `toko/internal/product`.
- `go 1.25.0` adalah versi Go minimum untuk project ini. Go 1.26 sengaja menulis satu versi di bawahnya, supaya project tetap bisa dipakai orang yang belum update. Kamu boleh menggantinya sendiri.

Untuk project yang akan dibagikan di GitHub, nama module biasanya alamat repo-nya, misalnya `github.com/nama-kamu/toko`. Untuk belajar, `toko` saja sudah cukup. Detail module dibahas di [Package & Module](#dasar-go--package-module).

## Program pertama

**Kegunaan:** semua program Go yang bisa dijalankan (server API, CLI, worker) dimulai dari bentuk yang sama ini.

Buat file `main.go`:

```go
package main

import "fmt"

func main() {
	fmt.Println("Halo, Go!")
}
```

Baris demi baris:

| Baris | Artinya |
| --- | --- |
| `package main` | file ini milik package `main`, yaitu package yang menjadi program |
| `import "fmt"` | memakai package `fmt` bawaan Go, untuk mencetak teks |
| `func main() { ... }` | fungsi yang pertama dijalankan saat program mulai |
| `fmt.Println(...)` | mencetak teks lalu pindah baris |

Program hanya bisa dijalankan kalau ada `package main` **dan** `func main()`. Package dengan nama lain adalah library yang dipakai oleh program.

## Menjalankan: `go run` dan `go build`

**Kegunaan:** `go run` untuk mencoba cepat saat menulis kode, `go build` untuk membuat file program yang siap dikirim ke server.

```bash
go run .
```

Output:

```
Halo, Go!
```

Titik (`.`) artinya "package di folder ini". `go run` meng-compile program ke folder sementara, menjalankannya, lalu membuang hasil compile-nya.

```bash
go build
ls
./toko
```

Output:

```
go.mod
main.go
toko
Halo, Go!
```

`go build` membuat file program bernama sesuai module, yaitu `toko` (di Windows `toko.exe`). File ini bisa dijalankan langsung tanpa perlu Go terpasang, jadi file inilah yang biasanya dikirim ke server.

```anim
{
  "title": "Dari main.go sampai tulisan muncul di layar",
  "layout": "flow",
  "nodes": [
    {"id": "src", "label": "`main.go`", "sub": "kode yang kamu tulis"},
    {"id": "build", "label": "compiler Go", "sub": "`go build`"},
    {"id": "bin", "label": "`toko`", "sub": "file program"},
    {"id": "out", "label": "terminal", "sub": "Halo, Go!"}
  ],
  "edges": [
    {"from": "src", "to": "build"},
    {"from": "build", "to": "bin"},
    {"from": "bin", "to": "out", "label": "`./toko`"}
  ],
  "steps": [
    {"nodes": ["src"], "text": "Kamu menulis kode di `main.go`."},
    {"nodes": ["build"], "edges": ["src>build"], "text": "Compiler Go membaca kodenya dan mengecek semua kesalahan sebelum program dibuat."},
    {"nodes": ["bin"], "edges": ["build>bin"], "text": "Hasilnya satu file program bernama `toko`."},
    {"nodes": ["out"], "edges": ["bin>out"], "token": {"edge": "bin>out", "label": "run"}, "text": "File itu dijalankan dan mencetak Halo, Go! ke terminal."},
    {"nodes": ["build", "bin", "out"], "text": "`go run .` melakukan semua langkah ini sekaligus, tapi file programnya dibuang setelah selesai."}
  ]
}
```

## Go ketat: import dan variabel yang tidak dipakai

**Kegunaan:** tahu arti dua error compile yang paling sering muncul di minggu pertama belajar Go.

Go menolak program yang punya import atau variabel yang tidak dipakai:

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	x := 10
	fmt.Println("halo")
}
```

Output `go run .`:

```
# unused
./main.go:5:2: "os" imported and not used
./main.go:9:2: declared and not used: x
```

Formatnya `file:baris:kolom: pesan`. Cara memperbaikinya: hapus yang tidak dipakai, atau pakai. Aturan ini membuat kode tetap bersih, dan editor dengan ekstensi Go biasanya menghapus import yang tidak dipakai secara otomatis saat file disimpan.

## Mencetak: `Println`, `Printf`, `Sprintf`

**Kegunaan:** mencetak isi variabel saat belajar dan saat mencari bug, dan menyusun teks seperti pesan error atau isi log.

```go
fmt.Println("Kopi", 25000, true)
fmt.Print("tanpa", "spasi", "\n")

nama := "Kopi"
harga := 25000
fmt.Printf("%s harganya %d\n", nama, harga)
```

Output:

```
Kopi 25000 true
tanpaspasi
Kopi harganya 25000
```

- `Println` memberi spasi di antara nilai dan pindah baris di akhir.
- `Print` tidak menambah baris baru, dan tidak memberi spasi di antara dua teks.
- `Printf` memakai **format**: `%s` diganti teks, `%d` diganti angka bulat. `\n` adalah pindah baris, dan `Printf` tidak menambahkannya sendiri.

### Kode format (verb) yang sering dipakai

Dengan `p := Product{Name: "Kopi", Price: 25000}`:

| Kode | Untuk | Contoh | Hasil |
| --- | --- | --- | --- |
| `%v` | nilai apa saja | `Printf("%v", p)` | `{Kopi 25000}` |
| `%+v` | struct dengan nama field | `Printf("%+v", p)` | `{Name:Kopi Price:25000}` |
| `%#v` | bentuk kode Go | `Printf("%#v", p)` | `main.Product{Name:"Kopi", Price:25000}` |
| `%T` | tipe | `Printf("%T", p)` | `main.Product` |
| `%d` | angka bulat | `Printf("%d", 42)` | `42` |
| `%s` | teks | `Printf("%s", "Kopi")` | `Kopi` |
| `%q` | teks dengan tanda kutip | `Printf("%q", "Kopi")` | `"Kopi"` |
| `%f`, `%.2f` | angka desimal | `Printf("%f \| %.2f", 3.14159, 3.14159)` | `3.141590 \| 3.14` |
| `%t` | bool | `Printf("%t", 25000 > 10000)` | `true` |
| `%5d`, `%-5d`, `%05d` | lebar kolom | `Printf("[%5d] [%-5d] [%05d]", 42, 42, 42)` | `[   42] [42   ] [00042]` |
| `%x`, `%b` | heksadesimal, biner | `Printf("%x %b", 255, 5)` | `ff 101` |
| `%%` | tanda persen | `Printf("100%%")` | `100%` |

`%v` dan `%+v` adalah yang paling sering dipakai saat mencari bug. `%q` berguna untuk melihat spasi tersembunyi di awal atau akhir teks.

### `Sprintf`: menyusun teks tanpa mencetak

```go
pesan := fmt.Sprintf("%s: Rp%d", nama, harga)
fmt.Println(pesan)
```

Output:

```
Kopi: Rp25000
```

`Sprintf` memakai format yang sama dengan `Printf`, tapi hasilnya dikembalikan sebagai string. Pasangannya, `fmt.Errorf`, dipakai untuk membuat pesan error dan dibahas di [Error](#dasar-go--error).

## Komentar

**Kegunaan:** menjelaskan kode untuk pembaca berikutnya, termasuk kamu sendiri beberapa bulan lagi.

```go
// komentar satu baris

/*
komentar
beberapa baris
*/

// Rupiah mengubah 25000 menjadi "Rp25.000".
func Rupiah(n int) string
```

Komentar tepat di atas fungsi, tipe, atau package yang diawali namanya disebut **doc comment**. Editor menampilkannya saat kursor diarahkan ke nama itu.

## Langkah berikutnya

Program sudah bisa dibuat dan dijalankan. Halaman berikutnya membahas cara menyimpan data di variabel: [Variabel, Tipe & Konstanta](#dasar-go--variabel-tipe).
