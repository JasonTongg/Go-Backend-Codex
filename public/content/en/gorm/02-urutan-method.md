**In short:** every GORM statement reads left to right: **add conditions first, run the action last**. Conditions can only be added while what you're holding is still a `*gorm.DB`.

```text
Top row       db / tx ──► Model / Table ──► conditions (Where, Joins, Preload, Order, Limit …) ──► action (Find, First, Create, Delete …)

Middle row    db.Migrator()        db.DB()               … conditions ──► Association("X")     … conditions ──► Rows() / Row()
                   │                   │                                       │                                     │
Bottom row    AutoMigrate,         Ping, Close,          Find, Append, Replace,                Next, Scan
              CreateTable,         SetMaxOpenConns …     Delete, Clear, Count
              HasTable …
```

The top row is the normal flow: `db`, then `Model`, then as many conditions as you need, and finally one action. The middle row is a **type switch**. `Migrator()` and `DB()` are called directly on `db`, while `Association(...)` and `Rows()` are called after the conditions. After a type switch, what you're holding is no longer a `*gorm.DB`, so you can only call the actions that belong to that type (the bottom row). Conditions such as `Where` can't be added.

```anim
{
  "title": "Where db can go: the normal flow, or a type switch",
  "layout": "graph",
  "nodes": [
    {"id": "db", "label": "`db` / `tx`", "sub": "`*gorm.DB`"},
    {"id": "mig", "label": "`Migrator()`"},
    {"id": "sql", "label": "`DB()`"},
    {"id": "model", "label": "`Model` / `Table`"},
    {"id": "migA", "label": "AutoMigrate, CreateTable, HasTable …", "kind": "end"},
    {"id": "sqlA", "label": "Ping, Close, SetMaxOpenConns …", "kind": "end"},
    {"id": "cond", "label": "conditions", "sub": "Where, Joins, Preload, Order, Limit …"},
    {"id": "act", "label": "action", "sub": "Find, First, Create, Delete …", "kind": "end"},
    {"id": "assoc", "label": "`Association(\"X\")`"},
    {"id": "rows", "label": "`Rows()` / `Row()`"},
    {"id": "assocA", "label": "Find, Append, Replace, Delete, Clear, Count", "kind": "end"},
    {"id": "rowsA", "label": "Next, Scan", "kind": "end"}
  ],
  "edges": [
    {"from": "db", "to": "mig"},
    {"from": "db", "to": "sql"},
    {"from": "db", "to": "model"},
    {"from": "mig", "to": "migA"},
    {"from": "sql", "to": "sqlA"},
    {"from": "model", "to": "cond"},
    {"from": "cond", "to": "act"},
    {"from": "cond", "to": "assoc"},
    {"from": "cond", "to": "rows"},
    {"from": "assoc", "to": "assocA"},
    {"from": "rows", "to": "rowsA"}
  ],
  "steps": [
    {"nodes": ["db", "model", "cond"], "edges": ["db>model", "model>cond"], "token": {"edge": "model>cond", "label": "*gorm.DB"}, "text": "The normal flow: `db`, then `Model`, then as many conditions as you need."},
    {"nodes": ["act"], "edges": ["cond>act"], "token": {"edge": "cond>act", "label": "SQL"}, "text": "Finally one action, for example `Find`: the SQL runs, done."},
    {"nodes": ["mig", "sql", "migA", "sqlA"], "edges": ["db>mig", "db>sql", "mig>migA", "sql>sqlA"], "text": "A type switch straight from `db`: `Migrator()` and `DB()`, with no Model or conditions."},
    {"nodes": ["assoc", "rows"], "edges": ["cond>assoc", "cond>rows"], "text": "A type switch after the conditions: `Association(...)` and `Rows()`."},
    {"nodes": ["assocA", "rowsA", "migA", "sqlA"], "edges": ["assoc>assocA", "rows>rowsA"], "text": "After a type switch, what you hold is no longer a `*gorm.DB`: only that type's actions can be called, and `Where` can't be added."}
  ]
}
```

## Full order

1. **`db` or `tx`**: the starting point, of type `*gorm.DB`.
2. **`Model(&User{})` or `Table("users")`**: picks the table. Make a habit of putting it **first** so it's immediately clear which table is used. You can skip it if GORM can infer the table from the variable in the action, e.g. `db.Find(&users)` (see [Models & Tags](#/gorm/model-tag)).
3. **Conditions**: as many as you need, in any order. For example `Where`, `Joins`, `Preload`, `Order`, `Limit`.
4. **Finisher**: pick one:
   - **Action** (`Find`, `Create`, `Delete`, ...): the SQL runs, done.
   - **Type switch** (`Association`, `Rows`, ...): switches to another type, then you use that type's methods.

```go
db.Model(&User{}).Where("first_name LIKE ?", "Joko%").Order("id").Limit(10).Find(&users)
// 1  2              3 (conditions)                      3            3          4 (action)
```

```anim
{
  "title": "One GORM command, read from left to right",
  "layout": "flow",
  "nodes": [
    {"id": "db", "label": "`db`"},
    {"id": "model", "label": "`Model(&User{})`"},
    {"id": "where", "label": "`Where(...)`"},
    {"id": "order", "label": "`Order(\"id\")`"},
    {"id": "limit", "label": "`Limit(10)`"},
    {"id": "find", "label": "`Find(&users)`"},
    {"id": "sql", "label": "database"}
  ],
  "edges": [
    {"from": "db", "to": "model"},
    {"from": "model", "to": "where"},
    {"from": "where", "to": "order"},
    {"from": "order", "to": "limit"},
    {"from": "limit", "to": "find"},
    {"from": "find", "to": "sql", "label": "SQL"}
  ],
  "steps": [
    {"nodes": ["db"], "text": "`db` is the starting point, of type `*gorm.DB`."},
    {"nodes": ["model"], "edges": ["db>model"], "token": {"edge": "db>model", "label": "*gorm.DB"}, "text": "`Model(&User{})` picks the table, then returns `*gorm.DB` again."},
    {"nodes": ["where"], "edges": ["model>where"], "token": {"edge": "model>where", "label": "*gorm.DB"}, "text": "`Where` adds a condition; nothing runs yet."},
    {"nodes": ["order"], "edges": ["where>order"], "token": {"edge": "where>order", "label": "*gorm.DB"}, "text": "`Order` is a condition too; since it still returns `*gorm.DB`, conditions can keep chaining."},
    {"nodes": ["limit"], "edges": ["order>limit"], "token": {"edge": "order>limit", "label": "*gorm.DB"}, "text": "`Limit` is a condition too; still nothing runs."},
    {"nodes": ["find"], "edges": ["limit>find"], "token": {"edge": "limit>find", "label": "*gorm.DB"}, "text": "`Find` is an action, so it is written last."},
    {"nodes": ["sql"], "edges": ["find>sql"], "token": {"edge": "find>sql", "label": "SQL"}, "text": "The SQL is sent to the database right now, at `Find`."}
  ]
}
```

`Model` is actually a condition too, so technically it can go in the middle. `db.Where(...).Model(&User{}).Count(&n)` produces the same SQL. Putting it first is just a habit that makes it easier to read.

`Migrator()` and `DB()` are the exceptions. Both are called **directly on `db`**, without Model or conditions.

## Three kinds of methods

| Kind | What it does | Examples |
| --- | --- | --- |
| **Condition** (builder) | Adds a condition to the query. **Doesn't run anything yet.** Returns `*gorm.DB`. | `Model`, `Table`, `Where`, `Or`, `Not`, `Select`, `Omit`, `Order`, `Limit`, `Offset`, `Group`, `Having`, `Joins`, `Preload`, `Scopes`, `Unscoped`, `WithContext`, `Raw` |
| **Action** (runner) | Sends the SQL to the database **right now**. Always written last. | `Find`, `First`, `Last`, `Take`, `Scan`, `Pluck`, `Count`, `Create`, `Save`, `Update`, `Updates`, `Delete`, `Exec` |
| **Type switch** | Turns what you're holding into another type with its own methods. No longer a `*gorm.DB`. | `Association(...)` → `*gorm.Association`, `DB()` → `*sql.DB`, `Migrator()` → `gorm.Migrator` |

Reading one line:

```go
db.Model(&User{}).Where("first_name LIKE ?", "Joko%").Order("id").Limit(10).Find(&users)
// Model, Where, Order, Limit = conditions (not run yet)
// Find = action (the SQL is sent here)
```

`Raw` is a condition: it only stores the SQL, which runs once you add a `Scan` or `Find` action. `Exec` is an action, so it runs immediately.

## All type switches

| Method | Becomes | Called from | Used for | Methods available afterwards |
| --- | --- | --- | --- | --- |
| `Association("Field")` | `*gorm.Association` | After `Model` (and conditions) | Changing relations | `Find`, `Append`, `Delete`, `Replace`, `Clear`, `Count`, `Unscoped` |
| `Migrator()` | `gorm.Migrator` | Directly on `db` | Changing table structure | `AutoMigrate`, `CreateTable`, `DropTable`, `HasTable`, `AddColumn`, `HasColumn`, `RenameColumn`, `CreateIndex`, ... |
| `DB()` | `*sql.DB` (+ `error`) | Directly on `db` | Configuring the connection pool | `SetMaxOpenConns`, `SetMaxIdleConns`, `SetConnMaxLifetime`, `SetConnMaxIdleTime`, `Ping`, `Close` |
| `Rows()` | `*sql.Rows` (+ `error`) | After `Raw` or conditions | Reading results one row at a time | `Next`, `Close`. Fill a struct with `db.ScanRows(rows, &x)` |
| `Row()` | `*sql.Row` | After `Raw` or conditions | Reading one row straight into variables | `Scan(&a, &b)` |

Examples:

```go
// Association: change relations
db.Model(&product).Association("LikedByUsers").Append(&user)

