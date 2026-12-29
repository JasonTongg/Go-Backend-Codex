**Config** (configuration) means the app settings that are not written directly in the code. For example: the server port, the database address, passwords, debug mode. These settings are often different on your laptop, on a test server, and on the production server. That is why the values live outside the code, for example in a `config.yaml` file or in environment variables.

**Viper** (`github.com/spf13/viper`) is a Go library for reading that config. Viper can take values from many places at once:

- files (YAML, JSON, TOML, `.env`)
- environment variables
- command-line flags
- default values written in code
- key/value stores such as etcd or Consul

All those sources are merged, and you just call one function, for example `GetString("database.host")`. You don't need to care where the value came from.

**Usually used for:**

- reading `config.yaml` or `.env`
- overriding values with env vars when the app runs in Docker or Kubernetes
- reading CLI flags (often together with Cobra)
- loading all config into a struct

## Install

```bash
go get github.com/spf13/viper@latest
```

These notes use Viper **v1.21**. Since v1.20 there have been several major changes. The list is at the bottom of this page.

## Shortest example

Say you have a config file like this:

```yaml
# config.yaml
app:
  name: "toko-api"
server:
  port: 3000
database:
  host: "localhost"
  port: 3306
```

The code to read it:

```go
package main

import (
	"fmt"

	"github.com/spf13/viper"
)

func main() {
	v := viper.New()
	v.SetConfigFile("config.yaml")

	if err := v.ReadInConfig(); err != nil {
		panic(err)
	}

	fmt.Println(v.GetString("app.name"))      // toko-api
	fmt.Println(v.GetInt("server.port"))      // 3000
	fmt.Println(v.GetString("database.host")) // localhost
}
```

The flow has 3 steps:

1. `viper.New()` creates a new config "container".
2. `SetConfigFile` says which file to read, then `ReadInConfig` actually reads it.
3. `GetString`, `GetInt`, and friends get the values.

```anim
{
  "title": "config.yaml is read into v, then its values are fetched",
  "layout": "flow",
  "nodes": [
    {"id": "file", "label": "`config.yaml`", "sub": "on disk"},
    {"id": "rc", "label": "`ReadInConfig()`"},
    {"id": "v", "label": "`v`", "sub": "config container"},
    {"id": "get", "label": "get values", "sub": "`GetString`, `GetInt`"}
  ],
  "edges": [
    {"from": "file", "to": "rc"},
    {"from": "rc", "to": "v"},
    {"from": "v", "to": "get"}
  ],
  "steps": [
    {"nodes": ["v"], "text": "`viper.New()` creates a new config \"container\", `v`."},
    {"nodes": ["file"], "text": "`SetConfigFile(\"config.yaml\")` only says the file name; nothing has been read yet."},
    {"nodes": ["rc"], "edges": ["file>rc"], "token": {"edge": "file>rc", "label": "config.yaml"}, "text": "`ReadInConfig()` opens `config.yaml` from disk and reads its content by format (YAML, JSON, and others)."},
    {"nodes": ["v"], "edges": ["rc>v"], "token": {"edge": "rc>v", "label": "values"}, "text": "All the values are stored inside `v`."},
    {"nodes": ["get"], "edges": ["v>get"], "token": {"edge": "v>get", "label": "toko-api"}, "text": "`v.GetString(\"app.name\")` gets the value, `toko-api`; nested keys are read with a dot."},
    {"nodes": ["rc"], "text": "If `ReadInConfig` is not called, there is no error, but every value is empty: `app.name=\"\"`, `server.port=0`."}
  ]
}
```

In the YAML, `host` sits **inside** `database`. Keys like this (*nested* keys) are read with a dot: `database.host`.

### What are `ReadInConfig` and `panic(err)` for?

```go
if err := v.ReadInConfig(); err != nil {
	panic(err)
}
```

`SetConfigFile("config.yaml")` **only tells Viper** the file name. Nothing has been read yet. `ReadInConfig()` is what actually:

1. opens `config.yaml` from disk,
2. reads its contents according to the format (YAML, JSON, and so on),
3. stores all the values inside `v`.

Only after that do `GetString`, `GetInt`, and friends have anything to return. Test results:

| Situation | Result |
| --- | --- |
| `ReadInConfig` is **not** called | `app.name=""`, `server.port=0`. No error, but every value is empty |
| `ReadInConfig` is called | `app.name="toko-api"`, `server.port=3000` |
| the file does not exist | error: `open tidakada.yaml: no such file or directory` |
| the YAML is mistyped | error: `While parsing config: yaml: line 2: found unexpected end of stream` |

The first row is the most dangerous: if you forget to call `ReadInConfig`, the program **keeps running** with empty values. For example, the port becomes `0` and the database address becomes `""`, and the error only shows up later somewhere confusing.

**Why `panic(err)`?** If the config file is missing or broken, the app does not know which database to connect to or which port to run on. It is better for the program to stop right at startup with a clear message than to run with empty config. `panic` here means "stop right now, something is wrong with the setup".

You can replace `panic` with something else that also stops the program, such as `log.Fatalf("failed to read config: %v", err)`. Inside a function that returns an error, it is cleaner to `return err` and let `main` decide to stop.

Sometimes the config file is **allowed to be missing**, for example in Docker where every value comes from environment variables. In that case the "file not found" error is ignored, but other errors still stop the program. How to do that is covered in the Reading Config Files chapter.

## Global instance vs `viper.New()`

An **instance** is one config "container". Viper ships with one built-in container that is global, meaning it can be used from any file. All functions called straight on the package, such as `viper.GetString` and `viper.SetDefault`, use this global container.

You can also create your own container with `viper.New()`. The difference:

```go
// 1. Global instance: handy for small programs
viper.SetConfigFile("config.yaml")
viper.ReadInConfig()
viper.GetString("app.name")

