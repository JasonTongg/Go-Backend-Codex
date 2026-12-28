Validator di dalam Gin sudah menyediakan banyak aturan siap pakai. Semuanya ditulis di tag `binding`, dengan nama yang sama persis seperti di dokumentasi validator. Bab ini berisi aturan yang paling sering dipakai di API, dikelompokkan menurut kegunaannya. Tidak perlu dihafal: pakai bab ini sebagai kamus, buka saat butuh. Daftar lengkapnya ada di [dokumentasi validator](https://pkg.go.dev/github.com/go-playground/validator/v10).

Semua tabel hasil di bab ini diukur lewat Gin v1.12.0 dengan validator v10.30.1 (versi yang ikut terpasang bersama Gin), memakai request sungguhan ke router.

## Cara membaca tabel di bab ini

**Kegunaan:** mencoba aturan baru dengan cepat. Pasang struct-nya ke handler kecil ini, kirim beberapa body, dan lihat aturan mana yang gagal.

Setiap contoh dipasang ke salah satu handler berikut:

```go
package main

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// fieldTags: field yang gagal → nama aturannya (dari bab Pengantar & Setup).
func fieldTags(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fe.Field()] = fe.Tag()
	}
	return out
}

func reply(c *gin.Context, err error) {
	if err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, gin.H{"ok": true})
}

// checkJSON membaca body JSON ke T, checkQuery membaca query string ke T.
func checkJSON[T any](c *gin.Context) {
	var req T
	reply(c, c.ShouldBindJSON(&req))
}

func checkQuery[T any](c *gin.Context) {
	var req T
	reply(c, c.ShouldBindQuery(&req))
}

func main() {
	router := gin.Default()
	router.POST("/register", checkJSON[RegisterRequest])
	router.Run(":8080")
}
```

Contoh dengan `RegisterRequest` dari bab Pengantar:

| Body | Status | Hasil |
| --- | --- | --- |
| `{"name":"Jason","email":"jason@mail.com","age":25,"password":"rahasia123"}` | 200 | lolos |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"Age":"gte","Email":"email","Name":"min","Password":"min"}` |

Kolom **Hasil** berisi isi `errors`: nama field Go dan aturan pertama yang gagal di field itu. Pesan yang bisa dibaca user dibuat di [bab Error Handling](#gin-validation--error-handling).

## Wajib dan opsional

**Kegunaan:** menentukan field mana yang harus dikirim client (nama, email, password) dan mana yang boleh dikosongkan (nickname, nomor HP kedua, catatan).

"Kosong" di sini artinya **zero value**, yaitu nilai bawaan Go kalau field tidak diisi: `""` untuk string, `0` untuk angka, `false` untuk bool, `nil` untuk pointer, slice, dan map.

| Aturan | Arti |
| --- | --- |
| `required` | wajib diisi, zero value ditolak |
| `omitempty` | kalau kosong, lewati semua aturan sesudahnya |
| `isdefault` | kebalikan `required`: harus kosong |
| `-` | field ini tidak dicek sama sekali (lihat [bab Tag binding & Sumber Data](#gin-validation--binding-sumber)) |

```go
type ProfileRequest struct {
	Name     string `json:"name"     binding:"required"`
	Nickname string `json:"nickname" binding:"omitempty,min=3"`
	Stock    int    `json:"stock"    binding:"required"`
	Active   bool   `json:"active"   binding:"required"`
	Role     string `json:"role"     binding:"isdefault"` // diisi server, bukan client
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"name":"Budi","stock":5,"active":true}` | 200 | lolos |
| `{"name":"","nickname":"ab","stock":0,"active":false}` | 422 | `{"Active":"required","Name":"required","Nickname":"min","Stock":"required"}` |
| `{"name":"Budi","nickname":"","stock":5,"active":true}` | 200 | lolos (`nickname` kosong dilewati) |
| `{"name":"Budi","stock":5,"active":true,"role":"admin"}` | 422 | `{"Role":"isdefault"}` |
| `{"name":"   ","stock":5,"active":true}` | 200 | lolos (spasi dianggap sudah diisi) |

Tiga hal yang sering bikin bingung, dilihat dari tabel:

- **`required` pada angka menolak `0`, dan pada bool menolak `false`.** Padahal stok `0` atau produk nonaktif (`false`) bisa jadi nilai yang sah.
- **Di JSON, "tidak dikirim" dan "dikirim nol" hasilnya sama.** `{"stock":0}` dan `{}` sama-sama membuat `Stock` bernilai `0`, jadi validator tidak bisa membedakannya.
- **`required` tidak membuang spasi.** `"   "` dianggap sudah diisi. Kalau spasi harus ditolak, rapikan dulu dengan `strings.TrimSpace` atau buat aturan sendiri ([bab Aturan Sendiri](#gin-validation--custom)).

Solusi untuk dua poin pertama: pakai **pointer**. Field pointer bernilai `nil` kalau tidak dikirim, dan menunjuk ke `0`/`false` kalau dikirim dengan nilai itu:

```go
type StockRequest struct {
	Stock  *int  `json:"stock"  binding:"required,gte=0"` // 0 boleh, tidak dikirim ditolak
	Active *bool `json:"active" binding:"required"`       // false boleh
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"stock":0,"active":false}` | 200 | lolos |
| `{}` | 422 | `{"Active":"required","Stock":"required"}` |
| `{"stock":-1,"active":true}` | 422 | `{"Stock":"gte"}` |

Aturan `omitnil` dan `omitzero`, serta cara memakai pointer di endpoint PATCH, dibahas di [bab Opsional, Pointer & PATCH](#gin-validation--opsional-patch).

## Panjang dan ukuran: `min`, `max`, `len`

**Kegunaan:** batas panjang nama dan password, harga minimal, jumlah tag atau foto per produk, kode yang panjangnya tetap (SKU, kode pos, OTP).

Arti ketiga aturan ini tergantung tipe field-nya:

| Tipe field | `min=3` berarti |
| --- | --- |
| `string` | minimal 3 **karakter** (bukan byte: `"é"` dihitung 1) |
| angka | nilainya minimal 3 |
| slice, array, map | isinya minimal 3 item |

```go
type ProductRequest struct {
	Name  string   `json:"name"  binding:"min=3,max=50"` // 3-50 karakter
	Price int      `json:"price" binding:"min=1000"`     // minimal 1000
	Tags  []string `json:"tags"  binding:"min=1,max=5"`  // 1-5 item
	SKU   string   `json:"sku"   binding:"len=8"`        // tepat 8 karakter
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"name":"Kopi","price":15000,"tags":["minuman"],"sku":"KOPI0001"}` | 200 | lolos |
| `{"name":"Kopé","price":1000,"tags":["a"],"sku":"KOPIKOPI"}` | 200 | lolos (`Kopé` dihitung 4 karakter) |
| `{"name":"Té","price":500,"tags":[],"sku":"K1"}` | 422 | `{"Name":"min","Price":"min","SKU":"len","Tags":"min"}` |
| `{"name":"Kopi","price":15000,"sku":"KOPI0001"}` | 422 | `{"Tags":"min"}` |
| `{"name":"Kopi","price":15000,"tags":["a","b","c","d","e","f"],"sku":"KOPI0001"}` | 422 | `{"Tags":"max"}` |

Baris keempat: `tags` tidak dikirim, jadi slice-nya `nil` dengan 0 item, dan gagal di `min=1`. Untuk slice, `min=1` sudah cukup sebagai pengganti `required`.

## Membandingkan angka: `gt`, `gte`, `lt`, `lte`, `eq`, `ne`

**Kegunaan:** nominal transfer harus positif, diskon di bawah 100%, ongkir tidak boleh minus, versi API harus tepat, username tertentu dilarang.

| Aturan | Arti | Contoh |
| --- | --- | --- |
| `gt` / `gte` | lebih besar / lebih besar atau sama dengan | `gt=0`, `gte=0` |
| `lt` / `lte` | lebih kecil / lebih kecil atau sama dengan | `lt=1`, `lte=50000000` |
| `eq` / `ne` | sama dengan / tidak sama dengan | `eq=2`, `ne=admin` |

```go
type TransferRequest struct {
	Amount   int     `json:"amount"   binding:"gt=0,lte=50000000"`
	Fee      int     `json:"fee"      binding:"gte=0"`
	Discount float64 `json:"discount" binding:"gte=0,lt=1"`
	Version  int     `json:"version"  binding:"eq=2"`
	ToUser   string  `json:"to_user"  binding:"ne=admin"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"amount":150000,"fee":0,"discount":0.1,"version":2,"to_user":"budi"}` | 200 | lolos |
| `{"amount":0,"fee":-1,"discount":1,"version":1,"to_user":"admin"}` | 422 | `{"Amount":"gt","Discount":"lt","Fee":"gte","ToUser":"ne","Version":"eq"}` |
| `{"amount":50000001,"version":2}` | 422 | `{"Amount":"lte"}` |

`gt=0` lebih tepat daripada `required` untuk nominal: pesannya jelas soal "harus lebih dari 0", dan angka minus juga ikut ditolak. Untuk `string`, `eq` dan `ne` membandingkan teksnya.

## Pilihan nilai: `oneof`, `oneofci`

**Kegunaan:** status pesanan, metode pembayaran, kolom sort, filter warna, atau peran user yang nilainya hanya boleh dari daftar tertentu.

| Aturan | Arti | Contoh |
| --- | --- | --- |
| `oneof` | harus salah satu dari daftar (dipisah spasi) | `oneof=pending paid cancelled` |
| `oneofci` | seperti `oneof`, huruf besar dan kecil dianggap sama | `oneofci=red green blue` |
| `oneof='a b' c` | nilai yang mengandung spasi ditulis dengan tanda kutip satu | `oneof='new york' jakarta` |
| `ne=x,ne=y` | bukan salah satu dari daftar | `ne=root,ne=admin` |

```go
type OrderFilter struct {
	Status   string `form:"status"   binding:"omitempty,oneof=pending paid cancelled"`
	Color    string `form:"color"    binding:"omitempty,oneofci=red green blue"`
	City     string `form:"city"     binding:"omitempty,oneof='new york' jakarta"`
	Username string `form:"username" binding:"omitempty,ne=root,ne=admin"`
}

// router.GET("/orders", checkQuery[OrderFilter])
```

| URL | Status | Hasil |
| --- | --- | --- |
| `/orders?status=paid&color=RED&city=new+york&username=budi` | 200 | lolos |
| `/orders?status=shipped&color=purple&city=bandung&username=root` | 422 | `{"City":"oneof","Color":"oneofci","Status":"oneof","Username":"ne"}` |
| `/orders?username=admin` | 422 | `{"Username":"ne"}` |
| `/orders?city=new` | 422 | `{"City":"oneof"}` |

- `color=RED` lolos `oneofci`, tapi dengan `oneof` biasa akan gagal.
- `new+york` di URL berarti `new york` (tanda `+` adalah spasi), dan cocok dengan `'new york'`. `new` saja tidak cocok.

**Jebakan versi:** dokumentasi validator terbaru punya aturan `noneof` (kebalikan `oneof`). Aturan ini **belum ada** di validator v10.30.1 yang dibawa Gin v1.12.0. Memakainya membuat panic `Undefined validation function 'noneof' on field 'Username'` (500 dengan `gin.Recovery()`). Pakai `ne=root,ne=admin` seperti contoh di atas.

## Format teks: `email`, `url`, `uuid`, `e164`, `datetime`, dan lainnya

**Kegunaan:** form kontak dan profil: email, website, nomor HP, ID dari client, tanggal lahir, kode pos, username.

```go
type ContactRequest struct {
	Email      string `json:"email"       binding:"required,email"`
	Website    string `json:"website"     binding:"omitempty,url"`
	Phone      string `json:"phone"       binding:"omitempty,e164"`
	UserID     string `json:"user_id"     binding:"required,uuid4"`
	BirthDate  string `json:"birth_date"  binding:"omitempty,datetime=2006-01-02"`
	PostalCode string `json:"postal_code" binding:"omitempty,numeric,len=5"`
	Username   string `json:"username"    binding:"omitempty,alphanum"`
}
```

| Aturan | Arti |
| --- | --- |
| `email` | alamat email |
| `url` | URL lengkap dengan skema (`https://`, `ftp://`, ...) |
| `e164` | nomor telepon internasional: wajib `+` dan kode negara |
| `uuid` / `uuid4` | UUID versi apa saja / hanya versi 4 |
| `datetime=layout` | teks tanggal sesuai layout Go, misalnya `2006-01-02` |
| `numeric` | angka, boleh minus dan desimal |
| `alphanum` | hanya huruf dan angka ASCII |

| Body | Status | Hasil |
| --- | --- | --- |
| `{"email":"budi@mail.com","website":"https://budi.dev","phone":"+628123456789","user_id":"550e8400-e29b-41d4-a716-446655440000","birth_date":"1999-12-31","postal_code":"10110","username":"budi99"}` | 200 | lolos |
| `{"email":"budi@","website":"budi.dev","phone":"08123456789","user_id":"42","birth_date":"31-12-1999","postal_code":"1011a","username":"budi_99"}` | 422 | `{"BirthDate":"datetime","Email":"email","Phone":"e164","PostalCode":"numeric","UserID":"uuid4","Username":"alphanum","Website":"url"}` |
| `{"email":"budi@mail.com","user_id":"01890a5d-ac96-774b-bcce-b302099a8057","postal_code":"101100"}` | 422 | `{"PostalCode":"len","UserID":"uuid4"}` |

Dari tabel ini:

- `08123456789` gagal di `e164`. Nomor lokal harus diubah dulu ke format `+62...`, atau pakai aturan sendiri.
- `budi.dev` gagal di `url` karena tidak ada `https://`.
- UUID versi 7 (`01890a5d-...-774b-...`) ditolak `uuid4`. Kalau client boleh mengirim UUID versi apa saja, pakai `uuid`. Aturan `uuid7` belum ada di v10.30.1.
- `_` di `budi_99` bukan huruf atau angka, jadi gagal di `alphanum`.

### `number` vs `numeric`

Keduanya untuk **string** yang isinya angka (misalnya kode pos atau nomor rekening yang dikirim sebagai teks):

```go
type NumberCheck struct {
	Number  string `json:"number"  binding:"omitempty,number"`
	Numeric string `json:"numeric" binding:"omitempty,numeric"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"number":"123","numeric":"123"}` | 200 | lolos |
| `{"number":"-1","numeric":"-1.5"}` | 422 | `{"Number":"number"}` |
| `{"number":"1.5","numeric":"1,5"}` | 422 | `{"Number":"number","Numeric":"numeric"}` |

**Gampangnya:** `number` hanya digit 0-9. `numeric` boleh ada minus dan titik desimal, tapi koma tidak.

### `url` vs `http_url`

```go
type URLCheck struct {
	URL     string `json:"url"      binding:"omitempty,url"`
	HTTPURL string `json:"http_url" binding:"omitempty,http_url"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"url":"https://example.com/a?b=1","http_url":"https://example.com"}` | 200 | lolos |
| `{"url":"ftp://files.example.com","http_url":"ftp://files.example.com"}` | 422 | `{"HTTPURL":"http_url"}` |
| `{"url":"example.com","http_url":"example.com"}` | 422 | `{"HTTPURL":"http_url","URL":"url"}` |

Untuk link website atau webhook, pakai `http_url`: hanya `http://` dan `https://` yang diterima.

### Format lain yang sering dipakai

Setiap baris di tabel ini diuji dengan satu field bertipe `string` (kecuali `longitude`, bertipe `float64`) dan aturan `omitempty,<aturan>`:

| Aturan | Contoh yang lolos | Contoh yang gagal |
| --- | --- | --- |
| `alpha` | `Budi` | `Budi1` |
| `boolean` | `true` | `ya` |
| `json` | `{"a":1}` | `{a:1}` |
| `ip` | `10.0.0.1` | `10.0.0.256` |
| `hostname_port` | `localhost:8080` | `localhost` |
| `iso4217` (kode mata uang) | `IDR` | `RP` |
| `iso3166_1_alpha2` (kode negara) | `ID` | `IDN` |
| `latitude` | `-6.2088` | `-91` |
| `longitude` (`float64`) | `106.8456` | `181` |
| `hexcolor` | `#ff0000` | `red` |
| `semver` | `1.2.3` | `v1.2` |
| `timezone` | `Asia/Jakarta` | `Jakarta` |
| `base64` | `aGFsbw==` | `halo!` |
| `ulid` | `01ARZ3NDEKTSV4RRFFQ69G5FAV` | `123` |

## Membandingkan dengan field lain: `eqfield`, `nefield`, `gtfield`, ...

**Kegunaan:** konfirmasi password harus sama, password baru harus beda dari yang lama, tanggal checkout setelah checkin, harga maksimal tidak lebih kecil dari harga minimal.

| Aturan | Arti |
| --- | --- |
| `eqfield=F` / `nefield=F` | sama / tidak sama dengan field `F` |
| `gtfield=F` / `gtefield=F` | lebih besar / lebih besar atau sama dengan field `F` |
| `ltfield=F` / `ltefield=F` | lebih kecil / lebih kecil atau sama dengan field `F` |

**Penting:** `F` adalah **nama field Go** (`NewPassword`), bukan nama JSON (`new_password`).

```go
type ChangePasswordRequest struct {
	OldPassword string `json:"old_password" binding:"required"`
	NewPassword string `json:"new_password" binding:"required,min=8,nefield=OldPassword"`
	Confirm     string `json:"confirm"      binding:"required,eqfield=NewPassword"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"old_password":"lama12345","new_password":"baru12345","confirm":"baru12345"}` | 200 | lolos |
| `{"old_password":"lama12345","new_password":"lama12345","confirm":"lama1234"}` | 422 | `{"Confirm":"eqfield","NewPassword":"nefield"}` |

Kalau yang ditulis nama JSON, aturannya **selalu gagal** tanpa panic:

```go
type WrongConfirm struct {
	NewPassword string `json:"new_password" binding:"required"`
	Confirm     string `json:"confirm"      binding:"required,eqfield=new_password"` // salah
}
```

Body `{"new_password":"baru12345","confirm":"baru12345"}` (keduanya sama) tetap dibalas 422 `{"Confirm":"eqfield"}`, karena field bernama `new_password` tidak ada di struct Go.

Contoh dengan query string, untuk filter rentang harga:

```go
type PriceFilter struct {
	MinPrice int `form:"min_price" binding:"omitempty,gte=0"`
	MaxPrice int `form:"max_price" binding:"omitempty,gtefield=MinPrice"`
}
```

| URL | Status | Hasil |
| --- | --- | --- |
| `/prices?min_price=10000&max_price=50000` | 200 | lolos |
| `/prices?min_price=50000&max_price=10000` | 422 | `{"MaxPrice":"gtefield"}` |
| `/prices?min_price=50000` | 200 | lolos (`max_price` kosong dilewati `omitempty`) |

### Tanggal

Untuk `time.Time`, aturan `gt`, `gte`, `lt`, `lte` yang ditulis **tanpa angka** dibandingkan dengan **waktu sekarang**. `gt` artinya "harus di masa depan".

```go
type BookingRequest struct {
	CheckIn  time.Time `json:"check_in"  binding:"required,gt"`              // di masa depan
	CheckOut time.Time `json:"check_out" binding:"required,gtfield=CheckIn"` // setelah CheckIn
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"check_in":"2030-01-10T14:00:00Z","check_out":"2030-01-12T12:00:00Z"}` | 200 | lolos |
| `{"check_in":"2030-01-10T14:00:00Z","check_out":"2030-01-10T14:00:00Z"}` | 422 | `{"CheckOut":"gtfield"}` |
| `{"check_in":"2020-01-10T14:00:00Z","check_out":"2020-01-12T12:00:00Z"}` | 422 | `{"CheckIn":"gt"}` |
| `{"check_in":"2030-01-10","check_out":"2030-01-12"}` | 400 | `parsing time "2030-01-10" as "2006-01-02T15:04:05Z07:00": cannot parse "" as "T"` |

Baris terakhir dibalas 400: `time.Time` di body JSON harus berformat RFC 3339 lengkap (`2030-01-10T14:00:00Z`). Kalau client hanya mengirim tanggal, terima sebagai `string` dengan aturan `datetime=2006-01-02`, lalu ubah sendiri dengan `time.Parse`.

## Wajib dengan syarat: `required_if`, `required_without`, ...

**Kegunaan:** form pembayaran (nomor kartu hanya wajib kalau bayar pakai kartu), kontak (minimal salah satu dari HP atau email), alamat (jalan wajib kalau kota diisi), kupon dan diskon manual yang tidak boleh dipakai bersamaan.

| Aturan | Wajib diisi kalau |
| --- | --- |
| `required_if=F nilai` | field `F` bernilai `nilai` |
| `required_unless=F nilai` | field `F` **tidak** bernilai `nilai` |
| `required_with=F` | field `F` diisi |
| `required_with_all=F G` | field `F` dan `G` sama-sama diisi |
| `required_without=F` | field `F` kosong |
| `required_without_all=F G` | field `F` dan `G` sama-sama kosong |
| `excluded_if`, `excluded_unless`, `excluded_with`, `excluded_without`, ... | kebalikannya: field ini **harus kosong** pada kondisi yang sama |

Yang ditulis setelah `=` juga nama field Go. Ingat juga bahwa di JSON, field yang tidak dikirim bernilai kosong (zero value), jadi "diisi" artinya "bukan `""`, `0`, `false`, atau `nil`".

```go
type PaymentRequest struct {
	Method     string `json:"method"      binding:"required,oneof=card transfer cash"`
	CardNumber string `json:"card_number" binding:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `json:"bank_code"   binding:"required_if=Method transfer"`
	Change     int    `json:"change"      binding:"excluded_unless=Method cash"` // kembalian hanya untuk tunai
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"method":"card","card_number":"4111111111111111"}` | 200 | lolos |
| `{"method":"card"}` | 422 | `{"CardNumber":"required_if"}` |
| `{"method":"card","card_number":"1234"}` | 422 | `{"CardNumber":"credit_card"}` |
| `{"method":"transfer"}` | 422 | `{"BankCode":"required_if"}` |
| `{"method":"transfer","bank_code":"BCA","change":5000}` | 422 | `{"Change":"excluded_unless"}` |
| `{"method":"cash","change":5000}` | 200 | lolos |

`required_if=Method card,omitempty,credit_card` dibaca: "wajib kalau `Method` = `card`; kalau kosong, berhenti di sini; kalau diisi, harus nomor kartu yang valid". Tanpa `omitempty`, `credit_card` juga dicek saat `Method` = `transfer` dan `CardNumber` kosong, lalu gagal.

```go
type ContactEither struct {
	Phone string `json:"phone" binding:"required_without=Email,omitempty,e164"`
	Email string `json:"email" binding:"required_without=Phone,omitempty,email"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"phone":"+628123456789"}` | 200 | lolos |
| `{"email":"budi@mail.com"}` | 200 | lolos |
| `{}` | 422 | `{"Email":"required_without","Phone":"required_without"}` |
| `{"email":"budi@"}` | 422 | `{"Email":"email"}` |

```go
type ShippingRequest struct {
	City      string  `json:"city"`
	Street    string  `json:"street"     binding:"required_with=City"`
	Lat       float64 `json:"lat"`
	Lng       float64 `json:"lng"`
	PlaceName string  `json:"place_name" binding:"required_with_all=Lat Lng"`
	Coupon    string  `json:"coupon"`
	Discount  int     `json:"discount"   binding:"excluded_with=Coupon"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{}` | 200 | lolos |
| `{"city":"Bandung"}` | 422 | `{"Street":"required_with"}` |
| `{"city":"Bandung","street":"Jl. Asia Afrika 1"}` | 200 | lolos |
| `{"lat":-6.9}` | 200 | lolos (`lng` masih kosong) |
| `{"lat":-6.9,"lng":107.6}` | 422 | `{"PlaceName":"required_with_all"}` |
| `{"coupon":"HEMAT","discount":10}` | 422 | `{"Discount":"excluded_with"}` |

**Jebakan angka nol:** koordinat `0` atau diskon `0` dianggap "tidak diisi". Kalau `0` adalah nilai yang sah, pakai pointer (`*float64`) supaya "tidak dikirim" (`nil`) bisa dibedakan dari `0`.

## Isi teks: `contains`, `startswith`, `lowercase`, ...

**Kegunaan:** kode voucher harus huruf besar dengan awalan tertentu, slug URL huruf kecil, nama file harus `.pdf`, password wajib ada angka, judul tidak boleh berisi tag HTML.

| Aturan | Arti |
| --- | --- |
| `contains=x` / `excludes=x` | mengandung / tidak mengandung teks `x` |
| `containsany=xyz` / `excludesall=xyz` | mengandung salah satu / tidak mengandung satu pun karakter dari `xyz` |
| `startswith=x` / `endswith=x` | diawali / diakhiri `x` |
| `lowercase` / `uppercase` | semua huruf kecil / semua huruf besar |

```go
type VoucherRequest struct {
	Code     string `json:"code"     binding:"required,uppercase,startswith=PROMO"`
	Slug     string `json:"slug"     binding:"omitempty,lowercase,excludes=--"`
	Filename string `json:"filename" binding:"omitempty,endswith=.pdf"`
	Password string `json:"password" binding:"required,min=8,containsany=0123456789"`
	Title    string `json:"title"    binding:"omitempty,contains=Promo,excludesall=<>"`
}
```

| Body | Status | Hasil |
| --- | --- | --- |
| `{"code":"PROMO2026","slug":"promo-akhir-tahun","filename":"syarat.pdf","password":"rahasia123","title":"Promo Akhir Tahun"}` | 200 | lolos |
| `{"code":"promo2026","slug":"Promo-Akhir","filename":"syarat.docx","password":"rahasiasekali"}` | 422 | `{"Code":"uppercase","Filename":"endswith","Password":"containsany","Slug":"lowercase"}` |
| `{"code":"DISKON2026","slug":"promo--akhir","password":"rahasia123","title":"Diskon"}` | 422 | `{"Code":"startswith","Slug":"excludes","Title":"contains"}` |
| `{"code":"PROMO2026","password":"rahasia123","title":"Promo <b>besar</b>"}` | 422 | `{"Title":"excludesall"}` |

`containsany=0123456789` adalah cara sederhana untuk "minimal ada satu angka". Untuk aturan password yang lebih rumit (huruf besar, simbol, dan seterusnya), buat aturan sendiri.

## Koleksi: `min`, `max`, `unique`

**Kegunaan:** keranjang belanja minimal 1 item dan maksimal 20, produk yang sama tidak boleh muncul dua kali, kupon tidak boleh dobel.

| Aturan | Arti |
| --- | --- |
| `min=1` / `max=20` | jumlah item minimal / maksimal |
| `unique` | tidak boleh ada isi yang kembar |
| `unique=F` | untuk slice berisi struct: nilai field `F` tidak boleh kembar |

```go
type CheckoutRequest struct {
	Items   []Item   `json:"items"   binding:"required,min=1,max=20,unique=ProductID"`
	Coupons []string `json:"coupons" binding:"omitempty,max=3,unique"`
}
```

`Item` adalah struct dari bab Pengantar (`ProductID` bertipe `string` dengan `required`, `Qty` dengan `gte=1,lte=100`).

| Body | Status | Hasil |
| --- | --- | --- |
| `{"items":[{"product_id":"KOPI-01","qty":2},{"product_id":"TEH-01","qty":1}],"coupons":["HEMAT","ONGKIR"]}` | 200 | lolos |
| `{"items":[{"product_id":"KOPI-01","qty":2},{"product_id":"KOPI-01","qty":1}],"coupons":["HEMAT","HEMAT"]}` | 422 | `{"Coupons":"unique","Items":"unique"}` |
| `{"items":[]}` | 422 | `{"Items":"min"}` |
| `{}` | 422 | `{"Items":"required"}` |
| `{"items":[{"product_id":"","qty":500}]}` | 200 | **lolos** |

Baris terakhir penting: `product_id` kosong dan `qty` 500 seharusnya gagal di aturan `Item`, tapi lolos. Aturan di **dalam** setiap item hanya dicek kalau ada `dive` di tag slice-nya (`binding:"required,min=1,max=50,dive"` seperti `CreateOrderRequest`). Ini berbeda dengan field bertipe struct biasa, yang isinya dicek otomatis tanpa `dive`. Penjelasan lengkapnya ada di [bab Slice, Map & Struct Bertingkat](#gin-validation--nested).

## Yang tidak ada

**Kegunaan:** tahu kapan harus membuat aturan sendiri, sebelum menghabiskan waktu mencari aturan yang memang tidak ada.

| Kebutuhan | Kenapa tidak ada | Gantinya |
| --- | --- | --- |
| regex (pola teks) | regex sering memakai `,` dan `\|`, yang bentrok dengan cara menulis tag | aturan sendiri |
| `noneof`, `uuid7` | baru ada di validator setelah v10.30.1 | `ne=a,ne=b`, `uuid`, atau aturan sendiri |
| cek ke database ("email sudah terdaftar") | validator hanya melihat isi struct | cek di service setelah validasi |
| nomor HP lokal (`08...`) | `e164` hanya menerima format `+62...` | aturan sendiri |

Cara membuat aturan sendiri dan mendaftarkannya ke validator Gin ada di [bab Aturan Sendiri](#gin-validation--custom).

## Ringkasan

| Kebutuhan | Aturan |
| --- | --- |
| wajib / boleh kosong | `required` / `omitempty` |
| `0` atau `false` boleh, tapi wajib dikirim | pointer + `required` |
| panjang teks, nilai angka, jumlah item | `min`, `max`, `len` |
| perbandingan angka | `gt`, `gte`, `lt`, `lte`, `eq`, `ne` |
| pilihan dari daftar | `oneof`, `oneofci` |
| format | `email`, `http_url`, `e164`, `uuid`, `datetime=...`, `numeric` |
| dibanding field lain | `eqfield`, `nefield`, `gtfield`, `gtefield` (nama field Go) |
| wajib dengan syarat | `required_if`, `required_with`, `required_without`, `excluded_*` |
| isi teks | `contains`, `startswith`, `endswith`, `lowercase`, `excludesall` |
| koleksi | `min=1`, `max`, `unique`, `unique=Field`, `dive` |
