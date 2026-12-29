Tes adalah kode yang memeriksa kode lain secara otomatis. Daripada mencoba fungsi `Rupiah` dengan tangan setiap kali diubah, kamu menulis tes sekali, lalu menjalankannya dengan satu perintah: `go test`. Go sudah membawa semua alatnya, tanpa library tambahan.

## Tes pertama

**Kegunaan:** memastikan fungsi tetap benar setelah diubah, menangkap bug sebelum sampai ke user, dan menjadi contoh cara memakai fungsi untuk pembaca kode.

Fungsi yang mau dites, di `internal/format/rupiah.go` (sama seperti di [Package & Module](#dasar-go--package-module)):

```go
package format

import "strconv"

// Rupiah mengubah 25000 menjadi "Rp25.000".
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

Tesnya, di file baru `internal/format/rupiah_test.go`:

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

Jalankan dari folder project:

```bash
go test ./...
```

Output:

```
ok  	toko/internal/format	0.002s
```

Aturan yang harus diikuti supaya `go test` menemukan tesnya:

| Aturan | Contoh |
| --- | --- |
| nama file berakhiran `_test.go` | `rupiah_test.go` |
| di folder (package) yang sama dengan kodenya | `internal/format/` |
| nama fungsi diawali `Test` + huruf besar | `TestRupiah` |
| satu parameter `t *testing.T` | `func TestRupiah(t *testing.T)` |

- File `_test.go` hanya dipakai saat `go test`. Tidak ikut masuk ke program hasil `go build`.
- Karena berada di package yang sama, tes juga bisa memanggil fungsi huruf kecil.
- Go tidak punya fungsi `assert`. Pengecekannya `if` biasa, lalu `t.Errorf` kalau salah.
- Kebiasaan pesan error: `got` (hasil sebenarnya) dulu, lalu `want` (yang diharapkan).

### Melihat detail dengan `-v`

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

Tanpa `-v`, `go test` hanya mencetak satu baris per package. Dengan `-v` (verbose), setiap tes dan hasilnya terlihat.

## Table-driven test

**Kegunaan:** mengetes banyak kasus (nol, angka kecil, angka besar, angka negatif) tanpa menyalin kode tes berkali-kali. Menambah kasus baru cukup menambah satu baris.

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

- `tests` adalah slice berisi **struct tanpa nama** (lihat [Struct & Method](#dasar-go--struct-method)). Setiap baris satu kasus: nama, input, hasil yang diharapkan.
- `t.Run(nama, func...)` membuat **subtest** untuk setiap kasus. Nama subtest muncul di output, jadi langsung kelihatan kasus mana yang gagal.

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

Tes menemukan bug sungguhan: untuk angka negatif, tanda minusnya ada di tempat yang salah. Empat kasus lain lulus, dan yang gagal disebut dengan jelas: nama subtest, file dan baris tes, hasil sebenarnya, dan yang diharapkan.

Dengan `-v`, setiap subtest terlihat:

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
  "title": "Table-driven test: satu loop, satu subtest per baris tabel",
  "layout": "flow",
  "nodes": [
    {"id": "tbl", "label": "`tests`", "sub": "5 baris kasus"},
    {"id": "run", "label": "`t.Run(tt.name, …)`", "sub": "satu subtest"},
    {"id": "cek", "label": "`got != tt.want`?", "sub": "`t.Errorf` kalau beda"},
    {"id": "res", "label": "hasil", "sub": "PASS / FAIL per subtest"}
  ],
  "edges": [
    {"from": "tbl", "to": "run", "label": "`range`"},
    {"from": "run", "to": "cek"},
    {"from": "cek", "to": "res"}
  ],
  "steps": [
    {"nodes": ["tbl"], "text": "Tabel `tests` berisi lima kasus: nol, ratusan, ribuan, jutaan, negatif."},
    {"nodes": ["run"], "edges": ["tbl>run"], "token": {"edge": "tbl>run", "label": "ribuan"}, "text": "`for _, tt := range tests` mengambil satu baris, lalu `t.Run` membuat subtest bernama `TestRupiah/ribuan`."},
    {"nodes": ["cek"], "edges": ["run>cek"], "text": "`Rupiah(25000)` menghasilkan Rp25.000, sama dengan `want`. Tidak ada `t.Errorf`."},
    {"nodes": ["res"], "edges": ["cek>res"], "token": {"edge": "cek>res", "label": "PASS"}, "text": "Subtest ini PASS. Loop lanjut ke baris berikutnya."},
    {"nodes": ["run", "cek", "res"], "edges": ["tbl>run", "run>cek", "cek>res"], "token": {"edge": "cek>res", "label": "FAIL"}, "text": "Baris negatif menghasilkan Rp-5.000, bukan -Rp5.000: `t.Errorf` dipanggil, dan subtest `negatif` FAIL."}
  ]
}
```

### Memperbaiki, lalu tes lagi

Perbaiki fungsinya supaya tanda minus diletakkan di depan:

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

Semua lulus. Pada percobaan kedua muncul `(cached)`: kode dan tesnya tidak berubah, jadi Go memakai hasil sebelumnya tanpa menjalankan ulang. Untuk memaksa jalan ulang, tambahkan `-count=1`.

Inilah alur kerja yang dipakai sehari-hari: tulis kasus yang gagal → perbaiki kode → jalankan tes sampai lulus.

## `t.Errorf` vs `t.Fatalf`

**Kegunaan:** memilih apakah tes boleh lanjut setelah satu pengecekan gagal.

Fungsi kedua di package yang sama, `internal/format/harga.go`:

```go
var ErrHargaKosong = errors.New("harga kosong")

// ParseHarga mengubah "Rp25.000" menjadi 25000.
func ParseHarga(s string) (int, error) {
	s = strings.TrimPrefix(strings.TrimSpace(s), "Rp")
	s = strings.ReplaceAll(s, ".", "")
	if s == "" {
		return 0, ErrHargaKosong
	}
	return strconv.Atoi(s)
}
```

Tesnya, di `harga_test.go`:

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

| Fungsi | Setelah gagal |
| --- | --- |
| `t.Errorf(...)` | tes ditandai gagal, tapi **lanjut** ke baris berikutnya |
| `t.Fatalf(...)` | tes ditandai gagal dan **langsung berhenti** |

Pakai `t.Fatalf` kalau baris sesudahnya tidak ada artinya lagi. Di sini, kalau `err` tidak `nil`, nilai `got` tidak bisa dipercaya, jadi tidak perlu dicek. Contoh kalau inputnya diganti `"Rp25,000"` (pakai koma):

```
--- FAIL: TestParseHarga (0.00s)
    harga_test.go:11: ParseHarga error: strconv.Atoi: parsing "25,000": invalid syntax
FAIL
FAIL	toko/internal/format	0.002s
FAIL
```

Hanya satu pesan yang muncul; pengecekan `got != 25000` tidak dijalankan. `TestParseHargaKosong` juga menunjukkan cara mengetes error: dengan `errors.Is`, bukan membandingkan pesannya (lihat [Error](#dasar-go--error)).

## Memilih tes yang dijalankan: `-run`

**Kegunaan:** saat mengerjakan satu fungsi, jalankan tes fungsi itu saja supaya cepat.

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

- `-run` menerima pola (regular expression) yang dicocokkan dengan nama tes. `ParseHarga` cocok dengan kedua tes yang namanya mengandung kata itu.
- `/` memilih subtest: `TestRupiah/jutaan`.

## Perintah yang sering dipakai

```bash
go test -cover ./...
```

Output:

```
ok  	toko/internal/format	0.002s	coverage: 100.0% of statements
```

| Perintah | Gunanya |
| --- | --- |
| `go test ./...` | semua tes di semua package |
| `go test -v ./...` | dengan nama setiap tes dan subtest |
| `go test -run Nama ./...` | hanya tes yang namanya cocok |
| `go test -count=1 ./...` | jalankan ulang tanpa cache |
| `go test -cover ./...` | persentase kode yang dijalankan oleh tes |
| `go test -race ./...` | sekaligus mencari data race ([Goroutine & Channel](#dasar-go--goroutine-channel)) |

Coverage 100% artinya setiap baris pernah dijalankan oleh tes, **bukan** berarti kodenya pasti benar. Bug angka negatif tadi juga ada di kode yang barisnya sudah dijalankan; yang menangkapnya adalah kasus tes yang tepat.

Tes handler HTTP dengan `httptest` dibahas di [Gin Testing](#gin--testing), dan repository palsu lewat interface di [Interface](#dasar-go--interface).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| file tes | `nama_test.go` di folder yang sama |
| fungsi tes | `func TestNama(t *testing.T)` |
| gagal, lanjut | `t.Errorf("got %v, want %v", got, want)` |
| gagal, berhenti | `t.Fatalf("...: %v", err)` |
| banyak kasus | slice struct + `for` + `t.Run(tt.name, ...)` |
| jalankan | `go test ./...`, `-v`, `-run`, `-cover`, `-race` |

Semua dasar sudah dibahas. Halaman terakhir mengumpulkan syntax-nya dalam bentuk kartu: [Cheat Sheet](#dasar-go--cheat-sheet). Setelah itu, lanjut ke tahap 2: membangun API dengan [Gin](#gin--pengantar).
