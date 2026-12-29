Bab ini berisi **template siap pakai**: satu package `config` yang membaca file **YAML**, **TOML**, **JSON**, dan **`.env`**, lalu menggabungkan semuanya menjadi **satu struct** `Config`.

Kalau kamu cukup memakai satu file YAML dan satu file `.env`, pakai bab Template Simple: YAML + .env yang lebih pendek.

Semua kode di bab ini sudah dijalankan dengan Viper v1.21 dan godotenv v1.5.1. Output yang ditampilkan adalah hasil asli.

## Gambaran besarnya

Setiap sumber mengisi bagian yang berbeda:

| Sumber | Isi | Di-commit ke git? |
| --- | --- | --- |
| `configs/app.yaml` | `app`, `server` | ya |
| `configs/database.toml` | `database` (tanpa password) | ya |
| `configs/redis.json` | `redis` | ya |
| `.env` | secret: password database, JWT secret | **tidak** |
| env var asli (server/Docker) | boleh menimpa key apa saja | tidak ada file |

Semua sumber itu dibaca, lalu hasilnya disalin ke satu struct:

```text
configs/app.yaml       ─┐
configs/database.toml  ─┼─ MergeInConfig ───────────┐
configs/redis.json     ─┘                           ├─► v ─► Unmarshal ─► cfg
.env ─ godotenv ─► env var ─ AutomaticEnv ──────────┘
```

```anim
{
  "title": "Semua sumber masuk ke satu Viper, lalu ke satu struct",
  "layout": "graph",
  "nodes": [
    {"id": "app", "label": "`configs/app.yaml`"},
    {"id": "dbf", "label": "`configs/database.toml`"},
    {"id": "rd", "label": "`configs/redis.json`"},
    {"id": "envf", "label": "`.env`"},
    {"id": "merge", "label": "`MergeInConfig`"},
    {"id": "ev", "label": "env var"},
    {"id": "v", "label": "`v`"},
    {"id": "um", "label": "`Unmarshal`"},
    {"id": "cfg", "label": "`cfg`", "sub": "`Config`", "kind": "end"}
  ],
  "edges": [
    {"from": "app", "to": "merge"},
    {"from": "dbf", "to": "merge"},
    {"from": "rd", "to": "merge"},
    {"from": "envf", "to": "ev", "label": "`godotenv`"},
    {"from": "merge", "to": "v"},
    {"from": "ev", "to": "v", "label": "`AutomaticEnv`"},
    {"from": "v", "to": "um"},
    {"from": "um", "to": "cfg"}
  ],
  "steps": [
    {"nodes": ["app", "dbf", "rd", "merge"], "edges": ["app>merge", "dbf>merge", "rd>merge"], "text": "Tiga file config dibaca dan digabung dengan `MergeInConfig`: `app` dan `server`, `database` (tanpa password), dan `redis`."},
    {"nodes": ["envf", "ev"], "edges": ["envf>ev"], "token": {"edge": "envf>ev", "label": "secret"}, "text": "`.env` berisi secret dan tidak di-commit; `godotenv` memuatnya menjadi env var sungguhan."},
    {"nodes": ["v"], "edges": ["merge>v"], "token": {"edge": "merge>v", "label": "config"}, "text": "Isi file masuk ke `v`."},
    {"nodes": ["v"], "edges": ["ev>v"], "token": {"edge": "ev>v", "label": "env"}, "text": "`AutomaticEnv`: env var, termasuk env var asli dari server atau Docker, boleh menimpa key apa saja."},
    {"nodes": ["um", "cfg"], "edges": ["v>um", "um>cfg"], "token": {"edge": "um>cfg", "label": "cfg"}, "text": "`Unmarshal` menyalin semua nilai dari `v` ke satu struct `Config`."}
  ]
}
```

**Catatan:** di project sungguhan biasanya cukup satu format, misalnya YAML saja. Template ini berguna kalau file config-mu memang datang dalam format yang berbeda-beda, misalnya file dari tim lain atau dari tool lain. Kalau kamu hanya pakai satu format, cukup hapus file yang tidak dipakai dari daftar `files`.

## Struktur folder

```text
toko-api/
├── configs/
│   ├── app.yaml
│   ├── database.toml
│   └── redis.json
├── config/
│   └── config.go     ← package config: fungsi Load()
├── .env              ← secret lokal, masukkan ke .gitignore
├── go.mod
└── main.go
```

## Setup

```bash
go get github.com/spf13/viper github.com/joho/godotenv
```

- `viper`: membaca dan menggabungkan file config.
- `godotenv`: memuat isi `.env` menjadi environment variable sungguhan. Alasannya dijelaskan di bab Environment Variable, bagian File `.env`.

