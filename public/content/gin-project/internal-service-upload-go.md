**Kegunaan:** aturan upload gambar dan cara menyimpannya. Handler hanya membaca form, lalu menyerahkan file-filenya ke `Save`. `ProductService.SetImage` memakai `Save` dan `Remove` yang sama untuk gambar produk.

`Save` memeriksa **semua** file dulu, baru menyimpan:

```anim
{
  "title": "Save: semua file diperiksa dulu, baru disimpan",
  "layout": "graph",
  "nodes": [
    {"id": "in", "label": "file dari handler", "sub": "`Save(files)`"},
    {"id": "none", "label": "tidak ada file?", "kind": "decision"},
    {"id": "s400n", "label": "400", "sub": "`no_file`", "kind": "end"},
    {"id": "many", "label": "lebih dari 5 file?", "sub": "`max_files`", "kind": "decision"},
    {"id": "s400m", "label": "400", "sub": "`too_many_files`", "kind": "end"},
    {"id": "size", "label": "file lebih dari 2 MiB?", "sub": "`max_file_size`", "kind": "decision"},
    {"id": "s413", "label": "413", "sub": "`file_too_large`", "kind": "end"},
    {"id": "type", "label": "isinya bukan PNG/JPEG?", "sub": "512 byte pertama", "kind": "decision"},
    {"id": "s415", "label": "415", "sub": "`unsupported_type`", "kind": "end"},
    {"id": "save", "label": "gagal menyimpan?", "sub": "nama acak, satu per satu", "kind": "decision"},
    {"id": "s500", "label": "500", "sub": "yang tersimpan dihapus", "kind": "end"},
    {"id": "ok", "label": "201", "sub": "URL file baru", "kind": "end"}
  ],
  "edges": [
    {"from": "in", "to": "none"},
    {"from": "none", "to": "s400n", "label": "ya", "beside": true},
    {"from": "none", "to": "many", "label": "tidak"},
    {"from": "many", "to": "s400m", "label": "ya", "beside": true},
    {"from": "many", "to": "size", "label": "tidak"},
    {"from": "size", "to": "s413", "label": "ya", "beside": true},
    {"from": "size", "to": "type", "label": "tidak"},
    {"from": "type", "to": "s415", "label": "ya", "beside": true},
    {"from": "type", "to": "save", "label": "tidak"},
    {"from": "save", "to": "s500", "label": "ya", "beside": true},
    {"from": "save", "to": "ok", "label": "tidak"}
  ],
  "steps": [
    {"nodes": ["in", "none"], "edges": ["in>none"], "token": {"edge": "in>none", "label": "files"}, "text": "Handler menyerahkan semua file dari form ke `Save`; pertanyaannya dibaca dari atas."},
    {"nodes": ["s400n"], "edges": ["none>s400n"], "token": {"edge": "none>s400n", "label": "400"}, "text": "Tidak ada file sama sekali → 400 `no_file`."},
    {"nodes": ["many", "s400m"], "edges": ["none>many", "many>s400m"], "token": {"edge": "none>many", "label": "files"}, "text": "Lebih dari `max_files` (5) → 400 `too_many_files`. Pesannya memakai isian `{0}` untuk angka 5."},
    {"nodes": ["size", "s413"], "edges": ["many>size", "size>s413"], "token": {"edge": "many>size", "label": "file"}, "text": "`check` berjalan untuk setiap file, berurutan. Pertama ukurannya: lebih dari 2 MiB → 413 `file_too_large`, dengan nama file di pesannya."},
    {"nodes": ["type", "s415"], "edges": ["size>type", "type>s415"], "token": {"edge": "size>type", "label": "file"}, "text": "Lalu isinya: 512 byte pertama dibaca `http.DetectContentType`. Bukan PNG atau JPEG → 415 `unsupported_type`, walaupun namanya `.png`."},
    {"nodes": ["save"], "edges": ["type>save"], "token": {"edge": "type>save", "label": "files"}, "text": "Semua file lolos, dan sampai di sini belum ada satu pun yang ditulis ke disk. Baru sekarang file disimpan satu per satu dengan nama acak."},
    {"nodes": ["s500"], "edges": ["save>s500"], "token": {"edge": "save>s500", "label": "err"}, "text": "Kalau satu file gagal disimpan, file yang sudah tersimpan dihapus lagi (`Remove`), lalu error menjadi 500 lewat `ErrorHandler`."},
    {"nodes": ["ok"], "edges": ["save>ok"], "token": {"edge": "save>ok", "label": "names"}, "text": "Semua tersimpan: `Save` mengembalikan nama-nama baru, dan handler menjawab 201 dengan URL-nya."}
  ]
}
```

