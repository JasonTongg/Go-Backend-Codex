Ringkasan syntax Viper untuk dicari cepat. Setiap bagian menampilkan beberapa versi syntax untuk pekerjaan yang sama dalam bentuk kartu, jadi mudah dibandingkan. **Klik kartu untuk membuka kode dan penjelasannya dalam ukuran besar.** Dengan mouse, cukup arahkan kursor ke kartu untuk mengintip penjelasannya. Kartu bertanda ★ dengan garis berwarna adalah versi yang disarankan. Penjelasan lengkapnya ada di bab masing-masing.

Semua hasil di komentar kode adalah hasil menjalankan kodenya dengan Viper v1.21.

```guide
{
  "q": "Mau cari kode untuk apa?",
  "options": [
    {
      "label": "Menyiapkan Viper",
      "hint": "viper.New · NewWithOptions",
      "q": "Kamu membuat apa?",
      "options": [
        {
          "label": "Aplikasi sungguhan, terutama yang punya test",
          "hint": "viper.New()",
          "cards": [
            "Membuat wadah config / Wadah sendiri ★"
          ]
        },
        {
          "label": "Script atau CLI kecil dengan satu main",
          "hint": "viper.SetConfigFile",
          "cards": [
            "Membuat wadah config / Wadah global"
          ]
        },
        {
          "label": "Butuh pengaturan khusus, misalnya pemisah key",
          "hint": "NewWithOptions · KeyDelimiter",
          "cards": [
            "Membuat wadah config / Wadah dengan opsi"
          ]
        }
      ]
    },
    {
      "label": "Membaca file config",
      "hint": "SetConfigFile · ReadInConfig · MergeInConfig",
      "q": "Situasinya bagaimana?",
      "options": [
        {
          "label": "Lokasi file sudah pasti",
          "hint": "SetConfigFile + ReadInConfig",
          "cards": [
            "Membaca file config / Path langsung ★"
          ]
        },
        {
          "label": "File bisa ada di beberapa folder",
          "hint": "SetConfigName + AddConfigPath",
          "cards": [
            "Membaca file config / Cari di beberapa folder"
          ]
        },
        {
          "label": "File boleh tidak ada",
          "hint": "ConfigFileNotFoundError",
          "cards": [
            "Membaca file config / File boleh tidak ada"
          ]
        },
        {
          "label": "File tanpa ekstensi atau ekstensinya tidak dikenal",
          "hint": "SetConfigType",
          "cards": [
            "Membaca file config / Ekstensi tidak dikenal"
          ]
        },
        {
          "label": "Config berasal dari teks atau file embed",
          "hint": "ReadConfig",
          "cards": [
            "Membaca file config / Dari teks atau embed"
          ]
        },
        {
          "label": "Menggabung dengan config lain",
          "hint": "MergeInConfig · MergeConfig · MergeConfigMap",
          "q": "Config tambahannya dari mana?",
          "options": [
            {
              "label": "File kedua, misalnya config.local.yaml",
              "hint": "MergeInConfig",
              "cards": [
                "Membaca file config / Gabung file kedua ★"
              ]
            },
            {
              "label": "Teks",
              "hint": "MergeConfig",
              "cards": [
                "Membaca file config / Gabung dari teks"
              ]
            },
            {
              "label": "Map yang dihitung program",
              "hint": "MergeConfigMap",
              "cards": [
                "Membaca file config / Gabung dari map"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Mengambil nilai",
      "hint": "GetString · GetInt · Sub · IsSet",
      "q": "Nilainya seperti apa?",
      "options": [
        {
          "label": "Satu nilai dengan tipe yang jelas",
          "hint": "GetString · GetInt · GetBool",
          "cards": [
            "Mengambil nilai / Getter per tipe ★"
          ]
        },
        {
          "label": "Durasi atau ukuran, misalnya timeout",
          "hint": "GetDuration · GetSizeInBytes",
          "cards": [
            "Mengambil nilai / Durasi dan ukuran"
          ]
        },
        {
          "label": "Daftar nilai",
          "hint": "GetStringSlice",
          "cards": [
            "Mengambil nilai / Daftar (slice)"
          ]
        },
        {
          "label": "Tipenya tidak pasti",
          "hint": "v.Get",
          "cards": [
            "Mengambil nilai / Get: tipe bebas"
          ]
        },
        {
          "label": "Satu blok nilai, misalnya semua isi database",
          "hint": "Sub",
          "cards": [
            "Mengambil nilai / Satu blok dengan Sub ★"
          ]
        },
        {
          "label": "Mengecek apakah sebuah key ada",
          "hint": "IsSet · InConfig",
          "cards": [
            "Mengambil nilai / Cek ada atau tidak"
          ]
        },
        {
          "label": "Melihat semua isi config untuk debugging",
          "hint": "AllKeys · AllSettings · Debug",
          "cards": [
            "Mengambil nilai / Lihat semua isi"
          ]
        }
      ]
    },
    {
      "label": "Nilai bawaan dan memaksa nilai",
      "hint": "SetDefault · Set",
      "q": "Mau yang mana?",
      "options": [
        {
          "label": "Nilai bawaan untuk satu key",
          "hint": "SetDefault",
          "cards": [
            "Default dan override / Default per key ★"
          ]
        },
        {
          "label": "Nilai bawaan untuk satu blok sekaligus",
          "hint": "SetDefault + map",
          "cards": [
            "Default dan override / Default satu blok"
          ]
        },
        {
          "label": "Memaksa sebuah nilai, misalnya di test",
          "hint": "Set",
          "cards": [
            "Default dan override / Set: paksa nilai"
          ]
        }
      ]
    },
    {
      "label": "Environment variable dan file .env",
      "hint": "AutomaticEnv · BindEnv · godotenv.Load",
      "q": "Kebutuhannya apa?",
      "options": [
        {
          "label": "Semua key bisa diisi dari env var",
          "hint": "SetEnvPrefix + AutomaticEnv",
          "cards": [
            "Environment variable / AutomaticEnv untuk semua key ★"
          ]
        },
        {
          "label": "Hanya key tertentu, dengan nama env otomatis",
          "hint": "BindEnv(key)",
          "cards": [
            "Environment variable / BindEnv dengan nama otomatis"
          ]
        },
        {
          "label": "Nama env var sendiri, misalnya PORT",
          "hint": "BindEnv(key, name)",
          "cards": [
            "Environment variable / BindEnv dengan nama sendiri ★"
          ]
        },
        {
          "label": "Satu key bisa datang dari beberapa nama env var",
          "hint": "BindEnv(key, a, b)",
          "cards": [
            "Environment variable / BindEnv dengan beberapa nama"
          ]
        },
        {
          "label": "Env var yang nilainya kosong",
          "hint": "AllowEmptyEnv",
          "cards": [
            "Environment variable / Env var kosong"
          ]
        },
        {
          "label": "Membaca file .env sebagai config",
          "hint": "SetConfigFile(\".env\")",
          "cards": [
            "File .env / Dibaca sebagai file config"
          ]
        },
        {
          "label": "Memuat file .env menjadi env var",
          "hint": "godotenv.Load + AutomaticEnv",
          "cards": [
            "File .env / Dimuat jadi env var ★"
          ]
        }
      ]
    },
    {
      "label": "Memasukkan config ke struct",
      "hint": "Unmarshal · UnmarshalKey · UnmarshalExact",
      "q": "Kebutuhannya apa?",
      "options": [
        {
          "label": "Memasukkan semua config ke struct",
          "hint": "Unmarshal",
          "cards": [
            "Unmarshal ke struct / Unmarshal semua ★"
          ]
        },
        {
          "label": "Memastikan env var ikut terbaca",
          "hint": "SetDefault + Unmarshal",
          "cards": [
            "Unmarshal ke struct / Supaya env var ikut masuk ★"
          ]
        },
        {
          "label": "Hanya satu blok yang dibutuhkan",
          "hint": "UnmarshalKey",
          "cards": [
            "Unmarshal ke struct / Hanya satu blok"
          ]
        },
        {
          "label": "Menolak key yang salah ketik",
          "hint": "UnmarshalExact",
          "cards": [
            "Unmarshal ke struct / Tolak key tidak dikenal"
          ]
        },
        {
          "label": "Memakai tag yaml yang sudah ada",
          "hint": "DecoderConfig.TagName",
          "cards": [
            "Unmarshal ke struct / Pakai tag yaml"
          ]
        },
        {
          "label": "Field bertipe khusus seperti time.Time",
          "hint": "DecodeHook · ComposeDecodeHookFunc",
          "cards": [
            "Unmarshal ke struct / Decode hook tambahan"
          ]
        }
      ]
    },
    {
      "label": "Flag command line",
      "hint": "BindPFlag · BindPFlags",
      "q": "Flag-nya bagaimana?",
      "options": [
        {
          "label": "Satu flag untuk satu key",
          "hint": "BindPFlag",
          "cards": [
            "Flag command line / Satu flag ke satu key ★"
          ]
        },
        {
          "label": "Semua flag sekaligus",
          "hint": "BindPFlags",
          "cards": [
            "Flag command line / Semua flag sekaligus"
          ]
        },
        {
          "label": "Aplikasi memakai Cobra",
          "hint": "cmd.Flags + BindPFlag",
          "cards": [
            "Flag command line / Bersama Cobra"
          ]
        },
        {
          "label": "Memakai package flag bawaan Go",
          "hint": "AddGoFlagSet",
          "cards": [
            "Flag command line / Flag bawaan Go"
          ]
        }
      ]
    },
    {
      "label": "Menulis dan memantau file config",
      "hint": "WriteConfig · SafeWriteConfig · WatchConfig",
      "q": "Mau melakukan apa?",
      "options": [
        {
          "label": "Menyimpan perubahan ke file yang sedang dipakai",
          "hint": "WriteConfig",
          "cards": [
            "Menulis config ke file / Timpa file yang dipakai"
          ]
        },
        {
          "label": "Membuat file awal hanya kalau belum ada",
          "hint": "SafeWriteConfig",
          "cards": [
            "Menulis config ke file / Tulis hanya kalau belum ada ★"
          ]
        },
        {
          "label": "Menulis ke path lain, misalnya backup",
          "hint": "WriteConfigAs",
          "cards": [
            "Menulis config ke file / Tulis ke path lain"
          ]
        },
        {
          "label": "Menampilkan config ke io.Writer",
          "hint": "WriteConfigTo",
          "cards": [
            "Menulis config ke file / Tulis ke io.Writer"
          ]
        },
        {
          "label": "Mencatat bahwa file berubah",
          "hint": "WatchConfig + OnConfigChange",
          "cards": [
            "Memantau perubahan file / WatchConfig dasar"
          ]
        },
        {
          "label": "Memuat ulang config tanpa restart server",
          "hint": "OnConfigChange + atomic.Pointer",
          "cards": [
            "Memantau perubahan file / Reload aman ★"
          ]
        }
      ]
    },
    {
      "label": "Testing",
      "hint": "ReadConfig · Set · t.Setenv · Reset",
      "q": "Yang mau diuji apa?",
      "options": [
        {
          "label": "Fungsi yang membaca config dari teks",
          "hint": "SetConfigType + ReadConfig",
          "cards": [
            "Testing / Config dari teks ★"
          ]
        },
        {
          "label": "Test yang butuh satu-dua nilai saja",
          "hint": "viper.New + Set",
          "cards": [
            "Testing / Paksa nilai dengan Set"
          ]
        },
        {
          "label": "Memastikan env var menimpa nilai file",
          "hint": "t.Setenv + AutomaticEnv",
          "cards": [
            "Testing / Env var di test ★"
          ]
        },
        {
          "label": "Kode lama yang memakai wadah global",
          "hint": "viper.Reset",
          "cards": [
            "Testing / Wadah global: Reset"
          ]
        }
      ]
    }
  ]
}
```

