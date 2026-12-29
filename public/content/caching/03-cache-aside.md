Bab ini membuat cache-aside versi lengkap dengan go-redis v9, langkah demi langkah. Contohnya: menyimpan data produk di cache berdasarkan ID produk.

## Tiga kemungkinan hasil Get

Saat membaca dari cache, banyak orang mengira hasilnya cuma dua: ada atau tidak ada. Sebenarnya ada **tiga**. Bug yang paling sering terjadi adalah menganggap "miss" dan "error" sebagai hal yang sama.

| Hasil `Get` | Artinya | Yang dilakukan |
| --- | --- | --- |
| `err == nil` | **hit** | decode lalu kembalikan |
| `errors.Is(err, redis.Nil)` | **miss**, key tidak ada | ambil dari database, simpan ke cache |
| `err` lainnya | **Redis bermasalah** (mati, timeout) | catat di log, ambil dari database, **jangan gagalkan request** |

Contoh pemakaian dari tabel di atas:

```go
raw, err := rdb.Get(ctx, key).Bytes()
switch {
case err == nil:
	// hit: decode raw lalu kembalikan
case errors.Is(err, redis.Nil):
	// miss: ambil dari database, simpan ke cache
default:
	// err lainnya: Redis bermasalah, catat di log, ambil dari database
}
```

- **Hit**: data ada di cache.
- **Miss**: key-nya memang tidak ada. Ini normal, bukan error. go-redis menandainya dengan `redis.Nil`.
- **Error lain**: Redis-nya yang bermasalah, misalnya mati atau terlalu lama menjawab (timeout).

Untuk kasus ketiga, aplikasi tetap melayani user dari database. Sikap ini disebut **fail open**: kalau cache rusak, aplikasi tetap jalan, hanya lebih lambat. Ingat, cache itu hanya untuk mempercepat. Aplikasi tidak boleh ikut mati hanya karena cache mati.

## Alur baca lengkap

Kode di bawah menggabungkan ketiga kemungkinan tadi dalam satu fungsi `Get`. Urutannya: coba cache, kalau perlu ambil dari database, lalu simpan ke cache.

```go
type ProductCache struct {
	rdb *redis.Client
	db  *gorm.DB
}

func productKey(id int64) string {
	return fmt.Sprintf("shop:product:v1:%d", id)
}

func (c *ProductCache) Get(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	// 1. coba cache
	raw, err := c.rdb.Get(ctx, key).Bytes()
	switch {
	case err == nil:
		var p Product
		if err := json.Unmarshal(raw, &p); err == nil {
			return &p, nil // HIT
		}
		// gagal decode (format lama?): anggap miss
	case errors.Is(err, redis.Nil):
		// MISS: normal, lanjut ke database
	default:
		// Redis mati atau lambat: catat, tetap layani dari database
		log.Printf("cache get %s: %v", key, err)
	}

	// 2. ambil dari sumber kebenaran
	var p Product
	if err := c.db.WithContext(ctx).First(&p, id).Error; err != nil {
		return nil, err // error TIDAK di-cache
	}

	// 3. simpan untuk berikutnya; kalau gagal, user tidak perlu tahu
	if b, err := json.Marshal(p); err == nil {
		if err := c.rdb.Set(ctx, key, b, 30*time.Minute).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return &p, nil
}
```

Yang perlu diperhatikan:

- Kode memakai `Bytes()`, bukan `Result()`. Alasannya supaya data tidak perlu diubah ke `string` lalu diubah balik lagi.
- Error dari database dikembalikan ke pemanggil, **tidak pernah disimpan di cache**. Kalau ikut disimpan, gangguan database selama 1 detik akan terus ditampilkan ke semua orang selama 30 menit (sepanjang TTL). (Menyimpan "data tidak ditemukan" dengan sengaja adalah teknik lain yang berbeda, lihat bab Stampede, Penetration & Avalanche.)
- Kalau `Set` gagal, cukup dicatat di log. User sudah mendapat data yang benar dari database.

## Alur tulis lengkap

Saat data diubah, salinan lama di cache harus dibuang. Urutannya penting: **ubah database dulu, baru hapus key di cache**.

