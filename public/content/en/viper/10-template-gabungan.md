This chapter is a **ready-to-use template**: one `config` package that reads **YAML**, **TOML**, **JSON**, and **`.env`** files, then combines them all into **one struct**, `Config`.

If one YAML file and one `.env` file are enough for you, use the shorter Simple Template: YAML + .env chapter.

All code in this chapter was run with Viper v1.21 and godotenv v1.5.1. The output shown is the real output.

## The big picture

Each source fills a different part:

| Source | Contents | Committed to git? |
| --- | --- | --- |
| `configs/app.yaml` | `app`, `server` | yes |
| `configs/database.toml` | `database` (without the password) | yes |
| `configs/redis.json` | `redis` | yes |
| `.env` | secrets: database password, JWT secret | **no** |
| real env vars (server/Docker) | can override any key | no file |

All of these sources are read, and the result is copied into one struct:

```text
configs/app.yaml       ─┐
configs/database.toml  ─┼─ MergeInConfig ───────────┐
configs/redis.json     ─┘                           ├─► v ─► Unmarshal ─► cfg
.env ─ godotenv ─► env var ─ AutomaticEnv ──────────┘
```

```anim
{
  "title": "Every source goes into one Viper, then into one struct",
  "layout": "graph",
  "nodes": [
    {"id": "app", "label": "`configs/app.yaml`"},
    {"id": "dbf", "label": "`configs/database.toml`"},
    {"id": "rd", "label": "`configs/redis.json`"},
    {"id": "envf", "label": "`.env`"},
    {"id": "merge", "label": "`MergeInConfig`"},
    {"id": "ev", "label": "env var"},
    {"id": "v", "label": "`v`"},
    {"id": "um", "label": "`Unmarshal`"},
    {"id": "cfg", "label": "`cfg`", "sub": "`Config`", "kind": "end"}
  ],
  "edges": [
    {"from": "app", "to": "merge"},
    {"from": "dbf", "to": "merge"},
    {"from": "rd", "to": "merge"},
    {"from": "envf", "to": "ev", "label": "`godotenv`"},
    {"from": "merge", "to": "v"},
    {"from": "ev", "to": "v", "label": "`AutomaticEnv`"},
    {"from": "v", "to": "um"},
    {"from": "um", "to": "cfg"}
  ],
  "steps": [
    {"nodes": ["app", "dbf", "rd", "merge"], "edges": ["app>merge", "dbf>merge", "rd>merge"], "text": "Three config files are read and merged with `MergeInConfig`: `app` and `server`, `database` (without the password), and `redis`."},
    {"nodes": ["envf", "ev"], "edges": ["envf>ev"], "token": {"edge": "envf>ev", "label": "secret"}, "text": "`.env` holds the secrets and is not committed; `godotenv` loads it as real environment variables."},
    {"nodes": ["v"], "edges": ["merge>v"], "token": {"edge": "merge>v", "label": "config"}, "text": "The file contents go into `v`."},
    {"nodes": ["v"], "edges": ["ev>v"], "token": {"edge": "ev>v", "label": "env"}, "text": "`AutomaticEnv`: environment variables, including real ones from the server or Docker, may override any key."},
    {"nodes": ["um", "cfg"], "edges": ["v>um", "um>cfg"], "token": {"edge": "um>cfg", "label": "cfg"}, "text": "`Unmarshal` copies every value from `v` into one `Config` struct."}
  ]
}
```

**Note:** in a real project one format is usually enough, for example YAML only. This template is useful when your config files really do come in different formats, for example files from another team or another tool. If you only use one format, just remove the unused files from the `files` list.

## Folder structure

```text
toko-api/
├── configs/
│   ├── app.yaml
│   ├── database.toml
│   └── redis.json
├── config/
│   └── config.go     ← package config: the Load() function
├── .env              ← local secrets, add it to .gitignore
├── go.mod
└── main.go
```

## Setup

```bash
go get github.com/spf13/viper github.com/joho/godotenv
```

- `viper`: reads and merges the config files.
- `godotenv`: loads the contents of `.env` as real environment variables. The reason is explained in the Environment Variables chapter, in the `.env` file section.

## The config files