## Config dan struct yang dipakai

```yaml
# config.yaml
app:
  name: "toko-api"
  debug: false
server:
  host: "0.0.0.0"
  port: 3000
  read_timeout: "15s"
  allowed_origins: ["https://a.com", "https://b.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

```go
type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type AppConfig struct {
	Name  string `mapstructure:"name"`
	Debug bool   `mapstructure:"debug"`
}

type ServerConfig struct {
	Host           string        `mapstructure:"host"`
	Port           int           `mapstructure:"port"`
	ReadTimeout    time.Duration `mapstructure:"read_timeout"`
	AllowedOrigins []string      `mapstructure:"allowed_origins"`
}

type DatabaseConfig struct {
	DSN             string        `mapstructure:"dsn"`
	MaxOpenConns    int           `mapstructure:"max_open_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"`
}
```

Di semua kartu, `v` adalah wadah dari `viper.New()`, dan env var aplikasi memakai awalan `TOKO_`.

## Membuat wadah config

**Kegunaan:** langkah pertama di setiap aplikasi yang memakai Viper: menyiapkan "wadah" tempat semua config disimpan.

<div class="versions">

#### Wadah sendiri ★

`viper.New()` membuat wadah config baru yang kosong. Semua method (`SetConfigFile`, `GetString`, dan lain-lain) dipanggil dari wadah itu.

- Wadah ini tidak dibagi dengan bagian lain program. Kirim `v` sebagai parameter ke fungsi yang butuh.
- Setiap test bisa membuat wadahnya sendiri, jadi test tidak saling mengganggu.

**Pakai kalau:** aplikasi sungguhan, terutama yang punya test atau memakai dependency injection.

**Hati-hati:** jangan memanggil `viper.New()` lagi di fungsi lain lalu berharap isinya sama. Wadah baru selalu kosong.

```go
v := viper.New()
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
name := v.GetString("app.name") // toko-api
```

#### Wadah global

Fungsi yang dipanggil langsung dari package (`viper.GetString`, `viper.SetDefault`) memakai satu wadah bawaan yang global, jadi bisa dipanggil dari file mana saja tanpa dikirim sebagai parameter.

- Wadah global dan wadah dari `viper.New()` terpisah. Nilai yang di-`Set` di global tidak terlihat di `v`.

**Pakai kalau:** script atau CLI kecil dengan satu `main`.

**Hati-hati:** nilai dari satu test tertinggal di test berikutnya. Panggil `viper.Reset()` di awal setiap test.

```go
viper.SetConfigFile("config.yaml")
err := viper.ReadInConfig()
// toko-api
name := viper.GetString("app.name")
```

#### Wadah dengan opsi

`viper.NewWithOptions` membuat wadah baru dengan pengaturan tambahan.

- `viper.KeyDelimiter("::")`: ganti pemisah key dari titik ke `::`, untuk key yang namanya mengandung titik (misalnya nama domain).
- `viper.ExperimentalBindStruct()`: `Unmarshal` ikut membaca env var untuk semua field struct, walaupun key-nya tidak ada di file atau default.

**Pakai kalau:** salah satu kebutuhan di atas memang ada. Untuk kebanyakan aplikasi, `viper.New()` sudah cukup.

```go
v := viper.NewWithOptions(
	viper.KeyDelimiter("::"),
)
v.Set("hosts::api.example.com", 5)
n := v.GetInt("hosts::api.example.com") // 5
```

</div>

**Rekomendasi:** `viper.New()` untuk aplikasi, global hanya untuk script kecil. Detail di [Apa itu Viper & Setup](#viper--pengantar).

## Membaca file config

**Kegunaan:** memuat `config.yaml` saat aplikasi mulai, mencari config di beberapa folder (laptop vs server), dan menimpa sebagian nilai dengan file lokal.

**Input:** `yamlText` = isi config dalam bentuk teks.

<div class="versions">

#### Path langsung ★

`SetConfigFile` menunjuk satu file, lalu `ReadInConfig` benar-benar membaca isinya ke `v`.

- Format ditebak dari ekstensi: `.yaml`, `.yml`, `.json`, `.toml`, `.env`.
- Path relatif dihitung dari folder tempat program dijalankan (working directory), bukan dari folder file `.go`.
- Kalau file tidak ada, error-nya adalah error file system biasa. Cek dengan `errors.Is(err, fs.ErrNotExist)`.

**Pakai kalau:** lokasi file sudah pasti, misalnya dari flag `--config`.

**Hati-hati:** `go test` berjalan dari folder package, jadi `config.yaml` di root project tidak ketemu. Kalau `ReadInConfig` lupa dipanggil, semua nilai kosong tanpa error.

```go
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
// file tidak ada:
// open config.yaml: no such file or
// directory
```

#### Cari di beberapa folder

`SetConfigName` memberi nama file **tanpa** ekstensi, lalu `AddConfigPath` menambah folder pencarian.

- Folder dicek sesuai urutan `AddConfigPath`. File pertama yang ketemu yang dipakai.
- Di setiap folder, semua ekstensi yang didukung dicoba. Kalau `config.json` dan `config.yaml` ada bersamaan, yang terbaca `config.json`.
- `$HOME` dan env var lain di path diganti dengan isinya.
- `ConfigFileUsed()` memberi tahu file mana yang akhirnya dipakai.

**Pakai kalau:** file bisa berada di folder project saat development dan di `/etc/...` saat di server.

```go
v.SetConfigName("config")
v.AddConfigPath(".")
v.AddConfigPath("./config")
v.AddConfigPath("$HOME/.toko-api")
err := v.ReadInConfig()
// path absolut file yang ketemu
used := v.ConfigFileUsed()
// tidak ketemu: Config File "config" Not
// Found in "[...]"
```

#### File boleh tidak ada

Error "file tidak ditemukan" diabaikan, tapi error lain (misalnya YAML rusak) tetap dihentikan.

- Mode pencarian (`SetConfigName`) memberi error bertipe `viper.ConfigFileNotFoundError`. Tangkap dengan `errors.As`.
- Mode path langsung (`SetConfigFile`) **tidak** pernah memberi tipe itu. Pakai `errors.Is(err, fs.ErrNotExist)`.

**Pakai kalau:** di Docker atau Kubernetes semua nilai datang dari env var, jadi file config memang opsional.

```go
v.SetConfigName("config")
v.AddConfigPath(".")
err := v.ReadInConfig()
var notFound viper.ConfigFileNotFoundError
if errors.As(err, &notFound) {
	// lanjut dengan default dan env var
	err = nil
}
```

#### Ekstensi tidak dikenal

`SetConfigType` memaksa format file, karena Viper tidak bisa menebaknya dari nama file.

**Pakai kalau:** file tidak punya ekstensi, atau ekstensinya tidak dikenal (misalnya `.conf`).

**Hati-hati:** untuk file `.yaml`/`.json` biasa, `SetConfigType` tidak perlu.

```go
v.SetConfigFile("app.conf")
v.SetConfigType("yaml")
err := v.ReadInConfig()
// tanpa SetConfigType: Unsupported Config
// Type "conf"
```

#### Dari teks atau embed

`ReadConfig` membaca config dari `io.Reader`, bukan dari file di disk. Karena tidak ada nama file, `SetConfigType` **wajib**.

- Untuk file yang ikut dimasukkan ke program saat build: `//go:embed config.default.yaml` lalu `v.ReadConfig(bytes.NewReader(data))`.

