**What it is for:** adds a `version` column to `events`, to reject event changes made from stale data (**optimistic locking**).

- `DEFAULT 1`: existing events start at version 1.
- `Update` in [repository/event.go](#booking-project--internal-repository-event-go) only changes the row if `version` is still the one the client sent, then raises it with `version + 1`. If it has changed, the answer is `409 version_conflict` and the client must read again.
- This column is only used for **editing events**, not for booking tickets. When many people book, every successful booking changes the version, and all the others are rejected.

Real result in step 8: admin B sends `PUT /events/1` with `"version":1` after admin A has saved, and gets `409` `{"error":{"code":"version_conflict",...}}`. The `try-optimistic` experiment (booking with version): out of 100 simultaneous requests for a quota of 50, only 10 succeeded, while 40 seats were still free.

**In the slides:** created in step 8 ([Ticket Booking API: From Zero](#booking--slides)).

```sql
-- +goose Up
ALTER TABLE events ADD COLUMN version INTEGER NOT NULL DEFAULT 1;

-- +goose Down
ALTER TABLE events DROP COLUMN version;
```
