**Invalidation** means throwing away a copy in the cache that no longer matches the database. Example: a product's price is changed from 10,000 to 12,000 in the database, but the cache still holds 10,000. That copy must be thrown away.

The safe default: **write to the database, commit, then delete the cache key**. Add a TTL as a safety net, so if something is missed, the data still disappears on its own when it expires.

> "There are only two hard things in Computer Science: cache invalidation and naming things." — Phil Karlton

## Four strategies

There are four ways to keep the cache in line with the database. They differ in how long data can stay stale and how complicated they are.

| Strategy | How | Stale for at most | Complexity |
| --- | --- | --- | --- |
| TTL only | do nothing on writes, wait for expiry | the whole TTL | lowest |
| Delete on write | after a DB write, `Del` the key | almost 0 | low (**recommended**) |
| Update on write | after a DB write, `Set` the new value | almost 0, with a race risk | medium |
| Event / CDC | a listener on database changes deletes keys | the event delay | high |

In short:

- **TTL only**: fine for data where some delay is acceptable. Example: dashboards, reports, exchange rates from an outside provider.
- **Delete on write**: the recommended choice for most cases.
- **Update on write**: has a *race* problem (two processes compete, and the final result depends on who finishes last). Two writers can finish in the wrong order and leave the older value in the cache. With a delete, a wrong value can never get in.
- **Event / CDC** (*Change Data Capture*, meaning "capture every data change"): for example, Debezium reads the MySQL binlog (the log of all changes) and sends it to Kafka. Use it when other services or scripts also write to the database. The invalidation code in your app doesn't know about the changes they make.

## Order matters: database first, then delete

The order of "update the database" and "delete the cache" looks minor, but if it's reversed, the cache can end up with the old value. The two tables below compare both. Imagine one **writer** (changing the data) and one **reader** (reading the data) running at the same time.

### Wrong: delete first, then update the DB

| Time | Writer | Reader |
| --- | --- | --- |
| 1 | `DEL product:42` | |
| 2 | | `GET` → miss |
| 3 | | `SELECT` → **old** value (writer hasn't committed) |
| 4 | `UPDATE` + commit | |
| 5 | | `SET product:42` = **old** value |

The result: the cache now holds the old value until the TTL expires.

### Right: update the DB, then delete

| Time | Writer | Reader |
| --- | --- | --- |
| 1 | `UPDATE` + commit | |
| 2 | `DEL product:42` | |
| 3 | | `GET` → miss |
| 4 | | `SELECT` → **new** value |
| 5 | | `SET product:42` = new value |

### The rare race that remains (advanced, fine to skip for now)

Even with the right order, one case can still happen:

1. The reader fetches the old value from the database **before** the writer updates it.
2. The writer updates the database and deletes the key.
3. The reader only then writes that old value to the cache, **after** the key was deleted.

This only happens when the reader is slower than the whole write, so it's rare. How to deal with it:

- **TTL**: the old value is gone at the latest when it expires.
- **Delayed double delete** (delete twice with a gap): delete the key once more a moment later.

```go
rdb.Del(ctx, key)
time.AfterFunc(time.Second, func() {
	rdb.Del(context.Background(), key) // clears a slow reader's old value
})
```

## Inside a transaction: delete after commit

A *transaction* is a group of database changes that must all succeed or all be cancelled. Until the transaction is *committed* (saved for good), other connections still see the old data.

The problem: if you delete the key **inside** the transaction, another reader can immediately load the old data from the database and put it back in the cache. So delete the key **after** commit.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Save(&product).Error; err != nil {
		return err
	}
	return tx.Create(&history).Error
})
if err != nil {
	return err
}

// only now are the changes visible to everyone
rdb.Del(ctx, productKey(product.ID))
```

A bonus: if the transaction is cancelled (rollback), no key needs to be deleted.

## One change, several keys

One data change often affects more than one key. Example: editing one product also changes the product lists and search results that include that product. So write down which keys are affected by each kind of change.

| Change | Keys to remove |
| --- | --- |
| Product 42 edited | `product:v1:42`, every product list (version counter), search results |
| Product moved to another category | the above + both categories' lists |
| User changes role | `user:v1:1001:permissions`, `user:v1:1001` |
| Category renamed | `categories:v1`, product details that show the category name |

For lists and search results, deleting keys one by one doesn't work. You don't know which pages contain that product. The fix: use the group **version counter** from the Key & TTL Design chapter, or a short TTL.

```go
func (s *ProductService) Update(ctx context.Context, p *Product) error {
	if err := s.db.WithContext(ctx).Save(p).Error; err != nil {
		return err
	}
	pipe := s.rdb.Pipeline()
	pipe.Del(ctx, productKey(p.ID))
	pipe.Incr(ctx, "shop:products:ver") // every product list and search is now out of date
	if _, err := pipe.Exec(ctx); err != nil {
		log.Printf("invalidate product %d: %v", p.ID, err)
	}
	return nil
}
```

## When the delete fails

Sometimes the delete command to Redis fails (for example, Redis is having trouble). By then the database is already updated.

So don't return an error to the user. If users see an error, they will try again, and the data gets updated twice. Choose one of these:

| Approach | When |
| --- | --- |
| Log it and let the TTL fix it | short TTL, a little staleness is fine |
| Retry a few times | short Redis hiccups |
| Outbox: save "delete key X" in the same DB transaction; a worker runs it | the data must never stay stale |

*Outbox* means: the command "delete key X" is written to a database table, in the same transaction as the data change. Then a worker (a separate process) reads that table, runs the delete, and retries until it succeeds.

## Other writers to the same database

Your invalidation code only runs when **your own code** writes to the database. Changes from anywhere else don't delete any cache. Examples: an admin panel, migrations, other services, or a manual `UPDATE` in a database client.

How to protect yourself:

- Pick a TTL you can accept as the worst case (data stays stale for at most the TTL), and
- for important data: use CDC (events that come from the database itself), or provide an admin endpoint to clear one key or one group by hand.