## Isi file config

`configs/app.yaml`:

```yaml
app:
  name: "toko-api"
  env: "development"
server:
  port: 3000
  read_timeout: "15s"
```

`configs/database.toml`:

```toml
[database]
host = "localhost"
port = 3306
user = "root"
name = "toko"
max_open_conns = 20
```

`configs/redis.json`:

```json
{
  "redis": {
    "addr": "localhost:6379",
    "db": 0,
    "ttl": "10m"
  }
}
```

`.env`:

```bash
TOKO_DATABASE_PASSWORD=rahasia-lokal
TOKO_JWT_SECRET=jwt-rahasia-lokal
```

Perhatikan: password database **tidak** ditulis di `database.toml`. Password hanya ada di `.env` (di laptop) atau di env var asli (di server).

## `config/config.go`

Ini inti template-nya. Salin saja, lalu sesuaikan struct dan daftar file-nya.

```go
package config

import (
	"errors"
	"fmt"
	"io/fs"
	"strings"
	"time"

	"github.com/joho/godotenv"
	"github.com/spf13/viper"
)

type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
	Redis    RedisConfig    `mapstructure:"redis"`
	JWT      JWTConfig      `mapstructure:"jwt"`
}

type AppConfig struct {
	Name string `mapstructure:"name"`
	Env  string `mapstructure:"env"`
}

type ServerConfig struct {
	Port        int           `mapstructure:"port"`
	ReadTimeout time.Duration `mapstructure:"read_timeout"`
}

type DatabaseConfig struct {
	Host         string `mapstructure:"host"`
	Port         int    `mapstructure:"port"`
	User         string `mapstructure:"user"`
	Password     string `mapstructure:"password"`
	Name         string `mapstructure:"name"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

type RedisConfig struct {
	Addr string        `mapstructure:"addr"`
	DB   int           `mapstructure:"db"`
	TTL  time.Duration `mapstructure:"ttl"`
}

type JWTConfig struct {
	Secret string `mapstructure:"secret"`
}

