Data dari client tidak selalu datar. Sering ada objek di dalam objek (alamat di dalam profil), daftar barang (item di dalam pesanan), atau map (stok per gudang). Bab ini menjelaskan cara Gin mengecek data bertingkat seperti itu lewat tag `binding`.

Semua hasil di bab ini diukur dengan Gin v1.12.0 dan validator v10.30.1 (versi yang ikut terpasang bersama Gin), lewat `c.ShouldBindJSON` dan `httptest`.

## Kapan isinya dicek otomatis, kapan butuh `dive`

**Kegunaan:** tahu kapan aturan `binding` di dalam struct lain ikut dicek, supaya tidak ada data salah yang lolos karena lupa `dive`, dan tidak menulis `dive` di tempat yang tidak perlu.

Aturannya ada dua:

1. **Field yang tipenya struct lain dicek otomatis.** Validator melihat field itu struct, lalu masuk sendiri dan memakai tag `binding` di dalamnya. Tidak perlu tag apa pun. Ini juga berlaku bertingkat: struct di dalam struct di dalam struct tetap dicek semua.
2. **Slice, array, dan map tidak dicek isinya tanpa `dive`.** Bayangkan slice atau map sebagai **kotak berisi banyak barang**. Tanpa `dive`, validator hanya melihat kotaknya (ada atau tidak, berapa isinya), tanpa membuka barang di dalamnya. `dive` (artinya "menyelam") menyuruh validator masuk dan mengecek setiap isinya satu per satu.

| Tipe field | Isinya dicek otomatis? |
| --- | --- |
| `Address` (struct) | ya |
| `*Address` (pointer ke struct) | ya, kalau bukan `nil` |
| `[]Item` (slice berisi struct) | **tidak**, butuh `dive` |
| `[]string` (slice berisi nilai biasa) | **tidak**, butuh `dive` |
| `map[string]Item` atau `map[string]int` | **tidak**, butuh `dive` |

Di tag yang memakai `dive`:

- tag **sebelum** `dive` berlaku untuk kotaknya (slice atau map) secara keseluruhan
- tag **sesudah** `dive` berlaku untuk setiap isinya

```text
Tags []string `binding:"max=5,dive,max=20"`
                        ^^^^^      ^^^^^^
                        kotaknya   setiap isinya
                        maks 5     maks 20 huruf
```

`dive` dipakai untuk kasus-kasus ini (penjelasan dan hasil tes lengkapnya ada di bagian dengan nama yang sama di bawah):

| Kasus | Contoh tag | Artinya |
| --- | --- | --- |
| Slice berisi struct | `Items []Item` `binding:"required,min=1,dive"` | minimal 1 barang, lalu setiap `Item` dicek dengan tag di dalam `Item` |
| Slice berisi nilai biasa | `Tags []string` `binding:"max=5,dive,required,max=20"` | maksimal 5 tag, setiap tag tidak kosong dan maksimal 20 huruf |
| Pointer di dalam slice | `Items []*Item` `binding:"min=1,dive,required"` | setiap isi tidak boleh `null` |
| Map (value) | `Stock map[string]int` `binding:"min=1,dive,gte=0"` | setiap stok tidak boleh negatif |
| Map (key dan value) | `binding:"dive,keys,alphanum,max=8,endkeys,gte=0"` | key hanya huruf dan angka maksimal 8 karakter, value tidak negatif |
| Map berisi struct | `Prices map[string]Item` `binding:"required,dive"` | setiap `Item` dicek |
| Data bertingkat lebih dari satu level | `Rows [][]int` `binding:"min=1,dive,min=1,dive,gte=0"` | minimal 1 baris, setiap baris minimal 1 kursi, setiap angka tidak negatif |

Kalau keduanya digabung, `dive` hanya dibutuhkan di slice-nya. Begitu sudah di dalam `Item`, struct berikutnya dicek otomatis lagi:

