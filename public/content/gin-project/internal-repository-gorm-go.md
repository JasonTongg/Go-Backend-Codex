**Kegunaan:** `ProductRepository` yang menyimpan produk di PostgreSQL lewat GORM. Inilah yang dipakai aplikasi.

| Method | Query GORM | Catatan |
|---|---|---|
| `List` | `Where("name ILIKE ?", ...).Order("id").Limit(limit).Find` | `ILIKE`: cari nama tanpa peduli huruf besar/kecil |
| `Get` | `First(&p, id)` | `gorm.ErrRecordNotFound` diubah menjadi `model.ErrNotFound` |
| `Create` | `Create(p)` | GORM mengisi `p.ID` dari database |
| `Update` | `Model(p).Select("name", "price").Updates(p)` | `RowsAffected == 0` berarti id itu tidak ada |
| `Delete` | `Delete(&model.Product{}, id)` | sama: 0 baris berarti `ErrNotFound` |

- `WithContext(ctx)` di setiap query: query ikut batal saat request batal atau batas waktu `Timeout` habis.
- Error GORM tidak keluar dari file ini. Semua "tidak ada" menjadi `model.ErrNotFound`, jadi service tidak perlu tahu soal GORM.
- `?` di `Where` diisi GORM sebagai parameter, jadi isi `q` dari client tidak bisa menjadi SQL injection.

Lihat [Koneksi](#gorm--koneksi) dan [Context, Scopes, Migrator & Hooks](#gorm--context-scopes-hooks).

**Di slide:** dibuat di langkah 9 ([API Toko Online: Dari Nol](#dari-nol--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"

	"toko/internal/model"
)

// gormRepo: ProductRepository yang menyimpan ke PostgreSQL lewat GORM
type gormRepo struct {
	db *gorm.DB
}

func NewGorm(db *gorm.DB) ProductRepository {
	return &gormRepo{db: db}
}

func (r *gormRepo) List(ctx context.Context, q string, limit int) ([]model.Product, error) {
	out := []model.Product{}
	// WithContext: query ikut batal kalau request-nya batal
	err := r.db.WithContext(ctx).
		Where("name ILIKE ?", "%"+q+"%").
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
	return r.db.WithContext(ctx).Create(p).Error // GORM mengisi p.ID dari database
}

func (r *gormRepo) Update(ctx context.Context, p *model.Product) error {
	res := r.db.WithContext(ctx).Model(p).Select("name", "price").Updates(p)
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
```
