Geo menyimpan lokasi (longitude, latitude) dengan nama, lalu bisa menghitung jarak dan mencari lokasi dalam radius tertentu.

**Dipakai untuk:** fitur "toko atau driver terdekat".

```go
// simpan lokasi
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{
	Name:      "Toko A",
	Longitude: 106.822702,
	Latitude:  -6.177590,
})
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{
	Name:      "Toko B",
	Longitude: 106.820889,
	Latitude:  -6.174964,
})

// jarak antara dua lokasi
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543

// cari semua lokasi dalam radius 5 km dari satu titik
sellers := client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Longitude:  106.821825,
	Latitude:   -6.175105,
	Radius:     5,
	RadiusUnit: "km",
}).Val() // [Toko A Toko B]
```

Urutan hasil `GeoSearch` tidak dijamin. Tambahkan `Sort: "ASC"` supaya diurutkan dari yang terdekat. Satuan jarak: `"m"`, `"km"`, `"mi"`, `"ft"`.

## Method Geo lainnya

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `GeoAdd(ctx, key, &GeoLocation...)` | simpan satu atau banyak lokasi | `int64` jumlah lokasi **baru** |
| `GeoPos(ctx, key, nama...)` | ambil koordinat lokasi | `[]*redis.GeoPos` (`nil` kalau tidak ada) |
| `GeoDist(ctx, key, a, b, unit)` | jarak dua lokasi | `float64` |
| `GeoSearch(ctx, key, &GeoSearchQuery)` | cari nama lokasi dalam radius atau kotak | `[]string` |
| `GeoSearchLocation(ctx, key, &GeoSearchLocationQuery)` | sama, plus jarak dan koordinat | `[]redis.GeoLocation` |
| `GeoHash(ctx, key, nama...)` | kode geohash tiap lokasi | `[]string` |
| `ZRem(ctx, key, nama...)` | hapus lokasi | `int64` |

```go
// banyak lokasi sekaligus
client.GeoAdd(ctx, "sellers",
	&redis.GeoLocation{Name: "Toko A", Longitude: 106.822702, Latitude: -6.177590},
	&redis.GeoLocation{Name: "Toko B", Longitude: 106.820889, Latitude: -6.174964},
	&redis.GeoLocation{Name: "Toko C", Longitude: 106.823039, Latitude: -6.194935},
).Val() // 3 (kalau dijalankan lagi: 0, karena sudah ada)

pos := client.GeoPos(ctx, "sellers", "Toko A").Val()[0]
// pos.Longitude = 106.82269960641861, pos.Latitude = -6.1775907255264
// sedikit berbeda dari input karena Redis menyimpannya sebagai geohash

client.GeoPos(ctx, "sellers", "Toko X").Val() // [<nil>], lokasi tidak ada

// GeoDist: jarak dua lokasi dalam km
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543

// GeoSearch: nama lokasi dalam radius 5 km dari Toko A
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko A", Radius: 5, RadiusUnit: "km", Sort: "ASC",
}).Val() // [Toko A Toko B Toko C]

// GeoSearchLocation: sama, plus jarak tiap hasil
locs := client.GeoSearchLocation(ctx, "sellers", &redis.GeoSearchLocationQuery{
	GeoSearchQuery: redis.GeoSearchQuery{
		Member: "Toko A", Radius: 5, RadiusUnit: "km", Sort: "ASC",
	},
	WithDist: true, // isi field Dist
}).Val()
fmt.Println(locs[1].Name, locs[1].Dist) // Toko B 0.3543

// ZRem: hapus lokasi (Geo disimpan sebagai Sorted Set)
client.GeoAdd(ctx, "sellers", &redis.GeoLocation{Name: "Toko Tutup", Longitude: 106.83, Latitude: -6.18})
client.ZRem(ctx, "sellers", "Toko Tutup").Val() // 1, lokasi terhapus
```

## Satuan jarak GeoDist

