Template cache dengan go-redis v9 yang bisa dipakai di project mana saja. Templatenya dibagi per bagian: salin bagian yang dibutuhkan ke fungsi yang sudah ada, lalu ganti nama key, TTL, dan tipe datanya.

Di template ini `c.Redis` adalah `*redis.Client` dan `c.Log` adalah logger. Sesuaikan dengan nama di kode kamu.

| Kebutuhan | Bagian template |
| --- | --- |
| Menentukan nama key dan umur cache | 1. Key dan TTL |
| Membaca cache | 2. Baca data siap kirim, atau 3. Baca ke struct |
| Menyimpan ke cache | 4. Simpan ke cache |
| Supaya key tidak kadaluarsa bersamaan | 5. Jitter |
| Membuang cache saat data berubah | 6. Hapus setelah commit |

Urutan pemakaiannya selalu sama:

```anim
{
  "title": "Urutan pemakaian bagian template",
  "layout": "sequence",
  "nodes": [
    {"id": "fn", "label": "fungsi kamu"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "fn", "to": "redis", "label": "2/3. baca"},
    {"id": "hit", "from": "redis", "to": "fn", "label": "hit", "dashed": true},
    {"id": "miss", "from": "redis", "to": "fn", "label": "miss / error", "dashed": true},
    {"from": "fn", "to": "db", "label": "query"},
    {"from": "db", "to": "fn", "label": "data", "dashed": true},
    {"id": "save", "from": "fn", "to": "redis", "label": "4. simpan"},
    {"id": "commit", "from": "fn", "to": "db", "label": "commit"},
    {"id": "del", "from": "fn", "to": "redis", "label": "6. hapus"}
  ],
  "steps": [
    {"nodes": ["fn"], "edges": ["fn>redis"], "token": {"edge": "fn>redis", "label": "GET"}, "text": "Bagian 2 atau 3 di awal fungsi membaca cache."},
    {"nodes": ["fn"], "edges": ["hit"], "token": {"edge": "hit", "label": "hit"}, "text": "Hit: langsung `return`."},
    {"nodes": ["fn"], "edges": ["miss"], "token": {"edge": "miss", "label": "miss"}, "text": "Miss atau Redis error: lanjut ke database."},
    {"nodes": ["db"], "edges": ["fn>db", "db>fn"], "token": {"edge": "db>fn", "label": "data"}, "text": "Ambil dari database dengan kode yang sudah ada."},
    {"nodes": ["redis"], "edges": ["save"], "token": {"edge": "save", "label": "SET"}, "text": "Bagian 4 menyimpan hasilnya ke cache tepat sebelum `return`."},
    {"nodes": ["db"], "edges": ["commit"], "token": {"edge": "commit", "label": "commit"}, "text": "Saat data diubah: commit database dulu."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "Setelah commit berhasil, bagian 6 menghapus cache."}
  ]
}
```

## Cara memakai template

1. Salin **Import** dan bagian **5. Jitter** sekali saja per package.
2. Tentukan nama key dan TTL dengan bagian **1**.
3. Di fungsi yang membaca data: tempel bagian **2** atau **3** di awal fungsi, dan bagian **4** tepat sebelum `return`.
4. Di setiap fungsi yang mengubah data: tempel bagian **6** setelah commit.
5. Coba dengan `redis-cli`, lalu cocokkan dengan **Checklist** di akhir halaman.

Mau melihat semua bagian sudah dirangkai jadi kode utuh? Lihat **Kode lengkap** di bawah.

## Import

```go
import (
	"encoding/json"
	"errors"
	"math/rand/v2"
	"time"

	"github.com/redis/go-redis/v9"
)
```

## 1. Key dan TTL

Taruh di atas file, supaya nama key dan umurnya ada di satu tempat:

```go
const (
	categoriesCacheKey = "golang-redis-cache:categories:v1" // aplikasi:data:versi
	categoriesCacheTTL = time.Hour
)
```

Kalau key-nya berbeda per item atau per user, pakai fungsi:

```go
const contactCacheTTL = 15 * time.Minute

// userId wajib ada: contact milik user A tidak boleh terbaca oleh user B
func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}
```

