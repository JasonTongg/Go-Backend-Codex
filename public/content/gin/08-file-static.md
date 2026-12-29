Bab ini membahas dua arah berkas: **masuk** (client mengunggah file) dan **keluar** (server menyajikan file statis atau unduhan). Keduanya punya jebakan keamanan yang sering terlewat: file terlalu besar, tipe file palsu, nama file berbahaya, dan folder yang ikut terbuka.

Semua status, header, dan hasil di bab ini diukur dengan Gin v1.12.0 lewat `httptest` dan `router.ServeHTTP`, memakai request multipart sungguhan.

## Upload satu file

**Kegunaan:** foto profil, dokumen KTP, lampiran tiket. Client mengirim `multipart/form-data`, server membaca field bertipe file.

```go
router.POST("/avatar", func(c *gin.Context) {
	file, err := c.FormFile("avatar") // nama field di form
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "field avatar wajib diisi"})
		return
	}
	// file.Filename, file.Size, file.Header (header bagian multipart)
	c.JSON(http.StatusOK, gin.H{"name": file.Filename, "size": file.Size})
})
```

`c.FormFile` mengembalikan `*multipart.FileHeader` (bukan isi file). Isinya dibuka dengan `file.Open()`, atau langsung disimpan dengan `c.SaveUploadedFile(file, tujuan)`.

Error yang bisa muncul dari `c.FormFile`, hasil percobaan:

| Kondisi | Error | Status yang wajar |
| --- | --- | --- |
| field `avatar` tidak ada, atau ada tetapi `filename` kosong | `http.ErrMissingFile` (`http: no such file`) | 400 |
| `Content-Type` bukan multipart (misalnya JSON) | `request Content-Type isn't multipart/form-data` | 400 |
| body melebihi batas `MaxBytesReader` | `*http.MaxBytesError` | 413 |

Pakai `errors.Is(err, http.ErrMissingFile)` dan `errors.As(err, &maxBytesErr)` untuk membedakannya, bukan membandingkan teks.

## Batas ukuran: `MaxMultipartMemory` bukan batas upload

**Kegunaan:** menolak file raksasa sebelum memenuhi disk atau memori server.

`router.MaxMultipartMemory` (bawaan **32 MiB**) sering disangka batas ukuran upload. Bukan. Itu hanya batas **memori**: bagian file yang melewati batas ditulis ke file sementara di disk, bukan ditolak. Percobaan dengan `MaxMultipartMemory = 1 << 10` (1 KiB) dan upload 2 MiB:

| Pengaturan | File diunggah | Hasil |
| --- | --- | --- |
| `MaxMultipartMemory = 1 KiB` | 2 MiB | 200, `size=2097152` (tetap diterima) |

Batas ukuran sebenarnya dipasang dengan `http.MaxBytesReader` **sebelum** body dibaca. Di bab ini `maxUpload` adalah konstanta `2 << 20` (2 MiB):

```go
c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, maxUpload+1<<10)
file, err := c.FormFile("avatar")
if err != nil || file.Size > maxUpload {
	// versi lengkap yang membedakan jenis error ada di handler lengkap di bawah
	c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file terlalu besar"})
	return
}
```

Tambahan `1<<10` (1 KiB) memberi ruang untuk header dan pembatas multipart. Sesudah `FormFile`, ukuran file dicek lagi dengan `file.Size > maxUpload` untuk batas yang pas. Hasilnya: upload 3 MiB dibalas `413 {"error":"file terlalu besar"}`.

## Cek tipe file yang sebenarnya

**Kegunaan:** menolak file `.exe` atau skrip yang menyamar sebagai gambar.

Nama file dan header `Content-Type` dari client **bukan bukti**: keduanya ditulis client. Yang bisa dipercaya adalah isi file. `http.DetectContentType` membaca 512 byte pertama dan menebak tipenya dari tanda (magic bytes):

