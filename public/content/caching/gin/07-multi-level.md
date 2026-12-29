Cache bisa disusun **berlapis**, seperti beberapa lapis penyaring. Request dicek di lapisan pertama dulu. Kalau datanya tidak ada, baru lanjut ke lapisan berikutnya. Request berhenti di lapisan pertama yang punya datanya.

Aturannya: lapisan yang lebih depan lebih cepat, tapi lebih sedikit dibagi (hanya dipakai oleh satu browser atau satu instance aplikasi).

| Urutan | Lapisan | Keterangan |
| --- | --- | --- |
| 1 | Browser / CDN | diatur lewat header HTTP |
| 2 | L1: memori proses | ~100 ns, per instance |
| 3 | L2: Redis | ~0,5 ms, dibagi antar instance |
| 4 | Database | sumber kebenaran |

Permintaan dicek mulai dari lapisan 1. Kalau **miss**, lanjut ke lapisan berikutnya, sampai ke database.

| Lapisan | Kecepatan | Dibagi antar instance | Bertahan saat restart | Invalidasi |
| --- | --- | --- | --- | --- |
| Browser / CDN | request tidak sampai ke server sama sekali | — | ya | sulit: tunggu `max-age` atau purge CDN |
| L1: memori di proses Go | ~100 ns | **tidak**, tiap instance punya salinan sendiri | tidak | harus memberi tahu semua instance |
| L2: Redis | ~0,2–1 ms | ya | tergantung persistence | satu `Del` |
| Database | 1 ms – detik | ya | ya | — |

Istilah:

- **L1 / L2**: lapisan 1 dan lapisan 2 (*level 1, level 2*).
- **Instance**: satu salinan aplikasi yang sedang jalan. Aplikasi besar biasanya jalan di beberapa instance sekaligus.
- **CDN**: jaringan server di banyak lokasi yang menyimpan salinan response, dekat dengan user.
- **Purge**: perintah untuk menghapus isi cache CDN.

## Kapan menambah cache L1 (lokal)

Cache L1 disimpan di memori aplikasi Go itu sendiri, jadi tidak perlu lewat jaringan sama sekali. Ini cocok untuk:

- Key yang **sangat panas** (sangat sering dibaca): pengaturan, feature flag, pohon kategori, homepage.
- Nilai yang **kecil** dan **jarang berubah**.
- Data yang boleh berbeda beberapa detik antar instance.

Buat TTL L1 **pendek** (5–60 detik). Alasannya: dengan 10 instance, ada 10 salinan terpisah, dan masing-masing bisa ketinggalan dengan cara yang berbeda.

## Cache lokal sederhana

Kode berikut adalah cache di memori yang paling sederhana: sebuah `map` yang dijaga `sync.RWMutex` (kunci supaya aman dipakai banyak goroutine sekaligus), dan setiap entry punya waktu kadaluarsa.

```go
type entry struct {
	val     []byte
	expires time.Time
}

type LocalCache struct {
	mu   sync.RWMutex
	data map[string]entry
}

func NewLocalCache() *LocalCache {
	return &LocalCache{data: map[string]entry{}}
}

func (c *LocalCache) Get(key string) ([]byte, bool) {
	c.mu.RLock()
	e, ok := c.data[key]
	c.mu.RUnlock()
	if !ok || time.Now().After(e.expires) {
		return nil, false
	}
	return e.val, true
}

func (c *LocalCache) Set(key string, val []byte, ttl time.Duration) {
	c.mu.Lock()
	c.data[key] = entry{val: val, expires: time.Now().Add(ttl)}
	c.mu.Unlock()
}

func (c *LocalCache) Delete(key string) {
	c.mu.Lock()
	delete(c.data, key)
	c.mu.Unlock()
}
```

**Peringatan:** kode ini hanya untuk belajar. Cache ini **tidak punya batas ukuran**, dan entry yang sudah kadaluarsa tidak pernah dibuang dari `map`. Akibatnya memori terus bertambah.

