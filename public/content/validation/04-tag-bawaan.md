Validator sudah menyediakan banyak aturan siap pakai, disebut **tag bawaan**. Bab ini berisi tag yang paling sering dipakai, dikelompokkan menurut kegunaannya. Tidak perlu dihafal: pakai bab ini sebagai kamus, buka saat butuh. Daftar lengkapnya ada di [dokumentasi package](https://pkg.go.dev/github.com/go-playground/validator/v10).

## Wajib dan opsional

Menentukan apakah field boleh kosong. Ingat, "kosong" di sini artinya **zero value**, yaitu nilai bawaan Go kalau field tidak diisi (`""`, `0`, `false`, `nil`).

| Tag | Arti |
| --- | --- |
| `required` | Wajib diisi (tidak boleh zero value) |
| `omitempty` | Kalau kosong, lewati semua tag sesudahnya |
| `omitnil` | Lewati kalau nilainya `nil` |
| `omitzero` | Lewati kalau zero value, termasuk pointer yang menunjuk ke zero value |
| `isdefault` | Kebalikan `required`: harus kosong (zero value) |
| `-` | Field ini tidak dicek sama sekali |

Contoh pemakaian dari tabel di atas:

```go
type UpdateUser struct {
	ID       int      `validate:"required"`        // wajib diisi, 0 ditolak
	Nickname string   `validate:"omitempty,min=3"` // boleh kosong; kalau diisi min 3
	Bio      *string  `validate:"omitnil,min=3"`   // nil dilewati; "" tetap dicek
	Tags     []string `validate:"omitzero,min=1"`  // nil dan [] dilewati
	Role     string   `validate:"isdefault"`       // harus kosong (diisi server)
	Note     string   `validate:"-"`               // tidak dicek sama sekali
}
```

## Membandingkan nilai

Untuk aturan seperti "minimal 3", "maksimal 100", atau "harus salah satu dari daftar ini".

| Tag | Arti | Contoh |
| --- | --- | --- |
| `eq` / `ne` | sama dengan / tidak sama dengan | `eq=1`, `ne=admin` |
| `gt` / `gte` | lebih besar / lebih besar atau sama dengan | `gt=0`, `gte=17` |
| `lt` / `lte` | lebih kecil / lebih kecil atau sama dengan | `lt=100`, `lte=60` |
| `min` / `max` | batas bawah / batas atas (untuk string dan slice: panjangnya) | `min=3,max=50` |
| `len` | panjang (atau nilai) harus tepat sekian | `len=16` |
| `oneof` | harus salah satu dari daftar (dipisah spasi) | `oneof=pending paid cancelled` |
| `oneofci` | seperti `oneof`, tapi huruf besar dan kecil dianggap sama | `oneofci=red green` |
| `noneof` | tidak boleh salah satu dari daftar | `noneof=root admin` |
| `eq_ignore_case` / `ne_ignore_case` | sama / tidak sama, huruf besar dan kecil dianggap sama | `eq_ignore_case=yes` |

Contoh pemakaian dari tabel di atas:

```go
// semua baris di bawah hasilnya <nil> (lolos)
validate.Var(1, "eq=1")                              // tepat 1
validate.Var("budi", "ne=admin")                     // bukan "admin"
validate.Var(5000, "gt=0")                           // lebih dari 0
validate.Var(17, "gte=17")                           // 17 atau lebih
validate.Var(99, "lt=100")                           // kurang dari 100
validate.Var(60, "lte=60")                           // 60 atau kurang
validate.Var("Laptop", "min=3,max=50")               // panjang 3 sampai 50
validate.Var("ABCD1234EFGH5678", "len=16")           // tepat 16 karakter
validate.Var("paid", "oneof=pending paid cancelled") // ada di daftar
validate.Var("RED", "oneofci=red green")             // huruf besar juga lolos
validate.Var("budi", "noneof=root admin")            // bukan root atau admin
validate.Var("YES", "eq_ignore_case=yes")            // sama dengan "yes"
validate.Var("Yes", "ne_ignore_case=no")             // bukan "no" atau "NO"
```

Khusus `time.Time` (tanggal dan jam): `gt`, `gte`, `lt`, `lte` yang ditulis **tanpa angka** dibandingkan dengan **waktu sekarang**. Contohnya `gt` artinya "harus di masa depan".

## Membandingkan dengan field lain

Untuk aturan yang melibatkan dua field. Contohnya "konfirmasi password harus sama dengan password" atau "tanggal checkout harus setelah tanggal checkin".

**Penting:** yang ditulis setelah `=` adalah **nama field Go** (misalnya `Password`), bukan nama JSON (`password`).

| Tag | Arti | Contoh |
| --- | --- | --- |
| `eqfield` / `nefield` | sama / tidak sama dengan field lain | `eqfield=Password` |
| `gtfield` / `gtefield` | lebih besar (atau sama dengan) field lain | `gtfield=StartDate` |
| `ltfield` / `ltefield` | lebih kecil (atau sama dengan) field lain | `ltefield=MaxPrice` |
| `eqcsfield`, `necsfield`, `gtcsfield`, ... | sama seperti di atas, tapi field pembandingnya ada di struct lain (*cross struct*) | `eqcsfield=Parent.ID` |
| `fieldcontains` / `fieldexcludes` | mengandung / tidak mengandung nilai field lain | `fieldexcludes=Username` |

```go
type Booking struct {
	CheckIn  time.Time `validate:"required,gt"`               // di masa depan
	CheckOut time.Time `validate:"required,gtfield=CheckIn"`
	Password string    `validate:"required,min=8,nefield=Email"`
	Email    string    `validate:"required,email"`
}

// tag lain dari tabel
type ChangePassword struct {
	Username string
	Password string `validate:"required,fieldexcludes=Username"` // tidak memuat username
	Confirm  string `validate:"eqfield=Password"`                // sama dengan Password
}

type PriceFilter struct {
	MinPrice int `validate:"ltefield=MaxPrice"` // tidak lebih dari MaxPrice
	MaxPrice int `validate:"gtefield=MinPrice"` // tidak kurang dari MinPrice
}

type Promo struct {
	Price      int
	PromoPrice int `validate:"ltfield=Price"` // harus lebih murah dari Price
}

type Merchant struct {
	Domain string
	Email  string `validate:"fieldcontains=Domain"` // email memuat domain toko
}

// cross struct: pembandingnya ada di struct lain (Invoice)
type Invoice struct {
	UserID int
	PaidAt time.Time
}

type Order struct {
	UserID     int       `validate:"eqcsfield=Invoice.UserID"` // pemesan = pembayar
	ApproverID int       `validate:"necsfield=Invoice.UserID"` // penyetuju bukan pembayar
	ShippedAt  time.Time `validate:"gtcsfield=Invoice.PaidAt"` // dikirim setelah dibayar
	Invoice    Invoice
}
```

Arti contoh di atas:

- `CheckIn` harus di masa depan.
- `CheckOut` harus setelah `CheckIn`.
- `Password` minimal 8 huruf dan tidak boleh sama dengan `Email`.

## Wajib dengan syarat

Kadang sebuah field hanya wajib dalam keadaan tertentu. Contohnya di form pembayaran: nomor kartu hanya wajib kalau user memilih bayar pakai kartu.

| Tag | Wajib diisi kalau | Contoh |
| --- | --- | --- |
| `required_if` | field lain bernilai tertentu | `required_if=Method card` |
| `required_unless` | field lain **tidak** bernilai tertentu | `required_unless=Type guest` |
| `required_with` | ada salah satu field yang disebut sudah terisi | `required_with=Street City` |
| `required_with_all` | semua field yang disebut sudah terisi | `required_with_all=Lat Lng` |
| `required_without` | ada salah satu field yang disebut masih kosong | `required_without=Phone` |
| `required_without_all` | semua field yang disebut masih kosong | `required_without_all=Phone Email` |
| `excluded_if`, `excluded_unless`, `excluded_with`, `excluded_without` ... | kebalikannya: field ini **harus kosong** pada kondisi yang sama | `excluded_with=CouponCode` |

`required_if` bisa diberi beberapa pasangan sekaligus. Contohnya `required_if=Country ID Type company` artinya wajib kalau Country=ID **dan** Type=company.

```go
type Payment struct {
	Method     string `validate:"required,oneof=card transfer cash"`
	CardNumber string `validate:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `validate:"required_if=Method transfer"`
}

