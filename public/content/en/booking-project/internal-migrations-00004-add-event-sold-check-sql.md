**What it is for:** the rule "`sold` may not be negative and may not exceed `quota`" is written right into the table as a **CHECK constraint**. PostgreSQL checks it every time a row is written, whoever writes it: our code, other code, or an admin in `psql`.

- This is the last guard. The booking code already checked the quota, but the event edit code didn't, so an admin could lower the quota below the tickets sold.
- GORM turns this PostgreSQL error (code `23514`) into `gorm.ErrCheckConstraintViolated`, because of `TranslateError: true`. [repository/event.go](#booking-project--internal-repository-event-go) then turns it into `model.ErrQuotaBelowSold`, answered with `409 quota_below_sold`.
- The constraint gets its own name (`events_sold_check`) so it's easy to spot in error messages, and so `Down` can drop it by that name.
- PostgreSQL refuses to add a CHECK while some row still breaks it. Broken data must be cleaned up first.

Real result in step 9: the first start failed with `migrate: partial migration error (type:sql,version:4): ERROR: check constraint "events_sold_check" of relation "events" is violated by some row (SQLSTATE 23514)`, because event 18 had sold 10 of a quota of 5. After `UPDATE events SET quota = sold WHERE sold > quota;`, the migration succeeded. Then from `psql`, `UPDATE events SET sold = sold + 1 WHERE id = 18;` was rejected with `violates check constraint "events_sold_check"`.

**In the slides:** created in step 9 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
-- last line of defense: whatever the code does, sold can never be negative or exceed quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
```
