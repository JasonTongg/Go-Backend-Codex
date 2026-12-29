Bab ini membahas dua hal yang menentukan apakah cache bekerja dengan benar: **nama key** dan **TTL** (umur data di cache).

Aturan singkatnya:

- Key yang baik itu mudah ditebak, berisi **semua hal yang mengubah hasil**, dan punya nomor versi.
- Setiap key cache **wajib** punya TTL, walaupun key itu juga dihapus saat datanya berubah.

## Penamaan key

Nama key yang rapi memudahkan kita mencari, menghapus, dan menghindari bentrok. Konvensi yang umum: bagian-bagian nama dipisah tanda `:`, mulai dari yang umum ke yang spesifik.

```text
<app>:<entity>:<versi>:<id atau parameter>

shop:product:v1:42
shop:categories:v1
shop:products:list:v1:cat=5:page=2:sort=price
shop:user:v1:1001:permissions
```

Arti setiap bagian:

- **Awalan aplikasi** (`shop:`): supaya beberapa aplikasi bisa memakai satu Redis yang sama tanpa nama key-nya bentrok.
- **Versi** (`v1`): kalau bentuk struct atau format JSON berubah, ganti jadi `v2`. Kode baru hanya membaca key `v2`. Key `v1` yang lama dibiarkan saja, nanti kadaluarsa sendiri. Hasilnya, tidak ada error decode (gagal membaca JSON format lama) saat deploy.
- **Semua input** yang mengubah hasil: halaman, urutan, filter, bahasa, mata uang. Contoh: daftar produk halaman 2 dan halaman 3 harus punya key yang berbeda.

## Kesalahan berbahaya: lupa user

Kalau hasilnya tergantung pada **siapa** yang meminta, ID user (atau *tenant*, yaitu pelanggan/perusahaan di aplikasi multi-pelanggan) wajib ada di key.

```go
// SALAH: keranjang user pertama ditampilkan ke semua orang
key := "shop:cart:v1"

// BENAR
key := fmt.Sprintf("shop:cart:v1:user=%d", userID)
```

Contoh di atas: tanpa ID user, keranjang belanja user pertama yang tersimpan di cache akan ditampilkan ke semua orang.

Ini bukan sekadar data basi. Ini **kebocoran data**. Periksa hal ini di setiap key yang menyimpan data pribadi, harga khusus per grup pelanggan, atau data yang disaring berdasarkan hak akses (permission).

## Parameter yang panjang atau rumit

Pencarian dengan banyak filter membuat key jadi sangat panjang. Masalah lainnya, urutan filternya bisa beda-beda walaupun isinya sama (misalnya tag `a,b` vs `b,a`), sehingga pencarian yang sama mendapat key berbeda.

Solusinya dua langkah:

1. **Normalisasi**: rapikan parameternya supaya pencarian yang sama selalu menghasilkan teks yang sama (misalnya tag diurutkan).
2. **Hash**: ubah teks itu jadi kode pendek dengan panjang tetap.

```go
type ProductFilter struct {
	CategoryID int      `json:"c"`
	MinPrice   int      `json:"min"`
	MaxPrice   int      `json:"max"`
	Tags       []string `json:"t"`
	Page       int      `json:"p"`
}

func searchKey(f ProductFilter) string {
	sort.Strings(f.Tags)        // ["b","a"] dan ["a","b"] adalah pencarian yang sama
	b, _ := json.Marshal(f)     // field struct selalu keluar dengan urutan yang sama
	sum := sha256.Sum256(b)
	return "shop:products:search:v1:" + hex.EncodeToString(sum[:8])
}
```

## Memilih TTL

TTL menjawab pertanyaan "seberapa lama data ini boleh ketinggalan?".

TTL juga berfungsi sebagai **jaring pengaman**. Kadang invalidasi (menghapus key saat data berubah) terlewat, misalnya karena bug, perintah hapus gagal, atau service lain mengubah database. Dengan TTL, kesalahan itu hilang sendiri saat key kadaluarsa.

