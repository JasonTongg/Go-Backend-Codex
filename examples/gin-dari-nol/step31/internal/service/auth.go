package service

import (
	"context"
	"errors"
	"net/http"
	"strings"

	"github.com/go-redis/redis_rate/v10"
	"golang.org/x/crypto/bcrypt"

	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
)

// AuthService: register dan login
type AuthService struct {
	users      repository.UserRepository
	limiter    *redis_rate.Limiter
	emailLimit redis_rate.Limit // batas percobaan login per email
	dummyHash  []byte           // hash bcrypt palsu, dipakai saat email tidak terdaftar
}

// errBadLogin: email tidak terdaftar dan password salah dijawab sama persis
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository, limiter *redis_rate.Limiter, rate config.RateConfig) *AuthService {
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
	}
}

func (s *AuthService) Register(ctx context.Context, in model.AuthInput) (model.User, error) {
	// bcrypt: hash satu arah dengan salt acak. Hasilnya tidak bisa dibalik jadi password.
	hash, err := bcrypt.GenerateFromPassword([]byte(in.Password), bcrypt.DefaultCost)
	if err != nil {
		return model.User{}, err
	}
	u := model.User{Email: strings.ToLower(in.Email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, &u); err != nil {
		if errors.Is(err, model.ErrEmailTaken) { // sentinel dari repository -> jawaban 409
			return model.User{}, apperror.New(http.StatusConflict, "email_taken", "email already registered", err)
		}
		return model.User{}, err
	}
	return u, nil
}

func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.User, error) {
	email := strings.ToLower(in.Email)
	if err := s.allowLogin(ctx, email); err != nil {
		return model.User{}, err
	}
	u, err := s.users.ByEmail(ctx, email)
	if errors.Is(err, model.ErrNotFound) {
		// tetap jalankan bcrypt (hasilnya tidak dipakai), supaya lamanya sama dengan password salah
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password))
		return model.User{}, errBadLogin // jangan beri tahu bahwa emailnya tidak terdaftar
	}
	if err != nil {
		return model.User{}, err
	}
	// bandingkan password dengan hash yang tersimpan
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.User{}, errBadLogin
	}
	return u, nil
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