func Load() (*Config, error) {
	// 1. .env → env var sungguhan (env var yang sudah ada tidak ditimpa)
	if err := godotenv.Load(); err != nil && !errors.Is(err, fs.ErrNotExist) {
		return nil, fmt.Errorf("baca .env: %w", err)
	}

	v := viper.New()

	// 2. default + daftarkan key secret supaya ikut terbaca saat Unmarshal
	v.SetDefault("server.port", 8080)
	v.SetDefault("database.password", "")
	v.SetDefault("jwt.secret", "")

	// 3. baca file YAML, TOML, JSON, lalu gabungkan jadi satu
	files := []string{
		"configs/app.yaml",
		"configs/database.toml",
		"configs/redis.json",
	}
	for _, f := range files {
		v.SetConfigFile(f)
		if err := v.MergeInConfig(); err != nil {
			return nil, fmt.Errorf("baca %s: %w", f, err)
		}
	}

	// 4. env var menimpa nilai dari file
	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 5. salin semuanya ke struct
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}

	// 6. cek nilai wajib
	if cfg.Database.Password == "" {
		return nil, errors.New("TOKO_DATABASE_PASSWORD wajib diisi")
	}
	if cfg.JWT.Secret == "" {
		return nil, errors.New("TOKO_JWT_SECRET wajib diisi")
	}

	return &cfg, nil
}
```

## Penjelasan per langkah

```anim
{
  "title": "Urutan langkah di Load()",
  "layout": "flow",
  "dir": "col",
  "frame": {"label": "MergeInConfig untuk setiap file", "from": "app", "to": "rd"},
  "nodes": [
    {"id": "env", "label": "`godotenv.Load()`", "sub": "`.env` → env var"},
    {"id": "def", "label": "`SetDefault`", "sub": "nilai cadangan"},
    {"id": "app", "label": "`app.yaml`"},
    {"id": "db", "label": "`database.toml`"},
    {"id": "rd", "label": "`redis.json`"},
    {"id": "auto", "label": "`AutomaticEnv`", "sub": "env menimpa file"},
    {"id": "um", "label": "`Unmarshal`", "sub": "`Config`"},
    {"id": "chk", "label": "cek nilai wajib"}
  ],
  "edges": [
    {"from": "env", "to": "def"},
    {"from": "def", "to": "app"},
    {"from": "app", "to": "db"},
    {"from": "db", "to": "rd"},
    {"from": "rd", "to": "auto"},
    {"from": "auto", "to": "um"},
    {"from": "um", "to": "chk"}
  ],
  "steps": [
    {"nodes": ["env"], "text": "`godotenv.Load()` membaca `.env` dan menjadikan setiap barisnya env var sungguhan; env var yang sudah ada tidak ditimpa."},
    {"nodes": ["def"], "edges": ["env>def"], "text": "`SetDefault` mengisi nilai cadangan, dan membuat Viper \"kenal\" `database.password` dan `jwt.secret`."},
    {"nodes": ["app"], "edges": ["def>app"], "text": "`SetConfigFile` + `MergeInConfig` membaca `configs/app.yaml` ke `v`."},
    {"nodes": ["db"], "edges": ["app>db"], "text": "`database.toml` digabung dengan isi yang sudah ada; isi file sebelumnya tidak hilang."},
    {"nodes": ["rd"], "edges": ["db>rd"], "text": "`redis.json` digabung terakhir; antar file, file yang dibaca belakangan menang."},
    {"nodes": ["auto"], "edges": ["rd>auto"], "text": "`AutomaticEnv`: env var seperti `TOKO_DATABASE_PASSWORD` menang dari file, walaupun dipanggil setelah file dibaca."},
    {"nodes": ["um"], "edges": ["auto>um"], "token": {"edge": "auto>um", "label": "cfg"}, "text": "`Unmarshal` menyalin semua nilai ke struct `Config`; teks `\"15s\"` otomatis menjadi `time.Duration`."},
    {"nodes": ["chk"], "edges": ["um>chk"], "text": "Kalau secret kosong, `Load` mengembalikan error, jadi aplikasi langsung berhenti saat start dengan pesan yang jelas."}
  ]
}
```

**Langkah 1: `godotenv.Load()`**

- Membaca file `.env`, lalu setiap barisnya dijadikan env var sungguhan. Setelah ini, `TOKO_JWT_SECRET` bisa dibaca seolah-olah diatur dari terminal.
- Kalau env var dengan nama yang sama **sudah ada** (misalnya diatur di server), godotenv **tidak** menimpanya. Jadi env var asli selalu menang dari `.env`.
- Kalau file `.env` tidak ada (biasanya di server production), error-nya diabaikan dengan `errors.Is(err, fs.ErrNotExist)`. Error lain, misalnya isi `.env` rusak, tetap dikembalikan.

**Langkah 2: `SetDefault`**

- `server.port = 8080` adalah nilai cadangan kalau tidak ada sumber lain yang mengisinya.
- `database.password` dan `jwt.secret` diberi default kosong `""`. Ini **bukan** nilai cadangan sungguhan. Tujuannya supaya Viper "kenal" dua key ini. Tanpa ini, env var `TOKO_JWT_SECRET` tidak ikut masuk ke struct saat `Unmarshal`, karena key `jwt.secret` tidak ada di file mana pun. Penjelasan lengkapnya ada di bab Environment Variable, bagian jebakan `AutomaticEnv` + `Unmarshal`.

**Langkah 3: `SetConfigFile` + `MergeInConfig` untuk setiap file**

- `SetConfigFile(f)`: tunjuk file berikutnya. Format ditebak dari ekstensinya (`.yaml`, `.toml`, `.json`), jadi **tidak perlu** `SetConfigType`.
- `MergeInConfig()`: baca file itu, lalu **gabungkan** dengan isi yang sudah ada di `v`. Isi file sebelumnya tidak hilang.
- Jangan pakai `ReadInConfig` di sini. `ReadInConfig` **mengganti** seluruh isi, jadi yang tersisa hanya file terakhir.

**Langkah 4: env var**

- Sama seperti di bab Environment Variable. Key `database.password` dicari sebagai env var `TOKO_DATABASE_PASSWORD`.
- Urutan baris di kode tidak mengubah prioritas. Env var tetap menang dari file, walaupun `AutomaticEnv()` dipanggil setelah file dibaca.

**Langkah 5: `Unmarshal`**

- Menyalin semua nilai dari `v` ke struct `Config`. Teks `"15s"` dan `"10m"` otomatis diubah menjadi `time.Duration`.

**Langkah 6: cek nilai wajib**

- Kalau secret kosong, aplikasi langsung berhenti saat start dengan pesan yang jelas. Lebih baik begitu daripada aplikasi jalan lalu gagal saat login karena JWT secret kosong.
- Kalau field wajibnya banyak, pakai `go-playground/validator` seperti di bab Unmarshal ke Struct.

## `main.go`

```go
package main

import (
	"fmt"

	"toko-api/config"
)

