This chapter covers two directions for files: **incoming** (the client uploads a file) and **outgoing** (the server serves static files or downloads). Both have security traps that are often overlooked: files that are too big, fake file types, dangerous file names, and file names from a URL that turn out to be able to escape the folder.

All statuses, headers, and results in this chapter were measured with Fiber v2.52.9, using real multipart requests through `app.Test(...)` or a real server with `curl`.

## Uploading one file

**What it is for:** profile photos, ID documents, ticket attachments. The client sends `multipart/form-data`, and the server reads a field of the file type.

```go
app.Post("/avatar", func(c *fiber.Ctx) error {
	file, err := c.FormFile("avatar") // field name in the form
	if err != nil {
		return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "field avatar is required"})
	}
	// file.Filename, file.Size, file.Header (the multipart part's header)
	return c.JSON(fiber.Map{"name": file.Filename, "size": file.Size})
})
```

`c.FormFile` returns a `*multipart.FileHeader` (not the file contents). The contents are opened with `file.Open()`, or saved directly with `c.SaveFile(file, destination)`.

Errors that can come out of `c.FormFile`, experiment results:

| Condition | Error | A sensible status |
| --- | --- | --- |
| the `avatar` field is missing, the field name is wrong, or it is present with an empty `filename` | `fasthttp.ErrMissingFile`: `there is no uploaded file associated with the given key` | 400 |
| the `Content-Type` is not multipart (JSON, or absent) | a plain error: `request Content-Type has bad boundary or is not multipart/form-data` | 400 |
| the body exceeds `BodyLimit` | never reaches the handler (see the next section) | 413 |

To distinguish the first case use `errors.Is(err, fasthttp.ErrMissingFile)` (import `github.com/valyala/fasthttp`, which is installed together with Fiber). The second error has no special value to compare against, so simply treat it as a general `400`.

## Size limit: `BodyLimit`

**What it is for:** rejecting huge files before they fill the server's memory.

Fiber reads the whole request body into memory **before** the handler runs. The limit is `BodyLimit` in `fiber.Config`, **4 MiB** by default. Experiment with a real server and `curl -F`:

| Setting | File uploaded | Result |
| --- | --- | --- |
| default (4 MiB) | 3 MiB | 200, `{"size":3145728}` |
| default (4 MiB) | 5 MiB | 413, body `Request Entity Too Large` |
| `BodyLimit: 2 << 20` | 3 MiB | 413 |

Four things worth knowing:

- **The handler never runs** for a request that goes over the limit. The `413` response is written by Fiber directly, and the connection is closed (`Connection: close`).
- **It still goes through the `ErrorHandler`.** Experiment: with the `ErrorHandler` from the [Error Handling chapter](#fiber--error-handling), the response becomes `413 {"error":{"code":"payload_too_large","message":"Request Entity Too Large"}}`. Without our own `ErrorHandler`, the body is plain text.
- **`BodyLimit` applies to the whole application, not per route.** The limit has to be large enough for the biggest upload route, and that means ordinary JSON routes accept bodies that large too. If other routes need a stricter limit, add your own check:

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
	app := fiber.New(fiber.Config{BodyLimit: 10 << 20}) // the largest limit, for the upload route
	app.Post("/upload", func(c *fiber.Ctx) error { return c.SendString("received") })
	app.Post("/api/notes", LimitBody(1<<10), func(c *fiber.Ctx) error { return c.SendString("saved") })
	log.Fatal(app.Listen(":8080"))
}
```

| Request | Status | Body |
| --- | --- | --- |
| 100 bytes to `/api/notes` | 200 | `saved` |
| 2 KiB to `/api/notes` (limit 1 KiB) | 413 | `Request Entity Too Large` |
| 3 MiB to `/upload` | 200 | `received` |
| 3 MiB to `/api/notes` | 413 | `Request Entity Too Large` |

(The body is already in memory when the middleware runs, so this check rejects the response, it does not save memory.)

- **In `app.Test`, the result is not a 413 response** but a Go error `body size exceeds the given limit`. To measure the `413` status, use a real server and `curl`.

## Checking the real file type

**What it is for:** rejecting an `.exe` or a script disguised as an image.

The file name and the `Content-Type` header from the client are **not proof**: both are written by the client. What can be trusted is the file's contents. `http.DetectContentType` reads the first 512 bytes and guesses the type from the signature (magic bytes):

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
	return c.Status(fiber.StatusUnsupportedMediaType).JSON(fiber.Map{"error": "type not supported", "detected": kind})
}
c.Locals("ext", ext) // used for the file name in the next step
```