Parameter terakhir `GeoDist` adalah satuan. Kalau dikosongkan (`""`), go-redis memakai `"km"`.

```go
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "m").Val()  // 354.274
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "km").Val() // 0.3543
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "mi").Val() // 0.2201
client.GeoDist(ctx, "sellers", "Toko A", "Toko B", "ft").Val() // 1162.3162
```

Kalau salah satu lokasi tidak ada, hasilnya `0` dengan error `redis.Nil`.

## Isi GeoSearchQuery

| Field | Isinya |
| --- | --- |
| `Longitude`, `Latitude` | titik pusat dari koordinat |
| `Member` | titik pusat dari lokasi yang sudah tersimpan (pengganti koordinat) |
| `Radius`, `RadiusUnit` | cari dalam lingkaran |
| `BoxWidth`, `BoxHeight`, `BoxUnit` | cari dalam kotak (pengganti radius) |
| `Sort` | `"ASC"` terdekat dulu, `"DESC"` terjauh dulu |
| `Count` | batasi jumlah hasil |

Pilih **salah satu** titik pusat (koordinat atau `Member`) dan **salah satu** bentuk area (radius atau kotak).

```go
// dari koordinat, radius 1 km, terdekat dulu
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Longitude: 106.821825, Latitude: -6.175105,
	Radius: 1, RadiusUnit: "km",
	Sort: "ASC",
}).Val() // [Toko B Toko A]

// dari lokasi Toko A, radius 5 km, maksimal 2 hasil
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko A",
	Radius: 5, RadiusUnit: "km",
	Sort: "ASC", Count: 2,
}).Val() // [Toko A Toko B]  (Toko A sendiri ikut terhitung)

// kotak 2 km x 6 km dengan Toko B di tengah
client.GeoSearch(ctx, "sellers", &redis.GeoSearchQuery{
	Member: "Toko B",
	BoxWidth: 2, BoxHeight: 6, BoxUnit: "km",
	Sort: "ASC",
}).Val() // [Toko B Toko A Toko C]
```

## Jarak tiap hasil: GeoSearchLocation

`GeoSearch` hanya mengembalikan nama. Kalau butuh jarak atau koordinat (misalnya untuk tampil "300 m dari kamu"), pakai `GeoSearchLocation`:

```go
locations := client.GeoSearchLocation(ctx, "sellers", &redis.GeoSearchLocationQuery{
	GeoSearchQuery: redis.GeoSearchQuery{
		Longitude: 106.821825, Latitude: -6.175105,
		Radius: 5, RadiusUnit: "km",
		Sort: "ASC",
	},
	WithDist:  true, // isi field Dist
	WithCoord: true, // isi Longitude dan Latitude
}).Val()

for _, loc := range locations {
	fmt.Printf("%s %.4f km\n", loc.Name, loc.Dist)
}
// Toko B 0.1050 km
// Toko A 0.2929 km
// Toko C 2.2098 km
```

`Dist` memakai satuan yang sama dengan `RadiusUnit` (atau `BoxUnit`).

## GeoHash dan menghapus lokasi

`GeoHash` mengembalikan kode teks lokasi. Lokasi yang berdekatan punya awalan kode yang sama.

Geo disimpan sebagai Sorted Set, jadi tidak ada `GeoDel`. Hapus dan hitung lokasi dengan perintah Sorted Set:

```go
client.GeoHash(ctx, "sellers", "Toko A", "Toko B").Val() // [qqguyg3uvm0 qqguygbs5p0]

client.Type(ctx, "sellers").Val()            // "zset"
client.ZRem(ctx, "sellers", "Toko C").Val()  // 1, Toko C terhapus
client.ZCard(ctx, "sellers").Val()           // 2 lokasi tersisa
```

`GeoRadius` dan `GeoRadiusByMember` sudah **deprecated** sejak Redis 6.2. Pakai `GeoSearch`.
