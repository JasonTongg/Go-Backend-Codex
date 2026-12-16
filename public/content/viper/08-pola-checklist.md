Bab terakhir ini merangkum tiga hal:

1. cara menyusun config di aplikasi sungguhan,
2. kesalahan yang sering terjadi dan cara memperbaikinya,
3. ringkasan semua method penting.

## Pola yang disarankan: Viper hanya di satu package

Masalah yang mau diselesaikan: kalau `*viper.Viper` dikirim ke mana-mana, semua bagian aplikasi jadi bergantung ke Viper, dan salah ketik nama key baru ketahuan saat aplikasi jalan.

Solusinya: Viper **hanya** dipakai di satu package, yaitu package `config`. Tugasnya cuma satu: membaca semua sumber config, lalu mengisi struct `Config`. Package lain (database, handler, service) hanya menerima struct itu, atau sebagian kecilnya. Mereka tidak tahu Viper itu apa.

Package `config`:

```go
// package config
func Load(path string) (*Config, error) {
	v := viper.New()

	v.SetDefault("server.port", 8080)
	v.SetDefault("server.read_timeout", "15s")
	v.SetDefault("database.max_open_conns", 10)
	v.SetDefault("database.dsn", "") // supaya env var ikut terbaca saat Unmarshal

	v.SetConfigFile(path)
	if err := v.ReadInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
		return nil, fmt.Errorf("baca %s: %w", path, err)
	}

	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, err
	}
	return &cfg, nil
}
```

Urutan di fungsi `Load`: pasang default → baca file (boleh tidak ada) → nyalakan env var → isi struct → validasi. Perhatikan `SetDefault("database.dsn", "")`. Default kosong ini penting supaya env var `TOKO_DATABASE_DSN` ikut masuk ke struct saat `Unmarshal` (lihat jebakan di bab Environment Variable).

Package lain cukup menerima bagian struct yang dibutuhkan:

```go
// package lain: tidak tahu apa itu Viper
func NewDB(cfg config.DatabaseConfig) (*sql.DB, error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(cfg.MaxOpenConns)
	db.SetConnMaxLifetime(cfg.ConnMaxLifetime)
	return db, nil
}
```

Perbandingannya:

| | Kirim `*viper.Viper` | Kirim struct `Config` |
| --- | --- | --- |
| Salah ketik key | baru ketahuan saat runtime (nilai kosong) | ketahuan saat compile |
| Tipe | dikonversi setiap `Get…` | sudah benar sejak load |
| Testing | harus menyiapkan Viper | cukup isi struct: `DatabaseConfig{DSN: "…"}` |
| Ketergantungan | semua package bergantung ke Viper | hanya package `config` |

Untuk aplikasi kecil, mengirim `*viper.Viper` ke constructor masih boleh. Tapi semakin besar aplikasinya, struct semakin terasa lebih mudah dirawat.

## Secret dan file config

Tujuannya: password dan secret tidak pernah masuk ke git.

- **Commit `config.example.yaml`**, berisi semua key dengan nilai contoh. Orang baru bisa menyalinnya untuk mulai.
- **Jangan commit file berisi nilai asli.** `config.yaml` atau `config.local.yaml` dimasukkan ke `.gitignore`.
- **Secret di production** diisi lewat env var (misalnya `TOKO_DATABASE_DSN`) atau secret manager.
- **Jangan log struct config utuh**, karena secret ikut tercetak. Kalau memang perlu log, buat method `String()` yang menyamarkan field rahasia (misalnya menampilkan `****`).

## Testing

Dua contoh test: membaca config dari teks YAML, dan mengecek bahwa env var bisa menimpa nilai file.

```go
func TestLoadFromYAML(t *testing.T) {
	v := viper.New()
	v.SetConfigType("yaml")
	err := v.ReadConfig(strings.NewReader(`
server:
  port: 9999
`))
	require.NoError(t, err)
	require.Equal(t, 9999, v.GetInt("server.port"))
}

func TestEnvOverride(t *testing.T) {
	t.Setenv("TOKO_SERVER_PORT", "7777") // otomatis dikembalikan setelah test

	cfg, err := config.Load("testdata/config.yaml")
	require.NoError(t, err)
	require.Equal(t, 7777, cfg.Server.Port)
}
```

