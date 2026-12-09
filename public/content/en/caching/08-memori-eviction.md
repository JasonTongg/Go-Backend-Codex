Sooner or later, a cache fills up. So from the start you need to decide two things:

1. How much memory Redis may use (`maxmemory`).
2. Which keys are removed when memory is full (`maxmemory-policy`).

Automatically removing keys when memory is full is called **eviction**.

## The simple picture

Think of Redis as a fridge:

- `maxmemory` = **the size of the fridge**, the amount of RAM Redis may use.
- `maxmemory-policy` = **the rule for when the fridge is full**: when something new comes in, what gets taken out.

| Setting | Default | What it means for a cache |
| --- | --- | --- |
| `maxmemory` | `0` | no limit: Redis keeps growing until the server runs out of RAM |
| `maxmemory-policy` | `noeviction` | once there is a limit and it's full, every `Set` **fails** |

How to see both settings on a Redis that has not been changed:

```bash
# memory limit: 0 means no limit
redis-cli CONFIG GET maxmemory
# 1) "maxmemory"
# 2) "0"

# rule when full: the default is noeviction
redis-cli CONFIG GET maxmemory-policy
# 1) "maxmemory-policy"
# 2) "noeviction"
```

These two defaults are safe for important data, but **wrong for a cache**. For a Redis used as a cache, change both. Each setting is explained below, followed by practical steps to set them (Steps 1–4) and an experiment.

## maxmemory

This setting decides Redis's memory limit.

On 64-bit systems, Redis has **no memory limit** by default. It keeps growing until the operating system kills it. For a cache, always set a limit:

```text
# redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lfu
```

You can also change these settings from Go. This applies when Redis runs on your own server. Managed services (Redis run for you by a cloud provider) like ElastiCache or Memorystore set them in a parameter group and may block the `CONFIG` command.

```go
rdb.ConfigSet(ctx, "maxmemory", "2gb")
rdb.ConfigSet(ctx, "maxmemory-policy", "allkeys-lfu")

rdb.ConfigGet(ctx, "maxmemory-policy").Val() // map[maxmemory-policy:allkeys-lfu]
```

Careful: `ConfigSet` from Go, like `CONFIG SET` in `redis-cli`, lasts only **until Redis restarts**. For a permanent setting, see Step 3 below.

## Eviction policies

This section answers: what does Redis do when memory has reached `maxmemory` and a new key must be written?

| Policy | Removes | Fits |
| --- | --- | --- |
| `noeviction` (**default**) | nothing; new writes **fail** with an OOM error | data that must never be lost; **wrong for a cache** |
| `allkeys-lru` | the key **least recently** used | general cache |
| `allkeys-lfu` | the key **least frequently** used | cache with clearly popular keys (**usually the best**) |
| `allkeys-random` | a random key | all keys are equally important |
| `volatile-lru` | least recently used, only **keys with a TTL** | Redis shared between cache and permanent data |
| `volatile-lfu` | least frequently used, only keys with a TTL | same as above |
| `volatile-random` | random, only keys with a TTL | rarely |
| `volatile-ttl` | the key with the **shortest TTL left** | rarely |

How to set each policy in the table (pick only one):

```bash
# lasts until restart; the last one run is the one used
redis-cli CONFIG SET maxmemory-policy noeviction       # reject new writes (default)
redis-cli CONFIG SET maxmemory-policy allkeys-lru      # any key, least recently used
redis-cli CONFIG SET maxmemory-policy allkeys-lfu      # any key, least frequently used
redis-cli CONFIG SET maxmemory-policy allkeys-random   # any key, random
redis-cli CONFIG SET maxmemory-policy volatile-lru     # keys with a TTL, least recently used
redis-cli CONFIG SET maxmemory-policy volatile-lfu     # keys with a TTL, least frequently used
redis-cli CONFIG SET maxmemory-policy volatile-random  # keys with a TTL, random
redis-cli CONFIG SET maxmemory-policy volatile-ttl     # keys with a TTL, shortest TTL left
```

How to read the policy names:

- **`allkeys-...`**: any key may be removed.
- **`volatile-...`**: only keys that have a TTL may be removed.
- **OOM** (*out of memory*): an error because memory has run out.

**LRU vs LFU**, with a wardrobe analogy:

- **LRU** (*least recently used*): remove what **hasn't been used for the longest time**. The shirt you last wore a year ago goes first.
- **LFU** (*least frequently used*): remove what is **used least often**. The shirt you've worn only once goes first, even if you wore it yesterday.

The difference shows up with one-off reads. Say a process reads many old pages just once. Under LRU, those old pages become "recently used" and can push out popular keys. Under LFU they can't, because those old pages are still rarely used.

## Step 1: pick a policy

Answer one question: **does this Redis hold only cache?**

| What Redis holds | Policy | Why |
| --- | --- | --- |
| Cache only | `allkeys-lfu` | any key may be removed; the least often used goes first |
| Cache + important data (sessions, queues, locks) | `volatile-lru` | only keys with a TTL may be removed |
| Only important data that must not be lost | `noeviction` | an error is better than data silently disappearing |

