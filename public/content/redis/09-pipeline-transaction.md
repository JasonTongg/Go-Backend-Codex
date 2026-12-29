Keduanya mengirim banyak perintah dalam **1 round trip** jaringan. Bedanya, transaction menjalankan perintahnya sebagai satu blok yang tidak bisa diselipi perintah client lain.

**Pipeline**, untuk kecepatan:

```go
client.Pipelined(ctx, func(pipeliner redis.Pipeliner) error {
	pipeliner.SetEx(ctx, "name", "Eko", time.Second*5)
	pipeliner.SetEx(ctx, "address", "Indonesia", time.Second*5)
	return nil
})
```

**Transaction**, untuk konsistensi data (`MULTI ... EXEC`):

```go
client.TxPipelined(ctx, func(pipeliner redis.Pipeliner) error {
	pipeliner.SetEx(ctx, "name", "Joko", time.Second*5)
	pipeliner.SetEx(ctx, "address", "Cirebon", time.Second*5)
	return nil
})
```

Perintah di dalam fungsi dikumpulkan dulu, lalu dikirim sekaligus saat fungsi selesai. Pakai variabel `pipeliner`, bukan `client`, di dalam fungsi.

```anim
{
  "title": "Pipeline: perintah dikumpulkan, lalu dikirim dalam 1 round trip",
  "layout": "sequence",
  "nodes": [
    {"id": "fn", "label": "fungsi", "sub": "`pipeliner`"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"id": "queue", "from": "fn", "to": "fn", "label": "`SetEx` name, `SetEx` address: dikumpulkan dulu"},
    {"from": "fn", "to": "redis", "label": "semua perintah sekaligus"},
    {"from": "redis", "to": "fn", "label": "semua hasil", "dashed": true}
  ],
  "steps": [
    {"nodes": ["fn"], "edges": ["queue"], "text": "Di dalam fungsi, `pipeliner.SetEx(...)` belum dikirim; perintahnya dikumpulkan dulu."},
    {"nodes": ["redis"], "edges": ["fn>redis"], "token": {"edge": "fn>redis", "label": "2 perintah"}, "text": "Saat fungsi selesai, semua perintah dikirim sekaligus dalam **1 round trip**."},
    {"nodes": ["fn"], "edges": ["redis>fn"], "token": {"edge": "redis>fn", "label": "hasil"}, "text": "Semua hasil baru tersedia setelah `Pipelined` selesai, jadi perintah berikutnya tidak bisa memakai hasil perintah sebelumnya."}
  ]
}
```

|  | `Pipelined` | `TxPipelined` |
| --- | --- | --- |
| Tujuan | kecepatan | konsistensi data |
| 1 round trip | ya | ya |
| Bisa diselipi client lain | bisa | tidak |
| Rollback kalau gagal | tidak | tidak |
| Contoh | simpan cache 1000 produk | transfer poin A ke B |

Keduanya tidak cocok kalau perintah berikutnya butuh hasil perintah sebelumnya, karena semua hasil baru tersedia setelah fungsi selesai.

## Membaca hasil perintah di pipeline

Setiap perintah di dalam fungsi langsung mengembalikan `*Cmd`, tapi isinya masih kosong. Simpan ke variabel, lalu baca **setelah** `Pipelined` selesai.

```go
var incr *redis.IntCmd
var name *redis.StringCmd

cmds, err := client.Pipelined(ctx, func(pipe redis.Pipeliner) error {
	pipe.Set(ctx, "name", "Eko", 0)
	incr = pipe.Incr(ctx, "counter")
	name = pipe.Get(ctx, "name")
	// incr.Val() di sini masih 0, perintah belum dikirim
	return nil
})

err        // nil
incr.Val() // 1
name.Val() // "Eko"
len(cmds)  // 3, satu redis.Cmder per perintah, urut sesuai urutan ditulis
cmds[1]    // incr counter: 1
```

| Yang dikembalikan | Isinya |
| --- | --- |
| `cmds []redis.Cmder` | semua perintah, urut sesuai urutan ditulis |
| `err` | error dari perintah **pertama** yang gagal, `nil` kalau semua berhasil |

