Use `Exec` for statements that change data, and `Raw` for SELECT. Always pass values through `?`; never concatenate them into the SQL string.

```go
// INSERT / UPDATE / DELETE
err := db.Exec("insert into sample(id,name) values(?,?)", "1", "eko").Error

// SELECT one row into a struct
var sample Sample
err = db.Raw("select id,name from sample where id = ?", "1").Scan(&sample).Error

// SELECT many rows into a slice
var samples []Sample
err = db.Raw("select id,name from sample").Scan(&samples).Error
```

**Reading rows one at a time** with `Rows()`:

```go
rows, err := db.Raw("select id,name from sample").Rows()
defer rows.Close()

for rows.Next() {
	// option 1: scan each column manually
	var id, name string
	rows.Scan(&id, &name)

	// option 2: let GORM fill the struct
	// db.ScanRows(rows, &samples)
}
```

Raw SQL names the table itself, so it doesn't need `TableName()`.
