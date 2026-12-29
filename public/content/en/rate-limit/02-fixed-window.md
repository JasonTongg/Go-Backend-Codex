**Fixed window** is the simplest rate-limit algorithm. The idea: count requests within one **time window**, for example 1 minute. When the window ends, counting starts again from zero.

How it works in Redis:

1. The first request creates the counter and sets a TTL (the key's lifetime) as long as the window.
2. While the TTL is running, every request increments the counter.
3. When the TTL runs out, the key disappears by itself. The next request starts from zero again.

An example with a limit of 3 per window:

```anim
{
  "title": "Fixed window, limit 3: the counter goes up, then starts over in a new window",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis", "sub": "counter + TTL"}
  ],
  "edges": [
    {"from": "client", "to": "app", "label": "request"},
    {"from": "app", "to": "redis", "label": "`INCR`"},
    {"from": "redis", "to": "app", "label": "counter", "dashed": true},
    {"id": "ok", "from": "app", "to": "client", "label": "✓ allowed", "dashed": true},
    {"id": "no", "from": "app", "to": "client", "label": "✗ rejected", "dashed": true},
    {"id": "expire", "from": "redis", "to": "redis", "label": "TTL ends: key gone"}
  ],
  "steps": [
    {"nodes": ["client", "redis"], "edges": ["client>app", "app>redis"], "token": {"edge": "app>redis", "label": "#1"}, "text": "Request #1 creates the counter, then sets a TTL as long as the window."},
    {"nodes": ["client"], "edges": ["redis>app", "ok"], "token": {"edge": "redis>app", "label": "1"}, "text": "Counter = 1, within the limit of 3: allowed."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "ok"], "token": {"edge": "redis>app", "label": "2, 3"}, "text": "Requests #2 and #3 bump the counter to 2 and 3: allowed."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "no"], "token": {"edge": "redis>app", "label": "4"}, "text": "Request #4: the counter becomes 4, over the limit of 3, so it's rejected."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "no"], "token": {"edge": "redis>app", "label": "5"}, "text": "Request #5 is rejected too; rejected requests still bump the counter."},
    {"nodes": ["redis"], "edges": ["expire"], "text": "When the TTL ends, the key disappears and window 1 is over."},
    {"nodes": ["client"], "edges": ["client>app", "app>redis", "redis>app", "ok"], "token": {"edge": "redis>app", "label": "1"}, "text": "Request #6 in window 2: the counter starts again at 1, so it's allowed."}
  ]
}
```

Requests #4 and #5 are rejected because the counter is already past 3. In window 2, the counter starts from 1 again.

## Code

This function increments the counter and tells you whether the request may pass.

```go
// FixedWindow increments the counter, then answers: may the request pass,
// and how long until the next window.
func FixedWindow(ctx context.Context, rdb *redis.Client, key string, limit int64, window time.Duration) (bool, time.Duration, error) {
	pipe := rdb.TxPipeline()
	count := pipe.Incr(ctx, key)    // add 1
	pipe.ExpireNX(ctx, key, window) // set the TTL, only if the key has none
	ttl := pipe.TTL(ctx, key)       // time left in the window
	if _, err := pipe.Exec(ctx); err != nil {
		return false, 0, err
	}
	return count.Val() <= limit, ttl.Val(), nil
}
```

It returns three things:

- `bool`: whether the request may pass.
- `time.Duration`: time left until the next window, for the `Retry-After` header.
- `error`: set if Redis has a problem.

**In short:**

- `TxPipeline` sends all three commands as one package (`MULTI ... EXEC`), so they run together. It's explained in [Pipeline & Transaction](#redis--pipeline-transaction).
- `Incr` increments the counter and returns the new number right away. If 100 requests arrive at once, they get the numbers 1 to 100, never the same one twice.
- `ExpireNX` sets the key's lifetime only on the first request. So the window still ends on time even if the user keeps sending. Needs Redis 7.0 or newer.
- `count.Val() <= limit`: the number from `Incr` is compared with the limit.

## Results

```go
// limit 3 requests per 2 seconds
FixedWindow(ctx, rdb, "rate:api:user:42", 3, 2*time.Second)

// #1 true  2s
// #2 true  2s
// #3 true  2s
// #4 false 2s
// #5 false 2s

// after 2 seconds, a new window:
// #6 true  2s
```

The first three requests pass. Requests #4 and #5 are rejected because the limit is 3. After 2 seconds a new window starts, so #6 passes again.

Rejected requests still increment the counter (4, 5, ...). That's fine, because only `<= limit` is checked.

## Redis older than 7.0

The `EXPIRE NX` command (which `ExpireNX` uses) doesn't exist before Redis 7.0. For older versions, use a Lua script. Redis runs the whole script as one step, so it is still safe.

```go
var fixedWindowScript = redis.NewScript(`
local n = redis.call('INCR', KEYS[1])
if n == 1 then
  redis.call('PEXPIRE', KEYS[1], ARGV[1])
end
return n
`)

n, err := fixedWindowScript.Run(ctx, rdb, []string{key}, window.Milliseconds()).Int64()
allowed := n <= limit
// limit 3 per 2 seconds: n = 1, 2, 3, 4 → true, true, true, false
```

The logic: increment the counter, then set the TTL **only** if this is the first request (`n == 1`).

## Windows that follow the clock

The approach above starts the window when the user's first request arrives. Another approach: the window follows the clock, for example it always starts at second 0 of every minute.

To do that, put a window number into the key. The number is computed from the clock.

```go
windowID := time.Now().Unix() / 60 // changes exactly every minute: 10:00:00, 10:01:00, ...
key := fmt.Sprintf("rate:api:user:42:%d", windowID)
// still set a TTL (for example 2 × window) so old keys get deleted
```

For example, every request from 10:00:00 to 10:00:59 goes to the same key. At 10:01:00 the number changes. The key is new, and counting starts from zero.

Comparing the two approaches:

|  | TTL from the first request | Window number from the clock |
| --- | --- | --- |
| Window starts | at the user's first request | at second 0 of every minute |
| All users start from zero at the same time | no | yes |
| Clocks of all application servers must agree | no | yes, the number is computed in the application |
| Good for | most cases | daily or monthly quotas ("resets at midnight") |

## The weakness: bursts at the window boundary

A fixed window has one weakness. Say the limit is 100 per minute:

1. A user sends 100 requests in the last second of the first window. All of them pass.
2. The window changes, and the counter goes back to zero.
3. The user sends 100 more in the first second of the next window. All of them pass too.

The result is **200 requests in 2 seconds**, twice the limit.

```anim
{
  "title": "Burst at the window change: 200 requests in 2 seconds",
  "layout": "flow",
  "nodes": [
    {"id": "w1", "label": "window 1", "sub": "last second"},
    {"id": "reset", "label": "window change", "sub": "counter → 0"},
    {"id": "w2", "label": "window 2", "sub": "first second"}
  ],
  "edges": [
    {"from": "w1", "to": "reset"},
    {"from": "reset", "to": "w2"}
  ],
  "steps": [
    {"nodes": ["w1"], "text": "The user sends 100 requests in the last second of the first window; all pass."},
    {"nodes": ["reset"], "edges": ["w1>reset"], "token": {"edge": "w1>reset", "label": "counter 0"}, "text": "The window changes and the counter goes back to zero."},
    {"nodes": ["w2"], "edges": ["reset>w2"], "token": {"edge": "reset>w2", "label": "100 ✓"}, "text": "The user sends 100 more in the first second of the next window; all pass too."},
    {"nodes": ["w1", "reset", "w2"], "text": "The result: 200 requests in 2 seconds, twice the limit."}
  ]
}
```

If that matters, use a [sliding window](#rate-limit--sliding-window) or a [token bucket](#rate-limit--token-bucket). For many cases, such as login and daily quotas, a fixed window is enough.

| Pros | Cons |
| --- | --- |
| simplest and easy to understand | bursts of up to 2× the limit at the window boundary |
| 1 small key per identity | |
| 1 round trip to Redis | |

**In short:** a fixed window is simple and cheap. Its one weakness is that up to 2× the limit can slip through right at the window boundary.
