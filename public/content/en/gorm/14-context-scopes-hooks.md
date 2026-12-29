Four extra features that aren't related to each other. Learn them one at a time.

| Feature | Purpose |
| --- | --- |
| Context | Sets a time limit on a query |
| Scopes | Stores `Where` conditions so they can be reused |
| Migrator | Creates tables automatically from structs |
| Hooks | Runs code automatically before or after data is saved |

## Context

**The problem:** a stuck query can wait forever.

**The solution:** a context sets a time limit.

```go
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
defer cancel()

err := db.WithContext(ctx).Find(&users).Error
// over 2 seconds → the query is stopped and err contains a timeout error
```

`context.Background()` on its own is an empty context with no time limit, so it doesn't limit anything. To make it useful, wrap it with `context.WithTimeout` or `context.WithCancel`.

## Scopes

**The problem:** the same condition is written over and over in many places.

```go
db.Where("balance > ?", 1000000).Find(&wallets)
db.Model(&Wallet{}).Where("balance > ?", 1000000).Count(&count)
```

**The solution:** put the condition in a function, then use it with `Scopes`.

```go
func SultanWalletBalance(db *gorm.DB) *gorm.DB {
	return db.Where("balance > ?", 1000000)
}

db.Scopes(SultanWalletBalance).Find(&wallets)
db.Model(&Wallet{}).Scopes(SultanWalletBalance).Count(&count)
```

A scope function always has the same shape: it takes a `*gorm.DB` and returns a `*gorm.DB`.

## Migrator

**The problem:** every new table has to be created manually with `CREATE TABLE`.

**The solution:** GORM creates the table from a struct.

**Step 1:** write the struct. For example:

```go
type GuestBook struct {
	ID        int64  `gorm:"primary_key;column:id;autoIncrement"`
	Name      string `gorm:"column:name"`
	Email     string `gorm:"column:email"`
	Message   string `gorm:"column:message"`
	CreatedAt string `gorm:"column:created_at;autoCreateTime"`
	UpdatedAt string `gorm:"column:updated_at;autoCreateTime;autoUpdateTime"`
}

func (g *GuestBook) TableName() string {
	return "guest_books"
}
```

**Step 2:** run the Migrator:

```go
db.Migrator().AutoMigrate(&GuestBook{})
```

If the `guest_books` table doesn't exist yet, GORM runs this SQL:

```sql
CREATE TABLE `guest_books` (
  `id` bigint AUTO_INCREMENT,
  `name` longtext,
  `email` longtext,
  `message` longtext,
  `created_at` longtext,
  `updated_at` longtext,
  PRIMARY KEY (`id`)
)
```

| Struct field | Go type | Table column | MySQL type |
| --- | --- | --- | --- |
| `ID` | `int64` | `id` | `bigint AUTO_INCREMENT`, primary key |
| `Name` | `string` | `name` | `longtext` |
| `Email` | `string` | `email` | `longtext` |
| `Message` | `string` | `message` | `longtext` |
| `CreatedAt` | `string` | `created_at` | `longtext` |
| `UpdatedAt` | `string` | `updated_at` | `longtext` |

The table name comes from `TableName()`, column names from the `column` tag, and column types from the Go field types. `CreatedAt` and `UpdatedAt` become `longtext` because their type in this struct is `string`. With `time.Time`, the column becomes `datetime(3)`.

### If the table already exists

GORM does **not** create a new table. It compares the struct with the table's existing columns and changes only what's different.

| Situation | What GORM does |
| --- | --- |
| The field is in the struct, but the column isn't in the table yet | Adds the column (`ALTER TABLE ... ADD`) |
| Both the field and the column exist, but the types differ (e.g. `size` changed) | Changes the column type (`ALTER TABLE ... MODIFY COLUMN`) |
| Everything already matches | Nothing changes |
| The column is in the table, but the field was removed from the struct | **Left alone.** The column and its data aren't deleted |

Example: the `guest_books` table already exists, then the struct changes. `Name` gets `size:100`, and a new `Phone` field is added:

```go
Name  string `gorm:"column:name;size:100"` // previously no size
// ...
Phone string `gorm:"column:phone"`         // new field
```

`AutoMigrate` runs:

