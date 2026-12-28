The validator inside Gin already provides many ready-made rules. All of them are written in the `binding` tag, with exactly the same names as in the validator documentation. This chapter lists the rules used most often in APIs, grouped by what they are for. No need to memorize them: use this chapter as a dictionary and open it when you need it. The full list is in the [validator documentation](https://pkg.go.dev/github.com/go-playground/validator/v10).

Every result table in this chapter was measured through Gin v1.12.0 with validator v10.30.1 (the version installed together with Gin), using real requests to the router.

## How to read the tables in this chapter

**What it is for:** trying a new rule quickly. Plug its struct into this small handler, send a few bodies, and see which rules fail.

Every example is plugged into one of these handlers:

```go
package main

import (
	"errors"
	"net/http"

	"github.com/gin-gonic/gin"
	"github.com/go-playground/validator/v10"
)

// fieldTags: failed field → rule name (from the Introduction & Setup chapter).
func fieldTags(err error) map[string]string {
	var verrs validator.ValidationErrors
	if !errors.As(err, &verrs) {
		return nil
	}
	out := make(map[string]string, len(verrs))
	for _, fe := range verrs {
		out[fe.Field()] = fe.Tag()
	}
	return out
}

func reply(c *gin.Context, err error) {
	if err != nil {
		if tags := fieldTags(err); tags != nil {
			c.JSON(http.StatusUnprocessableEntity, gin.H{"errors": tags})
			return
		}
		c.JSON(http.StatusBadRequest, gin.H{"message": err.Error()})
		return
	}
	c.JSON(http.StatusOK, gin.H{"ok": true})
}

// checkJSON reads the JSON body into T, checkQuery reads the query string into T.
func checkJSON[T any](c *gin.Context) {
	var req T
	reply(c, c.ShouldBindJSON(&req))
}

func checkQuery[T any](c *gin.Context) {
	var req T
	reply(c, c.ShouldBindQuery(&req))
}

func main() {
	router := gin.Default()
	router.POST("/register", checkJSON[RegisterRequest])
	router.Run(":8080")
}
```

An example with `RegisterRequest` from the Introduction chapter:

| Body | Status | Result |
| --- | --- | --- |
| `{"name":"Jason","email":"jason@mail.com","age":25,"password":"rahasia123"}` | 200 | passes |
| `{"name":"Jo","email":"jo@","age":15,"password":"123"}` | 422 | `{"Age":"gte","Email":"email","Name":"min","Password":"min"}` |

The **Result** column holds the content of `errors`: the Go field name and the first rule that failed on that field. Messages that users can read are built in the [Error Handling chapter](#gin-validation--error-handling).

## Required and optional

**What it is for:** deciding which fields the client must send (name, email, password) and which may be left empty (nickname, a second phone number, a note).

"Empty" here means the **zero value**, the default Go value of a field that is not filled: `""` for strings, `0` for numbers, `false` for bools, `nil` for pointers, slices, and maps.

| Rule | Meaning |
| --- | --- |
| `required` | must be filled, the zero value is rejected |
| `omitempty` | if empty, skip every rule after it |
| `isdefault` | the opposite of `required`: must be empty |
| `-` | this field is not checked at all (see the [binding Tag & Data Sources chapter](#gin-validation--binding-sumber)) |

```go
type ProfileRequest struct {
	Name     string `json:"name"     binding:"required"`
	Nickname string `json:"nickname" binding:"omitempty,min=3"`
	Stock    int    `json:"stock"    binding:"required"`
	Active   bool   `json:"active"   binding:"required"`
	Role     string `json:"role"     binding:"isdefault"` // set by the server, not the client
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"name":"Budi","stock":5,"active":true}` | 200 | passes |
| `{"name":"","nickname":"ab","stock":0,"active":false}` | 422 | `{"Active":"required","Name":"required","Nickname":"min","Stock":"required"}` |
| `{"name":"Budi","nickname":"","stock":5,"active":true}` | 200 | passes (an empty `nickname` is skipped) |
| `{"name":"Budi","stock":5,"active":true,"role":"admin"}` | 422 | `{"Role":"isdefault"}` |
| `{"name":"   ","stock":5,"active":true}` | 200 | passes (spaces count as filled) |

Three things that often confuse people, as the table shows:

- **`required` on a number rejects `0`, and on a bool rejects `false`.** Yet a stock of `0` or an inactive product (`false`) can be valid values.
- **In JSON, "not sent" and "sent as zero" give the same result.** `{"stock":0}` and `{}` both leave `Stock` at `0`, so the validator cannot tell them apart.
- **`required` does not trim spaces.** `"   "` counts as filled. If spaces must be rejected, clean the value first with `strings.TrimSpace` or write your own rule ([Custom Rules chapter](#gin-validation--custom)).

The fix for the first two points: use a **pointer**. A pointer field is `nil` when it is not sent, and points to `0`/`false` when it is sent with that value:

```go
type StockRequest struct {
	Stock  *int  `json:"stock"  binding:"required,gte=0"` // 0 is allowed, not sending it is rejected
	Active *bool `json:"active" binding:"required"`       // false is allowed
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"stock":0,"active":false}` | 200 | passes |
| `{}` | 422 | `{"Active":"required","Stock":"required"}` |
| `{"stock":-1,"active":true}` | 422 | `{"Stock":"gte"}` |

The `omitnil` and `omitzero` rules, and how to use pointers in PATCH endpoints, are covered in the [Optional, Pointers & PATCH chapter](#gin-validation--opsional-patch).

## Length and size: `min`, `max`, `len`

**What it is for:** length limits for names and passwords, a minimum price, the number of tags or photos per product, codes with a fixed length (SKU, zip code, OTP).

The meaning of these three rules depends on the field type:

| Field type | `min=3` means |
| --- | --- |
| `string` | at least 3 **characters** (not bytes: `"é"` counts as 1) |
| number | the value is at least 3 |
| slice, array, map | at least 3 items |

```go
type ProductRequest struct {
	Name  string   `json:"name"  binding:"min=3,max=50"` // 3-50 characters
	Price int      `json:"price" binding:"min=1000"`     // at least 1000
	Tags  []string `json:"tags"  binding:"min=1,max=5"`  // 1-5 items
	SKU   string   `json:"sku"   binding:"len=8"`        // exactly 8 characters
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"name":"Kopi","price":15000,"tags":["minuman"],"sku":"KOPI0001"}` | 200 | passes |
| `{"name":"Kopé","price":1000,"tags":["a"],"sku":"KOPIKOPI"}` | 200 | passes (`Kopé` counts as 4 characters) |
| `{"name":"Té","price":500,"tags":[],"sku":"K1"}` | 422 | `{"Name":"min","Price":"min","SKU":"len","Tags":"min"}` |
| `{"name":"Kopi","price":15000,"sku":"KOPI0001"}` | 422 | `{"Tags":"min"}` |
| `{"name":"Kopi","price":15000,"tags":["a","b","c","d","e","f"],"sku":"KOPI0001"}` | 422 | `{"Tags":"max"}` |

The fourth row: `tags` is not sent, so the slice is `nil` with 0 items and fails `min=1`. For a slice, `min=1` is enough as a replacement for `required`.

## Comparing numbers: `gt`, `gte`, `lt`, `lte`, `eq`, `ne`

**What it is for:** a transfer amount must be positive, a discount below 100%, a shipping fee cannot be negative, the API version must match exactly, certain usernames are forbidden.

| Rule | Meaning | Example |
| --- | --- | --- |
| `gt` / `gte` | greater than / greater than or equal | `gt=0`, `gte=0` |
| `lt` / `lte` | less than / less than or equal | `lt=1`, `lte=50000000` |
| `eq` / `ne` | equal / not equal | `eq=2`, `ne=admin` |

```go
type TransferRequest struct {
	Amount   int     `json:"amount"   binding:"gt=0,lte=50000000"`
	Fee      int     `json:"fee"      binding:"gte=0"`
	Discount float64 `json:"discount" binding:"gte=0,lt=1"`
	Version  int     `json:"version"  binding:"eq=2"`
	ToUser   string  `json:"to_user"  binding:"ne=admin"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"amount":150000,"fee":0,"discount":0.1,"version":2,"to_user":"budi"}` | 200 | passes |
| `{"amount":0,"fee":-1,"discount":1,"version":1,"to_user":"admin"}` | 422 | `{"Amount":"gt","Discount":"lt","Fee":"gte","ToUser":"ne","Version":"eq"}` |
| `{"amount":50000001,"version":2}` | 422 | `{"Amount":"lte"}` |

`gt=0` fits an amount better than `required`: the message is clearly about "must be more than 0", and negative numbers are rejected too. For a `string`, `eq` and `ne` compare the text.

## Choosing from a list: `oneof`, `oneofci`

**What it is for:** order status, payment method, sort column, color filter, or user role, where the value may only come from a fixed list.

| Rule | Meaning | Example |
| --- | --- | --- |
| `oneof` | must be one of the list (space-separated) | `oneof=pending paid cancelled` |
| `oneofci` | like `oneof`, upper and lower case count as the same | `oneofci=red green blue` |
| `oneof='a b' c` | values that contain a space are wrapped in single quotes | `oneof='new york' jakarta` |
| `ne=x,ne=y` | none of the list | `ne=root,ne=admin` |

```go
type OrderFilter struct {
	Status   string `form:"status"   binding:"omitempty,oneof=pending paid cancelled"`
	Color    string `form:"color"    binding:"omitempty,oneofci=red green blue"`
	City     string `form:"city"     binding:"omitempty,oneof='new york' jakarta"`
	Username string `form:"username" binding:"omitempty,ne=root,ne=admin"`
}

// router.GET("/orders", checkQuery[OrderFilter])
```

| URL | Status | Result |
| --- | --- | --- |
| `/orders?status=paid&color=RED&city=new+york&username=budi` | 200 | passes |
| `/orders?status=shipped&color=purple&city=bandung&username=root` | 422 | `{"City":"oneof","Color":"oneofci","Status":"oneof","Username":"ne"}` |
| `/orders?username=admin` | 422 | `{"Username":"ne"}` |
| `/orders?city=new` | 422 | `{"City":"oneof"}` |

- `color=RED` passes `oneofci`, but would fail a plain `oneof`.
- `new+york` in a URL means `new york` (`+` is a space), and matches `'new york'`. `new` alone does not match.

**Version trap:** the latest validator documentation has a `noneof` rule (the opposite of `oneof`). This rule **does not exist yet** in validator v10.30.1, which Gin v1.12.0 brings in. Using it causes the panic `Undefined validation function 'noneof' on field 'Username'` (500 with `gin.Recovery()`). Use `ne=root,ne=admin` as in the example above.

## Text formats: `email`, `url`, `uuid`, `e164`, `datetime`, and more

**What it is for:** contact and profile forms: email, website, phone number, an ID from the client, date of birth, zip code, username.

```go
type ContactRequest struct {
	Email      string `json:"email"       binding:"required,email"`
	Website    string `json:"website"     binding:"omitempty,url"`
	Phone      string `json:"phone"       binding:"omitempty,e164"`
	UserID     string `json:"user_id"     binding:"required,uuid4"`
	BirthDate  string `json:"birth_date"  binding:"omitempty,datetime=2006-01-02"`
	PostalCode string `json:"postal_code" binding:"omitempty,numeric,len=5"`
	Username   string `json:"username"    binding:"omitempty,alphanum"`
}
```

| Rule | Meaning |
| --- | --- |
| `email` | an email address |
| `url` | a full URL with a scheme (`https://`, `ftp://`, ...) |
| `e164` | an international phone number: `+` and a country code are required |
| `uuid` / `uuid4` | a UUID of any version / version 4 only |
| `datetime=layout` | date text matching a Go layout, for example `2006-01-02` |
| `numeric` | a number, minus sign and decimals allowed |
| `alphanum` | ASCII letters and digits only |

| Body | Status | Result |
| --- | --- | --- |
| `{"email":"budi@mail.com","website":"https://budi.dev","phone":"+628123456789","user_id":"550e8400-e29b-41d4-a716-446655440000","birth_date":"1999-12-31","postal_code":"10110","username":"budi99"}` | 200 | passes |
| `{"email":"budi@","website":"budi.dev","phone":"08123456789","user_id":"42","birth_date":"31-12-1999","postal_code":"1011a","username":"budi_99"}` | 422 | `{"BirthDate":"datetime","Email":"email","Phone":"e164","PostalCode":"numeric","UserID":"uuid4","Username":"alphanum","Website":"url"}` |
| `{"email":"budi@mail.com","user_id":"01890a5d-ac96-774b-bcce-b302099a8057","postal_code":"101100"}` | 422 | `{"PostalCode":"len","UserID":"uuid4"}` |

From this table:

- `08123456789` fails `e164`. A local number must first be converted to the `+62...` format, or use your own rule.
- `budi.dev` fails `url` because there is no `https://`.
- A version 7 UUID (`01890a5d-...-774b-...`) is rejected by `uuid4`. If the client may send any UUID version, use `uuid`. The `uuid7` rule does not exist yet in v10.30.1.
- The `_` in `budi_99` is neither a letter nor a digit, so it fails `alphanum`.

### `number` vs `numeric`

Both are for **strings** that hold a number (for example a zip code or an account number sent as text):

```go
type NumberCheck struct {
	Number  string `json:"number"  binding:"omitempty,number"`
	Numeric string `json:"numeric" binding:"omitempty,numeric"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"number":"123","numeric":"123"}` | 200 | passes |
| `{"number":"-1","numeric":"-1.5"}` | 422 | `{"Number":"number"}` |
| `{"number":"1.5","numeric":"1,5"}` | 422 | `{"Number":"number","Numeric":"numeric"}` |

**In short:** `number` is digits 0-9 only. `numeric` allows a minus sign and a decimal point, but not a comma.

### `url` vs `http_url`

```go
type URLCheck struct {
	URL     string `json:"url"      binding:"omitempty,url"`
	HTTPURL string `json:"http_url" binding:"omitempty,http_url"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"url":"https://example.com/a?b=1","http_url":"https://example.com"}` | 200 | passes |
| `{"url":"ftp://files.example.com","http_url":"ftp://files.example.com"}` | 422 | `{"HTTPURL":"http_url"}` |
| `{"url":"example.com","http_url":"example.com"}` | 422 | `{"HTTPURL":"http_url","URL":"url"}` |

For website or webhook links, use `http_url`: only `http://` and `https://` are accepted.

### Other common formats

Every row in this table was tested with one `string` field (except `longitude`, which is a `float64`) and the rule `omitempty,<rule>`:

| Rule | Passing example | Failing example |
| --- | --- | --- |
| `alpha` | `Budi` | `Budi1` |
| `boolean` | `true` | `ya` |
| `json` | `{"a":1}` | `{a:1}` |
| `ip` | `10.0.0.1` | `10.0.0.256` |
| `hostname_port` | `localhost:8080` | `localhost` |
| `iso4217` (currency code) | `IDR` | `RP` |
| `iso3166_1_alpha2` (country code) | `ID` | `IDN` |
| `latitude` | `-6.2088` | `-91` |
| `longitude` (`float64`) | `106.8456` | `181` |
| `hexcolor` | `#ff0000` | `red` |
| `semver` | `1.2.3` | `v1.2` |
| `timezone` | `Asia/Jakarta` | `Jakarta` |
| `base64` | `aGFsbw==` | `halo!` |
| `ulid` | `01ARZ3NDEKTSV4RRFFQ69G5FAV` | `123` |

## Comparing with another field: `eqfield`, `nefield`, `gtfield`, ...

**What it is for:** the password confirmation must match, the new password must differ from the old one, the check-out date comes after check-in, the maximum price is not lower than the minimum price.

| Rule | Meaning |
| --- | --- |
| `eqfield=F` / `nefield=F` | equal / not equal to field `F` |
| `gtfield=F` / `gtefield=F` | greater than / greater than or equal to field `F` |
| `ltfield=F` / `ltefield=F` | less than / less than or equal to field `F` |

**Important:** `F` is the **Go field name** (`NewPassword`), not the JSON name (`new_password`).

```go
type ChangePasswordRequest struct {
	OldPassword string `json:"old_password" binding:"required"`
	NewPassword string `json:"new_password" binding:"required,min=8,nefield=OldPassword"`
	Confirm     string `json:"confirm"      binding:"required,eqfield=NewPassword"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"old_password":"lama12345","new_password":"baru12345","confirm":"baru12345"}` | 200 | passes |
| `{"old_password":"lama12345","new_password":"lama12345","confirm":"lama1234"}` | 422 | `{"Confirm":"eqfield","NewPassword":"nefield"}` |

If you write the JSON name, the rule **always fails**, without a panic:

```go
type WrongConfirm struct {
	NewPassword string `json:"new_password" binding:"required"`
	Confirm     string `json:"confirm"      binding:"required,eqfield=new_password"` // wrong
}
```

The body `{"new_password":"baru12345","confirm":"baru12345"}` (both equal) still gets 422 `{"Confirm":"eqfield"}`, because there is no field named `new_password` in the Go struct.

An example with a query string, for a price range filter:

```go
type PriceFilter struct {
	MinPrice int `form:"min_price" binding:"omitempty,gte=0"`
	MaxPrice int `form:"max_price" binding:"omitempty,gtefield=MinPrice"`
}
```

| URL | Status | Result |
| --- | --- | --- |
| `/prices?min_price=10000&max_price=50000` | 200 | passes |
| `/prices?min_price=50000&max_price=10000` | 422 | `{"MaxPrice":"gtefield"}` |
| `/prices?min_price=50000` | 200 | passes (an empty `max_price` is skipped by `omitempty`) |

### Dates

For `time.Time`, the rules `gt`, `gte`, `lt`, `lte` written **without a number** compare against **the current time**. `gt` means "must be in the future".

```go
type BookingRequest struct {
	CheckIn  time.Time `json:"check_in"  binding:"required,gt"`              // in the future
	CheckOut time.Time `json:"check_out" binding:"required,gtfield=CheckIn"` // after CheckIn
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"check_in":"2030-01-10T14:00:00Z","check_out":"2030-01-12T12:00:00Z"}` | 200 | passes |
| `{"check_in":"2030-01-10T14:00:00Z","check_out":"2030-01-10T14:00:00Z"}` | 422 | `{"CheckOut":"gtfield"}` |
| `{"check_in":"2020-01-10T14:00:00Z","check_out":"2020-01-12T12:00:00Z"}` | 422 | `{"CheckIn":"gt"}` |
| `{"check_in":"2030-01-10","check_out":"2030-01-12"}` | 400 | `parsing time "2030-01-10" as "2006-01-02T15:04:05Z07:00": cannot parse "" as "T"` |

The last row gets 400: a `time.Time` in a JSON body must be full RFC 3339 (`2030-01-10T14:00:00Z`). If the client only sends a date, accept it as a `string` with the rule `datetime=2006-01-02`, then convert it yourself with `time.Parse`.

## Conditionally required: `required_if`, `required_without`, ...

**What it is for:** payment forms (the card number is only required when paying by card), contacts (at least one of phone or email), addresses (the street is required when the city is filled), a coupon and a manual discount that cannot be used together.

| Rule | Required when |
| --- | --- |
| `required_if=F value` | field `F` equals `value` |
| `required_unless=F value` | field `F` does **not** equal `value` |
| `required_with=F` | field `F` is filled |
| `required_with_all=F G` | fields `F` and `G` are both filled |
| `required_without=F` | field `F` is empty |
| `required_without_all=F G` | fields `F` and `G` are both empty |
| `excluded_if`, `excluded_unless`, `excluded_with`, `excluded_without`, ... | the opposite: this field **must be empty** under the same condition |

What comes after `=` is also the Go field name. Remember too that in JSON a field that is not sent holds its empty (zero) value, so "filled" means "not `""`, `0`, `false`, or `nil`".

```go
type PaymentRequest struct {
	Method     string `json:"method"      binding:"required,oneof=card transfer cash"`
	CardNumber string `json:"card_number" binding:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `json:"bank_code"   binding:"required_if=Method transfer"`
	Change     int    `json:"change"      binding:"excluded_unless=Method cash"` // change only for cash
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"method":"card","card_number":"4111111111111111"}` | 200 | passes |
| `{"method":"card"}` | 422 | `{"CardNumber":"required_if"}` |
| `{"method":"card","card_number":"1234"}` | 422 | `{"CardNumber":"credit_card"}` |
| `{"method":"transfer"}` | 422 | `{"BankCode":"required_if"}` |
| `{"method":"transfer","bank_code":"BCA","change":5000}` | 422 | `{"Change":"excluded_unless"}` |
| `{"method":"cash","change":5000}` | 200 | passes |

`required_if=Method card,omitempty,credit_card` reads: "required when `Method` = `card`; if empty, stop here; if filled, it must be a valid card number". Without `omitempty`, `credit_card` is also checked when `Method` = `transfer` and `CardNumber` is empty, and then it fails.

```go
type ContactEither struct {
	Phone string `json:"phone" binding:"required_without=Email,omitempty,e164"`
	Email string `json:"email" binding:"required_without=Phone,omitempty,email"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"phone":"+628123456789"}` | 200 | passes |
| `{"email":"budi@mail.com"}` | 200 | passes |
| `{}` | 422 | `{"Email":"required_without","Phone":"required_without"}` |
| `{"email":"budi@"}` | 422 | `{"Email":"email"}` |

```go
type ShippingRequest struct {
	City      string  `json:"city"`
	Street    string  `json:"street"     binding:"required_with=City"`
	Lat       float64 `json:"lat"`
	Lng       float64 `json:"lng"`
	PlaceName string  `json:"place_name" binding:"required_with_all=Lat Lng"`
	Coupon    string  `json:"coupon"`
	Discount  int     `json:"discount"   binding:"excluded_with=Coupon"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{}` | 200 | passes |
| `{"city":"Bandung"}` | 422 | `{"Street":"required_with"}` |
| `{"city":"Bandung","street":"Jl. Asia Afrika 1"}` | 200 | passes |
| `{"lat":-6.9}` | 200 | passes (`lng` is still empty) |
| `{"lat":-6.9,"lng":107.6}` | 422 | `{"PlaceName":"required_with_all"}` |
| `{"coupon":"HEMAT","discount":10}` | 422 | `{"Discount":"excluded_with"}` |

**The zero trap:** a coordinate of `0` or a discount of `0` counts as "not filled". If `0` is a valid value, use a pointer (`*float64`) so "not sent" (`nil`) can be told apart from `0`.

## Text content: `contains`, `startswith`, `lowercase`, ...

**What it is for:** a voucher code must be uppercase with a certain prefix, a URL slug lowercase, a file name must end in `.pdf`, a password must contain a digit, a title must not contain HTML tags.

| Rule | Meaning |
| --- | --- |
| `contains=x` / `excludes=x` | contains / does not contain the text `x` |
| `containsany=xyz` / `excludesall=xyz` | contains at least one / none of the characters in `xyz` |
| `startswith=x` / `endswith=x` | starts / ends with `x` |
| `lowercase` / `uppercase` | all letters lowercase / all letters uppercase |

```go
type VoucherRequest struct {
	Code     string `json:"code"     binding:"required,uppercase,startswith=PROMO"`
	Slug     string `json:"slug"     binding:"omitempty,lowercase,excludes=--"`
	Filename string `json:"filename" binding:"omitempty,endswith=.pdf"`
	Password string `json:"password" binding:"required,min=8,containsany=0123456789"`
	Title    string `json:"title"    binding:"omitempty,contains=Promo,excludesall=<>"`
}
```

| Body | Status | Result |
| --- | --- | --- |
| `{"code":"PROMO2026","slug":"promo-akhir-tahun","filename":"syarat.pdf","password":"rahasia123","title":"Promo Akhir Tahun"}` | 200 | passes |
| `{"code":"promo2026","slug":"Promo-Akhir","filename":"syarat.docx","password":"rahasiasekali"}` | 422 | `{"Code":"uppercase","Filename":"endswith","Password":"containsany","Slug":"lowercase"}` |
| `{"code":"DISKON2026","slug":"promo--akhir","password":"rahasia123","title":"Diskon"}` | 422 | `{"Code":"startswith","Slug":"excludes","Title":"contains"}` |
| `{"code":"PROMO2026","password":"rahasia123","title":"Promo <b>besar</b>"}` | 422 | `{"Title":"excludesall"}` |

`containsany=0123456789` is a simple way to say "at least one digit". For more complex password rules (uppercase letters, symbols, and so on), write your own rule.

## Collections: `min`, `max`, `unique`

**What it is for:** a shopping cart with at least 1 and at most 20 items, the same product must not appear twice, coupons must not be duplicated.

| Rule | Meaning |
| --- | --- |
| `min=1` / `max=20` | minimum / maximum number of items |
| `unique` | no duplicate values |
| `unique=F` | for a slice of structs: the values of field `F` must not repeat |

```go
type CheckoutRequest struct {
	Items   []Item   `json:"items"   binding:"required,min=1,max=20,unique=ProductID"`
	Coupons []string `json:"coupons" binding:"omitempty,max=3,unique"`
}
```

`Item` is the struct from the Introduction chapter (`ProductID` is a `string` with `required`, `Qty` has `gte=1,lte=100`).

| Body | Status | Result |
| --- | --- | --- |
| `{"items":[{"product_id":"KOPI-01","qty":2},{"product_id":"TEH-01","qty":1}],"coupons":["HEMAT","ONGKIR"]}` | 200 | passes |
| `{"items":[{"product_id":"KOPI-01","qty":2},{"product_id":"KOPI-01","qty":1}],"coupons":["HEMAT","HEMAT"]}` | 422 | `{"Coupons":"unique","Items":"unique"}` |
| `{"items":[]}` | 422 | `{"Items":"min"}` |
| `{}` | 422 | `{"Items":"required"}` |
| `{"items":[{"product_id":"","qty":500}]}` | 200 | **passes** |

The last row matters: an empty `product_id` and a `qty` of 500 should fail the `Item` rules, but they pass. The rules **inside** each item are only checked when the slice tag has `dive` (`binding:"required,min=1,max=50,dive"` as in `CreateOrderRequest`). This differs from a plain struct field, whose contents are checked automatically without `dive`. The full explanation is in the [Slices, Maps & Nested Structs chapter](#gin-validation--nested).

## What does not exist

**What it is for:** knowing when to write your own rule, before spending time looking for a rule that is not there.

| Need | Why it does not exist | Instead |
| --- | --- | --- |
| regex (text patterns) | regexes often use `,` and `\|`, which clash with the tag syntax | your own rule |
| `noneof`, `uuid7` | added to the validator after v10.30.1 | `ne=a,ne=b`, `uuid`, or your own rule |
| database checks ("email already registered") | the validator only looks at the struct content | check in the service after validation |
| local phone numbers (`08...`) | `e164` only accepts the `+62...` format | your own rule |

How to write your own rules and register them on Gin's validator is in the [Custom Rules chapter](#gin-validation--custom).

## Summary

| Need | Rule |
| --- | --- |
| required / may be empty | `required` / `omitempty` |
| `0` or `false` allowed, but must be sent | pointer + `required` |
| text length, number value, item count | `min`, `max`, `len` |
| comparing numbers | `gt`, `gte`, `lt`, `lte`, `eq`, `ne` |
| choosing from a list | `oneof`, `oneofci` |
| formats | `email`, `http_url`, `e164`, `uuid`, `datetime=...`, `numeric` |
| compared with another field | `eqfield`, `nefield`, `gtfield`, `gtefield` (Go field name) |
| conditionally required | `required_if`, `required_with`, `required_without`, `excluded_*` |
| text content | `contains`, `startswith`, `endswith`, `lowercase`, `excludesall` |
| collections | `min=1`, `max`, `unique`, `unique=Field`, `dive` |
