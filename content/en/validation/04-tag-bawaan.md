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

## Collections (slice, array, map)

| Tag | Meaning |
| --- | --- |
| `dive` | Check each item of a slice, array, or map with the tags that follow |
| `keys` ... `endkeys` | The tags between them apply to the map **keys** |
| `unique` | No duplicate items allowed. For a slice of structs: `unique=Email` |

The full explanation is in the Slices, Maps & Nested Structs chapter.

## Struct (rarely used)

| Tag | Meaning |
| --- | --- |
| `structonly` | Run only struct-level validation, skip the tags on the fields inside |
| `nostructlevel` | Run the tags on the fields, skip struct-level validation |

Struct-level validation is covered in the Struct-Level Validation & Custom Types chapter.

## What does not exist: a `regexp` tag

There is no tag for regex (text patterns). The reason is that regexes often use commas and pipes (`|`), and both clash with the way tags are written. So if you need a regex, write your own rule (custom validation, covered in the Aliases & Custom Validation chapter).
