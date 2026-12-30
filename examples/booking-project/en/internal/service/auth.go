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
