Reading config one value at a time with `GetString("…")` has two problems:

- **Easy to mistype.** `GetString("databse.host")` does not fail, it just returns `""`.
- **No type checking.** A wrong value quietly becomes `0` or `""`.

A cleaner way: **unmarshal**, which means loading all config into one struct in one go. You do this once when the program starts. After that, the whole app just uses the struct, for example `cfg.Server.Port`. If you mistype a field name, the Go compiler complains right away.

## Struct with `mapstructure` tags

Internally, Viper uses a library called `mapstructure` to fill the struct. That is why the tag it reads is `mapstructure:"..."`, **not** `yaml:"..."` or `json:"..."`. This is a very common mistake.

Say the config file is:

```yaml
app:
  name: "toko-api"
  debug: false
server:
  host: "0.0.0.0"
  port: 3000
  read_timeout: "15s"
  allowed_origins: ["https://a.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

Create a struct with the same shape. Each block in the YAML becomes one struct, and the `mapstructure` tag holds the key name from the YAML:

```go
type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
}

type AppConfig struct {
	Name  string `mapstructure:"name"`
	Debug bool   `mapstructure:"debug"`
}

type ServerConfig struct {
	Host           string        `mapstructure:"host"`
	Port           int           `mapstructure:"port"`
	ReadTimeout    time.Duration `mapstructure:"read_timeout"`
	AllowedOrigins []string      `mapstructure:"allowed_origins"`
}

type DatabaseConfig struct {
	DSN             string        `mapstructure:"dsn"`
	MaxOpenConns    int           `mapstructure:"max_open_conns"`
	ConnMaxLifetime time.Duration `mapstructure:"conn_max_lifetime"`
}
```

Then fill the struct with `Unmarshal`:

```go
var cfg Config
if err := v.Unmarshal(&cfg); err != nil {
	return nil, fmt.Errorf("unmarshal config: %w", err)
}
cfg.Server.Port        // 3000
cfg.Server.ReadTimeout // 15 * time.Second
```

### The config file still has to be read first

`Unmarshal` does **not** read the file. It only copies the values that are **already inside `v`** into the struct. So there are still three steps:

1. `SetConfigFile`: point to the file.
2. `ReadInConfig`: read the file's content into `v`.
3. `Unmarshal`: copy what is in `v` into the struct.

Usually all three are wrapped in one `LoadConfig` function:

```go
func LoadConfig(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path) // 1. point to the file

	if err := v.ReadInConfig(); err != nil { // 2. read the file into v
		return nil, fmt.Errorf("read config: %w", err)
	}

	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil { // 3. copy v into the struct
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	return &cfg, nil
}

// in main
cfg, err := LoadConfig("config.yaml")
if err != nil {
	panic(err)
}
fmt.Println(cfg.App.Name, cfg.Server.Port, cfg.Server.ReadTimeout) // toko-api 3000 15s
```

Test results with Viper v1.21:

| Steps | Result |
| --- | --- |
| `SetConfigFile` → `ReadInConfig` → `Unmarshal` | `name="toko-api"`, `port=3000`, `timeout=15s` |
| `SetConfigFile` → `Unmarshal` (forgot `ReadInConfig`) | `name=""`, `port=0`, `timeout=0s`, **no error** |

**Gotcha:** if you forget `ReadInConfig`, `Unmarshal` does not fail. The struct just holds empty values. That is why validating the config after unmarshal (covered at the end of this chapter) helps a lot.

Things to know:

- **Fields must start with an uppercase letter** (*exported*). Lowercase fields cannot be filled.
- **Without a tag, field names are matched ignoring case.** Field `Port` matches key `port`. But field `MaxOpenConns` does **not** match key `max_open_conns`, because of the underscores. So keys with underscores **always** need a tag.
- **`Unmarshal` takes values from all sources**: defaults, file, env vars, flags, and `Set`. Not only from the file. The priority order is the same as for `Get`.

## Automatic type conversion

In the config file, `read_timeout` is written as the text `"15s"`, but the field type is `time.Duration`. Viper converts it automatically. By default Viper uses *weakly typed* mode (relaxed about types) plus two *decode hooks* (built-in type converter functions):

| From | To | Example |
| --- | --- | --- |
| string | `time.Duration` | `"1h30m"` → `90 * time.Minute` |
| string | slice | `"a,b,c"` → `[]string{"a","b","c"}` (comma-separated) |
| string | number / bool | `"20"` → `20`, `"true"` → `true` |
| number | string | `3000` → `"3000"` |

**The difference from `GetInt`:** if a value cannot be converted (for example `port: "abc"` into an `int`), `Unmarshal` **returns an error**. `GetInt` just quietly returns `0`. This is one reason `Unmarshal` is safer.

## `UnmarshalKey`: only part of the config

If you only need one block, for example just the `database` section:

```go
var db DatabaseConfig
if err := v.UnmarshalKey("database", &db); err != nil {
	return err
}
```

**Gotcha:** `UnmarshalKey` gets the value through `v.Get("database")`, which is the whole block from the file and defaults. Env vars for keys inside it (for example `TOKO_DATABASE_DSN`) are **not guaranteed** to be picked up. If you rely on env vars, it is safer to `Unmarshal` the whole config.

## `UnmarshalExact`: reject unknown keys

Plain `Unmarshal` says nothing if the file has a key with no matching struct field. `UnmarshalExact` is stricter: such a key is an error.

```go
if err := v.UnmarshalExact(&cfg); err != nil {
	// error if the config has a key with no matching struct field,
	// for example the typo "databse.dsn"
}
```

- **Good for:** catching typos in the config file.
- **Not a good fit when:** one config file is shared by several services, and each service has a different struct. Service A will fail because of keys that belong to service B.

## Embedded structs: `squash` (advanced)

In Go, you can put one struct inside another without a field name (*embedding*). If in the config file its fields sit at the same level (not nested), use the `,squash` tag. It means: "treat this struct's fields as if they belonged directly to the outer struct".

```go
type HTTPConfig struct {
	Host string `mapstructure:"host"`
	Port int    `mapstructure:"port"`
}

