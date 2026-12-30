**Kegunaan:** `ProductRepository` yang menyimpan produk di PostgreSQL lewat GORM. Inilah yang dipakai aplikasi.

| Method | Query GORM | Catatan |
|---|---|---|
| `List` | `Where("name ILIKE ?", ...).Where("id > ?", afterID).Order("id").Limit(limit).Find` | `ILIKE`: cari nama tanpa peduli huruf besar/kecil. `id > afterID`: halaman berikutnya mulai setelah id terakhir yang sudah dilihat |
| `Get` | `First(&p, id)` | `gorm.ErrRecordNotFound` diubah menjadi `model.ErrNotFound` |
| `Create` | `Clauses(clause.Returning{}).Create(p)` | `RETURNING`: `id`, `created_at`, dan `updated_at` dari database langsung diisi ke `p` |
| `Update` | `Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)` | `updated_at` ikut diubah. `RowsAffected == 0` berarti id itu tidak ada |
| `Delete` | `Delete(&model.Product{}, id)` | sama: 0 baris berarti `ErrNotFound` |
| `UpdateImage` | `Model(&p).Clauses(clause.Returning{}).Update("image_url", url)` | hanya kolom gambar, lalu `p` berisi baris terbaru |

- Kenapa `id > afterID`, bukan `OFFSET`: offset menghitung posisi baris, jadi bergeser saat ada baris yang dihapus. Hasil asli dengan 3 produk per halaman: setelah produk 2 dihapus, `OFFSET 3` memberi 5, 6, 7 (produk 4 terlewat), sedangkan `id > 3` memberi 4, 5, 6.
- `WithContext(ctx)` di setiap query: query ikut batal saat request batal atau batas waktu `Timeout` habis.
- Error GORM tidak keluar dari file ini. Semua "tidak ada" menjadi `model.ErrNotFound`, jadi service tidak perlu tahu soal GORM.
- `?` di `Where` diisi GORM sebagai parameter, jadi isi `q` dari client tidak bisa menjadi SQL injection.

Lihat [Koneksi](#gorm--koneksi), [Clause](#gorm--clause), dan [Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks).

**Di slide:** dibuat di langkah 9, `RETURNING` untuk `created_at` dan `updated_at` di langkah 11, `afterID` di langkah 13, `UpdateImage` di langkah 42 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"toko/internal/model"
)

// gormRepo: ProductRepository yang menyimpan ke PostgreSQL lewat GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, afterID int64, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: query ikut batal kalau request-nya batal
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
		Where("id > ?", afterID). // keyset: lanjut setelah id terakhir yang sudah dilihat
		Order("id").
		Limit(limit).
		Find(&out).Error
	return out, err
}

func (r *gormRepo) Get(ctx context.Context, id int64) (model.Product, error) {
	var p model.Product
	err := r.db.WithContext(ctx).First(&p, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Product{}, model.ErrNotFound // error GORM diterjemahkan ke error kita
	}
	return p, err
}

func (r *gormRepo) Create(ctx context.Context, p *model.Product) error {
	// RETURNING: p diisi lagi dari database (id, created_at, updated_at)
	return r.db.WithContext(ctx).Clauses(clause.Returning{}).Create(p).Error
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	// updated_at ikut diubah GORM; RETURNING mengisi p dengan isi baris terbaru
	res := r.db.WithContext(ctx).Model(p).Clauses(clause.Returning{}).Select("name", "price").Updates(p)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 { // tidak ada baris dengan id itu
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) Delete(ctx context.Context, id int64) error {
	res := r.db.WithContext(ctx).Delete(&model.Product{}, id)
	if res.Error != nil {
		return res.Error
	}
	if res.RowsAffected == 0 {
		return model.ErrNotFound
	}
	return nil
}

func (r *gormRepo) UpdateImage(ctx context.Context, id int64, url string) (model.Product, error) {
	p := model.Product{ID: id}
	// hanya kolom image_url (dan updated_at); RETURNING mengisi p dengan isi baris terbaru
	res := r.db.WithContext(ctx).Model(&p).Clauses(clause.Returning{}).Update("image_url", url)
	if res.Error != nil {
		return model.Product{}, res.Error
	}
	if res.RowsAffected == 0 {
		return model.Product{}, model.ErrNotFound
	}
	return p, nil
}
```