// Migrator: change table structure
err := db.Migrator().AutoMigrate(&GuestBook{})

// DB(): configure the connection pool
sqlDB, err := db.DB()
sqlDB.SetMaxOpenConns(100)

// Rows(): read results one row at a time
rows, err := db.Raw("select id, name from sample").Rows()
defer rows.Close()
for rows.Next() {
	db.ScanRows(rows, &samples)
}
```

`Rows()` and `Row()` also run the query immediately, so they act as actions too.

**Not type switches:** `WithContext`, `Session`, `Debug`, `Unscoped`, and `Begin` still return `*gorm.DB`, so you can keep chaining conditions. `Transaction(...)` returns `error`, but the `tx` inside it is still a `*gorm.DB`.

## Main rule: conditions can only be added to \*gorm.DB

`Where`, `Order`, `Limit`, and the other conditions are methods of the `*gorm.DB` type. Every condition also **returns** `*gorm.DB`, so you can add another condition to the result right away. That's why we can write `.Where(...).Order(...).Limit(...)` in a chain.

`db` and `tx` (inside `Transaction`) are both `*gorm.DB`, so the same rules apply.

As soon as what you're holding is **no longer** a `*gorm.DB`, conditions can't be added.

### Example with Association

```go
db.Model(&product).Where("first_name LIKE ?", "Joko%").Association("LikedByUsers").Find(&users)
```

| Part | What you're holding afterwards | Can you still add conditions? |
| --- | --- | --- |
| `db` | `*gorm.DB` | Yes |
| `.Model(&product)` | `*gorm.DB` | Yes |
| `.Where(...)` | `*gorm.DB` | Yes |
| `.Association("LikedByUsers")` | `*gorm.Association` | **No** |
| `.Find(&users)` | `error` | No, it's finished |

So `Where` must come **before** `Association`. If you put it after, Go rejects it right away:

```go
db.Model(&product).Association("LikedByUsers").Where("first_name LIKE ?", "Joko%").Find(&users)
// error: type *gorm.Association has no field or method Where
```

`*gorm.Association` only has action methods: `Find`, `Append`, `Delete`, `Replace`, `Clear`, and `Count`. The only exception is `Unscoped()`, which returns `*gorm.Association` again.

### Don't add conditions after an action

```go
db.Find(&users).Where("id = ?", "1") // compiles, but Where has no effect
```

`Find` has already sent `SELECT * FROM users`, so `users` contains **all** users. A `Where` written after it is too late.

### How to check the type in VS Code

Hover over the method name. The last part of the text that appears is the return type:

```go
func (db *gorm.DB) Where(query interface{}, args ...interface{}) (tx *gorm.DB)
//                                                               ^ returns *gorm.DB
func (db *gorm.DB) Association(column string) *gorm.Association
//                                            ^ returns *gorm.Association
```

`(tx *gorm.DB)` means the method returns `*gorm.DB`. `tx` is just a name. If it returns `*gorm.DB`, you can keep chaining conditions after it.

## What actions return

| Action | Returns | How to get the result |
| --- | --- | --- |
| `db.Find`, `First`, `Create`, `Save`, `Updates`, `Delete`, `Count`, `Scan`, `Exec` | `*gorm.DB` | `.Error` for the error, `.RowsAffected` for the row count |
| `Association(...)` + `Find`, `Append`, `Delete`, `Replace`, `Clear` | `error` | Directly: `err := ...` |
| `Association(...).Count()` | `int64` | Directly: `total := ...` |
| `db.Transaction(...)` | `error` | Directly: `err := ...` |

```go
result := db.Create(&user)
result.Error        // nil on success
result.RowsAffected // number of rows written

