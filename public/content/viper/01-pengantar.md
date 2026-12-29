**Config** (konfigurasi) adalah pengaturan aplikasi yang tidak ditulis langsung di kode. Contohnya: port server, alamat database, password, mode debug. Pengaturan ini sering berbeda di laptop, di server testing, dan di server produksi. Karena itu nilainya ditaruh di luar kode, misalnya di file `config.yaml` atau di environment variable.

**Viper** (`github.com/spf13/viper`) adalah library Go untuk membaca config itu. Viper bisa mengambil nilai dari banyak tempat sekaligus:

- file (YAML, JSON, TOML, `.env`)
- environment variable
- flag di command line
- nilai default yang ditulis di kode
- key/value store seperti etcd atau Consul

Semua sumber itu digabung, lalu kamu cukup memanggil satu fungsi, misalnya `GetString("database.host")`. Kamu tidak perlu peduli nilainya datang dari mana.

**Biasanya dipakai untuk:**

- membaca `config.yaml` atau `.env`
- menimpa nilai lewat env var saat aplikasi jalan di Docker atau Kubernetes
- membaca flag CLI (sering dipakai bersama Cobra)
- memasukkan semua config ke dalam struct

## Install

```bash
go get github.com/spf13/viper@latest
```

Catatan ini memakai Viper **v1.21**. Sejak v1.20 ada beberapa perubahan besar. Daftarnya ada di bagian bawah halaman ini.

## Contoh paling singkat

Misalnya ada file config seperti ini:

```yaml
# config.yaml
app:
  name: "toko-api"
server:
  port: 3000
database:
  host: "localhost"
  port: 3306
```

Kode untuk membacanya:

```go
package main

import (
	"fmt"

	"github.com/spf13/viper"
)

func main() {
	v := viper.New()
	v.SetConfigFile("config.yaml")

	if err := v.ReadInConfig(); err != nil {
		panic(err)
	}

	fmt.Println(v.GetString("app.name"))      // toko-api
	fmt.Println(v.GetInt("server.port"))      // 3000
	fmt.Println(v.GetString("database.host")) // localhost
}
```

Alurnya ada 3 langkah:

1. `viper.New()` membuat "wadah" config baru.
2. `SetConfigFile` memberi tahu file mana yang dibaca, lalu `ReadInConfig` benar-benar membacanya.
3. `GetString`, `GetInt`, dan teman-temannya mengambil nilainya.

```anim
{
  "title": "config.yaml dibaca ke v, lalu nilainya diambil",
  "layout": "flow",
  "nodes": [
    {"id": "file", "label": "`config.yaml`", "sub": "di disk"},
    {"id": "rc", "label": "`ReadInConfig()`"},
    {"id": "v", "label": "`v`", "sub": "wadah config"},
    {"id": "get", "label": "ambil nilai", "sub": "`GetString`, `GetInt`"}
  ],
  "edges": [
    {"from": "file", "to": "rc"},
    {"from": "rc", "to": "v"},
    {"from": "v", "to": "get"}
  ],
  "steps": [
    {"nodes": ["v"], "text": "`viper.New()` membuat \"wadah\" config baru, `v`."},
    {"nodes": ["file"], "text": "`SetConfigFile(\"config.yaml\")` hanya memberi tahu nama file-nya; belum ada yang dibaca."},
    {"nodes": ["rc"], "edges": ["file>rc"], "token": {"edge": "file>rc", "label": "config.yaml"}, "text": "`ReadInConfig()` membuka `config.yaml` dari disk dan membaca isinya sesuai format (YAML, JSON, dan lain-lain)."},
    {"nodes": ["v"], "edges": ["rc>v"], "token": {"edge": "rc>v", "label": "nilai"}, "text": "Semua nilainya disimpan di dalam `v`."},
    {"nodes": ["get"], "edges": ["v>get"], "token": {"edge": "v>get", "label": "toko-api"}, "text": "`v.GetString(\"app.name\")` mengambil nilainya, `toko-api`; key bertingkat dibaca dengan titik."},
    {"nodes": ["rc"], "text": "Kalau `ReadInConfig` tidak dipanggil, tidak ada error, tapi semua nilai kosong: `app.name=\"\"`, `server.port=0`."}
  ]
}
```

Di YAML, `host` berada **di dalam** `database`. Key bertingkat seperti ini (*nested*) dibaca dengan titik: `database.host`.

### Apa gunanya `ReadInConfig` dan `panic(err)`?

```go
if err := v.ReadInConfig(); err != nil {
	panic(err)
}
```

`SetConfigFile("config.yaml")` **hanya memberi tahu** nama file-nya. Belum ada yang dibaca. `ReadInConfig()` yang benar-benar:

1. membuka file `config.yaml` dari disk,
2. membaca isinya sesuai format (YAML, JSON, dan lain-lain),
3. menyimpan semua nilainya di dalam `v`.

Setelah itu barulah `GetString`, `GetInt`, dan teman-temannya punya isi. Hasil tesnya:

| Keadaan | Hasil |
| --- | --- |
| `ReadInConfig` **tidak** dipanggil | `app.name=""`, `server.port=0`. Tidak ada error, tapi semua nilai kosong |
| `ReadInConfig` dipanggil | `app.name="toko-api"`, `server.port=3000` |
| file tidak ada | error: `open tidakada.yaml: no such file or directory` |
| isi YAML salah tulis | error: `While parsing config: yaml: line 2: found unexpected end of stream` |

Baris pertama paling berbahaya: kalau lupa memanggil `ReadInConfig`, program **tetap jalan** dengan nilai kosong. Contohnya port jadi `0` dan alamat database jadi `""`, lalu error-nya baru muncul di tempat lain yang membingungkan.

**Kenapa `panic(err)`?** Kalau file config tidak ada atau isinya rusak, aplikasi tidak tahu harus konek ke database mana atau jalan di port berapa. Lebih baik program langsung berhenti saat start dengan pesan yang jelas, daripada jalan dengan config kosong. `panic` di sini artinya "berhenti sekarang juga, ada yang salah dengan setup".

`panic` boleh diganti cara lain yang hasilnya sama-sama berhenti, misalnya `log.Fatalf("gagal baca config: %v", err)`. Di dalam fungsi yang mengembalikan error, lebih rapi `return err`, lalu `main` yang memutuskan berhenti.

Ada kalanya file config memang **boleh tidak ada**, misalnya di Docker semua nilai diisi lewat environment variable. Untuk kasus itu, error "file tidak ditemukan" diabaikan, tapi error lain tetap menghentikan program. Caranya dibahas di bab Membaca File Config.

## Instance global vs `viper.New()`

**Instance** artinya satu "wadah" config. Viper menyediakan satu wadah bawaan yang global, artinya bisa dipakai dari file mana saja. Semua fungsi yang dipanggil langsung dari package, seperti `viper.GetString` dan `viper.SetDefault`, memakai wadah global ini.

Kamu juga bisa membuat wadah sendiri dengan `viper.New()`. Bedanya:

```go
// 1. Instance global: praktis untuk program kecil
viper.SetConfigFile("config.yaml")
viper.ReadInConfig()
viper.GetString("app.name")

