**Invalidasi** artinya membuang salinan di cache yang isinya sudah tidak sama dengan database. Contoh: harga produk diubah dari 10.000 jadi 12.000 di database, tapi cache masih menyimpan 10.000. Salinan itu harus dibuang.

Cara default yang aman: **tulis ke database, commit, lalu hapus key cache**. Ditambah TTL sebagai jaring pengaman, supaya kalau ada yang terlewat, datanya tetap hilang sendiri saat kadaluarsa.

> "There are only two hard things in Computer Science: cache invalidation and naming things." — Phil Karlton

(Artinya: "Hanya ada dua hal yang sulit di ilmu komputer: invalidasi cache dan memberi nama.")

## Empat strategi

Ada empat cara untuk menjaga cache tetap sesuai dengan database. Bedanya ada di seberapa lama data bisa basi dan seberapa rumit caranya.

| Strategi | Caranya | Basi paling lama | Kerumitan |
| --- | --- | --- | --- |
| Hanya TTL | tidak melakukan apa-apa saat tulis, tunggu kadaluarsa | sepanjang TTL | paling rendah |
| Hapus saat tulis | setelah tulis DB, `Del` key | hampir 0 | rendah (**disarankan**) |
| Update saat tulis | setelah tulis DB, `Set` nilai baru | hampir 0, ada risiko race | sedang |
| Event / CDC | listener perubahan database yang menghapus key | sebesar jeda event | tinggi |

Penjelasan singkat:

- **Hanya TTL**: cukup untuk data yang boleh telat. Contoh: dashboard, laporan, kurs dari pihak luar.
- **Hapus saat tulis**: pilihan yang disarankan untuk kebanyakan kasus.
- **Update saat tulis**: punya masalah *race* (dua proses berebut, hasil akhirnya tergantung siapa yang selesai terakhir). Dua penulis bisa selesai dengan urutan terbalik dan meninggalkan nilai lama di cache. Kalau caranya menghapus, nilai yang salah tidak pernah bisa masuk.
- **Event / CDC** (*Change Data Capture*, artinya "menangkap setiap perubahan data"): contohnya Debezium yang membaca binlog MySQL (catatan semua perubahan) lalu mengirimnya ke Kafka. Dipakai kalau ada service atau script lain yang juga menulis ke database. Kode invalidasi di aplikasi kita tidak tahu perubahan yang mereka buat.

## Urutan itu penting: database dulu, baru hapus

Urutan "ubah database" dan "hapus cache" kelihatannya sepele, tapi kalau terbalik, cache bisa terisi nilai lama. Dua tabel di bawah membandingkan keduanya. Bayangkan ada satu **penulis** (yang mengubah data) dan satu **pembaca** (yang membaca data) yang jalan bersamaan.

### Salah: hapus dulu, baru update DB

```anim
{
  "title": "Salah: hapus dulu, baru update DB",
  "layout": "sequence",
  "nodes": [
    {"id": "w", "label": "penulis"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"},
    {"id": "r", "label": "pembaca"}
  ],
  "edges": [
    {"from": "w", "to": "redis", "label": "`DEL product:42`"},
    {"from": "r", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "r", "label": "miss", "dashed": true},
    {"from": "r", "to": "db", "label": "`SELECT`"},
    {"from": "db", "to": "r", "label": "nilai lama", "dashed": true},
    {"from": "w", "to": "db", "label": "`UPDATE` + commit"},
    {"id": "set", "from": "r", "to": "redis", "label": "`SET product:42`"}
  ],
  "steps": [
    {"nodes": ["w"], "edges": ["w>redis"], "token": {"edge": "w>redis", "label": "DEL"}, "text": "Waktu 1: penulis menghapus `product:42` dari cache lebih dulu."},
    {"nodes": ["r"], "edges": ["r>redis", "redis>r"], "token": {"edge": "redis>r", "label": "miss"}, "text": "Waktu 2: pembaca melakukan `GET` dan mendapat miss."},
    {"nodes": ["r"], "edges": ["r>db", "db>r"], "token": {"edge": "db>r", "label": "lama"}, "text": "Waktu 3: pembaca `SELECT` dan mendapat nilai **lama**, karena penulis belum commit."},
    {"nodes": ["w", "db"], "edges": ["w>db"], "token": {"edge": "w>db", "label": "UPDATE"}, "text": "Waktu 4: penulis baru `UPDATE` dan commit."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "lama"}, "text": "Waktu 5: pembaca menyimpan nilai **lama** itu ke `product:42`."}
  ]
}
```

