**What it is for:** register, login, and checking tokens.

| Method | What it does |
|---|---|
| `Register` | hashes the password with bcrypt, then stores the user (with the email in lower case). A duplicate email becomes an `AppError` 409 `email_taken` |
| `Login` | finds the user by email, compares the password with the hash, then creates a token |
| `newToken` | a HS256 JWT holding `sub` (the user ID), `iat`, and `exp` (now + `auth.token_ttl`, 15 minutes) |
| `ParseToken` | checks the signature, the algorithm (`HS256` only), and the expiry, then returns the user ID. Used by the `Auth` middleware |

- An unknown email and a wrong password get **exactly the same** answer (`errBadLogin`, 401 `invalid_login`), so an outsider can't guess which emails are registered.
- bcrypt is a one-way hash with a random salt. When tried, what the database held was a 60-character hash starting with `$2a$10$`.
- `jwt.WithValidMethods` rejects tokens that use another algorithm.

See [Setup & Creating Tokens](#jwt--membuat-token) and [Verifying Tokens](#jwt--verifikasi).

**In the slides:** created in step 19 (register and login), the JWT added in step 20 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service

import (
	"context"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/golang-jwt/jwt/v5"
	"golang.org/x/crypto/bcrypt"

	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/model"
	"toko/internal/repository"
)

// AuthService: register, login, and token checks
type AuthService struct {
	users repository.UserRepository
	cfg   config.AuthConfig
}

// errBadLogin: an unknown email and a wrong password get exactly the same answer
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository, cfg config.AuthConfig) *AuthService {
	return &AuthService{users: users, cfg: cfg}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: a one-way hash with a random salt. It can't be turned back into the password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel from the repository -> a 409 answer
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}

// Login checks the email and password, then returns a JWT token
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		return "", errBadLogin // don't reveal that the email is not registered
	}
	if err != nil {
		return "", err
	}
	// compare the password with the stored hash
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", errBadLogin
	}
	return s.newToken(u.ID)
}

// newToken makes a JWT holding the user ID, signed with the secret (HS256)
func (s *AuthService) newToken(userID int64) (string, error) {
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(userID, 10), // who owns the token
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // after this the token is rejected
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// ParseToken checks the signature and expiry, then returns the user ID
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	}, jwt.WithValidMethods([]string{"HS256"})) // reject tokens with another algorithm
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```
