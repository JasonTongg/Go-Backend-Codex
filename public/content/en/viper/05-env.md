An **environment variable** (env var) is a variable set outside the program, by the operating system or by whoever runs the program. For example `PORT=8080 ./app`. In Docker, Kubernetes, and CI, env vars are the standard way to supply config, especially **secrets** (private data such as passwords and API keys).

Viper can read env vars in two ways:

- **Automatically for every key** (`AutomaticEnv`).
- **One key at a time** (`BindEnv`).

## `AutomaticEnv`: match all keys automatically

With `AutomaticEnv`, every time you call `Get`, Viper also checks whether there is an env var whose name matches that key.

```go
v := viper.New()
v.SetEnvPrefix("TOKO")                             // all env vars start with TOKO_
v.SetEnvKeyReplacer(strings.NewReplacer(".", "_")) // database.host → DATABASE_HOST
v.AutomaticEnv()

v.GetString("database.host") // reads TOKO_DATABASE_HOST
v.GetInt("server.port")      // reads TOKO_SERVER_PORT
```

There are three lines there:

- `SetEnvPrefix("TOKO")`: every env var for this app must start with `TOKO_`.
- `SetEnvKeyReplacer(...)`: replace dots with underscores, because env var names cannot use dots.
- `AutomaticEnv()`: turn on the automatic check.

Here is how Viper turns a key into an env var name:

```anim
{
  "title": "The key database.max_open_conns turned into an env var name",
  "layout": "flow",
  "dir": "col",
  "nodes": [
    {"id": "k", "label": "original key", "sub": "`database.max_open_conns`"},
    {"id": "r", "label": "replacer `.` → `_`", "sub": "`database_max_open_conns`"},
    {"id": "u", "label": "uppercase", "sub": "`DATABASE_MAX_OPEN_CONNS`"},
    {"id": "p", "label": "+ prefix", "sub": "`TOKO_DATABASE_MAX_OPEN_CONNS`"}
  ],
  "edges": [
    {"from": "k", "to": "r"},
    {"from": "r", "to": "u"},
    {"from": "u", "to": "p"}
  ],
  "steps": [
    {"nodes": ["k"], "text": "The original key is `database.max_open_conns`."},
    {"nodes": ["r"], "edges": ["k>r"], "text": "The replacer turns dots into underscores, because env var names cannot use dots: `database_max_open_conns`."},
    {"nodes": ["u"], "edges": ["r>u"], "text": "Then it is uppercased: `DATABASE_MAX_OPEN_CONNS`."},
    {"nodes": ["p"], "edges": ["u>p"], "text": "Last, the prefix from `SetEnvPrefix(\"TOKO\")` is added: `TOKO_DATABASE_MAX_OPEN_CONNS`."},
    {"nodes": ["p"], "text": "With `AutomaticEnv`, every time `Get` is called, Viper checks for an env var with that name."}
  ]
}
```

Things to know:

- `SetEnvPrefix("toko")` (lowercase) is automatically uppercased and given a `_`. The result is still `TOKO_`.
- **A replacer is almost always needed** for nested keys. Without one, the key `database.host` is looked up as `TOKO_DATABASE.HOST`. A name with a dot like that is almost never usable in a shell.
- If keys also contain a `-`, add it to the replacer: `strings.NewReplacer(".", "_", "-", "_")`.

How to run it with env vars:

```bash
TOKO_DATABASE_HOST=db.prod TOKO_SERVER_PORT=8080 go run .
```

**Why use a prefix?** So it doesn't clash with built-in system env vars such as `HOME`, `PATH`, or `USER`. Without a prefix, a `user` key in your config could be overwritten by the system's `USER` env var.

## `BindEnv`: per key, with any name

`BindEnv` connects **one** key to an env var. The advantage is that you can choose the env var name yourself.

```go
v.SetEnvPrefix("TOKO")

