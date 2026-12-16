Setelah file config dibaca, langkah berikutnya adalah mengambil nilainya. Caranya dengan method `Get…`, dan kamu pilih method sesuai tipe data yang kamu mau: `GetString` untuk teks, `GetInt` untuk angka, dan seterusnya.

Viper otomatis mengubah tipe data (memakai package `spf13/cast`). Contohnya, env var selalu berupa teks, jadi port dari env var adalah `"3000"` (string). Tapi kamu tetap bisa membacanya dengan `GetInt` dan mendapat angka `3000`.

## Getter per tipe

**Getter** artinya method untuk mengambil nilai. Pilih yang sesuai tipe yang kamu butuhkan:

| Method | Tipe hasil | Contoh nilai di config |
| --- | --- | --- |
| `Get(key)` | `any` | apa saja, kamu harus mengubah tipenya sendiri (type assertion) |
| `GetString(key)` | `string` | `"localhost"` |
| `GetBool(key)` | `bool` | `true`, `"true"`, `"1"` |
| `GetInt`, `GetInt32`, `GetInt64` | bilangan bulat | `3000`, `"3000"` |
| `GetUint`, `GetUint8`, `GetUint16`, `GetUint32`, `GetUint64` | bilangan bulat tanpa minus | `8` |
| `GetFloat64(key)` | `float64` | `0.75` |
| `GetDuration(key)` | `time.Duration` | `"10m"`, `"1h30m"`, `"500ms"` |
| `GetTime(key)` | `time.Time` | `"2026-01-31T10:00:00Z"` |
| `GetStringSlice(key)` | `[]string` | list YAML, atau `"a b c"` (dipisah spasi) |
| `GetIntSlice(key)` | `[]int` | `[1, 2, 3]` |
| `GetStringMap(key)` | `map[string]any` | satu blok bertingkat |
| `GetStringMapString(key)` | `map[string]string` | blok yang isinya string semua |
| `GetStringMapStringSlice(key)` | `map[string][]string` | blok yang isinya list string |
| `GetSizeInBytes(key)` | `uint` | `"10mb"`, `"512kb"` |

Contoh pemakaian:

```go
host     := v.GetString("database.host")
port     := v.GetInt("database.port")
debug    := v.GetBool("app.debug")
timeout  := v.GetDuration("server.read_timeout") // "15s" → 15 * time.Second
origins  := v.GetStringSlice("server.allowed_origins")
labels   := v.GetStringMapString("app.labels")
maxBody  := v.GetSizeInBytes("server.max_body")   // "10mb" → 10485760

// bilangan bulat dengan ukuran lain, sesuai tipe field-nya
conns32  := v.GetInt32("database.max_open_conns")  // int32
conns64  := v.GetInt64("database.max_open_conns")  // int64
workers  := v.GetUint("app.workers")               // uint
retry    := v.GetUint8("app.max_retry")            // uint8
port16   := v.GetUint16("database.port")           // uint16
burst    := v.GetUint32("app.rate_limit")          // uint32
maxRows  := v.GetUint64("app.max_rows")            // uint64

// desimal, waktu, list angka, dan blok berisi list string
ratio    := v.GetFloat64("app.sample_ratio")       // 0.75
mulai    := v.GetTime("app.start_at")              // "2026-01-31T10:00:00Z" → time.Time
ports    := v.GetIntSlice("server.ports")          // [1, 2, 3] → []int{1, 2, 3}
roles    := v.GetStringMapStringSlice("app.roles") // admin: [read, write] → map[admin:[read write]]
```

Dua yang sangat praktis:

- `GetDuration` mengubah teks seperti `"15s"` (15 detik) atau `"1h30m"` (1,5 jam) menjadi `time.Duration`.
- `GetSizeInBytes` mengubah teks seperti `"10mb"` menjadi jumlah byte.

## Key yang tidak ada → zero value, bukan error

Kalau key-nya tidak ada (atau salah ketik), Viper **tidak** memberi error. Viper diam-diam mengembalikan **zero value**, yaitu nilai kosong bawaan Go untuk tipe itu:

```go
v.GetString("tidak.ada") // ""
v.GetInt("tidak.ada")    // 0
v.GetBool("tidak.ada")   // false
```

**Jebakan:** kamu menulis `v.GetString("databse.host")` (typo, kurang huruf `a`). Hasilnya `""`, tanpa error. Aplikasi jalan terus, lalu gagal konek ke database dengan pesan yang membingungkan.

Untuk key yang **wajib** ada, cek dengan `IsSet`, atau validasi struct setelah `Unmarshal` (dibahas di bab Unmarshal ke Struct).

