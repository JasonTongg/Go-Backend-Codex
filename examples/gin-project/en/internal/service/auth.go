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