`err` juga berisi `redis.Nil` kalau ada `Get` ke key yang tidak ada. Kalau itu hal biasa, cek error per perintah dengan `name.Err()`.

## Pipeline tanpa fungsi

`Pipelined` dan `TxPipelined` punya versi manual: kumpulkan perintah, lalu kirim dengan `Exec`.

```go
pipe := client.Pipeline()
a := pipe.Incr(ctx, "counter")
b := pipe.Incr(ctx, "counter")
cmds, err := pipe.Exec(ctx) // baru dikirim di sini

a.Val(), b.Val() // 1, 2
len(cmds), err   // 2, nil

tx := client.TxPipeline() // sama, tapi dibungkus MULTI ... EXEC
c := tx.Incr(ctx, "counter")
tx.Exec(ctx)
c.Val() // 3
```

Cocok kalau perintahnya ditambahkan di dalam loop atau di beberapa fungsi berbeda.

## Kalau satu perintah gagal di transaction

Redis **tetap menjalankan perintah lain** di blok `MULTI ... EXEC`. Tidak ada rollback.

```go
client.Set(ctx, "name", "Eko", 0) // isinya teks, bukan angka

var set *redis.StatusCmd
var bad, ok *redis.IntCmd
_, err := client.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
	set = pipe.Set(ctx, "poin:a", 100, 0)
	bad = pipe.Incr(ctx, "name") // gagal: bukan angka
	ok = pipe.Incr(ctx, "counter")
	return nil
})

err       // ERR value is not an integer or out of range
set.Val() // "OK", poin:a tetap tersimpan 100
bad.Err() // ERR value is not an integer or out of range
ok.Val()  // 1, tetap dijalankan
```

`TxPipelined` hanya menjamin perintahnya jalan berurutan tanpa diselipi client lain. Cek datanya sebelum menulis, misalnya dengan `Watch`.

## Watch: transaksi dengan pengecekan

Contoh: transfer poin dari A ke B, tapi saldo A harus dicek dulu. Di antara `Get` dan `DecrBy`, client lain bisa mengubah saldo. `Watch` mengawasi key itu. Kalau key berubah sebelum `EXEC`, transaksi **dibatalkan** dengan `redis.TxFailedErr` dan tidak ada yang ditulis, lalu kita coba ulang.

```go
func transfer(from, to string, amount int) error {
	txf := func(tx *redis.Tx) error {
		// 1. baca saldo (pakai tx, bukan client)
		saldo, err := tx.Get(ctx, from).Int()
		if err != nil {
			return err
		}
		if saldo < amount {
			return errors.New("saldo tidak cukup")
		}
		// 2. tulis, hanya jadi kalau "from" belum diubah orang lain
		_, err = tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
			pipe.DecrBy(ctx, from, int64(amount))
			pipe.IncrBy(ctx, to, int64(amount))
			return nil
		})
		return err
	}

	for i := 0; i < 10; i++ { // coba ulang maksimal 10 kali
		err := client.Watch(ctx, txf, from) // awasi key "from"
		if err != redis.TxFailedErr {
			return err // nil = berhasil, atau error lain
		}
		// TxFailedErr: saldo diubah orang lain, ulangi
	}
	return errors.New("terlalu banyak percobaan")
}

// poin:a = 100, poin:b = 0
transfer("poin:a", "poin:b", 30)  // nil → poin:a = 70, poin:b = 30
transfer("poin:a", "poin:b", 500) // error "saldo tidak cukup"
// 5 goroutine transfer 10 bersamaan → poin:a = 20, poin:b = 80, tidak ada poin hilang
```

| Bagian | Gunanya |
| --- | --- |
| `client.Watch(ctx, fn, keys...)` | awasi key, lalu jalankan `fn` |
| `tx.Get(...)` | baca data di dalam `fn` |
| `tx.TxPipelined(...)` | tulis sebagai `MULTI ... EXEC` |
| `redis.TxFailedErr` | key berubah sebelum `EXEC`, error `redis: transaction failed` |


## Watch lebih detail

