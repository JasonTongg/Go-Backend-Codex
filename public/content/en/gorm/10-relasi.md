**In short:** a relation is a link between tables. The link is stored in one column that holds **an ID from another table**. A column like that is called a **foreign key**.

## Sample data

Table `users`:

| id | first\_name |
| --- | --- |
| 1 | Joko |
| 50 | User 50 |

Table `wallets`. The `user_id` column holds the ID of the wallet's owner:

| id | user\_id | balance |
| --- | --- | --- |
| 1 | **1** | 1000000 |

Meaning: wallet 1 belongs to user 1.

Table `addresses`:

| id | user\_id | address |
| --- | --- | --- |
| 1 | **50** | Jalan A |
| 2 | **50** | Jalan B |

Meaning: user 50 has two addresses.

`user_id` in `wallets` and `addresses` is a foreign key.

## Four kinds of relations

| Kind | Meaning | Example |
| --- | --- | --- |
| One to one (has one) | 1 user has 1 wallet | `users` → `wallets` |
| One to many (has many) | 1 user has many addresses | `users` → `addresses` |
| Belongs to | The reverse: a wallet or address belongs to 1 user | `wallets` → `users` |
| Many to many | 1 user likes many products, 1 product is liked by many users | `users` ↔ `products` |

The connecting columns:

| Column | Points to | Relation |
| --- | --- | --- |
| `wallets.user_id` | `users.id` | 1 user : 1 wallet |
| `addresses.user_id` | `users.id` | 1 user : many addresses |
| `user_like_product.user_id` | `users.id` | many to many, through a join table |
| `user_like_product.product_id` | `products.id` | many to many, through a join table |

Each arrow starts at a foreign key column and points to the table that owns it. For example, `wallets.user_id` holds an `id` from the `users` table.

## Writing relations in a struct

For each relation, add a **field** whose value is another struct. This field isn't a column in the table. GORM uses it as the place to put the related data when it's loaded.

**One to one: a User has one Wallet**

```go
type User struct {
	ID     string
	// ...
	Wallet Wallet `gorm:"foreignKey:user_id;references:id"`
}
```

Read the tag as: "This user's Wallet is the wallet whose `user_id` column equals this user's `id`."

**One to many: a User has many Addresses**

```go
Addresses []Address `gorm:"foreignKey:user_id;references:id"`
```

Same as one to one. The difference is that the type is a **slice** (`[]Address`), because there can be many.

**Belongs to: a Wallet belongs to a User**

```go
type Wallet struct {
	ID     string
	UserId string
	// ...
	User *User `gorm:"foreignKey:user_id;references:id"`
}
```

The direction is reversed: from the wallet, find the user whose `id` equals this wallet's `user_id`. Use a pointer (`*User`) because `User` already contains `Wallet`; without the pointer, Go errors because the two structs contain each other endlessly.

You **don't have to** write the relation field in both structs. Write it only in the direction you need.

**Many to many: a User likes many Products**

This needs a third table that records who likes what. This table is called a **join table**.

Table `user_like_product`:

| user\_id | product\_id |
| --- | --- |
| 1 | P001 |
| 2 | P001 |

Meaning: users 1 and 2 both like product P001.

```go
// in the User struct
LikeProducts []Product `gorm:"many2many:user_like_product"`

// in the Product struct
LikedByUsers []User `gorm:"many2many:user_like_product"`
```

`many2many:` takes the name of the join table. That's enough, because the column names (`user_id`, `product_id`) follow GORM's default naming. You can also write the full tag (`joinForeignKey`, `joinReferences`, and so on) with the same result. It's explained below.

### Full many2many tag

**In short:** `many2many` only names the join table. The other four tags answer two questions: **which column the value is taken from**, and **which join table column that value is stored in**.

A full tag example in the `User` struct:

```go
LikeProducts []Product `gorm:"many2many:user_like_product;foreignKey:id;joinForeignKey:user_id;references:id;joinReferences:product_id"`
```

| Tag | Value in the User struct | Meaning |
| --- | --- | --- |
| `many2many` | `user_like_product` | Name of the join table |
| `foreignKey` | `id` | Column in the **users** table (this struct) whose value is taken |
| `joinForeignKey` | `user_id` | Column in the join table that stores that value |
| `references` | `id` | Column in the **products** table (the other struct) whose value is taken |
| `joinReferences` | `product_id` | Column in the join table that stores that value |

