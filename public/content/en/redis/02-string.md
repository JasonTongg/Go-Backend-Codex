A String stores one value per key. A TTL makes the key get deleted automatically after a set time.

**Used for:** caching, login sessions, OTP codes.

```go
// store it, automatically removed after 3 seconds
client.SetEx(ctx, "name", "Eko Kurniawan", time.Second*3)

// read it
result, err := client.Get(ctx, "name").Result()
// result = "Eko Kurniawan", err = nil

time.Sleep(time.Second * 5)

// after it expires
result, err = client.Get(ctx, "name").Result()
// err = redis.Nil (key does not exist)
```

Check for a missing key with `if err == redis.Nil { ... }`.

## What is a TTL?

TTL (*Time To Live*) is **how much longer a key will live**. When the countdown runs out, Redis deletes the key by itself, no `Del` needed.

```go
client.SetEx(ctx, "name", "Eko", 10*time.Second)
fmt.Println(client.TTL(ctx, "name").Val()) // 10s

time.Sleep(4 * time.Second)
fmt.Println(client.TTL(ctx, "name").Val()) // 6s, still counting down

// after 10 seconds: the key is gone, Get returns redis.Nil
```

| `TTL` result | Meaning |
| --- | --- |
| a positive value, e.g. `6s` | the key exists and will disappear after that time |
| `-1` (prints as `-1ns`) | the key exists but **has no TTL**, so it is permanent |
| `-2` (prints as `-2ns`) | the key **does not exist** (expired or never created) |

Real examples: an OTP code valid for 5 minutes, a login session for 30 minutes, a product cache for 1 hour.

## SetEx parameters

```go
client.SetEx(ctx, "name", "Eko Kurniawan", time.Second*3)
//           ①    ②       ③                ④
```

| No | Parameter | Type | What it holds |
| --- | --- | --- | --- |
| ① | `ctx` | `context.Context` | The command's context, for timeouts or cancellation. Usually `context.Background()`. |
| ② | `key` | `string` | The key name. Use a prefix, e.g. `"otp:08123"` or `"session:abc"`. |
| ③ | `value` | `interface{}` | The value to store: a `string`, number, `bool`, or `[]byte`. Convert a struct to JSON first with `json.Marshal`. |
| ④ | `expiration` | `time.Duration` | How long the key lives, e.g. `time.Second*3`, `5*time.Minute`, `24*time.Hour`. Must be greater than 0; `0` returns the error `invalid expire time`. |

It returns a `*redis.StatusCmd`. On success, `.Val()` is `"OK"`. Check for failure with `.Err()`:

```go
if err := client.SetEx(ctx, "otp:08123", "482913", 5*time.Minute).Err(); err != nil {
	// failed to store, e.g. Redis is down
}
```

## Set, SetEx, SetNX, and SetXX

| Method | When it stores | Meaning of `expiration` | `.Val()` result |
| --- | --- | --- | --- |
| `Set(ctx, key, value, expiration)` | always, overwriting the old value | `0` = no expiry, `redis.KeepTTL` = keep the old TTL | `"OK"` |
| `SetEx(ctx, key, value, expiration)` | always, overwriting the old value | must be greater than 0 | `"OK"` |
| `SetNX(ctx, key, value, expiration)` | only if the key **does not exist** | `0` = no expiry | `true` if stored |
| `SetXX(ctx, key, value, expiration)` | only if the key **already exists** | `0` = no expiry | `true` if stored |

```go
client.Set(ctx, "name", "Eko", 0)              // never expires
client.Set(ctx, "name", "Eko", 10*time.Minute) // same as SetEx

ok := client.SetNX(ctx, "lock:order:1", "worker-1", 30*time.Second).Val()
// ok = true  → lock acquired
// ok = false → already locked by another process
```

### Step by step: Set vs SetNX vs SetXX

| Method | Key does not exist | Key exists |
| --- | --- | --- |
| `Set` | stored | **overwritten** |
| `SetNX` (*Not eXists*) | stored | **rejected**, old value stays |
| `SetXX` (*eXists*) | **rejected**, key not created | overwritten |

```go
client.Del(ctx, "name") // start empty

client.SetXX(ctx, "name", "Eko", 0).Val()  // false: key does not exist, rejected
client.SetNX(ctx, "name", "Eko", 0).Val()  // true: key does not exist, stored → "Eko"
client.SetNX(ctx, "name", "Budi", 0).Val() // false: key exists, stays "Eko"
client.SetXX(ctx, "name", "Joko", 0).Val() // true: key exists, overwritten → "Joko"
client.Set(ctx, "name", "Rully", 0).Val()  // "OK": Set just overwrites → "Rully"
```

- `Set`: the most common; use it when you don't care whether the key exists (caching).
- `SetNX`: first one wins. For locks and preventing double submits.
- `SetXX`: only updates data that still exists, e.g. a session that has not expired yet.

### `0` or `redis.KeepTTL` when overwriting a key

The difference only shows when the key you overwrite **already has a TTL**. Say the key `name` has 10 seconds left, and you change its value:

```go
client.SetEx(ctx, "name", "Eko", 10*time.Second)

// 0: the old TTL is DROPPED, the key becomes permanent
client.Set(ctx, "name", "Budi", 0)
client.TTL(ctx, "name").Val() // -1ns (never expires)

// redis.KeepTTL: value replaced, the remaining 10 seconds KEEP running
client.Set(ctx, "name", "Budi", redis.KeepTTL)
client.TTL(ctx, "name").Val() // ~10s
```

