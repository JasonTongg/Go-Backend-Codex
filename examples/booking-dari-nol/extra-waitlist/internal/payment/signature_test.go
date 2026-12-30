package payment

import (
	"errors"
	"strconv"
	"testing"
	"time"

	"booking/internal/model"
)

func TestVerify(t *testing.T) {
	const secret = "rahasia-untuk-tes-saja-panjang-sekali"
	now := time.Unix(1_800_000_000, 0)
	ts := strconv.FormatInt(now.Unix(), 10)
	body := []byte(`{"payment_id":1,"status":"succeeded"}`)
	good := Sign(secret, ts, body)

	tests := []struct {
		name      string
		secret    string
		timestamp string
		signature string
		body      []byte
		wantErr   bool
	}{
		{"valid", secret, ts, good, body, false},
		{"wrong secret", "rahasia-lain", ts, good, body, true},
		{"body changed", secret, ts, good, []byte(`{"payment_id":2,"status":"succeeded"}`), true},
		{"too old", secret, strconv.FormatInt(now.Add(-6*time.Minute).Unix(), 10), good, body, true},
		{"not a number", secret, "kemarin", good, body, true},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			err := Verify(tt.secret, tt.timestamp, tt.signature, tt.body, now, 5*time.Minute)
			if tt.wantErr && !errors.Is(err, model.ErrBadSignature) {
				t.Errorf("err = %v, want ErrBadSignature", err)
			}
			if !tt.wantErr && err != nil {
				t.Errorf("err = %v, want nil", err)
			}
		})
	}
}
