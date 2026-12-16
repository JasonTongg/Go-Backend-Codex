A quick-lookup summary of go-redis syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every result on this page was run with go-redis v9.24 against Redis 7.0.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Connecting to Redis and reading results",
      "hint": "NewClient · ParseURL · Result · Val",
      "q": "Which one?",
      "options": [
        {
          "label": "Create a client from host, password and options",
          "hint": "redis.NewClient + redis.Options",
          "cards": [
            "Creating the client and reading results / Options directly ★"
          ]
        },
        {
          "label": "Create a client from one URL",
          "hint": "ParseURL + NewClient",
          "cards": [
            "Creating the client and reading results / From a URL"
          ]
        },
        {
          "label": "Read both value and error of a command",
          "hint": "Result",
          "cards": [
            "Creating the client and reading results / Result: value and error ★"
          ]
        },
        {
          "label": "I only need the value",
          "hint": "Val",
          "cards": [
            "Creating the client and reading results / Val: value only"
          ]
        },
        {
          "label": "I only want to know if it worked",
          "hint": "Err",
          "cards": [
            "Creating the client and reading results / Err: error only"
          ]
        }
      ]
    },
    {
      "label": "Storing and reading values",
      "hint": "Set · Get · SetNX · MGet",
      "q": "Store or read?",
      "options": [
        {
          "label": "Storing a value",
          "hint": "Set · SetNX · SetXX · SetArgs",
          "q": "What rules apply?",
          "options": [
            {
              "label": "Plain store, no time limit",
              "hint": "Set(..., 0)",
              "cards": [
                "Storing Strings (Set) / Without TTL"
              ]
            },
            {
              "label": "Expires by itself after a while",
              "hint": "Set(..., ttl)",
              "cards": [
                "Storing Strings (Set) / With TTL ★"
              ]
            },
            {
              "label": "Only if the key is missing, such as a lock",
              "hint": "SetNX",
              "cards": [
                "Storing Strings (Set) / Only if missing (SetNX) ★"
              ]
            },
            {
              "label": "Only if the key already exists",
              "hint": "SetXX",
              "cards": [
                "Storing Strings (Set) / Only if it exists (SetXX)"
              ]
            },
            {
              "label": "Replace the value but keep the remaining time",
              "hint": "Set + redis.KeepTTL",
              "cards": [
                "Storing Strings (Set) / Replace the value, keep the TTL (KeepTTL)"
              ]
            },
            {
              "label": "Several rules combined",
              "hint": "SetArgs",
              "cards": [
                "Storing Strings (Set) / All options at once (SetArgs)"
              ]
            }
          ]
        },
        {
          "label": "Reading a value",
          "hint": "Get · GetDel · GetEx · MGet",
          "q": "How should it be read?",
          "options": [
            {
              "label": "One key, checking for a missing one",
              "hint": "Get + redis.Nil",
              "cards": [
                "Reading Strings (Get) / Get + check redis.Nil ★"
              ]
            },
            {
              "label": "One key, straight as a number",
              "hint": "Get + Int",
              "cards": [
                "Reading Strings (Get) / Straight to a number"
              ]
            },
            {
              "label": "Read it and delete it at once",
              "hint": "GetDel",
              "cards": [
                "Reading Strings (Get) / Read then delete (GetDel)"
              ]
            },
            {
              "label": "Read it and refresh its expiry",
              "hint": "GetEx",
              "cards": [
                "Reading Strings (Get) / Read and set the TTL (GetEx)"
              ]
            },
            {
              "label": "Many keys in one command",
              "hint": "MGet",
              "cards": [
                "Reading Strings (Get) / Many keys at once (MGet)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Counting (counters)",
      "hint": "Incr · IncrBy · DecrBy · IncrByFloat",
      "q": "What do you count?",
      "options": [
        {
          "label": "Add 1, such as a visit count",
          "hint": "Incr",
          "cards": [
            "Counters / Add 1 (Incr) ★"
          ]
        },
        {
          "label": "Add or subtract a given number",
          "hint": "IncrBy · DecrBy",
          "cards": [
            "Counters / Add or subtract n"
          ]
        },
        {
          "label": "Decimal numbers",
          "hint": "IncrByFloat",
          "cards": [
            "Counters / Decimal numbers (IncrByFloat)"
          ]
        },
        {
          "label": "Limit requests per user in a time window",
          "hint": "TxPipelined + Incr + ExpireNX",
          "cards": [
            "Counters / Counter per period (rate limit) ★"
          ]
        }
      ]
    },
    {
      "label": "Key lifetime, deleting and finding",
      "hint": "Expire · Del · Scan · Keys",
      "q": "What do you want to do with keys?",
      "options": [
        {
          "label": "Managing a key lifetime",
          "hint": "Expire · TTL · Persist",
          "q": "What about the time?",
          "options": [
            {
              "label": "Set an expiry time",
              "hint": "Expire",
              "cards": [
                "TTL and deleting keys / Set a TTL (Expire) ★"
              ]
            },
            {
              "label": "See the time left",
              "hint": "TTL",
              "cards": [
                "TTL and deleting keys / Check remaining time (TTL)"
              ]
            },
            {
              "label": "Remove it so the key lasts forever",
              "hint": "Persist",
              "cards": [
                "TTL and deleting keys / Remove the TTL (Persist)"
              ]
            }
          ]
        },
        {
          "label": "Deleting or checking keys",
          "hint": "Del · Unlink · Exists",
          "q": "What do you want?",
          "options": [
            {
              "label": "Delete a key",
              "hint": "Del",
              "cards": [
                "TTL and deleting keys / Delete (Del) ★"
              ]
            },
            {
              "label": "Delete a big key without stalling Redis",
              "hint": "Unlink",
              "cards": [
                "TTL and deleting keys / Delete without blocking Redis (Unlink)"
              ]
            },
            {
              "label": "Check whether a key exists",
              "hint": "Exists",
              "cards": [
                "TTL and deleting keys / Check existence (Exists)"
              ]
            }
          ]
        },
        {
          "label": "Finding keys by pattern",
          "hint": "Keys · Scan · ScanIterator",
          "q": "How many keys are there?",
          "options": [
            {
              "label": "Few, just for learning or debugging",
              "hint": "Keys",
              "cards": [
                "Finding keys / Keys"
              ]
            },
            {
              "label": "Many, I handle the cursor myself",
              "hint": "Scan(cursor, pattern, count)",
              "cards": [
                "Finding keys / Scan with a cursor ★"
              ]
            },
            {
              "label": "Many, I want a simple loop",
              "hint": "Scan + Iterator",
              "cards": [
                "Finding keys / ScanIterator ★"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Storing an object with many fields (Hash)",
      "hint": "HSet · HGet · HGetAll · HIncrBy",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Save from field and value pairs",
          "hint": "HSet(key, field, value)",
          "cards": [
            "Hash / Field, value pairs"
          ]
        },
        {
          "label": "Save from a map",
          "hint": "HSet(map)",
          "cards": [
            "Hash / From a map"
          ]
        },
        {
          "label": "Save from a struct",
          "hint": "HSet(struct)",
          "cards": [
            "Hash / From a struct ★"
          ]
        },
        {
          "label": "Read one field",
          "hint": "HGet",
          "cards": [
            "Hash / One field (HGet)"
          ]
        },
        {
          "label": "Read all fields",
          "hint": "HGetAll",
          "cards": [
            "Hash / All fields (HGetAll)"
          ]
        },
        {
          "label": "Read straight into a struct",
          "hint": "HGetAll + Scan",
          "cards": [
            "Hash / Straight into a struct (Scan) ★"
          ]
        },
        {
          "label": "Add to a numeric field",
          "hint": "HIncrBy",
          "cards": [
            "Hash / Add to a field's number (HIncrBy)"
          ]
        }
      ]
    },
    {
      "label": "Queues and lists (List)",
      "hint": "RPush · LPop · BLPop · LMove",
      "q": "What is it for?",
      "options": [
        {
          "label": "A normal queue, first in first out",
          "hint": "RPush + LPop",
          "cards": [
            "List (queues) / Queue: RPush + LPop ★"
          ]
        },
        {
          "label": "A stack, last in first out",
          "hint": "RPush + RPop",
          "cards": [
            "List (queues) / Stack: RPush + RPop"
          ]
        },
        {
          "label": "A worker waiting for new jobs",
          "hint": "BLPop",
          "cards": [
            "List (queues) / Worker waiting for jobs (BLPop) ★"
          ]
        },
        {
          "label": "Keeping only the latest N items",
          "hint": "LPush + LTrim",
          "cards": [
            "List (queues) / Keep the latest N: LPush + LTrim"
          ]
        },
        {
          "label": "A queue whose jobs survive a crashed worker",
          "hint": "LMove + LRem",
          "cards": [
            "List (queues) / A queue that does not lose jobs (LMove)"
          ]
        }
      ]
    },
    {
      "label": "Unique items and rankings (Set, Sorted Set)",
      "hint": "SAdd · SIsMember · ZAdd · ZIncrBy",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Keep a list of unique items",
          "hint": "SAdd",
          "cards": [
            "Set and Sorted Set / Add to a Set (SAdd)"
          ]
        },
        {
          "label": "Check whether something is in the list",
          "hint": "SIsMember",
          "cards": [
            "Set and Sorted Set / Check a member (SIsMember) ★"
          ]
        },
        {
          "label": "See the whole unique list",
          "hint": "SMembers",
          "cards": [
            "Set and Sorted Set / All members (SMembers)"
          ]
        },
        {
          "label": "Build a leaderboard or ranking",
          "hint": "ZAdd + redis.Z",
          "cards": [
            "Set and Sorted Set / Add to a Sorted Set (ZAdd) ★"
          ]
        },
        {
          "label": "Add to an existing score",
          "hint": "ZIncrBy",
          "cards": [
            "Set and Sorted Set / Add to the score (ZIncrBy) ★"
          ]
        },
        {
          "label": "Only store a score if it is higher",
          "hint": "ZAddGT",
          "cards": [
            "Set and Sorted Set / Keep the highest score (ZAddGT)"
          ]
        },
        {
          "label": "See the top N",
          "hint": "ZRevRangeWithScores",
          "cards": [
            "Set and Sorted Set / Top N (ZRevRangeWithScores) ★"
          ]
        },
        {
          "label": "See one member rank",
          "hint": "ZRevRank",
          "cards": [
            "Set and Sorted Set / Rank of one member (ZRevRank)"
          ]
        }
      ]
    },
    {
      "label": "Running many commands together",
      "hint": "Pipelined · TxPipelined · Watch",
      "q": "What is the goal?",
      "options": [
        {
          "label": "Faster, fewer round trips to Redis",
          "hint": "Pipelined · Pipeline + Exec",
          "q": "How do you want to write it?",
          "options": [
            {
              "label": "With a callback, the shortest",
              "hint": "Pipelined",
              "cards": [
                "Pipeline and transaction / Pipelined ★"
              ]
            },
            {
              "label": "Build the pipeline myself and call Exec",
              "hint": "Pipeline + Exec",
              "cards": [
                "Pipeline and transaction / Manual pipeline + Exec"
              ]
            }
          ]
        },
        {
          "label": "All commands run together without interruption",
          "hint": "TxPipelined · MULTI/EXEC",
          "cards": [
            "Pipeline and transaction / TxPipelined (MULTI/EXEC)"
          ]
        },
        {
          "label": "Check a value first, then write if nobody changed it",
          "hint": "Watch + TxPipelined",
          "cards": [
            "Pipeline and transaction / Watch: check first, then write ★"
          ]
        }
      ]
    },
    {
      "label": "Sending messages and jobs (Pub/Sub, Stream)",
      "hint": "Publish · Subscribe · XAdd · XReadGroup",
      "q": "What kind of messages?",
      "options": [
        {
          "label": "Live messages, not stored",
          "hint": "Publish · Subscribe",
          "q": "As which side?",
          "options": [
            {
              "label": "The sender",
              "hint": "Publish",
              "cards": [
                "Pub/Sub and Stream / Publish"
              ]
            },
            {
              "label": "The receiver",
              "hint": "Subscribe + Channel()",
              "cards": [
                "Pub/Sub and Stream / Subscribe + Channel() ★"
              ]
            }
          ]
        },
        {
          "label": "Jobs that are stored and must not be lost",
          "hint": "XAdd · XReadGroup · XAck",
          "q": "What do you want to do?",
          "options": [
            {
              "label": "Send a job",
              "hint": "XAdd",
              "cards": [
                "Pub/Sub and Stream / Send a job to a Stream (XAdd) ★"
              ]
            },
            {
              "label": "Read jobs together with other workers without duplicates",
              "hint": "XReadGroup",
              "cards": [
                "Pub/Sub and Stream / Read as a consumer group (XReadGroup) ★"
              ]
            },
            {
              "label": "Report that a job is done",
              "hint": "XAck",
              "cards": [
                "Pub/Sub and Stream / Acknowledge completion (XAck)"
              ]
            },
            {
              "label": "Read every message there is",
              "hint": "XRead",
              "cards": [
                "Pub/Sub and Stream / Read every message (XRead)"
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

## Setup used

```go
import (
	"context"
	"errors"
	"fmt"
	"time"

	"github.com/redis/go-redis/v9"
)

var ctx = context.Background()

var client = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

// struct for the Hash examples: only fields tagged `redis` are stored
type User struct {
	ID    string `redis:"id"`
	Name  string `redis:"name"`
	Email string `redis:"email"`
	Age   int    `redis:"age"`
}
```

The `// ...` comments under each command show its result.

## Creating the client and reading results

**What it is for:** connecting the app to Redis once at startup, then reading each command's result correctly (the value, the error, or both).

**Input:** `addr` = Redis address, `password` = password, `redisURL` = URL from the environment (for example `REDIS_URL`).

<div class="versions">

#### Options directly ★

`redis.NewClient` creates a client with a **connection pool**, not a single connection.

- `Addr`: host and port. `Password` and `DB` (database number 0–15) are optional.
- The client does not connect when it is created. The first connection opens on the first command, so call `Ping` at startup to make sure Redis is reachable.
- Create **one** client for the whole app and share it. The client is safe to use from many goroutines.

**Use it when:** the config comes field by field from the app's configuration.

**Watch out:** do not create a new client on every request. Each client has its own pool, so you can run out of connections.

```go
client := redis.NewClient(&redis.Options{
	Addr:     addr,
	Password: password,
	DB:       0,
})
err := client.Ping(ctx).Err()
// err = nil if Redis is reachable
```

#### From a URL

`redis.ParseURL` turns a URL into `*redis.Options`.

- Format: `redis://user:password@host:6379/2`. The number after `/` is the DB number.
- Extra options go in the query string, for example `?dial_timeout=3s`.
- `rediss://` (two s's) uses TLS automatically.

**Use it when:** a cloud service or Docker gives you a single `REDIS_URL`. One environment variable is enough.

**Watch out:** a malformed URL returns `err`. Check it before using `opt`, because `opt` can be nil.

```go
opt, err := redis.ParseURL(redisURL)
// redis://:@localhost:6379/2 → opt.Addr =
// "localhost:6379", opt.DB = 2
client := redis.NewClient(opt)
```

#### Result: value and error ★

Every command returns a `Cmd` object. `.Result()` gets the value **and** the error at once.

- A missing key is **not** a connection error. The result is `err == redis.Nil`.
- Compare with `err == redis.Nil` (or `errors.Is`) to tell "no data" apart from "Redis has a problem".

**Use it when:** real code. Almost every read command should use this.

```go
val, err := client.Get(ctx, key).Result()
// key exists: val = "Eko", err = nil
// key missing: val = "", err = redis.Nil
```

#### Val: value only

`.Val()` gets only the value. The error is thrown away. If the command fails or the key is missing, you get the zero value (`""`, `0`, `false`, empty slice).

**Use it when:** tests, short examples, or when the zero value is genuinely safe (for example `Exists`, `SCard`).

**Watch out:** Redis being down and an empty key both give `""`. Do not use `Val()` for important data.

```go
val := client.Get(ctx, key).Val()
// key missing or Redis down: val = ""
```

#### Err: error only

`.Err()` gets only the error. Use it for commands whose result does not matter.

**Use it when:** `Set`, `Del`, `Expire`, and other writes. The `"OK"` or the number is not used, but you still need to check whether it failed.

```go
err := client.Set(ctx, key, value, 0).Err()
// err = nil if stored
```

</div>

**Recommendation:** one client from `NewClient` (or `ParseURL` if you have a `REDIS_URL`), then `Ping` at startup. For reads, use `.Result()` and tell `redis.Nil` apart from other errors. Details in [Introduction & Setup](#redis--setup).

## Storing Strings (Set)

**What it is for:** cache, login sessions, OTP codes, locks between processes, config flags.

**Input:** `key`, `value` = string or number, `ttl` = time to live (for example `5*time.Minute`).

<div class="versions">

#### Without TTL

`Set` with `0` as the last argument stores the value **with no expiry**. If the key already exists, its value is overwritten.

- Numbers are stored as text: `Set(ctx, key, 42, 0)` stores `"42"`.
- A struct cannot be stored directly (error `can't marshal`). Convert it to JSON with `json.Marshal` first.

**Use it when:** data that really is permanent, for example configuration.

**Watch out:** `0` also **drops the old TTL**. Overwriting a key that had a TTL with `0` makes that key permanent.

```go
err := client.Set(ctx, key, value, 0).Err()
// TTL(key) = -1ns, never expires
```

#### With TTL ★

`Set` with a duration greater than 0. Redis deletes the key automatically when the time runs out.

- `SetEx(ctx, key, value, ttl)` does exactly the same, just with a different name. The difference is that `SetEx` rejects `0` (error `invalid expire time`).

**Use it when:** cache and temporary data (5-minute OTP, 30-minute session, 1-hour product cache). Almost all cache data should have a TTL so memory does not fill up.

```go
err := client.Set(ctx, key, value, ttl).
	Err()
// ttl = 5*time.Minute → TTL(key) = 5m0s
```

#### Only if missing (SetNX) ★

`SetNX` (*Not eXists*) stores **only if the key does not exist yet**. The result is a `bool`.

- `true`: stored, you were first.
- `false`: the key already exists and the old value is **not** changed. This is not an error (`err == nil`).

**Use it when:** a simple lock between processes or servers, preventing double submits, idempotency keys.

**Watch out:** always give it a TTL. With `0`, the lock is never released if the process holding it dies.

```go
ok, err := client.SetNX(
	ctx,
	"lock:order:1",
	workerID,
	30*time.Second,
).Result()
// first call: ok = true
// later (still locked): ok = false, err =
// nil
```

#### Only if it exists (SetXX)

`SetXX` (*eXists*) stores **only if the key already exists**. A missing key is not created.

**Use it when:** updating data that is still alive, for example session contents. A session that has expired must not "come back to life".

**Watch out:** like `Set`, a TTL of `0` drops the old TTL. A 30-minute session updated with `SetXX(..., 0)` becomes permanent. Use `redis.KeepTTL`.

```go
ok, err := client.SetXX(
	ctx,
	"session:abc",
	value,
	redis.KeepTTL,
).Result()
// key missing: ok = false, not created
// key exists: ok = true, value replaced
```

#### Replace the value, keep the TTL (KeepTTL)

`redis.KeepTTL` in the TTL position means: the value is replaced, but **the remaining time to live keeps running**.

**Use it when:** changing a session or shopping cart without changing when it expires.

**Watch out:** needs Redis 6.0 or newer. If the key does not exist yet, it is created **without** a TTL.

```go
err := client.Set(
	ctx,
	"session:abc",
	value,
	redis.KeepTTL,
).Err()
// TTL was 30m → after Set it is still about
// 30m
```

#### All options at once (SetArgs)

`SetArgs` combines every `SET` option in one struct:

- `Mode: "NX"` or `"XX"`: same as `SetNX`/`SetXX`.
- `TTL`, `ExpireAt` (a specific time), or `KeepTTL: true`.
- `Get: true`: returns the **old** value while storing the new one.

**Use it when:** you need a combination with no dedicated method, for example "replace the value and tell me the previous one".

**Watch out:** the result is often `redis.Nil` even though nothing failed. With `Get: true` on a new key, the value **is still stored**, but `err == redis.Nil` because there was no old value. With a rejected `Mode: "NX"`, `err` is also `redis.Nil`.

```go
old, err := client.SetArgs(
	ctx,
	key,
	value,
	redis.SetArgs{
		Get: true,
		TTL: ttl,
	},
).Result()
// new key: old = "", err = redis.Nil (still
// stored)
// existing key: old = previous value, err =
// nil
```

</div>

**Recommendation:** `Set` with a TTL for cache, `SetNX` with a TTL for locks, `redis.KeepTTL` when changing data whose TTL must stay the same. Details in [String & TTL](#redis--string).

## Reading Strings (Get)

**What it is for:** reading a cache, session, OTP, or counter value.

**Input:** `key`, `ttl` = new TTL, `keys` = several keys.

<div class="versions">

#### Get + check redis.Nil ★

`Get` reads the value as a `string`.

- Key missing or expired: `err == redis.Nil`.
- Any other error (for example a dropped connection) means Redis has a problem, not that the data is empty.

**Use it when:** the cache-aside pattern: `redis.Nil` → load from the database and store it in Redis; any other error → log it and go straight to the database.

```go
val, err := client.Get(ctx, key).Result()
// err == redis.Nil → cache miss
// err != nil      → Redis has a problem
```

#### Straight to a number

`StringCmd` has built-in conversions: `.Int()`, `.Int64()`, `.Float64()`, `.Bool()`, `.Bytes()`.

**Use it when:** the value really is a number, for example a counter or balance, so you do not need your own `strconv`.

**Watch out:** if the content is not a number, you get the error `strconv.Atoi: parsing "Eko": invalid syntax`. A missing key is still `redis.Nil`.

```go
n, err := client.Get(ctx, key).Int()
// "25" → n = 25
// "Eko" → err = strconv error
```

#### Read then delete (GetDel)

`GetDel` reads the value and deletes the key in **one** atomic command. Two concurrent requests can never both get the value.

**Use it when:** OTP codes or one-time tokens.

**Watch out:** needs Redis 6.2 or newer. The second call returns `redis.Nil`.

```go
otp, err := client.GetDel(ctx, "otp:08123").
	Result()
// first: otp = "482913", key deleted
// second: err = redis.Nil
```

#### Read and set the TTL (GetEx)

`GetEx` reads the value and sets a new TTL at the same time.

**Use it when:** a session that is extended every time it is used (sliding expiration).

**Watch out:** `GetEx(ctx, key, 0)` **removes** the TTL and makes the key permanent. Needs Redis 6.2 or newer.

```go
val, err := client.GetEx(
	ctx,
	"session:abc",
	30*time.Minute,
).Result()
// val = session contents, TTL back to 30m
```

#### Many keys at once (MGet)

`MGet` reads many keys in one command. The result is an `[]interface{}` in the same order as the requested keys.

- Existing keys hold a `string` (numbers become strings too).
- Missing keys hold `nil`, not an error.

**Use it when:** reading many cache entries at once, for example 20 products on one page. One round trip, not 20.

```go
vals, err := client.MGet(ctx, keys...).
	Result()
// keys = [name umur kosong] → [Eko 25
// <nil>]
```

</div>

**Recommendation:** `Get(...).Result()` with a `redis.Nil` check. `GetDel` for one-time data, `MGet` for many keys.

## Counters

**What it is for:** view or like counts, stock, rate limits, sequence numbers.

**Input:** `key`, `n` = size of the change, `window` = rate-limit period, `limit` = maximum requests per period.

<div class="versions">

#### Add 1 (Incr) ★

`Incr` increases the number by 1 and returns the **new value** (`int64`). A key that does not exist counts as 0, so the first result is 1.

- Atomic: 100 concurrent requests give exactly +100, with no race condition.

**Use it when:** views, likes, number of login attempts.

**Watch out:** if the key's content is not a number, you get the error `ERR value is not an integer or out of range`.

```go
views, err := client.Incr(
	ctx,
	"views:artikel:1",
).Result()
// 1, then 2, 3, ...
```

#### Add or subtract n

- `IncrBy(ctx, key, n)`: add `n`.
- `DecrBy(ctx, key, n)` and `Decr(ctx, key)`: subtract.
- All of them return the new value.

**Use it when:** stock, points, quotas.

**Watch out:** Redis does not reject negative numbers. `DecrBy` by 3 on an empty key gives `-3`. For stock that must not go negative, use `Watch` or a Lua script.

```go
stok, err := client.DecrBy(
	ctx,
	"stok:produk:1",
	n,
).Result()
// stock 10, n = 3 → 7
```

#### Decimal numbers (IncrByFloat)

`IncrByFloat` adds a decimal number (it can be negative) and returns a `float64`.

**Use it when:** fractional values, for example an average or a rating total.

**Watch out:** float is not suitable for money (rounding). Store money in its smallest unit (rupiah or cents) with `IncrBy`.

```go
saldo, err := client.IncrByFloat(
	ctx,
	"saldo:f",
	2.5,
).Result()
// 2.5, then + (-1.25) → 1.25
```

#### Counter per period (rate limit) ★

`Incr` and `ExpireNX` are sent together in `TxPipelined`:

- `Incr` counts the requests.
- `ExpireNX` sets the TTL **only if the key has no TTL yet**, which is on the first request. So the period is fixed, for example 1 minute from the first request.
- When the TTL runs out, the key disappears and the count starts again from 1.

**Use it when:** a "at most N requests per minute" limit per user or IP.

**Watch out:** do not use plain `Expire` on every request. The TTL keeps being reset, so a user who keeps sending requests never leaves the limit. `ExpireNX` needs Redis 7.0.

```go
var count *redis.IntCmd
_, err := client.TxPipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	count = pipe.Incr(ctx, "rate:user:1")
	pipe.ExpireNX(
		ctx,
		"rate:user:1",
		window,
	)
	return nil
})
allowed := count.Val() <= limit
// count.Val() = 1, 2, 3, ... the TTL keeps
// running from the first request
// allowed = false → reject the request
// (HTTP 429)
```

</div>

**Recommendation:** `Incr`/`IncrBy` for every counter, and `Incr` + `ExpireNX` for rate limiting. Details in [String & TTL](#redis--string).

## TTL and deleting keys

**What it is for:** controlling when data expires, checking the remaining time, and deleting cache that is no longer valid.

**Input:** `key`, `keys` = several keys, `ttl` = duration.

<div class="versions">

#### Set a TTL (Expire) ★

`Expire` sets or replaces the TTL of a key that **already exists**. The result is a `bool`.

- `true`: TTL set. `false`: the key does not exist.
- `ExpireAt(ctx, key, when)`: expire at a specific time (`time.Time`), for example midnight.

**Use it when:** giving a TTL to a key created by a command without one, for example a Hash, List, or Set.

**Watch out:** a later `Set` on the same key (with TTL `0`) drops this TTL again.

```go
ok, err := client.Expire(ctx, key, ttl).
	Result()
// key exists: ok = true; key missing: ok =
// false
```

#### Check remaining time (TTL)

`TTL` returns the key's remaining lifetime as a `time.Duration`. There are two special values:

- `-1` (printed `-1ns`): the key exists but **has no TTL** (permanent).
- `-2` (printed `-2ns`): the key **does not exist**.

**Use it when:** showing "code valid for X more seconds", or finding keys that were never given a TTL.

```go
sisa, err := client.TTL(ctx, key).Result()
// 9s, or -1ns (permanent), or -2ns
// (missing)
```

#### Remove the TTL (Persist)

`Persist` removes the TTL so the key becomes permanent. The result is `true` if a TTL was removed, `false` if the key has no TTL or does not exist.

**Use it when:** temporary data becomes permanent, for example a draft that finally gets saved.

```go
ok, err := client.Persist(ctx, key).Result()
// ok = true, TTL(key) = -1ns
```

#### Delete (Del) ★

`Del` deletes one or many keys and returns **how many keys were actually deleted**.

- Missing keys are skipped, not an error.

**Use it when:** invalidating cache after data in the database changes.

```go
n, err := client.Del(ctx, keys...).Result()
// keys = [a tidak-ada] → n = 1
```

#### Delete without blocking Redis (Unlink)

`Unlink` gives the same result as `Del`, but the key's memory is freed in the background. Redis is not held up while deleting a very large key.

**Use it when:** deleting a List, Set, or Hash with millions of items. For small keys, `Del` and `Unlink` are the same.

```go
n, err := client.Unlink(ctx, keys...).
	Result()
// n = number of keys deleted
```

#### Check existence (Exists)

`Exists` returns the **number** of keys that exist from the given list (`int64`), not a `bool`.

**Use it when:** a quick check without reading the value, for example whether a token is already blacklisted.

**Watch out:** the same key written twice is counted twice (`Exists(a, a)` = 2). For one key, compare with `== 1`.

```go
n, err := client.Exists(ctx, key).Result()
// 1 = exists, 0 = missing
```

</div>

**Recommendation:** set a TTL when storing (`Set` with a TTL), `Expire` for other data types, and `Del` for invalidation. Use `Unlink` for large keys.

## Finding keys

**What it is for:** deleting all cache that belongs to one user, counting active sessions, cleaning up old keys.

**Input:** `pattern` = key pattern (for example `"session:*"`), `cursor` = scan position (starts at 0).

<div class="versions">

#### Keys

`Keys` returns **every** key that matches the pattern in one command. `*` matches any text, `?` matches one character.

**Use it when:** only in development or in `redis-cli`, to look at a small database.

**Watch out:** do not use it in production. Redis checks every key at once, and all other clients wait meanwhile. With millions of keys, Redis can be held up for seconds.

```go
keys, err := client.Keys(ctx, pattern).
	Result()
// [session:1 session:2 ...]
```

#### Scan with a cursor ★

`Scan` fetches keys a little at a time. Each call returns some keys and the next `cursor`.

- Start with cursor `0`, then repeat with the returned cursor until the cursor is `0` again.
- The last number (`100`) is only a **hint** for the page size, not an exact limit.
- Redis keeps serving other clients between calls.

**Use it when:** finding or deleting keys in production.

**Watch out:** a page can be **empty** while the cursor is not 0 yet. Do not stop on an empty result; stop when the cursor is 0. The same key can also show up twice.

```go
var cursor uint64
for {
	keys, next, err := client.Scan(
		ctx,
		cursor,
		pattern,
		100,
	).Result()
	if err != nil {
		break
	}
	if len(keys) > 0 {
		// example: delete the keys found
		client.Unlink(ctx, keys...)
	}
	cursor = next
	if cursor == 0 {
		break
	}
}
```

#### ScanIterator ★

A short version of the `Scan` loop. `Iterator()` handles the cursor itself, and `it.Next` returns one key per iteration.

- After the loop, check `it.Err()`.
- `ScanType(ctx, cursor, pattern, n, "hash")` only fetches keys of a given type.

**Use it when:** the same as `Scan`, but with shorter code that cannot get the cursor wrong.

```go
it := client.Scan(ctx, 0, pattern, 100).
	Iterator()
for it.Next(ctx) {
	// example: delete each key
	client.Unlink(ctx, it.Val())
}
err := it.Err()
```

</div>

**Recommendation:** `Scan` or `ScanIterator` in production, never `Keys`. For the contents of one large Set, Hash, or Sorted Set, use `SScan`, `HScan`, or `ZScan` in the same way.

## Hash

**What it is for:** storing an object with several fields under one key, for example a user profile or shopping cart, and reading or changing just one field.

**Input:** `key` = for example `"user:1"`, `user` = `User`, `field`, `fields` = field names. **Result:** `var u User`.

<div class="versions">

#### Field, value pairs

`HSet` with a sequence of `field, value, field, value, ...`. The result is the number of **new** fields (fields that were only updated are not counted).

**Use it when:** storing one or two fields, for example changing just the name.

```go
n, err := client.HSet(
	ctx,
	key,
	"name",
	"Eko",
	"email",
	"eko@example.com",
).Result()
// n = 2 if the fields are new, 0 if only
// updated
```

#### From a map

`HSet` with a `map[string]interface{}`. Each map key becomes a field.

**Use it when:** the fields are decided at runtime, for example only the fields the client sent.

**Watch out:** field order in Redis is not guaranteed, just like a Go map.

```go
n, err := client.HSet(
	ctx,
	key,
	map[string]interface{}{
		"name": "Budi",
		"age":  25,
	},
).Result()
// n = 2
```

#### From a struct ★

`HSet` with a struct (or a pointer to a struct). Every field tagged `redis:"..."` becomes a Hash field. Fields without a tag, or tagged `redis:"-"`, are skipped.

**Use it when:** storing a whole object, for example a cached user profile. Field names stay consistent with the struct used for reading.

**Watch out:** empty fields **are stored too** as `""` or `0`, and overwrite the old values. `HSet(key, User{Name: "B"})` clears an existing `email`.

```go
n, err := client.HSet(ctx, key, user).
	Result()
// User{ID:"3", Name:"Joko",
// Email:"joko@example.com", Age:30} → n = 4
```

#### One field (HGet)

`HGet` reads just one field, without sending the other fields over the network.

- Field or key missing: `err == redis.Nil`.

**Use it when:** you only need one value, for example a name to display.

```go
name, err := client.HGet(ctx, key, "name").
	Result()
// "Eko"; field missing → err = redis.Nil
```

#### All fields (HGetAll)

`HGetAll` reads every field as a `map[string]string`.

**Use it when:** you need the whole object and have no struct, or the fields are dynamic.

**Watch out:** a missing key does **not** give `redis.Nil`. You get an empty map and `err == nil`. Check with `len(m) == 0`.

```go
m, err := client.HGetAll(ctx, key).Result()
// map[email:eko@example.com id:1 name:Eko]
// key missing: map[], err = nil
```

#### Straight into a struct (Scan) ★

`.Scan(&u)` fills the `HGetAll` result into a struct using the `redis:"..."` tags. Text is converted to the field's type automatically (`"30"` → `Age: 30`).

- `HMGet(ctx, key, "name", "age").Scan(&u)` fills only the requested fields.

**Use it when:** reading a cached object. The counterpart of "From a struct".

**Watch out:** missing key → the struct stays empty and `err == nil`, so check it first (for example `u.ID == ""`). If a field's content does not match its type (`"abc"` into an `int`), `Scan` returns an error.

```go
err := client.HGetAll(ctx, key).Scan(&u)
// u = {ID:3 Name:Joko
// Email:joko@example.com Age:30}
```

#### Add to a field's number (HIncrBy)

`HIncrBy` atomically adds to the number in one field and returns the new value. A missing field counts as 0.

**Use it when:** a counter per object, for example a user's login count or the number of items in a cart.

```go
n, err := client.HIncrBy(
	ctx,
	key,
	"login_count",
	1,
).Result()
// 1, then 2, 3, ...
```

</div>

**Recommendation:** store with a struct, read with `HGetAll(...).Scan(&u)`, and change one field with `HSet` pairs or `HIncrBy`. The TTL applies to the whole Hash key (`Expire`), not per field. Details in [Hash](#redis--hash).

## List (queues)

**What it is for:** simple job queues, latest logs, activity history.

**Input:** `queue` = list name, `job`, `jobs` = job contents, `n` = how many to keep, `timeout` = how long to wait.

<div class="versions">

#### Queue: RPush + LPop ★

`RPush` adds on the right (back), `LPop` takes and removes from the left (front). The result is a FIFO queue: first in, first out.

- `RPush` returns the current length of the list.
- `LPop` on an empty list: `err == redis.Nil`.

**Use it when:** a job queue processed in order.

```go
err := client.RPush(ctx, queue, jobs...).
	Err()
job, err := client.LPop(ctx, queue).Result()
// [job-1 job-2 job-3] → job = "job-1"
```

#### Stack: RPush + RPop

`RPop` takes from the right, so the **last** item in comes out first (LIFO).

**Use it when:** "undo" history, or taking the newest item first.

**Watch out:** `LPush` with several values pushes them one by one to the front, so the order is reversed (`LPush a b c` → `[c b a]`).

```go
err := client.RPush(
	ctx,
	queue,
	"a",
	"b",
	"c",
).Err()
item, err := client.RPop(ctx, queue).
	Result()
// item = "c"
```

#### Worker waiting for jobs (BLPop) ★

`BLPop` is like `LPop`, but if the list is empty it **waits** until an item arrives or until `timeout`.

- The result is `[]string{keyName, value}`, because it can wait on several keys at once.
- Timeout reached: `err == redis.Nil`. A timeout of `0` means wait forever.

**Use it when:** a worker that runs continuously. No need to poll `LPop` over and over.

**Watch out:** each `BLPop` call holds one connection from the pool while it waits.

```go
res, err := client.BLPop(
	ctx,
	timeout,
	queue,
).Result()
// job available: res = [jobs job-1]
// timeout: err = redis.Nil
```

#### Keep the latest N: LPush + LTrim

`LPush` puts the new item at the front, then `LTrim(ctx, key, 0, n-1)` drops every item outside positions 0 to n-1.

**Use it when:** latest logs, recent notifications, search history. The list never grows beyond `n`.

```go
err := client.LPush(ctx, "logs", entry).
	Err()
err = client.LTrim(
	ctx,
	"logs",
	0,
	int64(n-1),
).Err()
// n = 3 → only the 3 newest logs remain
```

#### A queue that does not lose jobs (LMove)

`LMove` takes an item from one list and puts it in another list in one atomic step.

- The job is moved to a `processing` list first, then removed with `LRem` once it is done.
- If the worker dies halfway, the job is still in `processing` and can be processed again.
- `BLMove` is the waiting version.

**Use it when:** jobs that must not be lost even if the worker crashes.

```go
job, err := client.LMove(
	ctx,
	queue,
	"processing",
	"LEFT",
	"RIGHT",
).Result()
// ... process the job ...
err = client.LRem(
	ctx,
	"processing",
	1,
	job,
).Err()
```

</div>

**Recommendation:** `RPush` + `BLPop` for a simple worker, `LMove` when jobs must not be lost. For a queue that needs completion acknowledgements and many consumers, use a Stream. Details in [List](#redis--list).

## Set and Sorted Set

**What it is for:** a Set for unique collections (tags, likes, unique visitors). A Sorted Set for ranked data (leaderboards, priority queues).

**Input:** `key`, `member`, `members`, `score`, `n` = how many from the top.

<div class="versions">

#### Add to a Set (SAdd)

`SAdd` adds one or many members. Duplicates are ignored. The result is the number of **new** members.

**Use it when:** storing who liked a post, article tags, or unique daily visitors.

```go
n, err := client.SAdd(
	ctx,
	"likes:post:1",
	members...,
).Result()
// [go redis docker] → 3; add [go k8s] → 1
```

#### Check a member (SIsMember) ★

`SIsMember` checks one member and returns a `bool`. A missing key gives `false`, not an error.

- `SMIsMember(ctx, key, a, b)` checks many members at once → `[]bool`.

**Use it when:** "has this user already liked it?", "is this token on the blacklist?". Fast even when the Set holds millions of members.

```go
liked, err := client.SIsMember(
	ctx,
	"likes:post:1",
	member,
).Result()
// true / false
```

#### All members (SMembers)

`SMembers` returns every member as a `[]string`. The order is random. A missing key gives an empty slice.

- `SCard` returns just the number of members.

**Use it when:** small Sets, for example one article's tags.

**Watch out:** for large Sets (thousands of members or more), use `SScan` so Redis is not held up.

```go
tags, err := client.SMembers(
	ctx,
	"tags:artikel:1",
).Result()
// [redis go docker], random order
```

#### Add to a Sorted Set (ZAdd) ★

`ZAdd` adds a member with a score. If the member already exists, its score is **replaced**. The result is the number of new members (a score update counts as 0).

**Use it when:** storing a score that simply gets replaced, for example a player's latest score or a job's scheduled time.

```go
n, err := client.ZAdd(ctx, "scores",
	redis.Z{Score: score, Member: member},
).Result()
// new member → 1; existing member → 0,
// score replaced
```

#### Add to the score (ZIncrBy) ★

`ZIncrBy` atomically adds to the score and returns the new score (`float64`). A member that does not exist yet starts from 0.

**Use it when:** points that keep growing, for example total points or views per article for a "most popular" list.

```go
newScore, err := client.ZIncrBy(
	ctx,
	"scores",
	15,
	member,
).Result()
// 95 + 15 → 110
```

#### Keep the highest score (ZAddGT)

`ZAddGT` replaces the score **only if the new score is greater**. A lower score is ignored.

**Use it when:** personal records (high scores). No need to read the old score first.

**Watch out:** members that do not exist yet **are still added**. GT only restricts updates, not additions.

```go
n, err := client.ZAddGT(ctx, "highscore",
	redis.Z{Score: score, Member: member},
).Result()
// old score 100: 80 → ignored, 120 →
// replaced
```

#### Top N (ZRevRangeWithScores) ★

`ZRevRangeWithScores` reads positions `0` to `n-1` from the **highest** score, together with the scores (`[]redis.Z`).

- `z.Member` has type `interface{}` (holding a string), `z.Score` has type `float64`.
- The newer, more flexible version: `ZRangeArgsWithScores` with `Rev: true`, which can also query by score range (`ByScore`).

**Use it when:** a top-10 leaderboard, best-selling products.

```go
top, err := client.ZRevRangeWithScores(
	ctx,
	"scores",
	0,
	int64(n-1),
).Result()
// n = 3 → [{120 Eko} {110 Joko} {90 Budi}]
```

#### Rank of one member (ZRevRank)

`ZRevRank` returns the member's position counted from the highest score, **starting at 0**. `ZRank` counts from the lowest score.

- Member missing: `err == redis.Nil`.

**Use it when:** "your rank: 15". Display `rank+1`.

```go
rank, err := client.ZRevRank(
	ctx,
	"scores",
	member,
).Result()
// first place → rank = 0
```

</div>

**Recommendation:** `SIsMember` for membership checks, `ZIncrBy` + `ZRevRangeWithScores` for leaderboards. Details in [Set](#redis--set) and [Sorted Set](#redis--sorted-set).

## Pipeline and transaction

**What it is for:** sending many commands in one round trip to be fast, or running them as one block that other clients cannot interleave with.

**Input:** `ids` = list of product ids, `ttl`, `key`, `qty` = quantity bought.

<div class="versions">

#### Pipelined ★

Every command inside the function is collected, then sent all at once when the function returns. One network round trip, not N.

- Keep each `*Cmd` in a variable, then read its result **after** `Pipelined` finishes.
- `err` holds the error of the first command that failed.

**Use it when:** writing or reading lots of independent data, for example caching 1000 products.

**Watch out:** a `Get` on a missing key makes `err == redis.Nil`, even though the other commands ran fine. Check errors per command with `cmd.Err()`.

```go
var name *redis.StringCmd
cmds, err := client.Pipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	pipe.Set(ctx, "name", "Eko", 0)
	name = pipe.Get(ctx, "name")
	return nil
})
val := name.Val()
// len(cmds) = 2, val = "Eko"
```

#### Manual pipeline + Exec

`client.Pipeline()` creates a pipeline without a function. Add commands whenever you like, then send them with `Exec`.

**Use it when:** the commands are added inside a loop or across several functions.

**Watch out:** nothing is sent before `Exec`. If you forget to call it, nothing is stored.

```go
pipe := client.Pipeline()
for _, id := range ids {
	pipe.SetEx(
		ctx,
		"product:"+id,
		"data-"+id,
		ttl,
	)
}
cmds, err := pipe.Exec(ctx)
// len(cmds) = len(ids)
```

#### TxPipelined (MULTI/EXEC)

Same as `Pipelined`, but wrapped in `MULTI ... EXEC`. The commands run in order as one block, with no commands from other clients in between.

**Use it when:** several writes that must appear to change together, for example `Incr` + `ExpireNX`.

**Watch out:** **there is no rollback**. If one command fails (for example `Incr` on text), the other commands in the block still run.

```go
_, err := client.TxPipelined(ctx, func(
	pipe redis.Pipeliner,
) error {
	pipe.DecrBy(ctx, "poin:a", 10)
	pipe.IncrBy(ctx, "poin:b", 10)
	return nil
})
```

#### Watch: check first, then write ★

`Watch` watches a key. Inside the function, read with `tx`, check your condition, then write with `tx.TxPipelined`.

- If another client changes the watched key before `EXEC`, the transaction is cancelled with `redis.TxFailedErr` and nothing is written. Retry a few times.
- This is *optimistic locking*: the key is not locked, only checked at write time.

**Use it when:** stock, balances, or quotas that must not go negative.

```go
err := client.Watch(ctx, func(
	tx *redis.Tx,
) error {
	stok, err := tx.Get(ctx, key).Int()
	if err != nil {
		return err
	}
	if stok < qty {
		return errors.New(
			"stok tidak cukup",
		)
	}
	_, err = tx.TxPipelined(ctx, func(
		pipe redis.Pipeliner,
	) error {
		pipe.DecrBy(ctx, key, int64(qty))
		return nil
	})
	return err
}, key)
// changed by someone else in the middle →
// err = redis.TxFailedErr
```

</div>

**Recommendation:** `Pipelined` for speed, `Watch` + `TxPipelined` when the decision to write depends on a value you read. Details in [Pipeline & Transaction](#redis--pipeline-transaction).

## Pub/Sub and Stream

**What it is for:** sending messages between services. Pub/Sub for real-time notifications that may be lost. Stream for jobs that must be done and acknowledged.

**Input:** `channel`, `payload` = message contents, `order` = order data (`map[string]interface{}`), `msgID` = stream message ID.

<div class="versions">

#### Publish

`Publish` sends a message to every subscriber that is **currently** listening on the channel. The result is the number of subscribers that received it.

**Use it when:** telling every server to clear its local cache, chat notifications, or real-time updates to WebSockets.

**Watch out:** messages are not stored. If there are no subscribers yet, the result is `0` and the message is lost.

```go
n, err := client.Publish(
	ctx,
	channel,
	payload,
).Result()
// n = 0 → nobody is listening, message lost
```

#### Subscribe + Channel() ★

`Subscribe` registers on the channel, `Receive` waits for the subscribe confirmation, then `Channel()` gives a Go channel that you read with `for range`.

- `Receive` makes sure the subscription is active before any `Publish`. Without it, the first message can be missed.
- The loop stops after `pubSub.Close()`.

**Use it when:** a listener that keeps running in the background.

```go
pubSub := client.Subscribe(ctx, channel)
_, err := pubSub.Receive(ctx)
for msg := range pubSub.Channel() {
	// notif halo
	fmt.Println(msg.Channel, msg.Payload)
}
```

#### Send a job to a Stream (XAdd) ★

`XAdd` adds a message to a Stream and returns its ID (time in milliseconds + a sequence number). The message is **kept** until it is deleted.

- `MaxLen`: keep only the N newest messages (`Approx: true` is cheaper).

**Use it when:** jobs that must not be lost even while the consumer is down, for example sending email or processing payments.

```go
id, err := client.XAdd(ctx, &redis.XAddArgs{
	Stream: "orders",
	MaxLen: 10000,
	Values: order,
}).Result()
// id = "1733…-0"
```

#### Read as a consumer group (XReadGroup) ★

`XReadGroup` reads messages that have not been given to anyone in the group yet (`">"`).

- Within one group, each message goes to only **one** consumer, so the work is shared.
- `Block`: wait if empty. Time runs out → `err == redis.Nil`.
- Create the group once with `XGroupCreateMkStream(ctx, "orders", "group-1", "0")`. If it already exists, you get a `BUSYGROUP` error that is safe to ignore.

**Use it when:** several workers share a job queue.

```go
res, err := client.XReadGroup(
	ctx,
	&redis.XReadGroupArgs{
		Group:    "group-1",
		Consumer: "consumer-1",
		Streams:  []string{"orders", ">"},
		Count:    10,
		Block:    5 * time.Second,
	},
).Result()
// res[0].Messages[0].Values =
// map[order_id:1 total:50000]
```

#### Acknowledge completion (XAck)

`XAck` marks a message as processed. Until it is acked, the message is **pending** under the consumer that read it.

- Result `1` = success, `0` = already acked before.
- Your own pending messages can be read again with `Streams: {"orders", "0"}`.

**Use it when:** every time a job finishes. Messages that are never acked can be taken over by another consumer with `XAutoClaim`.

```go
n, err := client.XAck(
	ctx,
	"orders",
	"group-1",
	msgID,
).Result()
// 1 the first time, 0 if repeated
```

#### Read every message (XRead)

`XRead` reads without a consumer group. Every reader receives **all** messages.

- `"0"` = from the beginning, `"$"` = only messages newer than this command.
- Redis does not remember the read position. Store the last ID yourself.

**Use it when:** every service must see every event, for example an audit log or synchronisation.

```go
res, err := client.XRead(
	ctx,
	&redis.XReadArgs{
		Streams: []string{"orders", "0"},
		Count:   100,
	},
).Result()
// Block with "$" and no new messages → err
// = redis.Nil
```

</div>

**Recommendation:** Pub/Sub for notifications that may be lost, Stream + consumer group + `XAck` for jobs that must be done. Details in [Stream](#redis--stream) and [Pub/Sub](#redis--pubsub).
