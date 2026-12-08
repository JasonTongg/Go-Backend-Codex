A **cache** is a place that keeps a **copy** of data somewhere faster. The goal is that when the same data is asked for again, we don't have to fetch it from the slow source.

An everyday example: you write a friend's phone number on a sticky note on your desk. Next time you don't open the thick phone book, you just look at the note. The catch: if your friend changes their number, the note can be **out of date**.

So a cache is a trade: you get **speed**, but the data can be a little **stale** (behind the original).

Always remember: the database (or external API) stays the **source of truth**, the place where the real, correct data lives. The cache is only a shortcut. If the whole cache disappears, the application must still give correct answers, only slower.

## Why it is faster

This section shows how big the speed difference is. Approximate times for one read:

| Where the data comes from | Typical time |
| --- | --- |
| Memory inside the process (Go `map`) | ~100 ns |
| Redis on the same network | ~0.2–1 ms |
| Simple indexed database query | ~1–10 ms |
| Heavy query (joins, `GROUP BY`, many rows) | 50 ms – several seconds |
| External HTTP API | 100 ms – several seconds |

(1 ms = 1,000,000 ns. So reading from memory can be thousands of times faster than a database query.)

A cache also **protects the database** from too much load. Say 1,000 requests ask for the same data. The database answers once, and Redis answers the other 999.

## When caching helps

A cache is not always useful. It helps most in situations like these:

- **Data is read far more often than it is changed.** Example: a product page is read 10,000 times but edited only once a day.
- **The result is expensive (slow) to produce.** Example: heavy queries, totals/averages (aggregates), calls to slow APIs.
- **Many users ask for the same thing.** Example: the category list, the homepage, configuration.
- **Slightly old data is acceptable.** Example: nobody is hurt if a product description updates 1 minute late.

## When NOT to cache

There are also situations where a cache does more harm than good:

- **The value must be exact right now.** Example: account balance, stock at checkout, payment status. Always read these from the database.
- **The data changes almost every time it is read.** The cache will always be out of date.
- **Every request is different.** Example: search with many free filters. Almost no result is reused, so the *hit ratio* is low (explained below).
- **The query is already fast and the database is not busy.** A cache only adds code, bugs, and stale data for no gain. Measure first.
- **The value is very large.** Example: files, images, reports of several MB. Use object storage or a CDN for these.

## Five questions before you cache something

Before putting data in a cache, answer these five questions first. Each answer decides one design choice.

| Question | What the answer decides |
| --- | --- |
| How old may this data be? 5 seconds? 1 hour? | the TTL |
| Who changes it, and how will I know? | the invalidation strategy |
| What happens if Redis is down? | error handling (usually: fall back to the database) |
| How many different keys, and how big is each? | Redis memory |
| How often will the same key be read again? | whether the cache is worth it at all (hit ratio) |

What the terms in the table mean:

- **Key**: the name used to store and fetch data in the cache, e.g. `product:42`.
- **TTL** (*time to live*): how long the data lives in the cache. When the TTL runs out, the data is deleted automatically.
- **Invalidation**: throwing away the copy in the cache because the original data has changed.

## Good and bad candidates

This table gives an idea of what data is usually cached, and how:

| Data | Good to cache? | Typical approach |
| --- | --- | --- |
| Categories, settings, feature flags | yes, rarely changes, read everywhere | 1 h – 1 day TTL + delete on change |
| Product detail | yes, read a lot, edited rarely | 10–30 min TTL + delete on update |
| User profile, roles, permissions | yes, read on every request | 5–15 min TTL + delete on change |
| Exchange rate, weather, other external APIs | yes, slow and rate limited | TTL as long as the provider allows |
| Dashboard counts, reports | yes, expensive queries | 1–5 min TTL, no invalidation needed |
| Balance, stock at checkout | **no** | always from the database |
| One-time data (OTP, password reset token) | stored in Redis, but this is storage, not a cache | TTL = validity period |

A note on the last row: an OTP is stored in Redis, but it is not a cache. If it is lost, there is no "original source" to load it from again. So it is plain storage that happens to use Redis.

## Hit ratio

The *hit ratio* is a number that tells you how useful a cache is. The formula:

```text
hit ratio = hits / (hits + misses)
```

- **Hit**: the requested data was in the cache.
- **Miss**: the data was not in the cache, so it had to be loaded from the database.

Example: a 95% hit ratio means 1 in 20 requests still reaches the database.

If the ratio stays low (for example under 50%), the cache is more of a burden than a help. Check the key design and TTL, or don't cache that data.

## What exactly to store

There are a few choices for what shape of data goes into the cache. Each has pros and cons:

| Store | Pros | Cons |
| --- | --- | --- |
| The final JSON response | fastest: send it straight to the client | tied to one API format; can't be reused elsewhere |
| The domain object (struct as JSON) | reusable by many endpoints | encode/decode on every read |
| Query result IDs only (list of IDs) | small, each item cached separately | needs a second lookup per item |

(*Encode/decode* means turning a Go struct into JSON text and back.)

**In short:** to start, store the struct as JSON. That's the approach the next chapters use.
