Stream adalah log pesan yang **tersimpan** di Redis. Producer menambah pesan, lalu consumer di dalam consumer group membaca dan membagi pekerjaannya.

**Dipakai untuk:** antrian job (kirim email, proses order) dan event log yang tidak boleh hilang.

Jalankan dengan urutan ini:

1. `TestPublishStream`: producer menambah pesan.
2. `TestCreateConsumerGroup`: buat group dan consumer (cukup sekali).
3. `TestGetStream`: consumer membaca pesan.

**Langkah 1: publish pesan**

```go
for i := 0; i < 10; i++ {
	client.XAdd(ctx, &redis.XAddArgs{
		Stream: "members",
		Values: map[string]interface{}{
			"name":    "Eko",
			"address": "Indonesia",
		},
	})
}
```

**Langkah 2: buat consumer group**

```go
// "0" = mulai dari pesan pertama, "$" = hanya pesan baru
client.XGroupCreate(ctx, "members", "group-1", "0")
client.XGroupCreateConsumer(ctx, "members", "group-1", "consumer-1")
client.XGroupCreateConsumer(ctx, "members", "group-1", "consumer-2")
```

**Langkah 3: baca pesan**

```go
result := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"members", ">"}, // ">" = pesan yang belum diambil siapa pun
	Count:    2,                         // maksimal 2 pesan
	Block:    time.Second * 5,           // tunggu maksimal 5 detik kalau kosong
}).Val()

for _, stream := range result {               // per stream
	for _, message := range stream.Messages {  // per pesan
		fmt.Println(message.Values)            // map[address:Indonesia name:Eko]
	}
}
```

Catatan penting:

- Dalam satu group, setiap pesan hanya diterima **satu** consumer. Group yang berbeda menerima salinan semua pesan.
- Redis ingat pesan mana yang sudah dibagikan. Run berikutnya mendapat pesan 3–4, lalu 5–6, dan seterusnya.
- `XGroupCreate` gagal dengan `BUSYGROUP` kalau group sudah ada.
- Di aplikasi sungguhan, panggil `XAck` setelah pesan selesai diproses. Tanpa itu, pesan tetap berstatus pending.
- Reset stream: `redis-cli DEL members`.

## XAdd: ID dan batas panjang

```go
id, err := client.XAdd(ctx, &redis.XAddArgs{
	Stream: "orders",
	ID:     "*",  // boleh dikosongkan, Redis membuat ID otomatis
	MaxLen: 1000, // simpan maksimal 1000 pesan terbaru
	Approx: true, // pemangkasan kira-kira (~), lebih ringan
	Values: map[string]interface{}{"order": "1"},
}).Result()
// id = "1733…-0" (waktu dalam milidetik, lalu nomor urut)
```

| Field | Isinya |
| --- | --- |
| `Stream` | nama key stream |
| `ID` | kosong atau `"*"` = otomatis |
| `Values` | isi pesan, biasanya `map[string]interface{}` |
| `MaxLen` | buang pesan paling lama kalau jumlahnya lebih dari N |
| `Approx` | `true` = jumlahnya bisa sedikit lebih dari `MaxLen`, tapi lebih ringan |

Contoh hasil: stream berisi 5 pesan, lalu `XAdd` dengan `MaxLen: 3` (tanpa `Approx`) → `XLen` jadi 3.

## Membaca isi stream

```go
client.XLen(ctx, "orders").Val() // int64(3), jumlah pesan

// semua pesan, lama ke baru ("-" = paling awal, "+" = paling akhir)
msgs := client.XRange(ctx, "orders", "-", "+").Val()
for _, m := range msgs {
	fmt.Println(m.ID, m.Values) // 1733…-0 map[order:4]
}

client.XRangeN(ctx, "orders", "-", "+", 2).Val()             // 2 pesan pertama
client.XRevRangeN(ctx, "orders", "+", "-", 1).Val()[0].Values // map[order:6], pesan terbaru
```

`XRange` dan `XRevRange` hanya membaca. Pesan tidak dihapus dan tidak dicatat sebagai sudah dibaca. Urutan argumen `XRevRange` terbalik: `"+"` dulu, lalu `"-"`.

## XRead: membaca tanpa consumer group

Cocok kalau setiap pembaca harus menerima **semua** pesan.