| 4th parameter of `Set` | Value | Old TTL |
| --- | --- | --- |
| `0` | replaced | dropped, key becomes permanent |
| `redis.KeepTTL` | replaced | kept, the countdown continues |
| `5*time.Second` | replaced | replaced with a fresh 5 seconds |

When to use `KeepTTL`: updating a login session's contents (such as a shopping cart) without changing when it expires. With `0` the session would never expire, which is usually a bug. `KeepTTL` needs Redis 6.0 or newer.

## Reading values

| Method | Purpose | Result |
| --- | --- | --- |
| `Get(ctx, key)` | read the value | `*StringCmd`; error `redis.Nil` if the key does not exist |
| `GetDel(ctx, key)` | read, then delete right away | `*StringCmd` |
| `GetEx(ctx, key, expiration)` | read and set a new TTL at the same time | `*StringCmd` |
| `MGet(ctx, key1, key2, ...)` | read many keys at once | `*SliceCmd`; missing keys are `nil` |
| `GetRange(ctx, key, start, end)` | read part of the text | `*StringCmd` |
| `StrLen(ctx, key)` | text length | `*IntCmd` |

`GetDel` and `GetEx` need Redis 6.2 or later.

A `*StringCmd` result can be converted straight to other types:

```go
name, err := client.Get(ctx, "name").Result()      // string
umur, err := client.Get(ctx, "umur").Int()         // int
saldo, err := client.Get(ctx, "saldo").Float64()   // float64

if err == redis.Nil {
	// the key does not exist or has expired
}

// GetDel: read then delete, good for a one-time OTP code
otp, err := client.GetDel(ctx, "otp:08123").Result()

// GetEx: read and extend the session lifetime to 30 minutes
sesi, err := client.GetEx(ctx, "session:abc", 30*time.Minute).Result()

// MGet: read many keys at once, missing keys hold nil
nilai := client.MGet(ctx, "name", "umur", "saldo").Val() // []interface{}

// GetRange: read part of the text, position 0 to 2 (inclusive)
client.Set(ctx, "name", "Eko Kurniawan", 0)
client.GetRange(ctx, "name", 0, 2).Val() // "Eko"

// StrLen: length of the text in bytes
client.StrLen(ctx, "name").Val() // 13
```

## Many keys and editing text

```go
client.MSet(ctx, "a", "1", "b", "2")                         // key, value pairs
client.MSet(ctx, map[string]interface{}{"a": "1", "b": "2"}) // or use a map
client.MGet(ctx, "a", "b", "c").Val()                        // [1 2 <nil>]

client.Append(ctx, "name", " Kurniawan") // add to the end, returns the new length
client.SetRange(ctx, "name", 0, "Joko")  // overwrite starting at position 0
```

`MSet` cannot set a TTL. If you need one, use `SetEx` for each key (it can run inside a pipeline).

## Number counters

A value holding a number can be increased or decreased directly in Redis. If the key does not exist yet, it counts as 0.

| Method | Purpose | `.Val()` result |
| --- | --- | --- |
| `Incr(ctx, key)` | add 1 | new value (`int64`) |
| `IncrBy(ctx, key, n)` | add n | new value (`int64`) |
| `Decr(ctx, key)` | subtract 1 | new value (`int64`) |
| `DecrBy(ctx, key, n)` | subtract n | new value (`int64`) |
| `IncrByFloat(ctx, key, n)` | add a decimal number | new value (`float64`) |

```go
client.Incr(ctx, "views:artikel:1").Val()       // 1, then 2, 3, ...
client.IncrBy(ctx, "views:artikel:1", 10).Val() // 13

// Decr: subtract 1, e.g. when a like is taken back
client.Set(ctx, "likes:artikel:1", 10, 0)
client.Decr(ctx, "likes:artikel:1").Val()      // 9

// DecrBy: subtract n at once
client.DecrBy(ctx, "likes:artikel:1", 4).Val() // 5

// IncrByFloat: add a decimal number
client.IncrByFloat(ctx, "saldo", 2.5).Val() // 2.5 if saldo did not exist
```

Used for view or like counters, and for rate limiting.

## Managing TTL and deleting keys

| Method | Purpose | `.Val()` result |
| --- | --- | --- |
| `Expire(ctx, key, duration)` | set or change the TTL | `true` if the key exists |
| `ExpireAt(ctx, key, time)` | expire at a specific time (`time.Time`) | `true` if the key exists |
| `TTL(ctx, key)` | remaining lifetime | `time.Duration` |
| `Persist(ctx, key)` | remove the TTL, the key becomes permanent | `true` if the TTL was removed |
| `Del(ctx, key1, key2, ...)` | delete keys | number of keys deleted |
| `Exists(ctx, key1, key2, ...)` | check whether keys exist | number of keys that exist |

```go
client.Set(ctx, "name", "Eko", 0)
client.Expire(ctx, "name", 10*time.Second)

sisa := client.TTL(ctx, "name").Val() // 10s, then 9s, 8s, ...

// ExpireAt: expire at an exact time, here 1 hour from now
client.ExpireAt(ctx, "name", time.Now().Add(time.Hour)).Val() // true

// Persist: drop the TTL, the key is permanent again
client.Persist(ctx, "name").Val() // true
client.TTL(ctx, "name").Val()     // -1ns

// Exists: count how many of the keys exist
client.Exists(ctx, "name", "tidak-ada").Val() // 1

// Del: delete several keys, returns how many were deleted
client.Del(ctx, "name", "tidak-ada").Val() // 1
```

`TTL` has two special values: `-1` means the key exists but has no TTL, and `-2` means the key does not exist. In Go, check them with `sisa == -1` or `sisa == -2` (printed as `-1ns` and `-2ns`).
