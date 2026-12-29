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

```anim
{
  "title": "Cache-aside in ProductService: MISS, HIT, then a write",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database", "sub": "through `s.repo`"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "label": "`GET key`"},
    {"id": "miss", "from": "redis", "to": "svc", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "label": "`s.repo.Get`"},
    {"from": "db", "to": "svc", "label": "product", "dashed": true},
    {"id": "set", "from": "svc", "to": "redis", "label": "`SET` + TTL"},
    {"id": "get2", "from": "svc", "to": "redis", "label": "`GET key`"},
    {"id": "hit", "from": "redis", "to": "svc", "label": "HIT: product", "dashed": true},
    {"id": "upd", "from": "svc", "to": "db", "label": "`s.repo.Update`"},
    {"id": "del", "from": "svc", "to": "redis", "label": "`DEL` + `INCR`"}
  ],
  "steps": [
    {"nodes": ["svc"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "GET"}, "text": "`Get` checks Redis first, with the key `shop:product:<id>`."},
    {"nodes": ["svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "The key is not there yet, so it is a MISS. A Redis error also counts as a MISS."},
    {"nodes": ["db"], "edges": ["svc>db"], "token": {"edge": "svc>db", "label": "id"}, "text": "The service reads the product from the database through `s.repo.Get`."},
    {"nodes": ["svc"], "edges": ["db>svc"], "token": {"edge": "db>svc", "label": "product"}, "text": "The database returns the product."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "SET"}, "text": "The service stores the product in Redis with a TTL, then returns it with `hit = false`."},
    {"nodes": ["svc"], "edges": ["get2"], "token": {"edge": "get2", "label": "GET"}, "text": "The next request for the same product checks Redis again."},
    {"nodes": ["svc"], "edges": ["hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "This time the key is there (HIT), so the product is returned at once with `hit = true`, without the database."},
    {"nodes": ["db"], "edges": ["upd"], "token": {"edge": "upd", "label": "UPDATE"}, "text": "On `Update` (and on `Create` and `Delete`), the service changes the database first."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "After that succeeds, `invalidate` deletes that product's cache and bumps the list version with `INCR`."}
  ]
}
```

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