Experiment results:

| File sent | Name from the client | Detected type | Status |
| --- | --- | --- | --- |
| a real PNG | `ok.png` | `image/png` | 201 |
| the text `echo hacked` | `virus.png` | `text/plain; charset=utf-8` | 415 |

The fake file is rejected even though its name is "right". The extension of the saved file is **taken from the detection result** (`ext`), not from the name the client sent.

## Safe file names

**What it is for:** preventing a file from overwriting another file or escaping the upload folder (path traversal).

Never use the name from the client for a path on disk. Experiment: the file name sent versus what Fiber reads in `file.Filename`:

| Name sent | `file.Filename` |
| --- | --- |
| `../../etc/passwd` | `passwd` |
| `a/b/c.txt` | `c.txt` |
| `..\..\evil.exe` | `..\..\evil.exe` (unchanged on Linux) |
| `..` | `..` |
| `résumé baru.pdf` | `résumé baru.pdf` |
| (empty) | not treated as a file (`ErrMissingFile`) |

Go's multipart library already strips `/`-style folder parts, but backslashes are not stripped on Linux, and a name like `..` gets through. Two files with the same name would also overwrite each other. The solution: **make your own name**, keep the original name only as data (in the database), and take the extension from the detection result:

```go
func randomName(ext string) string {
	b := make([]byte, 8)
	rand.Read(b)
	return hex.EncodeToString(b) + ext // example: 3f9a1c0be2d47a65.png
}
```

Then used when saving:

```go
dst := filepath.Join(dir, randomName(ext))
if err := c.SaveFile(file, dst); err != nil {
	return err
}
```

(Imports: `crypto/rand`, `encoding/hex`, `path/filepath`.) If the original name needs to be shown, store `file.Filename` in the database and show it through the download header (see the downloads section).

### How `SaveFile` behaves

`c.SaveFile(file, dst)` copies the uploaded contents to the path `dst`. Experiment results:

| Case | Result |
| --- | --- |
| the destination folder does not exist yet | error `open up/x.txt: no such file or directory`, the folder is **not** created |
| the destination file already exists | overwritten right away (the old contents are replaced) |
| permissions of the saved file | `-rw-r--r--` (0644 with the usual umask) |
| permissions of an existing destination folder (`0755`) | unchanged |

So create the upload folder once at start-up (`os.MkdirAll("./uploads", 0o755)`), not on every request, and since files can overwrite each other, always use random names.

## Uploading many files

**What it is for:** a product gallery, email attachments, importing several documents at once.

Several files with the same field name (`files`) are read through `c.MultipartForm()`:

```go
func many(c *fiber.Ctx) error {
	form, err := c.MultipartForm()
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "not multipart/form-data")
	}
	files := form.File["files"] // []*multipart.FileHeader
	if len(files) > 10 {
		return fiber.NewError(fiber.StatusBadRequest, "at most 10 files")
	}
	names := make([]string, 0, len(files))
	for _, f := range files {
		names = append(names, fmt.Sprintf("%s:%d", f.Filename, f.Size))
	}
	return c.JSON(fiber.Map{"count": len(files), "files": names, "title": form.Value["title"]})
}
```

`form.File` holds the files, `form.Value` holds the ordinary text fields of the same form.

| Body | Status | Result |
| --- | --- | --- |
| `title=liburan`, `files=a.txt` (3 bytes), `files=b.txt` (2 bytes) | 200 | `{"count":2,"files":["a.txt:3","b.txt:2"],"title":["liburan"]}` |
| only `title=kosong` | 200 | `{"count":0,"files":[],"title":["kosong"]}` |
| 11 files | 400 | `at most 10 files` |
| a JSON body | 400 | `not multipart/form-data` |