type ServerConfig struct {
	HTTPConfig `mapstructure:",squash"` // its fields move up to the server.* level
	TLS        bool `mapstructure:"tls"`
}
// matches:
// server:
//   host: ...
//   port: ...
//   tls: true
```

Without `squash`, Viper would look for `server.httpconfig.host`, not `server.host`.

## Decoder options and decode hooks (advanced, fine to skip for now)

`Unmarshal` can take a second argument to change how it works. This argument controls `mapstructure.DecoderConfig`.

The correct import is `github.com/go-viper/mapstructure/v2`. Since Viper v1.20, it is **no longer** `mitchellh/mapstructure`.

```go
import "github.com/go-viper/mapstructure/v2"

// use yaml tags instead of mapstructure
v.Unmarshal(&cfg, func(dc *mapstructure.DecoderConfig) {
	dc.TagName = "yaml"
})

// error if any struct field is left unset
v.Unmarshal(&cfg, func(dc *mapstructure.DecoderConfig) {
	dc.ErrorUnset = true
})
```

The two examples above:

- `TagName = "yaml"`: read `yaml:"..."` tags instead of `mapstructure:"..."`.
- `ErrorUnset = true`: fail if any struct field is not filled at all.

A **decode hook** is a function that turns one type into another during unmarshal. You can add new hooks, for example to turn text into a `time.Time` or an IP address (`net.IP`):

```go
hook := mapstructure.ComposeDecodeHookFunc(
	mapstructure.StringToTimeDurationHookFunc(), // re-add the built-in hooks,
	mapstructure.StringToSliceHookFunc(","),     // because this option REPLACES the default hooks
	mapstructure.StringToTimeHookFunc(time.RFC3339),
	mapstructure.StringToIPHookFunc(),
)

v.Unmarshal(&cfg, viper.DecodeHook(hook))

// or set it once for every Unmarshal on this instance
v := viper.NewWithOptions(viper.WithDecodeHook(hook))
```

**Gotcha:** setting your own hooks **replaces** the built-in ones, it does not add to them. That is why the two built-in hooks (duration and slice) must be listed again, like the first two lines in the example. If you forget, `"15s"` can no longer be turned into a `time.Duration`.

## Validation after unmarshal

Viper only fills the struct. It does **not** check whether required values are set or whether numbers make sense. Do that check yourself after unmarshal, manually or with the `go-playground/validator` library:

```go
type DatabaseConfig struct {
	DSN          string `mapstructure:"dsn" validate:"required"`
	MaxOpenConns int    `mapstructure:"max_open_conns" validate:"min=1,max=200"`
}

if err := validator.New().Struct(cfg); err != nil {
	return nil, fmt.Errorf("invalid config: %w", err)
}
```

Why does this matter? It is better for the app to fail right at startup with a clear message like "dsn is required", than to run normally and then fail in the middle of a request because the DSN is empty.
