Server API melayani banyak user **pada waktu yang sama**. Di Go, setiap request ditangani oleh **goroutine** sendiri. Halaman ini membahas cara menjalankan pekerjaan bersamaan dengan goroutine, menunggunya dengan `sync.WaitGroup`, berkirim data dengan **channel**, memilih dengan `select`, dan menjaga data bersama dengan `sync.Mutex`.

## Goroutine: `go` di depan pemanggilan fungsi

**Kegunaan:** menjalankan pekerjaan tanpa menunggunya selesai: kirim email konfirmasi sambil langsung membalas request, memanggil tiga API sekaligus, menjalankan worker di belakang.

```go
func kirimEmail(ke string) {
	time.Sleep(100 * time.Millisecond)
	fmt.Println("email terkirim ke", ke)
}

func main() {
	go kirimEmail("andi")
	fmt.Println("main selesai")
}
```

Output:

```
main selesai
```

- `go kirimEmail("andi")` menjalankan fungsi di **goroutine** baru dan langsung lanjut ke baris berikutnya, tanpa menunggu.
- Goroutine sangat ringan: satu program bisa menjalankan ribuan sampai jutaan goroutine.
- Email tidak pernah tercetak. Begitu `main` selesai, **program berhenti**, termasuk semua goroutine yang belum selesai.

Jadi setiap goroutine butuh cara untuk ditunggu. Cara paling sederhana adalah `sync.WaitGroup`.

## `sync.WaitGroup`: tunggu semua selesai

**Kegunaan:** menjalankan beberapa pekerjaan bersamaan lalu menunggu semuanya selesai sebelum lanjut, misalnya mengirim email ke banyak user atau mengambil data dari beberapa sumber.

```go
func main() {
	mulai := time.Now()
	var wg sync.WaitGroup
	for _, ke := range []string{"andi", "budi", "cici"} {
		wg.Add(1)
		go func() {
			defer wg.Done()
			kirimEmail(ke)
		}()
	}
	wg.Wait()
	fmt.Println("semua selesai, kurang dari 200ms:", time.Since(mulai) < 200*time.Millisecond)
}
```

Output:

```
email terkirim ke budi
email terkirim ke cici
email terkirim ke andi
semua selesai, kurang dari 200ms: true
```

- `wg.Add(1)` menambah hitungan "pekerjaan yang ditunggu" **sebelum** goroutine dibuat.
- `defer wg.Done()` mengurangi hitungan saat goroutine selesai.
- `wg.Wait()` menunggu sampai hitungannya kembali 0.
- Tiga email yang masing-masing butuh 100 ms selesai dalam waktu kurang dari 200 ms, karena berjalan **bersamaan**.
- Urutan selesainya acak, dan akan berbeda setiap kali dijalankan.

Go 1.25 menambah `wg.Go`, yang melakukan `Add(1)`, `go`, dan `Done()` sekaligus:

```go
var wg sync.WaitGroup
for _, ke := range []string{"andi", "budi", "cici"} {
	wg.Go(func() {
		time.Sleep(50 * time.Millisecond)
		fmt.Println("email terkirim ke", ke)
	})
}
wg.Wait()
fmt.Println("semua selesai")
```

Output:

```
email terkirim ke budi
email terkirim ke andi
email terkirim ke cici
semua selesai
```

