Bab ini menggabungkan hampir semua yang dibahas di koleksi ini menjadi **satu project kecil yang bisa dijalankan**: API toko dengan satu resource, **products**, ditambah register dan login. Project sengaja dibuat sederhana: satu resource, satu jenis token, tanpa role, tanpa refresh token.

Yang dipakai, dan semuanya benar-benar dijalankan:

- **Gin** untuk HTTP, **binding tag Gin** (validator v10) untuk validasi;
- **Viper** untuk konfigurasi (`config.yaml` + environment variable);
- **Wire** untuk merakit semua objek, dengan `wire_gen.go` hasil generate asli;
- **GORM + PostgreSQL** untuk data;
- **Redis** untuk cache-aside produk, dan **redis_rate** untuk rate limit per IP;
- **JWT** (HS256) untuk login, dan **bcrypt** untuk password.

Semua kode di bab ini sudah dibangun dan dijalankan dengan Go 1.26, `gofmt` dan `go vet` bersih, dan `wire` menghasilkan file yang sama persis saat dijalankan ulang. Status code, header, dan JSON di bagian "Mencoba dengan curl" adalah hasil asli `curl` ke binary yang sedang berjalan dengan PostgreSQL 16 dan Redis sungguhan.

## Gambaran besar

Satu request melewati lapisan yang sama setiap kali:

```text
client
  |
  v
Gin router --> middleware: Recovery -> ErrorHandler -> RateLimit -> Auth (hanya route tulis)
  |
  v
handler        baca + validasi input (binding), panggil service, tulis response
  |
  v
service        aturan bisnis: bcrypt, JWT, cache-aside
  |
  +--> Redis        cache produk, hitungan rate limit
  |
  v
repository     query GORM
  |
  v
PostgreSQL
```

Error tidak ditulis di handler. Handler hanya memanggil `c.Error(err)`, dan satu middleware `ErrorHandler` mengubahnya menjadi status code dan JSON.

