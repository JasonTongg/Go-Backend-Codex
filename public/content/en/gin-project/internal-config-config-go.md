**What it is for:** reads `config.yaml` with Viper and fills the `Config` struct. Each section of the YAML file has its own struct (`ServerConfig`, `DatabaseConfig`, ...), so each part of the app asks only for the section it needs (see `wire.FieldsOf` in `di/wire.go`).

`Load` works in three steps:

1. `SetConfigFile` + `ReadInConfig`: read the file.
2. `SetEnvPrefix("APP")` + `SetEnvKeyReplacer` + `AutomaticEnv`: the env `APP_SERVER_ADDR` overrides `server.addr`.
3. `Unmarshal`: fill the struct through the `mapstructure` tags. Text such as `"60s"` becomes a `time.Duration` automatically.

Hover over a `mapstructure` tag to see the key and the env that fill each field. See [Environment Variables](#viper--env) and [Unmarshalling into Structs](#viper--unmarshal).

**In the slides:** created in step 10, then given new sections together with `config.yaml` (steps 11, 17, 18, 20, 21, 25) ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package config

import (
	"fmt"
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
}

type DatabaseConfig struct {
	DSN string `mapstructure:"dsn"`
}

type RedisConfig struct {
	Addr string `mapstructure:"addr"`
}

type CacheConfig struct {
	TTL time.Duration `mapstructure:"ttl"` // "60s" becomes 60 * time.Second automatically
}

type CORSConfig struct {
	Origins []string `mapstructure:"origins"`
}

type RateConfig struct {
	PerMinute int `mapstructure:"per_minute"`
}

type AuthConfig struct {
	Secret   string        `mapstructure:"secret"`    // the key that signs tokens
	TokenTTL time.Duration `mapstructure:"token_ttl"` // how long a token is valid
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
	return &cfg, nil
}
```
