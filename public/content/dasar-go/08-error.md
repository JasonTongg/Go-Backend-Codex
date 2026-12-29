Go tidak punya `try`/`catch`. Error adalah **nilai biasa** yang dikembalikan fungsi, lalu dicek dengan `if err != nil`. Halaman ini membahas cara membuat error, menambah keterangan tanpa kehilangan error aslinya, dan mengenali jenis error di tempat lain. Bab [Gin Error Handling](#gin--error-handling) dibangun di atas semua ini.

## Error adalah nilai

**Kegunaan:** setiap fungsi yang bisa gagal (simpan ke database, baca file, parse input) memberi tahu pemanggilnya lewat nilai `error`, dan pemanggil memutuskan apa yang dilakukan.

```go
func kurangiStok(stok, jumlah int) (int, error) {
	if jumlah <= 0 {
		return stok, errors.New("jumlah harus lebih dari 0")
	}
	if jumlah > stok {
		return stok, fmt.Errorf("stok kurang: sisa %d, diminta %d", stok, jumlah)
	}
	return stok - jumlah, nil
}

func main() {
	sisa, err := kurangiStok(10, 3)
	fmt.Println(sisa, err)

	sisa, err = kurangiStok(10, 30)
	if err != nil {
		fmt.Println("gagal:", err)
	}
	fmt.Println(sisa)

	_, err = kurangiStok(10, 0)
	fmt.Printf("%v | %T\n", err, err)
}
```

Output:

```
7 <nil>
gagal: stok kurang: sisa 10, diminta 30
10
jumlah harus lebih dari 0 | *errors.errorString
```

- `errors.New("...")` membuat error dengan pesan tetap.
- `fmt.Errorf("...", nilai)` membuat error dengan pesan berformat, seperti `Sprintf`.
- Berhasil = kembalikan `nil` sebagai error.
- `error` adalah interface (`Error() string`), jadi `%T` menunjukkan tipe aslinya. Lihat [Interface](#dasar-go--interface).

Kebiasaan menulis pesan error: huruf kecil di awal dan tanpa titik di akhir, karena pesan ini sering disambung dengan pesan lain (`gagal: stok kurang: ...`).

## Sentinel error: error yang diberi nama

**Kegunaan:** pemanggil perlu tahu **jenis** kegagalannya, bukan cuma pesannya. Produk tidak ada → 404, stok habis → 409, selain itu → 500.

```go
var ErrNotFound = errors.New("produk tidak ditemukan")
var ErrOutOfStock = errors.New("stok habis")

func beli(id int) error {
	switch id {
	case 1:
		return nil
	case 2:
		return ErrOutOfStock
	default:
		return ErrNotFound
	}
}

func main() {
	for _, id := range []int{1, 2, 3} {
		err := beli(id)
		switch {
		case err == nil:
			fmt.Println(id, "berhasil")
		case err == ErrNotFound:
			fmt.Println(id, "→ 404:", err)
		case err == ErrOutOfStock:
			fmt.Println(id, "→ 409:", err)
		}
	}
}
```

Output:

```
1 berhasil
2 → 409: stok habis
3 → 404: produk tidak ditemukan
```

- Sentinel error adalah variabel error di tingkat package, namanya diawali `Err`.
- Membandingkannya cukup dengan `==` **selama error itu tidak dibungkus**. Begitu dibungkus (bagian berikutnya), `==` gagal, dan kamu perlu `errors.Is`.

Jangan membandingkan pesan error. Dua error dengan pesan sama tetap dua error yang berbeda:

```go
a := errors.New("not found")
b := errors.New("not found")
fmt.Println(a == b, a.Error() == b.Error())
```

Output:

```
false true
```

Membandingkan `err.Error() == "not found"` rapuh: pesannya diubah sedikit saja, pengecekannya diam-diam rusak.

Library juga punya sentinel error, misalnya `gorm.ErrRecordNotFound` di GORM dan `redis.Nil` di go-redis.

## Membungkus error: `fmt.Errorf` dengan `%w`

**Kegunaan:** di project berlapis (handler → service → repository), setiap lapis menambah keterangan "di mana dan sedang apa", tapi error aslinya tetap bisa dikenali di atas.

```go
var ErrNotFound = errors.New("not found")

func repoFind(id int) error {
	return ErrNotFound
}

func serviceGet(id int) error {
	if err := repoFind(id); err != nil {
		return fmt.Errorf("service get product %d: %w", id, err)
	}
	return nil
}

func handler(id int) error {
	if err := serviceGet(id); err != nil {
		return fmt.Errorf("handler: %w", err)
	}
	return nil
}

func main() {
	err := handler(7)
	fmt.Println(err)
	fmt.Println(err == ErrNotFound)
	fmt.Println(errors.Is(err, ErrNotFound))

	fmt.Println(errors.Unwrap(err))
	fmt.Println(errors.Unwrap(errors.Unwrap(err)))
}
```

Output:

```
handler: service get product 7: not found
false
true
service get product 7: not found
not found
```

- `%w` (wrap) memasukkan error asli **ke dalam** error baru. Pesannya tersambung, dan error aslinya tetap tersimpan di dalam.
- `err == ErrNotFound` sekarang `false`, karena `err` adalah bungkusnya, bukan `ErrNotFound`.
- `errors.Is(err, ErrNotFound)` membuka bungkus satu per satu dan menjawab `true`.
- `errors.Unwrap` membuka satu lapis. Jarang dipanggil sendiri; `errors.Is` dan `errors.As` sudah melakukannya.

```anim
{
  "title": "ErrNotFound naik dari repository dan dibungkus di setiap lapis",
  "layout": "flow",
  "nodes": [
    {"id": "repo", "label": "`repoFind`", "sub": "`return ErrNotFound`"},
    {"id": "svc", "label": "`serviceGet`", "sub": "`%w` + keterangan"},
    {"id": "h", "label": "`handler`", "sub": "`%w` + keterangan"},
    {"id": "main", "label": "`main`", "sub": "cetak dan periksa"}
  ],
  "edges": [
    {"from": "repo", "to": "svc", "label": "err"},
    {"from": "svc", "to": "h", "label": "err"},
    {"from": "h", "to": "main", "label": "err"}
  ],
  "steps": [
    {"nodes": ["repo"], "text": "Repository tidak menemukan data dan mengembalikan `ErrNotFound` (pesan: not found)."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "not found"}, "text": "Service membungkusnya: `fmt.Errorf(\"service get product %d: %w\", id, err)`."},
    {"nodes": ["h"], "edges": ["svc>h"], "token": {"edge": "svc>h", "label": "2 lapis"}, "text": "Handler membungkus lagi dengan `handler: %w`."},
    {"nodes": ["main"], "edges": ["h>main"], "token": {"edge": "h>main", "label": "3 lapis"}, "text": "Pesannya menjadi handler: service get product 7: not found. `ErrNotFound` masih ada di lapis paling dalam."}
  ]
}
```

### `errors.Is` membuka bungkus satu per satu

```anim
{
  "title": "errors.Is(err, ErrNotFound) memeriksa setiap lapis sampai ketemu",
  "layout": "flow",
  "nodes": [
    {"id": "l1", "label": "handler: …", "sub": "lapis luar"},
    {"id": "l2", "label": "service get product 7: …", "sub": "lapis tengah"},
    {"id": "l3", "label": "`ErrNotFound`", "sub": "error asli"}
  ],
  "edges": [
    {"from": "l1", "to": "l2", "label": "Unwrap"},
    {"from": "l2", "to": "l3", "label": "Unwrap"}
  ],
  "steps": [
    {"nodes": ["l1"], "text": "Lapis luar sama dengan `ErrNotFound`? Tidak. Buka satu lapis."},
    {"nodes": ["l2"], "edges": ["l1>l2"], "token": {"edge": "l1>l2", "label": "cek"}, "text": "Lapis tengah sama dengan `ErrNotFound`? Tidak. Buka lagi."},
    {"nodes": ["l3"], "edges": ["l2>l3"], "token": {"edge": "l2>l3", "label": "cek"}, "text": "Lapis terdalam adalah `ErrNotFound`. `errors.Is` menjawab `true`."},
    {"nodes": ["l1", "l2", "l3"], "text": "Kalau dibungkus dengan `%v`, rantainya putus di lapis tengah, dan jawabannya `false`."}
  ]
}
```

### `%w` atau `%v`?

```go
func serviceGetV(id int) error {
	if err := repoFind(id); err != nil {
		return fmt.Errorf("service get product %d: %v", id, err)
	}
	return nil
}

