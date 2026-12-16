A quick-lookup summary of Viper syntax. Each section shows several versions of the syntax for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a colored border are the recommended version. The full explanation is in each chapter.

Every result shown in the code comments comes from actually running the code with Viper v1.21.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Setting up Viper",
      "hint": "viper.New · NewWithOptions",
      "q": "What are you building?",
      "options": [
        {
          "label": "A real application, especially one with tests",
          "hint": "viper.New()",
          "cards": [
            "Creating a config instance / Your own instance ★"
          ]
        },
        {
          "label": "A small script or CLI with a single main",
          "hint": "viper.SetConfigFile",
          "cards": [
            "Creating a config instance / Global instance"
          ]
        },
        {
          "label": "Needs special settings, such as the key separator",
          "hint": "NewWithOptions · KeyDelimiter",
          "cards": [
            "Creating a config instance / Instance with options"
          ]
        }
      ]
    },
    {
      "label": "Reading a config file",
      "hint": "SetConfigFile · ReadInConfig · MergeInConfig",
      "q": "What is the situation?",
      "options": [
        {
          "label": "The file location is known",
          "hint": "SetConfigFile + ReadInConfig",
          "cards": [
            "Reading config files / Direct path ★"
          ]
        },
        {
          "label": "The file may be in one of several folders",
          "hint": "SetConfigName + AddConfigPath",
          "cards": [
            "Reading config files / Search several folders"
          ]
        },
        {
          "label": "The file is allowed to be missing",
          "hint": "ConfigFileNotFoundError",
          "cards": [
            "Reading config files / Optional file"
          ]
        },
        {
          "label": "A file with no extension or an unknown one",
          "hint": "SetConfigType",
          "cards": [
            "Reading config files / Unknown extension"
          ]
        },
        {
          "label": "The config comes from text or an embedded file",
          "hint": "ReadConfig",
          "cards": [
            "Reading config files / From text or embed"
          ]
        },
        {
          "label": "Merging with more config",
          "hint": "MergeInConfig · MergeConfig · MergeConfigMap",
          "q": "Where does the extra config come from?",
          "options": [
            {
              "label": "A second file, such as config.local.yaml",
              "hint": "MergeInConfig",
              "cards": [
                "Reading config files / Merge a second file ★"
              ]
            },
            {
              "label": "Text",
              "hint": "MergeConfig",
              "cards": [
                "Reading config files / Merge from text"
              ]
            },
            {
              "label": "A map built by the program",
              "hint": "MergeConfigMap",
              "cards": [
                "Reading config files / Merge from a map"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Getting values",
      "hint": "GetString · GetInt · Sub · IsSet",
      "q": "What kind of value is it?",
      "options": [
        {
          "label": "One value of a known type",
          "hint": "GetString · GetInt · GetBool",
          "cards": [
            "Getting values / Typed getters ★"
          ]
        },
        {
          "label": "A duration or size, such as a timeout",
          "hint": "GetDuration · GetSizeInBytes",
          "cards": [
            "Getting values / Durations and sizes"
          ]
        },
        {
          "label": "A list of values",
          "hint": "GetStringSlice",
          "cards": [
            "Getting values / Lists (slices)"
          ]
        },
        {
          "label": "A value of unknown type",
          "hint": "v.Get",
          "cards": [
            "Getting values / Get: any type"
          ]
        },
        {
          "label": "A whole block of values, such as all the database settings",
          "hint": "Sub",
          "cards": [
            "Getting values / One block with Sub ★"
          ]
        },
        {
          "label": "Check whether a key exists",
          "hint": "IsSet · InConfig",
          "cards": [
            "Getting values / Check whether a key exists"
          ]
        },
        {
          "label": "See the whole config for debugging",
          "hint": "AllKeys · AllSettings · Debug",
          "cards": [
            "Getting values / See everything"
          ]
        }
      ]
    },
    {
      "label": "Defaults and forced values",
      "hint": "SetDefault · Set",
      "q": "Which one do you want?",
      "options": [
        {
          "label": "A default for one key",
          "hint": "SetDefault",
          "cards": [
            "Defaults and overrides / Default per key ★"
          ]
        },
        {
          "label": "Defaults for a whole block at once",
          "hint": "SetDefault + map",
          "cards": [
            "Defaults and overrides / Default for a whole block"
          ]
        },
        {
          "label": "Force a value, for example in a test",
          "hint": "Set",
          "cards": [
            "Defaults and overrides / Set: force a value"
          ]
        }
      ]
    },
    {
      "label": "Environment variables and .env files",
      "hint": "AutomaticEnv · BindEnv · godotenv.Load",
      "q": "What do you need?",
      "options": [
        {
          "label": "Let every key be set from env vars",
          "hint": "SetEnvPrefix + AutomaticEnv",
          "cards": [
            "Environment variables / AutomaticEnv for every key ★"
          ]
        },
        {
          "label": "Only certain keys, with an automatic env name",
          "hint": "BindEnv(key)",
          "cards": [
            "Environment variables / BindEnv with an automatic name"
          ]
        },
        {
          "label": "Your own env var name, such as PORT",
          "hint": "BindEnv(key, name)",
          "cards": [
            "Environment variables / BindEnv with your own name ★"
          ]
        },
        {
          "label": "One key can come from several env var names",
          "hint": "BindEnv(key, a, b)",
          "cards": [
            "Environment variables / BindEnv with several names"
          ]
        },
        {
          "label": "Env vars whose value is empty",
          "hint": "AllowEmptyEnv",
          "cards": [
            "Environment variables / Empty env vars"
          ]
        },
        {
          "label": "Read a .env file as a config file",
          "hint": "SetConfigFile(\".env\")",
          "cards": [
            ".env files / Read as a config file"
          ]
        },
        {
          "label": "Load a .env file into env vars",
          "hint": "godotenv.Load + AutomaticEnv",
          "cards": [
            ".env files / Loaded as env vars ★"
          ]
        }
      ]
    },
    {
      "label": "Loading config into a struct",
      "hint": "Unmarshal · UnmarshalKey · UnmarshalExact",
      "q": "What do you need?",
      "options": [
        {
          "label": "Load all the config into a struct",
          "hint": "Unmarshal",
          "cards": [
            "Unmarshalling into a struct / Unmarshal everything ★"
          ]
        },
        {
          "label": "Make sure env vars are picked up",
          "hint": "SetDefault + Unmarshal",
          "cards": [
            "Unmarshalling into a struct / Making env vars come through ★"
          ]
        },
        {
          "label": "Only one block is needed",
          "hint": "UnmarshalKey",
          "cards": [
            "Unmarshalling into a struct / Just one block"
          ]
        },
        {
          "label": "Reject mistyped keys",
          "hint": "UnmarshalExact",
          "cards": [
            "Unmarshalling into a struct / Reject unknown keys"
          ]
        },
        {
          "label": "Reuse the existing yaml tags",
          "hint": "DecoderConfig.TagName",
          "cards": [
            "Unmarshalling into a struct / Using yaml tags"
          ]
        },
        {
          "label": "Fields of a special type such as time.Time",
          "hint": "DecodeHook · ComposeDecodeHookFunc",
          "cards": [
            "Unmarshalling into a struct / Extra decode hooks"
          ]
        }
      ]
    },
    {
      "label": "Command-line flags",
      "hint": "BindPFlag · BindPFlags",
      "q": "How are the flags set up?",
      "options": [
        {
          "label": "One flag for one key",
          "hint": "BindPFlag",
          "cards": [
            "Command-line flags / One flag to one key ★"
          ]
        },
        {
          "label": "All flags at once",
          "hint": "BindPFlags",
          "cards": [
            "Command-line flags / All flags at once"
          ]
        },
        {
          "label": "The app uses Cobra",
          "hint": "cmd.Flags + BindPFlag",
          "cards": [
            "Command-line flags / With Cobra"
          ]
        },
        {
          "label": "Using Go's standard flag package",
          "hint": "AddGoFlagSet",
          "cards": [
            "Command-line flags / Go's standard flags"
          ]
        }
      ]
    },
    {
      "label": "Writing and watching the config file",
      "hint": "WriteConfig · SafeWriteConfig · WatchConfig",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Save changes into the file in use",
          "hint": "WriteConfig",
          "cards": [
            "Writing config to a file / Overwrite the file in use"
          ]
        },
        {
          "label": "Create the first file only if it is missing",
          "hint": "SafeWriteConfig",
          "cards": [
            "Writing config to a file / Write only if missing ★"
          ]
        },
        {
          "label": "Write to another path, such as a backup",
          "hint": "WriteConfigAs",
          "cards": [
            "Writing config to a file / Write to another path"
          ]
        },
        {
          "label": "Print the config to an io.Writer",
          "hint": "WriteConfigTo",
          "cards": [
            "Writing config to a file / Write to an io.Writer"
          ]
        },
        {
          "label": "Notice that the file changed",
          "hint": "WatchConfig + OnConfigChange",
          "cards": [
            "Watching for file changes / Basic WatchConfig"
          ]
        },
        {
          "label": "Reload config without restarting the server",
          "hint": "OnConfigChange + atomic.Pointer",
          "cards": [
            "Watching for file changes / Safe reload ★"
          ]
        }
      ]
    },
    {
      "label": "Testing",
      "hint": "ReadConfig · Set · t.Setenv · Reset",
      "q": "What do you want to test?",
      "options": [
        {
          "label": "Code that loads config, using text",
          "hint": "SetConfigType + ReadConfig",
          "cards": [
            "Testing / Config from text ★"
          ]
        },
        {
          "label": "A test that needs only a value or two",
          "hint": "viper.New + Set",
          "cards": [
            "Testing / Force values with Set"
          ]
        },
        {
          "label": "Check that env vars override the file",
          "hint": "t.Setenv + AutomaticEnv",
          "cards": [
            "Testing / Env vars in tests ★"
          ]
        },
        {
          "label": "Old code that uses the global instance",
          "hint": "viper.Reset",
          "cards": [
            "Testing / Global instance: Reset"
          ]
        }
      ]
    }
  ]
}
```

## Config and structs used

```yaml
# config.yaml
app:
  name: "toko-api"
  debug: false
server:
  host: "0.0.0.0"
  port: 3000
  read_timeout: "15s"
  allowed_origins: ["https://a.com", "https://b.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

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

In every card, `v` is the instance from `viper.New()`, and the app's env vars use the `TOKO_` prefix.

## Creating a config instance

**What it is for:** the first step in every app that uses Viper: setting up the "instance" that holds all the config.

<div class="versions">

#### Your own instance ★

`viper.New()` creates a new, empty config instance. Every method (`SetConfigFile`, `GetString`, and so on) is called on that instance.

- The instance is not shared with the rest of the program. Pass `v` as a parameter to the functions that need it.
- Each test can create its own instance, so tests don't interfere with each other.

**Use it when:** real applications, especially ones with tests or dependency injection.

**Watch out:** don't call `viper.New()` again in another function and expect the same contents. A new instance is always empty.

```go
v := viper.New()
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
name := v.GetString("app.name") // toko-api
```

#### Global instance

Functions called directly on the package (`viper.GetString`, `viper.SetDefault`) use one built-in global instance, so they can be called from any file without passing anything around.

- The global instance and an instance from `viper.New()` are separate. A value `Set` on the global is not visible in `v`.

**Use it when:** scripts or small CLIs with a single `main`.

**Watch out:** values from one test leak into the next. Call `viper.Reset()` at the start of every test.

```go
viper.SetConfigFile("config.yaml")
err := viper.ReadInConfig()
// toko-api
name := viper.GetString("app.name")
```

#### Instance with options

`viper.NewWithOptions` creates a new instance with extra settings.

- `viper.KeyDelimiter("::")`: change the key separator from a dot to `::`, for keys whose names contain dots (domain names, for example).
- `viper.ExperimentalBindStruct()`: makes `Unmarshal` read env vars for every struct field, even when the key is not in the file or the defaults.

**Use it when:** you actually need one of the above. For most apps, `viper.New()` is enough.

```go
v := viper.NewWithOptions(
	viper.KeyDelimiter("::"),
)
v.Set("hosts::api.example.com", 5)
n := v.GetInt("hosts::api.example.com") // 5
```

</div>

**Recommendation:** `viper.New()` for applications, the global only for small scripts. Details in [What Is Viper & Setup](#viper--pengantar).

## Reading config files

**What it is for:** loading `config.yaml` at startup, searching several folders for the config (laptop vs server), and overriding some values with a local file.

**Input:** `yamlText` = the config contents as text.

<div class="versions">

#### Direct path ★

`SetConfigFile` points at one file, then `ReadInConfig` actually reads its contents into `v`.

- The format is guessed from the extension: `.yaml`, `.yml`, `.json`, `.toml`, `.env`.
- A relative path is resolved from the folder the program runs in (the working directory), not from the folder of the `.go` file.
- If the file is missing, the error is a plain file system error. Check it with `errors.Is(err, fs.ErrNotExist)`.

**Use it when:** the file location is known, for example from a `--config` flag.

**Watch out:** `go test` runs from the package folder, so a `config.yaml` at the project root is not found. If you forget to call `ReadInConfig`, every value is empty and there is no error.

```go
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
// file missing:
// open config.yaml: no such file or
// directory
```

#### Search several folders

`SetConfigName` sets the file name **without** the extension, then `AddConfigPath` adds folders to search.

- Folders are checked in `AddConfigPath` order. The first file found is used.
- In each folder, every supported extension is tried. If `config.json` and `config.yaml` both exist, `config.json` is the one read.
- `$HOME` and other env vars in the path are expanded.
- `ConfigFileUsed()` tells you which file was finally used.

**Use it when:** the file lives in the project folder during development and under `/etc/...` on the server.

```go
v.SetConfigName("config")
v.AddConfigPath(".")
v.AddConfigPath("./config")
v.AddConfigPath("$HOME/.toko-api")
err := v.ReadInConfig()
// absolute path of the file found
used := v.ConfigFileUsed()
// not found: Config File "config" Not Found
// in "[...]"
```

#### Optional file

The "file not found" error is ignored, but other errors (a broken YAML file, for example) still stop the program.

- Search mode (`SetConfigName`) returns an error of type `viper.ConfigFileNotFoundError`. Catch it with `errors.As`.
- Direct path mode (`SetConfigFile`) **never** returns that type. Use `errors.Is(err, fs.ErrNotExist)`.

**Use it when:** in Docker or Kubernetes every value comes from env vars, so the config file really is optional.

```go
v.SetConfigName("config")
v.AddConfigPath(".")
err := v.ReadInConfig()
var notFound viper.ConfigFileNotFoundError
if errors.As(err, &notFound) {
	// carry on with defaults and env vars
	err = nil
}
```

#### Unknown extension

`SetConfigType` forces the file format, because Viper cannot guess it from the file name.

**Use it when:** the file has no extension, or an extension Viper doesn't know (such as `.conf`).

**Watch out:** for ordinary `.yaml`/`.json` files, `SetConfigType` is not needed.

```go
v.SetConfigFile("app.conf")
v.SetConfigType("yaml")
err := v.ReadInConfig()
// without SetConfigType: Unsupported Config
// Type "conf"
```

#### From text or embed

`ReadConfig` reads config from an `io.Reader` instead of a file on disk. Since there is no file name, `SetConfigType` is **required**.

- For a file baked into the program at build time: `//go:embed config.default.yaml`, then `v.ReadConfig(bytes.NewReader(data))`.

**Use it when:** tests, embedded default config, or config from another source (a download, for example).

```go
v.SetConfigType("yaml")
err := v.ReadConfig(
	strings.NewReader(yamlText),
)
// without SetConfigType:
// cannot decode configuration: unable to
// determine config type
```

#### Merge a second file ★

The base file is read with `ReadInConfig`, then a second file is merged in with `MergeInConfig`.

- Keys in the second file override the old values. Keys it doesn't mention stay from the base file, including keys inside nested blocks.
- If the second file is missing, the error is `fs.ErrNotExist`, so it is easy to make optional.

**Use it when:** `config.yaml` is committed to git, and `config.local.yaml` (not committed) holds only laptop-specific values.

**Watch out:** calling `ReadInConfig` twice **replaces** everything. Keys missing from the second file are gone.

```go
v.SetConfigFile("config.yaml")
err := v.ReadInConfig()
v.SetConfigFile("config.local.yaml")
err = v.MergeInConfig()
// local only has database.host:
// database.host from local, database.port
// still from config.yaml
```

#### Merge from text

`MergeConfig` works like `MergeInConfig`, but the source is an `io.Reader`. The format must be set with `SetConfigType`.

**Use it when:** a piece of config arrives as text, for example from a mounted secret or from a test.

```go
v.SetConfigType("yaml")
err := v.MergeConfig(
	strings.NewReader(
		"server:\n  port: 9090\n",
	),
)
```

#### Merge from a map

`MergeConfigMap` merges values from a `map[string]any`. No file format is involved at all.

**Use it when:** values are computed by the program, or come from another source that is already a map.

```go
err := v.MergeConfigMap(map[string]any{
	"database": map[string]any{
		"host": "localhost",
	},
})
```

</div>

**Recommendation:** a direct path for most apps, plus `MergeInConfig` for a local file. Use folder search when the file location differs per environment. Details in [Reading Config Files](#viper--membaca-file).

## Getting values

**What it is for:** reading a single config value in code, such as the server port, the database DSN, or the list of CORS origins.

<div class="versions">

#### Typed getters ★

Pick the method for the type you need: `GetString`, `GetInt`, `GetBool`, `GetFloat64`, and so on. Viper converts the type automatically.

- The text `"3000"` is read by `GetInt` as `3000`. This matters because env vars are always text.
- Keys are case-insensitive: `GetInt("SERVER.PORT")` is the same as `GetInt("server.port")`.

**Use it when:** fetching one value with a known type.

**Watch out:** a missing (or misspelled) key returns the zero value with no error. A value that can't be converted also quietly becomes zero: `"tiga ribu"` → `0`.

```go
// 0.0.0.0
host := v.GetString("server.host")
port := v.GetInt("server.port")    // 3000
debug := v.GetBool("app.debug")    // false
// "" with no error
typo := v.GetString("databse.dsn")
```

#### Durations and sizes

`GetDuration` turns text like `"15s"` or `"1h30m"` into a `time.Duration`. `GetSizeInBytes` turns `"10mb"` into a number of bytes.

**Use it when:** timeouts, intervals, cache TTLs, upload size limits.

**Watch out:** a number without a unit is read as nanoseconds. `"15"` becomes `15ns`, not 15 seconds. Always write the unit.

```go
// 15s
timeout := v.GetDuration(
	"server.read_timeout",
)
// 1h0m0s
life := v.GetDuration(
	"database.conn_max_lifetime",
)
// "10mb" → 10485760
maxBody := v.GetSizeInBytes(
	"server.max_body",
)
```

#### Lists (slices)

`GetStringSlice` reads a YAML list into a `[]string`.

- If the value is plain text, it is split on **spaces**: `"a b c"` → `[a b c]`.
- Text with commas is **not** split: `"a,b"` → one item `["a,b"]`.

**Use it when:** CORS origins, host lists, feature lists.

**Watch out:** lists in env vars are usually comma-separated. `GetStringSlice` doesn't split them, while `Unmarshal` into a `[]string` does split on commas.

```go
origins := v.GetStringSlice(
	"server.allowed_origins",
)
// [https://a.com https://b.com]
// env "https://x.com,https://y.com"
//   → one item
```

#### Get: any type

`Get` returns `any`. You convert the type yourself with a type assertion.

- From YAML: numbers become `int`, lists become `[]interface{}`, blocks become `map[string]interface{}`, and `"15s"` stays a `string`.

**Use it when:** the type really is unknown, for example when debugging or passing a value through as-is.

**Watch out:** values from env vars are always `string`. `v.Get("server.port").(int)` fails if the port comes from `TOKO_SERVER_PORT`. Use `GetInt`.

```go
val := v.Get("server.port")
// 3000 true (from YAML)
port, ok := val.(int)
// from an env var: val is a string, ok =
// false
```

#### One block with Sub ★

`Sub` cuts one config block out into a new Viper instance that contains only that part.

- `db.GetString("dsn")` is the same as `v.GetString("database.dsn")`.
- In Viper v1.21, the instance returned by `Sub` carries over its parent's env settings. So `TOKO_DATABASE_DSN` is still read through `db.GetString("dsn")`.
- If the block doesn't exist, the result is `nil`.

**Use it when:** the same function handles several similar blocks, such as `database.primary` and `database.replica`.

**Watch out:** check for `nil` first. Calling a method on a `nil` instance panics.

```go
// nil if the block doesn't exist
db := v.Sub("database")
dsn := db.GetString("dsn")
conns := db.GetInt("max_open_conns") // 20
```

#### Check whether a key exists

`IsSet` is `true` when the key has a value from **any** source: file, env var, flag, `Set`, or default. `InConfig` is only `true` when the key is written in the config file.

**Use it when:** required keys with no default, such as the database DSN.

**Watch out:** a key with a `SetDefault` is **always** `IsSet`, even if it is in neither the file nor an env var. For required config, validating the struct after `Unmarshal` is more reliable.

```go
ok := v.IsSet("database.dsn")      // true
inFile := v.InConfig("server.port") // true
v.SetDefault("log.level", "info")
// true, from the default
ok = v.IsSet("log.level")
```

#### See everything

`AllKeys` returns the list of all keys, `AllSettings` returns every value as a nested map, and `Debug` prints each layer (override, flag, env, file, default).

**Use it when:** debugging, for example to check that values from the file were really read.

**Watch out:** passwords and secrets get printed too, so don't write this to production logs. Keys that exist only in env vars (with no file entry, default, or `BindEnv`) do **not** show up in `AllKeys`.

```go
// [app.name server.port ...]
keys := v.AllKeys()
// nested map, all sources combined
all := v.AllSettings()
// print every layer to stdout
v.Debug()
```

</div>

**Recommendation:** typed getters for single values, `Sub` for blocks. In larger apps, `Unmarshal` into a struct is safer than calling `Get` all over the place. Details in [Getting Values](#viper--mengambil-nilai).

## Defaults and overrides

**What it is for:** fallback values so the app still runs without a config file, and forcing specific values in tests.

<div class="versions">

#### Default per key ★

`SetDefault` provides a fallback value. It is only used when no other source fills that key.

- A default also makes Viper "know" the key, so the env var for that key is picked up by `Unmarshal` too.
- The list of `SetDefault` calls doubles as documentation of every key the app knows about.

**Use it when:** almost every key that has a safe value, such as port 8080 or a 15-second timeout.

```go
v.SetDefault("server.port", 8080)
v.SetDefault("server.read_timeout", "15s")
v.SetDefault("database.max_open_conns", 10)
```

#### Default for a whole block

`SetDefault` with a map fills several keys inside one block at once. The result is the same as calling `SetDefault` for each key.

**Use it when:** one block has many default values, such as logging settings.

```go
v.SetDefault("log", map[string]any{
	"level":  "info",
	"format": "json",
})
// AllKeys: [log.level log.format]
```

#### Set: force a value

`Set` overrides the value from **every** other source: flags, env vars, file, and defaults. It also survives a later call to `ReadInConfig`.

**Use it when:** tests, or values computed by the program itself.

**Watch out:** once a key is `Set`, env vars and flags can no longer override it. Don't `Set` values that should be configurable from outside, such as the port.

```go
v.Set("app.debug", true)
// true, whatever the file or env var says
debug := v.GetBool("app.debug")
```

</div>

**Recommendation:** `SetDefault` for every key the app knows, `Set` only in tests. Precedence order (verified): `Set` > flag typed by the user > env var > file > `SetDefault` > flag default value. Details in [Defaults, Set & Precedence](#viper--default-precedence).

## Environment variables

**What it is for:** supplying config and secrets through env vars in Docker, Kubernetes, and CI, without changing files.

<div class="versions">

#### AutomaticEnv for every key ★

Every time `Get` is called, Viper also looks for an env var whose name matches the key.

- `SetEnvPrefix("TOKO")`: every env var starts with `TOKO_`. Lowercase (`"toko"`) is uppercased automatically.
- `SetEnvKeyReplacer(...)`: dots become underscores, so `database.host` is looked up as `TOKO_DATABASE_HOST`.
- Env vars are re-read on every `Get`, so changes made while the program runs are visible right away.

**Use it when:** almost every app that runs on a server or in a container.

**Watch out:** without the replacer, Viper looks for `TOKO_DATABASE.HOST` (with a dot), which you can hardly set from a shell. `Unmarshal` only reads env vars for keys it already knows (see the Unmarshal section).

```go
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
// from TOKO_DATABASE_HOST
host := v.GetString("database.host")
```

#### BindEnv with an automatic name

`BindEnv` with one argument links a key to the env var whose name is built from the prefix and the replacer.

- The key is added to `AllKeys`, so `Unmarshal` picks it up too.

**Use it when:** only a few keys may come from env vars, or to make `Unmarshal` read the env var for a specific key.

```go
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
err := v.BindEnv("server.port")
// from TOKO_SERVER_PORT
port := v.GetInt("server.port")
```

#### BindEnv with your own name ★

The second argument is the exact env var name to read. The prefix is **not** added.

**Use it when:** standard env vars from the platform, such as `PORT` from Cloud Run or Heroku, or `DATABASE_URL` from a database service.

**Watch out:** `TOKO_DB_PASSWORD` is not read in this example, only `DB_PASSWORD`.

```go
err := v.BindEnv(
	"database.password",
	"DB_PASSWORD",
)
// from DB_PASSWORD
pass := v.GetString("database.password")
```

#### BindEnv with several names

Given several names, Viper uses the **first** env var in the list that is set.

**Use it when:** one value can arrive under different names in different environments, such as `REDIS_URL` and `REDIS_URI`.

```go
err := v.BindEnv(
	"redis.url",
	"REDIS_URL",
	"REDIS_URI",
)
url := v.GetString("redis.url")
// REDIS_URL set
//   → used; otherwise → REDIS_URI
```

#### Empty env vars

By default, an env var that exists but is empty (`TOKO_LOG_LEVEL=`) is treated as unset, so the value from the file or default still applies. `AllowEmptyEnv(true)` makes the empty string count as a value.

**Use it when:** an empty string is a legitimate value, such as an empty password on a local database.

```go
v.SetDefault("log.level", "info")
// TOKO_LOG_LEVEL= (empty)
level := v.GetString("log.level") // "info"
v.AllowEmptyEnv(true)
level = v.GetString("log.level")  // ""
```

</div>

**Recommendation:** `AutomaticEnv` with a prefix and replacer, plus `BindEnv` with your own name for standard platform env vars. Details in [Environment Variables](#viper--env).

## Unmarshalling into a struct

**What it is for:** loading all config into a struct once at startup, so misspelled names are caught at compile time and types are checked up front.

**Result:** `var cfg Config`.

<div class="versions">

#### Unmarshal everything ★

`Unmarshal` copies every value in `v` (defaults, file, env vars, flags, `Set`) into the struct.

- The tag it reads is `mapstructure:"..."`, not `yaml` or `json`.
- Types are converted automatically: `"15s"` → `time.Duration`, `"20"` → `int`.
- A value that can't be converted produces an **error**, not a silent zero like `GetInt`.

**Use it when:** the main way to read config in an app. Pass the struct around, not `*viper.Viper`.

**Watch out:** `Unmarshal` doesn't read the file. If you forget `ReadInConfig`, the struct is empty and there is no error. Fields with underscores (`max_open_conns`) must have a tag, because they don't match `MaxOpenConns` automatically.

```go
err := v.Unmarshal(&cfg)
// cfg.Server.Port = 3000,
// cfg.Server.ReadTimeout = 15s
// port: "abc" → error:
// 'server.port' cannot parse value as 'int'
```

#### Making env vars come through ★

`Unmarshal` only fills keys that are in `AllKeys()`. Keys that exist **only** in env vars aren't included, so the field stays empty even though `GetString` can read it.

- The most common fix: `SetDefault` that key with an empty value.
- Alternatives: `BindEnv` the key, or `viper.NewWithOptions(viper.ExperimentalBindStruct())`.

**Use it when:** secrets such as passwords or DSNs that are deliberately left out of the file.

```go
// TOKO_DATABASE_DSN is set, the file has no
// database.dsn
v.SetDefault("database.dsn", "")
err := v.Unmarshal(&cfg)
// without SetDefault: GetString has the
// value, cfg.Database.DSN = ""
```

#### Just one block

`UnmarshalKey` fills a struct from a single block, such as `database`.

**Use it when:** a package only needs its own part and shouldn't know about the full `Config` struct.

**Watch out:** `UnmarshalKey` fetches the block through `Get("database")`, and env vars for the keys inside it are **not** included. Test result: `TOKO_DATABASE_DSN` is used by `Unmarshal` but ignored by `UnmarshalKey`.

```go
var db DatabaseConfig
err := v.UnmarshalKey("database", &db)
// db.MaxOpenConns = 20, env var values are
// not included
```

#### Reject unknown keys

`UnmarshalExact` works like `Unmarshal`, but returns an error if the config has a key with no matching struct field.

**Use it when:** you want to catch typos in the config file, such as `databse:` instead of `database:`.

**Watch out:** not a good fit when one config file is shared by several services with different structs. Service A fails because of service B's keys.

```go
err := v.UnmarshalExact(&cfg)
// file has "databse.dsn":
// '' has invalid keys: databse
```

#### Using yaml tags

The decoder option `TagName = "yaml"` makes `Unmarshal` read `yaml:"..."` tags instead of `mapstructure:"..."`.

**Use it when:** your config struct already has `yaml` tags and you don't want to write every tag twice.

**Watch out:** without this option, `yaml` tags are ignored. A field like `Name` is still filled only because its name happens to match, but `MaxOpenConns` with the tag `yaml:"max_open_conns"` stays `0`.

```go
err := v.Unmarshal(&cfg, func(
	dc *mapstructure.DecoderConfig,
) {
	dc.TagName = "yaml"
})
// import
// "github.com/go-viper/mapstructure/v2"
```

#### Extra decode hooks

A decode hook is a function that converts one type to another during unmarshalling, such as text to `time.Time`.

- `ComposeDecodeHookFunc` combines several hooks.
- `viper.DecodeHook(hook)` installs it for one `Unmarshal` call.

**Use it when:** fields of a type that isn't supported out of the box, such as `time.Time` or `net.IP`.

**Watch out:** your own hook **replaces** the built-in hooks. Re-add the duration and slice hooks, or `"15s"` fails with the error `cannot parse value as 'time.Duration'`.

```go
hook := mapstructure.ComposeDecodeHookFunc(
	mapstructure.StringToTimeDurationHookFunc(),
	mapstructure.StringToSliceHookFunc(","),
	mapstructure.StringToTimeHookFunc(
		time.RFC3339,
	),
)
err := v.Unmarshal(
	&cfg,
	viper.DecodeHook(hook),
)
```

</div>

**Recommendation:** `Unmarshal` into a single `Config` struct, with a `SetDefault` for every key (including secrets with an empty default), then validate the struct. Details in [Unmarshalling into Structs](#viper--unmarshal).

## Command-line flags

**What it is for:** changing config for a single run from the command line, such as `./app --port 9000`, without editing the file.

<div class="versions">

#### One flag to one key ★

Flags are registered with `pflag`, parsed with `pflag.Parse()`, then linked to a Viper key with `BindPFlag`.

- `pflag.Lookup("port")` finds a flag by its name.
- The key can be nested (`server.port`) and doesn't have to match the flag name.

**Use it when:** CLIs or apps that need a few flags to override config.

**Watch out:** a flag only wins if the user actually types it. Otherwise the flag's default value sits at the **very bottom** of the order, even below `SetDefault`. If the name in `Lookup` is misspelled, `BindPFlag` returns the error `flag for "server.port" is nil`.

```go
pflag.Int("port", 8080, "HTTP port")
pflag.Parse()
err := v.BindPFlag(
	"server.port",
	pflag.Lookup("port"),
)
// ./app --port 9000
//   → v.GetInt("server.port") = 9000
```

#### All flags at once

`BindPFlags` links every flag in a FlagSet. Each key is exactly the flag name.

**Use it when:** flag names really are the same as flat key names, such as `port` and `log-level`.

**Watch out:** the key becomes `port`, not `server.port`. For nested keys, use `BindPFlag` one at a time.

```go
err := v.BindPFlags(pflag.CommandLine)
port := v.GetInt("port")            // 9000
level := v.GetString("log-level")   // debug
nested := v.GetInt("server.port")   // 0
```

#### With Cobra

Flags on a Cobra command are `pflag` flags too, because `cmd.Flags()` returns a `*pflag.FlagSet`. So you bind them the same way as in the first version.

- The `--config` flag is usually read in `cobra.OnInitialize`, which runs after flags are parsed and before the command runs.

**Use it when:** CLI apps with sub-commands, such as `toko serve` and `toko migrate`.

```go
cmd.Flags().IntP(
	"port",
	"p",
	8080,
	"HTTP port",
)
err := v.BindPFlag(
	"server.port",
	cmd.Flags().Lookup("port"),
)
```

#### Go's standard flags

Flags registered with Go's standard `flag` package (by another library, for example) are first added to `pflag`, then bound.

**Use it when:** a library registers flags through the `flag` package and you want to read their values through Viper.

```go
pflag.CommandLine.AddGoFlagSet(
	flag.CommandLine,
)
pflag.Parse()
err := v.BindPFlags(pflag.CommandLine)
```

</div>

**Recommendation:** `BindPFlag` one at a time to nested keys, and always check the error. Details in [Flags, Writing & Watching Config](#viper--flag-watch).

## Writing config to a file

**What it is for:** an `init` command that creates the initial config file, saving user preferences in a CLI app, or converting config formats (YAML to JSON).

<div class="versions">

#### Overwrite the file in use

`WriteConfig` writes the contents of `v` to the file currently in use (from `SetConfigFile` or from the search), overwriting it.

- What gets written is **all sources combined**: defaults, bound env vars, flags, and `Set`. Not the original file contents.

**Use it when:** saving changed user preferences back to the same file.

**Watch out:** secrets from env vars get written to the file, and comments in the original file are lost. If there is no config file at all, the result is the error `Config File "config" Not Found in "[]"`.

```go
v.Set("app.theme", "dark")
err := v.WriteConfig()
// file contains app.theme, defaults, and
// bound env var values
```

#### Write only if missing ★

`SafeWriteConfig` creates a new config file, but **never** overwrites an existing one.

- Needs `SetConfigName`, `AddConfigPath`, and `SetConfigType`. The file is created in the first folder.
- If the file already exists, the error is of type `viper.ConfigFileAlreadyExistsError`.

**Use it when:** an `init` command that creates the initial config from defaults.

**Watch out:** with only `SetConfigFile`, `SafeWriteConfig` fails with the error `missing configuration for 'configPath'`. For a full path, use `SafeWriteConfigAs(path)`.

```go
v.SetConfigName("config")
v.SetConfigType("yaml")
v.AddConfigPath(".")
err := v.SafeWriteConfig()
// exists: Config File
// "/absolute/path/config.yaml" Already
// Exists
```

#### Write to another path

`WriteConfigAs` writes to a path you choose and overwrites it if it exists. The format follows the target's extension. `SafeWriteConfigAs` is the version that doesn't overwrite.

**Use it when:** making a backup, or converting formats: read `config.yaml`, write `config.json`.

```go
// YAML → JSON
err := v.WriteConfigAs("backup.json")
err = v.SafeWriteConfigAs("backup.json")
// exists: Config File "backup.json" Already
// Exists
```

#### Write to an io.Writer

`WriteConfigTo` writes the config to an `io.Writer`, such as the terminal or a buffer, without touching the disk.

**Use it when:** a `config show` command in a CLI, or checking the combined config while debugging.

**Watch out:** the format is taken from the config file in use. With no file and no `SetConfigType`, the result is the error `Unsupported Config Type ""`.

```go
v.SetConfigType("yaml")
err := v.WriteConfigTo(os.Stdout)
```

</div>

**Recommendation:** `SafeWriteConfig` to create the initial config. Servers usually only read config. Details in [Flags, Writing & Watching Config](#viper--flag-watch).

## Watching for file changes

**What it is for:** changing the log level, feature flags, or rate limits without restarting the app.

<div class="versions">

#### Basic WatchConfig

`OnConfigChange` registers a function that is called every time the file changes. `WatchConfig` starts watching the file. Viper re-reads the file, then calls that function.

- Only the config file is watched. Env var changes are not detected.
- Call `WatchConfig` once the config file is known (`SetConfigFile` or `ReadInConfig`).

**Use it when:** small apps, or just to log that the config changed.

**Watch out:** the re-read happens on another goroutine. Calling `v.GetString` from a handler at the same time is a data race. A single save in an editor can also call the function more than once.

```go
v.OnConfigChange(func(e fsnotify.Event) {
	log.Println("config changed:", e.Name)
})
v.WatchConfig()
```

#### Safe reload ★

Handlers don't read Viper. They read a `Config` struct from an `atomic.Pointer`. Every time the file changes, a new struct is built and swapped in in one step.

- If `Unmarshal` (or validation) fails, the old struct stays in use. A broken config never goes live.

**Use it when:** servers that change config without restarting.

**Watch out:** not every setting can change at runtime. The server port and database DSN still need a restart.

```go
var current atomic.Pointer[Config]
v.OnConfigChange(func(e fsnotify.Event) {
	var next Config
	if err := v.Unmarshal(
		&next,
	); err == nil {
		current.Store(&next)
	}
})
v.WatchConfig()
cfg := current.Load() // in a handler
```

</div>

**Recommendation:** the safe reload pattern with `atomic.Pointer` for servers. Details in [Flags, Writing & Watching Config](#viper--flag-watch).

## .env files

**What it is for:** keeping env vars on your laptop so you don't have to type them every time you run the program.

<div class="versions">

#### Read as a config file

`.env` is read like an ordinary config file. Its keys become lowercase and flat (`database_host`).

- The contents do **not** become real env vars. `os.Getenv("DATABASE_HOST")` stays empty.

**Use it when:** the whole config really is flat, with no nested blocks.

**Watch out:** `database_host` is not the same as `database.host`. Code that reads `v.GetString("database.host")` gets `""`.

```go
v.SetConfigFile(".env")
err := v.ReadInConfig()
// db.local
host := v.GetString("database_host")
empty := v.GetString("database.host") // ""
```

#### Loaded as env vars ★

`godotenv.Load()` loads the contents of `.env` as real env vars, then Viper reads them through `AutomaticEnv`.

- `.env` on a laptop and real env vars on a server are read in exactly the same way.
- `godotenv.Load` doesn't overwrite env vars that already exist, so the real env vars still win.

**Use it when:** almost always. This is usually what you want.

**Watch out:** in production `.env` usually doesn't exist, so the error `open .env: no such file or directory` is deliberately ignored.

```go
// import "github.com/joho/godotenv"
_ = godotenv.Load()
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
```

</div>

**Recommendation:** `godotenv.Load()` + `AutomaticEnv`. Details in [Environment Variables](#viper--env).

## Testing

**What it is for:** testing functions that read config without depending on files on disk or env vars on the machine.

<div class="versions">

#### Config from text ★

Each test creates a new instance and fills it from YAML text. There is no file, so the test doesn't depend on the working directory.

**Use it when:** testing functions that take a `*viper.Viper`, or a config-loading function.

```go
v := viper.New()
v.SetConfigType("yaml")
err := v.ReadConfig(
	strings.NewReader(
		"server:\n  port: 9999\n",
	),
)
port := v.GetInt("server.port") // 9999
```

#### Force values with Set

`Set` fills a single key directly, and beats every other source.

**Use it when:** a test needs only one or two values.

```go
v := viper.New()
v.Set("server.port", 9999)
port := v.GetInt("server.port") // 9999
```

#### Env vars in tests ★

`t.Setenv` sets an env var only while that test runs. When the test finishes, the old value is restored automatically.

**Use it when:** testing that env vars really override values from the file.

**Watch out:** a test that uses `t.Setenv` must not call `t.Parallel()`.

```go
t.Setenv("TOKO_SERVER_PORT", "7777")
v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(
	strings.NewReplacer(".", "_"),
)
v.AutomaticEnv()
port := v.GetInt("server.port") // 7777
```

#### Global instance: Reset

`viper.Reset()` clears the global instance, including defaults, `Set` values, and env settings.

**Use it when:** legacy code uses the global instance and can't be moved to `viper.New()` yet.

**Watch out:** without `Reset`, values from an earlier test linger and test results depend on the order they run in.

```go
viper.Reset()
viper.Set("server.port", 9999)
port := viper.GetInt("server.port") // 9999
```

</div>

**Recommendation:** `viper.New()` per test, filled from text or with `Set`, and `t.Setenv` for env vars. Details in [Usage Patterns, Common Mistakes & Method Summary](#viper--pola-checklist).
