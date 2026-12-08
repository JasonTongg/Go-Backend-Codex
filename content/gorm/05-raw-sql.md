Pakai `Exec` untuk perintah yang mengubah data, dan `Raw` untuk SELECT. Nilai selalu dikirim lewat `?`, jangan disambung ke string SQL.

```go
// INSERT / UPDATE / DELETE
err := db.Exec("insert into sample(id,name) values(?,?)", "1", "eko").Error

// SELECT satu baris ke struct
var sample Sample
err = db.Raw("select id,name from sample where id = ?", "1").Scan(&sample).Error

// SELECT banyak baris ke slice
var samples []Sample
err = db.Raw("select id,name from sample").Scan(&samples).Error
```

**Membaca baris satu per satu** dengan `Rows()`:

```go
rows, err := db.Raw("select id,name from sample").Rows()
defer rows.Close()

for rows.Next() {
	// cara 1: scan manual per kolom
	var id, name string
	rows.Scan(&id, &name)

	// cara 2: biarkan GORM mengisi struct
	// db.ScanRows(rows, &samples)
}
```

Raw SQL menyebut nama tabel sendiri, jadi tidak butuh `TableName()`.
