**Kegunaan:** semua urusan akun: register, login, refresh, logout, dan memeriksa token.

| Method | Yang dilakukan |
|---|---|
| `Register` | hash password dengan bcrypt, lalu simpan user baru dengan role `customer` (email dalam huruf kecil). Email kembar menjadi `AppError` 409 `email_taken` |
| `Login` | cek batas percobaan per email, cari user, bandingkan password dengan hash, lalu `issue` |
| `Refresh` | tukar refresh token dengan pasangan token baru. Token lama langsung tidak berlaku |
| `Logout` | hapus refresh token dari Redis |
| `issue` | buat access token (JWT) dan refresh token baru |
| `ParseToken` | cek tanda tangan, algoritma (hanya `HS256`), dan masa berlaku, lalu kembalikan ID dan role user. Dipakai middleware `Authenticate` |

- **Access token**: JWT berisi `sub` (ID user), `role`, `iat`, dan `exp` (sekarang + `auth.token_ttl`, 15 menit). Token tanpa `exp` ditolak (`WithExpirationRequired`).
- **Refresh token**: 26 huruf acak dari `crypto/rand`, berlaku `auth.refresh_ttl` (30 hari). Di Redis yang disimpan hanya hash SHA-256-nya (`toko:refresh:<hash>` → ID user), jadi kalau isi Redis bocor, token-nya tetap aman.
- **Rotasi**: `Refresh` memakai `GetDel` (ambil lalu hapus dalam satu langkah), jadi setiap refresh token hanya bisa dipakai sekali. User dibaca ulang, jadi role terbaru ikut masuk ke access token baru.
- Logout tidak mencabut access token yang sudah ada: ia tetap berlaku sampai kedaluwarsa, karena itu umurnya dibuat pendek.
- Email tidak terdaftar dan password salah dijawab **sama persis** (`errBadLogin`, 401 `invalid_login`). Untuk email yang tidak terdaftar, bcrypt tetap dijalankan dengan `dummyHash`, jadi lamanya juga sama dan orang luar tidak bisa menebak email mana yang terdaftar.
- `allowLogin`: paling banyak `rate.login_email_per_minute` (5) percobaan per email per menit, walaupun penyerang berganti-ganti IP. Lebih dari itu → 429 `too_many_attempts`. Kalau Redis bermasalah, login tetap dilayani.

```anim
{
  "title": "Login, refresh, dan logout",
  "layout": "sequence",
  "nodes": [
    {"id": "client", "label": "client"},
    {"id": "svc", "label": "AuthService"},
    {"id": "redis", "label": "Redis"}
  ],
  "edges": [
    {"from": "client", "to": "svc", "id": "login", "label": "`Login`"},
    {"from": "svc", "to": "redis", "id": "store", "label": "hash refresh → id"},
    {"from": "svc", "to": "client", "id": "tokens", "label": "2 token", "dashed": true},
    {"from": "client", "to": "svc", "id": "refresh", "label": "`Refresh`"},
    {"from": "svc", "to": "redis", "id": "getdel", "label": "`GetDel`"},
    {"from": "svc", "to": "client", "id": "tokens2", "label": "2 token baru", "dashed": true},
    {"from": "client", "to": "svc", "id": "logout", "label": "`Logout`"},
    {"from": "svc", "to": "redis", "id": "del", "label": "`Del`"}
  ],
  "steps": [
    {"nodes": ["client", "svc"], "edges": ["login"], "token": {"edge": "login", "label": "email"}, "text": "`Login`: batas per email dicek, lalu password dibandingkan dengan hash bcrypt."},
    {"nodes": ["svc", "redis"], "edges": ["store"], "token": {"edge": "store", "label": "hash"}, "text": "`issue` membuat refresh token acak dan menyimpan hash-nya di Redis selama 30 hari."},
    {"nodes": ["svc", "client"], "edges": ["tokens"], "token": {"edge": "tokens", "label": "token"}, "text": "Client menerima access token (JWT, 15 menit) dan refresh token."},
    {"nodes": ["client", "svc"], "edges": ["refresh"], "token": {"edge": "refresh", "label": "refresh"}, "text": "Saat access token habis, client mengirim refresh token ke `Refresh`."},
    {"nodes": ["svc", "redis"], "edges": ["getdel"], "token": {"edge": "getdel", "label": "hash"}, "text": "`GetDel` mengambil ID user dan langsung menghapus key-nya. Token yang sama tidak bisa dipakai lagi."},
    {"nodes": ["svc", "client"], "edges": ["tokens2"], "token": {"edge": "tokens2", "label": "token"}, "text": "User dibaca ulang, lalu `issue` membuat pasangan token baru (rotasi)."},
    {"nodes": ["client", "svc", "redis"], "edges": ["logout", "del"], "token": {"edge": "del", "label": "hash"}, "text": "`Logout` menghapus refresh token. Access token yang sudah ada tetap berlaku sampai kedaluwarsa."}
  ]
}
```

