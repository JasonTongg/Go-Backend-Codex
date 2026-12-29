This chapter covers three extra features:

1. **CLI flags**: setting config from the command line, for example `./app --port 9000`.
2. **Writing config to a file**: saving config back to disk.
3. **Watching the config file**: reloading config automatically when the file is edited, without a restart.

## Flags with `pflag`

A **flag** is an option you type when running a program, for example `--port 9000`. It lets you change config for one run, without editing a file.

Viper uses the `github.com/spf13/pflag` library, **not** Go's built-in `flag` package. `pflag` uses the style common on Linux (POSIX style): `--port 8080` for the long name, `-p 8080` for the short name.

```go
import (
	"github.com/spf13/pflag"
	"github.com/spf13/viper"
)

func main() {
	pflag.Int("port", 8080, "HTTP port")
	pflag.String("log-level", "info", "log level")
	pflag.Parse()

	v := viper.New()

	// all flags at once: key = flag name
	v.BindPFlags(pflag.CommandLine)
	v.GetInt("port")
	v.GetString("log-level")

	// or one by one to nested keys
	v.BindPFlag("server.port", pflag.Lookup("port"))
	v.BindPFlag("log.level", pflag.Lookup("log-level"))
	v.GetInt("server.port")
}
```

The flow:

1. **Register the flags** with `pflag.Int`, `pflag.String`, and so on. You give a name, a default value, and a description.
2. **Read the command line** with `pflag.Parse()`.
3. **Connect them to Viper**. There are two ways:
   - `BindPFlags(pflag.CommandLine)`: all flags at once. The key name is the flag name, so `port`, not `server.port`.
   - `BindPFlag("server.port", pflag.Lookup("port"))`: one flag to a key of your choice. Good for nested keys.

```anim
{
  "title": "The --port flag from the command line to v.GetInt",
  "layout": "flow",
  "nodes": [
    {"id": "reg", "label": "`pflag.Int`", "sub": "register"},
    {"id": "parse", "label": "`pflag.Parse()`", "sub": "read the command line"},
    {"id": "bind", "label": "`BindPFlag`", "sub": "`server.port`"},
    {"id": "get", "label": "`v.GetInt`"}
  ],
  "edges": [
    {"from": "reg", "to": "parse"},
    {"from": "parse", "to": "bind"},
    {"from": "bind", "to": "get"}
  ],
  "steps": [
    {"nodes": ["reg"], "text": "`pflag.Int(\"port\", 8080, \"HTTP port\")` registers the flag: name, default value, and description."},
    {"nodes": ["parse"], "edges": ["reg>parse"], "text": "The program runs with `--port 9000`, and `pflag.Parse()` reads the command line."},
    {"nodes": ["bind"], "edges": ["parse>bind"], "token": {"edge": "parse>bind", "label": "--port"}, "text": "`BindPFlag(\"server.port\", pflag.Lookup(\"port\"))` connects that flag to the key you choose."},
    {"nodes": ["get"], "edges": ["bind>get"], "text": "`v.GetInt(\"server.port\")` now reads that flag too."},
    {"nodes": ["bind"], "text": "A flag only wins when the user actually fills it in; otherwise the flag default is used last."},
    {"nodes": ["bind"], "text": "If the name in `pflag.Lookup` is mistyped, the result is `nil`, and `BindPFlag` returns an error."}
  ]
}
```

How to run it:

```bash
go run . --port 9000 --log-level debug
```

Things to know:

- **A flag only wins if the user actually sets it.** If it is not set, the flag's default value is used last, below env vars and the file. (See the Defaults, Set & Precedence chapter.)
- **Always check the error from `BindPFlag`.** If the name in `pflag.Lookup("...")` is misspelled, the result is `nil`, and `BindPFlag` returns an error.

If you have flags from Go's built-in `flag` package (for example registered by another library), merge them into `pflag` first:

```go
pflag.CommandLine.AddGoFlagSet(flag.CommandLine)
pflag.Parse()
v.BindPFlags(pflag.CommandLine)
```

## With Cobra

**Cobra** (`github.com/spf13/cobra`) is a library for building CLI apps with sub-commands (like `git commit`, `git push`). Cobra is made by the same author as Viper and also uses `pflag`. So flags from a Cobra command can be bound to Viper directly:

```go
var rootCmd = &cobra.Command{
	Use: "toko",
	RunE: func(cmd *cobra.Command, args []string) error {
		fmt.Println("port:", v.GetInt("server.port"))
		return nil
	},
}