```anim
{
  "title": "WaitGroup: main menunggu tiga goroutine sebelum lanjut",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "a", "label": "andi"},
    {"id": "b", "label": "budi"},
    {"id": "c", "label": "cici"}
  ],
  "edges": [
    {"from": "main", "to": "a", "label": "`wg.Go`"},
    {"from": "main", "to": "b", "label": "`wg.Go`"},
    {"from": "main", "to": "c", "label": "`wg.Go`"},
    {"from": "main", "to": "main", "label": "`wg.Wait()`"},
    {"from": "b", "to": "main", "label": "selesai", "dashed": true},
    {"from": "a", "to": "main", "label": "selesai", "dashed": true},
    {"from": "c", "to": "main", "label": "selesai", "dashed": true},
    {"id": "done", "from": "main", "to": "main", "label": "semua selesai"}
  ],
  "steps": [
    {"nodes": ["a", "b", "c"], "edges": ["main>a", "main>b", "main>c"], "text": "`main` membuat tiga goroutine. Hitungan WaitGroup menjadi 3, dan ketiganya mulai bekerja bersamaan."},
    {"nodes": ["main"], "edges": ["main>main"], "text": "`wg.Wait()`: `main` berhenti dan menunggu hitungannya kembali 0."},
    {"nodes": ["b"], "edges": ["b>main"], "token": {"edge": "b>main", "label": "-1"}, "text": "Goroutine budi selesai lebih dulu. Hitungan turun menjadi 2. Urutan ini bisa berbeda setiap kali jalan."},
    {"nodes": ["a"], "edges": ["a>main"], "token": {"edge": "a>main", "label": "-1"}, "text": "Andi selesai, hitungan 1."},
    {"nodes": ["c"], "edges": ["c>main"], "token": {"edge": "c>main", "label": "-1"}, "text": "Cici selesai, hitungan 0."},
    {"nodes": ["main"], "edges": ["done"], "text": "`wg.Wait()` kembali, dan `main` mencetak semua selesai."}
  ]
}
```

## Channel: pipa untuk berkirim data

**Kegunaan:** goroutine mengirim hasil kerjanya ke goroutine lain dengan aman: hasil perhitungan, antrian pekerjaan untuk worker, sinyal "sudah selesai".

```go
func main() {
	ch := make(chan string)

	go func() {
		fmt.Println("goroutine: menghitung total...")
		time.Sleep(100 * time.Millisecond)
		ch <- "total = 75000"
		fmt.Println("goroutine: sudah terkirim")
	}()

	fmt.Println("main: menunggu hasil")
	hasil := <-ch
	fmt.Println("main: dapat", hasil)
	time.Sleep(10 * time.Millisecond)
}
```

Output:

```
main: menunggu hasil
goroutine: menghitung total...
goroutine: sudah terkirim
main: dapat total = 75000
```

| Tulis | Artinya |
| --- | --- |
| `ch := make(chan string)` | buat channel yang membawa `string` |
| `ch <- nilai` | kirim nilai ke channel |
| `v := <-ch` | terima nilai dari channel |

Channel yang dibuat tanpa ukuran disebut **unbuffered**. Pengirim dan penerima harus **bertemu**: `<-ch` di `main` menunggu sampai ada yang mengirim, dan `ch <-` menunggu sampai ada yang menerima. Karena itu `main` tidak perlu `WaitGroup` di sini: ia otomatis menunggu hasilnya. Dua baris terakhir bisa tertukar urutannya, karena setelah serah terima, kedua goroutine jalan bersamaan.

```anim
{
  "title": "Channel unbuffered: main menunggu sampai goroutine mengirim",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "g", "label": "goroutine"}
  ],
  "edges": [
    {"from": "main", "to": "g", "label": "`go func()`"},
    {"from": "main", "to": "main", "label": "`<-ch` menunggu"},
    {"from": "g", "to": "g", "label": "hitung 100 ms"},
    {"from": "g", "to": "main", "label": "`ch <- total`"},
    {"id": "got", "from": "main", "to": "main", "label": "dapat total"}
  ],
  "steps": [
    {"nodes": ["g"], "edges": ["main>g"], "text": "`main` menjalankan goroutine lalu langsung lanjut."},
    {"nodes": ["main"], "edges": ["main>main"], "text": "`hasil := <-ch`: belum ada yang mengirim, jadi `main` berhenti dan menunggu."},
    {"nodes": ["g"], "edges": ["g>g"], "text": "Goroutine menghitung selama 100 ms."},
    {"nodes": ["g", "main"], "edges": ["g>main"], "token": {"edge": "g>main", "label": "75000"}, "text": "`ch <- \"total = 75000\"`: pengirim dan penerima bertemu, nilainya berpindah."},
    {"nodes": ["main"], "edges": ["got"], "text": "`main` lanjut dan mencetak main: dapat total = 75000."}
  ]
}
```

### Buffered channel: antrian dengan kapasitas

```go
antrian := make(chan string, 2)
antrian <- "pesanan 1"
antrian <- "pesanan 2"
fmt.Println(len(antrian), cap(antrian))

