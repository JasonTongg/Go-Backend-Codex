A quick-lookup summary of GORM syntax. Each section shows several syntax versions for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, hover over a card to peek at the explanation. Cards marked ★ with a coloured border are the recommended version. The full explanation is in each chapter.

All SQL on this page comes from GORM v1.31 with the PostgreSQL driver (`gorm.io/driver/postgres`), recorded while the queries ran on PostgreSQL 16. GORM turns every `?` you write into a PostgreSQL placeholder `$1`, `$2`, and so on. `LIMIT` and `OFFSET` numbers are sent as placeholders too.

```guide
{
  "q": "What do you need code for?",
  "options": [
    {
      "label": "Saving new data",
      "hint": "Create · CreateInBatches · FirstOrCreate",
      "q": "What does the data look like?",
      "options": [
        {
          "label": "Just one row",
          "hint": "Create",
          "cards": [
            "Create (INSERT) / One row ★"
          ]
        },
        {
          "label": "Many rows at once",
          "hint": "Create(&users)",
          "cards": [
            "Create (INSERT) / Many rows at once ★"
          ]
        },
        {
          "label": "A very large amount, cut into parts",
          "hint": "CreateInBatches",
          "cards": [
            "Create (INSERT) / Split into batches"
          ]
        },
        {
          "label": "Only fill some columns",
          "hint": "Select + Create",
          "cards": [
            "Create (INSERT) / Only some columns"
          ]
        },
        {
          "label": "Fill every column except a few",
          "hint": "Omit + Create",
          "cards": [
            "Create (INSERT) / All except some columns"
          ]
        },
        {
          "label": "The data is still a map",
          "hint": "Model + Create(map)",
          "cards": [
            "Create (INSERT) / From a map"
          ]
        },
        {
          "label": "The row may already exist",
          "hint": "FirstOrCreate · Assign · OnConflict",
          "q": "If it already exists, what then?",
          "options": [
            {
              "label": "Just fetch it, do not duplicate",
              "hint": "Where + Attrs + FirstOrCreate",
              "cards": [
                "Create (INSERT) / Get or create"
              ]
            },
            {
              "label": "Fetch and update it, or create if missing",
              "hint": "Where + Assign + FirstOrCreate",
              "cards": [
                "Create (INSERT) / Get and update, or create"
              ]
            },
            {
              "label": "Overwrite with the new data",
              "hint": "clause.OnConflict + Create",
              "cards": [
                "Create (INSERT) / Upsert"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Getting one row",
      "hint": "First · Take · Last",
      "q": "What do you know about the row?",
      "options": [
        {
          "label": "Its id",
          "hint": "First(&user, id)",
          "cards": [
            "Get one row / By id ★"
          ]
        },
        {
          "label": "A condition, such as an email",
          "hint": "Where + First",
          "cards": [
            "Get one row / With a condition ★",
            "Get one row / Condition inside First"
          ]
        },
        {
          "label": "No ordering needed",
          "hint": "Take",
          "cards": [
            "Get one row / Without ORDER BY"
          ]
        },
        {
          "label": "I want the last row",
          "hint": "Last",
          "cards": [
            "Get one row / The last row"
          ]
        }
      ]
    },
    {
      "label": "Finding many rows with conditions",
      "hint": "Where · Find · Or · Not · In",
      "q": "What kind of condition?",
      "options": [
        {
          "label": "Write the condition myself with ?",
          "hint": "Where(\"... = ?\") + Find",
          "cards": [
            "Get many rows with conditions / String with ? ★"
          ]
        },
        {
          "label": "Match against a struct or a map",
          "hint": "Where(User{}) · Where(map)",
          "cards": [
            "Get many rows with conditions / Struct",
            "Get many rows with conditions / Map"
          ]
        },
        {
          "label": "The value is one of a list",
          "hint": "Where(\"id IN ?\") · Find(&u, ids)",
          "cards": [
            "Get many rows with conditions / IN",
            "Get many rows with conditions / List of primary keys"
          ]
        },
        {
          "label": "Searching for similar text",
          "hint": "ILIKE · LIKE",
          "cards": [
            "Get many rows with conditions / ILIKE / LIKE"
          ]
        },
        {
          "label": "Any one of the conditions may match",
          "hint": "Where + Or",
          "cards": [
            "Get many rows with conditions / OR"
          ]
        },
        {
          "label": "The opposite of a condition",
          "hint": "Not",
          "cards": [
            "Get many rows with conditions / NOT"
          ]
        },
        {
          "label": "Nested AND and OR together",
          "hint": "Where(db.Where().Or())",
          "cards": [
            "Get many rows with conditions / Parentheses: AND (... OR ...)"
          ]
        },
        {
          "label": "Filters that may be empty, from user input",
          "hint": "if + q.Where · Count + Find",
          "cards": [
            "Get many rows with conditions / Optional filters ★"
          ]
        }
      ]
    },
    {
      "label": "Choosing columns and paging",
      "hint": "Select · Pluck · Limit · Offset",
      "q": "Which one?",
      "options": [
        {
          "label": "Fetching only some columns",
          "hint": "Select · Pluck · Distinct",
          "q": "Where should the result go?",
          "options": [
            {
              "label": "Just list the column names",
              "hint": "Select(\"name\", \"email\")",
              "cards": [
                "Choose columns (SELECT) / List the columns"
              ]
            },
            {
              "label": "In a small dedicated struct",
              "hint": "Model + Select + Find(&views)",
              "cards": [
                "Choose columns (SELECT) / Small struct ★"
              ]
            },
            {
              "label": "One column only, as a slice",
              "hint": "Pluck",
              "cards": [
                "Choose columns (SELECT) / One column into a slice ★"
              ]
            },
            {
              "label": "One column without duplicates",
              "hint": "Distinct + Pluck",
              "cards": [
                "Choose columns (SELECT) / Without duplicates"
              ]
            }
          ]
        },
        {
          "label": "Splitting results into pages",
          "hint": "Limit + Offset · keyset",
          "q": "What kind of pages?",
          "options": [
            {
              "label": "Numbered pages, jump to any page",
              "hint": "Order + Limit + Offset",
              "cards": [
                "Ordering and pagination / OFFSET ★"
              ]
            },
            {
              "label": "Endless scroll or very large data",
              "hint": "Where(\"id < ?\") + Order + Limit",
              "cards": [
                "Ordering and pagination / Keyset (cursor)"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Counting and summarising data",
      "hint": "Count · Group · Having · Scan",
      "q": "What do you want to count?",
      "options": [
        {
          "label": "The number of rows",
          "hint": "Model + Where + Count",
          "cards": [
            "Count, Group, and aggregation / Count rows ★"
          ]
        },
        {
          "label": "A total or average per group",
          "hint": "Select + Group + Having + Scan",
          "cards": [
            "Count, Group, and aggregation / GROUP BY into a struct ★"
          ]
        }
      ]
    },
    {
      "label": "Getting data from related tables",
      "hint": "Preload · Joins · InnerJoins",
      "q": "How should it be combined?",
      "options": [
        {
          "label": "Fill the relation field with a separate query",
          "hint": "Preload",
          "q": "Does the relation need filtering?",
          "options": [
            {
              "label": "No, take everything",
              "hint": "Preload(\"Orders\")",
              "cards": [
                "Get related data / Preload ★"
              ]
            },
            {
              "label": "Yes, only some of it",
              "hint": "Preload(\"Orders\", cond)",
              "cards": [
                "Get related data / Preload with a condition"
              ]
            }
          ]
        },
        {
          "label": "Join the tables in one query",
          "hint": "Joins · InnerJoins · JOIN",
          "q": "What about rows with no relation?",
          "options": [
            {
              "label": "Still show them",
              "hint": "Joins(\"Company\")",
              "cards": [
                "Get related data / Joins ★"
              ]
            },
            {
              "label": "Leave them out",
              "hint": "InnerJoins(\"Company\")",
              "cards": [
                "Get related data / InnerJoins"
              ]
            },
            {
              "label": "I write the JOIN myself",
              "hint": "Joins(\"JOIN ... ON ...\")",
              "cards": [
                "Get related data / Manual JOIN"
              ]
            }
          ]
        }
      ]
    },
    {
      "label": "Changing data",
      "hint": "Save · Update · Updates · gorm.Expr",
      "q": "What do you want to change?",
      "options": [
        {
          "label": "All columns of a loaded row",
          "hint": "Save",
          "cards": [
            "Update / Save: all columns"
          ]
        },
        {
          "label": "One column",
          "hint": "Model + Update",
          "cards": [
            "Update / One column ★"
          ]
        },
        {
          "label": "Several columns",
          "hint": "Updates · Select",
          "cards": [
            "Update / Several columns from a struct",
            "Update / Several columns from a map ★",
            "Update / Struct + Select"
          ]
        },
        {
          "label": "Many rows at once by a condition",
          "hint": "Model + Where + Update",
          "cards": [
            "Update / By condition ★"
          ]
        },
        {
          "label": "The new value is computed from the old one",
          "hint": "gorm.Expr",
          "cards": [
            "Update / Compute in the database ★"
          ]
        },
        {
          "label": "Without touching updated_at",
          "hint": "UpdateColumn",
          "cards": [
            "Update / Without updated_at"
          ]
        }
      ]
    },
    {
      "label": "Deleting data",
      "hint": "Delete · Unscoped",
      "q": "Which rows?",
      "options": [
        {
          "label": "A row I already loaded",
          "hint": "Delete(&user)",
          "cards": [
            "Delete / Delete a loaded row ★"
          ]
        },
        {
          "label": "One row by id",
          "hint": "Delete(&User{}, id)",
          "cards": [
            "Delete / By id ★"
          ]
        },
        {
          "label": "Every row matching a condition",
          "hint": "Where + Delete",
          "cards": [
            "Delete / By condition"
          ]
        },
        {
          "label": "Include rows that are already deleted",
          "hint": "Unscoped + Find",
          "cards": [
            "Delete / Include deleted rows"
          ]
        },
        {
          "label": "Remove it from the table for good",
          "hint": "Unscoped + Delete",
          "cards": [
            "Delete / Permanent delete"
          ]
        }
      ]
    },
    {
      "label": "Raw SQL and transactions",
      "hint": "Raw · Exec · Transaction",
      "q": "What do you need?",
      "options": [
        {
          "label": "Write my own SELECT",
          "hint": "Raw + Scan",
          "cards": [
            "Raw SQL / SELECT into a struct ★"
          ]
        },
        {
          "label": "Write SQL with named parameters",
          "hint": "Raw + sql.Named",
          "cards": [
            "Raw SQL / Named parameters"
          ]
        },
        {
          "label": "Run my own INSERT, UPDATE or DELETE",
          "hint": "Exec",
          "cards": [
            "Raw SQL / INSERT / UPDATE / DELETE ★"
          ]
        },
        {
          "label": "Several steps must all succeed, automatic rollback",
          "hint": "db.Transaction",
          "cards": [
            "Transaction / Callback ★"
          ]
        },
        {
          "label": "Several steps, with commit and rollback done by hand",
          "hint": "Begin · Commit · Rollback",
          "cards": [
            "Transaction / Manual"
          ]
        }
      ]
    }
  ]
}
```

