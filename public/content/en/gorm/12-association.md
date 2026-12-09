**In short:** Association is used to **add, remove, or replace links** between existing records. You don't have to write INSERT or DELETE statements for the join table yourself.

**Example case:** user 3 and product P001 already exist in the database. Now user 3 likes P001. All that's needed is one new row in the `user_like_product` table: `3 | P001`.

## How to write it

```go
db.Model(&product).Association("LikedByUsers").Append(&user)
//        ↑ parent record      ↑ relation field name ↑ action
```

1. `Model(&product)`: the parent record. It must already have an ID, so it's usually loaded first with `First`.
2. `Association("LikedByUsers")`: the relation's **field name** in the `Product` struct.
3. Action: `Find`, `Append`, `Delete`, or `Replace`.

## Full example

```go
var user User
db.First(&user, "id = ?", "3")

var product Product
db.First(&product, "id = ?", "P001")

db.Model(&product).Association("LikedByUsers").Append(&user)
// INSERT INTO user_like_product (user_id, product_id) VALUES ('3', 'P001')
```

## Find, Delete, and Replace examples

All the examples below use product P001, loaded first with `First`:

```go
var product Product
db.First(&product, "id = ?", "P001")
```

Say the `user_like_product` table starts out like this for P001:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 3 | P001 |

### Find: who likes P001?

```go
var users []User
db.Model(&product).Association("LikedByUsers").Find(&users)
// users contains user 1 and user 3
```

The SQL GORM runs:

```sql
SELECT users.* FROM users
JOIN user_like_product ON user_like_product.user_id = users.id
  AND user_like_product.product_id = 'P001'
```

You can add conditions. Write `Where` **before** `Association`:

```go
db.Model(&product).Where("first_name LIKE ?", "Joko%").Association("LikedByUsers").Find(&users)
// only users who like P001 AND whose name starts with "Joko"
```

If you only need the count: `db.Model(&product).Association("LikedByUsers").Count()`, which returns an `int64`.

### Delete: user 3 no longer likes P001

```go
var user User
db.First(&user, "id = ?", "3")

db.Model(&product).Association("LikedByUsers").Delete(&user)
// DELETE FROM user_like_product WHERE product_id = 'P001' AND user_id = '3'
```

The table afterwards:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |

Only the **link** in `user_like_product` is removed. User 3's data in the `users` table is still there.

### Replace: the users who like P001 become users 1 and 2

Back to the starting data (users 1 and 3 like P001):

```go
var users []User
db.Find(&users, "id IN ?", []string{"1", "2"})

db.Model(&product).Association("LikedByUsers").Replace(&users)
```

GORM runs two steps:

1. Add links for users 1 and 2. User 1 is already linked, so it's skipped.
2. Remove every link that's **not** in the new list:

```sql
DELETE FROM user_like_product WHERE product_id = 'P001' AND user_id NOT IN ('1','2')
```

The table afterwards:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 2 | P001 |

User 2 is added, user 3 is removed, user 1 stays. Load the users first with `Find`, because `Replace` also saves any given user that doesn't exist in the `users` table yet.

To remove **everyone** who likes P001: `db.Model(&product).Association("LikedByUsers").Clear()`.

`Replace` on `Wallet` works a little differently. See "Careful: Replace on Wallet" below.

## Available actions

| Action | Meaning | What happens in the database |
| --- | --- | --- |
| `Find(&users)` | See who likes this product | Read only |
| `Append(&user)` | This user now likes this product | Adds a row to `user_like_product` |
| `Delete(&user)` | This user no longer likes it | Removes a row from `user_like_product`. **The user's data stays** |
| `Replace(&users)` | Replace everyone who likes it with a new list | Old links are removed, new ones are added |

Examples of the items in the table above:

```go
db.Model(&product).Association("LikedByUsers").Find(&users)    // read who likes it
db.Model(&product).Association("LikedByUsers").Append(&user)   // add one link
db.Model(&product).Association("LikedByUsers").Delete(&user)   // remove one link
db.Model(&product).Association("LikedByUsers").Replace(&users) // swap the whole list
```

## Either direction works

```go
db.Model(&product).Association("LikedByUsers").Append(&user)
db.Model(&user).Association("LikeProducts").Append(&product) // same result
```

The requirement: the field name must belong to the struct in `Model`. `Product` has `LikedByUsers`, `User` has `LikeProducts`.

## Careful: Replace on Wallet

`Replace` on a one to one relation (`Wallet`) detaches the old wallet by clearing its `user_id`. The `wallets` table requires `user_id` to be set (`NOT NULL`), so the result is the error `Column 'user_id' cannot be null`.

Add `Unscoped()` so the old wallet is **deleted** instead of detached:

```go
db.Model(&user).Association("Wallet").Unscoped().Replace(&walletBaru)
```

The balance in the old wallet is lost too.
