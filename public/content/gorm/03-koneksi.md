Buat koneksi **sekali** (misalnya di fungsi `OpenConnection()`), simpan di variabel global `db`, lalu pakai di seluruh program.

```go
func OpenConnection() *gorm.DB {
	dialect := mysql.Open("root:PASSWORD@tcp(127.0.0.1:3306)/belajar_golang_gorm?charset=utf8mb4&parseTime=True&loc=Local")
	db, err := gorm.Open(dialect, &gorm.Config{
		Logger:      logger.Default.LogMode(logger.Info), // tampilkan semua SQL di log
		PrepareStmt: true,                               // cache prepared statement
	})
	if err != nil {
		panic(err)
	}

	// connection pool
	sqlDB, err := db.DB()
	if err != nil {
		panic(err)
	}
	sqlDB.SetMaxOpenConns(100)
	sqlDB.SetMaxIdleConns(10)
	sqlDB.SetConnMaxLifetime(30 * time.Minute)
	sqlDB.SetConnMaxIdleTime(5 * time.Minute)

	return db
}

var db = OpenConnection()
```

**Format DSN:** `user:password@tcp(host:port)/nama_db?param=nilai`

| Bagian DSN | Catatan |
| --- | --- |
| `root:PASSWORD@` | Tanpa `:PASSWORD`, login dilakukan tanpa password |
| `tcp(127.0.0.1:3306)` | IP harus lengkap 4 angka; `127.0.0` gagal dengan `no such host` |
| `parseTime=True` | Kolom `timestamp` dibaca jadi `time.Time` |
| `loc=Local` | Huruf kecil semua. `Loc=Local` dikirim ke MySQL sebagai variabel dan error |

**Connection pool** (`db.DB()` mengembalikan `*sql.DB` bawaan Go):

| Method | Arti |
| --- | --- |
| `SetMaxOpenConns(100)` | Maksimal 100 koneksi terbuka bersamaan |
| `SetMaxIdleConns(10)` | Maksimal 10 koneksi menganggur disimpan untuk dipakai ulang |
| `SetConnMaxLifetime(30 * time.Minute)` | Koneksi diganti baru setelah berumur 30 menit |
| `SetConnMaxIdleTime(5 * time.Minute)` | Koneksi menganggur lebih dari 5 menit ditutup |

Test hanya bisa dijalankan dari file berakhiran `_test.go`. Jalankan dengan `go test -v -run ^TestNama$ ./...`; tambahkan `-count=1` supaya hasil tidak diambil dari cache.

## Opsi `gorm.Config` lain yang sering dipakai

Semua opsi ditulis di `&gorm.Config{...}` saat `gorm.Open`, dan berlaku untuk semua query lewat `db`.

```go
db, err := gorm.Open(dialect, &gorm.Config{
	Logger:                 logger.Default.LogMode(logger.Info),
	PrepareStmt:            true,
	SkipDefaultTransaction: true,
	TranslateError:         true,
	NamingStrategy: schema.NamingStrategy{ // import "gorm.io/gorm/schema"
		SingularTable: true,
	},

	// waktu untuk autoCreateTime / autoUpdateTime, di sini UTC
	NowFunc: func() time.Time { return time.Now().UTC() },

	CreateBatchSize:      1000, // db.Create(&slice) per 1000 baris
	QueryFields:          true, // SELECT kolom satu per satu, bukan *
	FullSaveAssociations: true, // Save ikut update data relasi
	DisableAutomaticPing: true, // tidak ping saat gorm.Open

	// AutoMigrate tidak membuat foreign key di database
	DisableForeignKeyConstraintWhenMigrating: true,
})
```

| Opsi | Default | Kegunaan |
| --- | --- | --- |
| `Logger` | level Warn | Mengatur log SQL. Level: `logger.Silent`, `Error`, `Warn`, `Info` (semua SQL dicetak) |
| `PrepareStmt` | `false` | Menyimpan prepared statement dan memakainya ulang, jadi query yang sama berjalan lebih cepat |
| `SkipDefaultTransaction` | `false` | GORM membungkus setiap `Create` / `Update` / `Delete` dalam transaksi sendiri. `true` mematikannya supaya lebih cepat; `db.Transaction` tetap bisa dipakai |
| `TranslateError` | `false` | Error MySQL diubah jadi error GORM, misalnya duplicate key jadi `gorm.ErrDuplicatedKey`, sehingga bisa dicek dengan `errors.Is` |
| `NamingStrategy` | snake\_case jamak | Aturan nama tabel dan kolom. `TablePrefix: "t_"` → `t_users`; `SingularTable: true` → `User` jadi `user` |
| `NowFunc` | `time.Now` | Fungsi waktu untuk `autoCreateTime` / `autoUpdateTime`, misalnya `func() time.Time { return time.Now().UTC() }` |
| `CreateBatchSize` | `0` (sekaligus) | `db.Create(&slice)` dipecah per N baris, misalnya `1000`, supaya satu INSERT tidak terlalu besar |
| `QueryFields` | `false` | `SELECT` menyebut nama kolom satu per satu, bukan `SELECT *` |
| `DryRun` | `false` | Membuat SQL tanpa menjalankannya. Biasanya dipakai per query lewat `Session` |
| `AllowGlobalUpdate` | `false` | Mengizinkan `Update` / `Delete` tanpa `WHERE`. Berbahaya, jangan diaktifkan global |
| `FullSaveAssociations` | `false` | `Save` ikut meng-update data relasi yang sudah ada, bukan hanya meng-insert yang belum ada |
| `DisableForeignKeyConstraintWhenMigrating` | `false` | `AutoMigrate` tidak membuat constraint foreign key di database |
| `DisableAutomaticPing` | `false` | Tidak melakukan ping ke database saat `gorm.Open` |

**Contoh `TranslateError`**

```go
err := db.Create(&user).Error
if errors.Is(err, gorm.ErrDuplicatedKey) {
	// ID sudah dipakai
}
```

**Logger custom**: untuk menandai query lambat dan tidak mencatat `record not found` sebagai error.

```go
newLogger := logger.New(
	log.New(os.Stdout, "\r\n", log.LstdFlags),
	logger.Config{
		SlowThreshold:             200 * time.Millisecond, // lebih lambat dari ini dicetak sebagai SLOW SQL
		LogLevel:                  logger.Warn,
		IgnoreRecordNotFoundError: true,
		Colorful:                  true,
	},
)

db, err := gorm.Open(dialect, &gorm.Config{Logger: newLogger})
```

**Pengaturan per query dengan `Session`**: berlaku hanya untuk query itu, tidak mengubah `db`.

```go
db.Session(&gorm.Session{DryRun: true}).Find(&users)                    // hanya membuat SQL
db.Session(&gorm.Session{AllowGlobalUpdate: true}).Delete(&UserLog{})   // hapus semua baris
db.Session(&gorm.Session{SkipDefaultTransaction: true}).Create(&user)
db.Session(&gorm.Session{Logger: logger.Default.LogMode(logger.Silent)}).Find(&users) // tanpa log
```