## Models used

```go
type Company struct {
	ID   uint
	Name string `gorm:"size:100;uniqueIndex"`
}

type Order struct {
	ID     uint
	UserID uint
	Total  int64
}

type User struct {
	ID        uint
	Name      string `gorm:"size:100"`
	Email     string `gorm:"size:100;uniqueIndex"`
	Age       int
	Active    bool
	CompanyID *uint // pointer so it can be NULL (a user without a company)
	Company   Company
	Orders    []Order
	CreatedAt time.Time
	UpdatedAt time.Time
	DeletedAt gorm.DeletedAt `gorm:"index"` // soft delete
}

// small structs for query results
type UserView struct {
	ID   uint
	Name string
}

type CompanyTotal struct {
	CompanyID uint
	Total     int64
}
```

Because `User` has `DeletedAt`, GORM automatically adds `AND users.deleted_at IS NULL` to every SELECT, UPDATE, and DELETE. To keep things short, that part is left out of the SQL comments below. The double quotes around table and column names (GORM writes `"users"."id"`) are also left out, except in the Joins part, where they matter.

## Create (INSERT)

**What it is for:** saving new data, such as user sign-up, creating an order, or importing data from a CSV file.

**Input:** the data to save usually comes from a form or an API request body. In these examples it is:

`name`, `email`, `age` (used to build `user`)

| name | email | age |
|---|---|---|
| Andi | andi@mail.com | 25 |

`users` (`[]User`, for example read from a CSV file)

| Name | Email | Age |
|---|---|---|
| Budi | budi@mail.com | 30 |
| Cici | cici@mail.com | 22 |
| Dodi | dodi@mail.com | 28 |

`n` = 2 (batch size).

<div class="versions">

#### One row ★

`Create` builds one INSERT from every struct field. Zero-value fields (such as `Age` 0) are still sent as 0, not as the database DEFAULT.

- Pass a **pointer** (`&user`) so GORM can write back `user.ID` (from `RETURNING id`), `CreatedAt`, and `UpdatedAt`.
- `BeforeCreate`/`AfterCreate` hooks on the model run too.

**Use it when:** saving one row from a form or API request. This is the standard way.

