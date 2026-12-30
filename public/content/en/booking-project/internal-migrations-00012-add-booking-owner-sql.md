**What it is for:** gives every booking an owner: the `bookings.user_id` column, which points at `users`.

- `REFERENCES users (id)`: `user_id` can only hold the id of a user that really exists.
- The column may be `NULL`, for old bookings made before login existed. That's why `UserID` in [model/booking.go](#booking-project--internal-model-booking-go) is a pointer. A booking without an owner can't be opened by anyone through the API (see [service/booking.go](#booking-project--internal-service-booking-go)).
- `Down` only needs to drop the column.

Real result in step 25: at start the log wrote `migrate: OK    up 00012_add_booking_owner.sql (3.62ms)`, and the four bookings made earlier had an empty `user_id` (`NULL`). A new booking from budi was saved with `"user_id":1`.

**In the slides:** created in step 25 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- booking owner; NULL for old bookings made before login existed
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
```