Di production, pakai library yang punya batas ukuran dan *eviction* (membuang entry lama otomatis saat penuh). Contohnya: `hashicorp/golang-lru/v2` (package `expirable`), `dgraph-io/ristretto`, atau `maypok86/otter`.

## Membaca melewati dua lapisan

Fungsi ini menggabungkan L1 dan L2. Urutannya: cek memori lokal, lalu Redis, lalu database.

```go
type TwoLevel struct {
	local *LocalCache
	rdb   *redis.Client
}

func (c *TwoLevel) Get(ctx context.Context, key string,
	load func(context.Context) ([]byte, error)) ([]byte, error) {

	if v, ok := c.local.Get(key); ok {
		return v, nil // hit L1: tanpa jaringan sama sekali
	}
	if v, err := c.rdb.Get(ctx, key).Bytes(); err == nil {
		c.local.Set(key, v, 30*time.Second)
		return v, nil // hit L2: isi L1 untuk baca berikutnya
	}
	// miss di keduanya (atau Redis error): ambil dari sumber
	v, err := load(ctx)
	if err != nil {
		return nil, err
	}
	c.rdb.Set(ctx, key, v, 30*time.Minute)
	c.local.Set(key, v, 30*time.Second)
	return v, nil
}
```

Alurnya:

1. Ada di L1? Langsung kembalikan, tanpa jaringan sama sekali.
2. Ada di L2 (Redis)? Simpan juga ke L1 untuk baca berikutnya, lalu kembalikan.
3. Tidak ada di keduanya (atau Redis error)? Ambil dari database, simpan ke L2 dan L1.

```anim
{
  "title": "Baca lewat dua lapisan: L1, lalu Redis, lalu database",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "l1", "label": "L1", "sub": "memori"},
    {"id": "l2", "label": "L2", "sub": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "app", "to": "l1", "label": "cek"},
    {"id": "l1hit", "from": "l1", "to": "app", "label": "hit", "dashed": true},
    {"from": "app", "to": "l2", "label": "`GET`"},
    {"id": "l2hit", "from": "l2", "to": "app", "label": "hit", "dashed": true},
    {"id": "fill1", "from": "app", "to": "l1", "label": "simpan 30 dtk"},
    {"from": "app", "to": "db", "label": "`load`"},
    {"from": "db", "to": "app", "label": "data", "dashed": true},
    {"id": "fill2", "from": "app", "to": "l2", "label": "simpan 30 mnt"},
    {"id": "fill3", "from": "app", "to": "l1", "label": "simpan 30 dtk"}
  ],
  "steps": [
    {"nodes": ["app", "l1"], "edges": ["app>l1", "l1hit"], "token": {"edge": "l1hit", "label": "hit"}, "text": "Ada di L1? Langsung kembalikan, tanpa jaringan sama sekali."},
    {"nodes": ["l2"], "edges": ["app>l2"], "token": {"edge": "app>l2", "label": "GET"}, "text": "Tidak ada di L1: aplikasi bertanya ke L2 (Redis)."},
    {"nodes": ["app", "l1"], "edges": ["l2hit", "fill1"], "token": {"edge": "fill1", "label": "30 dtk"}, "text": "Ada di L2? Simpan juga ke L1 untuk baca berikutnya, lalu kembalikan."},
    {"nodes": ["db"], "edges": ["app>db", "db>app"], "token": {"edge": "db>app", "label": "data"}, "text": "Tidak ada di keduanya (atau Redis error)? Ambil dari database."},
    {"nodes": ["l1", "l2"], "edges": ["fill2", "fill3"], "token": {"edge": "fill2", "label": "30 mnt"}, "text": "Simpan ke L2 selama 30 menit dan ke L1 selama 30 detik."},
    {"nodes": ["l1"], "text": "TTL L1 jauh lebih pendek, karena memori tiap instance tidak bisa melihat perubahan di tempat lain."}
  ]
}
```