**Watch out:** if the email already exists (UNIQUE), you get the error `duplicate key value violates unique constraint "idx_users_email" (SQLSTATE 23505)`. Check `err`; do not assume it worked.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Create(&user).Error
// INSERT INTO users
//   (name,email,age,active,company_id,
//   created_at,updated_at,deleted_at)
// VALUES
//   ('Andi','andi@mail.com',25,false,NULL,
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00',NULL)
// RETURNING id
// user.ID is filled from RETURNING id, here
// 1
```

#### Many rows at once ★

The slice is sent in **one** INSERT with many `VALUES`. Afterwards every element's `ID` is filled in, and hooks run for every element.

**Use it when:** saving tens to hundreds of rows at once, such as order items. Much faster than `Create` inside a loop (one query instead of N).

**Watch out:** an empty slice returns the error `empty slice found`, so check `len(users) > 0` first. If one row fails (a duplicate email, say), the whole INSERT fails.

```go
// users = the 3 rows in the Input table
// (Budi, Cici, Dodi)
err := db.Create(&users).Error
// INSERT INTO users (name,email,age,...)
//   VALUES
//   ('Budi','budi@mail.com',30,...),
//   ('Cici','cici@mail.com',22,...),
//   ('Dodi','dodi@mail.com',28,...)
// RETURNING id
// afterwards the IDs are filled in:
// users[0].ID = 2,
// users[1].ID = 3, users[2].ID = 4
```

#### Split into batches

Like "Many rows at once", but the slice is cut every `n` rows and each piece is sent as one INSERT.

- All batches run inside **one transaction**. If batch 2 fails, batch 1 is rolled back too, so no half-imported data is left.
- Common values for `n`: 100 to 1000.

**Use it when:** importing thousands of rows (CSV, sync). One INSERT in PostgreSQL can have at most 65535 placeholders. With 8 columns per row, 9000 rows (72000 placeholders) in one INSERT are rejected with `extended protocol limited to 65535 parameters`.

```go
// n = 2, users = 3 rows (Budi, Cici, Dodi)
err := db.CreateInBatches(&users, n).Error
// INSERT INTO users (...) VALUES
//   ('Budi',...),('Cici',...) RETURNING id
// INSERT INTO users (...) VALUES
//   ('Dodi',...) RETURNING id
```

#### Only some columns

`Select` limits the columns in the INSERT. Names can be Go field names (`"Name"`) or column names (`"name"`). `created_at`/`updated_at` are still filled automatically by GORM.

**Use it when:** the other columns must use the database DEFAULT, such as `status DEFAULT 'pending'` or `active DEFAULT 1`. Without `Select`, GORM sends the zero value (`""`, `false`) and the DEFAULT is never used.

**Watch out:** a NOT NULL column without a DEFAULT that you leave out makes the INSERT fail.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Select("Name", "Email").
	Create(&user).Error
// INSERT INTO users
//   (name,email,created_at,updated_at)
// VALUES ('Andi','andi@mail.com',
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00')
// RETURNING id
// age (25) is not sent: the age column
// uses the database DEFAULT (no DEFAULT:
// NULL)
```

#### All except some columns

`Omit` is the opposite of `Select`: every field is sent except the listed ones.

- `Omit("Company")` stops the relation from being saved.
- `Omit(clause.Associations)` stops **all** relations from being saved.

**Use it when:** only one or two columns must use their DEFAULT, or you set `CompanyID` yourself and do not want GORM to INSERT into `companies` as well.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Omit("Age").Create(&user).Error
// INSERT INTO users
//   (name,email,active,company_id,
//   created_at,updated_at,deleted_at)
// VALUES
//   ('Andi','andi@mail.com',false,NULL,
//   '2026-12-16 10:00:00','2026-12-16
//   10:00:00',NULL)
// RETURNING id
```

#### From a map

The data comes from a `map[string]any`. The keys are **column names**. `Model(&User{})` tells GORM the table name (`users`).

Differences from a struct:

- `created_at` and `updated_at` are **not** filled automatically. Add them to the map yourself if needed.
- Hooks do not run. The new ID from `RETURNING id` is put into the map under the key `"id"`, so keep the map in a variable if you need that ID.

**Use it when:** the table has no struct, such as a many-to-many join table, or the columns are only known at run time.

```go
err := db.Model(&User{}).
	Create(map[string]any{
		"name":  name,
		"email": email,
	}).Error
// INSERT INTO users (email,name)
// VALUES ('andi@mail.com','Andi')
//   RETURNING id
// created_at and updated_at are not filled
// in
```

#### Get or create

Looks the row up first, and creates it only if it is not found.

- `Where(User{Email: email})`: the search condition. Its values are **also** saved when a new row is created (the email is filled in automatically).
- `Attrs(User{Name: name})`: extra values used **only when creating** a new row. They are not part of the WHERE.
- If the row **is found**, `Attrs` is ignored: `user` holds the database data as it is, and there is no UPDATE.

Example: `andi@mail.com` does not exist yet → INSERT with that email and the name from `Attrs`. It already exists → `user` holds the old name from the database.

**Use it when:** "get it if it exists, create it if not", such as tags, categories, or users from a Google login.

**Watch out:** these are two separate queries. Two concurrent requests can both miss and both INSERT. A UNIQUE column rejects the second one with `duplicate key value violates unique constraint`, so still check `err`.

```go
var user User
err := db.Where(User{Email: email}).
	Attrs(User{Name: name}).
	FirstOrCreate(&user).Error
// 1. SELECT * FROM users
//    WHERE users.email = 'andi@mail.com'
//    ORDER BY users.id LIMIT 1
// 2a. not found: INSERT INTO users
// (name,email,age,...)
//     VALUES ('Andi','andi@mail.com',0,...)
//     RETURNING id
//     name from Attrs, email from Where
// 2b. found: no more queries,
//     user holds the existing row from the
//     database
```

#### Get and update, or create

Like "Get or create", but with `Assign` instead of `Attrs`.

- `Assign(User{Name: name})` is **always** applied. If the row is found, GORM runs an UPDATE for those columns. If not, the values go into the INSERT.
- In short: `Attrs` = starting values for new rows, `Assign` = values that must hold for both old and new rows.

**Use it when:** data must be refreshed on every login or sync, such as a name and profile photo from Google that can change.

**Watch out:** like `Attrs`, this is not one atomic query. For bulk sync, use upsert.

```go
var user User
err := db.Where(User{Email: email}).
	Assign(User{Name: name}).
	FirstOrCreate(&user).Error