// 2. Instance sendiri: lebih mudah dites dan tidak ada state global
v := viper.New()
v.SetConfigFile("config.yaml")
v.ReadInConfig()
v.GetString("app.name")
```

| | `viper.X()` (global) | `v := viper.New()` |
| --- | --- | --- |
| Cara pakai | bisa dipanggil dari mana saja | harus dikirim sebagai parameter ke fungsi yang butuh |
| Testing | test yang satu bisa mengganggu test lain, jadi perlu `viper.Reset()` | setiap test punya wadah sendiri, tidak saling ganggu |
| Cocok untuk | script dan CLI kecil | aplikasi, dan dipakai bersama dependency injection |

Nama method di wadah sendiri sama persis dengan fungsi global-nya (`v.GetString` vs `viper.GetString`). Jadi semua contoh di catatan ini berlaku untuk keduanya. Kalau butuh pengaturan tambahan saat membuat wadah, pakai `viper.NewWithOptions(...)`.

**Gampangnya:** program kecil boleh pakai global. Aplikasi sungguhan lebih baik pakai `viper.New()`.

## Sumber config dan urutan prioritasnya

Bagaimana kalau satu key ada di beberapa tempat sekaligus? Misalnya port ditulis di file **dan** di env var. Viper punya urutan prioritas. Yang dipakai adalah sumber yang **paling atas** di tabel ini:

| Prioritas | Sumber | Diisi dengan |
| --- | --- | --- |
| 1 (tertinggi) | override di kode | `v.Set(key, value)` |
| 2 | flag CLI | `v.BindPFlag` / `v.BindPFlags` |
| 3 | environment variable | `v.AutomaticEnv()` / `v.BindEnv` |
| 4 | file config | `v.ReadInConfig()` |
| 5 | key/value store | `v.AddRemoteProvider` + `v.ReadRemoteConfig()` |
| 6 (terendah) | nilai default | `v.SetDefault(key, value)` |

Contoh: di `config.yaml`, `server.port` bernilai `3000`. Tapi ada env var `SERVER_PORT=8080` yang sudah dihubungkan (*di-bind*) ke Viper. Env var lebih tinggi dari file, jadi `GetInt("server.port")` mengembalikan `8080`.

Penjelasan lengkapnya ada di bab Default, Set & Urutan Prioritas.

## Format file yang didukung

| Format | Ekstensi | Bawaan? |
| --- | --- | --- |
| YAML | `.yaml`, `.yml` | ya |
| JSON | `.json` | ya |
| TOML | `.toml` | ya |
| dotenv | `.env` | ya |
| HCL, INI, Java properties | `.hcl`, `.ini`, `.properties` | tidak, sejak v1.20 harus didaftarkan dari `github.com/go-viper/encoding` |

"Bawaan" artinya langsung bisa dipakai tanpa install apa-apa lagi.

## Huruf besar dan kecil di key dianggap sama

Viper menyimpan semua key dalam huruf kecil. Jadi `GetString("Database.Host")` dan `GetString("database.host")` hasilnya sama.

**Jebakan:** kalau di file config ada dua key yang cuma beda huruf besar-kecil (misalnya `Port` dan `port`), keduanya dianggap key yang sama, dan yang satu akan menimpa yang lain.

## Perubahan penting di v1.20+

Bagian ini penting kalau kamu membaca tutorial lama atau meng-upgrade project lama.

- Package `mapstructure` pindah ke `github.com/go-viper/mapstructure/v2`. Kalau kode kamu meng-import `github.com/mitchellh/mapstructure` untuk opsi `Unmarshal`, ganti import-nya.
- HCL, INI, dan Java properties dikeluarkan dari Viper inti (lihat tabel di atas).
- Remote provider (etcd, Consul, Firestore, NATS) dipindah ke package terpisah `github.com/spf13/viper/remote`. Package ini di-import dengan `_` (import yang hanya untuk "mendaftarkan" fitur, tanpa dipanggil langsung).
- Ada API baru untuk mencari file config (`viper.WithFinder`) dan untuk encoding (`viper.WithCodecRegistry`).
