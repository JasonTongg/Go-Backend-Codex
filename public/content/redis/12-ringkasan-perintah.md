Semua perintah yang dipelajari, dalam satu tabel. Contoh tiap method ada di tab masing-masing.

| Fitur | Perintah | Hasil `.Val()` | Kapan dipakai |
| --- | --- | --- | --- |
| String | `Set`, `SetEx`, `SetNX`, `SetXX`, `Get`, `GetDel`, `GetEx`, `MSet`, `MGet`, `Append`, `StrLen` | `string`, `bool` (NX/XX), `[]interface{}` (MGet) | cache, session, OTP, lock |
| Counter | `Incr`, `IncrBy`, `Decr`, `DecrBy`, `IncrByFloat` | `int64`, `float64` | views, rate limiting |
| TTL & key | `Expire`, `ExpireAt`, `TTL`, `Persist`, `Del`, `Exists` | `bool`, `time.Duration`, `int64` | atur umur key, hapus key |
| List | `LPush`, `RPush`, `LPop`, `RPop`, `BLPop`, `LRange`, `LIndex`, `LLen`, `LSet`, `LInsertBefore`, `LRem`, `LTrim`, `LMove` | `int64` (push), `string` (pop), `[]string` | queue, stack, N data terbaru |
| Set | `SAdd`, `SRem`, `SIsMember`, `SCard`, `SMembers`, `SRandMember`, `SPop`, `SInter`, `SUnion`, `SDiff`, `SScan` | `int64`, `bool`, `[]string` | data unik, tag, irisan teman |
| Sorted Set | `ZAdd`, `ZIncrBy`, `ZScore`, `ZRank`, `ZRevRank`, `ZCount`, `ZRange`, `ZRangeWithScores`, `ZRevRange`, `ZRangeByScore`, `ZRem`, `ZPopMax`, `ZPopMin`, `BZPopMin` | `float64`, `int64`, `[]string`, `[]redis.Z` | leaderboard, antrian prioritas |
| Hash | `HSet`, `HGet`, `HMGet`, `HGetAll`, `HExists`, `HDel`, `HLen`, `HKeys`, `HVals`, `HIncrBy`, `HSetNX`, `HGetAll(...).Scan` | `string`, `map[string]string`, `[]interface{}` | objek dengan banyak field |
| Geo | `GeoAdd`, `GeoPos`, `GeoDist`, `GeoSearch`, `GeoSearchLocation`, `GeoHash`, `ZRem` | `float64`, `[]string`, `[]redis.GeoLocation` | lokasi terdekat |
| HyperLogLog | `PFAdd`, `PFCount`, `PFMerge` | `int64` | hitung unik dengan memori kecil |
| Pipeline | `Pipelined`, `Pipeline()` + `Exec` | `[]redis.Cmder` | banyak perintah, 1 round trip |
| Transaction | `TxPipelined`, `TxPipeline()`, `Watch` | `[]redis.Cmder`, error `redis.TxFailedErr` | banyak perintah sebagai 1 blok, optimistic lock |
| Stream | `XAdd`, `XLen`, `XRange`, `XRead`, `XGroupCreate`, `XReadGroup`, `XAck`, `XPending`, `XClaim`, `XAutoClaim`, `XDel`, `XTrimMaxLen` | `string` (ID), `[]redis.XMessage`, `[]redis.XStream` | antrian job, event log |
| Pub/Sub | `Subscribe`, `PSubscribe`, `Channel()`, `ReceiveMessage`, `Publish`, `Unsubscribe`, `PubSubNumSub` | `*redis.PubSub`, `*redis.Message`, `int64` (Publish) | notifikasi real-time |

Yang paling sering dipakai di pekerjaan: String + TTL (cache), Hash, `Incr` untuk rate limiting, dan `SetNX` untuk distributed lock.

Versi kartu, dengan beberapa cara menulis setiap perintah dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#redis--cheat-sheet).
