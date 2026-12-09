Writing the Lua yourself is a good way to understand how a rate limiter works. But for production, a well-tested library is usually the safer choice.

One of them is `github.com/go-redis/redis_rate/v10`. It comes from the same organization as go-redis, and uses the **GCRA** algorithm (briefly explained below).

Install:

```bash
go get github.com/go-redis/redis_rate/v10
```

## Usage

Just two steps: create a limiter from the Redis client, then call `Allow` on every request.

```go
limiter := redis_rate.NewLimiter(rdb)

res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))
if err != nil {
	// Redis error: decide between fail open and fail closed
}
if res.Allowed == 0 {
	// rejected: reply 429, with Retry-After from res.RetryAfter
}
```

In this example, `Allow` records one request for the key `user:42` with a limit of 3 per minute, then tells you whether it may pass.

The results of 4 requests in a row with `PerMinute(3)`:

| Request | `Allowed` | `Remaining` | `RetryAfter` | `ResetAfter` |
| --- | --- | --- | --- | --- |
| 1 | 1 | 2 | -1 | 20s |
| 2 | 1 | 1 | -1 | 40s |
| 3 | 1 | 0 | -1 | 1m |
| 4 | 0 | 0 | 20s | 1m |

The 4th request is rejected (`Allowed` = 0) and told to wait 20 seconds.

**Watch the key:** the library adds the `rate:` prefix itself. The key stored in Redis becomes `rate:user:42`. So pass the key **without** the `rate:` prefix.

## Result fields

What each part of the `Allow` result means:

| Field | Type | Meaning |
| --- | --- | --- |
| `Allowed` | `int` | number of requests allowed now, `0` = rejected |
| `Remaining` | `int` | requests that could pass right now |
| `RetryAfter` | `time.Duration` | when to try again; `-1` when not currently limited |
| `ResetAfter` | `time.Duration` | when the limiter returns to its initial state (full quota) |

An example that reads all four fields:

```go
res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))
if err != nil {
	return err
}

// Remaining and ResetAfter: quota info for the client
fmt.Println("left:", res.Remaining, "full again in:", res.ResetAfter)

// Allowed and RetryAfter: if rejected, when to try again
if res.Allowed == 0 {
	fmt.Println("try again in:", res.RetryAfter)
}
```

## Setting the limit

There are ready-made functions for limits per second, per minute, and per hour. **Burst** here means how many requests may pass at once. With the ready-made functions, the burst equals the limit.

If you want a different burst, fill in `redis_rate.Limit` yourself:

```go
redis_rate.PerSecond(10)  // 10 per second, burst 10
redis_rate.PerMinute(100) // 100 per minute, burst 100
redis_rate.PerHour(1000)  // 1000 per hour, burst 1000

// custom burst: 10 per second on average, but 30 at once is allowed
limit := redis_rate.Limit{Rate: 10, Burst: 30, Period: time.Second}
limiter.AllowN(ctx, "burst", limit, 30) // Allowed = 30, Remaining = 0
limiter.Allow(ctx, "burst", limit)      // Allowed = 0, RetryAfter = 100ms
```

In the last example the average is 10 per second, which means 1 slot every 100ms. `AllowN` uses up the whole burst of 30 at once, so the next request has to wait 100ms until the next slot appears.

## Other methods

| Method | Use |
| --- | --- |
| `Allow(ctx, key, limit)` | 1 request |
| `AllowN(ctx, key, limit, n)` | n units at once, for example uploading 5 files counts as 5 |
| `AllowAtMost(ctx, key, limit, n)` | take as many as available, up to n; `PerMinute(3)` with n = 5 → `Allowed` = 3 |
| `Reset(ctx, key)` | clear all limits for the key, for example after a successful login |

Examples of the items in the table above:

```go
// Allow: count 1 request
res, err := limiter.Allow(ctx, "user:42", redis_rate.PerMinute(3))

// AllowN: uploading 5 files counts as 5 at once
res, err = limiter.AllowN(ctx, "upload:user:42", redis_rate.PerMinute(20), 5)

// AllowAtMost: take what is left, up to 5
res, err = limiter.AllowAtMost(ctx, "export:user:42", redis_rate.PerMinute(3), 5)

// Reset: clear the login-attempt limit after a successful login
err = limiter.Reset(ctx, "login:user:42")
```

## GCRA in brief (advanced, fine to skip for now)

This section explains why the numbers in the results table look the way they do. If you just want to use the library, you can skip it.

With `PerMinute(3)`, one slot appears every 60 / 3 = **20 seconds**.

The limiter stores just **one number** per key: the time when every slot used so far is "paid off". Its official name is the *theoretical arrival time*.

- Each request moves that number 20 seconds forward.
- A request is rejected if that number is already more than burst × 20 seconds ahead of now.

That is why `ResetAfter` grows by 20 seconds on every request (20s, 40s, 1m). After a rejection, `RetryAfter` = 20 seconds.

So the quota comes back **one slot at a time** every 20 seconds, not all at once as with a fixed window.

## Write your own or use the library

|  | Write your own | `redis_rate` |
| --- | --- | --- |
| Understand how it works | yes | need to read its code |
| Proven in many production systems | not yet | yes |
| Algorithm | your choice | GCRA |
| Data per key | depends on the algorithm | 1 small String |
| Good for | learning, special needs | the default choice in production |

**In short:** write your own to learn, use `redis_rate` in production.