err := db.Model(&product).Association("LikedByUsers").Append(&user)
total := db.Model(&product).Association("LikedByUsers").Count()

// other db actions: read the result through .Error / .RowsAffected too
err = db.Find(&users).Error                // fill users with all rows
err = db.First(&user, "id = ?", "1").Error // error when nothing is found
err = db.Save(&user).Error                 // save every column of user

// number of rows changed, then rows deleted
n := db.Model(&User{}).Where("id = ?", "5").Updates(User{Password: "rahasia"}).RowsAffected
n = db.Delete(&User{}, "id = ?", "10").RowsAffected

// Raw + Scan and Exec are read through .Error too
err = db.Raw("select id,name from sample").Scan(&samples).Error // fill samples
err = db.Exec("DELETE FROM user_logs").Error                    // SQL with no rows back

// other Association actions: return error directly
err = db.Model(&product).Association("LikedByUsers").Find(&users)    // load who likes it
err = db.Model(&product).Association("LikedByUsers").Delete(&user)   // unlink one user
err = db.Model(&product).Association("LikedByUsers").Replace(&users) // swap the list
err = db.Model(&product).Association("LikedByUsers").Clear()         // unlink everyone

// Transaction: returns error directly
err = db.Transaction(func(tx *gorm.DB) error {
	return tx.Save(&user).Error // an error here rolls the transaction back
})
```

Actions on `db` return `*gorm.DB` only so you can read `.Error` and `.RowsAffected`, not so you can add more conditions.