```go
func (c *ProductCache) Update(ctx context.Context, p *Product) error {
	// 1. database dulu
	if err := c.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	// 2. baru hapus salinan lama
	if err := c.rdb.Del(ctx, productKey(p.ID)).Err(); err != nil {
		log.Printf("cache del: %v", err) // nanti diperbaiki oleh TTL
	}
	return nil
}
```

Kalau penulisan terjadi di dalam *transaction* (sekumpulan perubahan database yang harus berhasil semua atau batal semua), hapus key **setelah commit**. Commit adalah saat perubahan benar-benar disimpan. Bab Invalidasi menjelaskan kenapa urutan ini penting.

## Helper generic

Kalau ada banyak entity (produk, kategori, user, dll.), menulis tiga langkah yang sama berulang-ulang jadi melelahkan. Solusinya: satu fungsi *generic*, yaitu fungsi yang bisa dipakai untuk tipe data apa saja.

### Masalahnya: kode yang hampir kembar

Bayangkan kamu membuat fungsi cache untuk produk, lalu untuk daftar kategori. Alurnya sama persis: cek cache → kalau ada, `Unmarshal` → kalau tidak ada, ambil dari DB → `Marshal` → `Set`. Yang berbeda hanya ini:

| | Produk | Kategori |
| --- | --- | --- |
| tipe data | `*Product` | `[]Category` |
| cara ambil dari DB | `repo.FindByID(ctx, 42)` | `repo.FindAllCategories(ctx)` |
| key | `shop:product:v1:42` | `shop:categories:v1` |
| TTL | 30 menit | 1 jam |

Key dan TTL gampang, cukup dijadikan parameter biasa. Dua baris pertama yang butuh trik:

- **Tipe data yang berbeda** diselesaikan dengan *type parameter* `T`.
- **Cara ambil dari DB yang berbeda** diselesaikan dengan mengirim sebuah fungsi sebagai parameter, namanya `load`.

### Kodenya

Catatan: helper ini dibuat sebagai fungsi biasa, bukan method. Sampai Go 1.26, method tidak bisa punya type parameter sendiri. Mulai Go 1.27 sudah bisa, asalkan `go.mod` minimal `go 1.27`, tapi fungsi biasa tetap jalan di semua versi Go.

```go
func GetOrLoad[T any](
	ctx context.Context,
	rdb *redis.Client,
	key string,
	ttl time.Duration,
	load func(ctx context.Context) (T, error),
) (T, error) {
	raw, err := rdb.Get(ctx, key).Bytes()
	if err == nil {
		var v T
		if json.Unmarshal(raw, &v) == nil {
			return v, nil
		}
	} else if !errors.Is(err, redis.Nil) {
		log.Printf("cache get %s: %v", key, err)
	}

	v, err := load(ctx)
	if err != nil {
		return v, err
	}
	if b, err := json.Marshal(v); err == nil {
		if err := rdb.Set(ctx, key, b, ttl).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return v, nil
}
```

### `[T any]`: tipe yang diisi saat dipanggil

`T` adalah "tipe yang belum ditentukan". `any` artinya boleh tipe apa saja. Saat fungsi dipanggil, Go mengganti setiap `T` dengan tipe yang sebenarnya.

Kalau dipakai untuk produk, Go seolah-olah membaca fungsinya seperti ini:

```go
func GetOrLoad(..., load func(ctx context.Context) (*Product, error)) (*Product, error) {
	...
	var v *Product          // tadinya: var v T
	json.Unmarshal(raw, &v) // jadi Unmarshal tahu harus mengisi *Product
	...
}
```

Kalau dipakai untuk kategori, semua `T` jadi `[]Category`.

`T` diperlukan karena `json.Unmarshal` harus tahu bentuk datanya. Teks JSON dari Redis harus dimasukkan ke variabel dengan tipe yang benar, yaitu `var v T`.

### `load`: fungsi sebagai parameter

```go
load func(ctx context.Context) (T, error)
```

