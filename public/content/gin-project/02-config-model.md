Bab ini berisi konfigurasi (Viper) dan model data (GORM). Semua bagian lain bergantung pada keduanya.

## `config.yaml`

**Kegunaan:** nilai bawaan yang aman disimpan di Git: port, timeout, TTL cache, batas rate limit. **Rahasia tidak ditulis di sini.** `database.dsn` dan `jwt.secret` sengaja dikosongkan dan harus datang dari environment variable (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Kunci yang kosong tetap ditulis di file supaya Viper mengenalnya saat `Unmarshal` (lihat [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # wajib, isi lewat APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # wajib, isi lewat APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```

## `internal/config/config.go`

**Kegunaan:** satu tempat yang membaca konfigurasi, lalu memberikannya sebagai struct bertipe. Bagian lain tidak pernah memanggil Viper langsung. Aturannya: file dibaca dulu, lalu environment variable `APP_...` menimpanya (`jwt.secret` menjadi `APP_JWT_SECRET`, lewat `SetEnvKeyReplacer`). `validate()` membuat aplikasi **gagal saat start** jika secret kosong atau terlalu pendek, bukan gagal diam-diam nanti. Penjelasan: [Pengantar Viper](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal).

```go
package config

import (
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/spf13/viper"
)

type Config struct {
	Server    Server    `mapstructure:"server"`
	Database  Database  `mapstructure:"database"`
	Redis     Redis     `mapstructure:"redis"`
	JWT       JWT       `mapstructure:"jwt"`
	Cache     Cache     `mapstructure:"cache"`
	RateLimit RateLimit `mapstructure:"rate_limit"`
}

type Server struct {
	Addr            string        `mapstructure:"addr"`
	Mode            string        `mapstructure:"mode"`
	ReadTimeout     time.Duration `mapstructure:"read_timeout"`
	WriteTimeout    time.Duration `mapstructure:"write_timeout"`
	ShutdownTimeout time.Duration `mapstructure:"shutdown_timeout"`
}

type Database struct {
	DSN string `mapstructure:"dsn"`
}

type Redis struct {
	Addr     string `mapstructure:"addr"`
	Password string `mapstructure:"password"`
	DB       int    `mapstructure:"db"`
}

type JWT struct {
	Secret string        `mapstructure:"secret"`
	Issuer string        `mapstructure:"issuer"`
	TTL    time.Duration `mapstructure:"ttl"`
}

type Cache struct {
	ProductTTL time.Duration `mapstructure:"product_ttl"`
}

type RateLimit struct {
	APIPerMinute   int `mapstructure:"api_per_minute"`
	LoginPerMinute int `mapstructure:"login_per_minute"`
}

// Load membaca file YAML, lalu menimpanya dengan environment variable
// berawalan APP_ (server.addr -> APP_SERVER_ADDR).
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	if err := cfg.validate(); err != nil {
		return nil, err
	}
	return &cfg, nil
}

func (c *Config) validate() error {
	var errs []error
	if c.Database.DSN == "" {
		errs = append(errs, errors.New("database.dsn (APP_DATABASE_DSN) is required"))
	}
	if len(c.JWT.Secret) < 32 {
		errs = append(errs, errors.New("jwt.secret (APP_JWT_SECRET) must be at least 32 characters"))
	}
	if c.JWT.TTL <= 0 {
		errs = append(errs, errors.New("jwt.ttl must be positive"))
	}
	return errors.Join(errs...)
}
```

## `internal/model/model.go`

**Kegunaan:** bentuk data dan **error domain**. Tag `gorm` menentukan kolom dan index (`uniqueIndex` pada email), tag `json` menentukan apa yang dikirim ke client. `PasswordHash` memakai `json:"-"` supaya hash tidak pernah ikut terkirim. Error seperti `ErrNotFound` dikembalikan oleh repository dan service, lalu diubah menjadi status code di satu tempat saja (`ErrorHandler`). Lihat [Model & Tag](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Error domain. Layer bawah mengembalikannya, middleware error
// memetakannya ke status code.
var (
	ErrNotFound           = errors.New("not found")
	ErrEmailTaken         = errors.New("email already registered")
	ErrInvalidCredentials = errors.New("invalid email or password")
	ErrUnauthorized       = errors.New("unauthorized")
	ErrTooManyRequests    = errors.New("too many requests")
)

type User struct {
	ID           uint      `gorm:"primaryKey" json:"id"`
	Email        string    `gorm:"size:254;uniqueIndex;not null" json:"email"`
	PasswordHash string    `gorm:"size:60;not null" json:"-"`
	CreatedAt    time.Time `json:"created_at"`
}

type Product struct {
	ID        uint      `gorm:"primaryKey" json:"id"`
	Name      string    `gorm:"size:100;not null" json:"name"`
	Price     int64     `gorm:"not null" json:"price"`
	Stock     int       `gorm:"not null;default:0" json:"stock"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
```