// 1. SELECT * FROM users
//    WHERE users.email = 'andi@mail.com'
//    ORDER BY users.id LIMIT 1
// 2a. found (id 1): UPDATE users
//     SET
//     name='Andi',updated_at='2026-12-16
//     10:00:00'
//     WHERE users.email = 'andi@mail.com'
//     AND id = 1
// 2b. not found: INSERT INTO users
// (name,email,...)
//     VALUES ('Andi','andi@mail.com',...)
//     RETURNING id
```

#### Upsert

One INSERT with `ON CONFLICT (email) DO UPDATE` added. The database itself decides whether to insert or update.

- `Columns`: the UNIQUE column checked for a clash, which becomes `ON CONFLICT (email)`. In PostgreSQL this part is **required**: without `Columns` the query is rejected with `ON CONFLICT DO UPDATE requires inference specification or constraint name`.
- `DoUpdates`: the columns updated on a clash. `AssignmentColumns` takes their values from the data you just sent (`excluded.name`, `excluded.age`).
- `RETURNING id` fills `user.ID`, both for a new row and for an existing row that was updated.

**Use it when:** syncing or re-importing data that may already exist. Safe under concurrent calls because it is a single query.

**Watch out:** the columns in `Columns` must have a UNIQUE or PRIMARY KEY index. Otherwise PostgreSQL rejects the query with `there is no unique or exclusion constraint matching the ON CONFLICT specification`. An upsert that ends as an UPDATE still uses up one number from the id sequence, so the next new row's id can skip ahead. Details in the Clause chapter.

```go
user := User{
	Name:  name,
	Email: email,
	Age:   age,
}
err := db.Clauses(clause.OnConflict{
	Columns: []clause.Column{
		{Name: "email"},
	},
	DoUpdates: clause.AssignmentColumns(
		[]string{"name", "age"},
	),
}).Create(&user).Error
// INSERT INTO users (name,email,age,...)
// VALUES ('Andi','andi@mail.com',25,...)
// ON CONFLICT (email) DO UPDATE SET
//   name=excluded.name,age=excluded.age
// RETURNING id
// andi@mail.com does not exist yet: a new
// row is created
// it already exists: that row is updated,
// name becomes Andi and age becomes 25
```

</div>

**Result:** the `users` table after running the "One row" card and then the "Many rows at once" card:

| id | name | email | age | active | created_at |
|---|---|---|---|---|---|
| 1 | Andi | andi@mail.com | 25 | false | 2026-12-16 10:00:00+00 |
| 2 | Budi | budi@mail.com | 30 | false | 2026-12-16 10:00:00+00 |
| 3 | Cici | cici@mail.com | 22 | false | 2026-12-16 10:00:00+00 |
| 4 | Dodi | dodi@mail.com | 28 | false | 2026-12-16 10:00:00+00 |

`id` comes from the PostgreSQL sequence (`users_id_seq`). `updated_at` equals `created_at`, and `company_id` and `deleted_at` are NULL. `active` is false because the struct did not set it (the zero value of `bool`).

**Recommendation:** use "One row" or "Many rows at once". For "create if missing" that can be called concurrently, use upsert instead of `FirstOrCreate`.

If the struct has a filled relation (for example `user.Company.Name`), `Create` saves the relation first: `INSERT INTO companies (name) VALUES (...) ON CONFLICT DO NOTHING RETURNING id`, then fills `company_id` on the user with that id. Watch out: if a company with that name already exists, `DO NOTHING` returns no id, so `company_id` becomes 0 and the user INSERT fails with `violates foreign key constraint "fk_users_company"`. For an existing company, set `CompanyID` yourself and use `Omit("Company")`.

## Get one row

**What it is for:** detail pages (`GET /users/:id`), login (look up by email), checking whether a row exists.

**Input:** `id` = user id, `email` = email to look up. **Result:** `var user User`.

<div class="versions">

#### By id ★

`First(&user, id)` looks up by primary key. A number as the second argument becomes `WHERE users.id = $1` automatically.

- `First` always adds `ORDER BY` primary key and `LIMIT 1`.
- If nothing is found, `err` holds `gorm.ErrRecordNotFound`.

**Use it when:** a detail page or a `GET /users/:id` endpoint.

**Watch out:** when there is no row, `user` still holds zero values. Always check `err` before using `user`.

```go
err := db.First(&user, id).Error
// SELECT * FROM users WHERE users.id = $1
//   ORDER BY users.id LIMIT $2
```

#### With a condition ★

`Where` writes the condition, then `First` takes the first matching row (ordered by id).

- Values go through `?`, so it is safe from SQL injection.
- Several `Where` calls can be chained; they are joined with AND.

**Use it when:** looking up by a column other than id, such as login by email, or an order that belongs to a given user (`Where("id = ? AND user_id = ?", ...)`).

```go
err := db.Where("email = ?", email).
	First(&user).Error
// SELECT * FROM users WHERE email = $1
//   ORDER BY users.id LIMIT $2
```

#### Condition inside First

The condition is written directly as an argument to `First`. The SQL is exactly the same as the `Where(...).First(...)` version.

**Use it when:** there is a single condition and you want shorter code.

**Watch out:** with more than one condition, the `Where` version is easier to read and can be built step by step.

```go
err := db.First(
	&user,
	"email = ?",
	email,
).Error
// SELECT * FROM users WHERE email = $1
//   ORDER BY users.id LIMIT $2
```

#### Without ORDER BY

`Take` is like `First`, but without `ORDER BY`. The database returns whichever matching row it finds.

**Use it when:** the column is UNIQUE (email, username, voucher code), so there is only one match. Without ORDER BY the query is slightly lighter.

**Watch out:** do not use `Take` for conditions that can match many rows. The row you get can differ from run to run.

```go
err := db.Where("email = ?", email).
	Take(&user).Error
// SELECT * FROM users
//   WHERE email = $1 LIMIT $2
```

#### The last row

`Last` orders the primary key from largest to smallest (`ORDER BY id DESC`) and takes one row.

**Use it when:** you need the most recently created row, such as a user's latest order (`Where("user_id = ?", id).Last(&order)`).

**Watch out:** "last" here means the largest id. If you mean the newest time in another column, use `Order("created_at DESC").First(...)`.

```go
err := db.Last(&user).Error
// SELECT * FROM users
//   ORDER BY users.id DESC LIMIT $1
```

</div>

**Recommendation:** `First`. All three (`First`, `Take`, `Last`) return the error `gorm.ErrRecordNotFound` when there is no row. Check it with `errors.Is(err, gorm.ErrRecordNotFound)` to answer with a 404.

Be careful when reusing a variable: if `user.ID` already holds 3, `db.First(&user)` becomes `WHERE users.id = 3`. Use a new variable (`var user User`) for each lookup.

## Get many rows with conditions

**What it is for:** list pages, search, filters from the query string (`?active=true&min_age=18`).

**Input:** `minAge` = minimum age, `name` = name, `ids` = `[]uint`, `kw` = keyword. **Result:** `var users []User`.

<div class="versions">

#### String with ? ★

The condition is written like normal SQL. Each `?` is replaced by the next argument, in order.

- The driver sends the values separately from the SQL, so user input cannot change the query.
- Any operator works: `>`, `<`, `BETWEEN ? AND ?`, `DATE(created_at) = ?`.

**Use it when:** almost any condition. The clearest, because the SQL is visible as it is.

**Watch out:** never join input in with `+` (`"name = '" + name + "'"`). That opens an SQL injection hole.

```go
err := db.Where(
	"age >= ? AND active = ?",
	minAge,
	true,
).Find(&users).Error
// SELECT * FROM users
//   WHERE (age >= $1 AND active = $2)
```

#### Struct

GORM turns every filled field into `column = ?`, joined with AND.

- Zero-value fields (`0`, `""`, `false`, `nil`) are **ignored**, because GORM cannot tell "deliberately 0" from "not set".
- In this example `Age: 0` disappears, so the query matches every age.

**Use it when:** matching values that are never zero, such as a name or email.

**Watch out:** filters like `Active: false` or `Age: 0` do nothing. Use a map or a string for those values.

```go
err := db.Where(&User{Name: name, Age: 0}).
	Find(&users).Error
// SELECT * FROM users WHERE users.name = $1
// age = 0 is gone from the WHERE
```

#### Map

Every key becomes `column = ?`, joined with AND. Unlike a struct, **every** key is used, zero values included.

- Keys are column names (`"age"`), not Go field names.
- The conditions appear in the SQL in alphabetical key order.

**Use it when:** `=` matches whose values can be 0/false, or conditions built dynamically from input (`filters["active"] = false`).

```go
err := db.Where(map[string]any{
	"name": name,
	"age":  0,
}).Find(&users).Error
// SELECT * FROM users
//   WHERE (users.age = $1 AND users.name =
//   $2)
```

#### IN

A slice in the `?` position is turned into a `($1,$2,$3)` list of the right length.

**Use it when:** fetching many rows by a list of ids, such as ids from `?ids=1,2,3` or from another query.

**Watch out:** an empty slice becomes `IN (NULL)` and always returns nothing (no error). If an empty slice means "no filter", skip the `Where`.

```go
err := db.Where("id IN ?", ids).
	Find(&users).Error
