All the commands covered, in one table. Examples for each method are on its own page.

| Feature | Commands | `.Val()` result | When to use |
| --- | --- | --- | --- |
| String | `Set`, `SetEx`, `SetNX`, `SetXX`, `Get`, `GetDel`, `GetEx`, `MSet`, `MGet`, `Append`, `StrLen` | `string`, `bool` (NX/XX), `[]interface{}` (MGet) | cache, session, OTP, lock |
| Counter | `Incr`, `IncrBy`, `Decr`, `DecrBy`, `IncrByFloat` | `int64`, `float64` | views, rate limiting |
| TTL & key | `Expire`, `ExpireAt`, `TTL`, `Persist`, `Del`, `Exists` | `bool`, `time.Duration`, `int64` | manage key lifetime, delete keys |
| List | `LPush`, `RPush`, `LPop`, `RPop`, `BLPop`, `LRange`, `LIndex`, `LLen`, `LSet`, `LInsertBefore`, `LRem`, `LTrim`, `LMove` | `int64` (push), `string` (pop), `[]string` | queue, stack, latest N items |
| Set | `SAdd`, `SRem`, `SIsMember`, `SCard`, `SMembers`, `SRandMember`, `SPop`, `SInter`, `SUnion`, `SDiff`, `SScan` | `int64`, `bool`, `[]string` | unique data, tags, mutual friends |
| Sorted Set | `ZAdd`, `ZIncrBy`, `ZScore`, `ZRank`, `ZRevRank`, `ZCount`, `ZRange`, `ZRangeWithScores`, `ZRevRange`, `ZRangeByScore`, `ZRem`, `ZPopMax`, `ZPopMin`, `BZPopMin` | `float64`, `int64`, `[]string`, `[]redis.Z` | leaderboard, priority queue |
| Hash | `HSet`, `HGet`, `HMGet`, `HGetAll`, `HExists`, `HDel`, `HLen`, `HKeys`, `HVals`, `HIncrBy`, `HSetNX`, `HGetAll(...).Scan` | `string`, `map[string]string`, `[]interface{}` | objects with many fields |
| Geo | `GeoAdd`, `GeoPos`, `GeoDist`, `GeoSearch`, `GeoSearchLocation`, `GeoHash`, `ZRem` | `float64`, `[]string`, `[]redis.GeoLocation` | nearest location |
| HyperLogLog | `PFAdd`, `PFCount`, `PFMerge` | `int64` | unique counts with little memory |
| Pipeline | `Pipelined`, `Pipeline()` + `Exec` | `[]redis.Cmder` | many commands, 1 round trip |
| Transaction | `TxPipelined`, `TxPipeline()`, `Watch` | `[]redis.Cmder`, error `redis.TxFailedErr` | many commands as 1 block, optimistic locking |
| Stream | `XAdd`, `XLen`, `XRange`, `XRead`, `XGroupCreate`, `XReadGroup`, `XAck`, `XPending`, `XClaim`, `XAutoClaim`, `XDel`, `XTrimMaxLen` | `string` (ID), `[]redis.XMessage`, `[]redis.XStream` | job queue, event log |
| Pub/Sub | `Subscribe`, `PSubscribe`, `Channel()`, `ReceiveMessage`, `Publish`, `Unsubscribe`, `PubSubNumSub` | `*redis.PubSub`, `*redis.Message`, `int64` (Publish) | real-time notifications |

Most used on the job: String + TTL (cache), Hash, `Incr` for rate limiting, and `SetNX` for distributed locks.

A card version, with several ways to write each command and a recommendation of which to use, is in the [Cheat Sheet](#redis--cheat-sheet).