| Data | TTL biasanya |
| --- | --- |
| Pengaturan, kategori, feature flag | 1 jam – 24 jam (+ hapus saat berubah) |
| Produk, artikel, profil | 5–30 menit (+ hapus saat berubah) |
| Daftar, hasil pencarian | 1–5 menit |
| Dashboard, laporan, hitungan | 30 detik – 5 menit |
| Hasil API eksternal | sesuai izin penyedia |
| "Tidak ditemukan" (negative cache) | 30 detik – 2 menit |

**Jebakan:** jangan pernah menulis `Set(ctx, key, value, 0)` untuk data cache. Angka `0` artinya tidak pernah kadaluarsa. Akibatnya, satu kali lupa menghapus key membuat data basi **selamanya**, dan memori Redis terus bertambah.

## TTL jitter

Masalahnya: kalau 10.000 key ditulis di waktu yang sama dengan TTL yang sama (misalnya tepat setelah deploy), semuanya juga akan kadaluarsa di waktu yang sama. Database lalu menerima 10.000 miss sekaligus.

Solusinya: tambahkan sedikit angka acak ke TTL. Ini disebut *jitter*. Dengan begitu, waktu kadaluarsanya tersebar.

```go
import "math/rand/v2"

func withJitter(ttl time.Duration) time.Duration {
	return ttl + rand.N(ttl/10) // ttl + 0–10%
}

rdb.Set(ctx, key, b, withJitter(30*time.Minute)) // kadaluarsa di antara 30–33 menit
```

`rand.N` bisa langsung dipakai dengan `time.Duration` (Go 1.22+).

## Kadaluarsa absolut vs sliding

Ada dua cara menghitung kapan key kadaluarsa:

| Jenis | Caranya | Dipakai untuk |
| --- | --- | --- |
| Absolut | `Set(..., ttl)` sekali; kadaluarsa ttl setelah ditulis | data cache (default) |
| Sliding | `GetEx(ctx, key, ttl)` di setiap baca: hitungan mulai ulang | session: kadaluarsa setelah N menit **tanpa aktivitas** |

- **Absolut**: seperti susu dengan tanggal kadaluarsa. Mau sering dibuka atau tidak, tanggalnya tetap.
- **Sliding**: seperti login yang otomatis keluar setelah 30 menit tidak dipakai. Setiap kali dipakai, hitungannya mulai lagi dari nol.

Hindari sliding untuk data cache. Key yang populer akan terus diperpanjang dan tidak pernah dimuat ulang dari database. Jadi kalau ada invalidasi yang terlewat, data basinya tidak akan pernah terperbaiki.

## Menghapus banyak key sekaligus

Kadang kita perlu menghapus banyak key yang namanya mirip, misalnya semua key produk.

Jangan pakai `KEYS pattern`. Perintah itu memeriksa semua key sambil mengunci Redis. Di production, Redis bisa berhenti merespons selama beberapa detik.

Pakai gabungan dua perintah ini:

- `SCAN`: mencari key sedikit demi sedikit, tanpa mengunci Redis lama-lama.
- `UNLINK`: menghapus key, dan membebaskan memorinya di background.

```go
iter := rdb.Scan(ctx, 0, "shop:product:v1:*", 500).Iterator()
batch := make([]string, 0, 500)
for iter.Next(ctx) {
	batch = append(batch, iter.Val())
	if len(batch) == 500 {
		rdb.Unlink(ctx, batch...)
		batch = batch[:0]
	}
}
if len(batch) > 0 {
	rdb.Unlink(ctx, batch...)
}
if err := iter.Err(); err != nil {
	log.Printf("scan: %v", err)
}
```

## Lebih baik: invalidasi satu grup dengan counter versi

Ada cara yang lebih sederhana daripada mencari dan menghapus key satu per satu: taruh **nomor versi grup** di dalam nama key.

Cara kerjanya:

1. Simpan satu angka versi untuk grup, misalnya `shop:products:ver`.
2. Setiap membaca, masukkan angka itu ke nama key.
3. Kalau ada perubahan, naikkan angkanya. Semua key lama di grup itu tidak dibaca lagi, karena kode sekarang mencari key dengan angka baru.
4. Key lama tidak perlu dihapus manual. Mereka hilang sendiri saat TTL habis.

