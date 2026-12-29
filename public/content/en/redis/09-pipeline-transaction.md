Both send many commands in **1 network round trip**. The difference is that a transaction runs its commands as one block that other clients' commands can't interleave with.

**Pipeline**, for speed:

```go
client.Pipelined(ctx, func(pipeliner redis.Pipeliner) error {
	pipeliner.SetEx(ctx, "name", "Eko", time.Second*5)
	pipeliner.SetEx(ctx, "address", "Indonesia", time.Second*5)
	return nil
})
```

**Transaction**, for data consistency (`MULTI ... EXEC`):

```go
client.TxPipelined(ctx, func(pipeliner redis.Pipeliner) error {
	pipeliner.SetEx(ctx, "name", "Joko", time.Second*5)
	pipeliner.SetEx(ctx, "address", "Cirebon", time.Second*5)
	return nil
})
```

Commands inside the function are queued first, then sent all at once when the function returns. Inside the function, use the `pipeliner` variable, not `client`.

```anim
{
  "title": "Pipeline: commands are queued, then sent in 1 round trip",
  "layout": "sequence",
  "nodes": [
    {"id": "fn", "label": "function", "sub": "`pipeliner`"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"id": "queue", "from": "fn", "to": "fn", "label": "`SetEx` name, `SetEx` address: queued first"},
    {"from": "fn", "to": "redis", "label": "all commands at once"},
    {"from": "redis", "to": "fn", "label": "all results", "dashed": true}
  ],
  "steps": [
    {"nodes": ["fn"], "edges": ["queue"], "text": "Inside the function, `pipeliner.SetEx(...)` isn't sent yet; the commands are queued first."},
    {"nodes": ["redis"], "edges": ["fn>redis"], "token": {"edge": "fn>redis", "label": "2 commands"}, "text": "When the function returns, all commands are sent at once in **1 round trip**."},
    {"nodes": ["fn"], "edges": ["redis>fn"], "token": {"edge": "redis>fn", "label": "results"}, "text": "All results are only available after `Pipelined` returns, so a later command can't use an earlier command's result."}
  ]
}
```

|  | `Pipelined` | `TxPipelined` |
| --- | --- | --- |
| Purpose | speed | data consistency |
| 1 round trip | yes | yes |
| Other clients can interleave | yes | no |
| Rollback on failure | no | no |
| Example | caching 1000 products | transferring points from A to B |

Neither fits when a command needs the result of a previous one, because all results are only available after the function returns.

## Reading results from a pipeline

Each command inside the function returns a `*Cmd` right away, but it is still empty. Keep it in a variable and read it **after** `Pipelined` returns.

```go
var incr *redis.IntCmd
var name *redis.StringCmd

cmds, err := client.Pipelined(ctx, func(pipe redis.Pipeliner) error {
	pipe.Set(ctx, "name", "Eko", 0)
	incr = pipe.Incr(ctx, "counter")
	name = pipe.Get(ctx, "name")
	// incr.Val() is still 0 here, nothing has been sent yet
	return nil
})

err        // nil
incr.Val() // 1
name.Val() // "Eko"
len(cmds)  // 3, one redis.Cmder per command, in the order written
cmds[1]    // incr counter: 1
```

| Returned value | Contents |
| --- | --- |
| `cmds []redis.Cmder` | every command, in the order written |
| `err` | the error of the **first** failed command, `nil` if all succeeded |

`err` is also `redis.Nil` when a `Get` hits a missing key. If that is expected, check each command's own error with `name.Err()`.

## Pipeline without a function

`Pipelined` and `TxPipelined` have a manual form: queue the commands, then send them with `Exec`.

```go
pipe := client.Pipeline()
a := pipe.Incr(ctx, "counter")
b := pipe.Incr(ctx, "counter")
cmds, err := pipe.Exec(ctx) // sent only here

a.Val(), b.Val() // 1, 2
len(cmds), err   // 2, nil

tx := client.TxPipeline() // same, but wrapped in MULTI ... EXEC
c := tx.Incr(ctx, "counter")
tx.Exec(ctx)
c.Val() // 3
```

Useful when the commands are added inside a loop or from several functions.

## When one command fails inside a transaction

Redis **still runs the other commands** in the `MULTI ... EXEC` block. There is no rollback.

```go
client.Set(ctx, "name", "Eko", 0) // holds text, not a number

var set *redis.StatusCmd
var bad, ok *redis.IntCmd
_, err := client.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
	set = pipe.Set(ctx, "poin:a", 100, 0)
	bad = pipe.Incr(ctx, "name") // fails: not a number
	ok = pipe.Incr(ctx, "counter")
	return nil
})

err       // ERR value is not an integer or out of range
set.Val() // "OK", poin:a is still saved as 100
bad.Err() // ERR value is not an integer or out of range
ok.Val()  // 1, still executed
```

