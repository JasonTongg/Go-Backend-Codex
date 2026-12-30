**What it is for:** storing payments so a buyer's money is never taken twice: clicking "Pay" twice or retrying with the same `Idempotency-Key` gives one payment, and duplicate or late webhooks from the payment gateway don't break the status.

| Method | Used by | What it does |
|---|---|---|
| `FindByKey` | `PaymentService.Pay` (fast path) | the payment made earlier with this key, `found = false` if the key was never used |
| `CreateWithKey` | `PaymentService.Pay` | save the key and the payment in one transaction |
| `Confirm` | `PaymentService.HandleWebhook` | record the webhook result, only if the status change is allowed |

**`CreateWithKey`**, in order:

1. `INSERT` into `idempotency_keys` with `ON CONFLICT DO NOTHING` (`clause.OnConflict{DoNothing: true}`). The key is the `PRIMARY KEY`, so one key can be stored only once. If another transaction has just inserted the same key and has not finished, PostgreSQL makes this transaction **wait**.
2. `RowsAffected == 0`: the key already exists. The payment that belongs to it is fetched with `findByKey` and returned with `replayed = true`. No new payment.
3. A new key: the payment is saved, then the key row's `payment_id` is filled in. Since it is one transaction, a key without a payment, or a payment without a key, cannot exist.
4. The index `payments_one_active_per_booking` (migration `00010`) rejects a second `pending` or `succeeded` payment for the same booking, for example from another tab with another key. That error becomes `ErrPaymentExists` (409). The transaction rolls back, so the key is undone too and may be used again later.

- `findByKey` only looks for keys with `payment_id IS NOT NULL`, and takes a `*gorm.DB`, so it works outside a transaction (`FindByKey`) and inside one (`tx`). If the key exists but its payment is not found, the answer is `ErrKeyReused`.

**`Confirm`** follows the state machine:

- The payment row is locked with `FOR UPDATE`. Two webhooks for the same payment are handled one at a time, and the second sees the status the first one set.
- If `model.CanMovePayment` fails (a repeated `succeeded` → `succeeded`, or a `failed` arriving after `succeeded`): nothing changes, and the result is `"ignored"`. The handler still answers 200, so the payment gateway stops resending.
- For `succeeded`, the booking is locked with `FOR UPDATE` too. If the booking can still become `paid`, its status is changed. If not (already `expired` or `cancelled`, and its seats may belong to someone else by now), the payment is marked `refund_needed`: the money must be returned, and the booking is left alone.

```anim
{
  "title": "CreateWithKey for two requests with the same key",
  "layout": "sequence",
  "nodes": [
    {"id": "r1", "label": "request 1"},
    {"id": "db", "label": "PostgreSQL"},
    {"id": "r2", "label": "request 2"}
  ],
  "edges": [
    {"from": "r1", "to": "db", "id": "k1", "label": "INSERT key"},
    {"from": "r2", "to": "db", "id": "k2", "label": "INSERT key: wait"},
    {"from": "r1", "to": "db", "id": "p1", "label": "payment, COMMIT"},
    {"from": "db", "to": "r2", "id": "zero", "label": "0 rows", "dashed": true},
    {"from": "r2", "to": "db", "id": "find", "label": "findByKey"},
    {"from": "db", "to": "r2", "id": "same", "label": "same payment", "dashed": true}
  ],
  "steps": [
    {"nodes": ["r1", "db"], "edges": ["k1"], "token": {"edge": "k1", "label": "key"}, "text": "Request 1 opens a transaction and runs `INSERT ... ON CONFLICT DO NOTHING`. The key goes in (1 row)."},
    {"nodes": ["r2", "db"], "edges": ["k2"], "token": {"edge": "k2", "label": "key"}, "text": "Request 2 inserts the same key. The key is a PRIMARY KEY and request 1's row is not committed yet, so PostgreSQL makes request 2 wait."},
    {"nodes": ["r1", "db"], "edges": ["p1"], "token": {"edge": "p1", "label": "Rp"}, "text": "Request 1 saves the payment, fills in `payment_id` on the key row, then commits."},
    {"nodes": ["db", "r2"], "edges": ["zero"], "token": {"edge": "zero", "label": "0"}, "text": "Request 2 goes on: the key already exists, so its `INSERT` stores nothing (`RowsAffected == 0`)."},
    {"nodes": ["r2", "db"], "edges": ["find", "same"], "token": {"edge": "same", "label": "Rp"}, "text": "Request 2 reads the key's payment with `findByKey` and returns it with `replayed = true`. There is no second payment."}
  ]
}
```

Real result from the slides, step 17: two clicks at the same time with the key `7f3a9c1e-klik` both get `{"id":4,"booking_id":3,"amount":150000,"status":"succeeded",...}` with status 201, and the `payments` table holds only one row (id 4). In step 17 the payment was still simulated, so it is `succeeded` right away. Step 22, webhooks for payment 9 (through `cmd/fakepay`):

| Webhook | Answer |
|---|---|
| `{"payment_id":9,"status":"succeeded"}` | 200 `{"result":"updated","payment":{"id":9,...,"status":"succeeded",...}}` |
| `{"payment_id":9,"status":"succeeded"}` (repeated) | 200 `{"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}` |
| `{"payment_id":9,"status":"failed"}` (late) | 200 `{"result":"ignored","payment":{"id":9,...,"status":"succeeded",...}}` |

See also [Insert, Update, Delete & Upsert](#postgresql--crud) (for `ON CONFLICT`) and [Transactions, MVCC & Locking](#postgresql--transaction-lock).

**In the slides:** created in step 16 (only `Create`), `FindByKey` and `CreateWithKey` in step 17 (back then it also set the booking to `paid`), a simple `Confirm` in step 18 (setting `paid` moved here, waiting for the webhook), `Confirm` with the state machine, `FOR UPDATE`, and `refund_needed` in step 21, then `ErrPaymentExists` in step 23 ([Ticket Booking API: From Zero](#booking--slides)).

```go
package repository

import (
	"context"
	"errors"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// PaymentRepository: stores payments
type PaymentRepository interface {
	// FindByKey: the payment created earlier with this key; found = false if the key was never used
	FindByKey(ctx context.Context, key string) (p model.Payment, found bool, err error)
	// CreateWithKey saves the key and the payment in one transaction.
	// If another request with the same key got there first, its payment is returned (replayed = true).
	CreateWithKey(ctx context.Context, key string, p *model.Payment) (replayed bool, err error)
	// Confirm records the result from the webhook, only if the status change is allowed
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
		// If another transaction just inserted the same key, PostgreSQL waits until that transaction finishes.
		res := tx.Clauses(clause.OnConflict{DoNothing: true}).
			Create(&model.IdempotencyKey{Key: key, BookingID: p.BookingID})
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 { // key already exists: return the payment that request created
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
		// 2. save the payment, then record which key this payment belongs to.
		// Index payments_one_active_per_booking rejects a second active payment for the same booking.
		err := tx.Create(p).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrPaymentExists // ROLLBACK: this key is undone too, so it can be used again
		}
		if err != nil {
			return err
		}
		return tx.Model(&model.IdempotencyKey{Key: key}).Update("payment_id", p.ID).Error
	})
	return replayed, err
}

// Confirm follows the state machine. The payment and booking rows are locked (FOR UPDATE),
// so two webhooks for the same payment are processed one at a time.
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
		// repeated webhook, or one that arrives after a final status: changes nothing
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
				status = model.PaymentRefundNeeded // booking already expired/cancelled: its seats may already belong to someone else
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
