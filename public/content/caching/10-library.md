`github.com/go-redis/cache/v9` adalah library cache dari organisasi yang sama dengan go-redis dan `redis_rate`. Library ini membungkus alur cache-aside dari bab [Cache-Aside di Go](#/caching/cache-aside) menjadi satu fungsi, `Once`.

Install:

```bash
go get github.com/go-redis/cache/v9
```

## Membuat cache

```go
mycache := cache.New(&cache.Options{
	Redis:      rdb,
	LocalCache: cache.NewTinyLFU(1000, time.Minute), // opsional: cache lokal di memori aplikasi
})
```

- Buat sekali saja saat aplikasi start, lalu simpan di struct usecase, misalnya sebagai field `Cache *cache.Cache`.
- `Redis`: client go-redis yang sudah ada.
- `LocalCache` boleh tidak diisi. Kalau diisi, sampai 1000 key disimpan juga di memori aplikasi selama 1 menit, di depan Redis. Cocok untuk key yang sangat sering dibaca.

## Membaca dengan Once

```go
func (c *ContactUseCase) Get(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	response := new(model.ContactResponse)

	err := c.Cache.Once(&cache.Item{
		Ctx:   ctx,
		Key:   contactCacheKey(userId, id),
		Value: response, // hasilnya diisi ke sini
		TTL:   15 * time.Minute,
		Do: func(*cache.Item) (any, error) {
			return c.loadContact(ctx, userId, id) // hanya dipanggil saat miss
		},
	})
	if err != nil {
		return nil, err
	}
	return response, nil
}
```

**Penjelasan singkat:**

- `Once` mengerjakan seluruh alur cache-aside: cek cache, kalau miss panggil `Do`, simpan hasilnya, lalu isi `Value`.
- `Value` harus pointer. Hasilnya, dari cache maupun dari `Do`, diisi ke sana.
- `Do` hanya dipanggil saat miss. Kalau 100 request untuk key yang sama datang bersamaan, `Do` hanya jalan sekali.
- `TTL` yang tidak diisi (0) diganti menjadi 1 jam oleh library.

**Nama dari luar potongan ini:**

- `c.Cache`: hasil `cache.New` dari langkah sebelumnya.
- `contactCacheKey`: fungsi nama key dari bab [Template Cache](#/caching/template).
- `c.loadContact`: kode database milikmu, contohnya ada di bab [Template Cache Lanjutan](#/caching/template-lanjutan).

## Menghapus setelah data berubah

```go
func (c *ContactUseCase) Update(ctx context.Context, request *model.UpdateContactRequest) error {
	if err := c.updateContact(ctx, request); err != nil { // ← kode update + commit kamu
		return err
	}
	if err := c.Cache.Delete(ctx, contactCacheKey(request.UserId, request.ID)); err != nil {
		c.Log.WithError(err).Warn("failed to delete cache") // nanti diperbaiki oleh TTL
	}
	return nil
}
```

`Delete` menghapus key di Redis **dan** di cache lokal.

Kalau memakai cache lokal, ingat bahwa setiap instance aplikasi punya cache lokal sendiri. `Delete` hanya membersihkan cache lokal di instance yang menjalankannya. Instance lain masih menyimpan nilai lama sampai umur cache lokalnya habis (1 menit di contoh di atas). Jadi pakai cache lokal hanya untuk data yang boleh telat sebentar. Penjelasannya ada di bab [Cache Berlapis](#/caching/multi-level).

## Fungsi lain

| Fungsi | Gunanya |
| --- | --- |
| `Set(&cache.Item{Key, Value, TTL})` | simpan langsung, tanpa `Do` |
| `Get(ctx, key, &value)` | baca saja; error `cache.ErrCacheMiss` kalau tidak ada |
| `Exists(ctx, key)` | cek ada atau tidak |
| `Delete(ctx, key)` | hapus dari Redis dan cache lokal |

Contoh pemakaian dari tabel di atas:

```go
key := contactCacheKey(userId, id)

// Set: simpan langsung, tanpa Do
err := mycache.Set(&cache.Item{
	Ctx:   ctx,
	Key:   key,
	Value: response, // *model.ContactResponse
	TTL:   15 * time.Minute,
})

// Get: baca saja, ErrCacheMiss kalau key tidak ada
var cached model.ContactResponse
if err := mycache.Get(ctx, key, &cached); errors.Is(err, cache.ErrCacheMiss) {
	// miss: ambil dari database
}

// Exists: true kalau key ada
ada := mycache.Exists(ctx, key)

// Delete: hapus dari Redis dan cache lokal
err = mycache.Delete(ctx, key)
```

## Sudah aman dari masalah di bab 06 dan 08?

Hanya sebagian. Hasil uji dengan Redis sungguhan (query database pura-pura butuh 100 ms):

| Masalah | Yang ada di library | Hasil uji |
| --- | --- | --- |
| **Stampede** | ⚠️ singleflight bawaan, tapi memakai `ctx` milik pemanggil pertama | 500 request bersamaan → 1 query ✅. Tapi kalau pemanggil pertama membatalkan request, **100 dari 100** request gagal ❌ |
| **Penetration** | ❌ tidak ada cache "tidak ada" | ID yang tidak ada, 5 request berurutan → 5 query |
| **Avalanche** | ❌ tidak ada jitter di Redis, tidak ada batas query ke database | 3 key dengan TTL 30 menit kadaluarsa di milidetik yang sama |
| **Memori** | ⚠️ setiap key pasti punya TTL, nilai ≥ 64 byte dikompres | nilai 2 MB yang tidak bisa dikompres tetap disimpan |

Yang sudah aman:

- Redis mati → data tetap diambil dari `Do` (fail open).
- Error dari `Do` tidak di-cache.
- Setiap key di Redis pasti punya TTL.

## Jebakan: satu request batal, semua ikut gagal

`Once` memakai `Ctx` milik request **pertama** untuk membaca Redis dan menjalankan `Do`. Request lain untuk key yang sama hanya menunggu hasilnya. Kalau request pertama dibatalkan (misalnya user menutup browser), semua yang menunggu ikut mendapat error.

Perbaikannya: berikan `ctx` yang tidak ikut batal, tapi tetap punya batas waktu.

```go
func (c *ContactUseCase) GetSafe(ctx context.Context, userId, id string) (*model.ContactResponse, error) {
	response := new(model.ContactResponse)

	// ctx yang tidak ikut batal, tapi tetap punya batas waktu
	lctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), 5*time.Second)
	defer cancel()

	err := c.Cache.Once(&cache.Item{
		Ctx:   lctx,
		Key:   contactCacheKey(userId, id),
		Value: response,
		TTL:   15 * time.Minute,
		Do: func(item *cache.Item) (any, error) {
			return c.loadContact(item.Context(), userId, id)
		},
	})
	if err != nil {
		return nil, err
	}
	return response, nil
}
```

**Penjelasan singkat:**

- `context.WithoutCancel(ctx)`: `ctx` baru yang tidak ikut batal walaupun request-nya dibatalkan.
- `context.WithTimeout(..., 5*time.Second)`: tetap ada batas waktu 5 detik, supaya tidak menggantung kalau database macet.
- `item.Context()`: `Do` memakai `ctx` dari item, yaitu `lctx` tadi.

Hasil uji, 100 request bersamaan dan request pertama dibatalkan setelah 20 ms:

| Versi | Berhasil | Gagal | Query ke database |
| --- | --- | --- | --- |
| `Get` biasa | 0 | **100** | 1 |
| `GetSafe` | **100** | 0 | 1 |

Kekurangannya: request yang sudah dibatalkan tetap menunggu sampai load selesai (paling lama 5 detik), karena `Once` tidak bisa berhenti menunggu di tengah jalan.

## Hal lain yang perlu diketahui

- **Format biner.** Data disimpan dalam format msgpack, bukan JSON. Di `redis-cli`, isinya terlihat seperti `"\x82\xa2ID\xa11\xa9FirstName\xa4Budi..."`, jadi sulit dibaca saat debugging.
- **TTL kurang dari 1 detik** diganti menjadi 1 jam (dengan pesan di log). **TTL negatif** artinya tidak disimpan di Redis sama sekali.
- **Tidak ada rilis baru sejak v9.0.0 (Januari 2023).** Masalah seperti `ctx` di atas kemungkinan besar tidak akan diperbaiki.

## Library atau template?

|  | `go-redis/cache` | [Template Cache](#/caching/template) | [Template Cache Lanjutan](#/caching/template-lanjutan) |
| --- | --- | --- | --- |
| Jumlah kode | paling sedikit | sedikit | sedang (1 file helper) |
| Stampede | ⚠️ ada, perlu `GetSafe` | ❌ | ✅ |
| Penetration | ❌ | ❌ | ✅ |
| Avalanche | ❌ | jitter saja | ✅ |
| Batas ukuran nilai | ❌ | ❌ | ✅ |
| Cache lokal | ✅ | ❌ | ❌ |
| Format di Redis | msgpack (biner) | JSON | JSON |

**Gampangnya:**

- Untuk project ini: pakai **Template Cache Lanjutan**. Template itu sudah menangani keempat masalah dan sudah teruji.
- Pakai `go-redis/cache` kalau kamu butuh cache lokal dan kompresi tanpa menulis sendiri. Pakai versi `GetSafe`, dan tambahkan sendiri pertahanan penetration, jitter, dan batas ukuran kalau dibutuhkan.
