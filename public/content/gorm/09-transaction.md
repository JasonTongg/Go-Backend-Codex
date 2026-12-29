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
  "title": "db.Transaction: error berarti ROLLBACK",
  "layout": "sequence",
  "nodes": [
    {"id": "gorm", "label": "GORM"},
    {"id": "fn", "label": "fungsi", "sub": "`func(tx)`"},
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
    {"edges": ["call"], "token": {"edge": "call", "label": "tx"}, "text": "`db.Transaction` memanggil fungsi dengan `tx`; semua query di dalamnya harus lewat `tx`, bukan `db`."},
    {"edges": ["c8"], "token": {"edge": "c8", "label": "INSERT"}, "text": "`tx.Create` menyimpan user ID 8."},
    {"edges": ["c9", "e9"], "token": {"edge": "e9", "label": "error"}, "text": "Misalnya `tx.Create` untuk user ID 9 gagal dan mengembalikan error."},
    {"edges": ["ret"], "token": {"edge": "ret", "label": "err"}, "text": "Fungsi mengembalikan error itu."},
    {"edges": ["rb"], "token": {"edge": "rb", "label": "ROLLBACK"}, "text": "Karena fungsi mengembalikan error, GORM menjalankan ROLLBACK; insert ID 8 juga dibatalkan."},
    {"nodes": ["gorm"], "text": "Kalau fungsi mengembalikan `nil`, GORM menjalankan COMMIT; kalau error atau panic, ROLLBACK."}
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
