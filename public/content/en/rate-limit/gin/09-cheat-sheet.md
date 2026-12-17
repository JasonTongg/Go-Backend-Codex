A quick-lookup summary of rate limiting patterns. Each section shows several ways to do the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

Every result on this page was run with Go 1.26, go-redis v9.24, redis_rate v10.0.1, golang.org/x/time v0.16.0 and Gin v1.12.0 against Redis 7.0.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Counting requests per time window (simple counter)",
      "hint": "Incr + ExpireNX · TxPipeline",
      "q": "What is your situation?",
      "options": [
        {
          "label": "The standard way on Redis 7.0 or newer",
          "hint": "TxPipeline: Incr + ExpireNX",
          "cards": [
            "Fixed window in Redis / TxPipeline: Incr + ExpireNX ★"
          ]
        },
        {
          "label": "Redis older than 7.0, or the logic needs extra steps",
          "hint": "redis.NewScript · INCR + PEXPIRE",
          "cards": [
            "Fixed window in Redis / Lua: INCR + PEXPIRE when n = 1"
          ]
        },
        {
          "label": "The quota must reset at a set time (for example daily at 00:00)",
          "hint": "Incr + ExpireAt",
          "cards": [
            "Fixed window in Redis / Window aligned to the clock"
          ]
        },
        {
          "label": "See the wrong ways to count so you can recognise them",
          "hint": "Incr lalu Expire (salah)",
          "cards": [
            "Fixed window in Redis / Incr, then Expire separately (avoid)",
            "Fixed window in Redis / Expire on every request (avoid)"
          ]
        }
      ]
    },
    {
      "label": "Counting correctly when many requests arrive together",
      "hint": "Incr · Lua · NewScript",
      "q": "What do you want to see?",
      "options": [
        {
          "label": "The right way for a normal counter",
          "hint": "Incr lalu bandingkan",
          "cards": [
            "Counting without a race condition / Add first, then compare ★"
          ]
        },
        {
          "label": "The counter must equal the requests actually accepted",
          "hint": "Lua: GET + INCR",
          "cards": [
            "Counting without a race condition / Lua: check and add in one step"
          ]
        },
        {
          "label": "The wrong pattern and why it fails",
          "hint": "Get lalu Incr (salah)",
          "cards": [
            "Counting without a race condition / Get, then Incr (avoid)"
          ]
        }
      ]
    },
    {
      "label": "A limit that slides with time (sliding window)",
      "hint": "ZAdd · ZRemRangeByScore · ZCard",
      "q": "What matters most?",
      "options": [
        {
          "label": "A small limit that must be exact, server clocks in sync",
          "hint": "ZAdd + ZCard · ZRem",
          "cards": [
            "Sliding window / Log in a Sorted Set + ZRem when rejected ★"
          ]
        },
        {
          "label": "Several servers whose clocks cannot be trusted to agree",
          "hint": "Lua: TIME + ZADD",
          "cards": [
            "Sliding window / Log in Lua with the Redis clock"
          ]
        },
        {
          "label": "A big limit with high traffic, a small error is fine",
          "hint": "INCR 2 window + perkiraan",
          "cards": [
            "Sliding window / Counter: 2 fixed windows + an estimate"
          ]
        },
        {
          "label": "The wrong pattern and its side effect",
          "hint": "ZAdd tanpa ZRem (salah)",
          "cards": [
            "Sliding window / Log without ZRem (avoid)"
          ]
        }
      ]
    },
    {
      "label": "Allowing short bursts or a steady flow",
      "hint": "Lua · HGET/HSET · AllowN",
      "q": "Which do you want?",
      "options": [
        {
          "label": "Bursts allowed up to a cap, with the average still held",
          "hint": "Lua: tokens + last · HSET",
          "cards": [
            "Token bucket and leaky bucket / Token bucket in Redis (Lua) ★"
          ]
        },
        {
          "label": "Requests join a queue and leave at a fixed speed",
          "hint": "leaky bucket · Lua",
          "cards": [
            "Token bucket and leaky bucket / Leaky bucket: a queue at a fixed speed"
          ]
        },
        {
          "label": "Your own burst size with the redis_rate library",
          "hint": "redis_rate.Limit{Burst}",
          "cards": [
            "The redis_rate library (GCRA) / Limit with your own Burst"
          ]
        }
      ]
    },
    {
      "label": "Using a ready-made library (redis_rate)",
      "hint": "Allow · AllowN · AllowAtMost",
      "q": "What do you need?",
      "options": [
        {
          "label": "The simplest place to start",
          "hint": "Allow · PerMinute",
          "cards": [
            "The redis_rate library (GCRA) / Allow with PerMinute ★"
          ]
        },
        {
          "label": "One request can be worth more than one",
          "hint": "AllowN",
          "cards": [
            "The redis_rate library (GCRA) / AllowN: one request worth n"
          ]
        },
        {
          "label": "Take whatever quota is left",
          "hint": "AllowAtMost",
          "cards": [
            "The redis_rate library (GCRA) / AllowAtMost: take what is left"
          ]
        },
        {
          "label": "Unblock and clear the old count",
          "hint": "Reset",
          "cards": [
            "The redis_rate library (GCRA) / Reset: unblock"
          ]
        }
      ]
    },
    {
      "label": "Limiting in app memory without Redis",
      "hint": "rate.NewLimiter · Allow · Wait",
      "q": "What should happen to the extra requests?",
      "options": [
        {
          "label": "Reject or drop them right away",
          "hint": "Allow",
          "cards": [
            "In memory: golang.org/x/time/rate / Allow: answer right away ★"
          ]
        },
        {
          "label": "Wait until they are allowed",
          "hint": "Wait(ctx)",
          "cards": [
            "In memory: golang.org/x/time/rate / Wait: wait until allowed"
          ]
        },
        {
          "label": "Find out the wait first, then decide yourself",
          "hint": "Reserve · Delay · Cancel",
          "cards": [
            "In memory: golang.org/x/time/rate / Reserve: know how long to wait"
          ]
        },
        {
          "label": "Turning \"100 per minute\" into limiter settings",
          "hint": "rate.Every · burst",
          "cards": [
            "In memory: golang.org/x/time/rate / rate.Every and what burst means"
          ]
        },
        {
          "label": "Changing the limit while the app runs",
          "hint": "SetLimit · SetBurst",
          "cards": [
            "In memory: golang.org/x/time/rate / SetLimit and SetBurst while running"
          ]
        },
        {
          "label": "One limiter for each user or IP",
          "hint": "map[string]*rate.Limiter · sync.Mutex",
          "cards": [
            "In memory: golang.org/x/time/rate / One limiter per key + cleanup"
          ]
        }
      ]
    },
    {
      "label": "Deciding who gets limited",
      "hint": "key · RemoteAddr · X-Forwarded-For",
      "q": "What are you sorting out?",
      "options": [
        {
          "label": "Key names and identity types",
          "hint": "ratelimit:{route}:{id}",
          "q": "Limited by what?",
          "options": [
            {
              "label": "IP address, for public endpoints",
              "hint": "ip:{addr}",
              "cards": [
                "Identity and key names / Per IP"
              ]
            },
            {
              "label": "The logged-in user",
              "hint": "user:{id}",
              "cards": [
                "Identity and key names / Per user id ★"
              ]
            },
            {
              "label": "An API key with different plans",
              "hint": "apikey:{key} · PerMinute",
              "cards": [
                "Identity and key names / Per API key, by plan"
              ]
            },
            {
              "label": "Login, OTP or password reset (stop brute force)",
              "hint": "Allow per IP + per username",
              "cards": [
                "Identity and key names / Login: per IP and per username"
              ]
            },
            {
              "label": "A limit that applies to the whole app",
              "hint": "global key",
              "cards": [
                "Identity and key names / One global key"
              ]
            },
            {
              "label": "The mistake: one key for every endpoint",
              "hint": "Allow tanpa route di key (salah)",
              "cards": [
                "Identity and key names / One key for every endpoint (avoid)"
              ]
            }
          ]
        },
        {
          "label": "Getting the real IP behind a proxy",
          "hint": "RemoteAddr · X-Forwarded-For · SetTrustedProxies",
          "q": "How is the app set up?",
          "options": [
            {
              "label": "Takes requests straight from the internet, no proxy",
              "hint": "RemoteAddr · SetTrustedProxies(nil)",
              "cards": [
                "The real IP behind a proxy / RemoteAddr directly",
                "The real IP behind a proxy / Gin: no proxy, SetTrustedProxies(nil)"
              ]
            },
            {
              "label": "net/http behind a proxy or load balancer",
              "hint": "X-Forwarded-For dari kanan",
              "cards": [
                "The real IP behind a proxy / Rightmost that is not a proxy ★"
              ]
            },
            {
              "label": "Gin behind a proxy or load balancer",
              "hint": "SetTrustedProxies + c.ClientIP()",
              "cards": [
                "The real IP behind a proxy / Gin: SetTrustedProxies + c.ClientIP() ★"
              ]
            },
            {
              "label": "Gin behind Cloudflare or a platform that writes its own IP header",
              "hint": "TrustedPlatform · PlatformCloudflare",
              "cards": [
                "The real IP behind a proxy / Gin: TrustedPlatform behind Cloudflare"
              ]
            },
            {
              "label": "The unsafe ways, so you can recognise them",
              "hint": "X-Forwarded-For kiri · gin.New() default",
              "cards": [
                "The real IP behind a proxy / Leftmost X-Forwarded-For (avoid)",
                "The real IP behind a proxy / Gin: default trusts every proxy (avoid)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Responding when a request is rejected or Redis fails",
      "hint": "429 · Retry-After · fail open/closed",
      "q": "What are you sorting out?",
      "options": [
        {
          "label": "Telling the client it was rejected and when to retry",
          "hint": "429 · Retry-After",
          "cards": [
            "Responses when rejected and when Redis fails / 429 + Retry-After ★"
          ]
        },
        {
          "label": "Showing the remaining quota in headers for API developers",
          "hint": "X-RateLimit-*",
          "cards": [
            "Responses when rejected and when Redis fails / X-RateLimit-* headers"
          ]
        },
        {
          "label": "Redis fails but the app keeps serving requests",
          "hint": "fail open",
          "cards": [
            "Responses when rejected and when Redis fails / Redis error: fail open"
          ]
        },
        {
          "label": "Redis fails and requests must be refused (login, payments)",
          "hint": "fail closed · 503",
          "cards": [
            "Responses when rejected and when Redis fails / Redis error: fail closed"
          ]
        },
        {
          "label": "Keeping the limiter from slowing requests when Redis is slow",
          "hint": "ReadTimeout · DialTimeout",
          "cards": [
            "Responses when rejected and when Redis fails / Short timeouts for the limiter's client ★"
          ]
        }
      ]
    },
    {
      "label": "Plugging the limiter into the app (middleware)",
      "hint": "router.Use · http.Handler · Allow",
      "q": "Which framework?",
      "options": [
        {
          "label": "Gin, a different limit per endpoint",
          "hint": "gin.HandlerFunc · Allow per route",
          "cards": [
            "Installing the middleware / Gin, per route ★"
          ]
        },
        {
          "label": "Gin, one coarse limit for every route",
          "hint": "router.Use",
          "cards": [
            "Installing the middleware / Gin, router.Use for every route"
          ]
        },
        {
          "label": "net/http, chi or any http.Handler router",
          "hint": "func(http.Handler) http.Handler",
          "cards": [
            "Installing the middleware / net/http"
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
	"math"
	"net/http"
	"strconv"
	"time"

	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"golang.org/x/time/rate"
)

var ctx = context.Background()

var rdb = redis.NewClient(&redis.Options{
	Addr: "localhost:6379",
})

// GCRA limiter from redis_rate, created once when the app starts
var limiter = redis_rate.NewLimiter(rdb)
```

The `// ...` comments below the code show the measured results. Keys follow the `rate:{limit-name}:{identity-type}:{value}` format from the [Introduction](#rate-limit--pengantar).

## Fixed window in Redis

**What it is for:** a simple "at most N requests per window" limit for each user or IP. For example login, sending an OTP, or a daily quota.

**Input:** `key` = for example `"rate:login:ip:203.0.113.7"`, `limit` = maximum per window, `window` = window length (for example `time.Minute`).

<div class="versions">

#### Incr, then Expire separately (avoid)

The two commands are sent on their own:

- `Incr` increases the counter and returns the new value.
- `Expire` sets the TTL, only on the first request (`n == 1`).
- There is a gap between them. If `Expire` fails (a timeout, or the app restarts right there), the key has no TTL.

**Use it when:** never. This card is here so you recognise the pattern in code review.

**Watch out:** tested with `Incr` and no `Expire`, `TTL` returns `-1` (go-redis shows it as `-1ns`), meaning the key never expires. The counter never goes back to zero, so that user is blocked forever.

```go
n, err := rdb.Incr(ctx, key).Result()
if n == 1 {
	// if this step fails...
	rdb.Expire(ctx, key, window)
}
// key TTL = -1 → the counter never resets
```

#### Expire on every request (avoid)

Plain `Expire` **restarts the TTL** every time it is called.

- The window becomes "N seconds since the last request", not "since the first request".
- A user who keeps sending requests keeps the window from ever ending.

**Use it when:** never for rate limiting. (For a login session that should be extended while it is active, this is the right behaviour.)

**Watch out:** measured with a 3-second window and 1 request every 0.9 seconds: with `Expire`, the TTL always went back to 2.1 seconds. With `ExpireNX`, the TTL went 2.1 → 1.2 → 0.3 seconds, and then the key disappeared on schedule.

```go
rdb.Incr(ctx, key)
rdb.Expire(ctx, key, window)
// 3s window, a request every 0.9s → TTL:
// 2.1s, 2.1s, 2.1s, ... (never ends)
```

#### TxPipeline: Incr + ExpireNX ★

Three commands are sent as one `MULTI ... EXEC` package:

- `Incr`: add 1 and get the new value. It is atomic, so no two requests get the same number.
- `ExpireNX`: set the TTL **only if the key has no TTL yet**, so the window counts from the first request.
- `TTL`: time left in the window, for the `Retry-After` header.
- `count.Val() <= limit`: compare after adding.

**Use it when:** a fixed window on Redis 7.0 or newer. This is the standard choice.

**Watch out:** `ExpireNX` needs Redis 7.0. Rejected requests still increase the counter (4, 5, ...). That is fine, because only `<= limit` is compared.

```go
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, window)
ttl := pipe.TTL(ctx, key)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// limit 3, window 2s: true true true false
// false
// after 2 seconds: true (the counter starts
// again at 1)
```

#### Lua: INCR + PEXPIRE when n = 1

One script that Redis runs as a single step:

- `INCR` increases the counter.
- `PEXPIRE` (TTL in milliseconds) is only set when `n == 1`, the first request.
- The script returns `n`, and Go compares it with `limit`.

**Use it when:** Redis is older than 7.0 (no `EXPIRE NX` yet), or the logic needs extra steps.

**Watch out:** `ARGV` always reaches Lua as a string. `PEXPIRE` accepts it, but for number comparisons inside the script use `tonumber(...)`.

```go
var fixedWindowScript = redis.NewScript(`
local n = redis.call('INCR', KEYS[1])
if n == 1 then
  redis.call('PEXPIRE', KEYS[1], ARGV[1])
end
return n
`)

n, err := fixedWindowScript.Run(
	ctx,
	rdb,
	[]string{key},
	window.Milliseconds(),
).Int64()
allowed := n <= limit
// limit 3: n = 1, 2, 3, 4 → true, true,
// true, false
```

#### Window aligned to the clock

The window number is computed from the clock and put into the key:

- `time.Now().Unix() / 60` changes exactly at second 0 of every minute.
- As soon as the number changes, the key is new, so the count starts from zero for every user at the same time.
- A TTL is still set (for example 2 × window) so old keys are removed.

**Use it when:** a quota that must reset at a fixed time, for example "1,000 requests per day, reset at 00:00".

**Watch out:** at the window boundary a burst can reach 2× the limit. Measured with a limit of 5 per second: 5 requests at 0.95 s + 5 requests at 1.05 s = **10 allowed within 107 ms**. In the same test, sliding window log, token bucket and redis_rate allowed only 5.

```go
windowID := time.Now().Unix() / 60
key := "rate:api:user:42:" +
	strconv.FormatInt(windowID, 10)
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, 2*time.Minute)
_, err := pipe.Exec(ctx)
// key = rate:api:user:42:29956461, TTL 2m
```

</div>

**Recommendation:** `TxPipeline` with `Incr` + `ExpireNX` (or Lua for older Redis). Use a clock-based window number only for quotas that must reset at the same time for everyone. Details in [Fixed Window Counter](#rate-limit--fixed-window).

## Counting without a race condition

**What it is for:** keeping the limit exact when many requests from the same user arrive at once, for example a script firing 100 requests at the same moment.

**Input:** `key`, `limit` = maximum (10 in this test), `window`.

<div class="versions">

#### Get, then Incr (avoid)

Check first, then add:

- `Get` reads the current number.
- If it is still under the limit, `Incr` and allow.
- Between `Get` and `Incr`, other goroutines can read the same number. They all think they are still under the limit.

**Use it when:** never.

**Watch out:** measured 6 times with 100 concurrent goroutines and a limit of 10. Allowed: **14, 64, 100, 79, 85, 100**. The result is random and can reach 10× the limit.

```go
n, _ := rdb.Get(ctx, key).Int64()
if n < limit {
	rdb.Incr(ctx, key)
	// allow
}
// 100 goroutines, limit 10 → 14 to 100
// allowed
```

#### Add first, then compare ★

The pattern from the `TxPipeline` card above:

- Redis runs `Incr` one at a time, so 100 requests get the numbers 1 to 100 with no duplicates.
- Only those that get a number `<= limit` pass.

**Use it when:** always, for rate-limit counters.

**Watch out:** the counter keeps rising for rejected requests (up to 100 in this test). Do not use the counter value as "the number of accepted requests".

```go
pipe := rdb.TxPipeline()
count := pipe.Incr(ctx, key)
pipe.ExpireNX(ctx, key, window)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// 100 goroutines, limit 10 → exactly 10
// allowed (6 of 6 runs), counter = 100
```

#### Lua: check and add in one step

The check and the write move into one script:

- The script reads the counter and rejects if it is already `>= limit`.
- Only if there is quota left does it `INCR` (and set the TTL on the first request).
- Redis runs the script without letting other commands in, so the gap between `Get` and `Incr` is gone.

**Use it when:** the counter must equal the number of requests actually accepted, for example to display it or bill for it.

**Watch out:** the script is longer than the add-first version, and you have to test its logic yourself. For a plain yes/no, the add-first version is enough.

```go
var allowIfUnder = redis.NewScript(`
local n = tonumber(
  redis.call('GET', KEYS[1]) or '0'
)
if n >= tonumber(ARGV[1]) then
  return 0
end
redis.call('INCR', KEYS[1])
if n == 0 then
  redis.call('PEXPIRE', KEYS[1], ARGV[2])
end
return 1
`)

ok, err := allowIfUnder.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
).Int()
// 100 goroutines, limit 10 → exactly 10
// allowed, counter = 10
```

</div>

**Recommendation:** always add first, then compare (`Incr` in a `TxPipeline`). Use Lua when the counter must equal the number accepted. Details in [Common Mistakes](#rate-limit--kesalahan-umum).

## Sliding window

**What it is for:** a limit without the burst at the window boundary. The window is always "the last N seconds from now". A good fit for OTPs, transfers, or small limits that must be exact.

**Input:** `key`, `limit`, `window`, `member` = a unique id per request (for example `uuid.NewString()`).

<div class="versions">

#### Log in a Sorted Set + ZRem when rejected ★

Each request is stored as a Sorted Set member with score = time (milliseconds):

- `ZRemRangeByScore`: drop entries older than the window.
- `ZAdd`: record this request.
- `ZCard`: count what is in the window.
- `PExpire`: the key disappears on its own if the user stops sending.
- If over the limit, `ZRem` removes this request's entry again.

**Use it when:** small limits that must be exact, and the app servers' clocks are synced (NTP).

**Watch out:** memory is 1 entry per request inside the window. `member` must be unique. If two requests use the same id, they count as one.

```go
now := time.Now().UnixMilli()
pipe := rdb.TxPipeline()
pipe.ZRemRangeByScore(
	ctx,
	key,
	"-inf",
	strconv.FormatInt(
		now-window.Milliseconds(),
		10,
	),
)
pipe.ZAdd(
	ctx,
	key,
	redis.Z{
		Score: float64(now),
		Member: member,
	},
)
count := pipe.ZCard(ctx, key)
pipe.PExpire(ctx, key, window)
_, err := pipe.Exec(ctx)
if count.Val() > limit {
	// rejected: do not count it
	rdb.ZRem(ctx, key, member)
}
// limit 3, window 2s
// t=0s: true true | t=1.2s: true false
// false | t=2.1s: true true false
```

#### Log without ZRem (avoid)

Same as the previous card, but entries for rejected requests are left in the Sorted Set.

- Rejected requests are still counted.
- A user who keeps sending while blocked extends their own block.

**Use it when:** never, unless you really want to punish clients that do not stop sending.

**Watch out:** in the same test (limit 3, 2-second window), at t=2.1 s all three requests were **rejected**, because the 3 entries rejected at t=1.2 s were still in the window. The Sorted Set held 6 entries with a limit of 3.

```go
pipe := rdb.TxPipeline()
pipe.ZRemRangeByScore(
	ctx,
	key,
	"-inf",
	strconv.FormatInt(
		now-window.Milliseconds(),
		10,
	),
)
pipe.ZAdd(
	ctx,
	key,
	redis.Z{
		Score: float64(now),
		Member: member,
	},
)
count := pipe.ZCard(ctx, key)
pipe.PExpire(ctx, key, window)
_, err := pipe.Exec(ctx)
allowed := count.Val() <= limit
// t=0s: true true | t=1.2s: true false
// false | t=2.1s: false false false (ZCard
// 6)
```

#### Log in Lua with the Redis clock

All steps move into one script, and the time comes from Redis:

- `redis.call('TIME')` returns seconds and microseconds from the Redis server's clock. Every app server uses the same clock.
- The script cleans the window, then checks `ZCARD` **before** `ZADD`. Rejected requests are never stored, so no `ZRem` is needed.
- Only 1 round trip to Redis.

**Use it when:** there is more than one app server and their clocks cannot be guaranteed to be in sync.

**Watch out:** `member` must still be unique: `ZADD` with the same member only replaces the score, so the Sorted Set still holds 1 entry. The clock used is now the Redis server's clock, so that clock has to be right.

```go
var slidingLogScript = redis.NewScript(`
local t = redis.call('TIME')
local now = t[1] * 1000 +
  math.floor(t[2] / 1000)
local window = tonumber(ARGV[2])
redis.call(
  'ZREMRANGEBYSCORE',
  KEYS[1],
  '-inf',
  now - window
)
if redis.call('ZCARD', KEYS[1]) >=
  tonumber(ARGV[1]) then
  return 0
end
redis.call('ZADD', KEYS[1], now, ARGV[3])
redis.call('PEXPIRE', KEYS[1], window)
return 1
`)

ok, err := slidingLogScript.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
	member,
).Int()
// limit 3: 1 1 1 0 0, ZCARD = 3
```

#### Counter: 2 fixed windows + an estimate

Stores only the counter for the current window and the previous one:

- `estimate = previous × (1 − fraction of the current window already passed) + current`.
- If the estimate is still under `limit`, `INCR` the current window's counter.
- Memory stays at 2 counters per identity, whatever the limit.

**Use it when:** large limits with high traffic, where a small difference from the exact number does not matter.

**Watch out:** the formula assumes requests in the previous window were spread evenly. Measured with a limit of 10 per second, 10 requests in the previous window, checked 30% into the current window: the estimate allowed **3** in both cases. The exact log allowed **0** when those 10 requests were at the end of the previous window, and **10** when they were at its start.

```go
var slidingCounterScript = redis.NewScript(`
local limit, window, now =
  tonumber(ARGV[1]),
  tonumber(ARGV[2]),
  tonumber(ARGV[3])
local id = math.floor(now / window)
local elapsed = (now % window) / window
local prev = tonumber(
  redis.call(
    'GET',
    KEYS[1] .. ':' .. (id - 1)
  ) or '0'
)
local curr = tonumber(
  redis.call('GET', KEYS[1] .. ':' .. id)
    or '0'
)
if prev * (1 - elapsed) + curr >= limit then
  return 0
end
redis.call('INCR', KEYS[1] .. ':' .. id)
redis.call(
  'PEXPIRE',
  KEYS[1] .. ':' .. id,
  window * 2
)
return 1
`)

ok, err := slidingCounterScript.Run(
	ctx,
	rdb,
	[]string{key},
	limit,
	window.Milliseconds(),
	time.Now().UnixMilli(),
).Int()
// 10 requests in the last window, checked
// 30% into this one → 10 × 0.7 = 7, 3 more
// allowed
```

</div>

**Recommendation:** the log with `ZRem` (or the Lua version with the Redis clock) for small limits that must be exact. The 2-window counter for large limits. Details in [Sliding Window](#rate-limit--sliding-window).

## Token bucket and leaky bucket

**What it is for:** allowing a reasonable burst (for example a page that calls 5 APIs at once) while keeping the average, or the opposite: smoothing a flow of jobs to a fixed speed.

**Input:** `key`, `capacity` = bucket size (largest burst), `ratePerSec` = tokens added per second.

<div class="versions">

#### Token bucket in Redis (Lua) ★

Store the token count and the last update time in one Hash, then compute the refill when a request arrives:

- `tokens + (now - last) * rate`, capped at `capacity`. No worker is needed to add tokens.
- If there is less than 1 token: reject. Otherwise take 1, save, allow.
- TTL `capacity / rate + 1` seconds. After that the bucket is full again, which is the same as a missing key.

**Use it when:** APIs that may burst up to `capacity` but must average `rate`.

**Watch out:** `now` is sent from the app server's clock, so every server's clock must be in sync. Measured with capacity 5 and rate 5/second, a client sending 10 requests/second for 3 seconds: **19 of 30** allowed (a burst of 5 + about 5 per second).

```go
var tokenBucketScript = redis.NewScript(`
local capacity, rate, now =
  tonumber(ARGV[1]),
  tonumber(ARGV[2]),
  tonumber(ARGV[3])
local tokens = tonumber(
  redis.call('HGET', KEYS[1], 'tokens')
) or capacity
local last   = tonumber(
  redis.call('HGET', KEYS[1], 'last')
) or now
tokens = math.min(
  capacity,
  tokens + (now - last) * rate
)
if tokens < 1 then
  return 0
end
redis.call(
  'HSET',
  KEYS[1],
  'tokens',
  tokens - 1,
  'last',
  now
)
redis.call(
  'EXPIRE',
  KEYS[1],
  math.ceil(capacity / rate) + 1
)
return 1
`)

now := float64(
	time.Now().UnixMilli(),
) / 1000
ok, err := tokenBucketScript.Run(
	ctx,
	rdb,
	[]string{key},
	5,
	1,
	now,
).Int()
// capacity 5, rate 1/s: 1 1 1 1 1 0 0 |
// after 2 seconds: 1 1 0
```

#### Leaky bucket: a queue at a fixed speed

Requests are not allowed or rejected right away; they go into a queue:

- `make(chan Job, 3)`: a bucket with a queue size of 3.
- The worker takes one job on every tick of `time.NewTicker(200ms)`, so the output is an even 5 per second.
- `select` with `default`: if the queue is full, the job is rejected without waiting.

**Use it when:** sending email or SMS, or calling a third-party API that limits speed. The result is an even flow with no bursts.

**Watch out:** this queue lives only in one process's memory and is lost on restart. Measured with 6 jobs at once: **4 accepted** (1 already taken by the worker + 3 in the queue), 2 rejected, processed at 200, 400, 600 and 800 ms.

```go
queue := make(chan Job, 3)
go func() {
	ticker := time.NewTicker(
		200 * time.Millisecond,
	)
	for job := range queue {
		<-ticker.C
		process(job)
	}
}()

select {
case queue <- job: // queued
default: // queue full: reject
}
// 6 jobs at once → 4 accepted, 2 rejected;
// processed at 200, 400, 600, 800 ms
```

</div>

**Recommendation:** a token bucket (or redis_rate, which behaves the same) for APIs. A leaky bucket for smoothing outgoing work. Details in [Token Bucket](#rate-limit--token-bucket).

## The redis_rate library (GCRA)

**What it is for:** a production-ready rate limiter without writing Lua yourself. One small key per identity, and the time comes from the Redis clock.

**Input:** `key` = without the `rate:` prefix (the library adds it), `limit` = `redis_rate.Limit`.

<div class="versions">

#### Allow with PerMinute ★

`limiter.Allow` records 1 request and returns a `*Result`:

- `Allowed`: `1` allowed, `0` rejected.
- `Remaining`: how many can pass right now.
- `RetryAfter`: when to try again; `-1` when not limited.
- `ResetAfter`: when the quota is full again.
- `PerMinute(3)` means 3 per minute with a burst of 3, and one slot comes back every 20 seconds.

**Use it when:** the first choice for rate limiting in production.

**Watch out:** send the key **without** `rate:`. The key `"user:42"` is stored as the String `rate:user:42` with a 1-minute TTL. If you send `"rate:user:42"`, the key in Redis becomes `rate:rate:user:42`.

```go
res, err := limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(3),
)
// #1 Allowed 1, Remaining 2, RetryAfter -1,
// ResetAfter 20s
// #2 Allowed 1, Remaining 1, ResetAfter 40s
// #3 Allowed 1, Remaining 0, ResetAfter 1m
// #4 Allowed 0, RetryAfter 20s
```

#### Limit with your own Burst

Fill in `redis_rate.Limit` directly when the burst must differ from the average:

- `Rate` and `Period`: the long-term average, here 10 per second (1 slot every 100 ms).
- `Burst`: how many may pass at once, here 30.
- The ready-made `PerSecond`, `PerMinute` and `PerHour` always use burst = rate.

**Use it when:** a page that calls many APIs at once, but the average must stay low.

**Watch out:** once the burst is used up, slots come back one at a time at the rate, not all at once. Measured: `AllowN` of 30 all passed, and the next `Allow` was rejected with a `RetryAfter` of about 100 ms.

```go
limit := redis_rate.Limit{
	Rate: 10,
	Burst: 30,
	Period: time.Second,
}
res, err := limiter.AllowN(
	ctx,
	"burst",
	limit,
	30,
)
// Allowed 30, Remaining 0
res, err = limiter.Allow(
	ctx,
	"burst",
	limit,
)
// Allowed 0, RetryAfter ≈ 100ms
```

#### AllowN: one request worth n

`AllowN` counts `n` units at once:

- For example uploading 5 files counts as 5, or a large export counts as 10.
- All or nothing: if fewer than `n` slots are left, `Allowed` = 0 and nothing is used.

**Use it when:** requests have different costs.

**Watch out:** if `n` is larger than `Burst`, the request will **never** pass, even though `RetryAfter` gives a number. Measured: `AllowN` of 5 with `PerSecond(3)` returned a `RetryAfter` of 667 ms, and after waiting that long it was still rejected with the same `RetryAfter`. Cap `n` in your app.

```go
res, err := limiter.AllowN(
	ctx,
	"upload:user:42",
	redis_rate.PerMinute(20),
	5,
)
// Allowed 5, Remaining 15
res, err = limiter.AllowN(
	ctx,
	"upload:user:42",
	redis_rate.PerMinute(20),
	16,
)
// Allowed 0 (15 left < 16), RetryAfter ≈ 3s
```

#### AllowAtMost: take what is left

`AllowAtMost` takes as many as are available, up to `n`:

- `Allowed` holds how many were actually granted.
- Unlike `AllowN`, a partial grant is possible.

**Use it when:** work that can be processed in part, for example sending notifications in batches and sending the rest later.

**Watch out:** check `res.Allowed`; do not assume `n` is always granted. Measured with `PerMinute(3)` and `n` = 5: `Allowed` = 3. The next call gave `Allowed` = 0 with a `RetryAfter` of 20 seconds.

```go
res, err := limiter.AllowAtMost(
	ctx,
	"export:user:42",
	redis_rate.PerMinute(3),
	5,
)
// Allowed 3, Remaining 0
// process res.Allowed items, the rest later
```

#### Reset: unblock

`Reset` deletes the limiter key, so the quota is full again right away.

- For example after a successful login, clear the count of failed login attempts.
- An admin can also use it to unblock one user by hand.

**Use it when:** something happened that makes the old count irrelevant.

**Watch out:** this key is also without `rate:`. Measured: after `Reset`, the next `Allow` got `Allowed` 1 and `Remaining` 2 (full again for `PerMinute(3)`).

```go
err := limiter.Reset(ctx, "login:user:42")
res, err := limiter.Allow(
	ctx,
	"login:user:42",
	redis_rate.PerMinute(3),
)
// Allowed 1, Remaining 2
```

</div>

**Recommendation:** `Allow` with `PerSecond`/`PerMinute`/`PerHour` for most endpoints, `Limit{Burst: ...}` when you need a different burst, and `AllowN` with a capped `n` for costly requests. Details in [The redis_rate Library](#rate-limit--library).

## In memory: golang.org/x/time/rate

**What it is for:** limiting speed inside one process, without Redis. For example a worker that calls a third-party API at most 5 times per second, or a CLI that must not flood a server.

**Input:** `lim` = `*rate.Limiter`, created with `rate.NewLimiter(r, burst)`.

<div class="versions">

#### Allow: answer right away ★

`rate.NewLimiter(r, b)` is a token bucket: it gains `r` tokens per second and holds at most `b`.

- `rate.Every(200*time.Millisecond)` = 1 token every 200 ms = 5 per second.
- A new limiter starts **full** (`b` tokens).
- `Allow()` takes 1 token if there is one and returns `true`, or returns `false` right away without waiting.

**Use it when:** extra requests can be rejected or dropped right away.

**Watch out:** this limiter lives only in one process's memory. Measured with 3 instances behind round robin, each with burst 3: **9 of 12** passed, not 3. For an API with many instances, use Redis.

```go
lim := rate.NewLimiter(
	rate.Every(200*time.Millisecond),
	3,
)
ok := lim.Allow()
// 5 times in a row: true true true false
// false
// after 400 ms: true true false
```

#### Wait: wait until allowed

`Wait(ctx)` blocks until a token is available, then takes it:

- Requests are not rejected, they are slowed down to the rate.
- It returns an error if `ctx` is cancelled, or if waiting would go past the `ctx` deadline.

**Use it when:** background work that must all finish but must not go faster than the limit (for example syncing to a third-party API).

**Watch out:** if the wait would pass the deadline, `Wait` fails right away **without waiting**, with the error `rate: Wait(n=1) would exceed context deadline`. `WaitN` with n larger than the burst also fails right away: `rate: Wait(n=5) exceeds limiter's burst 3`.

```go
lim := rate.NewLimiter(
	rate.Every(200*time.Millisecond),
	3,
)
err := lim.Wait(ctx)
// 6 times in a row, finished at: 0, 0, 0,
// 200, 400, 600 ms
```

#### Reserve: know how long to wait

`Reserve()` books a token now and tells you when it will be ready:

- `r.OK()`: `false` if it can never be met (n larger than the burst).
- `r.Delay()`: how long to wait before you may go.
- `r.Cancel()`: cancel the booking and give the token back.

**Use it when:** you want to decide yourself, for example wait if the delay is small, reject if it is large, or send the delay to the client as `Retry-After`.

**Watch out:** the token is taken as soon as `Reserve` is called. If you decide not to wait, call `Cancel`. Measured: after the burst ran out, the delay was 200 ms, then 400 ms. After the 400 ms one was cancelled, the next booking got 400 ms again, not 600 ms.

```go
r := lim.Reserve()
if !r.OK() {
	// can never be met
}
if d := r.Delay(); d > time.Second {
	// too long: give the token back, reject
	// the request
	r.Cancel()
}
// burst already used: Delay 200ms, then
// 400ms
```

#### rate.Every and what burst means

The two numbers in `NewLimiter` control how it behaves:

- `rate.Every(d)`: turns "1 every d" into a rate per second. `rate.Every(time.Minute/100)` = 1.67 per second (100 per minute).
- `burst` = 1: no burst; requests must be spaced at the rate.
- `burst` = 0: **everything is rejected**, unless the rate is `rate.Inf`.
- `rate.Inf`: no limit, everything passes.

**Use it when:** translating a limit such as "100 per minute" into a limiter.

**Watch out:** burst 0 often happens by accident, for example from an empty config value. Measured: `NewLimiter(10, 0)` rejected every `Allow`, while `NewLimiter(rate.Inf, 0)` allowed every one.

```go
lim := rate.NewLimiter(
	rate.Every(time.Minute/100),
	10,
)
// 100 per minute, 10 at once allowed
// NewLimiter(10, 0) → Allow always false
// NewLimiter(rate.Inf, 0) → Allow always
// true
```

#### SetLimit and SetBurst while running

Limits can be changed without building a new limiter:

- `SetLimit(r)`: change the rate, for example from a reloaded config.
- `SetBurst(b)`: change the maximum.
- Safe to call from other goroutines.

**Use it when:** limits come from config or an admin dashboard and must change without a restart.

**Watch out:** `SetBurst` **does not add tokens** that are already used up. Measured: an empty limiter with burst 1, then `SetBurst(5)`: tokens stayed at 0 and `Allow` stayed `false`. Tokens come back at the rate. On the other hand, `SetLimit(rate.Inf)` makes `Allow` pass right away.

```go
// now 10 per second
lim.SetLimit(rate.Every(
	100 * time.Millisecond,
))
lim.SetBurst(20)
// SetBurst does not refill tokens;
// SetLimit(rate.Inf) → passes right away
```

#### One limiter per key + cleanup

For per-IP or per-user limits in memory, keep limiters in a `map` guarded by a `sync.Mutex`:

- `get(key)`: fetch that key's limiter, or create a new one, and record `lastSeen`.
- `cleanup`: delete limiters that have not been used for a while, so the map does not keep growing.
- Run `cleanup` periodically, for example every minute with a `time.Ticker`.

**Use it when:** the app runs as a single instance, or as a cheap layer in front of a Redis limiter.

**Watch out:** without cleanup, every new IP adds an entry forever, and an attacker with many IPs can use up memory. Measured: 2 IPs each got 3 of 5 (separately), and cleanup removed both once they were idle.

```go
var (
	mu       sync.Mutex
	limiters = map[string]*rate.Limiter{}
	lastSeen = map[string]time.Time{}
)

func get(key string) *rate.Limiter {
	mu.Lock()
	defer mu.Unlock()
	lim, ok := limiters[key]
	if !ok {
		lim = rate.NewLimiter(
			rate.Every(
				200*time.Millisecond,
			),
			3,
		)
		limiters[key] = lim
	}
	lastSeen[key] = time.Now()
	return lim
}
// cleanup: delete keys whose lastSeen is
// older than 3 minutes
```

</div>

**Recommendation:** `Allow` to reject, `Wait` to slow down background work, `Reserve` when you need the delay as a number. For an API with more than one instance, use Redis or redis_rate.

## Identity and key names

**What it is for:** deciding **who** is counted and keeping each endpoint's quota separate, so one user or one endpoint does not use up another's.

**Input:** `ip`, `userID`, `apiKey`, `username`, `plan` = API plan name (for example `"free"`).

<div class="versions">

#### Per IP

The key comes from the client IP, for example `login:ip:203.0.113.7`.

- Works before login, because it needs no user id.
- An office or public Wi-Fi (NAT) shares one IP, so it shares one quota.

**Use it when:** login, register, forgot password and other public endpoints.

**Watch out:** behind a proxy, the IP must be read correctly (see the next section). An attacker with many IPs also gets past a per-IP-only limit.

```go
res, err := limiter.Allow(
	ctx,
	"login:ip:"+ip,
	redis_rate.PerMinute(5),
)
```

#### Per user id ★

The key comes from the user id after the token is verified.

- Fair per person, not affected by NAT or IP changes.
- The rate-limit middleware must run **after** the auth middleware, so the user id is there.

**Use it when:** every endpoint after login.

**Watch out:** token verification must also be cheap (for example a JWT checked without a database query), because it runs before the limiter on every request.

```go
res, err := limiter.Allow(
	ctx,
	"api:user:"+userID,
	redis_rate.PerMinute(100),
)
```

#### Per API key, by plan

The key comes from the API key, and the limit comes from the client's plan.

- A `map[string]redis_rate.Limit` holds each plan's limit.
- Paying clients get a higher limit with no extra code.

**Use it when:** a public API for developers, with free and paid plans.

**Watch out:** one API key can be shared by many people. Measured with a free plan of `PerMinute(2)` and a pro plan of `PerMinute(100)`: out of 5 requests, free passed 2 and pro passed 5.

```go
plans := map[string]redis_rate.Limit{
	"free": redis_rate.PerMinute(2),
	"pro":  redis_rate.PerMinute(100),
}
res, err := limiter.Allow(
	ctx,
	"api:key:"+apiKey,
	plans[plan],
)
```

#### Login: per IP and per username

Two limiters for one request, and the request passes only if **both** allow it:

- Per IP stops one machine trying many accounts.
- Per username stops many IPs guessing one account.

**Use it when:** login, OTP, password reset and every endpoint that is a brute-force target.

**Watch out:** with this code, a request rejected by one limiter still uses a slot in the other. Measured with `PerMinute(5)`: 1 IP trying 20 usernames → 5 passed. 20 IPs trying 1 username → 5 passed.

```go
byIP, err := limiter.Allow(
	ctx,
	"login:ip:"+ip,
	redis_rate.PerMinute(5),
)
byUser, err := limiter.Allow(
	ctx,
	"login:user:"+username,
	redis_rate.PerMinute(5),
)
allowed := byIP.Allowed > 0 &&
	byUser.Allowed > 0
```

#### One key for every endpoint (avoid)

A key without a limit name, for example `user:42` for both `/login` and `/products`.

- Every endpoint shares one quota.
- If the limits differ per endpoint, the GCRA value stored under one limit is read with another, so the results are a mess.

**Use it when:** never. Always put the limit name in the key.

**Watch out:** measured: after 5 `/login` requests with `PerMinute(5)` on the key `user:42`, a `/products` request with `PerMinute(100)` on the same key was **rejected**. With the key `products:user:42`, that request passed.

```go
// /login
limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(5),
)
// /products → rejected
limiter.Allow(
	ctx,
	"user:42",
	redis_rate.PerMinute(100),
)
// allowed
limiter.Allow(
	ctx,
	"products:user:42",
	redis_rate.PerMinute(100),
)
```

#### One global key

One key for all users, for example `sms:global`.

- Protects a shared resource: an SMS provider quota, a third-party API, or a heavy database.
- Usually added **next to** the per-user limit, not instead of it.

**Use it when:** an outside limit applies to the whole app.

**Watch out:** one greedy user can use up everyone's quota. Measured with `PerSecond(3)`: 10 different users sending at once, 3 passed.

```go
res, err := limiter.Allow(
	ctx,
	"sms:global",
	redis_rate.PerSecond(3),
)
// 10 different users at once → 3 allowed
```

</div>

**Recommendation:** per user after login, per IP before login, IP + username for login, and always a limit name in the key. Details in the [Introduction](#rate-limit--pengantar).

## The real IP behind a proxy

**What it is for:** getting the correct client IP when the app sits behind a reverse proxy or load balancer, without it being spoofable through the `X-Forwarded-For` header.

**Input:** `r` = `*http.Request` (or `c` = `*gin.Context`, `router` = `*gin.Engine`), `trusted` = `map[string]bool` with your proxies' IPs (for example `"10.0.0.2"`). The incoming header: `X-Forwarded-For: <whatever the client sent>, <real IP>`.

<div class="versions">

#### RemoteAddr directly

`r.RemoteAddr` is the address actually connected to the app.

- Without a proxy, this is the client IP and cannot be spoofed.
- Behind a proxy, this is the proxy's IP. Every user appears to come from the same IP.

**Use it when:** the app takes requests straight from the internet, with no proxy.

**Watch out:** behind a proxy, every user shares one counter. Measured: after the first user used 5 requests (`PerMinute(5)`), a second user through the same proxy got **429** right away.

```go
host, _, err := net.SplitHostPort(
	r.RemoteAddr,
)
// behind a proxy: host = 10.0.0.2 for every
// user
```

#### Gin: no proxy, SetTrustedProxies(nil)

The Gin version of using `RemoteAddr` directly:

- `router.SetTrustedProxies(nil)`: no proxy is trusted, so `c.ClientIP()` ignores `X-Forwarded-For` and `X-Real-IP`.
- `c.ClientIP()` is then the same as `c.RemoteIP()`, the connection IP without the port.
- `SetTrustedProxies` returns an `error` when an IP or CIDR is invalid. For `nil` the error is always `nil`.

**Use it when:** a Gin app takes requests straight from the internet, with no proxy.

**Watch out:** without this line, Gin trusts every proxy (see the "default" card below). Behind a proxy, `nil` makes every user share the proxy's IP. Measured: from `198.51.100.5` with a fake `6.6.6.6` header, `c.ClientIP()` = `198.51.100.5`.

```go
router := gin.New()
err := router.SetTrustedProxies(nil)

key := "login:ip:" + c.ClientIP()
// from 198.51.100.5, X-Forwarded-For:
// 6.6.6.6 → c.ClientIP() = 198.51.100.5
```

#### Leftmost X-Forwarded-For (avoid)

Takes the first IP from the header.

- The left part of the header is written by the client before the request reaches your proxy.
- The client can change it on every request, so every request gets a fresh counter.

**Use it when:** never for rate limiting or security.

**Watch out:** measured with `PerMinute(5)`: an attacker sent 20 requests with a random fake IP on the left of the header, and **20 of 20** passed.

```go
ip := strings.TrimSpace(
	strings.Split(
		r.Header.Get("X-Forwarded-For"),
		",",
	)[0],
)
// X-Forwarded-For: 1.2.77.9, 203.0.113.7 →
// ip = 1.2.77.9 (fake)
```

#### Rightmost that is not a proxy ★

Trust the header only when the request comes from your own proxy, then read from the right:

- If `RemoteAddr` is not a trusted proxy, ignore the header and use `RemoteAddr`.
- Walk `X-Forwarded-For` from right to left, skipping your proxies' IPs.
- The first IP that is not a proxy is the one your proxy added, so it can be trusted.

**Use it when:** a `net/http` app behind a proxy or load balancer.

**Watch out:** the `trusted` list must contain every proxy on the request path. Measured: the attacker with random fake IPs passed **5 of 20**. A direct request (not through the proxy) with a fake header also passed only 5.

```go
func clientIP(r *http.Request) string {
	ip, _, _ := net.SplitHostPort(
		r.RemoteAddr,
	)
	if !trusted[ip] {
		// not through our proxy: ignore the
		// header
		return ip
	}
	parts := strings.Split(
		r.Header.Get("X-Forwarded-For"),
		",",
	)
	for i := len(parts) - 1; i >= 0; i-- {
		if p := strings.TrimSpace(parts[i]);
			p != "" &&
			!trusted[p] {
			return p
		}
	}
	return ip
}
// X-Forwarded-For: 1.2.77.9, 203.0.113.7
// from 10.0.0.2 → 203.0.113.7
```

#### Gin: default trusts every proxy (avoid)

`gin.New()` and `gin.Default()` without `SetTrustedProxies` trust **every** address as a proxy (`0.0.0.0/0` and `::/0`):

- `c.ClientIP()` reads `X-Forwarded-For`, then `X-Real-IP`, with no setup at all.
- Because every IP in the header counts as a proxy, Gin walks all the way to the **leftmost** IP, the part the client wrote.
- In debug mode, `router.Run()` prints `[WARNING] You trusted all proxies, this is NOT safe.` The warning doesn't appear in release mode or when the server is started with `http.Server`.

**Use it when:** never. Always call `SetTrustedProxies`.

**Watch out:** measured on Gin v1.12.0: a direct request from `10.0.0.9` with `X-Forwarded-For: 6.6.6.6` gave `c.ClientIP()` = `6.6.6.6`. With `PerMinute(5)`, an attacker with random fake IPs passed **20 of 20**.

```go
router := gin.New()
// no SetTrustedProxies:
// every proxy is trusted
key := "login:ip:" + c.ClientIP()
// from 10.0.0.2, X-Forwarded-For:
// 1.2.3.4, 203.0.113.7 →
// c.ClientIP() = 1.2.3.4 (fake)
```

#### Gin: SetTrustedProxies + c.ClientIP() ★

List your own proxies, and Gin applies the "rightmost that isn't a proxy" rule itself:

- `SetTrustedProxies([]string{...})`: proxy IPs or CIDRs (for example `"10.0.0.0/8"`). The header is only read when the connection comes from one of them.
- `c.ClientIP()` walks `X-Forwarded-For` from the right, skips trusted proxies, and returns the first IP that isn't a proxy. No hand-written loop is needed as in Fiber.
- `RemoteIPHeaders`: the headers to read, by default `X-Forwarded-For` then `X-Real-IP`. Limit it to the headers your proxy really writes.

**Use it when:** a Gin app behind your own proxy or load balancer.

**Watch out:** when `X-Forwarded-For` is empty or not a valid IP, Gin tries `X-Real-IP`. Measured: from the proxy with no `X-Forwarded-For` but with `X-Real-IP: 6.6.6.6` → `6.6.6.6`. With `RemoteIPHeaders` set to only `X-Forwarded-For` → `10.0.0.2`. The attacker with random fake IPs passed **5 of 20**.

```go
router := gin.New()
err := router.SetTrustedProxies(
	[]string{"10.0.0.2"},
)
router.RemoteIPHeaders = []string{
	"X-Forwarded-For",
}

key := "login:ip:" + c.ClientIP()
// from 10.0.0.2, X-Forwarded-For:
// 1.2.3.4, 203.0.113.7 →
// c.ClientIP() = 203.0.113.7
```

#### Gin: TrustedPlatform behind Cloudflare

Platforms such as Cloudflare write the client IP in their own header:

- `router.TrustedPlatform = gin.PlatformCloudflare` makes `c.ClientIP()` read `CF-Connecting-IP`.
- Other constants: `gin.PlatformGoogleAppEngine` (`X-Appengine-Remote-Addr`) and `gin.PlatformFlyIO` (`Fly-Client-IP`).
- If that header is empty, Gin goes on to the normal proxy check.

**Use it when:** all traffic surely goes through Cloudflare, and the app can't be reached directly (for example, a firewall that only accepts Cloudflare IPs).

**Watch out:** the platform header is read **before** the proxy list, without checking where the connection comes from. Measured: a direct request from `198.51.100.5` with `CF-Connecting-IP: 6.6.6.6` gave `6.6.6.6`, even with `SetTrustedProxies(nil)`. Without the header, the result was `198.51.100.5`.

```go
router := gin.New()
router.TrustedPlatform =
	gin.PlatformCloudflare
err := router.SetTrustedProxies(nil)

key := "login:ip:" + c.ClientIP()
// CF-Connecting-IP: 203.0.113.7 →
// c.ClientIP() = 203.0.113.7
```

</div>

**Recommendation:** read `X-Forwarded-For` only from trusted proxies, and take the rightmost IP that is not one of your proxies. In Gin, always call `router.SetTrustedProxies`: `nil` with no proxy, or your list of proxies. Never leave the default that trusts every proxy. Details in [Middleware](#rate-limit--middleware).

## Responses when rejected and when Redis fails

**What it is for:** telling the client when it may try again, and deciding what happens when Redis cannot be reached.

**Input:** `res` = result of `limiter.Allow`, `limit` = `redis_rate.Limit`, `c` = `*gin.Context`.

<div class="versions">

#### 429 + Retry-After ★

When rejected, reply with status `429 Too Many Requests` and a `Retry-After` header in seconds:

- `res.RetryAfter` is a `time.Duration`. Round it **up** with `math.Ceil`, so the client does not retry too early.
- `c.Header` sets a response header.
- `c.AbortWithStatusJSON` writes the status and a JSON body, then stops the handlers that come after.

**Use it when:** always, whenever a request is rejected because of the limit.

**Watch out:** you still need `return` after `c.AbortWithStatusJSON`, because `Abort` doesn't stop the function that is running. `c.AbortWithStatus(429)` alone gives an **empty** body. Measured with `PerMinute(3)`: the 4th request got `429`, `Retry-After: 20` and the body `{"errors":"Too Many Requests"}`.

```go
if res.Allowed == 0 {
	c.Header(
		"Retry-After",
		strconv.Itoa(int(math.Ceil(
			res.RetryAfter.Seconds(),
		))),
	)
	c.AbortWithStatusJSON(
		http.StatusTooManyRequests,
		gin.H{
			"errors": "Too Many Requests",
		},
	)
	return
}
// #4 → 429, Retry-After: 20
```

#### X-RateLimit-* headers

Extra headers so the client can slow down before it hits 429:

- `X-RateLimit-Limit`: the limit, from `limit.Burst`.
- `X-RateLimit-Remaining`: slots left, from `res.Remaining`.
- `X-RateLimit-Reset`: seconds until the quota is full again, from `res.ResetAfter`.

**Use it when:** a public API used by other developers.

**Watch out:** the `X-RateLimit-*` headers are not an official standard, and the meaning of `Reset` differs between APIs (seconds from now or a Unix time). Document it in your API docs. Gin (through `net/http`) sends header names in canonical form, for example `X-Ratelimit-Limit`. Header names are case-insensitive. Measured with `PerMinute(3)`: `Remaining` 2, 1, 0, 0 and `Reset` 20, 40, 60, 60.

```go
c.Header(
	"X-RateLimit-Limit",
	strconv.Itoa(limit.Burst),
)
c.Header(
	"X-RateLimit-Remaining",
	strconv.Itoa(res.Remaining),
)
c.Header(
	"X-RateLimit-Reset",
	strconv.Itoa(int(math.Ceil(
		res.ResetAfter.Seconds(),
	))),
)
// #1: 3, 2, 20 | #2: 3, 1, 40 | #3: 3, 0,
// 60
```

#### Redis error: fail open

If `limiter.Allow` returns an error, the request is let through.

- The app keeps working when Redis is down, but without protection for a while.
- `c.Request.Context()` is used as the `ctx` for the Redis command.

**Use it when:** general APIs and read pages, which are better off staying up.

**Watch out:** do not reply 429 on a Redis error, because the problem is on the server, not the client. Measured: with Redis unreachable, the request still got `200`.

```go
res, err := limiter.Allow(
	c.Request.Context(),
	key,
	limit,
)
if err != nil {
	// Redis error: let it through
	c.Next()
	return
}
// Redis down → 200
```

#### Redis error: fail closed

If `limiter.Allow` returns an error, the request is rejected with `503 Service Unavailable`.

- Sensitive endpoints never run without protection.

**Use it when:** login, OTP, password reset, payments.

**Watch out:** use `503`, not `429`. Measured: with Redis unreachable, the request got `503` with the body `{"errors":"Service Unavailable"}`.

```go
res, err := limiter.Allow(
	c.Request.Context(),
	key,
	limit,
)
if err != nil {
	c.AbortWithStatusJSON(
		http.StatusServiceUnavailable,
		gin.H{
			"errors": "Service Unavailable",
		},
	)
	return
}
// Redis down → 503
```

#### Short timeouts for the limiter's client ★

Give the limiter's Redis client short timeouts, so the fail-open or fail-closed decision is made quickly:

- `DialTimeout`: time limit for opening a connection (default 5 seconds).
- `DialerRetries`: how many times to try opening a connection (default 5 in go-redis v9.24).
- `ReadTimeout` and `WriteTimeout`: time limit for waiting on a reply.

**Use it when:** always for the client the limiter uses. It can be a separate client from the cache client.

**Watch out:** with the defaults, every request was held for **25.4 seconds** while Redis was unreachable (5 attempts × 5 seconds) before failing open or closed. Measured: `DialTimeout` of 200 ms alone → 1.4 seconds. Adding `DialerRetries: 1` → **200 ms**.

```go
limiterRdb := redis.NewClient(
	&redis.Options{
		Addr: "localhost:6379",
		DialTimeout: 200 * time.Millisecond,
		DialerRetries: 1,
		ReadTimeout: 200 * time.Millisecond,
		WriteTimeout:
			200 * time.Millisecond,
	},
)
limiter := redis_rate.NewLimiter(limiterRdb)
// Redis down: default 25.4s per request →
// 200ms
```

</div>

**Recommendation:** `429` + a `Retry-After` rounded up, `X-RateLimit-*` for public APIs, fail open for general endpoints, fail closed (`503`) for sensitive ones, and always short timeouts. Details in [Middleware](#rate-limit--middleware).

## Installing the middleware

**What it is for:** running the rate limiter before the handler on every request, without repeating code in every handler.

**Input:** `limiter` = `*redis_rate.Limiter`, `name` = limit name (for example `"login"`), `limit` = `redis_rate.Limit`, `next` = the next handler.

<div class="versions">

#### Gin, per route ★

The middleware is a function that returns a `gin.HandlerFunc`, attached to specific routes:

- `name` keeps each endpoint's key separate.
- Fail open on a Redis error, `429` + headers when rejected, `c.Next()` when allowed.
- Gin handlers don't return an error, so every branch ends with `return`.
- A different limit per endpoint is just a different argument.

**Use it when:** a Gin app with different limits per endpoint.

**Watch out:** create `limiter` once at startup, not inside the middleware, and call `SetTrustedProxies` so `c.ClientIP()` can't be spoofed. Measured with `PerMinute(3)`: 200, 200, 200, then 429. The key in Redis: `rate:login:ip:<ip>`.

```go
var tooMany = gin.H{
	"errors": "Too Many Requests",
}

func RateLimit(
	limiter *redis_rate.Limiter,
	name string,
	limit redis_rate.Limit,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := limiter.Allow(
			c.Request.Context(),
			name+":ip:"+c.ClientIP(),
			limit,
		)
		if err != nil {
			c.Next()
			return
		}
		c.Header(
			"X-RateLimit-Remaining",
			strconv.Itoa(res.Remaining),
		)
		if res.Allowed == 0 {
			ra := math.Ceil(
				res.RetryAfter.Seconds(),
			)
			c.Header(
				"Retry-After",
				strconv.Itoa(int(ra)),
			)
			c.AbortWithStatusJSON(
				http.StatusTooManyRequests,
				tooMany,
			)
			return
		}
		c.Next()
	}
}

router := gin.New()
router.SetTrustedProxies(nil)
router.POST(
	"/login",
	RateLimit(
		limiter,
		"login",
		redis_rate.PerMinute(5),
	),
	loginHandler,
)
// 200, 200, 200, 429 with PerMinute(3)
```

#### Gin, router.Use for every route

The same middleware attached once with `router.Use`:

- Every route uses one limit name, so they share one quota.
- The middleware also runs for paths that do not exist (404).
- It only applies to routes registered **after** `router.Use`.

**Use it when:** a rough limit for the whole API, plus stricter per-route limits for sensitive endpoints.

**Watch out:** measured with `PerMinute(3)`: 2 requests to `/a` + 1 to `/b` used up the quota, then the second request to `/b` **and** a request to a path that does not exist got `429`. The `/health` route registered before `Use` stayed `200` and was never counted.

```go
router.GET("/health", health)
router.Use(RateLimit(
	limiter,
	"global",
	redis_rate.PerMinute(3),
))
router.GET("/a", handlerA)
router.GET("/b", handlerB)
// /a 200, /a 200, /b 200, /b 429,
// /does-not-exist 429, /health 200
```

#### net/http

The standard `net/http` middleware shape: a function that wraps an `http.Handler`.

- `r.Context()` is used as the `ctx` for the limiter's Redis command.
- `http.Error` writes status 429 with a text body.

**Use it when:** `net/http`, chi, or any other router that uses `http.Handler`.

**Watch out:** behind a proxy, replace the `RemoteAddr` IP with the `clientIP` function from the previous section. Measured with `PerMinute(2)`: the 3rd request got `429`, `Retry-After: 30` and the body `Too Many Requests`.

```go
func RateLimit(
	limiter *redis_rate.Limiter,
	limit redis_rate.Limit,
	next http.Handler,
) http.Handler {
	return http.HandlerFunc(func(
		w http.ResponseWriter,
		r *http.Request,
	) {
		ip, _, _ := net.SplitHostPort(
			r.RemoteAddr,
		)
		res, err := limiter.Allow(
			r.Context(),
			"api:ip:"+ip,
			limit,
		)
		if err == nil && res.Allowed == 0 {
			ra := math.Ceil(
				res.RetryAfter.Seconds(),
			)
			w.Header().Set(
				"Retry-After",
				strconv.Itoa(int(ra)),
			)
			http.Error(
				w,
				"Too Many Requests",
				http.StatusTooManyRequests,
			)
			return
		}
		next.ServeHTTP(w, r)
	})
}
// PerMinute(2): 200, 200, 429 (Retry-After:
// 30)
```

</div>

**Recommendation:** per-route middleware, each with its own limit name, placed before expensive work. Add `router.Use` only as a rough limit for the whole API, and register excluded routes (for example `/health`) before the `Use` line. Details in [Middleware](#rate-limit--middleware) and the [Checklist](#rate-limit--checklist).
