Bayangkan user membuka halaman produk, lalu menutup browser sebelum datanya selesai dimuat. Tanpa context, server tetap menunggu database sampai selesai, padahal hasilnya tidak dibutuhkan lagi. `context.Context` adalah cara Go membawa sinyal **"berhenti"** dan **batas waktu** dari satu fungsi ke fungsi lain, sampai ke query database.

## `context.Background()`: context kosong

**Kegunaan:** titik awal semua context, dipakai di `main`, di tes, dan di pekerjaan yang tidak berasal dari request.

```go
ctx := context.Background()
fmt.Println(ctx)
fmt.Println(ctx.Err())
_, ada := ctx.Deadline()
fmt.Println(ada)
```

Output:

```
context.Background
<nil>
false
```

`context.Background()` tidak pernah dibatalkan dan tidak punya batas waktu. Context lain dibuat **dari** context yang sudah ada, menjadi seperti pohon: kalau induknya dibatalkan, semua turunannya ikut batal.

Method yang paling sering dipakai:

| Method | Hasilnya |
| --- | --- |
| `ctx.Done()` | channel yang **ditutup** saat context batal atau waktunya habis |
| `ctx.Err()` | `nil` selama masih aktif; `context.Canceled` atau `context.DeadlineExceeded` setelah berhenti |
| `ctx.Deadline()` | batas waktunya, dan `true` kalau ada |
| `ctx.Value(key)` | nilai yang ditempel di context (lihat bawah) |

## `WithCancel`: membatalkan pekerjaan

**Kegunaan:** menghentikan goroutine yang sedang bekerja: worker saat server dimatikan, pencarian saat user sudah mendapat hasil dari sumber lain.

```go
func worker(ctx context.Context) {
	for i := 1; ; i++ {
		select {
		case <-ctx.Done():
			fmt.Println("worker: berhenti,", ctx.Err())
			return
		case <-time.After(30 * time.Millisecond):
			fmt.Println("worker: kerja ke", i)
		}
	}
}

func main() {
	ctx, cancel := context.WithCancel(context.Background())
	go worker(ctx)

	time.Sleep(100 * time.Millisecond)
	fmt.Println("main: cancel()")
	cancel()
	time.Sleep(20 * time.Millisecond)
	fmt.Println(ctx.Err())
}
```

Output:

```
worker: kerja ke 1
worker: kerja ke 2
worker: kerja ke 3
main: cancel()
worker: berhenti, context canceled
context canceled
```