// 2. Your own instance: easier to test and no global state
v := viper.New()
v.SetConfigFile("config.yaml")
v.ReadInConfig()
v.GetString("app.name")
```

| | `viper.X()` (global) | `v := viper.New()` |
| --- | --- | --- |
| Usage | can be called from anywhere | must be passed as a parameter to the functions that need it |
| Testing | one test can disturb another, so you need `viper.Reset()` | each test has its own container, no interference |
| Good for | scripts and small CLIs | applications, and use with dependency injection |

Method names on your own container are exactly the same as the global functions (`v.GetString` vs `viper.GetString`). So every example in these notes works for both. If you need extra settings when creating the container, use `viper.NewWithOptions(...)`.

**In short:** small programs can use the global one. Real applications are better off with `viper.New()`.

## Config sources and their priority order

What if one key exists in several places at once? For example, the port is written in the file **and** in an env var. Viper has a priority order. It uses the source that is **highest** in this table:

| Priority | Source | Set with |
| --- | --- | --- |
| 1 (highest) | override in code | `v.Set(key, value)` |
| 2 | CLI flag | `v.BindPFlag` / `v.BindPFlags` |
| 3 | environment variable | `v.AutomaticEnv()` / `v.BindEnv` |
| 4 | config file | `v.ReadInConfig()` |
| 5 | key/value store | `v.AddRemoteProvider` + `v.ReadRemoteConfig()` |
| 6 (lowest) | default value | `v.SetDefault(key, value)` |

Example: in `config.yaml`, `server.port` is `3000`. But there is an env var `SERVER_PORT=8080` that has been connected (*bound*) to Viper. Env vars rank above the file, so `GetInt("server.port")` returns `8080`.

The full explanation is in the Defaults, Set & Precedence chapter.

## Supported file formats

| Format | Extension | Built in? |
| --- | --- | --- |
| YAML | `.yaml`, `.yml` | yes |
| JSON | `.json` | yes |
| TOML | `.toml` | yes |
| dotenv | `.env` | yes |
| HCL, INI, Java properties | `.hcl`, `.ini`, `.properties` | no, since v1.20 they must be registered from `github.com/go-viper/encoding` |

"Built in" means it works right away without installing anything else.

## Uppercase and lowercase in keys are treated the same

Viper stores all keys in lowercase. So `GetString("Database.Host")` and `GetString("database.host")` give the same result.

**Gotcha:** if a config file has two keys that differ only in case (for example `Port` and `port`), they are treated as the same key, and one will overwrite the other.

## Important changes in v1.20+

This section matters if you read old tutorials or upgrade an old project.

- The `mapstructure` package moved to `github.com/go-viper/mapstructure/v2`. If your code imports `github.com/mitchellh/mapstructure` for `Unmarshal` options, change the import.
- HCL, INI, and Java properties were removed from core Viper (see the table above).
- Remote providers (etcd, Consul, Firestore, NATS) moved to the separate package `github.com/spf13/viper/remote`. This package is imported with `_` (an import that only "registers" a feature, without calling it directly).
- There are new APIs for finding config files (`viper.WithFinder`) and for encoding (`viper.WithCodecRegistry`).
