**What it is for:** reads [config.yaml](#booking-project--config-yaml) with Viper, fills the `Config` struct, then checks every value before the server starts. Each YAML section has its own struct (`BookingConfig`, `PaymentConfig`, ...), so each component asks only for the section it needs (see `wire.FieldsOf` in [di/wire.go](#booking-project--internal-di-wire-go)).

`Load` works in four steps:

1. `SetConfigFile` + `ReadInConfig`: read the file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: the env var `APP_SERVER_ADDR` overrides `server.addr`.
3. `Unmarshal`: fill the struct through the `mapstructure` tags. Text such as `"10m"` automatically becomes a `time.Duration`.
4. `Validate`: check every value. All mistakes are collected with `errors.Join`, so they all show at once, not one at a time.

| Example rule | Why |
|---|---|
| `server.mode` must be `debug` or `release` | a typo like `prod` doesn't quietly run with the wrong log mode |
| `database.max_open_conns` at least 1 | for `database/sql`, 0 means **no limit**, not zero connections |
| `booking.hold_ttl` and `expire_every` at least `1s` | a `hold_ttl` of 0 makes every booking expire at once; `time.NewTicker` in the worker panics when given 0 |
| `payment.webhook_secret` not the example, at least 32 characters | with the example secret, anyone can fake a "payment succeeded" webhook |
| `auth.secret` not the example, at least 32 characters | with the example secret, anyone can make their own token, including one with the `admin` role |

- `check` is a small function inside `Validate`: when its condition fails, the message is added to `errs`.
- `exampleSecret` and `exampleJWTSecret` must match the text in `config.yaml` exactly. If the example in the file changes, these constants must change too.
- `Load` wraps the error with `invalid config:` and a new line, so each mistake shows on its own line.

Real result in step 4, with `addr: ""` in `config.yaml` and `APP_DATABASE_MAX_OPEN_CONNS=0`: the server stops with `invalid config:` and two lines at once, `server.addr is required` and `database.max_open_conns must be at least 1 (got 0)`, then `exit=1`. In step 33, `APP_SERVER_MODE=prod` gets `server.mode must be debug or release (got "prod")`.

See [Environment Variables](#viper--env) and [Unmarshalling into Structs](#viper--unmarshal).

**In the slides:** created in step 4 (`Server`, `Database`, and `Validate`), then every step that adds a setting also adds its struct and rules: `HoldTTL` in step 12, `ExpireEvery` in step 13, `PaymentConfig` and the secret checks in step 19 (`Tolerance` in step 20), `AuthConfig` in step 24, `RedisConfig` and `CacheConfig` in step 28, `RateConfig` in step 30, `Server.Mode` in step 33 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package config

import (
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/spf13/viper"
)

// Config: all app settings in one struct.
// The mapstructure tag = the key name in config.yaml.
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
	HoldTTL     time.Duration `mapstructure:"hold_ttl"` // "10m" automatically becomes 10 * time.Minute
	ExpireEvery time.Duration `mapstructure:"expire_every"`
}

type PaymentConfig struct {
	WebhookSecret    string        `mapstructure:"webhook_secret"` // secret key shared with the payment gateway
	WebhookTolerance time.Duration `mapstructure:"webhook_tolerance"`
}

type AuthConfig struct {
	Secret   string        `mapstructure:"secret"` // key for signing JWT tokens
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

// Load reads the config file, then APP_... env vars override the same values.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // all env vars start with APP_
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
		return nil, fmt.Errorf("invalid config:\n%w", err) // the server does not run with a wrong config
	}
	return &cfg, nil
}

// example value in config.yaml. Anyone can read it, so it must not be used.
const (
	exampleSecret    = "ganti-dengan-rahasia-webhook-panjang"
	exampleJWTSecret = "ganti-dengan-rahasia-jwt-yang-panjang"
)

// Validate checks every value. All mistakes are collected first,
// so they can be fixed all at once, not one by one.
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
	return errors.Join(errs...) // nil if there are no mistakes
}
```
