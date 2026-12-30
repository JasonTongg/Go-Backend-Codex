package repository

import (
	"context"
	"errors"
	"slices"
	"time"

	"gorm.io/gorm"
	"gorm.io/gorm/clause"

	"booking/internal/model"
)

// BookingRepository: menyimpan pesanan tiket
type BookingRepository interface {
	// Book memesan beberapa kursi sekaligus: semuanya berhasil, atau tidak ada yang tersimpan
	// b sudah berisi EventID, Status, dan ExpiresAt; Quantity dan ID diisi di sini
	Book(ctx context.Context, b *model.Booking, seats []int) error
	Get(ctx context.Context, id int64) (model.Booking, error)
	// ListByUser: semua booking milik satu user, yang terbaru dulu
	ListByUser(ctx context.Context, userID int64) ([]model.Booking, error)
	// Cancel membatalkan booking pending dan melepas kursinya
	Cancel(ctx context.Context, id int64) (model.Booking, error)
	// ExpireDue melepas kursi dari booking pending yang sudah lewat expires_at; hasilnya booking yang dilepas
	ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error)
	// TakenSeats: nomor kursi yang sudah dipesan di satu event
	TakenSeats(ctx context.Context, eventID int64) ([]int, error)
}

// BookingGorm menyimpan booking di PostgreSQL
type BookingGorm struct {
	db *gorm.DB
}

func NewBookingGorm(db *gorm.DB) *BookingGorm {
	return &BookingGorm{db: db}
}

func (r *BookingGorm) Book(ctx context.Context, b *model.Booking, seats []int) error {
	eventID, n := b.EventID, len(seats)
	return r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		// 1. ambil n tiket, hanya kalau masih cukup dan nomor kursi terbesar tidak melebihi quota
		res := tx.Model(&model.Event{}).
			Where("id = ? AND sold + ? <= quota AND ? <= quota", eventID, n, slices.Max(seats)).
			Update("sold", gorm.Expr("sold + ?", n))
		if res.Error != nil {
			return res.Error
		}
		if res.RowsAffected == 0 {
			return r.whyNot(tx, eventID, slices.Max(seats))
		}
		// 2. simpan booking
		b.Quantity = n
		if err := tx.Create(b).Error; err != nil {
			return err
		}
		// 3. simpan semua kursi dalam satu INSERT; satu saja yang sudah dipesan = semuanya batal
		rows := make([]model.Seat, n)
		for i, no := range seats {
			rows[i] = model.Seat{EventID: eventID, SeatNo: no, BookingID: b.ID}
		}
		err := tx.Create(&rows).Error
		if errors.Is(err, gorm.ErrDuplicatedKey) {
			return model.ErrSeatTaken // ROLLBACK: tidak ada kursi, booking, atau sold yang tersimpan
		}
		b.Seats = seats
		return err
	})
}

// whyNot: kenapa UPDATE tidak mengubah baris apa pun?
func (r *BookingGorm) whyNot(tx *gorm.DB, eventID int64, seat int) error {
	var e model.Event
	err := tx.First(&e, eventID).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return model.ErrNotFound
	}
	if err != nil {
		return err
	}
	if seat > e.Quota {
		return model.ErrInvalidSeat
	}
	return model.ErrSoldOut
}

// Get: satu booking beserta nomor kursinya
func (r *BookingGorm) Get(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).First(&b, id).Error
	if errors.Is(err, gorm.ErrRecordNotFound) {
		return b, model.ErrNotFound
	}
	if err != nil {
		return b, err
	}
	err = r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("booking_id = ?", id).Order("seat_no").Pluck("seat_no", &b.Seats).Error
	return b, err
}

func (r *BookingGorm) ListByUser(ctx context.Context, userID int64) ([]model.Booking, error) {
	list := []model.Booking{}
	if err := r.db.WithContext(ctx).Where("user_id = ?", userID).Order("id DESC").Find(&list).Error; err != nil {
		return nil, err
	}
	// semua kursi dalam satu query (bukan satu query per booking)
	var seats []model.Seat
	ids := make([]int64, len(list))
	for i, b := range list {
		ids[i] = b.ID
	}
	if err := r.db.WithContext(ctx).Where("booking_id IN ?", ids).Order("seat_no").Find(&seats).Error; err != nil {
		return nil, err
	}
	for i := range list {
		list[i].Seats = []int{}
		for _, s := range seats {
			if s.BookingID == list[i].ID {
				list[i].Seats = append(list[i].Seats, s.SeatNo)
			}
		}
	}
	return list, nil
}

func (r *BookingGorm) TakenSeats(ctx context.Context, eventID int64) ([]int, error) {
	seats := []int{}
	err := r.db.WithContext(ctx).Model(&model.Seat{}).
		Where("event_id = ?", eventID).Order("seat_no").Pluck("seat_no", &seats).Error
	return seats, err
}

// ExpireDue mengambil paling banyak 100 booking yang lewat waktu, lalu melepasnya, dalam satu transaksi.
// FOR UPDATE SKIP LOCKED: baris yang sedang dikunci worker lain dilewati, jadi dua worker
// tidak pernah memproses booking yang sama, dan tidak saling menunggu.
func (r *BookingGorm) ExpireDue(ctx context.Context, now time.Time) ([]model.Booking, error) {
	var due []model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE", Options: "SKIP LOCKED"}).
			Where("status = ? AND expires_at < ?", model.StatusPending, now).
			Order("event_id, id"). // event dikunci urut dari id kecil: dua worker tidak saling deadlock
			Limit(100).Find(&due).Error
		if err != nil {
			return err
		}
		for _, b := range due {
			if err := release(tx, b, model.StatusExpired); err != nil {
				return err
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return due, nil
}

// Cancel: kunci booking, cek state machine, lalu lepas kursinya
func (r *BookingGorm) Cancel(ctx context.Context, id int64) (model.Booking, error) {
	var b model.Booking
	err := r.db.WithContext(ctx).Transaction(func(tx *gorm.DB) error {
		err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&b, id).Error
		if errors.Is(err, gorm.ErrRecordNotFound) {
			return model.ErrNotFound
		}
		if err != nil {
			return err
		}
		if !model.CanMove(b.Status, model.StatusCancelled) { // misalnya sudah paid atau expired
			return model.ErrInvalidTransition
		}
		return release(tx, b, model.StatusCancelled)
	})
	if err == nil {
		b.Status, b.Seats = model.StatusCancelled, []int{}
	}
	return b, err
}

// release: kembalikan tiket, hapus kursi, lalu ganti status (expired atau cancelled).
// Urutannya sama dengan Book: baris event dulu, baru kursi, supaya tidak deadlock.
func release(tx *gorm.DB, b model.Booking, status string) error {
	err := tx.Model(&model.Event{}).Where("id = ?", b.EventID).
		Update("sold", gorm.Expr("sold - ?", b.Quantity)).Error
	if err != nil {
		return err
	}
	if err := tx.Where("booking_id = ?", b.ID).Delete(&model.Seat{}).Error; err != nil {
		return err
	}
	return tx.Model(&b).Update("status", status).Error
}
