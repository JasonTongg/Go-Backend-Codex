Before you can get any values, Viper must know **which config file** to read. There are two ways:

1. **Give the full path**, for example `config.yaml`. Viper opens that file directly.
2. **Give a file name and a list of folders**. Viper searches for it one folder at a time.

## Option 1: full path with `SetConfigFile`

Use this when you know exactly where the config file is.

```go
v := viper.New()
v.SetConfigFile("config.yaml")          // or "./config/app.json", "/etc/myapp/config.toml"

if err := v.ReadInConfig(); err != nil {
	return fmt.Errorf("read config: %w", err)
}
```

Things to know:

- **The format is guessed from the extension.** `.yaml` is read as YAML, `.json` as JSON, and so on. If the file name has no known extension, add `v.SetConfigType("yaml")`.
- **No searching.** Viper only opens that file. If the file does not exist, the error is a plain file system error. Check it with `errors.Is(err, fs.ErrNotExist)`.
- **Relative paths start from the working directory.** The working directory is the folder you run the command from, **not** the folder where the `.go` file lives.

### Do you need `SetConfigType`?

Usually **no**. If the file is named `config.yaml`, `SetConfigFile` followed by `ReadInConfig` is enough. `SetConfigType` is only needed when Viper cannot guess the format from the file name.

Test results with Viper v1.21:

| File | `SetConfigType`? | Result |
| --- | --- | --- |
| `config.yaml`, `config.yml`, `config.json` | no | read OK |
| `.env` | no | read OK |
| `config` (no extension) | no | error `Unsupported Config Type ""` |
| `config` (no extension) | `SetConfigType("yaml")` | read OK |
| `app.conf` (unknown extension) | no | error `Unsupported Config Type "conf"` |
| `app.conf` | `SetConfigType("yaml")` | read OK |

Examples of the items in the table above:

```go
// known extension: SetConfigFile is enough, no SetConfigType
v.SetConfigFile("config.yml") // the same for "config.json" and ".env"
err := v.ReadInConfig()       // read OK

// unknown extension (.conf): the format must be given
v.SetConfigFile("app.conf")
v.SetConfigType("yaml")
err = v.ReadInConfig() // read as YAML
```

So `SetConfigType` is only used in three cases:

1. The file has no extension.
2. Viper does not know the extension, for example `.conf`.
3. The config is read from text or `[]byte`, not from a file. See the `io.Reader` section below.

**Gotcha:** you run `go run .` from the project root, and `config.yaml` is in the root. Fine. But `go test` runs tests from the package folder (for example `internal/config/`). There is no `config.yaml` there, so the test fails because the file is not found.

## Option 2: search by name with `SetConfigName` + `AddConfigPath`

Use this when the config file can be in several places. For example: in the project folder during development, but in `/etc/toko-api/` on the server.

```go
v := viper.New()
v.SetConfigName("config")          // file name WITHOUT extension
v.SetConfigType("yaml")            // optional if the file has an extension
v.AddConfigPath(".")               // searched in order
v.AddConfigPath("./config")
v.AddConfigPath("$HOME/.toko-api") // $HOME and other env vars are expanded
v.AddConfigPath("/etc/toko-api/")

if err := v.ReadInConfig(); err != nil {
	var notFound viper.ConfigFileNotFoundError
	if errors.As(err, &notFound) {
		// file not found in any folder: you can continue with defaults and env vars
	} else {
		return fmt.Errorf("invalid config: %w", err) // file exists but its content is wrong
	}
}

fmt.Println("config used:", v.ConfigFileUsed())
```

How Viper searches:

1. Folders are checked in `AddConfigPath` order. In this example: `.` first, then `./config`, and so on.
2. In each folder, Viper tries every supported extension: `config.json`, `config.toml`, `config.yaml`, and others.
3. The **first** file found is used. The search stops.

