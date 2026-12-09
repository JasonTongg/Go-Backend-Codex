These notes summarize all the Redis with Go material from `main_test.go`: setup, 7 data types, pipeline, transaction, stream, and pub/sub. Each section covers: what it's for, the syntax from the code already practiced, and important notes.

Libraries used: `github.com/redis/go-redis/v9` and `github.com/stretchr/testify/assert`.

## 1. Setup and basic pattern

Create one `client` and one `ctx`, then use both for every command.

```go
import (
	"context"
	"github.com/redis/go-redis/v9"
)

var client = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
	DB:   0,
})

var ctx = context.Background()

// check the connection
result, err := client.Ping(ctx).Result() // result = "PONG"

// .Val(): get only the value, the error is ignored
pong := client.Ping(ctx).Val() // "PONG"

// .Err(): get only the error, the Set result is not used
err = client.Set(ctx, "name", "Eko", 0).Err()
```

Every command returns a `Cmd` object. There are 3 ways to get its result:

| Method | Returns | When to use |
| --- | --- | --- |
| `.Result()` | value + error | real code, where the error needs checking |
| `.Val()` | value only | tests or short examples |
| `.Err()` | error only | commands whose result isn't used (Set, Del) |

To run a single test:

```bash
go test -run TestString -v
```

**Careful:** `TestConnection` calls `client.Close()`. If you run all tests at once, the tests after it fail with `redis: client is closed`.
