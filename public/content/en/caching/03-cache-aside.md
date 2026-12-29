This chapter builds a complete cache-aside setup with go-redis v9, step by step. The example: caching product data by product ID.

## The three results of Get

When reading from a cache, many people think there are only two results: found or not found. There are actually **three**. The most common bug is treating "miss" and "error" as the same thing.

| Result of `Get` | Meaning | What to do |
| --- | --- | --- |
| `err == nil` | **hit** | decode and return |
| `errors.Is(err, redis.Nil)` | **miss**, the key doesn't exist | load from the database, store in the cache |
| any other `err` | **Redis has a problem** (down, timeout) | log it, load from the database, **don't fail the request** |

Examples of the items in the table above:

```go
raw, err := rdb.Get(ctx, key).Bytes()
switch {
case err == nil:
	// hit: decode raw and return it
case errors.Is(err, redis.Nil):
	// miss: load from the database, store in the cache
default:
	// any other err: Redis has a problem, log it, use the database
}
```

- **Hit**: the data is in the cache.
- **Miss**: the key simply doesn't exist. This is normal, not an error. go-redis marks it with `redis.Nil`.
- **Other errors**: Redis itself has a problem, for example it is down or takes too long to answer (timeout).

In the third case, the application still serves the user from the database. This approach is called **fail open**: when the cache breaks, the application keeps working, only slower. Remember, a cache is only there to speed things up. The application must not go down just because the cache is down.

## Full read path

The code below puts all three cases into one `Get` function. The order: try the cache, load from the database if needed, then store it in the cache.

```go
type ProductCache struct {
	rdb *redis.Client
	db  *gorm.DB
}

func productKey(id int64) string {
	return fmt.Sprintf("shop:product:v1:%d", id)
}

func (c *ProductCache) Get(ctx context.Context, id int64) (*Product, error) {
	key := productKey(id)

	// 1. try the cache
	raw, err := c.rdb.Get(ctx, key).Bytes()
	switch {
	case err == nil:
		var p Product
		if err := json.Unmarshal(raw, &p); err == nil {
			return &p, nil // HIT
		}
		// can't decode (old format?): treat it as a miss
	case errors.Is(err, redis.Nil):
		// MISS: normal, continue to the database
	default:
		// Redis is down or slow: log it, keep serving from the database
		log.Printf("cache get %s: %v", key, err)
	}

	// 2. load from the source of truth
	var p Product
	if err := c.db.WithContext(ctx).First(&p, id).Error; err != nil {
		return nil, err // errors are NOT cached
	}

	// 3. store for next time; a failure here is not the user's problem
	if b, err := json.Marshal(p); err == nil {
		if err := c.rdb.Set(ctx, key, b, 30*time.Minute).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return &p, nil
}
```

Things to notice:

- The code uses `Bytes()` instead of `Result()`. This way the data doesn't need to be converted to a `string` and back again.
- Database errors are returned to the caller and **never stored in the cache**. If they were, a 1-second database hiccup would be shown to everyone for 30 minutes (the whole TTL). (Storing "not found" on purpose is a different technique, see the Stampede, Penetration & Avalanche chapter.)
- If `Set` fails, just log it. The user already got correct data from the database.

## Full write path

When data changes, the old copy in the cache must be thrown away. The order matters: **update the database first, then delete the cache key**.

```go
func (c *ProductCache) Update(ctx context.Context, p *Product) error {
	// 1. the database first
	if err := c.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	// 2. then remove the old copy
	if err := c.rdb.Del(ctx, productKey(p.ID)).Err(); err != nil {
		log.Printf("cache del: %v", err) // the TTL will fix it eventually
	}
	return nil
}
```

If the write happens inside a *transaction* (a group of database changes that must all succeed or all be cancelled), delete the key **after commit**. Commit is the moment the changes are really saved. The Invalidation chapter explains why this order matters.

## A generic helper

With many entities (products, categories, users, etc.), writing the same three steps again and again gets tiring. The fix: one *generic* function, a function that works with any data type.

### The problem: almost identical code

Imagine you write a cache function for products, then another for the list of categories. The flow is exactly the same: check the cache → if it's there, `Unmarshal` → if not, load from the DB → `Marshal` → `Set`. Only these parts differ:

| | Product | Categories |
| --- | --- | --- |
| data type | `*Product` | `[]Category` |
| how to load from the DB | `repo.FindByID(ctx, 42)` | `repo.FindAllCategories(ctx)` |
| key | `shop:product:v1:42` | `shop:categories:v1` |
| TTL | 30 minutes | 1 hour |

The key and TTL are easy: just make them normal parameters. The first two rows need a trick:

- **Different data types** are handled by a *type parameter* `T`.
- **Different ways to load from the DB** are handled by passing a function as a parameter, called `load`.

### The code

Note: this helper is a plain function, not a method. Up to Go 1.26, methods can't have their own type parameters. Since Go 1.27 they can, as long as `go.mod` says at least `go 1.27`, but a plain function works on every Go version.

```go
func GetOrLoad[T any](
	ctx context.Context,
	rdb *redis.Client,
	key string,
	ttl time.Duration,
	load func(ctx context.Context) (T, error),
) (T, error) {
	raw, err := rdb.Get(ctx, key).Bytes()
	if err == nil {
		var v T
		if json.Unmarshal(raw, &v) == nil {
			return v, nil
		}
	} else if !errors.Is(err, redis.Nil) {
		log.Printf("cache get %s: %v", key, err)
	}

	v, err := load(ctx)
	if err != nil {
		return v, err
	}
	if b, err := json.Marshal(v); err == nil {
		if err := rdb.Set(ctx, key, b, ttl).Err(); err != nil {
			log.Printf("cache set %s: %v", key, err)
		}
	}
	return v, nil
}
```

### `[T any]`: a type filled in at the call

`T` is "a type that isn't decided yet". `any` means it can be any type. When the function is called, Go replaces every `T` with the real type.

When it's used for products, Go reads the function as if it were written like this:

```go
func GetOrLoad(..., load func(ctx context.Context) (*Product, error)) (*Product, error) {
	...
	var v *Product          // was: var v T
	json.Unmarshal(raw, &v) // so Unmarshal knows to fill a *Product
	...
}
```

When it's used for categories, every `T` becomes `[]Category`.

`T` is needed because `json.Unmarshal` must know the shape of the data. The JSON text from Redis has to go into a variable of the right type, which is `var v T`.

### `load`: a function as a parameter

```go
load func(ctx context.Context) (T, error)
```

This means `load` is a **function**, not data. It takes a `ctx` and returns a `T` and an `error`. You write its body yourself when you call `GetOrLoad`: it's how to fetch the data from the DB.

`GetOrLoad` doesn't know how to fetch products or categories. It only knows **when** to fetch: when the cache is empty. At that point it calls `load(ctx)`. If the cache has the data, `load` isn't called at all.

### How to use it

```go
product, err := GetOrLoad(ctx, rdb, productKey(42), 30*time.Minute,
	func(ctx context.Context) (*Product, error) {
		return repo.FindByID(ctx, 42)
	})

categories, err := GetOrLoad(ctx, rdb, "shop:categories:v1", time.Hour,
	func(ctx context.Context) ([]Category, error) {
		return repo.FindAllCategories(ctx)
	})
```

What each argument of the first call is:

| Argument | What it is |
| --- | --- |
| `ctx` | the context |
| `rdb` | the Redis client |
| `productKey(42)` | the key: `"shop:product:v1:42"` |
| `30*time.Minute` | the TTL |
| `func(ctx) (*Product, error) {...}` | `load`: how to fetch from the DB when the cache is empty |

You **don't need to write** `GetOrLoad[*Product](...)`. Go sees that `load` returns `*Product`, so it works out by itself that `T = *Product`. As a result, `product` is also a `*Product`, and `categories` is a `[]Category`.

### The flow inside GetOrLoad

1. `rdb.Get(...).Bytes()` tries to read from Redis.
2. If it's **there** (`err == nil`): prepare a holder `var v T`, turn the JSON into a `T` with `Unmarshal`, and return right away. The database isn't touched.
3. If the error is **not** `redis.Nil`, Redis has a problem. Just log it and continue to the database.
4. Call `load(ctx)` to fetch from the database.
5. If `load` fails, return the error and **store nothing** in the cache. At that point `v` holds the zero value of `T` (`nil` for pointers and slices), so the caller just checks `err` as usual.
6. If it succeeds, turn `v` into JSON with `Marshal`, store it with `Set`, and return `v`.

