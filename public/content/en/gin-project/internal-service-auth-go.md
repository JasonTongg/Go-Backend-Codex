**What it is for:** everything about accounts: register, login, refresh, logout, and checking tokens.

| Method | What it does |
|---|---|
| `Register` | hash the password with bcrypt, then store the new user with the role `customer` (email in lower case). A duplicate email becomes a 409 `email_taken` `AppError` |
| `Login` | check the per-email attempt limit, find the user, compare the password with the hash, then `issue` |
| `Refresh` | swap a refresh token for a new pair of tokens. The old token stops working right away |
| `Logout` | delete the refresh token from Redis |
| `issue` | make a new access token (JWT) and refresh token |
| `ParseToken` | check the signature, the algorithm (`HS256` only), and the expiry, then return the user ID and role. Used by the `Authenticate` middleware |

- **Access token**: a JWT holding `sub` (the user ID), `role`, `iat`, and `exp` (now + `auth.token_ttl`, 15 minutes). A token without `exp` is refused (`WithExpirationRequired`).
- **Refresh token**: 26 random letters from `crypto/rand`, valid for `auth.refresh_ttl` (30 days). Redis keeps only its SHA-256 hash (`toko:refresh:<hash>` → user ID), so if Redis leaks, the tokens are still safe.
- **Rotation**: `Refresh` uses `GetDel` (read and delete in one step), so each refresh token works only once. The user is read again, so the latest role goes into the new access token.
- Logout does not revoke an access token already issued: it stays valid until it expires, which is why its lifetime is short.
- An unknown email and a wrong password get **exactly the same** answer (`errBadLogin`, 401 `invalid_login`). For an unknown email bcrypt still runs against `dummyHash`, so it also takes the same time and outsiders can't guess which emails are registered.
- `allowLogin`: at most `rate.login_email_per_minute` (5) attempts per email per minute, even when the attacker keeps switching IPs. More than that → 429 `too_many_attempts`. If Redis has a problem, the login is still served.

```anim
{
  "title": "Login, refresh, and logout",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "svc", "label": "AuthService"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "client", "to": "svc", "id": "login", "label": "`Login`"},
    {"from": "svc", "to": "redis", "id": "store", "label": "refresh hash → id"},
    {"from": "svc", "to": "client", "id": "tokens", "label": "2 tokens", "dashed": true},
    {"from": "client", "to": "svc", "id": "refresh", "label": "`Refresh`"},
    {"from": "svc", "to": "redis", "id": "getdel", "label": "`GetDel`"},
    {"from": "svc", "to": "client", "id": "tokens2", "label": "2 new tokens", "dashed": true},
    {"from": "client", "to": "svc", "id": "logout", "label": "`Logout`"},
    {"from": "svc", "to": "redis", "id": "del", "label": "`Del`"}
  ],
  "steps": [
    {"nodes": ["client", "svc"], "edges": ["login"], "token": {"edge": "login", "label": "email"}, "text": "`Login`: the per-email limit is checked, then the password is compared with the bcrypt hash."},
    {"nodes": ["svc", "redis"], "edges": ["store"], "token": {"edge": "store", "label": "hash"}, "text": "`issue` makes a random refresh token and stores its hash in Redis for 30 days."},
    {"nodes": ["svc", "client"], "edges": ["tokens"], "token": {"edge": "tokens", "label": "tokens"}, "text": "The client receives an access token (JWT, 15 minutes) and a refresh token."},
    {"nodes": ["client", "svc"], "edges": ["refresh"], "token": {"edge": "refresh", "label": "refresh"}, "text": "When the access token runs out, the client sends the refresh token to `Refresh`."},
    {"nodes": ["svc", "redis"], "edges": ["getdel"], "token": {"edge": "getdel", "label": "hash"}, "text": "`GetDel` takes the user ID and deletes the key at once. The same token can't be used again."},
    {"nodes": ["svc", "client"], "edges": ["tokens2"], "token": {"edge": "tokens2", "label": "tokens"}, "text": "The user is read again, then `issue` makes a new pair of tokens (rotation)."},
    {"nodes": ["client", "svc", "redis"], "edges": ["logout", "del"], "token": {"edge": "del", "label": "hash"}, "text": "`Logout` deletes the refresh token. An access token already issued stays valid until it expires."}
  ]
}
```