```go
f, err := file.Open()
if err != nil {
	c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
	return
}
defer f.Close()

head := make([]byte, 512)
n, _ := f.Read(head)
kind := http.DetectContentType(head[:n])

ext, ok := allowed[kind] // allowed := map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}
if !ok {
	c.JSON(http.StatusUnsupportedMediaType, gin.H{"error": "tipe tidak didukung", "detected": kind})
	return
}
c.Set("ext", ext) // dipakai untuk nama file di langkah berikutnya
```

Hasil percobaan:

| File yang dikirim | Nama dan `Content-Type` dari client | Tipe terdeteksi | Status |
| --- | --- | --- | --- |
| PNG asli | `foto.png`, `image/png` | `image/png` | 201 |
| teks `echo hacked` | `virus.png`, `image/png` | `text/plain; charset=utf-8` | 415 |

File palsu itu ditolak walau nama dan tipenya "benar". Ekstensi file yang disimpan **diambil dari hasil deteksi** (`ext`), bukan dari nama kiriman client.

## Nama file yang aman

**Kegunaan:** mencegah file menimpa file lain atau keluar dari folder upload (path traversal).

Jangan memakai nama dari client untuk path di disk. Percobaan: nama file yang dikirim vs yang dibaca Gin di `file.Filename`:

| Nama yang dikirim | `file.Filename` |
| --- | --- |
| `../../etc/passwd` | `passwd` |
| `a/b/c.txt` | `c.txt` |
| `..\..\evil.exe` | `..\..\evil.exe` (tidak diubah di Linux) |
| `..` | `..` |
| `résumé baru.pdf` | `résumé baru.pdf` |
| (kosong) | tidak dianggap file (`ErrMissingFile`) |

Go sudah memotong bagian folder bergaya `/` (lewat `filepath.Base` di paket `mime/multipart`), tetapi garis miring terbalik tidak dipotong di Linux, dan nama seperti `..` lolos. Dua file bernama sama juga akan saling menimpa (percobaan: `SaveUploadedFile` ke file yang sudah ada langsung menimpanya). Solusinya: **buat nama sendiri**, simpan nama asli hanya sebagai data (database), dan ekstensi dari hasil deteksi:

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
if err := c.SaveUploadedFile(file, dst); err != nil {
	c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
	return
}
```

(Import: `crypto/rand`, `encoding/hex`, `path/filepath`.) Kalau nama asli perlu ditampilkan, simpan `file.Filename` di database dan tampilkan lewat header unduhan (lihat bagian unduhan).

### `SaveUploadedFile` mengubah izin folder

`c.SaveUploadedFile(file, dst, perm...)` membuat folder tujuan kalau belum ada, menyalin isi, dan menulis file dengan izin `0644`. Ada satu perilaku yang tidak terduga: ia memanggil `os.Chmod` pada folder tujuan dengan izin folder bawaan `0750`. Percobaan pada folder yang sudah ada dengan izin `0755`:

| | Izin folder |
| --- | --- |
| sebelum `SaveUploadedFile` | `0755` |
| sesudah | `0750` |

Jadi jangan arahkan `dst` ke folder yang izinnya sudah diatur untuk keperluan lain (misalnya folder yang dibaca web server lain). Pakai folder khusus upload, atau berikan izin sendiri di argumen ketiga: `c.SaveUploadedFile(file, dst, 0o755)`.

## Upload banyak file

**Kegunaan:** galeri produk, lampiran email, impor beberapa dokumen sekaligus.

Beberapa file dengan nama field yang sama (`files`) dibaca lewat `c.MultipartForm()`:

```go
router.POST("/many", func(c *gin.Context) {
	form, err := c.MultipartForm()
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	files := form.File["files"] // []*multipart.FileHeader
	names := make([]string, 0, len(files))
	for _, f := range files {
		names = append(names, fmt.Sprintf("%s:%d", f.Filename, f.Size))
	}
	c.JSON(http.StatusOK, gin.H{"count": len(files), "files": names, "title": form.Value["title"]})
})
```

`form.File` berisi file, `form.Value` berisi field teks biasa dari form yang sama.

| Body | Status | Hasil |
| --- | --- | --- |
| `title=liburan`, `files=a.txt` (3 byte), `files=b.txt` (2 byte) | 200 | `{"count":2,"files":["a.txt:3","b.txt:2"],"title":["liburan"]}` |
| hanya `title=kosong` | 200 | `{"count":0,"files":[],"title":["kosong"]}` |

Tanpa file, `form.File["files"]` kosong (bukan error), jadi cek `len(files) == 0` sendiri kalau minimal satu file wajib. Batasi juga **jumlah** file (misalnya `len(files) > 10` ditolak) di samping batas total ukuran body. Versi lengkap dengan semua pemeriksaan ada di bagian "Handler upload banyak file lengkap" di bawah.

## Handler upload lengkap

Gabungan semua pemeriksaan di atas:

```go
package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"net/http"
	"path/filepath"

	"github.com/gin-gonic/gin"
)