fmt.Println(<-antrian)
fmt.Println(<-antrian)
```

Output:

```
2 2
pesanan 1
pesanan 2
```

- `make(chan string, 2)` membuat channel dengan **buffer** 2 tempat. Mengirim tidak menunggu selama buffer belum penuh.
- Isi keluar sesuai urutan masuk (antrian, FIFO).
- Kalau buffer penuh, pengirim menunggu; kalau kosong, penerima menunggu.

### Deadlock

Mengirim ke channel unbuffered tanpa ada yang menerima membuat program macet selamanya. Go mendeteksinya kalau **semua** goroutine macet:

```go
ch := make(chan int)
ch <- 1
fmt.Println(<-ch)
```

```
fatal error: all goroutines are asleep - deadlock!

goroutine 1 [chan send]:
```

`ch <- 1` menunggu penerima, tapi penerimanya (`<-ch`) ada di baris berikutnya di goroutine yang sama, jadi tidak pernah dijalankan.

### `close` dan `range` pada channel

**Kegunaan:** pengirim memberi tahu "tidak ada data lagi", supaya penerima tahu kapan berhenti.

```go
ch := make(chan int)
go func() {
	for i := 1; i <= 3; i++ {
		ch <- i * 10
	}
	close(ch)
}()

for v := range ch {
	fmt.Println("terima", v)
}

v, ok := <-ch
fmt.Println(v, ok)
```

Output:

```
terima 10
terima 20
terima 30
0 false
```

- `close(ch)` menutup channel. Hanya **pengirim** yang menutup.
- `for v := range ch` menerima terus sampai channel ditutup.
- Menerima dari channel yang sudah ditutup langsung mengembalikan nilai nol dan `ok = false`.

## Worker pool

**Kegunaan:** memproses banyak pekerjaan (resize gambar, kirim notifikasi, import CSV) dengan jumlah goroutine yang dibatasi, supaya server atau database tidak kewalahan.

```go
func main() {
	jobs := make(chan int)
	results := make(chan int)

	var wg sync.WaitGroup
	for w := 1; w <= 3; w++ {
		wg.Go(func() {
			for id := range jobs {
				results <- id * id
			}
		})
	}

	go func() {
		for id := 1; id <= 5; id++ {
			jobs <- id
		}
		close(jobs)
	}()

	go func() {
		wg.Wait()
		close(results)
	}()

	total := 0
	for r := range results {
		total += r
	}
	fmt.Println("total:", total)
}
```

Output:

```
total: 55
```

```anim
{
  "title": "Worker pool: 5 pekerjaan dibagi ke 3 worker lewat channel",
  "layout": "flow",
  "nodes": [
    {"id": "prod", "label": "pengirim", "sub": "kirim id 1 sampai 5"},
    {"id": "jobs", "label": "`jobs`", "sub": "channel"},
    {"id": "w", "label": "3 worker", "sub": "`id * id`"},
    {"id": "res", "label": "`results`", "sub": "channel"},
    {"id": "main", "label": "`main`", "sub": "jumlahkan"}
  ],
  "edges": [
    {"from": "prod", "to": "jobs"},
    {"from": "jobs", "to": "w"},
    {"from": "w", "to": "res"},
    {"from": "res", "to": "main"}
  ],
  "steps": [
    {"nodes": ["w"], "text": "Tiga worker dijalankan dengan `wg.Go`. Masing-masing menunggu di `for id := range jobs`."},
    {"nodes": ["prod", "jobs"], "edges": ["prod>jobs"], "token": {"edge": "prod>jobs", "label": "id"}, "text": "Pengirim memasukkan id 1 sampai 5 ke `jobs`, lalu `close(jobs)`."},
    {"nodes": ["jobs", "w"], "edges": ["jobs>w"], "token": {"edge": "jobs>w", "label": "id"}, "text": "Setiap id diambil oleh worker mana pun yang sedang kosong."},
    {"nodes": ["w", "res"], "edges": ["w>res"], "token": {"edge": "w>res", "label": "id²"}, "text": "Worker mengirim `id * id` ke `results`."},
    {"nodes": ["res", "main"], "edges": ["res>main"], "token": {"edge": "res>main", "label": "id²"}, "text": "`main` menjumlahkan hasilnya: 1 + 4 + 9 + 16 + 25."},
    {"nodes": ["main"], "text": "Setelah semua worker selesai, `wg.Wait()` lalu `close(results)` membuat loop `main` berhenti dan mencetak total: 55."}
  ]
}
```

Urutan pentingnya:

1. `jobs` ditutup pengirim setelah semua pekerjaan dikirim, supaya worker berhenti.
2. `results` ditutup setelah **semua worker** selesai (`wg.Wait()`), supaya `main` berhenti menerima.
3. Penutupan `results` dijalankan di goroutine sendiri, karena `main` sedang sibuk menerima.

## `select`: menunggu beberapa channel sekaligus

**Kegunaan:** memberi batas waktu ("tunggu API maksimal 200 ms"), berhenti saat ada sinyal batal, atau mencoba mengirim tanpa menunggu.

```go
func panggilAPI(lama time.Duration) chan string {
	ch := make(chan string, 1)
	go func() {
		time.Sleep(lama)
		ch <- "data dari API"
	}()
	return ch
}

