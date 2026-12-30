**What it is for:** reads `config.yaml` with Viper, fills the `Config` struct, then checks every value. Each section of the YAML file has its own struct (`ServerConfig`, `DatabaseConfig`, ...), so each part of the app asks only for the section it needs (see `wire.FieldsOf` in `di/wire.go`).

`Load` works in four steps:

1. `SetConfigFile` + `ReadInConfig`: read the file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: the env var `APP_SERVER_ADDR` overrides `server.addr`.
3. `Unmarshal`: fill the struct through the `mapstructure` tags. Text such as `"60s"` automatically becomes a `time.Duration`.
4. `Validate`: check every value. All mistakes are collected with `errors.Join`, so they all show at once, not one at a time.

| Example rule | Why |
|---|---|
| `server.mode` must be `debug`, `release`, or `test` | a typo like `relase` doesn't quietly run in the wrong mode |
| `max_idle_conns` between 0 and `max_open_conns` | idle connections can't be more than the connection limit |
| `cache.ttl` at least `1s` | the random TTL in `service/product.go` adds up to a tenth of the TTL |
| `auth.secret` is not the example value and has at least 32 characters | anyone can read the example value; a short secret is easy to guess |
| `auth.refresh_ttl` longer than `token_ttl` | a refresh token is used to ask for a new access token, so it must live longer |

Real result with `APP_SERVER_MODE=relase APP_DATABASE_MAX_OPEN_CONNS=0`: the server stops right away with `invalid config:` and three sentences at once: `server.mode must be debug, release, or test (got "relase")`, `database.max_open_conns must be at least 1 (got 0)`, and `database.max_idle_conns must be between 0 and max_open_conns (got 10)`.

Hover over a `mapstructure` tag to see the key and env var that fill each field. See [Environment Variables](#viper--env) and [Unmarshal into a Struct](#viper--unmarshal).

**In the slides:** created in step 14, `Validate` added in step 15, then every step that adds a setting also adds its struct field and rule (steps 16, 17, 19, 27, 28, 31, 32, 35, 36, 40, 46) ([Online Shop API: From Zero](#dari-nol--slides)).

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

// Config: every app setting in one struct.
// The mapstructure tag = the key name in config.yaml.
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
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"` // "30m" becomes 30 * time.Minute automatically
}

type RedisConfig struct {
	Addr         string        `mapstructure:"addr"`
	DialTimeout  time.Duration `mapstructure:"dial_timeout"`
	ReadTimeout  time.Duration `mapstructure:"read_timeout"`
	WriteTimeout time.Duration `mapstructure:"write_timeout"`
}

type CacheConfig struct {
	TTL         time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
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
	Secret     string        `mapstructure:"secret"`      // the key that signs tokens
	TokenTTL   time.Duration `mapstructure:"token_ttl"`   // access token lifetime
	RefreshTTL time.Duration `mapstructure:"refresh_ttl"` // refresh token lifetime
}

type UploadConfig struct {
	Dir         string `mapstructure:"dir"`
	MaxFileSize int64  `mapstructure:"max_file_size"` // bytes per file
	MaxFiles    int    `mapstructure:"max_files"`
}

// Load reads the config file, then APP_... env vars override the same keys.
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")                              // every env var starts with APP_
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

// exampleSecret: the example value in config.yaml. Anyone can read it, so it must not be used.
const exampleSecret = "ganti-dengan-rahasia-panjang"

// Validate checks every value. All mistakes are collected first,
// so they can be fixed at once, not one at a time.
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
	return errors.Join(errs...) // nil if there are no mistakes
}
```
