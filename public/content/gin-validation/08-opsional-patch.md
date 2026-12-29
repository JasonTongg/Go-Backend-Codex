Bab ini membahas field yang **boleh tidak diisi**: kapan aturan dilewati (`omitempty`, `omitnil`, `omitzero`), kenapa `0` dan `false` sering ditolak oleh `required`, dan cara membuat endpoint PATCH yang hanya mengubah field yang dikirim client.

Versi yang dipakai: Gin v1.12.0 dengan validator v10.30.1 di dalamnya. Semua hasil di bab ini diukur lewat `c.ShouldBindJSON` / `c.ShouldBindQuery` dengan validator bawaan Gin (tag `binding`).

Bentuk respons sama dengan bab lain: **422** `{"errors": {...}}` untuk gagal validasi (dibuat oleh `FieldErrors` dari bab [Error Handling](#gin-validation--error-handling)) dan **400** `{"message": "..."}` untuk input yang rusak. Di tabel hasil, error 422 ditulis sebagai nama field dan aturan yang gagal, misalnya `name` (`min`). Kalimat pesannya mengikuti `FieldErrors` atau terjemahan yang kamu pasang (bab [Pesan Error & Terjemahan](#gin-validation--terjemahan)).

## Struct yang dipakai

```go
// data yang tersimpan
type User struct {
	ID    int     `json:"id"`
	Name  string  `json:"name"`
	Email string  `json:"email"`
	Age   int     `json:"age"`
	Bio   *string `json:"bio"` // kolom yang boleh NULL
}

// body PATCH /users/:id: semua field pointer + omitnil
type UpdateUserRequest struct {
	Name  *string `json:"name" binding:"omitnil,min=3,max=50"`
	Email *string `json:"email" binding:"omitnil,email"`
	Age   *int    `json:"age" binding:"omitnil,gte=17,lte=120"`
	Bio   *string `json:"bio" binding:"omitnil,min=3,max=160"`
}

// path /users/:id
type UserURI struct {
	ID int `uri:"id" binding:"required,gt=0"`
}
```

`UpdateUserRequest` adalah versi "sebagian" dari `RegisterRequest{Name, Email, Age, Password}`: aturannya sama, tapi setiap field boleh tidak dikirim.

## Tidak dikirim vs dikirim kosong

**Kegunaan:** endpoint edit profil, pengaturan akun, atau update produk, di mana "client tidak menyentuh field ini" harus dibedakan dari "client sengaja mengosongkannya".

`ShouldBindJSON` memakai `encoding/json`. Field yang tidak ada di JSON dibiarkan berisi **zero value**: `""` untuk string, `0` untuk angka, `false` untuk bool, `nil` untuk pointer dan slice. Akibatnya, pada `string` biasa, "tidak dikirim" dan "dikirim kosong" sama-sama menjadi `""`.

Pointer menyelesaikan ini, karena pointer punya satu keadaan tambahan: `nil`.

```go
type NameTest struct {
	Name  string  `json:"name"`
	NameP *string `json:"name_p"`
}
```

**Data:**

| Body |
| --- |
| `{}` |
| `{"name":null,"name_p":null}` |
| `{"name":"","name_p":""}` |
| `{"name":"Budi","name_p":"Budi"}` |

**Hasil** setelah `ShouldBindJSON`:

| Body | `Name string` | `NameP *string` |
| --- | --- | --- |
| `{}` | `""` | `nil` |
| `null` | `""` | `nil` |
| `""` | `""` | pointer ke `""` |
| `"Budi"` | `"Budi"` | pointer ke `"Budi"` |

- `string` biasa hanya punya dua keadaan yang bisa dibedakan: kosong dan berisi.
- `*string` punya tiga: `nil` (tidak dikirim), pointer ke `""` (dikirim kosong), pointer ke isi.
- `null` dan "tidak dikirim" **sama-sama `nil`**. Kalau keduanya harus dibedakan, lihat bagian **null = hapus** di akhir bab.

## omitempty, omitnil, omitzero

**Kegunaan:** field opsional seperti nickname, nomor HP kedua, website, atau filter pencarian. Kalau tidak diisi, lewati. Kalau diisi, isinya tetap harus benar.

Ketiga tag ini ditaruh **paling depan**, sebelum aturan lain. Bedanya ada pada apa yang dianggap "tidak diisi":

| Tag | Aturan sesudahnya dilewati kalau |
| --- | --- |
| `omitempty` | nilainya zero value. Untuk pointer dan slice: hanya kalau `nil` |
| `omitnil` | nilainya `nil`. `""` dan `0` tetap dicek |
| `omitzero` | nilainya zero value, termasuk pointer ke `""`/`0` dan slice kosong `[]` |
| (tanpa ketiganya) | tidak pernah dilewati, termasuk saat `nil` |

### Hasil tes

Setiap baris memakai aturan yang pasti gagal kalau dicek (`min=3` untuk teks, `gt=5` untuk angka, `min=1` untuk slice). Jadi "lolos" artinya aturan itu **dilewati**.

**Data:** body JSON dengan satu field `v`, tipenya sesuai kolom pertama.

| Tipe field | Body |
| --- | --- |
| `string` | `{}` atau `{"v":""}` |
| `*string` | `{}` atau `{"v":null}` |
| `*string` | `{"v":""}` |
| `int` | `{}` atau `{"v":0}` |
| `*int` | `{}` |
| `*int` | `{"v":0}` |
| `[]string` | `{}` |
| `[]string` | `{"v":[]}` |

**Hasil:**

| Nilai di Go | `required` | `omitempty` | `omitnil` | `omitzero` | tanpa tag |
| --- | --- | --- | --- | --- | --- |
| `string` `""` | gagal `required` | lolos | gagal `min` | lolos | gagal `min` |
| `*string` `nil` | gagal `required` | lolos | lolos | lolos | gagal `min` |
| `*string` ke `""` | gagal `min` | **gagal `min`** | gagal `min` | lolos | gagal `min` |
| `int` `0` | gagal `required` | lolos | gagal `gt` | lolos | gagal `gt` |
| `*int` `nil` | gagal `required` | lolos | lolos | lolos | gagal `gt` |
| `*int` ke `0` | gagal `gt` | **gagal `gt`** | gagal `gt` | lolos | gagal `gt` |
| `[]string` `nil` | gagal `required` | lolos | lolos | lolos | gagal `min` |
| `[]string{}` | gagal `min` | **gagal `min`** | gagal `min` | lolos | gagal `min` |

Hal yang sering bikin bingung, dilihat dari tabel:

- **`omitempty` pada pointer dan slice hanya melihat `nil`.** Pointer ke `""` dan slice `[]` tetap dicek. Untuk pointer, `omitempty` dan `omitnil` hasilnya sama.
- **`omitnil` pada `string` dan `int` biasa tidak berguna.** Nilainya tidak pernah `nil`, jadi aturan selalu dicek, sama seperti tanpa tag.
- **`required` pada pointer hanya melihat `nil`.** Pointer ke `""` lolos `required`, lalu ditangkap aturan sesudahnya (di sini `min`).
- **Pointer `nil` tanpa tag omit tetap dicek** dan gagal di `min`. Field pointer opsional selalu butuh `omitnil` (atau `omitempty`).

### Kapan pakai yang mana

| Situasi | Tag |
| --- | --- |
| Field wajib | `required` |
| Field biasa yang boleh kosong, kalau diisi harus benar (nickname, HP kedua) | `omitempty` |
| Field pointer: tidak dikirim boleh, tapi kalau dikirim tetap dicek, termasuk `""` (PATCH) | `omitnil` |
| Kosong dalam bentuk apa pun (`nil`, `""`, `[]`, pointer ke `""`) dianggap tidak diisi | `omitzero` |

## `required` dengan 0 dan false

**Kegunaan:** nilai yang sah walaupun nol atau `false`: stok `0`, diskon `0`, harga gratis `0`, `is_active: false`, `notify_email: false`.

`required` memeriksa "bukan zero value". Untuk `int`, `0` adalah zero value. Untuk `bool`, `false` adalah zero value. Jadi `required` **menolak** nilai yang sebenarnya sah.

```go
type StockRequest struct {
	Stock  *int  `json:"stock" binding:"required,gte=0"` // wajib dikirim, 0 boleh
	Active *bool `json:"active" binding:"required"`      // wajib dikirim, false boleh
}
```

**Data:**

| Body |
| --- |
| `{}` |
| `{"stock":0,"active":false}` |
| `{"stock":-1,"active":true}` |
| `{"stock":0}` |

**Hasil** dengan `StockRequest`:

| Body | Hasil |
| --- | --- |
| `{}` | 422: `stock` (`required`), `active` (`required`) |
| `{"stock":0,"active":false}` | lolos |
| `{"stock":-1,"active":true}` | 422: `stock` (`gte`) |
| `{"stock":0}` | 422: `active` (`required`) |

Perbandingan dengan tipe biasa. Body berisi satu field `v` dengan tipe sesuai kolom:

| Body | `int` `required,gte=0` | `int` `gte=0` | `*int` `required,gte=0` |
| --- | --- | --- | --- |
| `{}` | gagal `required` | lolos | gagal `required` |
| `{"v":0}` | **gagal `required`** | lolos | lolos |
| `{"v":-1}` | gagal `gte` | gagal `gte` | gagal `gte` |
| `{"v":5}` | lolos | lolos | lolos |

Untuk bool:

| Body | `bool` `required` | `*bool` `required` |
| --- | --- | --- |
| `{}` | gagal `required` | gagal `required` |
| `{"v":false}` | **gagal `required`** | lolos |
| `{"v":true}` | lolos | lolos |

Pilihannya:

| Kebutuhan | Tulis |
| --- | --- |
| `0` boleh dan tidak dikirim juga boleh (dianggap `0`) | `int` dengan `gte=0`, tanpa `required` |
| `0` boleh, tapi field **wajib** dikirim | `*int` dengan `required,gte=0` |
| `false` boleh, tapi field **wajib** dikirim | `*bool` dengan `required` |
| `bool` yang tidak dikirim berarti `false` | `bool` tanpa tag |

Untuk nilai yang memang tidak boleh `0`, `required` sering tidak perlu. `Item{ProductID, Qty}` di koleksi ini menulis `Qty int binding:"gte=1,lte=100"` tanpa `required`: `{"product_id":"P-1"}` dan `{"product_id":"P-1","qty":0}` sama-sama gagal di `gte`, jadi pesannya "minimal 1", bukan "wajib diisi".

**Jebakan pointer ke string kosong.** `*string` dengan `required` saja meloloskan `{"v":""}`. Kalau `""` tidak boleh, tambahkan aturan isi:

| Body | `*string` `required` | `*string` `required,min=1` |
| --- | --- | --- |
| `{}` | gagal `required` | gagal `required` |
| `{"v":""}` | **lolos** | gagal `min` |
| `{"v":"a"}` | lolos | lolos |

## Handler PATCH

**Kegunaan:** `PATCH /users/:id`, `PATCH /products/:id`, `PATCH /settings`: client hanya mengirim field yang berubah, sisanya harus tetap seperti semula.

### Kenapa tidak memakai struct biasa

Kalau body PATCH dibaca ke struct dengan field biasa lalu semua field disalin, field yang tidak dikirim ikut tertimpa zero value:

```go
type PlainUpdate struct {
	Name  string `json:"name"`
	Email string `json:"email"`
	Age   int    `json:"age"`
}
```

**Data:** user tersimpan.

| id | name | email | age |
| --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 |

Body `{"age":30}`, lalu `u.Name, u.Email, u.Age = req.Name, req.Email, req.Age`.

**Hasil:**

| id | name | email | age |
| --- | --- | --- | --- |
| 1 | `""` | `""` | 30 |

Nama dan email hilang, padahal client hanya ingin mengubah umur.

### Versi yang benar: pointer + `omitnil` + `Apply`

Pakai `UpdateUserRequest` (semua field pointer dengan `omitnil`), lalu salin **hanya** field yang tidak `nil`:

```go
// Apply hanya mengubah field yang dikirim (pointer-nya tidak nil).
func (r UpdateUserRequest) Apply(u *User) {
	if r.Name != nil {
		u.Name = *r.Name
	}
	if r.Email != nil {
		u.Email = *r.Email
	}
	if r.Age != nil {
		u.Age = *r.Age
	}
	if r.Bio != nil {
		u.Bio = r.Bio
	}
}
```

Handler lengkapnya, dengan penyimpanan di memori supaya contoh bisa langsung dijalankan:

```go
import (
	"encoding/json"
	"log"
	"net/http"
	"sync"

	"github.com/gin-gonic/gin"
)

var (
	mu    sync.Mutex
	users = map[int]*User{
		1: {ID: 1, Name: "Budi", Email: "budi@mail.com", Age: 25},
	}
)

func updateUser(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "id tidak valid"})
		return
	}

	var req UpdateUserRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "body JSON tidak valid"})
		return
	}

	mu.Lock()
	defer mu.Unlock()
	u, ok := users[uri.ID]
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user tidak ditemukan"})
		return
	}
	req.Apply(u)
	c.JSON(http.StatusOK, u)
}

func newRouter() *gin.Engine {
	router := gin.New()
	router.PATCH("/users/:id", updateUser)
	router.PATCH("/v2/users/:id", updateUserNull) // bagian null = hapus
	router.GET("/products", listProducts)         // bagian query string
	return router
}

func main() {
	log.Fatal(newRouter().Run(":8080"))
}
```

`encoding/json` dipakai oleh `updateUserNull` di bagian berikutnya. Di aplikasi nyata, `users` diganti query ke database, dan `Apply` diganti `UPDATE` yang hanya menyentuh kolom yang dikirim.

```anim
{
  "title": "Alur updateUser untuk PATCH /users/1 dengan body {\"age\":30}",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "request", "sub": "`PATCH /users/1`"},
    {"id": "uri", "label": "`ShouldBindUri`", "sub": "`id`"},
    {"id": "body", "label": "`ShouldBindJSON`", "sub": "`omitnil`"},
    {"id": "find", "label": "cari user", "sub": "`users[uri.ID]`"},
    {"id": "apply", "label": "`Apply`", "sub": "hanya yang bukan `nil`"},
    {"id": "c", "label": "client"}
  ],
  "edges": [
    {"from": "req", "to": "uri"},
    {"from": "uri", "to": "body"},
    {"from": "body", "to": "find"},
    {"from": "find", "to": "apply"},
    {"from": "apply", "to": "c"}
  ],
  "steps": [
    {"nodes": ["req"], "edges": ["req>uri"], "token": {"edge": "req>uri", "label": "PATCH"}, "text": "`PATCH /users/1` datang dengan body `{\"age\":30}`."},
    {"nodes": ["uri"], "text": "`ShouldBindUri` membaca `id` dari path; kalau tidak valid (misalnya `/users/abc`), dibalas `400` `id tidak valid`."},
    {"nodes": ["body"], "edges": ["uri>body"], "text": "`ShouldBindJSON` mengisi `UpdateUserRequest`: hanya `Age` yang tidak `nil`, dan validasi tetap jalan untuk field yang dikirim."},
    {"nodes": ["body"], "text": "Body yang salah ditolak di sini (`422` atau `400`), sebelum menyentuh penyimpanan."},
    {"nodes": ["find"], "edges": ["body>find"], "text": "User dicari di `users`; kalau tidak ada (misalnya `/users/9`), dibalas `404`."},
    {"nodes": ["apply"], "edges": ["find>apply"], "token": {"edge": "find>apply", "label": "age = 30"}, "text": "`Apply` hanya menyalin field yang pointer-nya tidak `nil`, jadi hanya `Age` yang berubah menjadi 30."},
    {"nodes": ["c"], "edges": ["apply>c"], "token": {"edge": "apply>c", "label": "200"}, "text": "Client menerima `200` dengan nama dan email yang tetap: `{\"id\":1,\"name\":\"Budi\",\"email\":\"budi@mail.com\",\"age\":30,\"bio\":null}`."}
  ]
}
```

**Data:** user tersimpan sebelum request pertama.

| id | name | email | age | bio |
| --- | --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 | null |

**Hasil**, request dijalankan berurutan ke `PATCH /users/1` (kecuali dua baris terakhir):

| Body | Status | Response / field yang gagal |
| --- | --- | --- |
| `{"age":30}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":30,"bio":null}` |
| `{"name":"Budi Santoso","email":"budi.s@mail.com"}` | 200 | `{"id":1,"name":"Budi Santoso","email":"budi.s@mail.com","age":30,"bio":null}` |
| `{}` | 200 | tidak ada yang berubah |
| `{"name":null}` | 200 | tidak ada yang berubah |
| `{"name":""}` | 422 | `name` (`min`) |
| `{"email":"budi@","age":15}` | 422 | `email` (`email`), `age` (`gte`) |
| `{"bio":"Suka kopi"}` | 200 | `{"id":1,"name":"Budi Santoso","email":"budi.s@mail.com","age":30,"bio":"Suka kopi"}` |
| `{"bio":null}` | 200 | tidak ada yang berubah, `bio` tetap `"Suka kopi"` |
| `{"name":` | 400 | `{"message":"body JSON tidak valid"}` |
| `{"age":30}` ke `/users/9` | 404 | `{"message":"user tidak ditemukan"}` |
| `{"age":30}` ke `/users/abc` | 400 | `{"message":"id tidak valid"}` |