`configs/app.yaml`:

```yaml
app:
  name: "toko-api"
  env: "development"
server:
  port: 3000
  read_timeout: "15s"
```

`configs/database.toml`:

```toml
[database]
host = "localhost"
port = 3306
user = "root"
name = "toko"
max_open_conns = 20
```

`configs/redis.json`:

```json
{
  "redis": {
    "addr": "localhost:6379",
    "db": 0,
    "ttl": "10m"
  }
}
```

`.env`:

```bash
TOKO_DATABASE_PASSWORD=local-secret
TOKO_JWT_SECRET=local-jwt-secret
```

Note: the database password is **not** in `database.toml`. The password only lives in `.env` (on your laptop) or in a real env var (on the server).

## `config/config.go`

This is the core of the template. Copy it, then adjust the structs and the file list.

```go
package config

import (
	"errors"
	"fmt"
	"io/fs"
	"strings"
	"time"

	"github.com/joho/godotenv"
	"github.com/spf13/viper"
)

type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Server   ServerConfig   `mapstructure:"server"`
	Database DatabaseConfig `mapstructure:"database"`
	Redis    RedisConfig    `mapstructure:"redis"`
	JWT      JWTConfig      `mapstructure:"jwt"`
}

type AppConfig struct {
	Name string `mapstructure:"name"`
	Env  string `mapstructure:"env"`
}

type ServerConfig struct {
	Port        int           `mapstructure:"port"`
	ReadTimeout time.Duration `mapstructure:"read_timeout"`
}

type DatabaseConfig struct {
	Host         string `mapstructure:"host"`
	Port         int    `mapstructure:"port"`
	User         string `mapstructure:"user"`
	Password     string `mapstructure:"password"`
	Name         string `mapstructure:"name"`
	MaxOpenConns int    `mapstructure:"max_open_conns"`
}

type RedisConfig struct {
	Addr string        `mapstructure:"addr"`
	DB   int           `mapstructure:"db"`
	TTL  time.Duration `mapstructure:"ttl"`
}

type JWTConfig struct {
	Secret string `mapstructure:"secret"`
}

func Load() (*Config, error) {
	// 1. .env → real env vars (existing env vars are not overwritten)
	if err := godotenv.Load(); err != nil && !errors.Is(err, fs.ErrNotExist) {
		return nil, fmt.Errorf("read .env: %w", err)
	}

	v := viper.New()

	// 2. defaults + register secret keys so Unmarshal picks them up
	v.SetDefault("server.port", 8080)
	v.SetDefault("database.password", "")
	v.SetDefault("jwt.secret", "")

	// 3. read the YAML, TOML, and JSON files, then merge them into one
	files := []string{
		"configs/app.yaml",
		"configs/database.toml",
		"configs/redis.json",
	}
	for _, f := range files {
		v.SetConfigFile(f)
		if err := v.MergeInConfig(); err != nil {
			return nil, fmt.Errorf("read %s: %w", f, err)
		}
	}

	// 4. env vars override values from the files
	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 5. copy everything into the struct
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}

	// 6. check required values
	if cfg.Database.Password == "" {
		return nil, errors.New("TOKO_DATABASE_PASSWORD is required")
	}
	if cfg.JWT.Secret == "" {
		return nil, errors.New("TOKO_JWT_SECRET is required")
	}

	return &cfg, nil
}
```

## Step by step

