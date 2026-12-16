Tag bawaan sudah banyak, tapi kadang tetap tidak cukup. Contohnya aturan username "hanya huruf kecil, angka, dan garis bawah", atau kode OTP "tepat 6 digit". Ada tiga cara menambah aturan sendiri:

| Cara | Dipakai untuk | Dibahas di |
| --- | --- | --- |
| **Alias** | Memberi nama untuk gabungan tag yang sudah ada | bab ini |
| **Custom validation** | Membuat aturan baru untuk satu field | bab ini |
| **Validasi level struct** | Aturan yang melibatkan beberapa field sekaligus | bab Struct Level & Custom Type |

## Alias: memberi nama untuk gabungan tag

Kalau gabungan tag yang sama ditulis berulang-ulang di banyak struct, beri nama saja. Contohnya aturan password `required,min=8,max=72` dipakai di form daftar, ganti password, dan reset password. Daripada ditulis tiga kali, buat alias `password`:

```go
validate.RegisterAlias("password", "required,min=8,max=72")
validate.RegisterAlias("varchar", "required,max=255")
validate.RegisterAlias("color", "hexcolor|rgb|rgba")

type User struct {
	Name     string `validate:"varchar"`
	Password string `validate:"password"`
}
```

Sekarang `validate:"password"` sama artinya dengan `validate:"required,min=8,max=72"`. Kalau aturan password berubah, cukup ubah di satu tempat.

Kalau alias gagal, isi error-nya:

- `fe.Tag()`: nama alias, yaitu `password`
- `fe.ActualTag()`: tag asli di dalam alias yang gagal, misalnya `min`
- `fe.Param()`: parameter tag asli itu, misalnya `8`

**Jebakan:** kalau kamu memakai terjemahan pesan error, setiap alias perlu kalimat terjemahan sendiri. Tanpa itu, alias `password` yang kosong (gagal di `required`) keluar sebagai pesan teknis. Penjelasannya ada di bab Pesan Error & Terjemahan.

## Custom validation: membuat aturan baru

Custom validation adalah aturan buatan sendiri, berupa fungsi Go. Bentuk fungsinya selalu `func(fl validator.FieldLevel) bool`:

- `fl` berisi informasi tentang field yang sedang dicek, termasuk nilainya.
- Kembalikan `true` kalau valid, `false` kalau tidak.

Contoh aturan `username`: hanya huruf kecil, angka, dan `_`, panjang 3 sampai 20.

```go
var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func validUsername(fl validator.FieldLevel) bool {
	return usernameRe.MatchString(fl.Field().String())
}

validate.RegisterValidation("username", validUsername)

type SignUp struct {
	Username string `validate:"required,username"`
}
```

Langkahnya:

1. Tulis fungsinya (`validUsername`).
2. Daftarkan dengan nama tag (`RegisterValidation("username", ...)`).
3. Pakai nama itu di tag struct, sama seperti tag bawaan.

Aturan saat mendaftarkan:

- **Daftarkan saat setup**, sebelum validasi pertama. Kalau nama tag kosong, `RegisterValidation` mengembalikan `error`. Tapi kalau namanya mengandung `,` `|` `=` atau sama dengan tag khusus validator (`required`, `omitempty`, `dive`, `keys`, dan sejenisnya), `RegisterValidation` langsung **panic**, bukan mengembalikan error. Karena itu daftarkan saat program mulai, supaya kesalahan nama langsung ketahuan.
- **Nama tag tidak boleh mengandung `,`, `|`, atau `=`.** Juga tidak boleh sama dengan tag khusus (`required`, `omitempty`, `dive`, `keys`, ...). Tag bawaan lain, misalnya `email`, boleh ditimpa dengan fungsi sendiri.

**Jebakan soal nilai kosong:**

- Kalau nilainya `nil` (pointer, slice, atau map yang bernilai `nil`), fungsinya **tidak dipanggil** dan field langsung dianggap gagal. Solusinya tambahkan `omitempty`, atau daftarkan dengan argumen ketiga `true` supaya fungsinya tetap dipanggil: `RegisterValidation("x", fn, true)`.
- Kalau nilainya `""` atau `0`, fungsinya **tetap dipanggil**. Jadi kalau field-nya opsional, tambahkan `omitempty` supaya nilai kosong tidak ikut dicek.

### Informasi yang ada di `fl` (method FieldLevel)

| Method | Hasil |
| --- | --- |
| `Field()` | Nilai field yang dicek, dalam bentuk `reflect.Value`. Kalau field-nya pointer, sudah otomatis dibuka (yang didapat nilai yang ditunjuk) |
| `Param()` | Parameter tag sebagai `string`: `mytag=6` → `"6"` |
| `FieldName()` | Nama field (nama JSON kalau `RegisterTagNameFunc` dipasang) |
| `StructFieldName()` | Nama field Go |
| `GetTag()` | Nama tag yang sedang dijalankan |
| `Parent()` | Struct yang berisi field ini |
| `Top()` | Struct paling luar yang sedang dicek |
| `GetStructFieldOK2()` | Nilai field lain, yang namanya ditulis di `Param()` |
| `GetStructFieldOKAdvanced2(val, ns)` | (jarang dipakai) Nilai field lain berdasarkan jalur field `ns`, dimulai dari `val` |

Contoh aturan `notsame` yang memakai method-method di tabel ini:

