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
  "title": "db.Transaction: nil means COMMIT, an error means ROLLBACK",
  "layout": "graph",
  "nodes": [
    {"id": "tx", "label": "`db.Transaction`"},
    {"id": "fn", "label": "the function", "sub": "`func(tx)`"},
    {"id": "res", "label": "the function returns?", "kind": "decision"},
    {"id": "commit", "label": "COMMIT", "kind": "end"},
    {"id": "rb", "label": "ROLLBACK", "sub": "insert ID 8 is undone too", "kind": "end"}
  ],
  "edges": [
    {"from": "tx", "to": "fn", "label": "`tx`"},
    {"from": "fn", "to": "res"},
    {"from": "res", "to": "commit", "label": "`nil`"},
    {"from": "res", "to": "rb", "label": "error / panic"}
  ],
  "steps": [
    {"nodes": ["tx", "fn"], "edges": ["tx>fn"], "token": {"edge": "tx>fn", "label": "tx"}, "text": "`db.Transaction` calls the function with `tx`; every query inside must go through `tx`, not `db`."},
    {"nodes": ["fn"], "text": "`tx.Create` saves user ID 8."},
    {"nodes": ["fn", "res"], "edges": ["fn>res"], "token": {"edge": "fn>res", "label": "err"}, "text": "Say `tx.Create` for user ID 9 fails, and the function returns that error."},
    {"nodes": ["rb"], "edges": ["res>rb"], "token": {"edge": "res>rb", "label": "ROLLBACK"}, "text": "Because the function returned an error, GORM runs ROLLBACK; the insert of ID 8 is undone too."},
    {"nodes": ["res", "rb"], "edges": ["res>rb"], "text": "A panic inside the function also ends in ROLLBACK."},
    {"nodes": ["commit"], "edges": ["res>commit"], "token": {"edge": "res>commit", "label": "nil"}, "text": "If the function returns `nil`, GORM runs COMMIT."}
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
