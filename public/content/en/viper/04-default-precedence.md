One key can be set from several places at once. For example, `server.port` is in the config file, in an env var, **and** in a flag. So which one is used?

Viper does **not** mix those values. It looks at all the sources that have the key, then picks **one** value from the source with the highest priority. This chapter explains the order, plus two ways to set values directly from code: `SetDefault` and `Set`.

## `SetDefault`: fallback values

A **default** is a fallback value. It is used when no other source sets that key. For example: if nobody sets the port, use `8080`.

```go
v := viper.New()

v.SetDefault("server.host", "0.0.0.0")
v.SetDefault("server.port", 8080)
v.SetDefault("server.read_timeout", "15s")
v.SetDefault("database.max_open_conns", 10)
v.SetDefault("app.features", []string{"login"})

// you can also set a whole block at once
v.SetDefault("log", map[string]any{
	"level":  "info",
	"format": "json",
})
```

How to use it well:

- Call `SetDefault` **before** reading values. It is tidiest to put all defaults in one function at the start of the program.

Why defaults are useful:

- **The app keeps running** even when the config file is missing.
- **They act as documentation.** Others can see which keys the app knows about just by reading the list of `SetDefault` calls.
- **They make Viper "know" the key.** This matters for `AutomaticEnv` and `Unmarshal`. Without a default (or without the key being in the file), the env var for that key may not be picked up during `Unmarshal`. The explanation is in the Environment Variables chapter.

## `Set`: the strongest override

**Override** means to overwrite. `Set` overwrites the value from **every** other source.

```go
v.Set("app.debug", true) // wins over flag, env, file, and default
```

When to use it:

- **In tests**, to force a specific value.
- **For values computed by the program**, not set by people from outside.

**Gotcha:** do not use `Set` for values that should be changeable from outside. Once `Set` is used, env vars and flags **cannot** override it anymore. For example, if you `Set("server.port", 3000)` in code, someone running `SERVER_PORT=8080 ./app` will be confused about why the port stays 3000.

## Full priority order

From strongest (left) to weakest (right):

```text
Set()  >  flag  >  env var  >  config file  >  key/value store  >  SetDefault()  >  flag default
```

Example for the key `server.port`. Imagine each row being added one at a time, from top to bottom:

| Source | Value | Used? |
| --- | --- | --- |
| `SetDefault("server.port", 8080)` | 8080 | only if everything below is empty |
| `config.yaml` → `server.port: 3000` | 3000 | overrides the default |
| env `TOKO_SERVER_PORT=4000` (bound) | 4000 | overrides the file |
| flag `--port=5000` (bound, and **set** by the user) | 5000 | overrides env |
| `v.Set("server.port", 6000)` | 6000 | **wins** |

```anim
{
  "title": "Sources for server.port added one at a time: the stronger one overrides",
  "layout": "flow",
  "nodes": [
    {"id": "def", "label": "`SetDefault`", "sub": "8080"},
    {"id": "file", "label": "`config.yaml`", "sub": "3000"},
    {"id": "env", "label": "env var", "sub": "4000"},
    {"id": "flag", "label": "`--port`", "sub": "5000"},
    {"id": "set", "label": "`v.Set`", "sub": "6000"}
  ],
  "edges": [
    {"from": "def", "to": "file"},
    {"from": "file", "to": "env"},
    {"from": "env", "to": "flag"},
    {"from": "flag", "to": "set"}
  ],
  "steps": [
    {"nodes": ["def"], "text": "`SetDefault(\"server.port\", 8080)`: used only when every other source is empty."},
    {"nodes": ["file"], "edges": ["def>file"], "token": {"edge": "def>file", "label": "3000"}, "text": "`config.yaml` has `server.port: 3000`, so it overrides the default."},
    {"nodes": ["env"], "edges": ["file>env"], "token": {"edge": "file>env", "label": "4000"}, "text": "The env var `TOKO_SERVER_PORT=4000` (bound) overrides the file."},
    {"nodes": ["flag"], "edges": ["env>flag"], "token": {"edge": "env>flag", "label": "5000"}, "text": "The flag `--port=5000` (bound and filled in by the user) overrides the env var."},
    {"nodes": ["set"], "edges": ["flag>set"], "token": {"edge": "flag>set", "label": "6000"}, "text": "`v.Set(\"server.port\", 6000)` wins over every other source."},
    {"nodes": ["flag"], "text": "If the user does not type `--port`, the flag default goes last, even below `SetDefault`."},
    {"nodes": ["def", "file", "env", "flag", "set"], "text": "The choice is made per key, and the order of lines in the code does not change the priority."}
  ]
}
```

Details that are often missed:

- **A flag only wins if the user actually types it.** Say the `--port` flag has a default value of `8080`. If the user runs the program without `--port`, that `8080` goes to the **very end** of the order, even below `SetDefault`. So a flag's default will not override the file or an env var.
- **Env vars are read again every time `Get` is called.** Viper does not store them at startup. If an env var changes while the program runs, the next `Get` uses the new value right away.
- **The choice is made per key, not per block.** If an env var sets only `database.host`, then `database.port` is still taken from the file. One `database` block can hold values from two different sources.

## Example: one load function for all sources

Here is a function that sets up every source at once, from defaults to flags:

```go
func LoadViper() (*viper.Viper, error) {
	v := viper.New()

	// 1. defaults
	v.SetDefault("server.port", 8080)
	v.SetDefault("server.read_timeout", "15s")
	v.SetDefault("log.level", "info")

	// 2. file (optional)
	v.SetConfigName("config")
	v.AddConfigPath(".")
	if err := v.ReadInConfig(); err != nil {
		var nf viper.ConfigFileNotFoundError
		if !errors.As(err, &nf) {
			return nil, err
		}
	}

	// 3. env vars
	v.SetEnvPrefix("TOKO")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	// 4. flags (for CLI applications)
	pflag.Int("port", 8080, "HTTP port")
	pflag.Parse()
	if err := v.BindPFlag("server.port", pflag.Lookup("port")); err != nil {
		return nil, err
	}

	return v, nil
}
```

**Important:** the order of lines in the code does **not** change the priority. Say you call `AutomaticEnv()` first, then `ReadInConfig()`. Env vars still win over the file. Priority always follows the table above.

## When to use which

| Need | Use |
| --- | --- |
| safe values for development, documenting keys | `SetDefault` |
| per-environment values that are not secret | config file |
| secrets and values in Docker/Kubernetes | env var |
| occasional changes when running a CLI | flag |
| tests or computed values | `Set` |

**In short:** defaults for "if nobody sets it", the file for normal settings, env vars for secrets and servers, flags for quick changes from the command line, and `Set` for tests.