type Contact struct {
	Phone string `validate:"required_without=Email,omitempty,e164"`
	Email string `validate:"required_without=Phone,omitempty,email"`
}

// tag lain dari tabel
type Checkout struct {
	Type       string `validate:"required,oneof=guest member"`
	MemberID   string `validate:"required_unless=Type guest"`  // wajib kecuali Type = guest
	Points     int    `validate:"excluded_unless=Type member"` // harus 0 kecuali member
	Street     string `validate:"required_with=City"`          // wajib kalau City diisi
	City       string
	Lat        float64
	Lng        float64
	PlaceName  string `validate:"required_with_all=Lat Lng"` // wajib kalau Lat dan Lng diisi
	Phone      string
	Email      string
	Address    string `validate:"required_without_all=Phone Email"` // wajib kalau Phone dan Email kosong
	Newsletter bool   `validate:"excluded_without=Email"`           // harus false kalau Email kosong
	Method     string
	CardNumber string `validate:"excluded_if=Method cash"` // harus kosong kalau bayar tunai
	CouponCode string
	Discount   int `validate:"excluded_with=CouponCode"` // harus 0 kalau pakai kupon
}
```

Arti contoh di atas:

- `Payment`: kalau `Method` = `card`, `CardNumber` wajib diisi dan harus berformat nomor kartu kredit. Kalau `Method` = `transfer`, `BankCode` wajib diisi.
- `Contact`: minimal salah satu dari `Phone` atau `Email` harus diisi. Kalau `Phone` kosong, `Email` wajib. Kalau `Email` kosong, `Phone` wajib.

## String (teks)

Beberapa istilah di tabel ini:

- **ASCII**: huruf Latin biasa (a-z, A-Z), angka, dan tanda baca standar. Huruf seperti `é` atau huruf Jepang bukan ASCII.
- **unicode**: semua huruf dari semua bahasa, termasuk yang bukan ASCII.
- **rune**: satu karakter di Go.

| Tag | Arti |
| --- | --- |
| `alpha`, `alphanum` | hanya huruf ASCII / hanya huruf dan angka ASCII |
| `alphaunicode`, `alphanumunicode` | huruf (dan angka), termasuk huruf unicode |
| `alphaspace`, `alphanumspace` | seperti `alpha` / `alphanum`, ditambah boleh spasi |
| `ascii`, `printascii`, `multibyte` | hanya ASCII / hanya ASCII yang bisa dicetak / ada karakter multibyte (karakter non-ASCII) |
| `lowercase`, `uppercase` | semua huruf kecil / semua huruf besar |
| `contains=x`, `containsany=xyz`, `containsrune=x` | mengandung teks `x` / mengandung salah satu karakter dari `xyz` / mengandung karakter `x` |
| `excludes=x`, `excludesall=xyz`, `excludesrune=x` | kebalikannya: tidak mengandung |
| `startswith=x`, `endswith=x` | diawali / diakhiri `x` |
| `startsnotwith=x`, `endsnotwith=x` | tidak diawali / tidak diakhiri `x` |
| `number` | angka bulat tanpa tanda: `"123"` lolos, `"-1"` dan `"1.5"` gagal |
| `numeric` | angka, boleh pakai tanda minus dan desimal: `"-1.5"` lolos |
| `boolean` | bisa dibaca oleh `strconv.ParseBool`: `true`, `false`, `1`, `0`, `t`, `f` |
| `hexadecimal`, `base64`, `base64url` | format encoding (cara menulis data dalam bentuk teks) |
| `json`, `jwt` | isinya JSON yang valid / bentuknya seperti token JWT |
| `html` | berupa tag HTML: `<b>x</b>` lolos, `x` gagal |
| `datetime=layout` | sesuai format tanggal `time.Parse`: `datetime=2006-01-02` |
| `timezone` | nama zona waktu: `Asia/Jakarta` |
| `uuid`, `uuid4`, `uuid7`, `ulid` | format ID |
| `semver`, `cron` | nomor versi seperti `1.2.3` / jadwal format cron |

Contoh pemakaian dari tabel di atas:

```go
// semua baris di bawah hasilnya <nil> (lolos)
validate.Var("Budi", "alpha")                                 // huruf ASCII saja
validate.Var("Budi123", "alphanum")                           // huruf dan angka
validate.Var("José", "alphaunicode")                          // boleh huruf é
validate.Var("José2", "alphanumunicode")                      // huruf unicode dan angka
validate.Var("Budi Santoso", "alphaspace")                    // huruf dan spasi
validate.Var("Jalan Mawar 12", "alphanumspace")               // huruf, angka, spasi
validate.Var("Halo!", "ascii")                                // ASCII saja
validate.Var("Halo!", "printascii")                           // ASCII yang bisa dicetak
validate.Var("José", "multibyte")                             // ada karakter non-ASCII (é)
validate.Var("budi", "lowercase")                             // huruf kecil semua
validate.Var("IDR", "uppercase")                              // huruf besar semua
validate.Var("kopi susu", "contains=kopi")                    // memuat teks "kopi"
validate.Var("kopi-susu", "containsany=-_")                   // memuat - atau _
validate.Var("budi@mail.com", "containsrune=@")               // memuat karakter @
validate.Var("kopi susu", "excludes=teh")                     // tidak memuat "teh"
validate.Var("budi_01", "excludesall=!#$")                    // tanpa ! # $
validate.Var("budi", "excludesrune=@")                        // tanpa karakter @
validate.Var("INV-001", "startswith=INV-")                    // diawali INV-
validate.Var("logo.png", "endswith=.png")                     // diakhiri .png
validate.Var("budi", "startsnotwith=_")                       // tidak diawali _
validate.Var("budi", "endsnotwith=.")                         // tidak diakhiri titik
validate.Var("123", "number")                                 // digit saja
validate.Var("-1.5", "numeric")                               // boleh minus dan desimal
validate.Var("true", "boolean")                               // bisa dibaca strconv.ParseBool
validate.Var("ff00aa", "hexadecimal")                         // angka heksadesimal
validate.Var("aGFsbw==", "base64")                            // "halo" dalam base64
validate.Var("aGFsbw==", "base64url")                         // base64 versi aman untuk URL
validate.Var(`{"id":1}`, "json")                              // JSON valid
validate.Var("aaa.bbb.ccc", "jwt")                            // tiga bagian dipisah titik
validate.Var("<b>x</b>", "html")                              // ada tag HTML
validate.Var("2026-01-31", "datetime=2006-01-02")             // tanggal sesuai layout
validate.Var("Asia/Jakarta", "timezone")                      // nama zona waktu
validate.Var("550e8400-e29b-41d4-a716-446655440000", "uuid")  // UUID versi apa saja
validate.Var("550e8400-e29b-41d4-a716-446655440000", "uuid4") // UUID versi 4
validate.Var("01890a5d-ac96-774b-bcce-b302099a8057", "uuid7") // UUID versi 7
validate.Var("01ARZ3NDEKTSV4RRFFQ69G5FAV", "ulid")            // ULID, 26 karakter
validate.Var("1.2.3", "semver")                               // nomor versi
validate.Var("*/5 * * * *", "cron")                           // setiap 5 menit
```

Perbedaan `number` dan `numeric` sering tertukar. Gampangnya: `number` hanya digit 0-9, `numeric` boleh ada minus dan titik desimal.

## Jaringan dan web

| Tag | Contoh yang lolos |
| --- | --- |
| `email` | `budi@example.com` |
| `url` | `https://example.com/a?b=1` (wajib ada skema seperti `https://`; `example.com` saja gagal) |
| `http_url`, `https_url` | hanya yang diawali `http://`/`https://` |
| `uri` | URI, termasuk path yang diawali `/` (misalnya `/a/b`). `a/b` tanpa `/` di depan ditolak |
| `hostname`, `fqdn` | `api.example.com` |
| `hostname_port` | `localhost:8080` |
| `port` | `8080` |
| `ip`, `ipv4`, `ipv6` | `10.0.0.1`, `::1` |
| `cidr`, `cidrv4`, `cidrv6` | `10.0.0.0/8` (rentang alamat IP) |
| `mac` | `00:1A:2B:3C:4D:5E` (alamat MAC perangkat jaringan) |
| `e164` | `+628123456789` (format nomor telepon internasional: wajib `+` dan kode negara) |

