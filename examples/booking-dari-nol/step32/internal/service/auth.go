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

// claims: isi token. Role ikut disimpan, jadi middleware tidak perlu bertanya ke database.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// AuthService: register, login, dan token JWT
type AuthService struct {
	users     repository.UserRepository
	secret    []byte
	ttl       time.Duration
	dummyHash []byte // dipakai saat email tidak ada, supaya waktu jawab login tetap sama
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

// Login mengembalikan token kalau email dan password cocok
func (s *AuthService) Login(ctx context.Context, in model.LoginInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(strings.TrimSpace(in.Email)))
	if errors.Is(err, model.ErrNotFound) {
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password)) // kerja yang sama, hasil dibuang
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
		Subject:   strconv.FormatInt(u.ID, 10), // id user
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.ttl)),
	}}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString(s.secret)
}

// ParseToken memeriksa tanda tangan dan masa berlaku token, lalu mengembalikan id dan role user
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