```go
type Item struct {
	ProductID string   `json:"product_id" binding:"required"`
	Qty       int      `json:"qty" binding:"gte=1,lte=100"`
	Ship      *Address `json:"ship"` // struct di dalam Item: otomatis dicek
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,dive"` // slice: butuh dive
}
```

| Body | Dengan `dive` | Tanpa `dive` |
| --- | --- | --- |
| `{"items":[{"product_id":"p1","qty":2}]}` | lolos | lolos |
| `{"items":[{"product_id":"p1","qty":2,"ship":{"city":"","zip_code":"40a"}}]}` | `Items[0].Ship.City` (`required`), `Items[0].Ship.ZipCode` (`numeric`) | **lolos** |
| `{"items":[{"product_id":"","qty":0,"ship":{"city":"Bandung"}}]}` | `Items[0].ProductID` (`required`), `Items[0].Qty` (`gte`), `Items[0].Ship.ZipCode` (`required`) | **lolos** |

Tanpa `dive`, semua body lolos, termasuk `Ship` yang isinya salah. Validator tidak pernah masuk ke slice, jadi struct di dalam `Item` juga tidak pernah dicapai. Baris pertama juga menunjukkan bahwa `ship` yang tidak dikirim (`nil`) dilewati.

```anim
{
  "title": "Validator masuk bertingkat: Items, lalu setiap Item, lalu Ship",
  "layout": "flow",
  "nodes": [
    {"id": "req", "label": "`CreateOrderRequest`"},
    {"id": "items", "label": "`Items []Item`", "sub": "`required,min=1,dive`"},
    {"id": "item", "label": "setiap `Item`", "sub": "`ProductID`, `Qty`"},
    {"id": "ship", "label": "`Ship *Address`", "sub": "otomatis dicek"}
  ],
  "edges": [
    {"from": "req", "to": "items"},
    {"from": "items", "to": "item", "label": "`dive`"},
    {"from": "item", "to": "ship"}
  ],
  "steps": [
    {"nodes": ["req", "items"], "edges": ["req>items"], "text": "Tag sebelum `dive` (`required,min=1`) berlaku untuk slice `Items` secara keseluruhan."},
    {"nodes": ["item"], "edges": ["items>item"], "token": {"edge": "items>item", "label": "Items[0]"}, "text": "`dive` menyuruh validator masuk dan mengecek setiap `Item` satu per satu."},
    {"nodes": ["item"], "text": "Di dalam `Item`, tag `binding` miliknya dipakai, misalnya `Items[0].ProductID` (`required`) dan `Items[0].Qty` (`gte`)."},
    {"nodes": ["ship"], "edges": ["item>ship"], "token": {"edge": "item>ship", "label": "Ship"}, "text": "`Ship` adalah struct di dalam `Item`, jadi dicek otomatis tanpa `dive`, misalnya `Items[0].Ship.City` (`required`)."},
    {"nodes": ["ship"], "text": "`ship` yang tidak dikirim (`nil`) dilewati."},
    {"nodes": ["items"], "text": "Tanpa `dive`, validator tidak pernah masuk ke slice, jadi `Item` dan `Ship` di dalamnya juga tidak pernah dicek."}
  ]
}
```

## Struct yang dipakai

```go
type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

