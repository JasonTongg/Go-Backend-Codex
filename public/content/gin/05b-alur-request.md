Bab ini menjawab satu pertanyaan: **saat user memanggil API, apa yang terjadi dari handler sampai repository, dan di mana peran goroutine?** Penjelasannya pelan-pelan, dan setiap hasil berasal dari percobaan yang benar-benar dijalankan.

Semua hasil diukur dengan Gin v1.12.0 dan Go 1.26, memakai server sungguhan di `:8080` yang dipanggil dengan `curl`. Database dan Redis ditiru dengan `time.Sleep` dan `select`, jadi angkanya mudah dibaca. Semua potongan kode berasal dari satu program yang sama.

> **Sebelum mulai:** bab ini menyebut database dan Redis, tapi keduanya hanya ditiru dengan `time.Sleep`. Kamu belum perlu bisa memakainya. Cukup tahu bahwa database adalah tempat data disimpan permanen, dan Redis adalah tempat menyimpan data sementara yang cepat dibaca (cache). Cara memakainya ada di tahap 3 ([MySQL](#mysql--pengantar)) dan tahap 4 ([Redis](#redis--setup)).

## Kenapa perlu paham alurnya

**Kegunaan:**

- menulis handler yang aman, tanpa takut data user satu tertukar dengan user lain.
- paham kenapa satu query lambat tidak membuat API macet untuk semua orang.
- paham kenapa usecase dan repository selalu menerima `ctx` sebagai parameter pertama.
- paham kenapa `c` tidak boleh dipakai di dalam `go func()`.

**Goroutine** adalah "pekerja" ringan di Go. Satu program bisa menjalankan banyak goroutine bersamaan. Supaya mudah, bayangkan server API sebagai restoran:

| Di restoran | Di server API |
| --- | --- |
| pelanggan datang dan memesan | user memanggil API (satu request) |
| satu pelayan melayani satu pelanggan dari awal sampai selesai | satu goroutine melayani satu request dari awal sampai selesai |
| pelayan menunggu masakan dari dapur | goroutine menunggu jawaban database atau Redis |
| selama satu pelayan menunggu, pelayan lain tetap bekerja | selama satu goroutine menunggu, goroutine lain tetap jalan |
| memanggil pelayan tambahan untuk tugas sampingan | `go func()` di dalam handler |
| kertas pesanan; kalau pelanggan pergi, pesanan dicoret | `ctx` (`c.Request.Context()`) |

## Satu request = satu goroutine

**Kegunaan:** tahu bahwa kita **tidak perlu menulis `go`** supaya API bisa melayani banyak user sekaligus. Server sudah melakukannya untuk kita.

Gin berjalan di atas `net/http`. Setiap ada koneksi baru, `net/http` membuat goroutine baru, lalu menjalankan router Gin di goroutine itu. Middleware dan handler kita jalan di dalam goroutine tersebut.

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
router.GET("/hello", func(c *gin.Context) {
	fmt.Printf("user %s dilayani goroutine #%d\n", c.Query("user"), gid())
	time.Sleep(50 * time.Millisecond) // pura-pura bekerja
	c.String(200, "halo "+c.Query("user"))
})
```

Tiga user memanggil bersamaan:

```bash
curl "localhost:8080/hello?user=A" & curl "localhost:8080/hello?user=B" & curl "localhost:8080/hello?user=C" & wait
```

| User | Dilayani goroutine |
| --- | --- |
| A | #10 |
| B | #8 |
| C | #9 |

Tiga user, tiga goroutine. Nomornya tidak berurutan, yang penting **berbeda**. Dua percobaan lain:

| Percobaan | Goroutine |
| --- | --- |
| 3 user lagi (D, E, F), masing-masing koneksi baru | #50, #52, #51 (goroutine baru) |
| 3 request berurutan lewat **satu** koneksi (`curl` dengan 3 URL sekaligus, G, H, I) | #19, #19, #19 |

Tepatnya, `net/http` membuat goroutine **per koneksi**. Koneksi yang dipakai ulang (keep-alive) dilayani goroutine yang sama, dan request di koneksi itu diproses satu per satu: G selesai dulu, baru H. Jadi satu goroutine tetap hanya mengerjakan satu request pada satu waktu.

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
	router := gin.New()

	router.Use(func(c *gin.Context) {
		fmt.Printf("middleware  #%d  %s\n", gid(), c.Request.URL.Path)
		c.Next()
	})

	router.GET("/products/:id", func(c *gin.Context) {
		fmt.Printf("handler     #%d  id=%s\n", gid(), c.Param("id"))
		p, err := uc.Get(c.Request.Context(), c.Param("id"))
		if err != nil {
			c.JSON(500, gin.H{"error": err.Error()})
			return
		}
		c.JSON(200, gin.H{"product": p})
		fmt.Printf("handler     #%d  JSON terkirim id=%s\n", gid(), c.Param("id"))
	})

	router.Run(":8080")
}
```

Hasil `curl localhost:8080/products/1`, log server:

```text
middleware  #23  /products/1
handler     #23  id=1
usecase     #23  cek Redis id=1
repository  #23  query DB id=1
repository  #23  DB selesai setelah 209ms
handler     #23  JSON terkirim id=1
```

Semua lapisan mencetak nomor yang sama: **#23**. Alurnya:

```anim
{
  "title": "Satu request di goroutine #23: dari client sampai database, lalu kembali",
  "layout": "flow",
  "dir": "col",
  "frame": {"label": "goroutine #23 (User A, GET /products/1)", "from": "mw", "to": "repo"},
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
    {"nodes": ["client"], "edges": ["client>mw"], "token": {"edge": "client>mw", "label": "request"}, "text": "User A memanggil `GET /products/1`; `net/http` membuat goroutine baru, #23, dan menjalankan router Gin di sana."},
    {"nodes": ["mw"], "edges": ["mw>h"], "token": {"edge": "mw>h", "label": "request"}, "text": "Middleware mencetak path, lalu `c.Next()` menjalankan handler."},
    {"nodes": ["h"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "ctx"}, "text": "Handler memanggil `uc.Get(ctx, \"1\")` dan menunggu hasilnya, seperti memanggil fungsi biasa."},
    {"nodes": ["uc"], "text": "Usecase mengecek Redis dulu (menunggu sebentar); produk 1 tidak ada di cache, jadi harus ke database."},
    {"nodes": ["uc"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "ctx"}, "text": "Usecase memanggil `u.repo.Find(ctx, \"1\")`, masih di goroutine #23 yang sama."},
    {"nodes": ["repo"], "edges": ["repo>db"], "token": {"edge": "repo>db", "label": "query"}, "text": "Repository mengirim query ke database lalu menunggu sekitar 200 ms."},
    {"nodes": ["db"], "edges": ["db>repo"], "token": {"edge": "db>repo", "label": "hasil"}, "text": "Database selesai (di log: `DB selesai setelah 209ms`), hasilnya kembali ke repository."},
    {"nodes": ["repo"], "edges": ["repo>uc"], "token": {"edge": "repo>uc", "label": "hasil"}, "text": "Repository mengembalikan hasilnya ke usecase lewat `return`."},
    {"nodes": ["uc"], "edges": ["uc>h"], "token": {"edge": "uc>h", "label": "hasil"}, "text": "Usecase mengembalikan hasilnya ke handler lewat `return`."},
    {"nodes": ["h", "client"], "edges": ["h>client"], "token": {"edge": "h>client", "label": "JSON"}, "text": "Handler mengirim JSON ke User A; semua langkah tadi jalan di goroutine yang sama, #23."}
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
middleware  #36  /products/1
handler     #36  id=1
usecase     #36  cek Redis id=1
repository  #36  query DB id=1
middleware  #38  /products/2
handler     #38  id=2
usecase     #38  cek Redis id=2
handler     #38  JSON terkirim id=2
repository  #36  DB selesai setelah 205ms
handler     #36  JSON terkirim id=1
```

Urutan waktunya:

| Waktu | Goroutine #36 (User A) | Goroutine #38 (User B) |
| --- | --- | --- |
| 0 ms | masuk, cek Redis: tidak ada | |
| sekitar 2 ms | mulai query DB, **menunggu** | |
| sekitar 5 ms | masih menunggu DB | masuk, cek Redis: ada |
| sekitar 8 ms | masih menunggu DB | kirim JSON, **selesai** |
| sekitar 205 ms | DB menjawab, kirim JSON, selesai | |

```anim
{
  "title": "Goroutine #36 menunggu database, goroutine #38 tetap dilayani dan selesai lebih dulu",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "goroutine #36", "sub": "User A"},
    {"id": "db", "label": "database"},
    {"id": "b", "label": "goroutine #38", "sub": "User B"}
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
    {"nodes": ["a"], "edges": ["a>a"], "text": "0 ms: User A masuk di goroutine #36 dan mengecek Redis; produk 1 tidak ada."},
    {"nodes": ["a", "db"], "edges": ["a>db"], "token": {"edge": "a>db", "label": "query"}, "text": "Sekitar 2 ms: #36 mulai query DB, lalu menunggu."},
    {"nodes": ["b"], "edges": ["b>b"], "text": "Sekitar 5 ms: #36 masih menunggu DB; User B masuk di goroutine #38 dan mengecek Redis: produk 2 ada."},
    {"nodes": ["b"], "edges": ["bdone"], "text": "Sekitar 8 ms: #38 mengirim JSON dan selesai, walaupun #36 masih menunggu DB."},
    {"nodes": ["db", "a"], "edges": ["db>a"], "token": {"edge": "db>a", "label": "hasil"}, "text": "Sekitar 205 ms: DB menjawab #36."},
    {"nodes": ["a"], "edges": ["adone"], "text": "#36 mengirim JSON dan selesai; B tidak menunggu A."}
  ]
}
```

Waktu yang dirasakan client (`curl -w '%{time_total}'`):

| User | Data dari | Waktu total |
| --- | --- | --- |
| A | database | sekitar 200 ms |
| B | cache | sekitar 3 ms |

B tidak menunggu A. Percobaan kedua: tiga user meminta produk 1 bersamaan, jadi ketiganya harus ke DB.

| User | Goroutine | Waktu total |
| --- | --- | --- |
| A | #13 | sekitar 200 ms |
| B | #14 | sekitar 200 ms |
| C | #16 | sekitar 200 ms |

Kalau server melayani satu per satu, user ketiga harus menunggu 600 ms. Karena tiap user punya goroutine sendiri, ketiganya menunggu DB **bersamaan** dan semuanya selesai sekitar 200 ms.

Ini bukan alasan membiarkan query lambat. Goroutine yang menunggu tetap ada sampai query selesai. Cara menghentikannya ada di bagian `ctx` di bawah.

## `go func()` = memanggil pelayan tambahan

**Kegunaan:** pekerjaan sampingan yang tidak perlu ditunggu user, misalnya mengirim email konfirmasi atau menulis audit log.

Goroutine request dibuat oleh server. `go func()` adalah goroutine **tambahan** yang kita buat sendiri:

```go
router.GET("/checkout", func(c *gin.Context) {
	email := c.Query("email") // ambil data selagi masih di handler
	fmt.Printf("handler     #%d  simpan order\n", gid())

	go func() { // goroutine tambahan
		fmt.Printf("go func()   #%d  mulai kirim email\n", gid())
		time.Sleep(100 * time.Millisecond) // pura-pura kirim email
		fmt.Printf("go func()   #%d  email terkirim ke %s\n", gid(), email)
	}()

	c.JSON(202, gin.H{"status": "diterima"})
	fmt.Printf("handler     #%d  selesai (return)\n", gid())
})
```

Hasil `curl "localhost:8080/checkout?email=a@x.com"`, log server:

```text
handler     #43  simpan order
handler     #43  selesai (return)
go func()   #45  mulai kirim email
go func()   #45  email terkirim ke a@x.com
```

| Yang diukur | Hasil |
| --- | --- |
| client menerima `202 {"status":"diterima"}` | kurang dari 1 ms |
| nomor goroutine `go func()` | #45, berbeda dari goroutine request (#43) |
| email terkirim | sekitar 100 ms kemudian, **sesudah** handler selesai dan client sudah dapat jawaban |

Pelayan tambahan masih bekerja walaupun pelayan utama sudah selesai. Karena itu, di dalam `go func()`:

| Jangan pakai | Pakai |
| --- | --- |
| `c`, karena sesudah handler selesai `c` dipakai request lain | variabel biasa yang diambil sebelum `go` (seperti `email`), atau `c.Copy()` |
| `c.Request.Context()`, karena ia batal begitu handler selesai | `context.WithoutCancel(...)` lalu `context.WithTimeout` |
| `gin.Recovery()` sebagai pelindung, karena ia hanya menjaga goroutine request | `defer recover()` sendiri |

Detail dan percobaannya ada di [Context, Goroutine & Timeout](#gin--context).

## Kenapa `ctx` diteruskan ke semua lapisan

**Kegunaan:** menghentikan pekerjaan yang sudah tidak ada gunanya. Kalau user menutup aplikasi atau koneksinya putus, query ke database ikut berhenti, sehingga goroutine cepat bebas.

Di restoran, kertas pesanan dibawa pelayan sampai ke dapur. Kalau pelanggan pergi, kertasnya dicoret dan dapur berhenti memasak. Kalau kertasnya tidak dibawa ke dapur, dapur tidak tahu dan terus memasak.

Di kode, `ctx` dibuat di handler (`c.Request.Context()`), diteruskan ke usecase, lalu ke repository. Repository memeriksanya lewat `ctx.Done()`:

```go
select {
case <-time.After(200 * time.Millisecond): // pura-pura query DB 200 ms
	return "produk-" + id, nil
case <-ctx.Done(): // request dibatalkan atau waktunya habis
	return "", ctx.Err()
}
```

Di kode asli, pemeriksaan ini dilakukan library, asalkan `ctx` dikirim: `db.WithContext(ctx)` di GORM, `rdb.Get(ctx, key)` di go-redis.

Percobaan: `curl -m 0.05 localhost:8080/products/1`, yaitu client menyerah setelah 50 ms. Log server:

```text
middleware  #41  /products/1
handler     #41  id=1
usecase     #41  cek Redis id=1
repository  #41  query DB id=1
repository  #41  berhenti setelah 50ms: context canceled
```

| Sisi | Hasil |
| --- | --- |
| client (`curl`) | keluar dengan kode 28 (timeout) setelah 50 ms |
| repository | berhenti setelah 50 ms dengan `context canceled`, tidak menunggu 200 ms |

Alur pembatalannya:

```anim
{
  "title": "Alur pembatalan: client pergi, lalu ctx yang sama batal sampai repository",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "client", "label": "client", "sub": "`curl -m 0.05`"},
    {"id": "net", "label": "net/http"},
    {"id": "h", "label": "handler"},
    {"id": "uc", "label": "usecase"},
    {"id": "repo", "label": "repository"}
  ],
  "edges": [
    {"from": "client", "to": "net", "label": "pergi (50 ms)"},
    {"from": "net", "to": "h", "label": "`c.Request.Context()`"},
    {"from": "h", "to": "uc", "label": "ctx yang sama"},
    {"from": "uc", "to": "repo", "label": "ctx yang sama"}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>net"], "token": {"edge": "client>net", "label": "pergi"}, "text": "Client menyerah setelah 50 ms dan pergi."},
    {"nodes": ["net", "h"], "edges": ["net>h"], "token": {"edge": "net>h", "label": "cancel"}, "text": "`net/http` membatalkan `c.Request.Context()`."},
    {"nodes": ["uc"], "edges": ["h>uc"], "token": {"edge": "h>uc", "label": "cancel"}, "text": "Handler sudah meneruskan `ctx` yang sama ke usecase, jadi usecase ikut melihat pembatalannya."},
    {"nodes": ["repo"], "edges": ["uc>repo"], "token": {"edge": "uc>repo", "label": "cancel"}, "text": "Usecase meneruskan `ctx` yang sama ke repository."},
    {"nodes": ["repo"], "text": "Di repository, `ctx.Done()` tertutup, jadi ia berhenti setelah 50 ms dengan `context canceled`, tidak menunggu 200 ms."}
  ]
}
```

Syaratnya dua: setiap lapisan meneruskan **`ctx` yang sama**, dan pemanggilan yang lambat memakainya. Fungsi yang memakai `time.Sleep` atau query tanpa context tidak ikut berhenti. `ctx` yang sama juga membawa batas waktu per request kalau kita memasang middleware timeout. Keduanya dibahas dengan percobaan di [Context, Goroutine & Timeout](#gin--context).

## Ringkasan

| Pertanyaan | Jawaban |
| --- | --- |
| Siapa yang membuat goroutine untuk request? | `net/http` (di bawah Gin), otomatis, satu goroutine untuk tiap koneksi |
| Berapa goroutine untuk satu request? | satu, dari middleware sampai response terkirim |
| Apakah handler, usecase, dan repository goroutine terpisah? | tidak, mereka fungsi biasa yang dipanggil di goroutine yang sama |
| Apakah DB lambat membuat user lain menunggu? | tidak, goroutine lain tetap jalan (B selesai sekitar 3 ms walaupun A menunggu DB 200 ms) |
| Untuk apa `go func()`? | pekerjaan sampingan yang tidak ditunggu client; ia tetap jalan sesudah request selesai |
| Untuk apa `ctx`? | sinyal "batal" dan batas waktu, diteruskan sampai repository supaya query ikut berhenti |

Selanjutnya: [Context, Goroutine & Timeout](#gin--context) membahas cara memberi batas waktu per request dan memakai `go func()` dengan aman (`c.Copy()`, `context.WithoutCancel`).
