Sometimes it is normal for a user to send several requests at once. For example, a page that calls 5 APIs when it opens. A **token bucket** allows bursts like that, while still keeping the average in check.

Picture a bucket of **tokens**:

- Each request takes 1 token.
- The bucket refills slowly at a fixed rate, until it is full.
- If the bucket is empty, the request is rejected.

There are two numbers to set:

| Parameter | Meaning | Example |
| --- | --- | --- |
| `capacity` | how much the bucket holds = the largest burst allowed | 5 |
| `rate` | tokens added per second = the long-run average | 1 per second |

With capacity 5 and 1 token per second, a user may send 5 requests at once (for example a page that calls 5 APIs when it opens). But over the long run, the average stays at 1 per second. That is why token buckets are popular for public APIs.

## No refill process needed

It sounds like you need a program (a worker) that adds tokens every second. You don't.

Just store two things: the **token count** and the **time it was last computed**. When a request arrives, work out how many tokens should have been added since then:

```text
tokens_now = min(capacity, last_tokens + (now − last_time) × rate)
```

Example: capacity 5, rate 1 per second. Last time, there were 2 tokens left, and that was 3 seconds ago. Now tokens = min(5, 2 + 3 × 1) = 5.

`min(capacity, ...)` means the result can never be more than the bucket's capacity.

## Code

The data lives in a **Hash**, a Redis data type that works like a small map of field-value pairs. It has two fields: `tokens` (the token count) and `last` (the time it was last computed).

Computing and saving must happen in one step, so no other request can sneak in the middle. So that part goes in a short Lua script, which Redis runs all at once.

```go
var tokenBucketScript = redis.NewScript(`
local capacity = tonumber(ARGV[1])
local rate     = tonumber(ARGV[2])
local now      = tonumber(ARGV[3])

local tokens = tonumber(redis.call('HGET', KEYS[1], 'tokens')) or capacity
local last   = tonumber(redis.call('HGET', KEYS[1], 'last')) or now

tokens = math.min(capacity, tokens + (now - last) * rate)
if tokens < 1 then
  return 0
end

redis.call('HSET', KEYS[1], 'tokens', tokens - 1, 'last', now)
redis.call('EXPIRE', KEYS[1], math.ceil(capacity / rate) + 1)
return 1
`)

// TokenBucket: a bucket of `capacity` tokens, refilled at `ratePerSec` tokens per second.
func TokenBucket(ctx context.Context, rdb *redis.Client, key string, capacity, ratePerSec float64) (bool, error) {
	now := float64(time.Now().UnixMilli()) / 1000 // seconds, with decimals
	n, err := tokenBucketScript.Run(ctx, rdb, []string{key}, capacity, ratePerSec, now).Int()
	return n == 1, err
}
```

What the script does, step by step:

1. Read `tokens` and `last`. If the key doesn't exist yet, the bucket counts as full (`or capacity`).
2. Add tokens for the time that has passed, but never more than `capacity`.
3. If there's less than 1 token: reject (`return 0`).
4. Otherwise: take 1 token, save, set the TTL, then allow (`return 1`).

The TTL is `capacity / rate + 1` seconds. After that long the bucket is surely full again, which is the same as having no key, so the key is safe to delete.

`now` is sent from Go (`time.Now()`), in seconds with decimals.

Results:

```go
// capacity 5, refills 1 token per second
TokenBucket(ctx, rdb, "rate:api:user:42", 5, 1)

// #1 true  #2 true  #3 true  #4 true  #5 true   ← a burst of 5 passes at once
// #6 false #7 false                             ← the bucket is empty
// after 2 seconds, 2 tokens have refilled:
// #8 true  #9 true  #10 false
```

The first five requests pass right away because the bucket is full. After that the bucket is empty, so #6 and #7 are rejected. After 2 seconds, 2 tokens have refilled, so the next two requests pass.

```anim
{
  "title": "Token bucket (capacity 5, 1 token per second): burst, empty, then refilled",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "script", "label": "Lua script", "sub": "in Redis"}
  ],
  "edges": [
    {"from": "client", "to": "script", "label": "request"},
    {"id": "refill", "from": "script", "to": "script", "label": "tokens = min(5, tokens + time × rate)"},
    {"id": "ok", "from": "script", "to": "client", "label": "1 = allow", "dashed": true},
    {"id": "no", "from": "script", "to": "client", "label": "0 = reject", "dashed": true}
  ],
  "steps": [
    {"nodes": ["client"], "edges": ["client>script"], "token": {"edge": "client>script", "label": "#1"}, "text": "Request #1 arrives; the key doesn't exist yet, so the bucket counts as full (5 tokens)."},
    {"nodes": ["script"], "edges": ["refill"], "text": "The script adds tokens for the time that has passed, but never above the capacity."},
    {"nodes": ["client"], "edges": ["ok"], "token": {"edge": "ok", "label": "1"}, "text": "There's a token: take 1, save, set the TTL, then allow (`return 1`)."},
    {"nodes": ["client"], "edges": ["client>script", "ok"], "token": {"edge": "ok", "label": "#2–#5"}, "text": "Requests #2 to #5 also pass right away; now the bucket is empty."},
    {"nodes": ["client"], "edges": ["client>script", "no"], "token": {"edge": "no", "label": "#6, #7"}, "text": "Requests #6 and #7: fewer than 1 token, so they're rejected (`return 0`)."},
    {"nodes": ["script"], "edges": ["refill"], "text": "After 2 seconds, 2 tokens have refilled, with no refill process."},
    {"nodes": ["client"], "edges": ["client>script", "ok"], "token": {"edge": "ok", "label": "2 pass"}, "text": "The next two requests pass."}
  ]
}
```

If you'd rather not write Lua yourself, the [redis_rate library](#rate-limit--library) gives the same behavior.

## Leaky bucket

A **leaky bucket** is the reverse. Picture a bucket with a hole in the bottom:

- Requests go into the bucket, which is really a queue.
- Requests leave through the hole to be processed, at a fixed rate.
- If the bucket is full, new requests are rejected.

The result is an even flow with no bursts. It is usually used for job queues or network traffic shaping. It is rarely used for answering "allowed or not" in an API, because requests have to wait their turn.

|  | Token bucket | Leaky bucket |
| --- | --- | --- |
| Bursts | allowed, up to `capacity` | no, the output is always even |
| Requests that pass | are processed immediately | wait their turn in the queue |
| Good for | APIs | job queues, sending email or SMS at a steady rate |

GCRA, the algorithm used by the [redis_rate library](#rate-limit--library), is a leaky-bucket variant that stores just one timestamp per identity. It behaves like a token bucket.