```sql
ALTER TABLE `guest_books` MODIFY COLUMN `name` varchar(100);
ALTER TABLE `guest_books` ADD `phone` longtext;
```

Existing data stays. Existing rows get a `phone` column with an empty value (`NULL`).

```anim
{
  "title": "AutoMigrate: create the table, then change only what differs",
  "layout": "graph",
  "nodes": [
    {"id": "st", "label": "struct", "sub": "`GuestBook`"},
    {"id": "am", "label": "`AutoMigrate`"},
    {"id": "ex", "label": "table exists?", "sub": "`guest_books`", "kind": "decision"},
    {"id": "create", "label": "`CREATE TABLE`", "kind": "end"},
    {"id": "cmp", "label": "compare the struct with the table's columns"},
    {"id": "add", "label": "column missing", "sub": "`ADD`", "kind": "end"},
    {"id": "mod", "label": "type differs", "sub": "`MODIFY COLUMN`", "kind": "end"},
    {"id": "same", "label": "already the same", "sub": "no change", "kind": "end"},
    {"id": "gone", "label": "field removed", "sub": "column left alone", "kind": "end"}
  ],
  "edges": [
    {"from": "st", "to": "am"},
    {"from": "am", "to": "ex"},
    {"from": "ex", "to": "create", "label": "no", "beside": true},
    {"from": "ex", "to": "cmp", "label": "yes"},
    {"from": "cmp", "to": "add"},
    {"from": "cmp", "to": "mod"},
    {"from": "cmp", "to": "same"},
    {"from": "cmp", "to": "gone"}
  ],
  "steps": [
    {"nodes": ["st"], "text": "Step 1: write the struct."},
    {"nodes": ["am"], "edges": ["st>am"], "token": {"edge": "st>am", "label": "struct"}, "text": "Step 2: run `db.Migrator().AutoMigrate(&GuestBook{})`."},
    {"nodes": ["ex", "create"], "edges": ["am>ex", "ex>create"], "token": {"edge": "ex>create", "label": "CREATE TABLE"}, "text": "The `guest_books` table doesn't exist yet, so GORM runs `CREATE TABLE`."},
    {"nodes": ["st"], "text": "Then the struct changes: `Name` gets `size:100`, and there is a new field `Phone`."},
    {"nodes": ["ex", "cmp"], "edges": ["st>am", "am>ex", "ex>cmp"], "token": {"edge": "ex>cmp", "label": "columns"}, "text": "`AutoMigrate` again: the table exists, so GORM doesn't create a new one, it compares the struct with the existing columns."},
    {"nodes": ["add", "mod"], "edges": ["cmp>add", "cmp>mod"], "token": {"edge": "cmp>add", "label": "ALTER TABLE"}, "text": "Only what differs is changed: `ADD phone` for the new field, and `MODIFY COLUMN name varchar(100)` because its type differs."},
    {"nodes": ["same"], "edges": ["cmp>same"], "text": "Columns that already match aren't changed. The old data stays; old rows get a `phone` column holding `NULL`."},
    {"nodes": ["gone"], "edges": ["cmp>gone"], "text": "A column whose field was removed from the struct is left alone: the column and its data are not deleted."}
  ]
}
```

Two things to watch out for:

- **Shrinking a column** can fail if existing data is longer than the new size.
- **Renaming a field** is treated as a new column. The new column is added and the old one stays. To actually rename a column, use `db.Migrator().RenameColumn(&GuestBook{}, "name", "full_name")`.

Column types come from the field types. For example, `string` without `size` becomes `longtext`. Check the struct before running it.

## Hooks

**The problem:** some code has to run every time data is saved, e.g. filling in an ID automatically.

**The solution:** add a method with a special name to the struct. GORM calls it for you.

Hooks are grouped by the action that triggers them:

| Hook | Called on |
| --- | --- |
| `BeforeSave`, `AfterSave` | Create **and** Update |
| `BeforeCreate`, `AfterCreate` | Create only |
| `BeforeUpdate`, `AfterUpdate` | Update only |
| `BeforeDelete`, `AfterDelete` | Delete only |
| `AfterFind` | When data is loaded (`Find`, `First`, and others) |

If the code must run on both Create and Update, use `Save`. If it should only run when new data is created, use `Create`.

