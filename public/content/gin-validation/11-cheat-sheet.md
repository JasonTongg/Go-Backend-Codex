Ringkasan syntax validasi Gin untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di halaman ini dijalankan dengan Gin v1.12.0 dan validator v10.30.1 (versi yang dibawa Gin), lewat `ShouldBind...` di handler Gin.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menyiapkan validator dan membaca request",
      "hint": "Engine · ShouldBindJSON · ShouldBindQuery",
      "q": "Bagian mana?",
      "options": [
        {
          "label": "Pengaturan sekali di main",
          "hint": "binding.Validator.Engine()",
          "q": "Pengaturan apa?",
          "options": [
            {
              "label": "Mengambil validator milik Gin",
              "hint": "binding.Validator.Engine()",
              "cards": ["Menyiapkan validator Gin / Ambil engine Gin ★"]
            },
            {
              "label": "Nama field di error mengikuti JSON",
              "hint": "RegisterTagNameFunc",
              "cards": ["Menyiapkan validator Gin / Nama field mengikuti JSON ★"]
            },
            {
              "label": "Urutan setup dan router",
              "hint": "SetupValidator() → gin.New()",
              "cards": ["Menyiapkan validator Gin / Daftarkan sebelum request pertama"]
            }
          ]
        },
        {
          "label": "Membaca data dari request",
          "hint": "ShouldBindJSON · Query · Uri · Header",
          "q": "Datanya dari mana?",
          "options": [
            {
              "label": "Body JSON",
              "hint": "ShouldBindJSON",
              "cards": ["Membaca input / Body JSON: ShouldBindJSON ★"]
            },
            {
              "label": "Query string (?page=2)",
              "hint": "ShouldBindQuery + form",
              "cards": ["Membaca input / Query string: ShouldBindQuery ★"]
            },
            {
              "label": "Path parameter (/users/:id)",
              "hint": "ShouldBindUri + uri",
              "cards": ["Membaca input / Path parameter: ShouldBindUri"]
            },
            {
              "label": "Header (API key, token)",
              "hint": "ShouldBindHeader + header",
              "cards": ["Membaca input / Header: ShouldBindHeader"]
            },
            {
              "label": "Form HTML atau JSON, ikut Content-Type",
              "hint": "ShouldBind",
              "cards": ["Membaca input / Form atau JSON: ShouldBind"]
            },
            {
              "label": "Upload file",
              "hint": "ShouldBind + *multipart.FileHeader",
              "cards": ["Membaca input / Upload file: multipart"]
            },
            {
              "label": "Membaca body yang sama dua kali",
              "hint": "ShouldBindBodyWithJSON",
              "cards": ["Membaca input / Body dua kali: ShouldBindBodyWithJSON"]
            }
          ]
        },
        {
          "label": "Bind atau ShouldBind",
          "hint": "ShouldBindJSON · BindJSON",
          "q": "Siapa yang menulis response saat gagal?",
          "options": [
            {
              "label": "Saya sendiri (422, pesan sendiri)",
              "hint": "ShouldBindJSON",
              "cards": ["Bind atau ShouldBind / ShouldBindJSON ★"]
            },
            {
              "label": "Gin langsung membalas 400",
              "hint": "BindJSON",
              "cards": ["Bind atau ShouldBind / BindJSON"]
            }
          ]
        }
      ]
    },
    {
      "label": "Menulis aturan di tag binding",
      "hint": "required · min · email · oneof",
      "q": "Aturan seperti apa?",
      "options": [
        {
          "label": "Menggabungkan aturan",
          "hint": ", · | · omitempty · -",
          "q": "Cara menggabungkan?",
          "options": [
            {
              "label": "Semua aturan harus lolos",
              "hint": "required,min=3,max=10",
              "cards": ["Syntax tag binding / Koma = DAN ★"]
            },
            {
              "label": "Salah satu aturan cukup",
              "hint": "email|e164",
              "cards": ["Syntax tag binding / Garis tegak = ATAU"]
            },
            {
              "label": "Boleh kosong, kalau diisi dicek",
              "hint": "omitempty",
              "cards": ["Syntax tag binding / omitempty: boleh kosong ★"]
            },
            {
              "label": "Jangan cek field ini",
              "hint": "binding:\"-\"",
              "cards": ["Syntax tag binding / Strip: lewati field"]
            }
          ]
        },
        {
          "label": "Panjang, batas angka, pilihan",
          "hint": "min · max · len · gte · lte · oneof",
          "q": "Yang dibatasi apa?",
          "options": [
            {
              "label": "Panjang teks",
              "hint": "min · max",
              "cards": ["Panjang dan batas nilai / Panjang teks: min/max ★"]
            },
            {
              "label": "Panjang tepat (kode pos, OTP)",
              "hint": "len + numeric",
              "cards": ["Panjang dan batas nilai / Panjang tepat: len"]
            },
            {
              "label": "Nilai angka",
              "hint": "gte · lte",
              "cards": ["Panjang dan batas nilai / Batas angka: gte/lte ★"]
            },
            {
              "label": "Jumlah isi slice",
              "hint": "required,min=1,max=3",
              "cards": ["Panjang dan batas nilai / Jumlah isi slice"]
            },
            {
              "label": "Hanya nilai tertentu",
              "hint": "oneof",
              "cards": ["Panjang dan batas nilai / Pilihan tetap: oneof ★"]
            }
          ]
        },
        {
          "label": "Format teks",
          "hint": "email · url · uuid · e164 · datetime",
          "q": "Format apa?",
          "options": [
            {
              "label": "Email",
              "hint": "email",
              "cards": ["Format / Email ★"]
            },
            {
              "label": "URL",
              "hint": "url · http_url",
              "cards": ["Format / URL: url dan http_url"]
            },
            {
              "label": "UUID",
              "hint": "uuid · uuid4",
              "cards": ["Format / UUID"]
            },
            {
              "label": "Nomor HP",
              "hint": "e164",
              "cards": ["Format / Nomor HP: e164"]
            },
            {
              "label": "Tanggal dalam teks",
              "hint": "datetime=2006-01-02",
              "cards": ["Format / Tanggal: datetime"]
            },
            {
              "label": "Angka atau huruf saja",
              "hint": "numeric · number · alphanum",
              "cards": ["Format / Angka dan huruf: numeric, number, alphanum"]
            },
            {
              "label": "Awalan, kata terlarang, isi unik",
              "hint": "startswith · excludes · unique",
              "cards": ["Format / Isi teks dan slice: startswith, excludes, unique"]
            }
          ]
        },
        {
          "label": "Membandingkan dengan field lain",
          "hint": "eqfield · gtfield · nefield",
          "q": "Perbandingannya?",
          "options": [
            {
              "label": "Harus sama (konfirmasi password)",
              "hint": "eqfield",
              "cards": ["Membandingkan field / Sama: eqfield ★"]
            },
            {
              "label": "Harus lebih besar (tanggal akhir)",
              "hint": "gtfield",
              "cards": ["Membandingkan field / Lebih besar: gtfield"]
            },
            {
              "label": "Harus beda (password baru)",
              "hint": "nefield",
              "cards": ["Membandingkan field / Beda: nefield"]
            }
          ]
        },
        {
          "label": "Wajib hanya pada kondisi tertentu",
          "hint": "required_if · required_with · without",
          "q": "Kondisinya?",
          "options": [
            {
              "label": "Kalau field lain bernilai tertentu",
              "hint": "required_if",
              "cards": ["Wajib dengan syarat / required_if ★"]
            },
            {
              "label": "Kalau field lain diisi",
              "hint": "required_with",
              "cards": ["Wajib dengan syarat / required_with"]
            },
            {
              "label": "Minimal salah satu diisi",
              "hint": "required_without",
              "cards": ["Wajib dengan syarat / required_without ★"]
            },
            {
              "label": "Dilarang diisi pada kondisi tertentu",
              "hint": "excluded_if",
              "cards": ["Wajib dengan syarat / excluded_if"]
            }
          ]
        }
      ]
    },
    {
      "label": "Struct bertingkat, slice, dan map",
      "hint": "dive · keys · endkeys · *Address",
      "q": "Bentuk datanya?",
      "options": [
        {
          "label": "Struct di dalam struct",
          "hint": "Address / *Address + required",
          "q": "Objeknya wajib dikirim?",
          "options": [
            {
              "label": "Tidak, cukup cek isinya",
              "hint": "Address Address",
              "cards": ["Bertingkat, slice, dan map / Struct bertingkat ★"]
            },
            {
              "label": "Ya, objeknya wajib ada",
              "hint": "*Address + required",
              "cards": ["Bertingkat, slice, dan map / Pointer struct + required ★"]
            },
            {
              "label": "Kenapa required di struct tidak jalan?",
              "hint": "Address + required",
              "cards": ["Bertingkat, slice, dan map / required di struct biasa"]
            }
          ]
        },
        {
          "label": "Daftar dan map",
          "hint": "dive · keys,endkeys · []Item",
          "q": "Isinya apa?",
          "options": [
            {
              "label": "Daftar struct (item order)",
              "hint": "[]Item + dive",
              "cards": ["Bertingkat, slice, dan map / Slice of struct: dive ★"]
            },
            {
              "label": "Daftar string atau angka",
              "hint": "max=3,dive,min=2",
              "cards": ["Bertingkat, slice, dan map / Isi slice biasa: dive"]
            },
            {
              "label": "Map (key dan value)",
              "hint": "dive,keys,...,endkeys",
              "cards": ["Bertingkat, slice, dan map / Map: keys dan endkeys"]
            },
            {
              "label": "Body JSON berupa array",
              "hint": "[]Item · SliceValidationError",
              "cards": ["Bertingkat, slice, dan map / Array di level atas"]
            }
          ]
        }
      ]
    },
    {
      "label": "Error dan status code",
      "hint": "errors.As · 400 · 413 · 422",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Memilih status code",
          "hint": "ValidationErrors · MaxBytesError",
          "q": "Kasusnya?",
          "options": [
            {
              "label": "Membedakan JSON rusak dan isi salah",
              "hint": "errors.As(err, &verrs)",
              "cards": ["Error dan status code / 400 atau 422: errors.As"]
            },
            {
              "label": "Satu helper untuk semua status",
              "hint": "BindError(c, err)",
              "cards": ["Error dan status code / BindError ★"]
            },
            {
              "label": "Jenis-jenis error 400",
              "hint": "io.EOF · SyntaxError · UnmarshalTypeError",
              "cards": ["Error dan status code / Jenis error 400"]
            },
            {
              "label": "Menolak field JSON yang tidak dikenal",
              "hint": "EnableDecoderDisallowUnknownFields",
              "cards": ["Error dan status code / Field tidak dikenal"]
            },
            {
              "label": "Membatasi ukuran body",
              "hint": "MaxBodyBytes · http.MaxBytesReader",
              "cards": ["Error dan status code / Body terlalu besar: 413"]
            }
          ]
        },
        {
          "label": "Membaca isi error",
          "hint": "FieldErrors · fe.Field · fe.Tag",
          "q": "Bentuk yang diinginkan?",
          "options": [
            {
              "label": "Map field ke pesan untuk response",
              "hint": "FieldErrors(err)",
              "cards": ["Error dan status code / FieldErrors ★"]
            },
            {
              "label": "Membaca setiap error sendiri",
              "hint": "fe.Field · fe.Tag · fe.Param",
              "cards": ["Error dan status code / Membaca FieldError"]
            }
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
          "label": "Untuk satu field",
          "hint": "RegisterValidation · RegisterAlias",
          "q": "Bentuknya?",
          "options": [
            {
              "label": "Tag baru (format sendiri)",
              "hint": "RegisterValidation",
              "cards": ["Aturan sendiri / Tag baru: RegisterValidation ★"]
            },
            {
              "label": "Tag baru yang menerima parameter",
              "hint": "RegisterValidation + fl.Param()",
              "cards": ["Aturan sendiri / Tag dengan parameter"]
            },
            {
              "label": "Nama pendek untuk gabungan tag",
              "hint": "RegisterAlias",
              "cards": ["Aturan sendiri / Alias: RegisterAlias"]
            }
          ]
        },
        {
          "label": "Untuk beberapa field atau tipe khusus",
          "hint": "RegisterStructValidation · CustomType",
          "q": "Kasusnya?",
          "options": [
            {
              "label": "Aturan yang melibatkan beberapa field",
              "hint": "RegisterStructValidation",
              "cards": ["Aturan sendiri / Seluruh struct: RegisterStructValidation ★"]
            },
            {
              "label": "Field bertipe sql.NullString dan sejenisnya",
              "hint": "RegisterCustomTypeFunc",
              "cards": ["Aturan sendiri / Tipe pembungkus: RegisterCustomTypeFunc"]
            }
          ]
        }
      ]
    },
    {
      "label": "Pesan error dan terjemahan",
      "hint": "ut.New · RegisterTranslation",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Menyiapkan bahasa",
          "hint": "RegisterDefaultTranslations · FindTranslator",
          "q": "Bagian mana?",
          "options": [
            {
              "label": "Pesan bahasa Inggris dan Indonesia",
              "hint": "ut.New + RegisterDefaultTranslations",
              "cards": ["Pesan error dan terjemahan / Setup en + id ★"]
            },
            {
              "label": "Memilih bahasa dari header",
              "hint": "Accept-Language + FindTranslator",
              "cards": ["Pesan error dan terjemahan / Pilih dari Accept-Language ★"]
            }
          ]
        },
        {
          "label": "Menulis kalimat sendiri",
          "hint": "RegisterTranslation",
          "q": "Untuk tag apa?",
          "options": [
            {
              "label": "Aturan buatan sendiri",
              "hint": "RegisterTranslation(\"username\")",
              "cards": ["Pesan error dan terjemahan / Pesan aturan sendiri"]
            },
            {
              "label": "Mengganti kalimat tag bawaan",
              "hint": "RegisterTranslation(\"required\")",
              "cards": ["Pesan error dan terjemahan / Ganti kalimat bawaan"]
            }
          ]
        }
      ]
    },
    {
      "label": "Field opsional dan PATCH",
      "hint": "omitempty · omitnil · omitzero · *string",
      "q": "Kasusnya?",
      "options": [
        {
          "label": "Field boleh tidak diisi",
          "hint": "omitempty · omitzero",
          "q": "Apa yang dianggap kosong?",
          "options": [
            {
              "label": "Nilai kosong biasa (\"\", 0)",
              "hint": "omitempty",
              "cards": ["Opsional, pointer, dan PATCH / omitempty ★"]
            },
            {
              "label": "Slice kosong [] juga dianggap kosong",
              "hint": "omitzero",
              "cards": ["Opsional, pointer, dan PATCH / omitzero"]
            }
          ]
        },
        {
          "label": "Membedakan tidak dikirim dan dikirim kosong",
          "hint": "*string · omitnil · *int + required",
          "q": "Untuk apa?",
          "options": [
            {
              "label": "Validasi field PATCH",
              "hint": "*string + omitnil",
              "cards": ["Opsional, pointer, dan PATCH / omitnil + pointer ★"]
            },
            {
              "label": "Wajib, tapi 0 dan false sah",
              "hint": "*int · *bool + required",
              "cards": ["Opsional, pointer, dan PATCH / Pointer + required: 0 dan false sah"]
            },
            {
              "label": "Mengubah hanya field yang dikirim",
              "hint": "if req.Name != nil",
              "cards": ["Opsional, pointer, dan PATCH / PATCH: ubah yang dikirim saja ★"]
            }
          ]
        }
      ]
    },
    {
      "label": "Memakai validator sendiri",
      "hint": "binding.StructValidator · SetTagName",
      "q": "Pilihannya?",
      "options": [
        {
          "label": "Tetap pakai validator Gin",
          "hint": "Engine() + tag binding",
          "q": "Yakin cukup?",
          "options": [
            {
              "label": "Ya, cukup daftarkan ke engine Gin",
              "hint": "Engine().(*validator.Validate)",
              "cards": ["Mengganti validator Gin / Tetap validator bawaan ★"]
            },
            {
              "label": "Hanya ingin tag validate",
              "hint": "SetTagName(\"validate\")",
              "cards": ["Mengganti validator Gin / SetTagName(\"validate\")"]
            }
          ]
        },
        {
          "label": "Ganti dengan validator milik aplikasi",
          "hint": "binding.Validator = adapter",
          "q": "Bentuknya?",
          "options": [
            {
              "label": "Satu validator untuk handler dan service",
              "hint": "ValidateStruct · Engine",
              "cards": ["Mengganti validator Gin / Adapter StructValidator"]
            },
            {
              "label": "Bandingkan dulu dengan validator bawaan",
              "hint": "Engine() + tag binding",
              "cards": ["Mengganti validator Gin / Tetap validator bawaan ★"]
            }
          ]
        }
      ]
    }
  ]
}
```

## Struct yang dipakai

```go
type RegisterRequest struct {
	Name     string `json:"name" binding:"required,min=3"`
	Email    string `json:"email" binding:"required,email"`
	Age      int    `json:"age" binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

Kecuali disebut lain:

- kode kartu ada **di dalam handler**: `c` adalah `*gin.Context`;
- `v` adalah validator milik Gin: `v := binding.Validator.Engine().(*validator.Validate)`;
- `RegisterTagNameFunc` dari kartu "Nama field mengikuti JSON" sudah dipasang, jadi nama field di error memakai nama `json`/`form`/`uri`/`header`;
- hasil ditulis sebagai `field gagal di 'tag'`, artinya jalur field (tanpa nama struct) dan `fe.Tag()` dari setiap error;
- `SetupValidator()`, `fieldName`, `FieldErrors(err)`, `BindError(c, err)`, `MaxBodyBytes(limit)`, dan `customMessages` adalah helper dari bab [Error Handling](#gin-validation--error-handling) dan [Aturan Sendiri](#gin-validation--custom). `FieldErrors` mengubah error validasi menjadi map `field → pesan` (atau `nil` kalau bukan error validasi), `BindError` membalas 422, 400, 413, atau 500.

## Menyiapkan validator Gin

**Kegunaan:** pengaturan sekali di `main`, sebelum route dibuat: mengambil validator milik Gin, membuat nama field di error cocok dengan JSON, dan memastikan urutannya benar.

**Input:** tidak ada.

<div class="versions">

#### Ambil engine Gin ★

Gin menyimpan validatornya di variabel `binding.Validator`. `Engine()` mengembalikan objek validator v10 di baliknya.

- `.(*validator.Validate)` adalah type assertion: `Engine()` bertipe `any`, jadi perlu diubah ke tipe aslinya.
- `ok` bernilai `false` kalau `binding.Validator` sudah diganti dengan validator lain.
- Validator ini dibuat Gin dengan `validator.New()` lalu `SetTagName("binding")`, saat pertama kali dipakai.

**Pakai kalau:** mendaftarkan apa pun ke validator Gin: nama field, aturan sendiri, terjemahan.

**Hati-hati:** Gin **tidak** memasang `WithRequiredStructEnabled`, dan option itu tidak bisa ditambahkan setelah validator dibuat. Akibatnya `required` pada field bertipe struct (bukan pointer) tidak berpengaruh.

```go
eng := binding.Validator.Engine()
v, ok := eng.(*validator.Validate)
if !ok {
	log.Fatal("bukan validator v10")
}
// v = validator milik Gin:
// tag "binding",
// tanpa WithRequiredStructEnabled
```

#### Nama field mengikuti JSON ★

`RegisterTagNameFunc(fieldName)` menentukan nama field yang dipakai di error. `fieldName` (dari bab Error Handling) mencoba tag `json`, `form`, `uri`, lalu `header`.

- `strings.SplitN(..., ",", 2)[0]` membuang bagian seperti `,omitempty` atau `,default=1`.
- Nama `-` atau tidak ada tag sama sekali: hasilnya `""` dan validator memakai nama Go.
- Didaftarkan di dalam `SetupValidator()`.

**Pakai kalau:** membuat API. Frontend mengenal `email`, bukan `Email`, dan `per_page`, bukan `PerPage`.

**Hati-hati:** parameter tag seperti `eqfield=Password` tetap memakai **nama Go**, dan nama itu ikut muncul di pesan terjemahan.

```go
func fieldName(
	f reflect.StructField,
) string {
	for _, k := range []string{
		"json", "form", "uri", "header",
	} {
		name := strings.SplitN(
			f.Tag.Get(k), ",", 2,
		)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return ""
}

// di SetupValidator():
// v.RegisterTagNameFunc(fieldName)
// sebelum: Email gagal di 'required'
// sesudah: email gagal di 'required'
```

#### Daftarkan sebelum request pertama

Validator menyimpan cache per struct saat struct itu pertama kali divalidasi. Semua pendaftaran harus terjadi sebelum itu.

- `SetupValidator()` mengambil engine dan mendaftarkan semuanya.
- Baru setelah itu router dibuat dan server dijalankan.

**Pakai kalau:** selalu. Taruh setup validator di baris pertama `main` (dan di `TestMain` untuk tes).

**Hati-hati:** kalau urutannya terbalik, tidak ada error. Struct yang sudah pernah divalidasi diam-diam tetap memakai pengaturan lama (sudah dites: tetap `Email`, bukan `email`).

```go
func SetupValidator() {
	eng := binding.Validator.Engine()
	v := eng.(*validator.Validate)
	v.RegisterTagNameFunc(fieldName)
}

func main() {
	SetupValidator() // 1. daftarkan
	r := gin.New()   // 2. baru router
	r.POST("/users", register)
	r.Run(":8080")
}

// terbalik: struct yang sudah pernah
// divalidasi tetap memakai nama Go
```

</div>

**Rekomendasi:** satu `SetupValidator()` yang mengambil engine Gin dan memasang `RegisterTagNameFunc`, dipanggil paling awal di `main`. Detail di [Pengantar & Setup](#gin-validation--pengantar) dan [Error Handling](#gin-validation--error-handling).

## Membaca input

**Kegunaan:** membaca body JSON, query string, path parameter, header, form, atau file ke struct, lalu memvalidasinya sekaligus.

**Input:** request yang dikirim client ditulis di komentar setiap kartu.

<div class="versions">

#### Body JSON: ShouldBindJSON ★

`c.ShouldBindJSON(&req)` membaca body sebagai JSON ke `req`, lalu langsung menjalankan aturan di tag `binding`.

- Nama field JSON diambil dari tag `json`.
- Semua field yang gagal dikumpulkan sekaligus, satu error per field.
- `Content-Type` tidak dilihat: body selalu dibaca sebagai JSON.

**Pakai kalau:** `POST`, `PUT`, `PATCH` dengan body JSON. Ini yang paling sering dipakai.

**Hati-hati:** selalu kirim pointer (`&req`). Tanpa `&`, hasilnya error JSON, bukan error validasi.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
// body {"name":"Jo","email":"jo@",
// "age":15,"password":"123"}
// name gagal di 'min'
// email gagal di 'email'
// age gagal di 'gte'
// password gagal di 'min'
```

#### Query string: ShouldBindQuery ★

`c.ShouldBindQuery(&q)` membaca `?page=2&sort=price` ke struct, lalu memvalidasinya.

- Tag `form` menentukan nama parameter. `default=1` dipakai kalau parameter tidak dikirim atau kosong.
- Nilai default ikut divalidasi.
- Teks yang tidak bisa diubah ke angka gagal **sebelum** validasi dengan `*strconv.NumError`.

**Pakai kalau:** halaman daftar dengan filter, sort, dan paging.

**Hati-hati:** `default=` tidak berlaku untuk `?page=0`. Nilai `0` yang dikirim tetap dicek dan gagal di `min`.

```go
type ListQuery struct {
	Page int    `form:"page,default=1" binding:"min=1"`
	Sort string `form:"sort" binding:"omitempty,oneof=name price"`
}

var q ListQuery
err := c.ShouldBindQuery(&q)
// /products → Page 1, <nil>
// ?page=0&sort=stok
//   page gagal di 'min'
//   sort gagal di 'oneof'
// ?page=abc → *strconv.NumError
```

#### Path parameter: ShouldBindUri

`c.ShouldBindUri(&u)` membaca parameter route seperti `:id` ke struct.

- Tag `uri:"id"` harus sama dengan nama di route (`/users/:id`).
- Tipe `int` membuat `abc` gagal dengan `*strconv.NumError` (biasanya dibalas 400).

**Pakai kalau:** endpoint detail, update, atau delete dengan id di URL.

**Hati-hati:** pakai `gt=0`, bukan `required`, kalau ingin pesan "harus lebih besar dari 0". Dengan `required`, id `0` dilaporkan sebagai "wajib diisi".

```go
type UserURI struct {
	ID int `uri:"id" binding:"gt=0"`
}

// r.GET("/users/:id", getUser)
var u UserURI
err := c.ShouldBindUri(&u)
// /users/7   → ID 7, <nil>
// /users/0   → id gagal di 'gt'
// /users/abc → *strconv.NumError
```

#### Header: ShouldBindHeader

`c.ShouldBindHeader(&h)` membaca header HTTP ke struct.

- Tag `header` berisi nama header. Huruf besar-kecil tidak berpengaruh.
- Karena `RegisterTagNameFunc` membaca tag `header`, nama field di error adalah `X-Api-Key`.

**Pakai kalau:** API key, versi aplikasi, atau id request dari header.

**Hati-hati:** validasi bentuk header bukan autentikasi. Cocokkan nilainya dengan database atau secret di middleware.

```go
type AuthHeader struct {
	Token string `header:"X-Api-Key" binding:"required,len=8"`
}

var h AuthHeader
err := c.ShouldBindHeader(&h)
// tanpa header
//   X-Api-Key gagal di 'required'
// X-Api-Key: abc
//   X-Api-Key gagal di 'len'
// x-api-key: abcd1234 → <nil>
```

#### Form atau JSON: ShouldBind

`c.ShouldBind(&f)` memilih cara membaca dari method dan `Content-Type`.

- `application/json` dibaca sebagai JSON (tag `json`).
- `application/x-www-form-urlencoded` dan `multipart/form-data` dibaca sebagai form (tag `form`).
- `GET` dibaca dari query string.

**Pakai kalau:** satu endpoint harus menerima form HTML dan JSON sekaligus.

**Hati-hati:** `POST` tanpa `Content-Type` dibaca sebagai **form**. Body JSON-nya diabaikan, dan semua field gagal di `required`.

```go
type LoginForm struct {
	Email    string `form:"email" json:"email" binding:"required,email"`
	Password string `form:"password" json:"password" binding:"required"`
}

var f LoginForm
err := c.ShouldBind(&f)
// JSON {"email":"jo@"}
//   email gagal di 'email'
//   password gagal di 'required'
// form email=jo@&password=x
//   email gagal di 'email'
// POST tanpa Content-Type + JSON
//   email gagal di 'required'
//   password gagal di 'required'
```

#### Upload file: multipart

Field bertipe `*multipart.FileHeader` diisi dari file di request `multipart/form-data`.

- `binding:"required"` pada field file berarti file wajib dikirim.
- Field teks biasa di form yang sama dibaca dengan tag `form`.

**Pakai kalau:** upload foto profil, dokumen, atau gambar produk.

**Hati-hati:** validator tidak mengecek ukuran atau jenis file. Cek `f.Avatar.Size` dan isi file sendiri setelah bind.

```go
type AvatarForm struct {
	Name   string                `form:"name" binding:"required"`
	Avatar *multipart.FileHeader `form:"avatar" binding:"required"`
}

var f AvatarForm
err := c.ShouldBind(&f)
// name=Andi + file andi.png
//   → <nil>, f.Avatar.Filename
//     = "andi.png"
// tanpa file
//   avatar gagal di 'required'
```

#### Body dua kali: ShouldBindBodyWithJSON

`ShouldBindBodyWithJSON` menyimpan body di context setelah dibaca pertama kali, jadi bisa di-bind lagi ke struct lain.

- Panggilan pertama membaca body dan menyimpannya.
- Panggilan berikutnya memakai salinan yang tersimpan.

**Pakai kalau:** isi body menentukan struct mana yang dipakai, misalnya `type` menentukan aturan pembayaran.

**Hati-hati:** `ShouldBindJSON` dua kali **tidak** bisa. Body sudah habis dibaca, jadi panggilan kedua mengembalikan `EOF`.

```go
type PayType struct {
	Type string `json:"type" binding:"required,oneof=card bank"`
}
type CardPay struct {
	Card string `json:"card" binding:"required,len=16"`
}

var a PayType
var b CardPay
err1 := c.ShouldBindBodyWithJSON(&a)
err2 := c.ShouldBindBodyWithJSON(&b)
// body {"type":"card","card":"123"}
// err1 → <nil>
// err2 → card gagal di 'len'
// dengan ShouldBindJSON: err2 → EOF
```

</div>

**Rekomendasi:** `ShouldBindJSON` untuk body, `ShouldBindQuery` untuk filter, `ShouldBindUri` untuk id di URL. Detail di [Tag binding & Sumber Data](#gin-validation--binding-sumber).

## Bind atau ShouldBind

**Kegunaan:** memilih siapa yang menulis response saat bind gagal: kamu sendiri, atau Gin.

**Input:** body `{}` dikirim ke handler `RegisterRequest`.

<div class="versions">

#### ShouldBindJSON ★

`ShouldBind...` hanya mengembalikan error. Response sepenuhnya ditentukan handler.

- Kamu bebas memilih status (400, 413, 422) dan bentuk body.

**Pakai kalau:** selalu, terutama kalau API memakai 422 untuk error validasi.

**Hati-hati:** setelah mengirim response error, tetap `return`. Kalau tidak, kode di bawahnya ikut jalan.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
// body {} → status 422
```

#### BindJSON

`Bind...` (tanpa "Should") memanggil `c.AbortWithError(400, err)` sendiri kalau gagal.

- Status 400 langsung ditulis dan terkunci.
- Error tetap dikembalikan, tapi status tidak bisa diganti lagi.

**Pakai kalau:** prototipe cepat yang cukup membalas 400 tanpa body khusus.

**Hati-hati:** `c.JSON(422, ...)` sesudahnya tetap terkirim dengan status **400**, dan Gin mencetak peringatan di log debug.

```go
var req RegisterRequest
err := c.BindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
// body {} → status tetap 400
// [WARNING] Headers were already
// written. Wanted to override
// status code 400 with 422
```

</div>

**Rekomendasi:** selalu `ShouldBind...`. Detail di [Tag binding & Sumber Data](#gin-validation--binding-sumber).

## Syntax tag binding

**Kegunaan:** menggabungkan beberapa aturan di satu field: wajib dan panjang minimal, email atau nomor HP, opsional, atau dilewati.

**Input:** body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### Koma = DAN ★

Aturan dipisah koma dan dicek dari kiri ke kanan. Semuanya harus lolos.

- Pengecekan berhenti di aturan pertama yang gagal, jadi satu field paling banyak punya satu error.

**Pakai kalau:** hampir semua field: `required` lalu aturan bentuk dan panjang.

**Hati-hati:** jangan beri spasi setelah koma. `required, min=3` membuat validator panic saat struct pertama kali dicek: `Undefined validation function ' min' on field 'Name'`.

```go
type Profile struct {
	Name string `json:"name" binding:"required,min=3,max=10"`
}
// {}
//   name gagal di 'required'
// {"name":"Jo"}
//   name gagal di 'min'
// {"name":"Jonathan Santoso"}
//   name gagal di 'max'
// {"name":"Jason"} → <nil>
```

#### Garis tegak = ATAU

`|` di antara dua tag berarti cukup salah satu yang lolos.

- `fe.Tag()` untuk error-nya adalah gabungan seluruhnya: `email|e164`.

**Pakai kalau:** satu field menerima dua format, misalnya kontak berupa email atau nomor HP.

**Hati-hati:** terjemahan bawaan tidak punya kalimat untuk `email|e164`, jadi pesannya teknis. Daftarkan kalimat sendiri.

```go
type Contact struct {
	Contact string `json:"contact" binding:"required,email|e164"`
}
// "jo@mail.com"   → <nil>
// "+628123456789" → <nil>
// "0812"
//   contact gagal di 'email|e164'
// {}
//   contact gagal di 'required'
```

#### omitempty: boleh kosong ★

`omitempty` di depan membuat field yang kosong dilewati. Kalau diisi, aturan sesudahnya tetap dicek.

- "Kosong" berarti zero value: `""`, `0`, `false`, atau `nil`.

**Pakai kalau:** field opsional seperti nickname atau nomor HP kedua.

**Hati-hati:** "tidak dikirim" dan `""` sama-sama dilewati, karena keduanya menjadi `""`. Untuk membedakannya, pakai pointer (bagian Opsional, pointer, dan PATCH).

```go
type Nick struct {
	Nick string `json:"nick" binding:"omitempty,min=3"`
}
// {}            → <nil>
// {"nick":""}   → <nil>
// {"nick":"ab"}
//   nick gagal di 'min'
// {"nick":"abc"} → <nil>
```

#### Strip: lewati field

`binding:"-"` membuat validator tidak memeriksa field itu sama sekali, termasuk isi struct di dalamnya.

**Pakai kalau:** field yang diisi server, bukan client, misalnya data hasil lookup atau metadata.

**Hati-hati:** field-nya tetap diisi dari JSON. Kalau client tidak boleh mengirimnya, pakai juga `json:"-"`.

```go
type Note struct {
	Name string  `json:"name" binding:"required"`
	Meta Address `json:"meta" binding:"-"`
}
// {"name":"x"} → <nil>
// (Meta.City yang required
// tidak dicek)
```

</div>

**Rekomendasi:** koma untuk menggabungkan, `omitempty` di depan untuk field opsional. Detail di [Tag binding & Sumber Data](#gin-validation--binding-sumber).

## Panjang dan batas nilai

**Kegunaan:** panjang nama dan password, batas umur, jumlah tag, status yang hanya boleh nilai tertentu.

**Input:** body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### Panjang teks: min/max ★

Pada `string`, `min` dan `max` menghitung **jumlah karakter**.

- Huruf seperti `Á` dihitung satu karakter, bukan jumlah byte.

**Pakai kalau:** nama, username, password, judul.

**Hati-hati:** arti `min`/`max` bergantung tipe: pada angka artinya nilai, pada slice artinya jumlah isi.

```go
type Str struct {
	Name string `json:"name" binding:"min=3,max=20"`
}
// "Jo" → name gagal di 'min'
// "Jonathan Santoso Wijaya"
//   name gagal di 'max'
// "Jason" → <nil>
// "Ádi"   → <nil> (3 karakter)
```

#### Panjang tepat: len

`len=5` mewajibkan panjang tepat 5 karakter. `numeric` memastikan isinya angka.

**Pakai kalau:** kode pos, OTP, NIK, kode negara.

**Hati-hati:** `len` saja meloloskan `"abcde"`. Tambahkan `numeric` kalau harus angka. Kode pos disimpan sebagai `string` supaya angka 0 di depan tidak hilang.

```go
type Zip struct {
	Zip string `json:"zip" binding:"len=5,numeric"`
}
// "1234"  → zip gagal di 'len'
// "abcde" → zip gagal di 'numeric'
// "12345" → <nil>
```

#### Batas angka: gte/lte ★

`gte` (lebih besar atau sama) dan `lte` (lebih kecil atau sama) membandingkan nilai angka.

- Ada juga `gt` dan `lt` untuk batas yang tidak termasuk.

**Pakai kalau:** umur, jumlah, harga, nomor halaman.

**Hati-hati:** field yang tidak dikirim bernilai `0`, jadi `{}` gagal di `gte`. Pada `string`, `lte=5` membandingkan **panjang**: `"100"` lolos karena panjangnya 3.

```go
type Num struct {
	Age int `json:"age" binding:"gte=17,lte=120"`
}
// {"age":15}  → age gagal di 'gte'
// {"age":17}  → <nil>
// {"age":121} → age gagal di 'lte'
// {}          → age gagal di 'gte'
```

#### Jumlah isi slice

Pada slice, `min` dan `max` menghitung jumlah isi.

- `required` pada slice hanya menolak `nil` (field tidak dikirim).

**Pakai kalau:** minimal satu barang di keranjang, maksimal 3 tag.

**Hati-hati:** `[]` lolos `required`. Untuk "minimal satu isi", tambahkan `min=1`.

```go
type Tags struct {
	Tags []string `json:"tags" binding:"required,min=1,max=3"`
}
// {}           → tags gagal di 'required'
// {"tags":[]}  → tags gagal di 'min'
// ["a"]        → <nil>
// ["a","b","c","d"]
//   tags gagal di 'max'
```

#### Pilihan tetap: oneof ★

`oneof` hanya menerima nilai di daftar, dipisah spasi.

**Pakai kalau:** status, role, metode pembayaran, urutan sort.

**Hati-hati:** huruf besar-kecil dibedakan (`"PAID"` gagal). Pakai `oneofci` kalau boleh beda huruf. Nilai yang mengandung spasi bisa ditulis dengan tanda kutip satu: `oneof='a b' c`.

```go
type Order struct {
	Status string `json:"status" binding:"required,oneof=pending paid shipped"`
}
// "paid" → <nil>
// "PAID" → status gagal di 'oneof'
// "done" → status gagal di 'oneof'
// {}     → status gagal di 'required'
```

</div>

**Rekomendasi:** `min`/`max` untuk teks, `gte`/`lte` untuk angka, `oneof` untuk pilihan tetap. Daftar lengkap di [Aturan Bawaan](#gin-validation--tag-bawaan).

## Format

**Kegunaan:** memastikan teks berbentuk email, URL, UUID, nomor HP, tanggal, atau angka sebelum disimpan.

**Input:** body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### Email ★

`email` mengecek bentuk alamat email.

**Pakai kalau:** pendaftaran, login, form kontak.

**Hati-hati:** validator tidak membersihkan spasi. `" jo@mail.com"` gagal. `""` juga gagal, jadi field opsional butuh `omitempty,email`.

```go
type Email struct {
	Email string `json:"email" binding:"required,email"`
}
// "jo@mail.com"  → <nil>
// "jo@"          → email gagal di 'email'
// " jo@mail.com" → email gagal di 'email'
```

#### URL: url dan http_url

`url` menerima URL dengan scheme apa pun. `http_url` hanya `http://` dan `https://`.

**Pakai kalau:** `url` untuk link umum, `http_url` untuk webhook atau URL yang akan dipanggil server.

**Hati-hati:** `url` menerima `ftp://`. URL tanpa scheme (`x.com`) ditolak keduanya.

```go
type Links struct {
	Site string `json:"site" binding:"omitempty,url"`
	Hook string `json:"hook" binding:"omitempty,http_url"`
}
// site, hook = "ftp://x.com"
//   hook gagal di 'http_url'
// site = "x.com"
//   site gagal di 'url'
// keduanya "https://x.com" → <nil>
```

#### UUID

`uuid` menerima semua versi UUID. `uuid4` hanya versi 4.

**Pakai kalau:** id dari URL atau body kalau aplikasi memakai UUID.

**Hati-hati:** kalau id baru dibuat dengan UUID v7, `uuid4` menolaknya. Pakai `uuid` kalau versinya bisa berbeda.

```go
type Ref struct {
	ID string `json:"id" binding:"required,uuid"`
}
// "0f8fad5b-d9cb-469f-a165-70867728950e"
//   → <nil> (v4)
// "019414d4-7c2a-7b3e-9f4a-2b1c3d4e5f60"
//   → <nil> (v7); uuid4 → gagal
// "123" → id gagal di 'uuid'
```

#### Nomor HP: e164

`e164` mewajibkan format internasional: `+`, kode negara, lalu nomor.

**Pakai kalau:** nomor HP untuk OTP atau WhatsApp.

**Hati-hati:** `08123456789` gagal. Ubah dulu ke `+628123456789` sebelum bind, atau buat aturan sendiri untuk format lokal.

```go
type Phone struct {
	Phone string `json:"phone" binding:"required,e164"`
}
// "+628123456789" → <nil>
// "08123456789"
//   phone gagal di 'e164'
```

#### Tanggal: datetime

`datetime=2006-01-02` mengecek teks dengan layout tanggal Go.

- Tanggal yang tidak ada di kalender (30 Februari) juga ditolak.

**Pakai kalau:** tanggal dari query atau body yang masih berupa teks.

**Hati-hati:** layout memakai tanggal acuan Go (`2006-01-02`), bukan `YYYY-MM-DD`. Validator hanya mengecek, nilainya tetap perlu `time.Parse`.

```go
type Day struct {
	Date string `json:"date" binding:"required,datetime=2006-01-02"`
}
// "2026-12-17" → <nil>
// "17-12-2026"
//   date gagal di 'datetime'
// "2026-02-30"
//   date gagal di 'datetime'
```

#### Angka dan huruf: numeric, number, alphanum

- `numeric`: angka, boleh tanda minus dan titik desimal.
- `number`: hanya digit 0-9.
- `alphanum`: hanya huruf dan angka, tanpa `_` atau spasi.

**Pakai kalau:** kode, nomor rekening, atau id yang datang sebagai teks.

**Hati-hati:** `numeric` menerima `"-12.5"`. Untuk nomor yang hanya boleh digit, pakai `number`.

```go
type Codes struct {
	Code  string `json:"code" binding:"numeric"`
	Num   string `json:"num" binding:"number"`
	Alnum string `json:"alnum" binding:"alphanum"`
}
// code, num = "-12.5", alnum = "abc_1"
//   num gagal di 'number'
//   alnum gagal di 'alphanum'
// "0812", "0812", "abc1" → <nil>
```

#### Isi teks dan slice: startswith, excludes, unique

- `startswith=SKU-`: teks harus diawali `SKU-`.
- `excludes=<script`: teks tidak boleh mengandung `<script`.
- `unique`: isi slice tidak boleh ada yang sama.

**Pakai kalau:** kode produk berawalan tetap, daftar tag tanpa duplikat.

**Hati-hati:** `excludes` bukan pengaman XSS. Tetap escape output di frontend.

```go
type Product struct {
	SKU  string   `json:"sku" binding:"startswith=SKU-"`
	Note string   `json:"note" binding:"excludes=<script"`
	Tags []string `json:"tags" binding:"unique"`
}
// sku "PRD-1", note "hi <script>",
// tags ["a","a"]
//   sku gagal di 'startswith'
//   note gagal di 'excludes'
//   tags gagal di 'unique'
```

</div>

**Rekomendasi:** rapikan input dulu (trim, format nomor HP), baru validasi dengan tag format. Daftar lengkap di [Aturan Bawaan](#gin-validation--tag-bawaan).

## Membandingkan field

**Kegunaan:** konfirmasi password, tanggal checkout setelah checkin, password baru beda dari yang lama.

**Input:** body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### Sama: eqfield ★

`eqfield=Password` mewajibkan nilai field ini sama dengan field `Password` di struct yang sama.

**Pakai kalau:** konfirmasi password atau konfirmasi email.

**Hati-hati:** parameternya **nama Go** (`Password`), bukan nama JSON. Pesan terjemahannya jadi campur: `confirm_password harus sama dengan Password`.

```go
type Signup struct {
	Password string `json:"password" binding:"required,min=8"`
	Confirm  string `json:"confirm_password" binding:"required,eqfield=Password"`
}
// "rahasia123" vs "rahasia12"
//   confirm_password gagal di
//   'eqfield'
// "rahasia123" vs "rahasia123"
//   → <nil>
```

#### Lebih besar: gtfield

`gtfield=CheckIn` mewajibkan nilai lebih besar dari field `CheckIn`. Bisa untuk angka dan `time.Time`.

**Pakai kalau:** tanggal akhir setelah tanggal mulai, harga normal di atas harga promo.

**Hati-hati:** tanggal yang sama gagal. Pakai `gtefield` kalau boleh di hari yang sama.

```go
type Stay struct {
	CheckIn  time.Time `json:"check_in" binding:"required"`
	CheckOut time.Time `json:"check_out" binding:"required,gtfield=CheckIn"`
}
// check_in = check_out =
// "2026-12-20T00:00:00Z"
//   check_out gagal di 'gtfield'
// check_out "2026-12-22T00:00:00Z"
//   → <nil>
```

#### Beda: nefield

`nefield=Old` mewajibkan nilai berbeda dari field `Old`.

**Pakai kalau:** password baru harus beda dari password lama, rekening tujuan beda dari rekening asal.

**Hati-hati:** ini hanya membandingkan dua field di request. Mengecek password lama yang benar tetap di service.

```go
type ChangePw struct {
	Old string `json:"old_password" binding:"required"`
	New string `json:"new_password" binding:"required,min=8,nefield=Old"`
}
// sama "rahasia123"
//   new_password gagal di 'nefield'
// "rahasia123" → "rahasia456"
//   → <nil>
```

</div>

**Rekomendasi:** tag `...field` untuk dua field di struct yang sama. Aturan yang lebih rumit pakai struct level (bagian Aturan sendiri). Detail di [Aturan Bawaan](#gin-validation--tag-bawaan).

## Wajib dengan syarat

**Kegunaan:** nomor kartu hanya wajib kalau bayar pakai kartu, kota wajib kalau alamat diisi, minimal salah satu kontak diisi.

**Input:** body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### required_if ★

`required_if=Method card` membuat field wajib kalau field `Method` bernilai `card`.

- `omitempty` sesudahnya membuat `len=16` hanya dicek kalau field diisi.

**Pakai kalau:** field yang bergantung pada pilihan user, seperti metode pembayaran.

**Hati-hati:** parameternya nama Go (`Method`) dan nilainya dibandingkan persis, termasuk huruf besar-kecil.

```go
type Pay struct {
	Method string `json:"method" binding:"required,oneof=card bank"`
	Card   string `json:"card" binding:"required_if=Method card,omitempty,len=16"`
}
// {"method":"card"}
//   card gagal di 'required_if'
// {"method":"bank"} → <nil>
// card "123" → card gagal di 'len'
```

#### required_with

`required_with=Street` membuat field wajib kalau field `Street` diisi.

**Pakai kalau:** data yang datang berpasangan, seperti jalan dan kota.

**Hati-hati:** kalau `Street` kosong, `City` boleh kosong juga. Untuk "keduanya wajib", pakai `required` biasa.

```go
type Ship struct {
	Street string `json:"street"`
	City   string `json:"city" binding:"required_with=Street"`
}
// {"street":"Jl. Merdeka 1"}
//   city gagal di 'required_with'
// {} → <nil>
```

#### required_without ★

`required_without=Email` membuat field wajib kalau `Email` kosong. Dipasang di kedua field, artinya minimal salah satu diisi.

**Pakai kalau:** kontak bisa nomor HP atau email, tapi tidak boleh dua-duanya kosong.

**Hati-hati:** kalau keduanya kosong, **kedua** field dilaporkan. Tampilkan satu pesan saja di frontend supaya tidak membingungkan.

```go
type Reach struct {
	Phone string `json:"phone" binding:"required_without=Email"`
	Email string `json:"email" binding:"required_without=Phone,omitempty,email"`
}
// {}
//   phone gagal di 'required_without'
//   email gagal di 'required_without'
// {"phone":"0812"} → <nil>
// {"email":"jo@"}
//   email gagal di 'email'
```

#### excluded_if

`excluded_if=Method cash` melarang field diisi kalau `Method` bernilai `cash`.

**Pakai kalau:** mencegah data yang tidak masuk akal, misalnya nomor kartu dikirim untuk pembayaran tunai.

**Hati-hati:** pesan terjemahan bawaan menyebut nama Go dan nilai mentahnya: `card tidak boleh diisi jika Method cash` (id), `card is an excluded field` (en). Daftarkan kalimat sendiri kalau ditampilkan ke user.

```go
type Cashier struct {
	Method string `json:"method" binding:"required,oneof=card cash"`
	Card   string `json:"card" binding:"excluded_if=Method cash"`
}
// {"method":"cash","card":"4111"}
//   card gagal di 'excluded_if'
// {"method":"cash"} → <nil>
```

</div>

**Rekomendasi:** `required_if` untuk pilihan, `required_without` di dua field untuk "minimal salah satu". Detail di [Aturan Bawaan](#gin-validation--tag-bawaan).

## Bertingkat, slice, dan map

**Kegunaan:** alamat di dalam data user, daftar item di order, stok per kode produk.

**Input:** body JSON ditulis di komentar setiap kartu. `Address`, `Item`, dan `CreateOrderRequest` ada di bagian Struct yang dipakai.

<div class="versions">

#### Struct bertingkat ★

Field bertipe struct diperiksa otomatis: aturan di dalam `Address` ikut jalan tanpa tag tambahan.

- Nama di error memakai jalur lengkap: `address.city`.

**Pakai kalau:** objek di dalam objek yang isinya harus valid.

**Hati-hati:** kalau `address` tidak dikirim, field di dalamnya tetap dicek dan gagal di `required`, karena struct biasa tidak bisa `nil`.

```go
type User struct {
	Name    string  `json:"name" binding:"required"`
	Address Address `json:"address"`
}
// address {"city":"","zip_code":"123"}
//   address.city gagal di 'required'
//   address.zip_code gagal di 'len'
// {"name":"Andi"}
//   address.city gagal di 'required'
//   address.zip_code gagal di 'required'
```

#### Pointer struct + required ★

Dengan `*Address`, field yang tidak dikirim bernilai `nil`, sehingga `required` bisa melaporkan objeknya.

- Kalau objeknya dikirim, isinya dicek seperti biasa.
- Tanpa `required`, `nil` dilewati: objeknya jadi opsional.

**Pakai kalau:** seluruh objek wajib dikirim (`required`), atau seluruh objek opsional (tanpa tag).

**Hati-hati:** baca `req.Address.City` hanya setelah memastikan `req.Address != nil`.

```go
type UserP struct {
	Address *Address `json:"address" binding:"required"`
}
// {}
//   address gagal di 'required'
// {"address":{"city":"Bandung"}}
//   address.zip_code gagal di
//   'required'
```

#### required di struct biasa

Validator Gin dibuat **tanpa** `WithRequiredStructEnabled`. Akibatnya `required` pada field bertipe struct (bukan pointer) tidak berpengaruh.

**Pakai kalau:** tidak perlu dipakai. Kartu ini menjelaskan kenapa tag-nya terlihat tidak jalan.

**Hati-hati:** error yang keluar berasal dari field di dalamnya (`address.city`), bukan `address`. Pakai pointer kalau objeknya wajib.

```go
type UserR struct {
	Address Address `json:"address" binding:"required"`
}
// {}
//   address.city gagal di 'required'
//   address.zip_code gagal di 'required'
// (tidak ada error untuk address)
```

#### Slice of struct: dive ★

`dive` masuk ke setiap isi slice. Untuk slice of struct, setiap `Item` dicek dengan tag di dalamnya.

- Aturan sebelum `dive` (`required,min=1`) berlaku untuk slice-nya.
- Nomor item di error dimulai dari 0: `items[1]` adalah item kedua.

**Pakai kalau:** daftar item di order, daftar alamat, daftar peserta.

**Hati-hati:** tanpa `dive`, item di dalam slice **tidak dicek** sama sekali (sudah dites: item dengan `product_id: ""` dan `qty: 0` lolos).

```go
var req CreateOrderRequest
err := c.ShouldBindJSON(&req)
// items [{"product_id":"P-1","qty":2},
// {"product_id":"","qty":0}]
//   items[1].product_id gagal di
//   'required'
//   items[1].qty gagal di 'gte'
// {"items":[]} → items gagal di 'min'
// {}  → items gagal di 'required'
```

#### Isi slice biasa: dive

Untuk slice of string atau angka, aturan setelah `dive` berlaku untuk setiap isi.

- `max=3` sebelum `dive`: maksimal 3 isi.
- `min=2,max=10` setelah `dive`: setiap isi 2-10 karakter.

**Pakai kalau:** daftar tag, daftar email undangan.

**Hati-hati:** urutan penting. Aturan jumlah ditulis **sebelum** `dive`, aturan isi **sesudah**.

```go
type Tagged struct {
	Tags []string `json:"tags" binding:"max=3,dive,min=2,max=10"`
}
// ["go","a","backend"]
//   tags[1] gagal di 'min'
// ["go","a","b","c"]
//   tags gagal di 'max'
```

#### Map: keys dan endkeys

`dive` pada map memeriksa setiap value. Aturan di antara `keys` dan `endkeys` memeriksa setiap key.

**Pakai kalau:** stok per kode produk, setting per nama.

**Hati-hati:** nama di error memakai key-nya: `stock[PRD-2]`. Map kosong `{}` lolos `required`, karena yang ditolak hanya `nil`.

```go
type StockReq struct {
	Stock map[string]int `json:"stock" binding:"required,dive,keys,startswith=SKU-,endkeys,gte=0"`
}
// {"SKU-1":5,"PRD-2":3,"SKU-3":-1}
//   stock[PRD-2] gagal di
//   'startswith'
//   stock[SKU-3] gagal di 'gte'
```

#### Array di level atas

Kalau body-nya array dan di-bind ke `[]Item`, Gin memeriksa setiap item dan mengembalikan `binding.SliceValidationError`, bukan `ValidationErrors`.

**Pakai kalau:** sebaiknya tidak. Bungkus array dalam struct seperti `CreateOrderRequest`.

**Hati-hati:** `errors.As(err, &verrs)` bernilai `false`, jadi handler yang memakai pola 400/422 membalas 400. Nomor `[0]` di pesannya adalah urutan error, bukan posisi item: di contoh ini item kedua yang salah.

```go
var items []Item
err := c.ShouldBindJSON(&items)
// [{"product_id":"P-1","qty":1},
// {"product_id":"P-2","qty":0}]
// err bertipe SliceValidationError:
// [0]: Key: 'Item.qty' Error:Field
// validation for 'qty' failed on
// the 'gte' tag
```

</div>

**Rekomendasi:** struct biasa untuk objek yang isinya dicek, pointer + `required` untuk objek wajib, `dive` untuk setiap slice. Detail di [Slice, Map & Struct Bertingkat](#gin-validation--nested).

## Error dan status code

**Kegunaan:** membalas 400 untuk request yang tidak bisa dibaca, 413 untuk body terlalu besar, dan 422 dengan daftar error per field untuk isi yang salah.

**Input:** `req` = `RegisterRequest`, body ditulis di komentar setiap kartu.

<div class="versions">

#### 400 atau 422: errors.As

Error dari `ShouldBindJSON` ada dua jenis: error membaca JSON, atau `validator.ValidationErrors`. `errors.As` membedakannya.

- `ValidationErrors` berarti JSON-nya benar tapi isinya salah: 422.
- Error lain berarti body tidak bisa dibaca: 400.

**Pakai kalau:** memahami cara kerjanya, atau handler yang butuh balasan khusus. Untuk handler biasa, pakai `BindError`.

**Hati-hati:** cek `ValidationErrors` **lebih dulu**. Kalau `err != nil` dicek duluan, semua error menjadi 400.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
if err != nil {
	c.JSON(400, gin.H{
		"message": "invalid JSON body",
	})
	return
}
// {"name":"Jo"} → 422
// {"name":      → 400
```

#### BindError ★

`BindError(c, err)` dari bab Error Handling memilih status dan body untuk semua jenis error dari `ShouldBind...`.

- `FieldErrors` tidak `nil`: 422 `{"errors": {...}}`.
- Selain itu `{"message": "..."}`: 413 untuk `*http.MaxBytesError`, 500 untuk bug di kode (lupa `&`), 400 untuk sisanya.

**Pakai kalau:** semua handler. Bentuk error jadi sama di seluruh API.

**Hati-hati:** tetap `return` setelah `BindError`, karena fungsi itu hanya menulis response.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if err != nil {
	BindError(c, err)
	return
}
// {"name":"Jo"} → 422 {"errors":…}
// tanpa body    → 400 body kosong
// body > batas  → 413
// lupa &        → 500
```

#### Jenis error 400

Error 400 bisa dibedakan untuk pesan yang lebih jelas:

- `io.EOF`: body kosong.
- `io.ErrUnexpectedEOF`: JSON terpotong.
- `*json.SyntaxError`: karakter yang salah, misalnya koma di akhir.
- `*json.UnmarshalTypeError`: tipe salah. `typ.Field` berisi jalur field.

**Pakai kalau:** frontend butuh pesan yang membantu, misalnya "age harus angka".

**Hati-hati:** body array `[1]` untuk struct juga `UnmarshalTypeError`, dengan `typ.Field` kosong.

```go
var syn *json.SyntaxError
var typ *json.UnmarshalTypeError
switch {
case errors.Is(err, io.EOF):
	// "" → body kosong
case errors.Is(err, io.ErrUnexpectedEOF):
	// {"name": → terpotong
case errors.As(err, &syn):
	// {"name":"Jo",} → rusak
case errors.As(err, &typ):
	// {"age":"tujuh belas"}
	// typ.Field "age", typ.Type int,
	// typ.Value "string"
}
```

#### Field tidak dikenal

Bawaan Gin menerima field JSON apa saja dan mengabaikan yang tidak ada di struct. Variabel global ini membuatnya ditolak.

- Berlaku untuk semua `ShouldBindJSON` di aplikasi.
- Error-nya teks biasa (`*errors.errorString`), jadi dicek dengan `strings.HasPrefix`.

**Pakai kalau:** mencegah client menyelipkan field seperti `role` atau `is_admin`, atau mendeteksi typo nama field.

**Hati-hati:** set sekali di `main`, sebelum server jalan. Mengubahnya saat request berjalan tidak aman.

```go
binding.
	EnableDecoderDisallowUnknownFields =
	true

err := c.ShouldBindJSON(&req)
// {"name":"Jason","role":"admin"}
// err: json: unknown field "role"
// (bawaan: role diabaikan)
```

#### Body terlalu besar: 413

Gin tidak membatasi ukuran body. Middleware `MaxBodyBytes` (bab Error Handling) membungkus body dengan `http.MaxBytesReader`.

- Body yang melewati batas membuat `ShouldBindJSON` gagal dengan `*http.MaxBytesError`.
- Dipasang per group, jadi batasnya bisa berbeda, misalnya lebih besar untuk route upload.

**Pakai kalau:** semua endpoint yang menerima body dari luar.

**Hati-hati:** handler tetap harus mengenali `*http.MaxBytesError` (`BindError` sudah melakukannya). Tanpa itu, error ini jatuh ke cabang 400.

```go
func MaxBodyBytes(
	limit int64,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		r := c.Request
		r.Body = http.MaxBytesReader(
			c.Writer, r.Body, limit,
		)
		c.Next()
	}
}

// api := router.Group("/api",
//     MaxBodyBytes(1<<20))
// body > 1 MB → *http.MaxBytesError
// BindError → 413 {"message":
// "body maksimal 1048576 byte"}
```

#### FieldErrors ★

`FieldErrors(err)` dari bab Error Handling mengubah error validasi menjadi map `field → pesan`. Hasilnya `nil` kalau `err` bukan error validasi.

- Key-nya jalur field tanpa nama struct: `email`, `address.city`, `items[1].qty`.

**Pakai kalau:** membentuk body 422 `{"errors": {...}}`.

**Hati-hati:** `nil` juga keluar untuk error JSON. Tetap tangani `err != nil` sesudahnya dengan 400.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if errs := FieldErrors(err); errs != nil {
	c.JSON(422, gin.H{"errors": errs})
	return
}
// {"name":"Jo"} → 422, key:
// name, email, age, password
```

#### Membaca FieldError

Setiap isi `ValidationErrors` adalah `validator.FieldError` dengan method untuk membaca detailnya.

- `Field()` nama dari `RegisterTagNameFunc`, `StructField()` nama Go.
- `Tag()` aturan yang gagal, `Param()` parameternya, `Value()` nilai yang dikirim.

**Pakai kalau:** membuat format error sendiri, misalnya `{"field","rule","param"}`.

**Hati-hati:** `fe.Error()` adalah pesan teknis (`Key: 'RegisterRequest.name' Error:...`). Jangan kirim ke user.

```go
var verrs validator.ValidationErrors
errors.As(err, &verrs)
for _, fe := range verrs {
	fe.Field()       // "name"
	fe.StructField() // "Name"
	fe.Tag()         // "min"
	fe.Param()       // "3"
	fe.Value()       // "Jo"
	fe.Namespace()
	// "RegisterRequest.name"
}
```

</div>

**Rekomendasi:** `MaxBodyBytes` di group, `EnableDecoderDisallowUnknownFields` di `main`, lalu `BindError(c, err)` di setiap handler. Detail di [Error Handling](#gin-validation--error-handling).

## Aturan sendiri

**Kegunaan:** format yang tidak ada di tag bawaan (username, kode voucher), gabungan tag yang sering diulang, atau aturan yang melibatkan beberapa field.

**Input:** `v` = engine Gin. Body JSON ditulis di komentar setiap kartu.

<div class="versions">

#### Tag baru: RegisterValidation ★

`RegisterValidation("username", fn)` membuat tag baru. `fn` menerima `validator.FieldLevel` dan mengembalikan `true` kalau lolos.

- `fl.Field()` adalah nilai field sebagai `reflect.Value`. `.String()` mengambil isinya.
- `customMessages` (bab Error Handling) menyimpan pesan untuk `FieldErrors`. `{field}` diganti nama field.

**Pakai kalau:** format khusus aplikasi: username, kode voucher, nomor HP lokal.

**Hati-hati:** daftarkan sebelum request pertama. Struct yang memakai tag yang belum terdaftar membuat validator **panic** (`Undefined validation function`). Beri juga pesannya di `customMessages`, kalau tidak `FieldErrors` hanya membalas `username tidak valid`.

```go
var usernameRe = regexp.MustCompile(
	`^[a-z0-9_]{3,20}$`,
)

v.RegisterValidation("username", func(
	fl validator.FieldLevel,
) bool {
	return usernameRe.MatchString(
		fl.Field().String(),
	)
})
customMessages["username"] = "{field}" +
	" hanya boleh huruf kecil," +
	" angka, dan _"
// binding:"required,username"
// "Budi!"  → username gagal di
//   'username'
// "budi_s" → <nil>
```

#### Tag dengan parameter

`fl.Param()` berisi teks setelah `=` di tag, misalnya `3` dari `maxwords=3`.

- Parameter selalu `string`, jadi ubah sendiri ke angka.

**Pakai kalau:** satu aturan dipakai dengan batas berbeda di field yang berbeda.

**Hati-hati:** parameter yang salah ketik (`maxwords=tiga`) tidak error saat mendaftar. Di contoh ini hasilnya `false`, jadi field selalu gagal.

```go
v.RegisterValidation("maxwords", func(
	fl validator.FieldLevel,
) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		return false
	}
	words := strings.Fields(
		fl.Field().String(),
	)
	return len(words) <= n
})
// binding:"maxwords=3"
// "suka kopi dan kode"
//   bio gagal di 'maxwords'
// "suka kopi" → <nil>
```

#### Alias: RegisterAlias

`RegisterAlias("password", "required,min=8,max=72")` memberi satu nama untuk gabungan tag.

- `fe.Tag()` adalah nama alias, `fe.ActualTag()` tag asli yang gagal.

**Pakai kalau:** gabungan tag yang sama diulang di banyak struct.

**Hati-hati:** terjemahan memakai kalimat tag asli kalau alias tidak punya kalimat sendiri. Kalau ingin satu kalimat untuk alias, daftarkan `RegisterTranslation("password", ...)`.

```go
v.RegisterAlias(
	"password",
	"required,min=8,max=72",
)
// binding:"password"
// {}         → password gagal di
//   'password' (ActualTag required)
// "abc"      → password gagal di
//   'password' (ActualTag min)
// "rahasia123" → <nil>
```

#### Seluruh struct: RegisterStructValidation ★

Fungsi struct level dipanggil untuk seluruh struct, jadi bisa membandingkan beberapa field dengan logika bebas.

- `sl.Current().Interface().(Booking)` mengambil struct-nya.
- `sl.ReportError(nilai, "end", "End", "after_start", "")` menambah error: nama field, nama Go, tag, parameter.

**Pakai kalau:** aturan yang tidak bisa ditulis dengan tag `...field`, misalnya tanggal dalam bentuk teks.

**Hati-hati:** fungsi ini tetap jalan walaupun field-nya sudah gagal di tag. Tanpa `b.End != ""`, `end` kosong dilaporkan dua kali, dan map error hanya menyimpan yang terakhir.

```go
type Booking struct {
	Start string `json:"start" binding:"required,datetime=2006-01-02"`
	End   string `json:"end" binding:"required,datetime=2006-01-02"`
}

v.RegisterStructValidation(func(
	sl validator.StructLevel,
) {
	b := sl.Current().Interface().(Booking)
	if b.End != "" && b.End < b.Start {
		sl.ReportError(
			b.End, "end", "End",
			"after_start", "",
		)
	}
}, Booking{})
// start "2026-12-20", end "2026-12-18"
//   end gagal di 'after_start'
```

#### Tipe pembungkus: RegisterCustomTypeFunc

`RegisterCustomTypeFunc` memberi tahu validator nilai apa yang dicek untuk tipe tertentu, misalnya `sql.NullString`.

- Fungsi mengembalikan nilai di dalamnya, atau `nil` kalau kosong.

**Pakai kalau:** struct request memakai tipe pembungkus dari `database/sql` atau tipe buatan sendiri.

**Hati-hati:** tanpa fungsi ini, `min=3` pada `sql.NullString` membuat validator panic: `Bad field type sql.NullString`.

```go
v.RegisterCustomTypeFunc(func(
	f reflect.Value,
) any {
	vl, ok := f.Interface().(driver.Valuer)
	if !ok {
		return nil
	}
	val, err := vl.Value()
	if err != nil {
		return nil
	}
	return val
}, sql.NullString{})
// Nick sql.NullString
// `binding:"required,min=3"`
// {"ab", true} → nick gagal di 'min'
// {"", false}  → nick gagal di
//   'required'
```

</div>

**Rekomendasi:** `RegisterValidation` untuk format satu field, struct level untuk aturan antar-field. Semua didaftarkan ke engine Gin sebelum request pertama. Detail di [Aturan Sendiri](#gin-validation--custom).

## Pesan error dan terjemahan

**Kegunaan:** mengubah error teknis menjadi kalimat siap tampil dalam bahasa yang diminta user.

**Input:** `v` = engine Gin, `err` = error dari `ShouldBindJSON` untuk body `{"name":"Jo","email":"jo@","age":15}`. Import: `en`/`id` dari `github.com/go-playground/locales/...`, `ut` = `universal-translator`, `en_tr`/`id_tr` = `github.com/go-playground/validator/v10/translations/en` dan `/id`.

<div class="versions">

#### Setup en + id ★

`ut.New(fallback, bahasa...)` mengumpulkan translator. `RegisterDefaultTranslations` mendaftarkan kalimat untuk semua tag bawaan ke engine Gin.

- `en.New()` ditulis dua kali: sebagai fallback **dan** sebagai bahasa yang didukung.
- `fe.Translate(trans)` menghasilkan kalimat dalam bahasa translator itu.

**Pakai kalau:** pesan error ditampilkan ke user.

**Hati-hati:** daftarkan kalimat ke engine yang **dipakai** `ShouldBind...` (`v` dari `binding.Validator.Engine()`). Kalimat di validator lain tidak dipakai.

```go
uni := ut.New(en.New(), en.New(), id.New())
enT, _ := uni.GetTranslator("en")
idT, _ := uni.GetTranslator("id")
en_tr.RegisterDefaultTranslations(v, enT)
id_tr.RegisterDefaultTranslations(v, idT)

var verrs validator.ValidationErrors
errors.As(err, &verrs)
msg := verrs[0].Translate(idT)
// id: panjang minimal name adalah
//     3 karakter
// en: name must be at least 3
//     characters in length
```

#### Pilih dari Accept-Language ★

`uni.FindTranslator(...)` mengambil bahasa **pertama** yang didukung dari daftar. Kalau tidak ada yang cocok, hasilnya fallback.

- Header dipecah per koma, `;q=...` dibuang, dan `id-ID` juga dicoba sebagai `id`.

**Pakai kalau:** aplikasi melayani user dengan bahasa berbeda.

**Hati-hati:** nilai `q` tidak dihitung, yang dipakai urutannya. Browser menaruh bahasa utama di depan, jadi ini aman untuk pemakaian biasa.

```go
var langs []string
h := c.GetHeader("Accept-Language")
for _, part := range strings.Split(h, ",") {
	l := strings.TrimSpace(
		strings.SplitN(part, ";", 2)[0],
	)
	langs = append(langs, l,
		strings.SplitN(l, "-", 2)[0])
}
trans, _ := uni.FindTranslator(langs...)
// "fr-FR,id-ID;q=0.8" → id
// "ja" → en (fallback)
```

#### Pesan aturan sendiri

Tag buatan sendiri tidak punya kalimat bawaan. `RegisterTranslation` mendaftarkan kalimatnya per translator.

- Fungsi pertama mendaftarkan teks (`{0}` = nama field).
- Fungsi kedua membentuk pesan saat error terjadi.

**Pakai kalau:** setiap aturan buatan sendiri dan setiap alias.

**Hati-hati:** daftarkan untuk **setiap** bahasa. Bahasa yang terlewat menampilkan pesan teknis (sudah dites: `en` tetap `Key: 'U.username' Error:...`).

```go
v.RegisterTranslation("username", idT,
	func(t ut.Translator) error {
		return t.Add("username",
			"{0} hanya boleh huruf kecil,"+
				" angka, dan _", true)
	},
	func(
		t ut.Translator,
		fe validator.FieldError,
	) string {
		m, _ := t.T("username", fe.Field())
		return m
	},
)
// id: username hanya boleh huruf
//     kecil, angka, dan _
```

#### Ganti kalimat bawaan

`RegisterTranslation` dengan nama tag bawaan (`required`) dan `override = true` mengganti kalimat bawaannya.

- Daftarkan **setelah** `RegisterDefaultTranslations`, supaya tidak tertimpa lagi.

**Pakai kalau:** kalimat bawaan terlalu kaku atau tidak sesuai gaya bahasa aplikasi.

**Hati-hati:** hanya translator yang didaftarkan yang berubah. Di contoh ini `en` tetap `password is a required field`.

```go
v.RegisterTranslation("required", idT,
	func(t ut.Translator) error {
		return t.Add("required",
			"{0} tidak boleh kosong", true)
	},
	func(
		t ut.Translator,
		fe validator.FieldError,
	) string {
		m, _ := t.T("required", fe.Field())
		return m
	},
)
// sebelum: password wajib diisi
// sesudah: password tidak boleh kosong
```

</div>

**Rekomendasi:** satu `ut.UniversalTranslator` dengan fallback Inggris, kalimat didaftarkan ke engine Gin untuk setiap bahasa, bahasa dipilih dari `Accept-Language`. Detail di [Pesan Error & Terjemahan](#gin-validation--terjemahan).

## Opsional, pointer, dan PATCH

**Kegunaan:** field opsional, endpoint PATCH yang hanya mengubah field yang dikirim, dan field wajib yang boleh bernilai `0` atau `false`.

**Input:** body JSON ditulis di komentar setiap kartu. Kartu PATCH memakai data lama `user` dari database:

`user`

| Name | Email |
| --- | --- |
| Andi | andi@mail.com |

<div class="versions">

#### omitempty ★

`omitempty` melewati field yang bernilai kosong (zero value).

- Pada pointer dan slice, "kosong" hanya `nil`.

**Pakai kalau:** field opsional biasa.

**Hati-hati:** pointer ke `""` dan slice `[]` **tetap dicek**, karena tidak `nil`.

```go
type Opt struct {
	Nick  string   `json:"nick" binding:"omitempty,min=3"`
	Tags  []string `json:"tags" binding:"omitempty,min=1"`
	PNick *string  `json:"pnick" binding:"omitempty,min=3"`
}
// {} → <nil>
// nick "", tags [], pnick ""
//   tags gagal di 'min'
//   pnick gagal di 'min'
```

#### omitnil + pointer ★

`omitnil` hanya melewati `nil`. Dengan pointer, `nil` berarti field tidak dikirim (atau dikirim `null`).

- Field yang dikirim, termasuk `""`, tetap dicek.

**Pakai kalau:** endpoint PATCH: "tidak dikirim" berarti jangan diubah, "dikirim kosong" harus ditolak.

**Hati-hati:** pada `string` biasa, `omitnil` tidak melewati apa pun: `{}` gagal di `min`.

```go
type Patch struct {
	Name *string `json:"name" binding:"omitnil,min=3"`
}
// {}            → <nil>
// {"name":null} → <nil>
// {"name":""}   → name gagal di 'min'
// {"name":"Jo"} → name gagal di 'min'
// {"name":"Budi"} → <nil>
```

#### omitzero

`omitzero` melewati nilai yang `IsZero`. Untuk slice, `[]` yang kosong juga dianggap kosong.

**Pakai kalau:** frontend kadang mengirim `[]` dan kadang tidak mengirim field, dan keduanya berarti "tidak diisi".

**Hati-hati:** berbeda dengan `omitempty`, yang tetap mengecek `[]` (lihat `tags2` di contoh).

```go
type Zero struct {
	Tags  []string `json:"tags" binding:"omitzero,min=2"`
	Tags2 []string `json:"tags2" binding:"omitempty,min=2"`
}
// {} → <nil>
// tags [], tags2 []
//   tags2 gagal di 'min'
// tags ["a"], tags2 ["a"]
//   tags gagal di 'min'
//   tags2 gagal di 'min'
```

#### Pointer + required: 0 dan false sah

`required` pada `int` menolak `0` dan pada `bool` menolak `false`. Dengan pointer, yang ditolak hanya `nil` (tidak dikirim).

**Pakai kalau:** stok yang boleh 0, flag aktif yang boleh `false`, diskon 0.

**Hati-hati:** jangan membaca `*req.Stock` sebelum validasi lolos. Kalau `nil`, program panic.

```go
type StockReq struct {
	Stock  *int  `json:"stock" binding:"required,gte=0"`
	Active *bool `json:"active" binding:"required"`
}
// {}
//   stock gagal di 'required'
//   active gagal di 'required'
// {"stock":0,"active":false} → <nil>
// dengan int/bool biasa: keduanya
// gagal di 'required'
```

#### PATCH: ubah yang dikirim saja ★

Setelah bind lolos, salin hanya field yang tidak `nil` ke data lama.

- Field `nil` (tidak dikirim) membuat nilai lama tetap.

**Pakai kalau:** setiap endpoint PATCH.

**Hati-hati:** ambil data lama dari database **setelah** validasi lolos, supaya request yang salah tidak membuang query.

```go
type UpdateUser struct {
	Name  *string `json:"name" binding:"omitnil,min=3"`
	Email *string `json:"email" binding:"omitnil,email"`
}

var req UpdateUser
err := c.ShouldBindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
if req.Name != nil {
	user.Name = *req.Name
}
if req.Email != nil {
	user.Email = *req.Email
}
// {"email":"budi@mail.com"}
//   → {Andi budi@mail.com}
// {} → {Andi andi@mail.com}
// {"name":""} → name gagal di 'min'
```

</div>

**Rekomendasi:** `omitempty` untuk field opsional biasa, pointer + `omitnil` untuk PATCH, pointer + `required` untuk 0/false yang sah. Detail di [Opsional, Pointer & PATCH](#gin-validation--opsional-patch).

## Mengganti validator Gin

**Kegunaan:** memilih antara tetap memakai validator bawaan Gin, atau memakai satu validator milik aplikasi untuk handler dan service.

**Input:** body `{}` ke struct dengan satu field `Name` yang wajib.

<div class="versions">

#### Tetap validator bawaan ★

Daftarkan semuanya ke engine Gin dan tulis aturan di tag `binding`.

- Tidak ada kode tambahan untuk menghubungkan validator.

**Pakai kalau:** validasi hanya terjadi di handler. Ini cukup untuk sebagian besar API.

**Hati-hati:** option seperti `WithRequiredStructEnabled` tidak bisa dipasang. Kalau butuh, ganti validatornya.

```go
eng := binding.Validator.Engine()
v := eng.(*validator.Validate)
v.RegisterTagNameFunc(fieldName)

type BReq struct {
	Name string `json:"name" binding:"required"`
}
// {} → name gagal di 'required'
```

#### Adapter StructValidator

Gin memanggil validator lewat interface `binding.StructValidator`: `ValidateStruct(any) error` dan `Engine() any`. Adapter kecil meneruskannya ke validator milik aplikasi.

- Bukan struct (misalnya map): kembalikan `nil`, sesuai aturan interface Gin.
- Setelah dipasang, Gin membaca tag milik validator itu (`validate`).

**Pakai kalau:** service juga memvalidasi struct yang sama, atau butuh option seperti `WithRequiredStructEnabled`.

**Hati-hati:** setelah diganti, tag `binding` **diabaikan** (sudah dites: `binding:"required"` meloloskan `{}`).

```go
type ginV struct{ v *validator.Validate }

func (g ginV) ValidateStruct(o any) error {
	rv := reflect.Indirect(
		reflect.ValueOf(o),
	)
	if rv.Kind() != reflect.Struct {
		return nil
	}
	return g.v.Struct(o)
}

func (g ginV) Engine() any { return g.v }

// di main, sebelum router:
// binding.Validator = ginV{
//     validator.New(validator.
//         WithRequiredStructEnabled()),
// }
// validate:"required" → name gagal
// binding:"required"  → <nil>
```

#### SetTagName("validate")

`SetTagName` mengganti nama tag yang dibaca validator Gin, tanpa mengganti validatornya.

**Pakai kalau:** hanya ingin menulis `validate:"..."` dan tidak butuh option lain.

**Hati-hati:** struct yang sudah pernah divalidasi tetap memakai tag lama (cache). Dengan `SetTagName` di tengah jalan, struct lama memakai `binding` dan struct baru memakai `validate`.

```go
eng := binding.Validator.Engine()
v := eng.(*validator.Validate)
v.SetTagName("validate")

// validate:"required" → name gagal
// binding:"required" (struct baru)
//   → <nil>
// binding:"required" (sudah pernah
// divalidasi) → tetap gagal
```

</div>

**Rekomendasi:** tetap validator bawaan dengan tag `binding`. Ganti dengan adapter hanya kalau validator yang sama dipakai di luar handler. Detail di [Mengganti Validator Gin](#gin-validation--validator-sendiri).