`Watch` **tidak mengunci** key. Client lain tetap bebas membaca dan menulis. Watch hanya bertanya saat `EXEC`: "apakah key ini ditulis orang lain sejak saya awasi?" Kalau ya, transaksi dibatalkan dan kita coba ulang. Cara ini disebut *optimistic locking*.

### Langkah demi langkah

```anim
{
  "title": "WATCH: transaksi dibatalkan kalau key ditulis client lain sebelum EXEC",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "client A", "sub": "transfer"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "client B"}
  ],
  "edges": [
    {"id": "watch", "from": "a", "to": "redis", "label": "`WATCH poin:a`"},
    {"id": "get", "from": "a", "to": "redis", "label": "`GET poin:a`"},
    {"id": "v100", "from": "redis", "to": "a", "label": "100", "dashed": true},
    {"from": "b", "to": "redis", "label": "`SET poin:a 50`"},
    {"id": "exec", "from": "a", "to": "redis", "label": "`MULTI` … `EXEC`"},
    {"id": "fail", "from": "redis", "to": "a", "label": "`TxFailedErr`", "dashed": true},
    {"id": "retry", "from": "a", "to": "redis", "label": "ulangi: `WATCH`, `GET`"},
    {"id": "v50", "from": "redis", "to": "a", "label": "50", "dashed": true}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["watch"], "token": {"edge": "watch", "label": "WATCH"}, "text": "Langkah 1: client A mengawasi `poin:a` dengan `WATCH`; key tidak dikunci."},
    {"nodes": ["a"], "edges": ["get", "v100"], "token": {"edge": "v100", "label": "100"}, "text": "Langkah 2: A membaca saldo, `GET poin:a` → 100."},
    {"nodes": ["b"], "edges": ["b>redis"], "token": {"edge": "b>redis", "label": "SET"}, "text": "Langkah 3: client B tetap bebas menulis, `SET poin:a 50`."},
    {"nodes": ["a"], "edges": ["exec"], "token": {"edge": "exec", "label": "EXEC"}, "text": "Langkah 4: A mengirim `MULTI`, `DECRBY`, `INCRBY`, `EXEC`."},
    {"nodes": ["a"], "edges": ["fail"], "token": {"edge": "fail", "label": "TxFailedErr"}, "text": "Langkah 5: `EXEC` ditolak dengan `redis.TxFailedErr`, karena `poin:a` ditulis sejak diawasi; tidak ada yang ditulis."},
    {"nodes": ["a"], "edges": ["retry", "v50"], "token": {"edge": "v50", "label": "50"}, "text": "Langkah 6: A mengulang dari langkah 1, sekarang `GET` → 50."}
  ]
}
```

| Kode Go | Perintah Redis |
| --- | --- |
| `client.Watch(ctx, fn, keys...)` | `WATCH key...`, lalu menjalankan `fn` |
| `tx.Get(...)` di dalam `fn` | `GET` di koneksi yang sama |
| `tx.TxPipelined(...)` | `MULTI ... EXEC` |
| selesai | `UNWATCH` otomatis kalau perlu |

### Apa yang membatalkan transaksi

Semua baris ini sudah dicoba di Redis lokal, dengan kejadian di antara `WATCH` dan `EXEC`:

| Kejadian | Dibatalkan? |
| --- | --- |
| client lain `SET` key dengan nilai baru | ya |
| client lain `SET` dengan nilai yang **sama persis** | ya, yang dihitung "ditulis", bukan "nilainya berubah" |
| client lain `Expire` atau `Del` key | ya |
| TTL key habis (expired) | ya |
| kita sendiri memanggil `tx.Set` di luar `TxPipelined` | ya |
| salah satu dari beberapa key yang di-watch berubah | ya |
| client lain hanya `Get` | tidak |
| key lain yang tidak di-watch berubah | tidak |

Cara mencoba `TxFailedErr` dengan sengaja: ubah key dari koneksi lain (`client`) di tengah fungsi.

