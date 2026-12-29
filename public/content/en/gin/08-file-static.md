This chapter covers files going in two directions: **in** (a client uploads a file) and **out** (the server serves static files or downloads). Both have security traps that are often missed: files that are too big, fake file types, dangerous file names, and folders that get exposed along the way.

All statuses, headers, and results in this chapter were measured with Gin v1.12.0 through `httptest` and `router.ServeHTTP`, using real multipart requests.

## Uploading one file

**What it is for:** profile photos, ID documents, ticket attachments. The client sends `multipart/form-data`, and the server reads a field of the file type.

```go
router.POST("/avatar", func(c *gin.Context) {
	file, err := c.FormFile("avatar") // field name in the form
	if err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": "field avatar is required"})
		return
	}
	// file.Filename, file.Size, file.Header (headers of the multipart part)
	c.JSON(http.StatusOK, gin.H{"name": file.Filename, "size": file.Size})
})
```

`c.FormFile` returns a `*multipart.FileHeader` (not the content). The content is opened with `file.Open()`, or saved directly with `c.SaveUploadedFile(file, destination)`.

The errors `c.FormFile` can return, from the experiment:

| Condition | Error | Reasonable status |
| --- | --- | --- |
| the `avatar` field is missing, or present with an empty `filename` | `http.ErrMissingFile` (`http: no such file`) | 400 |
| `Content-Type` is not multipart (for example JSON) | `request Content-Type isn't multipart/form-data` | 400 |
| the body exceeds the `MaxBytesReader` limit | `*http.MaxBytesError` | 413 |

Use `errors.Is(err, http.ErrMissingFile)` and `errors.As(err, &maxBytesErr)` to tell them apart, not a comparison of the text.

## Size limit: `MaxMultipartMemory` is not an upload limit

**What it is for:** rejecting huge files before they fill the server's disk or memory.

`router.MaxMultipartMemory` (default **32 MiB**) is often thought to be the upload size limit. It is not. It is only a **memory** limit: the part of a file beyond it is written to a temporary file on disk, not rejected. Experiment with `MaxMultipartMemory = 1 << 10` (1 KiB) and a 2 MiB upload:

| Setting | File uploaded | Result |
| --- | --- | --- |
| `MaxMultipartMemory = 1 KiB` | 2 MiB | 200, `size=2097152` (still accepted) |

The real size limit is set with `http.MaxBytesReader` **before** the body is read. In this chapter `maxUpload` is the constant `2 << 20` (2 MiB):

```go
c.Request.Body = http.MaxBytesReader(c.Writer, c.Request.Body, maxUpload+1<<10)
file, err := c.FormFile("avatar")
if err != nil || file.Size > maxUpload {
	// the full version that tells the error kinds apart is in the complete handler below
	c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file too large"})
	return
}
```

The extra `1<<10` (1 KiB) leaves room for the headers and multipart boundaries. After `FormFile`, the file size is checked again with `file.Size > maxUpload` for an exact limit. The result: a 3 MiB upload is answered with `413 {"error":"file too large"}`.

## Checking the real file type

**What it is for:** rejecting an `.exe` or a script pretending to be an image.

