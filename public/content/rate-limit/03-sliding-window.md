Fixed window punya masalah burst di pergantian window: user bisa lolos sampai 2× batas. **Sliding window** menghilangkan masalah itu.

Bedanya, jendelanya tidak dipotong per menit seperti 10:00–10:01. Jendelanya selalu "N detik terakhir dari sekarang", dan ikut bergeser setiap saat.

Contoh dengan batas 100 per menit (jendela = 60 detik terakhir):

| Sekarang jam | Request yang dihitung |
| --- | --- |
| 10:00:30 | dari 09:59:30 sampai 10:00:30 |
| 10:00:31 | dari 09:59:31 sampai 10:00:31 |

Ada dua versi:

- **Sliding window log**: tepat, tapi boros memori.
- **Sliding window counter**: perkiraan, tapi hemat memori.

## Sliding window log

Idenya: catat waktu setiap request. Untuk tahu berapa request dalam 1 menit terakhir, buang catatan yang lebih tua dari 1 menit, lalu hitung sisanya.

Catatannya disimpan di **Sorted Set**. Sorted Set adalah tipe data Redis berisi daftar anggota yang unik. Setiap anggota punya angka (**score**), dan daftarnya selalu terurut berdasarkan angka itu. Di sini:

- satu request = satu anggota
- score = waktu request dalam milidetik
- jumlah anggota yang tersisa setelah dibersihkan = jumlah request di window

Langkah-langkahnya:

```anim
{
  "title": "Sliding window log: catat dulu, baru hitung",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis", "sub": "Sorted Set"}
  ],
  "edges": [
    {"id": "old", "from": "app", "to": "redis", "label": "`ZREMRANGEBYSCORE`"},
    {"id": "add", "from": "app", "to": "redis", "label": "`ZADD`"},
    {"id": "card", "from": "app", "to": "redis", "label": "`ZCARD`"},
    {"id": "exp", "from": "app", "to": "redis", "label": "`PEXPIRE`"},
    {"from": "redis", "to": "app", "label": "jumlah", "dashed": true},
    {"id": "rem", "from": "app", "to": "redis", "label": "`ZREM`"}
  ],
  "steps": [
    {"nodes": ["redis"], "edges": ["old"], "token": {"edge": "old", "label": "lama"}, "text": "1. Buang catatan request yang sudah di luar window dengan `ZREMRANGEBYSCORE`."},
    {"nodes": ["redis"], "edges": ["add"], "token": {"edge": "add", "label": "request ini"}, "text": "2. Catat request ini dengan `ZADD`; score-nya waktu request dalam milidetik."},
    {"nodes": ["redis"], "edges": ["card"], "token": {"edge": "card", "label": "ZCARD"}, "text": "3. Hitung request di window dengan `ZCARD`."},
    {"nodes": ["redis"], "edges": ["exp"], "token": {"edge": "exp", "label": "PEXPIRE"}, "text": "4. `PEXPIRE` membuat key terhapus sendiri kalau user berhenti mengirim."},
    {"nodes": ["app"], "edges": ["redis>app"], "token": {"edge": "redis>app", "label": "jumlah"}, "text": "Langkah 1–4 dikirim sebagai satu paket dengan `TxPipeline`, lalu jumlahnya kembali ke aplikasi."},
    {"nodes": ["redis"], "edges": ["rem"], "token": {"edge": "rem", "label": "ZREM"}, "text": "5. Kalau lewat batas, catatan request ini dihapus lagi dengan `ZREM`, jadi request yang ditolak tidak ikut dihitung."}
  ]
}
```

Polanya sama seperti fixed window: **catat dulu, baru hitung**. Langkah 1–4 dikirim sebagai satu paket dengan `TxPipeline`, jadi dua request yang datang bersamaan tidak bisa mendapat hitungan yang sama. Tidak perlu Lua script.