```anim
{
  "title": "The order of steps in Load()",
  "layout": "flow",
  "dir": "col",
  "frame": {"label": "MergeInConfig for each file", "from": "app", "to": "rd"},
  "nodes": [
    {"id": "env", "label": "`godotenv.Load()`", "sub": "`.env` → env var"},
    {"id": "def", "label": "`SetDefault`", "sub": "fallback values"},
    {"id": "app", "label": "`app.yaml`"},
    {"id": "db", "label": "`database.toml`"},
    {"id": "rd", "label": "`redis.json`"},
    {"id": "auto", "label": "`AutomaticEnv`", "sub": "env overrides files"},
    {"id": "um", "label": "`Unmarshal`", "sub": "`Config`"},
    {"id": "chk", "label": "check required values"}
  ],
  "edges": [
    {"from": "env", "to": "def"},
    {"from": "def", "to": "app"},
    {"from": "app", "to": "db"},
    {"from": "db", "to": "rd"},
    {"from": "rd", "to": "auto"},
    {"from": "auto", "to": "um"},
    {"from": "um", "to": "chk"}
  ],
  "steps": [
    {"nodes": ["env"], "text": "`godotenv.Load()` reads `.env` and turns each line into a real env var; env vars that already exist are not overwritten."},
    {"nodes": ["def"], "edges": ["env>def"], "text": "`SetDefault` fills in fallback values, and makes Viper \"know\" `database.password` and `jwt.secret`."},
    {"nodes": ["app"], "edges": ["def>app"], "text": "`SetConfigFile` + `MergeInConfig` read `configs/app.yaml` into `v`."},
    {"nodes": ["db"], "edges": ["app>db"], "text": "`database.toml` is merged with what is already there; the earlier file's contents are not lost."},
    {"nodes": ["rd"], "edges": ["db>rd"], "text": "`redis.json` is merged last; between files, the file read later wins."},
    {"nodes": ["auto"], "edges": ["rd>auto"], "text": "`AutomaticEnv`: env vars such as `TOKO_DATABASE_PASSWORD` win over the files, even though it is called after the files are read."},
    {"nodes": ["um"], "edges": ["auto>um"], "token": {"edge": "auto>um", "label": "cfg"}, "text": "`Unmarshal` copies all values into the `Config` struct; the text `\"15s\"` becomes a `time.Duration` automatically."},
    {"nodes": ["chk"], "edges": ["um>chk"], "text": "If a secret is empty, `Load` returns an error, so the app stops right at start with a clear message."}
  ]
}
```

**Step 1: `godotenv.Load()`**

- Reads the `.env` file and turns each line into a real env var. After this, `TOKO_JWT_SECRET` can be read as if it had been set in the terminal.
- If an env var with the same name **already exists** (for example set on the server), godotenv does **not** overwrite it. So a real env var always wins over `.env`.
- If the `.env` file does not exist (usually on a production server), the error is ignored with `errors.Is(err, fs.ErrNotExist)`. Other errors, such as a broken `.env`, are still returned.

**Step 2: `SetDefault`**

- `server.port = 8080` is the fallback value if no other source sets it.
- `database.password` and `jwt.secret` get an empty default `""`. This is **not** a real fallback. Its purpose is to make Viper "know" these two keys. Without it, the env var `TOKO_JWT_SECRET` does not reach the struct during `Unmarshal`, because the key `jwt.secret` is not in any file. The full explanation is in the Environment Variables chapter, in the `AutomaticEnv` + `Unmarshal` gotcha.

**Step 3: `SetConfigFile` + `MergeInConfig` for each file**

- `SetConfigFile(f)`: point to the next file. The format is guessed from the extension (`.yaml`, `.toml`, `.json`), so `SetConfigType` is **not needed**.
- `MergeInConfig()`: read that file, then **merge** it with what is already in `v`. The previous files' contents are kept.
- Do not use `ReadInConfig` here. `ReadInConfig` **replaces** everything, so only the last file would remain.

**Step 4: env vars**

- Same as in the Environment Variables chapter. The key `database.password` is looked up as the env var `TOKO_DATABASE_PASSWORD`.
- The order of the lines in the code does not change the priority. Env vars still win over files, even though `AutomaticEnv()` is called after the files are read.

**Step 5: `Unmarshal`**

- Copies all values from `v` into the `Config` struct. The text values `"15s"` and `"10m"` are converted to `time.Duration` automatically.

**Step 6: check required values**

- If a secret is empty, the app stops right at startup with a clear message. That is better than running and then failing at login because the JWT secret is empty.
- If you have many required fields, use `go-playground/validator` as in the Unmarshalling into Structs chapter.

## `main.go`

```go
package main

import (
	"fmt"

	"toko-api/config"
)

