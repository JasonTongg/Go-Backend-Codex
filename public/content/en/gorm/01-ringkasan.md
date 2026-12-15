These notes use GORM v1.31 and MySQL. The table below is for looking up syntax quickly; details and examples are on each page. Click a name in the last column to open it.

| I want to... | Syntax | Tab |
| --- | --- | --- |
| Open a connection | `gorm.Open(mysql.Open(dsn), &gorm.Config{})` | [Connection](#/gorm/koneksi) |
| Save one record / many records | `db.Create(&user)` / `db.Create(&users)` | [Create](#/gorm/create) |
| Get one record | `db.First(&user, "id = ?", "1")` | [Query](#/gorm/query) |
| Get many records | `db.Where(...).Find(&users)` | [Query](#/gorm/query) |
| Count rows | `db.Model(&User{}).Count(&count)` | [Query](#/gorm/query) |
| Update all columns | `db.Save(&user)` | [Update & Delete](#/gorm/update-delete) |
| Update some columns | `db.Model(&User{}).Where(...).Updates(map[string]any{...})` | [Update & Delete](#/gorm/update-delete) |
| Delete | `db.Delete(&user)` | [Update & Delete](#/gorm/update-delete) |
| Transaction | `db.Transaction(func(tx *gorm.DB) error {...})` | [Transaction](#/gorm/transaction) |
| Load related data | `db.Preload("Wallet")` / `db.Joins("Wallet")` | [Preload & Joins](#/gorm/preload-joins) |
| Add/remove a many-to-many relation | `db.Model(&p).Association("LikedByUsers").Append(&u)` | [Association](#/gorm/association) |
| SUM / MIN / MAX / AVG | `db.Model(&Wallet{}).Select("sum(balance) as total_balance").Take(&hasil)` | [Aggregation](#/gorm/aggregation) |
| Reusable conditions | `db.Scopes(NamaScope).Find(&data)` | [Context, Scopes, Migrator & Hooks](#/gorm/context-scopes-hooks) |
| Manual SQL | `db.Raw(sql, args...).Scan(&hasil)` / `db.Exec(sql, args...)` | [Raw SQL](#/gorm/raw-sql) |

The most important rule: **always pass a pointer** (`&user`, `&users`) to `Create`, `Save`, `First`, `Find`, `Scan`, and any other method that fills or changes a struct.

A fuller version, with several ways to write each operation and a recommendation of which to use, is in the [Cheat Sheet](#gorm--cheat-sheet).
