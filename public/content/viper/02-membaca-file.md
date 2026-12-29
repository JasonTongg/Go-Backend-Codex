Sebelum bisa mengambil nilai, Viper harus tahu **file config mana** yang dibaca. Ada dua cara:

1. **Sebut path lengkapnya**, misalnya `config.yaml`. Viper langsung membuka file itu.
2. **Sebut nama file dan daftar folder**. Viper mencarinya sendiri satu per satu.

## Cara 1: path lengkap dengan `SetConfigFile`

Pakai cara ini kalau kamu tahu persis di mana file config-nya.

```go
v := viper.New()
v.SetConfigFile("config.yaml")          // atau "./config/app.json", "/etc/myapp/config.toml"

if err := v.ReadInConfig(); err != nil {
	return fmt.Errorf("baca config: %w", err)
}
```

Hal yang perlu diketahui:

- **Format ditebak dari ekstensi.** `.yaml` dibaca sebagai YAML, `.json` sebagai JSON, dan seterusnya. Kalau nama file tidak punya ekstensi yang dikenal, tambahkan `v.SetConfigType("yaml")`.
- **Tidak ada pencarian.** Viper hanya membuka file itu. Kalau file tidak ada, error-nya adalah error file system biasa. Cek dengan `errors.Is(err, fs.ErrNotExist)`.
- **Path relatif dihitung dari working directory.** Working directory adalah folder tempat kamu menjalankan perintah, **bukan** folder tempat file `.go` berada.

### Perlu `SetConfigType` atau tidak?

Biasanya **tidak**. Kalau file-nya bernama `config.yaml`, cukup `SetConfigFile` lalu `ReadInConfig`. `SetConfigType` hanya dibutuhkan kalau Viper tidak bisa menebak format dari nama file.

Hasil tes dengan Viper v1.21:

| File | `SetConfigType`? | Hasil |
| --- | --- | --- |
| `config.yaml`, `config.yml`, `config.json` | tidak | terbaca |
| `.env` | tidak | terbaca |
| `config` (tanpa ekstensi) | tidak | error `Unsupported Config Type ""` |
| `config` (tanpa ekstensi) | `SetConfigType("yaml")` | terbaca |
| `app.conf` (ekstensi tidak dikenal) | tidak | error `Unsupported Config Type "conf"` |
| `app.conf` | `SetConfigType("yaml")` | terbaca |

Contoh pemakaian dari tabel di atas:

```go
// ekstensi dikenal: cukup SetConfigFile, tanpa SetConfigType
v.SetConfigFile("config.yml") // sama untuk "config.json" dan ".env"
err := v.ReadInConfig()       // terbaca

// ekstensi tidak dikenal (.conf): format harus disebut
v.SetConfigFile("app.conf")
v.SetConfigType("yaml")
err = v.ReadInConfig() // terbaca sebagai YAML
```

Jadi `SetConfigType` hanya dipakai di tiga keadaan:

1. File tidak punya ekstensi.
2. Ekstensinya tidak dikenal Viper, misalnya `.conf`.
3. Config dibaca dari teks atau `[]byte`, bukan dari file. Penjelasannya ada di bagian `io.Reader` di bawah.

**Jebakan:** kamu menjalankan `go run .` dari root project, dan `config.yaml` ada di root. Aman. Tapi `go test` menjalankan test dari folder package-nya (misalnya `internal/config/`). Di situ tidak ada `config.yaml`, jadi test gagal karena file tidak ditemukan.

## Cara 2: cari berdasarkan nama dengan `SetConfigName` + `AddConfigPath`

Pakai cara ini kalau file config bisa berada di beberapa tempat. Misalnya: di folder project saat development, tapi di `/etc/toko-api/` saat di server.

```go
v := viper.New()
v.SetConfigName("config")          // nama file TANPA ekstensi
v.SetConfigType("yaml")            // opsional kalau file punya ekstensi
v.AddConfigPath(".")               // dicari berurutan
v.AddConfigPath("./config")
v.AddConfigPath("$HOME/.toko-api") // $HOME dan env var lain di-expand
v.AddConfigPath("/etc/toko-api/")

if err := v.ReadInConfig(); err != nil {
	var notFound viper.ConfigFileNotFoundError
	if errors.As(err, &notFound) {
		// file tidak ditemukan di semua folder: boleh lanjut dengan default dan env var
	} else {
		return fmt.Errorf("config rusak: %w", err) // file ada tapi isinya salah
	}
}

fmt.Println("config dipakai:", v.ConfigFileUsed())
```

Cara Viper mencari:

1. Folder dicek sesuai urutan `AddConfigPath`. Di contoh ini: `.` dulu, lalu `./config`, dan seterusnya.
2. Di setiap folder, Viper mencoba semua ekstensi yang didukung: `config.json`, `config.toml`, `config.yaml`, dan lain-lain.
3. File **pertama** yang ditemukan yang dipakai. Pencarian berhenti.

