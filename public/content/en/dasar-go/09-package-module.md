Up to now, all the code has lived in one file, `main.go`. Real projects are split into many folders: handler, service, repository, config. This page covers **packages** (one folder of code), **modules** (one project with a `go.mod`), the uppercase/lowercase rule, the `internal/` folder, and how to use libraries from outside.

## Package = one folder

**What it is for:** grouping related code, for example all product code in `internal/product` and all formatting in `internal/format`, so a big project stays easy to search.

An example project layout:

```
toko/
├── go.mod
├── main.go
└── internal/
    ├── format/
    │   └── rupiah.go
    └── product/
        └── product.go
```

The rules:

- One folder = one package. Every `.go` file in the same folder uses the same `package` name.
- The package name is usually the same as the folder name: folder `format` → `package format`.
- Files in the same folder can use each other's contents without an import.
- A package is imported with **module name + folder path**: `toko/internal/product`.

`internal/format/rupiah.go`:

```go
package format

import "strconv"

// Rupiah turns 25000 into "Rp25.000".
func Rupiah(n int) string {
	s := strconv.Itoa(n)
	hasil := ""
	for i, c := range s {
		if i > 0 && (len(s)-i)%3 == 0 {
			hasil += "."
		}
		hasil += string(c)
	}
	return "Rp" + hasil
}
```

`internal/product/product.go`:

```go
package product

import (
	"errors"

	"toko/internal/format"
)

type Product struct {
	Name  string
	Price int
	stock int
}

func New(name string, price, stock int) (Product, error) {
	if !validName(name) {
		return Product{}, errors.New("nama wajib diisi")
	}
	return Product{Name: name, Price: price, stock: stock}, nil
}

func (p Product) Label() string {
	return p.Name + " " + format.Rupiah(p.Price)
}

func (p Product) InStock() bool {
	return p.stock > 0
}

func validName(name string) bool {
	return name != ""
}
```

`main.go`:

```go
package main

import (
	"fmt"

	"toko/internal/product"
)

func main() {
	kopi, err := product.New("Kopi", 25000, 3)
	if err != nil {
		fmt.Println(err)
		return
	}
	fmt.Println(kopi.Label())
	fmt.Println(kopi.InStock())
}
```

Output of `go run .`:

```
Kopi Rp25.000
true
```

You use what's in a package with the package name in front: `product.New`, `format.Rupiah`. That's why names inside a package don't need to repeat the package name: `product.New`, not `product.NewProduct`.

```anim
{
  "title": "Who imports whom in the toko project",
  "layout": "graph",
  "nodes": [
    {"id": "main", "label": "`main`", "sub": "main.go"},
    {"id": "product", "label": "`product`", "sub": "internal/product"},
    {"id": "fmt", "label": "`fmt`", "sub": "standard library"},
    {"id": "format", "label": "`format`", "sub": "internal/format"},
    {"id": "strconv", "label": "`strconv`", "sub": "standard library"}
  ],
  "edges": [
    {"from": "main", "to": "product"},
    {"from": "main", "to": "fmt"},
    {"from": "product", "to": "format"},
    {"from": "format", "to": "strconv"}
  ],
  "steps": [
    {"nodes": ["main"], "text": "`main` is the program. It imports `toko/internal/product` and `fmt`."},
    {"nodes": ["product"], "edges": ["main>product"], "text": "`main` calls `product.New` and `kopi.Label()`."},
    {"nodes": ["format"], "edges": ["product>format"], "text": "`product` imports `toko/internal/format` for `format.Rupiah`."},
    {"nodes": ["strconv"], "edges": ["format>strconv"], "text": "`format` uses `strconv` from the standard library."},
    {"nodes": ["main", "product", "format"], "text": "Imports always go one way. If `format` also imported `product`, Go would refuse with the error import cycle not allowed."}
  ]
}
```

## Uppercase = usable from outside

**What it is for:** each package decides what other packages may use (public functions) and what is its own internal business. That way, the internals can change without breaking the code that uses them.

Go has no `public` or `private` keyword. What decides it is the **first letter** of the name:

| Name | Called | Usable from another package? |
| --- | --- | --- |
| `New`, `Product`, `Label`, `Name` | exported | yes |
| `validName`, `stock` | unexported | no, only inside package `product` |

This rule applies to everything: functions, types, methods, variables, constants, and **struct fields**. Trying to use the lowercase ones from `main`:

```go
kopi, _ := product.New("Kopi", 25000, 3)
fmt.Println(kopi.stock)
fmt.Println(product.validName("Kopi"))
```

```
./main.go:11:19: kopi.stock undefined (cannot refer to unexported field stock)
./main.go:12:22: name validName not exported by package product
```

The `stock` field can only be read through an exported method, `InStock()`. So package `product` is free to change how it stores stock without breaking `main`.

An important trap: libraries like `encoding/json` and GORM can also only see **uppercase** fields. The `stock` field won't show up in JSON. See [JSON](#dasar-go--json).

