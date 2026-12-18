This chapter combines almost everything in this collection into **one small project you can run**: a shop API with a single resource, **products**, plus register and login. It is deliberately simple: one resource, one kind of token, no roles, no refresh tokens.

What it uses, all of it really run:

- **Gin** for HTTP and **Gin binding tags** (validator v10) for validation;
- **Viper** for configuration (`config.yaml` + environment variables);
- **Wire** to assemble every object, with a real generated `wire_gen.go`;
- **GORM + PostgreSQL** for data;
- **Redis** for cache-aside on products and **redis_rate** for per-IP rate limiting;
- **JWT** (HS256) for login and **bcrypt** for passwords.

All code in this chapter was built and run with Go 1.26, `gofmt` and `go vet` are clean, and `wire` produces exactly the same file when run again. The status codes, headers, and JSON in the "Trying it with curl" section are real results from `curl` against the running binary with a real PostgreSQL 16 and Redis.

## The big picture

Every request goes through the same layers:

```text
client
  |
  v
Gin router --> middleware: Recovery -> ErrorHandler -> RateLimit -> Auth (write routes only)
  |
  v
handler        read + validate input (binding), call the service, write the response
  |
  v
service        business rules: bcrypt, JWT, cache-aside
  |
  +--> Redis        product cache, rate limit counters
  |
  v
repository     GORM queries
  |
  v
PostgreSQL
```

Errors are not written in handlers. A handler only calls `c.Error(err)`, and one `ErrorHandler` middleware turns it into a status code and JSON.