// SELECT * FROM users
//   WHERE id IN ($1,$2,$3)
```

#### List of primary keys

The id slice is passed straight as `Find`'s second argument. GORM knows it is the primary key and builds `users.id IN (...)`.

**Use it when:** you only filter by id, with no other condition. Shorter than `Where("id IN ?", ids)`.

**Watch out:** primary key only. For other columns, use the `Where("column IN ?", ...)` version.

```go
err := db.Find(&users, ids).Error
// SELECT * FROM users
//   WHERE users.id IN ($1,$2,$3)
```

#### ILIKE / LIKE

Matches text against a pattern. `%` means "any text".

- In PostgreSQL `LIKE` is case-sensitive: `"%an%"` matches Dani and Hanna but **not** Andi. `ILIKE` ignores case, so Andi is included.
- The `%` goes in the **value** (`"%"+kw+"%"`), not in the SQL string. The value still goes through `?`, so it is safe.
- `"%"+kw+"%"` always reads the whole table. A prefix search (`kw+"%"`) can only use an index if the index is built with `varchar_pattern_ops` (or the database uses the `C` collation).

**Use it when:** a search box for names or titles. Usually with `ILIKE`, because users do not care about upper or lower case.

**Watch out:** if the user types `%` or `_`, those characters act as wildcards too.

```go
err := db.Where("name ILIKE ?", "%"+kw+"%").
	Find(&users).Error
// SELECT * FROM users WHERE name ILIKE $1
// kw = "an": Andi, Dani, Hanna
// with LIKE: Dani, Hanna (not Andi)
```

#### OR

`Or` joins conditions with OR. GORM wraps all the WHERE conditions in one pair of parentheses.

**Use it when:** either condition is enough, such as "inactive users or users under age".

**Watch out:** in SQL, AND binds tighter than OR. `Where(a).Where(b).Or(c)` becomes `(a AND b OR c)`, which means `(a AND b) OR c`. If you mean `a AND (b OR c)`, use the "Parentheses" version.

```go
err := db.Where("active = ?", false).
	Or("age < ?", minAge).Find(&users).Error
// SELECT * FROM users
//   WHERE (active = $1 OR age < $2)
```

#### NOT

`Not` inverts a condition: you get the rows that do **not** match.

- It also takes a struct or map: `Not(map[string]any{"name": names})` becomes `NOT IN`.

**Use it when:** excluding data, such as every user except active ones, or every product except one category.

**Watch out:** rows where the column is NULL are not returned, because `NOT (NULL = x)` is NULL, not true.

```go
err := db.Not("active = ?", true).
	Find(&users).Error
// SELECT * FROM users WHERE NOT active = $1
```

#### Parentheses: AND (... OR ...)

A `db.Where(...).Or(...)` placed inside another `Where` becomes one group in parentheses.

- The group in parentheses is evaluated first, then joined with AND to the outer conditions.
- Result: `active = $1 AND (age < $2 OR name LIKE $3)`.

**Use it when:** there is a required condition plus several optional ones, such as "must be active, and (name matches or email matches)".

**Watch out:** the inner group must start with `db.Where(...)`, not be chained onto the outer query.

```go
err := db.Where("active = ?", true).
	Where(db.Where("age < ?", minAge).
		Or("name LIKE ?", "%"+kw+"%")).
	Find(&users).Error
// SELECT * FROM users WHERE active = $1
//   AND (age < $2 OR name LIKE $3)
```

#### Optional filters ★

The query is built step by step in the variable `q`. Each `Where` is added only when its input is set, and all conditions are joined with AND when `Find` runs.

- Write `q = q.Where(...)`, saving each method's result back into `q`, so every condition is surely chained.
- The same `q` can be used for `q.Count(&total)` and then `q.Limit(size).Find(&users)`, so the total and the page use the same conditions.

**Use it when:** list endpoints with optional query-string filters (`?name=&min_age=`).

```go
q := db.Model(&User{})
if name != "" {
	q = q.Where("name = ?", name)
}
err := q.Where("age >= ?", minAge).
	Find(&users).Error
// SELECT * FROM users
//   WHERE name = $1 AND age >= $2
```

</div>

**Recommendation:** a string with `?` for fixed conditions, optional filters for user input. `Find` never returns `ErrRecordNotFound`; when there is no data you get an empty slice with `err == nil`.

## Choose columns (SELECT)

**What it is for:** API responses that need only a few columns, dropdowns (id + name), a list of emails to send notifications to.

**Result:** `var users []User`, `var views []UserView`, `var emails, names []string`.

<div class="versions">

#### List the columns

`Select` replaces `SELECT *` with only the listed columns. The result is still scanned into `[]User`.

**Use it when:** you occasionally need a few columns and do not want a new struct.

**Watch out:** fields you did not SELECT still exist on `User`, holding zero values (`Email` = `""`). If this struct is sent as JSON or saved with `Save`, those empty values can be mistaken for real data.

```go
err := db.Select("id", "name").
	Find(&users).Error
// SELECT id,name FROM users
```

#### Small struct ★

GORM looks at the fields of `UserView` (`ID`, `Name`) and automatically fetches only those columns.

- `Model(&User{})` is **required**: the table comes from the model. Without `Model`, GORM looks for a `user_views` table and fails with `relation "user_views" does not exist`.
- `Where`, `Order`, and `Limit` chain as usual.

**Use it when:** API responses. The columns sent out are clear from the type, and sensitive columns (passwords) can never be fetched by accident.

```go
err := db.Model(&User{}).Find(&views).Error
// SELECT users.id,users.name FROM users
```

#### One column into a slice ★

`Pluck` fetches **one** column and fills it straight into a plain slice.

**Use it when:** you only need a list of values, such as every email to notify, or ids for the next query.

**Watch out:** one column only. For two or more columns, use a small struct. If the column can be NULL (such as `company_id`), the scan fails with `converting NULL to uint is unsupported`. Add `Where("company_id IS NOT NULL")` first.

```go
err := db.Model(&User{}).
	Pluck("email", &emails).Error
// SELECT email FROM users
```

#### Without duplicates

`Distinct()` adds `DISTINCT`, so the same value appears only once.

- You can also write `Distinct("name")` to name the column directly.
- `Distinct("company_id").Count(&n)` becomes `COUNT(DISTINCT(company_id))`, useful for counting unique values.

**Use it when:** filling filter choices, such as the list of cities that actually appear in the data.

```go
err := db.Model(&User{}).Distinct().
	Pluck("name", &names).Error
