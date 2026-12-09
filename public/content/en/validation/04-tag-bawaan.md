The validator already comes with many ready-to-use rules, called **built-in tags**. This chapter lists the most commonly used ones, grouped by what they are for. No need to memorise them: use this chapter as a dictionary and open it when you need it. The full list is in the [package documentation](https://pkg.go.dev/github.com/go-playground/validator/v10).

## Required and optional

These decide whether a field may be empty. Remember, "empty" here means the **zero value**, the default Go value when a field is not filled (`""`, `0`, `false`, `nil`).

| Tag | Meaning |
| --- | --- |
| `required` | Must be filled (must not be the zero value) |
| `omitempty` | If empty, skip all the following tags |
| `omitnil` | Skip if the value is `nil` |
| `omitzero` | Skip if zero value, including a pointer that points to a zero value |
| `isdefault` | The opposite of `required`: must be empty (zero value) |
| `-` | This field is not checked at all |

Examples of the items in the table above:

```go
type UpdateUser struct {
	ID       int      `validate:"required"`        // required, 0 is rejected
	Nickname string   `validate:"omitempty,min=3"` // may be empty; if set, min 3
	Bio      *string  `validate:"omitnil,min=3"`   // nil is skipped; "" is still checked
	Tags     []string `validate:"omitzero,min=1"`  // nil and [] are skipped
	Role     string   `validate:"isdefault"`       // must be empty (set by the server)
	Note     string   `validate:"-"`               // not checked at all
}
```

## Comparing values

For rules like "at least 3", "at most 100", or "must be one of this list".

| Tag | Meaning | Example |
| --- | --- | --- |
| `eq` / `ne` | equal to / not equal to | `eq=1`, `ne=admin` |
| `gt` / `gte` | greater than / greater than or equal to | `gt=0`, `gte=17` |
| `lt` / `lte` | less than / less than or equal to | `lt=100`, `lte=60` |
| `min` / `max` | lower bound / upper bound (for strings and slices: the length) | `min=3,max=50` |
| `len` | the length (or value) must be exactly this | `len=16` |
| `oneof` | must be one of the listed values (space-separated) | `oneof=pending paid cancelled` |
| `oneofci` | like `oneof`, but upper and lower case count as the same | `oneofci=red green` |
| `noneof` | must not be one of the listed values | `noneof=root admin` |
| `eq_ignore_case` / `ne_ignore_case` | equal / not equal, upper and lower case count as the same | `eq_ignore_case=yes` |

Examples of the items in the table above:

```go
// every line below returns <nil> (passes)
validate.Var(1, "eq=1")                              // exactly 1
validate.Var("budi", "ne=admin")                     // not "admin"
validate.Var(5000, "gt=0")                           // more than 0
validate.Var(17, "gte=17")                           // 17 or more
validate.Var(99, "lt=100")                           // less than 100
validate.Var(60, "lte=60")                           // 60 or less
validate.Var("Laptop", "min=3,max=50")               // length 3 to 50
validate.Var("ABCD1234EFGH5678", "len=16")           // exactly 16 characters
validate.Var("paid", "oneof=pending paid cancelled") // in the list
validate.Var("RED", "oneofci=red green")             // upper case also passes
validate.Var("budi", "noneof=root admin")            // not root or admin
validate.Var("YES", "eq_ignore_case=yes")            // equal to "yes"
validate.Var("Yes", "ne_ignore_case=no")             // not "no" or "NO"
```

Only for `time.Time` (date and time): `gt`, `gte`, `lt`, `lte` written **without a number** are compared with the **current time**. For example, `gt` means "must be in the future".

## Comparing with another field

For rules that involve two fields. For example "the password confirmation must equal the password" or "the checkout date must be after the checkin date".

**Important:** what goes after `=` is the **Go field name** (for example `Password`), not the JSON name (`password`).

| Tag | Meaning | Example |
| --- | --- | --- |
| `eqfield` / `nefield` | equal / not equal to another field | `eqfield=Password` |
| `gtfield` / `gtefield` | greater than (or equal to) another field | `gtfield=StartDate` |
| `ltfield` / `ltefield` | less than (or equal to) another field | `ltefield=MaxPrice` |
| `eqcsfield`, `necsfield`, `gtcsfield`, ... | same as above, but the other field is in another struct (*cross struct*) | `eqcsfield=Parent.ID` |
| `fieldcontains` / `fieldexcludes` | contains / does not contain the value of another field | `fieldexcludes=Username` |

```go
type Booking struct {
	CheckIn  time.Time `validate:"required,gt"`               // in the future
	CheckOut time.Time `validate:"required,gtfield=CheckIn"`
	Password string    `validate:"required,min=8,nefield=Email"`
	Email    string    `validate:"required,email"`
}

// other tags from the table
type ChangePassword struct {
	Username string
	Password string `validate:"required,fieldexcludes=Username"` // does not contain the username
	Confirm  string `validate:"eqfield=Password"`                // equal to Password
}

type PriceFilter struct {
	MinPrice int `validate:"ltefield=MaxPrice"` // not more than MaxPrice
	MaxPrice int `validate:"gtefield=MinPrice"` // not less than MinPrice
}

type Promo struct {
	Price      int
	PromoPrice int `validate:"ltfield=Price"` // must be cheaper than Price
}

type Merchant struct {
	Domain string
	Email  string `validate:"fieldcontains=Domain"` // email contains the store domain
}

// cross struct: the other field is in another struct (Invoice)
type Invoice struct {
	UserID int
	PaidAt time.Time
}

type Order struct {
	UserID     int       `validate:"eqcsfield=Invoice.UserID"` // buyer = payer
	ApproverID int       `validate:"necsfield=Invoice.UserID"` // approver is not the payer
	ShippedAt  time.Time `validate:"gtcsfield=Invoice.PaidAt"` // shipped after it was paid
	Invoice    Invoice
}
```

What the example above means:

- `CheckIn` must be in the future.
- `CheckOut` must be after `CheckIn`.
- `Password` must be at least 8 characters and must not equal `Email`.

## Conditionally required

Sometimes a field is only required in certain cases. For example, in a payment form: the card number is only required if the user chose to pay by card.

| Tag | Required if | Example |
| --- | --- | --- |
| `required_if` | another field has a given value | `required_if=Method card` |
| `required_unless` | another field does **not** have a given value | `required_unless=Type guest` |
| `required_with` | any of the named fields is already filled | `required_with=Street City` |
| `required_with_all` | all of the named fields are already filled | `required_with_all=Lat Lng` |
| `required_without` | any of the named fields is still empty | `required_without=Phone` |
| `required_without_all` | all of the named fields are still empty | `required_without_all=Phone Email` |
| `excluded_if`, `excluded_unless`, `excluded_with`, `excluded_without` ... | the opposite: this field **must be empty** under the same conditions | `excluded_with=CouponCode` |

`required_if` can take several pairs at once. For example, `required_if=Country ID Type company` means required if Country=ID **and** Type=company.

```go
type Payment struct {
	Method     string `validate:"required,oneof=card transfer cash"`
	CardNumber string `validate:"required_if=Method card,omitempty,credit_card"`
	BankCode   string `validate:"required_if=Method transfer"`
}

type Contact struct {
	Phone string `validate:"required_without=Email,omitempty,e164"`
	Email string `validate:"required_without=Phone,omitempty,email"`
}

// other tags from the table
type Checkout struct {
	Type       string `validate:"required,oneof=guest member"`
	MemberID   string `validate:"required_unless=Type guest"`  // required unless Type = guest
	Points     int    `validate:"excluded_unless=Type member"` // must be 0 unless member
	Street     string `validate:"required_with=City"`          // required if City is set
	City       string
	Lat        float64
	Lng        float64
	PlaceName  string `validate:"required_with_all=Lat Lng"` // required if Lat and Lng are set
	Phone      string
	Email      string
	Address    string `validate:"required_without_all=Phone Email"` // required if Phone and Email are empty
	Newsletter bool   `validate:"excluded_without=Email"`           // must be false if Email is empty
	Method     string
	CardNumber string `validate:"excluded_if=Method cash"` // must be empty when paying cash
	CouponCode string
	Discount   int `validate:"excluded_with=CouponCode"` // must be 0 when a coupon is used
}
```

What the example above means:

- `Payment`: if `Method` = `card`, `CardNumber` must be filled and must look like a credit card number. If `Method` = `transfer`, `BankCode` must be filled.
- `Contact`: at least one of `Phone` or `Email` must be filled. If `Phone` is empty, `Email` is required. If `Email` is empty, `Phone` is required.

## String (text)

Some terms used in this table:

- **ASCII**: plain Latin letters (a-z, A-Z), digits, and standard punctuation. Letters like `é` or Japanese characters are not ASCII.
- **unicode**: all letters from all languages, including non-ASCII ones.
- **rune**: one character in Go.

| Tag | Meaning |
| --- | --- |
| `alpha`, `alphanum` | ASCII letters only / ASCII letters and digits only |
| `alphaunicode`, `alphanumunicode` | letters (and digits), including unicode letters |
| `alphaspace`, `alphanumspace` | like `alpha` / `alphanum`, plus spaces allowed |
| `ascii`, `printascii`, `multibyte` | ASCII only / printable ASCII only / contains multibyte characters (non-ASCII characters) |
| `lowercase`, `uppercase` | all lowercase / all uppercase |
| `contains=x`, `containsany=xyz`, `containsrune=x` | contains the text `x` / contains any character from `xyz` / contains the character `x` |
| `excludes=x`, `excludesall=xyz`, `excludesrune=x` | the opposite: does not contain |
| `startswith=x`, `endswith=x` | starts with / ends with `x` |
| `startsnotwith=x`, `endsnotwith=x` | does not start with / does not end with `x` |
| `number` | a whole number with no sign: `"123"` passes, `"-1"` and `"1.5"` fail |
| `numeric` | a number, a minus sign and decimals allowed: `"-1.5"` passes |
| `boolean` | can be read by `strconv.ParseBool`: `true`, `false`, `1`, `0`, `t`, `f` |
| `hexadecimal`, `base64`, `base64url` | encoding formats (ways of writing data as text) |
| `json`, `jwt` | valid JSON / shaped like a JWT token |
| `html` | is an HTML tag: `<b>x</b>` passes, `x` fails |
| `datetime=layout` | matches a `time.Parse` date layout: `datetime=2006-01-02` |
| `timezone` | a time zone name: `Asia/Jakarta` |
| `uuid`, `uuid4`, `uuid7`, `ulid` | ID formats |
| `semver`, `cron` | a version number like `1.2.3` / a cron schedule |

Examples of the items in the table above:

```go
// every line below returns <nil> (passes)
validate.Var("Budi", "alpha")                                 // ASCII letters only
validate.Var("Budi123", "alphanum")                           // letters and digits
validate.Var("José", "alphaunicode")                          // the letter é is allowed
validate.Var("José2", "alphanumunicode")                      // unicode letters and digits
validate.Var("Budi Santoso", "alphaspace")                    // letters and spaces
validate.Var("Jalan Mawar 12", "alphanumspace")               // letters, digits, spaces
validate.Var("Halo!", "ascii")                                // ASCII only
validate.Var("Halo!", "printascii")                           // printable ASCII
validate.Var("José", "multibyte")                             // has a non-ASCII character (é)
validate.Var("budi", "lowercase")                             // all lower case
validate.Var("IDR", "uppercase")                              // all upper case
validate.Var("kopi susu", "contains=kopi")                    // contains the text "kopi"
validate.Var("kopi-susu", "containsany=-_")                   // contains - or _
validate.Var("budi@mail.com", "containsrune=@")               // contains the character @
validate.Var("kopi susu", "excludes=teh")                     // does not contain "teh"
validate.Var("budi_01", "excludesall=!#$")                    // no ! # $
validate.Var("budi", "excludesrune=@")                        // no @ character
validate.Var("INV-001", "startswith=INV-")                    // starts with INV-
validate.Var("logo.png", "endswith=.png")                     // ends with .png
validate.Var("budi", "startsnotwith=_")                       // does not start with _
validate.Var("budi", "endsnotwith=.")                         // does not end with a dot
validate.Var("123", "number")                                 // digits only
validate.Var("-1.5", "numeric")                               // minus and decimals allowed
validate.Var("true", "boolean")                               // readable by strconv.ParseBool
validate.Var("ff00aa", "hexadecimal")                         // hexadecimal number
validate.Var("aGFsbw==", "base64")                            // "halo" in base64
validate.Var("aGFsbw==", "base64url")                         // URL-safe base64
validate.Var(`{"id":1}`, "json")                              // valid JSON
validate.Var("aaa.bbb.ccc", "jwt")                            // three parts separated by dots
validate.Var("<b>x</b>", "html")                              // has an HTML tag
validate.Var("2026-01-31", "datetime=2006-01-02")             // date matching the layout
validate.Var("Asia/Jakarta", "timezone")                      // time zone name
validate.Var("550e8400-e29b-41d4-a716-446655440000", "uuid")  // UUID of any version
validate.Var("550e8400-e29b-41d4-a716-446655440000", "uuid4") // UUID version 4
validate.Var("01890a5d-ac96-774b-bcce-b302099a8057", "uuid7") // UUID version 7
validate.Var("01ARZ3NDEKTSV4RRFFQ69G5FAV", "ulid")            // ULID, 26 characters
validate.Var("1.2.3", "semver")                               // version number
validate.Var("*/5 * * * *", "cron")                           // every 5 minutes
```

`number` and `numeric` are often mixed up. In short: `number` is only digits 0-9, `numeric` may have a minus sign and a decimal point.

## Network and web

| Tag | Example that passes |
| --- | --- |
| `email` | `budi@example.com` |
| `url` | `https://example.com/a?b=1` (a scheme like `https://` is required; just `example.com` fails) |
| `http_url`, `https_url` | only ones starting with `http://`/`https://` |
| `uri` | a URI, including a path starting with `/` (for example `/a/b`). `a/b` without a leading `/` is rejected |
| `hostname`, `fqdn` | `api.example.com` |
| `hostname_port` | `localhost:8080` |
| `port` | `8080` |
| `ip`, `ipv4`, `ipv6` | `10.0.0.1`, `::1` |
| `cidr`, `cidrv4`, `cidrv6` | `10.0.0.0/8` (a range of IP addresses) |
| `mac` | `00:1A:2B:3C:4D:5E` (the MAC address of a network device) |
| `e164` | `+628123456789` (international phone number format: `+` and the country code are required) |

Examples of the items in the table above:

```go
// every line below returns <nil> (passes)
validate.Var("budi@example.com", "email")        // email address
validate.Var("https://example.com/a?b=1", "url") // full URL with a scheme
validate.Var("http://example.com", "http_url")   // starts with http:// or https://
validate.Var("https://example.com", "https_url") // https:// only
validate.Var("/a/b", "uri")                      // path starting with /
validate.Var("api.example.com", "hostname")      // host name
validate.Var("api.example.com", "fqdn")          // fully qualified domain name
validate.Var("localhost:8080", "hostname_port")  // host:port
validate.Var(8080, "port")                       // number 1 to 65535 (int type, not string)
validate.Var("10.0.0.1", "ip")                   // IPv4 or IPv6
validate.Var("10.0.0.1", "ipv4")                 // IPv4 only
validate.Var("::1", "ipv6")                      // IPv6 only
validate.Var("10.0.0.0/8", "cidr")               // IPv4 or IPv6 range
validate.Var("10.0.0.0/8", "cidrv4")             // IPv4 range only
validate.Var("2001:db8::/32", "cidrv6")          // IPv6 range only
validate.Var("00:1A:2B:3C:4D:5E", "mac")         // MAC address
validate.Var("+628123456789", "e164")            // international phone number

// these two lines fail
validate.Var("example.com", "url")  // fails: no https:// scheme
validate.Var("08123456789", "e164") // fails: must be +62...
```

**Gotcha:** a phone number like `08123456789` fails `e164`. It must be converted to the `+62...` format first.

## Other formats

| Tag | Meaning |
| --- | --- |
| `latitude`, `longitude` | location coordinates |
| `iso3166_1_alpha2`, `iso3166_1_alpha3` | country codes: `ID`, `IDN` |
| `iso4217` | currency code: `IDR` |
| `bcp47_language_tag` | language code: `id-ID` |
| `postcode_iso3166_alpha2=ID` | postal code for a specific country |
| `credit_card`, `luhn_checksum` | card number |
| `hexcolor`, `rgb`, `rgba`, `hsl` | color codes |
| `md5`, `sha256`, `sha512` | hash shapes |
| `file`, `dir`, `filepath` | the file / folder really exists on disk, or a valid path |
| `image`, `mimetype=...` | an image file / a file with a specific MIME type |

Examples of the items in the table above:

```go
// every line below returns <nil> (passes)
validate.Var("-6.2088", "latitude")                 // latitude
validate.Var("106.8456", "longitude")               // longitude
validate.Var("ID", "iso3166_1_alpha2")              // 2-letter country code
validate.Var("IDN", "iso3166_1_alpha3")             // 3-letter country code
validate.Var("IDR", "iso4217")                      // currency code
validate.Var("id-ID", "bcp47_language_tag")         // language code
validate.Var("10110", "postcode_iso3166_alpha2=ID") // Indonesian postal code
validate.Var("4111111111111111", "credit_card")     // card number (Visa sample)
validate.Var("79927398713", "luhn_checksum")        // passes the Luhn check
validate.Var("#ff0000", "hexcolor")                 // hex color
validate.Var("rgb(255,0,0)", "rgb")                 // rgb color
validate.Var("rgba(255,0,0,0.5)", "rgba")           // rgba color
validate.Var("hsl(0,100%,50%)", "hsl")              // hsl color
validate.Var(strings.Repeat("a", 32), "md5")        // 32 hex characters
validate.Var(strings.Repeat("a", 64), "sha256")     // 64 hex characters
validate.Var(strings.Repeat("a", 128), "sha512")    // 128 hex characters
validate.Var("uploads/logo.png", "filepath")        // valid path, the file need not exist yet

// the result depends on the disk when the program runs
validate.Var("go.mod", "file")                         // passes if the go.mod file exists
validate.Var("uploads", "dir")                         // passes if the uploads folder exists
validate.Var("uploads/logo.png", "image")              // passes if the file exists and is an image
validate.Var("uploads/logo.png", "mimetype=image/png") // passes if the file exists and is a PNG
```

## Collections (slice, array, map)

| Tag | Meaning |
| --- | --- |
| `dive` | Check each item of a slice, array, or map with the tags that follow |
| `keys` ... `endkeys` | The tags between them apply to the map **keys** |
| `unique` | No duplicate items allowed. For a slice of structs: `unique=Email` |

Examples of the items in the table above:

```go
type User struct {
	Email string `validate:"required,email"`
}

type Product struct {
	Tags   []string       `validate:"dive,required,min=2"`            // every tag required, min 2 characters
	Prices map[string]int `validate:"dive,keys,iso4217,endkeys,gt=0"` // key: currency code, value > 0
	SKUs   []string       `validate:"unique"`                         // no duplicates allowed
	Owners []User         `validate:"unique=Email"`                   // each owner needs a different Email
}
```

The full explanation is in the Slices, Maps & Nested Structs chapter.

## Struct (rarely used)

| Tag | Meaning |
| --- | --- |
| `structonly` | Run only struct-level validation, skip the tags on the fields inside |
| `nostructlevel` | Skip this struct entirely: neither its field tags nor struct-level validation run |

Examples of the items in the table above:

```go
type Address struct {
	City string `validate:"required"`
}

type Shipment struct {
	From Address `validate:"structonly"`    // only struct-level validation; City tag skipped
	To   Address `validate:"nostructlevel"` // City tag and struct-level validation skipped
}
```

Struct-level validation is covered in the Struct-Level Validation & Custom Types chapter.

## What does not exist: a `regexp` tag

There is no tag for regex (text patterns). The reason is that regexes often use commas and pipes (`|`), and both clash with the way tags are written. So if you need a regex, write your own rule (custom validation, covered in the Aliases & Custom Validation chapter).