TTL L1 (30 detik) jauh lebih pendek daripada L2 (30 menit). Alasannya: Redis hanya punya satu salinan yang dibagi semua instance, jadi cukup satu `Del` untuk memperbaikinya. Sedangkan memori tiap instance tidak bisa melihat perubahan yang terjadi di tempat lain.

## Invalidasi semua instance dengan Pub/Sub

Masalahnya: `Del` di Redis hanya menghapus salinan di Redis. Salinan di memori instance lain tidak ikut terhapus.

Solusinya: kirim pesan ke semua instance lewat [Pub/Sub](#/redis/pubsub) (fitur Redis untuk mengirim pesan ke semua yang sedang "berlangganan" sebuah channel). Setiap instance yang menerima pesan menghapus key itu dari memorinya sendiri.

```go
// instance yang mengubah data, setelah commit database
rdb.Del(ctx, key)
rdb.Publish(ctx, "cache:invalidate", key)

// SETIAP instance, sekali saat start
go func() {
	sub := rdb.Subscribe(ctx, "cache:invalidate")
	defer sub.Close()
	for msg := range sub.Channel() {
		local.Delete(msg.Payload)
	}
}()
```

**Jebakan:** Pub/Sub tidak menyimpan pesan. Kalau ada instance yang sedang reconnect (menyambung ulang ke Redis) saat pesan dikirim, instance itu melewatkan pesannya dan tetap memegang salinan lama. Karena itu L1 tetap butuh TTL pendek sebagai jaring pengaman.

```anim
{
  "title": "Invalidasi L1 di semua instance lewat Pub/Sub",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "instance A", "sub": "mengubah data"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "instance B"},
    {"id": "c", "label": "instance C", "sub": "sedang reconnect"}
  ],
  "edges": [
    {"from": "a", "to": "redis", "label": "`DEL key`"},
    {"id": "pub", "from": "a", "to": "redis", "label": "`PUBLISH`"},
    {"from": "redis", "to": "b", "label": "key", "dashed": true},
    {"id": "bdel", "from": "b", "to": "b", "label": "hapus dari L1"},
    {"id": "cmiss", "from": "c", "to": "c", "label": "pesan terlewat"}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["a>redis"], "token": {"edge": "a>redis", "label": "DEL"}, "text": "Setelah commit database, instance A menghapus key di Redis."},
    {"nodes": ["redis"], "edges": ["pub"], "token": {"edge": "pub", "label": "key"}, "text": "A mengirim nama key itu ke channel `cache:invalidate` dengan `Publish`."},
    {"nodes": ["b"], "edges": ["redis>b"], "token": {"edge": "redis>b", "label": "key"}, "text": "Setiap instance yang berlangganan channel itu menerima pesannya."},
    {"nodes": ["b"], "edges": ["bdel"], "text": "Instance B menghapus key itu dari memorinya sendiri."},
    {"nodes": ["c"], "edges": ["cmiss"], "text": "Pub/Sub tidak menyimpan pesan: instance yang sedang reconnect melewatkannya dan tetap memegang salinan lama."},
    {"nodes": ["c"], "text": "Karena itu L1 tetap butuh TTL pendek sebagai jaring pengaman."}
  ]
}
```

*(Lanjutan, boleh dilewati dulu.)* Ada fitur **server-assisted client-side caching** (Redis 6+, `CLIENT TRACKING`) yang melakukan ini secara otomatis: Redis sendiri yang memberi tahu client key mana yang berubah. Fitur ini butuh dukungan dari library client-nya. Contohnya, client `rueidis` menyediakannya lewat `DoCache`.

## HTTP caching: lapisan paling luar

Untuk data publik (sama untuk semua orang), request tercepat adalah request yang tidak pernah sampai ke server. Caranya: pasang header HTTP supaya browser atau CDN menyimpan response-nya.

```go
router.GET("/categories", func(c *gin.Context) {
	c.Header("Cache-Control", "public, max-age=60") // browser dan CDN boleh memakai ulang selama 60 detik
	c.JSON(http.StatusOK, categories)
})

// private: hanya browser user yang boleh menyimpan (data pribadi)
router.GET("/me", func(c *gin.Context) {
	c.Header("Cache-Control", "private, max-age=60")
	c.JSON(http.StatusOK, user)
})

// no-store: jangan pernah disimpan (saldo, data sensitif)
router.GET("/balance", func(c *gin.Context) {
	c.Header("Cache-Control", "no-store")
	c.JSON(http.StatusOK, balance)
})

// ETag + If-None-Match: jawab 304 kalau isinya belum berubah
router.GET("/products", func(c *gin.Context) {
	body, _ := json.Marshal(products)
	etag := fmt.Sprintf(`"%x"`, sha256.Sum256(body)) // sidik jari isi response
	c.Header("ETag", etag)
	if c.GetHeader("If-None-Match") == etag {
		c.Status(http.StatusNotModified) // 304, tanpa body
		return
	}
	c.Data(http.StatusOK, "application/json; charset=utf-8", body)
})
```

| Header | Artinya |
| --- | --- |
| `Cache-Control: public, max-age=60` | siapa pun (browser, CDN) boleh menyimpan selama 60 detik |
| `Cache-Control: private, max-age=60` | hanya browser user, bukan CDN (data pribadi) |
| `Cache-Control: no-store` | jangan pernah disimpan (saldo, data sensitif) |
| `ETag` + `If-None-Match` | client bertanya "sudah berubah?"; server menjawab `304 Not Modified` tanpa body |

Penjelasan baris terakhir: `ETag` adalah semacam "sidik jari" isi response. Browser mengirim sidik jari itu lagi lewat `If-None-Match`. Kalau isinya belum berubah, server cukup menjawab `304` tanpa mengirim ulang datanya.

```anim
{
  "title": "ETag: browser bertanya \"sudah berubah?\", server menjawab 304",
  "layout": "sequence",
  "nodes": [
    {"id": "br", "label": "browser"},
    {"id": "srv", "label": "server"}
  ],
  "edges": [
    {"id": "g1", "from": "br", "to": "srv", "label": "`GET /products`"},
    {"id": "r1", "from": "srv", "to": "br", "label": "isi + `ETag`", "dashed": true},
    {"id": "g2", "from": "br", "to": "srv", "label": "`If-None-Match`"},
    {"id": "cmp", "from": "srv", "to": "srv", "label": "sidik jari sama?"},
    {"id": "r2", "from": "srv", "to": "br", "label": "304", "dashed": true}
  ],
  "steps": [
    {"nodes": ["br"], "edges": ["g1"], "token": {"edge": "g1", "label": "GET"}, "text": "Browser meminta `/products`."},
    {"nodes": ["srv"], "edges": ["r1"], "token": {"edge": "r1", "label": "ETag"}, "text": "Server mengirim isinya beserta `ETag`, semacam sidik jari isi response."},
    {"nodes": ["br"], "edges": ["g2"], "token": {"edge": "g2", "label": "ETag"}, "text": "Lain kali, browser mengirim sidik jari itu lagi lewat `If-None-Match`."},
    {"nodes": ["srv"], "edges": ["cmp"], "text": "Server mencocokkan sidik jari itu dengan isi sekarang."},
    {"nodes": ["br"], "edges": ["r2"], "token": {"edge": "r2", "label": "304"}, "text": "Isinya belum berubah, jadi server cukup menjawab `304 Not Modified` tanpa mengirim ulang datanya."}
  ]
}
```

**Jebakan:** response yang sudah keluar dari server dengan `max-age` tidak bisa dihapus dari browser user. Jadi buat `max-age` pendek untuk data yang bisa berubah.
