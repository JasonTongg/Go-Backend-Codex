Lanjutan dari bab [Template Cache](#/caching/template). Template ini menambahkan pertahanan untuk masalah dari bab [Stampede, Penetration & Avalanche](#/caching/masalah-klasik) dan [Memori & Eviction](#/caching/memori-eviction).

Semua pertahanan dikumpulkan di **satu helper**, `cache.GetOrLoad`, di package sendiri (`internal/cache`). Jadi di usecase mana pun, kalau butuh caching, cukup panggil satu fungsi itu, mirip memakai library.

| Masalah | Yang terjadi | Solusi di template |
| --- | --- | --- |
| Stampede | key panas kadaluarsa, ratusan request query data yang sama | 1. satu load per key |
| Penetration | ID yang tidak ada diminta terus, selalu ke database | 2. ingat "tidak ada" |
| Avalanche | banyak key miss bersamaan, atau Redis mati | 3. jitter + antrean database + timeout Redis |
| Memori | Redis penuh | 4. TTL wajib + batas ukuran + `maxmemory` |

Alurnya:

```anim
{
  "title": "Alur cache.GetOrLoad: hit, \"tidak ada\", atau muat dari database",
  "layout": "graph",
  "nodes": [
    {"id": "req", "label": "`GetOrLoad`"},
    {"id": "r", "label": "isi Redis?", "kind": "decision"},
    {"id": "hit", "label": "kembalikan nilainya", "kind": "end"},
    {"id": "nf", "label": "jawab \"tidak ada\"", "sub": "tanpa database", "kind": "end"},
    {"id": "one", "label": "satu load per key", "sub": "yang lain menunggu"},
    {"id": "slot", "label": "antre slot database", "sub": "maks 20"},
    {"id": "db", "label": "ambil dari database", "kind": "decision"},
    {"id": "saveNf", "label": "simpan `__notfound__`", "sub": "1 menit", "kind": "end"},
    {"id": "save", "label": "simpan, lalu kembalikan", "sub": "TTL + jitter", "kind": "end"}
  ],
  "edges": [
    {"from": "req", "to": "r", "label": "`Get`"},
    {"from": "r", "to": "hit", "label": "hit"},
    {"from": "r", "to": "nf", "label": "`__notfound__`"},
    {"from": "r", "to": "one", "label": "miss"},
    {"from": "one", "to": "slot"},
    {"from": "slot", "to": "db"},
    {"from": "db", "to": "saveNf", "label": "tidak ada"},
    {"from": "db", "to": "save", "label": "ada"}
  ],
  "steps": [
    {"nodes": ["req", "r"], "edges": ["req>r"], "token": {"edge": "req>r", "label": "Get"}, "text": "`GetOrLoad` membaca Redis dulu."},
    {"nodes": ["hit"], "edges": ["r>hit"], "token": {"edge": "r>hit", "label": "hit"}, "text": "Hit: langsung dikembalikan."},
    {"nodes": ["nf"], "edges": ["r>nf"], "token": {"edge": "r>nf", "label": "__notfound__"}, "text": "Isinya penanda `__notfound__`: langsung dijawab \"tidak ada\" tanpa ke database."},
    {"nodes": ["one"], "edges": ["r>one"], "token": {"edge": "r>one", "label": "miss"}, "text": "Miss: request lain untuk key yang sama ikut menunggu, jadi hanya satu yang memuat."},
    {"nodes": ["slot"], "edges": ["one>slot"], "token": {"edge": "one>slot", "label": "load"}, "text": "Yang memuat antre slot database, paling banyak 20 load sekaligus."},
    {"nodes": ["db"], "edges": ["slot>db"], "token": {"edge": "slot>db", "label": "ambil"}, "text": "Data diambil dari database."},
    {"nodes": ["saveNf"], "edges": ["db>saveNf"], "token": {"edge": "db>saveNf", "label": "1 menit"}, "text": "Tidak ada: simpan penanda `__notfound__` selama 1 menit."},
    {"nodes": ["save"], "edges": ["db>save"], "token": {"edge": "db>save", "label": "TTL + jitter"}, "text": "Ada: simpan ke Redis dengan TTL + jitter (kalau tidak terlalu besar), lalu kembalikan."}
  ]
}
```

## Cara memakai

1. Jalankan `go get golang.org/x/sync`.
2. Buat folder `internal/cache`, lalu salin **`cache.go`** dari Kode lengkap ke sana.
3. Di kode database, kembalikan `cache.ErrNotFound` kalau data tidak ada.
4. Di fungsi baca, panggil `cache.GetOrLoad` (lihat contoh **Pemakaian**).
5. Ganti `NewRedis` dengan versi di **`redis.go`**, supaya cepat menyerah kalau Redis bermasalah.
6. Salin `model/error.go` dan middleware `ErrorHandler` dari **Error untuk Gin**, lalu pasang `router.Use(middleware.ErrorHandler())`.
7. Hapus cache setelah commit tetap seperti bab Template Cache.

```text
internal/
  cache/
    cache.go        ← helper dari bab ini
  model/
    error.go        ← error HTTP untuk Gin
  usecase/
    contact_usecase.go
    category_usecase.go
```

Setelah itu, di usecase mana pun cukup satu panggilan:

```go
import "golang-clean-architecture/internal/cache"

response, err := cache.GetOrLoad(ctx, c.Redis, key, 15*time.Minute,
	func(ctx context.Context) (*model.ContactResponse, error) {
		return c.loadContact(ctx, userId, id) // ← kode database kamu
	})
```

- `c.Redis`: client Redis yang sudah ada di usecase.
- `key`, `15*time.Minute`: nama key dan umur cache.
- Fungsi terakhir: cara mengambil data dari database. Hanya dipanggil saat cache kosong.

`GetOrLoad` berupa fungsi biasa, bukan method seperti `mycache.Once(...)`. Alasannya, sampai Go 1.26 method belum boleh punya type parameter sendiri (`[T any]`). Karena itu client Redis dikirim sebagai parameter.

Kalau di file yang sama juga memakai library `go-redis/cache` (bab 10), nama package-nya bentrok. Beri alias di salah satu import, misalnya `rediscache "github.com/go-redis/cache/v9"`.

## 1. Stampede: satu load per key

```go
result, err, _ := loadGroup.Do(key, func() (any, error) {
	loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), loadTimeout)
	defer cancel()
	// ... ambil dari database, lalu simpan ...
})
```

**Penjelasan singkat:**

- `loadGroup.Do` menggabungkan request untuk key yang sama. Hanya satu yang menjalankan fungsinya, sisanya menunggu dan ikut memakai hasilnya.
- `WithoutCancel` membuat load tetap jalan walaupun request pertama dibatalkan, supaya yang lain tidak ikut gagal.
- `WithTimeout` memberi batas 5 detik, supaya tidak menggantung kalau database macet.

**Nama dari luar potongan ini:**

- `loadGroup`: `var loadGroup singleflight.Group`, ada di `cache.go`.
- `loadTimeout`: `5 * time.Second`, ada di `cache.go`.
- `key`, `ctx`: parameter `GetOrLoad`.

Hasilnya dipakai bersama oleh semua request, jadi jangan diubah langsung.

## 2. Penetration: ingat "tidak ada"

Kalau ID tidak ada di database, tanpa pengaman setiap request untuk ID itu selalu ke database. Ada dua langkah.

**a. Tolak ID yang formatnya salah**, di awal fungsi `Get`:

```go
if uuid.Validate(id) != nil {
	return nil, model.ErrNotFound
}
```

ID yang bukan UUID pasti tidak ada, jadi langsung dijawab 404 tanpa ke Redis atau database.

**b. Kode database mengembalikan `ErrNotFound`** kalau data tidak ada:

```go
if errors.Is(err, gorm.ErrRecordNotFound) {
	return nil, cache.ErrNotFound
}
```

Lalu `GetOrLoad` menyimpan penanda `"__notfound__"` selama 1 menit:

```go
if errors.Is(err, ErrNotFound) {
	save(loadCtx, rdb, key, []byte(notFoundMarker), notFoundTTL)
	return nil, ErrNotFound
}
```

**Penjelasan singkat:**

- Selama penanda itu ada, ID yang sama langsung dijawab "tidak ada" tanpa ke database.
- Error lain (database mati, timeout) tidak disimpan, karena bisa pulih sebentar lagi.
- `Get` di usecase mengubah `ErrNotFound` jadi `model.ErrNotFound`, yang dibalas 404 oleh middleware error (lihat **Error untuk Gin** di Kode lengkap).

**Nama dari luar potongan ini:**

- `ErrNotFound` (dari luar package: `cache.ErrNotFound`): `errors.New("data not found")`, ada di `cache.go`.
- `notFoundMarker`, `notFoundTTL`: `"__notfound__"` dan `time.Minute`, ada di `cache.go`.
- `save`: fungsi kecil di `cache.go` yang menyimpan ke Redis dengan TTL + jitter.

## 3. Avalanche: jitter, antrean database, timeout Redis

**a. Jitter.** `save` menambahkan 0–10% acak ke TTL, supaya key yang disimpan bersamaan tidak kadaluarsa bersamaan:

```go
ttl += rand.N(ttl / 10)
```

**b. Antrean database.** Paling banyak 20 load sekaligus:

```go
dbSlots <- struct{}{}        // masuk antrean
defer func() { <-dbSlots }() // keluar setelah selesai
```

- `dbSlots` seperti 20 kursi. Masuk berarti duduk, selesai berarti berdiri. Kalau penuh, yang datang menunggu.
- Pilih angka yang lebih kecil dari batas koneksi database (`database.pool.max` di config).

**Nama dari luar potongan ini:** `dbSlots`: `make(chan struct{}, 20)`, ada di `cache.go`.

**c. Timeout Redis.** Diatur sekali di client Redis (`redis.go`), bukan di setiap panggilan:

```go
DialTimeout:   200 * time.Millisecond, // default 5 detik
DialerRetries: 1,                      // default 5 kali mencoba konek
ReadTimeout:   200 * time.Millisecond, // default 5 detik
WriteTimeout:  200 * time.Millisecond, // default sama dengan ReadTimeout
MaxRetries:    -1,                     // -1 = perintah yang gagal tidak diulang (default 3)
```

Hasil percobaan (query database pura-pura 100 ms):

| Kondisi Redis | Waktu per request |
| --- | --- |
| tidak bisa dihubungi | 0,5 detik (200 ms `Get` + 100 ms database + 200 ms `Set`) |
| macet, tidak menjawab | 0,5 detik |

Dengan setting bawaan go-redis, satu request bisa tertahan lebih dari 10 detik saat Redis tidak bisa dihubungi.

## 4. Memori: TTL wajib, batas ukuran, `maxmemory`

**a. Di `cache.go`**, dua aturan sebelum menyimpan:

```go
if err == nil && len(body) <= maxValueSize { // nilai terlalu besar tidak disimpan
	save(loadCtx, rdb, key, body, ttl)
}
```

```go
if ttl <= 0 {
	return // data tanpa TTL tidak disimpan
}
```

- Nilai lebih dari 512 KB (`maxValueSize`) boros memori dan memperlambat Redis, jadi tidak disimpan. Datanya tetap dikembalikan ke user.
- Key tanpa TTL tidak pernah hilang, jadi `save` menolaknya.

**b. Di Redis**, batasi memori dan pilih kebijakan eviction:

```conf
maxmemory 256mb
maxmemory-policy allkeys-lfu
```

Redis paling banyak memakai 256 MB. Kalau penuh, key yang paling jarang dipakai dibuang. Kalau Redis juga menyimpan data penting (session, lock), pakai `volatile-lru`.

**c. Cek saat aplikasi start**, di `main.go` setelah `NewRedis`:

```go
config.CheckRedisMemory(context.Background(), redis, log)
```

Fungsi ini menulis warning di log kalau `maxmemory` belum diisi atau kebijakannya `noeviction`.

## Kode lengkap

### `internal/cache/cache.go`

Salin apa adanya. Yang boleh diubah hanya angka di `const` dan `dbSlots`.

```go
const (
	loadTimeout    = 5 * time.Second // batas waktu satu kali load ke database
	notFoundMarker = "__notfound__"  // isi key untuk data yang tidak ada
	notFoundTTL    = time.Minute     // umur penanda "tidak ada"
	maxValueSize   = 512 << 10       // nilai di atas 512 KB tidak di-cache
)

var (
	ErrNotFound = errors.New("data not found") // dikembalikan load kalau data tidak ada
	loadGroup   singleflight.Group             // menggabungkan load untuk key yang sama
	dbSlots     = make(chan struct{}, 20)      // paling banyak 20 load ke database bersamaan
)

// GetOrLoad membaca cache. Kalau miss, data diambil dari database lalu disimpan.
func GetOrLoad[T any](ctx context.Context, rdb *redis.Client, key string, ttl time.Duration,
	load func(ctx context.Context) (*T, error)) (*T, error) {

	// 1. baca cache
	body, err := rdb.Get(ctx, key).Bytes()
	if err == nil {
		if string(body) == notFoundMarker {
			return nil, ErrNotFound // sudah tercatat "tidak ada"
		}
		value := new(T)
		if json.Unmarshal(body, value) == nil {
			return value, nil // HIT
		}
	} else if !errors.Is(err, redis.Nil) {
		log.Printf("cache get %s: %v", key, err) // Redis bermasalah: lanjut ke database
	}

	// 2. miss: hanya satu request per key yang ke database
	result, err, _ := loadGroup.Do(key, func() (any, error) {
		loadCtx, cancel := context.WithTimeout(context.WithoutCancel(ctx), loadTimeout)
		defer cancel()

		dbSlots <- struct{}{} // antre kalau sudah 20 load berjalan
		defer func() { <-dbSlots }()

		value, err := load(loadCtx)
		if errors.Is(err, ErrNotFound) {
			save(loadCtx, rdb, key, []byte(notFoundMarker), notFoundTTL)
			return nil, ErrNotFound
		}
		if err != nil {
			return nil, err // error lain tidak di-cache
		}

		body, err := json.Marshal(value)
		if err == nil && len(body) <= maxValueSize { // nilai terlalu besar tidak disimpan
			save(loadCtx, rdb, key, body, ttl)
		}
		return value, nil
	})
	if err != nil {
		return nil, err
	}
	return result.(*T), nil
}

// save menyimpan ke Redis dengan TTL + jitter 0–10%.
func save(ctx context.Context, rdb *redis.Client, key string, body []byte, ttl time.Duration) {
	if ttl <= 0 {
		return // data tanpa TTL tidak disimpan
	}
	ttl += rand.N(ttl / 10)
	if err := rdb.Set(ctx, key, body, ttl).Err(); err != nil {
		log.Printf("cache set %s: %v", key, err)
	}
}
```

- Bagian 1 (baca cache): hit langsung dikembalikan; penanda `"__notfound__"` dijawab `ErrNotFound`; Redis error cukup dicatat.
- Bagian 2 (miss): satu load per key, antre slot database, simpan hasilnya.
- `save`: TTL wajib, ditambah jitter, lalu `Set`.

### Pemakaian

```go
const contactCacheTTL = 15 * time.Minute

func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}

func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	if uuid.Validate(id) != nil {
		return nil, model.ErrNotFound // ID yang formatnya salah pasti tidak ada
	}

	response, err := cache.GetOrLoad(ctx, c.Redis, contactCacheKey(userId, id), contactCacheTTL,
		func(ctx context.Context) (*model.ContactResponse, error) {
			return c.loadContact(ctx, userId, id) // ← kode database kamu
		})
	if errors.Is(err, cache.ErrNotFound) {
		return nil, model.ErrNotFound // 404 untuk user
	}
	return response, err
}

func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← kode update + commit kamu
		return err
	}
	if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // nanti diperbaiki oleh TTL
	}
	return nil
}
```

- `Get`: tolak ID yang bukan UUID, ambil lewat `cache.GetOrLoad`, lalu ubah `cache.ErrNotFound` jadi 404.
- `Update`: setelah commit, hapus key-nya (penanda `"__notfound__"` juga ikut terhapus).
- Untuk data lain, polanya sama: ganti nama key, TTL, tipe data, dan fungsi database-nya.

### Kode database

Contoh fungsi `← kode database kamu`. Fungsi ini tidak tahu apa-apa soal cache.

```go
// loadContact: ambil satu contact. Tidak ada → ErrNotFound.
func (c *ContactUseCase) loadContact(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	contact := new(entity.Contact)
	err := c.ContactRepository.FindByIdAndUserId(c.DB.WithContext(ctx), contact, id, userId)
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, cache.ErrNotFound // tanda "memang tidak ada" → di-cache sebagai __notfound__
	}
	if err != nil {
		return nil, err // error lain (koneksi putus, timeout) tidak di-cache
	}
	return converter.ContactToResponse(contact), nil
}

// updateContact: validasi, update, lalu commit. Tidak ada urusan cache di sini.
func (c *ContactUseCase) updateContact(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.Validate.Struct(request); err != nil {
		return model.ErrBadRequest
	}

	tx := c.DB.WithContext(ctx).Begin()
	defer tx.Rollback() // tidak berpengaruh kalau sudah commit

	contact := new(entity.Contact)
	if err := c.ContactRepository.FindByIdAndUserId(tx, contact, request.ID, request.UserId); err != nil {
		return model.ErrNotFound
	}
	contact.FirstName = request.FirstName
	contact.LastName = request.LastName
	contact.Email = request.Email
	contact.Phone = request.Phone

	if err := c.ContactRepository.Update(tx, contact); err != nil {
		c.Log.WithError(err).Error("error updating contact")
		return model.ErrInternalServerError
	}
	return tx.Commit().Error
}
```

- `loadContact`: kalau tidak ada, kembalikan `cache.ErrNotFound`.
- `updateContact`: harus sudah commit sebelum return.

### Error untuk Gin

Handler Gin tidak mengembalikan `error`, dan Gin tidak punya error HTTP siap pakai. Jadi usecase mengembalikan error milik aplikasi (`model.ErrNotFound` dan kawan-kawan), handler mencatatnya dengan `c.Error(err)`, lalu satu middleware memilih status dan membalasnya.

`internal/model/error.go`:

```go
package model

import "net/http"

// HTTPError adalah error dari usecase yang membawa status HTTP.
// Gin tidak punya error HTTP siap pakai, jadi kita buat sendiri.
type HTTPError struct {
	Code    int
	Message string
}

func (e *HTTPError) Error() string { return e.Message }

var (
	ErrBadRequest          = &HTTPError{Code: http.StatusBadRequest, Message: "Bad Request"}
	ErrNotFound            = &HTTPError{Code: http.StatusNotFound, Message: "Not Found"}
	ErrInternalServerError = &HTTPError{Code: http.StatusInternalServerError, Message: "Internal Server Error"}
)
```

`internal/delivery/http/middleware/error_middleware.go`:

```go
package middleware

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"

	"golang-clean-architecture/internal/model"
)

// ErrorHandler membalas error yang dicatat handler lewat c.Error(err).
// Pasang sekali: router.Use(middleware.ErrorHandler())
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next() // jalankan handler dulu
		if len(c.Errors) == 0 || c.Writer.Written() {
			return // tidak ada error, atau response sudah dikirim
		}

		var httpErr *model.HTTPError
		if errors.As(c.Errors.Last().Err, &httpErr) {
			c.JSON(httpErr.Code, gin.H{"errors": httpErr.Message})
			return
		}
		c.JSON(http.StatusInternalServerError, gin.H{"errors": "Internal Server Error"}) // detail error tidak dikirim ke user
	}
}
```

Handler `Get` di controller:

```go
func (h *ContactController) Get(c *gin.Context) {
	userId := c.GetString("userId") // diisi middleware auth
	response, err := h.UseCase.Get(c.Request.Context(), userId, c.Param("contactId"))
	if err != nil {
		c.Error(err) // ErrorHandler yang membalas 404 / 500
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": response})
}
```

- `c.Error(err)` hanya **mencatat** error di `c.Errors`, tidak mengirim apa pun. Setelah itu tetap wajib `return`.
- `ErrorHandler` memanggil `c.Next()` dulu, jadi kodenya jalan **setelah** handler selesai. Error `*model.HTTPError` dibalas sesuai `Code`. Error lain (database mati, timeout) dibalas 500 tanpa detail.
- Pasang dengan `router.Use(middleware.ErrorHandler())` sebelum route dibuat.

Hasil tes dengan Redis sungguhan:

| Request | Status | Body |
| --- | --- | --- |
| ID bukan UUID (`/api/contacts/123`) | 404 | `{"errors":"Not Found"}` |
| ID ada | 200 | `{"data":{...}}` |
| ID tidak ada, dua kali | 404, 404 | `{"errors":"Not Found"}`; request kedua dijawab dari `"__notfound__"` tanpa ke database |
| database error | 500 | `{"errors":"Internal Server Error"}` |

### `internal/config/redis.go`

```go
func NewRedis(viper *viper.Viper) *redis.Client {
	return redis.NewClient(&redis.Options{
		Addr: viper.GetString("redis.host"),
		DB:   viper.GetInt("redis.database"),

		// kalau Redis mati atau macet, cepat menyerah lalu lanjut ke database
		DialTimeout:   200 * time.Millisecond, // default 5 detik
		DialerRetries: 1,                      // default 5 kali mencoba konek
		ReadTimeout:   200 * time.Millisecond, // default 5 detik
		WriteTimeout:  200 * time.Millisecond, // default sama dengan ReadTimeout
		MaxRetries:    -1,                     // -1 = perintah yang gagal tidak diulang (default 3)
	})
}

// CheckRedisMemory: panggil sekali saat aplikasi start, setelah NewRedis
func CheckRedisMemory(ctx context.Context, rdb *redis.Client, log *logrus.Logger) {
	cfg, err := rdb.ConfigGet(ctx, "maxmemory*").Result()
	if err != nil {
		log.WithError(err).Warn("cannot read redis memory config") // layanan managed sering memblokir CONFIG
		return
	}
	if cfg["maxmemory"] == "0" {
		log.Warn("redis maxmemory is 0 (no limit): the cache can use all of the server's RAM")
	}
	if cfg["maxmemory-policy"] == "noeviction" {
		log.Warn("redis maxmemory-policy is noeviction: writes fail when memory is full")
	}
	log.WithField("maxmemory", cfg["maxmemory"]).
		WithField("policy", cfg["maxmemory-policy"]).
		Info("redis memory config")
}
```

- `NewRedis`: timeout pendek, supaya cepat lanjut ke database kalau Redis bermasalah.
- `CheckRedisMemory`: cek setting memori Redis saat start.

## Hasil percobaan

Diuji dengan Redis sungguhan, query database pura-pura butuh 100 ms:

| Percobaan | Load ke database |
| --- | --- |
| 500 request bersamaan ke contact yang sama | **1** |
| 500 request ke ID yang tidak ada | **1**, berikutnya 0 |
| 500 request dengan ID bukan UUID | 0 |
| 100 request bersamaan, request pertama dibatalkan | 1, dan 100 request tetap dapat data |
| 100 contact berbeda miss bersamaan | 100, maksimal 20 sekaligus (selesai 510 ms) |
| Redis mati atau macet | data tetap didapat dalam 0,5 detik |

## Cek dengan redis-cli

```bash
redis-cli CONFIG GET 'maxmemory*'                                      # batas memori dan kebijakan
redis-cli INFO stats | grep -E 'keyspace_(hits|misses)|evicted_keys'   # hit, miss, key yang dibuang
redis-cli GET 'golang-redis-cache:contact:v1:user=USER_ID:CONTACT_ID'  # "__notfound__" = penanda tidak ada
```

Kalau `evicted_keys` terus naik, `maxmemory` terlalu kecil.

## Kalau masih kurang

Lock antar instance, refresh-ahead, Bloom filter, dan warm-up dibahas di bab [Stampede, Penetration & Avalanche](#/caching/masalah-klasik). Cache lokal di depan Redis ada di bab [Cache Berlapis](#/caching/multi-level) dan [Library go-redis/cache](#/caching/library).

## Checklist

- Kode database mengembalikan `ErrNotFound` kalau data tidak ada?
- `ErrNotFound` sudah diubah jadi `model.ErrNotFound` (404), dan `ErrorHandler` sudah dipasang?
- ID yang formatnya salah ditolak sebelum `GetOrLoad`?
- Hasil `GetOrLoad` tidak diubah langsung (dipakai bersama)?
- `dbSlots` lebih kecil dari batas koneksi database?
- `NewRedis` sudah memakai timeout pendek?
- `maxmemory` dan kebijakan eviction sudah diatur di Redis?
- Cache tetap dihapus setelah commit di update dan delete?