| Kebutuhan | Library | Ada di | Bab yang menjelaskan |
|---|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server.go`, `middleware.go`, `handler.go` | [Pengantar](#gin--pengantar), [Middleware](#gin--middleware), [Server](#gin--server) |
| Validasi | tag `binding` Gin (validator v10) | `handler.go`, `middleware.go` | [Pengantar](#gin-validation--pengantar), [Binding Sumber](#gin-validation--binding-sumber), [Error Handling](#gin-validation--error-handling) |
| Konfigurasi | `viper` v1.21.0 | `config.go`, `config.yaml` | [Pengantar](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal) |
| Dependency injection | `wire` v0.7.0 | `internal/di/` | [Pengantar](#wire--pengantar), [Provider Set](#wire--provider-set), [Binding Interface](#wire--binding-interface), [Error & Cleanup](#wire--error-cleanup) |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform.go`, `repository.go`, `model.go` | [Koneksi](#gorm--koneksi), [Model & Tag](#gorm--model-tag), [PostgreSQL](#postgresql--pengantar) |
| Cache | `go-redis/v9` v9.24.1 | `service.go` | [Cache-Aside](#caching--cache-aside), [Invalidasi](#caching--invalidasi), [Key & TTL](#caching--key-ttl), [Redis String](#redis--string) |
| Rate limit | `redis_rate/v10` v10.0.1 | `middleware.go` | [Middleware](#rate-limit--middleware), [Library](#rate-limit--library) |
| Autentikasi | `jwt/v5` v5.3.1 + `x/crypto` bcrypt | `service.go`, `middleware.go` | [Membuat Token](#jwt--membuat-token), [Verifikasi](#jwt--verifikasi), [Middleware](#jwt--middleware) |

Endpoint yang dibuat:

| Method | Path | Akses | Keterangan |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | publik | buat user |
| `POST` | `/api/v1/auth/login` | publik, **5 per menit per IP** | mengembalikan access token |
| `GET` | `/api/v1/products` | publik, di-cache | daftar, `?page=&per_page=` |
| `GET` | `/api/v1/products/:id` | publik, di-cache | satu produk |
| `POST` | `/api/v1/products` | **JWT** | buat produk |
| `PUT` | `/api/v1/products/:id` | **JWT** | ubah produk |
| `DELETE` | `/api/v1/products/:id` | **JWT** | hapus produk |
| `GET` | `/healthz` | publik | cek PostgreSQL dan Redis |

Semua route di bawah `/api/v1` dibatasi **60 request per menit per IP**.

## Struktur folder

```text
shop/
├── cmd/api/main.go                   ← memuat config, membuat app lewat Wire, graceful shutdown
├── config.yaml                       ← nilai bawaan (rahasia datang dari environment)
├── go.mod
└── internal/
    ├── config/config.go              ← Viper: file + env, Unmarshal, cek nilai wajib
    ├── model/model.go                ← User, Product (tag GORM) dan error domain
    ├── repository/repository.go      ← interface + implementasi GORM
    ├── platform/platform.go          ← koneksi PostgreSQL dan Redis (+ cleanup)
    ├── service/service.go            ← AuthService (bcrypt, JWT) dan ProductService (cache-aside)
    ├── middleware/middleware.go      ← ErrorHandler, Auth (JWT), RateLimit
    ├── handler/handler.go            ← handler auth, products, health
    ├── server/server.go              ← router dan http.Server
    └── di/
        ├── app.go                    ← struct App
        ├── wire.go                   ← daftar provider (build tag wireinject)
        └── wire_gen.go               ← dihasilkan oleh perintah wire
```

Arah ketergantungan satu arah: `handler` memakai `service`, `service` memakai `repository`, dan hanya `di` yang tahu semuanya. Cara membagi project seperti ini dibahas di [Struktur Proyek](#gin--struktur-proyek).

Semua file ditampilkan **utuh** di bawah, dalam urutan dari yang paling bawah (config) ke yang paling atas (main).

## `config.yaml`

**Kegunaan:** nilai bawaan yang aman disimpan di Git: port, timeout, TTL cache, batas rate limit. **Rahasia tidak ditulis di sini.** `database.dsn` dan `jwt.secret` sengaja dikosongkan dan harus datang dari environment variable (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Kunci yang kosong tetap ditulis di file supaya Viper mengenalnya saat `Unmarshal` (lihat [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # wajib, isi lewat APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # wajib, isi lewat APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```

## `internal/config/config.go`

**Kegunaan:** satu tempat yang membaca konfigurasi, lalu memberikannya sebagai struct bertipe. Bagian lain tidak pernah memanggil Viper langsung. Aturannya: file dibaca dulu, lalu environment variable `APP_...` menimpanya (`jwt.secret` menjadi `APP_JWT_SECRET`, lewat `SetEnvKeyReplacer`). `validate()` membuat aplikasi **gagal saat start** jika secret kosong atau terlalu pendek, bukan gagal diam-diam nanti. Penjelasan: [Pengantar Viper](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal).

```go
package config

import (
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/spf13/viper"
)

type Config struct {
	Server    Server    `mapstructure:"server"`
	Database  Database  `mapstructure:"database"`
	Redis     Redis     `mapstructure:"redis"`
	JWT       JWT       `mapstructure:"jwt"`
	Cache     Cache     `mapstructure:"cache"`
	RateLimit RateLimit `mapstructure:"rate_limit"`
}

type Server struct {
	Addr            string        `mapstructure:"addr"`
	Mode            string        `mapstructure:"mode"`
	ReadTimeout     time.Duration `mapstructure:"read_timeout"`
	WriteTimeout    time.Duration `mapstructure:"write_timeout"`
	ShutdownTimeout time.Duration `mapstructure:"shutdown_timeout"`
}

type Database struct {
	DSN string `mapstructure:"dsn"`
}

type Redis struct {
	Addr     string `mapstructure:"addr"`
	Password string `mapstructure:"password"`
	DB       int    `mapstructure:"db"`
}

type JWT struct {
	Secret string        `mapstructure:"secret"`
	Issuer string        `mapstructure:"issuer"`
	TTL    time.Duration `mapstructure:"ttl"`
}

type Cache struct {
	ProductTTL time.Duration `mapstructure:"product_ttl"`
}

type RateLimit struct {
	APIPerMinute   int `mapstructure:"api_per_minute"`
	LoginPerMinute int `mapstructure:"login_per_minute"`
}

// Load membaca file YAML, lalu menimpanya dengan environment variable
// berawalan APP_ (server.addr -> APP_SERVER_ADDR).
func Load(path string) (*Config, error) {
	v := viper.New()
	v.SetConfigFile(path)
	v.SetEnvPrefix("APP")
	v.SetEnvKeyReplacer(strings.NewReplacer(".", "_"))
	v.AutomaticEnv()

	if err := v.ReadInConfig(); err != nil {
		return nil, fmt.Errorf("read config: %w", err)
	}
	var cfg Config
	if err := v.Unmarshal(&cfg); err != nil {
		return nil, fmt.Errorf("unmarshal config: %w", err)
	}
	if err := cfg.validate(); err != nil {
		return nil, err
	}
	return &cfg, nil
}

func (c *Config) validate() error {
	var errs []error
	if c.Database.DSN == "" {
		errs = append(errs, errors.New("database.dsn (APP_DATABASE_DSN) is required"))
	}
	if len(c.JWT.Secret) < 32 {
		errs = append(errs, errors.New("jwt.secret (APP_JWT_SECRET) must be at least 32 characters"))
	}
	if c.JWT.TTL <= 0 {
		errs = append(errs, errors.New("jwt.ttl must be positive"))
	}
	return errors.Join(errs...)
}
```

## `internal/model/model.go`

**Kegunaan:** bentuk data dan **error domain**. Tag `gorm` menentukan kolom dan index (`uniqueIndex` pada email), tag `json` menentukan apa yang dikirim ke client. `PasswordHash` memakai `json:"-"` supaya hash tidak pernah ikut terkirim. Error seperti `ErrNotFound` dikembalikan oleh repository dan service, lalu diubah menjadi status code di satu tempat saja (`ErrorHandler`). Lihat [Model & Tag](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Error domain. Layer bawah mengembalikannya, middleware error
// memetakannya ke status code.
var (
	ErrNotFound           = errors.New("not found")
	ErrEmailTaken         = errors.New("email already registered")
	ErrInvalidCredentials = errors.New("invalid email or password")
	ErrUnauthorized       = errors.New("unauthorized")
	ErrTooManyRequests    = errors.New("too many requests")
)

type User struct {
	ID           uint      `gorm:"primaryKey" json:"id"`
	Email        string    `gorm:"size:254;uniqueIndex;not null" json:"email"`
	PasswordHash string    `gorm:"size:60;not null" json:"-"`
	CreatedAt    time.Time `json:"created_at"`
}

type Product struct {
	ID        uint      `gorm:"primaryKey" json:"id"`
	Name      string    `gorm:"size:100;not null" json:"name"`
	Price     int64     `gorm:"not null" json:"price"`
	Stock     int       `gorm:"not null;default:0" json:"stock"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
```

## `internal/repository/repository.go`

**Kegunaan:** semua query ada di sini, dan service hanya tahu **interface**-nya. Ini yang membuat `wire.Bind` dan tes dengan repository palsu mungkin. Repository juga menerjemahkan error GORM menjadi error domain: `gorm.ErrRecordNotFound` menjadi `model.ErrNotFound`, dan `gorm.ErrDuplicatedKey` (email kembar) menjadi `model.ErrEmailTaken`. Setiap query memakai `WithContext(ctx)` supaya ikut dibatalkan bersama request.

```go
package repository

import (
	"context"
	"errors"

	"example.com/shop/internal/model"
	"gorm.io/gorm"
)

type UserRepository interface {
	Create(ctx context.Context, u *model.User) error
	FindByEmail(ctx context.Context, email string) (*model.User, error)
}

type ProductRepository interface {
	List(ctx context.Context, offset, limit int) ([]model.Product, int64, error)
	Get(ctx context.Context, id uint) (*model.Product, error)
	Create(ctx context.Context, p *model.Product) error
	Update(ctx context.Context, p *model.Product) error
	Delete(ctx context.Context, id uint) error
}

type userRepository struct{ db *gorm.DB }

func NewUserRepository(db *gorm.DB) UserRepository {
	return &userRepository{db: db}
}

func (r *userRepository) Create(ctx context.Context, u *model.User) error {
	err := r.db.WithContext(ctx).Create(u).Error
	if errors.Is(err, gorm.ErrDuplicatedKey) {
		return model.ErrEmailTaken
	}
	return err
}

func (r *userRepository) FindByEmail(ctx context.Context, email string) (*model.User, error) {
	var u model.User
	err := r.db.WithContext(ctx).Where("email = ?", email).First(&u).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, model.ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &u, nil
}

type productRepository struct{ db *gorm.DB }

func NewProductRepository(db *gorm.DB) ProductRepository {
	return &productRepository{db: db}
}

func (r *productRepository) List(ctx context.Context, offset, limit int) ([]model.Product, int64, error) {
	var (
		items []model.Product
		total int64
	)
	db := r.db.WithContext(ctx)
	if err := db.Model(&model.Product{}).Count(&total).Error; err != nil {
		return nil, 0, err
	}
	err := db.Order("id").Offset(offset).Limit(limit).Find(&items).Error
	return items, total, err
}

func (r *productRepository) Get(ctx context.Context, id uint) (*model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return nil, model.ErrNotFound
	}
	if err != nil {
		return nil, err
	}
	return &p, nil
}

func (r *productRepository) Create(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Create(p).Error
}

func (r *productRepository) Update(ctx context.Context, p *model.Product) error {
	return r.db.WithContext(ctx).Save(p).Error
}

func (r *productRepository) Delete(ctx context.Context, id uint) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}
```

## `internal/platform/platform.go`

**Kegunaan:** membuka koneksi ke PostgreSQL dan Redis, dan mengembalikan **fungsi cleanup** yang menutupnya. Wire memanggil cleanup itu saat aplikasi berhenti, atau saat ada langkah perakitan yang gagal (lihat [Error & Cleanup](#wire--error-cleanup)). Beberapa keputusan kecil:

- `TranslateError: true` membuat GORM mengubah error unique PostgreSQL menjadi `gorm.ErrDuplicatedKey`. Tanpa ini, repository tidak bisa mengenali email kembar.
- `AutoMigrate` dipakai supaya contoh ini bisa langsung jalan. Project sungguhan memakai migration (lihat [PostgreSQL: Tabel](#postgresql--tabel)).
- `NewRedis` memanggil `Ping` saat start, jadi Redis yang mati ketahuan di awal.
- `NewLimiter` ditulis sendiri karena `redis_rate.NewLimiter` menerima interface yang tidak diekspor, jadi Wire tidak bisa memakainya langsung.

Lihat [Koneksi GORM](#gorm--koneksi).

```go
package platform

import (
	"context"
	"fmt"
	"time"

	"example.com/shop/internal/config"
	"example.com/shop/internal/model"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"
	"gorm.io/driver/postgres"
	"gorm.io/gorm"
	"gorm.io/gorm/logger"
)

// NewDB membuka PostgreSQL. Fungsi kedua dipanggil Wire saat aplikasi berhenti.
func NewDB(cfg config.Database) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // unique violation menjadi gorm.ErrDuplicatedKey
		// Error sudah dikembalikan ke atas dan dicatat sekali di ErrorHandler.
		// Tanpa ini, "record not found" (404 biasa) ikut tercetak sebagai error.
		Logger: logger.Default.LogMode(logger.Silent),
	})
	if err != nil {
		return nil, nil, fmt.Errorf("open database: %w", err)
	}
	sqlDB, err := db.DB()
	if err != nil {
		return nil, nil, err
	}
	cleanup := func() { _ = sqlDB.Close() }

	// Cukup untuk belajar. Project sungguhan memakai migration.
	if err := db.AutoMigrate(&model.User{}, &model.Product{}); err != nil {
		cleanup()
		return nil, nil, fmt.Errorf("migrate: %w", err)
	}
	return db, cleanup, nil
}

func NewRedis(cfg config.Redis) (*redis.Client, func(), error) {
	rdb := redis.NewClient(&redis.Options{Addr: cfg.Addr, Password: cfg.Password, DB: cfg.DB})
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	if err := rdb.Ping(ctx).Err(); err != nil {
		_ = rdb.Close()
		return nil, nil, fmt.Errorf("ping redis: %w", err)
	}
	return rdb, func() { _ = rdb.Close() }, nil
}

// NewLimiter dibuat sendiri karena redis_rate.NewLimiter menerima interface
// yang tidak diekspor, sehingga Wire tidak bisa memakainya langsung.
func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```

## `internal/service/service.go`

**Kegunaan:** aturan bisnis. Ada dua service.

**`AuthService`**
- `Register` menyimpan password sebagai hash **bcrypt**, bukan teks asli.
- `Login` membuat access token JWT HS256 berisi `iss`, `sub` (ID user), `iat`, dan `exp`. Email salah dan password salah memberi error yang sama (`ErrInvalidCredentials`) supaya orang luar tidak bisa menebak email yang terdaftar.
- `Verify` memeriksa tanda tangan, **algoritma** (`WithValidMethods`), issuer, dan masa berlaku (`WithExpirationRequired`). Lihat [Membuat Token](#jwt--membuat-token) dan [Verifikasi](#jwt--verifikasi).

**`ProductService`** memakai pola **cache-aside** ([Cache-Aside](#caching--cache-aside)):
- `Get` dan `List`: cek Redis; kalau ada, kembalikan (`hit = true`); kalau tidak, baca database lalu simpan ke Redis dengan TTL.
- `Create`, `Update`, `Delete`: ubah database **dulu**, baru hapus cache ([Invalidasi](#caching--invalidasi)).
- Cache produk memakai key `shop:product:<id>`. Cache daftar memakai key yang memuat **nomor versi**, sehingga satu `INCR` sudah membuat semua halaman lama tidak terpakai, tanpa perlu mencari dan menghapus key satu per satu ([Key & TTL](#caching--key-ttl)).
- Error Redis dianggap MISS. Cache yang mati membuat API lebih lambat, tetapi tidak membuatnya gagal.

```go
package service

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"strconv"
	"strings"
	"time"

	"example.com/shop/internal/config"
	"example.com/shop/internal/model"
	"example.com/shop/internal/repository"
	"github.com/golang-jwt/jwt/v5"
	"github.com/redis/go-redis/v9"
	"golang.org/x/crypto/bcrypt"
)

// ---- auth ----

type AuthService struct {
	users repository.UserRepository
	cfg   config.JWT
}

func NewAuthService(users repository.UserRepository, cfg config.JWT) *AuthService {
	return &AuthService{users: users, cfg: cfg}
}

func (s *AuthService) Register(ctx context.Context, email, password string) (*model.User, error) {
	hash, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return nil, err
	}
	u := &model.User{Email: strings.ToLower(email), PasswordHash: string(hash)}
	if err := s.users.Create(ctx, u); err != nil {
		return nil, err
	}
	return u, nil
}

// Login mengembalikan access token. Email salah dan password salah
// sengaja diberi error yang sama supaya email tidak bisa ditebak.
func (s *AuthService) Login(ctx context.Context, email, password string) (string, error) {
	u, err := s.users.FindByEmail(ctx, strings.ToLower(email))
	if errors.Is(err, model.ErrNotFound) {
		return "", model.ErrInvalidCredentials
	}
	if err != nil {
		return "", err
	}
	if bcrypt.CompareHashAndPassword([]byte(u.PasswordHash), []byte(password)) != nil {
		return "", model.ErrInvalidCredentials
	}

	now := time.Now()
	claims := jwt.RegisteredClaims{
		Issuer:    s.cfg.Issuer,
		Subject:   strconv.FormatUint(uint64(u.ID), 10),
		IssuedAt:  jwt.NewNumericDate(now),
		ExpiresAt: jwt.NewNumericDate(now.Add(s.cfg.TTL)),
	}
	return jwt.NewWithClaims(jwt.SigningMethodHS256, claims).SignedString([]byte(s.cfg.Secret))
}

// Verify memeriksa tanda tangan, algoritma, issuer, dan masa berlaku.
func (s *AuthService) Verify(tokenString string) error {
	_, err := jwt.ParseWithClaims(tokenString, &jwt.RegisteredClaims{},
		func(*jwt.Token) (any, error) { return []byte(s.cfg.Secret), nil },
		jwt.WithValidMethods([]string{"HS256"}),
		jwt.WithIssuer(s.cfg.Issuer),
		jwt.WithExpirationRequired(),
	)
	if err != nil {
		return model.ErrUnauthorized
	}
	return nil
}

// ---- products (cache-aside) ----

type ProductService struct {
	repo repository.ProductRepository
	rdb  *redis.Client
	ttl  time.Duration
}

func NewProductService(repo repository.ProductRepository, rdb *redis.Client, cfg config.Cache) *ProductService {
	return &ProductService{repo: repo, rdb: rdb, ttl: cfg.ProductTTL}
}

type ProductInput struct {
	Name  string
	Price int64
	Stock int
}

type ProductPage struct {
	Items   []model.Product `json:"items"`
	Page    int             `json:"page"`
	PerPage int             `json:"per_page"`
	Total   int64           `json:"total"`
}

const listVersionKey = "shop:products:list:version"

func productKey(id uint) string { return fmt.Sprintf("shop:product:%d", id) }

// Kunci daftar memuat nomor versi. Saat ada tulisan, versi dinaikkan,
// jadi semua halaman lama tidak terpakai lagi dan habis sendiri lewat TTL.
func (s *ProductService) listKey(ctx context.Context, page, perPage int) string {
	ver, _ := s.rdb.Get(ctx, listVersionKey).Int64()
	return fmt.Sprintf("shop:products:list:v%d:page%d:size%d", ver, page, perPage)
}

// fromCache mengisi dst dan mengembalikan true jika ada di cache.
// Error Redis dianggap MISS: cache boleh mati, API tetap jalan.
func (s *ProductService) fromCache(ctx context.Context, key string, dst any) bool {
	raw, err := s.rdb.Get(ctx, key).Bytes()
	return err == nil && json.Unmarshal(raw, dst) == nil
}

func (s *ProductService) toCache(ctx context.Context, key string, v any) {
	if raw, err := json.Marshal(v); err == nil {
		s.rdb.Set(ctx, key, raw, s.ttl)
	}
}

// Get mengembalikan produk dan true jika datang dari cache.
func (s *ProductService) Get(ctx context.Context, id uint) (*model.Product, bool, error) {
	var p model.Product
	if s.fromCache(ctx, productKey(id), &p) {
		return &p, true, nil
	}
	found, err := s.repo.Get(ctx, id)
	if err != nil {
		return nil, false, err
	}
	s.toCache(ctx, productKey(id), found)
	return found, false, nil
}

func (s *ProductService) List(ctx context.Context, page, perPage int) (*ProductPage, bool, error) {
	key := s.listKey(ctx, page, perPage)
	var out ProductPage
	if s.fromCache(ctx, key, &out) {
		return &out, true, nil
	}
	items, total, err := s.repo.List(ctx, (page-1)*perPage, perPage)
	if err != nil {
		return nil, false, err
	}
	out = ProductPage{Items: items, Page: page, PerPage: perPage, Total: total}
	s.toCache(ctx, key, out)
	return &out, false, nil
}

func (s *ProductService) Create(ctx context.Context, in ProductInput) (*model.Product, error) {
	p := &model.Product{Name: in.Name, Price: in.Price, Stock: in.Stock}
	if err := s.repo.Create(ctx, p); err != nil {
		return nil, err
	}
	s.invalidate(ctx, p.ID)
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id uint, in ProductInput) (*model.Product, error) {
	p, err := s.repo.Get(ctx, id)
	if err != nil {
		return nil, err
	}
	p.Name, p.Price, p.Stock = in.Name, in.Price, in.Stock
	if err := s.repo.Update(ctx, p); err != nil {
		return nil, err
	}
	s.invalidate(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id uint) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.invalidate(ctx, id)
	return nil
}

// invalidate dipanggil SETELAH database berhasil diubah:
// hapus cache produk itu dan naikkan versi daftar.
func (s *ProductService) invalidate(ctx context.Context, id uint) {
	s.rdb.Del(ctx, productKey(id))
	s.rdb.Incr(ctx, listVersionKey)
}
```

## `internal/middleware/middleware.go`

**Kegunaan:** tiga hal yang berlaku untuk banyak route sekaligus.

- **`ErrorHandler`**: handler cukup `c.Error(err)`. Di sini `errors.Is` / `errors.As` memetakan error ke status code. Error validasi menjadi **422 dengan daftar per field**, JSON rusak menjadi 400, dan error yang tidak dikenal menjadi **500 tanpa detail** (detail hanya masuk log). Lihat [Error Handling Validasi](#gin-validation--error-handling).
- **`UseJSONFieldNames`**: membuat nama field di pesan validasi sama dengan yang dikirim client (`price`, bukan `Price`).
- **`Auth`**: membaca `Authorization: Bearer <token>`, memanggil `Verify`, dan menghentikan request dengan 401 jika gagal. Middleware ini hanya bergantung pada interface `TokenVerifier` yang punya satu method, jadi ia tidak tahu apa-apa tentang JWT. Lihat [JWT Middleware](#jwt--middleware).
- **`RateLimit`**: satu middleware, dipakai dua kali dengan nama berbeda (`api` dan `login`) sehingga hitungannya terpisah. Key-nya per IP. Jika Redis bermasalah, request dibiarkan lewat (*fail open*). Header `X-RateLimit-*` dan `Retry-After` ditulis dari hasil `Allow`. Lihat [Rate Limit Middleware](#rate-limit--middleware) dan [Library](#rate-limit--library).

```go
package middleware

import (
	"encoding/json"
	"errors"
	"io"
	"log/slog"
	"math"
	"net/http"
	"reflect"
	"strconv"
	"strings"

	"example.com/shop/internal/model"
	"github.com/gin-gonic/gin"
	"github.com/gin-gonic/gin/binding"
	"github.com/go-playground/validator/v10"
	"github.com/go-redis/redis_rate/v10"
)

// ---- error handler ----

// UseJSONFieldNames membuat pesan validasi memakai nama yang dikenal client
// ("price" dari tag json, "page" dari tag form), bukan nama field Go.
func UseJSONFieldNames() {
	v := binding.Validator.Engine().(*validator.Validate)
	v.RegisterTagNameFunc(func(f reflect.StructField) string {
		for _, tag := range []string{"json", "form", "uri"} {
			if name, _, _ := strings.Cut(f.Tag.Get(tag), ","); name != "" {
				return name
			}
		}
		return f.Name
	})
}

// ErrorHandler: handler cukup memanggil c.Error(err). Di sini semua error
// diubah menjadi status code dan JSON yang seragam.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 {
			return
		}
		err := c.Errors.Last().Err
		status, code, msg := http.StatusInternalServerError, "internal_error", "terjadi kesalahan di server"
		body := gin.H{}

		var (
			verrs  validator.ValidationErrors
			synErr *json.SyntaxError
			numErr *strconv.NumError
		)
		switch {
		case errors.As(err, &verrs):
			fields := map[string]string{}
			for _, fe := range verrs {
				fields[fe.Field()] = strings.TrimSpace(fe.Tag() + " " + fe.Param())
			}
			status, code, msg = http.StatusUnprocessableEntity, "validation_failed", "data tidak valid"
			body["fields"] = fields
		case errors.As(err, &synErr), errors.Is(err, io.EOF), errors.As(err, &numErr):
			status, code, msg = http.StatusBadRequest, "bad_request", "request tidak bisa dibaca"
		case errors.Is(err, model.ErrNotFound):
			status, code, msg = http.StatusNotFound, "not_found", "data tidak ditemukan"
		case errors.Is(err, model.ErrEmailTaken):
			status, code, msg = http.StatusConflict, "email_taken", "email sudah terdaftar"
		case errors.Is(err, model.ErrInvalidCredentials):
			status, code, msg = http.StatusUnauthorized, "invalid_credentials", "email atau password salah"
		case errors.Is(err, model.ErrUnauthorized):
			status, code, msg = http.StatusUnauthorized, "unauthorized", "token tidak ada atau tidak valid"
		case errors.Is(err, model.ErrTooManyRequests):
			status, code, msg = http.StatusTooManyRequests, "rate_limited", "terlalu banyak request"
		default:
			// Detail error hanya masuk log, tidak pernah dikirim ke client.
			slog.Error("unhandled error", "err", err)
		}
		body["code"], body["message"] = code, msg
		c.AbortWithStatusJSON(status, gin.H{"error": body})
	}
}

// ---- auth ----

type TokenVerifier interface {
	Verify(token string) error
}

func Auth(v TokenVerifier) gin.HandlerFunc {
	return func(c *gin.Context) {
		scheme, token, _ := strings.Cut(c.GetHeader("Authorization"), " ")
		if !strings.EqualFold(scheme, "Bearer") {
			_ = c.Error(model.ErrUnauthorized)
			c.Abort()
			return
		}
		if err := v.Verify(token); err != nil {
			_ = c.Error(err)
			c.Abort()
			return
		}
		c.Next()
	}
}

// ---- rate limit ----

// RateLimit membatasi request per IP. Nama yang berbeda berarti hitungan
// yang berbeda, jadi login punya jatah sendiri.
func RateLimit(l *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := l.Allow(c.Request.Context(), "shop:rl:"+name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis bermasalah: biarkan request lewat (fail open).
			slog.Warn("rate limit", "err", err)
			c.Next()
			return
		}
		h := c.Writer.Header()
		h.Set("X-RateLimit-Limit", strconv.Itoa(limit.Rate))
		h.Set("X-RateLimit-Remaining", strconv.Itoa(res.Remaining))
		if res.Allowed == 0 {
			h.Set("Retry-After", strconv.Itoa(int(math.Ceil(res.RetryAfter.Seconds()))))
			_ = c.Error(model.ErrTooManyRequests)
			c.Abort()
			return
		}
		c.Next()
	}
}
```

## `internal/handler/handler.go`

**Kegunaan:** menerjemahkan HTTP ke pemanggilan service, dan sebaliknya. Pola setiap handler sama: **bind + validasi**, panggil service, tulis response. Kalau ada error, `c.Error(err)` lalu `return`.

Satu request bisa membawa data dari beberapa tempat, dan tiap tempat punya tag dan method sendiri:

| Sumber data | Tag | Method | Dipakai di |
|---|---|---|---|
| body JSON | `json` | `ShouldBindJSON` | `productBody`, `credentials` |
| path (`/products/:id`) | `uri` | `ShouldBindUri` | `productURI` |
| query string (`?page=2`) | `form` | `ShouldBindQuery` | `listQuery` |

Aturan validasi ada di tag `binding` (`required`, `min`, `gt`, `email`, ...). Perhatikan `max=72` pada password: bcrypt hanya membaca 72 byte pertama. Header `X-Cache: HIT|MISS` ditulis supaya cache terlihat saat belajar. Lihat [Binding Sumber](#gin-validation--binding-sumber) dan [Pengantar Validasi](#gin-validation--pengantar).

```go
package handler

import (
	"context"
	"net/http"
	"strconv"
	"time"

	"example.com/shop/internal/service"
	"github.com/gin-gonic/gin"
	"github.com/redis/go-redis/v9"
	"gorm.io/gorm"
)

// ---- auth ----

type AuthHandler struct{ svc *service.AuthService }

func NewAuthHandler(svc *service.AuthService) *AuthHandler { return &AuthHandler{svc: svc} }

type credentials struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt hanya membaca 72 byte
}

func (h *AuthHandler) Register(c *gin.Context) {
	var in credentials
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	u, err := h.svc.Register(c.Request.Context(), in.Email, in.Password)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusCreated, gin.H{"data": u})
}

func (h *AuthHandler) Login(c *gin.Context) {
	var in credentials
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	token, err := h.svc.Login(c.Request.Context(), in.Email, in.Password)
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": gin.H{"access_token": token, "token_type": "Bearer"}})
}

// ---- products ----

type ProductHandler struct{ svc *service.ProductService }

func NewProductHandler(svc *service.ProductService) *ProductHandler {
	return &ProductHandler{svc: svc}
}

type productURI struct {
	ID uint `uri:"id" binding:"required,gt=0"`
}

type productBody struct {
	Name  string `json:"name" binding:"required,min=3,max=100"`
	Price int64  `json:"price" binding:"required,gt=0"`
	Stock int    `json:"stock" binding:"gte=0"`
}

func (b productBody) input() service.ProductInput {
	return service.ProductInput{Name: b.Name, Price: b.Price, Stock: b.Stock}
}

type listQuery struct {
	Page    int `form:"page,default=1" binding:"gte=1"`
	PerPage int `form:"per_page,default=10" binding:"gte=1,lte=50"`
}

func cacheHeader(c *gin.Context, hit bool) {
	if hit {
		c.Header("X-Cache", "HIT")
	} else {
		c.Header("X-Cache", "MISS")
	}
}

func (h *ProductHandler) List(c *gin.Context) {
	var q listQuery
	if err := c.ShouldBindQuery(&q); err != nil {
		_ = c.Error(err)
		return
	}
	page, hit, err := h.svc.List(c.Request.Context(), q.Page, q.PerPage)
	if err != nil {
		_ = c.Error(err)
		return
	}
	cacheHeader(c, hit)
	c.JSON(http.StatusOK, gin.H{"data": page})
}

func (h *ProductHandler) Get(c *gin.Context) {
	var uri productURI
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	p, hit, err := h.svc.Get(c.Request.Context(), uri.ID)
	if err != nil {
		_ = c.Error(err)
		return
	}
	cacheHeader(c, hit)
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Create(c *gin.Context) {
	var in productBody
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	p, err := h.svc.Create(c.Request.Context(), in.input())
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.Header("Location", "/api/v1/products/"+strconv.FormatUint(uint64(p.ID), 10))
	c.JSON(http.StatusCreated, gin.H{"data": p})
}

func (h *ProductHandler) Update(c *gin.Context) {
	var uri productURI
	var in productBody
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	if err := c.ShouldBindJSON(&in); err != nil {
		_ = c.Error(err)
		return
	}
	p, err := h.svc.Update(c.Request.Context(), uri.ID, in.input())
	if err != nil {
		_ = c.Error(err)
		return
	}
	c.JSON(http.StatusOK, gin.H{"data": p})
}

func (h *ProductHandler) Delete(c *gin.Context) {
	var uri productURI
	if err := c.ShouldBindUri(&uri); err != nil {
		_ = c.Error(err)
		return
	}
	if err := h.svc.Delete(c.Request.Context(), uri.ID); err != nil {
		_ = c.Error(err)
		return
	}
	c.Status(http.StatusNoContent)
}

// ---- health ----

type HealthHandler struct {
	db  *gorm.DB
	rdb *redis.Client
}

func NewHealthHandler(db *gorm.DB, rdb *redis.Client) *HealthHandler {
	return &HealthHandler{db: db, rdb: rdb}
}

func (h *HealthHandler) Check(c *gin.Context) {
	ctx, cancel := context.WithTimeout(c.Request.Context(), 2*time.Second)
	defer cancel()

	status, code := gin.H{"database": "ok", "redis": "ok"}, http.StatusOK
	if sqlDB, err := h.db.DB(); err != nil || sqlDB.PingContext(ctx) != nil {
		status["database"], code = "down", http.StatusServiceUnavailable
	}
	if h.rdb.Ping(ctx).Err() != nil {
		status["redis"], code = "down", http.StatusServiceUnavailable
	}
	c.JSON(code, status)
}
```

## `internal/server/server.go`

**Kegunaan:** menyusun router dan `http.Server`. Di sinilah terlihat **urutan middleware** dan **grup route**:

- `Recovery` dan `ErrorHandler` dipasang di semua route.
- Grup `/api/v1` mendapat rate limit `api` (60 per menit). Route login mendapat rate limit `login` **tambahan** (5 per menit), jadi header `X-RateLimit-*` di response login adalah milik limiter login.
- Route baca produk publik. Route tulis ada di grup `admin` yang diberi `Auth`.
- `SetTrustedProxies(nil)` membuat `ClientIP()` memakai alamat koneksi, bukan header `X-Forwarded-For` yang bisa dipalsukan client. Kalau di depan aplikasi ada reverse proxy, isi daftar proxy yang dipercaya (lihat [Server](#gin--server)).
- `http.Server` diberi timeout supaya koneksi lambat tidak menggantung selamanya.

```go
package server

import (
	"net/http"
	"time"

	"example.com/shop/internal/config"
	"example.com/shop/internal/handler"
	"example.com/shop/internal/middleware"
	"github.com/gin-gonic/gin"
	"github.com/go-redis/redis_rate/v10"
)

func NewRouter(
	cfg config.Server,
	rl config.RateLimit,
	limiter *redis_rate.Limiter,
	verifier middleware.TokenVerifier,
	auth *handler.AuthHandler,
	products *handler.ProductHandler,
	health *handler.HealthHandler,
) *gin.Engine {
	gin.SetMode(cfg.Mode)
	middleware.UseJSONFieldNames()

	r := gin.New()
	_ = r.SetTrustedProxies(nil) // ClientIP() = alamat koneksi, bukan header X-Forwarded-For
	r.Use(gin.Recovery(), middleware.ErrorHandler())

	r.GET("/healthz", health.Check)

	v1 := r.Group("/api/v1", middleware.RateLimit(limiter, "api", redis_rate.PerMinute(rl.APIPerMinute)))
	v1.POST("/auth/register", auth.Register)
	v1.POST("/auth/login",
		middleware.RateLimit(limiter, "login", redis_rate.PerMinute(rl.LoginPerMinute)),
		auth.Login)

	v1.GET("/products", products.List)
	v1.GET("/products/:id", products.Get)

	admin := v1.Group("", middleware.Auth(verifier))
	admin.POST("/products", products.Create)
	admin.PUT("/products/:id", products.Update)
	admin.DELETE("/products/:id", products.Delete)
	return r
}

func NewHTTPServer(cfg config.Server, r *gin.Engine) *http.Server {
	return &http.Server{
		Addr:              cfg.Addr,
		Handler:           r,
		ReadHeaderTimeout: 3 * time.Second,
		ReadTimeout:       cfg.ReadTimeout,
		WriteTimeout:      cfg.WriteTimeout,
	}
}
```

## `internal/di/app.go`

**Kegunaan:** `App` adalah hasil akhir yang dirakit Wire. Project ini hanya butuh satu hal darinya: server HTTP.

```go
package di

import "net/http"

// App adalah hasil akhir yang dirakit Wire: cukup server HTTP-nya.
type App struct {
	Server *http.Server
}
```

## `internal/di/wire.go`

**Kegunaan:** daftar semua provider di satu tempat. File ini hanya dibaca oleh perintah `wire` (build tag `wireinject`) dan tidak ikut dikompilasi ke program. Beberapa hal yang dipakai:

- `wire.FieldsOf` mengambil bagian-bagian `*config.Config` (`Server`, `Database`, ...) sebagai provider, jadi `NewDB` cukup meminta `config.Database`, bukan seluruh config.
- `wire.Bind` memberi tahu Wire bahwa `*service.AuthService` memenuhi `middleware.TokenVerifier`.
- `wire.Struct(new(App), "*")` mengisi semua field `App`.
- Repository mengembalikan **interface** (`UserRepository`), jadi tidak perlu `Bind` tambahan untuk itu.

Lihat [Provider Set](#wire--provider-set) dan [Binding Interface](#wire--binding-interface).

```go
//go:build wireinject

package di

import (
	"example.com/shop/internal/config"
	"example.com/shop/internal/handler"
	"example.com/shop/internal/middleware"
	"example.com/shop/internal/platform"
	"example.com/shop/internal/repository"
	"example.com/shop/internal/server"
	"example.com/shop/internal/service"
	"github.com/google/wire"
)

var providers = wire.NewSet(
	// bagian config menjadi provider masing-masing
	wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "JWT", "Cache", "RateLimit"),

	platform.NewDB,
	platform.NewRedis,
	platform.NewLimiter,

	repository.NewUserRepository,
	repository.NewProductRepository,

	service.NewAuthService,
	service.NewProductService,
	wire.Bind(new(middleware.TokenVerifier), new(*service.AuthService)),

	handler.NewAuthHandler,
	handler.NewProductHandler,
	handler.NewHealthHandler,

	server.NewRouter,
	server.NewHTTPServer,

	wire.Struct(new(App), "*"),
)

func InitializeApp(cfg *config.Config) (*App, func(), error) {
	wire.Build(providers)
	return nil, nil, nil
}
```

## `internal/di/wire_gen.go`

**Kegunaan:** inilah hasil perintah `wire`: kode Go biasa yang membuat semua objek **dalam urutan yang benar**. File ini ikut di-commit, tidak boleh diedit tangan, dan dibuat ulang setiap provider berubah. Perhatikan dua hal:

- Urutannya diatur Wire: Redis dibuat lebih dulu, lalu database, lalu repository, service, handler, router, dan server.
- **Cleanup**: kalau `NewDB` gagal, `cleanup()` milik Redis dipanggil lebih dulu. Kalau semuanya berhasil, fungsi cleanup yang dikembalikan menutup database lalu Redis, **kebalikan** dari urutan pembuatan. Lihat [Error & Cleanup](#wire--error-cleanup).

```go
// Code generated by Wire. DO NOT EDIT.

//go:generate go run -mod=mod github.com/google/wire/cmd/wire
//go:build !wireinject
// +build !wireinject

package di

import (
	"example.com/shop/internal/config"
	"example.com/shop/internal/handler"
	"example.com/shop/internal/middleware"
	"example.com/shop/internal/platform"
	"example.com/shop/internal/repository"
	"example.com/shop/internal/server"
	"example.com/shop/internal/service"
	"github.com/google/wire"
)

// Injectors from wire.go:

func InitializeApp(cfg *config.Config) (*App, func(), error) {
	configServer := cfg.Server
	rateLimit := cfg.RateLimit
	redis := cfg.Redis
	client, cleanup, err := platform.NewRedis(redis)
	if err != nil {
		return nil, nil, err
	}
	limiter := platform.NewLimiter(client)
	database := cfg.Database
	db, cleanup2, err := platform.NewDB(database)
	if err != nil {
		cleanup()
		return nil, nil, err
	}
	userRepository := repository.NewUserRepository(db)
	jwt := cfg.JWT
	authService := service.NewAuthService(userRepository, jwt)
	authHandler := handler.NewAuthHandler(authService)
	productRepository := repository.NewProductRepository(db)
	cache := cfg.Cache
	productService := service.NewProductService(productRepository, client, cache)
	productHandler := handler.NewProductHandler(productService)
	healthHandler := handler.NewHealthHandler(db, client)
	engine := server.NewRouter(configServer, rateLimit, limiter, authService, authHandler, productHandler, healthHandler)
	httpServer := server.NewHTTPServer(configServer, engine)
	app := &App{
		Server: httpServer,
	}
	return app, func() {
		cleanup2()
		cleanup()
	}, nil
}

// wire.go:

var providers = wire.NewSet(wire.FieldsOf(new(*config.Config), "Server", "Database", "Redis", "JWT", "Cache", "RateLimit"), platform.NewDB, platform.NewRedis, platform.NewLimiter, repository.NewUserRepository, repository.NewProductRepository, service.NewAuthService, service.NewProductService, wire.Bind(new(middleware.TokenVerifier), new(*service.AuthService)), handler.NewAuthHandler, handler.NewProductHandler, handler.NewHealthHandler, server.NewRouter, server.NewHTTPServer, wire.Struct(new(App), "*"))
```

File ini dibuat dengan:

```bash
cd internal/di
wire
```


## `cmd/api/main.go`

**Kegunaan:** titik masuk yang tipis. `main` hanya memuat config, meminta Wire merakit `App`, menjalankan server, dan menangani **graceful shutdown**: saat menerima `SIGINT` atau `SIGTERM`, server berhenti menerima request baru dan menunggu request yang sedang jalan selesai (maksimal `shutdown_timeout`). `defer cleanup()` baru berjalan setelah itu, jadi database dan Redis ditutup **setelah** server selesai memakainya. Lihat [Server](#gin--server).

```go
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"

	"example.com/shop/internal/config"
	"example.com/shop/internal/di"
)

func main() {
	if err := run(); err != nil {
		slog.Error("fatal", "err", err)
		os.Exit(1)
	}
}

func run() error {
	cfg, err := config.Load("config.yaml")
	if err != nil {
		return err
	}
	app, cleanup, err := di.InitializeApp(cfg)
	if err != nil {
		return err
	}
	defer cleanup() // menutup Redis dan database setelah server berhenti

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	errCh := make(chan error, 1)
	go func() {
		slog.Info("listening", "addr", app.Server.Addr)
		if err := app.Server.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
			errCh <- err
		}
	}()

	select {
	case err := <-errCh:
		return err
	case <-ctx.Done():
	}

	slog.Info("shutting down")
	shutdownCtx, cancel := context.WithTimeout(context.Background(), cfg.Server.ShutdownTimeout)
	defer cancel()
	return app.Server.Shutdown(shutdownCtx)
}
```

## Cara menjalankan

Yang dibutuhkan: Go 1.26, **PostgreSQL 16** dan **Redis** yang bisa dijangkau dari mesin Anda, dan database kosong bernama `shop`.

**1. Siapkan module.**

```bash
go mod init example.com/shop
go get github.com/gin-gonic/gin@v1.12.0 \
       github.com/spf13/viper@v1.21.0 \
       github.com/google/wire@v0.7.0 \
       gorm.io/gorm@v1.31.2 \
       gorm.io/driver/postgres@v1.6.3 \
       github.com/redis/go-redis/v9@v9.24.1 \
       github.com/go-redis/redis_rate/v10@v10.0.1 \
       github.com/golang-jwt/jwt/v5@v5.3.1 \
       golang.org/x/crypto
go mod tidy
```

**2. Buat `wire_gen.go`** (sekali, dan ulangi setiap provider berubah). Jika belum punya perintah `wire`: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
cd internal/di && wire && cd ../..
```

**3. Isi environment variable.** Hanya dua yang wajib. Sisanya sudah punya nilai di `config.yaml`.

| Variable | Wajib | Contoh |
|---|---|---|
| `APP_DATABASE_DSN` | ya | `host=localhost port=5432 user=shop password=rahasia dbname=shop sslmode=disable` |
| `APP_JWT_SECRET` | ya, minimal 32 karakter | hasil `openssl rand -hex 32` |
| `APP_REDIS_ADDR` | tidak | `localhost:6379` (bawaan) |
| `APP_SERVER_ADDR` | tidak | `:8080` (bawaan) |

```bash
export APP_DATABASE_DSN="host=localhost port=5432 user=shop password=rahasia dbname=shop sslmode=disable"
export APP_JWT_SECRET="$(openssl rand -hex 32)"
```

**4. Jalankan** dari folder yang berisi `config.yaml`, karena `main.go` membaca `config.yaml` dari folder kerja.

```bash
go run ./cmd/api
```

```text
INFO listening addr=:8080
```

Jika secret kosong, aplikasi langsung berhenti dengan pesan yang jelas:

```text
ERROR fatal err="jwt.secret (APP_JWT_SECRET) must be at least 32 characters"
```

## Mencoba dengan curl

Semua output di bawah adalah hasil asli dari binary yang berjalan, dengan database kosong di awal. Header `Date`, `Content-Length`, dan `Content-Type` dihilangkan supaya singkat. Header `X-RateLimit-*` ditulis `X-Ratelimit-*` oleh Go karena nama header dinormalkan. Token JWT dipendekkan menjadi `eyJ...`.

**1. Register**

```bash
curl -i -X POST localhost:8080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
HTTP/1.1 201 Created
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 59

{"data":{"id":1,"email":"ann@example.com","created_at":"2026-12-18T15:31:09.511552215+07:00"}}
```

Hash password tidak ada di response karena tag `json:"-"`.

**2. Login**

```bash
curl -s -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
{"data":{"access_token":"eyJ...","token_type":"Bearer"}}
```

Simpan token ke variabel supaya langkah berikutnya singkat: `TOKEN=eyJ...`

**3. Membuat produk tanpa token: 401**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 401 Unauthorized
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57

{"error":{"code":"unauthorized","message":"token tidak ada atau tidak valid"}}
```

**4. Body tidak valid: 422 per field**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"ab","price":-5,"stock":1}'
```

```text
HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56

{"error":{"code":"validation_failed","fields":{"name":"min 3","price":"gt 0"},"message":"data tidak valid"}}
```

Nama field di `fields` (`name`, `price`) adalah nama JSON, berkat `UseJSONFieldNames`.

**5. Membuat produk dengan token: 201**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 201 Created
Location: /api/v1/products/1
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 55

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821047+07:00","updated_at":"2026-12-18T15:31:09.594821047+07:00"}}
```

**6. Ambil produk dua kali: MISS lalu HIT**

```bash
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 52

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 51

{"data":{"id":1,"name":"Kopi Gayo","price":45000,"stock":20,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.594821+07:00"}}
```

Request pertama membaca PostgreSQL dan mengisi Redis. Request kedua dilayani Redis. Waktu di `created_at` kehilangan digit terakhir karena PostgreSQL menyimpan mikrodetik, sedangkan response `POST` masih membawa nanodetik dari Go.

**7. Update membatalkan cache**

```bash
curl -i -X PUT localhost:8080/api/v1/products/1 \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"Kopi Gayo","price":50000,"stock":18}'
curl -i localhost:8080/api/v1/products/1
curl -i localhost:8080/api/v1/products/1
```

```text
HTTP/1.1 200 OK
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 50

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698145+07:00"}}

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 49

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 48

{"data":{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"}}
```

GET setelah `PUT` adalah `MISS` dengan **harga baru** (`50000`), lalu `HIT`. Tidak ada data lama yang tersisa.

**8. Daftar dengan pagination** (di database ada 3 produk: dua lagi dibuat dengan cara yang sama, `Teh Tarik` dan `Gula Aren`)

```bash
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=1&per_page=2"
curl -i "localhost:8080/api/v1/products?page=2&per_page=2"
curl -i "localhost:8080/api/v1/products?page=0"
```

```text
HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 47

{"data":{"items":[{"id":1,"name":"Kopi Gayo","price":50000,"stock":18,"created_at":"2026-12-18T15:31:09.594821+07:00","updated_at":"2026-12-18T15:31:09.632698+07:00"},{"id":2,"name":"Teh Tarik","price":15000,"stock":50,"created_at":"2026-12-18T15:31:09.60322+07:00","updated_at":"2026-12-18T15:31:09.60322+07:00"}],"page":1,"per_page":2,"total":3}}

HTTP/1.1 200 OK
X-Cache: HIT
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 46

(body sama dengan di atas)

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45

{"data":{"items":[{"id":3,"name":"Gula Aren","price":20000,"stock":30,"created_at":"2026-12-18T15:31:09.610957+07:00","updated_at":"2026-12-18T15:31:09.610957+07:00"}],"page":2,"per_page":2,"total":3}}

HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44

{"error":{"code":"validation_failed","fields":{"page":"gte 1"},"message":"data tidak valid"}}
```

Setiap halaman punya cache sendiri (`page1`, `page2`). Error validasi query string memakai nama dari tag `form` (`page`).

**9. Login berulang sampai 429**

```bash
curl -i -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"wrong-password"}'
```

Dijalankan 6 kali. Satu login berhasil sudah terjadi di langkah 2, jadi jatah 5 habis di percobaan kelima:

```text
HTTP/1.1 401 Unauthorized                (percobaan 1)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 3

{"error":{"code":"invalid_credentials","message":"email atau password salah"}}

HTTP/1.1 401 Unauthorized                (percobaan 2: Remaining 2, percobaan 3: Remaining 1)

HTTP/1.1 401 Unauthorized                (percobaan 4)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"invalid_credentials","message":"email atau password salah"}}

HTTP/1.1 429 Too Many Requests           (percobaan 5, dan 6 sama)
Retry-After: 12
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"rate_limited","message":"terlalu banyak request"}}
```

`PerMinute(5)` berarti boleh 5 request sekaligus, lalu jatah kembali satu per 12 detik. Itu sebabnya `Retry-After` bernilai `12` (detik).

**10. Health check**

```bash
curl -i localhost:8080/healthz
```

```text
HTTP/1.1 200 OK

{"database":"ok","redis":"ok"}
```

Jika PostgreSQL atau Redis tidak bisa dijangkau, statusnya `503` dan bagian yang bermasalah berisi `"down"`. Server juga berhenti dengan bersih saat menerima `SIGTERM`:

```text
INFO shutting down
```

### Hal yang bisa dilihat dari output

- Satu bentuk error untuk semua kegagalan: `{"error": {"code", "message", "fields"?}}`. Client cukup satu parser.
- `404` untuk data yang tidak ada dan `409` untuk email kembar datang dari error domain, bukan dari handler.
- Redis menyimpan hitungan rate limit dengan awalan `rate:` (key `rate:shop:rl:login:::1`, karena `curl` ke `localhost` memakai IPv6). Key cache ada di bawah `shop:product...`, dan setelah ada tulisan, versi daftar naik (`shop:products:list:v4:...` menjadi `v5`).
- GORM secara bawaan mencetak `record not found` sebagai error di log untuk setiap `First` yang tidak menemukan data. Padahal itu `404` biasa, jadi `platform.go` mematikan logger GORM dan membiarkan `ErrorHandler` yang mencatat error sungguhan.

## Yang perlu diubah untuk production

- **Migration, bukan `AutoMigrate`.** Skema database dikelola dengan file migration yang punya versi ([PostgreSQL: Tabel](#postgresql--tabel), [Koneksi GORM](#gorm--koneksi)).
- **Rahasia dari secret manager.** `APP_JWT_SECRET` dan password database jangan ditulis di file atau di riwayat shell ([Env](#viper--env)).
- **Token lebih pendek + refresh token, dan cara mencabut token.** Access token berlaku 15 menit dan tidak bisa dicabut sebelum habis. Tambahkan refresh token dan daftar cabut jika dibutuhkan ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy dan IP client.** Rate limit per IP hanya benar jika `ClientIP()` benar. Isi `SetTrustedProxies` dengan proxy Anda ([Server](#gin--server), [Kesalahan Umum Rate Limit](#rate-limit--kesalahan-umum)).
- **TLS.** Jalankan lewat HTTPS, langsung atau di balik proxy ([Server](#gin--server)).
- **Cache yang lebih rapi.** Pertimbangkan perlindungan cache stampede pada data yang sangat sering dibaca ([Masalah Klasik Caching](#caching--masalah-klasik)).
- **Tes.** Tambahkan tes handler dengan `httptest` dan repository palsu ([Testing](#gin--testing)).
- **Log dan monitoring.** Tambahkan log request dan metrik. Bab ini sengaja tidak memuatnya agar tetap pendek.
