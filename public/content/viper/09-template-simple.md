Ini versi **paling simpel** dari template config: cukup **satu file YAML** dan **satu file `.env`**, tanpa `SetDefault`. Cocok untuk kebanyakan project API.

Kalau config-mu datang dari banyak file dengan format berbeda (YAML, TOML, JSON), lihat bab Template: Gabung YAML, TOML, JSON & .env.

Semua kode di bab ini sudah dijalankan dengan Viper v1.21 dan godotenv v1.5.1. Output yang ditampilkan adalah hasil asli.

## Pembagian tugas

| File | Isi | Di-commit ke git? |
| --- | --- | --- |
| `config.yaml` | semua pengaturan biasa: nama app, port, host database | ya |
| `.env` | hanya secret: password database, JWT secret | **tidak** |

## Struktur folder

```text
toko-api/
├── config/
│   └── config.go   ← fungsi Load()
├── config.yaml
├── .env            ← masukkan ke .gitignore
├── go.mod
└── main.go
```

## Setup

```bash
go get github.com/spf13/viper github.com/joho/godotenv
```

## `config.yaml`

```yaml
app:
  name: "toko-api"
  port: 3000

database:
  host: "localhost"
  port: 3306
  user: "root"
  password: "" # diisi dari .env
  name: "toko"

jwt:
  secret: "" # diisi dari .env
```

**Penting:** `password` dan `secret` tetap ditulis di sini, tapi **nilainya kosong**. Nilai aslinya ada di `.env`. Kenapa harus ditulis? Dijelaskan di bagian "Kenapa key secret tetap ditulis di YAML?" di bawah.

## `.env`

```bash
DATABASE_PASSWORD=rahasia-lokal
JWT_SECRET=jwt-rahasia-lokal
```

Nama env var dibentuk dari key YAML: titik diganti `_`, lalu ditulis huruf besar.

| Key di YAML | Nama env var |
| --- | --- |
| `database.password` | `DATABASE_PASSWORD` |
| `jwt.secret` | `JWT_SECRET` |
| `app.port` | `APP_PORT` |

## `config/config.go`

```go
package config

import (
	"fmt"
	"strings"

	"github.com/joho/godotenv"
	"github.com/spf13/viper"
)

type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Database DatabaseConfig `mapstructure:"database"`
	JWT      JWTConfig      `mapstructure:"jwt"`
}

type AppConfig struct {
	Name string `mapstructure:"name"`
	Port int    `mapstructure:"port"`
}

type DatabaseConfig struct {
	Host     string `mapstructure:"host"`
	Port     int    `mapstructure:"port"`
	User     string `mapstructure:"user"`
	Password string `mapstructure:"password"`
	Name     string `mapstructure:"name"`
}

type JWTConfig struct {
	Secret string `mapstructure:"secret"`
}

func Load() (*Config, error) {
	// 1. isi .env dijadikan env var (kalau file .env tidak ada, dilewati)
	_ = godotenv.Load()

	// 2. baca config.yaml
	v := viper.New()
	v.SetConfigFile("config.yaml")
	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("baca config.yaml: %w", err)
	}

	// 3. env var menimpa nilai dari yaml: database.password → DATABASE_PASSWORD
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 4. salin semuanya ke struct
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	return &cfg, nil
}
```

Empat langkah di `Load()`:

1. **`godotenv.Load()`**: isi `.env` dijadikan env var sungguhan. Kalau file `.env` tidak ada (misalnya di server), langkah ini dilewati. Env var yang sudah ada tidak ditimpa.
2. **`SetConfigFile` + `ReadInConfig`**: baca `config.yaml`. Kalau file tidak ada atau isinya rusak, `Load` mengembalikan error.
3. **`SetEnvKeyReplacer` + `AutomaticEnv`**: setiap key juga dicari di env var. Replacer mengubah `database.password` menjadi `DATABASE_PASSWORD`. Kalau env var-nya ada, nilainya **menimpa** nilai dari YAML.
4. **`Unmarshal`**: salin semua nilai ke struct `Config`. Tag `mapstructure` menunjukkan key mana masuk ke field mana.

