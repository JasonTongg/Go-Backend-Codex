The earlier chapters left us with a dilemma. A long-lived token is dangerous if it leaks. But a short-lived token makes the user log in again and again. The fix almost every JWT system uses is **two tokens** with different jobs:

- **Access token**: a JWT sent with every API request. It is short-lived.
- **Refresh token**: a special token used only to ask for a new access token when the old one expires. It is long-lived.

Think of an amusement park. The day wristband (access token) is checked at every ride and runs out quickly. The membership card (refresh token) is only shown at the counter to get a new wristband, and the counter can block that card at any time.

| | Access token | Refresh token |
| --- | --- | --- |
| Form | a JWT | a random (*opaque*) string, not a JWT |
| Lifetime | 5–15 minutes | 7–30 days |
| Sent to | every API request | only `POST /auth/refresh` |
| Stored on the server? | no | yes, in Redis or a database |
| Can be revoked? | no (wait for it to expire) | yes, just delete it from Redis |

*Opaque* means a random string with no contents or meaning. The server has to look it up in Redis to know whose it is.

Why this combination works:

- A short access token limits the damage if it leaks: it works for 15 minutes at most.
- The refresh token lives on the server, so the server can revoke it at any time.
- As a result, users don't have to log in every 15 minutes, and the server stays in control.

## Creating a refresh token

A refresh token can just be 32 random bytes turned into text. The second function makes a **hash** of the token, a "fingerprint" that cannot be turned back into the original token:

```go
func NewRefreshToken() (string, error) {
	b := make([]byte, 32)
	if _, err := rand.Read(b); err != nil { // crypto/rand, not math/rand
		return "", err
	}
	return base64.RawURLEncoding.EncodeToString(b), nil
}

func hashToken(token string) string {
	sum := sha256.Sum256([]byte(token))
	return hex.EncodeToString(sum[:])
}
```

Use `crypto/rand`, not `math/rand`. `math/rand` is not random enough for security and its output can be guessed.

Redis stores the token's **hash**, not the token itself. If the contents of Redis leak, the hashes cannot be used to log in. It is like storing passwords as hashes in a database.

```go
const refreshTTL = 30 * 24 * time.Hour

func saveRefreshToken(ctx context.Context, rdb *redis.Client, token, userID string) error {
	return rdb.Set(ctx, "refresh:"+hashToken(token), userID, refreshTTL).Err()
}
```

The key is `refresh:<hash>`, the value is the user ID, and it is deleted automatically after 30 days (the TTL, the key's lifetime in Redis).

## Login returns both tokens

After the password is checked, the server creates both tokens at once and stores the refresh token:

```go
// after the password check; still check err at every step
access, err := CreateAccessToken(user.ID, user.Role, secret)
refresh, err := NewRefreshToken()
err = saveRefreshToken(ctx, rdb, refresh, user.ID)
```

A sample server reply to the client (`expires_in: 900` means the access token lasts 900 seconds, which is 15 minutes):

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "q8Zr0b3m1T9xQv7kz6YH2u4N0pLw8sAe5fJc1RtVgXo",
  "token_type": "Bearer",
  "expires_in": 900
}
```

## Refresh endpoint with rotation

The client calls this endpoint when its access token expires. The client sends the refresh token, and the server replies with a new pair of tokens.

Each time a refresh token is used, it is deleted and replaced with a new one. This is called **rotation**. So a refresh token can be used **only once**.

```go
var ErrInvalidRefreshToken = errors.New("invalid refresh token")

func Refresh(ctx context.Context, rdb *redis.Client, secret []byte, oldToken string) (string, string, error) {
	// 1. get and delete the old refresh token in one step (atomic: it can't be used twice)
	userID, err := rdb.GetDel(ctx, "refresh:"+hashToken(oldToken)).Result()
	if errors.Is(err, redis.Nil) {
		return "", "", ErrInvalidRefreshToken // already used, revoked, or expired
	}
	if err != nil {
		return "", "", err
	}

	// 2. load the latest user data: role changes and blocked accounts take effect
	user, err := findUser(ctx, userID)
	if err != nil || user.Blocked {
		return "", "", ErrInvalidRefreshToken
	}

	// 3. create a new pair of tokens
	newRefresh, err := NewRefreshToken()
	if err != nil {
		return "", "", err
	}
	if err := saveRefreshToken(ctx, rdb, newRefresh, user.ID); err != nil {
		return "", "", err
	}
	newAccess, err := CreateAccessToken(user.ID, user.Role, secret)
	if err != nil {
		return "", "", err
	}
	return newAccess, newRefresh, nil
}
```

The important parts of this code:

- `GetDel` reads and deletes the key in **one step** (atomic). There is no gap in between, so two requests arriving at the same time cannot both use the same token.
- The user data is loaded again from the database. So if the user's role changed or the account was blocked, that change takes effect in the new token right away.

`GetDel` needs Redis 6.2 or later. On older versions, use `TxPipelined` with a `Get` and a `Del`.

### Detecting reuse (advanced, fine to skip for now)

Because of rotation, an old refresh token should never be used again. If a token that was already rotated suddenly shows up again, it was most likely **stolen**: both the thief and the real user hold it.

Stricter systems store a token "family" ID. Every token produced by rotation from one login belongs to the same family. When an old token from that family comes back, every token in the family is revoked and the user has to log in again.

## Client flow

This is what the client (web or mobile app) does:

1. Call the API with the access token.
2. If you get a `401` because the token expired, call `POST /auth/refresh` with the refresh token.
3. Store the new pair of tokens, then retry the original request **once**.
4. If the refresh fails too, send the user to the login page.

```text
GET /api/orders → 401 (expired) → POST /auth/refresh → new tokens → GET /api/orders again
```

**Gotcha:** if several requests fail at the same time, let only **one** of them call refresh and have the others wait for its result. If they all call refresh, rotation makes the second refresh fail, because the first refresh already deleted its token.
