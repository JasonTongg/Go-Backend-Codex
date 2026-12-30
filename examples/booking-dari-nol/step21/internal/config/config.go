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
}

type ServerConfig struct {
	Addr string `mapstructure:"addr"`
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
const exampleSecret = "ganti-dengan-rahasia-webhook-panjang"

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
	check(c.Database.DSN != "", "database.dsn is required")
	check(c.Database.MaxOpenConns >= 1, "database.max_open_conns must be at least 1 (got %d)", c.Database.MaxOpenConns)
	check(c.Booking.HoldTTL >= time.Second, "booking.hold_ttl must be at least 1s (got %s)", c.Booking.HoldTTL)
	check(c.Booking.ExpireEvery >= time.Second, "booking.expire_every must be at least 1s (got %s)", c.Booking.ExpireEvery)
	check(c.Payment.WebhookSecret != exampleSecret, "payment.webhook_secret is still the example from config.yaml: set APP_PAYMENT_WEBHOOK_SECRET")
	check(len(c.Payment.WebhookSecret) >= 32, "payment.webhook_secret must be at least 32 characters (got %d)", len(c.Payment.WebhookSecret))
	check(c.Payment.WebhookTolerance > 0, "payment.webhook_tolerance must be more than 0 (got %s)", c.Payment.WebhookTolerance)
	return errors.Join(errs...) // nil kalau tidak ada kesalahan
}
