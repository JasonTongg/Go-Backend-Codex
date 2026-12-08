Tag ditulis per field, jadi setiap tag hanya melihat satu field (atau membandingkan dengan satu field lain). Validasi level struct dipakai untuk dua keadaan di mana tag tidak cukup:

- **Aturan yang melibatkan beberapa field sekaligus.** Contohnya "tanggal akhir harus setelah tanggal mulai, dan selisihnya tidak boleh lebih dari `MaxDays` hari".
- **Struct yang tidak bisa kita beri tag**, karena berasal dari library lain.

Di akhir bab ada juga cara menangani tipe "pembungkus" seperti `sql.NullString`.

## RegisterStructValidation: aturan untuk satu struct

Caranya: tulis satu fungsi yang menerima seluruh struct, cek apa saja yang perlu, lalu laporkan kesalahan dengan `ReportError`.

```go
type DateRange struct {
	Start time.Time
	End   time.Time
	MaxDays int
}

func dateRangeRule(sl validator.StructLevel) {
	r := sl.Current().Interface().(DateRange)

	if !r.End.After(r.Start) {
		sl.ReportError(r.End, "End", "End", "after_start", "")
	}
	if r.MaxDays > 0 && r.End.Sub(r.Start) > time.Duration(r.MaxDays)*24*time.Hour {
		sl.ReportError(r.End, "End", "End", "max_days", strconv.Itoa(r.MaxDays))
	}
}

validate.RegisterStructValidation(dateRangeRule, DateRange{})
```

Cara kerja contoh di atas:

1. `sl.Current().Interface().(DateRange)` mengambil struct yang sedang dicek, sebagai `DateRange` biasa.
2. Kalau `End` tidak setelah `Start`, laporkan error dengan kode `after_start`.
3. Kalau `MaxDays` diisi dan rentangnya lebih dari `MaxDays` hari, laporkan error dengan kode `max_days`.
4. `RegisterStructValidation(dateRangeRule, DateRange{})` artinya "jalankan `dateRangeRule` setiap kali ada struct `DateRange` yang dicek".

Hal yang perlu diketahui:

- **Kapan fungsinya jalan:** **setelah** tag di field-field struct itu selesai dicek. Fungsi ini jalan setiap kali struct `DateRange` dicek, termasuk saat `DateRange` menjadi field atau isi slice di struct lain.
- **Satu fungsi untuk beberapa tipe:** boleh, `RegisterStructValidation(fn, A{}, B{})`.
- **Mengakses struct lain:**
  - `sl.Current()`: struct yang sedang dicek
  - `sl.Top()`: struct paling luar
  - `sl.Parent()`: struct yang berisi struct ini

### ReportError: melaporkan kesalahan

```go
sl.ReportError(field interface{}, fieldName, structFieldName, tag, param string)
```

| Argumen | Isinya | Nanti muncul di |
| --- | --- | --- |
| `field` | nilai field yang salah | `fe.Value()` |
| `fieldName` | nama untuk frontend, misalnya nama JSON | `fe.Field()`, `fe.Namespace()` |
| `structFieldName` | nama field Go | `fe.StructField()` |
| `tag` | kode aturan, bebas ditulis apa saja (tidak perlu didaftarkan) | `fe.Tag()` |
| `param` | parameter tambahan, kalau ada | `fe.Param()` |

Error dari `ReportError` masuk ke `ValidationErrors` yang sama dengan error dari tag biasa. Jadi cara menanganinya juga sama persis (lihat bab Error Handling).

## Contoh: minimal salah satu harus diisi

Form kontak di mana user boleh mengisi email saja, telepon saja, atau keduanya. Tapi tidak boleh dua-duanya kosong.

```go
type ContactForm struct {
	Email string `json:"email" validate:"omitempty,email"`
	Phone string `json:"phone" validate:"omitempty,e164"`
}

validate.RegisterStructValidation(func(sl validator.StructLevel) {
	c := sl.Current().Interface().(ContactForm)
	if c.Email == "" && c.Phone == "" {
		sl.ReportError(c.Email, "email", "Email", "email_or_phone", "")
		sl.ReportError(c.Phone, "phone", "Phone", "email_or_phone", "")
	}
}, ContactForm{})
```