Hasilnya: cache sekarang berisi nilai lama sampai TTL habis.

### Benar: update DB, baru hapus

```anim
{
  "title": "Benar: update DB, baru hapus",
  "layout": "sequence",
  "nodes": [
    {"id": "w", "label": "penulis"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"},
    {"id": "r", "label": "pembaca"}
  ],
  "edges": [
    {"from": "w", "to": "db", "label": "`UPDATE` + commit"},
    {"from": "w", "to": "redis", "label": "`DEL product:42`"},
    {"from": "r", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "r", "label": "miss", "dashed": true},
    {"from": "r", "to": "db", "label": "`SELECT`"},
    {"from": "db", "to": "r", "label": "nilai baru", "dashed": true},
    {"id": "set", "from": "r", "to": "redis", "label": "`SET product:42`"}
  ],
  "steps": [
    {"nodes": ["w", "db"], "edges": ["w>db"], "token": {"edge": "w>db", "label": "UPDATE"}, "text": "Waktu 1: penulis `UPDATE` dan commit lebih dulu."},
    {"nodes": ["w"], "edges": ["w>redis"], "token": {"edge": "w>redis", "label": "DEL"}, "text": "Waktu 2: penulis menghapus `product:42` dari cache."},
    {"nodes": ["r"], "edges": ["r>redis", "redis>r"], "token": {"edge": "redis>r", "label": "miss"}, "text": "Waktu 3: pembaca melakukan `GET` dan mendapat miss."},
    {"nodes": ["r"], "edges": ["r>db", "db>r"], "token": {"edge": "db>r", "label": "baru"}, "text": "Waktu 4: pembaca `SELECT` dan mendapat nilai **baru**."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "baru"}, "text": "Waktu 5: pembaca menyimpan nilai baru ke `product:42`."}
  ]
}
```

### Race langka yang masih tersisa (lanjutan, boleh dilewati dulu)

Walaupun urutannya sudah benar, masih ada satu kasus yang bisa terjadi:

1. Pembaca mengambil nilai lama dari database **sebelum** penulis meng-update.
2. Penulis meng-update database dan menghapus key.
3. Pembaca baru menulis nilai lama tadi ke cache **setelah** key dihapus.

```anim
{
  "title": "Race langka: pembaca yang lambat menulis nilai lama setelah key dihapus",
  "layout": "sequence",
  "nodes": [
    {"id": "w", "label": "penulis"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "DB"},
    {"id": "r", "label": "pembaca"}
  ],
  "edges": [
    {"from": "r", "to": "db", "label": "`SELECT`"},
    {"from": "db", "to": "r", "label": "nilai lama", "dashed": true},
    {"from": "w", "to": "db", "label": "`UPDATE` + commit"},
    {"from": "w", "to": "redis", "label": "`DEL`"},
    {"id": "set", "from": "r", "to": "redis", "label": "`SET` nilai lama"}
  ],
  "steps": [
    {"nodes": ["r"], "edges": ["r>db", "db>r"], "token": {"edge": "db>r", "label": "lama"}, "text": "Pembaca mengambil nilai lama dari database **sebelum** penulis meng-update."},
    {"nodes": ["w", "db"], "edges": ["w>db"], "token": {"edge": "w>db", "label": "UPDATE"}, "text": "Penulis meng-update database."},
    {"nodes": ["w"], "edges": ["w>redis"], "token": {"edge": "w>redis", "label": "DEL"}, "text": "Penulis menghapus key di cache."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "lama"}, "text": "Pembaca baru menulis nilai lama tadi ke cache **setelah** key dihapus."},
    {"nodes": ["redis"], "text": "Ini jarang terjadi; TTL membuang nilai lama itu paling lambat saat kadaluarsa."}
  ]
}
```

Ini hanya terjadi kalau pembaca lebih lambat daripada seluruh proses tulis, jadi jarang. Cara mengatasinya:

- **TTL**: nilai lama itu paling lambat hilang saat kadaluarsa.
- **Delayed double delete** (hapus dua kali dengan jeda): hapus key sekali lagi sesaat kemudian.

```go
rdb.Del(ctx, key)
time.AfterFunc(time.Second, func() {
	rdb.Del(context.Background(), key) // membersihkan nilai lama dari pembaca yang lambat
})
```

## Di dalam transaction: hapus setelah commit

*Transaction* adalah sekumpulan perubahan database yang harus berhasil semua atau batal semua. Selama transaction belum di-*commit* (disimpan permanen), koneksi lain masih melihat data lama.

Masalahnya: kalau key dihapus **di dalam** transaction, pembaca lain bisa langsung memuat data lama dari database dan menyimpannya lagi ke cache. Jadi hapus key **setelah** commit.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Save(&product).Error; err != nil {
		return err
	}
	return tx.Create(&history).Error
})
if err != nil {
	return err
}

// baru sekarang perubahannya terlihat oleh semua orang
rdb.Del(ctx, productKey(product.ID))
```

Bonusnya: kalau transaction dibatalkan (rollback), tidak ada key yang perlu dihapus.

## Satu perubahan, banyak key

Satu perubahan data sering memengaruhi lebih dari satu key. Contoh: mengedit satu produk juga mengubah daftar produk dan hasil pencarian yang memuat produk itu. Karena itu, buat daftar key apa saja yang terpengaruh untuk setiap jenis perubahan.

| Perubahan | Key yang harus dibuang |
| --- | --- |
| Produk 42 diedit | `product:v1:42`, semua daftar produk (counter versi), hasil pencarian |
| Produk pindah kategori | yang di atas + daftar kedua kategori |
| User ganti role | `user:v1:1001:permissions`, `user:v1:1001` |
| Kategori diganti nama | `categories:v1`, detail produk yang menampilkan nama kategori |

Untuk daftar dan hasil pencarian, menghapus key satu per satu tidak bisa. Kita tidak tahu halaman mana saja yang berisi produk itu. Solusinya: pakai **counter versi** grup dari bab Desain Key & TTL, atau TTL yang pendek.

```go
func (s *ProductService) Update(ctx context.Context, p *Product) error {
	if err := s.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	pipe := s.rdb.Pipeline()
	pipe.Del(ctx, productKey(p.ID))
	pipe.Incr(ctx, "shop:products:ver") // semua daftar dan pencarian produk sekarang usang
	if _, err := pipe.Exec(ctx); err != nil {
		log.Printf("invalidate product %d: %v", p.ID, err)
	}
	return nil
}
```

## Kalau hapusnya gagal

Kadang perintah hapus ke Redis gagal (misalnya Redis sedang bermasalah). Pada saat itu database sudah ter-update.

Jadi jangan kembalikan error ke user. Kalau user melihat error, mereka akan mencoba lagi, dan data di-update dua kali. Pilih salah satu cara ini:

| Pendekatan | Kapan |
| --- | --- |
| Catat di log, biarkan TTL yang memperbaiki | TTL pendek, sedikit basi tidak masalah |
| Coba ulang beberapa kali | gangguan Redis yang singkat |
| Outbox: simpan "hapus key X" di transaction DB yang sama; worker yang menjalankannya | data tidak boleh basi sama sekali |

*Outbox* artinya: perintah "hapus key X" dicatat di tabel database, di transaction yang sama dengan perubahan datanya. Lalu ada worker (proses terpisah) yang membaca tabel itu dan menjalankan perintah hapusnya, dan mencoba lagi sampai berhasil.

## Penulis lain ke database yang sama

Kode invalidasi kita hanya jalan kalau **kode kita sendiri** yang menulis ke database. Perubahan dari tempat lain tidak menghapus cache apa pun. Contohnya: panel admin, migrasi, service lain, atau `UPDATE` manual lewat database client.

Cara melindungi diri:

- Pilih TTL yang masih bisa diterima sebagai kemungkinan terburuk (data basi paling lama sepanjang TTL), dan
- untuk data penting: pakai CDC (event yang datang dari database itu sendiri), atau sediakan endpoint admin untuk menghapus satu key atau satu grup secara manual.
