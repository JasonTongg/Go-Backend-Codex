This is the **simplest** version of the config template: just **one YAML file** and **one `.env` file**, with no `SetDefault`. It fits most API projects.

If your config comes from many files in different formats (YAML, TOML, JSON), see the Template: Combining YAML, TOML, JSON & .env chapter.

All code in this chapter was run with Viper v1.21 and godotenv v1.5.1. The output shown is the real output.

## Who holds what

| File | Contents | Committed to git? |
| --- | --- | --- |
| `config.yaml` | all normal settings: app name, port, database host | yes |
| `.env` | secrets only: database password, JWT secret | **no** |

## Folder structure

```text
toko-api/
├── config/
│   └── config.go   ← the Load() function
├── config.yaml
├── .env            ← add it to .gitignore
├── go.mod
└── main.go
```

## Setup

```bash
go get github.com/spf13/viper github.com/joho/godotenv
```

## `config.yaml`

```yaml
app:
  name: "toko-api"
  port: 3000

database:
  host: "localhost"
  port: 3306
  user: "root"
  password: "" # filled from .env
  name: "toko"

jwt:
  secret: "" # filled from .env
```

**Important:** `password` and `secret` are still written here, but **with empty values**. The real values live in `.env`. Why write them at all? See "Why are the secret keys still in the YAML?" below.

## `.env`

```bash
DATABASE_PASSWORD=local-secret
JWT_SECRET=local-jwt-secret
```

The env var name comes from the YAML key: dots become `_`, then everything is uppercased.

| YAML key | Env var name |
| --- | --- |
| `database.password` | `DATABASE_PASSWORD` |
| `jwt.secret` | `JWT_SECRET` |
| `app.port` | `APP_PORT` |

## `config/config.go`

```go
package config

import (
	"fmt"
	"strings"

	"github.com/joho/godotenv"
	"github.com/spf13/viper"
)

type Config struct {
	App      AppConfig      `mapstructure:"app"`
	Database DatabaseConfig `mapstructure:"database"`
	JWT      JWTConfig      `mapstructure:"jwt"`
}

type AppConfig struct {
	Name string `mapstructure:"name"`
	Port int    `mapstructure:"port"`
}

type DatabaseConfig struct {
	Host     string `mapstructure:"host"`
	Port     int    `mapstructure:"port"`
	User     string `mapstructure:"user"`
	Password string `mapstructure:"password"`
	Name     string `mapstructure:"name"`
}

type JWTConfig struct {
	Secret string `mapstructure:"secret"`
}

func Load() (*Config, error) {
	// 1. turn the contents of .env into env vars (skipped if there is no .env file)
	_ = godotenv.Load()

	// 2. read config.yaml
	v := viper.New()
	v.SetConfigFile("config.yaml")
	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config.yaml: %w", err)
	}

	// 3. env vars override values from yaml: database.password → DATABASE_PASSWORD
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 4. copy everything into the struct
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	return &cfg, nil
}
```

The four steps in `Load()`:

1. **`godotenv.Load()`**: turns the contents of `.env` into real env vars. If there is no `.env` file (for example on a server), this step is skipped. Env vars that already exist are not overwritten.
2. **`SetConfigFile` + `ReadInConfig`**: reads `config.yaml`. If the file is missing or broken, `Load` returns an error.
3. **`SetEnvKeyReplacer` + `AutomaticEnv`**: every key is also looked up in the env vars. The replacer turns `database.password` into `DATABASE_PASSWORD`. If that env var exists, its value **overrides** the value from the YAML.
4. **`Unmarshal`**: copies all values into the `Config` struct. The `mapstructure` tags say which key goes into which field.

