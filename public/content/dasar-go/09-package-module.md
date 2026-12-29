Sampai sini semua kode ada di satu file `main.go`. Project sungguhan dipecah ke banyak folder: handler, service, repository, config. Halaman ini membahas **package** (satu folder kode), **module** (satu project dengan `go.mod`), aturan huruf besar/kecil, folder `internal/`, dan cara memakai library dari luar.

## Package = satu folder

**Kegunaan:** mengelompokkan kode yang berhubungan, misalnya semua kode produk di `internal/product`, semua format di `internal/format`, supaya project besar tetap mudah dicari.

Struktur project contoh:

```
toko/
├── go.mod
├── main.go
└── internal/
    ├── format/
    │   └── rupiah.go
    └── product/
        └── product.go
```

Aturannya:

- Satu folder = satu package. Semua file `.go` di folder yang sama memakai nama `package` yang sama.
- Nama package biasanya sama dengan nama foldernya: folder `format` → `package format`.
- File di folder yang sama bisa saling memakai isi satu sama lain tanpa import.
- Package diimport dengan **nama module + path folder**: `toko/internal/product`.

`internal/format/rupiah.go`:

```go
package format

import "strconv"

// Rupiah mengubah 25000 menjadi "Rp25.000".
func Rupiah(n int) string {
	s := strconv.Itoa(n)
	hasil := ""
	for i, c := range s {
		if i > 0 && (len(s)-i)%3 == 0 {
			hasil += "."
		}
		hasil += string(c)
	}
	return "Rp" + hasil
}
```

`internal/product/product.go`:

```go
package product

import (
	"errors"

	"toko/internal/format"
)

type Product struct {
	Name  string
	Price int
	stock int
}

func New(name string, price, stock int) (Product, error) {
	if !validName(name) {
		return Product{}, errors.New("nama wajib diisi")
	}
	return Product{Name: name, Price: price, stock: stock}, nil
}

func (p Product) Label() string {
	return p.Name + " " + format.Rupiah(p.Price)
}

func (p Product) InStock() bool {
	return p.stock > 0
}

func validName(name string) bool {
	return name != ""
}
```

`main.go`:

```go
package main

import (
	"fmt"

	"toko/internal/product"
)

func main() {
	kopi, err := product.New("Kopi", 25000, 3)
	if err != nil {
		fmt.Println(err)
		return
	}
	fmt.Println(kopi.Label())
	fmt.Println(kopi.InStock())
}
```

Output `go run .`:

```
Kopi Rp25.000
true
```

Isi package dipakai dengan awalan nama package-nya: `product.New`, `format.Rupiah`. Karena itu nama di dalam package tidak perlu mengulang nama package: `product.New`, bukan `product.NewProduct`.

```anim
{
  "title": "Siapa meng-import siapa di project toko",
  "layout": "graph",
  "nodes": [
    {"id": "main", "label": "`main`", "sub": "main.go"},
    {"id": "product", "label": "`product`", "sub": "internal/product"},
    {"id": "fmt", "label": "`fmt`", "sub": "library standar"},
    {"id": "format", "label": "`format`", "sub": "internal/format"},
    {"id": "strconv", "label": "`strconv`", "sub": "library standar"}
  ],
  "edges": [
    {"from": "main", "to": "product"},
    {"from": "main", "to": "fmt"},
    {"from": "product", "to": "format"},
    {"from": "format", "to": "strconv"}
  ],
  "steps": [
    {"nodes": ["main"], "text": "`main` adalah program. Ia meng-import `toko/internal/product` dan `fmt`."},
    {"nodes": ["product"], "edges": ["main>product"], "text": "`main` memanggil `product.New` dan `kopi.Label()`."},
    {"nodes": ["format"], "edges": ["product>format"], "text": "`product` meng-import `toko/internal/format` untuk `format.Rupiah`."},
    {"nodes": ["strconv"], "edges": ["format>strconv"], "text": "`format` memakai `strconv` dari library standar."},
    {"nodes": ["main", "product", "format"], "text": "Import selalu satu arah. Kalau `format` juga meng-import `product`, Go menolak dengan error import cycle not allowed."}
  ]
}
```

## Huruf besar = bisa dipakai dari luar

**Kegunaan:** setiap package memutuskan apa yang boleh dipakai package lain (fungsi publik) dan apa yang menjadi urusan dalamnya saja. Dengan begitu, isi dalam bisa diubah tanpa merusak pemakai.

Go tidak punya kata `public` atau `private`. Yang menentukan adalah **huruf pertama** nama:

| Nama | Disebut | Bisa dipakai dari package lain? |
| --- | --- | --- |
| `New`, `Product`, `Label`, `Name` | exported | ya |
| `validName`, `stock` | unexported | tidak, hanya di package `product` |

Aturan ini berlaku untuk semua: fungsi, tipe, method, variabel, konstanta, dan **field struct**. Mencoba memakai yang huruf kecil dari `main`:

```go
kopi, _ := product.New("Kopi", 25000, 3)
fmt.Println(kopi.stock)
fmt.Println(product.validName("Kopi"))
```

```
./main.go:11:19: kopi.stock undefined (cannot refer to unexported field stock)
./main.go:12:22: name validName not exported by package product
```

Field `stock` hanya bisa dibaca lewat method yang exported, `InStock()`. Jadi package `product` bebas mengganti cara menyimpan stok tanpa merusak `main`.

