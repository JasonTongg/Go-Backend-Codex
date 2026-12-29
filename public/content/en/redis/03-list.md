A List is an ordered sequence of values under one key. Values can be added or taken from the left (front) or the right (back).

**Used for:** simple queues or stacks.

```go
// push to the right, result is [Eko, Kurniawan, Khannedy]
client.RPush(ctx, "names", "Eko")
client.RPush(ctx, "names", "Kurniawan")
client.RPush(ctx, "names", "Khannedy")

// take and remove from the left
client.LPop(ctx, "names").Val() // "Eko"
client.LPop(ctx, "names").Val() // "Kurniawan"
client.LPop(ctx, "names").Val() // "Khannedy"

// stack: RPush then RPop, take and remove from the right
client.RPush(ctx, "names", "Eko", "Kurniawan", "Khannedy")
client.RPop(ctx, "names").Val() // "Khannedy", the last one pushed

// delete the key
client.Del(ctx, "names")
```

| Combination | Behavior |
| --- | --- |
| `RPush` + `LPop` | queue: first in, first out |
| `RPush` + `RPop` | stack: last in, first out |

## Adding items (push)

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `RPush(ctx, key, values...)` | add to the right (end), several at once | `int64`, the list length now |
| `LPush(ctx, key, values...)` | add to the left (front) | `int64`, the list length now |
| `RPushX` / `LPushX` | same, but only if the key **already exists** | `int64`, `0` if the key does not exist |

```go
client.RPush(ctx, "names", "Eko", "Budi", "Joko") // 3 → [Eko Budi Joko]
client.LPush(ctx, "names", "Rully")               // 4 → [Rully Eko Budi Joko]

// LPush with several values: each goes to the front in turn, so the order is reversed
client.LPush(ctx, "huruf", "a", "b", "c") // [c b a]

client.RPushX(ctx, "kosong", "x")    // 0, the key is not created
client.LPushX(ctx, "names", "Andi") // 5 → [Andi Rully Eko Budi Joko]
```

## Reading a list

Indexes start at `0` on the left. Negative indexes count from the right: `-1` is the last item, `-2` the one before it.

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `LRange(ctx, key, start, stop)` | items from index `start` to `stop` (inclusive), **does not remove** | `[]string` |
| `LIndex(ctx, key, index)` | one item at an index | `string`, `redis.Nil` if out of range |
| `LLen(ctx, key)` | number of items | `int64` |
| `LPos(ctx, key, value, redis.LPosArgs{})` | find the index of a value | `int64`, `redis.Nil` if not found |

```go
// names = [Rully Eko Budi Joko Andi]
client.LRange(ctx, "names", 0, -1).Val()  // all: [Rully Eko Budi Joko Andi]
client.LRange(ctx, "names", 0, 1).Val()   // [Rully Eko]
client.LRange(ctx, "names", -2, -1).Val() // last 2: [Joko Andi]
client.LIndex(ctx, "names", -1).Val()     // "Andi"
client.LLen(ctx, "names").Val()           // 5
client.LPos(ctx, "names", "Joko", redis.LPosArgs{}).Val() // 3
```

## Changing a list

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `LSet(ctx, key, index, value)` | replace the item at an index | `"OK"`, error `index out of range` if the index does not exist |
| `LInsertBefore(ctx, key, pivot, value)` | insert before the item `pivot` | `int64` new length, `-1` if the pivot is not found |
| `LInsertAfter(ctx, key, pivot, value)` | insert after the item `pivot` | same as above |
| `LRem(ctx, key, count, value)` | remove items equal to `value` | `int64`, how many were removed |
| `LTrim(ctx, key, start, stop)` | drop every item outside the range | `"OK"` |

```go
// names = [Rully Eko Budi Joko]
client.LSet(ctx, "names", 1, "Eko K")            // [Rully Eko K Budi Joko]
client.LInsertBefore(ctx, "names", "Joko", "Dina") // [Rully Eko K Budi Dina Joko]
client.LInsertAfter(ctx, "names", "Joko", "Sari")  // [... Dina Joko Sari]
```

The `count` parameter of `LRem` sets how many and from which side:

| `count` | What gets removed | Example on `[a b a c a]`, removing `"a"` |
| --- | --- | --- |
| `1` (positive) | up to `count`, starting from the left | `[b a c a]` |
| `-1` (negative) | up to `count`, starting from the right | `[a b a c]` |
| `0` | every match | `[b c]` |

```go
// each one starts from huruf = [a b a c a]
client.LRem(ctx, "huruf", 1, "a").Val()  // 1 → [b a c a]
client.LRem(ctx, "huruf", -1, "a").Val() // 1 → [a b a c]
client.LRem(ctx, "huruf", 0, "a").Val()  // 3 → [b c]
```

