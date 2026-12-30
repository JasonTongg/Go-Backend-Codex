**Kegunaan:** terjemahan bahasa Indonesia untuk semua pesan error buatan kita sendiri: pesan `AppError` dan jawaban bawaan `ErrorHandler`. Kode tetap menulis kalimat bahasa Inggris, dan file ini kamusnya.

| Bagian | Tugas |
|---|---|
| `indonesian` | map: kunci = kalimat bahasa Inggris persis seperti di kode, nilai = kalimat Indonesia. `{0}`, `{1}` = isian, misalnya nama file atau angka |
| `Message(trans, text, params...)` | menerjemahkan `text` ke bahasa `trans`. Kalau tidak ada di tabel (misalnya bahasa Inggris), kalimat aslinya dipakai, dengan `{0}`, `{1}` diganti isiannya |

- `Setup` di `validation.go` memasukkan tabel ini ke translator `id` dengan `transID.Add`. Bahasa Inggris tidak butuh tabel.
- `code` tidak pernah diterjemahkan, jadi program client tetap membaca kode yang sama di semua bahasa.

Hasil asli dengan `Accept-Language: id`:

| Kalimat di kode | Yang diterima client |
|---|---|
| `wrong email or password` | `email atau password salah` |
| `product not found` | `produk tidak ditemukan` |
| `at most {0} files per request` | `maksimal 5 file per request` |

Kalau menambah pesan baru di kode, tambahkan juga barisnya di sini. Kalau lupa, tidak ada error apa pun: pesannya diam-diam tetap bahasa Inggris.

**Di slide:** dibuat di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package validation

import (
	"strconv"
	"strings"

	ut "github.com/go-playground/universal-translator"
)

// indonesian: terjemahan pesan error kita sendiri.
// Kuncinya kalimat bahasa Inggris yang ditulis di kode; {0}, {1} = isian, misalnya nama file.
var indonesian = map[string]string{
	// ErrorHandler
	"input is not valid":              "input tidak valid",
	"invalid request":                 "request tidak valid",
	"product not found":               "produk tidak ditemukan",
	"server took too long to respond": "server terlalu lama menjawab",
	"something went wrong":            "terjadi kesalahan di server",

	// handler
	"id must be a number":              "id harus berupa angka",
	"route not found":                  "alamat tidak ditemukan",
	"method not allowed":               "method tidak diizinkan",
	"request body is too large":        "isi request terlalu besar",
	"body must be multipart/form-data": "isi request harus multipart/form-data",

	// middleware
	"login required":           "harus login dulu",
	"invalid or expired token": "token tidak valid atau sudah kedaluwarsa",
	"admin only":               "khusus admin",
	"too many requests":        "terlalu banyak request, coba lagi nanti",

	// service
	"wrong email or password":                   "email atau password salah",
	"email already registered":                  "email sudah terdaftar",
	"invalid or expired refresh token":          "refresh token tidak valid atau sudah kedaluwarsa",
	"too many login attempts, try again later":  "terlalu banyak percobaan login, coba lagi nanti",
	"send at least one image file":              "kirim minimal satu file gambar",
	"at most {0} files per request":             "maksimal {0} file per request",
	"{0}: each file must be at most {1} bytes":  "{0}: ukuran setiap file maksimal {1} byte",
	"{0}: only PNG and JPEG images are allowed": "{0}: hanya gambar PNG dan JPEG yang boleh",
}

// Message menerjemahkan satu pesan error ke bahasa trans.
// Kalau terjemahannya tidak ada (misalnya bahasa Inggris), kalimat aslinya dipakai.
func Message(trans ut.Translator, text string, params ...string) string {
	if s, err := trans.T(text, params...); err == nil {
		return s
	}
	for i, p := range params {
		text = strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p) // {0} -> isian pertama
	}
	return text
}
```
