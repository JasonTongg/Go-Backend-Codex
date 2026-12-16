Halaman ini adalah ringkasan untuk dibuka cepat saat menulis kode: cara menulis tag, fungsi-fungsi yang ada, tag yang paling sering dipakai, dan kesalahan yang paling sering terjadi. Penjelasan lengkapnya ada di bab-bab sebelumnya.

## Cara menulis tag

| Tulis | Arti |
| --- | --- |
| `validate:"a,b"` | a **dan** b (dua-duanya harus lolos) |
| `validate:"a\|b"` | a **atau** b (cukup salah satu) |
| `validate:"min=3"` | tag dengan parameter |
| `validate:"oneof=x y z"` | parameter berisi beberapa nilai, dipisah spasi |
| `validate:"required_if=Field val"` | parameter berisi nama field Go + nilainya |
| `validate:"omitempty,..."` | opsional: kalau kosong, lewati tag sisanya |
| `validate:"dive,..."` | tag sesudahnya berlaku untuk setiap isi slice/map |
| `validate:"dive,keys,...,endkeys,..."` | tag untuk key map, lalu tag untuk value |
| `validate:"-"` | jangan cek field ini |
| `0x2C`, `0x7C` | cara menulis koma dan pipe (`\|`) di dalam parameter |

Contoh semua cara menulis di atas dalam satu struct:

```go
type RegisterRequest struct {
	Name     string            `validate:"required,min=3"`                   // a,b: dua-duanya harus lolos; min=3 = tag berparameter
	Color    string            `validate:"hexcolor|rgb"`                     // a|b: cukup salah satu
	Role     string            `validate:"oneof=admin user guest"`           // beberapa nilai, dipisah spasi
	Type     string            `validate:"oneof=personal company"`
	TaxID    string            `validate:"required_if=Type company"`         // wajib kalau Type berisi company
	Phone    string            `validate:"omitempty,e164"`                   // kosong = tag sisanya dilewati
	Tags     []string          `validate:"dive,max=20"`                      // setiap isi slice maks 20 karakter
	Labels   map[string]string `validate:"dive,keys,alpha,endkeys,required"` // key hanya huruf, value wajib diisi
	Internal string            `validate:"-"`                                // field ini tidak dicek
	Note     string            `validate:"excludesall=0x2C0x7C"`             // tidak boleh ada koma (0x2C) atau | (0x7C)
}
```

## Fungsi yang tersedia

| Kebutuhan | Kode |
| --- | --- |
| Buat validator (cukup sekali) | `validator.New(validator.WithRequiredStructEnabled())` |
| Cek satu nilai | `Var(v, "tag")`, `VarCtx(ctx, v, "tag")` |
| Bandingkan dua nilai | `VarWithValue(a, b, "eqfield")` |
| Cek struct | `Struct(s)`, `StructCtx(ctx, s)` |
| Cek sebagian field | `StructPartial(s, "A", "B.C")`, `StructExcept(s, "A")` |
| Cek map | `ValidateMap(data, rules)` |
| Ganti nama tag (misalnya untuk Gin) | `SetTagName("binding")` |
| Nama JSON di error | `RegisterTagNameFunc(fn)` |
| Alias (gabungan tag) | `RegisterAlias("name", "tags")` |
| Aturan buatan sendiri | `RegisterValidation("tag", fn)`, `RegisterValidationCtx` |
| Aturan yang melibatkan banyak field | `RegisterStructValidation(fn, T{})` |
| Tag untuk struct dari package lain | `RegisterStructValidationMapRules(rules, T{})` |
| Tipe pembungkus (`sql.Null*`, dll.) | `RegisterCustomTypeFunc(fn, sql.NullString{})` |
| Terjemahan pesan | `id_translations.RegisterDefaultTranslations(v, trans)`, `RegisterTranslation` |
| Membaca error | `errors.As(err, &verrs)`; `fe.Field()`, `fe.Tag()`, `fe.Param()`, `fe.Namespace()`, `fe.Translate(trans)` |

## Tag yang paling sering dipakai

| Kebutuhan | Tag |
| --- | --- |
| Wajib diisi | `required` |
| Boleh kosong | `omitempty` |
| Panjang teks | `min=3,max=100`, `len=16` |
| Rentang angka | `gte=0,lte=100`, `gt=0` |
| Pilihan dari daftar | `oneof=a b c` |
| Email, URL, telepon | `email`, `url`, `http_url`, `e164` |
| ID | `uuid4`, `ulid`, `number` |
| Tanggal dalam bentuk teks | `datetime=2006-01-02` |
| Konfirmasi (harus sama) | `eqfield=Password` |
| Rentang tanggal | `gtfield=StartDate` |
| Wajib dengan syarat | `required_if=Type company`, `required_without=Phone` |
| Isi slice | `required,min=1,dive,...` |
| Tidak boleh kembar | `unique`, `unique=Email` |

## Kesalahan yang sering terjadi