// SELECT DISTINCT name FROM users
```

</div>

**Recommendation:** a small struct for data sent out, `Pluck` for a single column.

## Ordering and pagination

**What it is for:** newest items first, pages 1, 2, 3 in an admin table, infinite scroll.

**Input:** `page` = page number (starts at 1), `size` = rows per page, `lastID` = last id on the previous page. **Result:** `var users []User`.

<div class="versions">

#### OFFSET ★

- `Order` is called twice, so the parts are joined with a comma (`created_at DESC, id DESC`).
- `Limit(size)` = rows per page.
- `Offset((page-1)*size)` = rows skipped. Page 1 skips 0 rows, page 2 skips `size` rows, and so on.

**Use it when:** admin tables with page numbers and a page count. Get the total with `Count` using the same conditions.

**Watch out:** on far pages (OFFSET 100000) the database still reads every skipped row, so it gets slower. GORM ignores a negative offset, so make sure `page >= 1`.

```go
err := db.Order("created_at DESC").
	Order("id DESC").
	Limit(size).
	Offset((page - 1) * size).
	Find(&users).Error
// page 2, size 3:
// SELECT * FROM users
//   ORDER BY created_at DESC,id DESC
//   LIMIT $1 OFFSET $2 ($1 = 3, $2 = 3)
```

#### Keyset (cursor)

Instead of skipping N rows, it continues from the last id already seen: `WHERE id < lastID`. With an index, the database jumps straight to that spot.

- First page: no `Where`. Next pages: send the last id of the previous page as `lastID` (the cursor).
- It is equally fast on any page.

**Use it when:** infinite scroll, feeds, "load more" APIs, or tables with millions of rows.

**Watch out:** you cannot jump straight to page 50. When sorting by another column (such as `created_at`), the cursor must be the pair `(created_at, id)`. See trick 23 in SQL Tips & Tricks.

```go
err := db.Where("id < ?", lastID).
	Order("id DESC").
	Limit(size).
	Find(&users).Error
// SELECT * FROM users WHERE id < $1
//   ORDER BY id DESC LIMIT $2
```

</div>

**Recommendation:** OFFSET for most admin pages, keyset for feeds or tables with millions of rows. Always add a unique column (`id`) at the end of ORDER BY so the order does not shift between pages.

## Count, Group, and aggregation

**What it is for:** the total for pagination, users per company, reports.

**Input:** `minAge` = minimum age. **Result:** `var total int64`, `var totals []CompanyTotal`.

<div class="versions">

#### Count rows ★

`Count` runs `SELECT count(*)` with the same conditions and stores the result in an `int64` variable.

- `Model(&User{})` sets the table.
- The `deleted_at IS NULL` condition still applies, so soft-deleted rows are not counted.

**Use it when:** the total for pagination ("page 2 of 10"), or checking whether any row exists (`total > 0`).

**Watch out:** the variable must be `int64`. Do not run `Count` and then `Find` just to check existence; that is two queries.

```go
err := db.Model(&User{}).
	Where("age >= ?", minAge).
	Count(&total).Error
// SELECT count(*) FROM users
//   WHERE age >= $1
```

#### GROUP BY into a struct ★

- `Select` writes the columns and aggregate functions with their aliases (`COUNT(*) AS total`).
- `Group` groups the rows, one result per `company_id`.
- `Having` filters the **group results** (after counting). `Where` filters rows **before** counting.
- `Scan` fills the results into `[]CompanyTotal`. The alias `total` goes into the field `Total`, `company_id` into `CompanyID`.

**Use it when:** reports such as users per company, revenue per month, or the average score per class.

**Watch out:** if an alias does not match a field name, that field silently stays 0 (no error). PostgreSQL also rejects a `Select` column that is neither in `Group` nor an aggregate: `column "users.name" must appear in the GROUP BY clause or be used in an aggregate function`. Users without a company (`company_id` NULL) form their own group, with `CompanyID` 0.

```go
err := db.Model(&User{}).
	Select("company_id, COUNT(*) AS total").
	Group("company_id").
	Having("COUNT(*) > ?", 0).
	Scan(&totals).Error
// SELECT company_id, COUNT(*) AS total
//   FROM users
//   GROUP BY company_id
//   HAVING COUNT(*) > $1
```

</div>

**Recommendation:** `Count` for the number of rows, `Select(...)` + `Scan` into a struct for other aggregates.

## Get related data

**What it is for:** a list of users with their company name, a user detail page with their orders.

**Input:** `minTotal` = minimum order total, `companyName` = company name. **Result:** `var users []User`.

<div class="versions">

#### Preload ★

`Preload("Company")` runs two queries: first it fetches users, then it fetches every company needed in one go with `IN (...)` and attaches them to `user.Company`.

- The name in `Preload` is the struct **field name** (`"Company"`, `"Orders"`), not the table name.
- Nested relations: `Preload("Orders.Items")`. All relations: `Preload(clause.Associations)`.
- If the first query returns nothing, the second query does not run.

**Use it when:** has-many (`Orders`) and many-to-many relations. It avoids the N+1 problem (one query per user).

```go
err := db.Preload("Company").
	Find(&users).Error
// SELECT * FROM users
// SELECT * FROM companies
//   WHERE companies.id IN (...)
```

#### Preload with a condition

The extra arguments to `Preload` become a condition on the **relation** query only (`orders`), not on users.

- To order or limit the relation, pass a function: `Preload("Orders", func(db *gorm.DB) *gorm.DB { return db.Order("total DESC") })`.

**Use it when:** you need only part of the relation, such as active orders or orders above a certain amount.

**Watch out:** users without a matching order are **still** returned, with an empty `Orders`. To filter users by their orders, use `Joins` or a subquery.

```go
err := db.Preload(
	"Orders",
	"total > ?",
	minTotal,
).Find(&users).Error
// SELECT * FROM users
// SELECT * FROM orders
//   WHERE orders.user_id IN ($1,...)
//   AND total > $6
// (5 users: $1-$5 = user ids, $6 =
// minTotal)
```

#### Joins ★

`Joins("Company")` builds one query with a `LEFT JOIN`. The company columns come back with aliases `"Company__id"`, `"Company__name"`, and GORM fills them into `user.Company`.

- The table alias is the field name, and GORM writes it in quotes: `"Company"`. In PostgreSQL a quoted name is case-sensitive, so in `Where` write `"Company".name` (use a Go backtick string). Unquoted, `Company.name` is read as `company.name` and fails with `missing FROM-clause entry for table "company"`.
- LEFT JOIN: users without a company are still returned, with an empty `Company`.

**Use it when:** belongs-to or has-one relations, especially when you filter or sort by a relation column (for example sorting by `"Company".name`).

**Watch out:** do not use it for has-many (`Joins("Orders")`). In GORM v1.31 that makes the program panic while filling the result. Use `Preload` for many relations.

```go
err := db.Joins("Company").
	Where(
		`"Company".name = ?`,
		companyName,
	).
	Find(&users).Error
// SELECT users.id,..., "Company".id AS
//   "Company__id", ...
// FROM users LEFT JOIN companies "Company"
//   ON users.company_id = "Company".id
// WHERE "Company".name = $1
```

#### InnerJoins

Same as `Joins("Company")`, but with `INNER JOIN`: only rows that have a match in the relation table are returned.

**Use it when:** rows without the relation must not appear, such as only users already linked to a company.

**Watch out:** if `company_id` is NULL or the company was deleted, that user silently disappears from the result.

```go
err := db.InnerJoins("Company").
	Find(&users).Error