**Pakai kalau:** test, config default yang di-embed, atau config dari sumber lain (misalnya hasil download).

```go
v.SetConfigType("yaml")
err := v.ReadConfig(
	strings.NewReader(yamlText),
)
// tanpa SetConfigType:
// cannot decode configuration: unable to
// determine config type
```

#### Gabung file kedua ★

File dasar dibaca dengan `ReadInConfig`, lalu file kedua digabung dengan `MergeInConfig`.

- Key yang ada di file kedua menimpa nilai lama. Key yang tidak disebut tetap dari file dasar, termasuk key di dalam blok bertingkat.
- Kalau file kedua tidak ada, error-nya `fs.ErrNotExist`, jadi mudah dibuat opsional.

**Pakai kalau:** `config.yaml` di-commit ke git, dan `config.local.yaml` (tidak di-commit) hanya berisi nilai khusus laptop.

**Hati-hati:** memanggil `ReadInConfig` dua kali **mengganti** seluruh isi. Key yang tidak ada di file kedua hilang.

```go
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
v.SetConfigFile("config.local.yaml")
err = v.MergeInConfig()
// local hanya punya database.host:
// database.host dari local, database.port
// tetap dari config.yaml
```

#### Gabung dari teks

`MergeConfig` sama seperti `MergeInConfig`, tapi sumbernya `io.Reader`. Formatnya harus disebut dengan `SetConfigType`.