## 2. Baca data siap kirim

Untuk cache yang isinya sudah JSON final (misalnya response daftar kategori). Saat hit, byte-nya langsung dikembalikan tanpa decode.

```go
cached, err := c.Redis.Get(ctx, categoriesCacheKey).Bytes()
if err == nil {
	return cached, nil // HIT
}
if !errors.Is(err, redis.Nil) {
	// Redis bermasalah: catat saja, jangan gagalkan request
	c.Log.WithError(err).Warn("failed to read cache, loading from database")
}
// MISS atau Redis error: lanjut ke kode database di bawahnya
```

## 3. Baca ke struct

Untuk cache yang isinya struct dalam bentuk JSON, misalnya `*model.ContactResponse`.

```go
key := contactCacheKey(request.UserId, request.ID)

cached, err := c.Redis.Get(ctx, key).Bytes()
if err == nil {
	response := new(model.ContactResponse)
	if err := json.Unmarshal(cached, response); err == nil {
		return response, nil // HIT
	}
	// gagal decode (format lama?): anggap miss
} else if !errors.Is(err, redis.Nil) {
	c.Log.WithError(err).Warn("failed to read cache, loading from database")
}
// MISS atau Redis error: lanjut ke kode database di bawahnya
```

Tiga kemungkinan hasil `Get`, dan yang dilakukan bagian 2 dan 3:

| Hasil `Get` | Artinya | Yang dilakukan |
| --- | --- | --- |
| `err == nil` | hit | langsung `return` |
| `errors.Is(err, redis.Nil)` | miss, key belum ada | lanjut ke database |
| `err` lainnya | Redis mati atau timeout | warning, lanjut ke database |

## 4. Simpan ke cache

Taruh **setelah** data berhasil diambil dari database, sebelum `return`.

Kalau isinya sudah `[]byte` (JSON final):

```go
if err := c.Redis.Set(ctx, categoriesCacheKey, body, withJitter(categoriesCacheTTL)).Err(); err != nil {
	c.Log.WithError(err).Warn("failed to save cache") // jangan return error
}
```

Kalau isinya struct:

```go
if body, err := json.Marshal(response); err == nil {
	if err := c.Redis.Set(ctx, key, body, withJitter(contactCacheTTL)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to save cache") // jangan return error
	}
}
```

Kalau query database **error**, jangan sampai ke bagian ini. Error tidak boleh disimpan di cache.

## 5. Jitter

Fungsi kecil yang dipakai di bagian 4. Tulis sekali saja di package-nya, misalnya di file `cache.go`.

```go
// withJitter menambah 0–10% acak supaya banyak key tidak kadaluarsa bersamaan.
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}
```

## 6. Hapus setelah commit

Di setiap fungsi yang **mengubah** data (update, delete), taruh **setelah** commit berhasil:

```go
if err := tx.Commit().Error; err != nil {
	c.Log.WithError(err).Error("error updating contact")
	return nil, model.ErrInternalServerError
}

if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
	c.Log.WithError(err).Warn("failed to delete cache") // nanti diperbaiki oleh TTL
}
```