| Kesalahan | Akibatnya | Perbaikannya |
| --- | --- | --- |
| `validator.New()` di dalam handler | Ingatan validator tentang struct (cache) dibuang setiap request, jadi lambat | Buat satu validator global saat program mulai |
| Spasi setelah koma: `"required, email"` | Panic: undefined validation function `' email'` | Tanpa spasi: `"required,email"` |
| `required` pada `int`/`bool` yang boleh `0`/`false` | `0` dan `false` ikut ditolak | Pakai `*int`/`*bool`, atau hapus `required` |
| Lupa `dive` di `[]Struct` | Struct di dalam slice tidak dicek sama sekali | `validate:"dive"` |
| `omitempty` tidak ditaruh paling depan | Tag sebelumnya tetap jalan walaupun nilainya kosong | Taruh `omitempty` paling depan |
| `eqfield=password` (pakai nama JSON) | Field tidak ditemukan, selalu gagal | Pakai nama Go: `eqfield=Password` |
| `required` pada field struct tanpa option | Diabaikan, struct kosong tetap lolos | Pasang `WithRequiredStructEnabled()` |
| `RegisterTagNameFunc` dipanggil setelah validasi pertama | Nama di error tetap nama Go | Daftarkan semua pengaturan saat setup |
| `err.(validator.ValidationErrors)` | Panic kalau error-nya ternyata `InvalidValidationError` | `errors.As(err, &verrs)` |
| Menampilkan `err.Error()` ke user | User melihat pesan teknis: `Key: 'User.Email' Error:Field validation...` | Pakai terjemahan atau `switch fe.Tag()` |
| Mencari tag `regexp` | Tag ini tidak ada, jadi panic undefined | Buat custom validation yang memakai `regexp` |
| Query database di custom validation | Lambat, dan error teknis (misalnya DB mati) terlihat seperti input salah | Cek di service |
| Input tidak di-trim (dibuang spasinya) | `" a@b.co "` gagal `email` | `strings.TrimSpace` sebelum validasi |
| `url` untuk `example.com` | Gagal, karena wajib ada skema (`https://`) | Tambah skema, atau pakai `hostname`/`fqdn` |
| `e164` untuk `0812...` | Gagal, karena harus berformat `+62...` | Ubah format nomornya dulu |

Contoh kode yang sudah menghindari kesalahan-kesalahan di atas:

```go
// satu validator global, dibuat sekali saat program mulai
var validate = validator.New(validator.WithRequiredStructEnabled())

var usernameRe = regexp.MustCompile(`^[a-z0-9_]{3,20}$`)

func init() {
	// semua pengaturan dipasang sebelum validasi pertama
	validate.RegisterTagNameFunc(func(f reflect.StructField) string {
		return strings.SplitN(f.Tag.Get("json"), ",", 2)[0]
	})
	// tag regexp tidak ada: buat custom validation sendiri
	validate.RegisterValidation("username", func(fl validator.FieldLevel) bool {
		return usernameRe.MatchString(fl.Field().String())
	})
}

type OrderRequest struct {
	Email        string  `json:"email" validate:"required,email"`        // tanpa spasi setelah koma
	ConfirmEmail string  `json:"confirm_email" validate:"eqfield=Email"` // nama Go (Email), bukan nama JSON
	Qty          *int    `json:"qty" validate:"required"`                // *int: 0 tetap boleh, hanya nil yang ditolak
	IsGift       *bool   `json:"is_gift" validate:"required"`            // *bool: false tetap boleh, hanya nil yang ditolak
	Phone        string  `json:"phone" validate:"omitempty,e164"`        // omitempty paling depan; nomor harus +62..., bukan 08...
	ReturnURL    string  `json:"return_url" validate:"omitempty,url"`    // url wajib pakai skema: https://example.com
	Address      Address `json:"address" validate:"required"`            // required di struct butuh WithRequiredStructEnabled()
	Items        []Item  `json:"items" validate:"required,dive"`         // dive supaya setiap Item ikut dicek
}

req.Email = strings.TrimSpace(req.Email) // buang spasi di awal dan akhir sebelum validasi

err := validate.Struct(req)
var verrs validator.ValidationErrors
if errors.As(err, &verrs) { // aman, bukan err.(validator.ValidationErrors)
	log.Println(err.Error()) // pesan teknis: hanya untuk log
	for _, fe := range verrs {
		fmt.Println(fe.Field(), fe.Translate(trans)) // pesan yang ditampilkan ke user
	}
}
```

## Menguji (testing) aturan validasi

Cara yang rapi adalah **table-driven test**: semua kasus uji ditulis dalam satu tabel (slice), lalu dijalankan satu per satu dengan loop. Isinya:

- satu kasus yang **valid**
- lalu satu kasus untuk **setiap aturan** yang dilanggar, beserta field dan tag yang diharapkan gagal

```go
func TestCreateUserRequest(t *testing.T) {
	valid := CreateUserRequest{Name: "Budi", Email: "budi@example.com", Password: "rahasia123"}

	tests := []struct {
		name    string
		modify  func(r *CreateUserRequest)
		field   string // "" = harus valid
		tag     string
	}{
		{"valid", func(r *CreateUserRequest) {}, "", ""},
		{"nama kosong", func(r *CreateUserRequest) { r.Name = "" }, "name", "required"},
		{"email salah", func(r *CreateUserRequest) { r.Email = "budi" }, "email", "email"},
		{"password pendek", func(r *CreateUserRequest) { r.Password = "abc" }, "password", "password"},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := valid
			tt.modify(&req)
			err := validation.V.Struct(req)

			if tt.field == "" {
				if err != nil {
					t.Fatalf("harus valid, dapat: %v", err)
				}
				return
			}

			var verrs validator.ValidationErrors
			if !errors.As(err, &verrs) || len(verrs) != 1 {
				t.Fatalf("harus 1 error, dapat: %v", err)
			}
			if verrs[0].Field() != tt.field || verrs[0].Tag() != tt.tag {
				t.Errorf("dapat %s/%s, harusnya %s/%s", verrs[0].Field(), verrs[0].Tag(), tt.field, tt.tag)
			}
		})
	}
}
```

Trik pentingnya: **mulai dari struct yang valid, lalu ubah satu field saja di setiap kasus.** Dengan begitu setiap kasus hanya menghasilkan satu error. Test juga tidak bisa lolos karena alasan yang salah, misalnya gagal di field lain yang tidak sedang diuji.

Versi kartu, dengan beberapa cara menulis setiap aturan dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#validation--cheat-sheet).