- `t.Setenv` mengatur env var hanya selama test itu. Setelah test selesai, nilainya otomatis dikembalikan seperti semula.
- Kalau terpaksa memakai instance global, panggil `viper.Reset()` di awal setiap test. Kalau tidak, nilai dari test sebelumnya masih tertinggal.

## Kesalahan umum

Baca kolom "Gejala" dulu, cari yang mirip dengan masalah kamu.

| Gejala | Penyebab | Perbaikan |
| --- | --- | --- |
| semua nilai kosong / 0 | `ReadInConfig` gagal tapi error diabaikan, atau working directory salah | cek error, cetak `ConfigFileUsed()`, pakai path absolut di test |
| field struct kosong setelah `Unmarshal` | tag `yaml:"…"`/`json:"…"` dipakai, bukan `mapstructure:"…"` | ganti tag, atau set `TagName` |
| `max_open_conns` tidak masuk ke `MaxOpenConns` | nama dengan garis bawah tidak cocok otomatis | tambah tag `mapstructure:"max_open_conns"` |
| env var tidak terbaca untuk key bertingkat | tidak ada `SetEnvKeyReplacer` | `strings.NewReplacer(".", "_")` |
| env var terbaca oleh `GetString` tapi tidak oleh `Unmarshal` | key belum dikenal Viper | `SetDefault`/`BindEnv` setiap key, atau `ExperimentalBindStruct()` |
| `ConfigFileNotFoundError` tidak pernah tertangkap | memakai `SetConfigFile` (error ini hanya untuk mode pencarian) | cek `errors.Is(err, fs.ErrNotExist)` |
| flag tidak berpengaruh | lupa `pflag.Parse()` atau `BindPFlag` | parse dulu, lalu bind, dan cek error-nya |
| race detector mengeluh setelah `WatchConfig` | membaca Viper saat Viper sedang menulis ulang config | baca dari struct + `atomic.Pointer` |
| `enabled: yes` terbaca `false` | YAML v3 menganggap `yes` sebagai teks, dan `"yes"` tidak bisa jadi bool | tulis `true`/`false` |
| `zip: 0123` jadi `83` | angka dengan nol di depan dibaca sebagai oktal | tulis sebagai string `"0123"` |
| file HCL/INI tidak bisa dibaca setelah upgrade | dikeluarkan dari Viper inti di v1.20 | daftarkan codec dari `go-viper/encoding` |

## Ringkasan method

| Kebutuhan | Syntax |
| --- | --- |
| buat instance | `v := viper.New()` |
| instance dengan opsi | `viper.NewWithOptions(viper.KeyDelimiter("::"), viper.WithDecodeHook(h))` |
| file dengan path | `v.SetConfigFile("config.yaml")` |
| cari file | `v.SetConfigName("config")` + `v.AddConfigPath(".")` |
| paksa format | `v.SetConfigType("yaml")` |
| baca file | `v.ReadInConfig()` |
| gabung file kedua | `v.MergeInConfig()` |
| baca dari reader | `v.ReadConfig(r)` |
| default | `v.SetDefault("server.port", 8080)` |
| override | `v.Set("app.debug", true)` |
| env otomatis | `v.SetEnvPrefix("APP")` + `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))` + `v.AutomaticEnv()` |
| env per key | `v.BindEnv("database.password", "DB_PASSWORD")` |
| flag | `v.BindPFlag("server.port", pflag.Lookup("port"))` |
| ambil nilai | `GetString`, `GetInt`, `GetBool`, `GetDuration`, `GetStringSlice`, `GetStringMap` |
| cek ada | `v.IsSet("key")`, `v.InConfig("key")` |
| ambil sebagian config | `v.Sub("database")` |
| ke struct | `v.Unmarshal(&cfg)`, `v.UnmarshalKey("database", &db)`, `v.UnmarshalExact(&cfg)` |
| tulis | `v.WriteConfig()`, `v.SafeWriteConfigAs("x.yaml")` |
| pantau file | `v.OnConfigChange(fn)` + `v.WatchConfig()` |
| debug | `v.AllKeys()`, `v.AllSettings()`, `v.Debug()` |

Versi kartu, dengan beberapa cara menulis setiap langkah dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#viper--cheat-sheet).
