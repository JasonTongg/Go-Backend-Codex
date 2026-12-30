package service

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"math/rand/v2"
	"mime/multipart"
	"path"
	"strings"
	"time"

	"github.com/redis/go-redis/v9"
	"golang.org/x/sync/singleflight"

	"toko/internal/config"
	"toko/internal/logging"
	"toko/internal/model"
	"toko/internal/repository"
)

// ProductService: aturan bisnis produk. Tidak tahu apa-apa soal HTTP atau Gin.
type ProductService struct {
	repo    repository.ProductRepository
	cache   *redis.Client
	cfg     config.CacheConfig
	group   singleflight.Group // menggabungkan MISS yang bersamaan untuk key yang sama
	uploads *UploadService     // menyimpan gambar produk
}

func NewProductService(repo repository.ProductRepository, cache *redis.Client, cfg config.CacheConfig, uploads *UploadService) *ProductService {
	return &ProductService{repo: repo, cache: cache, cfg: cfg, uploads: uploads}
}

// notFound: isi cache untuk produk yang tidak ada
const notFound = "-"

// cacheKey: awalan aplikasi + versi bentuk data. Kalau struct Product berubah,
// naikkan v1 menjadi v2, supaya isi cache yang lama tidak dibaca lagi.
// v2: Product sekarang punya image_url.
func cacheKey(id int64) string {
	return fmt.Sprintf("toko:product:v2:%d", id)
}

// ttl: TTL dari config ditambah acak sampai 10%, supaya key yang dibuat
// bersamaan tidak kedaluwarsa pada detik yang sama.
func (s *ProductService) ttl() time.Duration {
	return s.cfg.TTL + rand.N(s.cfg.TTL/10)
}

func (s *ProductService) List(ctx context.Context, q model.ListQuery) ([]model.Product, error) {
	return s.repo.List(ctx, q.Q, q.AfterID, q.Limit)
}

// Get memakai pola cache-aside: cek Redis dulu, kalau tidak ada baru ke database.
// hit bernilai true kalau data datang dari Redis.
func (s *ProductService) Get(ctx context.Context, id int64) (model.Product, bool, error) {
	key := cacheKey(id)
	b, err := s.cache.Get(ctx, key).Bytes()
	if err == nil {
		if string(b) == notFound { // sudah pernah dicari, dan memang tidak ada
			return model.Product{}, true, model.ErrNotFound
		}
		var p model.Product
		if json.Unmarshal(b, &p) == nil {
			return p, true, nil
		}
	} else if !errors.Is(err, redis.Nil) { // redis.Nil = key belum ada, itu normal
		// Redis bermasalah: catat, lalu tetap layani dari database
		logging.From(ctx).Warn("cache get failed", "key", key, "error", err)
	}

	// MISS: request lain untuk id yang sama ikut menunggu SATU query ini saja
	ch := s.group.DoChan(key, func() (any, error) {
		// WithoutCancel: kalau request pertama batal, yang ikut menunggu tetap dapat hasil
		return s.load(context.WithoutCancel(ctx), key, id)
	})
	select {
	case res := <-ch:
		if res.Err != nil {
			return model.Product{}, false, res.Err
		}
		return res.Val.(model.Product), false, nil
	case <-ctx.Done(): // request ini sendiri batal atau waktunya habis
		return model.Product{}, false, ctx.Err()
	}
}

// load mengambil dari database lalu menyimpannya ke Redis.
// Lewat singleflight, load hanya jalan sekali untuk banyak request yang bersamaan.
func (s *ProductService) load(ctx context.Context, key string, id int64) (model.Product, error) {
	p, err := s.repo.Get(ctx, id)
	if errors.Is(err, model.ErrNotFound) {
		// simpan tanda "tidak ada" sebentar, supaya id yang sama tidak terus ke database
		s.save(ctx, key, notFound, s.cfg.NegativeTTL)
		return model.Product{}, err
	}
	if err != nil {
		return model.Product{}, err
	}
	if b, err := json.Marshal(p); err == nil {
		s.save(ctx, key, b, s.ttl())
	}
	return p, nil
}

// save menyimpan ke Redis. Kalau gagal, cukup dicatat: cache hanya mempercepat.
func (s *ProductService) save(ctx context.Context, key string, value any, ttl time.Duration) {
	if err := s.cache.Set(ctx, key, value, ttl).Err(); err != nil {
		logging.From(ctx).Warn("cache set failed", "key", key, "error", err)
	}
}

// forget menghapus cache supaya GET berikutnya membaca data terbaru
func (s *ProductService) forget(ctx context.Context, id int64) {
	if err := s.cache.Del(ctx, cacheKey(id)).Err(); err != nil {
		logging.From(ctx).Warn("cache delete failed", "id", id, "error", err)
	}
}

func (s *ProductService) Create(ctx context.Context, in model.ProductInput) (model.Product, error) {
	p := model.Product{Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Create(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, p.ID) // hapus tanda "tidak ada" untuk id ini, kalau pernah dicari
	return p, nil
}

func (s *ProductService) Update(ctx context.Context, id int64, in model.ProductInput) (model.Product, error) {
	p := model.Product{ID: id, Name: strings.TrimSpace(in.Name), Price: in.Price}
	if err := s.repo.Update(ctx, &p); err != nil {
		return model.Product{}, err
	}
	s.forget(ctx, id)
	return p, nil
}

func (s *ProductService) Delete(ctx context.Context, id int64) error {
	if err := s.repo.Delete(ctx, id); err != nil {
		return err
	}
	s.forget(ctx, id)
	return nil
}

// SetImage menyimpan gambar baru lalu memasangnya ke produk. Gambar lama dihapus.
func (s *ProductService) SetImage(ctx context.Context, id int64, file *multipart.FileHeader) (model.Product, error) {
	// cek produknya dulu, sebelum ada file yang disimpan
	old, err := s.repo.Get(ctx, id)
	if err != nil {
		return model.Product{}, err
	}
	names, err := s.uploads.Save([]*multipart.FileHeader{file}) // pemeriksaan sama seperti POST /images
	if err != nil {
		return model.Product{}, err
	}
	p, err := s.repo.UpdateImage(ctx, id, "/uploads/"+names[0])
	if err != nil {
		s.uploads.Remove(names) // database gagal: file baru tidak terpakai, buang
		return model.Product{}, err
	}
	if old.ImageURL != "" {
		s.uploads.Remove([]string{path.Base(old.ImageURL)}) // gambar lama tidak dipakai lagi
	}
	s.forget(ctx, id)
	return p, nil
}
