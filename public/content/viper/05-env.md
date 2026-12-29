**Environment variable** (env var) adalah variabel yang diatur di luar program, oleh sistem operasi atau oleh orang yang menjalankan program. Contohnya `PORT=8080 ./app`. Di Docker, Kubernetes, dan CI, env var adalah cara standar untuk mengisi config, terutama untuk **secret** (data rahasia seperti password dan API key).

Viper bisa membaca env var dengan dua cara:

- **Otomatis untuk semua key** (`AutomaticEnv`).
- **Satu per satu per key** (`BindEnv`).

## `AutomaticEnv`: cocokkan semua key otomatis

Dengan `AutomaticEnv`, setiap kali kamu memanggil `Get`, Viper ikut mengecek apakah ada env var yang namanya cocok dengan key itu.

```go
v := viper.New()
v.SetEnvPrefix("TOKO")                             // semua env var diawali TOKO_
v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // database.host → DATABASE_HOST
v.AutomaticEnv()

v.GetString("database.host") // membaca TOKO_DATABASE_HOST
v.GetInt("server.port")      // membaca TOKO_SERVER_PORT
```

Ada tiga baris di sana:

- `SetEnvPrefix("TOKO")`: semua env var aplikasi ini harus diawali `TOKO_`.
- `SetEnvKeyReplacer(...)`: ganti titik dengan garis bawah, karena nama env var tidak boleh pakai titik.
- `AutomaticEnv()`: nyalakan pengecekan otomatis.

Begini cara Viper mengubah key menjadi nama env var:

```anim
{
  "title": "Key database.max_open_conns diubah menjadi nama env var",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "k", "label": "key asli", "sub": "`database.max_open_conns`"},
    {"id": "r", "label": "replacer `.` → `_`", "sub": "`database_max_open_conns`"},
    {"id": "u", "label": "huruf besar", "sub": "`DATABASE_MAX_OPEN_CONNS`"},
    {"id": "p", "label": "+ prefix", "sub": "`TOKO_DATABASE_MAX_OPEN_CONNS`"}
  ],
  "edges": [
    {"from": "k", "to": "r"},
    {"from": "r", "to": "u"},
    {"from": "u", "to": "p"}
  ],
  "steps": [
    {"nodes": ["k"], "text": "Key aslinya `database.max_open_conns`."},
    {"nodes": ["r"], "edges": ["k>r"], "text": "Replacer mengganti titik dengan garis bawah, karena nama env var tidak boleh pakai titik: `database_max_open_conns`."},
    {"nodes": ["u"], "edges": ["r>u"], "text": "Lalu diubah ke huruf besar: `DATABASE_MAX_OPEN_CONNS`."},
    {"nodes": ["p"], "edges": ["u>p"], "text": "Terakhir ditambah prefix dari `SetEnvPrefix(\"TOKO\")`: `TOKO_DATABASE_MAX_OPEN_CONNS`."},
    {"nodes": ["p"], "text": "Dengan `AutomaticEnv`, setiap kali `Get` dipanggil, Viper mengecek env var dengan nama itu."}
  ]
}
```

Hal yang perlu diketahui:

- `SetEnvPrefix("toko")` (huruf kecil) otomatis diubah menjadi huruf besar dan diberi `_`. Hasilnya tetap `TOKO_`.
- **Replacer hampir selalu dibutuhkan** untuk key bertingkat. Tanpa replacer, key `database.host` dicari sebagai `TOKO_DATABASE.HOST`. Nama dengan titik seperti itu hampir tidak mungkin dipakai di shell.
- Kalau key juga mengandung tanda `-`, tambahkan ke replacer: `strings.NewReplacer(".", "_", "-", "_")`.

Cara menjalankannya dengan env var:

```bash
TOKO_DATABASE_HOST=db.prod TOKO_SERVER_PORT=8080 go run .
```

**Kenapa pakai prefix?** Supaya tidak bentrok dengan env var bawaan sistem seperti `HOME`, `PATH`, atau `USER`. Tanpa prefix, key `user` di config kamu bisa tertimpa env var `USER` milik sistem.

## `BindEnv`: per key, bisa dengan nama bebas

`BindEnv` menghubungkan **satu** key ke env var. Kelebihannya, kamu bisa memilih nama env var sendiri.

```go
v.SetEnvPrefix("TOKO")

