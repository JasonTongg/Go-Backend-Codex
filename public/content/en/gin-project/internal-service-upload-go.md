**What it is for:** the rules for image uploads and how they are stored. The handler only reads the form, then hands the files to `Save`. `ProductService.SetImage` uses the same `Save` and `Remove` for product images.

`Save` checks **every** file first, and only then saves:

```anim
{
  "title": "Save: every file is checked first, then saved",
  "layout": "graph",
  "nodes": [
    {"id": "in", "label": "files from the handler", "sub": "`Save(files)`"},
    {"id": "none", "label": "no file?", "kind": "decision"},
    {"id": "s400n", "label": "400", "sub": "`no_file`", "kind": "end"},
    {"id": "many", "label": "more than 5 files?", "sub": "`max_files`", "kind": "decision"},
    {"id": "s400m", "label": "400", "sub": "`too_many_files`", "kind": "end"},
    {"id": "size", "label": "a file over 2 MiB?", "sub": "`max_file_size`", "kind": "decision"},
    {"id": "s413", "label": "413", "sub": "`file_too_large`", "kind": "end"},
    {"id": "type", "label": "not PNG/JPEG inside?", "sub": "first 512 bytes", "kind": "decision"},
    {"id": "s415", "label": "415", "sub": "`unsupported_type`", "kind": "end"},
    {"id": "save", "label": "saving failed?", "sub": "random names, one by one", "kind": "decision"},
    {"id": "s500", "label": "500", "sub": "saved files removed", "kind": "end"},
    {"id": "ok", "label": "201", "sub": "URLs of the new files", "kind": "end"}
  ],
  "edges": [
    {"from": "in", "to": "none"},
    {"from": "none", "to": "s400n", "label": "yes", "beside": true},
    {"from": "none", "to": "many", "label": "no"},
    {"from": "many", "to": "s400m", "label": "yes", "beside": true},
    {"from": "many", "to": "size", "label": "no"},
    {"from": "size", "to": "s413", "label": "yes", "beside": true},
    {"from": "size", "to": "type", "label": "no"},
    {"from": "type", "to": "s415", "label": "yes", "beside": true},
    {"from": "type", "to": "save", "label": "no"},
    {"from": "save", "to": "s500", "label": "yes", "beside": true},
    {"from": "save", "to": "ok", "label": "no"}
  ],
  "steps": [
    {"nodes": ["in", "none"], "edges": ["in>none"], "token": {"edge": "in>none", "label": "files"}, "text": "The handler hands every file from the form to `Save`; the questions are read from the top."},
    {"nodes": ["s400n"], "edges": ["none>s400n"], "token": {"edge": "none>s400n", "label": "400"}, "text": "No file at all → 400 `no_file`."},
    {"nodes": ["many", "s400m"], "edges": ["none>many", "many>s400m"], "token": {"edge": "none>many", "label": "files"}, "text": "More than `max_files` (5) → 400 `too_many_files`. Its message uses the `{0}` placeholder for the number 5."},
    {"nodes": ["size", "s413"], "edges": ["many>size", "size>s413"], "token": {"edge": "many>size", "label": "file"}, "text": "`check` runs for each file, in order. First the size: over 2 MiB → 413 `file_too_large`, with the file name in the message."},
    {"nodes": ["type", "s415"], "edges": ["size>type", "type>s415"], "token": {"edge": "size>type", "label": "file"}, "text": "Then the content: the first 512 bytes are read by `http.DetectContentType`. Not PNG or JPEG → 415 `unsupported_type`, even if the name ends in `.png`."},
    {"nodes": ["save"], "edges": ["type>save"], "token": {"edge": "type>save", "label": "files"}, "text": "Every file passed, and so far nothing has been written to disk. Only now are the files saved one by one with random names."},
    {"nodes": ["s500"], "edges": ["save>s500"], "token": {"edge": "save>s500", "label": "err"}, "text": "If one file fails to save, the files already saved are deleted again (`Remove`), and the error becomes a 500 through `ErrorHandler`."},
    {"nodes": ["ok"], "edges": ["save>ok"], "token": {"edge": "save>ok", "label": "names"}, "text": "All saved: `Save` returns the new names, and the handler answers 201 with their URLs."}
  ]
}
```