Contoh pemakaian dari tabel di atas:

```go
// semua baris di bawah hasilnya <nil> (lolos)
validate.Var("budi@example.com", "email")        // alamat email
validate.Var("https://example.com/a?b=1", "url") // URL lengkap dengan skema
validate.Var("http://example.com", "http_url")   // diawali http:// atau https://
validate.Var("https://example.com", "https_url") // hanya https://
validate.Var("/a/b", "uri")                      // path yang diawali /
validate.Var("api.example.com", "hostname")      // nama host
validate.Var("api.example.com", "fqdn")          // nama domain lengkap
validate.Var("localhost:8080", "hostname_port")  // host:port
validate.Var(8080, "port")                       // angka 1 sampai 65535 (tipe int, bukan string)
validate.Var("10.0.0.1", "ip")                   // IPv4 atau IPv6
validate.Var("10.0.0.1", "ipv4")                 // IPv4 saja
validate.Var("::1", "ipv6")                      // IPv6 saja
validate.Var("10.0.0.0/8", "cidr")               // rentang IPv4 atau IPv6
validate.Var("10.0.0.0/8", "cidrv4")             // rentang IPv4 saja
validate.Var("2001:db8::/32", "cidrv6")          // rentang IPv6 saja
validate.Var("00:1A:2B:3C:4D:5E", "mac")         // alamat MAC
validate.Var("+628123456789", "e164")            // nomor telepon internasional

// dua baris ini gagal
validate.Var("example.com", "url")  // gagal: tanpa skema https://
validate.Var("08123456789", "e164") // gagal: harus +62...
```