- `context.WithCancel(induk)` mengembalikan context baru dan fungsi `cancel`.
- Memanggil `cancel()` menutup channel `ctx.Done()`.
- Worker memeriksa `ctx.Done()` di dalam `select` (lihat [Goroutine & Channel](#dasar-go--goroutine-channel)). Begitu ditutup, `case` itu siap dan worker berhenti.
- Context tidak menghentikan goroutine secara paksa. Goroutine harus **memeriksa** `ctx.Done()` sendiri.

```anim
{
  "title": "cancel() menutup ctx.Done(), lalu worker berhenti sendiri",
  "layout": "sequence",
  "nodes": [
    {"id": "main", "label": "`main`"},
    {"id": "ctx", "label": "`ctx`"},
    {"id": "w", "label": "worker"}
  ],
  "edges": [
    {"from": "main", "to": "w", "label": "`go worker(ctx)`"},
    {"from": "w", "to": "w", "label": "kerja 1, 2, 3"},
    {"from": "main", "to": "ctx", "label": "`cancel()`"},
    {"from": "ctx", "to": "w", "label": "`Done()` ditutup", "dashed": true},
    {"id": "stop", "from": "w", "to": "w", "label": "return"}
  ],
  "steps": [
    {"nodes": ["w"], "edges": ["main>w"], "token": {"edge": "main>w", "label": "ctx"}, "text": "`main` membuat context yang bisa dibatalkan dan mengirimnya ke worker."},
    {"nodes": ["w"], "edges": ["w>w"], "text": "Worker bekerja setiap 30 ms sambil terus melihat `ctx.Done()` di `select`."},
    {"nodes": ["main", "ctx"], "edges": ["main>ctx"], "token": {"edge": "main>ctx", "label": "cancel"}, "text": "Setelah 100 ms, `main` memanggil `cancel()`."},
    {"nodes": ["ctx", "w"], "edges": ["ctx>w"], "token": {"edge": "ctx>w", "label": "Done"}, "text": "Channel `ctx.Done()` ditutup, jadi `case <-ctx.Done()` di worker siap."},
    {"nodes": ["w"], "edges": ["stop"], "text": "Worker mencetak worker: berhenti, context canceled, lalu `return`."}
  ]
}
```

## `WithTimeout`: batas waktu

**Kegunaan:** query database atau panggilan API tidak boleh menggantung selamanya. Dengan batas waktu, request yang lambat dijawab dengan error, bukan membuat user menunggu tanpa akhir.

```go
func ambilData(ctx context.Context, lama time.Duration) (string, error) {
	select {
	case <-time.After(lama):
		return "data siap", nil
	case <-ctx.Done():
		return "", ctx.Err()
	}
}

func main() {
	for _, lama := range []time.Duration{50 * time.Millisecond, 300 * time.Millisecond} {
		ctx, cancel := context.WithTimeout(context.Background(), 200*time.Millisecond)
		mulai := time.Now()
		hasil, err := ambilData(ctx, lama)
		cancel()
		dur := time.Since(mulai).Round(50 * time.Millisecond)
		fmt.Printf("lama=%v hasil=%q err=%v selesai≈%v\n", lama, hasil, err, dur)
		fmt.Println("  timeout?", errors.Is(err, context.DeadlineExceeded))
	}
}
```

Output:

```
lama=50ms hasil="data siap" err=<nil> selesai≈50ms
  timeout? false
lama=300ms hasil="" err=context deadline exceeded selesai≈200ms
  timeout? true
```

- `context.WithTimeout(induk, 200*time.Millisecond)` membuat context yang otomatis batal setelah 200 ms.
- Pekerjaan 300 ms dihentikan di 200 ms, dan error-nya `context.DeadlineExceeded`.
- Kenali timeout dengan `errors.Is(err, context.DeadlineExceeded)`, karena biasanya error-nya sudah dibungkus (lihat [Error](#dasar-go--error)).
- `context.WithDeadline(induk, jam)` sama, tapi memakai jam tertentu, bukan durasi.

### Selalu panggil `cancel()`

`WithCancel`, `WithTimeout`, dan `WithDeadline` selalu mengembalikan `cancel`. Panggil walaupun pekerjaannya sudah selesai, supaya timer dan sumber dayanya dilepas. Cara paling aman: `defer cancel()` tepat di bawahnya. `go vet` menegur kalau `cancel` dibuang:

```go
ctx, _ := context.WithTimeout(context.Background(), time.Second)
```

Output `go vet`:

```
main.go:10:7: the cancel function returned by context.WithTimeout should be called, not discarded, to avoid a context leak
```

### `time.Sleep` tidak peduli context

```go
ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
defer cancel()

mulai := time.Now()
time.Sleep(300 * time.Millisecond)
fmt.Println("time.Sleep tidak peduli ctx:", time.Since(mulai).Round(100*time.Millisecond))
fmt.Println(ctx.Err())
```

Output:

```
time.Sleep tidak peduli ctx: 300ms
context deadline exceeded
```

Context hanya berguna kalau kodenya **memeriksa** `ctx`. Untuk menunggu yang bisa dibatalkan, pakai `select` dengan `time.After` dan `ctx.Done()`, seperti di `ambilData`. Library seperti GORM (`db.WithContext(ctx)`) dan go-redis (`rdb.Get(ctx, key)`) sudah memeriksanya untukmu.

## `ctx` selalu parameter pertama

**Kegunaan:** batas waktu dari handler sampai ke database tanpa variabel global. Setiap lapis cukup meneruskan `ctx` yang diterimanya.

Kebiasaan di seluruh ekosistem Go: fungsi yang bisa lama atau menyentuh jaringan menerima `ctx context.Context` sebagai **parameter pertama**, bernama `ctx`.

```go
func repoFind(ctx context.Context, id int) (string, error) {
	select {
	case <-time.After(500 * time.Millisecond):
		return "Kopi", nil
	case <-ctx.Done():
		return "", fmt.Errorf("repo find %d: %w", id, ctx.Err())
	}
}

func serviceGet(ctx context.Context, id int) (string, error) {
	name, err := repoFind(ctx, id)
	if err != nil {
		return "", fmt.Errorf("service get: %w", err)
	}
	return name, nil
}

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
	defer cancel()

	name, err := serviceGet(ctx, 1)
	fmt.Printf("%q %v\n", name, err)
}
```

Output:

```
"" service get: repo find 1: context deadline exceeded
```

```anim
{
  "title": "Satu ctx dengan batas 100 ms dioper sampai repository, error-nya naik lagi",
  "layout": "flow",
  "nodes": [
    {"id": "main", "label": "`main`", "sub": "`WithTimeout` 100 ms"},
    {"id": "svc", "label": "`serviceGet`", "sub": "oper `ctx`"},
    {"id": "repo", "label": "`repoFind`", "sub": "kerja 500 ms"}
  ],
  "edges": [
    {"from": "main", "to": "svc", "label": "ctx"},
    {"from": "svc", "to": "repo", "label": "ctx"},
    {"from": "repo", "to": "svc", "label": "err", "dashed": true},
    {"from": "svc", "to": "main", "label": "err", "dashed": true}
  ],
  "steps": [
    {"nodes": ["main"], "text": "`main` membuat `ctx` yang batal sendiri setelah 100 ms."},
    {"nodes": ["svc"], "edges": ["main>svc"], "token": {"edge": "main>svc", "label": "ctx"}, "text": "`serviceGet(ctx, 1)`: `ctx` dikirim sebagai parameter pertama."},
    {"nodes": ["repo"], "edges": ["svc>repo"], "token": {"edge": "svc>repo", "label": "ctx"}, "text": "Service meneruskan `ctx` yang sama ke repository, yang butuh 500 ms."},
    {"nodes": ["repo"], "text": "Di 100 ms, `ctx.Done()` ditutup. Repository berhenti menunggu dan membungkus `ctx.Err()`."},
    {"nodes": ["svc"], "edges": ["repo>svc"], "token": {"edge": "repo>svc", "label": "err"}, "text": "Error naik ke service dan dibungkus lagi: service get: …"},
    {"nodes": ["main"], "edges": ["svc>main"], "token": {"edge": "svc>main", "label": "err"}, "text": "`main` menerima error yang masih membungkus `context.DeadlineExceeded`, setelah 100 ms, bukan 500 ms."}
  ]
}
```

Aturannya:

- Parameter pertama, bernama `ctx`: `func FindByID(ctx context.Context, id int) (Product, error)`.
- Teruskan `ctx` yang kamu terima. Jangan membuat `context.Background()` baru di tengah jalan, karena itu memutus sinyal batal dari atas.
- Jangan menyimpan `ctx` di field struct. Kirim lewat parameter di setiap panggilan.
- Jangan mengirim `nil` sebagai context. Kalau belum ada, pakai `context.Background()`.

Di Gin, context request diambil dengan `c.Request.Context()`, lalu dioper ke service dan repository persis seperti ini. Middleware timeout membuat `WithTimeout` di awal request: [Gin: Context, Goroutine & Timeout](#gin--context).

## `WithValue`: menitipkan data kecil

**Kegunaan:** membawa data milik request, seperti request ID untuk log atau ID user yang sudah login, melewati banyak lapis tanpa menambah parameter di setiap fungsi.

```go
type ctxKey string

const requestIDKey ctxKey = "request_id"

func logInfo(ctx context.Context, msg string) {
	id, _ := ctx.Value(requestIDKey).(string)
	fmt.Printf("[%s] %s\n", id, msg)
}

func main() {
	ctx := context.WithValue(context.Background(), requestIDKey, "req-42")
	logInfo(ctx, "mencari produk")
	logInfo(context.Background(), "tanpa request id")
}
```

Output:

```
[req-42] mencari produk
[] tanpa request id
```

- `ctx.Value(key)` mengembalikan `any`, jadi perlu type assertion dengan `, ok` (lihat [Interface](#dasar-go--interface)). Kalau key tidak ada, hasilnya `nil` dan assertion mengembalikan `""`.
- Key memakai tipe sendiri (`ctxKey`), bukan `string` biasa, supaya tidak bertabrakan dengan key milik package lain.
- Hanya untuk data **milik request**. Dependensi seperti koneksi database dikirim lewat struct atau parameter, bukan lewat context.

## Ringkasan

| Mau | Tulis |
| --- | --- |
| context awal | `ctx := context.Background()` |
| bisa dibatalkan | `ctx, cancel := context.WithCancel(ctx); defer cancel()` |
| batas waktu | `ctx, cancel := context.WithTimeout(ctx, 2*time.Second); defer cancel()` |
| tunggu sambil cek batal | `select { case <-ctx.Done(): return ctx.Err(); case v := <-ch: ... }` |
| cek timeout | `errors.Is(err, context.DeadlineExceeded)` |
| cek dibatalkan | `errors.Is(err, context.Canceled)` |
| tanda tangan fungsi | `func F(ctx context.Context, ...) (..., error)` |
| titip data request | `context.WithValue(ctx, key, v)` lalu `ctx.Value(key).(T)` |

Halaman berikutnya: mengubah struct menjadi JSON dan sebaliknya dengan [JSON](#dasar-go--json).