`TxPipelined` only guarantees the commands run in order without other clients slipping in. Check the data before writing, for example with `Watch`.

## Watch: a transaction with a check

Example: transfer points from A to B, but A's balance must be checked first. Between `Get` and `DecrBy`, another client could change the balance. `Watch` keeps an eye on that key. If it changes before `EXEC`, the transaction is **aborted** with `redis.TxFailedErr` and nothing is written, so we retry.

```go
func transfer(from, to string, amount int) error {
	txf := func(tx *redis.Tx) error {
		// 1. read the balance (use tx, not client)
		saldo, err := tx.Get(ctx, from).Int()
		if err != nil {
			return err
		}
		if saldo < amount {
			return errors.New("saldo tidak cukup")
		}
		// 2. write, only goes through if "from" was not changed by someone else
		_, err = tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
			pipe.DecrBy(ctx, from, int64(amount))
			pipe.IncrBy(ctx, to, int64(amount))
			return nil
		})
		return err
	}

	for i := 0; i < 10; i++ { // retry at most 10 times
		err := client.Watch(ctx, txf, from) // watch the "from" key
		if err != redis.TxFailedErr {
			return err // nil = success, or some other error
		}
		// TxFailedErr: balance changed by someone else, try again
	}
	return errors.New("terlalu banyak percobaan")
}

// poin:a = 100, poin:b = 0
transfer("poin:a", "poin:b", 30)  // nil → poin:a = 70, poin:b = 30
transfer("poin:a", "poin:b", 500) // error "saldo tidak cukup" (insufficient balance)
// 5 goroutines transferring 10 at once → poin:a = 20, poin:b = 80, no points lost
```

| Part | Purpose |
| --- | --- |
| `client.Watch(ctx, fn, keys...)` | watch the keys, then run `fn` |
| `tx.Get(...)` | read data inside `fn` |
| `tx.TxPipelined(...)` | write as `MULTI ... EXEC` |
| `redis.TxFailedErr` | a key changed before `EXEC`, error `redis: transaction failed` |


## Watch in more detail

`Watch` **does not lock** the key. Other clients can still read and write it freely. Watch only asks at `EXEC` time: "has anyone written this key since I started watching?" If so, the transaction is cancelled and we retry. This is called *optimistic locking*.

### Step by step

```anim
{
  "title": "WATCH: the transaction is cancelled if another client writes the key before EXEC",
  "layout": "sequence",
  "nodes": [
    {"id": "a", "label": "client A", "sub": "transfer"},
    {"id": "redis", "label": "Redis"},
    {"id": "b", "label": "client B"}
  ],
  "edges": [
    {"id": "watch", "from": "a", "to": "redis", "label": "`WATCH poin:a`"},
    {"id": "get", "from": "a", "to": "redis", "label": "`GET poin:a`"},
    {"id": "v100", "from": "redis", "to": "a", "label": "100", "dashed": true},
    {"from": "b", "to": "redis", "label": "`SET poin:a 50`"},
    {"id": "exec", "from": "a", "to": "redis", "label": "`MULTI` … `EXEC`"},
    {"id": "fail", "from": "redis", "to": "a", "label": "`TxFailedErr`", "dashed": true},
    {"id": "retry", "from": "a", "to": "redis", "label": "retry: `WATCH`, `GET`"},
    {"id": "v50", "from": "redis", "to": "a", "label": "50", "dashed": true}
  ],
  "steps": [
    {"nodes": ["a"], "edges": ["watch"], "token": {"edge": "watch", "label": "WATCH"}, "text": "Step 1: client A watches `poin:a` with `WATCH`; the key is not locked."},
    {"nodes": ["a"], "edges": ["get", "v100"], "token": {"edge": "v100", "label": "100"}, "text": "Step 2: A reads the balance, `GET poin:a` → 100."},
    {"nodes": ["b"], "edges": ["b>redis"], "token": {"edge": "b>redis", "label": "SET"}, "text": "Step 3: client B is still free to write, `SET poin:a 50`."},
    {"nodes": ["a"], "edges": ["exec"], "token": {"edge": "exec", "label": "EXEC"}, "text": "Step 4: A sends `MULTI`, `DECRBY`, `INCRBY`, `EXEC`."},
    {"nodes": ["a"], "edges": ["fail"], "token": {"edge": "fail", "label": "TxFailedErr"}, "text": "Step 5: `EXEC` is rejected with `redis.TxFailedErr` because `poin:a` was written since it was watched; nothing is written."},
    {"nodes": ["a"], "edges": ["retry", "v50"], "token": {"edge": "v50", "label": "50"}, "text": "Step 6: A retries from step 1, now `GET` → 50."}
  ]
}
```

