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
