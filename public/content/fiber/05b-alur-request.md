Bab ini menjawab satu pertanyaan: **saat user memanggil API, apa yang terjadi dari handler sampai repository, dan di mana peran goroutine?** Penjelasannya pelan-pelan, dan setiap hasil berasal dari percobaan yang benar-benar dijalankan.

Semua hasil diukur dengan Fiber v2.52.9 (fasthttp v1.51.0) dan Go 1.26, memakai server sungguhan di `:8080` yang dipanggil dengan `curl`. Database dan Redis ditiru dengan `time.Sleep` dan `select`, jadi angkanya mudah dibaca. Semua potongan kode berasal dari satu program yang sama.

> **Sebelum mulai:** bab ini menyebut database dan Redis, tapi keduanya hanya ditiru dengan `time.Sleep`. Kamu belum perlu bisa memakainya. Cukup tahu bahwa database adalah tempat data disimpan permanen, dan Redis adalah tempat menyimpan data sementara yang cepat dibaca (cache). Cara memakainya ada di tahap 3 ([MySQL](#mysql--pengantar)) dan tahap 4 ([Redis](#redis--setup)).

## Kenapa perlu paham alurnya

**Kegunaan:**

- menulis handler yang aman, tanpa takut data user satu tertukar dengan user lain.
- paham kenapa satu query lambat tidak membuat API macet untuk semua orang.
- paham kenapa usecase dan repository selalu menerima `ctx` sebagai parameter pertama, dan kenapa di Fiber kita harus memasang batas waktunya sendiri.
- paham kenapa `c` tidak boleh dipakai di dalam `go func()`.

**Goroutine** adalah "pekerja" ringan di Go. Satu program bisa menjalankan banyak goroutine bersamaan. Supaya mudah, bayangkan server API sebagai restoran:

| Di restoran | Di server API |
| --- | --- |
| pelanggan datang dan memesan | user memanggil API (satu request) |
| satu pelayan melayani satu pelanggan dari awal sampai selesai | satu goroutine melayani satu request dari awal sampai selesai |
| pelayan menunggu masakan dari dapur | goroutine menunggu jawaban database atau Redis |
| selama satu pelayan menunggu, pelayan lain tetap bekerja | selama satu goroutine menunggu, goroutine lain tetap jalan |
| memanggil pelayan tambahan untuk tugas sampingan | `go func()` di dalam handler |
| kertas pesanan yang bisa dibatalkan | `ctx` (`c.UserContext()`) |

## Satu request = satu goroutine

**Kegunaan:** tahu bahwa kita **tidak perlu menulis `go`** supaya API bisa melayani banyak user sekaligus. Server sudah melakukannya untuk kita.

Fiber berjalan di atas fasthttp. fasthttp punya **kumpulan goroutine pekerja** (worker pool). Setiap ada koneksi masuk, satu pekerja yang sedang menganggur mengambilnya dan menjalankan router Fiber. Kalau tidak ada yang menganggur, pekerja baru dibuat. Selesai melayani, pekerja kembali ke kumpulan dan dipakai lagi untuk koneksi berikutnya, seperti pelayan yang kembali ke barisan setelah melayani satu meja.

Untuk melihatnya, kita butuh nomor goroutine. Go sengaja tidak menyediakan fungsi untuk ini, jadi kita ambil dari teks `runtime.Stack`:

```go
// gid membaca nomor goroutine. HANYA untuk belajar, jangan dipakai di kode produksi.
func gid() int {
	buf := make([]byte, 64)
	buf = buf[:runtime.Stack(buf, false)] // isinya: "goroutine 21 [running]: ..."
	buf = bytes.TrimPrefix(buf, []byte("goroutine "))
	n, _ := strconv.Atoi(string(buf[:bytes.IndexByte(buf, ' ')]))
	return n
}
```

> `gid()` hanya alat bantu belajar. Jangan dipakai di kode produksi, dan jangan membuat logika program yang bergantung pada nomor goroutine.

Handler percobaan:

```go
app.Get("/hello", func(c *fiber.Ctx) error {
	fmt.Printf("user %s dilayani goroutine #%d\n", c.Query("user"), gid())
	time.Sleep(50 * time.Millisecond) // pura-pura bekerja
	return c.SendString("halo " + c.Query("user"))
})
```

Tiga user memanggil bersamaan:

```bash
curl "localhost:8080/hello?user=A" & curl "localhost:8080/hello?user=B" & curl "localhost:8080/hello?user=C" & wait
```

| User | Dilayani goroutine |
| --- | --- |
| A | #34 |
| B | #5 |
| C | #6 |

Tiga user, tiga goroutine. Nomornya tidak berurutan, yang penting **berbeda**. Dua percobaan lain:

| Percobaan | Goroutine |
| --- | --- |
| 3 user lagi (D, E, F), masing-masing koneksi baru | #6, #5, #34 (pekerja yang **sama** dipakai lagi) |
| 3 request berurutan lewat **satu** koneksi (`curl` dengan 3 URL sekaligus, G, H, I) | #34, #34, #34 |

Baris pertama menunjukkan pekerja dipakai ulang: user D, E, F dilayani goroutine yang tadi melayani A, B, C. Baris kedua: satu koneksi (keep-alive) dilayani satu pekerja, dan request di koneksi itu diproses satu per satu (G selesai dulu, baru H). Jadi satu goroutine tetap hanya mengerjakan satu request pada satu waktu.

## Di dalam satu goroutine, semuanya berurutan

**Kegunaan:** membaca kode dari atas ke bawah dengan tenang. Middleware, handler, usecase, dan repository **bukan** goroutine terpisah. Mereka hanya fungsi biasa yang saling memanggil, seperti satu pelayan yang mencatat pesanan, pergi ke dapur, lalu mengantar makanan.

Program percobaannya (`gid()` sama seperti di atas):

```go
type Repository struct{}

func (Repository) Find(ctx context.Context, id string) (string, error) {
	fmt.Printf("repository  #%d  query DB id=%s\n", gid(), id)
	start := time.Now()
	select {
	case <-time.After(200 * time.Millisecond): // pura-pura query DB 200 ms
		fmt.Printf("repository  #%d  DB selesai setelah %v\n", gid(), time.Since(start).Round(time.Millisecond))
		return "produk-" + id, nil
	case <-ctx.Done(): // request dibatalkan atau waktunya habis
		fmt.Printf("repository  #%d  berhenti setelah %v: %v\n", gid(), time.Since(start).Round(time.Millisecond), ctx.Err())
		return "", ctx.Err()
	}
}

type Usecase struct{ repo Repository }

func (u Usecase) Get(ctx context.Context, id string) (string, error) {
	fmt.Printf("usecase     #%d  cek Redis id=%s\n", gid(), id)
	time.Sleep(2 * time.Millisecond) // pura-pura Redis 2 ms
	if id == "2" {
		return "produk-2 (cache)", nil // cache hit, tidak perlu ke DB
	}
	return u.repo.Find(ctx, id)
}

func main() {
	uc := Usecase{}
	app := fiber.New()

	app.Use(func(c *fiber.Ctx) error {
		fmt.Printf("middleware  #%d  %s\n", gid(), c.Path())
		return c.Next()
	})

	getProduct := func(c *fiber.Ctx) error {
		fmt.Printf("handler     #%d  id=%s\n", gid(), c.Params("id"))
		p, err := uc.Get(c.UserContext(), c.Params("id"))
		if err != nil {
			return c.Status(504).JSON(fiber.Map{"error": err.Error()})
		}
		fmt.Printf("handler     #%d  kirim JSON id=%s\n", gid(), c.Params("id"))
		return c.JSON(fiber.Map{"product": p})
	}
	app.Get("/products/:id", getProduct)

	log.Fatal(app.Listen(":8080"))
}
```

Hasil `curl localhost:8080/products/1`, log server:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  DB selesai setelah 209ms
handler     #34  kirim JSON id=1
```

Semua lapisan mencetak nomor yang sama: **#34**. Alurnya:

```anim
{
  "title": "Satu request di goroutine #34: dari client sampai database, lalu kembali",
  "layout": "flow",
  "dir": "col",
  "frame": {"label": "goroutine #34 (User A, GET /products/1)", "from": "mw", "to": "repo"},
  "nodes": [
    {"id": "client", "label": "client", "sub": "User A"},
    {"id": "mw", "label": "middleware"},
    {"id": "h", "label": "handler"},
    {"id": "uc", "label": "usecase", "sub": "cek Redis"},
    {"id": "repo", "label": "repository"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "client", "to": "mw", "label": "`GET /products/1`"},
    {"from": "mw", "to": "h", "label": "`c.Next()`"},
    {"from": "h", "to": "uc", "label": "`uc.Get(ctx, \"1\")`"},
    {"from": "uc", "to": "repo", "label": "`u.repo.Find(ctx, \"1\")`"},
    {"from": "repo", "to": "db", "label": "query"},
    {"from": "db", "to": "repo", "dashed": true},
    {"from": "repo", "to": "uc", "label": "`return`", "dashed": true},
    {"from": "uc", "to": "h", "label": "`return`", "dashed": true},
    {"from": "h", "to": "client", "label": "JSON", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "User A memanggil `GET /products/1`; satu goroutine pekerja fasthttp yang menganggur, #34, mengambilnya dan menjalankan router Fiber."},
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Middleware mencetak path, lalu `c.Next()` menjalankan handler."},
    {"nodes": ["h"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "ctx"}, "text": "Handler memanggil `uc.Get(ctx, \"1\")` dan menunggu hasilnya, seperti memanggil fungsi biasa."},
    {"nodes": ["uc"], "text": "Usecase mengecek Redis dulu (menunggu sebentar); produk 1 tidak ada di cache, jadi harus ke database."},
    {"nodes": ["uc"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "ctx"}, "text": "Usecase memanggil `u.repo.Find(ctx, \"1\")`, masih di goroutine #34 yang sama."},
    {"nodes": ["repo"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "query"}, "text": "Repository mengirim query ke database lalu menunggu sekitar 200 ms."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "hasil"}, "text": "Database selesai (di log: `DB selesai setelah 209ms`), hasilnya kembali ke repository."},
    {"nodes": ["repo"], "edges": ["repo>uc"], "token": {"edge": "repo>uc", "label": "hasil"}, "text": "Repository mengembalikan hasilnya ke usecase lewat `return`."},
    {"nodes": ["uc"], "edges": ["uc>h"], "token": {"edge": "uc>h", "label": "hasil"}, "text": "Usecase mengembalikan hasilnya ke handler lewat `return`."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Handler mengirim JSON ke User A; semua langkah tadi jalan di goroutine yang sama, #34."}
  ]
}
```

| Pertanyaan | Jawaban |
| --- | --- |
| Apakah usecase punya goroutine sendiri? | tidak, ia dipanggil handler di goroutine yang sama |
| Apakah handler menunggu repository selesai? | ya, seperti memanggil fungsi biasa |
| Bagaimana hasil DB sampai ke handler? | lewat `return`: repository ke usecase, usecase ke handler |

## Saat menunggu database, user lain tetap dilayani

**Kegunaan:** paham kenapa satu query lambat tidak membuat seluruh API macet. Saat goroutine A menunggu database, Go menjalankan goroutine lain.

Percobaan: user A meminta produk 1 (tidak ada di cache, harus ke DB 200 ms). Sekitar 5 ms kemudian, user B meminta produk 2 (ada di cache).

```bash
curl localhost:8080/products/1 & sleep 0.005; curl localhost:8080/products/2 & wait
```

Log server:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
middleware  #5  /products/2
handler     #5  id=2
usecase     #5  cek Redis id=2
handler     #5  kirim JSON id=2
repository  #34  DB selesai setelah 203ms
handler     #34  kirim JSON id=1
```

Urutan waktunya:

| Waktu | Goroutine #34 (User A) | Goroutine #5 (User B) |
| --- | --- | --- |
| 0 ms | masuk, cek Redis: tidak ada | |
| sekitar 2 ms | mulai query DB, **menunggu** | |
| sekitar 5 ms | masih menunggu DB | masuk, cek Redis: ada |
| sekitar 8 ms | masih menunggu DB | kirim JSON, **selesai** |
| sekitar 205 ms | DB menjawab, kirim JSON, selesai | |

```anim
{
  "title": "Goroutine #34 menunggu database, goroutine #5 tetap dilayani dan selesai lebih dulu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "goroutine #34", "sub": "User A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "goroutine #5", "sub": "User B"}
  ],
  "edges": [
    {"from": "a", "to": "a", "label": "cek Redis: tidak ada"},
    {"from": "a", "to": "db", "label": "query"},
    {"from": "b", "to": "b", "label": "cek Redis: ada"},
    {"id": "bdone", "from": "b", "to": "b", "label": "kirim JSON, selesai"},
    {"from": "db", "to": "a", "label": "hasil", "dashed": true},
    {"id": "adone", "from": "a", "to": "a", "label": "kirim JSON, selesai"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a>a"], "text": "0 ms: User A masuk di goroutine #34 dan mengecek Redis; produk 1 tidak ada."},
    {"nodes": ["a", "db"], "edges": ["a>db"], "token": {"edge": "a>db", "label": "query"}, "text": "Sekitar 2 ms: #34 mulai query DB, lalu menunggu."},
    {"nodes": ["b"], "edges": ["b>b"], "text": "Sekitar 5 ms: #34 masih menunggu DB; User B masuk di goroutine #5 dan mengecek Redis: produk 2 ada."},
    {"nodes": ["b"], "edges": ["bdone"], "text": "Sekitar 8 ms: #5 mengirim JSON dan selesai, walaupun #34 masih menunggu DB."},
    {"nodes": ["db", "a"], "edges": ["db>a"], "token": {"edge": "db>a", "label": "hasil"}, "text": "Sekitar 205 ms: DB menjawab #34."},
    {"nodes": ["a"], "edges": ["adone"], "text": "#34 mengirim JSON dan selesai; B tidak menunggu A."}
  ]
}
```

Waktu yang dirasakan client (`curl -w '%{time_total}'`):

| User | Data dari | Waktu total |
| --- | --- | --- |
| A | database | sekitar 200 ms |
| B | cache | sekitar 3 ms |

B tidak menunggu A. Percobaan kedua: tiga user meminta produk 1 bersamaan, jadi ketiganya harus ke DB.

| User | Waktu total |
| --- | --- |
| A | sekitar 200 ms |
| B | sekitar 200 ms |
| C | sekitar 200 ms |

Log server menunjukkan tiga goroutine (#34, #5, #6) yang menunggu DB bersamaan. Kalau server melayani satu per satu, user ketiga harus menunggu 600 ms. Karena tiap user punya goroutine sendiri, semuanya selesai sekitar 200 ms.

Ini bukan alasan membiarkan query lambat. Goroutine yang menunggu tetap sibuk sampai query selesai. Cara menghentikannya ada di bagian `ctx` di bawah.

## `go func()` = memanggil pelayan tambahan

**Kegunaan:** pekerjaan sampingan yang tidak perlu ditunggu user, misalnya mengirim email konfirmasi atau menulis audit log.

Goroutine request disediakan oleh server. `go func()` adalah goroutine **tambahan** yang kita buat sendiri:

```go
app.Get("/checkout", func(c *fiber.Ctx) error {
	email := utils.CopyString(c.Query("email")) // ambil dan salin selagi masih di handler
	fmt.Printf("handler     #%d  simpan order\n", gid())

	go func() { // goroutine tambahan
		fmt.Printf("go func()   #%d  mulai kirim email\n", gid())
		time.Sleep(100 * time.Millisecond) // pura-pura kirim email
		fmt.Printf("go func()   #%d  email terkirim ke %s\n", gid(), email)
	}()

	fmt.Printf("handler     #%d  selesai (return)\n", gid())
	return c.Status(202).JSON(fiber.Map{"status": "diterima"})
})
```

Hasil `curl "localhost:8080/checkout?email=a@x.com"`, log server:

```text
handler     #34  simpan order
handler     #34  selesai (return)
go func()   #36  mulai kirim email
go func()   #36  email terkirim ke a@x.com
```

| Yang diukur | Hasil |
| --- | --- |
| client menerima `202 {"status":"diterima"}` | sekitar 1 ms |
| nomor goroutine `go func()` | #36, berbeda dari goroutine request (#34) |
| email terkirim | sekitar 100 ms kemudian, **sesudah** handler selesai dan client sudah dapat jawaban |

Pelayan tambahan masih bekerja walaupun pelayan utama sudah selesai. Pelayan utama (#34) sudah kembali ke kumpulan dan bisa melayani request lain. Karena itu, di dalam `go func()`:

| Jangan pakai | Pakai |
| --- | --- |
| `c`, karena sesudah handler selesai `c` dipakai request lain | variabel biasa yang diambil sebelum `go` |
| string hasil `c.Query`, `c.Params`, `c.Get` apa adanya, karena isinya bisa ditimpa request berikutnya | salinannya: `utils.CopyString(...)` (seperti `email`) |
| `c.UserContext()` yang diberi middleware timeout, karena ia batal begitu handler selesai | `context.WithoutCancel(...)` lalu `context.WithTimeout` |
| `recover.New()` sebagai pelindung, karena ia hanya menjaga goroutine request | `defer recover()` sendiri |

Detail dan percobaannya ada di [Context, Goroutine & Timeout](#fiber--context).

## Kenapa `ctx` diteruskan ke semua lapisan

**Kegunaan:** menghentikan pekerjaan yang sudah tidak ada gunanya. Kalau query terlalu lama, query ke database ikut berhenti dan goroutine pekerja cepat bebas untuk user lain.

Di restoran, kertas pesanan dibawa pelayan sampai ke dapur. Kalau pesanan dicoret, dapur berhenti memasak. Kalau kertasnya tidak dibawa ke dapur, dapur tidak tahu dan terus memasak.

Di kode, `ctx` diambil di handler (`c.UserContext()`), diteruskan ke usecase, lalu ke repository. Repository memeriksanya lewat `ctx.Done()`:

```go
select {
case <-time.After(200 * time.Millisecond): // pura-pura query DB 200 ms
	return "produk-" + id, nil
case <-ctx.Done(): // request dibatalkan atau waktunya habis
	return "", ctx.Err()
}
```

Di kode asli, pemeriksaan ini dilakukan library, asalkan `ctx` dikirim: `db.WithContext(ctx)` di GORM, `rdb.Get(ctx, key)` di go-redis.

### Di Fiber, client pergi tidak membatalkan apa pun

Secara bawaan `c.UserContext()` adalah `context.Background()`, yang tidak pernah batal. Percobaan: `curl -m 0.05 localhost:8080/products/1`, yaitu client menyerah setelah 50 ms. Log server:

```text
middleware  #34  /products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  DB selesai setelah 202ms
handler     #34  kirim JSON id=1
```

| Sisi | Hasil |
| --- | --- |
| client (`curl`) | keluar dengan kode 28 (timeout) setelah 50 ms |
| repository | tetap menunggu DB sampai selesai (202 ms) |
| handler | tetap mengirim JSON, padahal tidak ada yang menerima |

Jadi di Fiber, sinyal "batal" harus kita buat sendiri, yaitu dengan **batas waktu**.

### Memasang batas waktu sendiri

Middleware ini membuat context dengan batas waktu, lalu memasangnya dengan `c.SetUserContext`. Handler, usecase, dan repository tidak perlu diubah karena mereka sudah meneruskan `c.UserContext()`:

```go
func Timeout(d time.Duration) fiber.Handler {
	return func(c *fiber.Ctx) error {
		ctx, cancel := context.WithTimeout(c.UserContext(), d)
		defer cancel()
		c.SetUserContext(ctx)
		return c.Next()
	}
}

app.Get("/t/products/:id", Timeout(100*time.Millisecond), getProduct)
```

Percobaan yang sama ke `/t/products/1` (client menyerah setelah 50 ms). Log server:

```text
middleware  #34  /t/products/1
handler     #34  id=1
usecase     #34  cek Redis id=1
repository  #34  query DB id=1
repository  #34  berhenti setelah 98ms: context deadline exceeded
```

| Percobaan | Hasil |
| --- | --- |
| `/products/1`, client pergi setelah 50 ms | repository jalan penuh, 202 ms |
| `/t/products/1`, client pergi setelah 50 ms | repository berhenti setelah 98 ms, `context deadline exceeded` |
| `/t/products/1`, client menunggu | `504 {"error":"context deadline exceeded"}` setelah sekitar 100 ms |

Repository berhenti di 98 ms, bukan 100 ms, karena waktunya mulai dihitung di middleware dan 2 ms sudah terpakai untuk cek Redis. Perhatikan juga baris kedua: repository berhenti karena **batas waktunya habis**, bukan karena client pergi.

Alur pembatalannya:

```anim
{
  "title": "Alur batas waktu: ctx 100 ms dari middleware sampai repository, lalu 504",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "mw", "label": "middleware Timeout", "sub": "batas 100 ms"},
    {"id": "h", "label": "handler"},
    {"id": "uc", "label": "usecase"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "mw", "to": "h", "label": "`c.SetUserContext(ctx)`"},
    {"from": "h", "to": "uc", "label": "ctx yang sama"},
    {"from": "uc", "to": "repo", "label": "ctx yang sama"},
    {"from": "repo", "to": "uc", "label": "err", "dashed": true},
    {"from": "uc", "to": "h", "label": "err", "dashed": true}
  ],
  "steps": [
    {"nodes": ["mw"], "text": "Middleware `Timeout` membuat `ctx` dengan batas 100 ms dan memasangnya lewat `c.SetUserContext(ctx)`."},
    {"nodes": ["h"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "ctx"}, "text": "Handler mengambilnya lewat `c.UserContext()`; handler, usecase, dan repository tidak perlu diubah."},
    {"nodes": ["uc"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "ctx"}, "text": "Handler meneruskan `ctx` yang sama ke usecase."},
    {"nodes": ["repo"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "ctx"}, "text": "Usecase meneruskannya ke repository, yang menunggu DB sambil memeriksa `ctx.Done()`."},
    {"nodes": ["repo"], "text": "100 ms lewat: `ctx.Done()` tertutup, dan repository berhenti setelah 98 ms dengan `context deadline exceeded`."},
    {"nodes": ["uc"], "edges": ["repo>uc"], "token": {"edge": "repo>uc", "label": "err"}, "text": "Repository mengembalikan error itu ke usecase."},
    {"nodes": ["h"], "edges": ["uc>h"], "token": {"edge": "uc>h", "label": "err"}, "text": "Usecase mengembalikannya ke handler."},
    {"nodes": ["h"], "text": "Handler membalas `504 {\"error\":\"context deadline exceeded\"}`, sekitar 100 ms setelah request masuk."}
  ]
}
```

Syaratnya dua: setiap lapisan meneruskan **`ctx` yang sama**, dan pemanggilan yang lambat memakainya. Fungsi yang memakai `time.Sleep` atau query tanpa context tidak ikut berhenti. Detailnya ada di [Context, Goroutine & Timeout](#fiber--context).

## Ringkasan

| Pertanyaan | Jawaban |
| --- | --- |
| Siapa yang menyediakan goroutine untuk request? | fasthttp (di bawah Fiber), otomatis, dari kumpulan goroutine pekerja yang dipakai ulang |
| Berapa goroutine untuk satu request? | satu, dari middleware sampai response terkirim |
| Apakah handler, usecase, dan repository goroutine terpisah? | tidak, mereka fungsi biasa yang dipanggil di goroutine yang sama |
| Apakah DB lambat membuat user lain menunggu? | tidak, goroutine lain tetap jalan (B selesai sekitar 3 ms walaupun A menunggu DB 200 ms) |
| Untuk apa `go func()`? | pekerjaan sampingan yang tidak ditunggu client; ia tetap jalan sesudah request selesai |
| Untuk apa `ctx`? | membawa batas waktu sampai repository supaya query ikut berhenti |
| Apakah client pergi membatalkan `ctx`? | tidak di Fiber; pasang batas waktu sendiri dengan `context.WithTimeout` + `c.SetUserContext` |

Selanjutnya: [Context, Goroutine & Timeout](#fiber--context) membahas tiga jenis context di Fiber, batas waktu per request, dan cara memakai `go func()` dengan aman.