```go
// dari awal, maksimal 2 pesan
res := client.XRead(ctx, &redis.XReadArgs{
	Streams: []string{"orders", "0"},
	Count:   2,
}).Val()
res[0].Stream             // "orders"
len(res[0].Messages)      // 2
res[0].Messages[0].Values // map[order:4]

// tunggu pesan BARU saja, maksimal 2 detik
res, err := client.XRead(ctx, &redis.XReadArgs{
	Streams: []string{"orders", "$"},
	Block:   2 * time.Second,
}).Result()
// ada XAdd dalam 2 detik → res[0].Messages[0].Values = map[order:7]
// tidak ada pesan baru → err = redis.Nil
```

| ID di `Streams` | Artinya |
| --- | --- |
| `"0"` | dari pesan pertama |
| `"$"` | hanya pesan yang masuk setelah perintah ini |
| ID pesan, misalnya `"1733…-0"` | pesan sesudah ID itu |

Redis tidak mengingat posisi baca `XRead`. Simpan ID pesan terakhir yang diterima, lalu pakai di panggilan berikutnya.

## XAck dan pesan pending

Setelah `XReadGroup`, pesan berstatus **pending** sampai consumer memanggil `XAck`.

```go
res := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"orders", ">"},
	Count:    2,
}).Val()

p := client.XPending(ctx, "orders", "group-1").Val()
p.Count     // 2, total pending di group
p.Consumers // map[consumer-1:2], pending per consumer

m := res[0].Messages[0]
// ... proses pesan ...
client.XAck(ctx, "orders", "group-1", m.ID).Val() // 1 = berhasil di-ack
client.XAck(ctx, "orders", "group-1", m.ID).Val() // 0 = sudah di-ack sebelumnya

client.XPending(ctx, "orders", "group-1").Val().Count // 1

// detail per pesan
list := client.XPendingExt(ctx, &redis.XPendingExtArgs{
	Stream: "orders",
	Group:  "group-1",
	Start:  "-",
	End:    "+",
	Count:  10,
}).Val()
for _, x := range list {
	fmt.Println(x.ID, x.Consumer, x.Idle, x.RetryCount) // 1733…-1 consumer-1 153ms 1
}
```

| Field `XPendingExt` | Artinya |
| --- | --- |
| `ID` | ID pesan |
| `Consumer` | consumer yang memegang pesan |
| `Idle` | lama sejak pesan terakhir dikirim |
| `RetryCount` | sudah berapa kali pesan dikirim |

## Mengambil alih pesan yang macet

Kalau consumer mati sebelum `XAck`, pesannya tetap pending atas nama consumer itu. Consumer lain bisa mengambil alih pesan yang sudah lama menganggur.

```go
// ambil alih ID tertentu yang idle lebih dari 1 menit
msgs := client.XClaim(ctx, &redis.XClaimArgs{
	Stream:   "orders",
	Group:    "group-1",
	Consumer: "consumer-2",
	MinIdle:  time.Minute,
	Messages: []string{"1733…-1"},
}).Val()
msgs[0].Values // map[order:5], sekarang milik consumer-2

// atau cari otomatis semua yang idle lebih dari 1 menit
msgs, next, err := client.XAutoClaim(ctx, &redis.XAutoClaimArgs{
	Stream:   "orders",
	Group:    "group-1",
	Consumer: "consumer-3",
	MinIdle:  time.Minute,
	Start:    "0",
	Count:    10,
}).Result()
// len(msgs) = 1, next = "0-0" (sudah tidak ada lagi yang perlu dicek)
```

Setelah diambil alih, proses pesannya lalu `XAck` seperti biasa. `XAutoClaim` butuh Redis 6.2 ke atas.

## Alur kerja consumer

1. Baca pesan baru dengan `XReadGroup` dan ID `">"`.
2. Proses pesannya.
3. Panggil `XAck` dengan ID pesan itu.
4. Saat aplikasi restart, baca dulu dengan ID `"0"`. Hasilnya pesan milik consumer ini yang masih pending, jadi tidak ada pekerjaan yang terlewat.
5. Sesekali jalankan `XAutoClaim` untuk mengambil pesan dari consumer yang sudah mati.

