This chapter answers one question: how do you log out, if a JWT cannot be taken back?

Here is the problem. A JWT stays valid until its `exp` time, even after the user logs out, because the server keeps no list of tokens. The server only checks the signature and the time.

Deleting the token on the client alone (for example in the browser) is **not enough**. If the token was stolen, the thief can keep using it until it expires.

**Revoking** a token means making the server reject a token that would otherwise still be valid.

## Ways to revoke a token

There are several ways, from the simplest to the strictest:

| Approach | Takes effect | Cost per request | When to use |
| --- | --- | --- | --- |
| Short access token + delete the refresh token | after the access token's remaining life (≤ 15 minutes) | none | the default for most apps |
| Denylist the `jti` in Redis | immediately | 1 Redis check | logout must take effect at once (banking, admin panels) |
| Per-user token version | immediately, for all of that user's devices | 1 Redis check | "log out of all devices", password change |
| Allowlist: store every token | immediately | 1 Redis check | the same as sessions; JWT's benefit is gone |

A quick note on the terms:

- **Denylist**: a list of rejected tokens, like a blacklist.
- **Allowlist**: the opposite, a list of allowed tokens. Every token not on the list is rejected.

Start with the first approach. Add a denylist only if logout really has to take effect immediately.

## Logout with a denylist

When the user logs out, do two things:

1. Delete the refresh token, so it cannot be used to create a new access token.
2. Put the access token's `jti` (its unique ID) on the denylist until its `exp` time runs out.

```go
func Logout(ctx context.Context, rdb *redis.Client, claims *Claims, refreshToken string) error {
	// 1. revoke the refresh token so no new access token can be created
	if err := rdb.Del(ctx, "refresh:"+hashToken(refreshToken)).Err(); err != nil {
		return err
	}

	// 2. reject the current access token until it expires
	ttl := time.Until(claims.ExpiresAt.Time)
	if ttl <= 0 {
		return nil // already expired, nothing to store
	}
	return rdb.Set(ctx, "jwt:deny:"+claims.ID, "1", ttl).Err()
}
```

- Storing the `jti` (36 characters) is enough; there is no need to store the whole token.
- The TTL (the key's lifetime in Redis) equals the token's remaining lifetime. Once the token expires, its key disappears too, so the denylist never grows without bound.

Then in the middleware, after the token passes verification, check whether its `jti` is on the denylist:

```go
claims, err := ParseAccessToken(tokenString, secret)
if err != nil {
	return fiber.ErrUnauthorized
}

denied, err := rdb.Exists(c.UserContext(), "jwt:deny:"+claims.ID).Result()
if err != nil {
	return fiber.ErrServiceUnavailable // Redis is having problems: reject (fail closed)
}
if denied > 0 {
	return fiber.ErrUnauthorized // the token was revoked
}
```

### If Redis is down

The code above depends on Redis. If Redis is down, you have to pick one:

| Choice | Meaning | Result |
| --- | --- | --- |
| *Fail closed* | reject every request | safer, but the app cannot be used while Redis is down |
| *Fail open* | allow the request | the app keeps running, but revoked tokens get through while Redis is down |

For sensitive data, fail closed. The code above fails closed (it replies `503 Service Unavailable`).

## Logging out of all devices

Sometimes a user wants to log out of **every** device at once, for example after losing their phone or after changing their password. A per-token denylist is not practical for this, because we don't know the `jti` of every token on every device.

The approach: keep a **token version number** per user in Redis, and put it in a claim, for example `tv`. To log out everywhere, bump the version. All old tokens still carry the old version number, so they are rejected right away.

```go
type Claims struct {
	Role         string `json:"role"`
	TokenVersion int64  `json:"tv"`
	jwt.RegisteredClaims
}

// when creating a token
tv, _ := rdb.Get(ctx, "user:"+userID+":tv").Int64() // missing = 0

// log out everywhere or change password: bump the version
rdb.Incr(ctx, "user:"+userID+":tv")

// in the middleware: tokens with an old version are rejected
current, _ := rdb.Get(ctx, "user:"+claims.Subject+":tv").Int64()
if claims.TokenVersion != current {
	return fiber.ErrUnauthorized
}
```

For example: the user's version is now `3`. Every token on their phone and laptop carries `tv: 3`. The user presses "log out of all devices" and the version becomes `4`. Tokens with `tv: 3` no longer match and are rejected.

Don't forget that user's refresh tokens must be deleted as well. Keep all of a user's refresh token hashes in one Redis Set, such as `user:<id>:refresh`, and delete them all.

## When to revoke tokens

- The user presses log out.
- The user changes their password or email.
- An admin blocks the account.
- There are signs a token was stolen, e.g. an old refresh token is reused.
