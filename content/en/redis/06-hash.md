A Hash stores several **field → value** pairs under one key, similar to a struct or a single table row.

**Used for:** caching user profiles or other objects with multiple fields.

```go
client.HSet(ctx, "user:1", "id", "1")
client.HSet(ctx, "user:1", "name", "Eko")
client.HSet(ctx, "user:1", "email", "eko@example.com")

// all fields, as a map[string]string
user := client.HGetAll(ctx, "user:1").Val()
user["name"]  // "Eko"
user["email"] // "eko@example.com"

client.Del(ctx, "user:1")
```

A single field can be read with `client.HGet(ctx, "user:1", "name")` without fetching the other fields.

## Storing many fields at once

`HSet` accepts many fields in one command. It returns an `int64`: the number of **new** fields added (fields that were only updated are not counted).

```go
// 1. field, value pairs
client.HSet(ctx, "user:1", "id", "1", "name", "Eko", "email", "eko@example.com") // 3

// 2. map
client.HSet(ctx, "user:2", map[string]interface{}{
	"id":   "2",
	"name": "Budi",
	"age":  25,
}) // 3

// 3. struct with `redis` tags
type User struct {
	ID    string `redis:"id"`
	Name  string `redis:"name"`
	Email string `redis:"email"`
	Age   int    `redis:"age"`
}
client.HSet(ctx, "user:3", User{ID: "3", Name: "Joko", Email: "joko@example.com", Age: 30}) // 4

// an existing field is only updated
client.HSet(ctx, "user:1", "name", "Eko Kurniawan") // 0
```

With a struct, only fields that have a `redis:"..."` tag are stored. Use `redis:"-"` to skip a field.

## Other Hash methods

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `HGet(ctx, key, field)` | read one field | `string` (`redis.Nil` if missing) |
| `HMGet(ctx, key, field...)` | read several fields | `[]interface{}` (`nil` for missing ones) |
| `HGetAll(ctx, key)` | read all fields | `map[string]string` |
| `HExists(ctx, key, field)` | check whether a field exists | `bool` |
| `HLen(ctx, key)` | number of fields | `int64` |
| `HKeys(ctx, key)` | all field names | `[]string` |
| `HVals(ctx, key)` | all values | `[]string` |
| `HDel(ctx, key, field...)` | delete fields | `int64` number deleted |
| `HSetNX(ctx, key, field, value)` | store a field only if it **does not exist** | `bool` |
| `HIncrBy(ctx, key, field, n)` | add a whole number to a field | `int64` new value |
| `HIncrByFloat(ctx, key, field, n)` | add a decimal number | `float64` new value |

```go
client.HGet(ctx, "user:1", "name").Val()                      // "Eko Kurniawan"
client.HMGet(ctx, "user:1", "name", "email", "phone").Val()    // [Eko Kurniawan eko@example.com <nil>]
client.HGetAll(ctx, "user:1").Val()                           // map[email:eko@example.com id:1 name:Eko Kurniawan]
client.HExists(ctx, "user:1", "phone").Val()                   // false
client.HLen(ctx, "user:1").Val()                               // 3
client.HKeys(ctx, "user:1").Val()                              // [id name email]
client.HVals(ctx, "user:1").Val()                              // [1 Eko Kurniawan eko@example.com]

client.HIncrBy(ctx, "user:1", "login_count", 1).Val()          // 1 (a new field counts as 0)
client.HIncrBy(ctx, "user:1", "login_count", 5).Val()          // 6
client.HIncrByFloat(ctx, "user:1", "balance", 10.5).Val()      // 10.5

client.HSetNX(ctx, "user:1", "phone", "0812").Val()            // true, new field
client.HSetNX(ctx, "user:1", "name", "X").Val()                // false, name stays "Eko Kurniawan"

client.HDel(ctx, "user:1", "phone", "balance").Val()           // 2

_, err := client.HGet(ctx, "user:1", "alamat").Result()
// err == redis.Nil, the field does not exist
```

The order of `HKeys`, `HVals` and `HGetAll` is not guaranteed. Don't rely on it.

## Reading a Hash into a struct

The result of `HGetAll` can be filled straight into a struct with `.Scan()`. The struct uses the same `redis:"..."` tags as when storing.

```go
var user User
err := client.HGetAll(ctx, "user:3").Scan(&user)
// user = {ID:3 Name:Joko Email:joko@example.com Age:30}, err = nil
```

If the key does not exist, `HGetAll` does **not** return `redis.Nil`. You get an empty map and the struct keeps its zero values. Check with `len(result) == 0`.

## TTL on a Hash

A TTL applies to the **whole key**, not to each field:

```go
client.Expire(ctx, "user:1", time.Hour) // every field disappears after 1 hour
```

Per-field TTL (`HExpire`, `HTTL`, `HPersist`) only exists from Redis 7.4. On the local Redis (7.0.15) those commands return the error `ERR unknown command 'HEXPIRE'`.