```anim
{
  "title": "The four steps in Load()",
  "layout": "flow",
  "nodes": [
    {"id": "env", "label": "`godotenv.Load()`", "sub": "`.env` → env var"},
    {"id": "yaml", "label": "`ReadInConfig`", "sub": "`config.yaml`"},
    {"id": "auto", "label": "`AutomaticEnv`", "sub": "env overrides YAML"},
    {"id": "um", "label": "`Unmarshal`", "sub": "`Config`"}
  ],
  "edges": [
    {"from": "env", "to": "yaml"},
    {"from": "yaml", "to": "auto"},
    {"from": "auto", "to": "um"}
  ],
  "steps": [
    {"nodes": ["env"], "text": "`godotenv.Load()`: the contents of `.env` become real env vars; env vars that already exist are not overwritten."},
    {"nodes": ["env"], "text": "If there is no `.env` file (for example on a server), this step is skipped."},
    {"nodes": ["yaml"], "edges": ["env>yaml"], "text": "`SetConfigFile` + `ReadInConfig` read `config.yaml`; if the file is missing or broken, `Load` returns an error."},
    {"nodes": ["auto"], "edges": ["yaml>auto"], "text": "`AutomaticEnv`: every key is also looked up as an env var, for example `database.password` becomes `DATABASE_PASSWORD`."},
    {"nodes": ["auto"], "text": "If the env var exists, its value overrides the YAML value."},
    {"nodes": ["um"], "edges": ["auto>um"], "token": {"edge": "auto>um", "label": "cfg"}, "text": "`Unmarshal` copies all values into the `Config` struct, following the `mapstructure` tags."}
  ]
}
```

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

	fmt.Println("app      :", cfg.App.Name, cfg.App.Port)
	fmt.Println("database :", cfg.Database.Host, cfg.Database.Port, cfg.Database.User, cfg.Database.Name)
	fmt.Println("db pass  :", cfg.Database.Password)
	fmt.Println("jwt      :", cfg.JWT.Secret)
}
```

Run it from the project root folder:

```bash
go run .
```

Output:

```text
app      : toko-api 3000
database : localhost 3306 root toko
db pass  : local-secret
jwt      : local-jwt-secret
```

`db pass` and `jwt` come from `.env`. Everything else comes from `config.yaml`.

## Real env vars override the YAML and `.env`

On a server, values are usually set through env vars:

```bash
APP_PORT=9000 DATABASE_PASSWORD=from-server go run .
```

Output:

```text
app      : toko-api 9000
database : localhost 3306 root toko
db pass  : from-server
jwt      : local-jwt-secret
```

- `app.port` from the YAML (`3000`) is overridden to `9000`.
- `database.password` from `.env` is overridden to `from-server`, because godotenv does not overwrite env vars that already exist.

The priority order:

```text
real env var  >  .env  >  config.yaml
```

## Why are the secret keys still in the YAML?

Since there is no `SetDefault`, Viper only "knows" the keys that are in `config.yaml`. During `Unmarshal`, env vars are only read for keys Viper knows.

Test result when the `password: ""` line and the `jwt` block are **removed** from the YAML, while `.env` still has the values:

```text
db pass  :
jwt      :
```

Both are empty, **with no error**. So the rule is: **every key you want to fill from `.env` must still be written in the YAML**, even if its value is `""`. As a bonus, `config.yaml` becomes a complete list of every setting the app uses.

## Test results for other cases

| Situation | Result |
| --- | --- |
| all files present | runs normally, output as above |
| no `.env` | runs, but `db pass` and `jwt` are empty |
| secret keys not written in the YAML | runs, but `db pass` and `jwt` are empty |
| no `config.yaml` | `panic: read config.yaml: open config.yaml: no such file or directory` |

## Gotchas

- **An empty secret is not treated as an error.** See the second and third rows of the table above. If you want the app to stop when a secret is empty, add a check after `Unmarshal`, for example `if cfg.JWT.Secret == "" { return nil, errors.New("JWT_SECRET is required") }`.
- **Run it from the project root.** `config.yaml` is looked up from the working directory, not from the folder of the `.go` file.
- **The tag is `mapstructure`, not `yaml`.** Viper ignores `yaml:"..."` tags.
- **Don't commit `.env`.** Add it to `.gitignore`, then commit a `.env.example` that lists only the variable names.
- **Without a prefix, env var names can clash** with system env vars. For example, a key `user` would be read from the operating system's `USER` env var. If you have a key like that, add `v.SetEnvPrefix("TOKO")`, then write the env vars with a `TOKO_` prefix, for example `TOKO_DATABASE_PASSWORD`.
