A Sorted Set is like a Set (unique), but each member has a **score** and is automatically **sorted** by score.

**Used for:** leaderboards, rankings, priority queues.

```go
client.ZAdd(ctx, "scores", redis.Z{Score: 100, Member: "Eko"})
client.ZAdd(ctx, "scores", redis.Z{Score: 85, Member: "Budi"})
client.ZAdd(ctx, "scores", redis.Z{Score: 95, Member: "Joko"})

// positions 0 to 2, lowest score to highest
client.ZRange(ctx, "scores", 0, 2).Val() // [Budi Joko Eko]

// take AND remove the member with the highest score
client.ZPopMax(ctx, "scores").Val()[0].Member // "Eko"
client.ZPopMax(ctx, "scores").Val()[0].Member // "Joko"
client.ZPopMax(ctx, "scores").Val()[0].Member // "Budi"
```

`ZPopMax` returns `[]redis.Z`, which is why it's written `.Val()[0].Member`. The opposites: `ZRevRange` (highest to lowest) and `ZPopMin` (lowest score).

|  | Set (`SAdd`) | Sorted Set (`ZAdd`) |
| --- | --- | --- |
| Contents | members only | member + score |
| Duplicates | ignored | score is updated |
| Order | random | sorted by score |
| Count | `SCard` | `ZCard` |
| Get all | `SMembers` | `ZRange` / `ZRevRange` |

## Adding members and changing scores

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `ZAdd(ctx, key, z...)` | add members, or replace the score if they exist | `int64` number of **new** members |
| `ZAddNX(ctx, key, z...)` | only add new members, existing scores are left alone | `int64` |
| `ZAddXX(ctx, key, z...)` | only update existing members, never adds | `int64` |
| `ZAddGT(ctx, key, z...)` | update only if the new score is **greater** | `int64` |
| `ZAddLT(ctx, key, z...)` | update only if the new score is **smaller** | `int64` |
| `ZAddArgs(ctx, key, redis.ZAddArgs{...})` | any combination of the options above, plus `Ch` | `int64` |
| `ZIncrBy(ctx, key, tambah, member)` | add to the score (can be negative) | `float64` new score |

```go
client.ZAdd(ctx, "scores",
	redis.Z{Score: 100, Member: "Eko"},
	redis.Z{Score: 85, Member: "Budi"},
	redis.Z{Score: 95, Member: "Joko"},
	redis.Z{Score: 70, Member: "Rully"},
).Val() // 4

client.ZAdd(ctx, "scores", redis.Z{Score: 90, Member: "Budi"}).Val()  // 0, but Budi's score is now 90
client.ZAddNX(ctx, "scores", redis.Z{Score: 1, Member: "Budi"}).Val() // 0, Budi already exists, stays 90
client.ZAddXX(ctx, "scores", redis.Z{Score: 50, Member: "Dodi"}).Val() // 0, Dodi does not exist, not added

client.ZAddGT(ctx, "scores", redis.Z{Score: 60, Member: "Rully"}).Val() // 0, 60 < 70, Rully stays 70
client.ZAddLT(ctx, "scores", redis.Z{Score: 120, Member: "Eko"}).Val()  // 0, 120 > 100, Eko stays 100

client.ZAddArgs(ctx, "scores", redis.ZAddArgs{
	GT: true, Ch: true,
	Members: []redis.Z{{Score: 75, Member: "Rully"}},
}).Val() // 1, Rully is now 75 and counted because of Ch

client.ZIncrBy(ctx, "scores", 15, "Joko").Val() // 110
client.ZIncrBy(ctx, "scores", 10, "Dodi").Val() // 10, new member created starting from 0
```

`ZAdd` and its variants count only **new** members, so a score update returns `0`. With `Ch: true`, members whose score changed are counted too. `ZAddGT` is handy for keeping a player's high score.

## Reading scores and ranks

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `ZScore(ctx, key, member)` | score of one member | `float64` |
| `ZMScore(ctx, key, member...)` | scores of many members | `[]float64` (missing member = `0`) |
| `ZRank(ctx, key, member)` | position counted from the **lowest** score | `int64`, starting at 0 |
| `ZRevRank(ctx, key, member)` | position counted from the **highest** score | `int64`, starting at 0 |
| `ZCard(ctx, key)` | number of members | `int64` |
| `ZCount(ctx, key, min, max)` | number of members with a score between min and max | `int64` |

```go
// current contents: Dodi 10, Rully 75, Budi 90, Eko 100, Joko 110
client.ZScore(ctx, "scores", "Budi").Val()           // 90
client.ZMScore(ctx, "scores", "Budi", "Siapa").Val() // [90 0]

client.ZRevRank(ctx, "scores", "Joko").Val() // 0, rank 1
client.ZRevRank(ctx, "scores", "Eko").Val()  // 1, rank 2
client.ZRank(ctx, "scores", "Eko").Val()     // 3, counted from the lowest

client.ZCard(ctx, "scores").Val()                  // 5
client.ZCount(ctx, "scores", "80", "100").Val()    // 2 (Budi, Eko)
client.ZCount(ctx, "scores", "(90", "+inf").Val()  // 2, "(" = greater than 90, 90 excluded
client.ZCount(ctx, "scores", "-inf", "+inf").Val() // 5, all of them
```

