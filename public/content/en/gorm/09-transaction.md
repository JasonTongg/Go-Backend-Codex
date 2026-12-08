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
