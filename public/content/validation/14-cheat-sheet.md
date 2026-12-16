Ringkasan syntax validator untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini dijalankan dengan `github.com/go-playground/validator/v10` v10.30.6.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menyiapkan validator dan memanggilnya",
      "hint": "validator.New · Struct · Var",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Membuat validator baru",
          "hint": "validator.New · WithRequiredStructEnabled",
          "q": "Pengaturan apa yang kamu butuhkan?",
          "options": [
            {
              "label": "Cara standar untuk aplikasi baru",
              "hint": "WithRequiredStructEnabled",
              "cards": [
                "Membuat validator / Dengan WithRequiredStructEnabled ★"
              ]
            },
            {
              "label": "Nama field di error mengikuti nama JSON",
              "hint": "RegisterTagNameFunc",
              "cards": [
                "Membuat validator / Nama field mengikuti JSON ★"
              ]
            },
            {
              "label": "Ikut cek field berhuruf kecil",
              "hint": "WithPrivateFieldValidation",
              "cards": [
                "Membuat validator / Ikut cek field huruf kecil"
              ]
            },
            {
              "label": "Meneruskan kode lama tanpa pengaturan",
              "hint": "validator.New()",
              "cards": [
                "Membuat validator / Tanpa option"
              ]
            }
          ]
        },
        {
          "label": "Memeriksa data",
          "hint": "Struct · Var · VarWithValue · ValidateMap",
          "q": "Datanya berbentuk apa?",
          "options": [
            {
              "label": "Body JSON dengan banyak field (struct)",
              "hint": "validate.Struct",
              "cards": [
                "Cara memanggil / Struct ★"
              ]
            },
            {
              "label": "Satu nilai, misalnya path parameter atau query string",
              "hint": "validate.Var",
              "cards": [
                "Cara memanggil / Var ★"
              ]
            },
            {
              "label": "Dua nilai yang dibandingkan, datang terpisah",
              "hint": "VarWithValue",
              "cards": [
                "Cara memanggil / VarWithValue"
              ]
            },
            {
              "label": "Data dinamis berbentuk map, tanpa struct",
              "hint": "ValidateMap",
              "cards": [
                "Cara memanggil / Map tanpa struct"
              ]
            },
            {
              "label": "Aturan butuh data dari request atau database",
              "hint": "StructCtx",
              "cards": [
                "Cara memanggil / Dengan context"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengecek hanya sebagian field",
      "hint": "StructPartial · StructExcept · StructFiltered",
      "q": "Bagian mana yang mau dicek?",
      "options": [
        {
          "label": "Semua field",
          "hint": "validate.Struct",
          "cards": [
            "Mengecek sebagian field / Semua field ★"
          ]
        },
        {
          "label": "Hanya beberapa field yang kusebutkan",
          "hint": "StructPartial",
          "cards": [
            "Mengecek sebagian field / Hanya field tertentu"
          ]
        },
        {
          "label": "Semua field kecuali beberapa",
          "hint": "StructExcept",
          "cards": [
            "Mengecek sebagian field / Semua kecuali field tertentu"
          ]
        },
        {
          "label": "Dipilih oleh fungsi sesuai kondisi",
          "hint": "StructFiltered",
          "cards": [
            "Mengecek sebagian field / Ditentukan lewat fungsi"
          ]
        }
      ]
    },
    {
      "label": "Menentukan field wajib atau boleh kosong",
      "hint": "required · omitempty · required_if",
      "q": "Kasusnya seperti apa?",
      "options": [
        {
          "label": "Field harus diisi",
          "hint": "required",
          "cards": [
            "Wajib atau opsional / Wajib: required ★"
          ]
        },
        {
          "label": "Field opsional, tapi kalau diisi harus benar",
          "hint": "omitempty",
          "cards": [
            "Wajib atau opsional / Boleh kosong: omitempty ★"
          ]
        },
        {
          "label": "PATCH: tidak dikirim berarti jangan diubah",
          "hint": "*string + omitnil",
          "cards": [
            "Wajib atau opsional / Pointer untuk PATCH: omitnil"
          ]
        },
        {
          "label": "Kosong dalam bentuk apa pun dianggap tidak diisi",
          "hint": "omitzero",
          "cards": [
            "Wajib atau opsional / Kosong dalam bentuk apa pun: omitzero"
          ]
        },
        {
          "label": "Nilai 0 atau false harus tetap sah",
          "hint": "*int + required",
          "cards": [
            "Wajib atau opsional / 0 dan false boleh: pointer + required"
          ]
        },
        {
          "label": "Wajib hanya dalam kondisi tertentu",
          "hint": "required_if · required_with · excluded_unless",
          "q": "Syaratnya apa?",
          "options": [
            {
              "label": "Wajib kalau field lain bernilai tertentu",
              "hint": "required_if",
              "cards": [
                "Wajib dengan syarat / Wajib kalau nilai tertentu: required_if ★"
              ]
            },
            {
              "label": "Wajib kecuali field lain bernilai tertentu",
              "hint": "required_unless",
              "cards": [
                "Wajib dengan syarat / Wajib kecuali nilai tertentu: required_unless"
              ]
            },
            {
              "label": "Wajib kalau field lain diisi",
              "hint": "required_with",
              "cards": [
                "Wajib dengan syarat / Wajib kalau field lain diisi: required_with"
              ]
            },
            {
              "label": "Minimal salah satu dari beberapa field harus diisi",
              "hint": "required_without",
              "cards": [
                "Wajib dengan syarat / Minimal salah satu: required_without ★"
              ]
            },
            {
              "label": "Field harus kosong kalau kondisi tidak terpenuhi",
              "hint": "excluded_unless",
              "cards": [
                "Wajib dengan syarat / Harus kosong: excluded_unless"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Membatasi isi field",
      "hint": "min · max · gte · oneof · email",
      "q": "Apa yang mau dibatasi?",
      "options": [
        {
          "label": "Panjang atau jumlah isi",
          "hint": "min · max · len",
          "q": "Yang mana?",
          "options": [
            {
              "label": "Panjang teks dengan minimal dan maksimal",
              "hint": "min=3,max=100",
              "cards": [
                "Panjang dan batas nilai / Panjang teks: min/max ★"
              ]
            },
            {
              "label": "Panjang teks harus tepat sekian",
              "hint": "len=5",
              "cards": [
                "Panjang dan batas nilai / Panjang tepat: len"
              ]
            },
            {
              "label": "Jumlah isi sebuah slice",
              "hint": "min=1,max=50",
              "cards": [
                "Panjang dan batas nilai / Jumlah isi slice"
              ]
            }
          ]
        },
        {
          "label": "Batas angka, misalnya umur atau harga",
          "hint": "gte · lte",
          "cards": [
            "Panjang dan batas nilai / Batas angka: gte/lte ★"
          ]
        },
        {
          "label": "Hanya boleh salah satu dari pilihan tetap",
          "hint": "oneof=a b c",
          "cards": [
            "Panjang dan batas nilai / Pilihan tetap: oneof ★"
          ]
        },
        {
          "label": "Format tertentu",
          "hint": "email · http_url · uuid4 · datetime · e164",
          "q": "Formatnya apa?",
          "options": [
            {
              "label": "Alamat email",
              "hint": "email",
              "cards": [
                "Format / Email ★"
              ]
            },
            {
              "label": "Alamat website (URL)",
              "hint": "http_url",
              "cards": [
                "Format / URL"
              ]
            },
            {
              "label": "UUID",
              "hint": "uuid4",
              "cards": [
                "Format / UUID"
              ]
            },
            {
              "label": "Angka yang masih berbentuk teks",
              "hint": "number · numeric",
              "cards": [
                "Format / Angka dalam teks: number vs numeric"
              ]
            },
            {
              "label": "Tanggal dalam bentuk teks",
              "hint": "datetime=2006-01-02",
              "cards": [
                "Format / Tanggal: datetime"
              ]
            },
            {
              "label": "Nomor telepon internasional",
              "hint": "e164",
              "cards": [
                "Format / Nomor telepon: e164"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Membandingkan dengan field lain",
      "hint": "eqfield · gtfield · nefield · eqcsfield",
      "q": "Perbandingannya bagaimana?",
      "options": [
        {
          "label": "Harus sama, misalnya konfirmasi password",
          "hint": "eqfield",
          "cards": [
            "Membandingkan dengan field lain / Harus sama: eqfield ★"
          ]
        },
        {
          "label": "Harus lebih besar, misalnya tanggal akhir",
          "hint": "gtfield",
          "cards": [
            "Membandingkan dengan field lain / Lebih besar: gtfield ★"
          ]
        },
        {
          "label": "Harus berbeda, misalnya password baru",
          "hint": "nefield",
          "cards": [
            "Membandingkan dengan field lain / Harus beda: nefield"
          ]
        },
        {
          "label": "Field yang dibandingkan ada di struct lain",
          "hint": "eqcsfield",
          "cards": [
            "Membandingkan dengan field lain / Field di struct lain: eqcsfield"
          ]
        }
      ]
    },
    {
      "label": "Data bertingkat, list, dan map",
      "hint": "dive · keys · endkeys",
      "q": "Bentuk datanya apa?",
      "options": [
        {
          "label": "Struct di dalam struct",
          "hint": "validate.Struct",
          "cards": [
            "Struct bertingkat, slice, dan map / Struct di dalam struct ★"
          ]
        },
        {
          "label": "Pointer ke struct yang boleh kosong",
          "hint": "*Address · required",
          "cards": [
            "Struct bertingkat, slice, dan map / Pointer ke struct"
          ]
        },
        {
          "label": "List berisi struct, misalnya item pesanan",
          "hint": "dive",
          "cards": [
            "Struct bertingkat, slice, dan map / Slice berisi struct: dive ★"
          ]
        },
        {
          "label": "List struct tapi isinya tidak ikut dicek",
          "hint": "tanpa dive",
          "cards": [
            "Struct bertingkat, slice, dan map / Slice berisi struct tanpa dive"
          ]
        },
        {
          "label": "List berisi teks, misalnya tag",
          "hint": "unique · dive",
          "cards": [
            "Struct bertingkat, slice, dan map / Slice berisi teks"
          ]
        },
        {
          "label": "Map: cek value-nya saja",
          "hint": "dive · gt=0",
          "cards": [
            "Struct bertingkat, slice, dan map / Map: cek setiap value"
          ]
        },
        {
          "label": "Map: cek key dan value",
          "hint": "dive · keys · endkeys",
          "cards": [
            "Struct bertingkat, slice, dan map / Map: cek key dan value"
          ]
        }
      ]
    },
    {
      "label": "Membaca dan menampilkan error",
      "hint": "errors.As · ValidationErrors · Translate",
      "q": "Mau melakukan apa dengan error-nya?",
      "options": [
        {
          "label": "Mengambil daftar field yang gagal",
          "hint": "errors.As · ValidationErrors",
          "cards": [
            "Membaca error / errors.As ke ValidationErrors ★"
          ]
        },
        {
          "label": "Cara singkat untuk contoh atau test",
          "hint": "err.(validator.ValidationErrors)",
          "cards": [
            "Membaca error / Type assertion langsung"
          ]
        },
        {
          "label": "Membedakan bug program dari salah input user",
          "hint": "InvalidValidationError",
          "cards": [
            "Membaca error / Membedakan bug dan salah input ★"
          ]
        },
        {
          "label": "Menunjukkan path lengkap untuk data bertingkat",
          "hint": "fe.Namespace",
          "cards": [
            "Membaca error / Jalur lengkap untuk data bertingkat"
          ]
        },
        {
          "label": "Membuat pesan siap tampil untuk user",
          "hint": "fe.Translate",
          "cards": [
            "Membaca error / Pesan siap tampil: Translate"
          ]
        }
      ]
    },
    {
      "label": "Membuat aturan sendiri",
      "hint": "RegisterValidation · RegisterAlias",
      "q": "Aturannya seperti apa?",
      "options": [
        {
          "label": "Memberi nama pendek untuk gabungan tag",
          "hint": "RegisterAlias",
          "cards": [
            "Aturan sendiri / Alias: nama untuk gabungan tag"
          ]
        },
        {
          "label": "Tag baru untuk satu field",
          "hint": "RegisterValidation",
          "cards": [
            "Aturan sendiri / Tag baru: RegisterValidation ★"
          ]
        },
        {
          "label": "Tag baru yang menerima parameter",
          "hint": "RegisterValidation + fl.Param",
          "cards": [
            "Aturan sendiri / Tag baru dengan parameter"
          ]
        },
        {
          "label": "Aturan yang melibatkan beberapa field sekaligus",
          "hint": "RegisterStructValidation",
          "cards": [
            "Aturan sendiri / Aturan untuk seluruh struct ★"
          ]
        },
        {
          "label": "Aturan yang butuh data dari request atau database",
          "hint": "RegisterValidationCtx",
          "cards": [
            "Aturan sendiri / Aturan yang butuh data request"
          ]
        },
        {
          "label": "Field bertipe pembungkus seperti sql.NullString",
          "hint": "RegisterCustomTypeFunc",
          "cards": [
            "Aturan sendiri / Tipe pembungkus: RegisterCustomTypeFunc"
          ]
        }
      ]
    }
  ]
}
```

## Struct dan variabel yang dipakai

```go
// dibuat sekali, dipakai ulang di seluruh aplikasi
var validate = validator.New(validator.WithRequiredStructEnabled())

type RegisterRequest struct {
	Name     string `json:"name" validate:"required,min=3,max=100"`
	Email    string `json:"email" validate:"required,email"`
	Age      int    `json:"age" validate:"gte=17,lte=120"`
	Password string `json:"password" validate:"required,min=8"`
}

type Address struct {
	City    string `validate:"required"`
	ZipCode string `validate:"required,len=5"`
}

type User struct {
	Name     string `validate:"required,min=3"`
	Email    string `validate:"required,email"`
	Password string `validate:"required,min=8"`
	Pickup   bool   // true = ambil sendiri di toko, alamat tidak perlu
	Address  Address
}

type Item struct {
	ProductID string `json:"product_id" validate:"required"`
	Qty       int    `json:"qty" validate:"gte=1"`
}
```

Kecuali disebut lain, `RegisterTagNameFunc` belum dipasang, jadi nama field di error memakai nama Go (`Name`, bukan `name`). Kartu yang memakai struct kecil menulis struct-nya langsung di kartu, supaya tag-nya kelihatan.

## Membuat validator

**Kegunaan:** menyiapkan validator satu kali saat aplikasi mulai, lalu dipakai oleh semua handler.

**Input:** tidak ada.

<div class="versions">

#### Dengan WithRequiredStructEnabled ★

`validator.New(...)` membuat validator. Isi kurungnya adalah option (pengaturan tambahan).

- `WithRequiredStructEnabled()` membuat `required` juga berlaku untuk field yang isinya struct lain (misalnya `Address Address \`validate:"required"\``).
- Di versi berikutnya (v11) perilaku ini akan menjadi bawaan, jadi pasang dari sekarang.

**Pakai kalau:** selalu. Ini cara standar membuat validator.

**Hati-hati:** buat **sekali saja** di variabel global atau saat setup. Validator menyimpan (cache) aturan setiap struct yang sudah pernah dicek. Kalau dibuat baru di setiap request, cache itu hilang terus dan semuanya diproses dari nol lagi.

```go
var validate = validator.New(
	validator.WithRequiredStructEnabled(),
)
// Address kosong, field-nya bertag
// required:
// User.Address gagal di 'required'
```

#### Tanpa option

`validator.New()` tanpa option. Semua tag tetap jalan, kecuali `required` di field yang isinya struct.

- `required` di field struct **diam-diam diabaikan**. Error baru muncul dari field di dalamnya.

**Pakai kalau:** sebaiknya tidak dipakai. Versi ini hanya ada di kode lama.

**Hati-hati:** pesan error-nya menunjuk field yang salah (`City`), padahal yang kita maksud seluruh `Address` belum diisi.

```go
var validate = validator.New()
// Address kosong, field-nya bertag
// required:
// User.Address.City gagal di 'required'
// (required di Address diabaikan)
// User.Address.ZipCode gagal di 'required'
```

#### Ikut cek field huruf kecil

Field yang diawali huruf kecil (misalnya `pin`) secara bawaan dilewati. `WithPrivateFieldValidation()` membuatnya ikut dicek.

**Pakai kalau:** memvalidasi struct internal yang menyimpan data di field huruf kecil.

**Hati-hati:** untuk API biasanya tidak perlu, karena JSON juga tidak bisa mengisi field huruf kecil.

```go
var validate = validator.New(
	validator.WithRequiredStructEnabled(),
	validator.WithPrivateFieldValidation(),
)
// pin string `validate:"len=6,numeric"`
// diisi "12ab":
// tanpa option → <nil> (pin dilewati)
// dengan option
//   → Account.pin gagal di 'len'
```

#### Nama field mengikuti JSON ★

`RegisterTagNameFunc` memberi tahu validator nama apa yang dipakai di error. Fungsi ini mengambil nama dari tag `json`.

- `strings.SplitN(..., ",", 2)[0]` membuang bagian seperti `,omitempty`.
- `json:"-"` dikembalikan `""`, jadi field itu memakai nama Go.

**Pakai kalau:** membuat API. Frontend mengenal `email`, bukan `Email`, jadi pesan error bisa ditempel ke input yang benar.

**Hati-hati:** pasang **sebelum** validasi pertama. Struct yang sudah pernah dicek tetap memakai nama lama. Parameter tag seperti `eqfield=Password` tetap nama Go.

```go
validate.RegisterTagNameFunc(func(
	f reflect.StructField,
) string {
	name := strings.SplitN(
		f.Tag.Get("json"),
		",",
		2,
	)[0]
	if name == "-" {
		return ""
	}
	return name
})
// sebelum: RegisterRequest.Email gagal di
// 'email'
// sesudah: RegisterRequest.email gagal di
// 'email'
```

</div>

**Rekomendasi:** satu validator global dengan `WithRequiredStructEnabled()`, ditambah `RegisterTagNameFunc` kalau membuat API. Detail di [Pengantar & Setup](#validation--pengantar).

## Cara memanggil

**Kegunaan:** mengecek body request, path parameter, query string, atau dua nilai yang harus cocok.

**Input:** `req` = `RegisterRequest`, `id` = string dari URL, `confirm`, `pw` = string, `ctx` = context request, `data`, `rules` = `map[string]any`.

<div class="versions">

#### Struct ★

Mengecek semua field di struct sesuai tag `validate` masing-masing.

- Boleh dikirim struct (`req`) atau pointer (`&req`), hasilnya sama.
- Semua field yang gagal dikumpulkan sekaligus. Satu field paling banyak menghasilkan satu error (tag berhenti di yang gagal pertama).

**Pakai kalau:** body JSON dengan banyak field.

**Hati-hati:** kalau yang dikirim bukan struct (`nil`, angka, pointer nil), error-nya `*validator.InvalidValidationError`, bukan daftar field. Itu bug di kode, bukan salah input.

```go
err := validate.Struct(req)
// req = {Name: "Jo", Email: "jo@", Age: 15,
// Password: "123"}
// RegisterRequest.Name gagal di 'min'
// RegisterRequest.Email gagal di 'email'
// RegisterRequest.Age gagal di 'gte'
// RegisterRequest.Password gagal di 'min'
```

#### Var ★

Mengecek **satu nilai** dengan aturan yang ditulis sama seperti di tag.

**Pakai kalau:** path parameter (`/users/{id}`), query string (`?page=2`), atau variabel biasa. Tidak perlu membuat struct hanya untuk satu nilai.

**Hati-hati:** error dari `Var` tidak punya nama field (`Key: ''`), jadi pesan untuk user ditulis sendiri, misalnya `"id harus angka"`.

```go
err := validate.Var(id, "required,numeric")
// id = "42"  → <nil>
// id = "abc"
//   → Key: '' Error:Field validation for ''
//   failed on the 'numeric' tag
```

#### VarWithValue

Membandingkan dua nilai yang bukan field struct. Urutannya: nilai yang dicek, nilai pembanding, aturan.

- Tag yang dipakai adalah tag perbandingan field: `eqfield`, `nefield`, `gtfield`, `gtefield`, `ltfield`, `ltefield`.

**Pakai kalau:** konfirmasi password atau rentang tanggal yang datang sebagai variabel terpisah.

**Hati-hati:** kalau kedua nilai ada di struct yang sama, cukup tulis di tag: `eqfield=Password`.

```go
err := validate.VarWithValue(
	confirm,
	pw,
	"eqfield",
)
// confirm = "rahasia12", pw = "rahasia123"
//   → gagal di 'eqfield'
// confirm = pw → <nil>
```

#### Dengan context

Versi `StructCtx` (juga `VarCtx`, `VarWithValueCtx`) meneruskan `context` ke aturan buatan sendiri yang didaftarkan dengan `RegisterValidationCtx`.

**Pakai kalau:** aturanmu butuh data dari request, misalnya daftar username terlarang, tenant, atau koneksi database.

**Hati-hati:** tag bawaan tidak memakai context sama sekali. Tanpa versi `Ctx`, aturan yang membaca context menerima context kosong.

```go
err := validate.StructCtx(ctx, req)
```

#### Map tanpa struct

`ValidateMap` mengecek `map[string]any` dengan aturan yang juga ditulis sebagai map.

- Hasilnya **bukan** `error`, tapi map: key = field yang gagal, value = error-nya.

**Pakai kalau:** data dinamis yang kolomnya tidak tetap, sehingga tidak bisa dibuat struct.

**Hati-hati:** jarang dibutuhkan. Untuk body API, struct lebih jelas dan aman.

```go
errs := validate.ValidateMap(data, rules)
// data = {"email": "x", "age": 15}
// rules = {"email": "required,email",
// "age": "gte=17"}
// len(errs) = 2: errs["email"] gagal di
// 'email', errs["age"] gagal di 'gte'
```

</div>

**Rekomendasi:** `Struct` untuk body JSON, `Var` untuk satu nilai dari URL. Detail di [Validasi Variabel & Struct](#validation--var-struct).

## Mengecek sebagian field

**Kegunaan:** form bertahap (wizard), halaman edit yang tidak mewajibkan semua field, atau field yang wajib hanya pada kondisi tertentu.

**Input:** `u` = `User{Name: "Jason", Email: "jason@mail.com", Password: "", Pickup: true}` (password dan alamat kosong).

<div class="versions">

#### Semua field ★

`Struct` mengecek semua field, termasuk isi `Address`.

**Pakai kalau:** sebagian besar kasus. Kalau sebuah endpoint butuh aturan berbeda, biasanya lebih rapi membuat struct request sendiri daripada mengecek sebagian.

```go
err := validate.Struct(u)
// User.Password gagal di 'required'
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'
```

#### Hanya field tertentu

`StructPartial` hanya mengecek field yang disebut. Field di struct lain ditulis dengan titik: `"Address.City"`.

**Pakai kalau:** form bertahap. Langkah 1 hanya nama dan email, alamat diisi di langkah berikutnya.

**Hati-hati:** nama yang salah (typo, nama JSON `"name"`, atau hanya `"Address"` tanpa field-nya) **tidak error**. Field-nya diam-diam tidak dicek, jadi hasilnya terlihat lolos.

```go
err := validate.StructPartial(
	u,
	"Name",
	"Email",
)
// <nil>
err = validate.StructPartial(
	u,
	"Address.City",
	"Address.ZipCode",
)
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'
```

#### Semua kecuali field tertentu

`StructExcept` kebalikan `StructPartial`: semua dicek kecuali yang disebut.

**Pakai kalau:** halaman edit profil memakai struct yang sama dengan pendaftaran, tapi password tidak wajib.

**Hati-hati:** jebakan nama sama seperti `StructPartial`. Nama yang salah tidak error, jadi field yang mau dilewati malah tetap dicek.

```go
err := validate.StructExcept(u, "Password")
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'
```

#### Ditentukan lewat fungsi

`StructFiltered` memanggil fungsimu untuk setiap field dengan jalurnya (misalnya `"User.Address.City"`).

- `return true` = **lewati** field itu, `false` = cek.
- Jalurnya **diawali nama struct** (`User.`), berbeda dengan `StructPartial`/`StructExcept`.

**Pakai kalau:** aturannya bergantung kondisi atau pola, misalnya "lewati semua field alamat kalau ambil di toko".

```go
err := validate.StructFiltered(u, func(
	ns []byte,
) bool {
	field := string(ns)
	if field == "User.Password" {
		return true
	}
	return u.Pickup && strings.HasPrefix(
		field,
		"User.Address",
	)
})
// <nil>
```

</div>

**Rekomendasi:** pakai `Struct` dengan struct request terpisah untuk setiap endpoint. `StructPartial`/`StructExcept` hanya untuk form bertahap, dan selalu tes dengan data yang sengaja salah. Detail di [Validasi Variabel & Struct](#validation--var-struct).

## Wajib atau opsional

**Kegunaan:** menentukan field mana yang wajib diisi dan mana yang boleh kosong, termasuk untuk endpoint PATCH.

**Input:** `nick` = string, `tags` = `[]string`. Dua kartu pointer membaca `body` (`[]byte`), yaitu body JSON dari request, dan mengubah `user` / `product`, yaitu data lama yang sudah diambil dari database.

**Kenapa pointer?** `json.Unmarshal` mengisi field yang tidak ada di JSON dengan zero value. Pada `string` biasa, "tidak dikirim" dan "dikirim kosong" sama-sama menjadi `""`, jadi tidak bisa dibedakan. Pada `*string`, field yang tidak dikirim tetap `nil`:

| body JSON | `Bio string` | `Bio *string` |
|---|---|---|
| `{}` | `""` | `nil` |
| `{"bio": ""}` | `""` | pointer ke `""` |
| `{"bio": "Suka kopi"}` | `"Suka kopi"` | pointer ke `"Suka kopi"` |

Hal yang sama berlaku untuk `int` (`0`) dan `bool` (`false`). Tag `json` tidak ditulis di kartu supaya barisnya pendek. `encoding/json` mencocokkan nama key tanpa melihat huruf besar-kecil, jadi `bio` masuk ke `Bio` dan `isActive` masuk ke `IsActive`.

<div class="versions">

#### Wajib: required ★

`required` gagal kalau nilainya zero value: `""`, `0`, `false`, atau `nil`.

- Taruh **paling depan**. Kalau `required` gagal, tag sesudahnya tidak dicek.

**Pakai kalau:** field yang wajib diisi, seperti nama, email, password.

**Hati-hati:** pada `int` menolak `0` dan pada `bool` menolak `false`, padahal kadang nilai itu sah (stok 0, produk nonaktif). Untuk slice dan pointer, yang ditolak hanya `nil`: slice kosong `[]` tetap lolos.

```go
type Req struct {
	Nickname string `validate:"required,min=3"`
}
err := validate.Struct(Req{Nickname: nick})
// nick = ""
//   → Req.Nickname gagal di 'required'
// nick = "ab" → Req.Nickname gagal di 'min'
// nick = "jason" → <nil>
```

#### Boleh kosong: omitempty ★

`omitempty` artinya "kalau kosong, lewati semua aturan sesudahnya". Kalau diisi, aturannya tetap dicek.

**Pakai kalau:** field opsional yang kalau diisi harus benar, misalnya nickname atau nomor HP kedua.

**Hati-hati:** pada pointer dan slice, `omitempty` hanya melihat `nil`. Slice kosong `[]` dan pointer ke `""` tetap dicek.

```go
type Req struct {
	Nickname string `validate:"omitempty,min=3"`
}
err := validate.Struct(Req{Nickname: nick})
// nick = ""      → <nil> (dilewati)
// nick = "ab" → Req.Nickname gagal di 'min'
// nick = "jason" → <nil>
```

#### Pointer untuk PATCH: omitnil

`omitnil` hanya melewati nilai `nil`. Pointer ke `""` tetap dicek.

- Field yang **tidak dikirim** (`{}`) tetap `nil` → dilewati. Artinya: bio jangan diubah.
- Field yang dikirim `""` menjadi pointer ke `""` → tetap dicek, jadi ditolak oleh `min=3`.
- Setelah lolos, ubah data **hanya kalau pointernya tidak `nil`**, dan baca isinya dengan `*req.Bio`.

**Pakai kalau:** endpoint PATCH, di mana "tidak dikirim" berarti jangan diubah, tapi "dikirim kosong" harus ditolak.

**Hati-hati:** pada `string` biasa (bukan pointer), `omitnil` tidak berguna: `""` tetap dicek seperti tanpa tag apa-apa.

```go
type UpdateProfile struct {
	Bio *string `validate:"omitnil,min=3"`
}
var req UpdateProfile
err := json.Unmarshal(body, &req)
// (cek err), lalu:
err = validate.Struct(req)
// {}            → <nil> (Bio nil, dilewati)
// {"bio": ""}
//   → UpdateProfile.Bio gagal di 'min'
// {"bio": "Suka kopi"} → <nil>

// sesudah lolos: ubah hanya yang dikirim
if req.Bio != nil {
	user.Bio = *req.Bio
}
```

#### Kosong dalam bentuk apa pun: omitzero

`omitzero` melewati semua bentuk kosong, termasuk slice kosong `[]`, yang masih dicek oleh `omitempty`.

**Pakai kalau:** frontend kadang mengirim `[]` dan kadang tidak mengirim field sama sekali, dan keduanya berarti "tidak diisi".

```go
type Filter struct {
	Tags []string `validate:"omitzero,min=1"`
}
err := validate.Struct(Filter{Tags: tags})
// tags = []string{}
//   → <nil> (dengan omitempty: gagal di
//   'min')
// tags = nil        → <nil>
```

#### 0 dan false boleh: pointer + required

Dengan pointer, "tidak dikirim" (`nil`) bisa dibedakan dari "dikirim 0/false". Pada `int` dan `bool` biasa, `required` menolak `0` dan `false`, jadi stok 0 tidak bisa disimpan.

- Field tidak ada di JSON → `nil` → gagal `required`.
- Dikirim `0` atau `false` → pointer ke `0`/`false` → lolos `required`.
- Setelah lolos, pointer pasti tidak `nil`, jadi aman dibaca dengan `*req.Stock`.

**Pakai kalau:** stok yang boleh 0, flag aktif yang boleh `false`, harga diskon 0.

**Hati-hati:** jangan membaca `*req.Stock` sebelum validasi. Kalau field tidak dikirim, pointernya `nil` dan program panic dengan `invalid memory address or nil pointer dereference`.

```go
type UpdateProduct struct {
	Stock    *int  `validate:"required,gte=0"`
	IsActive *bool `validate:"required"`
}
var req UpdateProduct
err := json.Unmarshal(body, &req)
// (cek err), lalu:
err = validate.Struct(req)
// {"stock": 0, "isActive": false}
//   → <nil> (0 dan false sah)
// {"stock": 5}
//   → UpdateProduct.IsActive gagal di
//   'required'
// {"stock": -1, "isActive": true}
//   → UpdateProduct.Stock gagal di 'gte'

// sesudah lolos: pointer pasti tidak nil
product.Stock = *req.Stock
product.IsActive = *req.IsActive
```

</div>

**Rekomendasi:** `required` untuk field wajib, `omitempty` untuk field opsional. `omitnil` dan pointer baru perlu untuk PATCH atau nilai 0/false yang sah. Detail di [Syntax Tag](#validation--syntax-tag).

## Panjang dan batas nilai

**Kegunaan:** panjang nama dan password, batas umur, jumlah item di keranjang, status yang hanya boleh nilai tertentu.

**Input:** `name`, `code`, `status` = string, `age` = int, `items` = `[]string`.

<div class="versions">

#### Panjang teks: min/max ★

Pada `string`, `min` dan `max` menghitung **jumlah karakter** (huruf), bukan byte. `"héllo"` dihitung 5.

**Pakai kalau:** nama, username, password, judul.

**Hati-hati:** `min`/`max` berarti beda tergantung tipe: pada angka artinya nilai, pada slice artinya jumlah isi.

```go
err := validate.Var(
	name,
	"required,min=3,max=100",
)
// name = "Jo"    → gagal di 'min'
// name = "Jason" → <nil>
```

#### Panjang tepat: len

`len=5` artinya panjang harus **tepat** 5 karakter (atau tepat 5 isi untuk slice).

**Pakai kalau:** kode pos, kode OTP, NIK, kode negara.

**Hati-hati:** `len` hanya menghitung panjang. `"abcde"` lolos `len=5` untuk kode pos. Tambahkan `numeric` kalau harus angka.

```go
err := validate.Var(code, "len=5,numeric")
// code = "1234"  → gagal di 'len'
// code = "40115" → <nil>
```

#### Batas angka: gte/lte ★

Pada angka, `gte=17` artinya nilainya ≥ 17 dan `lte=120` artinya ≤ 120. `gt`/`lt` versi tanpa "sama dengan" (`gt=0` = harus lebih dari 0).

**Pakai kalau:** umur, jumlah, harga, nomor halaman.

**Hati-hati:** pada `string`, `gte`/`lte` membandingkan **panjang teks**, walaupun isinya angka. `"100"` lolos `lte=5` karena panjangnya 3. Ubah dulu ke `int` sebelum dicek.

```go
err := validate.Var(age, "gte=17,lte=120")
// age = 15 → gagal di 'gte'
// age = 25 → <nil>
```

#### Jumlah isi slice

Pada slice, `min=1` artinya minimal 1 isi dan `max=50` artinya maksimal 50 isi.

**Pakai kalau:** keranjang belanja minimal 1 barang, maksimal 10 tag.

**Hati-hati:** `required` pada slice hanya menolak `nil`, sehingga `[]` lolos. Untuk "minimal satu isi", pakai `min=1`.

```go
err := validate.Var(
	items,
	"required,min=1,max=50",
)
// items = []string{} → gagal di 'min'
```

#### Pilihan tetap: oneof ★

`oneof` artinya nilainya harus salah satu dari daftar. Pilihannya dipisah **spasi**.

- Bisa untuk string dan angka: `oneof=1 2 3`.

**Pakai kalau:** status, role, metode pembayaran, urutan sort.

**Hati-hati:** huruf besar dan kecil dibedakan (`"PAID"` gagal). Pakai `oneofci` kalau boleh beda huruf. `""` juga gagal, jadi tambahkan `omitempty` di depan kalau field-nya opsional.

```go
err := validate.Var(
	status,
	"oneof=pending paid cancelled",
)
// status = "refunded" → gagal di 'oneof'
// status = "PAID"     → gagal di 'oneof'
// status = "paid"     → <nil>
```

</div>

**Rekomendasi:** `min`/`max` untuk teks, `gte`/`lte` untuk angka, `oneof` untuk pilihan tetap. Daftar lengkap di [Tag Bawaan](#validation--tag-bawaan).

## Format

**Kegunaan:** memastikan teks berbentuk email, URL, UUID, angka, tanggal, atau nomor telepon sebelum disimpan.

**Input:** `email`, `link`, `id`, `amount`, `date`, `phone` = string.

<div class="versions">

#### Email ★

`email` mengecek bentuk alamat email.

**Pakai kalau:** pendaftaran, login, form kontak.

**Hati-hati:** `""` gagal di `email`, jadi field opsional butuh `omitempty,email`. Validator tidak membersihkan spasi: rapikan dulu dengan `strings.TrimSpace`.

```go
err := validate.Var(email, "required,email")
// email = "jo@"         → gagal di 'email'
// email = "jo@mail.com" → <nil>
```

#### URL

- `url`: harus ada skema (`https://`, `ftp://`, dan lain-lain). `example.com` saja gagal.
- `http_url`: hanya `http://` atau `https://`.

**Pakai kalau:** link website, URL callback, URL gambar.

**Hati-hati:** `url` menerima `ftp://`. Kalau link akan dibuka di browser atau dipanggil server, pakai `http_url`.

```go
err := validate.Var(
	link,
	"required,http_url",
)
// link = "example.com"
//   → gagal di 'http_url'
// link = "ftp://x.com"
//   → gagal di 'http_url' (dengan 'url':
//   lolos)
// link = "https://x.com"   → <nil>
```

#### UUID

- `uuid`: UUID versi apa saja.
- `uuid4` / `uuid7`: hanya versi tertentu.

**Pakai kalau:** id dari URL atau body, kalau aplikasi memakai UUID.

**Hati-hati:** kalau aplikasi pindah dari UUID v4 ke v7, `uuid4` menolak id baru. Pakai `uuid` kalau versinya bisa berbeda.

```go
err := validate.Var(id, "required,uuid4")
// id =
// "01890a5d-ac96-774b-bcce-b302099a8057"
// (v7)
//   → gagal di 'uuid4'
//   dengan 'uuid' → <nil>
```

#### Angka dalam teks: number vs numeric

- `number`: hanya digit `0-9`. `"-1"` dan `"1.5"` gagal.
- `numeric`: boleh minus dan desimal. `"-1.5"` lolos, tapi `"1e3"` gagal.

**Pakai kalau:** id atau nomor dari URL/query yang masih berupa string.

**Hati-hati:** keduanya hanya mengecek bentuk. Batas nilai (`gte=1`) pada string tetap membandingkan panjang, jadi ubah ke angka dulu kalau perlu batas.

```go
err := validate.Var(amount, "number")
// amount = "-1"
//   → gagal di 'number' (dengan 'numeric':
//   lolos)
// amount = "150"  → <nil>
```

#### Tanggal: datetime

`datetime=2006-01-02` mengecek teks dengan layout `time.Parse`. Tanggal yang tidak ada (`2026-02-30`) juga ditolak.

**Pakai kalau:** tanggal dari query string atau form yang masih berupa teks.

**Hati-hati:** layout memakai tanggal acuan Go (`2006-01-02`), bukan `YYYY-MM-DD`. Validator hanya mengecek, jadi tetap perlu `time.Parse` untuk mendapatkan nilainya.

```go
err := validate.Var(
	date,
	"datetime=2006-01-02",
)
// date = "31-01-2026" → gagal di 'datetime'
// date = "2026-02-30" → gagal di 'datetime'
// date = "2026-01-31" → <nil>
```

#### Nomor telepon: e164

`e164` adalah format internasional: wajib `+` dan kode negara.

- Bisa digabung dengan ATAU: `email|e164` artinya boleh email atau nomor telepon.

**Pakai kalau:** nomor HP untuk OTP atau WhatsApp.

**Hati-hati:** `08123456789` gagal. Ubah dulu ke `+628123456789` sebelum divalidasi.

```go
err := validate.Var(phone, "required,e164")
// phone = "08123456789"   → gagal di 'e164'
// phone = "+628123456789" → <nil>
```

</div>

**Rekomendasi:** rapikan input dulu (trim, ubah format telepon), baru validasi dengan tag format. Daftar format lain di [Tag Bawaan](#validation--tag-bawaan).

## Membandingkan dengan field lain

**Kegunaan:** konfirmasi password, tanggal checkout setelah checkin, password baru harus beda dari yang lama.

**Input:** `pw`, `confirm`, `oldPw`, `newPw` = string, `checkIn`, `checkOut` = `time.Time`, `userID`, `payerID` = int.

<div class="versions">

#### Harus sama: eqfield ★

`eqfield=Password` artinya nilai field ini harus sama dengan field `Password` di struct yang sama.

**Pakai kalau:** konfirmasi password atau konfirmasi email.

**Hati-hati:** parameternya **nama Go** (`Password`), bukan nama JSON, walaupun `RegisterTagNameFunc` sudah dipasang. Pesan terjemahannya jadi campur: `confirm_password harus sama dengan Password`.

```go
type ChangePassword struct {
	Password string `validate:"required,min=8"`
	Confirm  string `validate:"eqfield=Password"`
}
err := validate.Struct(ChangePassword{
	Password: pw,
	Confirm:  confirm,
})
// pw = "rahasia123", confirm = "rahasia12"
//   → ChangePassword.Confirm gagal di
//   'eqfield'
```

#### Lebih besar: gtfield ★

`gtfield=CheckIn` artinya harus **lebih besar** dari field `CheckIn`. Untuk `time.Time`, lebih besar = lebih akhir.

- Variasinya: `gtefield` (≥), `ltfield` (<), `ltefield` (≤). Contoh rentang harga: `MinPrice int \`validate:"ltefield=MaxPrice"\``.

**Pakai kalau:** tanggal akhir setelah tanggal mulai, harga promo di bawah harga normal.

**Hati-hati:** tanggal yang sama gagal di `gtfield`. Pakai `gtefield` kalau boleh di hari yang sama.

```go
type Booking struct {
	CheckIn  time.Time `validate:"required"`
	CheckOut time.Time `validate:"required,gtfield=CheckIn"`
}
err := validate.Struct(Booking{
	CheckIn:  checkIn,
	CheckOut: checkOut,
})
// checkOut sama dengan checkIn
//   → Booking.CheckOut gagal di 'gtfield'
```

#### Harus beda: nefield

`nefield=Old` artinya tidak boleh sama dengan field `Old`.

**Pakai kalau:** password baru harus beda dari password lama, rekening tujuan beda dari rekening asal.

```go
type NewPassword struct {
	Old string `validate:"required"`
	New string `validate:"required,nefield=Old"`
}
err := validate.Struct(NewPassword{
	Old: oldPw,
	New: newPw,
})
// oldPw = newPw
//   → NewPassword.New gagal di 'nefield'
```

#### Field di struct lain: eqcsfield

Versi `cs` (*cross struct*) membandingkan dengan field di struct lain, ditulis dengan jalur: `eqcsfield=Invoice.UserID`.

- Ada juga `necsfield`, `gtcsfield`, `ltcsfield`, dan seterusnya.

**Pakai kalau:** data bertingkat, misalnya pemesan harus sama dengan pembayar di invoice yang ada di dalam order.

```go
type Invoice struct {
	UserID int
}
type Order struct {
	UserID  int `validate:"eqcsfield=Invoice.UserID"`
	Invoice Invoice
}
err := validate.Struct(Order{
	UserID:  userID,
	Invoice: Invoice{UserID: payerID},
})
// userID = 1, payerID = 2
//   → Order.UserID gagal di 'eqcsfield'
```

</div>

**Rekomendasi:** tag `...field` untuk dua field di struct yang sama, `VarWithValue` kalau nilainya variabel terpisah. Detail di [Tag Bawaan](#validation--tag-bawaan).

## Wajib dengan syarat

**Kegunaan:** nomor kartu hanya wajib kalau bayar pakai kartu, alamat wajib kalau dikirim, minimal salah satu kontak diisi.

**Input:** `method`, `card`, `bank`, `phone`, `email`, `street`, `city`, `memberID`, `kind` = string, `points` = int.

<div class="versions">

#### Wajib kalau nilai tertentu: required_if ★

`required_if=Method card` artinya wajib diisi kalau field `Method` bernilai `card`.

- Bisa beberapa pasangan: `required_if=Country ID Type company` (keduanya harus cocok).
- `omitempty` setelahnya membuat format (`credit_card`) hanya dicek kalau diisi.

**Pakai kalau:** field yang bergantung pada pilihan user, seperti metode pembayaran atau jenis akun.

```go
type Payment struct {
	Method     string `validate:"required,oneof=card transfer cash"`
	CardNumber string `validate:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `validate:"required_if=Method transfer"`
}
err := validate.Struct(Payment{
	Method:     method,
	CardNumber: card,
	BankCode:   bank,
})
// method = "card", card = ""
//   → Payment.CardNumber gagal di
//   'required_if'
// method = "card", card = "1234"
//   → Payment.CardNumber gagal di
//   'credit_card'
// method = "cash"                → <nil>
```

#### Wajib kecuali nilai tertentu: required_unless

`required_unless=Type guest` artinya wajib, **kecuali** `Type` bernilai `guest`.

**Pakai kalau:** semua jenis wajib mengisi kecuali satu, misalnya member ID wajib kecuali tamu.

**Hati-hati:** kalau `Type` kosong, field ini juga wajib (kosong bukan `guest`).

```go
type Checkout struct {
	Type     string
	MemberID string `validate:"required_unless=Type guest"`
}
err := validate.Struct(Checkout{
	Type:     kind,
	MemberID: memberID,
})
// kind = "member", memberID = ""
//   → Checkout.MemberID gagal di
//   'required_unless'
// kind = "guest",  memberID = "" → <nil>
```

#### Wajib kalau field lain diisi: required_with

`required_with=City` artinya wajib kalau `City` diisi. Kalau `City` kosong, field ini boleh kosong.

- `required_with_all=Lat Lng`: wajib kalau **semua** field yang disebut terisi.

**Pakai kalau:** data yang datang berpasangan, seperti alamat jalan dan kota.

```go
type Shipping struct {
	Street string `validate:"required_with=City"`
	City   string
}
err := validate.Struct(Shipping{
	Street: street,
	City:   city,
})
// city = "Bandung", street = ""
//   → Shipping.Street gagal di
//   'required_with'
// keduanya kosong               → <nil>
```

#### Minimal salah satu: required_without ★

`required_without=Email` artinya wajib kalau `Email` kosong. Dipasang di kedua field, hasilnya "minimal salah satu harus diisi".

- `required_without_all=Phone Email`: wajib kalau **semua** field yang disebut kosong.

**Pakai kalau:** form kontak yang boleh email saja, telepon saja, atau keduanya.

**Hati-hati:** kalau keduanya kosong, error muncul di **kedua** field. Itu biasanya bagus untuk frontend (dua input sama-sama ditandai merah).

```go
type Contact struct {
	Phone string `validate:"required_without=Email,omitempty,e164"`
	Email string `validate:"required_without=Phone,omitempty,email"`
}
err := validate.Struct(Contact{
	Phone: phone,
	Email: email,
})
// keduanya kosong
//   → Contact.Phone dan Contact.Email gagal
//   di 'required_without'
// email = "a@mail.com" → <nil>
```

#### Harus kosong: excluded_unless

Keluarga `excluded_*` adalah kebalikan `required_*`: field **harus kosong** pada kondisi tertentu.

- `excluded_unless=Type member`: harus kosong kecuali `Type` = `member`.
- Ada juga `excluded_if`, `excluded_with` (harus kosong kalau field lain diisi), `excluded_without`.

**Pakai kalau:** mencegah data yang tidak masuk akal, misalnya tamu mengirim poin member, atau diskon manual bersamaan dengan kupon.

```go
type Reward struct {
	Type   string `validate:"required,oneof=guest member"`
	Points int    `validate:"excluded_unless=Type member"`
}
err := validate.Struct(Reward{
	Type:   kind,
	Points: points,
})
// kind = "guest", points = 10
//   → Reward.Points gagal di
//   'excluded_unless'
// kind = "member", points = 10 → <nil>
```

</div>

**Rekomendasi:** `required_if` untuk field yang bergantung pada pilihan, `required_without` di dua field untuk "minimal salah satu". Kalau syaratnya rumit, pindahkan ke validasi level struct (bagian Aturan sendiri). Detail di [Tag Bawaan](#validation--tag-bawaan).

## Struct bertingkat, slice, dan map

**Kegunaan:** alamat di dalam data user, daftar barang di pesanan, label atau limit berbentuk map.

**Input:** `items` = `[]Item`, `tags` = `[]string`, `limits` = `map[string]int`, `labels` = `map[string]string`, `billing` = `*Address`.

<div class="versions">

#### Struct di dalam struct ★

Field yang isinya struct **otomatis** ikut dicek, tanpa tag apa pun. Error memakai jalur lengkap: `User.Address.City`.

**Pakai kalau:** data bertingkat seperti alamat, profil, atau konfigurasi.

**Hati-hati:** tag `validate:"-"` di field struct membuat seluruh isinya tidak dicek.

```go
err := validate.Struct(u)
// u.Address kosong:
// User.Address.City gagal di 'required'
// User.Address.ZipCode gagal di 'required'
```

#### Pointer ke struct

Untuk field pointer:

- tanpa tag: `nil` dilewati, kalau terisi isinya dicek.
- `required`: tidak boleh `nil`, lalu isinya dicek.

**Pakai kalau:** bagian yang boleh tidak dikirim (alamat kantor), atau wajib dikirim tapi berbentuk objek (alamat penagihan).

```go
type Customer struct {
	Office  *Address // nil boleh
	Billing *Address `validate:"required"`
}
err := validate.Struct(Customer{
	Billing: billing,
})
// billing = nil
//   → Customer.Billing gagal di 'required'
// billing = &Address{}
//   → Customer.Billing.City gagal di
//   'required' (dan ZipCode)
```

#### Slice berisi struct: dive ★

`dive` artinya "setelah ini, cek setiap isi satu per satu". Untuk slice struct, setiap isi dicek dengan tag di struct `Item`.

- Tag **sebelum** `dive` untuk slice-nya (`required,min=1`), tag **sesudah** untuk setiap isi.
- Untuk `[]*Item`, pakai `dive,required` supaya isi `nil` ditolak.

**Pakai kalau:** item pesanan, daftar penerima, baris import.

**Hati-hati:** error memakai index mulai 0: `Order.Items[1].ProductID` adalah barang **kedua**.

```go
type Order struct {
	Items []Item `validate:"required,min=1,dive"`
}
err := validate.Struct(Order{Items: items})
// items = [{ProductID: "p1", Qty: 0}, {}]
// Order.Items[0].Qty gagal di 'gte'
// Order.Items[1].ProductID gagal di
// 'required'
// Order.Items[1].Qty gagal di 'gte'
```

#### Slice berisi struct tanpa dive

Tanpa `dive`, struct di dalam slice **tidak dicek sama sekali**. Hanya tag untuk slice-nya yang jalan.

**Pakai kalau:** tidak pernah sengaja. Kartu ini ada untuk menunjukkan jebakannya.

**Hati-hati:** ini berbeda dengan field struct biasa (otomatis dicek). Slice dan map **selalu** butuh `dive` supaya isinya dicek.

```go
type Order struct {
	Items []Item `validate:"required,min=1"`
}
err := validate.Struct(Order{Items: items})
// items = [{}] (ProductID kosong, Qty 0)
//   → <nil> ← isinya tidak dicek
```

#### Slice berisi teks

Untuk `[]string`, tag sesudah `dive` dipakai untuk setiap string.

- `unique` (sebelum `dive`) menolak isi yang kembar. Untuk slice struct: `unique=Email`.

**Pakai kalau:** tag artikel, daftar email undangan, daftar SKU.

```go
type Article struct {
	Tags []string `validate:"omitempty,unique,dive,required,max=5"`
}
err := validate.Struct(Article{Tags: tags})
// tags = ["go", "", "toolongtag"]
//   → Article.Tags[1] gagal di 'required'
//   Article.Tags[2] gagal di 'max'
// tags = ["go", "go"]
//   → Article.Tags gagal di 'unique'
```

#### Map: cek setiap value

Untuk map, tag sesudah `dive` dipakai untuk setiap **value**. Error memakai key-nya: `Plan.Limits[pro]`.

**Pakai kalau:** konfigurasi berbentuk map, seperti limit per paket atau harga per wilayah.

**Hati-hati:** `required` di map hanya menolak `nil`, jadi `{}` lolos. Tambahkan `min=1` sebelum `dive` kalau minimal harus ada satu isi. Tanpa `dive`, `gt=0` berarti "jumlah isi map > 0", bukan nilai di dalamnya.

```go
type Plan struct {
	Limits map[string]int `validate:"required,dive,gt=0"`
}
err := validate.Struct(Plan{Limits: limits})
// limits = {"free": 100, "pro": 0}
//   → Plan.Limits[pro] gagal di 'gt'
// limits = nil
//   → Plan.Limits gagal di 'required'
// limits = {}                      → <nil>
```

#### Map: cek key dan value

`keys ... endkeys` membungkus aturan untuk **key**. Tag setelah `endkeys` untuk value.

- `keys` harus **tepat** setelah `dive`.

**Pakai kalau:** key-nya juga dari user, misalnya label server atau atribut produk.

**Hati-hati:** `keys` tanpa `dive` di depannya membuat program **panic**: `'keys' tag must be immediately preceded by the 'dive' tag`.

```go
type Server struct {
	Labels map[string]string `validate:"dive,keys,alpha,min=2,max=10,endkeys,required"`
}
err := validate.Struct(Server{
	Labels: labels,
})
// labels = {"e": "prod"}
//   → Server.Labels[e] gagal di 'min' (key)
// labels = {"env": ""}
//   → Server.Labels[env] gagal di
//   'required' (value)
```

</div>

**Rekomendasi:** struct di dalam struct otomatis dicek. Slice dan map selalu butuh `dive`, dan tambahkan `min=1` kalau tidak boleh kosong. Detail di [Slice, Map & Nested Struct](#validation--koleksi-nested).

## Membaca error

**Kegunaan:** mengubah hasil validasi menjadi respons API (status 422 dengan daftar field yang salah), dan membedakan salah input dengan bug di kode.

**Input:** `err` = hasil `validate.Struct(...)`, `trans` = translator bahasa Indonesia.

<div class="versions">

#### errors.As ke ValidationErrors ★

`errors.As` mengecek apakah `err` berisi `validator.ValidationErrors` (daftar field yang gagal). Kalau ya, `verrs` terisi dan bisa di-loop.

- `fe.Field()`: nama field. `fe.Tag()`: aturan yang gagal. `fe.Param()`: parameternya (string), misalnya `"8"` dari `min=8`.

**Pakai kalau:** semua handler. Ini cara paling aman membaca error validasi.

**Hati-hati:** kalau `errors.As` mengembalikan `false`, error-nya bukan error validasi (lihat kartu InvalidValidationError).

```go
var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	for _, fe := range verrs {
		fmt.Println(
			fe.Field(),
			fe.Tag(),
			fe.Param(),
		)
	}
}
// Name min 3
// Email email
// Age gte 17
// Password min 8
```

#### Type assertion langsung

`err.(validator.ValidationErrors)` memaksa error dianggap `ValidationErrors`.

**Pakai kalau:** hanya di contoh singkat atau test, di mana argumennya pasti struct.

**Hati-hati:** kalau error-nya `*validator.InvalidValidationError` (misalnya `validate.Struct(nil)`), program **panic**: `interface conversion: error is *validator.InvalidValidationError, not validator.ValidationErrors`.

```go
for _, fe := range
	err.(validator.ValidationErrors) {
	fmt.Println(fe.Field(), fe.Tag())
}
```

#### Membedakan bug dan salah input ★

`*validator.InvalidValidationError` muncul kalau `validate.Struct` diberi sesuatu yang bukan struct: `nil`, angka, atau pointer `nil`. Pesannya seperti `validator: (nil)`.

- Ini salah programmer, bukan user. Balas `500` dan catat di log.
- `ValidationErrors` adalah salah input user. Balas `400`/`422`.

**Pakai kalau:** handler produksi yang perlu status HTTP yang benar.

```go
var invalid *validator.InvalidValidationError
if errors.As(err, &invalid) {
	log.Println(
		"bug: validate.Struct dipanggil dengan",
		invalid,
	)
}
// validate.Struct(nil)
//   → bug: validate.Struct dipanggil dengan
//   validator: (nil)
```

#### Jalur lengkap untuk data bertingkat

- `fe.Field()` hanya nama terakhir: `qty`.
- `fe.Namespace()` jalur lengkap: `Order.items[1].qty`. Buang nama struct di depan (sampai titik pertama) supaya frontend menerima `items[1].qty`.
- `fe.StructNamespace()` jalur dengan nama Go: `Order.Items[1].Qty`.

**Pakai kalau:** body berisi slice atau struct bertingkat. Dengan `Field()` saja, frontend tidak tahu `qty` di barang yang mana.

```go
for _, fe := range verrs {
	ns := fe.Namespace()
	path := ns[strings.IndexByte(
		ns,
		'.',
	)+1:]
	fmt.Println(path, fe.Tag())
}
// dengan RegisterTagNameFunc:
// items[0].qty gte
// items[1].product_id required
// items[1].qty gte
```

#### Pesan siap tampil: Translate

Paket terjemahan mengubah setiap error menjadi kalimat. `trans` dibuat dari `universal-translator` dan didaftarkan dengan `id_translations.RegisterDefaultTranslations`.

- `fe.Translate(trans)`: satu pesan.
- `verrs.Translate(trans)`: map dengan key jalur field (`RegisterRequest.email`) dan value pesannya.

**Pakai kalau:** pesan untuk user dalam satu atau beberapa bahasa, tanpa menulis `switch` untuk setiap tag.

**Hati-hati:** tag buatan sendiri dan kode tag dari `ReportError` tidak punya terjemahan, jadi yang keluar pesan teknis bahasa Inggris. Daftarkan kalimatnya dengan `RegisterTranslation`.

```go
for _, fe := range verrs {
	fmt.Println(fe.Translate(trans))
}
// dengan RegisterTagNameFunc:
// panjang minimal name adalah 3 karakter
// email harus berupa alamat email yang
// valid
// age harus 17 atau lebih besar
// panjang minimal password adalah 8
// karakter
```

</div>

**Rekomendasi:** `errors.As` untuk dua jenis error, `Namespace()` untuk jalur field, dan `Translate` (atau `switch fe.Tag()` kalau pesannya sedikit) untuk kalimat ke user. Detail di [Error Handling](#validation--error-handling) dan [Pesan Error & Terjemahan](#validation--terjemahan).

## Aturan sendiri

**Kegunaan:** aturan yang tidak ada di tag bawaan: format username, kode OTP, "minimal satu kontak", aturan yang butuh data dari request, atau tipe pembungkus seperti `sql.NullString`.

**Input:** `ctx` = context berisi daftar username terlarang, `name` = string.

<div class="versions">

#### Alias: nama untuk gabungan tag

`RegisterAlias` memberi nama untuk gabungan tag yang sering diulang. `validate:"password"` sama dengan `validate:"required,min=8,max=72"`.

- `fe.Tag()` berisi nama alias (`password`), `fe.ActualTag()` berisi tag asli yang gagal (`min`).

**Pakai kalau:** aturan yang sama dipakai di banyak struct (password, nama, nomor telepon). Kalau aturannya berubah, cukup ubah di satu tempat.

**Hati-hati:** `Translate` mencoba terjemahan tag aslinya, tapi tidak selalu berhasil. Untuk alias ini, `min` diterjemahkan, sedangkan `required` keluar sebagai pesan teknis bahasa Inggris. Daftarkan terjemahan untuk alias-nya sendiri supaya pesannya konsisten.

```go
validate.RegisterAlias(
	"password",
	"required,min=8,max=72",
)

type SignUp struct {
	Password string `validate:"password"`
}
err := validate.Struct(SignUp{
	Password: name,
})
// name = "123"
//   → Tag() = "password", ActualTag() =
//   "min", Param() = "8"
```

#### Tag baru: RegisterValidation ★

Fungsi `func(fl validator.FieldLevel) bool` dipanggil untuk setiap field bertag itu. `fl.Field()` berisi nilainya. `true` = valid.

**Pakai kalau:** format khusus satu field, misalnya username dengan regex.

**Hati-hati:** fungsinya **tetap dipanggil** untuk `""` (jadi tambahkan `omitempty` untuk field opsional). Untuk pointer `nil`, field langsung gagal. Nama tag yang mengandung `,` `|` `=` atau sama dengan tag khusus (`required`, `dive`, ...) membuat **panic**, bukan error.

```go
var usernameRe = regexp.MustCompile(
	`^[a-z0-9_]{3,20}$`,
)

validate.RegisterValidation(
	"username",
	func(fl validator.FieldLevel) bool {
		return usernameRe.MatchString(
			fl.Field().String(),
		)
	},
)
// tag: validate:"required,username"
// "Jason!"
//   → gagal di 'username', "jason_01" →
//   <nil>
```

#### Tag baru dengan parameter

Parameter setelah `=` dibaca dengan `fl.Param()`, selalu berupa string. Ubah dulu ke angka dengan `strconv.Atoi`.

**Pakai kalau:** aturan yang sama dengan angka berbeda, misalnya `digits=6` untuk OTP dan `digits=4` untuk PIN.

**Hati-hati:** parameter yang salah tulis (`digits=abc`) adalah bug di kode. `panic` di sini membantu bug itu ketahuan saat test.

```go
validate.RegisterValidation(
	"digits",
	func(fl validator.FieldLevel) bool {
		n, err := strconv.Atoi(fl.Param())
		if err != nil {
			panic(
				"digits: parameter harus angka",
			)
		}
		s := fl.Field().String()
		return len(s) == n && strings.Trim(
			s,
			"0123456789",
		) == ""
	},
)
// tag: validate:"required,digits=6"
// "12345"
//   → gagal di 'digits' (Param() = "6"),
//   "123456" → <nil>
```

#### Aturan untuk seluruh struct ★

`RegisterStructValidation` menjalankan fungsi untuk seluruh struct. Kesalahan dilaporkan dengan `sl.ReportError(nilai, namaUntukFrontend, namaGo, kodeTag, param)`.

- Fungsinya jalan **setelah** tag field selesai dicek, dan tetap jalan walaupun ada tag yang gagal.
- `kodeTag` bebas (misalnya `email_or_phone`), tidak perlu didaftarkan.

**Pakai kalau:** aturan yang melibatkan beberapa field sekaligus, misalnya "minimal salah satu" dengan logika rumit, atau rentang tanggal dengan batas hari.

```go
type ContactForm struct {
	Email string `json:"email" validate:"omitempty,email"`
	Phone string `json:"phone" validate:"omitempty,e164"`
}

validate.RegisterStructValidation(func(
	sl validator.StructLevel,
) {
	c := sl.Current().
		Interface().(ContactForm)
	if c.Email == "" && c.Phone == "" {
		sl.ReportError(
			c.Email,
			"email",
			"Email",
			"email_or_phone",
			"",
		)
		sl.ReportError(
			c.Phone,
			"phone",
			"Phone",
			"email_or_phone",
			"",
		)
	}
}, ContactForm{})
// keduanya kosong
//   → ContactForm.email dan
//   ContactForm.phone gagal di
//   'email_or_phone'
```

#### Aturan yang butuh data request

`RegisterValidationCtx` sama seperti `RegisterValidation`, tapi fungsinya juga menerima `context`. Context dikirim lewat `StructCtx`/`VarCtx`.

**Pakai kalau:** aturan yang butuh data dari luar struct, misalnya daftar username terlarang, tenant aktif, atau koneksi database.

**Hati-hati:** kalau dipanggil dengan `Struct`/`Var` biasa (tanpa `Ctx`), context-nya kosong. Contoh di bawah jadi meloloskan `root`.

```go
type ctxKey string

validate.RegisterValidationCtx(
	"not_banned",
	func(
		ctx context.Context,
		fl validator.FieldLevel,
	) bool {
		banned, _ := ctx.Value(
			ctxKey("banned"),
		).([]string)
		return !slices.Contains(
			banned,
			fl.Field().String(),
		)
	},
)
err := validate.VarCtx(
	ctx,
	name,
	"required,not_banned",
)
// ctx berisi ["admin", "root"], name =
// "root"
//   → gagal di 'not_banned'
// validate.Var(name, "required,not_banned")
//   → <nil> (tanpa ctx)
```

#### Tipe pembungkus: RegisterCustomTypeFunc

Tipe seperti `sql.NullString` adalah struct yang membungkus nilai. `RegisterCustomTypeFunc` membuka bungkusnya dan mengembalikan nilai biasa, yang lalu dicek dengan tag.

- `sql.Null*` punya method `Value()` yang mengembalikan isinya, atau `nil` kalau NULL.

**Pakai kalau:** field bertipe `sql.NullString`, `sql.NullInt64`, decimal, atau tipe pembungkus lain.

**Hati-hati:** tanpa fungsi ini, tag seperti `min=3` pada `sql.NullString` membuat program **panic**: `Bad field type sql.NullString`.

```go
validate.RegisterCustomTypeFunc(func(
	v reflect.Value,
) any {
	if valuer, ok :=
		v.Interface().(driver.Valuer); ok {
		if val, err :=
			valuer.Value(); err == nil {
			return val
		}
	}
	return nil
}, sql.NullString{})
// Nickname sql.NullString
// `validate:"required,min=3"`
// NULL
//   → gagal di 'required', "ab" → gagal di
//   'min'
```

</div>

**Rekomendasi:** alias untuk gabungan tag yang berulang, `RegisterValidation` untuk format satu field, `RegisterStructValidation` untuk aturan antar field. Daftarkan semuanya saat setup, sebelum validasi pertama. Detail di [Alias & Custom Validation](#validation--alias-custom) dan [Struct Level & Custom Type](#validation--struct-level).
