Ada dua cara utama memanggil validator:

- `Var`: untuk mengecek **satu nilai**.
- `Struct`: untuk mengecek **semua field di sebuah struct**.

Keduanya mengembalikan `error`. Kalau datanya valid, error-nya `nil`.

## Var: mengecek satu nilai

`Var` menerima nilai yang mau dicek dan aturannya, ditulis sama seperti di tag:

```go
err := validate.Var("budi@example.com", "required,email")
err  = validate.Var(25, "gte=17,lte=60")
err  = validate.Var([]string{"go", "redis"}, "min=1,dive,required")
```

Ini berguna untuk nilai yang tidak ada di dalam struct, misalnya:

- **path parameter**: bagian dari alamat URL, misalnya `42` di `/users/42`
- **query string**: bagian setelah `?` di URL, misalnya `page=2` di `/products?page=2`
- nilai dari **environment variable** (pengaturan yang dibaca dari sistem saat program jalan)

Contoh mengecek id dari URL:

```go
id := r.PathValue("id")
if err := validate.Var(id, "required,uuid4"); err != nil {
	http.Error(w, "id tidak valid", http.StatusBadRequest)
	return
}
```

Error dari `Var` tidak punya nama field (di pesannya tertulis `Key: ''`), karena memang tidak ada struct. Jadi pesan untuk user ditulis sendiri, seperti `"id tidak valid"` di atas.

## VarWithValue: membandingkan dua nilai tanpa struct

Beberapa tag membandingkan satu nilai dengan nilai lain, misalnya `eqfield` (harus sama) atau `gtfield` (harus lebih besar). Biasanya dipakai di struct. Kalau kedua nilainya berupa variabel biasa (tidak di dalam struct), pakai `VarWithValue`:

```go
err := validate.VarWithValue(password, confirmPassword, "eqfield")
err  = validate.VarWithValue(endDate, startDate, "gtfield")
```

Urutan argumennya:

1. nilai yang dicek
2. nilai pembanding
3. aturannya

Jadi baris kedua artinya: `endDate` harus lebih besar (lebih akhir) dari `startDate`.

## Struct: mengecek seluruh struct

```go
type CreateOrder struct {
	CustomerID string  `validate:"required,uuid4"`
	Note       string  `validate:"omitempty,max=200"`
	Total      float64 `validate:"gt=0"`
	internal   string  // tidak diekspor: dilewati
	Debug      bool    // tanpa tag: dilewati
}

err := validate.Struct(order)  // boleh struct atau pointer ke struct
```

Field mana yang dicek dan mana yang dilewati:

- **Field tanpa tag `validate` tidak dicek.** Contohnya `Debug` di atas. Pengecualiannya field yang isinya struct lain, yang tetap ikut dicek (lihat bab Slice, Map & Nested Struct).
- **Field huruf kecil dilewati.** Di Go, field yang diawali huruf kecil (seperti `internal`) disebut *unexported*, artinya hanya bisa dipakai di dalam package-nya sendiri. Validator melewatinya, kecuali memakai option `WithPrivateFieldValidation()`.
- **`Struct(nil)` atau `Struct(5)` memberi jenis error yang berbeda.** Error-nya bukan `ValidationErrors` (daftar field yang salah), tapi `*validator.InvalidValidationError`. Ini tanda ada bug di kode kita sendiri (salah memanggil fungsi), bukan input user yang salah.

## Mengecek sebagian field saja

`validate.Struct` selalu mengecek **semua** field. Kadang itu tidak cocok, karena ada situasi di mana sebagian field memang belum diisi atau tidak perlu dicek. Untuk itu ada tiga fungsi:

| Fungsi | Artinya | Cocok untuk |
| --- | --- | --- |
| `StructPartial(s, "A", "B")` | cek **hanya** field yang disebut | daftar field yang dicek pendek |
| `StructExcept(s, "A", "B")` | cek **semua, kecuali** field yang disebut | daftar field yang dilewati pendek |
| `StructFiltered(s, fn)` | **kamu tentukan sendiri** lewat fungsi, field per field | aturannya berupa pola atau tergantung kondisi |

Semua contoh di bawah memakai struct ini:

```go
type Address struct {
	City    string `validate:"required"`
	ZipCode string `validate:"required,len=5"`
}

type User struct {
	Name     string  `validate:"required,min=3"`
	Email    string  `validate:"required,email"`
	Password string  `validate:"required,min=8"`
	Pickup   bool    // true = ambil sendiri di toko, alamat tidak perlu
	Address  Address
}

var validate = validator.New(validator.WithRequiredStructEnabled())

u := User{Name: "Jason", Email: "jason@mail.com", Password: "", Pickup: true}
```

Kalau dicek dengan `validate.Struct(u)` biasa, hasilnya:

```text
User.Password gagal di 'required'
User.Address.City gagal di 'required'
User.Address.ZipCode gagal di 'required'
```

### `StructPartial`: cek hanya field tertentu

**Contoh kasus:** form pendaftaran dibuat 2 langkah. Langkah 1 mengisi nama dan email, langkah 2 mengisi alamat. Saat user menekan "Lanjut" di langkah 1, yang perlu dicek hanya nama dan email. Password dan alamat memang belum diisi.

```go
// langkah 1: hanya Name dan Email
err := validate.StructPartial(u, "Name", "Email")
// lolos

// langkah 2: hanya alamat
err = validate.StructPartial(u, "Address.City", "Address.ZipCode")
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'
```

Field di dalam struct lain ditulis dengan titik: `"Address.City"`.

### `StructExcept`: cek semua, kecuali field tertentu

