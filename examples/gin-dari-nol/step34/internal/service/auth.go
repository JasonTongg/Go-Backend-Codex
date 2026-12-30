package service

import (
	"context"
	"errors"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/go-redis/redis_rate/v10"
	"github.com/golang-jwt/jwt/v5"
	"golang.org/x/crypto/bcrypt"

	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
)

// AuthService: register, login, dan memeriksa token
type AuthService struct {
	users      repository.UserRepository
	limiter    *redis_rate.Limiter
	emailLimit redis_rate.Limit // batas percobaan login per email
	dummyHash  []byte           // hash bcrypt palsu, dipakai saat email tidak terdaftar
	cfg        config.AuthConfig
}

// errBadLogin: email tidak terdaftar dan password salah dijawab sama persis
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository, limiter *redis_rate.Limiter, rate config.RateConfig, cfg config.AuthConfig) *AuthService {
	// dibuat sekali saat start, dengan cost yang sama seperti hash user asli
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
	if err != nil {
		panic(err) // hanya gagal kalau password lebih dari 72 byte
	}
	return &AuthService{
		users:      users,
		limiter:    limiter,
		emailLimit: redis_rate.PerMinute(rate.LoginEmailPerMinute),
		dummyHash:  dummy,
		cfg:        cfg,
	}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: hash satu arah dengan salt acak. Hasilnya tidak bisa dibalik jadi password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash), Role: model.RoleCustomer}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel dari repository -> jawaban 409
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}

// Login memeriksa email dan password, lalu mengembalikan token JWT
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (string, error) {
	email := strings.ToLower(in.Email)
	if err := s.allowLogin(ctx, email); err != nil {
		return "", err
	}
	u, err := s.users.ByEmail(ctx, email)
	if errors.Is(err, model.ErrNotFound) {
		// tetap jalankan bcrypt (hasilnya tidak dipakai), supaya lamanya sama dengan password salah
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password))
		return "", errBadLogin // jangan beri tahu bahwa emailnya tidak terdaftar
	}
	if err != nil {
		return "", err
	}
	// bandingkan password dengan hash yang tersimpan
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", errBadLogin
	}
	return s.newToken(u)
}

// claims: isi token. RegisteredClaims berisi sub, exp, dan iat; Role kita tambahkan sendiri.
type claims struct {
	Role string `json:"role"`
	jwt.RegisteredClaims
}

// newToken membuat JWT berisi ID dan role user, ditandatangani dengan secret (HS256)
func (s *AuthService) newToken(u model.User) (string, error) {
	now := time.Now()
	c := claims{
		Role: u.Role,
		RegisteredClaims: jwt.RegisteredClaims{
			Subject:   strconv.FormatInt(u.ID, 10), // siapa pemilik token
			IssuedAt:  jwt.NewNumericDate(now),
			ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // sesudah ini token ditolak
		},
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, c).SignedString([]byte(s.cfg.Secret))
}

// ParseToken memeriksa tanda tangan dan masa berlaku, lalu mengembalikan ID dan role user
func (s *AuthService) ParseToken(token string) (int64, string, error) {
	var c claims
	_, err := jwt.ParseWithClaims(token, &c, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	},
		jwt.WithValidMethods([]string{"HS256"}), // tolak token dengan algoritma lain
		jwt.WithExpirationRequired(),            // tolak token tanpa masa berlaku
	)
	if err != nil {
		return 0, "", err
	}
	id, err := strconv.ParseInt(c.Subject, 10, 64)
	return id, c.Role, err
}

// allowLogin: batas percobaan login per email. Tetap berlaku walaupun
// penyerang berganti-ganti IP, karena yang dihitung email-nya.
func (s *AuthService) allowLogin(ctx context.Context, email string) error {
	res, err := s.limiter.Allow(ctx, "login:email:"+email, s.emailLimit)
	if err != nil {
		// Redis bermasalah: catat, lalu login tetap dilayani
		logging.From(ctx).Warn("login limit failed", "error", err)
		return nil
	}
	if res.Allowed == 0 {
		return apperror.New(http.StatusTooManyRequests, "too_many_attempts", "too many login attempts, try again later", nil)
	}
	return nil
}