Without files, `form.File["files"]` is empty (not an error), so check `len(files) == 0` yourself if at least one file is required. Limit the **number** of files in addition to the total body size limit (`BodyLimit`).

## The complete upload handler

All the checks above combined:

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
				return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "field avatar is required"})
			}
			return c.Status(fiber.StatusBadRequest).JSON(fiber.Map{"error": "not multipart/form-data"})
		}
		if file.Size > maxUpload {
			return c.Status(fiber.StatusRequestEntityTooLarge).JSON(fiber.Map{"error": "file too large"})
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
			return c.Status(fiber.StatusUnsupportedMediaType).JSON(fiber.Map{"error": "type not supported"})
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

Results of requests to this server (measured with `curl -F`):

| Request | Status | Body |
| --- | --- | --- |
| a real PNG, 69 bytes | 201 | `{"file":"<16 hex>.png","size":69}` |
| text named `virus.png` | 415 | `{"error":"type not supported"}` |
| a file of exactly 2 MiB | 201 | `{"file":"<16 hex>.png","size":2097152}` |
| a 3 MiB file | 413 | `Request Entity Too Large` (from `BodyLimit`, before the handler) |
| a form without the `avatar` field | 400 | `{"error":"field avatar is required"}` |
| a JSON body | 400 | `{"error":"not multipart/form-data"}` |

`BodyLimit` gets an extra `1<<10` (1 KiB) on top of `maxUpload` for the headers and multipart boundaries, and then `file.Size > maxUpload` checks the exact limit.

## Serving static files

**What it is for:** CSS, JS, images, and HTML pages from a single server, without an extra web server.

```go
app.Static("/assets", "./static")                                          // a folder, without a directory listing
app.Static("/files", "./static", fiber.Static{Browse: true, MaxAge: 3600}) // with directory listing and cache
app.Static("/range", "./static", fiber.Static{ByteRange: true})            // support Range
```

`app.Static(prefix, root, config...)` serves one folder. The `fiber.Static` options used:

| Option | Purpose | Default |
| --- | --- | --- |
| `Browse` | show the folder's directory listing | `false` |
| `Index` | the folder's index file name | `index.html` |
| `MaxAge` | seconds for the `Cache-Control` header | `0` (no header) |
| `Compress` | compress static files | `false` |
| `ByteRange` | support `Range` (resumable downloads) | `false` |

Experiment results with `app.Static("/assets", "./static")` (contents: `css/app.css`, `index.html`, a folder `empty/`, and a folder `secret/` **outside** `./static`):

| Request | Status | Result |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | `Content-Type: text/css; charset=utf-8` |
| `GET /assets/` and `GET /assets` | 200 | the contents of `index.html` |
| `GET /assets/index.html` | 200 | the contents of `index.html` (no redirect) |
| `GET /assets/css` and `/assets/css/` (a folder without an index) | 404 | `Cannot GET /assets/css`, no directory listing |
| `GET /assets/nope.txt` | 404 | `Cannot GET /assets/nope.txt` |
| `GET /assets/../secret/key.txt` | 404 | a folder outside `./static` cannot be read |
| `GET /assets/%2e%2e/secret/key.txt` | 404 | same |
| `GET /assets/..%2fsecret%2fkey.txt` | 404 | same |
| `HEAD /assets/css/app.css` | 200 | no body |
| `GET /assets/css/app.css` + an `If-Modified-Since` in the future | 304 | no body |
| `GET /assets/css/app.css` + `Range: bytes=0-3` | 200 | the whole file (`Range` is ignored without `ByteRange`) |

With `ByteRange: true`, `Range: bytes=0-3` is answered with `206` plus `Content-Range: bytes 0-3/7` and `Accept-Ranges: bytes`. With `MaxAge: 3600`, the response carries `Cache-Control: public, max-age=3600`. With `Browse: true`, `GET /files/css/` shows the folder listing as HTML. Do not turn `Browse` on for folders that are not purely public.

**No route conflicts.** Unlike frameworks that register a wildcard, `Static` in Fiber only answers when the file exists, and when it does not it passes on to the next handler. Experiment: `app.Static("/assets", ...)` followed by `app.Get("/assets/ping", ...)` still works (`GET /assets/ping` answers `pong`). Even `app.Static("/", "./static")` can be used together with `app.Get("/api/ping", ...)`: `GET /` answers `index.html`, `GET /css/app.css` answers the file, `GET /api/ping` answers `pong`, and `GET /nope` is still `404 Cannot GET /nope`. Registration order still applies (see the [Middleware chapter](#fiber--middleware)).

## Downloads

**What it is for:** PDF reports, CSV exports, attachments that must be saved on the user's computer under a nice name.

`c.SendFile(path)` serves a file in the browser. `c.Download(path, downloadName)` forces a download under the name we choose:

```go
app.Get("/report", func(c *fiber.Ctx) error {
	return c.Download("./static/report.pdf", "laporan 2026.pdf")
})
```

| Download name | `Content-Disposition` header |
| --- | --- |
| `laporan 2026.pdf` | `attachment; filename="laporan+2026.pdf"` |
| `lapóran.pdf` (non-ASCII) | `attachment; filename="lap%C3%B3ran.pdf"` |

Fiber converts the name through URL escaping: a space becomes `+`, and non-ASCII letters become `%XX`. There is no `filename*=UTF-8''...`, so the browser may show a name different from the one we wrote. For a download name you can rely on, use an ASCII name without spaces. The `Content-Type` (`application/pdf`) is determined from the file's extension on disk, and `Accept-Ranges: bytes` is sent too.

### Danger: file names from the URL

**What it is for:** serving a file the user picks (`/downloads/report.pdf`) without opening the whole disk.

This is the most dangerous trap in this chapter. `c.SendFile` and `c.Download` hand the path to fasthttp, which **decodes `%2F` into `/` after** the path has been cleaned. Experiment with the handler `c.SendFile("./static/" + c.Params("name"))`:

| Request | Status | Result |
| --- | --- | --- |
| `GET /send/report.pdf` | 200 | the contents of `report.pdf` |
| `GET /send/..%2Fsecret%2Fkey.txt` | **200** | the contents of `secret/key.txt`, **a file outside `./static` was read** |
| `GET /send/%2e%2e/secret/key.txt` | 404 | (it contains `/`, so it does not match `:name`) |

The route parameter `:name` is not decoded by Fiber, so `..%2Fsecret%2Fkey.txt` comes in as is, slips through `filepath.Join`, and is then decoded inside `SendFile`. Using `filepath.Base` alone is **not enough**, because that string contains no `/` before it is decoded. The correct defence is an **allow-list of characters** (a whitelist), and then making sure the file exists:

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
			return fiber.NewError(fiber.StatusBadRequest, "invalid file name")
		}
		path := filepath.Join(dir, name)
		if _, err := os.Stat(path); err != nil {
			return fiber.NewError(fiber.StatusNotFound, "file does not exist")
		}
		return c.Download(path, name)
	}
}

