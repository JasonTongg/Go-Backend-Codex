A Set is a collection of **unique** (no duplicates) and **unordered** values.

**Used for:** unique visitors, tags, like lists.

```go
// duplicates are ignored
client.SAdd(ctx, "students", "Eko")
client.SAdd(ctx, "students", "Eko")
client.SAdd(ctx, "students", "Kurniawan")
client.SAdd(ctx, "students", "Khannedy")

client.SCard(ctx, "students").Val()    // int64(3), number of members
client.SMembers(ctx, "students").Val() // []string, random order
```

Because the order is random, compare `SMembers` results with `assert.ElementsMatch`, not `assert.Equal`.

## More Set methods

| Method | What it does | `.Val()` result |
| --- | --- | --- |
| `SAdd(ctx, key, member...)` | add one or more members | `int64` number of **new** members |
| `SCard(ctx, key)` | number of members | `int64` |
| `SMembers(ctx, key)` | all members (random order) | `[]string` |
| `SIsMember(ctx, key, member)` | check whether one member exists | `bool` |
| `SMIsMember(ctx, key, member...)` | check many members at once | `[]bool` |
| `SRem(ctx, key, member...)` | remove members | `int64` number removed |
| `SRandMember(ctx, key)` / `SRandMemberN(ctx, key, n)` | get random members **without** removing them | `string` / `[]string` |
| `SPop(ctx, key)` / `SPopN(ctx, key, n)` | get random members **and remove them** | `string` / `[]string` |
| `SMove(ctx, asal, tujuan, member)` | move a member to another Set | `bool`, `true` if moved |

```go
client.SAdd(ctx, "tags", "go", "redis", "docker").Val() // 3
client.SAdd(ctx, "tags", "go", "k8s").Val()             // 1, "go" already exists
client.SCard(ctx, "tags").Val()                         // 4
client.SMembers(ctx, "tags").Val()                      // [redis k8s docker go], random order

client.SIsMember(ctx, "tags", "go").Val()          // true
client.SMIsMember(ctx, "tags", "go", "java").Val() // [true false]
client.SRem(ctx, "tags", "k8s", "java").Val()      // 1, "java" was never there

// random results, may differ on every run
client.SRandMember(ctx, "tags").Val()     // "redis", Set still has 3 members
client.SRandMemberN(ctx, "tags", 2).Val() // [redis docker], Set still has 3 members
client.SPop(ctx, "tags").Val()            // "redis", Set now has 2 members
client.SPopN(ctx, "tags", 2).Val()        // [go docker], Set is empty and the key is gone

client.SAdd(ctx, "todo", "task1", "task2")
client.SMove(ctx, "todo", "done", "task1").Val() // true: todo=[task2], done=[task1]
client.SMove(ctx, "todo", "done", "task9").Val() // false, task9 is not in todo
```

`SPop` on an empty Set returns the error `redis.Nil`.

## Intersection, union, and difference

The strength of Sets: two Sets can be compared directly inside Redis.

| Method | Result | `.Val()` result |
| --- | --- | --- |
| `SInter(ctx, key...)` | members that are in **every** Set | `[]string` |
| `SUnion(ctx, key...)` | all members combined, no duplicates | `[]string` |
| `SDiff(ctx, key...)` | members of the first Set that are **not** in the others | `[]string` |
| `SInterStore` / `SUnionStore` / `SDiffStore(ctx, tujuan, key...)` | same, but the result is stored in the `tujuan` (destination) key | `int64` size of the result |

Example: who do Eko and Budi follow?

```go
client.SAdd(ctx, "following:eko", "budi", "joko", "rully")
client.SAdd(ctx, "following:budi", "joko", "rully", "eko")

client.SInter(ctx, "following:eko", "following:budi").Val() // [rully joko], followed by both
client.SUnion(ctx, "following:eko", "following:budi").Val() // [rully budi joko eko], everyone
client.SDiff(ctx, "following:eko", "following:budi").Val()  // [budi], followed only by Eko
client.SDiff(ctx, "following:budi", "following:eko").Val()  // [eko], key order matters

client.SInterStore(ctx, "mutual", "following:eko", "following:budi").Val()  // 2
client.SMembers(ctx, "mutual").Val()                                         // [rully joko]
client.SUnionStore(ctx, "all", "following:eko", "following:budi").Val()     // 4
client.SDiffStore(ctx, "only:eko", "following:eko", "following:budi").Val() // 1
```

The order of the results is random.

## SScan for big Sets

`SMembers` fetches every member at once, which is heavy when a Set holds millions. `SScan(ctx, key, cursor, pattern, count)` fetches them a little at a time:

```go
client.SAdd(ctx, "followers", "budi", "joko", "rully", "eko", "dodi")

var cursor uint64
for {
	members, next, err := client.SScan(ctx, "followers", cursor, "*o*", 100).Result()
	if err != nil {
		break
	}
	fmt.Println(members) // [dodi joko eko], the ones containing the letter "o"
	cursor = next
	if cursor == 0 { // 0 = finished
		break
	}
}
```

The pattern `"*"` matches every member. The `100` is only a hint for the batch size, not an exact limit. A small Set usually comes back in one batch.