// ... FROM users
//   INNER JOIN companies "Company"
//   ON users.company_id = "Company".id
```

#### Manual JOIN

`Joins` with a full SQL string adds the JOIN as it is. GORM still fetches only the `users` columns and does **not** fill `user.Company`.

**Use it when:** you only need to filter by another table, or join something that is not defined as a relation in the struct.

**Watch out:** joining a has-many table (such as `orders`) can return the same user several times. Add `Distinct()` or use `WHERE EXISTS`.

```go
err := db.Joins(
	"JOIN companies ON companies.id = users.company_id",
).
	Where(
		"companies.name = ?",
		companyName,
	).
	Find(&users).Error
// SELECT users.id,... FROM users
//   JOIN companies ON companies.id =
//   users.company_id
//   WHERE companies.name = $1
```

</div>

**Recommendation:** `Joins` for single relations (Company), `Preload` for many relations (Orders). Details in [Preload & Joins](#gorm--preload-joins).

## Update

**What it is for:** editing a profile, changing an order status, reducing stock, activating many accounts at once.

**Input:** `user` = a `User` already loaded (ID set), `id` = user id, `name` = new name, `age` = new age.

<div class="versions">

#### Save: all columns

`Save` sends **every** struct field as an UPDATE, including zero values and `created_at`.

- If `user.ID` = 0, `Save` becomes an INSERT.
- If the id is set but the row does not exist, the UPDATE hits 0 rows and GORM then runs `INSERT ... ON CONFLICT (id) DO UPDATE` automatically (upsert).

**Use it when:** the struct was just loaded from the database (`First`), a few fields were changed, and it is saved again.

**Watch out:** do not fill a struct straight from a request and `Save` it. Fields the client did not send become empty, and `created_at` is overwritten with `0001-01-01 00:00:00+00` (the zero `time.Time`).

```go
user.Age = age
err := db.Save(&user).Error
// UPDATE users
//   SET name=$1,email=$2,age=$3,active=$4,
// company_id=$5,created_at=$6,updated_at=$7,
//   deleted_at=$8 WHERE id = $9
```

#### One column ★

- `Model(&user)` sets the table and the row to change, from `user.ID`.
- `Update("name", name)` changes one column. Zero values are still saved.
- `updated_at` is refreshed automatically, and `BeforeUpdate`/`AfterUpdate` hooks run.

**Use it when:** changing one thing, such as an order status or a password reset.

**Watch out:** if `user.ID` = 0 and there is no `Where`, GORM refuses with `WHERE conditions required`, so the whole table is not changed.

```go
err := db.Model(&user).
	Update("name", name).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
```

#### Several columns from a struct

`Updates` with a struct changes only **non-zero** fields. Zero fields are treated as "not set" and skipped.

**Use it when:** patches from input (PATCH /users/:id) where no field needs to become `0`, `""`, or `false`.

**Watch out:** `Updates(User{Active: false})` changes nothing, because `false` is a zero value. This is a very common bug. Use a map or `Select`.

```go
err := db.Model(&user).
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
// age is not changed
```

#### Several columns from a map ★

`Updates` with a map changes **every** key in the map, zero values included.

- Keys are column names.
- The columns appear in the SQL in alphabetical key order.
- `updated_at` is still refreshed automatically.

**Use it when:** patches whose values can be `false`/`0`, such as deactivating an account, or when the changed fields come from input.

**Watch out:** do not pass a map straight from the JSON request. A client could send any column (such as `role`). Build the map yourself from the allowed fields.

```go
err := db.Model(&user).
	Updates(map[string]any{
		"name": name,
		"age":  0,
	}).Error
// UPDATE users
//   SET age=$1,name=$2,updated_at=$3
//   WHERE id = $4
```

#### Struct + Select

`Select` chooses which columns are taken from the struct. The listed columns are **always** saved, zero values included. Other columns are ignored.

- `Select("*")` means every column, zero values included.

**Use it when:** you already have a struct from input (such as a JSON bind) and know exactly which columns may change. It also protects the other columns from changing.

```go
err := db.Model(&user).
	Select("name", "age").
	Updates(User{Name: name, Age: 0}).Error
// UPDATE users
//   SET name=$1,age=$2,updated_at=$3
//   WHERE id = $4
```

#### By condition ★

`Model(&User{})` only names the table. The rows changed are chosen by `Where`.

- It can change many rows at once, such as `Where("active = ?", false).Update("active", true)`.
- `res.RowsAffected` holds the number of rows changed.

**Use it when:** updating by the id from the URL without a SELECT first (one query fewer), or bulk updates.

**Watch out:** `RowsAffected` = 0 means no row matched (a wrong id, say). It is not an error, so check it yourself if you need to answer with a 404.

```go
err := db.Model(&User{}).
	Where("id = ?", id).
	Update("name", name).Error
// UPDATE users
//   SET name=$1,updated_at=$2 WHERE id = $3
```

#### Compute in the database ★

`gorm.Expr("age + ?", 1)` writes an SQL expression, not a value. So the database computes `age = age + 1` from its latest value.

- When two requests run at the same time, both are counted (neither overwrites the other).
- You can add a guard so it never goes negative: `Where("stock >= ?", qty).Update("stock", gorm.Expr("stock - ?", qty))`. If `RowsAffected` = 0, there was not enough stock.

**Use it when:** counters, balances, stock, points.

**Watch out:** do not read the value into Go, add to it, and save it back. Two concurrent requests will overwrite each other (lost update).

```go
err := db.Model(&user).
	Update(
		"age",
		gorm.Expr("age + ?", 1),
	).Error
// UPDATE users
//   SET age=age + $1,updated_at=$2
//   WHERE id = $3
```

#### Without updated_at

`UpdateColumn` changes a column **without** refreshing `updated_at` and **without** running hooks. For several columns: `UpdateColumns(map...)`.

**Use it when:** technical updates that are not user changes, such as a view count, last login time, or a data fix from a script.

**Watch out:** hooks such as validation or audit logging in `BeforeUpdate` are skipped too.

```go
err := db.Model(&user).
	UpdateColumn("age", age).Error
// UPDATE users SET age=$1 WHERE id = $2
```

</div>

**Recommendation:** `Updates(map)` or `Update` for API edits, `gorm.Expr` for numbers that go up or down. Avoid `Save` unless the struct was just loaded from the database. An update without a `Where` and without a primary key is rejected with the error `WHERE conditions required` (`gorm.ErrMissingWhereClause`). Details in [Update & Delete](#gorm--update-delete).

## Delete

**What it is for:** deleting an account, removing a cart item, cleaning up old data.

**Input:** `user` = a `User` with ID set, `id` = user id, `ids` = `[]uint`. **Result:** `var users []User`.

<div class="versions">

#### Delete a loaded row ★

Because the model has `DeletedAt`, `Delete` does not remove the row. GORM only sets `deleted_at` to the current time (soft delete).

- After that, the row no longer shows up in `Find`/`First` (`deleted_at IS NULL`).
- `user.ID` must be set.

**Use it when:** deleting a row you loaded earlier, such as after checking it belongs to the logged-in user.

**Watch out:** soft-deleted rows still occupy UNIQUE indexes. A user who signs up again with the same email gets the error `duplicate key value violates unique constraint "idx_users_email"`. In PostgreSQL a partial index fixes this: the tag `uniqueIndex:idx_users_email,where:deleted_at IS NULL` only locks emails that are not deleted.

```go
err := db.Delete(&user).Error
// UPDATE users SET deleted_at=$1
//   WHERE users.id = $2 AND
//   users.deleted_at IS NULL
```

#### By id ★

`&User{}` only names the model/table. The second argument is the id (or a slice of ids for `IN`).

**Use it when:** a `DELETE /users/:id` endpoint. It deletes straight away without a SELECT.

**Watch out:** check `RowsAffected` to know whether the id existed. If ownership must be checked, add `Where("user_id = ?", currentUserID)`.

```go
err := db.Delete(&User{}, id).Error
// UPDATE users SET deleted_at=$1
//   WHERE users.id = $2
err = db.Delete(&User{}, ids).Error
// ... WHERE users.id IN ($2,$3)
```

#### By condition

`Where` picks the rows to delete and `&User{}` names the table. Every matching row is soft-deleted at once.

**Use it when:** cleaning up many rows, such as every inactive account or every cart item of one user.

**Watch out:** `Delete(&User{})` without a condition is refused with `WHERE conditions required`. This protects you from wiping the whole table.

```go
err := db.Where("active = ?", false).
	Delete(&User{}).Error
