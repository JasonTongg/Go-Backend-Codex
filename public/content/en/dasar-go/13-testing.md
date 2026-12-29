A test is code that checks other code automatically. Instead of trying the `Rupiah` function by hand every time you change it, you write a test once, then run it with one command: `go test`. Go already ships with all the tools, no extra library needed.

## Your first test

**What it is for:** making sure a function stays correct after you change it, catching bugs before they reach users, and showing readers of the code how to use the function.

The function to test, in `internal/format/rupiah.go` (the same as in [Packages & Modules](#dasar-go--package-module)):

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

The test, in a new file `internal/format/rupiah_test.go`:

```go
package format

import "testing"

func TestRupiah(t *testing.T) {
	got := Rupiah(25000)
	want := "Rp25.000"
	if got != want {
		t.Errorf("Rupiah(25000) = %q, want %q", got, want)
	}
}
```

Run it from the project folder:

```bash
go test ./...
```

Output:

```
ok  	toko/internal/format	0.002s
```

The rules to follow so `go test` finds the test:

| Rule | Example |
| --- | --- |
| file name ends with `_test.go` | `rupiah_test.go` |
| in the same folder (package) as the code | `internal/format/` |
| function name starts with `Test` + an uppercase letter | `TestRupiah` |
| one parameter `t *testing.T` | `func TestRupiah(t *testing.T)` |

- `_test.go` files are only used by `go test`. They are not included in the program built by `go build`.
- Because it's in the same package, a test can also call lowercase functions.
- Go has no `assert` function. The check is a plain `if`, then `t.Errorf` if it's wrong.
- The habit for error messages: `got` (the actual result) first, then `want` (what you expected).

### Seeing the details with `-v`

```bash
go test -v ./internal/format
```

Output:

```
=== RUN   TestRupiah
--- PASS: TestRupiah (0.00s)
PASS
ok  	toko/internal/format	0.002s
```

Without `-v`, `go test` prints only one line per package. With `-v` (verbose), you see every test and its result.

## Table-driven tests

**What it is for:** testing many cases (zero, small numbers, big numbers, negative numbers) without copying the test code over and over. Adding a new case is just adding one line.

```go
func TestRupiah(t *testing.T) {
	tests := []struct {
		name string
		in   int
		want string
	}{
		{"nol", 0, "Rp0"},
		{"ratusan", 500, "Rp500"},
		{"ribuan", 25000, "Rp25.000"},
		{"jutaan", 1500000, "Rp1.500.000"},
		{"negatif", -5000, "-Rp5.000"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got := Rupiah(tt.in)
			if got != tt.want {
				t.Errorf("Rupiah(%d) = %q, want %q", tt.in, got, tt.want)
			}
		})
	}
}
```

- `tests` is a slice of **anonymous structs** (see [Structs & Methods](#dasar-go--struct-method)). Each line is one case: a name, an input, and the expected result.
- `t.Run(name, func...)` creates a **subtest** for each case. The subtest name shows up in the output, so you can see right away which case failed.

```bash
go test ./...
```

Output:

```
--- FAIL: TestRupiah (0.00s)
    --- FAIL: TestRupiah/negatif (0.00s)
        rupiah_test.go:21: Rupiah(-5000) = "Rp-5.000", want "-Rp5.000"
FAIL
FAIL	toko/internal/format	0.002s
FAIL
```

The test found a real bug: for negative numbers, the minus sign is in the wrong place. The other four cases pass, and the failing one is named clearly: the subtest name, the test file and line, the actual result, and the expected one.

With `-v`, every subtest is visible:

```
=== RUN   TestRupiah
=== RUN   TestRupiah/nol
=== RUN   TestRupiah/ratusan
=== RUN   TestRupiah/ribuan
=== RUN   TestRupiah/jutaan
=== RUN   TestRupiah/negatif
    rupiah_test.go:21: Rupiah(-5000) = "Rp-5.000", want "-Rp5.000"
--- FAIL: TestRupiah (0.00s)
    --- PASS: TestRupiah/nol (0.00s)
    --- PASS: TestRupiah/ratusan (0.00s)
    --- PASS: TestRupiah/ribuan (0.00s)
    --- PASS: TestRupiah/jutaan (0.00s)
    --- FAIL: TestRupiah/negatif (0.00s)
FAIL
FAIL	toko/internal/format	0.002s
FAIL
```

```anim
{
  "title": "Table-driven test: one loop, one subtest per table row",
  "layout": "flow",
  "nodes": [
    {"id": "tbl", "label": "`tests`", "sub": "5 case rows"},
    {"id": "run", "label": "`t.Run(tt.name, …)`", "sub": "one subtest"},
    {"id": "cek", "label": "`got != tt.want`?", "sub": "`t.Errorf` if not"},
    {"id": "res", "label": "result", "sub": "PASS / FAIL per subtest"}
  ],
  "edges": [
    {"from": "tbl", "to": "run", "label": "`range`"},
    {"from": "run", "to": "cek"},
    {"from": "cek", "to": "res"}
  ],
  "steps": [
    {"nodes": ["tbl"], "text": "The `tests` table holds five cases: nol, ratusan, ribuan, jutaan, negatif."},
    {"nodes": ["run"], "edges": ["tbl>run"], "token": {"edge": "tbl>run", "label": "ribuan"}, "text": "`for _, tt := range tests` takes one row, then `t.Run` creates a subtest named `TestRupiah/ribuan`."},
    {"nodes": ["cek"], "edges": ["run>cek"], "text": "`Rupiah(25000)` returns Rp25.000, the same as `want`. No `t.Errorf`."},
    {"nodes": ["res"], "edges": ["cek>res"], "token": {"edge": "cek>res", "label": "PASS"}, "text": "This subtest PASSes. The loop moves on to the next row."},
    {"nodes": ["run", "cek", "res"], "edges": ["tbl>run", "run>cek", "cek>res"], "token": {"edge": "cek>res", "label": "FAIL"}, "text": "The negatif row returns Rp-5.000, not -Rp5.000: `t.Errorf` is called, and the `negatif` subtest FAILs."}
  ]
}
```

### Fix it, then test again

Fix the function so the minus sign goes in front:

```go
func Rupiah(n int) string {
	tanda := ""
	if n < 0 {
		tanda = "-"
		n = -n
	}
	s := strconv.Itoa(n)
	hasil := ""
	for i, c := range s {
		if i > 0 && (len(s)-i)%3 == 0 {
			hasil += "."
		}
		hasil += string(c)
	}
	return tanda + "Rp" + hasil
}
```

```bash
go test ./...
go test ./...
```

Output:

```
ok  	toko/internal/format	0.002s
ok  	toko/internal/format	(cached)
```

Everything passes. On the second run you see `(cached)`: the code and tests didn't change, so Go reuses the previous result without running again. To force a rerun, add `-count=1`.

This is the everyday workflow: write a failing case → fix the code → run the tests until they pass.

## `t.Errorf` vs `t.Fatalf`

**What it is for:** choosing whether a test may keep going after one check fails.

A second function in the same package, `internal/format/harga.go`:

```go
var ErrHargaKosong = errors.New("harga kosong")

// ParseHarga turns "Rp25.000" into 25000.
func ParseHarga(s string) (int, error) {
	s = strings.TrimPrefix(strings.TrimSpace(s), "Rp")
	s = strings.ReplaceAll(s, ".", "")
	if s == "" {
		return 0, ErrHargaKosong
	}
	return strconv.Atoi(s)
}
```

Its tests, in `harga_test.go`:

```go
func TestParseHarga(t *testing.T) {
	got, err := ParseHarga("Rp25.000")
	if err != nil {
		t.Fatalf("ParseHarga error: %v", err)
	}
	if got != 25000 {
		t.Errorf("got %d, want 25000", got)
	}
}

func TestParseHargaKosong(t *testing.T) {
	_, err := ParseHarga("Rp")
	if !errors.Is(err, ErrHargaKosong) {
		t.Errorf("err = %v, want ErrHargaKosong", err)
	}
}
```

| Function | After a failure |
| --- | --- |
| `t.Errorf(...)` | the test is marked as failed, but **keeps going** to the next line |
| `t.Fatalf(...)` | the test is marked as failed and **stops right away** |

Use `t.Fatalf` when the lines after it no longer make sense. Here, if `err` isn't `nil`, the value of `got` can't be trusted, so there's no point checking it. Example when the input is changed to `"Rp25,000"` (with a comma):

```
--- FAIL: TestParseHarga (0.00s)
    harga_test.go:11: ParseHarga error: strconv.Atoi: parsing "25,000": invalid syntax
FAIL
FAIL	toko/internal/format	0.002s
FAIL
```

Only one message shows up; the `got != 25000` check doesn't run. `TestParseHargaKosong` also shows how to test an error: with `errors.Is`, not by comparing its message (see [Errors](#dasar-go--error)).

## Choosing which tests to run: `-run`

**What it is for:** when you're working on one function, run only that function's tests so it's fast.

```bash
go test -v -run 'TestRupiah/jutaan' ./internal/format
```

Output:

```
=== RUN   TestRupiah
=== RUN   TestRupiah/jutaan
--- PASS: TestRupiah (0.00s)
    --- PASS: TestRupiah/jutaan (0.00s)
PASS
ok  	toko/internal/format	0.004s
```

```bash
go test -run ParseHarga -v ./internal/format
```

Output:

```
=== RUN   TestParseHarga
--- PASS: TestParseHarga (0.00s)
=== RUN   TestParseHargaKosong
--- PASS: TestParseHargaKosong (0.00s)
PASS
ok  	toko/internal/format	0.002s
```

- `-run` takes a pattern (a regular expression) that is matched against test names. `ParseHarga` matches both tests whose names contain that word.
- `/` picks a subtest: `TestRupiah/jutaan`.

## Commonly used commands

```bash
go test -cover ./...
```

Output:

```
ok  	toko/internal/format	0.002s	coverage: 100.0% of statements
```

| Command | What it does |
| --- | --- |
| `go test ./...` | every test in every package |
| `go test -v ./...` | with the name of every test and subtest |
| `go test -run Nama ./...` | only tests whose names match |
| `go test -count=1 ./...` | rerun without the cache |
| `go test -cover ./...` | the percentage of code run by the tests |
| `go test -race ./...` | also looks for data races ([Goroutines & Channels](#dasar-go--goroutine-channel)) |

100% coverage means every line was run by a test at least once. It does **not** mean the code is definitely correct. The negative-number bug above was also in code whose lines had already been run; what caught it was the right test case.

Testing HTTP handlers with `httptest` is covered in [Gin Testing](#gin--testing), and fake repositories through interfaces in [Interfaces](#dasar-go--interface).

## Summary

| Want to | Write |
| --- | --- |
| test file | `nama_test.go` in the same folder |
| test function | `func TestNama(t *testing.T)` |
| fail, keep going | `t.Errorf("got %v, want %v", got, want)` |
| fail, stop | `t.Fatalf("...: %v", err)` |
| many cases | slice of structs + `for` + `t.Run(tt.name, ...)` |
| run | `go test ./...`, `-v`, `-run`, `-cover`, `-race` |

All the basics are covered. The last page collects the syntax as cards: [Cheat Sheet](#dasar-go--cheat-sheet). After that, move on to stage 2: building an API with [Gin](#gin--pengantar).
