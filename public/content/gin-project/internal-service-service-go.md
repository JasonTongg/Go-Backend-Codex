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

```anim
{
  "title": "Cache-aside di ProductService: MISS, HIT, lalu tulis",
  "layout": "sequence",
  "nodes": [
    {"id": "svc", "label": "service"},
    {"id": "redis", "label": "Redis"},
    {"id": "db", "label": "database", "sub": "lewat `s.repo`"}
  ],
  "edges": [
    {"from": "svc", "to": "redis", "label": "`GET key`"},
    {"id": "miss", "from": "redis", "to": "svc", "label": "MISS", "dashed": true},
    {"from": "svc", "to": "db", "label": "`s.repo.Get`"},
    {"from": "db", "to": "svc", "label": "produk", "dashed": true},
    {"id": "set", "from": "svc", "to": "redis", "label": "`SET` + TTL"},
    {"id": "get2", "from": "svc", "to": "redis", "label": "`GET key`"},
    {"id": "hit", "from": "redis", "to": "svc", "label": "HIT: produk", "dashed": true},
    {"id": "upd", "from": "svc", "to": "db", "label": "`s.repo.Update`"},
    {"id": "del", "from": "svc", "to": "redis", "label": "`DEL` + `INCR`"}
  ],
  "steps": [
    {"nodes": ["svc"], "edges": ["svc>redis"], "token": {"edge": "svc>redis", "label": "GET"}, "text": "`Get` mengecek Redis dulu dengan key `shop:product:<id>`."},
    {"nodes": ["svc"], "edges": ["miss"], "token": {"edge": "miss", "label": "MISS"}, "text": "Key belum ada, jadi MISS. Error Redis juga dianggap MISS."},
    {"nodes": ["db"], "edges": ["svc>db"], "token": {"edge": "svc>db", "label": "id"}, "text": "Service membaca produk dari database lewat `s.repo.Get`."},
    {"nodes": ["svc"], "edges": ["db>svc"], "token": {"edge": "db>svc", "label": "produk"}, "text": "Database mengembalikan produknya."},
    {"nodes": ["redis"], "edges": ["set"], "token": {"edge": "set", "label": "SET"}, "text": "Service menyimpan produk ke Redis dengan TTL, lalu mengembalikannya dengan `hit = false`."},
    {"nodes": ["svc"], "edges": ["get2"], "token": {"edge": "get2", "label": "GET"}, "text": "Request berikutnya untuk produk yang sama mengecek Redis lagi."},
    {"nodes": ["svc"], "edges": ["hit"], "token": {"edge": "hit", "label": "HIT"}, "text": "Kali ini key ada (HIT), jadi produk langsung dikembalikan dengan `hit = true`, tanpa database."},
    {"nodes": ["db"], "edges": ["upd"], "token": {"edge": "upd", "label": "UPDATE"}, "text": "Saat `Update` (juga `Create` dan `Delete`), service mengubah database dulu."},
    {"nodes": ["redis"], "edges": ["del"], "token": {"edge": "del", "label": "DEL"}, "text": "Setelah berhasil, `invalidate` menghapus cache produk itu dan menaikkan versi daftar dengan `INCR`."}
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