func many(c *fiber.Ctx) error {
	form, err := c.MultipartForm()
	if err != nil {
		return fiber.NewError(fiber.StatusBadRequest, "not multipart/form-data")
	}
	files := form.File["files"] // []*multipart.FileHeader
	if len(files) > 10 {
		return fiber.NewError(fiber.StatusBadRequest, "at most 10 files")
	}
	names := make([]string, 0, len(files))
	for _, f := range files {
		names = append(names, fmt.Sprintf("%s:%d", f.Filename, f.Size))
	}
	return c.JSON(fiber.Map{"count": len(files), "files": names, "title": form.Value["title"]})
}

func main() {
	app := fiber.New()
	app.Static("/assets", "./static")                                          // a folder, without a directory listing
	app.Static("/files", "./static", fiber.Static{Browse: true, MaxAge: 3600}) // with directory listing and cache
	app.Static("/range", "./static", fiber.Static{ByteRange: true})            // support Range
	app.Get("/downloads/:name", download("./static"))
	app.Post("/many", many)
	log.Fatal(app.Listen(":8080"))
}
```

Results of the experiment (a real server with `curl`):

| Request | Status |
| --- | --- |
| `GET /downloads/report.pdf` | 200, `Content-Type: application/pdf`, `Content-Disposition: attachment; filename="report.pdf"` |
| `GET /downloads/..%2Fsecret%2Fkey.txt` | 400 |
| `GET /downloads/%252e%252e%252fsecret%252fkey.txt` (decoded twice) | 400 |
| `GET /downloads/report.pdf%00.txt` | 400 |
| `GET /downloads/nope.pdf` | 404 |

The regex `^[A-Za-z0-9][A-Za-z0-9._-]*$` rejects `%`, `/`, `\`, and names that start with a dot (`..`). The best approach is still not to use names from the user at all: store a random name on disk (like `randomName` above) and look it up by id in the database.

The `os.Stat` check matters too: without it, a missing file produces a `*fiber.Error` with the message `sendfile: file ./static/nope.pdf not found`, which leaks a server path to the client through the default `ErrorHandler`. `c.Download` also writes the `Content-Disposition` header before it fails.

## Static from `embed.FS`

**What it is for:** a single binary with no accompanying folder. The built frontend (HTML, CSS, JS) is embedded in the program, so deploying is just copying one file.

For an `embed.FS`, use the `filesystem` middleware (`github.com/gofiber/fiber/v2/middleware/filesystem`). `app.Static` is only for folders on disk.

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
	sub, err := fs.Sub(staticFS, "static") // drop the prefix "static/"
	if err != nil {
		log.Fatal(err)
	}
	notFound := func(c *fiber.Ctx) error {
		return c.Status(fiber.StatusNotFound).JSON(fiber.Map{"error": "not found"})
	}

	app := fiber.New()
	app.Get("/api/x", func(c *fiber.Ctx) error { return c.JSON(fiber.Map{"ok": true}) })
	app.Use("/api", notFound) // do not let /api/... fall through to index.html
	app.Use("/assets", filesystem.New(filesystem.Config{Root: http.FS(sub)}), notFound)
	app.Use(filesystem.New(filesystem.Config{
		Root:         http.FS(sub),
		Index:        "index.html",
		NotFoundFile: "index.html", // fallback for the SPA
	}))
	log.Fatal(app.Listen(":8080"))
}
```

