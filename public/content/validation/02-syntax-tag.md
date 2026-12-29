Semua aturan untuk satu field ditulis di dalam **satu teks tag**, misalnya `validate:"required,email"`. Bab ini menjelaskan cara menulis teks itu: simbol apa yang dipakai, urutannya, dan jebakannya. Daftar semua aturan (tag) yang tersedia ada di bab Tag Bawaan.

## Bentuk dasar

Bentuk umumnya seperti ini:

```go
Field Type `validate:"tag1,tag2=param,tag3|tag4"`

// contoh setiap simbol di tabel
Email   string `validate:"required,email"`         // koma: wajib DAN format email
Name    string `validate:"min=3"`                  // =: parameter 3
Contact string `validate:"email|e164"`             // pipe: email ATAU nomor telepon
Role    string `validate:"oneof=admin user guest"` // spasi: tiga pilihan nilai
Secret  string `validate:"-"`                      // -: tidak dicek
Tags    string `validate:"excludesall=0x2C"`       // 0x2C: tidak boleh ada koma
Title   string `validate:"excludesall=0x7C"`       // 0x7C: tidak boleh ada pipe (|)
```

Setiap kata di dalamnya (`required`, `email`, `min=3`, dan seterusnya) disebut **tag**, yaitu satu aturan. Simbol di antaranya menentukan bagaimana aturan-aturan itu digabung:

| Simbol | Arti | Contoh |
| --- | --- | --- |
| `,` | **DAN**: semua tag harus lolos, dicek dari kiri ke kanan | `required,email` |
| `=` | Memberi parameter (angka atau nilai) ke tag | `min=3`, `oneof=red green` |
| `\|` | **ATAU**: cukup salah satu yang lolos | `email\|e164` |
| spasi di dalam parameter | Pemisah kalau parameternya berisi beberapa nilai | `oneof=admin user guest` |
| `-` | Jangan cek field ini | `validate:"-"` |
| `0x2C` | Cara menulis karakter koma di dalam parameter | `excludesall=0x2C` |
| `0x7C` | Cara menulis karakter pipe (`\|`) di dalam parameter | `excludesall=0x7C` |

Kenapa koma dan pipe harus ditulis `0x2C` dan `0x7C`? Karena `,` dan `|` sudah punya arti sendiri (DAN dan ATAU). Kalau ditulis langsung, validator mengira itu pemisah tag.

Tiga jebakan yang sering terjadi:

- **Jangan beri spasi setelah koma.** `"required, email"` dibaca sebagai tag `" email"` (dengan spasi di depan). Tag itu tidak dikenal, dan program panic (crash).
- **Huruf besar dan kecil dibedakan.** `Required` tidak sama dengan `required`.
- **Tag yang tidak dikenal membuat panic, bukan error biasa.** Pesannya seperti `Undefined validation function 'xyz' on field 'Name'`. Panic ini muncul saat validasi pertama kali dijalankan, jadi biasanya langsung ketahuan saat test.

## Urutan tag

Tag dicek satu per satu dari kiri ke kanan. Begitu ada satu tag yang gagal, pengecekan field itu **berhenti**. Jadi satu field paling banyak menghasilkan satu error.

```go
Email string `validate:"required,email"`
```

Kalau `Email` kosong, error-nya `required`, bukan `email`. Tag `email` tidak sempat dicek.