| Concern | Library | Where | Chapters that explain it |
|---|---|---|---|
| HTTP, router, middleware | `gin` v1.12.0 | `server.go`, `middleware.go`, `handler.go` | [Introduction](#gin--pengantar), [Middleware](#gin--middleware), [Server](#gin--server) |
| Validation | Gin `binding` tags (validator v10) | `handler.go`, `middleware.go` | [Introduction](#gin-validation--pengantar), [Binding Sources](#gin-validation--binding-sumber), [Error Handling](#gin-validation--error-handling) |
| Configuration | `viper` v1.21.0 | `config.go`, `config.yaml` | [Introduction](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal) |
| Dependency injection | `wire` v0.7.0 | `internal/di/` | [Introduction](#wire--pengantar), [Provider Set](#wire--provider-set), [Binding Interface](#wire--binding-interface), [Error & Cleanup](#wire--error-cleanup) |
| Database | `gorm` v1.31.2 + `driver/postgres` v1.6.3 | `platform.go`, `repository.go`, `model.go` | [Connection](#gorm--koneksi), [Model & Tags](#gorm--model-tag), [PostgreSQL](#postgresql--pengantar) |
| Cache | `go-redis/v9` v9.24.1 | `service.go` | [Cache-Aside](#caching--cache-aside), [Invalidation](#caching--invalidasi), [Key & TTL](#caching--key-ttl), [Redis String](#redis--string) |
| Rate limit | `redis_rate/v10` v10.0.1 | `middleware.go` | [Middleware](#rate-limit--middleware), [Library](#rate-limit--library) |
| Authentication | `jwt/v5` v5.3.1 + `x/crypto` bcrypt | `service.go`, `middleware.go` | [Creating Tokens](#jwt--membuat-token), [Verification](#jwt--verifikasi), [Middleware](#jwt--middleware) |

The endpoints:

| Method | Path | Access | Notes |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | public | create a user |
| `POST` | `/api/v1/auth/login` | public, **5 per minute per IP** | returns an access token |
| `GET` | `/api/v1/products` | public, cached | list, `?page=&per_page=` |
| `GET` | `/api/v1/products/:id` | public, cached | one product |
| `POST` | `/api/v1/products` | **JWT** | create a product |
| `PUT` | `/api/v1/products/:id` | **JWT** | update a product |
| `DELETE` | `/api/v1/products/:id` | **JWT** | delete a product |
| `GET` | `/healthz` | public | checks PostgreSQL and Redis |

Every route under `/api/v1` is limited to **60 requests per minute per IP**.

## Folder structure

```text
shop/
├── cmd/api/main.go                   ← loads config, builds the app with Wire, graceful shutdown
├── config.yaml                       ← defaults (secrets come from the environment)
├── go.mod
└── internal/
    ├── config/config.go              ← Viper: file + env, Unmarshal, check required values
    ├── model/model.go                ← User, Product (GORM tags) and domain errors
    ├── repository/repository.go      ← interfaces + GORM implementations
    ├── platform/platform.go          ← PostgreSQL and Redis connections (+ cleanup)
    ├── service/service.go            ← AuthService (bcrypt, JWT) and ProductService (cache-aside)
    ├── middleware/middleware.go      ← ErrorHandler, Auth (JWT), RateLimit
    ├── handler/handler.go            ← auth, products, health handlers
    ├── server/server.go              ← router and http.Server
    └── di/
        ├── app.go                    ← the App struct
        ├── wire.go                   ← provider list (wireinject build tag)
        └── wire_gen.go               ← produced by the wire command
```

Dependencies point one way: `handler` uses `service`, `service` uses `repository`, and only `di` knows everything. How to split a project like this is covered in [Project Structure](#gin--struktur-proyek).

Every file is shown **in full** below, from the lowest level (config) to the top (main).

## `config.yaml`

**What it is for:** defaults that are safe to keep in Git: port, timeouts, cache TTL, rate limits. **Secrets are not written here.** `database.dsn` and `jwt.secret` are left empty on purpose and must come from environment variables (`APP_DATABASE_DSN`, `APP_JWT_SECRET`). Empty keys are still written in the file so that Viper knows them during `Unmarshal` (see [Env](#viper--env)).

```yaml
server:
  addr: ":8080"
  mode: release
  read_timeout: 5s
  write_timeout: 10s
  shutdown_timeout: 10s

database:
  dsn: "" # required, set it with APP_DATABASE_DSN

redis:
  addr: localhost:6379
  password: ""
  db: 0

jwt:
  secret: "" # required, set it with APP_JWT_SECRET
  issuer: shop-api
  ttl: 15m

cache:
  product_ttl: 5m

rate_limit:
  api_per_minute: 60
  login_per_minute: 5
```

## `internal/config/config.go`

**What it is for:** the one place that reads configuration and hands it out as typed structs. No other code calls Viper directly. The rule: the file is read first, then `APP_...` environment variables override it (`jwt.secret` becomes `APP_JWT_SECRET`, through `SetEnvKeyReplacer`). `validate()` makes the app **fail at startup** if the secret is empty or too short, instead of failing quietly later. See [Viper Introduction](#viper--pengantar), [Env](#viper--env), [Unmarshal](#viper--unmarshal).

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

// Load reads the YAML file, then overrides it with environment variables
// that start with APP_ (server.addr -> APP_SERVER_ADDR).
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

**What it is for:** the shape of the data and the **domain errors**. `gorm` tags define columns and indexes (`uniqueIndex` on email), `json` tags define what is sent to the client. `PasswordHash` uses `json:"-"` so the hash is never sent. Errors such as `ErrNotFound` are returned by the repository and the service, and turned into status codes in one place only (`ErrorHandler`). See [Model & Tags](#gorm--model-tag).

```go
package model

import (
	"errors"
	"time"
)

// Domain errors. Lower layers return them, the error middleware
// maps them to status codes.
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

**What it is for:** all queries live here, and the service only knows the **interfaces**. That is what makes `wire.Bind` and tests with a fake repository possible. The repository also translates GORM errors into domain errors: `gorm.ErrRecordNotFound` becomes `model.ErrNotFound`, and `gorm.ErrDuplicatedKey` (duplicate email) becomes `model.ErrEmailTaken`. Every query uses `WithContext(ctx)` so it is cancelled together with the request.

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

**What it is for:** opens the PostgreSQL and Redis connections and returns a **cleanup function** that closes them. Wire calls that cleanup when the app stops, or when a later assembly step fails (see [Error & Cleanup](#wire--error-cleanup)). A few small decisions:

- `TranslateError: true` makes GORM turn the PostgreSQL unique error into `gorm.ErrDuplicatedKey`. Without it, the repository cannot recognise a duplicate email.
- `AutoMigrate` is used so this example runs right away. A real project uses migrations (see [PostgreSQL: Tables](#postgresql--tabel)).
- `NewRedis` calls `Ping` at startup, so a dead Redis is noticed immediately.
- `NewLimiter` is written by hand because `redis_rate.NewLimiter` takes an unexported interface, so Wire cannot use it directly.

See [GORM Connection](#gorm--koneksi).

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

// NewDB opens PostgreSQL. Wire calls the second function when the app stops.
func NewDB(cfg config.Database) (*gorm.DB, func(), error) {
	db, err := gorm.Open(postgres.Open(cfg.DSN), &gorm.Config{
		TranslateError: true, // a unique violation becomes gorm.ErrDuplicatedKey
		// Errors are already returned upward and logged once in ErrorHandler.
		// Without this, "record not found" (a normal 404) is also printed as an error.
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

	// Fine for learning. A real project uses migrations.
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

// NewLimiter is written by hand because redis_rate.NewLimiter takes an
// unexported interface, so Wire cannot use it directly.
func NewLimiter(rdb *redis.Client) *redis_rate.Limiter {
	return redis_rate.NewLimiter(rdb)
}
```

## `internal/service/service.go`

**What it is for:** business rules. There are two services.

**`AuthService`**
- `Register` stores the password as a **bcrypt** hash, never as plain text.
- `Login` creates an HS256 JWT access token with `iss`, `sub` (the user ID), `iat`, and `exp`. A wrong email and a wrong password give the same error (`ErrInvalidCredentials`) so outsiders cannot find out which emails are registered.
- `Verify` checks the signature, the **algorithm** (`WithValidMethods`), the issuer, and the expiry (`WithExpirationRequired`). See [Creating Tokens](#jwt--membuat-token) and [Verification](#jwt--verifikasi).

**`ProductService`** uses the **cache-aside** pattern ([Cache-Aside](#caching--cache-aside)):
- `Get` and `List`: check Redis; if the value is there, return it (`hit = true`); if not, read the database and store the result in Redis with a TTL.
- `Create`, `Update`, `Delete`: change the database **first**, then delete the cache ([Invalidation](#caching--invalidasi)).
- The product cache uses the key `shop:product:<id>`. The list cache uses a key that contains a **version number**, so one `INCR` makes every old page unused, with no need to find and delete keys one by one ([Key & TTL](#caching--key-ttl)).
- A Redis error counts as a MISS. A dead cache makes the API slower, but it does not make it fail.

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

// Login returns an access token. A wrong email and a wrong password
// deliberately give the same error, so emails cannot be guessed.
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

// Verify checks the signature, algorithm, issuer, and expiry.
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

// The list key contains a version number. On every write the version goes up,
// so all old pages are no longer used and expire on their own through the TTL.
func (s *ProductService) listKey(ctx context.Context, page, perPage int) string {
	ver, _ := s.rdb.Get(ctx, listVersionKey).Int64()
	return fmt.Sprintf("shop:products:list:v%d:page%d:size%d", ver, page, perPage)
}

// fromCache fills dst and returns true if the value is in the cache.
// A Redis error counts as a MISS: the cache may die, the API keeps working.
func (s *ProductService) fromCache(ctx context.Context, key string, dst any) bool {
	raw, err := s.rdb.Get(ctx, key).Bytes()
	return err == nil && json.Unmarshal(raw, dst) == nil
}

func (s *ProductService) toCache(ctx context.Context, key string, v any) {
	if raw, err := json.Marshal(v); err == nil {
		s.rdb.Set(ctx, key, raw, s.ttl)
	}
}

// Get returns the product and true if it came from the cache.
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

// invalidate is called AFTER the database change succeeded:
// delete that product's cache and raise the list version.
func (s *ProductService) invalidate(ctx context.Context, id uint) {
	s.rdb.Del(ctx, productKey(id))
	s.rdb.Incr(ctx, listVersionKey)
}
```

## `internal/middleware/middleware.go`

**What it is for:** the things that apply to many routes at once.

- **`ErrorHandler`**: a handler only calls `c.Error(err)`. Here `errors.Is` / `errors.As` map errors to status codes. Validation errors become **422 with a list per field**, broken JSON becomes 400, and an unknown error becomes **500 with no detail** (the detail only goes to the log). See [Validation Error Handling](#gin-validation--error-handling).
- **`UseJSONFieldNames`**: makes field names in validation messages match what the client sends (`price`, not `Price`).
- **`Auth`**: reads `Authorization: Bearer <token>`, calls `Verify`, and stops the request with 401 if it fails. It only depends on the one-method `TokenVerifier` interface, so it knows nothing about JWT. See [JWT Middleware](#jwt--middleware).
- **`RateLimit`**: one middleware, used twice with different names (`api` and `login`), so the counters are separate. The key is per IP. If Redis has a problem, the request is let through (*fail open*). The `X-RateLimit-*` and `Retry-After` headers are written from the result of `Allow`. See [Rate Limit Middleware](#rate-limit--middleware) and [Library](#rate-limit--library).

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

// UseJSONFieldNames makes validation messages use the names the client knows
// ("price" from the json tag, "page" from the form tag), not the Go field name.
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

// ErrorHandler: handlers only call c.Error(err). Here every error
// becomes a status code and one uniform JSON shape.
func ErrorHandler() gin.HandlerFunc {
	return func(c *gin.Context) {
		c.Next()
		if len(c.Errors) == 0 {
			return
		}
		err := c.Errors.Last().Err
		status, code, msg := http.StatusInternalServerError, "internal_error", "something went wrong on the server"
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
			status, code, msg = http.StatusUnprocessableEntity, "validation_failed", "invalid data"
			body["fields"] = fields
		case errors.As(err, &synErr), errors.Is(err, io.EOF), errors.As(err, &numErr):
			status, code, msg = http.StatusBadRequest, "bad_request", "request could not be read"
		case errors.Is(err, model.ErrNotFound):
			status, code, msg = http.StatusNotFound, "not_found", "data not found"
		case errors.Is(err, model.ErrEmailTaken):
			status, code, msg = http.StatusConflict, "email_taken", "email is already registered"
		case errors.Is(err, model.ErrInvalidCredentials):
			status, code, msg = http.StatusUnauthorized, "invalid_credentials", "wrong email or password"
		case errors.Is(err, model.ErrUnauthorized):
			status, code, msg = http.StatusUnauthorized, "unauthorized", "token is missing or invalid"
		case errors.Is(err, model.ErrTooManyRequests):
			status, code, msg = http.StatusTooManyRequests, "rate_limited", "too many requests"
		default:
			// The error detail only goes to the log, never to the client.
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

// RateLimit limits requests per IP. A different name means a different
// counter, so login gets its own allowance.
func RateLimit(l *redis_rate.Limiter, name string, limit redis_rate.Limit) gin.HandlerFunc {
	return func(c *gin.Context) {
		res, err := l.Allow(c.Request.Context(), "shop:rl:"+name+":"+c.ClientIP(), limit)
		if err != nil {
			// Redis has a problem: let the request through (fail open).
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

**What it is for:** translates HTTP into service calls, and back. Every handler follows the same pattern: **bind + validate**, call the service, write the response. If there is an error, `c.Error(err)` and `return`.

One request can carry data from several places, and each place has its own tag and method:

| Data source | Tag | Method | Used in |
|---|---|---|---|
| JSON body | `json` | `ShouldBindJSON` | `productBody`, `credentials` |
| path (`/products/:id`) | `uri` | `ShouldBindUri` | `productURI` |
| query string (`?page=2`) | `form` | `ShouldBindQuery` | `listQuery` |

Validation rules live in the `binding` tag (`required`, `min`, `gt`, `email`, ...). Note `max=72` on the password: bcrypt only reads the first 72 bytes. The `X-Cache: HIT|MISS` header is written so the cache is visible while learning. See [Binding Sources](#gin-validation--binding-sumber) and [Validation Introduction](#gin-validation--pengantar).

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
	Password string `json:"password" binding:"required,min=8,max=72"` // bcrypt only reads 72 bytes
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

**What it is for:** builds the router and the `http.Server`. This is where the **middleware order** and the **route groups** are visible:

- `Recovery` and `ErrorHandler` are attached to every route.
- The `/api/v1` group gets the `api` rate limit (60 per minute). The login route gets an **extra** `login` rate limit (5 per minute), so the `X-RateLimit-*` headers on a login response belong to the login limiter.
- Product read routes are public. Write routes are in the `admin` group, which has `Auth`.
- `SetTrustedProxies(nil)` makes `ClientIP()` use the connection address, not the `X-Forwarded-For` header, which a client can fake. If a reverse proxy sits in front of the app, list the proxies you trust (see [Server](#gin--server)).
- The `http.Server` has timeouts so slow connections cannot hang forever.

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
	_ = r.SetTrustedProxies(nil) // ClientIP() = the connection address, not the X-Forwarded-For header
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

**What it is for:** `App` is the final result that Wire assembles. This project needs just one thing from it: the HTTP server.

```go
package di

import "net/http"

// App is the final result Wire assembles: just the HTTP server.
type App struct {
	Server *http.Server
}
```

## `internal/di/wire.go`

**What it is for:** the list of all providers in one place. Only the `wire` command reads this file (build tag `wireinject`); it is not compiled into the program. Things it uses:

- `wire.FieldsOf` takes the parts of `*config.Config` (`Server`, `Database`, ...) as providers, so `NewDB` asks only for `config.Database`, not the whole config.
- `wire.Bind` tells Wire that `*service.AuthService` satisfies `middleware.TokenVerifier`.
- `wire.Struct(new(App), "*")` fills every field of `App`.
- The repositories return **interfaces** (`UserRepository`), so no extra `Bind` is needed for them.

See [Provider Set](#wire--provider-set) and [Binding Interface](#wire--binding-interface).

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
	// each part of the config becomes its own provider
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

**What it is for:** this is the output of the `wire` command: plain Go code that creates every object **in the right order**. Commit this file, never edit it by hand, and regenerate it whenever a provider changes. Notice two things:

- Wire decides the order: Redis is created first, then the database, then repositories, services, handlers, the router, and the server.
- **Cleanup**: if `NewDB` fails, Redis's `cleanup()` is called first. If everything succeeds, the returned cleanup function closes the database and then Redis, the **reverse** of the creation order. See [Error & Cleanup](#wire--error-cleanup).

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

The file is produced with:

```bash
cd internal/di
wire
```


## `cmd/api/main.go`

**What it is for:** a thin entry point. `main` only loads the config, asks Wire to assemble `App`, runs the server, and handles **graceful shutdown**: on `SIGINT` or `SIGTERM` the server stops accepting new requests and waits for running ones to finish (at most `shutdown_timeout`). `defer cleanup()` runs only after that, so the database and Redis are closed **after** the server is done using them. See [Server](#gin--server).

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
	defer cleanup() // closes Redis and the database after the server stops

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

## How to run

You need: Go 1.26, a **PostgreSQL 16** and a **Redis** that you can reach from your machine, and an empty database named `shop`.

**1. Set up the module.**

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

**2. Generate `wire_gen.go`** (once, and again whenever a provider changes). If you do not have the `wire` command yet: `go install github.com/google/wire/cmd/wire@v0.7.0`.

```bash
cd internal/di && wire && cd ../..
```

**3. Set the environment variables.** Only two are required. The rest already have values in `config.yaml`.

| Variable | Required | Example |
|---|---|---|
| `APP_DATABASE_DSN` | yes | `host=localhost port=5432 user=shop password=secret dbname=shop sslmode=disable` |
| `APP_JWT_SECRET` | yes, at least 32 characters | the output of `openssl rand -hex 32` |
| `APP_REDIS_ADDR` | no | `localhost:6379` (default) |
| `APP_SERVER_ADDR` | no | `:8080` (default) |

```bash
export APP_DATABASE_DSN="host=localhost port=5432 user=shop password=secret dbname=shop sslmode=disable"
export APP_JWT_SECRET="$(openssl rand -hex 32)"
```

**4. Run it** from the folder that contains `config.yaml`, because `main.go` reads `config.yaml` from the working directory.

```bash
go run ./cmd/api
```

```text
INFO listening addr=:8080
```

If the secret is empty, the app stops right away with a clear message:

```text
ERROR fatal err="jwt.secret (APP_JWT_SECRET) must be at least 32 characters"
```

## Trying it with curl

All output below comes from the real running binary, starting with an empty database. The `Date`, `Content-Length`, and `Content-Type` headers are left out to keep it short. Go writes the `X-RateLimit-*` headers as `X-Ratelimit-*` because header names are normalised. The JWT is shortened to `eyJ...`.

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

The password hash is not in the response because of the `json:"-"` tag.

**2. Login**

```bash
curl -s -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"secret123"}'
```

```text
{"data":{"access_token":"eyJ...","token_type":"Bearer"}}
```

Keep the token in a variable so the next steps stay short: `TOKEN=eyJ...`

**3. Creating a product without a token: 401**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Kopi Gayo","price":45000,"stock":20}'
```

```text
HTTP/1.1 401 Unauthorized
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 57

{"error":{"code":"unauthorized","message":"token is missing or invalid"}}
```

**4. Invalid body: 422 per field**

```bash
curl -i -X POST localhost:8080/api/v1/products \
  -H "Content-Type: application/json" -H "Authorization: Bearer $TOKEN" \
  -d '{"name":"ab","price":-5,"stock":1}'
```

```text
HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 56

{"error":{"code":"validation_failed","fields":{"name":"min 3","price":"gt 0"},"message":"invalid data"}}
```

The field names in `fields` (`name`, `price`) are the JSON names, thanks to `UseJSONFieldNames`.

**5. Creating a product with a token: 201**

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

**6. Get the product twice: MISS then HIT**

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

The first request reads PostgreSQL and fills Redis. The second is served by Redis. The time in `created_at` loses its last digits because PostgreSQL stores microseconds, while the `POST` response still carries Go's nanoseconds.

**7. An update invalidates the cache**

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

The GET after the `PUT` is a `MISS` with the **new price** (`50000`), then a `HIT`. No old data is left.

**8. List with pagination** (the database holds 3 products: two more were created the same way, `Teh Tarik` and `Gula Aren`)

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

(same body as above)

HTTP/1.1 200 OK
X-Cache: MISS
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 45

{"data":{"items":[{"id":3,"name":"Gula Aren","price":20000,"stock":30,"created_at":"2026-12-18T15:31:09.610957+07:00","updated_at":"2026-12-18T15:31:09.610957+07:00"}],"page":2,"per_page":2,"total":3}}

HTTP/1.1 422 Unprocessable Entity
X-Ratelimit-Limit: 60
X-Ratelimit-Remaining: 44

{"error":{"code":"validation_failed","fields":{"page":"gte 1"},"message":"invalid data"}}
```

Each page has its own cache (`page1`, `page2`). The validation error for the query string uses the name from the `form` tag (`page`).

**9. Repeated logins until 429**

```bash
curl -i -X POST localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ann@example.com","password":"wrong-password"}'
```

Run 6 times. One successful login already happened in step 2, so the allowance of 5 runs out on the fifth attempt:

```text
HTTP/1.1 401 Unauthorized                (attempt 1)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 3

{"error":{"code":"invalid_credentials","message":"wrong email or password"}}

HTTP/1.1 401 Unauthorized                (attempt 2: Remaining 2, attempt 3: Remaining 1)

HTTP/1.1 401 Unauthorized                (attempt 4)
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"invalid_credentials","message":"wrong email or password"}}

HTTP/1.1 429 Too Many Requests           (attempt 5, and 6 is the same)
Retry-After: 12
X-Ratelimit-Limit: 5
X-Ratelimit-Remaining: 0

{"error":{"code":"rate_limited","message":"too many requests"}}
```

`PerMinute(5)` allows 5 requests at once, then the allowance comes back one per 12 seconds. That is why `Retry-After` is `12` (seconds).

**10. Health check**

```bash
curl -i localhost:8080/healthz
```

```text
HTTP/1.1 200 OK

{"database":"ok","redis":"ok"}
```

If PostgreSQL or Redis cannot be reached, the status is `503` and the broken part says `"down"`. The server also stops cleanly on `SIGTERM`:

```text
INFO shutting down
```

### What the output shows

- One error shape for every failure: `{"error": {"code", "message", "fields"?}}`. The client needs only one parser.
- `404` for missing data and `409` for a duplicate email come from domain errors, not from handlers.
- Redis stores the rate limit counters with the prefix `rate:` (the key `rate:shop:rl:login:::1`, because `curl` to `localhost` used IPv6). Cache keys live under `shop:product...`, and after a write the list version goes up (`shop:products:list:v4:...` becomes `v5`).
- By default GORM prints `record not found` as an error in the log for every `First` that finds nothing. That is a normal `404`, so `platform.go` silences the GORM logger and lets `ErrorHandler` log the real errors.

## What to change for production

- **Migrations, not `AutoMigrate`.** Manage the database schema with versioned migration files ([PostgreSQL: Tables](#postgresql--tabel), [GORM Connection](#gorm--koneksi)).
- **Secrets from a secret manager.** Do not write `APP_JWT_SECRET` or the database password in a file or in your shell history ([Env](#viper--env)).
- **Shorter tokens + refresh tokens, and a way to revoke.** The access token lasts 15 minutes and cannot be revoked before it expires. Add refresh tokens and a revoke list if you need them ([Refresh Token](#jwt--refresh-token), [Logout & Revoke](#jwt--logout-revoke)).
- **Reverse proxy and the client IP.** A per-IP rate limit is only right if `ClientIP()` is right. Fill `SetTrustedProxies` with your proxies ([Server](#gin--server), [Common Rate Limit Mistakes](#rate-limit--kesalahan-umum)).
- **TLS.** Serve over HTTPS, directly or behind a proxy ([Server](#gin--server)).
- **A more careful cache.** Consider cache stampede protection for data that is read very often ([Classic Caching Problems](#caching--masalah-klasik)).
- **Tests.** Add handler tests with `httptest` and a fake repository ([Testing](#gin--testing)).
- **Logs and monitoring.** Add request logs and metrics. This chapter leaves them out on purpose to stay short.
