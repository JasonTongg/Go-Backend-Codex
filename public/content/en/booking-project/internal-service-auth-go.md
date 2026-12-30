**What it is for:** account matters: registering a user (`Register`), giving a JWT at login (`Login`), and checking the token on every request that needs a login (`ParseToken`, called by the `RequireLogin` middleware).

| Method | What it does |
|---|---|
| `Register` | hash the password with bcrypt, lowercase and trim the email, then save it through `UserRepository.Create`. The role is `customer` automatically (the default in the model and the table) |
| `Login` | find the user by email, compare the password with the hash, then make a token signed with HMAC-SHA256 (`HS256`) |
| `ParseToken` | check the token's signature, algorithm, and expiry, then return the user's id and role |

- The password is never stored as it is, only its **bcrypt** hash (`PasswordHash`, with the tag `json:"-"` in the model, so it is never sent to the client).
- The token's content (`claims`): `sub` = the user id, `role`, `iat` (when it was made), and `exp` = now + `auth.token_ttl` (15 minutes). It is signed with `auth.secret`, set through the env `APP_AUTH_SECRET`.
- The role is stored in the token, so the `RequireAdmin` middleware doesn't need to read the database on every request. The consequence: if a user's role changes, their old token still carries the old role until they log in again (15 minutes at most).
- An unknown email and a wrong password get the **same** answer (`model.ErrBadLogin`, 401 `bad_login`). For an unknown email, bcrypt still runs against `dummyHash` and the result is thrown away. Without this, the answer for an unknown email comes back much faster, and an attacker could guess which emails are registered from how long the answer takes.
- `jwt.WithValidMethods([]string{"HS256"})` rejects a token that claims another algorithm, and `jwt.WithExpirationRequired()` rejects a token without `exp` (such a token would be valid forever).
- There is no refresh token or logout in this project. A token stops working when `exp` passes, then the user logs in again.

Real result from the slides, step 25:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |

Step 27: budi is made an admin through `psql`. With his old token, `POST /events` still gets `403 forbidden` (that token still carries the role `customer`). After logging in again, it gets `201`.

The full explanation is in [What Is a JWT](#jwt--pengantar), [Setup & Creating Tokens](#jwt--membuat-token), and [Verifying Tokens](#jwt--verifikasi).

**In the slides:** created in step 24 (register, login, a token holding the user id), then the role was stored in the token and returned by `ParseToken` in step 27 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package service

import (
	"context"
	"errors"
	"strconv"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
	"golang.org/x/crypto/bcrypt"

	"booking/internal/config"
	"booking/internal/model"
	"booking/internal/repository"
)

// claims: the token content. Role is stored too, so the middleware does not need to ask the database.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// AuthService: register, login, and JWT tokens
type AuthService struct {
	users     repository.UserRepository
	secret    []byte
	ttl       time.Duration
	dummyHash []byte // used when the email does not exist, so the login response time stays the same
}

func NewAuthService(users repository.UserRepository, cfg config.AuthConfig) *AuthService {
	dummy, _ := bcrypt.GenerateFromPassword([]byte("password-pura-pura"), bcrypt.DefaultCost)
	return &AuthService{users: users, secret: []byte(cfg.Secret), ttl: cfg.TokenTTL, dummyHash: dummy}
}

func (s *AuthService) Register(ctx context.Context, in model.RegisterInput) (model.User, error) {
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(strings.TrimSpace(in.Email)), PasswordHash: string(hash)}
	err = s.users.Create(ctx, &u)
	return u, err
}

// Login returns a token if the email and password match
func (s *AuthService) Login(ctx context.Context, in model.LoginInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(strings.TrimSpace(in.Email)))
	if errors.Is(err, model.ErrNotFound) {
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password)) // same work, result thrown away
		return "", model.ErrBadLogin
	}
	if err != nil {
		return "", err
	}
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", model.ErrBadLogin
	}
	now := time.Now()
	c := claims{Role: u.Role, RegisteredClaims: jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(u.ID, 10), // user id
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(s.secret)
}

// ParseToken checks the token's signature and expiry, then returns the user's id and role
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(*jwt.Token) (any, error) { return s.secret, nil },
		jwt.WithValidMethods([]string{"HS256"}), jwt.WithExpirationRequired())
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}
```
