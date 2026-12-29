Satu key bisa diisi dari beberapa tempat sekaligus. Misalnya `server.port` ada di file config, di env var, **dan** di flag. Lalu yang mana yang dipakai?

Viper **tidak** mencampur nilai-nilai itu. Viper melihat semua sumber yang punya key tersebut, lalu memilih **satu** dari sumber dengan prioritas paling tinggi. Bab ini menjelaskan urutannya, dan dua cara mengisi nilai langsung dari kode: `SetDefault` dan `Set`.

## `SetDefault`: nilai cadangan

**Default** adalah nilai cadangan. Nilai ini dipakai kalau tidak ada sumber lain yang mengisi key itu. Contoh: kalau tidak ada yang mengatur port, pakai `8080`.

```go
v := viper.New()

v.SetDefault("server.host", "0.0.0.0")
v.SetDefault("server.port", 8080)
v.SetDefault("server.read_timeout", "15s")
v.SetDefault("database.max_open_conns", 10)
v.SetDefault("app.features", []string{"login"})

// bisa juga satu blok sekaligus
v.SetDefault("log", map[string]any{
	"level":  "info",
	"format": "json",
})
```

Cara pakai yang baik:

- Panggil `SetDefault` **sebelum** membaca nilai. Paling rapi kalau semua default dikumpulkan di satu fungsi di awal program.

Kenapa default berguna:

- **Aplikasi tetap jalan** walaupun file config tidak ada.
- **Jadi dokumentasi.** Orang lain bisa melihat daftar key apa saja yang dikenal aplikasi hanya dengan membaca daftar `SetDefault`.
- **Membuat Viper "kenal" key itu.** Ini penting untuk `AutomaticEnv` dan `Unmarshal`. Tanpa default (atau tanpa ada di file), env var untuk key itu bisa tidak terbaca saat `Unmarshal`. Penjelasannya di bab Environment Variable.

## `Set`: override paling kuat

**Override** artinya menimpa. `Set` menimpa nilai dari **semua** sumber lain.

```go
v.Set("app.debug", true) // menang dari flag, env, file, dan default
```

Kapan dipakai:

- **Di test**, untuk memaksa nilai tertentu.
- **Untuk nilai yang dihitung oleh program**, bukan diatur orang dari luar.

**Jebakan:** jangan pakai `Set` untuk nilai yang seharusnya bisa diubah dari luar. Setelah di-`Set`, env var dan flag **tidak bisa** menimpanya lagi. Contohnya, kalau kamu `Set("server.port", 3000)` di kode, orang yang menjalankan `SERVER_PORT=8080 ./app` akan bingung kenapa port-nya tetap 3000.

## Urutan prioritas lengkap

Dari yang paling kuat (kiri) ke paling lemah (kanan):

```text
Set()  >  flag  >  env var  >  file config  >  key/value store  >  SetDefault()  >  default flag
```

Contoh untuk key `server.port`. Bayangkan setiap baris ditambahkan satu per satu, dari atas ke bawah:

| Sumber | Nilai | Dipakai? |
| --- | --- | --- |
| `SetDefault("server.port", 8080)` | 8080 | hanya kalau semua di bawah kosong |
| `config.yaml` → `server.port: 3000` | 3000 | menimpa default |
| env `TOKO_SERVER_PORT=4000` (sudah di-bind) | 4000 | menimpa file |
| flag `--port=5000` (sudah di-bind, dan **diisi** user) | 5000 | menimpa env |
| `v.Set("server.port", 6000)` | 6000 | **menang** |