The file name and the `Content-Type` header from the client are **not proof**: the client writes both. What can be trusted is the content. `http.DetectContentType` reads the first 512 bytes and guesses the type from its signature (magic bytes):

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
	c.JSON(http.StatusUnsupportedMediaType, gin.H{"error": "unsupported type", "detected": kind})
	return
}
c.Set("ext", ext) // used for the file name in the next step
```

Results of the experiment:

| File sent | Name and `Content-Type` from the client | Detected type | Status |
| --- | --- | --- | --- |
| a real PNG | `foto.png`, `image/png` | `image/png` | 201 |
| the text `echo hacked` | `virus.png`, `image/png` | `text/plain; charset=utf-8` | 415 |

The fake file was rejected even though its name and type looked "right". The extension of the saved file is **taken from the detection result** (`ext`), not from the name the client sent.

## Safe file names

**What it is for:** stopping a file from overwriting another file or escaping the upload folder (path traversal).

Never use the client's name for a path on disk. Experiment: the file name sent vs what Gin reads in `file.Filename`:

| Name sent | `file.Filename` |
| --- | --- |
| `../../etc/passwd` | `passwd` |
| `a/b/c.txt` | `c.txt` |
| `..\..\evil.exe` | `..\..\evil.exe` (unchanged on Linux) |
| `..` | `..` |
| `résumé baru.pdf` | `résumé baru.pdf` |
| (empty) | not treated as a file (`ErrMissingFile`) |

Go already cuts off `/`-style folder parts (through `filepath.Base` in the `mime/multipart` package), but a backslash is not cut on Linux, and a name like `..` gets through. Two files with the same name also overwrite each other (experiment: `SaveUploadedFile` onto an existing file overwrites it immediately). The solution: **create your own name**, keep the original name only as data (in the database), and take the extension from the detection result:

```go
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext // for example: 3f9a1c0be2d47a65.png
}
```

Then used when saving:

```go
dst := filepath.Join(dir, randomName(ext))
if err := c.SaveUploadedFile(file, dst); err != nil {
	c.JSON(http.StatusInternalServerError, gin.H{"error": "internal server error"})
	return
}
```

(Imports: `crypto/rand`, `encoding/hex`, `path/filepath`.) If the original name has to be shown, store `file.Filename` in the database and show it through the download header (see the downloads section).

### `SaveUploadedFile` changes folder permissions

`c.SaveUploadedFile(file, dst, perm...)` creates the destination folder if it does not exist, copies the content, and writes the file with permission `0644`. One behavior is unexpected: it calls `os.Chmod` on the destination folder with the default folder permission `0750`. Experiment on an existing folder with permission `0755`:

| | Folder permission |
| --- | --- |
| before `SaveUploadedFile` | `0755` |
| after | `0750` |

So do not point `dst` at a folder whose permissions were set for another purpose (for example a folder read by another web server). Use a folder dedicated to uploads, or give your own permission as the third argument: `c.SaveUploadedFile(file, dst, 0o755)`.

## Uploading many files

**What it is for:** product galleries, email attachments, importing several documents at once.

Several files with the same field name (`files`) are read through `c.MultipartForm()`:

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

`form.File` holds the files, `form.Value` holds the plain text fields from the same form.

| Body | Status | Result |
| --- | --- | --- |
| `title=liburan`, `files=a.txt` (3 bytes), `files=b.txt` (2 bytes) | 200 | `{"count":2,"files":["a.txt:3","b.txt:2"],"title":["liburan"]}` |
| only `title=kosong` | 200 | `{"count":0,"files":[],"title":["kosong"]}` |

Without files, `form.File["files"]` is empty (not an error), so check `len(files) == 0` yourself if at least one file is required. Also limit the **number** of files (for example reject `len(files) > 10`) in addition to the total body size limit. The complete version with every check is in "A complete multi-file upload handler" below.

## A complete upload handler

All the checks above combined:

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
				c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file too large"})
			case errors.Is(err, http.ErrMissingFile):
				c.JSON(http.StatusBadRequest, gin.H{"error": "field avatar is required"})
			default:
				c.JSON(http.StatusBadRequest, gin.H{"error": "not multipart/form-data"})
			}
			return
		}
		if file.Size > maxUpload {
			c.JSON(http.StatusRequestEntityTooLarge, gin.H{"error": "file too large"})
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
			c.JSON(http.StatusUnsupportedMediaType, gin.H{"error": "unsupported type"})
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

Summary of the results of requests to this handler:

| Request | Status | Body |
| --- | --- | --- |
| a real PNG, 108 bytes | 201 | `{"file":"<16 hex>.png","size":108}` |
| text named `virus.png` | 415 | `{"error":"unsupported type"}` |
| a 3 MiB file | 413 | `{"error":"file too large"}` |
| form without the `avatar` field | 400 | `{"error":"field avatar is required"}` |
| JSON body | 400 | `{"error":"not multipart/form-data"}` |

## A complete multi-file upload handler

**What it is for:** a product photo gallery or several attached documents, with every check from the sections above applied to **each** file.

Uploading many files adds three things compared with uploading one:

| Extra | Why it is needed |
| --- | --- |
| a limit on the **number** of files | without it, a client can send hundreds of small files at once |
| a limit on the **total** body | a per-file limit is not enough: 5 files × 2 MiB is still 10 MiB |
| check **all** files before saving **any** | if file 3 is rejected, files 1 and 2 must not already be saved |

The order of checks:

1. total body limit with `http.MaxBytesReader` (413);
2. number of files: at least 1, at most 5 (400);
3. for each file: size (413), then the real type from the first 512 bytes (415). Random names are prepared, but **nothing is saved yet**;
4. if everything passed, save. If saving fails halfway, the files already saved are deleted again.

```anim
{
  "title": "The order of checks for a multi-file upload: check everything first, then save",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "request", "sub": "multipart"},
    {"id": "body", "label": "1. body over the total limit?", "sub": "`MaxBytesReader`", "kind": "decision"},
    {"id": "r413a", "label": "413", "sub": "total upload too large", "kind": "end"},
    {"id": "count", "label": "2. file count outside 1 to 5?", "kind": "decision"},
    {"id": "r400", "label": "400", "sub": "at least 1, at most 5", "kind": "end"},
    {"id": "size", "label": "3. is any file too large?", "kind": "decision"},
    {"id": "r413b", "label": "413", "sub": "file too large", "kind": "end"},
    {"id": "type", "label": "is any real type unsupported?", "sub": "first 512 bytes", "kind": "decision"},
    {"id": "r415", "label": "415", "sub": "unsupported type", "kind": "end"},
    {"id": "save", "label": "4. save: does one fail?", "kind": "decision"},
    {"id": "r500", "label": "500", "sub": "the saved files are deleted", "kind": "end"},
    {"id": "r201", "label": "201", "sub": "`count` + `files`", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "body"},
    {"from": "body", "to": "r413a", "label": "yes", "beside": true},
    {"from": "body", "to": "count", "label": "no"},
    {"from": "count", "to": "r400", "label": "yes", "beside": true},
    {"from": "count", "to": "size", "label": "no"},
    {"from": "size", "to": "r413b", "label": "yes", "beside": true},
    {"from": "size", "to": "type", "label": "no"},
    {"from": "type", "to": "r415", "label": "yes", "beside": true},
    {"from": "type", "to": "save", "label": "no"},
    {"from": "save", "to": "r500", "label": "yes", "beside": true},
    {"from": "save", "to": "r201", "label": "no"}
  ],
  "steps": [
    {"nodes": ["body", "r413a"], "edges": ["req>body", "body>r413a"], "token": {"edge": "req>body", "label": "request"}, "text": "First, the total body limit is checked with `http.MaxBytesReader`; a body that is too large gets 413."},
    {"nodes": ["count", "r400"], "edges": ["body>count", "count>r400"], "token": {"edge": "body>count", "label": "request"}, "text": "Then the number of files: at least 1, at most 5; anything else gets 400."},
    {"nodes": ["size", "r413b"], "edges": ["count>size", "size>r413b"], "token": {"edge": "count>size", "label": "files"}, "text": "For each file, the size is checked first; a file that is too large gets 413."},
    {"nodes": ["type", "r415"], "edges": ["size>type", "type>r415"], "token": {"edge": "size>type", "label": "files"}, "text": "Then the real type from the first 512 bytes; an unsupported type gets 415."},
    {"nodes": ["size", "type"], "text": "Random names are prepared, but nothing is saved yet; so if file 3 is rejected, files 1 and 2 have not been saved already."},
    {"nodes": ["save"], "edges": ["type>save"], "token": {"edge": "type>save", "label": "save"}, "text": "If everything passed, save."},
    {"nodes": ["r500"], "edges": ["save>r500"], "token": {"edge": "save>r500", "label": "500"}, "text": "If saving fails halfway, the files already saved are deleted again, and the reply is 500."},
    {"nodes": ["r201"], "edges": ["save>r201"], "token": {"edge": "save>r201", "label": "201"}, "text": "Everything saved: 201 with the count and the new file names."}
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
	maxBody     = maxFiles*maxFileSize + 64<<10 // total body: all files + room for text fields
)

