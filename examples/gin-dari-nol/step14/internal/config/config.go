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
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
	Mode string `mapstructure:"mode"`
}

type DatabaseConfig struct {
	DSN             string        `mapstructure:"dsn"`
	MaxOpenConns    int           `mapstructure:"max_open_conns"`
	MaxIdleConns    int           `mapstructure:"max_idle_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"` // "30m" otomatis menjadi 30 * time.Minute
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