Handler yang dipakai untuk mengetes (balasan error masih mentah, dirapikan di bab [Error Handling](#gin-validation--error-handling)):

```go
func CreateOrder(c *gin.Context) {
	var req CreateOrderRequest
	if err := c.ShouldBindJSON(&req); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(req.Items)})
}
```

Contoh: barang kedua tidak punya `product_id` dan `qty`-nya 0:

```json
{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}
```

Balasannya `400`:

```json
{"error":"Key: 'CreateOrderRequest.Items[1].ProductID' Error:Field validation for 'ProductID' failed on the 'required' tag\nKey: 'CreateOrderRequest.Items[1].Qty' Error:Field validation for 'Qty' failed on the 'gte' tag"}
```

Supaya ringkas, tabel hasil di bab ini menulis error sebagai jalur field + aturan yang gagal, misalnya `Items[1].Qty` (`gte`). Jalur ini diambil dari `fe.Namespace()` dengan nama struct di depannya dibuang. Nama yang dipakai masih nama Go (`Items`, `Qty`). Bab [Error Handling](#gin-validation--error-handling) mengubahnya menjadi nama JSON (`items[1].qty`) plus pesan yang mudah dibaca.

## Struct di dalam struct (nested struct)

**Kegunaan:** form profil dengan alamat rumah, checkout dengan alamat pengiriman dan alamat tagihan, data perusahaan dengan alamat kantor. Isinya objek JSON di dalam objek JSON.

Field yang isinya struct lain **otomatis** ikut dicek isinya, tanpa perlu tag apa pun. Untuk pointer ke struct, `nil` (tidak dikirim atau `null`) dilewati.

```go
type UpdateProfileRequest struct {
	Name    string   `json:"name" binding:"required,min=3,max=100"`
	Address Address  `json:"address"`                    // City & ZipCode ikut dicek
	Office  *Address `json:"office"`                     // nil = dilewati
	Billing *Address `json:"billing" binding:"required"` // wajib dikirim, lalu isinya dicek
}
```

Hasil tesnya (semua body berisi `"name":"Budi"`, dan `A` artinya alamat lengkap `{"city":"Bandung","zip_code":"40111"}`):

| Body (selain `name`) | Hasil |
| --- | --- |
| `"address":A, "billing":A` | lolos |
| `"billing":A` (`address` tidak dikirim) | `Address.City` (`required`), `Address.ZipCode` (`required`) |
| `"address":{"city":"","zip_code":"40a"}, "billing":A` | `Address.City` (`required`), `Address.ZipCode` (`numeric`) |
| `"address":A` (`billing` tidak dikirim) | `Billing` (`required`) |
| `"address":A, "billing":{}` | `Billing.City` (`required`), `Billing.ZipCode` (`required`) |
| `"address":A, "billing":A, "office":{"city":"Jakarta"}` | `Office.ZipCode` (`required`) |
| `"address":A, "billing":A, "office":null` | lolos |

Yang bisa dilihat dari tabel:

- **Struct biasa (bukan pointer) selalu dicek**, walaupun tidak dikirim. Kalau `address` tidak ada di body, field `Address` berisi struct kosong, lalu `City` dan `ZipCode` di dalamnya gagal `required`.
- **Pointer yang `nil` dilewati.** `office` tidak dikirim atau `null`, jadi tidak dicek. Begitu `office` dikirim, isinya dicek seperti biasa.
- **Pointer + `required`** artinya objeknya wajib dikirim, lalu isinya juga dicek.
- **Setiap field hanya melaporkan aturan pertama yang gagal.** `"40a"` gagal di `numeric`, jadi `len=5` tidak dicek lagi.

### Bedanya `Address` dan `*Address`

Tanda `*` membuat field menjadi **pointer**. Bedanya ada di satu pertanyaan: **bisakah field ini "tidak ada"?**

| | `Address Address` (tanpa `*`) | `Office *Address` (dengan `*`) |
| --- | --- | --- |
| Jenisnya | struct biasa | pointer ke struct |
| Kalau tidak dikirim di JSON | struct kosong `{City:"", ZipCode:""}` | `nil`, artinya "tidak ada" |
| Membedakan "tidak dikirim" dan "dikirim `{}`" | tidak bisa, keduanya jadi struct kosong | bisa: tidak dikirim jadi `nil`, `{}` jadi struct kosong |
| Validasi isinya | selalu dicek | dicek hanya kalau bukan `nil` |

Bayangkan kotak di formulir. Tanpa `*`, kotaknya selalu ada: kalau tidak diisi, kotaknya tetap ada tetapi kosong, lalu validator protes "City wajib diisi". Dengan `*`, kotaknya boleh tidak ada sama sekali: kalau tidak dikirim, validator melewatinya.

Isi field sesudah body JSON dibaca (Go 1.26, `encoding/json`):

| Body | `Address` | `Office` |
| --- | --- | --- |
| `{}` | `{City: ZipCode:}` | `nil` |
| `{"address":{},"office":{}}` | `{City: ZipCode:}` | `&{City: ZipCode:}` (bukan `nil`) |
| `{"address":null,"office":null}` | `{City: ZipCode:}` | `nil` |
| `{"address":{"city":"Bandung"},"office":{"city":"Jakarta"}}` | `{City:Bandung ZipCode:}` | `&{City:Jakarta ZipCode:}` |

Struct biasa tidak pernah bisa `nil`, jadi tidak ada cara untuk tahu apakah client mengirimnya. Pointer bisa, dan karena itulah validator bisa melewati pointer yang `nil`.

Tiga gaya yang dipakai di `UpdateProfileRequest` di atas:

| Mau datanya... | Tulis | Hasil di tabel tes |
| --- | --- | --- |
| selalu ada dan isinya dicek | `Address Address` | tidak dikirim → `Address.City`, `Address.ZipCode` gagal `required` |
| opsional, dicek hanya kalau dikirim | `Office *Address` | `null` atau tidak dikirim → lolos; dikirim tidak lengkap → `Office.ZipCode` gagal |
| wajib dikirim, lalu isinya dicek | `Billing *Address` + `binding:"required"` | tidak dikirim → `Billing` gagal `required` |

Untuk objek yang wajib, pakai pointer + `required`, bukan struct biasa + `required`. Alasannya ada di bagian berikutnya: validator Gin mengabaikan `required` pada struct biasa.

**Hati-hati saat membaca pointer di kode.** Kalau `Office` bernilai `nil`, membaca `req.Office.City` membuat program berhenti dengan `panic: runtime error: invalid memory address or nil pointer dereference`. Cek dulu:

```go
if req.Office != nil {
	fmt.Println(req.Office.City) // aman: office memang dikirim
}
```

`req.Address.City` aman dibaca kapan saja (isinya `""` kalau tidak dikirim), karena struct biasa tidak pernah `nil`.

## `required` pada field struct: diabaikan oleh validator Gin

**Kegunaan:** tujuan menulis `required` di field struct adalah memastikan client benar-benar mengirim sebuah objek, misalnya `billing` wajib ada di checkout, atau `note` wajib ada walaupun isinya opsional. Bagian ini menunjukkan bahwa tujuan itu **tidak tercapai** kalau field-nya struct biasa, dan cara yang benar.

### Yang kita harapkan dan yang terjadi

Contohnya, client wajib mengirim objek `note`, tetapi isinya sendiri boleh kosong:

```go
type Note struct {
	Text string `json:"text" binding:"omitempty,max=10"` // isinya opsional
}

type ProfileB struct {
	Note Note `json:"note" binding:"required"` // harapannya: note wajib dikirim
}
```

| Body | Yang kita harapkan | Yang terjadi di Gin |
| --- | --- | --- |
| `{}` (tanpa `note`) | ditolak: "note wajib" | **lolos** |
| `{"note":{}}` | lolos | lolos |

Body tanpa `note` tetap diterima. `required` yang ditulis **tidak berbuat apa-apa**, dan tidak ada error atau peringatan yang memberi tahu.

### Kenapa diabaikan?

Seperti di bagian sebelumnya, **struct biasa tidak pernah bisa "tidak ada"**:

| Body | Isi `Note Note` sesudah dibaca |
| --- | --- |
| `{}` | `{Text:""}` |
| `{"note":{}}` | `{Text:""}` |

Hasil keduanya sama persis, jadi validator tidak bisa membedakan "tidak dikirim" dan "dikirim tapi kosong". Karena itu validator v10 secara bawaan **melewati** `required` pada struct biasa. Aturan itu baru berlaku kalau validator dibuat dengan option `validator.WithRequiredStructEnabled()`.

Gin **tidak** memakai option itu. Di source Gin v1.12.0 (`binding/default_validator.go`, fungsi `lazyinit`), validator dibuat dengan `validator.New()` lalu `SetTagName("binding")`, tanpa option apa pun. Option itu juga tidak bisa dinyalakan belakangan, karena tidak ada method untuk mengubahnya setelah validator dibuat. Satu-satunya cara memakainya adalah mengganti validator Gin dengan validator sendiri, dibahas di bab [Mengganti Validator Gin](#gin-validation--validator-sendiri).

### Solusinya: pakai pointer

Pointer **bisa** "tidak ada" (`nil`), jadi `required` bisa bekerja:

```go
type ProfileC struct {
	Note *Note `json:"note" binding:"required"` // pointer: required berlaku
}
```

| Body | `Note Note` + `required` | `Note *Note` + `required` |
| --- | --- | --- |
| `{}` | **lolos** (salah) | ditolak: `Note` (`required`) |
| `{"note":{}}` | lolos | lolos |
| `{"note":{"text":"x"}}` | lolos | lolos |

### Kenapa contohnya `Note`, bukan `Address`?

Karena jebakan ini **tersembunyi** kalau struct-nya punya field `required` di dalamnya. Dengan `Address` (yang `City` dan `ZipCode`-nya `required`):

1. Body `{}` membuat `Address` berisi struct kosong.
2. Isinya tetap dicek: `City` kosong gagal `required`, `ZipCode` kosong gagal `required`.
3. Body ditolak, jadi kelihatannya `required` di field `Address` bekerja.

Padahal yang menolak adalah `required` **di dalam** `Address`, bukan `required` yang ditulis di field `Address`. Tabel di bawah membuktikannya: `Address Address` + `required` hasilnya sama dengan tanpa tag. Begitu isi struct-nya opsional semua (seperti `Note`), tidak ada lagi yang menolak, dan baru ketahuan bahwa `required`-nya tidak bekerja.

Tag lain di field struct, diukur dengan `Address` (yang `City` dan `ZipCode`-nya `required`):

| Field | `{}` | `{"address":{"city":"Bandung"}}` |
| --- | --- | --- |
| `Address Address` (tanpa tag) | `Address.City` (`required`), `Address.ZipCode` (`required`) | `Address.ZipCode` (`required`) |
| `Address Address` + `required` | sama dengan tanpa tag | `Address.ZipCode` (`required`) |
| `Address Address` + `omitempty` | **lolos** (struct kosong dilewati) | `Address.ZipCode` (`required`) |
| `Address *Address` (tanpa tag) | lolos | `Address.ZipCode` (`required`) |
| `Address *Address` + `omitempty` | lolos | `Address.ZipCode` (`required`) |
| `Address Address` + `-` | lolos | lolos (tidak dicek sama sekali) |

### Aturan praktis

| Mau objeknya... | Tulis |
| --- | --- |
| wajib dikirim | `*Address` + `binding:"required"` |
| opsional | `*Address` tanpa tag (atau `omitempty`) |
| jangan dipakai | `Address` (struct biasa) + `binding:"required"`, karena kelihatannya bekerja padahal tidak |

## Slice berisi struct

**Kegunaan:** item di dalam pesanan, daftar penumpang di pemesanan tiket, baris-baris di form import. Isinya array objek JSON.

```go
type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

Cara membaca `required,min=1,max=50,dive` dari kiri ke kanan:

1. `required`: slice tidak boleh `nil` (tidak dikirim atau `null`).
2. `min=1,max=50`: jumlah barangnya 1 sampai 50.
3. `dive`: setelah ini, cek setiap barang satu per satu.
4. Setiap isinya adalah struct `Item`, jadi yang dipakai adalah tag di dalam `Item` (`ProductID` dan `Qty`).

```anim
{
  "title": "Membaca required,min=1,max=50,dive dari kiri ke kanan",
  "layout": "flow",
  "nodes": [
    {"id": "r", "label": "`required`", "sub": "tidak `nil`"},
    {"id": "m", "label": "`min=1,max=50`", "sub": "1 sampai 50 barang"},
    {"id": "d", "label": "`dive`", "sub": "masuk ke setiap barang"},
    {"id": "it", "label": "tag di `Item`", "sub": "`ProductID`, `Qty`"}
  ],
  "edges": [
    {"from": "r", "to": "m"},
    {"from": "m", "to": "d"},
    {"from": "d", "to": "it"}
  ],
  "steps": [
    {"nodes": ["r"], "text": "`required`: slice tidak boleh `nil` (tidak dikirim atau `null`), jadi `{}` gagal di `Items` (`required`)."},
    {"nodes": ["m"], "edges": ["r>m"], "text": "`min=1,max=50`: jumlah barangnya 1 sampai 50, jadi `{\"items\":[]}` gagal di `min`."},
    {"nodes": ["d"], "edges": ["m>d"], "text": "`dive`: setelah ini, cek setiap barang satu per satu."},
    {"nodes": ["it"], "edges": ["d>it"], "token": {"edge": "d>it", "label": "Items[1]"}, "text": "Setiap isinya adalah struct `Item`, jadi tag di dalam `Item` dipakai: `Items[1].Qty` artinya `Qty` di barang kedua."}
  ]
}
```

Hasil tesnya:

| Body | Hasil |
| --- | --- |
| `{}` | `Items` (`required`) |
| `{"items":null}` | `Items` (`required`) |
| `{"items":[]}` | `Items` (`min`) |
| `{"items":[{"product_id":"p1","qty":2},{"product_id":"","qty":0}]}` | `Items[1].ProductID` (`required`), `Items[1].Qty` (`gte`) |
| `{"items":[{"product_id":"p1","qty":101}]}` | `Items[0].Qty` (`lte`) |
| 50 barang yang benar | lolos |
| 51 barang yang benar | `Items` (`max`) |

Nama field di error memakai nomor urut (index, mulai dari 0): `Items[1].Qty` artinya `Qty` di barang kedua.

**Jebakan 1: slice berisi struct wajib pakai `dive`.** Tanpa `dive`, struct di dalam slice **tidak dicek sama sekali**. Ini berbeda dengan field struct biasa (bagian sebelumnya), yang otomatis dicek.

```go
type OrderNoDive struct {
	Items []Item `json:"items" binding:"required,min=1"` // lupa dive
}
```

Dengan struct ini, `{"items":[{"product_id":"","qty":0}]}` **lolos**, padahal `product_id` kosong dan `qty` 0.

**Jebakan 2: `required` di slice hanya menolak `nil`.** Array kosong `[]` tetap lolos `required`. Dengan `binding:"required,dive"` (tanpa `min=1`), body `{"items":[]}` lolos. Kalau minimal harus ada 1 barang, tambahkan `min=1` sebelum `dive`.

### Batas jumlah item

`max=50` membatasi jumlah barang, tapi pengecekannya baru jalan **setelah** seluruh body selesai dibaca ke struct. Kalau client mengirim 1 juta barang, semuanya tetap dibaca ke memori dulu, baru ditolak di `max`. Karena itu `max` di slice sebaiknya dipasangkan dengan batas ukuran body (`413`), dibahas di bab [Error Handling](#gin-validation--error-handling).

## Slice berisi nilai biasa

**Kegunaan:** tag artikel, daftar email undangan, daftar ID yang mau dihapus sekaligus.

Untuk slice berisi string atau angka, tag sesudah `dive` langsung dipakai untuk setiap nilainya:

```go
type CreatePostRequest struct {
	Tags []string `json:"tags" binding:"omitempty,max=5,unique,dive,required,max=20"`
}
```

| Bagian | Berlaku untuk | Artinya |
| --- | --- | --- |
| `omitempty` | slice-nya | tidak dikirim = tidak dicek |
| `max=5` | slice-nya | maksimal 5 tag |
| `unique` | slice-nya | tidak boleh ada tag kembar |
| `dive` | (pembatas) | mulai cek setiap isinya |
| `required` | setiap string | tidak boleh string kosong |
| `max=20` | setiap string | maksimal 20 karakter |

Hasil tesnya:

| Body | Hasil |
| --- | --- |
| `{}` | lolos |
| `{"tags":["go","gin"]}` | lolos |
| `{"tags":["go","go"]}` | `Tags` (`unique`) |
| `{"tags":["go","","validation-in-gin-framework"]}` | `Tags[1]` (`required`), `Tags[2]` (`max`) |
| `{"tags":["a","b","c","d","e","f"]}` | `Tags` (`max`) |

`max` muncul dua kali dengan arti berbeda: `max=5` sebelum `dive` menghitung jumlah tag, `max=20` sesudah `dive` menghitung panjang setiap tag.

## unique: tidak boleh ada yang kembar

**Kegunaan:** satu produk tidak boleh muncul dua kali di satu pesanan, email undangan tidak boleh dobel.

Untuk slice berisi struct, `unique=NamaField` mengecek satu field tertentu. Nama field-nya memakai nama Go (`ProductID`), bukan nama JSON:

```go
type CreateOrderUniqueRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,unique=ProductID,dive"`
}
```

| Body | Hasil |
| --- | --- |
| `{"items":[{"product_id":"p1","qty":1},{"product_id":"p1","qty":2}]}` | `Items` (`unique`) |

Error-nya dilaporkan di `Items` (slice-nya), bukan di barang tertentu. Untuk slice biasa (`[]string`), cukup `unique` tanpa parameter, seperti `Tags` di bagian sebelumnya.

## Pointer di dalam slice

**Kegunaan:** API yang menerima `null` di dalam array dan perlu menolaknya dengan jelas.

```go
type CreateOrderPtrRequest struct {
	Items []*Item `json:"items" binding:"required,min=1,dive,required"`
}
```

`required` yang kedua (sesudah `dive`) berlaku untuk setiap pointer: tidak boleh `nil`. Kalau tidak `nil`, isi `Item`-nya lalu dicek seperti biasa.

| Body | Hasil |
| --- | --- |
| `{"items":[null,{"product_id":"p1","qty":0}]}` | `Items[0]` (`required`), `Items[1].Qty` (`gte`) |
| `{"items":[{"product_id":"p1","qty":1}]}` | lolos |

Untuk kebanyakan API, `[]Item` (bukan pointer) sudah cukup. `null` di dalam `[]Item` dibaca sebagai `Item` kosong, lalu gagal di aturan milik `Item`: `{"items":[null,{"product_id":"p1","qty":1}]}` menghasilkan `Items[0].ProductID` (`required`), `Items[0].Qty` (`gte`).

## Map

**Kegunaan:** stok per gudang (`{"jkt01": 5}`), harga per varian, label bebas di sebuah resource. Isinya objek JSON dengan key yang tidak tetap.

Di map, kita bisa mengecek value saja, atau key dan value sekaligus. Bagian `keys ... endkeys` berisi aturan untuk key:

```go
type UpdateStockRequest struct {
	Stock map[string]int `json:"stock" binding:"required,min=1,dive,keys,alphanum,max=8,endkeys,gte=0"`
}
```

```text
required,min=1 , dive , keys , alphanum,max=8 , endkeys , gte=0
└ untuk map ┘           └─ aturan untuk KEY ─────────┘   └ untuk VALUE
```

| Bagian | Berlaku untuk | Artinya |
| --- | --- | --- |
| `required` | map-nya | tidak boleh `nil` (tidak dikirim) |
| `min=1` | map-nya | minimal 1 isi |
| `dive` | (pembatas) | mulai cek setiap isi map |
| `keys` | (pembuka) | "tag setelah ini untuk key" |
| `alphanum,max=8` | setiap key | hanya huruf dan angka, maksimal 8 karakter |
| `endkeys` | (penutup) | "aturan key selesai" |
| `gte=0` | setiap value | stok tidak boleh negatif |

Hasil tesnya:

| Body | Hasil |
| --- | --- |
| `{"stock":{"jkt01":5,"bdg":0}}` | lolos |
| `{}` | `Stock` (`required`) |
| `{"stock":{}}` | `Stock` (`min`) |
| `{"stock":{"jkt-1":5}}` | `Stock[jkt-1]` (`alphanum`) |
| `{"stock":{"surabaya01":5}}` | `Stock[surabaya01]` (`max`) |
| `{"stock":{"bdg":-1}}` | `Stock[bdg]` (`gte`) |

Nama field di error memakai key-nya: `Stock[bdg]`.

**Jebakan 1: tanpa `dive`, artinya berubah total.** Tag yang ditulis tanpa `dive` berlaku untuk map-nya. Untuk map, `gt=0` artinya "jumlah isinya lebih dari 0", bukan "setiap value lebih dari 0":

```go
type StockNoDive struct {
	Stock map[string]int `json:"stock" binding:"required,gt=0"`
}
```

| Body | Hasil |
| --- | --- |
| `{"stock":{"bdg":-1}}` | **lolos** (isinya 1, dan 1 > 0) |
| `{"stock":{}}` | `Stock` (`gt`) |

**Jebakan 2: `keys` harus tepat setelah `dive`.** Kalau tidak, validator **panic** saat request pertama yang memakai struct itu:

```go
type StockKeysNoDive struct {
	Stock map[string]int `json:"stock" binding:"keys,alphanum,endkeys"` // salah: tanpa dive
}
```

Pesan panic-nya `'keys' tag must be immediately preceded by the 'dive' tag`. Dengan middleware Recovery (bawaan `gin.Default()`), client menerima `500` dengan body kosong. Tanpa Recovery, server menutup koneksi tanpa balasan apa pun (curl menulis `Empty reply from server`). Kesalahan ini baru ketahuan saat endpoint dipanggil, jadi tes setiap endpoint minimal sekali.

### Map berisi struct

Kalau value-nya struct, `dive` membuat setiap struct dicek dengan tag di dalamnya:

```go
type SetPricesRequest struct {
	Prices map[string]Item `json:"prices" binding:"required,dive"`
}
```

| Body | Hasil |
| --- | --- |
| `{"prices":{"promo":{"product_id":"","qty":0}}}` | `Prices[promo].ProductID` (`required`), `Prices[promo].Qty` (`gte`) |

## Data bertingkat lebih dari satu level

**Kegunaan:** denah kursi (baris dan kolom), tabel dari spreadsheet, matriks. Jarang dipakai.

Setiap level yang mau dicek isinya butuh `dive` sendiri:

```go
type SeatMapRequest struct {
	Rows [][]int `json:"rows" binding:"min=1,dive,min=1,dive,gte=0"`
}
```

| Tag | Berlaku untuk |
| --- | --- |
| `min=1` (pertama) | slice luar `[][]int`: minimal 1 baris |
| `min=1` (kedua) | setiap baris `[]int`: minimal 1 kursi |
| `gte=0` | setiap angka |

| Body | Hasil |
| --- | --- |
| `{"rows":[[1,0],[],[2,-1]]}` | `Rows[1]` (`min`), `Rows[2][1]` (`gte`) |
| `{"rows":[]}` | `Rows` (`min`) |

## Body berupa array JSON

**Kegunaan:** endpoint bulk, misalnya `POST /items/bulk` yang menerima `[{...}, {...}]` langsung tanpa objek pembungkus.

Gin bisa membaca array JSON langsung ke slice:

```go
func BulkCreateItems(c *gin.Context) {
	var items []Item
	if err := c.ShouldBindJSON(&items); err != nil {
		c.JSON(http.StatusBadRequest, gin.H{"error": err.Error()})
		return
	}
	c.JSON(http.StatusCreated, gin.H{"items": len(items)})
}
```

Validator Gin mengecek setiap isi slice satu per satu (di source: `ValidateStruct` dengan `case reflect.Slice, reflect.Array`). Tapi hasilnya berbeda dari biasanya:

- Tipe error-nya `binding.SliceValidationError`, **bukan** `validator.ValidationErrors`. Jadi `errors.As(err, &verrs)` hasilnya `false`, dan helper yang mencari `ValidationErrors` (seperti `FieldErrors` di bab [Error Handling](#gin-validation--error-handling)) tidak mengenalinya.
- Nomor `[0]`, `[1]` di pesan error adalah **urutan error**, bukan nomor barang.
- Tidak ada tempat untuk menulis aturan slice-nya (`min=1`, `max=50`), karena tidak ada field yang bisa diberi tag. `[]` lolos.

Contoh: barang pertama benar, barang kedua dan ketiga salah:

```json
[{"product_id":"p1","qty":1},{"product_id":"","qty":0},{"product_id":"p3","qty":0}]
```

Balasannya `400`:

```json
{"error":"[0]: Key: 'Item.ProductID' Error:Field validation for 'ProductID' failed on the 'required' tag\nKey: 'Item.Qty' Error:Field validation for 'Qty' failed on the 'gte' tag\n[1]: Key: 'Item.Qty' Error:Field validation for 'Qty' failed on the 'gte' tag"}
```

`[0]` di sini adalah barang **kedua** (index 1), dan `[1]` adalah barang **ketiga** (index 2). Barang pertama tidak punya error, jadi tidak dihitung.

**Rekomendasi:** bungkus array di dalam objek, `{"items": [...]}`, lalu bind ke `CreateOrderRequest`. Hasilnya `ValidationErrors` biasa, nomor barangnya benar (`Items[1].Qty`), dan `min=1,max=50` bisa dipasang.

**Gampangnya:** struct di dalam struct otomatis dicek (pakai pointer kalau boleh tidak dikirim, pointer + `required` kalau wajib). Slice dan map baru dicek isinya kalau ada `dive`. `required` pada struct biasa tidak berlaku di Gin.