```go
client.Set(ctx, "a", 100, 0)
client.Set(ctx, "b", 0, 0)

err := client.Watch(ctx, func(tx *redis.Tx) error {
	tx.Get(ctx, "a")
	client.Set(ctx, "a", 50, 0) // pura-pura jadi client lain

	_, err := tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
		pipe.Set(ctx, "b", 999, 0)
		return nil
	})
	return err
}, "a")

fmt.Println(err)                        // redis: transaction failed
fmt.Println(err == redis.TxFailedErr)   // true
fmt.Println(client.Get(ctx, "b").Val()) // "0", Set b tidak dijalankan

// Kejadian lain di tabel juga membatalkan. Pakai SALAH SATU baris pertama di fn:
err = client.Watch(ctx, func(tx *redis.Tx) error {
	client.Expire(ctx, "a", time.Minute) // client lain memasang TTL → batal
	// client.Del(ctx, "a")              // atau: client lain menghapus key → batal
	// tx.Set(ctx, "a", 50, 0)           // atau: tx menulis di luar TxPipelined → batal
	_, err := tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
		pipe.Set(ctx, "b", 999, 0) // tidak akan dijalankan
		return nil
	})
	return err
}, "a")
fmt.Println(err == redis.TxFailedErr) // true
```

### Watch beberapa key

```go
client.Watch(ctx, txf, "poin:a", "poin:b") // salah satu berubah → batal
```

Watch semua key yang kamu **baca untuk mengambil keputusan**. Key yang hanya ditulis tidak perlu di-watch.

### Error dari fungsi sendiri

Kalau `fn` mengembalikan error sendiri, `Watch` mengembalikan error itu apa adanya, dan tidak ada yang ditulis.

```go
err := client.Watch(ctx, func(tx *redis.Tx) error {
	return errors.New("saldo tidak cukup")
}, "poin:a")

fmt.Println(err)                      // saldo tidak cukup
fmt.Println(err == redis.TxFailedErr) // false → jangan diulang
```

Jadi di loop retry, ulangi **hanya** kalau `err == redis.TxFailedErr`.

### Contoh: stok tidak boleh minus

Stok 5, ada 20 pembeli bersamaan (goroutine).

```go
func beli(key string) error {
	for i := 0; i < 100; i++ {
		err := client.Watch(ctx, func(tx *redis.Tx) error {
			stok, err := tx.Get(ctx, key).Int()
			if err != nil {
				return err
			}
			if stok <= 0 {
				return errors.New("stok habis")
			}
			_, err = tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
				pipe.Decr(ctx, key)
				return nil
			})
			return err
		}, key)
		if err != redis.TxFailedErr {
			return err
		}
	}
	return errors.New("terlalu banyak percobaan")
}

// client.Set(ctx, "stok", 5, 0), lalu 20 goroutine memanggil beli("stok")
// hasil: 5 sukses, 15 "stok habis", stok akhir 0
```

Tanpa `Watch` (`Get` lalu `Decr` biasa), hasilnya 20 sukses dan stok akhir **-15**, karena semua pembeli membaca stok 5 sebelum ada yang mengurangi. Dengan `Watch`, transaksi yang kalah balapan dibatalkan dan diulang. Di uji coba ada 44 pengulangan; angkanya beda tiap run.

### Aturan penting

- Baca pakai `tx`, tulis hanya di dalam `tx.TxPipelined`. `tx.Set` di luar pipeline langsung dijalankan, tidak ikut transaksi, dan membatalkan transaksimu sendiri.
- Batasi jumlah retry supaya tidak loop selamanya kalau key sangat sering diubah.
- Jangan kerjakan hal lama di dalam `fn` (panggil API, query database). Makin lama jarak `WATCH` ke `EXEC`, makin sering gagal.
- Tidak perlu `Unwatch` manual. go-redis membereskannya saat `Watch` selesai.

### Kapan pakai apa

| Kebutuhan | Pakai |
| --- | --- |
| banyak perintah sekali kirim, tanpa cek | `Pipelined` |
| beberapa tulis harus jalan bersama tanpa diselipi | `TxPipelined` |
| cek data dulu, baru tulis (saldo, stok, kuota) | `Watch` + `TxPipelined` |
| tambah atau kurang angka tanpa syarat | `Incr` / `DecrBy` saja, sudah atomic |
| hanya satu proses yang boleh jalan (job, cron) | lock dengan `SetNX` |