v.BindEnv("server.port")                     // TOKO_SERVER_PORT (uses prefix + replacer)
v.BindEnv("database.password", "DB_PASSWORD") // custom name, WITHOUT prefix
v.BindEnv("redis.url", "REDIS_URL", "REDIS_URI") // several names: the first one found is used
```

What each line means:

1. No name: Viper builds the name itself with the prefix and replacer, so `TOKO_SERVER_PORT`.
2. With a name: Viper reads exactly `DB_PASSWORD`. The prefix is **not** added.
3. With several names: Viper tries `REDIS_URL` first, and only if it is missing, `REDIS_URI`.

When should you use your own name? For standard env vars that the platform already decides. For example, Heroku and Cloud Run give you a `PORT` env var, not `TOKO_SERVER_PORT`. Many database services also give you `DATABASE_URL`.

`MustBindEnv` is the same as `BindEnv`, but panics (stops the program) right away if it fails.

## Empty env vars

Say an env var exists, but it is empty:

```bash
TOKO_LOG_LEVEL= ./app
```

By default, an env var that **exists but is empty** is treated as missing. So the value from the file or default is still used.

If an empty string really is the value you want, turn on this option:

```go
v.AllowEmptyEnv(true)
```

## Big pitfall: `AutomaticEnv` + `Unmarshal`

This is the pitfall that confuses people the most.

**Unmarshal** means loading all config into a struct in one go (covered in the Unmarshalling into Structs chapter). The problem is that `AutomaticEnv` only works for keys that **Viper already knows**. A key is known if:

- it is in the config file, or
- it has a default (`SetDefault`), or
- it is bound (`BindEnv`).

`Get("x")` always checks env vars, even if the key is not known yet. But `Unmarshal` only fills keys that are in the `AllKeys()` list. A key that exists only as an env var is not in that list.

```go
// config.yaml does NOT have database.password, only an env var:
// TOKO_DATABASE_PASSWORD=rahasia

v.AutomaticEnv()
v.GetString("database.password") // "rahasia"  ✔ (Get checks env directly)

var cfg Config
v.Unmarshal(&cfg)
cfg.Database.Password // ""  ✘ key is not in AllKeys()
```

So `Get` gets `"rahasia"`, but the struct is empty. This happens a lot with passwords, because passwords are deliberately left out of the file.

The fix, pick one:

```go
// A. give every key a default (also serves as documentation)
v.SetDefault("database.password", "")

// B. bind manually
v.BindEnv("database.password")

// C. since v1.20: Viper reads the key list from the target struct (still experimental)
v := viper.NewWithOptions(viper.ExperimentalBindStruct())
```

Option A is the most common: an empty default is enough to make Viper "know" the key.

## `.env` files

A `.env` file is a text file with lines like `NAME=value`, usually used on a laptop so you don't have to type env vars every time you run the program. There are two ways to use it with Viper, and the results are **different**.

**Option 1: read by Viper as a normal config file.** Its contents do **not** become real env vars. The keys are just turned lowercase:

```go
v.SetConfigFile(".env")
v.ReadInConfig()
v.GetString("database_host") // from DATABASE_HOST=... in the .env file
```

The problem is that keys from `.env` are flat (`database_host`, with an underscore). They do **not** automatically match the nested key `database.host` from YAML. This option only fits if your whole config is written flat.

**Option 2: loaded as real env vars**, using a library such as `github.com/joho/godotenv`, then read through `AutomaticEnv`. This way, `.env` on your laptop and real env vars on the server are read in **exactly the same** way:

```go
_ = godotenv.Load() // ignore the error if .env does not exist (in production)

v.SetEnvPrefix("TOKO")
v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
v.AutomaticEnv()
```

`godotenv.Load` does not overwrite env vars that already exist. So if the server already sets an env var, that real env var still wins.

**In short:** option 2 is usually what you want.

## Tips

- **Secrets** (database password, API key, JWT secret) should only come from env vars or a secret manager. Don't put them in a file that is committed to git.
- **All env vars are strings.** Viper converts them to other types during `GetInt`, `GetBool`, or `Unmarshal`.
- **Lists from env vars:** `GetStringSlice` splits the value on **spaces**, while `Unmarshal` into `[]string` splits on **commas**. For example, `"a,b c"` gives different results depending on how you read it.
- **A prefix** prevents clashes with system env vars such as `HOME`, `PATH`, or `USER`.