```go
if !v.IsSet("database.dsn") {
	return errors.New("database.dsn wajib diisi")
}

// InConfig: true hanya kalau key tertulis di file config
if !v.InConfig("database.dsn") {
	log.Println("database.dsn tidak ada di file, dari env var atau default")
}
```

| Method | Mengembalikan `true` kalau… |
| --- | --- |
| `IsSet(key)` | key punya nilai dari sumber mana pun, **termasuk default** |
| `InConfig(key)` | key ada di file config |

**Jebakan:** `IsSet` juga menghitung nilai dari `SetDefault`. Jadi kalau sebuah key punya default, `IsSet` **selalu** `true`, walaupun key itu tidak ada di file maupun env var.

## Nilai yang tidak bisa dikonversi

Bagaimana kalau nilainya ada, tapi tidak bisa diubah ke tipe yang diminta? `Get…` juga tidak memberi error. Hasilnya zero value:

```yaml
server:
  port: "tiga ribu"
```

```go
v.GetInt("server.port") // 0, tanpa error
```

Teks `"tiga ribu"` tidak bisa jadi angka, jadi hasilnya `0`, dan kamu tidak diberi tahu.

Kalau kamu butuh error yang jelas, ada dua pilihan:

- Baca dengan `Unmarshal` ke struct. `Unmarshal` mengembalikan error kalau tipenya tidak cocok.
- Ambil dengan `Get`, lalu ubah sendiri dengan `cast.ToIntE`. Versi `...E` mengembalikan error.

## Key bertingkat dan `Sub`

Misalnya config punya dua database:

```yaml
database:
  primary:
    host: "db-1"
    port: 3306
  replica:
    host: "db-2"
    port: 3306
```

Kamu bisa membaca dengan path lengkap (`database.primary.host`). Atau, dengan `Sub`, kamu "memotong" satu bagian config menjadi wadah Viper baru yang hanya berisi bagian itu:

```go
v.GetString("database.primary.host") // db-1

primary := v.Sub("database.primary") // *viper.Viper berisi bagian itu saja
primary.GetString("host")            // db-1
primary.GetInt("port")               // 3306

v.Sub("tidak.ada") // nil → cek sebelum dipakai
```

Kenapa berguna? Misalnya ada fungsi `connectDB(cfg *viper.Viper)`. Fungsi itu cukup membaca `host` dan `port`, tanpa perlu tahu bahwa di file aslinya key itu ada di bawah `database.primary`. Fungsi yang sama bisa dipakai untuk `primary` maupun `replica`.

Catatan:

- Kalau bagiannya tidak ada, `Sub` mengembalikan `nil`. Cek dulu sebelum dipakai, kalau tidak program crash.
- Di Viper v1.21, `Sub` ikut membawa pengaturan env var dari wadah induknya (`SetEnvPrefix`, `SetEnvKeyReplacer`, `AutomaticEnv`). Contoh: kalau ada env `TOKO_DATABASE_DSN`, `v.Sub("database").GetString("dsn")` membaca nilai dari env itu, bukan dari file.

### Key yang mengandung titik (jarang dipakai)

Viper memakai titik untuk memisahkan tingkat. Masalahnya, kalau nama key-nya sendiri mengandung titik (misalnya `"api.example.com": 5`), Viper akan salah mengartikannya. Solusinya, ganti pemisahnya (*delimiter*):

```go
v := viper.NewWithOptions(viper.KeyDelimiter("::"))
v.GetInt("hosts::api.example.com")
```

## Melihat semua isi config

Berguna saat debugging, misalnya untuk mengecek nilai mana yang sebenarnya terbaca:

```go
v.AllKeys()     // []string{"app.name", "database.host", "database.port", ...}
v.AllSettings() // map[string]any bertingkat, gabungan semua sumber
v.Debug()       // cetak semua lapisan (override, flag, env, config, default) ke stdout
```

**Peringatan:** jangan tulis hasil `AllSettings()` atau `Debug()` ke log di production. Password dan secret ikut tercetak.

## Alias (jarang dipakai)

`RegisterAlias` membuat dua nama key menunjuk ke nilai yang sama. Ini berguna kalau kamu mengganti nama key, tapi masih ada config lama yang memakai nama lama:

```go
v.RegisterAlias("db.host", "database.host") // key lama → key baru
v.GetString("db.host") == v.GetString("database.host") // true
```

Jadi kode lama yang membaca `db.host` tetap jalan, walaupun nama barunya `database.host`.
