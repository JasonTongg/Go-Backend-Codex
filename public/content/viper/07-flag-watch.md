Bab ini membahas tiga fitur tambahan:

1. **Flag CLI**: mengisi config dari command line, misalnya `./app --port 9000`.
2. **Menulis config ke file**: menyimpan config kembali ke disk.
3. **Memantau file config**: memuat ulang config otomatis saat file diubah, tanpa restart.

## Flag dengan `pflag`

**Flag** adalah pilihan yang diketik saat menjalankan program, misalnya `--port 9000`. Gunanya untuk mengubah config sekali jalan, tanpa mengedit file.

Viper memakai library `github.com/spf13/pflag`, **bukan** package `flag` bawaan Go. `pflag` memakai gaya yang umum di Linux (gaya POSIX): `--port 8080` untuk nama panjang, `-p 8080` untuk nama pendek.

```go
import (
	"github.com/spf13/pflag"
	"github.com/spf13/viper"
)

func main() {
	pflag.Int("port", 8080, "port HTTP")
	pflag.String("log-level", "info", "level log")
	pflag.Parse()

	v := viper.New()

	// semua flag sekaligus: key = nama flag
	v.BindPFlags(pflag.CommandLine)
	v.GetInt("port")
	v.GetString("log-level")

	// atau satu per satu ke key bertingkat
	v.BindPFlag("server.port", pflag.Lookup("port"))
	v.BindPFlag("log.level", pflag.Lookup("log-level"))
	v.GetInt("server.port")
}
```

Alurnya:

1. **Daftarkan flag** dengan `pflag.Int`, `pflag.String`, dan seterusnya. Isinya: nama, nilai default, dan keterangan.
2. **Baca command line** dengan `pflag.Parse()`.
3. **Hubungkan ke Viper**. Ada dua cara:
   - `BindPFlags(pflag.CommandLine)`: semua flag sekaligus. Nama key sama dengan nama flag, jadi `port`, bukan `server.port`.
   - `BindPFlag("server.port", pflag.Lookup("port"))`: satu flag ke key pilihan kamu. Cocok untuk key bertingkat.

Cara menjalankan:

```bash
go run . --port 9000 --log-level debug
```

Hal yang perlu diketahui:

- **Flag hanya menang kalau user benar-benar mengisinya.** Kalau tidak diisi, nilai default flag dipakai paling terakhir, di bawah env var dan file. (Lihat bab Default, Set & Urutan Prioritas.)
- **Selalu cek error `BindPFlag`.** Kalau nama di `pflag.Lookup("...")` salah ketik, hasilnya `nil`, dan `BindPFlag` mengembalikan error.

Kalau ada flag dari package `flag` bawaan Go (misalnya didaftarkan oleh library lain), gabungkan dulu ke `pflag`:

```go
pflag.CommandLine.AddGoFlagSet(flag.CommandLine)
pflag.Parse()
v.BindPFlags(pflag.CommandLine)
```

## Bersama Cobra

**Cobra** (`github.com/spf13/cobra`) adalah library untuk membuat aplikasi CLI dengan sub-command (seperti `git commit`, `git push`). Cobra dibuat oleh penulis yang sama dengan Viper dan juga memakai `pflag`. Jadi flag dari command Cobra bisa langsung di-bind ke Viper:

```go
var rootCmd = &cobra.Command{
	Use: "toko",
	RunE: func(cmd *cobra.Command, args []string) error {
		fmt.Println("port:", v.GetInt("server.port"))
		return nil
	},
}

func init() {
	rootCmd.PersistentFlags().String("config", "", "path file config")
	rootCmd.Flags().IntP("port", "p", 8080, "port HTTP")

	v.BindPFlag("server.port", rootCmd.Flags().Lookup("port"))

	cobra.OnInitialize(func() {
		if f, _ := rootCmd.PersistentFlags().GetString("config"); f != "" {
			v.SetConfigFile(f)
		} else {
			v.SetConfigName("config")
			v.AddConfigPath(".")
		}
		v.AutomaticEnv()
		_ = v.ReadInConfig()
	})
}
```

Yang terjadi di contoh ini:

- Flag `--config` dipakai untuk memilih file config. Kalau user mengisinya, file itu yang dibaca. Kalau tidak, Viper mencari `config.*` di folder saat ini.
- Flag `--port` (atau `-p`) di-bind ke key `server.port`.
- `cobra.OnInitialize` menjalankan fungsi di dalamnya setelah flag dibaca, tapi sebelum command dijalankan. Jadi saat itu nilai `--config` sudah tersedia.

## Menulis config ke file

Viper juga bisa menyimpan config ke file.

```go
v.Set("app.theme", "dark")

v.WriteConfig()                    // timpa file dari SetConfigFile / ConfigFileUsed
v.SafeWriteConfig()                // tulis hanya kalau BELUM ada (butuh SetConfigName + AddConfigPath)
v.WriteConfigAs("backup.yaml")     // tulis ke path lain, timpa kalau ada
v.SafeWriteConfigAs("backup.json") // path lain, gagal kalau sudah ada
v.WriteConfigTo(os.Stdout)         // tulis ke io.Writer
```

Polanya: method dengan awalan `Safe` **tidak pernah menimpa** file yang sudah ada. Kalau file sudah ada, hasilnya error `viper.ConfigFileAlreadyExistsError` (`Config File "..." Already Exists`).

