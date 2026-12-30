**Kegunaan:** menyimpan pembayaran supaya uang pembeli tidak pernah ditarik dua kali: klik "Bayar" dua kali atau retry dengan `Idempotency-Key` yang sama menghasilkan satu pembayaran, dan webhook dari payment gateway yang dobel atau terlambat tidak merusak status.

| Method | Dipakai oleh | Yang dilakukan |
|---|---|---|
| `FindByKey` | `PaymentService.Pay` (jalan cepat) | pembayaran yang dulu dibuat dengan key ini, `found = false` kalau key belum pernah dipakai |
| `CreateWithKey` | `PaymentService.Pay` | simpan key dan pembayaran dalam satu transaksi |
| `Confirm` | `PaymentService.HandleWebhook` | catat hasil webhook, hanya kalau perpindahan statusnya boleh |

**`CreateWithKey`**, urutannya:

1. `INSERT` ke `idempotency_keys` dengan `ON CONFLICT DO NOTHING` (`clause.OnConflict{DoNothing: true}`). Key adalah `PRIMARY KEY`, jadi satu key hanya bisa tersimpan sekali. Kalau transaksi lain baru saja memasukkan key yang sama dan belum selesai, PostgreSQL membuat transaksi ini **menunggu**.
2. `RowsAffected == 0`: key sudah ada. Pembayaran milik key itu diambil dengan `findByKey` dan dikembalikan dengan `replayed = true`. Tidak ada pembayaran baru.
3. Key baru: pembayaran disimpan, lalu `payment_id` di baris key diisi. Karena satu transaksi, tidak mungkin ada key tanpa pembayaran, atau pembayaran tanpa key.
4. Index `payments_one_active_per_booking` (migration `00010`) menolak pembayaran `pending` atau `succeeded` kedua untuk booking yang sama, misalnya dari tab lain dengan key lain. Error itu menjadi `ErrPaymentExists` (409). Transaksinya ROLLBACK, jadi key tadi ikut batal dan boleh dipakai lagi nanti.

- `findByKey` hanya mencari key yang `payment_id IS NOT NULL`, dan menerima `*gorm.DB`, jadi bisa dipakai di luar transaksi (`FindByKey`) maupun di dalamnya (`tx`). Kalau key ada tapi pembayarannya tidak ditemukan, jawabannya `ErrKeyReused`.

**`Confirm`** mengikuti state machine:

- Baris pembayaran dikunci `FOR UPDATE`. Dua webhook untuk pembayaran yang sama diproses satu per satu, dan yang kedua melihat status yang sudah diubah yang pertama.
- `model.CanMovePayment` gagal (webhook ulangan `succeeded` → `succeeded`, atau `failed` yang datang setelah `succeeded`): tidak ada yang diubah, hasilnya `"ignored"`. Handler tetap menjawab 200, supaya payment gateway berhenti mengirim ulang.
- Untuk `succeeded`, booking ikut dikunci `FOR UPDATE`. Kalau booking masih bisa menjadi `paid`, statusnya diubah. Kalau tidak (sudah `expired` atau `cancelled`, dan kursinya mungkin sudah milik orang lain), pembayarannya ditandai `refund_needed`: uangnya harus dikembalikan, dan booking tidak disentuh.

```anim
{
  "title": "CreateWithKey untuk dua request dengan key yang sama",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "r2", "label": "request 2"}
  ],
  "edges": [
    {"from": "r1", "to": "db", "id": "k1", "label": "INSERT key"},
    {"from": "r2", "to": "db", "id": "k2", "label": "INSERT key: tunggu"},
    {"from": "r1", "to": "db", "id": "p1", "label": "payment, COMMIT"},
    {"from": "db", "to": "r2", "id": "zero", "label": "0 baris", "dashed": true},
    {"from": "r2", "to": "db", "id": "find", "label": "findByKey"},
    {"from": "db", "to": "r2", "id": "same", "label": "payment yang sama", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1", "db"], "edges": ["k1"], "token": {"edge": "k1", "label": "key"}, "text": "Request 1 membuka transaksi dan menjalankan `INSERT ... ON CONFLICT DO NOTHING`. Key berhasil masuk (1 baris)."},
    {"nodes": ["r2", "db"], "edges": ["k2"], "token": {"edge": "k2", "label": "key"}, "text": "Request 2 memasukkan key yang sama. Key adalah PRIMARY KEY dan baris milik request 1 belum COMMIT, jadi PostgreSQL menyuruh request 2 menunggu."},
    {"nodes": ["r1", "db"], "edges": ["p1"], "token": {"edge": "p1", "label": "Rp"}, "text": "Request 1 menyimpan pembayaran, mengisi `payment_id` di baris key, lalu COMMIT."},
    {"nodes": ["db", "r2"], "edges": ["zero"], "token": {"edge": "zero", "label": "0"}, "text": "Request 2 lanjut: key sudah ada, jadi `INSERT`-nya tidak menyimpan apa pun (`RowsAffected == 0`)."},
    {"nodes": ["r2", "db"], "edges": ["find", "same"], "token": {"edge": "same", "label": "Rp"}, "text": "Request 2 membaca pembayaran milik key itu dengan `findByKey` dan mengembalikannya dengan `replayed = true`. Tidak ada pembayaran kedua."}
  ]
}
```

