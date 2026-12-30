**What it is for:** tests for the account rules in `AuthService` that break most easily: single-use refresh tokens, logout, and the per-email login limit. No real database or Redis needed.

| Test | What it checks |
|---|---|
| `TestRefreshTokenWorksOnce` | the first refresh works, using the same token again is refused with `invalid_refresh_token` (rotation) |
| `TestLogoutRevokesRefreshToken` | after `Logout`, that refresh token is refused with `invalid_refresh_token` |
| `TestLoginLimitPerEmail` | 5 wrong passwords get `invalid_login`, the 6th attempt is refused with `too_many_attempts` even with the right password |

- `fakeUsers`: a fake user repository, just a map. It satisfies the `UserRepository` interface (`Create`, `ByEmail`, `ByID`), so `AuthService` can't tell the difference.
- `newAuth`: an `AuthService` with a fake Redis (miniredis), a `redis_rate` limiter on top of it, and one registered user, `budi@example.com`.
- `code(err)` takes the `Code` out of an `AppError` with `errors.As`, so the test compares codes like `"too_many_attempts"`, not sentences.

See [Access Tokens & Refresh Tokens](#jwt--refresh-token) and [Testing](#gin--testing).

**In the slides:** created in step 48 ([Online Shop API: From Zero](#dari-nol--slides)).

```go
package service_test

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/alicebob/miniredis/v2"
	"github.com/go-redis/redis_rate/v10"
	"github.com/redis/go-redis/v9"

	"toko/internal/apperror"
	"toko/internal/config"
	"toko/internal/model"
	"toko/internal/service"
)

// fakeUsers: a fake in-memory user repository, enough for tests
type fakeUsers struct {
	byEmail map[string]model.User
}

func (f *fakeUsers) Create(ctx context.Context, u *model.User) error {
	if _, ok := f.byEmail[u.Email]; ok {
		return model.ErrEmailTaken
	}
	u.ID = int64(len(f.byEmail) + 1)
	f.byEmail[u.Email] = *u
	return nil
}

func (f *fakeUsers) ByEmail(ctx context.Context, email string) (model.User, error) {
	if u, ok := f.byEmail[email]; ok {
		return u, nil
	}
	return model.User{}, model.ErrNotFound
}

func (f *fakeUsers) ByID(ctx context.Context, id int64) (model.User, error) {
	for _, u := range f.byEmail {
		if u.ID == id {
			return u, nil
		}
	}
	return model.User{}, model.ErrNotFound
}

// newAuth: an AuthService with one registered user, budi@example.com
func newAuth(t *testing.T) *service.AuthService {
	rdb := redis.NewClient(&redis.Options{Addr: miniredis.RunT(t).Addr()})
	rate := config.RateConfig{LoginEmailPerMinute: 5}
	auth := config.AuthConfig{Secret: "test-secret", TokenTTL: time.Minute, RefreshTTL: time.Hour}
	svc := service.NewAuthService(&fakeUsers{byEmail: map[string]model.User{}}, rdb, redis_rate.NewLimiter(rdb), rate, auth)
	if _, err := svc.Register(context.Background(), model.AuthInput{Email: "budi@example.com", Password: "rahasia123"}); err != nil {
		t.Fatal(err)
	}
	return svc
}

// code takes AppError.Code from an error, empty if it is not an AppError
func code(err error) string {
	var appErr *apperror.AppError
	if errors.As(err, &appErr) {
		return appErr.Code
	}
	return ""
}

func TestRefreshTokenWorksOnce(t *testing.T) {
	svc := newAuth(t)
	ctx := context.Background()
	tokens, err := svc.Login(ctx, model.AuthInput{Email: "budi@example.com", Password: "rahasia123"})
	if err != nil {
		t.Fatal(err)
	}
	if _, err := svc.Refresh(ctx, tokens.RefreshToken); err != nil {
		t.Fatalf("first refresh: %v", err)
	}
	// rotation: the same refresh token must not work twice
	if _, err := svc.Refresh(ctx, tokens.RefreshToken); code(err) != "invalid_refresh_token" {
		t.Errorf("second refresh: err = %v, want invalid_refresh_token", err)
	}
}

func TestLogoutRevokesRefreshToken(t *testing.T) {
	svc := newAuth(t)
	ctx := context.Background()
	tokens, _ := svc.Login(ctx, model.AuthInput{Email: "budi@example.com", Password: "rahasia123"})
	if err := svc.Logout(ctx, tokens.RefreshToken); err != nil {
		t.Fatal(err)
	}
	if _, err := svc.Refresh(ctx, tokens.RefreshToken); code(err) != "invalid_refresh_token" {
		t.Errorf("refresh after logout: err = %v, want invalid_refresh_token", err)
	}
}

func TestLoginLimitPerEmail(t *testing.T) {
	svc := newAuth(t)
	ctx := context.Background()
	wrong := model.AuthInput{Email: "budi@example.com", Password: "salah12345"}
	for i := range 5 { // first 5 attempts: wrong password
		if _, err := svc.Login(ctx, wrong); code(err) != "invalid_login" {
			t.Fatalf("attempt %d: err = %v, want invalid_login", i+1, err)
		}
	}
	// the 6th attempt is refused, even with the right password
	right := model.AuthInput{Email: "budi@example.com", Password: "rahasia123"}
	if _, err := svc.Login(ctx, right); code(err) != "too_many_attempts" {
		t.Errorf("attempt 6: err = %v, want too_many_attempts", err)
	}
}
```
