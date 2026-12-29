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

```anim
{
  "title": "db.Transaction: nil berarti COMMIT, error berarti ROLLBACK",
  "layout": "graph",
  "nodes": [
    {"id": "tx", "label": "`db.Transaction`"},
    {"id": "fn", "label": "fungsi", "sub": "`func(tx)`"},
    {"id": "res", "label": "fungsi mengembalikan?", "kind": "decision"},
    {"id": "commit", "label": "COMMIT", "kind": "end"},
    {"id": "rb", "label": "ROLLBACK", "sub": "insert ID 8 juga batal", "kind": "end"}
  ],
  "edges": [
    {"from": "tx", "to": "fn", "label": "`tx`"},
    {"from": "fn", "to": "res"},
    {"from": "res", "to": "commit", "label": "`nil`"},
    {"from": "res", "to": "rb", "label": "error / panic"}
  ],
  "steps": [
    {"nodes": ["tx", "fn"], "edges": ["tx>fn"], "token": {"edge": "tx>fn", "label": "tx"}, "text": "`db.Transaction` memanggil fungsi dengan `tx`; semua query di dalamnya harus lewat `tx`, bukan `db`."},
    {"nodes": ["fn"], "text": "`tx.Create` menyimpan user ID 8."},
    {"nodes": ["fn", "res"], "edges": ["fn>res"], "token": {"edge": "fn>res", "label": "err"}, "text": "Misalnya `tx.Create` untuk user ID 9 gagal, dan fungsi mengembalikan error itu."},
    {"nodes": ["rb"], "edges": ["res>rb"], "token": {"edge": "res>rb", "label": "ROLLBACK"}, "text": "Karena fungsi mengembalikan error, GORM menjalankan ROLLBACK; insert ID 8 juga dibatalkan."},
    {"nodes": ["res", "rb"], "edges": ["res>rb"], "text": "Panic di dalam fungsi juga berakhir dengan ROLLBACK."},
    {"nodes": ["commit"], "edges": ["res>commit"], "token": {"edge": "res>commit", "label": "nil"}, "text": "Kalau fungsi mengembalikan `nil`, GORM menjalankan COMMIT."}
  ]
}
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