**Pakai kalau:** potongan config datang sebagai teks, misalnya dari secret yang di-mount atau dari test.

```go
v.SetConfigType("yaml")
err := v.MergeConfig(
	strings.NewReader(
		"server:\n  port: 9090\n",
	),
)
```

#### Gabung dari map

`MergeConfigMap` menggabungkan nilai dari `map[string]any`. Tidak perlu format file sama sekali.

**Pakai kalau:** nilai dihitung program, atau diambil dari sumber lain yang sudah berbentuk map.

```go
err := v.MergeConfigMap(map[string]any{
	"database": map[string]any{
		"host": "localhost",
	},
})
```

</div>

**Rekomendasi:** path langsung untuk kebanyakan aplikasi, ditambah `MergeInConfig` untuk file lokal. Pakai pencarian folder kalau lokasi file berbeda di setiap environment. Detail di [Membaca File Config](#viper--membaca-file).

## Mengambil nilai

**Kegunaan:** membaca satu nilai config di kode, misalnya port server, DSN database, atau daftar origin CORS.

<div class="versions">

#### Getter per tipe ★

Pilih method sesuai tipe yang dibutuhkan: `GetString`, `GetInt`, `GetBool`, `GetFloat64`, dan seterusnya. Viper mengubah tipenya otomatis.

- Teks `"3000"` dibaca `GetInt` menjadi `3000`. Ini penting karena env var selalu berupa teks.
- Key tidak peduli huruf besar-kecil: `GetInt("SERVER.PORT")` sama dengan `GetInt("server.port")`.

**Pakai kalau:** mengambil satu nilai dengan tipe yang jelas.

**Hati-hati:** key yang tidak ada (atau salah ketik) mengembalikan nilai nol tanpa error. Nilai yang tidak bisa dikonversi juga diam-diam menjadi nol: `"tiga ribu"` → `0`.

```go
// 0.0.0.0
host := v.GetString("server.host")
port := v.GetInt("server.port")    // 3000
debug := v.GetBool("app.debug")    // false
// "" tanpa error
typo := v.GetString("databse.dsn")
```

#### Durasi dan ukuran

`GetDuration` mengubah teks seperti `"15s"` atau `"1h30m"` menjadi `time.Duration`. `GetSizeInBytes` mengubah `"10mb"` menjadi jumlah byte.

**Pakai kalau:** timeout, interval, TTL cache, batas ukuran upload.

**Hati-hati:** angka tanpa satuan dibaca sebagai nanodetik. `"15"` menjadi `15ns`, bukan 15 detik. Selalu tulis satuannya.

```go
// 15s
timeout := v.GetDuration(
	"server.read_timeout",
)
// 1h0m0s
life := v.GetDuration(
	"database.conn_max_lifetime",
)
// "10mb" → 10485760
maxBody := v.GetSizeInBytes(
	"server.max_body",
)
```

#### Daftar (slice)

`GetStringSlice` membaca list YAML menjadi `[]string`.

- Kalau nilainya teks biasa, teks itu dipecah berdasarkan **spasi**: `"a b c"` → `[a b c]`.
- Teks berisi koma **tidak** dipecah: `"a,b"` → satu item `["a,b"]`.

**Pakai kalau:** daftar origin CORS, daftar host, daftar fitur.

**Hati-hati:** daftar dari env var biasanya ditulis dengan koma. `GetStringSlice` tidak memecahnya, sedangkan `Unmarshal` ke `[]string` memecah berdasarkan koma.

```go
origins := v.GetStringSlice(
	"server.allowed_origins",
)
// [https://a.com https://b.com]
// env "https://x.com,https://y.com"
//   → satu item
```

#### Get: tipe bebas

`Get` mengembalikan `any`. Kamu sendiri yang mengubah tipenya dengan type assertion.

- Dari YAML: angka menjadi `int`, list menjadi `[]interface{}`, blok menjadi `map[string]interface{}`, `"15s"` tetap `string`.

**Pakai kalau:** tipenya memang tidak pasti, misalnya untuk debugging atau meneruskan nilai apa adanya.

**Hati-hati:** nilai dari env var selalu `string`. `v.Get("server.port").(int)` gagal kalau port datang dari `TOKO_SERVER_PORT`. Pakai `GetInt`.

```go
val := v.Get("server.port")
// 3000 true (dari YAML)
port, ok := val.(int)
// dari env var: val bertipe string, ok =
// false
```

#### Satu blok dengan Sub ★

`Sub` memotong satu blok config menjadi wadah Viper baru yang hanya berisi bagian itu.

- `db.GetString("dsn")` sama dengan `v.GetString("database.dsn")`.
- Di Viper v1.21, wadah hasil `Sub` ikut membawa pengaturan env dari induknya. Jadi `TOKO_DATABASE_DSN` tetap terbaca lewat `db.GetString("dsn")`.
- Kalau blok tidak ada, hasilnya `nil`.

**Pakai kalau:** fungsi yang sama dipakai untuk beberapa blok serupa, misalnya `database.primary` dan `database.replica`.

**Hati-hati:** cek `nil` dulu. Memanggil method di wadah `nil` membuat program panic.

```go
// nil kalau blok tidak ada
db := v.Sub("database")
dsn := db.GetString("dsn")
conns := db.GetInt("max_open_conns") // 20
```

#### Cek ada atau tidak

`IsSet` bernilai `true` kalau key punya nilai dari sumber **mana pun**: file, env var, flag, `Set`, atau default. `InConfig` hanya `true` kalau key tertulis di file config.

**Pakai kalau:** key wajib yang tidak punya default, misalnya DSN database.

**Hati-hati:** key yang punya `SetDefault` **selalu** `IsSet`, walaupun tidak ada di file maupun env var. Untuk config wajib, validasi struct setelah `Unmarshal` lebih bisa diandalkan.

```go
ok := v.IsSet("database.dsn")      // true
inFile := v.InConfig("server.port") // true
v.SetDefault("log.level", "info")
// true, dari default
ok = v.IsSet("log.level")
```

#### Lihat semua isi

`AllKeys` mengembalikan daftar semua key, `AllSettings` mengembalikan semua nilai dalam map bertingkat, dan `Debug` mencetak setiap lapisan (override, flag, env, file, default).

**Pakai kalau:** debugging, misalnya mengecek apakah nilai dari file benar-benar terbaca.

**Hati-hati:** password dan secret ikut tercetak, jadi jangan ditulis ke log production. Key yang hanya ada di env var (tanpa file, default, atau `BindEnv`) **tidak** muncul di `AllKeys`.

```go
// [app.name server.port ...]
keys := v.AllKeys()
// map bertingkat, gabungan semua sumber
all := v.AllSettings()
// cetak semua lapisan ke stdout
v.Debug()
```

</div>

**Rekomendasi:** getter per tipe untuk nilai satuan, `Sub` untuk blok. Di aplikasi yang lebih besar, `Unmarshal` ke struct lebih aman daripada `Get` di banyak tempat. Detail di [Mengambil Nilai](#viper--mengambil-nilai).

## Default dan override

**Kegunaan:** nilai cadangan supaya aplikasi tetap jalan tanpa file config, dan memaksa nilai tertentu di test.

<div class="versions">

#### Default per key ★

`SetDefault` memberi nilai cadangan. Nilai ini hanya dipakai kalau tidak ada sumber lain yang mengisi key itu.

- Default juga membuat Viper "kenal" key itu, sehingga env var untuk key tersebut ikut terbaca saat `Unmarshal`.
- Daftar `SetDefault` sekaligus menjadi dokumentasi key apa saja yang dikenal aplikasi.

**Pakai kalau:** hampir semua key yang punya nilai aman, misalnya port 8080 atau timeout 15 detik.

```go
v.SetDefault("server.port", 8080)
v.SetDefault("server.read_timeout", "15s")
v.SetDefault("database.max_open_conns", 10)
```

#### Default satu blok

`SetDefault` dengan map mengisi beberapa key di dalam satu blok sekaligus. Hasilnya sama dengan memanggil `SetDefault` untuk setiap key.

**Pakai kalau:** satu blok punya banyak nilai default, misalnya pengaturan log.

```go
v.SetDefault("log", map[string]any{
	"level":  "info",
	"format": "json",
})
// AllKeys: [log.level log.format]
```

#### Set: paksa nilai

`Set` menimpa nilai dari **semua** sumber lain: flag, env var, file, dan default. Nilainya juga tetap bertahan walaupun `ReadInConfig` dipanggil sesudahnya.

**Pakai kalau:** test, atau nilai yang dihitung oleh program sendiri.

**Hati-hati:** setelah di-`Set`, env var dan flag tidak bisa menimpanya lagi. Jangan `Set` nilai yang seharusnya bisa diatur dari luar, misalnya port.

```go
v.Set("app.debug", true)
// true, apa pun isi file atau env var
debug := v.GetBool("app.debug")
```

</div>

**Rekomendasi:** `SetDefault` untuk setiap key yang dikenal aplikasi, `Set` hanya untuk test. Urutan prioritas (sudah dicek): `Set` > flag yang diketik user > env var > file > `SetDefault` > nilai default flag. Detail di [Default, Set & Urutan Prioritas](#viper--default-precedence).

## Environment variable

**Kegunaan:** mengisi config dan secret lewat env var di Docker, Kubernetes, dan CI, tanpa mengubah file.

<div class="versions">

#### AutomaticEnv untuk semua key ★

Setiap kali `Get` dipanggil, Viper ikut mencari env var yang namanya cocok dengan key.

- `SetEnvPrefix("TOKO")`: semua env var diawali `TOKO_`. Huruf kecil (`"toko"`) otomatis dibuat besar.
- `SetEnvKeyReplacer(...)`: titik diganti garis bawah, jadi `database.host` dicari sebagai `TOKO_DATABASE_HOST`.
- Env var dibaca ulang di setiap `Get`, jadi perubahan saat program berjalan langsung terlihat.

**Pakai kalau:** hampir semua aplikasi yang jalan di server atau container.

**Hati-hati:** tanpa replacer, Viper mencari `TOKO_DATABASE.HOST` (dengan titik), yang hampir tidak mungkin dipakai di shell. `Unmarshal` hanya membaca env var untuk key yang sudah dikenal (lihat bagian Unmarshal).

```go
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
// dari TOKO_DATABASE_HOST
host := v.GetString("database.host")
```

#### BindEnv dengan nama otomatis

`BindEnv` dengan satu argumen menghubungkan satu key ke env var yang namanya dibentuk dari prefix dan replacer.

- Key itu masuk ke `AllKeys`, jadi ikut terbaca saat `Unmarshal`.

**Pakai kalau:** hanya beberapa key yang boleh diisi dari env var, atau untuk membuat `Unmarshal` membaca env var key tertentu.

```go
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
err := v.BindEnv("server.port")
// dari TOKO_SERVER_PORT
port := v.GetInt("server.port")
```

#### BindEnv dengan nama sendiri ★

Argumen kedua adalah nama env var yang dibaca persis. Prefix **tidak** ditambahkan.

**Pakai kalau:** env var standar dari platform, misalnya `PORT` dari Cloud Run atau Heroku, atau `DATABASE_URL` dari layanan database.

**Hati-hati:** `TOKO_DB_PASSWORD` tidak dibaca di contoh ini, hanya `DB_PASSWORD`.

```go
err := v.BindEnv(
	"database.password",
	"DB_PASSWORD",
)
// dari DB_PASSWORD
pass := v.GetString("database.password")
```

#### BindEnv dengan beberapa nama

Kalau diberi beberapa nama, Viper memakai env var **pertama** dalam daftar yang ada isinya.

**Pakai kalau:** satu nilai bisa datang dengan nama berbeda di environment berbeda, misalnya `REDIS_URL` dan `REDIS_URI`.

```go
err := v.BindEnv(
	"redis.url",
	"REDIS_URL",
	"REDIS_URI",
)
url := v.GetString("redis.url")
// REDIS_URL ada
//   → dipakai; kalau tidak ada → REDIS_URI
```

#### Env var kosong

Secara default, env var yang ada tapi isinya kosong (`TOKO_LOG_LEVEL=`) dianggap tidak ada, jadi nilai dari file atau default tetap dipakai. `AllowEmptyEnv(true)` membuat string kosong dipakai sebagai nilai.

**Pakai kalau:** string kosong memang nilai yang sah, misalnya password database lokal yang kosong.

```go
v.SetDefault("log.level", "info")
// TOKO_LOG_LEVEL= (kosong)
level := v.GetString("log.level") // "info"
v.AllowEmptyEnv(true)
level = v.GetString("log.level")  // ""
```

</div>

**Rekomendasi:** `AutomaticEnv` dengan prefix dan replacer, ditambah `BindEnv` dengan nama sendiri untuk env var standar platform. Detail di [Environment Variable](#viper--env).

## Unmarshal ke struct

**Kegunaan:** memasukkan semua config ke struct sekali saat program mulai, supaya salah ketik nama ketahuan saat compile dan tipe dicek sejak awal.

**Hasil:** `var cfg Config`.

<div class="versions">

#### Unmarshal semua ★

`Unmarshal` menyalin semua nilai dari `v` (default, file, env var, flag, `Set`) ke struct.

- Tag yang dibaca adalah `mapstructure:"..."`, bukan `yaml` atau `json`.
- Tipe diubah otomatis: `"15s"` → `time.Duration`, `"20"` → `int`.
- Nilai yang tidak bisa dikonversi menghasilkan **error**, bukan nol diam-diam seperti `GetInt`.

**Pakai kalau:** cara utama membaca config di aplikasi. Kirim struct-nya ke bagian lain, bukan `*viper.Viper`.

**Hati-hati:** `Unmarshal` tidak membaca file. Kalau `ReadInConfig` lupa dipanggil, struct kosong tanpa error. Field dengan garis bawah (`max_open_conns`) wajib diberi tag, karena tidak cocok otomatis dengan `MaxOpenConns`.

```go
err := v.Unmarshal(&cfg)
// cfg.Server.Port = 3000,
// cfg.Server.ReadTimeout = 15s
// port: "abc" → error:
// 'server.port' cannot parse value as 'int'
```

#### Supaya env var ikut masuk ★

`Unmarshal` hanya mengisi key yang ada di `AllKeys()`. Key yang **hanya** ada di env var tidak termasuk, jadi field-nya kosong walaupun `GetString` bisa membacanya.

- Solusi paling umum: `SetDefault` dengan nilai kosong untuk key itu.
- Alternatif: `BindEnv` key itu, atau `viper.NewWithOptions(viper.ExperimentalBindStruct())`.

**Pakai kalau:** secret seperti password atau DSN yang sengaja tidak ditulis di file.

```go
// TOKO_DATABASE_DSN diisi, file tidak punya
// database.dsn
v.SetDefault("database.dsn", "")
err := v.Unmarshal(&cfg)
// tanpa SetDefault: GetString berisi,
// cfg.Database.DSN = ""
```

#### Hanya satu blok

`UnmarshalKey` mengisi struct dari satu blok saja, misalnya `database`.

**Pakai kalau:** satu package hanya butuh bagiannya sendiri dan tidak mau tahu struct `Config` utuh.

**Hati-hati:** `UnmarshalKey` mengambil blok lewat `Get("database")`, dan env var untuk key di dalamnya **tidak** ikut. Hasil tes: `TOKO_DATABASE_DSN` dipakai oleh `Unmarshal`, tapi diabaikan oleh `UnmarshalKey`.

```go
var db DatabaseConfig
err := v.UnmarshalKey("database", &db)
// db.MaxOpenConns = 20, nilai dari env var
// tidak ikut
```

#### Tolak key tidak dikenal

`UnmarshalExact` sama seperti `Unmarshal`, tapi error kalau di config ada key yang tidak punya field di struct.

**Pakai kalau:** ingin menangkap salah ketik di file config, misalnya `databse:` alih-alih `database:`.

**Hati-hati:** tidak cocok kalau satu file config dipakai beberapa service dengan struct berbeda. Service A akan error karena key milik service B.

```go
err := v.UnmarshalExact(&cfg)
// file punya "databse.dsn":
// '' has invalid keys: databse
```

#### Pakai tag yaml

Opsi decoder `TagName = "yaml"` membuat `Unmarshal` membaca tag `yaml:"..."`, bukan `mapstructure:"..."`.

**Pakai kalau:** struct config sudah punya tag `yaml` dan kamu tidak mau menulis tag dua kali.

**Hati-hati:** tanpa opsi ini, tag `yaml` diabaikan. Field seperti `Name` tetap terisi hanya karena namanya kebetulan sama, tapi `MaxOpenConns` dengan tag `yaml:"max_open_conns"` tetap `0`.

```go
err := v.Unmarshal(&cfg, func(
	dc *mapstructure.DecoderConfig,
) {
	dc.TagName = "yaml"
})
// import
// "github.com/go-viper/mapstructure/v2"
```

#### Decode hook tambahan

Decode hook adalah fungsi yang mengubah satu tipe ke tipe lain saat unmarshal, misalnya teks menjadi `time.Time`.

- `ComposeDecodeHookFunc` menggabungkan beberapa hook.
- `viper.DecodeHook(hook)` memasangnya untuk satu panggilan `Unmarshal`.

**Pakai kalau:** field bertipe yang tidak didukung bawaan, misalnya `time.Time` atau `net.IP`.

**Hati-hati:** hook sendiri **mengganti** hook bawaan. Tulis ulang hook duration dan slice, atau `"15s"` gagal dengan error `cannot parse value as 'time.Duration'`.

```go
hook := mapstructure.ComposeDecodeHookFunc(
	mapstructure.StringToTimeDurationHookFunc(),
	mapstructure.StringToSliceHookFunc(","),
	mapstructure.StringToTimeHookFunc(
		time.RFC3339,
	),
)
err := v.Unmarshal(
	&cfg,
	viper.DecodeHook(hook),
)
```

</div>

**Rekomendasi:** `Unmarshal` ke satu struct `Config`, dengan `SetDefault` untuk setiap key (termasuk secret dengan default kosong), lalu validasi struct-nya. Detail di [Unmarshal ke Struct](#viper--unmarshal).

## Flag command line

**Kegunaan:** mengubah config sekali jalan dari command line, misalnya `./app --port 9000`, tanpa mengedit file.

<div class="versions">

#### Satu flag ke satu key ★

Flag didaftarkan dengan `pflag`, dibaca dengan `pflag.Parse()`, lalu dihubungkan ke key Viper dengan `BindPFlag`.

- `pflag.Lookup("port")` mencari flag berdasarkan namanya.
- Key boleh bertingkat (`server.port`), tidak harus sama dengan nama flag.

**Pakai kalau:** CLI atau aplikasi yang perlu beberapa flag untuk menimpa config.

**Hati-hati:** flag hanya menang kalau user benar-benar mengetiknya. Kalau tidak, nilai default flag ada di urutan **paling bawah**, bahkan di bawah `SetDefault`. Kalau nama di `Lookup` salah ketik, `BindPFlag` mengembalikan error `flag for "server.port" is nil`.

```go
pflag.Int("port", 8080, "port HTTP")
pflag.Parse()
err := v.BindPFlag(
	"server.port",
	pflag.Lookup("port"),
)
// ./app --port 9000
//   → v.GetInt("server.port") = 9000
```

#### Semua flag sekaligus

`BindPFlags` menghubungkan semua flag di satu FlagSet. Nama key sama persis dengan nama flag.

**Pakai kalau:** nama flag memang sama dengan nama key yang datar, misalnya `port` dan `log-level`.

**Hati-hati:** key-nya menjadi `port`, bukan `server.port`. Untuk key bertingkat, pakai `BindPFlag` satu per satu.

```go
err := v.BindPFlags(pflag.CommandLine)
port := v.GetInt("port")            // 9000
level := v.GetString("log-level")   // debug
nested := v.GetInt("server.port")   // 0
```

#### Bersama Cobra

Flag di command Cobra adalah flag `pflag` juga, karena `cmd.Flags()` mengembalikan `*pflag.FlagSet`. Jadi cara bind-nya sama dengan versi pertama.

- Biasanya flag `--config` dibaca di `cobra.OnInitialize`, yang berjalan setelah flag di-parse dan sebelum command dijalankan.

**Pakai kalau:** aplikasi CLI dengan sub-command, seperti `toko serve` dan `toko migrate`.

```go
cmd.Flags().IntP(
	"port",
	"p",
	8080,
	"port HTTP",
)
err := v.BindPFlag(
	"server.port",
	cmd.Flags().Lookup("port"),
)
```

#### Flag bawaan Go

Flag yang didaftarkan dengan package `flag` bawaan Go (misalnya oleh library lain) digabung dulu ke `pflag`, baru di-bind.

**Pakai kalau:** ada library yang mendaftarkan flag lewat package `flag`, dan nilainya ingin dibaca lewat Viper.

```go
pflag.CommandLine.AddGoFlagSet(
	flag.CommandLine,
)
pflag.Parse()
err := v.BindPFlags(pflag.CommandLine)
```

</div>

**Rekomendasi:** `BindPFlag` satu per satu ke key bertingkat, dan selalu cek error-nya. Detail di [Flag, Menulis & Memantau Config](#viper--flag-watch).

## Menulis config ke file

**Kegunaan:** command `init` yang membuat file config awal, menyimpan preferensi user di aplikasi CLI, atau mengubah format config (YAML ke JSON).

<div class="versions">

#### Timpa file yang dipakai

`WriteConfig` menulis isi `v` ke file yang sedang dipakai (dari `SetConfigFile` atau hasil pencarian), dan menimpanya.

- Yang ditulis adalah **gabungan semua sumber**: default, env var yang di-bind, flag, dan `Set`. Bukan isi file asli.

**Pakai kalau:** menyimpan perubahan preferensi user ke file yang sama.

**Hati-hati:** secret dari env var ikut tertulis ke file, dan komentar di file asli hilang. Kalau belum ada file config sama sekali, hasilnya error `Config File "config" Not Found in "[]"`.

```go
v.Set("app.theme", "dark")
err := v.WriteConfig()
// file berisi app.theme, default, dan nilai
// env var yang di-bind
```

#### Tulis hanya kalau belum ada ★

`SafeWriteConfig` membuat file config baru, tapi **tidak pernah** menimpa file yang sudah ada.

- Butuh `SetConfigName`, `AddConfigPath`, dan `SetConfigType`. File dibuat di folder pertama.
- Kalau file sudah ada, error-nya bertipe `viper.ConfigFileAlreadyExistsError`.

**Pakai kalau:** command `init` yang membuat config awal dari default.

**Hati-hati:** dengan `SetConfigFile` saja, `SafeWriteConfig` gagal dengan error `missing configuration for 'configPath'`. Untuk path lengkap, pakai `SafeWriteConfigAs(path)`.

```go
v.SetConfigName("config")
v.SetConfigType("yaml")
v.AddConfigPath(".")
err := v.SafeWriteConfig()
// sudah ada: Config File
// "/path/absolut/config.yaml" Already
// Exists
```

#### Tulis ke path lain

`WriteConfigAs` menulis ke path pilihan dan menimpa kalau sudah ada. Format mengikuti ekstensi tujuan. `SafeWriteConfigAs` versi yang tidak menimpa.

**Pakai kalau:** membuat backup, atau mengubah format: baca `config.yaml`, tulis `config.json`.

```go
// YAML → JSON
err := v.WriteConfigAs("backup.json")
err = v.SafeWriteConfigAs("backup.json")
// sudah ada: Config File "backup.json"
// Already Exists
```

#### Tulis ke io.Writer

`WriteConfigTo` menulis isi config ke `io.Writer`, misalnya layar atau buffer, tanpa menyentuh disk.

**Pakai kalau:** command `config show` di CLI, atau mengecek hasil gabungan config saat debugging.

**Hati-hati:** formatnya diambil dari file config yang dipakai. Tanpa file dan tanpa `SetConfigType`, hasilnya error `Unsupported Config Type ""`.

```go
v.SetConfigType("yaml")
err := v.WriteConfigTo(os.Stdout)
```

</div>

**Rekomendasi:** `SafeWriteConfig` untuk membuat config awal. Untuk server, config biasanya hanya dibaca. Detail di [Flag, Menulis & Memantau Config](#viper--flag-watch).

## Memantau perubahan file

**Kegunaan:** mengganti level log, feature flag, atau batas rate limit tanpa restart aplikasi.

<div class="versions">

#### WatchConfig dasar

`OnConfigChange` mendaftarkan fungsi yang dipanggil setiap kali file berubah. `WatchConfig` mulai memantau file. Viper membaca ulang file, lalu memanggil fungsi itu.

- Hanya file config yang dipantau. Perubahan env var tidak terdeteksi.
- Panggil `WatchConfig` setelah file config diketahui (`SetConfigFile` atau `ReadInConfig`).

**Pakai kalau:** aplikasi kecil, atau hanya untuk mencatat bahwa config berubah.

**Hati-hati:** pembacaan ulang terjadi di goroutine lain. Memanggil `v.GetString` dari handler bersamaan dengan itu adalah data race. Satu kali simpan di editor juga bisa memanggil fungsinya lebih dari sekali.

```go
v.OnConfigChange(func(e fsnotify.Event) {
	log.Println("config berubah:", e.Name)
})
v.WatchConfig()
```

#### Reload aman ★

Handler tidak membaca Viper. Handler membaca struct `Config` dari `atomic.Pointer`. Setiap kali file berubah, struct baru dibuat lalu ditukar dalam satu langkah.

- Kalau `Unmarshal` (atau validasi) gagal, struct lama tetap dipakai. Config yang rusak tidak pernah aktif.

**Pakai kalau:** server yang mengganti config tanpa restart.

**Hati-hati:** tidak semua config bisa diganti saat berjalan. Port server dan DSN database tetap butuh restart.

```go
var current atomic.Pointer[Config]
v.OnConfigChange(func(e fsnotify.Event) {
	var next Config
	if err := v.Unmarshal(
		&next,
	); err == nil {
		current.Store(&next)
	}
})
v.WatchConfig()
cfg := current.Load() // di handler
```

</div>

**Rekomendasi:** pola reload aman dengan `atomic.Pointer` untuk server. Detail di [Flag, Menulis & Memantau Config](#viper--flag-watch).

## File .env

**Kegunaan:** menyimpan env var di laptop supaya tidak perlu mengetiknya setiap kali menjalankan program.

<div class="versions">

#### Dibaca sebagai file config

`.env` dibaca seperti file config biasa. Key-nya menjadi huruf kecil dan datar (`database_host`).

- Isinya **tidak** menjadi env var sungguhan. `os.Getenv("DATABASE_HOST")` tetap kosong.

**Pakai kalau:** seluruh config memang ditulis datar, tanpa blok bertingkat.

**Hati-hati:** `database_host` tidak sama dengan `database.host`. Kode yang membaca `v.GetString("database.host")` mendapat `""`.

```go
v.SetConfigFile(".env")
err := v.ReadInConfig()
// db.local
host := v.GetString("database_host")
empty := v.GetString("database.host") // ""
```

#### Dimuat jadi env var ★

`godotenv.Load()` memasukkan isi `.env` sebagai env var sungguhan, lalu Viper membacanya lewat `AutomaticEnv`.

- `.env` di laptop dan env var asli di server dibaca dengan cara yang sama persis.
- `godotenv.Load` tidak menimpa env var yang sudah ada, jadi env var asli tetap menang.

**Pakai kalau:** hampir selalu. Ini cara yang biasanya kamu mau.

**Hati-hati:** di production `.env` biasanya tidak ada, jadi error `open .env: no such file or directory` sengaja diabaikan.

```go
// import "github.com/joho/godotenv"
_ = godotenv.Load()
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
```

</div>

**Rekomendasi:** `godotenv.Load()` + `AutomaticEnv`. Detail di [Environment Variable](#viper--env).

## Testing

**Kegunaan:** menguji fungsi yang membaca config tanpa bergantung pada file di disk atau env var di mesin.

<div class="versions">

#### Config dari teks ★

Setiap test membuat wadah baru dan mengisinya dari teks YAML. Tidak ada file, jadi test tidak bergantung pada working directory.

**Pakai kalau:** menguji fungsi yang menerima `*viper.Viper` atau fungsi load config.

```go
v := viper.New()
v.SetConfigType("yaml")
err := v.ReadConfig(
	strings.NewReader(
		"server:\n  port: 9999\n",
	),
)
port := v.GetInt("server.port") // 9999
```

#### Paksa nilai dengan Set

`Set` mengisi satu key langsung, dan menang dari semua sumber lain.

**Pakai kalau:** test hanya butuh satu atau dua nilai.

```go
v := viper.New()
v.Set("server.port", 9999)
port := v.GetInt("server.port") // 9999
```

#### Env var di test ★

`t.Setenv` mengatur env var hanya selama test itu berjalan. Setelah test selesai, nilainya dikembalikan otomatis.

**Pakai kalau:** menguji bahwa env var benar-benar menimpa nilai dari file.

**Hati-hati:** test yang memakai `t.Setenv` tidak boleh memanggil `t.Parallel()`.

```go
t.Setenv("TOKO_SERVER_PORT", "7777")
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
port := v.GetInt("server.port") // 7777
```

#### Wadah global: Reset

`viper.Reset()` mengosongkan wadah global, termasuk default, `Set`, dan pengaturan env.

**Pakai kalau:** kode lama memakai wadah global dan belum bisa diubah ke `viper.New()`.

**Hati-hati:** tanpa `Reset`, nilai dari test sebelumnya tertinggal dan hasil test bergantung pada urutan jalannya.

```go
viper.Reset()
viper.Set("server.port", 9999)
port := viper.GetInt("server.port") // 9999
```

</div>

**Rekomendasi:** `viper.New()` per test, isi dari teks atau `Set`, dan `t.Setenv` untuk env var. Detail di [Pola Pemakaian, Kesalahan Umum & Ringkasan Method](#viper--pola-checklist).
