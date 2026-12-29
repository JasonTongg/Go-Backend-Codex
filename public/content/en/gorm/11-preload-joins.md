**In short:** relation fields such as `user.Wallet` and `user.Addresses` **stay empty** unless you ask for them. `db.First(&user)` only reads the `users` table. To load the relations as well, add `Preload` or `Joins`.

```go
var user User

db.First(&user, "id = ?", "1")
fmt.Println(user.Wallet.Balance) // 0, because the wallet wasn't loaded

db.Preload("Wallet").First(&user, "id = ?", "1")
fmt.Println(user.Wallet.Balance) // 1000000
```

Zero values (`""`, `0`, `0001-01-01`) mean **not loaded**, not what's in the database.

## Preload: several separate queries

Pass the **field name** in the struct to `Preload(...)`, not the table name.

```go
db.Preload("Addresses").First(&user, "id = ?", "50")
```

GORM runs 2 queries:

```sql
SELECT * FROM users WHERE id = '50' LIMIT 1;   -- 1. get the user
SELECT * FROM addresses WHERE user_id = '50';  -- 2. get that user's addresses
```

The result of the second query is put into `user.Addresses`.

## Joins: one query

```go
db.Joins("Wallet").First(&user, "users.id = ?", "1")
```

```sql
SELECT users.*, Wallet.* FROM users
LEFT JOIN wallets Wallet ON users.id = Wallet.user_id
WHERE users.id = '1'
```

Use `users.id`, not just `id`: the `wallets` table also has an `id` column, so MySQL doesn't know which `id` you mean.

## Which one to use?

|  | `Preload` | `Joins` |
| --- | --- | --- |
| How it works | Several separate queries | One query with `LEFT JOIN` |
| Single-value relations (`Wallet`, `User`) | Yes | Yes |
| Multi-value relations (`Addresses`, `LikeProducts`) | Yes | **No** |

**Simple rule:** use `Preload` for relations that hold many values (slices). Single-value relations can use either.

### Why can multi-value relations only use Preload?

**In short:** a `JOIN` produces **one row per pair**. When the relation has many values, the user data repeats, and GORM's `Joins` can't merge it back into one user.

For example, user 50 has 2 addresses. The result of a `LEFT JOIN` between `users` and `addresses`:

| users.id | first\_name | address\_id | address |
| --- | --- | --- | --- |
| 50 | User 50 | 7 | Jalan A |
| 50 | User 50 | 8 | Jalan B |

One user becomes 2 rows. But in Go, the shape we want is one user with a slice of addresses inside it:

```go
User{ID: "50", Addresses: []Address{{Address: "Jalan A"}, {Address: "Jalan B"}}}
```

`Joins` fills the struct **row by row**: one row for one user plus one related record. That works for `Wallet`, because each user has only 1 row. For `[]Address`, many rows have to be merged into one slice, and `Joins` can't do that. In GORM v1.31.2, `db.Joins("Addresses").Find(&users)` actually **panics**: `reflect: call of reflect.Value.Field on slice Value`.

`Preload` doesn't have this problem because it uses 2 separate queries:

```sql
SELECT * FROM users WHERE id = '50';              -- 1 user row
SELECT * FROM addresses WHERE user_id IN ('50');  -- 2 address rows
```

Then GORM puts each address into the `user.Addresses` of the user whose `id` matches the address's `user_id`. User rows are never repeated, so there's nothing to merge.

```anim
{
  "title": "Preload: two separate queries, then combined in Go",
  "layout": "sequence",
  "nodes": [
    {"id": "go", "label": "GORM"},
    {"id": "db", "label": "database"}
  ],
  "edges": [
    {"from": "go", "to": "db", "label": "query 1: `users`", "id": "q1"},
    {"from": "db", "to": "go", "label": "1 user row", "dashed": true, "id": "r1"},
    {"from": "go", "to": "db", "label": "query 2: `addresses`", "id": "q2"},
    {"from": "db", "to": "go", "label": "2 address rows", "dashed": true, "id": "r2"},
    {"from": "go", "to": "go", "label": "fill `user.Addresses`", "id": "fill"}
  ],
  "steps": [
    {"edges": ["q1"], "token": {"edge": "q1", "label": "query 1"}, "text": "Query 1 gets the user: `SELECT * FROM users WHERE id = '50'`."},
    {"edges": ["r1"], "token": {"edge": "r1", "label": "1 row"}, "text": "It returns 1 user row."},
    {"edges": ["q2"], "token": {"edge": "q2", "label": "query 2"}, "text": "Query 2 gets the addresses: `SELECT * FROM addresses WHERE user_id IN ('50')`."},
    {"edges": ["r2"], "token": {"edge": "r2", "label": "2 rows"}, "text": "It returns 2 address rows."},
    {"nodes": ["go"], "edges": ["fill"], "text": "GORM puts each address into the `user.Addresses` of the user whose `id` matches the address's `user_id`; user rows are never repeated."}
  ]
}
```

## Preload variations

```go
db.Preload("Wallet").Preload("Addresses").Find(&users) // several relations at once
db.Preload(clause.Associations).Find(&users)           // all of User's relations
db.Preload("User.Addresses").Find(&wallets)            // nested: wallet → user → user's addresses
db.Preload("Wallet", "balance > ?", 500000).Find(&users) // relation with a condition
```

A condition in `Preload` only filters **the relation**. All users are still loaded; users whose wallet doesn't match the condition get an empty `Wallet`.

## Filtering users by their relations

To get only users with a balance above 500000, use `Joins` + `Where`:

```go
db.Joins("Wallet").Where("Wallet.balance > ?", 500000).Find(&users)
```

`Wallet` in `Wallet.balance` is the field name in the struct. GORM uses it as the table name in the query.

## Viewing the result neatly

```go
data, _ := json.MarshalIndent(user, "", "  ")
fmt.Println(string(data))
```