## The `internal/` folder

**What it is for:** marking code that is only for this project, so other projects can't import it even if the repo is public.

A package inside a folder named `internal` may only be imported by code in the **parent** folder of that `internal`. Example: `toko/admin/internal/secret` may only be used by `toko/admin/...`. If `toko/cmd/coba` tries to import it:

```
package toko/cmd/coba
	cmd/coba/main.go:6:2: use of internal package toko/admin/internal/secret not allowed
```

That's why the Gin projects in this collection put almost all their code in `internal/` (`internal/handler`, `internal/service`, `internal/repository`). See [Gin Project Structure](#gin--struktur-proyek).

## `go.mod`, `go get`, and `go.sum`

**What it is for:** using outside libraries (Gin, GORM, go-redis, uuid) with their versions written down, so everyone on the team and the production server use exactly the same versions.

Add a library with `go get`:

```bash
go get github.com/google/uuid@v1.6.0
```

Output:

```
go: added github.com/google/uuid v1.6.0
```

`go.mod` now:

```
module toko

go 1.25.0

require github.com/google/uuid v1.6.0 // indirect
```

And a new file appears, `go.sum`:

```
github.com/google/uuid v1.6.0 h1:NIvaJDMOsjHA8n1jAhLSgzrAzy1Hgr+hNrb57e+94F0=
github.com/google/uuid v1.6.0/go.mod h1:TIyPZe4MgqvfeYDBFedMoGGpEw/LqOeaOT+nhxU+yHo=
```

| File | What it holds | Edit by hand? |
| --- | --- | --- |
| `go.mod` | module name, Go version, list of libraries and their versions | you may, but usually through `go get` / `go mod tidy` |
| `go.sum` | a fingerprint (hash) of each library, to make sure its contents haven't changed | never |

Both are **committed** to git.

- `@v1.6.0` picks the version. Without `@...`, `go get` takes the latest version.
- `// indirect` shows up because no code imports that library yet.

Now use the library in `main.go`, then tidy up with `go mod tidy`:

```go
import (
	"fmt"

	"github.com/google/uuid"
	"toko/internal/product"
)

func main() {
	kopi, err := product.New("Kopi", 25000, 3)
	if err != nil {
		fmt.Println(err)
		return
	}
	fmt.Println(kopi.Label())
	fmt.Println(len(uuid.NewString()))
}
```

Output of `go run .`:

```
Kopi Rp25.000
36
```

```bash
go mod tidy
cat go.mod
```

```
module toko

go 1.25.0

require github.com/google/uuid v1.6.0
```

`go mod tidy` adds libraries that are used but not yet listed, removes ones that are no longer used, and fixes the `// indirect` marks. Run it every time you finish adding or removing imports.

| Command | What it does |
| --- | --- |
| `go mod init toko` | creates `go.mod` in a new project |
| `go get pkg@versi` | adds a library or changes its version |
| `go mod tidy` | tidies `go.mod` and `go.sum` to match the imports |
| `go build ./...` | compiles every package in the project |
| `go run .` | runs the `main` package in this folder |

`./...` means "this folder and all its subfolders".

## Imports: groups, aliases, and blank imports

**What it is for:** writing a tidy import list, and dealing with two packages that have the same name.

```go
import (
	crand "crypto/rand"
	"fmt"
	"math/rand/v2"

	rp "toko/internal/format"
)

func main() {
	fmt.Println(rp.Rupiah(1500000))

	b := make([]byte, 4)
	crand.Read(b)
	fmt.Println(len(b))

	n := rand.IntN(10)
	fmt.Println(n >= 0 && n < 10)
}
```

Output:

```
Rp1.500.000
4
true
```

- The habit: standard library in the first group, outside libraries and your own packages in the next group, separated by a blank line. An editor with `goimports` sorts them for you.
- `crand "crypto/rand"` gives an **alias**. It's needed because `crypto/rand` and `math/rand/v2` are both named `rand`.
- `rp "toko/internal/format"` shortens the name. Only use aliases when needed; the real name is easier to search for.
- The package name comes from the `package` line, not from the path. For `math/rand/v2` the package name is `rand`.

Another form you'll see in database code: the **blank import**.

```go
import _ "github.com/jackc/pgx/v5/stdlib"
```

`_` means "import only for its side effects". That package registers itself (for example, as a database driver) when the program starts, even though its name is never called directly.

## Summary

| Rule | Example |
| --- | --- |
| one folder = one package | `internal/product/*.go` → `package product` |
| import = module + folder | `"toko/internal/product"` |
| uppercase = exported | `product.New`, `p.Name` |
| lowercase = only inside that package | `validName`, `stock` |
| `internal/` = only for its parent | `toko/internal/...` only for `toko/...` |
| add a library | `go get github.com/google/uuid@v1.6.0` |
| tidy dependencies | `go mod tidy` |
| commit | `go.mod` and `go.sum` |

Next page: running many jobs at once with [Goroutines & Channels](#dasar-go--goroutine-channel).
