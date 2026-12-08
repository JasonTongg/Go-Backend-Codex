`db.Transaction` menjalankan COMMIT kalau fungsi mengembalikan `nil`, dan ROLLBACK kalau mengembalikan error atau panic.

```go
err := db.Transaction(func(tx *gorm.DB) error {
	if err := tx.Create(&User{ID: "8"}).Error; err != nil {
		return err // ROLLBACK
	}
	if err := tx.Create(&User{ID: "9"}).Error; err != nil {
		return err // ROLLBACK, insert ID 8 juga dibatalkan
	}
	return nil // COMMIT
})
```

**Di dalam transaksi, semua query harus lewat `tx`, bukan `db`.** Query lewat `db` berjalan di luar transaksi dan langsung tersimpan, jadi tidak ikut di-rollback.

**Locking (`SELECT ... FOR UPDATE`)**: mengunci baris sampai transaksi selesai, sehingga transaksi lain yang mau mengubah baris itu harus menunggu.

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