- Tipe dilihat dari **isi** file, bukan dari namanya. Saat dicoba, `virus.png` yang berisi teks ditolak 415.
- Pesan error ditulis dalam bahasa Inggris dengan isian `{0}`, `{1}`, misalnya `"{0}: each file must be at most {1} bytes"`, dan nilainya di `err.Params`. `ErrorHandler` mengisi dan menerjemahkannya. Dengan `Accept-Language: id` hasilnya `besar.jpg: ukuran setiap file maksimal 2097152 byte`.
- Nama file baru selalu acak (`randomName`: 16 karakter hex dari `crypto/rand`) ditambah `.png` atau `.jpg`. Nama dari client tidak pernah dipakai, jadi tidak bisa menimpa file lain atau keluar dari folder.
- `os.O_EXCL`: membuat file gagal kalau namanya sudah ada, jadi file lama tidak pernah tertimpa.
- `Remove` juga dipakai untuk membuang gambar produk yang lama saat diganti.
- `MaxBody` = jumlah file × ukuran maksimal + 1 MiB. Handler memakainya untuk `http.MaxBytesReader`.

Lihat [Upload, File & Static](#gin--file-static).

**Di slide:** dibuat di langkah 40 (upload yang lengkap), `Remove` dipakai untuk gambar produk di langkah 42, pesan dengan isian `{0}` di langkah 53 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package service

import (
	"crypto/rand"
	"encoding/hex"
	"io"
	"mime/multipart"
	"net/http"
	"os"
	"path/filepath"
	"strconv"

	"toko/internal/apperror"
	"toko/internal/config"
)

// tipe yang boleh, dilihat dari ISI file, beserta ekstensi untuk nama barunya
var allowedTypes = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

// UploadService: aturan upload gambar (jumlah, ukuran, tipe) dan cara menyimpannya.
type UploadService struct {
	cfg config.UploadConfig
}

func NewUploadService(cfg config.UploadConfig) *UploadService {
	return &UploadService{cfg: cfg}
}

// MaxBody: batas seluruh body request untuk http.MaxBytesReader di handler.
// Semua file boleh berukuran penuh, ditambah 1 MiB untuk pembatas multipart.
func (s *UploadService) MaxBody() int64 {
	return int64(s.cfg.MaxFiles)*s.cfg.MaxFileSize + 1<<20
}

// Save memeriksa SEMUA file dulu, baru menyimpan. Hasilnya nama-nama file baru.
// Kalau satu file gagal disimpan, file yang sudah tersimpan dihapus lagi.
func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error) {
	if len(files) == 0 {
		return nil, apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", nil)
	}
	if len(files) > s.cfg.MaxFiles {
		err := apperror.New(http.StatusBadRequest, "too_many_files", "at most {0} files per request", nil)
		err.Params = []string{strconv.Itoa(s.cfg.MaxFiles)}
		return nil, err
	}

	// 1. periksa semuanya; belum ada satu pun yang ditulis ke disk
	exts := make([]string, len(files))
	for i, f := range files {
		ext, err := s.check(f)
		if err != nil {
			return nil, err
		}
		exts[i] = ext
	}

	// 2. baru simpan, satu per satu
	if err := os.MkdirAll(s.cfg.Dir, 0o755); err != nil {
		return nil, err
	}
	names := make([]string, 0, len(files))
	for i, f := range files {
		name, err := s.save(f, exts[i])
		if err != nil {
			s.Remove(names) // jangan tinggalkan batch yang tersimpan setengah
			return nil, err
		}
		names = append(names, name)
	}
	return names, nil
}

// check: ukuran file, lalu tipe aslinya dari 512 byte pertama
func (s *UploadService) check(f *multipart.FileHeader) (string, error) {
	if f.Size > s.cfg.MaxFileSize {
		err := apperror.New(http.StatusRequestEntityTooLarge, "file_too_large", "{0}: each file must be at most {1} bytes", nil)
		err.Params = []string{f.Filename, strconv.FormatInt(s.cfg.MaxFileSize, 10)}
		return "", err
	}
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	head := make([]byte, 512)
	n, _ := io.ReadFull(src, head) // file kecil: n < 512, tidak apa-apa
	ext, ok := allowedTypes[http.DetectContentType(head[:n])]
	if !ok {
		err := apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "{0}: only PNG and JPEG images are allowed", nil)
		err.Params = []string{f.Filename}
		return "", err
	}
	return ext, nil
}

// save menulis satu file dengan nama acak. O_EXCL: gagal kalau nama sudah ada,
// jadi file lama tidak pernah tertimpa.
func (s *UploadService) save(f *multipart.FileHeader, ext string) (string, error) {
	src, err := f.Open()
	if err != nil {
		return "", err
	}
	defer src.Close()

	name := randomName(ext)
	path := filepath.Join(s.cfg.Dir, name)
	dst, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if err != nil {
		return "", err
	}
	_, err = io.Copy(dst, src)
	if cerr := dst.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		os.Remove(path) // file yang tertulis sebagian dibuang
		return "", err
	}
	return name, nil
}

// Remove menghapus file yang sudah tersimpan (batch gagal, atau gambar lama diganti)
func (s *UploadService) Remove(names []string) {
	for _, name := range names {
		os.Remove(filepath.Join(s.cfg.Dir, name))
	}
}

// randomName: 16 karakter hex acak dari crypto/rand, contoh 3f9a1c0be2d47a65.png
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}
```
