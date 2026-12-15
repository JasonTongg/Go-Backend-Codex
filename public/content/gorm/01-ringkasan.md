Catatan ini memakai GORM v1.31 dan MySQL. Tabel di bawah untuk mencari syntax dengan cepat; detail dan contoh ada di halaman masing-masing. Klik nama di kolom terakhir untuk membukanya.

| Saya mau... | Syntax | Tab |
| --- | --- | --- |
| Buka koneksi | `gorm.Open(mysql.Open(dsn), &gorm.Config{})` | [Koneksi](#/gorm/koneksi) |
| Simpan 1 data / banyak data | `db.Create(&user)` / `db.Create(&users)` | [Create](#/gorm/create) |
| Ambil 1 data | `db.First(&user, "id = ?", "1")` | [Query](#/gorm/query) |
| Ambil banyak data | `db.Where(...).Find(&users)` | [Query](#/gorm/query) |
| Hitung jumlah | `db.Model(&User{}).Count(&count)` | [Query](#/gorm/query) |
| Ubah semua kolom | `db.Save(&user)` | [Update & Delete](#/gorm/update-delete) |
| Ubah sebagian kolom | `db.Model(&User{}).Where(...).Updates(map[string]any{...})` | [Update & Delete](#/gorm/update-delete) |
| Hapus | `db.Delete(&user)` | [Update & Delete](#/gorm/update-delete) |
| Transaksi | `db.Transaction(func(tx *gorm.DB) error {...})` | [Transaction](#/gorm/transaction) |
| Ambil data relasi | `db.Preload("Wallet")` / `db.Joins("Wallet")` | [Preload & Joins](#/gorm/preload-joins) |
| Tambah/hapus relasi many-to-many | `db.Model(&p).Association("LikedByUsers").Append(&u)` | [Association](#/gorm/association) |
| SUM / MIN / MAX / AVG | `db.Model(&Wallet{}).Select("sum(balance) as total_balance").Take(&hasil)` | [Aggregation](#/gorm/aggregation) |
| Kondisi yang dipakai ulang | `db.Scopes(NamaScope).Find(&data)` | [Context, Scopes, Migrator & Hooks](#/gorm/context-scopes-hooks) |
| SQL manual | `db.Raw(sql, args...).Scan(&hasil)` / `db.Exec(sql, args...)` | [Raw SQL](#/gorm/raw-sql) |

Aturan paling penting: **selalu kirim pointer** (`&user`, `&users`) ke `Create`, `Save`, `First`, `Find`, `Scan`, dan method lain yang mengisi atau mengubah struct.

Versi lebih lengkap, dengan beberapa cara menulis setiap operasi dan rekomendasi cara yang dipakai, ada di [Cheat Sheet](#gorm--cheat-sheet).