```anim
{
  "title": "The flow inside GetOrLoad",
  "layout": "sequence",
  "nodes": [
    {"id": "gol", "label": "`GetOrLoad`"},
    {"id": "redis", "label": "Redis"},
    {"id": "load", "label": "`load(ctx)`", "sub": "database"}
  ],
  "edges": [
    {"from": "gol", "to": "redis", "label": "`Get`"},
    {"id": "hit", "from": "redis", "to": "gol", "label": "there: JSON", "dashed": true},
    {"id": "miss", "from": "redis", "to": "gol", "label": "`redis.Nil`", "dashed": true},
    {"id": "err", "from": "redis", "to": "gol", "label": "other error", "dashed": true},
    {"id": "log", "from": "gol", "to": "gol", "label": "log it"},
    {"from": "gol", "to": "load", "label": "call"},
    {"id": "lerr", "from": "load", "to": "gol", "label": "error", "dashed": true},
    {"id": "lok", "from": "load", "to": "gol", "label": "`v`", "dashed": true},
    {"id": "set", "from": "gol", "to": "redis", "label": "`Marshal` + `Set`"}
  ],
  "steps": [
    {"nodes": ["gol"], "edges": ["gol>redis"], "token": {"edge": "gol>redis", "label": "Get"}, "text": "`rdb.Get(...).Bytes()` tries to read from Redis."},
    {"nodes": ["gol"], "edges": ["hit"], "token": {"edge": "hit", "label": "JSON"}, "text": "If it's there, the JSON becomes a `T` with `Unmarshal` and is returned right away; the database isn't touched."},
    {"nodes": ["gol"], "edges": ["miss"], "token": {"edge": "miss", "label": "redis.Nil"}, "text": "If the key doesn't exist (`redis.Nil`), continue to the database."},
    {"nodes": ["gol"], "edges": ["err", "log"], "token": {"edge": "err", "label": "error"}, "text": "If the error is not `redis.Nil`, Redis has a problem: just log it and continue to the database."},
    {"nodes": ["load"], "edges": ["gol>load"], "token": {"edge": "gol>load", "label": "ctx"}, "text": "`load(ctx)` is called to fetch from the database."},
    {"nodes": ["gol"], "edges": ["lerr"], "token": {"edge": "lerr", "label": "error"}, "text": "If `load` fails, the error is returned and nothing is stored in the cache."},
    {"nodes": ["gol"], "edges": ["lok"], "token": {"edge": "lok", "label": "v"}, "text": "If it succeeds, `load` returns `v`."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "JSON"}, "text": "`v` is turned into JSON with `Marshal`, stored with `Set`, then returned."}
  ]
}
```

### What it prints

The small program below calls `GetOrLoad` twice for a product, once for categories, and once for a product that isn't in the DB. Here `load` only pretends to read from the DB and prints a message so you can see when it's called.

```go
for i := 1; i <= 2; i++ {
	product, err := GetOrLoad(ctx, rdb, productKey(42), 30*time.Minute,
		func(ctx context.Context) (*Product, error) {
			fmt.Println("  load product from DB")
			return &Product{ID: 42, Name: "Coffee", Price: 25000}, nil
		})
	fmt.Printf("call %d: %+v %v (type %T)\n", i, *product, err, product)
}

categories, err := GetOrLoad(ctx, rdb, "shop:categories:v1", time.Hour,
	func(ctx context.Context) ([]Category, error) {
		fmt.Println("  load categories from DB")
		return []Category{{1, "Drinks"}, {2, "Food"}}, nil
	})
fmt.Printf("categories: %+v %v (type %T)\n", categories, err, categories)

p, err := GetOrLoad(ctx, rdb, productKey(99), time.Minute,
	func(ctx context.Context) (*Product, error) {
		return nil, errors.New("record not found")
	})
fmt.Println("id 99:", p, err)
n, _ := rdb.Exists(ctx, productKey(99)).Result()
fmt.Println("key for id 99 in redis?", n)

s, _ := rdb.Get(ctx, productKey(42)).Result()
fmt.Println("stored in redis:", s)
```