func main() {
	for _, lama := range []time.Duration{50 * time.Millisecond, 300 * time.Millisecond} {
		select {
		case hasil := <-panggilAPI(lama):
			fmt.Println("dapat:", hasil)
		case <-time.After(200 * time.Millisecond):
			fmt.Println("timeout, API terlalu lama")
		}
	}
}
```

Output:

```
dapat: data dari API
timeout, API terlalu lama
```

- `select` menunggu beberapa `case` sekaligus, lalu menjalankan **yang pertama siap**.
- `time.After(d)` adalah channel yang mengirim satu nilai setelah waktu `d`.
- API 50 ms menang melawan batas 200 ms. API 300 ms kalah, jadi `case` timeout yang dijalankan.
- Channel di `panggilAPI` diberi buffer 1, supaya goroutine yang terlambat tetap bisa mengirim lalu selesai, walaupun tidak ada lagi yang menerima.

```anim
{
  "title": "select dengan API 300 ms dan batas waktu 200 ms: timer menang",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`select`"},
    {"id": "api", "label": "API", "sub": "300 ms"},
    {"id": "timer", "label": "`time.After`", "sub": "200 ms"}
  ],
  "edges": [
    {"from": "main", "to": "api", "label": "tunggu"},
    {"from": "main", "to": "timer", "label": "tunggu"},
    {"from": "timer", "to": "main", "label": "200 ms", "dashed": true},
    {"id": "late", "from": "api", "to": "api", "label": "selesai di 300 ms"}
  ],
  "steps": [
    {"nodes": ["main", "api", "timer"], "edges": ["main>api", "main>timer"], "text": "`select` menunggu dua `case` sekaligus: hasil API dan `time.After(200ms)`."},
    {"nodes": ["timer"], "edges": ["timer>main"], "token": {"edge": "timer>main", "label": "waktu"}, "text": "Di 200 ms, timer siap lebih dulu."},
    {"nodes": ["main"], "text": "`case` timeout dijalankan: timeout, API terlalu lama. `select` selesai."},
    {"nodes": ["api"], "edges": ["late"], "text": "API baru selesai di 300 ms dan mengirim ke buffer channel-nya, tapi tidak ada lagi yang menunggu."}
  ]
}
```

### `select` dengan `default`: jangan menunggu

```go
notif := make(chan string, 1)

for i := 1; i <= 2; i++ {
	select {
	case notif <- fmt.Sprintf("notif %d", i):
		fmt.Println("masuk antrian:", i)
	default:
		fmt.Println("antrian penuh, notif", i, "dibuang")
	}
}