Artinya `load` adalah sebuah **fungsi**, bukan data. Fungsi ini menerima `ctx` dan mengembalikan `T` dan `error`. Isinya kamu tulis sendiri saat memanggil `GetOrLoad`, yaitu cara mengambil data dari DB.

`GetOrLoad` tidak tahu cara mengambil produk atau kategori. Ia hanya tahu **kapan** harus mengambil, yaitu saat cache kosong. Saat itu ia memanggil `load(ctx)`. Kalau cache-nya ada, `load` tidak dipanggil sama sekali.

### Cara memakainya

```go
product, err := GetOrLoad(ctx, rdb, productKey(42), 30*time.Minute,
	func(ctx context.Context) (*Product, error) {
		return repo.FindByID(ctx, 42)
	})

categories, err := GetOrLoad(ctx, rdb, "shop:categories:v1", time.Hour,
	func(ctx context.Context) ([]Category, error) {
		return repo.FindAllCategories(ctx)
	})
```

Arti tiap argumen di panggilan pertama:

| Argumen | Isinya |
| --- | --- |
| `ctx` | context |
| `rdb` | client Redis |
| `productKey(42)` | key: `"shop:product:v1:42"` |
| `30*time.Minute` | TTL |
| `func(ctx) (*Product, error) {...}` | `load`: cara ambil dari DB kalau cache kosong |

Kamu **tidak perlu menulis** `GetOrLoad[*Product](...)`. Go melihat bahwa `load` mengembalikan `*Product`, jadi Go menyimpulkan sendiri bahwa `T = *Product`. Hasilnya, `product` juga bertipe `*Product`, dan `categories` bertipe `[]Category`.

### Alur di dalam GetOrLoad

1. `rdb.Get(...).Bytes()` mencoba mengambil dari Redis.
2. Kalau **ada** (`err == nil`): siapkan wadah `var v T`, ubah JSON jadi `T` dengan `Unmarshal`, lalu langsung kembalikan. Database tidak disentuh.
3. Kalau errornya **bukan** `redis.Nil`, berarti Redis bermasalah. Cukup dicatat di log, lalu lanjut ke database.
4. Panggil `load(ctx)` untuk mengambil dari database.
5. Kalau `load` error, kembalikan errornya dan **jangan simpan apa pun** ke cache. Saat itu `v` berisi nilai kosong dari tipe `T` (`nil` untuk pointer dan slice), jadi pemanggil cukup mengecek `err` seperti biasa.
6. Kalau berhasil, ubah `v` jadi JSON dengan `Marshal`, simpan dengan `Set`, lalu kembalikan `v`.

```anim
{
  "title": "Alur di dalam GetOrLoad",
  "layout": "sequence",
  "nodes": [
    {"id": "gol", "label": "`GetOrLoad`"},
    {"id": "redis", "label": "Redis"},
    {"id": "load", "label": "`load(ctx)`", "sub": "database"}
  ],
  "edges": [
    {"from": "gol", "to": "redis", "label": "`Get`"},
    {"id": "hit", "from": "redis", "to": "gol", "label": "ada: JSON", "dashed": true},
    {"id": "miss", "from": "redis", "to": "gol", "label": "`redis.Nil`", "dashed": true},
    {"id": "err", "from": "redis", "to": "gol", "label": "error lain", "dashed": true},
    {"id": "log", "from": "gol", "to": "gol", "label": "catat di log"},
    {"from": "gol", "to": "load", "label": "panggil"},
    {"id": "lerr", "from": "load", "to": "gol", "label": "error", "dashed": true},
    {"id": "lok", "from": "load", "to": "gol", "label": "`v`", "dashed": true},
    {"id": "set", "from": "gol", "to": "redis", "label": "`Marshal` + `Set`"}
  ],
  "steps": [
    {"nodes": ["gol"], "edges": ["gol>redis"], "token": {"edge": "gol>redis", "label": "Get"}, "text": "`rdb.Get(...).Bytes()` mencoba mengambil dari Redis."},
    {"nodes": ["gol"], "edges": ["hit"], "token": {"edge": "hit", "label": "JSON"}, "text": "Kalau ada, JSON diubah jadi `T` dengan `Unmarshal` lalu langsung dikembalikan; database tidak disentuh."},
    {"nodes": ["gol"], "edges": ["miss"], "token": {"edge": "miss", "label": "redis.Nil"}, "text": "Kalau key tidak ada (`redis.Nil`), lanjut ke database."},
    {"nodes": ["gol"], "edges": ["err", "log"], "token": {"edge": "err", "label": "error"}, "text": "Kalau errornya bukan `redis.Nil`, Redis bermasalah: cukup dicatat di log, lalu lanjut ke database."},
    {"nodes": ["load"], "edges": ["gol>load"], "token": {"edge": "gol>load", "label": "ctx"}, "text": "`load(ctx)` dipanggil untuk mengambil dari database."},
    {"nodes": ["gol"], "edges": ["lerr"], "token": {"edge": "lerr", "label": "error"}, "text": "Kalau `load` error, errornya dikembalikan dan tidak ada yang disimpan ke cache."},
    {"nodes": ["gol"], "edges": ["lok"], "token": {"edge": "lok", "label": "v"}, "text": "Kalau berhasil, `load` mengembalikan `v`."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "`v` diubah jadi JSON dengan `Marshal`, disimpan dengan `Set`, lalu dikembalikan."}
  ]
}
```

