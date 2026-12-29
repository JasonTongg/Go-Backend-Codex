**Kegunaan:** register, login, dan memeriksa token.

| Method | Yang dilakukan |
|---|---|
| `Register` | hash password dengan bcrypt, lalu simpan user (email dalam huruf kecil). Email kembar menjadi `AppError` 409 `email_taken` |
| `Login` | cari user dari email, bandingkan password dengan hash, lalu buat token |
| `newToken` | JWT HS256 berisi `sub` (ID user), `iat`, dan `exp` (sekarang + `auth.token_ttl`, 15 menit) |
| `ParseToken` | cek tanda tangan, algoritma (hanya `HS256`), dan masa berlaku, lalu kembalikan ID user. Dipakai middleware `Auth` |

- Email tidak terdaftar dan password salah dijawab **sama persis** (`errBadLogin`, 401 `invalid_login`), supaya orang luar tidak bisa menebak email mana yang terdaftar.
- bcrypt adalah hash satu arah dengan salt acak. Saat dicoba, yang tersimpan di database adalah hash 60 karakter berawalan `$2a$10$`.
- `jwt.WithValidMethods` menolak token yang memakai algoritma lain.

Lihat [Setup & Membuat Token](#jwt--membuat-token) dan [Verifikasi Token](#jwt--verifikasi).

**Di slide:** dibuat di langkah 19 (register dan login), token JWT ditambah di langkah 20 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// AuthService: register, login, dan memeriksa token
type AuthService struct {
	users repository.UserRepository
	cfg   config.AuthConfig
}

// errBadLogin: email tidak terdaftar dan password salah dijawab sama persis
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

func NewAuthService(users repository.UserRepository, cfg config.AuthConfig) *AuthService {
	return &AuthService{users: users, cfg: cfg}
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

// Login memeriksa email dan password, lalu mengembalikan token JWT
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (string, error) {
	u, err := s.users.ByEmail(ctx, strings.ToLower(in.Email))
	if errors.Is(err, model.ErrNotFound) {
		return "", errBadLogin // jangan beri tahu bahwa emailnya tidak terdaftar
	}
	if err != nil {
		return "", err
	}
	// bandingkan password dengan hash yang tersimpan
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return "", errBadLogin
	}
	return s.newToken(u.ID)
}

// newToken membuat JWT berisi ID user, ditandatangani dengan secret (HS256)
func (s *AuthService) newToken(userID int64) (string, error) {
	now := time.Now()
	claims := jwt.RegisteredClaims{
		Subject:   strconv.FormatInt(userID, 10), // siapa pemilik token
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TokenTTL)), // sesudah ini token ditolak
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// ParseToken memeriksa tanda tangan dan masa berlaku, lalu mengembalikan ID user
func (s *AuthService) ParseToken(token string) (int64, error) {
	var claims jwt.RegisteredClaims
	_, err := jwt.ParseWithClaims(token, &claims, func(t *jwt.Token) (any, error) {
		return []byte(s.cfg.Secret), nil
	}, jwt.WithValidMethods([]string{"HS256"})) // tolak token dengan algoritma lain
	if err != nil {
		return 0, err
	}
	return strconv.ParseInt(claims.Subject, 10, 64)
}
```