const maxUpload = 2 << 20

var allowed = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}

func uploadAvatar(dir string) gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, maxUpload+1<<10)
		file, err := c.FormFile("avatar")
		if err != nil {
			var tooBig *http.MaxBytesError
			switch {
			case errors.As(err, &tooBig):
				c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file terlalu besar"})
			case errors.Is(err, http.ErrMissingFile):
				c.JSON(http.StatusBadRequest, gin.H{"error": "field avatar wajib diisi"})
			default:
				c.JSON(http.StatusBadRequest, gin.H{"error": "bukan multipart/form-data"})
			}
			return
		}
		if file.Size > maxUpload {
			c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file terlalu besar"})
			return
		}
		f, err := file.Open()
		if err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
			return
		}
		defer f.Close()

		head := make([]byte, 512)
		n, _ := f.Read(head)
		ext, ok := allowed[http.DetectContentType(head[:n])]
		if !ok {
			c.JSON(http.StatusUnsupportedMediaType, gin.H{"error": "tipe tidak didukung"})
			return
		}
		name := randomName(ext)
		if err := c.SaveUploadedFile(file, filepath.Join(dir, name)); err != nil {
			c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
			return
		}
		c.JSON(http.StatusCreated, gin.H{"file": name, "size": file.Size})
	}
}

