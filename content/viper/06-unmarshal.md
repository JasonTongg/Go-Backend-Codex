Membaca config satu per satu dengan `GetString("…")` punya dua masalah:

- **Rawan salah ketik.** `GetString("databse.host")` tidak error, hanya mengembalikan `""`.
- **Tidak ada pengecekan tipe.** Nilai yang salah diam-diam jadi `0` atau `""`.

Cara yang lebih rapi: **unmarshal**, yaitu memasukkan semua config ke dalam satu struct sekaligus. Ini dilakukan sekali saat program mulai. Setelah itu, seluruh aplikasi cukup memakai struct itu, misalnya `cfg.Server.Port`. Kalau salah ketik nama field, compiler Go langsung protes.

## Struct dengan tag `mapstructure`

Di dalam, Viper memakai library bernama `mapstructure` untuk mengisi struct. Karena itu, tag yang dibaca adalah `mapstructure:"..."`, **bukan** `yaml:"..."` atau `json:"..."`. Ini kesalahan yang sangat umum.

Misalnya file config-nya:

```yaml
app:
  name: "toko-api"
  debug: false
server:
  host: "0.0.0.0"
  port: 3000
  read_timeout: "15s"
  allowed_origins: ["https://a.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

Buat struct yang bentuknya sama. Setiap blok di YAML menjadi satu struct, dan tag `mapstructure` berisi nama key di YAML:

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

Lalu isi struct-nya dengan `Unmarshal`:

```go
var cfg Config
if err := v.Unmarshal(&cfg); err != nil {
	return nil, fmt.Errorf("unmarshal config: %w", err)
}
cfg.Server.Port        // 3000
cfg.Server.ReadTimeout // 15 * time.Second
```

### File config-nya tetap harus dibaca dulu

`Unmarshal` **tidak** membaca file. Tugasnya cuma menyalin nilai yang **sudah ada di dalam `v`** ke struct. Jadi urutannya tetap tiga langkah:

1. `SetConfigFile`: tunjuk file-nya.
2. `ReadInConfig`: baca isi file ke `v`.
3. `Unmarshal`: salin isi `v` ke struct.

Biasanya ketiganya dibungkus dalam satu fungsi `LoadConfig`:

```go
func LoadConfig(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path) // 1. tunjuk file-nya

	if err := v.ReadInConfig(); err != nil { // 2. baca isi file ke v
		return nil, fmt.Errorf("baca config: %w", err)
	}

	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil { // 3. salin isi v ke struct
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	return &cfg, nil
}

// di main
cfg, err := LoadConfig("config.yaml")
if err != nil {
	panic(err)
}
fmt.Println(cfg.App.Name, cfg.Server.Port, cfg.Server.ReadTimeout) // toko-api 3000 15s
```

Hasil tes dengan Viper v1.21:

| Langkah | Hasil |
| --- | --- |
| `SetConfigFile` → `ReadInConfig` → `Unmarshal` | `name="toko-api"`, `port=3000`, `timeout=15s` |
| `SetConfigFile` → `Unmarshal` (lupa `ReadInConfig`) | `name=""`, `port=0`, `timeout=0s`, **tanpa error** |

**Jebakan:** kalau lupa `ReadInConfig`, `Unmarshal` tidak error. Struct-nya hanya berisi nilai kosong. Karena itu, validasi config setelah unmarshal (dibahas di bagian akhir bab ini) sangat membantu.

Hal yang perlu diketahui:

- **Field harus diawali huruf besar** (*exported*). Field huruf kecil tidak bisa diisi.
- **Tanpa tag, nama field dicocokkan tanpa peduli huruf besar-kecil.** Field `Port` cocok dengan key `port`. Tapi field `MaxOpenConns` **tidak** cocok dengan key `max_open_conns`, karena ada garis bawahnya. Jadi key yang memakai garis bawah **selalu** butuh tag.
- **`Unmarshal` mengambil nilai dari semua sumber**: default, file, env var, flag, dan `Set`. Bukan hanya dari file. Urutan prioritasnya sama seperti `Get`.

## Konversi tipe otomatis

Di file config, `read_timeout` ditulis sebagai teks `"15s"`, tapi field-nya bertipe `time.Duration`. Viper mengubahnya otomatis. Secara default Viper memakai mode *weakly typed* (longgar soal tipe) ditambah dua *decode hook* (fungsi pengubah tipe bawaan):

| Dari | Ke | Contoh |
| --- | --- | --- |
| string | `time.Duration` | `"1h30m"` → `90 * time.Minute` |
| string | slice | `"a,b,c"` → `[]string{"a","b","c"}` (dipisah koma) |
| string | angka / bool | `"20"` → `20`, `"true"` → `true` |
| angka | string | `3000` → `"3000"` |

**Bedanya dengan `GetInt`:** kalau nilai tidak bisa dikonversi (misalnya `port: "abc"` ke `int`), `Unmarshal` **mengembalikan error**. `GetInt` hanya diam-diam mengembalikan `0`. Ini salah satu alasan `Unmarshal` lebih aman.

## `UnmarshalKey`: hanya sebagian

Kalau kamu hanya butuh satu blok, misalnya bagian `database` saja:

```go
var db DatabaseConfig
if err := v.UnmarshalKey("database", &db); err != nil {
	return err
}
```

**Jebakan:** `UnmarshalKey` mengambil nilai lewat `v.Get("database")`, yaitu blok utuh dari file dan default. Env var untuk key di dalamnya (misalnya `TOKO_DATABASE_DSN`) **belum tentu** ikut terbaca. Kalau kamu mengandalkan env var, lebih aman `Unmarshal` seluruh config.

## `UnmarshalExact`: tolak key yang tidak dikenal

`Unmarshal` biasa diam saja kalau di file ada key yang tidak punya field di struct. `UnmarshalExact` lebih ketat: key seperti itu dianggap error.

```go
if err := v.UnmarshalExact(&cfg); err != nil {
	// error kalau ada key di config yang tidak punya field di struct,
	// misalnya salah ketik "databse.dsn"
}
```

- **Bagus untuk:** menangkap salah ketik di file config.
- **Kurang cocok kalau:** satu file config dipakai bersama oleh beberapa service, dan tiap service punya struct berbeda. Service A akan error karena key milik service B.

## Struct yang di-embed: `squash` (lanjutan)

Di Go, kamu bisa menaruh satu struct di dalam struct lain tanpa nama field (*embed*). Kalau di file config field-field-nya ada di level yang sama (tidak bertingkat), pakai tag `,squash`. Artinya: "anggap field struct ini seolah-olah langsung milik struct luar".

```go
type HTTPConfig struct {
	Host string `mapstructure:"host"`
	Port int    `mapstructure:"port"`
}