Jebakan di `SafeWriteConfig` (tanpa `As`): method ini **tidak memakai** path dari `SetConfigFile`. Kalau wadahnya hanya diatur dengan `SetConfigFile`, hasilnya selalu error `missing configuration for 'configPath'`, baik file sudah ada maupun belum. `SafeWriteConfig` butuh `SetConfigName` + `SetConfigType` + `AddConfigPath`, lalu membuat file di folder pertama. Kalau kamu memakai `SetConfigFile`, pakai `SafeWriteConfigAs(path)`.

Hal yang perlu diketahui:

- **Format mengikuti ekstensi file tujuan.** Jadi kamu bisa membaca `config.yaml` lalu `WriteConfigAs("config.json")` untuk mengubah YAML ke JSON.
- **Jebakan:** yang ditulis adalah **gabungan semua sumber** (default, env var, flag, `Set`), bukan isi file asli. Akibatnya:
  - secret dari env var (misalnya password) **ikut tertulis** ke file,
  - komentar di file asli **hilang**.

Kapan dipakai? Misalnya untuk command `init` di CLI yang membuat file config awal, atau untuk menyimpan preferensi user di aplikasi desktop/CLI. Untuk server, config biasanya hanya dibaca, tidak ditulis.

## Memantau perubahan file: `WatchConfig`

Dengan `WatchConfig`, Viper mengawasi file config. Kalau file itu diedit dan disimpan, Viper otomatis membacanya ulang. Kamu tidak perlu me-restart aplikasi.

```go
import "github.com/fsnotify/fsnotify"

v.SetConfigFile("config.yaml")
if err := v.ReadInConfig(); err != nil {
	return err
}

v.OnConfigChange(func(e fsnotify.Event) {
	log.Println("config berubah:", e.Name)
})
v.WatchConfig() // panggil SETELAH file config diketahui
```

`OnConfigChange` mendaftarkan **callback**, yaitu fungsi yang dipanggil otomatis setiap kali file berubah.

Cara kerjanya:

- Saat file berubah, Viper menjalankan `ReadInConfig` lagi, lalu memanggil callback.
- **Hanya file config yang dipantau.** Perubahan env var tidak terdeteksi.
- Viper memantau **folder** tempat file berada, bukan hanya file-nya. Karena itu, kasus di mana file diganti sekaligus juga terdeteksi. Contohnya editor yang menyimpan dengan cara membuat file baru lalu mengganti yang lama, atau Kubernetes ConfigMap yang memakai symlink.
- Callback bisa terpanggil **lebih dari sekali** untuk satu kali simpan, karena banyak editor menulis file dalam beberapa tahap.

## Jebakan: Viper tidak aman untuk baca-tulis bersamaan

`WatchConfig` membaca ulang config di **goroutine** lain (goroutine adalah fungsi yang jalan bersamaan dengan kode lain). Bayangkan pada detik yang sama:

- goroutine watcher sedang mengganti isi config, dan
- handler HTTP sedang memanggil `v.GetString`.

Ini disebut **data race**: dua bagian program mengakses data yang sama bersamaan, dan salah satunya sedang menulis. Hasilnya bisa kacau atau program crash. Data race bisa dideteksi dengan `go test -race`. Viper tidak memakai lock (pengaman) untuk mencegah ini.

**Pola yang aman:** handler tidak membaca Viper sama sekali. Handler membaca struct `Config`. Setiap kali file berubah, callback membuat struct **baru**, lalu menukar pointer ke struct baru itu dalam satu langkah (*atomik*, tidak bisa terpotong di tengah).

```go
var current atomic.Pointer[Config]

func load(v *viper.Viper) error {
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return err
	}
	if err := validate(cfg); err != nil {
		return err // config baru salah: tetap pakai yang lama
	}
	current.Store(&cfg)
	return nil
}

// startup
load(v)
v.OnConfigChange(func(fsnotify.Event) {
	if err := load(v); err != nil {
		log.Println("config baru ditolak:", err)
	}
})
v.WatchConfig()

// di handler
cfg := current.Load()
```

Bonus dari pola ini: kalau file config baru ternyata salah, `validate` menolaknya, dan aplikasi tetap memakai config lama yang masih benar.

**Tidak semua config bisa diganti saat aplikasi berjalan.**

| Biasanya aman diganti tanpa restart | Biasanya butuh restart |
| --- | --- |
| level log, feature flag, batas rate limit | port server, DSN database |

Contohnya port: server sudah mendengarkan di port lama. Mengubah angka di config tidak membuat server pindah port.

## Remote config (singkat, jarang dipakai)

Viper juga bisa membaca config dari layanan penyimpanan config terpusat seperti etcd, Consul, Firestore, atau NATS:

```go
import _ "github.com/spf13/viper/remote"

v.AddRemoteProvider("consul", "localhost:8500", "config/toko-api")
v.SetConfigType("json")
err := v.ReadRemoteConfig()
```

Prioritasnya di bawah file config dan di atas default. Untuk kebanyakan aplikasi, env var dari orchestrator (misalnya Kubernetes Secret atau ConfigMap) sudah cukup, jadi fitur ini jarang dibutuhkan.