### Hasil saat dijalankan

Program kecil di bawah memanggil `GetOrLoad` untuk produk dua kali, untuk kategori sekali, dan untuk produk yang tidak ada di DB. `load` di sini hanya pura-pura mengambil dari DB dan mencetak pesan supaya kelihatan kapan dipanggil.

```go
for i := 1; i <= 2; i++ {
	product, err := GetOrLoad(ctx, rdb, productKey(42), 30*time.Minute,
		func(ctx context.Context) (*Product, error) {
			fmt.Println("  load produk dari DB")
			return &Product{ID: 42, Name: "Kopi", Price: 25000}, nil
		})
	fmt.Printf("panggilan %d: %+v %v (tipe %T)\n", i, *product, err, product)
}

categories, err := GetOrLoad(ctx, rdb, "shop:categories:v1", time.Hour,
	func(ctx context.Context) ([]Category, error) {
		fmt.Println("  load kategori dari DB")
		return []Category{{1, "Minuman"}, {2, "Makanan"}}, nil
	})
fmt.Printf("kategori: %+v %v (tipe %T)\n", categories, err, categories)

p, err := GetOrLoad(ctx, rdb, productKey(99), time.Minute,
	func(ctx context.Context) (*Product, error) {
		return nil, errors.New("record not found")
	})
fmt.Println("id 99:", p, err)
n, _ := rdb.Exists(ctx, productKey(99)).Result()
fmt.Println("key id 99 ada di redis?", n)

s, _ := rdb.Get(ctx, productKey(42)).Result()
fmt.Println("isi redis:", s)
```

Output:

```
  load produk dari DB
panggilan 1: {ID:42 Name:Kopi Price:25000} <nil> (tipe *main.Product)
panggilan 2: {ID:42 Name:Kopi Price:25000} <nil> (tipe *main.Product)
  load kategori dari DB
kategori: [{ID:1 Name:Minuman} {ID:2 Name:Makanan}] <nil> (tipe []main.Category)
id 99: <nil> record not found
key id 99 ada di redis? 0
isi redis: {"id":42,"name":"Kopi","price":25000}
```

Yang terlihat dari output:

- **Panggilan 1** mencetak "load produk dari DB" karena cache masih kosong (miss).
- **Panggilan 2** tidak mencetak pesan itu, karena data sudah diambil dari Redis (hit). `load` tidak dipanggil.
- Fungsi yang sama dipakai untuk `*Product` dan `[]Category`, dan tipe hasilnya mengikuti `load` masing-masing.
- Untuk id 99, `load` error. Hasilnya `nil` dan errornya diteruskan, dan tidak ada key yang disimpan di Redis.
- Yang tersimpan di Redis adalah teks JSON hasil `Marshal`.

