HyperLogLog counts the number of **unique** items without storing the items. It uses at most about 12 KB of memory, no matter how much data there is.

**Used for:** counting daily unique visitors on large websites.

```go
// 9 names added, 6 of them unique
client.PFAdd(ctx, "visitors", "eko", "kurniawan", "khannedy")
client.PFAdd(ctx, "visitors", "eko", "budi", "joko")
client.PFAdd(ctx, "visitors", "budi", "joko", "rully")

client.PFCount(ctx, "visitors").Val() // int64(6)
```

The result is an **estimate** (error of about 0.81%), and the list of items can't be retrieved. If you need an exact count or the list of items, use a Set.

## Other HyperLogLog methods

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `PFAdd(ctx, key, item...)` | add items | `int64`: `1` if the estimate changed, `0` if not |
| `PFCount(ctx, key...)` | estimated number of unique items; several keys = their union without duplicates | `int64` |
| `PFMerge(ctx, dest, key...)` | merge several HyperLogLogs into a new key | `"OK"` |

```go
client.PFAdd(ctx, "visitors:senin", "eko", "budi", "joko").Val() // 1, new items
client.PFAdd(ctx, "visitors:senin", "eko", "budi").Val()         // 0, all seen before
client.PFAdd(ctx, "visitors:senin", "eko", "rully").Val()        // 1, rully is new

client.PFAdd(ctx, "visitors:selasa", "eko", "budi", "andi", "siti")

client.PFCount(ctx, "visitors:senin").Val()                     // 4
client.PFCount(ctx, "visitors:selasa").Val()                    // 4
client.PFCount(ctx, "visitors:senin", "visitors:selasa").Val()  // 6, eko & budi are not counted twice
```

`PFCount` with several keys only counts, it does not store anything. To keep the union (for example daily visitors → weekly), use `PFMerge`:

```go
client.PFMerge(ctx, "visitors:minggu-1", "visitors:senin", "visitors:selasa").Val() // "OK"
client.PFCount(ctx, "visitors:minggu-1").Val()                                      // 6
```

A key that does not exist counts as empty: `PFCount` returns `0`, not an error.

## Memory savings compared to a Set

Tested on the local Redis with 100,000 different users:

| | Set (`SAdd`) | HyperLogLog (`PFAdd`) |
| --- | --- | --- |
| Count | `SCard` = 100000 (exact) | `PFCount` = 100165 (estimate, 0.17% off) |
| Memory | about 5.5 MB | about 14 KB |
| Can list the items | yes (`SMembers`) | no |
| Check whether one item exists | yes (`SIsMember`) | no |