How to remember it:

- Tags starting with `join` are always column names in the **join table**.
- Tags without `join` are columns in the **original tables**: `foreignKey` for this struct, `references` for the other struct.

Sample data, "user 1 likes P001":

| Value taken from | Tag | Stored in | Tag |
| --- | --- | --- | --- |
| `users.id` = 1 | `foreignKey:id` | `user_like_product.user_id` | `joinForeignKey:user_id` |
| `products.id` = P001 | `references:id` | `user_like_product.product_id` | `joinReferences:product_id` |

In the `Product` struct the values are **swapped**, because "this struct" is now `Product`:

```go
LikedByUsers []User `gorm:"many2many:user_like_product;foreignKey:id;joinForeignKey:product_id;references:id;joinReferences:user_id"`
```

**When do you need to write these tags?** Only when the names differ from GORM's defaults. The defaults: `foreignKey` and `references` = the primary key (`id`), while `joinForeignKey` and `joinReferences` = struct name + `_id` (`user_id`, `product_id`). The users and products example above already matches the defaults, so `many2many:user_like_product` is enough.

An example that **requires** the tags: the join table is named `likes` with columns `pembeli_code` and `barang_sku`, and the stored values aren't `id` but `users.code` and `products.sku`.

```go
type User struct {
	ID       string
	Code     string
	Products []Product `gorm:"many2many:likes;foreignKey:Code;joinForeignKey:pembeli_code;references:Sku;joinReferences:barang_sku"`
}

type Product struct {
	ID  string
	Sku string
}
```

A user with `Code: "U-1"` who likes the product with `Sku: "SKU-1"` is stored like this:

```sql
INSERT INTO `likes` (`pembeli_code`,`barang_sku`) VALUES ('U-1','SKU-1')
```

## Saving data together with its relations

```go
user := User{
	ID:        "50",
	Wallet:    Wallet{ID: "50", UserId: "50", Balance: 1000000},
	Addresses: []Address{{UserId: "50", Address: "Jalan A"}},
}
db.Create(&user) // saved to users, wallets, and addresses at once
```

## Omit: choose what not to save

**In short:** `Omit` means "skip this". It takes either a **column name** (`"Password"`) or a **relation field name** (`"Wallet"`). It applies only to that one statement.

All the examples below use this user:

```go
user := User{
	ID: "99", Password: "rahasia",
	Wallet:       Wallet{ID: "99", UserId: "99", Balance: 1},
	Addresses:    []Address{{UserId: "99", Address: "Jalan Z"}},
	LikeProducts: []Product{{ID: "P001", Name: "A"}},
}
```

| Statement | What's skipped | Tables still written |
| --- | --- | --- |
| `db.Create(&user)` | Nothing | users, wallets, addresses, products, user\_like\_product |
| `db.Omit("Password").Create(&user)` | The `password` column | All five, but `users` without the password |
| `db.Omit("Wallet").Create(&user)` | The `Wallet` relation | users, addresses, products, user\_like\_product |
| `db.Omit("LikeProducts").Create(&user)` | The products **and** the join table | users, wallets, addresses |
| `db.Omit("LikeProducts.*").Create(&user)` | Only the `products` table | users, wallets, addresses, user\_like\_product |
| `db.Omit(clause.Associations).Create(&user)` | All relations | users only |

Several at once: `db.Omit("Password", "Wallet").Create(&user)`. `clause.Associations` means "all relation fields" and requires importing `gorm.io/gorm/clause`.

**`"LikeProducts"` vs `"LikeProducts.*"`**

- `Omit("LikeProducts")`: the user is saved, but no liked products are recorded.
- `Omit("LikeProducts.*")`: the `products` table isn't touched, but the row "user 99 likes P001" is still written to `user_like_product`. Use this when the products **already exist** in the database and you only want to record the link.

**Omit also works for queries and updates**

```go
db.Omit("password").Find(&users)
// SELECT id, first_name, middle_name, last_name, created_at, updated_at FROM users

db.Model(&User{ID: "99"}).Omit("password").Updates(map[string]any{"password": "x", "first_name": "Budi"})
// UPDATE users SET first_name='Budi', updated_at=... WHERE id = '99'
// password is not changed
```

The opposite of `Omit` is `Select`. `Select("first_name")` = only this column, `Omit("password")` = every column except this one.