```anim
{
  "title": "Empat langkah di Load()",
  "layout": "flow",
  "nodes": [
    {"id": "env", "label": "`godotenv.Load()`", "sub": "`.env` → env var"},
    {"id": "yaml", "label": "`ReadInConfig`", "sub": "`config.yaml`"},
    {"id": "auto", "label": "`AutomaticEnv`", "sub": "env menimpa YAML"},
    {"id": "um", "label": "`Unmarshal`", "sub": "`Config`"}
  ],
  "edges": [
    {"from": "env", "to": "yaml"},
    {"from": "yaml", "to": "auto"},
    {"from": "auto", "to": "um"}
  ],
  "steps": [
    {"nodes": ["env"], "text": "`godotenv.Load()`: isi `.env` dijadikan env var sungguhan; env var yang sudah ada tidak ditimpa."},
    {"nodes": ["env"], "text": "Kalau file `.env` tidak ada (misalnya di server), langkah ini dilewati."},
    {"nodes": ["yaml"], "edges": ["env>yaml"], "text": "`SetConfigFile` + `ReadInConfig` membaca `config.yaml`; kalau file tidak ada atau rusak, `Load` mengembalikan error."},
    {"nodes": ["auto"], "edges": ["yaml>auto"], "text": "`AutomaticEnv`: setiap key juga dicari di env var, misalnya `database.password` menjadi `DATABASE_PASSWORD`."},
    {"nodes": ["auto"], "text": "Kalau env var-nya ada, nilainya menimpa nilai dari YAML."},
    {"nodes": ["um"], "edges": ["auto>um"], "token": {"edge": "auto>um", "label": "cfg"}, "text": "`Unmarshal` menyalin semua nilai ke struct `Config`, mengikuti tag `mapstructure`."}
  ]
}
```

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

	fmt.Println("app      :", cfg.App.Name, cfg.App.Port)
	fmt.Println("database :", cfg.Database.Host, cfg.Database.Port, cfg.Database.User, cfg.Database.Name)
	fmt.Println("db pass  :", cfg.Database.Password)
	fmt.Println("jwt      :", cfg.JWT.Secret)
}
```

Jalankan dari folder root project:

```bash
go run .
```

Output:

```text
app      : toko-api 3000
database : localhost 3306 root toko
db pass  : rahasia-lokal
jwt      : jwt-rahasia-lokal
```

`db pass` dan `jwt` berasal dari `.env`. Sisanya dari `config.yaml`.

## Env var asli menimpa YAML dan `.env`

Di server, nilai biasanya diatur lewat env var:

```bash
APP_PORT=9000 DATABASE_PASSWORD=dari-server go run .
```

Output:

```text
app      : toko-api 9000
database : localhost 3306 root toko
db pass  : dari-server
jwt      : jwt-rahasia-lokal
```

- `app.port` dari YAML (`3000`) ditimpa menjadi `9000`.
- `database.password` dari `.env` ditimpa menjadi `dari-server`, karena godotenv tidak menimpa env var yang sudah ada.

Urutan prioritasnya:

```text
env var asli  >  .env  >  config.yaml
```

## Kenapa key secret tetap ditulis di YAML?

Karena tidak ada `SetDefault`, Viper hanya "kenal" key yang ada di `config.yaml`. Saat `Unmarshal`, env var hanya dibaca untuk key yang dikenal.

Hasil tes kalau baris `password: ""` dan blok `jwt` **dihapus** dari YAML, padahal `.env` tetap berisi:

```text
db pass  :
jwt      :
```

Keduanya kosong, **tanpa error**. Jadi aturannya: **setiap key yang mau diisi dari `.env` harus tetap ditulis di YAML**, walaupun nilainya `""`. Bonusnya, `config.yaml` jadi daftar lengkap semua config yang dipakai aplikasi.

## Hasil tes kasus lain

| Keadaan | Hasil |
| --- | --- |
| semua file ada | jalan normal, output seperti di atas |
| `.env` tidak ada | jalan, tapi `db pass` dan `jwt` kosong |
| key secret tidak ditulis di YAML | jalan, tapi `db pass` dan `jwt` kosong |
| `config.yaml` tidak ada | `panic: baca config.yaml: open config.yaml: no such file or directory` |

## Jebakan

- **Secret kosong tidak dianggap error.** Lihat baris kedua dan ketiga tabel di atas. Kalau ingin aplikasi berhenti saat secret kosong, tambahkan pengecekan setelah `Unmarshal`, misalnya `if cfg.JWT.Secret == "" { return nil, errors.New("JWT_SECRET wajib diisi") }`.
- **Jalankan dari root project.** `config.yaml` dicari dari working directory, bukan dari folder file `.go`.
- **Tag yang dipakai `mapstructure`, bukan `yaml`.** Tag `yaml:"..."` diabaikan Viper.
- **Jangan commit `.env`.** Masukkan ke `.gitignore`, lalu commit `.env.example` berisi nama variabelnya saja.
- **Tanpa prefix, nama env var bisa bentrok** dengan env var sistem. Contohnya, key `user` akan terbaca dari env var `USER` milik sistem operasi. Kalau ada key seperti itu, tambahkan `v.SetEnvPrefix("TOKO")`, lalu tulis env var-nya dengan awalan `TOKO_`, misalnya `TOKO_DATABASE_PASSWORD`.
