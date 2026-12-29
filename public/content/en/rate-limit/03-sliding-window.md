A fixed window has a burst problem at the window boundary: a user can get up to 2× the limit through. A **sliding window** removes that problem.

The difference is that the window isn't cut per minute like 10:00–10:01. The window is always "the last N seconds from now", and it moves along all the time.

An example with a limit of 100 per minute (window = the last 60 seconds):

| Time now | Requests that are counted |
| --- | --- |
| 10:00:30 | from 09:59:30 to 10:00:30 |
| 10:00:31 | from 09:59:31 to 10:00:31 |

There are two versions:

- **Sliding window log**: exact, but uses a lot of memory.
- **Sliding window counter**: an estimate, but uses little memory.

## Sliding window log

The idea: record the time of every request. To know how many requests came in the last minute, drop the records older than 1 minute, then count what is left.

The records are stored in a **Sorted Set**. A Sorted Set is a Redis data type holding a list of unique members. Each member has a number (its **score**), and the list is always sorted by that number. Here:

- one request = one member
- score = the request time in milliseconds
- the members left after cleaning up = the number of requests in the window

The steps:

```anim
{
  "title": "Sliding window log: record first, then count",
  "layout": "sequence",
  "nodes": [
    {"id": "app", "label": "app"},
    {"id": "redis", "label": "Redis", "sub": "Sorted Set"}
  ],
  "edges": [
    {"id": "old", "from": "app", "to": "redis", "label": "`ZREMRANGEBYSCORE`"},
    {"id": "add", "from": "app", "to": "redis", "label": "`ZADD`"},
    {"id": "card", "from": "app", "to": "redis", "label": "`ZCARD`"},
    {"id": "exp", "from": "app", "to": "redis", "label": "`PEXPIRE`"},
    {"from": "redis", "to": "app", "label": "count", "dashed": true},
    {"id": "rem", "from": "app", "to": "redis", "label": "`ZREM`"}
  ],
  "steps": [
    {"nodes": ["redis"], "edges": ["old"], "token": {"edge": "old", "label": "old"}, "text": "1. Drop the records of requests already outside the window with `ZREMRANGEBYSCORE`."},
    {"nodes": ["redis"], "edges": ["add"], "token": {"edge": "add", "label": "this request"}, "text": "2. Record this request with `ZADD`; its score is the request time in milliseconds."},
    {"nodes": ["redis"], "edges": ["card"], "token": {"edge": "card", "label": "ZCARD"}, "text": "3. Count the requests in the window with `ZCARD`."},
    {"nodes": ["redis"], "edges": ["exp"], "token": {"edge": "exp", "label": "PEXPIRE"}, "text": "4. `PEXPIRE` makes the key delete itself if the user stops sending."},
    {"nodes": ["app"], "edges": ["redis>app"], "token": {"edge": "redis>app", "label": "count"}, "text": "Steps 1–4 go out as one package with `TxPipeline`, then the count comes back to the app."},
    {"nodes": ["redis"], "edges": ["rem"], "token": {"edge": "rem", "label": "ZREM"}, "text": "5. If it's over the limit, this request's record is removed again with `ZREM`, so a rejected request isn't counted."}
  ]
}
```

The pattern is the same as the fixed window: **record first, then count**. Steps 1–4 are sent as one package with `TxPipeline`, so two requests arriving at once can't get the same count. No Lua script needed.

```go
// SlidingWindow counts the requests in the last `window` from now.
func SlidingWindow(ctx context.Context, rdb *redis.Client, key string, limit int64, window time.Duration) (bool, error) {
	now := time.Now().UnixMilli()
	oldest := now - window.Milliseconds()
	member := uuid.NewString() // a unique id for this request

	pipe := rdb.TxPipeline()
	pipe.ZRemRangeByScore(ctx, key, "-inf", strconv.FormatInt(oldest, 10)) // drop requests that are too old
	pipe.ZAdd(ctx, key, redis.Z{Score: float64(now), Member: member})      // record this request
	count := pipe.ZCard(ctx, key)                                          // count what's in the window
	pipe.PExpire(ctx, key, window)                                         // the key goes away if the user stops
	if _, err := pipe.Exec(ctx); err != nil {
		return false, err
	}

	if count.Val() > limit {
		rdb.ZRem(ctx, key, member) // rejected: remove its record again, so it isn't counted
		return false, nil
	}
	return true, nil
}
```

**In short:**

- `now` and `oldest`: the current time and the start of the window, in milliseconds. Every record older than `oldest` is dropped.
- `member`: a unique id for this request. Sorted Set members must be unique; if two requests used the same id, they would count as one.
- `count.Val() > limit`: if it's over the limit, this request's record is removed again with `ZRem`. So rejected requests aren't counted, and a user who keeps sending while blocked doesn't extend the block.

Results:

```go
// limit 3 requests per 2 seconds
// t=0s    #1 true   #2 true
// t=1.2s  #3 true   #4 false  #5 false   → ZCard = 3, rejected requests aren't stored
// t=2.1s  #6 true   #7 true   #8 false   → #1 and #2 (t=0s) have left the window,
//                                          #3 (t=1.2s) is still inside
```

The time comes from the application server's clock (`time.Now()`). If you run more than one application server, make sure their clocks are in sync (see [Common Mistakes](#rate-limit--kesalahan-umum)).

| Pros | Cons |
| --- | --- |
| exact, no burst at the window boundary | memory: 1 entry per request inside the window |
| | large limits get heavy: 10,000/hour × 100,000 users = up to 1 billion entries |

## Sliding window counter

This is a middle ground between fixed window and log. The goal: almost as exact as the log, but as cheap on memory as a fixed window.

To do it, keep **two fixed-window counters**: one for the current window and one for the previous window. Then estimate the number of requests in the moving window with this formula:

```text
estimate = previous_counter × (1 − fraction_of_current_window_elapsed) + current_counter
```

Example: limit 100 per minute. It is now second 15 of this minute, so 25% of the window has passed. Last minute had 80 requests, this minute has 30.

```text
estimate = 80 × (1 − 0.25) + 30 = 60 + 30 = 90   → under 100, the request is allowed
```

Why count only 75% of last minute? Because the "last 60 seconds" window now covers only the last 45 seconds of last minute, which is 75% of it.

The formula assumes the previous window's requests were spread evenly. The result isn't 100% exact, but it is close. The upside is that it needs only 2 counters per identity, whatever the limit is.

How to build it (no full code here):

- Use keys `rate:api:user:42:{window_number}`.
- Write one Lua script that reads both counters and computes the estimate.
- Only if the request is allowed, run `INCR` + `PEXPIRE` (2 × window).

## Log or counter

|  | Sliding window log | Sliding window counter |
| --- | --- | --- |
| Accuracy | exact | an estimate, close to exact |
| Memory per identity | 1 entry per request in the window | 2 counters |
| Redis structure | Sorted Set | 2 Strings |
| Good for | small limits that must be exact (OTP, transfers) | large limits, high traffic |

**In short:** small limits that must be exact, use the log. Large limits with high traffic, use the counter.