```anim
{
  "title": "Viper looks for the config file in each folder, in order",
  "layout": "flow",
  "nodes": [
    {"id": "a", "label": "`.`"},
    {"id": "b", "label": "`./config`"},
    {"id": "c", "label": "`$HOME/.toko-api`"},
    {"id": "d", "label": "`/etc/toko-api/`"}
  ],
  "edges": [
    {"from": "a", "to": "b"},
    {"from": "b", "to": "c"},
    {"from": "c", "to": "d"}
  ],
  "steps": [
    {"nodes": ["a"], "text": "Folders are checked in the order of `AddConfigPath`, starting with `.`."},
    {"nodes": ["a"], "text": "In each folder, Viper tries every supported extension: `config.json`, `config.toml`, `config.yaml`, and others."},
    {"nodes": ["b"], "edges": ["a>b"], "text": "If nothing is found, it moves on to `./config`, and so on."},
    {"nodes": ["c"], "edges": ["b>c"], "text": "`$HOME` in the path is replaced with the value of that env var."},
    {"nodes": ["d"], "edges": ["c>d"], "text": "The first file found is used, and the search stops."},
    {"nodes": ["a", "b", "c", "d"], "text": "If the file is in no folder at all, the result is `ConfigFileNotFoundError`; the app may go on with defaults and env vars."}
  ]
}
```

`$HOME` in a path is replaced with the value of that env var (for example `/home/jason`). This works for other env vars too.

How to read the error:

- **`ConfigFileNotFoundError`**: the file is not in any folder. This is often fine. The app can continue with default values and env vars.
- **Any other error**: the file was found, but its content is wrong (for example broken YAML). This should stop the app.

**Important:** `ConfigFileNotFoundError` appears **only** with option 2. With `SetConfigFile` (option 1), a missing file produces a plain file system error.

**Gotcha:** don't keep both `config.json` and `config.yaml` in the same folder. Which one is read depends on the order in which Viper tries extensions, so the result is confusing.

Method summary:

| Method | Purpose |
| --- | --- |
| `SetConfigFile(path)` | use this file, no search |
| `SetConfigName(name)` | file name without extension to search for |
| `AddConfigPath(dir)` | add a search folder, can be called many times |
| `SetConfigType(ext)` | force the format: `"yaml"`, `"json"`, `"toml"`, `"env"` |
| `ReadInConfig()` | read the file and **replace** all previous config |
| `MergeInConfig()` | read the file and **merge** it with the existing config |
| `ConfigFileUsed()` | path of the file that was actually used |

## Reading from an `io.Reader`, string, or `[]byte`

Config doesn't have to come from a file on disk. It can also come from text inside the code. This is useful for tests, for files that are packed into the program at build time (*embed*), or for config from other sources.

Since there is no file name, Viper cannot guess the format. So `SetConfigType` is **required**.

```go
const yamlConfig = `
server:
  port: 9090
`

v := viper.New()
v.SetConfigType("yaml")
if err := v.ReadConfig(strings.NewReader(yamlConfig)); err != nil {
	return err
}
v.GetInt("server.port") // 9090
```

With `embed`, the content of `config.default.yaml` is packed into the program at build time, so the file doesn't need to be shipped to the server:

```go
//go:embed config.default.yaml
var defaultConfig []byte

v.SetConfigType("yaml")
v.ReadConfig(bytes.NewReader(defaultConfig))
```

## Combining several files (layering)

Sometimes you want one base file, plus a second file that changes only a few things. For example:

- `config.yaml`: all base values, committed to git.
- `config.local.yaml`: only a few values specific to your laptop (for example the local database password), not committed.

```go
v := viper.New()

v.SetConfigFile("config.yaml")
if err := v.ReadInConfig(); err != nil { // base
	return err
}

v.SetConfigFile("config.local.yaml")
if err := v.MergeInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
	return err // local file is optional
}

// MergeConfig: merge from a reader, e.g. YAML text
v.SetConfigType("yaml") // a reader's format must be given
v.MergeConfig(strings.NewReader("server:\n  port: 9090\n"))

// MergeConfigMap: merge from a map, no file format needed
v.MergeConfigMap(map[string]any{
	"database": map[string]any{"host": "localhost"},
})
```