Gin tidak punya error HTTP siap pakai. `model.ErrInternalServerError` adalah error milik aplikasi yang dibalas 500 oleh middleware error. Definisinya ada di bab [Template Cache Lanjutan](#/caching/template-lanjutan), bagian Kode lengkap.

Beberapa key sekaligus: `c.Redis.Del(ctx, key1, key2, key3)`.

| Situasi | Perlu hapus cache? |
| --- | --- |
| Update | ya, key item itu |
| Delete | ya, key item itu |
| Create | tidak untuk key per ID (belum ada); ya kalau ada cache **daftar** yang berisi item ini |
| Hapus **sebelum** commit | jangan: request lain bisa menyimpan data lama ke cache lagi |

## Kode lengkap

Semua bagian template di atas dirangkai jadi satu kode utuh, **khusus bagian cache-nya**. Komentar `── bagian N ──` menunjukkan bagian template yang dipakai.

Baris bertanda `← kode ... kamu` adalah kode database milikmu (query, validasi, transaction, commit). Isinya tidak ada hubungannya dengan cache, jadi cukup ditulis sebagai satu panggilan fungsi.

```go
package usecase

import (
	"context"
	"encoding/json"
	"errors"
	"math/rand/v2"
	"time"

	"golang-clean-architecture/internal/model"

	"github.com/redis/go-redis/v9"
)

// ── bagian 1: key dan TTL ──
const (
	categoriesCacheKey = "golang-redis-cache:categories:v1" // aplikasi:data:versi
	categoriesCacheTTL = time.Hour
	contactCacheTTL    = 15 * time.Minute
)

// userId wajib ada: contact milik user A tidak boleh terbaca oleh user B
func contactCacheKey(userId, id string) string {
	return "golang-redis-cache:contact:v1:user=" + userId + ":" + id
}

// ── bagian 5: jitter ──
func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10)
}

// Cache sebuah daftar yang isinya JSON final (bagian 2 + 4)
func (c *CategoryUseCase) List(ctx context.Context) ([]byte, error) {
	// ── bagian 2: baca data siap kirim ──
	cached, err := c.Redis.Get(ctx, categoriesCacheKey).Bytes()
	if err == nil {
		return cached, nil // HIT
	}
	if !errors.Is(err, redis.Nil) {
		c.Log.WithError(err).Warn("failed to read cache, loading from database")
	}

	// MISS: ambil dari database
	body, err := c.loadCategoriesJSON(ctx) // ← kode database kamu, hasilnya JSON ([]byte)
	if err != nil {
		return nil, err // error tidak di-cache
	}

	// ── bagian 4: simpan ke cache ──
	if err := c.Redis.Set(ctx, categoriesCacheKey, body, withJitter(categoriesCacheTTL)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to save cache") // jangan return error
	}

	return body, nil
}

// Cache satu item per ID (bagian 3 + 4)
func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	key := contactCacheKey(userId, id)

	// ── bagian 3: baca ke struct ──
	cached, err := c.Redis.Get(ctx, key).Bytes()
	if err == nil {
		response := new(model.ContactResponse)
		if err := json.Unmarshal(cached, response); err == nil {
			return response, nil // HIT
		}
		// gagal decode (format lama?): anggap miss
	} else if !errors.Is(err, redis.Nil) {
		c.Log.WithError(err).Warn("failed to read cache, loading from database")
	}

	// MISS: ambil dari database
	response, err := c.loadContact(ctx, userId, id) // ← kode database kamu
	if err != nil {
		return nil, err // error tidak di-cache
	}

	// ── bagian 4: simpan ke cache ──
	if body, err := json.Marshal(response); err == nil {
		if err := c.Redis.Set(ctx, key, body, withJitter(contactCacheTTL)).Err(); err != nil {
			c.Log.WithError(err).Warn("failed to save cache") // jangan return error
		}
	}

	return response, nil
}

// Hapus cache saat data berubah (bagian 6). Delete sama persis.
func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← kode update + commit kamu
		return err
	}

	// ── bagian 6: hapus cache setelah commit ──
	if err := c.Redis.Del(ctx, contactCacheKey(request.UserId, request.ID)).Err(); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // nanti diperbaiki oleh TTL
	}

	return nil
}
```

## Cek dengan redis-cli

```bash
redis-cli GET golang-redis-cache:categories:v1      # isi cache
redis-cli TTL golang-redis-cache:categories:v1      # sisa umur (detik); -2 = tidak ada
redis-cli DEL golang-redis-cache:categories:v1      # hapus manual, mulai dari kosong
redis-cli --scan --pattern 'golang-redis-cache:*'   # daftar key aplikasi (aman, tidak memblokir)
```

## Checklist

| Yang dicek | Pertanyaannya |
| --- | --- |
| Nama key | sudah berisi **semua** yang membedakan hasilnya (user, ID, halaman, filter)? |
| Versi key | sudah diganti `v1` → `v2` kalau bentuk datanya berubah? |
| TTL | seberapa lama data ini boleh ketinggalan? |
| Redis error | hanya warning, tidak ada `return err` karena Redis? |
| Error database | tidak ikut disimpan ke cache? |
| Hapus cache | ada di **semua** tempat yang mengubah data, dan **setelah** commit? |