func main() {
	cfg, err := config.Load()
	if err != nil {
		panic(err)
	}

	fmt.Println("app      :", cfg.App.Name, cfg.App.Env)               // dari YAML
	fmt.Println("server   :", cfg.Server.Port, cfg.Server.ReadTimeout) // dari YAML
	fmt.Println("database :", cfg.Database.Host, cfg.Database.Port,
		cfg.Database.User, cfg.Database.Name, cfg.Database.MaxOpenConns) // dari TOML
	fmt.Println("db pass  :", cfg.Database.Password)                       // dari .env
	fmt.Println("redis    :", cfg.Redis.Addr, cfg.Redis.DB, cfg.Redis.TTL) // dari JSON
	fmt.Println("jwt      :", cfg.JWT.Secret)                              // dari .env
}
```

Jalankan dari folder root project (`toko-api/`):

```bash
go run .
```

Output:

```text
app      : toko-api development
server   : 3000 15s
database : localhost 3306 root toko 20
db pass  : rahasia-lokal
redis    : localhost:6379 0 10m0s
jwt      : jwt-rahasia-lokal
```

Isi dari empat sumber yang berbeda sekarang ada di satu struct `cfg`.

## Env var asli menimpa semuanya

Di server, nilai biasanya diatur lewat env var. Coba timpa tiga nilai:

```bash
TOKO_SERVER_PORT=9000 TOKO_DATABASE_PASSWORD=dari-server TOKO_REDIS_TTL=1h go run .
```

Output:

```text
app      : toko-api development
server   : 9000 15s
database : localhost 3306 root toko 20
db pass  : dari-server
redis    : localhost:6379 0 1h0m0s
jwt      : jwt-rahasia-lokal
```

- `server.port` dari YAML (`3000`) ditimpa menjadi `9000`.
- `redis.ttl` dari JSON (`10m`) ditimpa menjadi `1h`.
- `database.password` dari `.env` (`rahasia-lokal`) ditimpa menjadi `dari-server`, karena godotenv tidak menimpa env var yang sudah ada.
- `jwt.secret` tetap dari `.env`, karena tidak diatur di terminal.

## Urutan prioritas

Dari yang paling kuat ke paling lemah:

```text
env var asli  >  .env  >  redis.json  >  database.toml  >  app.yaml  >  SetDefault
```

- **Antar file:** file yang dibaca **belakangan** menang. Urutannya mengikuti isi slice `files`.
- **Pemilihan dilakukan per key.** Contoh tes: kalau `redis.json` juga berisi `"server": { "port": 5000 }`, hasilnya `server : 5000 15s`. Port diambil dari JSON, tapi `read_timeout` tetap dari YAML.
- **`.env` vs env var asli:** env var asli menang, karena godotenv tidak menimpa env var yang sudah ada.

## Hasil tes kasus lain

| Keadaan | Hasil |
| --- | --- |
| semua file ada | jalan normal, output seperti di atas |
| `.env` tidak ada, secret juga tidak diatur | `panic: TOKO_DATABASE_PASSWORD wajib diisi` |
| `.env` tidak ada, secret diatur lewat env var | jalan normal (seperti di server production) |
| `database.toml` rusak | `panic: baca configs/database.toml: While parsing config: toml: incomplete number` |
| `redis.json` hilang | `panic: baca configs/redis.json: open configs/redis.json: no such file or directory` |

Pesan error-nya menyebut nama file, jadi langsung kelihatan file mana yang bermasalah.

## Variasi: file yang boleh tidak ada

Di template di atas, semua file config **wajib** ada. Kalau ada file yang opsional, misalnya `configs/local.yaml` khusus laptop, lewati error "file tidak ditemukan" untuk file itu saja:

```go
v.SetConfigFile("configs/local.yaml")
if err := v.MergeInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
	return nil, fmt.Errorf("baca configs/local.yaml: %w", err)
}
```

## Jebakan

- **Path relatif dihitung dari working directory**, bukan dari lokasi file `.go`. Jalankan `go run .` dari root project. Di `go test`, working directory adalah folder package-nya, jadi `configs/app.yaml` tidak ditemukan. Untuk test, pakai `t.Setenv` dan file di `testdata/`, seperti di bab Pola Pemakaian.
- **Jangan baca `.env` dengan `SetConfigFile(".env")` + `MergeInConfig`.** Key-nya jadi datar (`toko_database_password`), bukan `database.password`, sehingga tidak masuk ke struct. Pakai `godotenv.Load()` seperti di template.
- **Setiap secret yang hanya ada di env var butuh `SetDefault` (atau `BindEnv`).** Kalau kamu menambah secret baru, misalnya `TOKO_SMTP_PASSWORD`, tambahkan juga `v.SetDefault("smtp.password", "")`.
- **Jangan commit `.env`.** Masukkan ke `.gitignore`, lalu commit `.env.example` yang berisi nama variabelnya saja, tanpa nilai asli.
- **Jangan cetak struct `cfg` utuh ke log.** Password dan JWT secret ikut tercetak. Output `main.go` di atas hanya untuk contoh.