Hal yang perlu diketahui:

- **Validasi tetap jalan untuk field yang dikirim.** `{"name":""}` ditolak, jadi client tidak bisa mengosongkan nama lewat PATCH.
- **Body `{}` lolos** dan tidak mengubah apa pun. Kalau ingin menolaknya, cek `req == (UpdateUserRequest{})` sesudah bind. Semua field pointer, jadi perbandingan ini bernilai `true` hanya kalau semuanya `nil`.
- **`null` sama dengan tidak dikirim.** `{"bio":null}` tidak menghapus bio. Kalau client perlu menghapus nilai, lanjut ke bagian berikutnya.
- **Validasi sebelum mengambil data.** Body yang salah ditolak sebelum menyentuh penyimpanan, jadi tidak ada query yang sia-sia.

## null = hapus (lanjutan)

**Kegunaan:** kolom yang boleh `NULL` dan boleh dihapus user, misalnya bio, foto profil, tanggal lahir, atau nomor HP kedua. Butuh tiga arti: tidak dikirim = biarkan, `null` = hapus, isi = ganti.

Pointer saja tidak cukup, karena `null` dan "tidak dikirim" sama-sama `nil`. Caranya: baca body **dua kali**, sekali ke struct (untuk validasi) dan sekali ke `map[string]json.RawMessage` (untuk tahu key apa saja yang dikirim, termasuk yang bernilai `null`).