```go
func (u *User) BeforeCreate(db *gorm.DB) error {
	if u.ID == "" {
		u.ID = "user-" + time.Now().Format("20060102150405")
	}
	return nil
}
```

What happens when `db.Create(&user)` is called:

1. GORM calls `BeforeCreate` first.
2. If `ID` is empty, it's filled in automatically.
3. Then the INSERT runs.

If the method returns an error, the INSERT is cancelled.

### All hook types

There are 9 hooks. They're all written the same way; only the name differs:

```go
func (u *User) NamaHook(tx *gorm.DB) error {
	// return nil to continue, return an error to cancel
	return nil
}
```

The call order for each action:

| Action | Call order |
| --- | --- |
| `Create` | `BeforeSave` → `BeforeCreate` → **INSERT** → `AfterCreate` → `AfterSave` |
| `Update`, `Updates`, `Save` (record already has an ID) | `BeforeSave` → `BeforeUpdate` → **UPDATE** → `AfterUpdate` → `AfterSave` |
| `Delete` | `BeforeDelete` → **DELETE** → `AfterDelete` |
| `Find`, `First`, `Take`, ... | **SELECT** → `AfterFind` (called once for each row) |

`BeforeSave` and `AfterSave` are called on Create **and** on Update. Use them when some code has to run for both actions.

```anim
{
  "title": "The hook order on Create",
  "layout": "flow",
  "nodes": [
    {"id": "bs", "label": "`BeforeSave`"},
    {"id": "bc", "label": "`BeforeCreate`"},
    {"id": "ins", "label": "INSERT"},
    {"id": "ac", "label": "`AfterCreate`"},
    {"id": "as", "label": "`AfterSave`"}
  ],
  "edges": [
    {"from": "bs", "to": "bc"},
    {"from": "bc", "to": "ins"},
    {"from": "ins", "to": "ac"},
    {"from": "ac", "to": "as"}
  ],
  "steps": [
    {"nodes": ["bs"], "text": "`db.Create(&user)` calls `BeforeSave` first, for example to tidy the first name."},
    {"nodes": ["bc"], "edges": ["bs>bc"], "token": {"edge": "bs>bc", "label": "user"}, "text": "Then `BeforeCreate`, for example to fill `ID` if it is empty."},
    {"nodes": ["ins"], "edges": ["bc>ins"], "token": {"edge": "bc>ins", "label": "user"}, "text": "Only then the INSERT to the database."},
    {"nodes": ["ac"], "edges": ["ins>ac"], "token": {"edge": "ins>ac", "label": "user"}, "text": "`AfterCreate`, for example writing to `user_logs` through `tx`, in the same transaction."},
    {"nodes": ["as"], "edges": ["ac>as"], "token": {"edge": "ac>as", "label": "user"}, "text": "Last, `AfterSave`, for example clearing the user's cache."},
    {"nodes": ["bc"], "text": "If `BeforeCreate` returns an error, the INSERT does not run, and `AfterCreate` and `AfterSave` are not called."}
  ]
}
```

### An example of each hook

The examples below use the User, Wallet, UserLog, and Address structs from the previous tabs. When a hook writes to another table through `tx`, that write is part of the same transaction as the main action. So if that write fails, the main action is cancelled too.

#### 1. BeforeSave: before Create and Update

Trim the first name before saving:

```go
func (u *User) BeforeSave(tx *gorm.DB) error {
	u.Name.FirstName = strings.TrimSpace(u.Name.FirstName)
	return nil
}

db.Create(&User{ID: "60", Name: Name{FirstName: "  Budi  "}})
// INSERT INTO users (..., first_name, ...) VALUES (..., 'Budi', ...)
```

Leading and trailing spaces are removed before the INSERT. Because this is `BeforeSave`, the hook also runs on `Save` and `Update`.

#### 2. BeforeCreate: before INSERT

Fill in the ID automatically if it's empty (same as the example at the start of the Hooks section):

```go
func (u *User) BeforeCreate(tx *gorm.DB) error {
	if u.ID == "" {
		u.ID = "user-" + time.Now().Format("20060102150405")
	}
	return nil
}
```

The difference from `BeforeSave`: this hook only runs on Create, not on Update.

#### 3. AfterCreate: after INSERT

