Create the connection **once** (for example in an `OpenConnection()` function), store it in a global `db` variable, and use it throughout the program.

```go
func OpenConnection() *gorm.DB {
	dialect := mysql.Open("root:PASSWORD@tcp(127.0.0.1:3306)/belajar_golang_gorm?charset=utf8mb4&parseTime=True&loc=Local")
	db, err := gorm.Open(dialect, &gorm.Config{
		Logger:      logger.Default.LogMode(logger.Info), // log every SQL statement
		PrepareStmt: true,                               // cache prepared statements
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

**DSN format:** `user:password@tcp(host:port)/nama_db?param=nilai`

| DSN part | Notes |
| --- | --- |
| `root:PASSWORD@` | Without `:PASSWORD`, it logs in without a password |
| `tcp(127.0.0.1:3306)` | The IP must have all 4 numbers; `127.0.0` fails with `no such host` |
| `parseTime=True` | `timestamp` columns are read as `time.Time` |
| `loc=Local` | All lowercase. `Loc=Local` is sent to MySQL as a variable and causes an error |

**Connection pool** (`db.DB()` returns Go's standard `*sql.DB`):

| Method | Meaning |
| --- | --- |
| `SetMaxOpenConns(100)` | At most 100 connections open at the same time |
| `SetMaxIdleConns(10)` | At most 10 idle connections kept for reuse |
| `SetConnMaxLifetime(30 * time.Minute)` | A connection is replaced after it is 30 minutes old |
| `SetConnMaxIdleTime(5 * time.Minute)` | Connections idle for more than 5 minutes are closed |

Tests can only run from files ending in `_test.go`. Run them with `go test -v -run ^TestNama$ ./...`; add `-count=1` so results aren't taken from the cache.

## Other commonly used `gorm.Config` options

All options go in `&gorm.Config{...}` when calling `gorm.Open`, and apply to every query through `db`.

```go
db, err := gorm.Open(dialect, &gorm.Config{
	Logger:                 logger.Default.LogMode(logger.Info),
	PrepareStmt:            true,
	SkipDefaultTransaction: true,
	TranslateError:         true,
	NamingStrategy: schema.NamingStrategy{ // import "gorm.io/gorm/schema"
		SingularTable: true,
	},

	// time source for autoCreateTime / autoUpdateTime, here UTC
	NowFunc: func() time.Time { return time.Now().UTC() },

	CreateBatchSize:      1000, // db.Create(&slice) in chunks of 1000
	QueryFields:          true, // SELECT lists each column, not *
	FullSaveAssociations: true, // Save also updates related rows
	DisableAutomaticPing: true, // no ping during gorm.Open

	// AutoMigrate does not create foreign keys in the database
	DisableForeignKeyConstraintWhenMigrating: true,
})
```

| Option | Default | Purpose |
| --- | --- | --- |
| `Logger` | Warn level | Controls SQL logging. Levels: `logger.Silent`, `Error`, `Warn`, `Info` (prints all SQL) |
| `PrepareStmt` | `false` | Caches prepared statements and reuses them, so repeated queries run faster |
| `SkipDefaultTransaction` | `false` | GORM wraps every `Create` / `Update` / `Delete` in its own transaction. `true` turns this off for speed; `db.Transaction` still works |
| `TranslateError` | `false` | Converts MySQL errors into GORM errors, e.g. a duplicate key becomes `gorm.ErrDuplicatedKey`, so you can check it with `errors.Is` |
| `NamingStrategy` | plural snake\_case | Rules for table and column names. `TablePrefix: "t_"` → `t_users`; `SingularTable: true` → `User` becomes `user` |
| `NowFunc` | `time.Now` | Time function for `autoCreateTime` / `autoUpdateTime`, e.g. `func() time.Time { return time.Now().UTC() }` |
| `CreateBatchSize` | `0` (all at once) | `db.Create(&slice)` is split into batches of N rows, e.g. `1000`, so a single INSERT doesn't get too large |
| `QueryFields` | `false` | `SELECT` lists each column name instead of `SELECT *` |
| `DryRun` | `false` | Builds the SQL without running it. Usually used per query via `Session` |
| `AllowGlobalUpdate` | `false` | Allows `Update` / `Delete` without `WHERE`. Dangerous; don't enable it globally |
| `FullSaveAssociations` | `false` | `Save` also updates existing related records, not just inserts missing ones |
| `DisableForeignKeyConstraintWhenMigrating` | `false` | `AutoMigrate` doesn't create foreign key constraints in the database |
| `DisableAutomaticPing` | `false` | Doesn't ping the database on `gorm.Open` |

**`TranslateError` example**

```go
err := db.Create(&user).Error
if errors.Is(err, gorm.ErrDuplicatedKey) {
	// ID already taken
}
```

**Custom logger**: to flag slow queries and not log `record not found` as an error.

```go
newLogger := logger.New(
	log.New(os.Stdout, "\r\n", log.LstdFlags),
	logger.Config{
		SlowThreshold:             200 * time.Millisecond, // anything slower is printed as SLOW SQL
		LogLevel:                  logger.Warn,
		IgnoreRecordNotFoundError: true,
		Colorful:                  true,
	},
)

db, err := gorm.Open(dialect, &gorm.Config{Logger: newLogger})
```

**Per-query settings with `Session`**: apply only to that query and don't change `db`.

```go
db.Session(&gorm.Session{DryRun: true}).Find(&users)                    // only builds the SQL
db.Session(&gorm.Session{AllowGlobalUpdate: true}).Delete(&UserLog{})   // delete all rows
db.Session(&gorm.Session{SkipDefaultTransaction: true}).Create(&user)
db.Session(&gorm.Session{Logger: logger.Default.LogMode(logger.Silent)}).Find(&users) // no logging
```