// UPDATE users SET deleted_at=$1
//   WHERE active = $2
```

#### Include deleted rows

`Unscoped()` turns off the automatic `deleted_at IS NULL` filter, so soft-deleted rows come back too.

- **Only** deleted rows: `Unscoped().Where("deleted_at IS NOT NULL")`.
- Restore a row: `Unscoped().Model(&user).Update("deleted_at", nil)`.

**Use it when:** a "trash" page, a restore feature, or an audit report.

```go
err := db.Unscoped().Find(&users).Error
// SELECT * FROM users
```

#### Permanent delete

`Unscoped().Delete` runs a real `DELETE FROM`. The row is gone and cannot be restored.

**Use it when:** personal-data removal requests, a cron that cleans up old soft-deleted rows, or tables that do not need history.

**Watch out:** if other tables have a foreign key to it (such as `orders.user_id`), the DELETE fails with `violates foreign key constraint "fk_users_orders" on table "orders"`, or also deletes the children if the FK is `ON DELETE CASCADE`.

```go
err := db.Unscoped().
	Delete(&User{}, id).Error
// DELETE FROM users WHERE users.id = $1
```

</div>

**Recommendation:** use soft delete (`gorm.DeletedAt`) for important data so it can be restored. Without a `DeletedAt` field, the first three versions become a plain `DELETE FROM`. A delete without a condition is also rejected with `WHERE conditions required`.

## Raw SQL

**What it is for:** queries that are hard to write with GORM methods: CTEs, window functions, UNION, or tuned SQL.

**Input:** `minAge` = minimum age, `name` = name, `email` = email. **Result:** `var views []UserView`.

<div class="versions">

#### SELECT into a struct ★

`Raw` runs the SQL as it is, then `Scan` fills the result into a struct. Columns are matched by name (`name` → `Name`).

- Values still go through `?`, so it is safe. GORM turns each `?` into `$1`, `$2`, and so on for PostgreSQL. A slice in a `?` also becomes `IN ($1,$2,...)`.
- You can scan into one struct, a slice of structs, or `map[string]any`.

**Use it when:** queries that are hard to write with GORM methods: CTEs (`WITH`), window functions, UNION, or tuned SQL.

**Watch out:** the soft-delete filter is not added automatically. Write `AND deleted_at IS NULL` yourself.

```go
err := db.Raw(
	"SELECT id, name FROM users WHERE age > ?",
	minAge,
).Scan(&views).Error
// SELECT id, name FROM users WHERE age > $1
```

#### Named parameters

Placeholders are written as `@name`, and values are passed with `sql.Named("name", value)`. A single `map[string]any{"name": name}` works too.

- The same value can be used several times in the SQL without repeating the argument.

**Use it when:** long queries with many parameters. Easier to read, and no risk of getting the order wrong as with a row of `?`.

```go
err := db.Raw(
	"SELECT id, name FROM users WHERE name = @name OR email = @email",
	sql.Named("name", name),
	sql.Named("email", email),
).Scan(&views).Error
// SELECT id, name FROM users
//   WHERE name = $1 OR email = $2
```

#### INSERT / UPDATE / DELETE ★

`Exec` runs a command that returns no rows.

- `res.Error` holds the error.
- `res.RowsAffected` holds the number of rows changed.

**Use it when:** bulk UPDATE/DELETE with special SQL, DDL commands, or SQL that GORM methods cannot build.

**Watch out:** `Exec` does not run hooks or fill `updated_at`. Everything must be written in the SQL yourself.

```go
res := db.Exec(
	"UPDATE users SET active = ? WHERE age < ?",
	false,
	minAge,
)
// UPDATE users SET active = $1
//   WHERE age < $2
```

</div>

**Recommendation:** `Raw(...).Scan` for SELECT, `Exec` for commands that change data. Raw SQL does not add `deleted_at IS NULL` by itself, so write that condition yourself when needed. Details in [Raw SQL](#gorm--raw-sql).

## Transaction

**What it is for:** several queries that must all succeed or all be cancelled: checkout (create order + reduce stock), balance transfers.

**Input:** `order` = new `Order`, `userID` = user id.

<div class="versions">

#### Callback ★

GORM opens a transaction, runs your function with `tx`, and then:

- `return nil` → COMMIT.
- `return err` or a panic → ROLLBACK, and that error is returned in `err`.
- A transaction inside a transaction uses a SAVEPOINT: if the inner one fails, only the inner part is undone.

**Use it when:** several queries that must all succeed or all be undone, such as checkout or a balance transfer.

**Watch out:** every query inside must go through `tx`. Queries through `db` run outside the transaction and are not rolled back. In PostgreSQL, once one query in `tx` fails, every later query is rejected with `current transaction is aborted, commands ignored until end of transaction block` until ROLLBACK, so `return err` right away.

```go
err := db.Transaction(func(
	tx *gorm.DB,
) error {
	if err := tx.Create(
		&order,
	).Error; err != nil {
		return err
	}
	return tx.Model(&User{}).
		Where("id = ?", userID).
		Update(
			"age",
			gorm.Expr("age + ?", 1),
		).Error
})
```

#### Manual

`Begin` opens a transaction and returns `tx`. After that you decide yourself whether to `Commit` (save) or `Rollback` (undo).

**Use it when:** the transaction is opened and closed in different places, such as opened in middleware and committed after the handler finishes.

**Watch out:** if a `return` path forgets to call `Rollback`, the connection stays held and can exhaust the connection pool. Many people add `defer tx.Rollback()` right after `Begin`; calling it after `Commit` undoes nothing; it only returns the error `transaction has already been committed or rolled back`, which you can ignore.

```go
tx := db.Begin()
err := tx.Create(&order).Error
if err == nil {
	err = tx.Model(&User{}).
		Where("id = ?", userID).
		Update(
			"age",
			gorm.Expr("age + ?", 1),
		).Error
}
if err != nil {
	tx.Rollback()
} else {
	err = tx.Commit().Error
}
```

</div>

**Recommendation:** `db.Transaction`. Queries through `db` (not `tx`) run outside the transaction and are not rolled back. Details in [Transaction](#gorm--transaction).