func main() {
	router := gin.Default()
	router.POST("/avatar", uploadAvatar("./uploads"))
	router.Run(":8080")
}
```

Ringkasan hasil request ke handler ini:

| Request | Status | Body |
| --- | --- | --- |
| PNG asli, 108 byte | 201 | `{"file":"<16 hex>.png","size":108}` |
| teks bernama `virus.png` | 415 | `{"error":"tipe tidak didukung"}` |
| file 3 MiB | 413 | `{"error":"file terlalu besar"}` |
| form tanpa field `avatar` | 400 | `{"error":"field avatar wajib diisi"}` |
| body JSON | 400 | `{"error":"bukan multipart/form-data"}` |

## Handler upload banyak file lengkap

**Kegunaan:** galeri foto produk atau lampiran beberapa dokumen, dengan semua pemeriksaan dari bagian-bagian di atas diterapkan ke **setiap** file.

Upload banyak file punya tiga hal tambahan dibanding upload satu file:

| Hal tambahan | Kenapa perlu |
| --- | --- |
| batas **jumlah** file | tanpa batas, client bisa mengirim ratusan file kecil sekaligus |
| batas **total** body | batas per file saja tidak cukup: 5 file × 2 MiB tetap 10 MiB |
| periksa **semua** file sebelum menyimpan **satu pun** | kalau file ke-3 ditolak, file ke-1 dan ke-2 tidak boleh terlanjur tersimpan |

Urutan pemeriksaannya:

1. batas total body dengan `http.MaxBytesReader` (413);
2. jumlah file: minimal 1, maksimal 5 (400);
3. untuk setiap file: ukuran (413), lalu tipe asli dari 512 byte pertama (415). Nama acak disiapkan, tapi **belum ada yang disimpan**;
4. kalau semua lolos, baru simpan. Kalau penyimpanan gagal di tengah, file yang sudah tersimpan dihapus lagi.

```anim
{
  "title": "Urutan pemeriksaan upload banyak file: semua dicek dulu, baru disimpan",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request", "sub": "multipart"},
    {"id": "body", "label": "1. body lewat batas total?", "sub": "`MaxBytesReader`", "kind": "decision"},
    {"id": "r413a", "label": "413", "sub": "total upload terlalu besar", "kind": "end"},
    {"id": "count", "label": "2. jumlah file di luar 1 sampai 5?", "kind": "decision"},
    {"id": "r400", "label": "400", "sub": "minimal 1, maksimal 5", "kind": "end"},
    {"id": "size", "label": "3. ada file yang terlalu besar?", "kind": "decision"},
    {"id": "r413b", "label": "413", "sub": "file terlalu besar", "kind": "end"},
    {"id": "type", "label": "ada tipe asli yang tidak didukung?", "sub": "512 byte pertama", "kind": "decision"},
    {"id": "r415", "label": "415", "sub": "tipe tidak didukung", "kind": "end"},
    {"id": "save", "label": "4. simpan: ada yang gagal?", "kind": "decision"},
    {"id": "r500", "label": "500", "sub": "yang sudah tersimpan dihapus", "kind": "end"},
    {"id": "r201", "label": "201", "sub": "`count` + `files`", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "body"},
    {"from": "body", "to": "r413a", "label": "ya", "beside": true},
    {"from": "body", "to": "count", "label": "tidak"},
    {"from": "count", "to": "r400", "label": "ya", "beside": true},
    {"from": "count", "to": "size", "label": "tidak"},
    {"from": "size", "to": "r413b", "label": "ya", "beside": true},
    {"from": "size", "to": "type", "label": "tidak"},
    {"from": "type", "to": "r415", "label": "ya", "beside": true},
    {"from": "type", "to": "save", "label": "tidak"},
    {"from": "save", "to": "r500", "label": "ya", "beside": true},
    {"from": "save", "to": "r201", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["body", "r413a"], "edges": ["req>body", "body>r413a"], "token": {"edge": "req>body", "label": "request"}, "text": "Pertama, batas total body dicek dengan `http.MaxBytesReader`; body yang terlalu besar dijawab 413."},
    {"nodes": ["count", "r400"], "edges": ["body>count", "count>r400"], "token": {"edge": "body>count", "label": "request"}, "text": "Lalu jumlah file: minimal 1, maksimal 5; di luar itu dijawab 400."},
    {"nodes": ["size", "r413b"], "edges": ["count>size", "size>r413b"], "token": {"edge": "count>size", "label": "files"}, "text": "Untuk setiap file, ukuran dicek dulu; file yang terlalu besar dijawab 413."},
    {"nodes": ["type", "r415"], "edges": ["size>type", "type>r415"], "token": {"edge": "size>type", "label": "files"}, "text": "Lalu tipe asli dari 512 byte pertama; tipe yang tidak didukung dijawab 415."},
    {"nodes": ["size", "type"], "text": "Nama acak disiapkan, tapi belum ada file yang disimpan; jadi kalau file ke-3 ditolak, file ke-1 dan ke-2 tidak terlanjur tersimpan."},
    {"nodes": ["save"], "edges": ["type>save"], "token": {"edge": "type>save", "label": "simpan"}, "text": "Kalau semua lolos, baru simpan."},
    {"nodes": ["r500"], "edges": ["save>r500"], "token": {"edge": "save>r500", "label": "500"}, "text": "Kalau penyimpanan gagal di tengah, file yang sudah tersimpan dihapus lagi, lalu dijawab 500."},
    {"nodes": ["r201"], "edges": ["save>r201"], "token": {"edge": "save>r201", "label": "201"}, "text": "Semua tersimpan: 201 dengan jumlah dan nama file barunya."}
  ]
}
```

```go
package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"mime/multipart"
	"net/http"
	"os"
	"path/filepath"

	"github.com/gin-gonic/gin"
)