errV := serviceGetV(7)
fmt.Println(errV)
fmt.Println(errors.Is(errV, ErrNotFound))
```

Output:

```
service get product 7: not found
false
```

Pesannya sama persis, tapi `%v` hanya menyalin **teksnya**. Error aslinya hilang, jadi `errors.Is` tidak bisa menemukannya. Pakai `%w` kalau pemanggil mungkin perlu mengenali error aslinya (hampir selalu, di dalam project sendiri).

## Tipe error sendiri dan `errors.As`

**Kegunaan:** error yang membawa **data tambahan**, bukan cuma pesan. Contohnya error validasi yang menyimpan nama field yang salah, supaya handler bisa menjawab `{"field": "price", "message": "..."}`.

```go
type ValidationError struct {
	Field   string
	Message string
}

func (e *ValidationError) Error() string {
	return e.Field + ": " + e.Message
}

func validasi(nama string, harga int) error {
	if nama == "" {
		return &ValidationError{Field: "name", Message: "wajib diisi"}
	}
	if harga <= 0 {
		return &ValidationError{Field: "price", Message: "harus lebih dari 0"}
	}
	return nil
}

func simpan(nama string, harga int) error {
	if err := validasi(nama, harga); err != nil {
		return fmt.Errorf("simpan produk: %w", err)
	}
	return nil
}