**Contoh kasus:** halaman "edit profil" memakai struct `User` yang sama dengan pendaftaran. Bedanya, saat edit profil user tidak wajib mengisi password (password diganti di halaman lain). Jadi semua dicek, kecuali `Password`.

```go
err := validate.StructExcept(u, "Password")
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'

err = validate.StructExcept(u, "Password", "Address.City", "Address.ZipCode")
// lolos
```

`StructPartial` dan `StructExcept` itu kebalikan: yang satu menyebut field yang **dicek**, yang satu menyebut field yang **dilewati**. Pilih yang daftarnya lebih pendek.

### `StructFiltered`: tentukan sendiri lewat fungsi

**Contoh kasus:** alamat hanya wajib kalau barangnya dikirim. Kalau user memilih "ambil di toko" (`Pickup: true`), semua field alamat dilewati. Aturannya bergantung kondisi, jadi tidak bisa ditulis sebagai daftar tetap.

Validator memanggil fungsimu **satu kali untuk setiap field**, sambil memberikan jalur field-nya, misalnya `"User.Name"` atau `"User.Address.City"`. Fungsimu menjawab:

- `true` = **lewati** field ini
- `false` = **cek** field ini

```go
err := validate.StructFiltered(u, func(ns []byte) bool {
	field := string(ns) // contoh: "User.Name", "User.Address.City"
	if field == "User.Password" {
		return true // true = lewati
	}
	if u.Pickup && strings.HasPrefix(field, "User.Address") {
		return true
	}
	return false // false = cek
})
// lolos
```

Untuk struct `User` di atas, fungsinya dipanggil dengan jalur berikut:

```text
User.Name
User.Email
User.Password
User.Address
User.Address.City
User.Address.ZipCode
```

Perhatikan: di `StructFiltered`, jalurnya **diawali nama struct** (`User.`). Di `StructPartial` dan `StructExcept` tidak.

**Gampangnya:**

- daftar field yang dicek pendek: `StructPartial`
- daftar field yang dilewati pendek: `StructExcept`
- aturannya pola ("semua yang di bawah `Address`") atau tergantung kondisi: `StructFiltered`

### Jebakan: salah tulis nama field = tidak ada yang dicek

Ketiga fungsi ini **tidak memberi error** kalau nama field-nya salah. Field yang tidak dikenal diam-diam diabaikan, jadi validasinya terlihat lolos padahal tidak ada yang dicek. Semua contoh di bawah memakai `User{}` yang kosong, jadi seharusnya gagal, tapi hasilnya lolos:

| Ditulis | Hasil | Kenapa | Yang benar |
| --- | --- | --- | --- |
| `StructPartial(User{}, "name")` | lolos | itu nama JSON. Selalu pakai **nama Go**, meskipun sudah memasang `RegisterTagNameFunc` | `"Name"` |
| `StructPartial(User{}, "Nmae")` | lolos | typo, tidak ada error | `"Name"` |
| `StructPartial(User{}, "Address")` | lolos | menyebut struct-nya saja **tidak** ikut mengecek isinya | `"Address.City", "Address.ZipCode"` |
| `StructPartial(User{}, "User.Name")` | lolos | di `StructPartial`/`StructExcept` jangan diawali nama struct | `"Name"` |

Karena itu, setelah menulis `StructPartial` atau `StructExcept`, coba sekali dengan data yang sengaja salah untuk memastikan field-nya benar-benar dicek.

### Pola PATCH (lanjutan)

Endpoint PATCH (mengubah sebagian data) kadang memakai `StructPartial` untuk mengecek field yang dikirim user saja:

```go
func (h *Handler) Patch(req UpdateUser, sent []string) error {
	return validate.StructPartial(req, sent...)
}
```

Hati-hati: `sent` harus berisi **nama Go** (`"Name"`), bukan nama JSON dari body (`"name"`). Kalau isinya nama JSON, tidak ada field yang dicek (lihat jebakan di atas), jadi nama dari body harus diterjemahkan dulu ke nama field Go.

## Dengan context (lanjutan, boleh dilewati dulu)

`context` di Go adalah wadah untuk membawa data tambahan dari request (dan sinyal batal). Ada versi `...Ctx` yang ikut menerima context:

```go
err := validate.StructCtx(ctx, req)
err  = validate.VarCtx(ctx, value, "required,uniqueemail")
```

Context ini hanya diteruskan ke aturan buatan sendiri yang didaftarkan dengan `RegisterValidationCtx`. Tag bawaan tidak memakainya sama sekali.

## Mengecek map tanpa struct (jarang dipakai)

`ValidateMap` mengecek data berbentuk `map[string]interface{}`. Contohnya JSON yang dibaca ke map, bukan ke struct. Aturannya juga ditulis dalam map, dengan key yang sama:

```go
data := map[string]interface{}{"email": "x", "age": 15}
rules := map[string]interface{}{
	"email": "required,email",
	"age":   "gte=17",
}

errs := validate.ValidateMap(data, rules) // map[string]interface{}: key = field yang gagal
if len(errs) > 0 { /* ... */ }
```

Bedanya dengan `Struct`:

- Hasilnya **bukan** `error`, tapi map. Key-nya nama field yang gagal, isinya error untuk field itu.
- Kalau map hasilnya kosong (`len(errs) == 0`), berarti semua valid.

Kalau bentuk datanya selalu sama, struct tetap lebih mudah dirawat.

**Gampangnya:** satu nilai pakai `Var`, dua nilai yang dibandingkan pakai `VarWithValue`, data lengkap pakai `Struct`, dan sebagian field pakai `StructPartial` atau `StructExcept`.
