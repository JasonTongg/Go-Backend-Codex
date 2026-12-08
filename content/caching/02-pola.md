Aplikasi, cache, dan database bisa disusun dengan beberapa cara. Cara-cara ini disebut **pola caching**. Bab ini membahas lima pola yang umum.

Kabar baiknya: **cache-aside** adalah pilihan default kalau pakai Redis, dan sudah cukup untuk sebagian besar kasus. Pola lain hanya dipakai untuk masalah khusus.

Ringkasan kelima pola:

| Pola | Baca | Tulis | Kesegaran | Dipakai untuk |
| --- | --- | --- | --- | --- |
| Cache-aside | app cek cache, ambil DB kalau miss | tulis DB, **hapus** cache | basi paling lama sampai TTL atau dihapus | hampir semua |
| Read-through | app hanya bertanya ke lapisan cache; cache yang memuat kalau miss | seperti cache-aside | sama dengan cache-aside | sama, dibungkus dalam library |
| Write-through | dari cache | tulis DB **dan** cache bersamaan | segar setelah setiap tulis | data yang langsung dibaca setelah ditulis |
| Write-behind | dari cache | tulis cache sekarang, DB **nanti** | DB tertinggal | counter, views, like |
| Refresh-ahead | dari cache | bebas | key panas tidak pernah dingin | key yang sangat sering dibaca dan mahal dimuat |

Istilah singkat: **miss** = data tidak ada di cache. **Basi** = salinan di cache sudah beda dengan database. **Key panas** = key yang sangat sering dibaca.

## Cache-aside (lazy loading)

Ini pola paling dasar. Aplikasi sendiri yang mengurus cache: cek cache dulu, kalau tidak ada baru ambil dari database.

Disebut *lazy loading* (memuat dengan malas) karena data baru masuk cache **ketika ada yang memintanya**, bukan disiapkan dari awal.

```text
BACA
  app ──GET key──▶ Redis
        hit  ◀───── nilai                → kembalikan
        miss ◀───── nil
  app ──SELECT──▶ DB ──▶ nilai
  app ──SET key nilai EX ttl──▶ Redis    → kembalikan

TULIS
  app ──UPDATE──▶ DB
  app ──DEL key──▶ Redis                 → baca berikutnya memuat nilai baru
```

Cara membaca diagram di atas:

- **Baca:** aplikasi minta ke Redis. Kalau ada (hit), langsung dikembalikan. Kalau tidak ada (miss), ambil dari database, simpan ke Redis dengan TTL, lalu kembalikan.
- **Tulis:** aplikasi mengubah database, lalu **menghapus** key di Redis. Baca berikutnya akan miss dan memuat nilai baru.

Kelebihan dan kekurangannya:

- Hanya data yang benar-benar dibaca yang masuk cache, jadi memori tidak terbuang.
- Kalau Redis mati, baca tetap jalan dari database.
- Baca pertama setelah ada perubahan pasti miss, jadi sedikit lebih lambat.

**Kenapa key-nya dihapus, bukan langsung diisi nilai baru?**

Bayangkan dua proses mengubah data yang sama hampir bersamaan. Bisa saja mereka selesai dengan urutan terbalik: proses yang membawa nilai lama justru menulis ke cache paling akhir. Hasilnya, cache berisi nilai lama.

Kalau caranya menghapus, hal itu tidak mungkin terjadi. Menghapus tidak pernah memasukkan data yang salah. Baca berikutnya cukup memuat isi database yang terbaru. Penjelasan lengkapnya ada di bab Invalidasi.

## Read-through

Alurnya sama persis dengan cache-aside. Bedanya, semua langkah itu **disembunyikan di dalam satu fungsi atau library**.

Kode yang memanggil hanya bertanya ke cache. Cache sendiri yang tahu cara memuat data dari database kalau miss.

```go
product, err := cache.GetOrLoad(ctx, "product:v1:42", 30*time.Minute, loadProductFromDB)
```

Kode pemanggil tidak pernah bicara langsung ke database. Helper `GetOrLoad` di bab berikutnya adalah contoh read-through yang dibangun di atas cache-aside.

## Write-through

Pola ini dipakai kalau data harus langsung segar di cache setelah diubah. Setiap kali menulis, database diubah dulu, lalu cache langsung diisi nilai baru (bukan dihapus).

```go
func (s *Service) UpdateProfile(ctx context.Context, p *Profile) error {
	if err := s.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	b, _ := json.Marshal(p)
	return s.rdb.Set(ctx, profileKey(p.UserID), b, 15*time.Minute).Err()
}
```

- Cocok kalau data langsung dibaca lagi setelah ditulis. Contoh: user menyimpan profil, lalu halamannya dimuat ulang.
- Kekurangannya: penulisan jadi lebih lambat, dan data yang tidak pernah dibaca tetap memakan memori.
- Pola ini tetap punya masalah "dua penulis selesai dengan urutan terbalik" yang dijelaskan di atas. Jadi tetap pasang TTL sebagai jaring pengaman.

## Write-behind (write-back)

Pola ini untuk data yang sangat sering ditulis. Caranya: tulis ke Redis sekarang, lalu salin ke database **nanti** secara berkelompok.

Penulisan jadi sangat cepat. Risikonya: data yang belum sempat disalin ke database akan **hilang** kalau Redis kehilangannya (misalnya Redis crash). Jadi pakai pola ini hanya kalau kehilangan sedikit data masih bisa diterima.

Contoh yang umum: menghitung jumlah views artikel.

```go
// setiap ada view: satu perintah Redis yang cepat, tanpa database
rdb.Incr(ctx, "views:article:42")

// worker, setiap menit: pindahkan angkanya ke database
n, err := rdb.GetDel(ctx, "views:article:42").Int64()
if err == nil && n > 0 {
	if err := db.Exec("UPDATE articles SET views = views + ? WHERE id = ?", n, 42).Error; err != nil {
		rdb.IncrBy(ctx, "views:article:42", n) // kembalikan, coba lagi menit berikutnya
	}
}
```

`GetDel` membaca angkanya dan me-reset key (menghapusnya) dalam satu langkah **atomik**. Atomik artinya kedua langkah terjadi sekaligus, tidak bisa disela proses lain. Jadi views yang masuk di antara "baca" dan "reset" tidak akan hilang.

## Refresh-ahead

Pola ini memuat ulang key **sebelum** kadaluarsa, di background. Tujuannya supaya user tidak pernah kena miss.

Pola ini hanya layak untuk key panas yang mahal dimuat. Contohnya ada di bab Stampede, Penetration & Avalanche.

## Pilih yang mana

Mulai dengan **cache-aside + hapus key saat tulis + TTL**. Tambahkan pola lain hanya kalau ada alasan jelas:

| Situasi | Tambahkan |
| --- | --- |
| Kode cache yang sama diulang di banyak tempat | helper read-through |
| User harus langsung melihat perubahannya sendiri | write-through untuk data itu |
| Sangat banyak penulisan kecil (counter) | write-behind |
| Key panas yang miss-nya terasa berat | refresh-ahead |
