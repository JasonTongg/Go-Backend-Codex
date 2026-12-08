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

## Koleksi (slice, array, map)

| Tag | Arti |
| --- | --- |
| `dive` | Cek setiap isi slice, array, atau map dengan tag-tag sesudahnya |
| `keys` ... `endkeys` | Tag di antara keduanya berlaku untuk **key** map |
| `unique` | Tidak boleh ada isi yang kembar. Untuk slice berisi struct: `unique=Email` |

Penjelasan lengkapnya ada di bab Slice, Map & Nested Struct.

## Struct (jarang dipakai)

| Tag | Arti |
| --- | --- |
| `structonly` | Hanya jalankan validasi level struct, lewati tag di field-field di dalamnya |
| `nostructlevel` | Jalankan tag di field-field, lewati validasi level struct |

Validasi level struct dibahas di bab Struct Level & Custom Type.

## Yang tidak ada: tag `regexp`

Tidak ada tag untuk regex (pola teks). Alasannya, regex sering memakai koma dan pipe (`|`), dan keduanya bentrok dengan cara menulis tag. Jadi kalau butuh regex, buat aturan sendiri (custom validation, dibahas di bab Alias & Custom Validation).
