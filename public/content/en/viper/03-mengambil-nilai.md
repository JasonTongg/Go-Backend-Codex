Once the config file is read, the next step is getting the values. You do this with the `Get…` methods, and you pick the method for the data type you want: `GetString` for text, `GetInt` for numbers, and so on.

Viper converts data types automatically (using the `spf13/cast` package). For example, env vars are always text, so a port from an env var is `"3000"` (a string). But you can still read it with `GetInt` and get the number `3000`.

## Getters by type

A **getter** is a method that fetches a value. Pick the one that matches the type you need:

| Method | Result type | Example value in config |
| --- | --- | --- |
| `Get(key)` | `any` | anything, you must convert the type yourself (type assertion) |
| `GetString(key)` | `string` | `"localhost"` |
| `GetBool(key)` | `bool` | `true`, `"true"`, `"1"` |
| `GetInt`, `GetInt32`, `GetInt64` | integer | `3000`, `"3000"` |
| `GetUint`, `GetUint8`, `GetUint16`, `GetUint32`, `GetUint64` | integer that cannot be negative | `8` |
| `GetFloat64(key)` | `float64` | `0.75` |
| `GetDuration(key)` | `time.Duration` | `"10m"`, `"1h30m"`, `"500ms"` |
| `GetTime(key)` | `time.Time` | `"2026-01-31T10:00:00Z"` |
| `GetStringSlice(key)` | `[]string` | YAML list, or `"a b c"` (space-separated) |
| `GetIntSlice(key)` | `[]int` | `[1, 2, 3]` |
| `GetStringMap(key)` | `map[string]any` | a nested block |
| `GetStringMapString(key)` | `map[string]string` | a block whose values are all strings |
| `GetStringMapStringSlice(key)` | `map[string][]string` | a block whose values are string lists |
| `GetSizeInBytes(key)` | `uint` | `"10mb"`, `"512kb"` |

Example:

```go
host     := v.GetString("database.host")
port     := v.GetInt("database.port")
debug    := v.GetBool("app.debug")
timeout  := v.GetDuration("server.read_timeout") // "15s" → 15 * time.Second
origins  := v.GetStringSlice("server.allowed_origins")
labels   := v.GetStringMapString("app.labels")
maxBody  := v.GetSizeInBytes("server.max_body")   // "10mb" → 10485760

// integers of other sizes, matching the field type
conns32  := v.GetInt32("database.max_open_conns")  // int32
conns64  := v.GetInt64("database.max_open_conns")  // int64
workers  := v.GetUint("app.workers")               // uint
retry    := v.GetUint8("app.max_retry")            // uint8
port16   := v.GetUint16("database.port")           // uint16
burst    := v.GetUint32("app.rate_limit")          // uint32
maxRows  := v.GetUint64("app.max_rows")            // uint64

// decimal, time, list of numbers, and a block of string lists
ratio    := v.GetFloat64("app.sample_ratio")       // 0.75
mulai    := v.GetTime("app.start_at")              // "2026-01-31T10:00:00Z" → time.Time
ports    := v.GetIntSlice("server.ports")          // [1, 2, 3] → []int{1, 2, 3}
roles    := v.GetStringMapStringSlice("app.roles") // admin: [read, write] → map[admin:[read write]]
```

Two very handy ones:

- `GetDuration` turns text like `"15s"` (15 seconds) or `"1h30m"` (1.5 hours) into a `time.Duration`.
- `GetSizeInBytes` turns text like `"10mb"` into a number of bytes.

## Missing key → zero value, not an error

If the key does not exist (or is misspelled), Viper does **not** return an error. It quietly returns the **zero value**, which is Go's built-in empty value for that type:

```go
v.GetString("does.not.exist") // ""
v.GetInt("does.not.exist")    // 0
v.GetBool("does.not.exist")   // false
```

**Gotcha:** you write `v.GetString("databse.host")` (a typo, missing an `a`). The result is `""`, with no error. The app keeps running, then fails to connect to the database with a confusing message.

For keys that **must** exist, check with `IsSet`, or validate the struct after `Unmarshal` (covered in the Unmarshalling into Structs chapter).

```go
if !v.IsSet("database.dsn") {
	return errors.New("database.dsn is required")
}

// InConfig: true only if the key is written in the config file
if !v.InConfig("database.dsn") {
	log.Println("database.dsn is not in the file, comes from env or default")
}
```

| Method | Returns `true` if… |
| --- | --- |
| `IsSet(key)` | the key has a value from any source, **including defaults** |
| `InConfig(key)` | the key exists in the config file |

**Gotcha:** `IsSet` also counts values from `SetDefault`. So if a key has a default, `IsSet` is **always** `true`, even if the key is in neither the file nor an env var.

## Values that cannot be converted

What if the value exists, but cannot be turned into the requested type? `Get…` doesn't return an error here either. The result is the zero value:

```yaml
server:
  port: "three thousand"
```

```go
v.GetInt("server.port") // 0, no error
```

The text `"three thousand"` cannot become a number, so the result is `0`, and you are not told.

If you need a clear error, you have two options:

- Read with `Unmarshal` into a struct. `Unmarshal` returns an error if the type doesn't fit.
- Fetch with `Get`, then convert it yourself with `cast.ToIntE`. The `...E` versions return an error.

## Nested keys and `Sub`

Say the config has two databases:

```yaml
database:
  primary:
    host: "db-1"
    port: 3306
  replica:
    host: "db-2"
    port: 3306
```

You can read with the full path (`database.primary.host`). Or, with `Sub`, you "cut out" one section of the config into a new Viper container that holds only that section:

```go
v.GetString("database.primary.host") // db-1

primary := v.Sub("database.primary") // *viper.Viper holding only that section
primary.GetString("host")            // db-1
primary.GetInt("port")               // 3306

v.Sub("does.not.exist") // nil → check before use
```

Why is this useful? Say there is a function `connectDB(cfg *viper.Viper)`. It just reads `host` and `port`, without needing to know that in the original file those keys sit under `database.primary`. The same function works for both `primary` and `replica`.

Notes:

- If the section does not exist, `Sub` returns `nil`. Check it before use, otherwise the program crashes.
- In Viper v1.21, `Sub` carries the parent container's env var settings too (`SetEnvPrefix`, `SetEnvKeyReplacer`, `AutomaticEnv`). Example: with an env var `TOKO_DATABASE_DSN`, `v.Sub("database").GetString("dsn")` reads the env value, not the file value.

### Keys that contain a dot (rarely used)

Viper uses the dot to separate levels. The problem is, if a key name itself contains a dot (for example `"api.example.com": 5`), Viper will misread it. The fix is to change the separator (*delimiter*):

```go
v := viper.NewWithOptions(viper.KeyDelimiter("::"))
v.GetInt("hosts::api.example.com")
```

## Viewing the whole config

Useful when debugging, for example to check which values were actually read:

```go
v.AllKeys()     // []string{"app.name", "database.host", "database.port", ...}
v.AllSettings() // nested map[string]any, merged from all sources
v.Debug()       // print all layers (override, flag, env, config, default) to stdout
```

**Warning:** do not write the output of `AllSettings()` or `Debug()` to logs in production. Passwords and secrets get printed too.

## Aliases (rarely used)

`RegisterAlias` makes two key names point to the same value. This is useful when you rename a key, but there is still old config using the old name:

```go
v.RegisterAlias("db.host", "database.host") // old key → new key
v.GetString("db.host") == v.GetString("database.host") // true
```

So old code that reads `db.host` keeps working, even though the new name is `database.host`.