func main() {
	cfg, err := config.Load()
	if err != nil {
		panic(err)
	}

	fmt.Println("app      :", cfg.App.Name, cfg.App.Env)               // from YAML
	fmt.Println("server   :", cfg.Server.Port, cfg.Server.ReadTimeout) // from YAML
	fmt.Println("database :", cfg.Database.Host, cfg.Database.Port,
		cfg.Database.User, cfg.Database.Name, cfg.Database.MaxOpenConns) // from TOML
	fmt.Println("db pass  :", cfg.Database.Password)                       // from .env
	fmt.Println("redis    :", cfg.Redis.Addr, cfg.Redis.DB, cfg.Redis.TTL) // from JSON
	fmt.Println("jwt      :", cfg.JWT.Secret)                              // from .env
}
```

Run it from the project root folder (`toko-api/`):

```bash
go run .
```

Output:

```text
app      : toko-api development
server   : 3000 15s
database : localhost 3306 root toko 20
db pass  : local-secret
redis    : localhost:6379 0 10m0s
jwt      : local-jwt-secret
```

Values from four different sources are now in one struct, `cfg`.

## Real env vars override everything

On a server, values are usually set through env vars. Let's override three values:

```bash
TOKO_SERVER_PORT=9000 TOKO_DATABASE_PASSWORD=from-server TOKO_REDIS_TTL=1h go run .
```

Output:

```text
app      : toko-api development
server   : 9000 15s
database : localhost 3306 root toko 20
db pass  : from-server
redis    : localhost:6379 0 1h0m0s
jwt      : local-jwt-secret
```

- `server.port` from YAML (`3000`) is overridden to `9000`.
- `redis.ttl` from JSON (`10m`) is overridden to `1h`.
- `database.password` from `.env` (`local-secret`) is overridden to `from-server`, because godotenv does not overwrite env vars that already exist.
- `jwt.secret` still comes from `.env`, because it was not set in the terminal.

## Priority order

From strongest to weakest:

```text
real env var  >  .env  >  redis.json  >  database.toml  >  app.yaml  >  SetDefault
```

- **Between files:** the file read **later** wins. The order follows the `files` slice.
- **The choice is made per key.** Test example: if `redis.json` also contains `"server": { "port": 5000 }`, the result is `server : 5000 15s`. The port comes from JSON, but `read_timeout` still comes from YAML.
- **`.env` vs real env vars:** the real env var wins, because godotenv does not overwrite env vars that already exist.

## Test results for other cases

| Situation | Result |
| --- | --- |
| all files present | runs normally, output as above |
| no `.env`, secrets not set either | `panic: TOKO_DATABASE_PASSWORD is required` |
| no `.env`, secrets set through env vars | runs normally (like on a production server) |
| broken `database.toml` | `panic: read configs/database.toml: While parsing config: toml: incomplete number` |
| missing `redis.json` | `panic: read configs/redis.json: open configs/redis.json: no such file or directory` |

The error messages name the file, so you can see right away which file has the problem.

## Variation: a file that may be missing

In the template above, every config file is **required**. If a file is optional, for example `configs/local.yaml` for your laptop only, skip the "file not found" error for that file only:

```go
v.SetConfigFile("configs/local.yaml")
if err := v.MergeInConfig(); err != nil && !errors.Is(err, fs.ErrNotExist) {
	return nil, fmt.Errorf("read configs/local.yaml: %w", err)
}
```

## Gotchas

- **Relative paths start from the working directory**, not from where the `.go` file is. Run `go run .` from the project root. In `go test`, the working directory is the package folder, so `configs/app.yaml` is not found. For tests, use `t.Setenv` and files in `testdata/`, as in the Usage Patterns chapter.
- **Don't read `.env` with `SetConfigFile(".env")` + `MergeInConfig`.** Its keys become flat (`toko_database_password`), not `database.password`, so they never reach the struct. Use `godotenv.Load()` as in the template.
- **Every secret that only lives in an env var needs `SetDefault` (or `BindEnv`).** If you add a new secret, for example `TOKO_SMTP_PASSWORD`, also add `v.SetDefault("smtp.password", "")`.
- **Don't commit `.env`.** Add it to `.gitignore`, then commit a `.env.example` that lists only the variable names, without real values.
- **Don't print the whole `cfg` struct to the log.** The password and JWT secret would be printed too. The output in `main.go` above is just for the example.