func init() {
	rootCmd.PersistentFlags().String("config", "", "config file path")
	rootCmd.Flags().IntP("port", "p", 8080, "HTTP port")

	v.BindPFlag("server.port", rootCmd.Flags().Lookup("port"))

	cobra.OnInitialize(func() {
		if f, _ := rootCmd.PersistentFlags().GetString("config"); f != "" {
			v.SetConfigFile(f)
		} else {
			v.SetConfigName("config")
			v.AddConfigPath(".")
		}
		v.AutomaticEnv()
		_ = v.ReadInConfig()
	})
}
```

What happens in this example:

- The `--config` flag chooses the config file. If the user sets it, that file is read. If not, Viper looks for `config.*` in the current folder.
- The `--port` (or `-p`) flag is bound to the key `server.port`.
- `cobra.OnInitialize` runs the function inside after the flags are read, but before the command runs. So the value of `--config` is already available at that point.

## Writing config to a file

Viper can also save config to a file.

```go
v.Set("app.theme", "dark")

v.WriteConfig()                    // overwrite the file from SetConfigFile / ConfigFileUsed
v.SafeWriteConfig()                // write only if NOT there yet (needs SetConfigName + AddConfigPath)
v.WriteConfigAs("backup.yaml")     // write to another path, overwrite if it exists
v.SafeWriteConfigAs("backup.json") // another path, fail if it already exists
v.WriteConfigTo(os.Stdout)         // write to an io.Writer
```

The pattern: methods starting with `Safe` **never overwrite** an existing file. If the file already exists, the result is a `viper.ConfigFileAlreadyExistsError` (`Config File "..." Already Exists`).

A trap in `SafeWriteConfig` (without `As`): it **does not use** the path from `SetConfigFile`. If the container is set up only with `SetConfigFile`, the result is always the error `missing configuration for 'configPath'`, whether or not the file exists. `SafeWriteConfig` needs `SetConfigName` + `SetConfigType` + `AddConfigPath`, and creates the file in the first folder. If you use `SetConfigFile`, use `SafeWriteConfigAs(path)`.

Things to know:

- **The format follows the target file's extension.** So you can read `config.yaml` and then `WriteConfigAs("config.json")` to convert YAML to JSON.
- **Gotcha:** what gets written is the **merge of all sources** (defaults, env vars, flags, `Set`), not the original file contents. As a result:
  - secrets from env vars (for example passwords) **get written** to the file,
  - comments in the original file are **lost**.

When is it used? For example, an `init` command in a CLI that creates the initial config file, or saving user preferences in a desktop/CLI app. For servers, config is usually only read, not written.

## Watching file changes: `WatchConfig`

With `WatchConfig`, Viper keeps an eye on the config file. If the file is edited and saved, Viper reads it again automatically. You don't need to restart the app.

```go
import "github.com/fsnotify/fsnotify"

v.SetConfigFile("config.yaml")
if err := v.ReadInConfig(); err != nil {
	return err
}

