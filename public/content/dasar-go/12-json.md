API berbicara dengan JSON: client mengirim body JSON, server membalas JSON. Package bawaan `encoding/json` mengubah struct Go menjadi JSON (**marshal**) dan JSON menjadi struct (**unmarshal**). Gin memakai package ini di balik `c.JSON` dan `c.ShouldBindJSON`.

## Struct → JSON: `json.Marshal`

**Kegunaan:** membuat body response API, menyimpan data ke cache Redis sebagai teks, menulis log terstruktur.

```go
type Product struct {
	ID       int      `json:"id"`
	Name     string   `json:"name"`
	Price    int      `json:"price"`
	Tags     []string `json:"tags"`
	Password string   `json:"-"`
	internal string
}

func main() {
	p := Product{ID: 1, Name: "Kopi", Price: 25000, Tags: []string{"panas"}, Password: "rahasia", internal: "x"}
	b, err := json.Marshal(p)
	fmt.Println(string(b), err)

	b, _ = json.MarshalIndent(p, "", "  ")
	fmt.Println(string(b))

	b, _ = json.Marshal(Product{ID: 2, Name: "Teh"})
	fmt.Println(string(b))
}
```

Output:

```
{"id":1,"name":"Kopi","price":25000,"tags":["panas"]} <nil>
{
  "id": 1,
  "name": "Kopi",
  "price": 25000,
  "tags": [
    "panas"
  ]
}
{"id":2,"name":"Teh","price":0,"tags":null}
```

