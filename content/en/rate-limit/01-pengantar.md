**Rate limiting** means capping **how many requests** one client may send within a period of time. For example: at most 100 requests per minute for each user.

If a user sends more than that, the next requests are rejected with the status `429 Too Many Requests`. The client is also told when it may try again.

It is like a daily ATM withdrawal limit: once you use it up, you are refused and have to wait until it resets.

## What it is for

Rate limiting stops one client from using the server however it likes. Some examples:

| Goal | Example |
| --- | --- |
| Protect the server from traffic spikes | a bot or script sending thousands of requests per second |
| Stop guessing attacks | brute-forcing passwords, OTPs, voucher codes |
| Share capacity fairly | one heavy user doesn't slow everyone else down |
| Offer API plans | free 1,000 requests/day, paid 100,000 requests/day |
| Control costs | third-party APIs billed per request (SMS, email, AI) |

**Brute force** means trying every possibility one by one, for example guessing a password again and again until it is right. When attempts are limited, this becomes too slow to succeed.

Rate limiting does **not** replace authentication (checking who the user is), input validation, or network-level DDoS protection. It is just an extra layer inside the application.

## Why Redis

Here is the problem. Production applications usually run on several servers at once. Each running copy of the application is called an **instance**.

If each instance keeps its **counter** (the request count) in its own memory, each one counts separately. The limit leaks:

| Counter stored in | 3 instances, limit 100/minute | What happens |
| --- | --- | --- |
| a `map` in application memory | each instance allows 100 | a user can send **300**/minute |
| Redis | every instance counts on the same key | exactly **100**/minute |

Redis fits this job because:

- **One shared counter** for every instance.
- **Commands are atomic.** Atomic means one command runs completely in one step, and no other command can sneak in the middle. `INCR` increments a number and returns the new number right away. So two requests arriving at the same time never get the same number.
- **TTL** (time to live, the key's lifetime). A key is deleted automatically when its lifetime runs out, so old counters clean themselves up.
- **It is fast.** One command usually takes under 1 ms, so requests don't feel slower.
- **Lua scripts**, small pieces of code that run inside Redis. They keep more complex logic atomic.

## Five decisions before writing code

Before you start writing code, answer these five questions:

| Decision | Question | Example answer |
| --- | --- | --- |
| 1. Identity | who is being counted? | user id (logged in), API key, IP (not logged in) |
| 2. Limit | how many requests per how long? | login 5/minute, read API 100/minute |
| 3. Algorithm | are bursts allowed? how exact must it be? | fixed window, sliding window, token bucket |
| 4. Response | what is sent when a request is rejected? | `429` + a `Retry-After` header |
| 5. Redis errors | let everything through, or reject everything? | fail open or fail closed |

A few terms from the table:

- **Burst**: many requests arriving at once in a short time, for example 10 requests in 1 second.
- **`Retry-After`**: a header that tells the client how many seconds to wait before trying again.
- **Fail open**: if Redis errors, every request is let through. **Fail closed**: if Redis errors, every request is rejected.

## Choosing the identity

The **identity** is "who" is being counted. Each identity gets its own counter. The options:

| Identity | Pros | Cons | Good for |
| --- | --- | --- | --- |
| User id | fair per person | only exists after login | APIs after login |
| API key | per client application, easy to tie to a plan | keys can be shared by many people | public developer APIs |
| IP address | works before login | an office or NAT shares one IP; attackers can switch IPs | login, sign-up, forgot password |
| Combination | strictest | more keys | login: per IP **and** per username |

**NAT** means many devices reach the internet through the same IP, for example every laptop on an office Wi-Fi. If you limit per IP, they all share one quota.

For login, limit two things at once:

- **per IP**: one machine trying many accounts.
- **per username**: many different IPs guessing one account.

## Key design

A **key** is the name under which the counter is stored in Redis. To keep things tidy and avoid clashes, use one consistent format:

```text
rate:{limit-name}:{identity-type}:{value}

rate:login:ip:203.0.113.7
rate:login:user:budi
rate:api:user:42
rate:sms:user:42
```

What each part does:

- The `rate:` prefix separates rate-limit keys from other data in the same Redis.
- The **limit name** (`login`, `api`, `sms`) keeps each endpoint's limit separate. Without it, requests to `/login` and `/products` use up the same quota.
- The **identity type** (`ip`, `user`) prevents clashes between a user id and an IP that happen to be the same text.

## Algorithms covered

There are several ways to count requests. The next chapters cover them one by one:

| Chapter | Algorithm | In short |
| --- | --- | --- |
| [Fixed Window Counter](#rate-limit--fixed-window) | fixed window | count per time window, start from zero when the window ends |
| [Sliding Window](#rate-limit--sliding-window) | sliding window log and counter | the window is always "the last N seconds from now" |
| [Token Bucket](#rate-limit--token-bucket) | token bucket and leaky bucket | a bucket of tokens that refills slowly, bursts allowed |
| [The redis_rate library](#rate-limit--library) | GCRA | ready to use in production |

All examples use go-redis v9 and were tried on Redis 7.0.