The `static` folder must sit next to the Go file and is read at **compile** time. `fs.Sub` makes the URL `/assets/css/app.css` match `static/css/app.css`. Experiment results (a real server):

| Request | Status | Result |
| --- | --- | --- |
| `GET /assets/css/app.css` | 200 | the file contents, `text/css` |
| `GET /` | 200 | `index.html` |
| `GET /dashboard/settings` | 200 | `index.html` (the SPA handles its own routes) |
| `GET /api/x` | 200 | `{"ok":true}` (an ordinary route) |
| `GET /api/nope` | 404 | `{"error":"not found"}` |
| `GET /assets/nope.css` | 404 | `{"error":"not found"}` |
| `POST /dashboard` | 404 | `Cannot POST /dashboard` (the middleware only serves `GET` and `HEAD`) |

Three notes from the experiment:

- **`NotFoundFile` swallows everything that does not match.** Without the two `notFound` guards above, `GET /api/nope` and `GET /assets/nope.css` are answered with `index.html` and status 200 (measured), while API clients expect a 404. Add guards for the prefixes that must not fall through to the SPA, before the fallback middleware.
- **A folder without an index file is answered with `403 Forbidden`** (experiment: `GET /assets/css` on a `filesystem` without `NotFoundFile`), not `404`.
- **The Content-Type has no charset.** The `filesystem` middleware answers `text/css` and `text/html`, while `app.Static` answers `text/css; charset=utf-8`.

A general note: `embed` copies the files into the binary, so changing a static file means rebuilding. For frontend development, serve from an ordinary folder (`app.Static`) and use `embed` only for releases.

Next: [Server, Graceful Shutdown & Config](#fiber--server).