```anim
{
  "title": "Sumber server.port ditambahkan satu per satu: yang lebih kuat menimpa",
  "layout": "flow",
  "nodes": [
    {"id": "def", "label": "`SetDefault`", "sub": "8080"},
    {"id": "file", "label": "`config.yaml`", "sub": "3000"},
    {"id": "env", "label": "env var", "sub": "4000"},
    {"id": "flag", "label": "`--port`", "sub": "5000"},
    {"id": "set", "label": "`v.Set`", "sub": "6000"}
  ],
  "edges": [
    {"from": "def", "to": "file"},
    {"from": "file", "to": "env"},
    {"from": "env", "to": "flag"},
    {"from": "flag", "to": "set"}
  ],
  "steps": [
    {"nodes": ["def"], "text": "`SetDefault(\"server.port\", 8080)`: hanya dipakai kalau semua sumber lain kosong."},
    {"nodes": ["file"], "edges": ["def>file"], "token": {"edge": "def>file", "label": "3000"}, "text": "`config.yaml` berisi `server.port: 3000`, jadi menimpa default."},
    {"nodes": ["env"], "edges": ["file>env"], "token": {"edge": "file>env", "label": "4000"}, "text": "Env `TOKO_SERVER_PORT=4000` (sudah di-bind) menimpa file."},
    {"nodes": ["flag"], "edges": ["env>flag"], "token": {"edge": "env>flag", "label": "5000"}, "text": "Flag `--port=5000` (sudah di-bind dan diisi user) menimpa env."},
    {"nodes": ["set"], "edges": ["flag>set"], "token": {"edge": "flag>set", "label": "6000"}, "text": "`v.Set(\"server.port\", 6000)` menang dari semua sumber lain."},
    {"nodes": ["flag"], "text": "Kalau user tidak mengetik `--port`, nilai default flag ditaruh paling akhir, bahkan di bawah `SetDefault`."},
    {"nodes": ["def", "file", "env", "flag", "set"], "text": "Pemilihan dilakukan per key, dan urutan baris di kode tidak mengubah prioritas."}
  ]
}
```

Detail yang sering terlewat:

- **Flag hanya menang kalau user benar-benar mengetiknya.** Misalnya flag `--port` punya nilai default `8080`. Kalau user menjalankan program tanpa `--port`, nilai `8080` itu ditaruh di urutan **paling akhir**, bahkan di bawah `SetDefault`. Jadi default flag tidak akan menimpa file atau env var.
- **Env var dibaca ulang setiap kali `Get` dipanggil.** Viper tidak menyimpannya di awal. Kalau env var berubah saat program berjalan, `Get` berikutnya langsung memakai nilai baru.
- **Pemilihan dilakukan per key, bukan per blok.** Kalau env var hanya mengisi `database.host`, maka `database.port` tetap diambil dari file. Satu blok `database` bisa berisi nilai dari dua sumber berbeda.

## Contoh: satu fungsi load untuk semua sumber

Ini contoh fungsi yang memasang semua sumber sekaligus, dari default sampai flag:

```go
func LoadViper() (*viper.Viper, error) {
	v := viper.New()

	// 1. default
	v.SetDefault("server.port", 8080)
	v.SetDefault("server.read_timeout", "15s")
	v.SetDefault("log.level", "info")

	// 2. file (opsional)
	v.SetConfigName("config")
	v.AddConfigPath(".")
	if err := v.ReadInConfig(); err != nil {
		var nf viper.ConfigFileNotFoundError
		if !errors.As(err, &nf) {
			return nil, err
		}
	}

	// 3. env var
	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 4. flag (kalau aplikasi CLI)
	pflag.Int("port", 8080, "port HTTP")
	pflag.Parse()
	if err := v.BindPFlag("server.port", pflag.Lookup("port")); err != nil {
		return nil, err
	}

	return v, nil
}
```

**Penting:** urutan baris di kode **tidak** mengubah prioritas. Misalnya kamu memanggil `AutomaticEnv()` lebih dulu, baru `ReadInConfig()`. Env var tetap menang dari file. Prioritas selalu mengikuti tabel di atas.

## Kapan pakai yang mana

| Kebutuhan | Pakai |
| --- | --- |
| nilai aman untuk development, dokumentasi key | `SetDefault` |
| nilai per environment yang tidak rahasia | file config |
| secret dan nilai di Docker/Kubernetes | env var |
| ubah sesekali saat menjalankan CLI | flag |
| test atau nilai hasil hitungan | `Set` |

**Gampangnya:** default untuk "kalau tidak ada yang mengatur", file untuk pengaturan biasa, env var untuk rahasia dan server, flag untuk perubahan cepat dari command line, dan `Set` untuk test.
