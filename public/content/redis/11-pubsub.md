Pub/Sub mengirim pesan ke **semua** subscriber yang sedang mendengarkan sebuah channel. Pesannya **tidak disimpan**, jadi subscriber yang belum online tidak akan menerimanya.

**Dipakai untuk:** notifikasi real-time, chat atau WebSocket dengan banyak server, memberi tahu semua server untuk menghapus cache.

**Subscriber** (jalankan lebih dulu):

```go
pubSub := client.Subscribe(ctx, "channel-1")
for i := 0; i < 10; i++ {
	message, _ := pubSub.ReceiveMessage(ctx) // menunggu sampai ada pesan
	fmt.Println(message.Payload)
}
pubSub.Close()
```

**Publisher:**

```go
for i := 0; i < 10; i++ {
	client.Publish(ctx, "channel-1", "Hello "+strconv.Itoa(i))
}
```

Cara mencoba: terminal 1 `go test -run TestSubscribePubSub -v`, lalu terminal 2 `go test -run TestPublishPubSub -v`. Bisa juga publish manual dengan `redis-cli PUBLISH channel-1 "hello"`.

```anim
{
  "title": "Pub/Sub: pesan dikirim ke subscriber yang sedang mendengarkan, lalu hilang",
  "layout": "sequence",
  "nodes": [
    {"id": "sub", "label": "sub A", "sub": "subscriber"},
    {"id": "redis", "label": "Redis", "sub": "`channel-1`"},
    {"id": "pub", "label": "publisher"},
    {"id": "late", "label": "sub B", "sub": "belum online"}
  ],
  "edges": [
    {"from": "sub", "to": "redis", "label": "`SUBSCRIBE`"},
    {"from": "pub", "to": "redis", "label": "`PUBLISH`"},
    {"from": "redis", "to": "sub", "label": "\"Hello 0\"", "dashed": true},
    {"from": "late", "to": "redis", "label": "`SUBSCRIBE`"},
    {"id": "missed", "from": "late", "to": "late", "label": "\"Hello 0\" tidak diterima"}
  ],
  "steps": [
    {"nodes": ["sub"], "edges": ["sub>redis"], "token": {"edge": "sub>redis", "label": "channel-1"}, "text": "Subscriber dijalankan lebih dulu dan berlangganan `channel-1`."},
    {"nodes": ["pub"], "edges": ["pub>redis"], "token": {"edge": "pub>redis", "label": "Hello 0"}, "text": "Publisher mengirim pesan ke `channel-1` dengan `Publish`."},
    {"nodes": ["sub"], "edges": ["redis>sub"], "token": {"edge": "redis>sub", "label": "Hello 0"}, "text": "Redis meneruskannya ke **semua** subscriber yang sedang mendengarkan; `ReceiveMessage` menerimanya."},
    {"nodes": ["late"], "edges": ["late>redis"], "token": {"edge": "late>redis", "label": "SUBSCRIBE"}, "text": "Subscriber yang belum online saat pesan dikirim baru berlangganan sekarang."},
    {"nodes": ["late"], "edges": ["missed"], "text": "Pesannya tidak disimpan, jadi subscriber ini tidak pernah menerimanya."}
  ]
}
```

|  | Pub/Sub | Stream |
| --- | --- | --- |
| Pesan disimpan | tidak | ya |
| Penerima belum online | pesan hilang | pesan menunggu |
| Siapa yang menerima | semua subscriber | 1 consumer per group |
| Urutan menjalankan | subscriber harus duluan | bebas |
| Konfirmasi diproses | tidak ada | `XAck` |
| Singkatnya | siarkan sekarang | simpan dulu, pasti dikerjakan |

## Memastikan subscribe sudah aktif

`Subscribe` mengirim perintah tanpa menunggu balasan Redis. Kalau langsung `Publish`, pesan pertama bisa terlewat. `Receive` menunggu konfirmasi, satu kali per channel:

```go
pubSub := client.Subscribe(ctx, "chat", "notif") // beberapa channel sekaligus

v, err := pubSub.Receive(ctx)
// v = &redis.Subscription{Kind: "subscribe", Channel: "chat", Count: 1}
v, err = pubSub.Receive(ctx)
// v = &redis.Subscription{Kind: "subscribe", Channel: "notif", Count: 2}

client.Publish(ctx, "chat", "halo") // aman, subscriber sudah siap
msg, _ := pubSub.ReceiveMessage(ctx)
msg.Channel // "chat"
msg.Payload // "halo"
```

## PSubscribe: subscribe dengan pola

```go
pattern := client.PSubscribe(ctx, "news.*")
pattern.Receive(ctx)

client.Publish(ctx, "news.sport", "gol!")

msg, _ := pattern.ReceiveMessage(ctx)
msg.Channel // "news.sport"
msg.Pattern // "news.*"
msg.Payload // "gol!"
```

`*` cocok dengan teks apa saja, `?` cocok dengan satu karakter.

## Channel(): cara yang lebih umum

`ReceiveMessage` membaca satu pesan per panggilan. Di aplikasi biasanya dipakai `Channel()`, yang mengembalikan Go channel untuk dibaca dengan `for range`:

```go
pubSub := client.Subscribe(ctx, "notif")
defer pubSub.Close()

for msg := range pubSub.Channel() {
	fmt.Println(msg.Channel, msg.Payload)
	// notif pesan 0
	// notif pesan 1
	// notif pesan 2
}
// loop berhenti setelah pubSub.Close()
```

|  | `ReceiveMessage(ctx)` | `Channel()` |
| --- | --- | --- |
| Bentuk | dipanggil berulang | `for msg := range ...` |
| Berhenti | berhenti memanggil, atau `ctx` timeout | `pubSub.Close()` |
| Cocok untuk | test, membaca beberapa pesan | worker yang jalan terus |

## Berhenti subscribe

```go
pubSub.Unsubscribe(ctx, "notif") // berhenti dari channel tertentu
client.Publish(ctx, "notif", "x").Val() // 0, tidak ada yang mendengarkan lagi

pattern.PUnsubscribe(ctx) // tanpa argumen = berhenti dari semua pola
client.PubSubNumPat(ctx).Val() // 0

pubSub.Close() // tutup koneksi, berhenti dari semuanya
```

## Cek subscriber

| Method | Hasil `.Val()` |
| --- | --- |
| `Publish(ctx, channel, pesan)` | `int64`, jumlah subscriber yang menerima |
| `PubSubChannels(ctx, pola)` | `[]string`, channel yang sedang punya subscriber |
| `PubSubNumSub(ctx, channels...)` | `map[string]int64`, jumlah subscriber per channel |
| `PubSubNumPat(ctx)` | `int64`, jumlah pola aktif dari `PSubscribe` |

```go
client.Publish(ctx, "chat", "halo").Val() // 0, belum ada subscriber: pesan hilang

// satu subscriber di "chat" dan satu di "notif", satu PSubscribe "news.*"
client.Publish(ctx, "chat", "halo").Val()       // 1
client.Publish(ctx, "news.sport", "gol!").Val() // 1, subscriber pola ikut dihitung

client.PubSubChannels(ctx, "*").Val()                  // [chat notif]
client.PubSubNumSub(ctx, "chat", "notif", "x").Val()   // map[chat:1 notif:1 x:0]
client.PubSubNumPat(ctx).Val()                         // 1

// subscriber kedua di "chat"
client.Publish(ctx, "chat", "hai").Val() // 2
```

`PubSubChannels` hanya menampilkan channel biasa, bukan pola dari `PSubscribe`.