```anim
{
  "title": "Viper mencari file config di setiap folder, berurutan",
  "layout": "flow",
  "nodes": [
    {"id": "a", "label": "`.`"},
    {"id": "b", "label": "`./config`"},
    {"id": "c", "label": "`$HOME/.toko-api`"},
    {"id": "d", "label": "`/etc/toko-api/`"}
  ],
  "edges": [
    {"from": "a", "to": "b"},
    {"from": "b", "to": "c"},
    {"from": "c", "to": "d"}
  ],
  "steps": [
    {"nodes": ["a"], "text": "Folder dicek sesuai urutan `AddConfigPath`, dimulai dari `.`."},
    {"nodes": ["a"], "text": "Di setiap folder, Viper mencoba semua ekstensi yang didukung: `config.json`, `config.toml`, `config.yaml`, dan lain-lain."},
    {"nodes": ["b"], "edges": ["a>b"], "text": "Kalau belum ketemu, lanjut ke `./config`, dan seterusnya."},
    {"nodes": ["c"], "edges": ["b>c"], "text": "`$HOME` di path otomatis diganti dengan isi env var-nya."},
    {"nodes": ["d"], "edges": ["c>d"], "text": "File pertama yang ditemukan yang dipakai, dan pencarian berhenti."},
    {"nodes": ["a", "b", "c", "d"], "text": "Kalau file tidak ada di folder mana pun, hasilnya `ConfigFileNotFoundError`; aplikasi boleh lanjut dengan default dan env var."}
  ]
}
```

`$HOME` di path otomatis diganti dengan isi env var-nya (misalnya `/home/jason`). Ini berlaku juga untuk env var lain.

Cara membaca error-nya:

- **`ConfigFileNotFoundError`**: file tidak ada di folder mana pun. Ini sering bukan masalah. Aplikasi boleh lanjut memakai nilai default dan env var.
- **Error lain**: file ketemu, tapi isinya salah (misalnya YAML-nya rusak). Ini harus dihentikan.

**Penting:** `ConfigFileNotFoundError` **hanya** muncul di cara 2. Dengan `SetConfigFile` (cara 1), file yang tidak ada menghasilkan error file system biasa.

**Jebakan:** jangan simpan `config.json` dan `config.yaml` sekaligus di folder yang sama. File mana yang terbaca tergantung urutan ekstensi yang dicoba Viper, jadi hasilnya membingungkan.

Ringkasan method-nya:

| Method | Fungsi |
| --- | --- |
| `SetConfigFile(path)` | pakai file ini, tanpa pencarian |
| `SetConfigName(name)` | nama file tanpa ekstensi untuk dicari |
| `AddConfigPath(dir)` | tambah folder pencarian, boleh dipanggil berkali-kali |
| `SetConfigType(ext)` | paksa format: `"yaml"`, `"json"`, `"toml"`, `"env"` |
| `ReadInConfig()` | baca file dan **ganti** seluruh isi config sebelumnya |
| `MergeInConfig()` | baca file dan **gabungkan** dengan config yang sudah ada |
| `ConfigFileUsed()` | path file yang akhirnya dipakai |

## Membaca dari `io.Reader`, string, atau `[]byte`

Config tidak harus dari file di disk. Bisa juga dari teks di dalam kode. Ini berguna untuk test, untuk file yang ikut dimasukkan ke dalam program saat build (*embed*), atau untuk config dari sumber lain.

Karena tidak ada nama file, Viper tidak bisa menebak formatnya. Jadi `SetConfigType` **wajib**.

```go
const yamlConfig = `
server:
  port: 9090
`

v := viper.New()
v.SetConfigType("yaml")
if err := v.ReadConfig(strings.NewReader(yamlConfig)); err != nil {
	return err
}
v.GetInt("server.port") // 9090
```

Dengan `embed`, isi file `config.default.yaml` dimasukkan ke dalam program saat build, jadi file itu tidak perlu ikut dikirim ke server:

```go
//go:embed config.default.yaml
var defaultConfig []byte

v.SetConfigType("yaml")
v.ReadConfig(bytes.NewReader(defaultConfig))
```

## Menggabungkan beberapa file (layering)

Kadang kamu ingin satu file dasar, lalu file kedua yang hanya mengubah sebagian kecil. Contohnya:

- `config.yaml`: semua nilai dasar, ikut di-commit ke git.
- `config.local.yaml`: hanya beberapa nilai khusus laptop kamu (misalnya password database lokal), tidak di-commit.