**Ringkasnya:** `GetOrLoad` adalah cetakan alur cache-aside. `T` mengisi tipe datanya, dan `load` mengisi cara ambil dari DB-nya. Alurnya cukup ditulis sekali, lalu bisa dipakai untuk entity apa saja.

## Timeout: cache yang lambat lebih buruk daripada tanpa cache

Bayangkan Redis macet 5 detik, dan setiap request menunggu Redis menjawab. Cache yang tujuannya mempercepat malah membuat aplikasi jadi lebih lambat.

Solusinya: beri batas waktu (*timeout*) yang pendek untuk setiap perintah Redis. Kalau lewat batas, anggap saja error dan ambil dari database.

```go
rdb := redis.NewClient(&redis.Options{
	Addr:                  "localhost:6379",
	DialTimeout:           2 * time.Second,
	ReadTimeout:           200 * time.Millisecond,
	WriteTimeout:          200 * time.Millisecond,
	ContextTimeoutEnabled: true, // ikuti juga deadline dari ctx
})
```

| Opsi | Artinya |
| --- | --- |
| `DialTimeout` | batas waktu saat membuka koneksi |
| `ReadTimeout` / `WriteTimeout` | batas waktu satu perintah |
| `ContextTimeoutEnabled` | tanpa `true`, go-redis v9 mengabaikan deadline dari `ctx` yang dikirim |

Jebakan di baris terakhir: tanpa `ContextTimeoutEnabled: true`, batas waktu yang kamu pasang di `ctx` diabaikan oleh go-redis v9.

Kalau opsi itu sudah aktif, kamu juga bisa memberi batas waktu yang lebih pendek untuk satu panggilan saja:

```go
cctx, cancel := context.WithTimeout(ctx, 50*time.Millisecond)
defer cancel()
raw, err := rdb.Get(cctx, key).Bytes() // timeout = "error" biasa → kembali ke DB
```

## Cara menyimpan nilai

Data yang disimpan di Redis bisa dalam beberapa format. Pilihan ini menentukan ukuran, kecepatan, dan kemudahan membacanya.

| Format | Kelebihan | Kekurangan | Kapan |
| --- | --- | --- | --- |
| JSON di String | sederhana, bisa dibaca di `redis-cli` | seluruh objek dibaca dan ditulis setiap kali | pilihan default |
| Hash (`HSet`) | baca atau ubah satu field (`HGet`, `HIncrBy`) | field harus datar; TTL berlaku untuk seluruh key | objek dengan counter atau field yang sering berubah |
| msgpack / protobuf | bisa lebih kecil dari JSON (lihat catatan di bawah tabel) | tidak bisa dibaca manusia | traffic sangat tinggi, nilai besar |

("Field harus datar" artinya tidak bisa ada objek di dalam objek.)

msgpack **tidak otomatis lebih kecil**. Dengan setelan default `vmihailenco/msgpack/v5`, satu `Product` (id, nama, harga) jadi 53 byte, sedangkan JSON-nya 52 byte. Untuk 100 produk: 4895 byte vs 4885 byte. Baru dengan `enc.UseCompactInts(true)` msgpack lebih kecil sekitar 25%: 39 byte untuk satu produk dan 3495 byte untuk 100 produk. Jadi kalau tujuannya menghemat memori, ukur dulu dengan data aslimu.

Contoh format Hash dari tabel di atas:

```go
key := "shop:product:v1:42"

// HSet: simpan tiap field produk sebagai field Hash
rdb.HSet(ctx, key, "name", "Kopi", "price", 25000, "views", 0)
rdb.Expire(ctx, key, 10*time.Minute) // TTL berlaku untuk seluruh key

// HGet dan HIncrBy: baca atau ubah satu field saja
rdb.HGet(ctx, key, "name").Val()        // "Kopi"
rdb.HIncrBy(ctx, key, "views", 1).Val() // 1
```

Apa pun formatnya, sertakan **versi** di nama key (`v1`). Kalau bentuk struct berubah, ganti jadi `v2`. Data lama dengan `v1` otomatis tidak dibaca lagi, jadi tidak ada error karena format lama. Penjelasannya ada di bab berikutnya.
