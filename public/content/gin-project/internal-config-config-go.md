**Kegunaan:** membaca `config.yaml` dengan Viper, mengisi struct `Config`, lalu memeriksa semua nilainya. Setiap bagian di file YAML punya struct sendiri (`ServerConfig`, `DatabaseConfig`, ...), jadi setiap bagian aplikasi cukup meminta bagian yang ia perlu (lihat `wire.FieldsOf` di `di/wire.go`).

`Load` bekerja dalam empat langkah:

1. `SetConfigFile` + `ReadInConfig`: baca file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: env `APP_SERVER_ADDR` menimpa `server.addr`.
3. `Unmarshal`: isi struct lewat tag `mapstructure`. Teks seperti `"60s"` otomatis menjadi `time.Duration`.
4. `Validate`: periksa setiap nilai. Semua kesalahan dikumpulkan dengan `errors.Join`, jadi semuanya terlihat sekaligus, bukan satu per satu.

| Contoh aturan | Kenapa |
|---|---|
| `server.mode` harus `debug`, `release`, atau `test` | salah ketik seperti `relase` tidak diam-diam jalan dengan mode yang salah |
| `max_idle_conns` antara 0 dan `max_open_conns` | koneksi menganggur tidak boleh lebih banyak dari batas koneksi |
| `cache.ttl` minimal `1s` | TTL acak di `service/product.go` ditambah sampai sepersepuluh TTL |
| `auth.secret` bukan nilai contoh dan minimal 32 karakter | nilai contoh bisa dibaca semua orang; secret pendek mudah ditebak |
| `auth.refresh_ttl` lebih lama dari `token_ttl` | refresh token dipakai untuk meminta access token baru, jadi harus hidup lebih lama |

Hasil asli dengan `APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0`: server langsung berhenti dengan `invalid config:` dan tiga kalimat sekaligus, yaitu `server.mode must be debug, release, or test (got "relase")`, `database.max_open_conns must be at least 1 (got 0)`, dan `database.max_idle_conns must be between 0 and max_open_conns (got 10)`.

Arahkan kursor ke tag `mapstructure` untuk melihat key dan env yang mengisi setiap field. Lihat [Environment Variable](#viper--env) dan [Unmarshal ke Struct](#viper--unmarshal).

**Di slide:** dibuat di langkah 14, `Validate` ditambah di langkah 15, lalu setiap langkah yang menambah pengaturan juga menambah struct dan aturannya (langkah 16, 17, 19, 27, 28, 31, 32, 35, 36, 40, 46) ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package config

import (
	"errors"
	"fmt"
	"slices"
	"strings"
	"time"

	"github.com/spf13/viper"
)

// Config: semua pengaturan aplikasi di satu struct.
// Tag mapstructure = nama key di config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
	Redis    RedisConfig    `mapstructure:"redis"`
	Cache    CacheConfig    `mapstructure:"cache"`
	CORS     CORSConfig     `mapstructure:"cors"`
	Rate     RateConfig     `mapstructure:"rate"`
	Auth     AuthConfig     `mapstructure:"auth"`
	Upload   UploadConfig   `mapstructure:"upload"`
}

type ServerConfig struct {
	Addr           string        `mapstructure:"addr"`
	Mode           string        `mapstructure:"mode"`
	RequestTimeout time.Duration `mapstructure:"request_timeout"`
	DrainDelay     time.Duration `mapstructure:"drain_delay"`
}

type DatabaseConfig struct {
	DSN             string        `mapstructure:"dsn"`
	MaxOpenConns    int           `mapstructure:"max_open_conns"`
	MaxIdleConns    int           `mapstructure:"max_idle_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"` // "30m" otomatis menjadi 30 * time.Minute
}

type RedisConfig struct {
	Addr         string        `mapstructure:"addr"`
	DialTimeout  time.Duration `mapstructure:"dial_timeout"`
	ReadTimeout  time.Duration `mapstructure:"read_timeout"`
	WriteTimeout time.Duration `mapstructure:"write_timeout"`
}

type CacheConfig struct {
	TTL         time.Duration `mapstructure:"ttl"` // "60s" otomatis menjadi 60 * time.Second
	NegativeTTL time.Duration `mapstructure:"negative_ttl"`
}