The difference between the two methods:

- `ReadInConfig` **replaces** all config.
- `MergeInConfig` **merges**. Keys in the second file overwrite the old values. Keys not mentioned in the second file keep the values from the first file. This also works for nested keys.

Example: the base file has `database.host` and `database.port`. The local file has only `database.host`. The result: `database.host` comes from the local file, `database.port` stays from the base file.

```anim
{
  "title": "MergeInConfig overrides the keys it names, the rest stay",
  "layout": "flow",
  "nodes": [
    {"id": "base", "label": "`config.yaml`", "sub": "`host`, `port`"},
    {"id": "v", "label": "`v`"},
    {"id": "local", "label": "`config.local.yaml`", "sub": "`host`"}
  ],
  "edges": [
    {"from": "base", "to": "v", "label": "`ReadInConfig`"},
    {"from": "local", "to": "v", "label": "`MergeInConfig`"}
  ],
  "steps": [
    {"nodes": ["base", "v"], "edges": ["base>v"], "token": {"edge": "base>v", "label": "host, port"}, "text": "`ReadInConfig` reads the base file: `database.host` and `database.port` go into `v`."},
    {"nodes": ["local"], "text": "`config.local.yaml` has only `database.host`."},
    {"nodes": ["v"], "edges": ["local>v"], "token": {"edge": "local>v", "label": "host"}, "text": "`MergeInConfig` merges: `database.host` from the local file overrides the old value."},
    {"nodes": ["v"], "text": "`database.port` is not in the second file, so it stays from the base file."},
    {"nodes": ["base"], "text": "Unlike `ReadInConfig`, which replaces the whole config."}
  ]
}
```

| Method | Source | Effect |
| --- | --- | --- |
| `MergeInConfig()` | file from `SetConfigFile`/search | merge |
| `MergeConfig(r io.Reader)` | reader | merge |
| `MergeConfigMap(m map[string]any)` | map | merge |

## The same config in each format

The config below is the same in every format, only the way it is written is different. The Go code to read it is also the same.

```yaml
# config.yaml
server:
  host: "0.0.0.0"
  port: 3000
  allowed_origins: ["https://a.com", "https://b.com"]
database:
  dsn: "root:secret@tcp(localhost:3306)/toko"
  max_open_conns: 20
  conn_max_lifetime: "1h"
```

```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 3000,
    "allowed_origins": ["https://a.com", "https://b.com"]
  },
  "database": {
    "dsn": "root:secret@tcp(localhost:3306)/toko",
    "max_open_conns": 20,
    "conn_max_lifetime": "1h"
  }
}
```

```toml
[server]
host = "0.0.0.0"
port = 3000
allowed_origins = ["https://a.com", "https://b.com"]

[database]
dsn = "root:secret@tcp(localhost:3306)/toko"
max_open_conns = 20
conn_max_lifetime = "1h"
```

```bash
# .env: no nesting, keys are written flat
SERVER_HOST=0.0.0.0
SERVER_PORT=3000
DATABASE_DSN=root:secret@tcp(localhost:3306)/toko
```

Notes about `.env`:

- A `.env` file is read like a normal config file: `SetConfigFile(".env")`.
- Its keys become lowercase, and they are not nested. So you read `v.GetString("server_port")`, not `server.port`.
- **Gotcha:** reading a `.env` file with Viper does **not** turn it into real environment variables. The explanation is in the Environment Variables chapter.

## YAML pitfalls

- **Booleans:** write `true` or `false`. Viper v1.21 uses YAML v3, and in YAML v3 `enabled: yes` is read as the text `"yes"`, not a boolean. As a result `GetBool("enabled")` returns `false`, because the text `"yes"` cannot be turned into a boolean.
- **Numbers with a leading zero:** are read as octal numbers (base 8). `zip: 0123` becomes `83`. Write postal codes, phone numbers, and PINs as strings with quotes: `"0123"`.
- **Indentation:** must use spaces, not tabs.