select {
case n := <-notif:
	fmt.Println("diproses:", n)
default:
	fmt.Println("tidak ada notif")
}
```

Output:

```
masuk antrian: 1
antrian penuh, notif 2 dibuang
diproses: notif 1
```

Kalau tidak ada `case` yang siap, `default` langsung dijalankan. Gunanya untuk "kirim kalau bisa, kalau tidak, lewati", supaya program tidak macet.

Di halaman berikutnya, `select` dipakai bersama `ctx.Done()` untuk berhenti saat request dibatalkan: [Context](#dasar-go--context).

## Data race dan `sync.Mutex`

**Kegunaan:** beberapa goroutine yang mengubah data yang **sama** (penghitung views, cache di memori, saldo) harus bergantian, kalau tidak hasilnya rusak.

```go
func main() {
	views := 0
	var wg sync.WaitGroup
	for range 1000 {
		wg.Go(func() {
			views++
		})
	}
	wg.Wait()
	fmt.Println("views:", views)
}
```

Output dari tiga kali `go run .`:

```
views: 999
views: 999
views: 993
```

Seharusnya 1000. `views++` sebenarnya tiga langkah: baca, tambah, tulis. Dua goroutine bisa membaca angka yang sama, lalu sama-sama menulis angka yang sama, sehingga satu tambahan hilang. Ini disebut **data race**.

### Mendeteksi dengan `-race`

Go punya detektor bawaan. Jalankan dengan `-race`:

```bash
go run -race .
```

Potongan output (baris yang mirip dihilangkan):

```
==================
WARNING: DATA RACE
Read at 0x00c00011c028 by goroutine 11:
  main.main.func1()
      .../race/main.go:13 +0x2e
...
views: 806
Found 2 data race(s)
exit status 66
```

Detektor menunjuk baris yang bermasalah (`main.go:13`, yaitu `views++`). Jalankan tes dengan `go test -race ./...` secara rutin, karena data race sering tidak terlihat saat dicoba sekali-dua kali.

### Perbaikan: `sync.Mutex`

```go
type Counter struct {
	mu sync.Mutex
	n  int
}

func (c *Counter) Inc() {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.n++
}

func (c *Counter) Value() int {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.n
}

func main() {
	var c Counter
	var wg sync.WaitGroup
	for range 1000 {
		wg.Go(c.Inc)
	}
	wg.Wait()
	fmt.Println("views:", c.Value())
}
```

Output (juga dengan `go run -race .`, tanpa peringatan):

```
views: 1000
```

- `mu.Lock()` mengunci: hanya satu goroutine yang boleh lewat. Yang lain menunggu sampai `mu.Unlock()`.
- `defer c.mu.Unlock()` memastikan kunci selalu dilepas, juga kalau fungsi keluar lebih awal.
- Mutex disimpan di dalam struct bersama data yang dijaganya, dan method-nya memakai **pointer receiver**. Menyalin struct berarti menyalin kuncinya juga, dan salinannya tidak lagi menjaga data yang sama.
- Pembacaan (`Value`) juga dikunci, karena membaca saat goroutine lain menulis juga termasuk data race.

| Pakai | Kalau |
| --- | --- |
| channel | memindahkan data atau pekerjaan dari satu goroutine ke goroutine lain |
| `sync.Mutex` | beberapa goroutine membaca dan mengubah satu data bersama |
| `sync.WaitGroup` | hanya perlu menunggu sekumpulan goroutine selesai |

Di Gin, setiap request sudah berjalan di goroutine sendiri. Map atau variabel global yang diubah dari handler perlu mutex. Aturan khusus goroutine di dalam handler Gin ada di [Gin: Context, Goroutine & Timeout](#gin--context).

## Ringkasan

| Mau | Tulis |
| --- | --- |
| jalankan bersamaan | `go f()` |
| tunggu semua | `var wg sync.WaitGroup; wg.Go(f); wg.Wait()` |
| buat channel | `make(chan T)` atau `make(chan T, n)` |
| kirim / terima | `ch <- v` / `v := <-ch` |
| selesai mengirim | `close(ch)` lalu penerima `for v := range ch` |
| batas waktu | `select { case v := <-ch: ... case <-time.After(d): ... }` |
| jangan menunggu | `select { case ch <- v: ... default: ... }` |
| jaga data bersama | `mu.Lock(); defer mu.Unlock()` |
| cari data race | `go run -race .`, `go test -race ./...` |