func main() {
	err := simpan("Kopi", 0)
	fmt.Println(err)

	var ve *ValidationError
	if errors.As(err, &ve) {
		fmt.Println("field:", ve.Field)
		fmt.Println("pesan:", ve.Message)
	}

	err = simpan("Kopi", 25000)
	fmt.Println(err, errors.As(err, &ve))
}
```

Output:

```
simpan produk: price: harus lebih dari 0
field: price
pesan: harus lebih dari 0
<nil> false
```

- Tipe apa pun yang punya method `Error() string` adalah error.
- `errors.As(err, &ve)` membuka bungkus satu per satu, mencari error bertipe `*ValidationError`. Kalau ketemu, `ve` diisi dan hasilnya `true`.
- Perhatikan `&ve`: `errors.As` butuh alamat variabel supaya bisa mengisinya.

| Pakai | Untuk bertanya |
| --- | --- |
| `errors.Is(err, ErrNotFound)` | "apakah ini error **yang itu**?" (sentinel) |
| `errors.As(err, &ve)` | "apakah ini error **bertipe itu**? kalau ya, berikan datanya" |

Go 1.26 menambah bentuk yang lebih pendek, `errors.AsType`, tanpa perlu menyiapkan variabel dulu:

```go
err := fmt.Errorf("simpan produk: %w",
	&ValidationError{Field: "price", Message: "harus lebih dari 0"})

if ve, ok := errors.AsType[*ValidationError](err); ok {
	fmt.Println("field:", ve.Field)
}
```

Output:

```
field: price
```

Di Gin, middleware error terpusat memakai `errors.Is` dan `errors.As` persis seperti ini untuk memilih status HTTP: [Gin Error Handling](#gin--error-handling).

## Menggabungkan beberapa error: `errors.Join`

**Kegunaan:** validasi yang mengumpulkan **semua** kesalahan input sekaligus, bukan berhenti di yang pertama.

```go
var ErrNameRequired = errors.New("name wajib diisi")
var ErrPriceInvalid = errors.New("price harus > 0")

func main() {
	var errs []error
	errs = append(errs, ErrNameRequired)
	errs = append(errs, ErrPriceInvalid)
	err := errors.Join(errs...)
	fmt.Println(err)
	fmt.Println(errors.Is(err, ErrPriceInvalid))
	fmt.Println(errors.Join() == nil)
}
```

Output:

```
name wajib diisi
price harus > 0
true
true
```

`errors.Join` menyambung pesan dengan baris baru, dan `errors.Is` tetap menemukan setiap error di dalamnya. Tanpa error sama sekali, hasilnya `nil`.

## Jebakan: pointer `nil` yang tidak sama dengan `nil`

**Kegunaan:** menghindari bug "fungsi berhasil tapi `err != nil`", yang sering muncul saat memakai tipe error sendiri.

```go
type MyErr struct{}

func (*MyErr) Error() string { return "my error" }

func cekSalah(ok bool) error {
	var e *MyErr
	if !ok {
		e = &MyErr{}
	}
	return e
}

func cekBenar(ok bool) error {
	if !ok {
		return &MyErr{}
	}
	return nil
}