```anim
{
  "title": "Alur kerja consumer di consumer group",
  "layout": "sequence",
  "nodes": [
    {"id": "c", "label": "consumer"},
    {"id": "redis", "label": "Redis", "sub": "stream"}
  ],
  "edges": [
    {"id": "read", "from": "c", "to": "redis", "label": "`XReadGroup \">\"`"},
    {"id": "msg", "from": "redis", "to": "c", "label": "pesan baru", "dashed": true},
    {"id": "work", "from": "c", "to": "c", "label": "proses pesan"},
    {"id": "ack", "from": "c", "to": "redis", "label": "`XAck`"},
    {"id": "restart", "from": "c", "to": "redis", "label": "`XReadGroup \"0\"`"},
    {"id": "pend", "from": "redis", "to": "c", "label": "pesan pending", "dashed": true},
    {"id": "claim", "from": "c", "to": "redis", "label": "`XAutoClaim`"}
  ],
  "steps": [
    {"nodes": ["c"], "edges": ["read"], "token": {"edge": "read", "label": "\">\""}, "text": "Consumer membaca pesan baru dengan `XReadGroup` dan ID `\">\"`."},
    {"nodes": ["c"], "edges": ["msg"], "token": {"edge": "msg", "label": "pesan"}, "text": "Setelah `XReadGroup`, pesan berstatus pending sampai consumer memanggil `XAck`."},
    {"nodes": ["c"], "edges": ["work"], "text": "Consumer memproses pesannya."},
    {"nodes": ["redis"], "edges": ["ack"], "token": {"edge": "ack", "label": "ID"}, "text": "Consumer memanggil `XAck` dengan ID pesan itu."},
    {"nodes": ["c"], "edges": ["restart"], "token": {"edge": "restart", "label": "\"0\""}, "text": "Saat aplikasi restart, consumer membaca dulu dengan ID `\"0\"`."},
    {"nodes": ["c"], "edges": ["pend"], "token": {"edge": "pend", "label": "pending"}, "text": "Hasilnya pesan milik consumer ini yang masih pending, jadi tidak ada pekerjaan yang terlewat."},
    {"nodes": ["redis"], "edges": ["claim"], "token": {"edge": "claim", "label": "XAutoClaim"}, "text": "Sesekali `XAutoClaim` mengambil pesan dari consumer yang sudah mati."}
  ]
}
```

```go
// langkah 4: pesan pending milik sendiri
own := client.XReadGroup(ctx, &redis.XReadGroupArgs{
	Group:    "group-1",
	Consumer: "consumer-1",
	Streams:  []string{"orders", "0"},
}).Val()
len(own[0].Messages) // 1, pesan yang belum di-ack tadi
```

## Menghapus dan merawat stream

| Method | Gunanya | Hasil `.Val()` |
| --- | --- | --- |
| `XDel(ctx, stream, ids...)` | hapus pesan tertentu | jumlah yang terhapus |
| `XTrimMaxLen(ctx, stream, n)` | sisakan n pesan terbaru | jumlah yang dibuang |
| `XTrimMaxLenApprox(ctx, stream, n, 0)` | sama, tapi kira-kira dan lebih ringan | jumlah yang dibuang |
| `XGroupCreateMkStream(ctx, stream, group, start)` | buat group, sekaligus stream-nya kalau belum ada | `"OK"` |
| `XInfoGroups(ctx, stream)` | info semua group | `[]redis.XInfoGroup` |
| `XGroupDelConsumer(ctx, stream, group, consumer)` | hapus consumer | jumlah pending miliknya yang ikut hilang |
| `XGroupDestroy(ctx, stream, group)` | hapus group | `1` kalau group ada |

```go
for _, g := range client.XInfoGroups(ctx, "orders").Val() {
	fmt.Println(g.Name, g.Consumers, g.Pending, g.Lag) // group-1 3 1 2
}

// stream "orders" berisi 4 pesan
client.XDel(ctx, "orders", "1733…-0").Val() // 1
client.XLen(ctx, "orders").Val()            // 3

client.XTrimMaxLen(ctx, "orders", 1).Val() // 2 dibuang
client.XLen(ctx, "orders").Val()           // 1

// stream "logs" berisi 300 pesan
client.XTrimMaxLenApprox(ctx, "logs", 100, 0).Val() // 200 dibuang
client.XLen(ctx, "logs").Val()                      // 100

// group untuk stream yang belum ada: tidak error, stream dibuat kosong
client.XGroupCreateMkStream(ctx, "payments", "group-1", "$").Val() // "OK"
// XGroupCreate biasa ke group yang sudah ada → error BUSYGROUP

// consumer-1 masih memegang 3 pesan pending
client.XGroupDelConsumer(ctx, "orders", "group-1", "consumer-1").Val() // 3

client.XGroupDestroy(ctx, "orders", "group-1").Val() // 1
```

Di `XInfoGroups`, `Pending` = pesan sudah dikirim tapi belum di-ack, `Lag` = pesan yang belum dikirim ke group itu sama sekali.