const (
	maxFiles    = 5
	maxFileSize = 2 << 20                       // 2 MiB per file
	maxBody     = maxFiles*maxFileSize + 64<<10 // total body: semua file + ruang untuk field teks
)

var allowed = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}

// sniff membaca 512 byte pertama dan mengembalikan ekstensi untuk tipe aslinya
func sniff(fh *multipart.FileHeader) (string, error) {
	f, err := fh.Open()
	if err != nil {
		return "", err
	}
	defer f.Close()
	head := make([]byte, 512)
	n, _ := f.Read(head)
	ext, ok := allowed[http.DetectContentType(head[:n])]
	if !ok {
		return "", errors.New("unsupported")
	}
	return ext, nil
}

func uploadImages(dir string) gin.HandlerFunc {
	return func(c *gin.Context) {
		// 1. batas total body
		c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, maxBody)
		form, err := c.MultipartForm()
		if err != nil {
			var tooBig *http.MaxBytesError
			if errors.As(err, &tooBig) {
				c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "total upload terlalu besar"})
				return
			}
			c.JSON(http.StatusBadRequest, gin.H{"error": "bukan multipart/form-data"})
			return
		}
		files := form.File["images"]

		// 2. jumlah file
		if len(files) == 0 {
			c.JSON(http.StatusBadRequest, gin.H{"error": "minimal satu file di field images"})
			return
		}
		if len(files) > maxFiles {
			c.JSON(http.StatusBadRequest, gin.H{"error": "maksimal 5 file"})
			return
		}

		// 3. periksa SEMUA file dulu, belum ada yang disimpan
		names := make([]string, len(files))
		for i, fh := range files {
			if fh.Size > maxFileSize {
				c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file terlalu besar", "file": fh.Filename})
				return
			}
			ext, err := sniff(fh)
			if err != nil {
				c.JSON(http.StatusUnsupportedMediaType, gin.H{"error": "tipe tidak didukung", "file": fh.Filename})
				return
			}
			names[i] = randomName(ext)
		}

		// 4. semua lolos: baru simpan. Kalau satu gagal, hapus yang sudah tersimpan.
		saved := make([]string, 0, len(files))
		for i, fh := range files {
			path := filepath.Join(dir, names[i])
			if err := c.SaveUploadedFile(fh, path); err != nil {
				for _, p := range saved {
					os.Remove(p)
				}
				c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
				return
			}
			saved = append(saved, path)
		}
		c.JSON(http.StatusCreated, gin.H{"count": len(names), "files": names})
	}
}

