Bab ini membahas dua arah berkas: **masuk** (client mengunggah file) dan **keluar** (server menyajikan file statis atau unduhan). Keduanya punya jebakan keamanan yang sering terlewat: file terlalu besar, tipe file palsu, nama file berbahaya, dan nama file dari URL yang ternyata bisa keluar dari folder.

Semua status, header, dan hasil di bab ini diukur dengan Fiber v2.52.9, memakai request multipart sungguhan lewat `app.Test(...)` atau server sungguhan dengan `curl`.

## Upload satu file

**Kegunaan:** foto profil, dokumen KTP, lampiran tiket. Client mengirim `multipart/form-data`, server membaca field bertipe file.

```go
app.Post("/avatar", func(c *fiber.Ctx) error {
	file, err := c.FormFile("avatar") // nama field di form
	if err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "field avatar wajib diisi"})
	}
	// file.Filename, file.Size, file.Header (header bagian multipart)
	return c.JSON(fiber.Map{"name": file.Filename, "size": file.Size})
})
```

`c.FormFile` mengembalikan `*multipart.FileHeader` (bukan isi file). Isinya dibuka dengan `file.Open()`, atau langsung disimpan dengan `c.SaveFile(file, tujuan)`.

Error yang bisa muncul dari `c.FormFile`, hasil percobaan:

| Kondisi | Error | Status yang wajar |
| --- | --- | --- |
| field `avatar` tidak ada, nama field salah, atau ada tetapi `filename` kosong | `fasthttp.ErrMissingFile`: `there is no uploaded file associated with the given key` | 400 |
| `Content-Type` bukan multipart (JSON, atau tidak ada) | error biasa: `request Content-Type has bad boundary or is not multipart/form-data` | 400 |
| body melebihi `BodyLimit` | tidak sampai ke handler (lihat bagian berikut) | 413 |

Untuk membedakan kasus pertama pakai `errors.Is(err, fasthttp.ErrMissingFile)` (import `github.com/valyala/fasthttp`, sudah ikut terpasang bersama Fiber). Error kedua tidak punya nilai khusus untuk dibandingkan, jadi cukup dijadikan `400` umum.

## Batas ukuran: `BodyLimit`

**Kegunaan:** menolak file raksasa sebelum memenuhi memori server.

Fiber membaca seluruh body request ke memori **sebelum** handler jalan. Batasnya `BodyLimit` di `fiber.Config`, bawaan **4 MiB**. Percobaan dengan server sungguhan dan `curl -F`:

| Pengaturan | File diunggah | Hasil |
| --- | --- | --- |
| bawaan (4 MiB) | 3 MiB | 200, `{"size":3145728}` |
| bawaan (4 MiB) | 5 MiB | 413, body `Request Entity Too Large` |
| `BodyLimit: 2 << 20` | 3 MiB | 413 |

Ada empat hal yang perlu diketahui:

- **Handler tidak pernah dijalankan** untuk request yang melewati batas. Response `413` ditulis Fiber langsung, dan koneksi ditutup (`Connection: close`).
- **Tetap lewat `ErrorHandler`.** Percobaan: dengan `ErrorHandler` dari [bab Error Handling](#fiber--error-handling), response menjadi `413 {"error":{"code":"payload_too_large","message":"Request Entity Too Large"}}`. Tanpa `ErrorHandler` sendiri, bodynya teks polos.
- **`BodyLimit` berlaku untuk seluruh aplikasi, bukan per route.** Batas harus cukup besar untuk route upload terbesar, dan itu berarti route JSON biasa juga menerima body sebesar itu. Kalau route lain perlu batas lebih ketat, pasang pemeriksaan sendiri:

```go
package main

import (
	"log"

	"github.com/gofiber/fiber/v2"
)

func LimitBody(n int) fiber.Handler {
	return func(c *fiber.Ctx) error {
		if len(c.Body()) > n {
			return fiber.ErrRequestEntityTooLarge
		}
		return c.Next()
	}
}

func main() {
	app := fiber.New(fiber.Config{BodyLimit: 10 << 20}) // batas terbesar, untuk route upload
	app.Post("/upload", func(c *fiber.Ctx) error { return c.SendString("diterima") })
	app.Post("/api/notes", LimitBody(1<<10), func(c *fiber.Ctx) error { return c.SendString("tersimpan") })
	log.Fatal(app.Listen(":8080"))
}
```

| Request | Status | Body |
| --- | --- | --- |
| 100 byte ke `/api/notes` | 200 | `tersimpan` |
| 2 KiB ke `/api/notes` (batas 1 KiB) | 413 | `Request Entity Too Large` |
| 3 MiB ke `/upload` | 200 | `diterima` |
| 3 MiB ke `/api/notes` | 413 | `Request Entity Too Large` |

(Bodynya sudah ada di memori saat middleware jalan, jadi pemeriksaan ini menolak response, bukan menghemat memori.)

- **Di `app.Test`, hasilnya bukan response 413** melainkan error Go `body size exceeds the given limit`. Untuk mengukur status `413`, pakai server sungguhan dan `curl`.

## Cek tipe file yang sebenarnya

**Kegunaan:** menolak file `.exe` atau skrip yang menyamar sebagai gambar.

Nama file dan header `Content-Type` dari client **bukan bukti**: keduanya ditulis client. Yang bisa dipercaya adalah isi file. `http.DetectContentType` membaca 512 byte pertama dan menebak tipenya dari tanda (magic bytes):

```go
f, err := file.Open()
if err != nil {
	return err
}
defer f.Close()

head := make([]byte, 512)
n, _ := f.Read(head)
kind := http.DetectContentType(head[:n])

ext, ok := allowed[kind] // allowed := map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}
if !ok {
	return c.Status(fiber.StatusUnsupportedMediaType).JSON(fiber.Map{"error": "tipe tidak didukung", "detected": kind})
}
c.Locals("ext", ext) // dipakai untuk nama file di langkah berikutnya
```

Hasil percobaan:

| File yang dikirim | Nama dari client | Tipe terdeteksi | Status |
| --- | --- | --- | --- |
| PNG asli | `ok.png` | `image/png` | 201 |
| teks `echo hacked` | `virus.png` | `text/plain; charset=utf-8` | 415 |

File palsu itu ditolak walau namanya "benar". Ekstensi file yang disimpan **diambil dari hasil deteksi** (`ext`), bukan dari nama kiriman client.

## Nama file yang aman

**Kegunaan:** mencegah file menimpa file lain atau keluar dari folder upload (path traversal).

Jangan memakai nama dari client untuk path di disk. Percobaan: nama file yang dikirim vs yang dibaca Fiber di `file.Filename`:

| Nama yang dikirim | `file.Filename` |
| --- | --- |
| `../../etc/passwd` | `passwd` |
| `a/b/c.txt` | `c.txt` |
| `..\..\evil.exe` | `..\..\evil.exe` (tidak diubah di Linux) |
| `..` | `..` |
| `résumé baru.pdf` | `résumé baru.pdf` |
| (kosong) | tidak dianggap file (`ErrMissingFile`) |

Pustaka multipart Go sudah memotong bagian folder bergaya `/`, tetapi garis miring terbalik tidak dipotong di Linux, dan nama seperti `..` lolos. Dua file bernama sama juga akan saling menimpa. Solusinya: **buat nama sendiri**, simpan nama asli hanya sebagai data (database), dan ekstensi dari hasil deteksi:

```go
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext // contoh: 3f9a1c0be2d47a65.png
}
```

Lalu dipakai saat menyimpan:

```go
dst := filepath.Join(dir, randomName(ext))
if err := c.SaveFile(file, dst); err != nil {
	return err
}
```

(Import: `crypto/rand`, `encoding/hex`, `path/filepath`.) Kalau nama asli perlu ditampilkan, simpan `file.Filename` di database dan tampilkan lewat header unduhan (lihat bagian unduhan).

### Perilaku `SaveFile`

`c.SaveFile(file, dst)` menyalin isi upload ke path `dst`. Hasil percobaan:

| Kasus | Hasil |
| --- | --- |
| folder tujuan belum ada | error `open up/x.txt: no such file or directory`, folder **tidak** dibuatkan |
| file tujuan sudah ada | langsung ditimpa (isi lama diganti) |
| izin file hasil simpan | `-rw-r--r--` (0644 dengan umask biasa) |
| izin folder tujuan yang sudah ada (`0755`) | tidak diubah |

Jadi buat folder upload sekali saat start (`os.MkdirAll("./uploads", 0o755)`), jangan di setiap request, dan karena file bisa menimpa, selalu pakai nama acak.

## Upload banyak file

**Kegunaan:** galeri produk, lampiran email, impor beberapa dokumen sekaligus.

Beberapa file dengan nama field yang sama (`files`) dibaca lewat `c.MultipartForm()`:

```go
func many(c *fiber.Ctx) error {
	form, err := c.MultipartForm()
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "bukan multipart/form-data")
	}
	files := form.File["files"] // []*multipart.FileHeader
	if len(files) > 10 {
		return fiber.NewError(fiber.StatusBadRequest, "maksimal 10 file")
	}
	names := make([]string, 0, len(files))
	for _, f := range files {
		names = append(names, fmt.Sprintf("%s:%d", f.Filename, f.Size))
	}
	return c.JSON(fiber.Map{"count": len(files), "files": names, "title": form.Value["title"]})
}
```

`form.File` berisi file, `form.Value` berisi field teks biasa dari form yang sama.

| Body | Status | Hasil |
| --- | --- | --- |
| `title=liburan`, `files=a.txt` (3 byte), `files=b.txt` (2 byte) | 200 | `{"count":2,"files":["a.txt:3","b.txt:2"],"title":["liburan"]}` |
| hanya `title=kosong` | 200 | `{"count":0,"files":[],"title":["kosong"]}` |
| 11 file | 400 | `maksimal 10 file` |
| body JSON | 400 | `bukan multipart/form-data` |

Tanpa file, `form.File["files"]` kosong (bukan error), jadi cek `len(files) == 0` sendiri kalau minimal satu file wajib. Batasi **jumlah** file di samping batas total ukuran body (`BodyLimit`).

## Handler upload lengkap

Gabungan semua pemeriksaan di atas:

```go
package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"log"
	"net/http"
	"os"
	"path/filepath"

	"github.com/gofiber/fiber/v2"
	"github.com/valyala/fasthttp"
)

const maxUpload = 2 << 20

var allowed = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}

func uploadAvatar(dir string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		file, err := c.FormFile("avatar")
		if err != nil {
			if errors.Is(err, fasthttp.ErrMissingFile) {
				return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "field avatar wajib diisi"})
			}
			return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "bukan multipart/form-data"})
		}
		if file.Size > maxUpload {
			return c.Status(fiber.StatusRequestEntityTooLarge).JSON(fiber.Map{"error": "file terlalu besar"})
		}
		f, err := file.Open()
		if err != nil {
			return err
		}
		defer f.Close()

		head := make([]byte, 512)
		n, _ := f.Read(head)
		ext, ok := allowed[http.DetectContentType(head[:n])]
		if !ok {
			return c.Status(fiber.StatusUnsupportedMediaType).JSON(fiber.Map{"error": "tipe tidak didukung"})
		}
		name := randomName(ext)
		if err := c.SaveFile(file, filepath.Join(dir, name)); err != nil {
			return err
		}
		return c.Status(fiber.StatusCreated).JSON(fiber.Map{"file": name, "size": file.Size})
	}
}

func main() {
	if err := os.MkdirAll("./uploads", 0o755); err != nil {
		log.Fatal(err)
	}
	app := fiber.New(fiber.Config{BodyLimit: maxUpload + 1<<10})
	app.Post("/avatar", uploadAvatar("./uploads"))
	log.Fatal(app.Listen(":8080"))
}
```

Hasil request ke server ini (diukur dengan `curl -F`):

| Request | Status | Body |
| --- | --- | --- |
| PNG asli, 69 byte | 201 | `{"file":"<16 hex>.png","size":69}` |
| teks bernama `virus.png` | 415 | `{"error":"tipe tidak didukung"}` |
| file 2 MiB pas | 201 | `{"file":"<16 hex>.png","size":2097152}` |
| file 3 MiB | 413 | `Request Entity Too Large` (dari `BodyLimit`, sebelum handler) |
| form tanpa field `avatar` | 400 | `{"error":"field avatar wajib diisi"}` |
| body JSON | 400 | `{"error":"bukan multipart/form-data"}` |

`BodyLimit` diberi tambahan `1<<10` (1 KiB) di atas `maxUpload` untuk header dan pembatas multipart, lalu `file.Size > maxUpload` memeriksa batas yang pas.

## Menyajikan file statis

**Kegunaan:** CSS, JS, gambar, dan halaman HTML dari satu server, tanpa web server tambahan.

```go
app.Static("/assets", "./static")                                          // folder, tanpa daftar isi
app.Static("/files", "./static", fiber.Static{Browse: true, MaxAge: 3600}) // dengan daftar isi dan cache
app.Static("/range", "./static", fiber.Static{ByteRange: true})            // dukung Range
```

`app.Static(prefix, root, config...)` melayani satu folder. Opsi `fiber.Static` yang dipakai:

| Opsi | Fungsi | Bawaan |
| --- | --- | --- |
| `Browse` | tampilkan daftar isi folder | `false` |
| `Index` | nama file indeks folder | `index.html` |
| `MaxAge` | detik untuk header `Cache-Control` | `0` (tanpa header) |
| `Compress` | kompres file statis | `false` |
| `ByteRange` | dukung `Range` (unduhan bisa dilanjutkan) | `false` |

Hasil percobaan dengan `app.Static("/assets", "./static")` (isi: `css/app.css`, `index.html`, folder `empty/`, dan folder `secret/` **di luar** `./static`):

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `Content-Type: text/css; charset=utf-8` |
| `GET /assets/` dan `GET /assets` | 200 | isi `index.html` |
| `GET /assets/index.html` | 200 | isi `index.html` (tanpa redirect) |
| `GET /assets/css` dan `/assets/css/` (folder tanpa index) | 404 | `Cannot GET /assets/css`, tanpa daftar isi |
| `GET /assets/nope.txt` | 404 | `Cannot GET /assets/nope.txt` |
| `GET /assets/../secret/key.txt` | 404 | folder di luar `./static` tidak terbaca |
| `GET /assets/%2e%2e/secret/key.txt` | 404 | sama |
| `GET /assets/..%2fsecret%2fkey.txt` | 404 | sama |
| `HEAD /assets/css/app.css` | 200 | tanpa body |
| `GET /assets/css/app.css` + `If-Modified-Since` di masa depan | 304 | tanpa body |
| `GET /assets/css/app.css` + `Range: bytes=0-3` | 200 | seluruh file (`Range` diabaikan tanpa `ByteRange`) |

Dengan `ByteRange: true`, `Range: bytes=0-3` dijawab `206` dengan `Content-Range: bytes 0-3/7` dan `Accept-Ranges: bytes`. Dengan `MaxAge: 3600`, response membawa `Cache-Control: public, max-age=3600`. Dengan `Browse: true`, `GET /files/css/` menampilkan daftar isi folder berupa HTML. Jangan nyalakan `Browse` untuk folder yang tidak murni publik.

**Tidak ada konflik route.** Berbeda dengan framework yang mendaftarkan wildcard, `Static` di Fiber hanya menjawab kalau file-nya ada, dan kalau tidak ada ia meneruskan ke handler berikutnya. Percobaan: `app.Static("/assets", ...)` lalu `app.Get("/assets/ping", ...)` tetap jalan (`GET /assets/ping` menjawab `pong`). Bahkan `app.Static("/", "./static")` bisa dipakai bersama `app.Get("/api/ping", ...)`: `GET /` menjawab `index.html`, `GET /css/app.css` menjawab file, `GET /api/ping` menjawab `pong`, dan `GET /nope` tetap `404 Cannot GET /nope`. Urutan pendaftaran tetap berlaku (lihat [bab Middleware](#fiber--middleware)).

## Unduhan file

**Kegunaan:** laporan PDF, ekspor CSV, lampiran yang harus tersimpan di komputer user dengan nama yang bagus.

`c.SendFile(path)` menyajikan file di browser. `c.Download(path, namaUnduhan)` memaksa unduh dengan nama yang kita tentukan:

```go
app.Get("/report", func(c *fiber.Ctx) error {
	return c.Download("./static/report.pdf", "laporan 2026.pdf")
})
```

| Nama unduhan | Header `Content-Disposition` |
| --- | --- |
| `laporan 2026.pdf` | `attachment; filename="laporan+2026.pdf"` |
| `lapóran.pdf` (non-ASCII) | `attachment; filename="lap%C3%B3ran.pdf"` |

Fiber mengubah nama lewat URL-escape: spasi menjadi `+`, dan huruf non-ASCII menjadi `%XX`. Tidak ada `filename*=UTF-8''...`, jadi browser bisa menampilkan nama yang berbeda dari yang kita tulis. Untuk nama unduhan yang pasti, pakai nama ASCII tanpa spasi. `Content-Type` (`application/pdf`) ditentukan dari ekstensi file di disk, dan `Accept-Ranges: bytes` ikut dikirim.

### Bahaya: nama file dari URL

**Kegunaan:** menyajikan file yang dipilih user (`/downloads/laporan.pdf`) tanpa membuka seluruh disk.

Ini jebakan paling berbahaya di bab ini. `c.SendFile` dan `c.Download` meneruskan path ke fasthttp, yang **mendekode `%2F` menjadi `/` sesudah** path dibersihkan. Percobaan dengan handler `c.SendFile("./static/" + c.Params("name"))`:

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /send/report.pdf` | 200 | isi `report.pdf` |
| `GET /send/..%2Fsecret%2Fkey.txt` | **200** | isi `secret/key.txt`, **file di luar `./static` terbaca** |
| `GET /send/%2e%2e/secret/key.txt` | 404 | (mengandung `/`, jadi tidak cocok dengan `:name`) |

Parameter route `:name` tidak didekode oleh Fiber, jadi `..%2Fsecret%2Fkey.txt` masuk apa adanya, lolos dari `filepath.Join`, lalu didekode di dalam `SendFile`. Memakai `filepath.Base` saja **tidak cukup**, karena string itu tidak mengandung `/` sebelum didekode. Pertahanan yang benar adalah **daftar karakter yang diizinkan** (whitelist), lalu pastikan file ada:

```go
package main

import (
	"fmt"
	"log"
	"os"
	"path/filepath"
	"regexp"

	"github.com/gofiber/fiber/v2"
)

var safeName = regexp.MustCompile(`^[A-Za-z0-9][A-Za-z0-9._-]*$`)

func download(dir string) fiber.Handler {
	return func(c *fiber.Ctx) error {
		name := c.Params("name")
		if !safeName.MatchString(name) {
			return fiber.NewError(fiber.StatusBadRequest, "nama file tidak valid")
		}
		path := filepath.Join(dir, name)
		if _, err := os.Stat(path); err != nil {
			return fiber.NewError(fiber.StatusNotFound, "file tidak ada")
		}
		return c.Download(path, name)
	}
}

func many(c *fiber.Ctx) error {
	form, err := c.MultipartForm()
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "bukan multipart/form-data")
	}
	files := form.File["files"] // []*multipart.FileHeader
	if len(files) > 10 {
		return fiber.NewError(fiber.StatusBadRequest, "maksimal 10 file")
	}
	names := make([]string, 0, len(files))
	for _, f := range files {
		names = append(names, fmt.Sprintf("%s:%d", f.Filename, f.Size))
	}
	return c.JSON(fiber.Map{"count": len(files), "files": names, "title": form.Value["title"]})
}

func main() {
	app := fiber.New()
	app.Static("/assets", "./static")                                          // folder, tanpa daftar isi
	app.Static("/files", "./static", fiber.Static{Browse: true, MaxAge: 3600}) // dengan daftar isi dan cache
	app.Static("/range", "./static", fiber.Static{ByteRange: true})            // dukung Range
	app.Get("/downloads/:name", download("./static"))
	app.Post("/many", many)
	log.Fatal(app.Listen(":8080"))
}
```

Hasil percobaan (server sungguhan dengan `curl`):

| Request | Status |
| --- | --- |
| `GET /downloads/report.pdf` | 200, `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="report.pdf"` |
| `GET /downloads/..%2Fsecret%2Fkey.txt` | 400 |
| `GET /downloads/%252e%252e%252fsecret%252fkey.txt` (didekode dua kali) | 400 |
| `GET /downloads/report.pdf%00.txt` | 400 |
| `GET /downloads/nope.pdf` | 404 |

Regex `^[A-Za-z0-9][A-Za-z0-9._-]*$` menolak `%`, `/`, `\`, dan nama yang diawali titik (`..`). Cara terbaik tetap tidak memakai nama dari user: simpan nama acak di disk (seperti `randomName` di atas) dan cari lewat id di database.

Pemeriksaan `os.Stat` juga penting: tanpa itu, file yang tidak ada menghasilkan `*fiber.Error` berpesan `sendfile: file ./static/nope.pdf not found`, yang membocorkan path server ke client lewat `ErrorHandler` bawaan. `c.Download` juga sudah menulis header `Content-Disposition` sebelum gagal.

## Static dari `embed.FS`

**Kegunaan:** satu binary tanpa folder pendamping. Frontend hasil build (HTML, CSS, JS) ikut tertanam di program, jadi deploy cukup menyalin satu file.

Untuk `embed.FS`, pakai middleware `filesystem` (`github.com/gofiber/fiber/v2/middleware/filesystem`). `app.Static` hanya untuk folder di disk.

```go
package main

import (
	"embed"
	"io/fs"
	"log"
	"net/http"

	"github.com/gofiber/fiber/v2"
	"github.com/gofiber/fiber/v2/middleware/filesystem"
)

//go:embed static
var staticFS embed.FS

func main() {
	sub, err := fs.Sub(staticFS, "static") // buang awalan "static/"
	if err != nil {
		log.Fatal(err)
	}
	notFound := func(c *fiber.Ctx) error {
		return c.Status(fiber.StatusNotFound).JSON(fiber.Map{"error": "not found"})
	}

	app := fiber.New()
	app.Get("/api/x", func(c *fiber.Ctx) error { return c.JSON(fiber.Map{"ok": true}) })
	app.Use("/api", notFound) // jangan sampai /api/... jatuh ke index.html
	app.Use("/assets", filesystem.New(filesystem.Config{Root: http.FS(sub)}), notFound)
	app.Use(filesystem.New(filesystem.Config{
		Root:         http.FS(sub),
		Index:        "index.html",
		NotFoundFile: "index.html", // fallback untuk SPA
	}))
	log.Fatal(app.Listen(":8080"))
}
```

Folder `static` harus berada di sebelah file Go dan dibaca saat **compile**. `fs.Sub` membuat URL `/assets/css/app.css` cocok dengan `static/css/app.css`. Hasil percobaan (server sungguhan):

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | isi file, `text/css` |
| `GET /` | 200 | `index.html` |
| `GET /dashboard/settings` | 200 | `index.html` (SPA yang mengatur rutenya sendiri) |
| `GET /api/x` | 200 | `{"ok":true}` (route biasa) |
| `GET /api/nope` | 404 | `{"error":"not found"}` |
| `GET /assets/nope.css` | 404 | `{"error":"not found"}` |
| `POST /dashboard` | 404 | `Cannot POST /dashboard` (middleware hanya melayani `GET` dan `HEAD`) |

Tiga catatan dari percobaan:

- **`NotFoundFile` menelan semua yang tidak cocok.** Tanpa dua penjaga `notFound` di atas, `GET /api/nope` dan `GET /assets/nope.css` dijawab `index.html` dengan status 200 (diukur), padahal client API mengharapkan 404. Pasang penjaga untuk prefix yang tidak boleh jatuh ke SPA, sebelum middleware fallback.
- **Folder tanpa file indeks dijawab `403 Forbidden`** (percobaan: `GET /assets/css` di `filesystem` tanpa `NotFoundFile`), bukan `404`.
- **Content-Type tanpa charset.** Middleware `filesystem` menjawab `text/css` dan `text/html`, sedangkan `app.Static` menjawab `text/css; charset=utf-8`.

Sebuah catatan umum: `embed` menyalin file ke binary, jadi mengubah file statis berarti build ulang. Untuk pengembangan frontend, sajikan dari folder biasa (`app.Static`) dan pakai `embed` hanya untuk rilis.

Selanjutnya: [Server, Graceful Shutdown & Konfigurasi](#fiber--server).