Min and max are `string`s: `"-inf"`/`"+inf"` mean no limit, and a `(` prefix excludes that number. `ZScore`, `ZRank`, and `ZRevRank` return the error `redis.Nil` when the member does not exist.

## Fetching by position or score

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `ZRange(ctx, key, start, stop)` | positions start to stop, lowest score first | `[]string` |
| `ZRangeWithScores(ctx, key, start, stop)` | same, with scores | `[]redis.Z` |
| `ZRevRange(ctx, key, start, stop)` | positions start to stop, highest score first | `[]string` |
| `ZRevRangeWithScores(ctx, key, start, stop)` | same, with scores | `[]redis.Z` |
| `ZRangeByScore(ctx, key, &redis.ZRangeBy{...})` | by score range | `[]string` |
| `ZRangeArgs(ctx, redis.ZRangeArgs{...})` | newer all-in-one version (position, score, reverse, limit) | `[]string` |

```go
client.ZRange(ctx, "scores", 0, -1).Val()           // [Dodi Rully Budi Eko Joko], -1 = to the end
client.ZRangeWithScores(ctx, "scores", 0, 1).Val()  // [{10 Dodi} {75 Rully}]
client.ZRevRange(ctx, "scores", 0, 2).Val()         // [Joko Eko Budi]
client.ZRevRangeWithScores(ctx, "scores", 0, 2).Val() // [{110 Joko} {100 Eko} {90 Budi}]

client.ZRangeByScore(ctx, "scores", &redis.ZRangeBy{
	Min: "80", Max: "100",
}).Val() // [Budi Eko]

client.ZRangeByScore(ctx, "scores", &redis.ZRangeBy{
	Min: "-inf", Max: "+inf", Offset: 0, Count: 2, // like LIMIT in SQL
}).Val() // [Dodi Rully]

client.ZRangeArgs(ctx, redis.ZRangeArgs{
	Key: "scores", Start: "+inf", Stop: "90", ByScore: true, Rev: true,
}).Val() // [Joko Eko Budi], scores 90 and up, highest first
```

## Leaderboard example

```go
// top 3
for i, z := range client.ZRevRangeWithScores(ctx, "scores", 0, 2).Val() {
	fmt.Printf("%d. %s %.0f\n", i+1, z.Member, z.Score)
}
// 1. Joko 110
// 2. Eko 100
// 3. Budi 90

// one player's rank
rank, err := client.ZRevRank(ctx, "scores", "Eko").Result()
if err == redis.Nil {
	fmt.Println("belum ada skor")
} else {
	fmt.Println("peringkat", rank+1) // prints "peringkat 2" (rank 2), because rank starts at 0
}
```

`z.Member` is an `interface{}`. If you need a `string`, write `z.Member.(string)`.

## Removing and popping members

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `ZRem(ctx, key, member...)` | remove specific members | `int64` number removed |
| `ZRemRangeByScore(ctx, key, min, max)` | remove by score range | `int64` |
| `ZRemRangeByRank(ctx, key, start, stop)` | remove by position (lowest first) | `int64` |
| `ZPopMax(ctx, key, n...)` / `ZPopMin(ctx, key, n...)` | get and remove the highest / lowest scores, `n` optional (default 1) | `[]redis.Z` |
| `BZPopMin(ctx, timeout, key...)` | like `ZPopMin`, but **waits** when empty | `*redis.ZWithKey` |

```go
// contents: Dodi 10, Rully 75, Budi 90, Eko 100, Joko 110
client.ZRem(ctx, "scores", "Dodi").Val()                    // 1
client.ZRemRangeByScore(ctx, "scores", "-inf", "(80").Val() // 1, Rully (below 80) removed
client.ZRemRangeByRank(ctx, "scores", 0, 0).Val()           // 1, Budi (lowest score) removed
client.ZPopMax(ctx, "scores", 2).Val()                      // [{110 Joko} {100 Eko}], now empty
```

Priority queue: the lowest score is processed first.

```go
client.ZAdd(ctx, "jobs",
	redis.Z{Score: 3, Member: "job-c"},
	redis.Z{Score: 1, Member: "job-a"},
	redis.Z{Score: 2, Member: "job-b"},
)
client.ZPopMin(ctx, "jobs").Val() // [{1 job-a}]

for {
	job, err := client.BZPopMin(ctx, 5*time.Second, "jobs").Result()
	if err == redis.Nil {
		break // no new job for 5 seconds
	}
	fmt.Println(job.Member, job.Score)
}
// job-b 2
// job-c 3
// (waits 5 seconds, then redis.Nil)
```