var allowed = map[string]string{"image/png": ".png", "image/jpeg": ".jpg"}

func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext
}

// sniff reads the first 512 bytes and returns the extension for the real type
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
		// 1. limit the total body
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

		// 2. number of files
		if len(files) == 0 {
			c.JSON(http.StatusBadRequest, gin.H{"error": "minimal satu file di field images"})
			return
		}
		if len(files) > maxFiles {
			c.JSON(http.StatusBadRequest, gin.H{"error": "maksimal 5 file"})
			return
		}

		// 3. check ALL files first, nothing is saved yet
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

		// 4. all passed: now save. If one fails, delete the ones already saved.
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

Results with a real server and `curl` (the program's messages are in Indonesian: `tipe tidak didukung` = "type not supported", `file terlalu besar` = "file too large", `maksimal 5 file` = "at most 5 files", `minimal satu file di field images` = "at least one file in the images field", `bukan multipart/form-data` = "not multipart/form-data", `total upload terlalu besar` = "total upload too large"). The `uploads` folder holds 3 files after the first request:

| Request | Status | Body | Contents of `uploads` |
| --- | --- | --- | --- |
| `-F images=@a.png -F images=@b.png -F images=@c.jpg` | 201 | `{"count":3,"files":["92871e59a2982b8b.png","804f387397c8af8f.png","1050010ffaceb534.jpg"]}` | 3 files |
| a real PNG + text named `virus.png` | 415 | `{"error":"tipe tidak didukung","file":"virus.png"}` | still 3 |
| a real PNG + a 3 MiB file | 413 | `{"error":"file terlalu besar","file":"big.png"}` | still 3 |
| 6 files | 400 | `{"error":"maksimal 5 file"}` | still 3 |
| a form without files (`-F title=x`) | 400 | `{"error":"minimal satu file di field images"}` | still 3 |
| a JSON body | 400 | `{"error":"bukan multipart/form-data"}` | still 3 |
| one 12 MiB file (over the body limit) | 413 | `{"error":"total upload terlalu besar"}` | still 3 |

Look at rows two and three. Those requests also carried a valid PNG, but that PNG was **not saved**, because all files are checked before any is saved. The error body also names the problem file, so the user knows which file to replace.

## Serving static files

**What it is for:** CSS, JS, images, and HTML pages from a single server, without an extra web server.

```go
router.Static("/assets", "./static")                 // the ./static folder at URL /assets/...
router.StaticFile("/favicon.ico", "./static/favicon.ico") // one file
router.StaticFS("/files", gin.Dir("./static", true))      // your own choice, with listing
```

| Function | For |
| --- | --- |
| `Static(url, folder)` | one folder, **without** a folder listing |
| `StaticFile(url, path)` | one file at one URL |
| `StaticFS(url, fs)` | any `http.FileSystem`: `gin.Dir`, `http.FS(embed)`, and so on |

Results of the experiment with `router.Static("/assets", "./static")` (contents: `css/app.css`, `index.html`, a folder `empty/`):

| Request | Status | Result |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `Content-Type: text/css; charset=utf-8` |
| `GET /assets/` | 200 | the content of `index.html` |
| `GET /assets/index.html` | 301 | `Location: ./` |
| `GET /assets/css` | 301 | `Location: css/` |
| `GET /assets/css/` (a folder without an index) | 404 | no listing |
| `GET /assets/nope.txt` | 404 | empty body |
| `GET /assets/../secret/key.txt` | 404 | folders outside `./static` cannot be read |
| `GET /assets/%2e%2e/secret/key.txt` | 404 | same |
| `HEAD /assets/css/app.css` | 200 | `Content-Length: 7`, no body |

With `gin.Dir("./static", true)`, `GET /files/css/` shows the folder listing as HTML. Do not turn on listing for a folder that is not purely public.

Headers given automatically: `Content-Type` (from the extension), `Last-Modified`, and `Accept-Ranges: bytes`. A request with `Range: bytes=0-3` is answered with `206` and `Content-Range: bytes 0-3/7`, and a matching `If-Modified-Since` is answered with `304`. So browser caching and resumable downloads already work without extra code.

**Route conflicts.** `Static("/assets", ...)` registers `/assets/*filepath`, so other routes under it cannot be registered. Experiment:

| Code | Result |
| --- | --- |
| `Static("/assets", ...)` then `GET("/assets/ping", ...)` | panic: `'/ping' in new path '/assets/ping' conflicts with existing wildcard '/*filepath' in existing prefix '/assets/*filepath'` |
| `Static("/", ...)` then `GET("/api/ping", ...)` | a similar panic |

Use a dedicated prefix (`/assets`, `/static`) for static files, not `/`. A single page at `/` is fine with `StaticFile("/", "./static/index.html")`.

## File downloads

**What it is for:** PDF reports, CSV exports, attachments that must be saved on the user's computer under a nice name.

`c.File(path)` serves the file in the browser. `c.FileAttachment(path, downloadName)` forces a download under the name we choose:

```go
router.GET("/report", func(c *gin.Context) {
	c.FileAttachment("./static/report.pdf", "laporan 2026.pdf")
})
```

| Download name | `Content-Disposition` header |
| --- | --- |
| `laporan 2026.pdf` | `attachment; filename="laporan 2026.pdf"` |
| `lapóran.pdf` (non-ASCII) | `attachment; filename*=UTF-8''lap%C3%B3ran.pdf` |

`Content-Type` (`application/pdf`) is determined from the extension of the file on disk.

**Never put user input straight into a path.** If the file name comes from the URL, clean it with `filepath.Base` and join it to a fixed folder:

```go
router.GET("/downloads/:name", func(c *gin.Context) {
	name := filepath.Base(c.Param("name")) // drop any folder part
	c.FileAttachment(filepath.Join("./static", name), name)
})
```

| Request | Status |
| --- | --- |
| `GET /downloads/report.pdf` | 200, the file content |
| `GET /downloads/..%2Fsecret%2Fkey.txt` | 404 (after `Base` it becomes `key.txt`, which is not in `./static`) |

One thing to note: for a file that does not exist, `FileAttachment` has already written the `Content-Disposition` header before Go answers `404`. Check with `os.Stat` first if the error response must be clean.

## Static files from `embed.FS`

**What it is for:** a single binary with no accompanying folder. The built frontend (HTML, CSS, JS) is embedded in the program, so deploying means copying one file.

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
	sub, err := fs.Sub(staticFS, "static") // drop the "static/" prefix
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
		c.Data(http.StatusOK, "text/html; charset=utf-8", index) // fallback for an SPA
	})
	router.Run(":8080")
}
```

The `static` folder must sit next to the Go file and is read at **compile** time. `fs.Sub` makes the URL `/assets/css/app.css` match `static/css/app.css`.

| Request | Status | Result |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `text/css; charset=utf-8` |
| `GET /` | 200 | `index.html` |
| `GET /dashboard/settings` | 200 | `index.html` (an SPA that handles its own routes) |
| `GET /api/x` | 404 | `{"error":"not found"}` |
| `GET /assets/nope.css` | 200 | `index.html` |

Two notes from the experiment:

- **Do not use `c.FileFromFS("index.html", ...)` for `index.html`.** The result is `301` (a redirect to `./`), because `http.FileServer` deliberately redirects `/index.html`. Read the file once with `fs.ReadFile` and send it with `c.Data`, as above. (`c.FileFromFS("/", ...)` also works and gives `200`.)
- **A missing static file also falls through to `NoRoute`**, so `/assets/nope.css` is answered with `index.html` and status 200. If that is not wanted, return `404` in `NoRoute` for paths starting with `/assets/`.

A general note: `embed` copies the files into the binary, so changing a static file means rebuilding. While developing the frontend, serve from a normal folder (`router.Static`) and use `embed` only for releases.

Next: [Server, Graceful Shutdown & Config](#gin--server).
