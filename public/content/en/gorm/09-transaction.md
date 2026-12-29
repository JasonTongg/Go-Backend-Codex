`db.Transaction` runs COMMIT if the function returns `nil`, and ROLLBACK if it returns an error or panics.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&User{ID: "8"}).Error; err != nil {
		return err // ROLLBACK
	}
	if err := tx.Create(&User{ID: "9"}).Error; err != nil {
		return err // ROLLBACK, the insert of ID 8 is undone too
	}
	return nil // COMMIT
})
```

```anim
{
  "title": "db.Transaction: an error means ROLLBACK",
  "layout": "sequence",
  "nodes": [
    {"id": "gorm", "label": "GORM"},
    {"id": "fn", "label": "the function", "sub": "`func(tx)`"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "gorm", "to": "fn", "label": "`tx`", "id": "call"},
    {"from": "fn", "to": "db", "label": "`Create` ID 8", "id": "c8"},
    {"from": "fn", "to": "db", "label": "`Create` ID 9", "id": "c9"},
    {"from": "db", "to": "fn", "label": "error", "dashed": true, "id": "e9"},
    {"from": "fn", "to": "gorm", "label": "`return err`", "dashed": true, "id": "ret"},
    {"from": "gorm", "to": "db", "label": "ROLLBACK", "id": "rb"}
  ],
  "steps": [
    {"edges": ["call"], "token": {"edge": "call", "label": "tx"}, "text": "`db.Transaction` calls the function with `tx`; every query inside must go through `tx`, not `db`."},
    {"edges": ["c8"], "token": {"edge": "c8", "label": "INSERT"}, "text": "`tx.Create` saves user ID 8."},
    {"edges": ["c9", "e9"], "token": {"edge": "e9", "label": "error"}, "text": "Say `tx.Create` for user ID 9 fails and returns an error."},
    {"edges": ["ret"], "token": {"edge": "ret", "label": "err"}, "text": "The function returns that error."},
    {"edges": ["rb"], "token": {"edge": "rb", "label": "ROLLBACK"}, "text": "Because the function returned an error, GORM runs ROLLBACK; the insert of ID 8 is cancelled too."},
    {"nodes": ["gorm"], "text": "If the function returns `nil`, GORM runs COMMIT; on an error or a panic, ROLLBACK."}
  ]
}
```

**Inside a transaction, every query must go through `tx`, not `db`.** Queries through `db` run outside the transaction and are saved immediately, so they aren't rolled back.

**Locking (`SELECT ... FOR UPDATE`)**: locks the row until the transaction finishes, so other transactions that want to change that row have to wait.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	var user User
	err := tx.Clauses(clause.Locking{Strength: "UPDATE"}).First(&user, "id = ?", "1").Error
	if err != nil {
		return err
	}
	user.Name.FirstName = "Joko"
	return tx.Save(&user).Error
})
```
