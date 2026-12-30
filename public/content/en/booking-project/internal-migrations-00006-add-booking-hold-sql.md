**What it is for:** gives every booking a `status` and an `expires_at` (payment deadline). A new booking starts as `pending`: its seats are held until `expires_at`, then the worker releases them if it isn't paid.

- The trick in the first two lines: the new column is filled with `'paid'` for every booking that **already exists** (made before payments existed, so they count as paid). Only after that is the default changed to `'pending'` for **new** bookings.
- `expires_at` may be `NULL`, for old bookings that have no deadline. That's why `ExpiresAt` in [model/booking.go](#booking-project--internal-model-booking-go) is a pointer (`*time.Time`).
- The values of `status` aren't limited here yet. The database only guards the list of allowed statuses from `00009`.
- `Down` drops both columns in reverse order.

Real result in step 12: the old database held 825 bookings. After the migration, all of them were `paid` and none had an `expires_at` (`paid | 825 | 0`).

**In the slides:** created in step 12 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- old bookings (made before holds existed) count as already paid
ALTER TABLE bookings ADD COLUMN status TEXT NOT NULL DEFAULT 'paid';
-- new bookings start as pending
ALTER TABLE bookings ALTER COLUMN status SET DEFAULT 'pending';
-- payment deadline; NULL for old bookings
ALTER TABLE bookings ADD COLUMN expires_at TIMESTAMPTZ;

-- +goose Down
ALTER TABLE bookings DROP COLUMN expires_at;
ALTER TABLE bookings DROP COLUMN status;
```
