**What it is for:** the Indonesian translations of every error message we write ourselves: the `AppError` messages and the built-in answers of `ErrorHandler`. The code keeps writing English sentences, and this file is the dictionary.

| Part | Job |
|---|---|
| `indonesian` | a map: key = the English sentence exactly as in the code, value = the Indonesian sentence. `{0}`, `{1}` = values, such as a file name or a number |
| `Message(trans, text, params...)` | translates `text` into the language of `trans`. If it isn't in the table (for example for English), the original sentence is used, with `{0}`, `{1}` replaced by the values |

- `Setup` in `validation.go` puts this table into the `id` translator with `transID.Add`. English needs no table.
- `code` is never translated, so a client program reads the same code in every language.

Real results with `Accept-Language: id`:

| Sentence in the code | What the client receives |
|---|---|
| `wrong email or password` | `email atau password salah` |
| `product not found` | `produk tidak ditemukan` |
| `at most {0} files per request` | `maksimal 5 file per request` |

When you add a new message in the code, add its line here too. If you forget, there is no error at all: the message quietly stays in English.

**In the slides:** created in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package validation

import (
	"strconv"
	"strings"

	ut "github.com/go-playground/universal-translator"
)

// indonesian: translations of our own error messages.
// The key is the English sentence written in the code; {0}, {1} = values, e.g. a file name.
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

// Message translates one error message into the language of trans.
// If there is no translation (for example English), the original sentence is used.
func Message(trans ut.Translator, text string, params ...string) string {
	if s, err := trans.T(text, params...); err == nil {
		return s
	}
	for i, p := range params {
		text = strings.ReplaceAll(text, "{"+strconv.Itoa(i)+"}", p) // {0} -> the first value
	}
	return text
}
```