Kalau keduanya kosong, error dilaporkan di kedua field. Dengan begitu frontend bisa menampilkan pesan merah di bawah input email dan telepon.

Untuk kasus sederhana seperti ini, tag `required_without` juga bisa dipakai (lihat bab Tag Bawaan). Validasi level struct lebih jelas kalau aturannya rumit atau melibatkan lebih dari dua field.

## Memberi aturan ke struct milik package lain (jarang dipakai)

Kadang kita perlu mengecek struct dari package lain, yang kodenya tidak bisa kita ubah untuk ditambah tag. `RegisterStructValidationMapRules` memberi aturan dari luar, ditulis sebagai map `nama field → tag`:

```go
validate.RegisterStructValidationMapRules(map[string]string{
	"Name":  "required,max=100",
	"Email": "required,email",
}, thirdparty.Customer{})
```

Hasilnya sama seperti kalau field `Name` dan `Email` di `thirdparty.Customer` diberi tag `validate:"..."`.

## Custom type: tipe pembungkus

Beberapa tipe sebenarnya adalah struct yang **membungkus** nilai biasa. Contohnya:

- `sql.NullString`: string yang bisa bernilai NULL dari database. Isinya `String` (teksnya) dan `Valid` (`false` kalau NULL).
- `decimal.Decimal`: angka desimal yang presisi, sering dipakai untuk uang.

Karena tipenya struct, tag seperti `required,min=3` tidak bisa langsung dipakai. Validator tidak tahu bahwa yang perlu dicek adalah teks di dalamnya.

`RegisterCustomTypeFunc` menyelesaikan ini. Kita memberi fungsi yang **membuka bungkusnya** dan mengembalikan nilai biasa. Nilai biasa itulah yang lalu dicek dengan tag.

```go
validate.RegisterCustomTypeFunc(func(v reflect.Value) interface{} {
	if valuer, ok := v.Interface().(driver.Valuer); ok {
		val, err := valuer.Value()
		if err == nil {
			return val // string, int64, float64, ... atau nil kalau NULL
		}
	}
	return nil
}, sql.NullString{}, sql.NullInt64{}, sql.NullFloat64{}, sql.NullTime{})

type Profile struct {
	Nickname sql.NullString `validate:"required,min=3"`
}
```

Penjelasan: tipe `sql.Null*` punya method `Value()` (dari interface `driver.Valuer`) yang mengembalikan nilai biasa di dalamnya, atau `nil` kalau NULL. Fungsi di atas memakai method itu.

Hasilnya:

- `NullString{Valid: false}` (NULL) → jadi `nil` → gagal `required`.
- `NullString{String: "ab", Valid: true}` → jadi `"ab"` → gagal `min`, karena kurang dari 3 huruf.

Contoh lain untuk `decimal.Decimal` (library shopspring), diubah menjadi `float64` supaya bisa dicek dengan `gt=0`:

```go
validate.RegisterCustomTypeFunc(func(v reflect.Value) interface{} {
	d := v.Interface().(decimal.Decimal)
	f, _ := d.Float64()
	return f
}, decimal.Decimal{})

type Product struct {
	Price decimal.Decimal `validate:"gt=0"`
}
```

## Kapan pakai yang mana

| Kebutuhan | Pakai |
| --- | --- |
| Gabungan tag yang sering diulang | `RegisterAlias` |
| Aturan baru untuk satu field (format, regex) | `RegisterValidation` |
| Membandingkan dua field | tag `eqfield`, `gtfield`, ... atau `RegisterValidation` + `GetStructFieldOK2` |
| Aturan yang melibatkan banyak field | `RegisterStructValidation` |
| Struct dari package lain | `RegisterStructValidationMapRules` |
| Tipe pembungkus (`sql.Null*`, decimal, UUID) | `RegisterCustomTypeFunc` |