Lihat [Setup & Membuat Token](#jwt--membuat-token), [Verifikasi Token](#jwt--verifikasi), [Access Token & Refresh Token](#jwt--refresh-token), dan [Logout & Mencabut Token](#jwt--logout-revoke).

**Di slide:** dibuat di langkah 29 (register dan login), lama login yang sama di langkah 30, batas per email di langkah 31, token JWT di langkah 32, role di langkah 33, lalu refresh token dan logout di langkah 35 ([API Toko Online: Dari Nol](#dari-nol--slides)).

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

// AuthService: register, login, refresh, logout, dan memeriksa token
type AuthService struct {
	users      repository.UserRepository
	rdb        *redis.Client // tempat menyimpan refresh token
	limiter    *redis_rate.Limiter
	emailLimit redis_rate.Limit // batas percobaan login per email
	dummyHash  []byte           // hash bcrypt palsu, dipakai saat email tidak terdaftar
	cfg        config.AuthConfig
}

// errBadLogin: email tidak terdaftar dan password salah dijawab sama persis
var errBadLogin = apperror.New(http.StatusUnauthorized, "invalid_login", "wrong email or password", nil)

// errBadRefresh: refresh token tidak dikenal, sudah dipakai, sudah logout, atau kedaluwarsa
var errBadRefresh = apperror.New(http.StatusUnauthorized, "invalid_refresh_token", "invalid or expired refresh token", nil)

func NewAuthService(users repository.UserRepository, rdb *redis.Client, limiter *redis_rate.Limiter, rate config.RateConfig, cfg config.AuthConfig) *AuthService {
	// dibuat sekali saat start, dengan cost yang sama seperti hash user asli
	dummy, err := bcrypt.GenerateFromPassword([]byte("bukan-password-siapa-pun"), bcrypt.DefaultCost)
	if err != nil {
		panic(err) // hanya gagal kalau password lebih dari 72 byte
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

// Login memeriksa email dan password, lalu mengembalikan access token dan refresh token
func (s *AuthService) Login(ctx context.Context, in model.AuthInput) (model.Tokens, error) {
	email := strings.ToLower(in.Email)
	if err := s.allowLogin(ctx, email); err != nil {
		return model.Tokens{}, err
	}
	u, err := s.users.ByEmail(ctx, email)
	if errors.Is(err, model.ErrNotFound) {
		// tetap jalankan bcrypt (hasilnya tidak dipakai), supaya lamanya sama dengan password salah
		_ = bcrypt.CompareHashAndPassword(s.dummyHash, []byte(in.Password))
		return model.Tokens{}, errBadLogin // jangan beri tahu bahwa emailnya tidak terdaftar
	}
	if err != nil {
		return model.Tokens{}, err
	}
	// bandingkan password dengan hash yang tersimpan
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(in.Password)) != nil {
		return model.Tokens{}, errBadLogin
	}
	return s.issue(ctx, u)
}

// Refresh menukar refresh token dengan pasangan token baru (rotasi:
// token lama langsung tidak berlaku, jadi setiap refresh token hanya bisa dipakai sekali).
func (s *AuthService) Refresh(ctx context.Context, refreshToken string) (model.Tokens, error) {
	// GetDel: ambil lalu hapus dalam satu langkah, jadi dua request bersamaan
	// tidak bisa memakai token yang sama
	userID, err := s.rdb.GetDel(ctx, refreshKey(refreshToken)).Int64()
	if errors.Is(err, redis.Nil) {
		return model.Tokens{}, errBadRefresh
	}
	if err != nil {
		return model.Tokens{}, err
	}
	// baca ulang user: role terbaru ikut masuk ke access token baru
	u, err := s.users.ByID(ctx, userID)
	if errors.Is(err, model.ErrNotFound) {
		return model.Tokens{}, errBadRefresh // user sudah dihapus
	}
	if err != nil {
		return model.Tokens{}, err
	}
	return s.issue(ctx, u)
}

// Logout menghapus refresh token. Access token yang sudah ada tetap berlaku
// sampai kedaluwarsa (paling lama token_ttl), karena itu umurnya dibuat pendek.
func (s *AuthService) Logout(ctx context.Context, refreshToken string) error {
	return s.rdb.Del(ctx, refreshKey(refreshToken)).Err()
}

// issue membuat access token (JWT) dan refresh token baru untuk user
func (s *AuthService) issue(ctx context.Context, u model.User) (model.Tokens, error) {
	access, err := s.newToken(u)
	if err != nil {
		return model.Tokens{}, err
	}
	refresh := rand.Text() // crypto/rand: 26 huruf acak (128 bit), tidak bisa ditebak
	// yang disimpan hash-nya, bukan token-nya: kalau isi Redis bocor, token tetap aman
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

// refreshKey: key Redis untuk satu refresh token, contoh toko:refresh:3f2a...
func refreshKey(token string) string {
	sum := sha256.Sum256([]byte(token))
	return "toko:refresh:" + hex.EncodeToString(sum[:])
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
```