```anim
{
  "title": "Tag dicek dari kiri ke kanan dan berhenti di tag pertama yang gagal",
  "layout": "flow",
  "nodes": [
    {"id": "v", "label": "`Email`", "sub": "isi `\"\"`"},
    {"id": "req", "label": "`required`"},
    {"id": "em", "label": "`email`"}
  ],
  "edges": [
    {"from": "v", "to": "req"},
    {"from": "req", "to": "em", "dashed": true}
  ],
  "steps": [
    {"nodes": ["v"], "edges": ["v>req"], "token": {"edge": "v>req", "label": "\"\""}, "text": "`Email` yang kosong masuk ke tag paling kiri, `required`."},
    {"nodes": ["req"], "text": "`required` gagal, jadi pengecekan `Email` berhenti dan error-nya `required`."},
    {"nodes": ["em"], "edges": ["req>em"], "text": "Tag `email` tidak sempat dicek; satu field paling banyak menghasilkan satu error."}
  ]
}
```

Karena itu, tag yang menentukan "wajib atau boleh kosong" (`required`, `omitempty`) selalu ditaruh **paling depan**.

## Wajib atau opsional

Hal pertama yang perlu diputuskan untuk setiap field: **wajib diisi, atau boleh kosong?**

Di Go, field yang tidak diisi otomatis punya **zero value**, yaitu nilai kosong bawaan: `""` untuk teks, `0` untuk angka, `false` untuk bool, `nil` untuk pointer/slice/map.

Ada empat tag untuk mengatur ini. Semuanya ditaruh **paling depan**, sebelum aturan lain:

| Tag | Artinya dalam satu kalimat |
| --- | --- |
| `required` | "Wajib diisi." Kalau kosong, **gagal**. |
| `omitempty` | "Boleh kosong." Kalau kosong, aturan sesudahnya **dilewati**. |
| `omitnil` | "Boleh tidak dikirim." Hanya dilewati kalau nilainya **`nil`**. `""` dan `0` tetap dicek. |
| `omitzero` | Seperti `omitempty`, tapi lebih longgar: slice kosong `[]` dan pointer ke nilai kosong juga dilewati. |

Kalau tidak memakai satu pun dari keempatnya, aturan sesudahnya **selalu dicek**, termasuk saat nilainya kosong.

### Contoh dengan nilai yang sama

Bayangkan field `Nickname` dengan aturan `min=3` (minimal 3 huruf). Di depannya diberi tag yang berbeda-beda:

```go
Nickname string `validate:"required,min=3"`
Nickname string `validate:"omitempty,min=3"`
Nickname string `validate:"omitnil,min=3"`
Nickname string `validate:"omitzero,min=3"`
```

| Isi `Nickname` | `required,min=3` | `omitempty,min=3` | `omitnil,min=3` | `omitzero,min=3` |
| --- | --- | --- | --- | --- |
| `""` (kosong) | gagal `required` | lolos (dilewati) | **gagal `min`** | lolos (dilewati) |
| `"ab"` | gagal `min` | gagal `min` | gagal `min` | gagal `min` |
| `"jason"` | lolos | lolos | lolos | lolos |

Kalau nilainya **ada isinya**, keempatnya sama saja: aturan sesudahnya dicek. Bedanya hanya saat nilainya **kosong**.

`omitnil` gagal di baris pertama karena `""` bukan `nil`. Untuk `string` biasa, `omitnil` tidak berguna. Tag ini dibuat untuk **pointer**.

### Hasil tes untuk berbagai tipe

Semua baris di bawah memakai aturan yang pasti gagal kalau dicek (misalnya `min=3` untuk teks, `gt=5` untuk angka, `min=1` untuk slice). Jadi "lolos" artinya pengecekan **dilewati**.

| Nilai | `required` | `omitempty` | `omitnil` | `omitzero` |
| --- | --- | --- | --- | --- |
| `string` `""` | gagal | dilewati | dicek | dilewati |
| `int` `0` | gagal | dilewati | dicek | dilewati |
| `time.Time{}` | gagal | dilewati | dicek | dilewati |
| pointer `nil` | gagal | dilewati | dilewati | dilewati |
| pointer ke `""` | lolos | **dicek** | dicek | dilewati |
| slice `nil` | gagal | dilewati | dilewati | dilewati |
| slice kosong `[]string{}` | lolos | **dicek** | dicek | dilewati |
| struct kosong (bukan pointer) | gagal | dilewati | dicek | dilewati |

Hal yang sering bikin bingung, dilihat dari tabel:

- **`omitempty` pada pointer dan slice hanya melihat `nil`.** Pointer yang menunjuk ke `""` dan slice kosong `[]` **tetap dicek**. Kalau ingin keduanya ikut dilewati, pakai `omitzero`.
- **`omitnil` hanya melihat `nil`.** Untuk `string` dan `int` biasa (yang tidak pernah `nil`), artinya sama dengan tidak memakai tag apa-apa.
- **`required` pada pointer dan slice juga hanya melihat `nil`.** Pointer ke `""` dan slice `[]` dianggap sudah diisi.

### Kapan pakai yang mana

| Situasi | Tag |
| --- | --- |
| Field wajib diisi | `required` |
| Field boleh dikosongkan, tapi kalau diisi harus benar (contoh: nickname, nomor HP kedua) | `omitempty` |
| Field pointer: "tidak dikirim" boleh, tapi kalau dikirim, isinya tetap dicek, termasuk `""` (contoh: PATCH, di mana mengirim `""` itu perlu ditolak) | `omitnil` |
| Kosong dalam bentuk apa pun dianggap "tidak diisi" (`nil`, `[]`, pointer ke `""`) | `omitzero` |

**Gampangnya:** untuk kebanyakan kasus cukup `required` (wajib) atau `omitempty` (opsional). `omitnil` dan `omitzero` baru perlu saat memakai pointer atau slice dan perilaku `omitempty` kurang pas.

### Contoh `omitnil` untuk PATCH (lanjutan)

Endpoint PATCH mengubah sebagian data. Field yang tidak dikirim harus dibiarkan, tapi field yang dikirim harus valid:

```go
type UpdateProfile struct {
	Bio *string `validate:"omitnil,min=3"`
}
```

| Body JSON | Nilai `Bio` | Hasil |
| --- | --- | --- |
| `{}` | `nil` | lolos (tidak dikirim, tidak diubah) |
| `{"bio": ""}` | pointer ke `""` | gagal `min` (mengosongkan bio tidak diizinkan) |
| `{"bio": "Halo semua"}` | pointer ke `"Halo semua"` | lolos |

Untuk pointer, `omitempty` di sini hasilnya sama dengan `omitnil`, karena `omitempty` pada pointer juga hanya melihat `nil`. `omitnil` dipakai supaya maksudnya lebih jelas saat dibaca.

### Apa yang dianggap "kosong" oleh `required`

`required` menganggap kosong kalau nilainya sama dengan zero value Go:

| Tipe | Gagal `required` kalau |
| --- | --- |
| `string` | `""` |
| `int`, `float64` | `0` |
| `bool` | `false` |
| slice, map | `nil`. Slice kosong `[]int{}` tidak dianggap nil, jadi **lolos**. Tambahkan `min=1` kalau minimal harus ada satu isi |
| pointer | `nil`. Pointer yang menunjuk ke `""` atau `0` **lolos** |
| struct | zero value, tapi hanya kalau memakai `WithRequiredStructEnabled()` |
| `time.Time` | `time.Time{}` |

**Jebakan:** `required` pada `int` menolak `0`, dan pada `bool` menolak `false`. Padahal kadang `0` atau `false` adalah nilai yang sah. Contohnya stok barang yang memang 0, atau produk yang sengaja dinonaktifkan (`false`).

Solusinya pakai **pointer** (`*int`, `*bool`). Dengan pointer, kita bisa membedakan dua keadaan:

- tidak dikirim sama sekali: nilainya `nil`, gagal `required`
- dikirim dengan nilai 0: nilainya pointer ke `0`, lolos `required`

```go
type UpdateProduct struct {
	Stock    *int  `validate:"required,gte=0"` // 0 boleh, tidak dikirim = error
	IsActive *bool `validate:"required"`       // false boleh
}
```

## Arti `min`, `max`, `len` tergantung tipe

Tag yang sama bisa berarti beda, tergantung tipe field-nya:

| Tipe field | `min=3` berarti |
| --- | --- |
| `string` | minimal 3 **karakter**. Yang dihitung huruf, bukan byte: `"héllo"` dihitung 5 |
| angka | nilainya minimal 3 |
| slice, array, map | isinya minimal 3 item |
| `time.Duration` | durasi minimal, ditulis sebagai durasi: `min=1m` (1 menit) |

Contoh pemakaian dari tabel di atas:

```go
type CreateProduct struct {
	Name     string        `validate:"min=3"`  // minimal 3 karakter
	Stock    int           `validate:"min=3"`  // nilainya minimal 3
	Tags     []string      `validate:"min=3"`  // minimal 3 item
	CacheTTL time.Duration `validate:"min=1m"` // durasi minimal 1 menit
}
```

Aturan ini juga berlaku untuk `max`, `len`, `eq`, `ne`, `gt`, `gte`, `lt`, dan `lte`.

## Memakai nama tag selain `validate` (jarang dipakai)

Secara bawaan, validator membaca tag bernama `validate`. Nama ini bisa diganti. Contohnya framework Gin memakai nama `binding`:

```go
validate.SetTagName("binding")

type Login struct {
	Email string `binding:"required,email"`
}
```

Setelah `SetTagName("binding")`, validator membaca aturan dari `binding:"..."`, bukan dari `validate:"..."` lagi.
