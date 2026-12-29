**Kegunaan:** membaca `config.yaml` dengan Viper, lalu mengisi struct `Config`. Setiap bagian di file YAML punya struct sendiri (`ServerConfig`, `DatabaseConfig`, ...), jadi setiap bagian aplikasi cukup meminta bagian yang ia perlu (lihat `wire.FieldsOf` di `di/wire.go`).

`Load` bekerja dalam tiga langkah:

1. `SetConfigFile` + `ReadInConfig`: baca file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: env `APP_SERVER_ADDR` menimpa `server.addr`.
3. `Unmarshal`: isi struct lewat tag `mapstructure`. Teks seperti `"60s"` otomatis menjadi `time.Duration`.

Arahkan kursor ke tag `mapstructure` untuk melihat key dan env yang mengisi setiap field. Lihat [Environment Variable](#viper--env) dan [Unmarshal ke Struct](#viper--unmarshal).

**Di slide:** dibuat di langkah 10, lalu mendapat bagian baru bersamaan dengan `config.yaml` (langkah 11, 17, 18, 20, 21, 25) ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package config

import (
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
}

type DatabaseConfig struct {
	DSN string `mapstructure:"dsn"`
}

type RedisConfig struct {
	Addr string `mapstructure:"addr"`
}

type CacheConfig struct {
	TTL time.Duration `mapstructure:"ttl"` // "60s" otomatis menjadi 60 * time.Second
}

type CORSConfig struct {
	Origins []string `mapstructure:"origins"`
}

type RateConfig struct {
	PerMinute int `mapstructure:"per_minute"`
}

type AuthConfig struct {
	Secret   string        `mapstructure:"secret"`    // kunci untuk menandatangani token
	TokenTTL time.Duration `mapstructure:"token_ttl"` // masa berlaku token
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
	return &cfg, nil
}
```
