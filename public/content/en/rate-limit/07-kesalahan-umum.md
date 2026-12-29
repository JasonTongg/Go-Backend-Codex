This chapter lists mistakes that show up often in home-made rate limiters. Most of them are invisible when you try things by hand. The problem only appears under high traffic or during an outage.

## Sending INCR and EXPIRE separately

```go
// wrong
n, _ := rdb.Incr(ctx, key).Result()
if n == 1 {
	rdb.Expire(ctx, key, time.Minute) // if this fails or the app dies here...
}
```

Why it is wrong: if `Expire` fails (for example a timeout, or the app restarting between the two commands), the key has no TTL. The counter never goes back to zero, and that user is **blocked forever**.

The fix: send both as one block with `TxPipeline` + `ExpireNX`, or use a Lua script. The example is in [Fixed Window Counter](#rate-limit--fixed-window).

## EXPIRE on every request

A plain `Expire` restarts the TTL every time it is called. Compare it with `ExpireNX`, which only sets a TTL if the key doesn't have one:

```go
// 3-second window, 1 request every 0.9 seconds
rdb.Expire(ctx, key, 3*time.Second)   // TTL: 2.1s → 2.1s → 2.1s  (never runs out)
rdb.ExpireNX(ctx, key, 3*time.Second) // TTL: 2.1s → 1.2s → 0.3s  (runs out on schedule)
```

With `Expire`, a user who keeps sending requests is never unblocked, because the window keeps being extended.

The fix: use `ExpireNX` (Redis 7.0+), or set the TTL only when the counter is 1, inside a Lua script.

## Check first, then increment

```go
// wrong
n, _ := rdb.Get(ctx, key).Int64()
if n < limit {
	rdb.Incr(ctx, key)
	// allow
}
```

This code looks right, but it fails when many requests arrive at once. Test result: 100 concurrent goroutines with a limit of 10, and **22 got through** (**42** in another run).

The cause: many goroutines read the same number before any of them had a chance to increment it. For example, ten goroutines read `n = 5` at the same time, all of them think they are under the limit, and all of them pass. This kind of problem is called a **race condition**: the result depends on who gets there first, so it can't be predicted.

```anim
{
  "title": "Check first, then increment: many goroutines read the same number",
  "layout": "sequence",
  "nodes": [
    {"id": "g1", "label": "goroutine 1"},
    {"id": "redis", "label": "Redis"},
    {"id": "gn", "label": "other goroutines"}
  ],
  "edges": [
    {"from": "g1", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "g1", "label": "5", "dashed": true},
    {"from": "gn", "to": "redis", "label": "`GET`"},
    {"from": "redis", "to": "gn", "label": "5", "dashed": true},
    {"id": "i1", "from": "g1", "to": "redis", "label": "`INCR`"},
    {"id": "in", "from": "gn", "to": "redis", "label": "`INCR`"}
  ],
  "steps": [
    {"nodes": ["g1"], "edges": ["g1>redis", "redis>g1"], "token": {"edge": "redis>g1", "label": "5"}, "text": "Goroutine 1 reads the counter: `n = 5`."},
    {"nodes": ["gn"], "edges": ["gn>redis", "redis>gn"], "token": {"edge": "redis>gn", "label": "5"}, "text": "Before anyone gets to increment, the other goroutines also read `n = 5`."},
    {"nodes": ["g1", "gn"], "text": "They all think they are under the limit, so they all pass."},
    {"nodes": ["redis"], "edges": ["i1", "in"], "token": {"edge": "in", "label": "INCR"}, "text": "Only then do they increment the counter, so more requests get past the limit."},
    {"nodes": ["redis"], "text": "The fix: increment first, then compare the result; with `FixedWindow` exactly 10 got through."}
  ]
}
```

With `FixedWindow` (increment first, then compare), **exactly 10 got through**.

The rule: increment first, then compare the result. Or put the check and the write in one Lua script.

## Counters in application memory

Keeping the counter in a `map`, or using an in-memory rate-limit library (one that keeps data in the application's memory), is only correct when the application runs as one instance.

With 3 instances behind a load balancer, the limit becomes 3 times larger. The limit also changes again every time instances are added or removed (scaled). Keep the counter in Redis.

## Keys without a prefix or limit name

| Key | Problem |
| --- | --- |
| `42` or `user:42` | may clash with other data in the same Redis |
| `rate:user:42` for every endpoint | `/login` and `/products` share one quota |
| `rate:login:user:42` | correct |

The three keys from the table, using `FixedWindow` from the Fixed Window chapter:

```go
// wrong: no prefix, may clash with other data
FixedWindow(ctx, rdb, "user:42", 5, time.Minute)

// wrong: every endpoint shares one quota
FixedWindow(ctx, rdb, "rate:user:42", 5, time.Minute)

// correct: rate: prefix, limit name, then the identity
FixedWindow(ctx, rdb, "rate:login:user:42", 5, time.Minute)
```

## Application servers with different clocks

The sliding window and token bucket in these chapters use the application server's clock (`time.Now()`). If there is more than one application server, their clocks can differ by a few hundred milliseconds, and the counting drifts.

The fix: make sure every server syncs its clock with NTP. If you need more precision, take the time from Redis, for example `redis.call('TIME')` inside a Lua script, so every server uses the same clock.

## A system clock that jumps

Redis measures TTLs with the system clock of the machine Redis runs on. If that clock jumps, keys can expire too early or too late.

Things that can make the clock jump:

- a VM whose clock gets re-synced
- WSL
- two NTP services fighting each other (NTP = a service that keeps a computer's clock in line with time servers on the internet)

When the examples here were tested on a machine whose clock jumped about 12 seconds back and forth, a key with a 10-second TTL was gone after 2 seconds. The sliding window also allowed requests it should have rejected.

The symptom: rate-limit results that are random and can't be reproduced. Check with `timedatectl`, and make sure only one service sets the clock.

## Testing exactly at the limit

Say the limit is 1 request per second, and a load test sends exactly 1 request per second on a fixed schedule. The results are unstable. A little network **jitter** (delay that goes up and down) can put two requests in the same window, so one of them is rejected.

So don't test exactly at the limit. Test two situations:

- **below the limit**: expect 0% rejected.
- **above the limit**: expect the number of 429s to match your calculation.

## Summary

| Mistake | Consequence | Fix |
| --- | --- | --- |
| `INCR` and `EXPIRE` separately | key without a TTL, user blocked forever | `TxPipeline` + `ExpireNX`, or Lua |
| `Expire` on every request | the window never ends | `ExpireNX` |
| `Get` then `Incr` | more requests pass than the limit | `Incr` first, or Lua |
| Counter in memory | limit multiplied by the instance count | Redis |
| Key without a prefix or limit name | clashes, quotas mixed together | `rate:{limit}:{identity}` |
| Application server clocks out of sync | counts drift | sync the clocks (NTP), or take the time from Redis |
| System clock jumps | random results | fix the clock sync |
| Replying 429 when Redis fails | misleads clients and monitoring | fail open, or `503` |
| Load testing exactly at the limit | unstable results | test below and above the limit |