Body request di Gin hanya bisa dibaca sekali. `c.ShouldBindBodyWithJSON` menyimpan isi body di context pada pemanggilan pertama, jadi pemanggilan kedua membaca salinan itu (lihat bab [Tag binding & Sumber Data](#gin-validation--binding-sumber)).

```go
func updateUserNull(c *gin.Context) {
	var uri UserURI
	if err := c.ShouldBindUri(&uri); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "id tidak valid"})
		return
	}

	// 1. baca ke struct + validasi (body disimpan di context)
	var req UpdateUserRequest
	if err := c.ShouldBindBodyWithJSON(&req); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "body JSON tidak valid"})
		return
	}

	// 2. baca body yang sama ke map: key apa saja yang dikirim?
	var sent map[string]json.RawMessage
	if err := c.ShouldBindBodyWithJSON(&sent); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"message": "body JSON tidak valid"})
		return
	}

	mu.Lock()
	defer mu.Unlock()
	u, ok := users[uri.ID]
	if !ok {
		c.JSON(http.StatusNotFound, gin.H{"message": "user tidak ditemukan"})
		return
	}
	req.Apply(u)
	if raw, ok := sent["bio"]; ok && string(raw) == "null" {
		u.Bio = nil // "bio": null → hapus bio
	}
	c.JSON(http.StatusOK, u)
}
```

Validator Gin melewati map (hanya struct yang divalidasi), jadi pemanggilan kedua tidak memicu validasi apa pun.

**Data:** user tersimpan sebelum request pertama.

| id | name | email | age | bio |
| --- | --- | --- | --- | --- |
| 1 | Budi | budi@mail.com | 25 | null |

**Hasil**, berurutan ke `PATCH /v2/users/1`:

| Body | Status | Response / field yang gagal |
| --- | --- | --- |
| `{"bio":"Suka kopi"}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":25,"bio":"Suka kopi"}` |
| `{"age":31}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":31,"bio":"Suka kopi"}` |
| `{"bio":null}` | 200 | `{"id":1,"name":"Budi","email":"budi@mail.com","age":31,"bio":null}` |
| `{"bio":""}` | 422 | `bio` (`min`) |

- `{"age":31}` tidak menyentuh bio (key `bio` tidak ada di map).
- `{"bio":null}` menghapus bio. `omitnil` melewati `nil`, jadi `null` lolos validasi.
- `{"bio":""}` tetap ditolak. Satu-satunya cara menghapus adalah `null`.

Pakai cara ini hanya untuk field yang memang boleh dihapus. Untuk field lain (`name`, `email`), `null` cukup dianggap "tidak dikirim" seperti di handler sebelumnya.

## Query string dan pointer

**Kegunaan:** filter daftar produk atau laporan di mana `0` adalah nilai filter yang sah, misalnya `?min_price=0` (harga mulai 0, termasuk produk gratis) yang berbeda dari "tidak difilter".

Pointer juga bekerja di `ShouldBindQuery` (tag `form`):

```go
type ProductQuery struct {
	MinPrice *int `form:"min_price" binding:"omitnil,gte=0"`
	Page     int  `form:"page,default=1" binding:"gte=1"`
}

func listProducts(c *gin.Context) {
	var q ProductQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		if errs := FieldErrors(err); errs != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": errs})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": "query tidak valid"})
		return
	}
	if q.MinPrice == nil {
		c.JSON(http.StatusOK, gin.H{"min_price": "tidak difilter", "page": q.Page})
		return
	}
	c.JSON(http.StatusOK, gin.H{"min_price": *q.MinPrice, "page": q.Page})
}
```

**Data:** `GET /products` dengan query berbeda-beda.

**Hasil:**

| Query | Status | Response / field yang gagal |
| --- | --- | --- |
| (kosong) | 200 | `{"min_price":"tidak difilter","page":1}` |
| `?min_price=0` | 200 | `{"min_price":0,"page":1}` |
| `?min_price=` | 200 | `{"min_price":0,"page":1}` |
| `?min_price=-5` | 422 | `min_price` (`gte`) |
| `?min_price=abc` | 400 | `{"message":"query tidak valid"}` |
| `?page=0` | 422 | `page` (`gte`) |
| `?page=` | 200 | `{"min_price":"tidak difilter","page":1}` |

- **Parameter tidak ada** → pointer `nil`, filter tidak dipakai.
- **`?min_price=` (ada tapi kosong)** → pointer ke `0`, **bukan** `nil`. Kalau `?min_price=` harus berarti "tidak difilter", jangan andalkan pointer. Cek `c.Query("min_price") == ""` sendiri.
- **`default=1`** di tag `form` mengisi `page` saat parameter tidak ada **atau** kosong, sebelum validasi berjalan.
- **`abc` bukan angka** → error konversi dari Gin (bukan error validasi), jadi 400.

**Gampangnya:** field wajib pakai `required`, field opsional biasa pakai `omitempty`. Kalau `0`/`false` sah atau perlu membedakan "tidak dikirim", pakai pointer: `required` untuk wajib dikirim, `omitnil` untuk boleh tidak dikirim. PATCH = semua field pointer + `omitnil` + `Apply` yang hanya menyalin field yang tidak `nil`. Perlu `null` = hapus? Baca body kedua kali ke `map[string]json.RawMessage` lewat `ShouldBindBodyWithJSON`.
