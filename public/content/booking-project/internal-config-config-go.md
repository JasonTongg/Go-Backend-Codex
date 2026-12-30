**Kegunaan:** membaca [config.yaml](#booking-project--config-yaml) dengan Viper, mengisi struct `Config`, lalu memeriksa semua nilainya sebelum server jalan. Setiap bagian YAML punya struct sendiri (`BookingConfig`, `PaymentConfig`, ...), jadi setiap komponen cukup meminta bagian yang ia perlukan (lihat `wire.FieldsOf` di [di/wire.go](#booking-project--internal-di-wire-go)).

`Load` bekerja dalam empat langkah:

1. `SetConfigFile` + `ReadInConfig`: baca file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: env `APP_SERVER_ADDR` menimpa `server.addr`.
3. `Unmarshal`: isi struct lewat tag `mapstructure`. Teks seperti `"10m"` otomatis menjadi `time.Duration`.
4. `Validate`: periksa setiap nilai. Semua kesalahan dikumpulkan dengan `errors.Join`, jadi semuanya terlihat sekaligus, bukan satu per satu.

| Contoh aturan | Kenapa |
|---|---|
| `server.mode` harus `debug` atau `release` | salah ketik seperti `prod` tidak diam-diam jalan dengan mode log yang salah |
| `database.max_open_conns` minimal 1 | untuk `database/sql`, angka 0 artinya **tanpa batas**, bukan nol koneksi |
| `booking.hold_ttl` dan `expire_every` minimal `1s` | `hold_ttl` 0 membuat setiap booking langsung kedaluwarsa; `time.NewTicker` di worker panic kalau diberi 0 |
| `payment.webhook_secret` bukan nilai contoh, minimal 32 karakter | dengan secret contoh, siapa pun bisa memalsukan webhook "pembayaran berhasil" |
| `auth.secret` bukan nilai contoh, minimal 32 karakter | dengan secret contoh, siapa pun bisa membuat token sendiri, termasuk token dengan role `admin` |

- `check` adalah fungsi kecil di dalam `Validate`: kalau syaratnya tidak terpenuhi, pesannya ditambahkan ke `errs`.
- `exampleSecret` dan `exampleJWTSecret` harus sama persis dengan teks di `config.yaml`. Kalau contoh di file diganti, konstanta ini juga harus diganti.
- `Load` membungkus error dengan `invalid config:` lalu baris baru, jadi setiap kesalahan tampil di barisnya sendiri.

Hasil asli di langkah 4, dengan `addr: ""` di `config.yaml` dan `APP_DATABASE_MAX_OPEN_CONNS=0`: server berhenti dengan `invalid config:` dan dua baris sekaligus, `server.addr is required` dan `database.max_open_conns must be at least 1 (got 0)`, lalu `exit=1`. Di langkah 33, `APP_SERVER_MODE=prod` dijawab `server.mode must be debug or release (got "prod")`.

Lihat [Environment Variable](#viper--env) dan [Unmarshal ke Struct](#viper--unmarshal).

**Di slide:** dibuat di langkah 4 (`Server`, `Database`, dan `Validate`), lalu setiap langkah yang menambah pengaturan juga menambah struct dan aturannya: `HoldTTL` di langkah 12, `ExpireEvery` di langkah 13, `PaymentConfig` dan cek secret di langkah 19 (`Tolerance` di langkah 20), `AuthConfig` di langkah 24, `RedisConfig` dan `CacheConfig` di langkah 28, `RateConfig` di langkah 30, `Server.Mode` di langkah 33 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package config

import (
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/spf13/viper"
)

// Config: semua pengaturan aplikasi di satu struct.
// Tag mapstructure = nama key di config.yaml.
type Config struct {
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
	Booking  BookingConfig  `mapstructure:"booking"`
	Payment  PaymentConfig  `mapstructure:"payment"`
	Auth     AuthConfig     `mapstructure:"auth"`
	Redis    RedisConfig    `mapstructure:"redis"`
	Cache    CacheConfig    `mapstructure:"cache"`
	Rate     RateConfig     `mapstructure:"rate"`
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN          string `mapstructure:"dsn"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

type BookingConfig struct {
	HoldTTL     time.Duration `mapstructure:"hold_ttl"` // "10m" otomatis menjadi 10 * time.Minute
	ExpireEvery time.Duration `mapstructure:"expire_every"`
}

type PaymentConfig struct {
	WebhookSecret    string        `mapstructure:"webhook_secret"` // kunci rahasia bersama payment gateway
	WebhookTolerance time.Duration `mapstructure:"webhook_tolerance"`
}

type AuthConfig struct {
	Secret   string        `mapstructure:"secret"` // kunci untuk menandatangani token JWT
	TokenTTL time.Duration `mapstructure:"token_ttl"`
}

type RedisConfig struct {
	Addr string `mapstructure:"addr"`
}

type CacheConfig struct {
	EventTTL time.Duration `mapstructure:"event_ttl"`
}

type RateConfig struct {
	BookPerMinute int `mapstructure:"book_per_minute"`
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

// nilai contoh di config.yaml. Semua orang bisa membacanya, jadi tidak boleh dipakai.
const (
	exampleSecret    = "ganti-dengan-rahasia-webhook-panjang"
	exampleJWTSecret = "ganti-dengan-rahasia-jwt-yang-panjang"
)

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
	check(c.Server.Mode == "debug" || c.Server.Mode == "release", "server.mode must be debug or release (got %q)", c.Server.Mode)
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	check(c.Booking.ExpireEvery >= time.Second, "booking.expire_every must be at least 1s (got %s)", c.Booking.ExpireEvery)
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	check(c.Auth.Secret != exampleJWTSecret, "auth.secret is still the example from config.yaml: set APP_AUTH_SECRET")
	check(len(c.Auth.Secret) >= 32, "auth.secret must be at least 32 characters (got %d)", len(c.Auth.Secret))
	check(c.Auth.TokenTTL > 0, "auth.token_ttl must be more than 0 (got %s)", c.Auth.TokenTTL)
	check(c.Redis.Addr != "", "redis.addr is required")
	check(c.Cache.EventTTL >= time.Second, "cache.event_ttl must be at least 1s (got %s)", c.Cache.EventTTL)
	check(c.Rate.BookPerMinute >= 1, "rate.book_per_minute must be at least 1 (got %d)", c.Rate.BookPerMinute)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
```