- The type is judged by the file's **content**, not its name. When tried, a `virus.png` holding text was refused with 415.
- Error messages are written in English with `{0}`, `{1}` placeholders, for example `"{0}: each file must be at most {1} bytes"`, and their values go in `err.Params`. `ErrorHandler` fills and translates them. With `Accept-Language: id` the result is `besar.jpg: ukuran setiap file maksimal 2097152 byte`.
- New file names are always random (`randomName`: 16 hex characters from `crypto/rand`) plus `.png` or `.jpg`. The client's name is never used, so it can't overwrite another file or escape the folder.
- `os.O_EXCL`: creating the file fails if the name already exists, so an old file is never overwritten.
- `Remove` is also used to throw away a product's old image when it is replaced.
- `MaxBody` = number of files × maximum size + 1 MiB. The handler uses it for `http.MaxBytesReader`.

See [Uploads, Files & Static](#gin--file-static).

**In the slides:** created in step 40 (the complete upload), `Remove` used for product images in step 42, messages with `{0}` placeholders in step 53 ([Online Shop API: From Zero](#dari-nol--slides)).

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

// allowed types, taken from the file CONTENT, with the extension for the new name
var allowedTypes = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

// UploadService: the image upload rules (count, size, type) and how files are saved.
type UploadService struct {
	cfg config.UploadConfig
}

func NewUploadService(cfg config.UploadConfig) *UploadService {
	return &UploadService{cfg: cfg}
}

// MaxBody: the limit for the whole request body, for http.MaxBytesReader in the handler.
// Every file may be full size, plus 1 MiB for the multipart boundaries.
func (s *UploadService) MaxBody() int64 {
	return int64(s.cfg.MaxFiles)*s.cfg.MaxFileSize + 1<<20
}

// Save checks ALL files first, then saves. It returns the new file names.
// If one file fails to save, the files already saved are deleted again.
func (s *UploadService) Save(files []*multipart.FileHeader) ([]string, error) {
	if len(files) == 0 {
		return nil, apperror.New(http.StatusBadRequest, "no_file", "send at least one image file", nil)
	}
	if len(files) > s.cfg.MaxFiles {
		err := apperror.New(http.StatusBadRequest, "too_many_files", "at most {0} files per request", nil)
		err.Params = []string{strconv.Itoa(s.cfg.MaxFiles)}
		return nil, err
	}

	// 1. check everything; nothing has been written to disk yet
	exts := make([]string, len(files))
	for i, f := range files {
		ext, err := s.check(f)
		if err != nil {
			return nil, err
		}
		exts[i] = ext
	}

	// 2. only then save, one by one
	if err := os.MkdirAll(s.cfg.Dir, 0o755); err != nil {
		return nil, err
	}
	names := make([]string, 0, len(files))
	for i, f := range files {
		name, err := s.save(f, exts[i])
		if err != nil {
			s.Remove(names) // don't leave a half-saved batch behind
			return nil, err
		}
		names = append(names, name)
	}
	return names, nil
}

// check: the file size, then its real type from the first 512 bytes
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
	n, _ := io.ReadFull(src, head) // small file: n < 512, that's fine
	ext, ok := allowedTypes[http.DetectContentType(head[:n])]
	if !ok {
		err := apperror.New(http.StatusUnsupportedMediaType, "unsupported_type", "{0}: only PNG and JPEG images are allowed", nil)
		err.Params = []string{f.Filename}
		return "", err
	}
	return ext, nil
}

// save writes one file with a random name. O_EXCL: fails if the name already exists,
// so an old file is never overwritten.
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
		os.Remove(path) // throw away the partly written file
		return "", err
	}
	return name, nil
}

// Remove deletes files already saved (a failed batch, or an old image that was replaced)
func (s *UploadService) Remove(names []string) {
	for _, name := range names {
		os.Remove(filepath.Join(s.cfg.Dir, name))
	}
}

// randomName: 16 random hex characters from crypto/rand, e.g. 3f9a1c0be2d47a65.png
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}
```