See [Setup & Creating Tokens](#jwt--membuat-token), [Verifying Tokens](#jwt--verifikasi), [Access Tokens & Refresh Tokens](#jwt--refresh-token), and [Logout & Revoking Tokens](#jwt--logout-revoke).

**In the slides:** created in step 29 (register and login), the same login time in step 30, the per-email limit in step 31, the JWT in step 32, the role in step 33, then refresh tokens and logout in step 35 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service

import (
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/go-redis/redis_rate/v10"
	"github.com/golang-jwt/jwt/v5"
	"github.com/redis/go-redis/v9"
	"golang.org/x/crypto/bcrypt"

	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
)

// AuthService: register, login, refresh, logout, and checking tokens
type AuthService struct {
	users      repository.UserRepository
	rdb        *redis.Client // where refresh tokens are stored
	limiter    *redis_rate.Limiter
	emailLimit redis_rate.Limit // login attempt limit per email
	dummyHash  []byte           // a fake bcrypt hash, used when the email is not registered
	cfg        config.AuthConfig
}

// errBadLogin: an unknown email and a wrong password get exactly the same answer
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

// errBadRefresh: the refresh token is unknown, already used, logged out, or expired
var errBadRefresh = apperror.New(http.StatusUnauthorized, "invalid_refresh_token", "invalid or expired refresh token", nil)

func NewAuthService(users repository.UserRepository, rdb *redis.Client, limiter *redis_rate.Limiter, rate config.RateConfig, cfg config.AuthConfig) *AuthService {
	// made once at start, with the same cost as real user hashes
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
	if err != nil {
		panic(err) // only fails when the password is longer than 72 bytes
	}
	return &AuthService{
		users:      users,
		rdb:        rdb,
		limiter:    limiter,
		emailLimit: redis_rate.PerMinute(rate.LoginEmailPerMinute),
		dummyHash:  dummy,
		cfg:        cfg,
	}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: a one-way hash with a random salt. It can't be turned back into the password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash), Role: model.RoleCustomer}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}

// Login checks the email and password, then returns an access token and a refresh token
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.Tokens, error) {
	email := strings.ToLower(in.Email)
	if err := s.allowLogin(ctx, email); err != nil {
		return model.Tokens{}, err
	}
	u, err := s.users.ByEmail(ctx, email)
	if errors.Is(err, model.ErrNotFound) {
		// still run bcrypt (the result is not used), so it takes as long as a wrong password
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password))
		return model.Tokens{}, errBadLogin // don't reveal that the email is not registered
	}
	if err != nil {
		return model.Tokens{}, err
	}
	// compare the password with the stored hash
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.Tokens{}, errBadLogin
	}
	return s.issue(ctx, u)
}

// Refresh swaps a refresh token for a new pair of tokens (rotation:
// the old token stops working right away, so each refresh token can be used only once).
func (s *AuthService) Refresh(ctx context.Context, refreshToken string) (model.Tokens, error) {
	// GetDel: read and delete in one step, so two simultaneous requests
	// cannot use the same token
	userID, err := s.rdb.GetDel(ctx, refreshKey(refreshToken)).Int64()
	if errors.Is(err, redis.Nil) {
		return model.Tokens{}, errBadRefresh
	}
	if err != nil {
		return model.Tokens{}, err
	}
	// read the user again: the latest role goes into the new access token
	u, err := s.users.ByID(ctx, userID)
	if errors.Is(err, model.ErrNotFound) {
		return model.Tokens{}, errBadRefresh // the user was deleted
	}
	if err != nil {
		return model.Tokens{}, err
	}
	return s.issue(ctx, u)
}

// Logout deletes the refresh token. An access token already issued stays valid
// until it expires (token_ttl at most), which is why its lifetime is short.
func (s *AuthService) Logout(ctx context.Context, refreshToken string) error {
	return s.rdb.Del(ctx, refreshKey(refreshToken)).Err()
}

// issue makes a new access token (JWT) and refresh token for the user
func (s *AuthService) issue(ctx context.Context, u model.User) (model.Tokens, error) {
	access, err := s.newToken(u)
	if err != nil {
		return model.Tokens{}, err
	}
	refresh := rand.Text() // crypto/rand: 26 random letters (128 bits), impossible to guess
	// store the hash, not the token: if Redis leaks, the tokens are still safe
	if err := s.rdb.Set(ctx, refreshKey(refresh), u.ID, s.cfg.RefreshTTL).Err(); err != nil {
		return model.Tokens{}, err
	}
	return model.Tokens{
		AccessToken:  access,
		RefreshToken: refresh,
		TokenType:    "Bearer",
		ExpiresIn:    int(s.cfg.TokenTTL.Seconds()),
	}, nil
}

// refreshKey: the Redis key for one refresh token, e.g. toko:refresh:3f2a...
func refreshKey(token string) string {
	sum := sha256.Sum256([]byte(token))
	return "toko:refresh:" + hex.EncodeToString(sum[:])
}

// claims: the token contents. RegisteredClaims holds sub, exp, and iat; we add Role ourselves.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// newToken makes a JWT holding the user ID and role, signed with the secret (HS256)
func (s *AuthService) newToken(u model.User) (string, error) {
	now := time.Now()
	c := claims{
		Role: u.Role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   strconv.FormatInt(u.ID, 10), // who owns the token
			IssuedAt:  jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // after this the token is rejected
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString([]byte(s.cfg.Secret))
}

// ParseToken checks the signature and expiry, then returns the user ID and role
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	},
		jwt.WithValidMethods([]string{"HS256"}), // reject tokens with another algorithm
		jwt.WithExpirationRequired(),            // reject tokens without an expiry
	)
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}

// allowLogin: login attempt limit per email. It still holds even when
// the attacker keeps switching IPs, because it counts the email.
func (s *AuthService) allowLogin(ctx context.Context, email string) error {
	res, err := s.limiter.Allow(ctx, "login:email:"+email, s.emailLimit)
	if err != nil {
		// Redis has a problem: log it, then still serve the login
		logging.From(ctx).Warn("login limit failed", "error", err)
		return nil
	}
	if res.Allowed == 0 {
		return apperror.New(http.StatusTooManyRequests, "too_many_attempts", "too many login attempts, try again later", nil)
	}
	return nil
}
```
