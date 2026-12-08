Set adalah kumpulan nilai yang **unik** (tanpa duplikat) dan **tidak berurutan**.

**Dipakai untuk:** pengunjung unik, tag, daftar like.

```go
// duplikat diabaikan
client.SAdd(ctx, "students", "Eko")
client.SAdd(ctx, "students", "Eko")
client.SAdd(ctx, "students", "Kurniawan")
client.SAdd(ctx, "students", "Khannedy")

client.SCard(ctx, "students").Val()    // int64(3), jumlah member
client.SMembers(ctx, "students").Val() // []string, urutan acak
```

Karena urutannya acak, bandingkan hasil `SMembers` dengan `assert.ElementsMatch`, bukan `assert.Equal`.

## Method Set lainnya

| Method | Fungsinya | Hasil `.Val()` |
| --- | --- | --- |
| `SAdd(ctx, key, member...)` | tambah satu atau banyak member | `int64` jumlah member **baru** |
| `SCard(ctx, key)` | jumlah member | `int64` |
| `SMembers(ctx, key)` | semua member (urutan acak) | `[]string` |
| `SIsMember(ctx, key, member)` | cek satu member ada atau tidak | `bool` |
| `SMIsMember(ctx, key, member...)` | cek banyak member sekaligus | `[]bool` |
| `SRem(ctx, key, member...)` | hapus member | `int64` jumlah yang terhapus |
| `SRandMember(ctx, key)` / `SRandMemberN(ctx, key, n)` | ambil member acak **tanpa** menghapus | `string` / `[]string` |
| `SPop(ctx, key)` / `SPopN(ctx, key, n)` | ambil member acak **lalu hapus** | `string` / `[]string` |
| `SMove(ctx, asal, tujuan, member)` | pindahkan member ke Set lain | `bool`, `true` kalau berhasil |

```go
client.SAdd(ctx, "tags", "go", "redis", "docker").Val() // 3
client.SAdd(ctx, "tags", "go", "k8s").Val()             // 1, "go" sudah ada
client.SCard(ctx, "tags").Val()                         // 4
client.SMembers(ctx, "tags").Val()                      // [redis k8s docker go], urutan acak

client.SIsMember(ctx, "tags", "go").Val()          // true
client.SMIsMember(ctx, "tags", "go", "java").Val() // [true false]
client.SRem(ctx, "tags", "k8s", "java").Val()      // 1, "java" memang tidak ada

// hasil acak, bisa berbeda setiap dijalankan
client.SRandMember(ctx, "tags").Val()     // "redis", Set tetap 3 member
client.SRandMemberN(ctx, "tags", 2).Val() // [redis docker], Set tetap 3 member
client.SPop(ctx, "tags").Val()            // "redis", Set tinggal 2 member
client.SPopN(ctx, "tags", 2).Val()        // [go docker], Set kosong dan key ikut hilang

client.SAdd(ctx, "todo", "task1", "task2")
client.SMove(ctx, "todo", "done", "task1").Val() // true: todo=[task2], done=[task1]
client.SMove(ctx, "todo", "done", "task9").Val() // false, task9 tidak ada di todo
```

`SPop` pada Set kosong menghasilkan error `redis.Nil`.

## Irisan, gabungan, dan selisih

Kelebihan Set: dua Set bisa dibandingkan langsung di Redis.

| Method | Hasilnya | Hasil `.Val()` |
| --- | --- | --- |
| `SInter(ctx, key...)` | member yang ada di **semua** Set | `[]string` |
| `SUnion(ctx, key...)` | gabungan semua member, tanpa duplikat | `[]string` |
| `SDiff(ctx, key...)` | member Set pertama yang **tidak** ada di Set lain | `[]string` |
| `SInterStore` / `SUnionStore` / `SDiffStore(ctx, tujuan, key...)` | sama, tapi hasilnya disimpan ke key `tujuan` | `int64` jumlah member hasil |

Contoh, siapa saja yang di-follow Eko dan Budi:

```go
client.SAdd(ctx, "following:eko", "budi", "joko", "rully")
client.SAdd(ctx, "following:budi", "joko", "rully", "eko")

client.SInter(ctx, "following:eko", "following:budi").Val() // [rully joko], follow bersama
client.SUnion(ctx, "following:eko", "following:budi").Val() // [rully budi joko eko], semua
client.SDiff(ctx, "following:eko", "following:budi").Val()  // [budi], hanya di-follow Eko
client.SDiff(ctx, "following:budi", "following:eko").Val()  // [eko], urutan key berpengaruh

client.SInterStore(ctx, "mutual", "following:eko", "following:budi").Val()  // 2
client.SMembers(ctx, "mutual").Val()                                         // [rully joko]
client.SUnionStore(ctx, "all", "following:eko", "following:budi").Val()     // 4
client.SDiffStore(ctx, "only:eko", "following:eko", "following:budi").Val() // 1
```

Urutan isi hasilnya acak.

## SScan untuk Set besar

`SMembers` mengambil semua member sekaligus, jadi berat kalau Set berisi jutaan member. `SScan(ctx, key, cursor, pola, jumlah)` mengambilnya sedikit-sedikit:

```go
client.SAdd(ctx, "followers", "budi", "joko", "rully", "eko", "dodi")

var cursor uint64
for {
	members, next, err := client.SScan(ctx, "followers", cursor, "*o*", 100).Result()
	if err != nil {
		break
	}
	fmt.Println(members) // [dodi joko eko], yang mengandung huruf "o"
	cursor = next
	if cursor == 0 { // 0 = sudah selesai
		break
	}
}
```

Pola `"*"` berarti semua member. Angka `100` hanya perkiraan jumlah per batch, bukan batas pasti. Set kecil biasanya selesai dalam satu batch.