v.BindEnv("server.port")                     // TOKO_SERVER_PORT (pakai prefix + replacer)
v.BindEnv("database.password", "DB_PASSWORD") // nama ditentukan sendiri, TANPA prefix
v.BindEnv("redis.url", "REDIS_URL", "REDIS_URI") // beberapa nama: yang pertama ditemukan dipakai
```

Arti tiap baris:

1. Tanpa nama: Viper membentuk nama sendiri dengan prefix dan replacer, jadi `TOKO_SERVER_PORT`.
2. Dengan nama: Viper membaca persis `DB_PASSWORD`. Prefix **tidak** ditambahkan.
3. Dengan beberapa nama: Viper mencoba `REDIS_URL` dulu, kalau tidak ada baru `REDIS_URI`.

Kapan pakai nama sendiri? Untuk env var standar yang sudah ditentukan platform. Contohnya, Heroku dan Cloud Run memberi env var `PORT`, bukan `TOKO_SERVER_PORT`. Banyak layanan database juga memberi `DATABASE_URL`.

`MustBindEnv` sama dengan `BindEnv`, tapi langsung panic (program berhenti) kalau gagal.

## Env var kosong

Misalnya env var ada, tapi isinya kosong:

```bash
TOKO_LOG_LEVEL= ./app
```

Secara default, env var yang **ada tapi kosong** dianggap tidak ada. Jadi nilai dari file atau default tetap dipakai.

Kalau string kosong memang nilai yang kamu mau, nyalakan opsi ini:

```go
v.AllowEmptyEnv(true)
```

## Jebakan besar: `AutomaticEnv` + `Unmarshal`

Ini jebakan yang paling sering bikin bingung.

**Unmarshal** artinya memasukkan semua config ke dalam struct sekaligus (dibahas di bab Unmarshal ke Struct). Masalahnya, `AutomaticEnv` hanya bekerja untuk key yang **sudah dikenal Viper**. Key dikenal kalau:

- ada di file config, atau
- punya default (`SetDefault`), atau
- sudah di-bind (`BindEnv`).

`Get("x")` selalu mengecek env var, walaupun key-nya belum dikenal. Tapi `Unmarshal` hanya mengisi key yang ada di daftar `AllKeys()`. Key yang hanya ada di env var tidak masuk daftar itu.

```go
// config.yaml TIDAK punya database.password, hanya env var:
// TOKO_DATABASE_PASSWORD=rahasia

v.AutomaticEnv()
v.GetString("database.password") // "rahasia"  ✔ (Get langsung cek env)

var cfg Config
v.Unmarshal(&cfg)
cfg.Database.Password // ""  ✘ key tidak ada di AllKeys()
```

Jadi `Get` mendapat `"rahasia"`, tapi struct-nya kosong. Ini sering terjadi untuk password, karena password memang sengaja tidak ditulis di file.

Solusinya, pilih salah satu:

```go
// A. beri default untuk setiap key (juga jadi dokumentasi)
v.SetDefault("database.password", "")

// B. bind manual
v.BindEnv("database.password")

// C. sejak v1.20: Viper membaca daftar key dari struct tujuan (masih eksperimental)
v := viper.NewWithOptions(viper.ExperimentalBindStruct())
```

Cara A paling umum: default kosong cukup untuk membuat Viper "kenal" key itu.

## File `.env`

File `.env` adalah file teks berisi baris `NAMA=nilai`, biasanya dipakai di laptop supaya tidak perlu mengetik env var setiap kali menjalankan program. Ada dua cara memakainya dengan Viper, dan hasilnya **berbeda**.

**Cara 1: dibaca Viper sebagai file config biasa.** Isinya **tidak** menjadi env var sungguhan. Key-nya hanya diubah menjadi huruf kecil:

```go
v.SetConfigFile(".env")
v.ReadInConfig()
v.GetString("database_host") // dari DATABASE_HOST=... di file .env
```

Masalahnya, key dari `.env` datar (`database_host`, pakai garis bawah). Key itu **tidak** otomatis sama dengan key bertingkat `database.host` di YAML. Cara ini hanya cocok kalau seluruh config kamu memang ditulis datar.

**Cara 2: dimuat menjadi env var sungguhan**, memakai library seperti `github.com/joho/godotenv`, lalu dibaca lewat `AutomaticEnv`. Dengan cara ini, `.env` di laptop dan env var asli di server dibaca dengan cara yang **sama persis**:

```go
_ = godotenv.Load() // abaikan error kalau .env tidak ada (di production)

v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
v.AutomaticEnv()
```

`godotenv.Load` tidak menimpa env var yang sudah ada. Jadi kalau di server env var sudah diatur, env var asli itu tetap menang.

**Gampangnya:** biasanya cara 2 yang kamu mau.

## Tips

- **Secret** (password database, API key, JWT secret) sebaiknya hanya datang dari env var atau secret manager. Jangan taruh di file yang ikut di-commit ke git.
- **Semua env var bertipe string.** Viper mengubahnya ke tipe lain saat `GetInt`, `GetBool`, atau `Unmarshal`.
- **List dari env var:** `GetStringSlice` memisahkan isinya berdasarkan **spasi**, sedangkan `Unmarshal` ke `[]string` memisahkan berdasarkan **koma**. Contoh: `"a,b c"` hasilnya berbeda tergantung cara membacanya.
- **Prefix** mencegah bentrok dengan env var sistem seperti `HOME`, `PATH`, atau `USER`.