| Go code | Redis command |
| --- | --- |
| `client.Watch(ctx, fn, keys...)` | `WATCH key...`, then runs `fn` |
| `tx.Get(...)` inside `fn` | `GET` on the same connection |
| `tx.TxPipelined(...)` | `MULTI ... EXEC` |
| done | `UNWATCH` automatically if needed |

### What cancels the transaction

Every row was tested on the local Redis, with the event happening between `WATCH` and `EXEC`:

| Event | Cancelled? |
| --- | --- |
| another client `SET`s the key to a new value | yes |
| another client `SET`s the **exact same** value | yes, what counts is "written", not "value changed" |
| another client calls `Expire` or `Del` on the key | yes |
| the key's TTL runs out (expires) | yes |
| we call `tx.Set` ourselves outside `TxPipelined` | yes |
| one of several watched keys changes | yes |
| another client only does `Get` | no |
| a key that is not watched changes | no |

To trigger `TxFailedErr` on purpose: change the key from another connection (`client`) in the middle of the function.

```go
client.Set(ctx, "a", 100, 0)
client.Set(ctx, "b", 0, 0)

err := client.Watch(ctx, func(tx *redis.Tx) error {
	tx.Get(ctx, "a")
	client.Set(ctx, "a", 50, 0) // pretend to be another client

	_, err := tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
		pipe.Set(ctx, "b", 999, 0)
		return nil
	})
	return err
}, "a")

fmt.Println(err)                        // redis: transaction failed
fmt.Println(err == redis.TxFailedErr)   // true
fmt.Println(client.Get(ctx, "b").Val()) // "0", Set b was not run

// Other events in the table also cancel it. Use ONE of the first lines in fn:
err = client.Watch(ctx, func(tx *redis.Tx) error {
	client.Expire(ctx, "a", time.Minute) // another client sets a TTL → cancelled
	// client.Del(ctx, "a")              // or: another client deletes the key → cancelled
	// tx.Set(ctx, "a", 50, 0)           // or: tx writes outside TxPipelined → cancelled
	_, err := tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
		pipe.Set(ctx, "b", 999, 0) // never runs
		return nil
	})
	return err
}, "a")
fmt.Println(err == redis.TxFailedErr) // true
```

### Watching several keys

```go
client.Watch(ctx, txf, "poin:a", "poin:b") // either one changes → cancelled
```

Watch every key you **read to make a decision**. Keys you only write do not need to be watched.

### Errors from your own function

If `fn` returns its own error, `Watch` returns that error as is, and nothing is written.

```go
err := client.Watch(ctx, func(tx *redis.Tx) error {
	return errors.New("saldo tidak cukup")
}, "poin:a")

fmt.Println(err)                      // saldo tidak cukup
fmt.Println(err == redis.TxFailedErr) // false → do not retry
```

So in the retry loop, retry **only** when `err == redis.TxFailedErr`.

### Example: stock must not go negative

Stock is 5, with 20 buyers at the same time (goroutines).

```go
func beli(key string) error {
	for i := 0; i < 100; i++ {
		err := client.Watch(ctx, func(tx *redis.Tx) error {
			stok, err := tx.Get(ctx, key).Int()
			if err != nil {
				return err
			}
			if stok <= 0 {
				return errors.New("stok habis")
			}
			_, err = tx.TxPipelined(ctx, func(pipe redis.Pipeliner) error {
				pipe.Decr(ctx, key)
				return nil
			})
			return err
		}, key)
		if err != redis.TxFailedErr {
			return err
		}
	}
	return errors.New("terlalu banyak percobaan")
}

// client.Set(ctx, "stok", 5, 0), then 20 goroutines call beli("stok")
// result: 5 succeed, 15 get "stok habis", final stock 0
```

Without `Watch` (a plain `Get` then `Decr`), 20 buyers succeed and the final stock is **-15**, because every buyer reads a stock of 5 before anyone decrements it. With `Watch`, transactions that lose the race are cancelled and retried. The test run had 44 retries; the number differs on every run.

### Important rules

- Read with `tx`, and write only inside `tx.TxPipelined`. A `tx.Set` outside the pipeline runs immediately, is not part of the transaction, and cancels your own transaction.
- Limit the number of retries so you never loop forever when a key changes very often.
- Do not do slow work inside `fn` (calling an API, querying a database). The longer the gap between `WATCH` and `EXEC`, the more often it fails.
- No manual `Unwatch` needed. go-redis cleans up when `Watch` returns.

### When to use what

| Need | Use |
| --- | --- |
| many commands in one send, no checks | `Pipelined` |
| several writes must run together without interruption | `TxPipelined` |
| check data first, then write (balance, stock, quota) | `Watch` + `TxPipelined` |
| add or subtract a number with no condition | just `Incr` / `DecrBy`, already atomic |
| only one process may run (job, cron) | a lock with `SetNX` |
