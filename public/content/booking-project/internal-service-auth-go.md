**Kegunaan:** urusan akun: mendaftarkan user (`Register`), memberi token JWT saat login (`Login`), dan memeriksa token di setiap request yang butuh login (`ParseToken`, dipanggil middleware `RequireLogin`).

| Method | Yang dilakukan |
|---|---|
| `Register` | hash password dengan bcrypt, kecilkan dan rapikan email, lalu simpan lewat `UserRepository.Create`. Role-nya otomatis `customer` (default di model dan tabel) |
| `Login` | cari user berdasarkan email, bandingkan password dengan hash, lalu buat token yang ditandatangani HMAC-SHA256 (`HS256`) |
| `ParseToken` | cek tanda tangan, algoritma, dan masa berlaku token, lalu kembalikan id dan role user |

- Password tidak pernah disimpan apa adanya, hanya hash **bcrypt**-nya (`PasswordHash`, dengan tag `json:"-"` di model, jadi tidak pernah ikut dikirim ke client).
- Isi token (`claims`): `sub` = id user, `role`, `iat` (waktu dibuat), dan `exp` = sekarang + `auth.token_ttl` (15 menit). Ditandatangani dengan `auth.secret`, yang diisi lewat env `APP_AUTH_SECRET`.
- Role ikut disimpan di token, jadi middleware `RequireAdmin` tidak perlu membaca database di setiap request. Akibatnya: kalau role user diubah, token lamanya masih membawa role lama sampai ia login lagi (paling lama 15 menit).
- Email tidak terdaftar dan password salah dijawab **sama** (`model.ErrBadLogin`, 401 `bad_login`). Untuk email yang tidak terdaftar, bcrypt tetap dijalankan dengan `dummyHash` dan hasilnya dibuang. Tanpa ini, jawaban untuk email yang tidak terdaftar datang jauh lebih cepat, dan penyerang bisa menebak email mana yang terdaftar dari lamanya jawaban.
- `jwt.WithValidMethods([]string{"HS256"})` menolak token yang mengaku memakai algoritma lain, dan `jwt.WithExpirationRequired()` menolak token tanpa `exp` (token seperti itu berlaku selamanya).
- Tidak ada refresh token atau logout di project ini. Token berhenti berlaku saat `exp` lewat, lalu user login lagi.

Hasil asli di slide langkah 25:

| Request | Status | Response |
| --- | --- | --- |
| `POST /auth/login` budi, `salah123` | 401 | `{"error":{"code":"bad_login","message":"wrong email or password"}}` |
| `POST /auth/login` budi, `rahasia123` | 200 | `{"token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxI...` |

Langkah 27: budi dijadikan admin lewat `psql`. Dengan token lamanya, `POST /events` tetap dijawab `403 forbidden` (token itu masih membawa role `customer`). Setelah login lagi, dijawab `201`.

Penjelasan lengkapnya ada di [Apa itu JWT](#jwt--pengantar), [Setup & Membuat Token](#jwt--membuat-token), dan [Verifikasi Token](#jwt--verifikasi).

**Di slide:** dibuat di langkah 24 (register, login, token berisi id user), lalu role ikut disimpan di token dan dikembalikan `ParseToken` di langkah 27 ([API Booking Tiket: Dari Nol](#booking--slides)).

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
```
