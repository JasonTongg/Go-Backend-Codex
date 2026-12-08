HyperLogLog menghitung jumlah item **unik** tanpa menyimpan itemnya. Memorinya maksimal sekitar 12 KB, berapa pun jumlah datanya.

**Dipakai untuk:** menghitung pengunjung unik harian di website besar.

```go
// 9 nama ditambahkan, 6 yang unik
client.PFAdd(ctx, "visitors", "eko", "kurniawan", "khannedy")
client.PFAdd(ctx, "visitors", "eko", "budi", "joko")
client.PFAdd(ctx, "visitors", "budi", "joko", "rully")

client.PFCount(ctx, "visitors").Val() // int64(6)
```

Hasilnya **perkiraan** (error sekitar 0,81%), dan daftar item tidak bisa diambil kembali. Kalau perlu jumlah yang pasti atau daftar itemnya, pakai Set.

## Method HyperLogLog lainnya

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `PFAdd(ctx, key, item...)` | tambah item | `int64`: `1` kalau perkiraan jumlahnya berubah, `0` kalau tidak |
| `PFCount(ctx, key...)` | perkiraan jumlah item unik; banyak key = gabungan tanpa duplikat | `int64` |
| `PFMerge(ctx, tujuan, key...)` | gabungkan beberapa HyperLogLog ke key baru | `"OK"` |

```go
client.PFAdd(ctx, "visitors:senin", "eko", "budi", "joko").Val() // 1, ada item baru
client.PFAdd(ctx, "visitors:senin", "eko", "budi").Val()         // 0, semua sudah pernah
client.PFAdd(ctx, "visitors:senin", "eko", "rully").Val()        // 1, rully baru

client.PFAdd(ctx, "visitors:selasa", "eko", "budi", "andi", "siti")

client.PFCount(ctx, "visitors:senin").Val()                     // 4
client.PFCount(ctx, "visitors:selasa").Val()                    // 4
client.PFCount(ctx, "visitors:senin", "visitors:selasa").Val()  // 6, eko & budi tidak dihitung dua kali
```

`PFCount` dengan banyak key hanya menghitung, tidak menyimpan. Kalau gabungannya mau disimpan (misalnya pengunjung harian → mingguan), pakai `PFMerge`:

```go
client.PFMerge(ctx, "visitors:minggu-1", "visitors:senin", "visitors:selasa").Val() // "OK"
client.PFCount(ctx, "visitors:minggu-1").Val()                                      // 6
```

Key yang tidak ada dianggap kosong: `PFCount` menghasilkan `0`, bukan error.

## Hemat memori dibanding Set

Hasil uji di Redis lokal dengan 100.000 user berbeda:

| | Set (`SAdd`) | HyperLogLog (`PFAdd`) |
| --- | --- | --- |
| Jumlah | `SCard` = 100000 (pasti) | `PFCount` = 100165 (perkiraan, selisih 0,17%) |
| Memori | sekitar 5,5 MB | sekitar 14 KB |
| Bisa ambil daftar item | ya (`SMembers`) | tidak |
| Cek satu item sudah ada | ya (`SIsMember`) | tidak |