```go
// SlidingWindow menghitung request dalam `window` terakhir dari sekarang.
func SlidingWindow(ctx context.Context, rdb *redis.Client, key string, limit int64, window time.Duration) (bool, error) {
	now := time.Now().UnixMilli()
	oldest := now - window.Milliseconds()
	member := uuid.NewString() // id unik untuk request ini

	pipe := rdb.TxPipeline()
	pipe.ZRemRangeByScore(ctx, key, "-inf", strconv.FormatInt(oldest, 10)) // buang request yang sudah lewat
	pipe.ZAdd(ctx, key, redis.Z{Score: float64(now), Member: member})      // catat request ini
	count := pipe.ZCard(ctx, key)                                          // hitung isi window
	pipe.PExpire(ctx, key, window)                                         // key hilang kalau user berhenti
	if _, err := pipe.Exec(ctx); err != nil {
		return false, err
	}

	if count.Val() > limit {
		rdb.ZRem(ctx, key, member) // ditolak: hapus lagi catatannya, supaya tidak ikut dihitung
		return false, nil
	}
	return true, nil
}
```

**Penjelasan singkat:**

- `now` dan `oldest`: waktu sekarang dan awal window, dalam milidetik. Semua catatan yang lebih tua dari `oldest` dibuang.
- `member`: id unik untuk request ini. Anggota Sorted Set harus unik; kalau dua request memakai id yang sama, keduanya terhitung satu.
- `count.Val() > limit`: kalau sudah lewat batas, catatan request ini dihapus lagi dengan `ZRem`. Jadi request yang ditolak tidak ikut dihitung, dan user yang terus mengirim saat diblokir tidak memperpanjang blokirnya.

Hasilnya:

```go
// batas 3 request per 2 detik
// t=0s    #1 true   #2 true
// t=1.2s  #3 true   #4 false  #5 false   → ZCard = 3, request yang ditolak tidak disimpan
// t=2.1s  #6 true   #7 true   #8 false   → #1 dan #2 (t=0s) sudah keluar dari window,
//                                          #3 (t=1.2s) masih di dalam
```

Waktunya diambil dari jam server aplikasi (`time.Now()`). Kalau server aplikasinya lebih dari satu, pastikan jamnya sinkron (lihat [Kesalahan Umum](#rate-limit--kesalahan-umum)).

| Kelebihan | Kekurangan |
| --- | --- |
| tepat, tanpa burst di pergantian window | memori: 1 entri per request di dalam window |
| | batas besar terasa berat: 10.000/jam × 100.000 user = sampai 1 miliar entri |

## Sliding window counter

Ini jalan tengah antara fixed window dan log. Tujuannya: hampir setepat log, tapi hemat memori seperti fixed window.

Caranya, simpan **dua counter fixed window**: counter window sekarang dan counter window sebelumnya. Lalu perkirakan jumlah request di jendela bergerak dengan rumus ini:

```text
perkiraan = counter_sebelumnya × (1 − bagian_window_sekarang_yang_sudah_lewat) + counter_sekarang
```

Contoh: batas 100 per menit. Sekarang detik ke-15 di menit ini, jadi 25% window sudah lewat. Menit lalu ada 80 request, menit ini 30.

```text
perkiraan = 80 × (1 − 0,25) + 30 = 60 + 30 = 90   → di bawah 100, request diizinkan
```

Kenapa hanya 75% dari menit lalu yang dihitung? Karena jendela "60 detik terakhir" sekarang hanya mencakup 45 detik terakhir dari menit lalu, yaitu 75% dari menit itu.

Rumus ini menganggap request di window sebelumnya tersebar rata. Hasilnya tidak tepat 100%, tapi cukup dekat. Kelebihannya, hanya butuh 2 counter per identitas, berapa pun batasnya.

Cara membuatnya (tanpa kode lengkap di sini):

- Pakai key `rate:api:user:42:{nomor_window}`.
- Buat satu Lua script yang membaca kedua counter dan menghitung perkiraan.
- Kalau diizinkan, baru jalankan `INCR` + `PEXPIRE` (2 × window).

## Log atau counter

|  | Sliding window log | Sliding window counter |
| --- | --- | --- |
| Akurasi | tepat | perkiraan, mendekati tepat |
| Memori per identitas | 1 entri per request di window | 2 counter |
| Struktur Redis | Sorted Set | 2 String |
| Cocok untuk | batas kecil yang harus tepat (OTP, transfer) | batas besar, traffic tinggi |

**Gampangnya:** batas kecil yang harus tepat, pakai log. Batas besar dengan traffic tinggi, pakai counter.