Output:

```
  load product from DB
call 1: {ID:42 Name:Coffee Price:25000} <nil> (type *main.Product)
call 2: {ID:42 Name:Coffee Price:25000} <nil> (type *main.Product)
  load categories from DB
categories: [{ID:1 Name:Drinks} {ID:2 Name:Food}] <nil> (type []main.Category)
id 99: <nil> record not found
key for id 99 in redis? 0
stored in redis: {"id":42,"name":"Coffee","price":25000}
```

What the output shows:

- **Call 1** prints "load product from DB" because the cache is still empty (miss).
- **Call 2** doesn't print it, because the data came from Redis (hit). `load` isn't called.
- The same function works for `*Product` and `[]Category`, and the result type follows each `load`.
- For id 99, `load` fails. The result is `nil`, the error is passed on, and no key is stored in Redis.
- What's stored in Redis is the JSON text from `Marshal`.

**In short:** `GetOrLoad` is a template for the cache-aside flow. `T` fills in the data type, and `load` fills in how to fetch from the DB. You write the flow once and reuse it for any entity.

## Timeouts: a slow cache is worse than no cache

Imagine Redis hangs for 5 seconds, and every request waits for Redis to answer. The cache that was meant to speed things up now makes the application slower.

The fix: give every Redis command a short time limit (*timeout*). If it runs over, treat it as an error and load from the database.

```go
rdb := redis.NewClient(&redis.Options{
	Addr:                  "localhost:6379",
	DialTimeout:           2 * time.Second,
	ReadTimeout:           200 * time.Millisecond,
	WriteTimeout:          200 * time.Millisecond,
	ContextTimeoutEnabled: true, // also respect the deadline of ctx
})
```

| Option | Meaning |
| --- | --- |
| `DialTimeout` | how long to wait while opening a connection |
| `ReadTimeout` / `WriteTimeout` | how long one command may take |
| `ContextTimeoutEnabled` | without `true`, go-redis v9 ignores the deadline of the `ctx` you pass |

The gotcha in the last row: without `ContextTimeoutEnabled: true`, any time limit you put on `ctx` is ignored by go-redis v9.

Once that option is on, you can also give a single call a shorter limit:

```go
cctx, cancel := context.WithTimeout(ctx, 50*time.Millisecond)
defer cancel()
raw, err := rdb.Get(cctx, key).Bytes() // a timeout is just another "error" → fall back to the DB
```

## How to store the value

Data in Redis can be stored in a few formats. The choice affects size, speed, and how easy it is to read.

| Format | Pros | Cons | When |
| --- | --- | --- | --- |
| JSON in a String | simple, readable in `redis-cli` | whole object read and written each time | default choice |
| Hash (`HSet`) | read or change one field (`HGet`, `HIncrBy`) | flat fields only; TTL is for the whole key | objects with counters or often-changed fields |
| msgpack / protobuf | can be smaller than JSON (see the note below the table) | not readable by humans | very high traffic, large values |

("Flat fields only" means you can't have an object inside an object.)

msgpack is **not automatically smaller**. With the default settings of `vmihailenco/msgpack/v5`, one `Product` (id, name, price) is 53 bytes, while its JSON is 52 bytes. For 100 products: 4895 bytes vs 4885 bytes. Only with `enc.UseCompactInts(true)` is msgpack about 25% smaller: 39 bytes for one product and 3495 bytes for 100 products. So if the goal is to save memory, measure with your real data first.

An example of the Hash format from the table above:

```go
key := "shop:product:v1:42"

// HSet: store each product field as a Hash field
rdb.HSet(ctx, key, "name", "Kopi", "price", 25000, "views", 0)
rdb.Expire(ctx, key, 10*time.Minute) // the TTL is for the whole key

// HGet and HIncrBy: read or change just one field
rdb.HGet(ctx, key, "name").Val()        // "Kopi"
rdb.HIncrBy(ctx, key, "views", 1).Val() // 1
```

Whatever the format, include a **version** in the key name (`v1`). When the struct's shape changes, change it to `v2`. The old `v1` data is simply no longer read, so there are no errors from the old format. The next chapter explains this.