```go
v := viper.New()

v.SetConfigFile("config.yaml")
if err := v.ReadInConfig(); err != nil { // dasar
	return err
}

v.SetConfigFile("config.local.yaml")
if err := v.MergeInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
	return err // file local opsional
}

// MergeConfig: gabungkan dari reader, misalnya teks YAML
v.SetConfigType("yaml") // format reader harus disebut
v.MergeConfig(strings.NewReader("server:\n  port: 9090\n"))

// MergeConfigMap: gabungkan dari map, tanpa format file
v.MergeConfigMap(map[string]any{
	"database": map[string]any{"host": "localhost"},
})
```

Bedanya dua method ini:

- `ReadInConfig` **mengganti** semua isi config.
- `MergeInConfig` **menggabungkan**. Key yang ada di file kedua menimpa nilai lama. Key yang tidak disebut di file kedua tetap memakai nilai dari file pertama. Ini berlaku juga untuk key bertingkat.

Contoh: file dasar punya `database.host` dan `database.port`. File local hanya punya `database.host`. Hasilnya `database.host` dari file local, `database.port` tetap dari file dasar.

```anim
{
  "title": "MergeInConfig menimpa key yang disebut, sisanya tetap",
  "layout": "flow",
  "nodes": [
    {"id": "base", "label": "`config.yaml`", "sub": "`host`, `port`"},
    {"id": "v", "label": "`v`"},
    {"id": "local", "label": "`config.local.yaml`", "sub": "`host`"}
  ],
  "edges": [
    {"from": "base", "to": "v", "label": "`ReadInConfig`"},
    {"from": "local", "to": "v", "label": "`MergeInConfig`"}
  ],
  "steps": [
    {"nodes": ["base", "v"], "edges": ["base>v"], "token": {"edge": "base>v", "label": "host, port"}, "text": "`ReadInConfig` membaca file dasar: `database.host` dan `database.port` masuk ke `v`."},
    {"nodes": ["local"], "text": "`config.local.yaml` hanya punya `database.host`."},
    {"nodes": ["v"], "edges": ["local>v"], "token": {"edge": "local>v", "label": "host"}, "text": "`MergeInConfig` menggabungkan: `database.host` dari file local menimpa nilai lama."},
    {"nodes": ["v"], "text": "`database.port` tidak disebut di file kedua, jadi tetap dari file dasar."},
    {"nodes": ["base"], "text": "Beda dengan `ReadInConfig`, yang mengganti semua isi config."}
  ]
}
```

| Method | Sumber | Efek |
| --- | --- | --- |
| `MergeInConfig()` | file dari `SetConfigFile`/pencarian | gabung |
| `MergeConfig(r io.Reader)` | reader | gabung |
| `MergeConfigMap(m map[string]any)` | map | gabung |

## Contoh config yang sama di setiap format

Isi config di bawah ini sama, hanya cara menulisnya yang berbeda. Kode Go untuk membacanya juga sama.

```yaml
# config.yaml
server:
  host: "0.0.0.0"
  port: 3000
  allowed_origins: ["https://a.com", "https://b.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 3000,
    "allowed_origins": ["https://a.com", "https://b.com"]
  },
  "database": {
    "dsn": "root:secret@tcp(localhost:3306)/toko",
    "max_open_conns": 20,
    "conn_max_lifetime": "1h"
  }
}
```

```toml
[server]
host = "0.0.0.0"
port = 3000
allowed_origins = ["https://a.com", "https://b.com"]

[database]
dsn = "root:secret@tcp(localhost:3306)/toko"
max_open_conns = 20
conn_max_lifetime = "1h"
```

```bash
# .env: tidak ada nesting, key ditulis datar
SERVER_HOST=0.0.0.0
SERVER_PORT=3000
DATABASE_DSN=root:secret@tcp(localhost:3306)/toko
```

Catatan tentang `.env`:

- File `.env` dibaca seperti file config biasa: `SetConfigFile(".env")`.
- Key-nya menjadi huruf kecil, dan tidak bertingkat. Jadi bacanya `v.GetString("server_port")`, bukan `server.port`.
- **Jebakan:** membaca file `.env` dengan Viper **tidak** membuatnya menjadi environment variable sungguhan. Penjelasannya ada di bab Environment Variable.

## Jebakan YAML

- **Boolean:** tulis `true` atau `false`. Viper v1.21 memakai YAML v3, dan di YAML v3 `enabled: yes` dibaca sebagai teks `"yes"`, bukan boolean. Akibatnya `GetBool("enabled")` mengembalikan `false`, karena teks `"yes"` tidak bisa diubah menjadi boolean.
- **Angka dengan nol di depan:** dibaca sebagai bilangan oktal (basis 8). `zip: 0123` menjadi `83`. Kode pos, nomor telepon, dan PIN tulis sebagai string pakai tanda kutip: `"0123"`.
- **Indentasi:** wajib pakai spasi, bukan tab.
