This chapter holds the configuration (Viper) and the data models (GORM). Every other part depends on these two.

## `config.yaml`

**What it is for:** defaults that are safe to keep in Git: port, timeouts, cache TTL, rate limits. **Secrets are not written here.** `database.dsn` and `jwt.secret` are left empty on purpose and must come from environment variables (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Empty keys are still written in the file so that Viper knows them during `Unmarshal` (see [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # required, set it with APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # required, set it with APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```

## `internal/config/config.go`

**What it is for:** the one place that reads configuration and hands it out as typed structs. No other code calls Viper directly. The rule: the file is read first, then `APP_...` environment variables override it (`jwt.secret` becomes `APP_JWT_SECRET`, through `SetEnvKeyReplacer`). `validate()` makes the app **fail at startup** if the secret is empty or too short, instead of failing quietly later. See [Viper Introduction](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal).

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

// Load reads the YAML file, then overrides it with environment variables
// that start with APP_ (server.addr -> APP_SERVER_ADDR).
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

**What it is for:** the shape of the data and the **domain errors**. `gorm` tags define columns and indexes (`uniqueIndex` on email), `json` tags define what is sent to the client. `PasswordHash` uses `json:"-"` so the hash is never sent. Errors such as `ErrNotFound` are returned by the repository and the service, and turned into status codes in one place only (`ErrorHandler`). See [Model & Tags](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Domain errors. Lower layers return them, the error middleware
// maps them to status codes.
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