type ServerConfig struct {
	HTTPConfig `mapstructure:",squash"` // field-nya naik ke level server.*
	TLS        bool `mapstructure:"tls"`
}
// cocok dengan:
// server:
//   host: ...
//   port: ...
//   tls: true
```

Tanpa `squash`, Viper akan mencari `server.httpconfig.host`, bukan `server.host`.

## Opsi decoder dan decode hook (lanjutan, boleh dilewati dulu)

`Unmarshal` bisa diberi argumen kedua untuk mengubah cara kerjanya. Argumen ini mengatur `mapstructure.DecoderConfig`.

Import yang benar adalah `github.com/go-viper/mapstructure/v2`. Sejak Viper v1.20, **bukan** lagi `mitchellh/mapstructure`.

```go
import "github.com/go-viper/mapstructure/v2"

// pakai tag yaml, bukan mapstructure
v.Unmarshal(&cfg, func(dc *mapstructure.DecoderConfig) {
	dc.TagName = "yaml"
})

// error kalau ada field struct yang tidak terisi
v.Unmarshal(&cfg, func(dc *mapstructure.DecoderConfig) {
	dc.ErrorUnset = true
})
```

Dua contoh di atas:

- `TagName = "yaml"`: baca tag `yaml:"..."`, bukan `mapstructure:"..."`.
- `ErrorUnset = true`: error kalau ada field struct yang tidak terisi sama sekali.

**Decode hook** adalah fungsi yang mengubah satu tipe ke tipe lain saat unmarshal. Kamu bisa menambah hook baru, misalnya untuk mengubah teks menjadi `time.Time` atau alamat IP (`net.IP`):

```go
hook := mapstructure.ComposeDecodeHookFunc(
	mapstructure.StringToTimeDurationHookFunc(), // tulis ulang hook bawaan,
	mapstructure.StringToSliceHookFunc(","),     // karena opsi ini MENGGANTI hook default
	mapstructure.StringToTimeHookFunc(time.RFC3339),
	mapstructure.StringToIPHookFunc(),
)

v.Unmarshal(&cfg, viper.DecodeHook(hook))

// atau pasang sekali untuk semua Unmarshal di instance ini
v := viper.NewWithOptions(viper.WithDecodeHook(hook))
```

**Jebakan:** memasang hook sendiri **mengganti** hook bawaan, bukan menambah. Karena itu dua hook bawaan (duration dan slice) harus ditulis ulang di daftar, seperti dua baris pertama di contoh. Kalau lupa, `"15s"` tidak bisa lagi diubah ke `time.Duration`.

## Validasi setelah unmarshal

Viper hanya mengisi struct. Viper **tidak** mengecek apakah nilai wajib sudah diisi atau apakah angkanya masuk akal. Lakukan pengecekan itu sendiri setelah unmarshal, manual atau dengan library `go-playground/validator`:

```go
type DatabaseConfig struct {
	DSN          string `mapstructure:"dsn" validate:"required"`
	MaxOpenConns int    `mapstructure:"max_open_conns" validate:"min=1,max=200"`
}

if err := validator.New().Struct(cfg); err != nil {
	return nil, fmt.Errorf("config tidak valid: %w", err)
}
```

Kenapa penting? Lebih baik aplikasi langsung gagal saat startup dengan pesan jelas "dsn wajib diisi", daripada jalan normal lalu gagal di tengah request karena DSN-nya kosong.