Hasil asli di slide langkah 17: dua klik bersamaan dengan key `7f3a9c1e-klik` sama-sama mendapat `{"id":4,"booking_id":3,"amount":150000,"status":"succeeded",...}` dengan status 201, dan tabel `payments` hanya berisi satu baris (id 4). Di langkah 17 pembayaran masih simulasi, jadi langsung `succeeded`. Langkah 22, webhook untuk pembayaran 9 (lewat `cmd/fakepay`):

| Webhook | Jawaban |
|---|---|
| `{"payment_id":9,"status":"succeeded"}` | 200 `{"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}` |
| `{"payment_id":9,"status":"succeeded"}` (ulangan) | 200 `{"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}` |
| `{"payment_id":9,"status":"failed"}` (terlambat) | 200 `{"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}` |

Lihat juga [Insert, Update, Delete & Upsert](#postgresql--crud) (untuk `ON CONFLICT`) dan [Transaction, MVCC & Locking](#postgresql--transaction-lock).

**Di slide:** dibuat di langkah 16 (hanya `Create`), `FindByKey` dan `CreateWithKey` di langkah 17 (saat itu sekaligus mengubah booking menjadi `paid`), `Confirm` versi sederhana di langkah 18 (status `paid` pindah ke sini, menunggu webhook), `Confirm` dengan state machine, `FOR UPDATE`, dan `refund_needed` di langkah 21, lalu `ErrPaymentExists` di langkah 23 ([API Booking Tiket: Dari Nol](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// PaymentRepository: menyimpan pembayaran
type PaymentRepository interface {
	// FindByKey: pembayaran yang dulu dibuat dengan key ini; found = false kalau key belum pernah dipakai
	FindByKey(ctx context.Context, key string) (p model.Payment, found bool, err error)
	// CreateWithKey menyimpan key dan pembayaran dalam satu transaksi.
	// Kalau request lain dengan key yang sama lebih dulu, pembayarannya yang dikembalikan (replayed = true).
	CreateWithKey(ctx context.Context, key string, p *model.Payment) (replayed bool, err error)
	// Confirm mencatat hasil dari webhook, hanya kalau perpindahan statusnya boleh
	Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error)
}

type PaymentGorm struct {
	db *gorm.DB
}

func NewPaymentGorm(db *gorm.DB) *PaymentGorm {
	return &PaymentGorm{db: db}
}

func (r *PaymentGorm) FindByKey(ctx context.Context, key string) (model.Payment, bool, error) {
	return findByKey(r.db.WithContext(ctx), key)
}

func findByKey(db *gorm.DB, key string) (model.Payment, bool, error) {
	var k model.IdempotencyKey
	err := db.Where("key = ? AND payment_id IS NOT NULL", key).First(&k).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.Payment{}, false, nil
	}
	if err != nil {
		return model.Payment{}, false, err
	}
	var p model.Payment
	err = db.First(&p, *k.PaymentID).Error
	return p, err == nil, err
}

func (r *PaymentGorm) CreateWithKey(ctx context.Context, key string, p *model.Payment) (bool, error) {
	replayed := false
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. INSERT key ... ON CONFLICT DO NOTHING.
		//    Kalau transaksi lain baru saja memasukkan key yang sama, PostgreSQL menunggu sampai transaksi itu selesai.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key sudah ada: kembalikan pembayaran yang dibuat request itu
			old, found, err := findByKey(tx, key)
			if err != nil {
				return err
			}
			if !found {
				return model.ErrKeyReused
			}
			*p, replayed = old, true
			return nil
		}
		// 2. simpan pembayaran, lalu catat di key mana pembayaran ini.
		//    Index payments_one_active_per_booking menolak pembayaran aktif kedua untuk booking yang sama.
		err := tx.Create(p).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrPaymentExists // ROLLBACK: key ini juga batal, jadi boleh dipakai lagi
		}
		if err != nil {
			return err
		}
		return tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error
	})
	return replayed, err
}

// Confirm mengikuti state machine. Baris pembayaran dan booking dikunci (FOR UPDATE),
// jadi dua webhook untuk pembayaran yang sama diproses satu per satu.
func (r *PaymentGorm) Confirm(ctx context.Context, paymentID int64, status string) (model.WebhookResult, error) {
	var out model.WebhookResult
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		p := &out.Payment
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(p, paymentID).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		// webhook ulangan, atau datang setelah status akhir: tidak mengubah apa pun
		if !model.CanMovePayment(p.Status, status) {
			out.Result = "ignored"
			return nil
		}
		if status == model.PaymentSucceeded {
			var b model.Booking
			if err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, p.BookingID).Error; err != nil {
				return err
			}
			if !model.CanMove(b.Status, model.StatusPaid) {
				status = model.PaymentRefundNeeded // booking sudah expired/cancelled: kursinya mungkin sudah milik orang lain
			} else if err := tx.Model(&b).Update("status", model.StatusPaid).Error; err != nil {
				return err
			}
		}
		out.Result = "updated"
		return tx.Model(p).Update("status", status).Error
	})
	return out, err
}
```