```go
// keep only the 100 newest logs
client.LPush(ctx, "logs", "log baru")
client.LTrim(ctx, "logs", 0, 99) // the rest is dropped
```

## Taking and removing (pop)

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `LPop(ctx, key)` / `RPop(ctx, key)` | take and remove 1 item from the left / right | `string`, `redis.Nil` if the list is empty |
| `LPopCount(ctx, key, n)` / `RPopCount(ctx, key, n)` | take and remove `n` items at once | `[]string` |
| `BLPop(ctx, timeout, keys...)` / `BRPop(...)` | like `LPop`/`RPop`, but **waits** until an item arrives or the timeout passes | `[]string{key, value}`, `redis.Nil` on timeout |

```go
// names = [Rully Eko Budi Dina Joko Sari Andi]
client.LPop(ctx, "names").Val()         // "Rully"
client.RPop(ctx, "names").Val()         // "Andi"
client.LPopCount(ctx, "names", 2).Val() // [Eko Budi]
client.RPopCount(ctx, "names", 2).Val() // [Sari Joko]
```

`BLPop` suits a worker waiting for jobs. The result holds the key name and the value, because `BLPop` can wait on several keys at once.

```go
result, err := client.BLPop(ctx, 5*time.Second, "jobs").Result()
if err == redis.Nil {
	// no job for 5 seconds
} else {
	job := result[1] // result[0] = "jobs" (key name), result[1] = the value
}
```

```go
// jobs = [job-1 job-2]
client.BRPop(ctx, 5*time.Second, "jobs").Val() // [jobs job-2], taken from the right
```

A timeout of `0` means wait forever.

## Moving items between lists

`LMove(ctx, source, destination, takeFrom, putAt)` takes an item from one list and puts it in another in one step. The sides are `"LEFT"` or `"RIGHT"`. The result is a `string`, the moved item.

This pattern is called a **reliable queue**: the job is moved to a `processing` list first. If the worker dies halfway, the job is still there and is not lost.

```anim
{
  "title": "Reliable queue: the job moves to processing first",
  "layout": "sequence",
  "nodes": [
    {"id": "w", "label": "worker"},
    {"id": "q", "label": "`queue`"},
    {"id": "p", "label": "`processing`"}
  ],
  "edges": [
    {"from": "w", "to": "q", "label": "`LMove`"},
    {"from": "q", "to": "p", "label": "job-1"},
    {"from": "p", "to": "w", "label": "`\"job-1\"`", "dashed": true},
    {"id": "work", "from": "w", "to": "w", "label": "process the job"},
    {"id": "rem", "from": "w", "to": "p", "label": "`LRem`"}
  ],
  "steps": [
    {"nodes": ["w"], "edges": ["w>q"], "token": {"edge": "w>q", "label": "LMove"}, "text": "The worker calls `LMove`; `queue` holds `[job-1 job-2]`."},
    {"nodes": ["q", "p"], "edges": ["q>p"], "token": {"edge": "q>p", "label": "job-1"}, "text": "In one step, `job-1` is taken from `queue` and put in `processing`."},
    {"nodes": ["w"], "edges": ["p>w"], "token": {"edge": "p>w", "label": "job-1"}, "text": "The worker gets `\"job-1\"`; now `queue = [job-2]` and `processing = [job-1]`."},
    {"nodes": ["w", "p"], "edges": ["work"], "text": "The worker processes the job; if it dies here, the job is still in `processing` and isn't lost."},
    {"nodes": ["p"], "edges": ["rem"], "token": {"edge": "rem", "label": "LRem"}, "text": "Done: `LRem` removes the job from `processing`."}
  ]
}
```

```go
// queue = [job-1 job-2]
job := client.LMove(ctx, "queue", "processing", "LEFT", "RIGHT").Val() // "job-1"
// queue = [job-2], processing = [job-1]

// ... process the job ...

client.LRem(ctx, "processing", 1, job) // done, remove it from processing
```

`BLMove` is the same but waits until an item arrives. If the list is still empty at the timeout, the result is `redis.Nil`.

```go
// queue = [job-2]
client.BLMove(ctx, "queue", "processing", "LEFT", "RIGHT", 5*time.Second).Val() // "job-2"
// queue = [], processing = [job-2]
```

## Common patterns

| Pattern | Commands | Example |
| --- | --- | --- |
| Queue (FIFO) | `RPush` + `LPop` | message queue |
| Worker queue | `RPush` + `BLPop` | worker waits for jobs without polling |
| Stack (LIFO) | `LPush` + `LPop` | undo history |
| Latest N items | `LPush` + `LTrim(0, N-1)` | last 100 logs or notifications |
| Reliable queue | `LMove` / `BLMove` + `LRem` | jobs are not lost if a worker dies |
