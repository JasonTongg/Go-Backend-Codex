This collection teaches Go from zero, before moving on to Gin, databases, Redis, and Wire. Every example is small, with one idea per section. Every output here is the real result of running the code with Go 1.26.

The example used throughout the collection is a **small online shop**: products, prices, stock, and orders. The same theme comes back later in [Online Shop API](#dari-nol--slides).

## Check your Go installation

**What it is for:** making sure Go is installed and recent enough, before you write any code.

Open a terminal, then run:

```bash
go version
```

Output:

```
go version go1.26.0 linux/amd64
```

This means Go version 1.26.0 is installed, on 64-bit Linux. On Windows or macOS the last part is different (for example `windows/amd64` or `darwin/arm64`). That's normal.

If you see `command not found`, Go is not installed yet or is not in your `PATH`. Download the installer from [go.dev/dl](https://go.dev/dl), install it, then open a new terminal.

## Creating a project: `go mod init`

**What it is for:** every Go project needs one `go.mod` file. This file gives the project a name (called a **module**) and records which libraries it uses.

Create a folder, go into it, then run `go mod init` with the module name:

```bash
mkdir toko
cd toko
go mod init toko
```

Output:

```
go: creating new go.mod: module toko
```

The `go.mod` file it creates:

```
module toko

go 1.25.0
```

- `module toko` is the module name. You use this name when importing other folders in the same project, for example `toko/internal/product`.
- `go 1.25.0` is the minimum Go version for this project. Go 1.26 deliberately writes one version lower, so people who haven't updated can still use the project. You can change it yourself.

For a project you will share on GitHub, the module name is usually the repo address, for example `github.com/your-name/toko`. For learning, just `toko` is enough. Modules are covered in detail in [Packages & Modules](#dasar-go--package-module).

## Your first program

**What it is for:** every Go program you can run (API server, CLI, worker) starts from this same shape.

Create a file called `main.go`:

```go
package main

import "fmt"

func main() {
	fmt.Println("Halo, Go!")
}
```

Line by line:

| Line | Meaning |
| --- | --- |
| `package main` | this file belongs to package `main`, the package that becomes a program |
| `import "fmt"` | uses Go's built-in `fmt` package, for printing text |
| `func main() { ... }` | the function that runs first when the program starts |
| `fmt.Println(...)` | prints text, then moves to a new line |

A program can only run if it has `package main` **and** `func main()`. A package with any other name is a library that programs use.

## Running: `go run` and `go build`

**What it is for:** `go run` is for quick tries while you write code. `go build` makes a program file that is ready to send to a server.

```bash
go run .
```

Output:

```
Halo, Go!
```

The dot (`.`) means "the package in this folder". `go run` compiles the program into a temporary folder, runs it, then throws the compiled result away.

```bash
go build
ls
./toko
```

Output:

```
go.mod
main.go
toko
Halo, Go!
```

`go build` makes a program file named after the module, which is `toko` (on Windows `toko.exe`). This file can run directly without Go installed, so this is the file you usually send to a server.

```anim
{
  "title": "From main.go to text on the screen",
  "layout": "flow",
  "nodes": [
    {"id": "src", "label": "`main.go`", "sub": "code you write"},
    {"id": "build", "label": "Go compiler", "sub": "`go build`"},
    {"id": "bin", "label": "`toko`", "sub": "program file"},
    {"id": "out", "label": "terminal", "sub": "Halo, Go!"}
  ],
  "edges": [
    {"from": "src", "to": "build"},
    {"from": "build", "to": "bin"},
    {"from": "bin", "to": "out", "label": "`./toko`"}
  ],
  "steps": [
    {"nodes": ["src"], "text": "You write code in `main.go`."},
    {"nodes": ["build"], "edges": ["src>build"], "text": "The Go compiler reads the code and checks for every mistake before the program is made."},
    {"nodes": ["bin"], "edges": ["build>bin"], "text": "The result is one program file called `toko`."},
    {"nodes": ["out"], "edges": ["bin>out"], "token": {"edge": "bin>out", "label": "run"}, "text": "That file runs and prints Halo, Go! to the terminal."},
    {"nodes": ["build", "bin", "out"], "text": "`go run .` does all these steps at once, but throws the program file away when it's done."}
  ]
}
```

## Go is strict: unused imports and variables

**What it is for:** knowing what the two most common compile errors in your first week of Go mean.

Go rejects a program that has an unused import or variable:

```go
package main

import (
	"fmt"
	"os"
)

func main() {
	x := 10
	fmt.Println("halo")
}
```

Output of `go run .`:

```
# unused
./main.go:5:2: "os" imported and not used
./main.go:9:2: declared and not used: x
```

The format is `file:line:column: message`. To fix it: delete what you don't use, or use it. This rule keeps code clean. Editors with a Go extension usually remove unused imports automatically when you save the file.

## Printing: `Println`, `Printf`, `Sprintf`

**What it is for:** printing variables while you learn and while you hunt bugs, and building text like error messages or log lines.

```go
fmt.Println("Kopi", 25000, true)
fmt.Print("tanpa", "spasi", "\n")

nama := "Kopi"
harga := 25000
fmt.Printf("%s harganya %d\n", nama, harga)
```

Output:

```
Kopi 25000 true
tanpaspasi
Kopi harganya 25000
```

- `Println` puts a space between values and a new line at the end.
- `Print` doesn't add a new line, and doesn't put a space between two strings.
- `Printf` uses a **format**: `%s` is replaced by text, `%d` by a whole number. `\n` is a new line, and `Printf` doesn't add it for you.

### Common format codes (verbs)

With `p := Product{Name: "Kopi", Price: 25000}`:

| Code | For | Example | Result |
| --- | --- | --- | --- |
| `%v` | any value | `Printf("%v", p)` | `{Kopi 25000}` |
| `%+v` | struct with field names | `Printf("%+v", p)` | `{Name:Kopi Price:25000}` |
| `%#v` | Go code form | `Printf("%#v", p)` | `main.Product{Name:"Kopi", Price:25000}` |
| `%T` | type | `Printf("%T", p)` | `main.Product` |
| `%d` | whole number | `Printf("%d", 42)` | `42` |
| `%s` | text | `Printf("%s", "Kopi")` | `Kopi` |
| `%q` | text in quotes | `Printf("%q", "Kopi")` | `"Kopi"` |
| `%f`, `%.2f` | decimal number | `Printf("%f \| %.2f", 3.14159, 3.14159)` | `3.141590 \| 3.14` |
| `%t` | bool | `Printf("%t", 25000 > 10000)` | `true` |
| `%5d`, `%-5d`, `%05d` | column width | `Printf("[%5d] [%-5d] [%05d]", 42, 42, 42)` | `[   42] [42   ] [00042]` |
| `%x`, `%b` | hexadecimal, binary | `Printf("%x %b", 255, 5)` | `ff 101` |
| `%%` | percent sign | `Printf("100%%")` | `100%` |

`%v` and `%+v` are the ones you use most when hunting bugs. `%q` is useful for spotting hidden spaces at the start or end of text.

### `Sprintf`: building text without printing

```go
pesan := fmt.Sprintf("%s: Rp%d", nama, harga)
fmt.Println(pesan)
```

Output:

```
Kopi: Rp25000
```

`Sprintf` uses the same format as `Printf`, but returns the result as a string. Its partner, `fmt.Errorf`, is used to make error messages and is covered in [Errors](#dasar-go--error).

## Comments

**What it is for:** explaining code for the next reader, including you a few months from now.

```go
// single-line comment

/*
komentar
beberapa baris
*/

// Rupiah turns 25000 into "Rp25.000".
func Rupiah(n int) string
```

A comment right above a function, type, or package that starts with its name is called a **doc comment**. Editors show it when you hover over that name.

## Next step

You can now write and run a program. The next page covers how to store data in variables: [Variables, Types & Constants](#dasar-go--variabel-tipe).