If you pick `volatile-lru`, **every** cache key must have a TTL. Keys without a TTL are never removed. If no key has a TTL at all, it behaves like `noeviction`: writes fail when memory is full. See also *One Redis for cache, one for data* below.

## Step 2: pick a size

| Situation | `maxmemory` size |
| --- | --- |
| Learning on a laptop | `100mb` – `256mb` |
| A server dedicated to a Redis cache | about **60–75% of the server's RAM** |
| A server that also runs other applications | the RAM left after those applications, minus a safety margin |

Why not 100% of RAM? When Redis saves a snapshot (RDB), it makes a copy of its process (*fork*), which can need extra memory. The operating system needs room too.

Write units without a space: `100mb`, `512mb`, `1gb`, `2gb`. A number without a unit is read as bytes.

## Step 3: apply the setting

How you apply it depends on how Redis runs:

| How Redis runs | How to set it | Survives a restart? |
| --- | --- | --- |
| Any way | `redis-cli CONFIG SET`, or `rdb.ConfigSet` from Go | **no** |
| Installed directly (apt, brew) | edit `redis.conf` | yes |
| Docker | arguments in `docker run` or `docker-compose.yml` | yes |
| Managed service (ElastiCache, Memorystore, Upstash) | dashboard or parameter group | yes |

### a. Temporary: redis-cli

Takes effect immediately, no restart. Good for trying things out, but gone when Redis restarts.

```bash
redis-cli CONFIG SET maxmemory 100mb
redis-cli CONFIG SET maxmemory-policy allkeys-lfu
```

### b. Permanent: redis.conf

If Redis was installed with `apt install redis-server` (Ubuntu/WSL), the file is `/etc/redis/redis.conf`. On macOS with Homebrew it's usually `/opt/homebrew/etc/redis.conf`.

Open the file and find the lines `# maxmemory <bytes>` and `# maxmemory-policy noeviction`. Remove the `#` in front, then change the values:

```text
maxmemory 100mb
maxmemory-policy allkeys-lfu
```

Then restart Redis so it reads the file again:

```bash
sudo service redis-server restart      # Ubuntu / WSL
sudo systemctl restart redis-server    # Linux with systemd
brew services restart redis            # macOS
```

### c. Permanent: Docker

The official `redis` image doesn't use a `redis.conf`, so pass the settings as `redis-server` arguments:

```bash
docker run -d --name redis -p 6379:6379 redis:7 \
  redis-server --maxmemory 100mb --maxmemory-policy allkeys-lfu
```

With docker-compose:

```yaml
services:
  redis:
    image: redis:7
    ports:
      - "6379:6379"
    command: redis-server --maxmemory 100mb --maxmemory-policy allkeys-lfu
```

After changing `command`, run `docker compose up -d` so the container is recreated.

### d. Managed services

ElastiCache, Memorystore, and similar services set this in a dashboard or *parameter group*. `maxmemory` usually follows from the instance size you chose, so only `maxmemory-policy` needs changing. `CONFIG SET` is often blocked on these services.

## Step 4: check that it's active

```bash
redis-cli CONFIG GET maxmemory
# 1) "maxmemory"
# 2) "104857600"          ← 100 MB in bytes

redis-cli CONFIG GET maxmemory-policy
# 1) "maxmemory-policy"
# 2) "allkeys-lfu"

redis-cli INFO memory | grep -E "used_memory_human|maxmemory_human|maxmemory_policy"
# used_memory_human:1.02M
# maxmemory_human:100.00M
# maxmemory_policy:allkeys-lfu
```

From Go:

```go
rdb.ConfigGet(ctx, "maxmemory").Val()        // map[maxmemory:104857600]
rdb.ConfigGet(ctx, "maxmemory-policy").Val() // map[maxmemory-policy:allkeys-lfu]
```

After that, watch `evicted_keys` in `INFO stats`. If it keeps rising fast, the memory is too small for your cache: raise `maxmemory`, make values smaller, or shorten TTLs.

## Experiment: watching eviction happen

The easiest way to understand it is to see it: give Redis a 5 MB limit, then fill it with about 10 MB of data.

Use a **separate Redis just for this experiment**, not one that holds data. The experiment empties Redis (`FLUSHALL`), and while it runs Redis may remove any key. Start a second Redis on port 6390 in another terminal:

```bash
redis-server --port 6390 --save ''        # local Redis; --save '' = no snapshots
# or with Docker:
docker run --rm -p 6390:6379 redis:7
```

This program writes about 10 MB of data to Redis, then checks which keys are left:

```go
package main

import (
	"context"
	"fmt"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
)

func main() {
	ctx := context.Background()
	rdb := redis.NewClient(&redis.Options{Addr: "localhost:6390"})
	value := strings.Repeat("x", 1024) // 1 KB

	// write 10,000 keys × 1 KB = about 10 MB, while the limit is 5 MB
	for i := 0; i < 10000; i++ {
		if err := rdb.Set(ctx, fmt.Sprintf("cache:%d", i), value, time.Hour).Err(); err != nil {
			fmt.Printf("Set failed at key #%d: %v\n", i, err)
			break
		}
	}

	fmt.Println("number of keys:", rdb.DBSize(ctx).Val())
	fmt.Println("cache:0 still there?", rdb.Exists(ctx, "cache:0").Val() == 1)
	fmt.Println("cache:9999 still there?", rdb.Exists(ctx, "cache:9999").Val() == 1)
}
```

**Experiment 1: `allkeys-lru`.** Set a 5 MB limit, then run the program:

```bash
redis-cli -p 6390 FLUSHALL
redis-cli -p 6390 CONFIG SET maxmemory 5mb
redis-cli -p 6390 CONFIG SET maxmemory-policy allkeys-lru
go run .
redis-cli -p 6390 INFO stats | grep evicted_keys
```

```text
number of keys: 3037
cache:0 still there? false
cache:9999 still there? true
evicted_keys:7010
```

**Experiment 2: `noeviction`.** Repeat with the other policy:

```bash
redis-cli -p 6390 FLUSHALL
redis-cli -p 6390 CONFIG RESETSTAT          # evicted_keys starts from 0 again
redis-cli -p 6390 CONFIG SET maxmemory-policy noeviction
go run .
redis-cli -p 6390 INFO stats | grep evicted_keys
```

```text
Set failed at key #3037: OOM command not allowed when used memory > 'maxmemory'.
number of keys: 3037
cache:0 still there? true
cache:9999 still there? false
evicted_keys:0
```

The results (Redis 7.0; the numbers may differ slightly on other versions):

|  | `allkeys-lru` | `noeviction` |
| --- | --- | --- |
| Successful `Set`s | 10,000 (all) | 3,037, then an OOM error |
| Keys left | 3,037, the **newest** | 3,037, the **first** ones |
| `evicted_keys` | 7,010 | 0 |
| What the app sees | every write succeeds, old keys vanish silently | writes fail, old data is safe |
| Good for | cache | data that must not be lost |

That's why a cache Redis must use an `allkeys-*` policy: with `noeviction`, a full cache makes the application fail, even though cache data can be thrown away at any time.

## One Redis for cache, one for data

Problems appear when the same Redis holds cache **and** data that must not be lost (sessions, queues, Streams, locks):

- With `allkeys-*`, Redis may remove a session or a job in a queue.
- With `noeviction`, a full cache makes **every** write fail, including writes to the queue.

Best: use **separate Redis instances** (or at least separate settings) for cache and for data that must last.

If they must share, use `volatile-lru`, and make sure **every** cache key has a TTL and permanent keys don't. That way only cache keys can be removed.

## How Redis removes expired keys

A key whose TTL has passed is **never returned** to a client again. But it isn't always removed from memory at the exact moment it expires. Redis uses two methods:

- **Lazy**: the key is removed when someone tries to read it.
- **Active**: Redis regularly checks random keys with a TTL and removes the expired ones.

So `used_memory` can stay a little high for a while after many keys expire. That's normal.

## Checking memory

To keep an eye on memory use, use these commands:

```go
fmt.Println(rdb.Info(ctx, "memory").Val())
// used_memory_human:1.21G
// maxmemory_human:2.00G
// mem_fragmentation_ratio:1.08

rdb.MemoryUsage(ctx, "shop:product:v1:42").Val() // 1184 (bytes, including overhead)
rdb.DBSize(ctx).Val()                            // number of keys in this database

// INFO stats: how many keys expired and how many were evicted
fmt.Println(rdb.Info(ctx, "stats").Val())
// expired_keys:5120
// evicted_keys:0
```

| Field in `INFO` | Meaning |
| --- | --- |
| `used_memory_human` | memory used by data |
| `maxmemory_human` | the limit (0 = no limit) |
| `evicted_keys` (in `INFO stats`) | keys removed because memory was full; rising fast = the cache is too small |
| `expired_keys` (in `INFO stats`) | keys removed because their TTL ended |

## Using less memory

A few ways to make cached data smaller:

- Store **only the fields you need**, not the whole row from the database.
- Short JSON field names (`json:"n"`) save bytes when there are millions of keys, but they're harder to read. Do it only when the numbers justify it.
- **Compress** large values (over a few KB) with gzip, snappy, or zstd before `Set`.
- Small objects stored as a **Hash** use a compact format (listpack), and are often smaller than the same data as a JSON string.

## Persistence for a cache

*Persistence* means Redis saves its data to disk (through RDB or AOF), so the data isn't lost on restart.

Technically, a pure cache can run without persistence: after a restart the cache is empty and slowly fills up again. But an empty cache means every request goes straight to the database at once (an avalanche, see the Stampede, Penetration & Avalanche chapter).

If the database can't handle that load, keep RDB snapshots on. That way Redis restarts **warm** (already holding data).