Log to the `user_logs` table every time a new user is created:

```go
func (u *User) AfterCreate(tx *gorm.DB) error {
	return tx.Create(&UserLog{UserId: u.ID, Action: "Create"}).Error
}
```

After user 60 is created, GORM also runs `INSERT INTO user_logs (user_id, action, ...) VALUES ('60', 'Create', ...)`. Use `tx`, not `db`, so the log and the user are in one transaction. If writing the log fails, the user isn't created either.

#### 4. BeforeUpdate: before UPDATE

Reject a negative balance:

```go
func (w *Wallet) BeforeUpdate(tx *gorm.DB) error {
	if w.Balance < 0 {
		return errors.New("saldo tidak boleh minus")
	}
	return nil
}

err := db.Save(&Wallet{ID: "60", UserId: "60", Balance: -5}).Error
// err: saldo tidak boleh minus, the UPDATE is not run
```

**Careful:** `w` is the struct you pass to GORM. With `Save(&wallet)`, that struct holds the new values, so the check works. With `db.Model(&wallet).Update("balance", -5)`, the value -5 isn't in the `w` struct, so the check **passes** and the UPDATE still runs.

#### 5. AfterUpdate: after UPDATE

```go
func (w *Wallet) AfterUpdate(tx *gorm.DB) error {
	return tx.Create(&UserLog{UserId: w.UserId, Action: "Update Wallet"}).Error
}

// Updates also calls BeforeUpdate and AfterUpdate
var wallet Wallet
db.First(&wallet, "id = ?", "60")
db.Model(&wallet).Updates(Wallet{Balance: 2000000}) // an "Update Wallet" log is written too
```

Every time a wallet is successfully updated, a new entry is added to `user_logs`. If `BeforeUpdate` rejects the update, `AfterUpdate` isn't called.

#### 6. AfterSave: after Create and Update

```go
func (u *User) AfterSave(tx *gorm.DB) error {
	fmt.Println("hapus cache user", u.ID)
	return nil
}
```

In a real application, this is usually where the cache is cleared so the displayed data is always up to date. This hook runs after both Create and Update.

#### 7. BeforeDelete: before DELETE

```go
func (u *User) BeforeDelete(tx *gorm.DB) error {
	if u.ID == "1" {
		return errors.New("user admin tidak boleh dihapus")
	}
	return nil
}

err := db.Delete(&User{ID: "1"}).Error
// err: user admin tidak boleh dihapus, the DELETE is not run
```

This hook can only check anything if the struct contains an ID (see the note below).

#### 8. AfterDelete: after DELETE

Delete the addresses of the user that was just deleted:

```go
func (u *User) AfterDelete(tx *gorm.DB) error {
	return tx.Where("user_id = ?", u.ID).Delete(&Address{}).Error
}

db.Delete(&User{ID: "60"})
// DELETE FROM users WHERE id = '60'
// DELETE FROM addresses WHERE user_id = '60'
```

#### 9. AfterFind: after SELECT, for each row

```go
func (u *User) AfterFind(tx *gorm.DB) error {
	u.Information = "Halo " + u.Name.FirstName
	return nil
}

var users []User
db.Find(&users)
// user 1 → Information = "Halo Joko"

var user User
db.Take(&user, "id = ?", "1") // Take also calls AfterFind
// user.Information = "Halo Joko"
```

`Information` has the `gorm:"-"` tag, so there's no column for it in the table. `AfterFind` fills it in every time data is loaded. There is no `BeforeFind`.

### Things to watch out for

- **An error cancels the action.** If `BeforeCreate` returns `errors.New("ditolak")`, the INSERT doesn't run, `AfterCreate` and `AfterSave` aren't called, and `.Error` contains `ditolak`.
- **`UpdateColumn` and `UpdateColumns` don't call any hooks.** Use them when you actually want to skip hooks.
- **Disabling all hooks for one statement:** `db.Session(&gorm.Session{SkipHooks: true}).Create(&user)`.
- **`Delete` with a condition:** `db.Delete(&User{}, "id = ?", "1")` still calls `BeforeDelete`, but the struct is empty (`ID` = `""`). As a result, the hook doesn't know which record is being deleted. If the hook needs the data, load it first with `First`, then call `db.Delete(&user)`.