func main() {
	fmt.Println(cekSalah(true) == nil)
	fmt.Println(cekBenar(true) == nil)
}
```

Output:

```
false
true
```

`cekSalah` mengembalikan pointer `*MyErr` yang isinya `nil`. Tapi begitu dimasukkan ke interface `error`, nilainya membawa tipe (`*MyErr`), jadi interface itu **tidak** `nil`. Aturannya sederhana: saat berhasil, tulis `return nil` secara langsung, jangan mengembalikan variabel pointer error.

## `panic` dan `recover`

**Kegunaan:** `panic` untuk kesalahan yang membuat program tidak mungkin lanjut (bug, konfigurasi wajib tidak ada saat start). `recover` untuk menjaga satu request yang panic supaya tidak mematikan seluruh server. Middleware `Recovery()` di Gin bekerja dengan cara ini.

```go
func main() {
	fmt.Println("mulai")
	defer fmt.Println("defer tetap jalan")
	angka := []int{1, 2, 3}
	i := 5
	fmt.Println(angka[i])
	fmt.Println("tidak pernah dicetak")
}
```

Output:

```
mulai
defer tetap jalan
panic: runtime error: index out of range [5] with length 3
```

Setelah itu Go mencetak stack trace dan program keluar dengan status 2. Panic menghentikan fungsi, menjalankan semua `defer` yang sudah terdaftar, lalu naik ke pemanggilnya, terus sampai program mati, **kecuali** ada `recover`.

```go
func aman(f func()) (err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("panic ditangkap: %v", r)
		}
	}()
	f()
	return nil
}

func main() {
	err := aman(func() {
		var m map[string]int
		m["x"] = 1
	})
	fmt.Println(err)

	err = aman(func() {
		panic(errors.New("config wajib ada"))
	})
	fmt.Println(err)

	err = aman(func() {})
	fmt.Println(err)
	fmt.Println("program tetap jalan")
}
```

Output:

```
panic ditangkap: assignment to entry in nil map
panic ditangkap: config wajib ada
<nil>
program tetap jalan
```

- `recover()` hanya bekerja di dalam fungsi yang dipanggil `defer`. Kalau tidak sedang panic, hasilnya `nil`.
- Di sini hasil bernama `(err error)` dipakai: fungsi `defer` mengubah `err` setelah panic, dan nilai itulah yang dikembalikan.

```anim
{
  "title": "Panic di dalam f() ditangkap oleh defer + recover di aman()",
  "layout": "flow",
  "nodes": [
    {"id": "f", "label": "`f()`", "sub": "menulis ke map nil"},
    {"id": "d", "label": "`defer` di `aman`", "sub": "`recover()`"},
    {"id": "m", "label": "`main`", "sub": "menerima err"}
  ],
  "edges": [
    {"from": "f", "to": "d", "label": "panic"},
    {"from": "d", "to": "m", "label": "`return err`"}
  ],
  "steps": [
    {"nodes": ["f"], "text": "`f()` menulis ke map `nil` dan panic: assignment to entry in nil map."},
    {"nodes": ["d"], "edges": ["f>d"], "token": {"edge": "f>d", "label": "panic"}, "text": "`f()` berhenti. Go menjalankan `defer` milik `aman()` sebelum naik lebih jauh."},
    {"nodes": ["d"], "text": "`recover()` mengambil nilai panic-nya, dan panic berhenti di sini. `err` diisi panic ditangkap: …"},
    {"nodes": ["m"], "edges": ["d>m"], "token": {"edge": "d>m", "label": "err"}, "text": "`aman()` kembali normal dengan `err`. `main` mencetaknya dan program tetap jalan."}
  ]
}
```

Untuk kegagalan biasa (input salah, data tidak ada, database mati), **selalu kembalikan `error`**, jangan `panic`. Panic adalah tanda bug atau keadaan yang tidak bisa diperbaiki.

## Aturan praktis

1. Fungsi yang bisa gagal mengembalikan `error` sebagai hasil terakhir.
2. Cek `err` segera: `if err != nil { return ... }`.
3. Tambah keterangan saat meneruskan: `fmt.Errorf("simpan produk: %w", err)`.
4. Beri nama error yang perlu dikenali: `var ErrNotFound = errors.New(...)`.
5. Kenali dengan `errors.Is` (sentinel) dan `errors.As` / `errors.AsType` (tipe). Jangan membandingkan pesan.
6. Tangani error **sekali** saja: catat ke log **atau** kembalikan, jangan dua-duanya di setiap lapis.
7. `panic` hanya untuk bug dan kegagalan saat start; `recover` hanya di tepi program (middleware).

Halaman berikutnya: memecah kode ke beberapa folder dengan [Package & Module](#dasar-go--package-module).