**Jebakan:** nomor telepon seperti `08123456789` gagal di `e164`. Harus diubah dulu ke format `+62...`.

## Format lain

| Tag | Arti |
| --- | --- |
| `latitude`, `longitude` | koordinat lokasi |
| `iso3166_1_alpha2`, `iso3166_1_alpha3` | kode negara: `ID`, `IDN` |
| `iso4217` | kode mata uang: `IDR` |
| `bcp47_language_tag` | kode bahasa: `id-ID` |
| `postcode_iso3166_alpha2=ID` | kode pos untuk negara tertentu |
| `credit_card`, `luhn_checksum` | nomor kartu |
| `hexcolor`, `rgb`, `rgba`, `hsl` | kode warna |
| `md5`, `sha256`, `sha512` | bentuk hash |
| `file`, `dir`, `filepath` | file / folder benar-benar ada di disk, atau path yang valid |
| `image`, `mimetype=...` | file gambar / file dengan tipe MIME tertentu |

Contoh pemakaian dari tabel di atas:

```go
// semua baris di bawah hasilnya <nil> (lolos)
validate.Var("-6.2088", "latitude")                 // garis lintang
validate.Var("106.8456", "longitude")               // garis bujur
validate.Var("ID", "iso3166_1_alpha2")              // kode negara 2 huruf
validate.Var("IDN", "iso3166_1_alpha3")             // kode negara 3 huruf
validate.Var("IDR", "iso4217")                      // kode mata uang
validate.Var("id-ID", "bcp47_language_tag")         // kode bahasa
validate.Var("10110", "postcode_iso3166_alpha2=ID") // kode pos Indonesia
validate.Var("4111111111111111", "credit_card")     // nomor kartu (contoh Visa)
validate.Var("79927398713", "luhn_checksum")        // lolos cek Luhn
validate.Var("#ff0000", "hexcolor")                 // warna hex
validate.Var("rgb(255,0,0)", "rgb")                 // warna rgb
validate.Var("rgba(255,0,0,0.5)", "rgba")           // warna rgba
validate.Var("hsl(0,100%,50%)", "hsl")              // warna hsl
validate.Var(strings.Repeat("a", 32), "md5")        // 32 karakter hex
validate.Var(strings.Repeat("a", 64), "sha256")     // 64 karakter hex
validate.Var(strings.Repeat("a", 128), "sha512")    // 128 karakter hex
validate.Var("uploads/logo.png", "filepath")        // path valid, file tidak harus sudah ada

// hasilnya tergantung isi disk saat program jalan
validate.Var("go.mod", "file")                         // lolos kalau file go.mod ada
validate.Var("uploads", "dir")                         // lolos kalau folder uploads ada
validate.Var("uploads/logo.png", "image")              // lolos kalau file ada dan berupa gambar
validate.Var("uploads/logo.png", "mimetype=image/png") // lolos kalau file ada dan berupa PNG
```