type CORSConfig struct {
	Origins []string `mapstructure:"origins"`
}

type RateConfig struct {
	PerMinute           int `mapstructure:"per_minute"`
	LoginPerMinute      int `mapstructure:"login_per_minute"`
	LoginEmailPerMinute int `mapstructure:"login_email_per_minute"`
}

type AuthConfig struct {
	Secret     string        `mapstructure:"secret"`      // kunci untuk menandatangani token
	TokenTTL   time.Duration `mapstructure:"token_ttl"`   // masa berlaku access token
	RefreshTTL time.Duration `mapstructure:"refresh_ttl"` // masa berlaku refresh token
}

type UploadConfig struct {
	Dir         string `mapstructure:"dir"`
	MaxFileSize int64  `mapstructure:"max_file_size"` // byte per file
	MaxFiles    int    `mapstructure:"max_files"`
}

// Load membaca file config, lalu env APP_... menimpa nilai yang sama.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // semua env diawali APP_
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // server.addr -> APP_SERVER_ADDR
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("parse config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, fmt.Errorf("invalid config:\n%w", err) // server tidak jalan dengan config yang salah
	}
	return &cfg, nil
}

// exampleSecret: nilai contoh di config.yaml. Semua orang bisa membacanya, jadi tidak boleh dipakai.
const exampleSecret = "ganti-dengan-rahasia-panjang"

// Validate memeriksa setiap nilai. Semua kesalahan dikumpulkan dulu,
// supaya bisa diperbaiki sekaligus, bukan satu per satu.
func (c *Config) Validate() error {
	var errs []error
	check := func(ok bool, format string, args ...any) {
		if !ok {
			errs = append(errs, fmt.Errorf(format, args...))
		}
	}
	check(c.Server.Addr != "", "server.addr is required")
	check(c.Server.RequestTimeout > 0, "server.request_timeout must be more than 0 (got %s)", c.Server.RequestTimeout)
	check(c.Server.DrainDelay >= 0, "server.drain_delay must not be negative (got %s)", c.Server.DrainDelay)
	check(slices.Contains([]string{"debug", "release", "test"}, c.Server.Mode),
		"server.mode must be debug, release, or test (got %q)", c.Server.Mode)
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Database.MaxIdleConns >= 0 && c.Database.MaxIdleConns <= c.Database.MaxOpenConns,
		"database.max_idle_conns must be between 0 and max_open_conns (got %d)", c.Database.MaxIdleConns)
	check(c.Database.ConnMaxLifetime > 0, "database.conn_max_lifetime must be more than 0 (got %s)", c.Database.ConnMaxLifetime)
	check(c.Redis.Addr != "", "redis.addr is required")
	check(c.Redis.DialTimeout > 0 && c.Redis.ReadTimeout > 0 && c.Redis.WriteTimeout > 0,
		"redis.dial_timeout, read_timeout, and write_timeout must be more than 0")
	check(c.Cache.TTL >= time.Second, "cache.ttl must be at least 1s (got %s)", c.Cache.TTL)
	check(c.Cache.NegativeTTL > 0, "cache.negative_ttl must be more than 0 (got %s)", c.Cache.NegativeTTL)
	check(c.Rate.PerMinute >= 1, "rate.per_minute must be at least 1 (got %d)", c.Rate.PerMinute)
	check(c.Auth.Secret != exampleSecret, "auth.secret is still the example from config.yaml: set APP_AUTH_SECRET")
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	check(c.Auth.RefreshTTL > c.Auth.TokenTTL, "auth.refresh_ttl must be longer than token_ttl (got %s)", c.Auth.RefreshTTL)
	check(c.Upload.Dir != "", "upload.dir is required")
	check(c.Upload.MaxFileSize >= 1 && c.Upload.MaxFiles >= 1, "upload.max_file_size and max_files must be at least 1")
	check(c.Rate.LoginPerMinute >= 1 && c.Rate.LoginEmailPerMinute >= 1,
		"rate.login_per_minute and login_email_per_minute must be at least 1")
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```