- `json.Marshal` mengembalikan `[]byte` dan `error`. `string(b)` mengubahnya menjadi teks.
- Tag `json:"name"` menentukan nama key (lihat [Struct & Method](#dasar-go--struct-method)).
- `json:"-"` **tidak pernah** ditulis ke JSON. Pakai untuk password, token, dan data rahasia lain.
- Field huruf kecil (`internal`) diabaikan, karena `encoding/json` hanya bisa melihat field exported (lihat [Package & Module](#dasar-go--package-module)).
- `MarshalIndent` membuat JSON yang rapi untuk dibaca manusia.
- Field yang tidak diisi tetap ditulis dengan nilai nolnya: `"price":0`, dan slice `nil` menjadi `null`.

### `omitempty`: buang yang kosong

```go
type Product struct {
	Name     string   `json:"name"`
	Note     string   `json:"note,omitempty"`
	Stock    int      `json:"stock,omitempty"`
	Discount *int     `json:"discount,omitempty"`
	Tags     []string `json:"tags,omitempty"`
}

func main() {
	b, _ := json.Marshal(Product{Name: "Kopi"})
	fmt.Println(string(b))

	b, _ = json.Marshal(Product{Name: "Teh", Stock: 0, Note: "habis"})
	fmt.Println(string(b))

	nol := 0
	b, _ = json.Marshal(Product{Name: "Susu", Discount: &nol})
	fmt.Println(string(b))
}
```

Output:

```
{"name":"Kopi"}
{"name":"Teh","note":"habis"}
{"name":"Susu","discount":0}
```

- `omitempty` membuang field yang bernilai nol: `""`, `0`, `false`, `nil`, slice atau map kosong.
- **Jebakan:** stok teh memang `0`, tapi ikut hilang dari JSON. Client tidak bisa membedakan "stok 0" dari "stok tidak dikirim".
- Solusinya pointer: `*int` bernilai `nil` dibuang, sedangkan pointer ke `0` tetap ditulis (`"discount":0`).

Jadi jangan pasang `omitempty` pada angka atau bool yang nilai nolnya bermakna. Pointer untuk field opsional juga dipakai di request PATCH: [Gin Validation: Opsional & PATCH](#gin-validation--opsional-patch).

### Slice kosong: `null` atau `[]`

```go
type Response struct {
	Data  []Product `json:"data"`
	Total int       `json:"total"`
}

var kosong []Product
b, _ := json.Marshal(Response{Data: kosong})
fmt.Println(string(b))

b, _ = json.Marshal(Response{Data: []Product{}})
fmt.Println(string(b))
```

Output:

```
{"data":null,"total":0}
{"data":[],"total":0}
```

Slice `nil` menjadi `null`, slice kosong yang sudah dibuat menjadi `[]`. Banyak client (misalnya JavaScript yang memanggil `data.map(...)`) error kalau menerima `null`. Untuk daftar di response API, mulai dari `[]Product{}` atau `make([]Product, 0)`.

## JSON → struct: `json.Unmarshal`

**Kegunaan:** membaca body request dari client, membaca data dari cache, membaca file konfigurasi atau balasan API lain.

```go
type Product struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Price int    `json:"price"`
}

func main() {
	body := []byte(`{"id": 1, "name": "Kopi", "price": 25000}`)
	var p Product
	err := json.Unmarshal(body, &p)
	fmt.Printf("%+v %v\n", p, err)

	var q Product
	json.Unmarshal([]byte(`{"name": "Teh"}`), &q)
	fmt.Printf("%+v\n", q)

	var r Product
	json.Unmarshal([]byte(`{"NAME": "Susu"}`), &r)
	fmt.Printf("%+v\n", r)
}
```

Output:

```
{ID:1 Name:Kopi Price:25000} <nil>
{ID:0 Name:Teh Price:0}
{ID:0 Name:Susu Price:0}
```

- `json.Unmarshal(data, &p)` butuh **alamat** (`&p`), supaya bisa mengisi variabelnya.
- Key yang tidak ada di JSON membuat field-nya tetap bernilai nol. Tidak ada error. Untuk mewajibkan field, pakai validasi (lihat [Gin Validation](#gin-validation--pengantar)).
- Nama key dicocokkan **tanpa membedakan huruf besar dan kecil**: `"NAME"` tetap masuk ke `Name`.

```anim
{
  "title": "Marshal dan Unmarshal: tag json menghubungkan field Go dan key JSON",
  "layout": "flow",
  "nodes": [
    {"id": "s1", "label": "struct `Product`", "sub": "`Name: \"Kopi\"`"},
    {"id": "js", "label": "JSON", "sub": "`{\"name\":\"Kopi\"}`"},
    {"id": "s2", "label": "struct `Product`", "sub": "diisi lewat `&p`"}
  ],
  "edges": [
    {"from": "s1", "to": "js", "label": "`json.Marshal`"},
    {"from": "js", "to": "s2", "label": "`json.Unmarshal`"}
  ],
  "steps": [
    {"nodes": ["s1"], "text": "Struct Go dengan field `Name` dan tag `json:\"name\"`."},
    {"nodes": ["js"], "edges": ["s1>js"], "token": {"edge": "s1>js", "label": "[]byte"}, "text": "`json.Marshal` membaca tag, jadi key-nya `name`, bukan `Name`. Hasilnya `[]byte` berisi JSON."},
    {"nodes": ["js"], "text": "Teks JSON ini yang dikirim ke client sebagai body response, atau disimpan di Redis."},
    {"nodes": ["s2"], "edges": ["js>s2"], "token": {"edge": "js>s2", "label": "&p"}, "text": "`json.Unmarshal(b, &p)` mencocokkan key `name` ke field `Name` dan mengisi struct lewat alamatnya."}
  ]
}
```

### Field asing diabaikan, kecuali diminta ketat

**Kegunaan:** menolak body request yang berisi field yang tidak dikenal, misalnya client nakal yang mengirim `"is_admin": true`, atau typo nama field yang membuat datanya diam-diam tidak tersimpan.

Secara bawaan, key yang tidak ada di struct diabaikan tanpa error:

```go
body := []byte(`{"name": "Kopi", "price": 25000, "is_admin": true}`)
var p Product
err := json.Unmarshal(body, &p)
fmt.Printf("%+v %v\n", p, err)
```

Output:

```
{Name:Kopi Price:25000} <nil>
```

Untuk menolaknya, pakai `json.Decoder` dengan `DisallowUnknownFields`:

```go
body := `{"name": "Kopi", "price": 25000, "is_admin": true}`
dec := json.NewDecoder(strings.NewReader(body))
dec.DisallowUnknownFields()

var p Product
err := dec.Decode(&p)
fmt.Println(err)
```

Output:

```
json: unknown field "is_admin"
```

`json.NewDecoder` membaca langsung dari `io.Reader` (lihat [Interface](#dasar-go--interface)), misalnya body request HTTP, tanpa perlu `io.ReadAll` dulu.

### Error saat unmarshal

```go
var p Product
err := json.Unmarshal([]byte(`{"name": "Kopi", "price": "25000"}`), &p)
fmt.Println(err)

err = json.Unmarshal([]byte(`{"name": "Kopi",}`), &p)
fmt.Println(err)

err = json.Unmarshal([]byte(`{"name": "Kopi"}`), p)
fmt.Println(err)
```

Output:

```
json: cannot unmarshal string into Go struct field Product.price of type int
invalid character '}' looking for beginning of object key string
json: Unmarshal(non-pointer main.Product)
```

| Error | Penyebab |
| --- | --- |
| `cannot unmarshal string into ... of type int` | tipe salah: `"25000"` (teks) untuk field `int` |
| `invalid character ...` | JSON rusak, misalnya koma di akhir |
| `Unmarshal(non-pointer ...)` | lupa `&` |

Di API, dua error pertama berarti request client salah, jadi dijawab `400 Bad Request`. Lihat [Gin Validation: Error Handling](#gin-validation--error-handling).

## JSON yang bentuknya bebas: `map[string]any`

**Kegunaan:** membaca JSON yang strukturnya tidak diketahui atau berubah-ubah, misalnya webhook dari layanan lain atau field `metadata` bebas.

```go
body := []byte(`{"name": "Kopi", "price": 25000, "tags": ["panas", "manis"], "meta": {"rating": 4.5}}`)
var data map[string]any
err := json.Unmarshal(body, &data)
fmt.Println(data, err)

fmt.Printf("%T %T %T %T\n", data["name"], data["price"], data["tags"], data["meta"])

price, ok := data["price"].(float64)
fmt.Println(int(price), ok)

_, ok = data["price"].(int)
fmt.Println(ok)

meta := data["meta"].(map[string]any)
fmt.Println(meta["rating"])
```

Output:

```
map[meta:map[rating:4.5] name:Kopi price:25000 tags:[panas manis]] <nil>
string float64 []interface {} map[string]interface {}
25000 true
false
4.5
```

| JSON | Tipe Go di dalam `any` |
| --- | --- |
| teks | `string` |
| angka (termasuk `25000`) | `float64` |
| `true` / `false` | `bool` |
| array | `[]any` |
| objek | `map[string]any` |
| `null` | `nil` |

- **Jebakan:** semua angka menjadi `float64`, termasuk angka bulat. `data["price"].(int)` gagal (`ok = false`).
- Setiap nilai harus dikeluarkan dengan type assertion. Kodenya cepat panjang dan rawan panic.

Kalau bentuk JSON-nya sudah diketahui, **selalu pakai struct**. `map[string]any` hanya untuk yang benar-benar bebas.

## Daftar dan struct bersarang

```go
type Product struct {
	Name  string `json:"name"`
	Price int    `json:"price"`
}

type Response struct {
	Data  []Product `json:"data"`
	Total int       `json:"total"`
}

func main() {
	body := []byte(`[{"name":"Kopi","price":25000},{"name":"Teh","price":15000}]`)
	var list []Product
	json.Unmarshal(body, &list)
	fmt.Println(len(list), list[1].Name)

	b, _ := json.Marshal(Response{Data: list, Total: len(list)})
	fmt.Println(string(b))
}
```

Output:

```
2 Teh
{"data":[{"name":"Kopi","price":25000},{"name":"Teh","price":15000}],"total":2}
```

Array JSON di-unmarshal ke slice, objek di dalam objek ke struct di dalam struct. Bentuk `{"data": [...], "total": n}` ini sering dipakai sebagai response daftar di API.

## Ringkasan

| Mau | Tulis |
| --- | --- |
| struct → JSON | `b, err := json.Marshal(v)` |
| JSON rapi | `json.MarshalIndent(v, "", "  ")` |
| JSON → struct | `err := json.Unmarshal(b, &v)` |
| baca dari reader (body) | `json.NewDecoder(r).Decode(&v)` |
| tolak field asing | `dec.DisallowUnknownFields()` |
| nama key | `` `json:"name"` `` |
| buang kalau kosong | `` `json:"note,omitempty"` `` (hati-hati dengan angka 0) |
| jangan pernah ditulis | `` `json:"-"` `` |
| opsional yang bisa 0 | pointer: `*int` |
| daftar kosong jadi `[]` | `make([]T, 0)` |

Halaman berikutnya: memastikan kode benar secara otomatis dengan [Testing Dasar](#dasar-go--testing).