```go
// tag: notsame=Username → nilainya tidak boleh sama dengan field Username
func notSame(fl validator.FieldLevel) bool {
	// info field yang sedang dicek, berguna untuk log saat debug
	log.Printf("field=%s go=%s tag=%s param=%s",
		fl.FieldName(), fl.StructFieldName(), fl.GetTag(), fl.Param())

	// tipe struct pembungkus field ini, dan struct paling luar
	log.Printf("parent=%s top=%s", fl.Parent().Type(), fl.Top().Type())

	// ambil field lain di struct yang sama, namanya dari Param()
	other, kind, _, ok := fl.GetStructFieldOK2()
	if !ok {
		// tidak ketemu: cari lagi mulai dari struct paling luar
		other, kind, _, ok = fl.GetStructFieldOKAdvanced2(fl.Top(), fl.Param())
	}
	if !ok || kind != reflect.String {
		return false // field lain tidak ditemukan atau bukan string
	}
	return fl.Field().String() != other.String()
}

validate.RegisterValidation("notsame", notSame)

type ChangePassword struct {
	Username    string `validate:"required,username"`
	NewPassword string `validate:"required,min=8,notsame=Username"` // password baru tidak boleh sama dengan username
}
```

### Membaca nilai dari `reflect.Value`

`reflect.Value` adalah "bungkus" yang bisa menampung nilai tipe apa saja. Untuk mengambil nilai aslinya, panggil method sesuai tipenya:

```go
fl.Field().String()        // string
fl.Field().Int()           // int, int8 ... int64
fl.Field().Uint()          // uint ...
fl.Field().Float()         // float32, float64
fl.Field().Bool()          // bool
fl.Field().Len()           // panjang string, slice, map
fl.Field().Interface()     // interface{}, lalu type assertion: .(time.Time)
fl.Field().Kind()          // reflect.String, reflect.Int, ...
```

**Hati-hati:**

- `.Int()`, `.Float()`, dan `.Bool()` akan **panic** kalau tipenya tidak cocok. Misalnya memanggil `.Int()` pada field string.
- `.String()` tidak panic, tapi kalau field-nya bukan string, hasilnya teks aneh seperti `<int Value>`.
- Kalau tag-mu bisa dipakai di beberapa tipe, cek `Kind()` dulu sebelum mengambil nilainya.

## Custom validation dengan parameter

Aturan sendiri juga bisa diberi parameter, seperti `min=3`. Contohnya `digits=6` artinya "harus tepat 6 digit angka". Parameternya diambil dengan `fl.Param()`, yang selalu berupa string, jadi perlu diubah ke angka dulu:

```go
// tag: digits=6 → tepat 6 digit angka
func digits(fl validator.FieldLevel) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		panic("digits: parameter harus angka") // salah tulis tag = bug, bukan input user
	}
	s := fl.Field().String()
	if len(s) != n {
		return false
	}
	for _, r := range s {
		if r < '0' || r > '9' {
			return false
		}
	}
	return true
}

validate.RegisterValidation("digits", digits)

type VerifyOTP struct {
	Code string `validate:"required,digits=6"`
	PIN  string `validate:"required,digits=4"`
}
```

Kenapa `panic` kalau parameternya bukan angka? Karena itu berarti tag-nya salah tulis di kode (misalnya `digits=abc`). Itu bug programmer, bukan input user yang salah.

Catatan performa (lanjutan): parameter diolah ulang **setiap kali** validasi jalan. Untuk `strconv.Atoi` ini tidak masalah. Tapi kalau pengolahannya berat (misalnya parameter berupa regex yang harus di-compile), simpan hasilnya di `sync.Map` (map yang aman dipakai dari banyak goroutine sekaligus), atau buat tag terpisah untuk setiap pola.

## Custom validation yang membandingkan dengan field lain

Contohnya: konfirmasi email harus sama dengan email, tapi huruf besar dan kecil dianggap sama (`Budi@Mail.com` = `budi@mail.com`). Parameternya diisi nama field lain, lalu nilai field itu diambil dengan `GetStructFieldOK2`:

```go
// tag: eqignorecase=Email
func eqIgnoreCase(fl validator.FieldLevel) bool {
	other, _, _, ok := fl.GetStructFieldOK2()
	if !ok {
		return false
	}
	return strings.EqualFold(fl.Field().String(), other.String())
}

validate.RegisterValidation("eqignorecase", eqIgnoreCase)

type ChangeEmail struct {
	Email        string `validate:"required,email"`
	ConfirmEmail string `validate:"required,eqignorecase=Email"`
}
```

`GetStructFieldOK2` mengembalikan empat nilai: `(value, kind, nullable, found)`. Yang penting di sini `value` (nilai field lain) dan `found`. Kalau `found = false`, artinya nama field di parameter salah tulis (misalnya `eqignorecase=Emial`).

## Dengan context (lanjutan, boleh dilewati dulu)

Kadang aturan butuh data dari request, misalnya daftar tenant (organisasi/pelanggan) yang boleh diakses user yang sedang login. Data seperti itu dibawa lewat `context.Context`. Daftarkan dengan `RegisterValidationCtx`, lalu validasi dengan `StructCtx`:

```go
validate.RegisterValidationCtx("allowedtenant", func(ctx context.Context, fl validator.FieldLevel) bool {
	tenants, _ := ctx.Value(tenantsKey).([]string)
	return slices.Contains(tenants, fl.Field().String())
})

err := validate.StructCtx(r.Context(), req)
```

**Jangan query database di dalam validator.** Alasannya:

- Validator dipanggil untuk setiap field, jadi bisa ada banyak query.
- Fungsi validator hanya bisa mengembalikan `true` atau `false`, tidak bisa mengembalikan error teknis. Kalau database mati, user malah melihat pesan "input tidak valid".

Pengecekan seperti "email sudah terdaftar" lebih tepat ditaruh di service, setelah validasi lolos.

**Gampangnya:** gabungan tag yang sering diulang pakai alias. Aturan baru untuk satu field pakai custom validation. Aturan yang butuh database taruh di service.