func main() {
	os.MkdirAll("./uploads", 0o755)
	router := gin.Default()
	router.POST("/images", uploadImages("./uploads"))
	router.Run(":8080")
}
```

Hasil percobaan dengan server sungguhan dan `curl`. Folder `uploads` berisi 3 file setelah request pertama:

| Request | Status | Body | Isi `uploads` |
| --- | --- | --- | --- |
| `-F images=@a.png -F images=@b.png -F images=@c.jpg` | 201 | `{"count":3,"files":["92871e59a2982b8b.png","804f387397c8af8f.png","1050010ffaceb534.jpg"]}` | 3 file |
| PNG asli + teks bernama `virus.png` | 415 | `{"error":"tipe tidak didukung","file":"virus.png"}` | tetap 3 |
| PNG asli + file 3 MiB | 413 | `{"error":"file terlalu besar","file":"big.png"}` | tetap 3 |
| 6 file | 400 | `{"error":"maksimal 5 file"}` | tetap 3 |
| form tanpa file (`-F title=x`) | 400 | `{"error":"minimal satu file di field images"}` | tetap 3 |
| body JSON | 400 | `{"error":"bukan multipart/form-data"}` | tetap 3 |
| satu file 12 MiB (lebih dari batas body) | 413 | `{"error":"total upload terlalu besar"}` | tetap 3 |

Perhatikan baris kedua dan ketiga. Request itu juga membawa satu PNG yang valid, tapi PNG itu **tidak ikut tersimpan**, karena pemeriksaan semua file selesai dulu sebelum ada yang disimpan. Body error juga menyebut nama file yang bermasalah, supaya user tahu file mana yang harus diganti.

## Menyajikan file statis

**Kegunaan:** CSS, JS, gambar, dan halaman HTML dari satu server, tanpa web server tambahan.

```go
router.Static("/assets", "./static")                 // folder ./static di URL /assets/...
router.StaticFile("/favicon.ico", "./static/favicon.ico") // satu file
router.StaticFS("/files", gin.Dir("./static", true))      // pilih sendiri, dengan listing
```

| Fungsi | Untuk |
| --- | --- |
| `Static(url, folder)` | satu folder, **tanpa** daftar isi folder |
| `StaticFile(url, path)` | satu file di satu URL |
| `StaticFS(url, fs)` | `http.FileSystem` apa saja: `gin.Dir`, `http.FS(embed)`, dan lain-lain |

Hasil percobaan dengan `router.Static("/assets", "./static")` (isi: `css/app.css`, `index.html`, folder `empty/`):

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `Content-Type: text/css; charset=utf-8` |
| `GET /assets/` | 200 | isi `index.html` |
| `GET /assets/index.html` | 301 | `Location: ./` |
| `GET /assets/css` | 301 | `Location: css/` |
| `GET /assets/css/` (folder tanpa index) | 404 | tanpa daftar isi |
| `GET /assets/nope.txt` | 404 | body kosong |
| `GET /assets/../secret/key.txt` | 404 | folder di luar `./static` tidak terbaca |
| `GET /assets/%2e%2e/secret/key.txt` | 404 | sama |
| `HEAD /assets/css/app.css` | 200 | `Content-Length: 7`, tanpa body |

Dengan `gin.Dir("./static", true)`, `GET /files/css/` menampilkan daftar isi folder berupa HTML. Jangan nyalakan listing untuk folder yang tidak murni publik.

Header yang diberikan otomatis: `Content-Type` (dari ekstensi), `Last-Modified`, dan `Accept-Ranges: bytes`. Request dengan `Range: bytes=0-3` dijawab `206` dengan `Content-Range: bytes 0-3/7`, dan `If-Modified-Since` yang cocok dijawab `304`. Jadi cache browser dan unduhan yang bisa dilanjutkan sudah bekerja tanpa kode tambahan.

**Konflik route.** `Static("/assets", ...)` mendaftarkan `/assets/*filepath`, sehingga route lain di bawahnya tidak bisa didaftarkan. Percobaan:

| Kode | Hasil |
| --- | --- |
| `Static("/assets", ...)` lalu `GET("/assets/ping", ...)` | panic: `'/ping' in new path '/assets/ping' conflicts with existing wildcard '/*filepath' in existing prefix '/assets/*filepath'` |
| `Static("/", ...)` lalu `GET("/api/ping", ...)` | panic serupa |

Pakai prefix khusus (`/assets`, `/static`) untuk file statis, jangan `/`. Satu halaman di `/` cukup dengan `StaticFile("/", "./static/index.html")`.

## Unduhan file

**Kegunaan:** laporan PDF, ekspor CSV, lampiran yang harus tersimpan di komputer user dengan nama yang bagus.

`c.File(path)` menyajikan file di browser. `c.FileAttachment(path, namaUnduhan)` memaksa unduh dengan nama yang kita tentukan:

```go
router.GET("/report", func(c *gin.Context) {
	c.FileAttachment("./static/report.pdf", "laporan 2026.pdf")
})
```

| Nama unduhan | Header `Content-Disposition` |
| --- | --- |
| `laporan 2026.pdf` | `attachment; filename="laporan 2026.pdf"` |
| `lapóran.pdf` (non-ASCII) | `attachment; filename*=UTF-8''lap%C3%B3ran.pdf` |

`Content-Type` (`application/pdf`) ditentukan dari ekstensi file di disk.

**Jangan memasukkan input user langsung ke path.** Kalau nama file datang dari URL, bersihkan dengan `filepath.Base` dan gabungkan dengan folder tetap:

```go
router.GET("/downloads/:name", func(c *gin.Context) {
	name := filepath.Base(c.Param("name")) // buang bagian folder
	c.FileAttachment(filepath.Join("./static", name), name)
})
```

| Request | Status |
| --- | --- |
| `GET /downloads/report.pdf` | 200, isi file |
| `GET /downloads/..%2Fsecret%2Fkey.txt` | 404 (setelah `Base` jadi `key.txt`, tidak ada di `./static`) |

Perhatikan satu hal: untuk file yang tidak ada, `FileAttachment` sudah menulis header `Content-Disposition` sebelum Go membalas `404`. Cek dulu dengan `os.Stat` kalau response error-nya harus bersih.

## Static dari `embed.FS`

**Kegunaan:** satu binary tanpa folder pendamping. Frontend hasil build (HTML, CSS, JS) ikut tertanam di program, jadi deploy cukup menyalin satu file.

```go
package main

import (
	"embed"
	"io/fs"
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"
)

//go:embed static
var staticFS embed.FS

func main() {
	sub, err := fs.Sub(staticFS, "static") // buang awalan "static/"
	if err != nil {
		panic(err)
	}
	index, err := fs.ReadFile(sub, "index.html")
	if err != nil {
		panic(err)
	}

	router := gin.Default()
	router.StaticFS("/assets", http.FS(sub))
	router.GET("/", func(c *gin.Context) {
		c.Data(http.StatusOK, "text/html; charset=utf-8", index)
	})
	router.NoRoute(func(c *gin.Context) {
		if strings.HasPrefix(c.Request.URL.Path, "/api/") {
			c.JSON(http.StatusNotFound, gin.H{"error": "not found"})
			return
		}
		c.Data(http.StatusOK, "text/html; charset=utf-8", index) // fallback untuk SPA
	})
	router.Run(":8080")
}
```

Folder `static` harus berada di sebelah file Go dan dibaca saat **compile**. `fs.Sub` membuat URL `/assets/css/app.css` cocok dengan `static/css/app.css`.

| Request | Status | Hasil |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `text/css; charset=utf-8` |
| `GET /` | 200 | `index.html` |
| `GET /dashboard/settings` | 200 | `index.html` (SPA yang mengatur rutenya sendiri) |
| `GET /api/x` | 404 | `{"error":"not found"}` |
| `GET /assets/nope.css` | 200 | `index.html` |

Dua catatan dari percobaan:

- **Jangan memakai `c.FileFromFS("index.html", ...)` untuk `index.html`.** Hasilnya `301` (redirect ke `./`), karena `http.FileServer` sengaja mengalihkan `/index.html`. Baca file sekali dengan `fs.ReadFile` lalu kirim dengan `c.Data`, seperti di atas. (`c.FileFromFS("/", ...)` juga bekerja, memberi `200`.)
- **File statis yang tidak ada ikut jatuh ke `NoRoute`**, jadi `/assets/nope.css` dijawab `index.html` dengan status 200. Kalau tidak diinginkan, di `NoRoute` kembalikan `404` untuk path berawalan `/assets/`.

Sebuah catatan umum: `embed` menyalin file ke binary, jadi mengubah file statis berarti build ulang. Untuk pengembangan frontend, sajikan dari folder biasa (`router.Static`) dan pakai `embed` hanya untuk rilis.

Selanjutnya: [Server, Graceful Shutdown & Konfigurasi](#gin--server).