v.OnConfigChange(func(e fsnotify.Event) {
	log.Println("config changed:", e.Name)
})
v.WatchConfig() // call AFTER the config file is known
```

`OnConfigChange` registers a **callback**, a function that is called automatically every time the file changes.

How it works:

- When the file changes, Viper runs `ReadInConfig` again, then calls the callback.
- **Only the config file is watched.** Env var changes are not detected.
- Viper watches the **folder** the file is in, not just the file. Because of that, cases where the file is replaced in one go are detected too. For example editors that save by writing a new file and swapping it in, or Kubernetes ConfigMaps that use symlinks.
- The callback can fire **more than once** for a single save, because many editors write files in several steps.

## Pitfall: Viper is not safe for concurrent reads and writes

`WatchConfig` reloads the config in another **goroutine** (a goroutine is a function running at the same time as other code). Imagine that at the same moment:

- the watcher goroutine is replacing the config, and
- an HTTP handler is calling `v.GetString`.

This is called a **data race**: two parts of the program access the same data at the same time, and one of them is writing. The result can be garbage or a crash. Data races can be detected with `go test -race`. Viper does not use a lock (a safety guard) to prevent this.

**The safe pattern:** handlers don't read Viper at all. They read a `Config` struct. Every time the file changes, the callback builds a **new** struct, then swaps the pointer to the new struct in a single step (*atomic*, it cannot be interrupted halfway).

```go
var current atomic.Pointer[Config]

func load(v *viper.Viper) error {
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return err
	}
	if err := validate(cfg); err != nil {
		return err // new config is wrong: keep using the old one
	}
	current.Store(&cfg)
	return nil
}

// startup
load(v)
v.OnConfigChange(func(fsnotify.Event) {
	if err := load(v); err != nil {
		log.Println("new config rejected:", err)
	}
})
v.WatchConfig()

// in a handler
cfg := current.Load()
```

A bonus of this pattern: if the new config file turns out to be wrong, `validate` rejects it, and the app keeps using the old config that still works.

```anim
{
  "title": "The config file changes: the new config is checked first, then swapped in",
  "layout": "flow",
  "nodes": [
    {"id": "file", "label": "`config.yaml`", "sub": "edited & saved"},
    {"id": "w", "label": "`WatchConfig`", "sub": "`ReadInConfig`"},
    {"id": "load", "label": "`load(v)`", "sub": "`Unmarshal` + `validate`"},
    {"id": "store", "label": "`current.Store`"},
    {"id": "h", "label": "handler", "sub": "`current.Load()`"}
  ],
  "edges": [
    {"from": "file", "to": "w"},
    {"from": "w", "to": "load"},
    {"from": "load", "to": "store"},
    {"from": "store", "to": "h"}
  ],
  "steps": [
    {"nodes": ["file"], "text": "The config file is edited and saved."},
    {"nodes": ["w"], "edges": ["file>w"], "text": "Viper watches its folder; when the file changes, Viper runs `ReadInConfig` again in another goroutine."},
    {"nodes": ["load"], "edges": ["w>load"], "text": "The `OnConfigChange` callback calls `load(v)`, which builds a new `Config` struct with `Unmarshal`."},
    {"nodes": ["load"], "text": "`validate` checks the new config; if it is wrong, it is rejected and the app keeps the old config."},
    {"nodes": ["store"], "edges": ["load>store"], "token": {"edge": "load>store", "label": "&cfg"}, "text": "If it is right, `current.Store(&cfg)` swaps the pointer to the new struct in one step (atomic)."},
    {"nodes": ["h"], "edges": ["store>h"], "text": "The handler never reads Viper; it reads the struct through `current.Load()`."}
  ]
}
```

**Not all config can be changed while the app is running.**

| Usually safe to change without a restart | Usually needs a restart |
| --- | --- |
| log level, feature flags, rate limits | server port, database DSN |

Take the port: the server is already listening on the old port. Changing the number in the config doesn't move the server to a new port.

## Remote config (briefly, rarely used)

Viper can also read config from central config stores such as etcd, Consul, Firestore, or NATS:

```go
import _ "github.com/spf13/viper/remote"

v.AddRemoteProvider("consul", "localhost:8500", "config/toko-api")
v.SetConfigType("json")
err := v.ReadRemoteConfig()
```

Its priority is below the config file and above defaults. For most applications, env vars from the orchestrator (for example a Kubernetes Secret or ConfigMap) are enough, so this feature is rarely needed.