```go
// baca: sertakan versi saat ini di key
ver, _ := rdb.Get(ctx, "shop:products:ver").Int64() // 0 kalau belum ada
key := fmt.Sprintf("shop:products:list:v1:%d:cat=%d:page=%d", ver, catID, page)

// ada produk berubah: semua daftar produk tidak berlaku lagi dengan satu perintah
rdb.Incr(ctx, "shop:products:ver")
```

Contoh alurnya:

| Kejadian | Versi | Key yang dibaca |
| --- | --- | --- |
| Baca daftar produk | 3 | `shop:products:list:v1:3:cat=5:page=1` |
| Produk berubah → `INCR` | 4 | (tidak membaca) |
| Baca daftar lagi | 4 | `shop:products:list:v1:4:cat=5:page=1`: belum ada → miss → muat baru |

```anim
{
  "title": "Counter versi: naikkan angkanya, key lama tidak dibaca lagi",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"id": "ver", "from": "app", "to": "redis", "label": "`GET shop:products:ver`"},
    {"id": "r3", "from": "redis", "to": "app", "label": "3", "dashed": true},
    {"id": "list3", "from": "app", "to": "redis", "label": "baca key versi 3"},
    {"id": "incr", "from": "app", "to": "redis", "label": "`INCR`"},
    {"id": "list4", "from": "app", "to": "redis", "label": "baca key versi 4"},
    {"id": "miss", "from": "redis", "to": "app", "label": "miss", "dashed": true}
  ],
  "steps": [
    {"nodes": ["app"], "edges": ["ver"], "token": {"edge": "ver", "label": "GET"}, "text": "Setiap membaca, aplikasi mengambil dulu nomor versi grup `shop:products:ver`."},
    {"nodes": ["app"], "edges": ["r3"], "token": {"edge": "r3", "label": "3"}, "text": "Versinya 3, jadi angka itu dimasukkan ke nama key: `shop:products:list:v1:3:cat=5:page=1`."},
    {"nodes": ["redis"], "edges": ["list3"], "token": {"edge": "list3", "label": "v1:3"}, "text": "Aplikasi membaca daftar produk dari key versi 3."},
    {"nodes": ["redis"], "edges": ["incr"], "token": {"edge": "incr", "label": "INCR"}, "text": "Produk berubah: aplikasi menaikkan versinya dengan `INCR`, sekarang 4."},
    {"nodes": ["redis"], "edges": ["list4"], "token": {"edge": "list4", "label": "v1:4"}, "text": "Baca berikutnya memakai key `shop:products:list:v1:4:cat=5:page=1`."},
    {"nodes": ["app"], "edges": ["miss"], "token": {"edge": "miss", "label": "miss"}, "text": "Key itu belum ada, jadi miss dan datanya dimuat baru."},
    {"nodes": ["redis"], "text": "Key versi 3 tidak dibaca lagi dan tidak perlu dihapus manual; ia hilang sendiri saat TTL habis."}
  ]
}
```

Biayanya: satu `GET` tambahan setiap kali membaca (untuk mengambil nomor versi). Ini bisa dihindari dengan `MGet` atau pipeline (mengirim beberapa perintah sekaligus), atau dengan menyimpan nomor versi di memori lokal selama beberapa detik.

## Jaga nilai tetap kecil

Redis menjalankan perintah **satu per satu**, seperti satu kasir yang melayani antrian. Kalau ada satu nilai berukuran 5 MB, semua client lain harus menunggu selama nilai itu dikirim, dan jaringan pun penuh.

- Idealnya: di bawah ~100 KB per nilai.
- Cara cek ukurannya: `rdb.MemoryUsage(ctx, key).Val()` (hasil dalam byte), atau `redis-cli --bigkeys`.
- Kalau terlalu besar: cache bagian yang lebih kecil (satu key per item, bukan seluruh daftar dalam satu key), simpan hanya field yang dibutuhkan, atau kompres datanya.
