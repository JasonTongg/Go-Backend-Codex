package service

import (
	"context"

	"booking/internal/model"
	"booking/internal/repository"
)

// WaitlistService: aturan daftar tunggu
type WaitlistService struct {
	waitlist repository.WaitlistRepository
}

func NewWaitlistService(waitlist repository.WaitlistRepository) *WaitlistService {
	return &WaitlistService{waitlist: waitlist}
}

// Join: userID masuk daftar tunggu eventID. Hasilnya membawa urutannya (Position).
func (s *WaitlistService) Join(ctx context.Context, userID, eventID int64) (model.WaitlistEntry, error) {
	w := model.WaitlistEntry{EventID: eventID, UserID: userID}
	if err := s.waitlist.Join(ctx, &w); err != nil {
		return model.WaitlistEntry{}, err
	}
	return w, nil
}
