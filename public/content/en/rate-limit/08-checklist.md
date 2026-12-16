This chapter sums up three things: choosing an algorithm, how to test it, and a checklist before a rate limiter goes to production.

## Choosing an algorithm

Each algorithm has its own strengths. This table compares them all:

| Algorithm | Accuracy | Data per identity | Bursts | Redis structure | Good for |
| --- | --- | --- | --- | --- | --- |
| [Fixed window](#rate-limit--fixed-window) | bursts up to 2× at the window boundary | 1 counter | yes, at the window boundary | String + TTL | login, daily quotas, simple needs |
| [Sliding window log](#rate-limit--sliding-window) | exact | 1 entry per request | no | Sorted Set | small limits that must be exact (OTP, transfers) |
| [Sliding window counter](#rate-limit--sliding-window) | an estimate, close to exact | 2 counters | slight | 2 Strings + Lua | large limits, high traffic |
| [Token bucket](#rate-limit--token-bucket) | exact against the average | 1 Hash | yes, up to `capacity` | Hash + Lua | public APIs that allow bursts |
| [GCRA / redis_rate](#rate-limit--library) | exact | 1 String | set with `Burst` | String + Lua | the default choice in production |

**In short:**

- If unsure: use **redis_rate**.
- If you need the simplest thing and bursts don't matter: use a **fixed window**.

## Common limits

Not sure which numbers to pick? These limits are commonly used:

| Endpoint | Identity | Limit | Redis error |
| --- | --- | --- | --- |
| Login | IP **and** username | 5 per minute | fail closed |
| Send OTP / SMS | user or phone number | 1 per minute, 5 per hour | fail closed |
| Sign-up, forgot password | IP | 5–10 per hour | fail closed |
| Read API after login | user | 60–600 per minute | fail open |
| Public developer API | API key | per plan | fail open |

These numbers are only starting points. Adjust them to your real traffic, and measure how many normal users hit 429.

## Testing

Test against a real Redis (for example in Docker), not a fake one. The reason: TTL and Lua behaviour must be exactly the same as in production.

| Test | How | Expected |
| --- | --- | --- |
| Basic limit | send limit + 1 requests | the last one is rejected |
| Window ends | wait one window, send again | accepted again |
| Concurrency | 100 goroutines at once, limit 10 | exactly 10 pass |
| Separate keys | user A uses up the quota | user B is unaffected |
| Redis down | point the client at a wrong address | `200` (fail open) or `503` (fail closed), **not** 429 |
| Load test | k6 below the limit and above the limit | below: 0% 429; above: the number of 429s matches the calculation |

**k6** is a load-testing tool: it sends many requests to see how the server behaves under load.

The concurrency test checks that the limit stays exact even when many requests arrive at the same moment. For example:

```go
func TestConcurrent(t *testing.T) {
	var allowed atomic.Int64
	var wg sync.WaitGroup
	for i := 0; i < 100; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			if ok, _, _ := FixedWindow(ctx, rdb, "rate:test:concurrent", 10, time.Minute); ok {
				allowed.Add(1)
			}
		}()
	}
	wg.Wait()
	if allowed.Load() != 10 {
		t.Fatalf("allowed %d, want 10", allowed.Load()) // result: exactly 10
	}
}
```

## What to measure

Once it is in production, watch these numbers so you know when something is wrong:

| Metric | Watch out when |
| --- | --- |
| 429s per limit name | they jump suddenly (an attack), or normal users hit them often (the limit is too strict) |
| Redis errors and timeouts in the limiter | there are any at all: the limiter is failing open or closed |
| Limiter command latency (p99) | more than a few milliseconds |
| Identities with the most 429s | one IP or user dominates: a candidate for blocking |

**p99** means 99% of commands finish faster than this number. It shows how slow the slowest cases are.

## Checklist

Tick everything before going to production.

**Design**

1. The identity is chosen per endpoint (user, API key, IP, or a combination).
2. The limit and window are chosen per endpoint, each with its own limit name.
3. Keys follow `rate:{limit-name}:{identity-type}:{value}`.
4. The algorithm was chosen on purpose: bursts allowed or not.

**Code**

1. Count and write atomically: `Incr` first, `TxPipeline`, or Lua.
2. Every key has a TTL, and the TTL isn't extended by every request (`ExpireNX`).
3. The clocks of all application servers are synced (NTP), since the sliding window and token bucket use `time.Now()`.
4. The Redis client for the limiter has short timeouts.
5. Fail open or fail closed is decided per endpoint, and Redis errors are never answered with 429.

**HTTP**

1. Rejected → `429` + `Retry-After`.
2. The limiter runs before expensive work.
3. The IP is read correctly behind a proxy (trusted proxies).

**Operations**

1. 429s and limiter errors are visible on a dashboard.
2. There is a way to unblock one user by hand (`Del` the key, or `limiter.Reset`).
3. The Redis server's system clock is synced correctly.

A card version, with several ways to write each pattern and a recommendation of which to use, is in the [Cheat Sheet](#rate-limit--cheat-sheet).