Jebakan penting: library seperti `encoding/json` dan GORM juga hanya bisa melihat field **huruf besar**. Field `stock` tidak akan muncul di JSON. Lihat [JSON](#dasar-go--json).

## Folder `internal/`

**Kegunaan:** menandai kode yang hanya untuk project ini sendiri, supaya project lain tidak bisa meng-import-nya walaupun repo-nya publik.

Package di dalam folder bernama `internal` hanya boleh diimport oleh kode di folder **induk** dari `internal` itu. Contoh: `toko/admin/internal/secret` hanya boleh dipakai oleh `toko/admin/...`. Kalau `toko/cmd/coba` mencoba meng-import-nya:

```
package toko/cmd/coba
	cmd/coba/main.go:6:2: use of internal package toko/admin/internal/secret not allowed
```

Karena itu project Gin di koleksi ini menaruh hampir semua kodenya di `internal/` (`internal/handler`, `internal/service`, `internal/repository`). Lihat [Struktur Project Gin](#gin--struktur-proyek).

## `go.mod`, `go get`, dan `go.sum`

**Kegunaan:** memakai library dari luar (Gin, GORM, go-redis, uuid) dengan versi yang tercatat, supaya semua orang di tim dan server produksi memakai versi yang sama persis.

Tambah library dengan `go get`:

```bash
go get github.com/google/uuid@v1.6.0
```

Output:

```
go: added github.com/google/uuid v1.6.0
```

`go.mod` sekarang:

```
module toko

go 1.25.0

require github.com/google/uuid v1.6.0 // indirect
```

Dan muncul file baru, `go.sum`:

```
github.com/google/uuid v1.6.0 h1:NIvaJDMOsjHA8n1jAhLSgzrAzy1Hgr+hNrb57e+94F0=
github.com/google/uuid v1.6.0/go.mod h1:TIyPZe4MgqvfeYDBFedMoGGpEw/LqOeaOT+nhxU+yHo=
```

| File | Isinya | Diedit tangan? |
| --- | --- | --- |
| `go.mod` | nama module, versi Go, daftar library dan versinya | boleh, tapi biasanya lewat `go get` / `go mod tidy` |
| `go.sum` | sidik jari (hash) setiap library, untuk memastikan isinya tidak berubah | tidak pernah |

Keduanya **di-commit** ke git.

- `@v1.6.0` memilih versi. Tanpa `@...`, `go get` mengambil versi terbaru.
- `// indirect` muncul karena belum ada kode yang meng-import library itu.

Sekarang pakai library-nya di `main.go`, lalu rapikan dengan `go mod tidy`:

```go
import (
	"fmt"

	"github.com/google/uuid"
	"toko/internal/product"
)

func main() {
	kopi, err := product.New("Kopi", 25000, 3)
	if err != nil {
		fmt.Println(err)
		return
	}
	fmt.Println(kopi.Label())
	fmt.Println(len(uuid.NewString()))
}
```

Output `go run .`:

```
Kopi Rp25.000
36
```

```bash
go mod tidy
cat go.mod
```

```
module toko

go 1.25.0

require github.com/google/uuid v1.6.0
```

`go mod tidy` menambah library yang dipakai tapi belum tercatat, menghapus yang tidak dipakai lagi, dan memperbaiki tanda `// indirect`. Jalankan setiap kali selesai menambah atau menghapus import.

| Perintah | Gunanya |
| --- | --- |
| `go mod init toko` | membuat `go.mod` di project baru |
| `go get pkg@versi` | menambah atau mengganti versi library |
| `go mod tidy` | merapikan `go.mod` dan `go.sum` sesuai import |
| `go build ./...` | compile semua package di project |
| `go run .` | jalankan package `main` di folder ini |

`./...` artinya "folder ini dan semua subfolder-nya".

## Import: kelompok, alias, dan blank import

**Kegunaan:** menulis daftar import yang rapi, dan mengatasi dua package yang namanya sama.

```go
import (
	crand "crypto/rand"
	"fmt"
	"math/rand/v2"

	rp "toko/internal/format"
)

func main() {
	fmt.Println(rp.Rupiah(1500000))

	b := make([]byte, 4)
	crand.Read(b)
	fmt.Println(len(b))

	n := rand.IntN(10)
	fmt.Println(n >= 0 && n < 10)
}
```

Output:

```
Rp1.500.000
4
true
```

- Kebiasaan: library standar di kelompok pertama, library luar dan package sendiri di kelompok berikutnya, dipisah baris kosong. Editor dengan `goimports` mengurutkannya otomatis.
- `crand "crypto/rand"` memberi **alias**. Perlu karena `crypto/rand` dan `math/rand/v2` sama-sama bernama `rand`.
- `rp "toko/internal/format"` memendekkan nama. Pakai alias seperlunya saja; nama asli lebih mudah dicari.
- Nama package diambil dari baris `package`, bukan dari path. Untuk `math/rand/v2` nama package-nya `rand`.

Bentuk lain yang akan kamu lihat di kode database: **blank import**.

```go
import _ "github.com/jackc/pgx/v5/stdlib"
```

`_` artinya "import hanya untuk efek sampingnya". Package itu mendaftarkan dirinya (misalnya sebagai driver database) saat program mulai, walaupun namanya tidak dipanggil langsung.

## Ringkasan

| Aturan | Contoh |
| --- | --- |
| satu folder = satu package | `internal/product/*.go` → `package product` |
| import = module + folder | `"toko/internal/product"` |
| huruf besar = exported | `product.New`, `p.Name` |
| huruf kecil = hanya di package itu | `validName`, `stock` |
| `internal/` = hanya untuk induknya | `toko/internal/...` hanya untuk `toko/...` |
| tambah library | `go get github.com/google/uuid@v1.6.0` |
| rapikan dependensi | `go mod tidy` |
| commit | `go.mod` dan `go.sum` |

Halaman berikutnya: menjalankan banyak pekerjaan sekaligus dengan [Goroutine & Channel](#dasar-go--goroutine-channel).