## Koleksi (slice, array, map)

| Tag | Arti |
| --- | --- |
| `dive` | Cek setiap isi slice, array, atau map dengan tag-tag sesudahnya |
| `keys` ... `endkeys` | Tag di antara keduanya berlaku untuk **key** map |
| `unique` | Tidak boleh ada isi yang kembar. Untuk slice berisi struct: `unique=Email` |

Contoh pemakaian dari tabel di atas:

```go
type User struct {
	Email string `validate:"required,email"`
}

type Product struct {
	Tags   []string       `validate:"dive,required,min=2"`            // setiap tag wajib, min 2 huruf
	Prices map[string]int `validate:"dive,keys,iso4217,endkeys,gt=0"` // key: kode mata uang, isi > 0
	SKUs   []string       `validate:"unique"`                         // tidak boleh ada yang kembar
	Owners []User         `validate:"unique=Email"`                   // Email setiap pemilik harus beda
}
```

Penjelasan lengkapnya ada di bab Slice, Map & Nested Struct.

## Struct (jarang dipakai)

| Tag | Arti |
| --- | --- |
| `structonly` | Hanya jalankan validasi level struct, lewati tag di field-field di dalamnya |
| `nostructlevel` | Lewati struct ini seluruhnya: tag di field-fieldnya dan validasi level struct tidak dijalankan |

Contoh pemakaian dari tabel di atas:

```go
type Address struct {
	City string `validate:"required"`
}

type Shipment struct {
	From Address `validate:"structonly"`    // hanya validasi level struct; tag City dilewati
	To   Address `validate:"nostructlevel"` // tag City dan validasi level struct dilewati
}
```

Validasi level struct dibahas di bab Struct Level & Custom Type.

## Yang tidak ada: tag `regexp`

Tidak ada tag untuk regex (pola teks). Alasannya, regex sering memakai koma dan pipe (`|`), dan keduanya bentrok dengan cara menulis tag. Jadi kalau butuh regex, buat aturan sendiri (custom validation, dibahas di bab Alias & Custom Validation).
