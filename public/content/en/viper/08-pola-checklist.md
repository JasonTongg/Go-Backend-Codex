This last chapter sums up three things:

1. how to structure config in a real application,
2. common mistakes and how to fix them,
3. a summary of all the important methods.

## Recommended pattern: Viper in only one package

The problem to solve: if `*viper.Viper` is passed everywhere, every part of the app depends on Viper, and a misspelled key is only found while the app runs.

The fix: Viper is used **only** in one package, the `config` package. It has one job: read every config source, then fill a `Config` struct. Other packages (database, handlers, services) just receive that struct, or a small part of it. They don't know what Viper is.

The `config` package:

```go
// package config
func Load(path string) (*Config, error) {
	v := viper.New()

	v.SetDefault("server.port", 8080)
	v.SetDefault("server.read_timeout", "15s")
	v.SetDefault("database.max_open_conns", 10)
	v.SetDefault("database.dsn", "") // so the env var is also read during Unmarshal

	v.SetConfigFile(path)
	if err := v.ReadInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
		return nil, fmt.Errorf("read %s: %w", path, err)
	}

	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	if err := cfg.Validate(); err != nil {
		return nil, err
	}
	return &cfg, nil
}
```

The order in `Load`: set defaults → read the file (it may be missing) → turn on env vars → fill the struct → validate. Note `SetDefault("database.dsn", "")`. This empty default matters, so that the env var `TOKO_DATABASE_DSN` makes it into the struct during `Unmarshal` (see the pitfall in the Environment Variables chapter).

Other packages just receive the part of the struct they need:

```go
// another package: knows nothing about Viper
func NewDB(cfg config.DatabaseConfig) (*sql.DB, error) {
	db, err := sql.Open("mysql", cfg.DSN)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(cfg.MaxOpenConns)
	db.SetConnMaxLifetime(cfg.ConnMaxLifetime)
	return db, nil
}
```

The comparison:

| | Pass `*viper.Viper` | Pass a `Config` struct |
| --- | --- | --- |
| Misspelled key | found only at runtime (empty value) | found at compile time |
| Types | converted on every `Get…` | already correct after load |
| Testing | must set up Viper | just fill the struct: `DatabaseConfig{DSN: "…"}` |
| Dependencies | every package depends on Viper | only the `config` package |

For small apps, passing `*viper.Viper` to constructors is still fine. But the bigger the app gets, the more a struct pays off in easier maintenance.

## Secrets and config files

The goal: passwords and secrets never end up in git.

- **Commit a `config.example.yaml`** containing every key with example values. New people can copy it to get started.
- **Don't commit files with real values.** `config.yaml` or `config.local.yaml` goes in `.gitignore`.
- **Production secrets** are supplied through env vars (for example `TOKO_DATABASE_DSN`) or a secret manager.
- **Don't log the whole config struct**, because secrets get printed too. If you really need to log it, write a `String()` method that masks secret fields (for example showing `****`).

## Testing

Two example tests: reading config from YAML text, and checking that an env var can override a value from the file.

```go
func TestLoadFromYAML(t *testing.T) {
	v := viper.New()
	v.SetConfigType("yaml")
	err := v.ReadConfig(strings.NewReader(`
server:
  port: 9999
`))
	require.NoError(t, err)
	require.Equal(t, 9999, v.GetInt("server.port"))
}

func TestEnvOverride(t *testing.T) {
	t.Setenv("TOKO_SERVER_PORT", "7777") // automatically restored after the test

	cfg, err := config.Load("testdata/config.yaml")
	require.NoError(t, err)
	require.Equal(t, 7777, cfg.Server.Port)
}
```

- `t.Setenv` sets an env var only for that test. When the test ends, the value is automatically put back.
- If you must use the global instance, call `viper.Reset()` at the start of every test. Otherwise values from the previous test are still left over.

## Common mistakes

Read the "Symptom" column first, and look for one that matches your problem.

| Symptom | Cause | Fix |
| --- | --- | --- |
| all values empty / 0 | `ReadInConfig` failed but the error was ignored, or the working directory is wrong | check the error, print `ConfigFileUsed()`, use an absolute path in tests |
| struct fields empty after `Unmarshal` | `yaml:"…"`/`json:"…"` tags used instead of `mapstructure:"…"` | change the tags, or set `TagName` |
| `max_open_conns` does not land in `MaxOpenConns` | names with underscores do not match automatically | add the tag `mapstructure:"max_open_conns"` |
| env var not read for nested keys | no `SetEnvKeyReplacer` | `strings.NewReplacer(".", "_")` |
| env var read by `GetString` but not by `Unmarshal` | the key is not yet known to Viper | `SetDefault`/`BindEnv` every key, or `ExperimentalBindStruct()` |
| `ConfigFileNotFoundError` is never caught | using `SetConfigFile` (this error is only for search mode) | check `errors.Is(err, fs.ErrNotExist)` |
| flag has no effect | forgot `pflag.Parse()` or `BindPFlag` | parse first, then bind, and check the error |
| race detector complains after `WatchConfig` | reading Viper while Viper is rewriting the config | read from a struct + `atomic.Pointer` |
| `enabled: yes` reads as `false` | YAML v3 treats `yes` as text, and `"yes"` cannot become a bool | write `true`/`false` |
| `zip: 0123` becomes `83` | numbers with a leading zero are read as octal | write it as the string `"0123"` |
| HCL/INI files cannot be read after upgrading | removed from core Viper in v1.20 | register the codec from `go-viper/encoding` |

## Method summary

| Need | Syntax |
| --- | --- |
| create an instance | `v := viper.New()` |
| instance with options | `viper.NewWithOptions(viper.KeyDelimiter("::"), viper.WithDecodeHook(h))` |
| file by path | `v.SetConfigFile("config.yaml")` |
| search for a file | `v.SetConfigName("config")` + `v.AddConfigPath(".")` |
| force format | `v.SetConfigType("yaml")` |
| read the file | `v.ReadInConfig()` |
| merge a second file | `v.MergeInConfig()` |
| read from a reader | `v.ReadConfig(r)` |
| default | `v.SetDefault("server.port", 8080)` |
| override | `v.Set("app.debug", true)` |
| automatic env | `v.SetEnvPrefix("APP")` + `v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))` + `v.AutomaticEnv()` |
| env per key | `v.BindEnv("database.password", "DB_PASSWORD")` |
| flag | `v.BindPFlag("server.port", pflag.Lookup("port"))` |
| get values | `GetString`, `GetInt`, `GetBool`, `GetDuration`, `GetStringSlice`, `GetStringMap` |
| check existence | `v.IsSet("key")`, `v.InConfig("key")` |
| take part of the config | `v.Sub("database")` |
| into a struct | `v.Unmarshal(&cfg)`, `v.UnmarshalKey("database", &db)`, `v.UnmarshalExact(&cfg)` |
| write | `v.WriteConfig()`, `v.SafeWriteConfigAs("x.yaml")` |
| watch the file | `v.OnConfigChange(fn)` + `v.WatchConfig()` |
| debug | `v.AllKeys()`, `v.AllSettings()`, `v.Debug()` |

A card version, with several ways to write each step and a recommendation of which to use, is in the [Cheat Sheet](#viper--cheat-sheet).
