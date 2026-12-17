A quick-lookup summary of Gin validation syntax. Each section shows several versions of the syntax for the same job as cards, so they are easy to compare. **Click a card to open its code and explanation in a large view.** With a mouse, just hover over a card to peek at its explanation. Cards marked ★ with a colored border are the recommended version. Full explanations are in each chapter.

All results on this page were run with Gin v1.12.0 and validator v10.30.1 (the version Gin pulls in), through `ShouldBind...` in a Gin handler.

```guide
{
  "q": "What code are you looking for?",
  "options": [
    {
      "label": "Setting up the validator and reading requests",
      "hint": "Engine · ShouldBindJSON · ShouldBindQuery",
      "q": "Which part?",
      "options": [
        {
          "label": "One-time settings in main",
          "hint": "binding.Validator.Engine()",
          "q": "Which setting?",
          "options": [
            {
              "label": "Getting Gin's validator",
              "hint": "binding.Validator.Engine()",
              "cards": ["Setting up Gin's validator / Get Gin's engine ★"]
            },
            {
              "label": "Field names in errors follow JSON",
              "hint": "RegisterTagNameFunc",
              "cards": ["Setting up Gin's validator / Field names follow JSON ★"]
            },
            {
              "label": "Order of setup and router",
              "hint": "SetupValidator() → gin.New()",
              "cards": ["Setting up Gin's validator / Register before the first request"]
            }
          ]
        },
        {
          "label": "Reading data from the request",
          "hint": "ShouldBindJSON · Query · Uri · Header",
          "q": "Where does the data come from?",
          "options": [
            {
              "label": "JSON body",
              "hint": "ShouldBindJSON",
              "cards": ["Reading input / JSON body: ShouldBindJSON ★"]
            },
            {
              "label": "Query string (?page=2)",
              "hint": "ShouldBindQuery + form",
              "cards": ["Reading input / Query string: ShouldBindQuery ★"]
            },
            {
              "label": "Path parameter (/users/:id)",
              "hint": "ShouldBindUri + uri",
              "cards": ["Reading input / Path parameter: ShouldBindUri"]
            },
            {
              "label": "Header (API key, token)",
              "hint": "ShouldBindHeader + header",
              "cards": ["Reading input / Header: ShouldBindHeader"]
            },
            {
              "label": "HTML form or JSON, by Content-Type",
              "hint": "ShouldBind",
              "cards": ["Reading input / Form or JSON: ShouldBind"]
            },
            {
              "label": "File upload",
              "hint": "ShouldBind + *multipart.FileHeader",
              "cards": ["Reading input / File upload: multipart"]
            },
            {
              "label": "Reading the same body twice",
              "hint": "ShouldBindBodyWithJSON",
              "cards": ["Reading input / Body twice: ShouldBindBodyWithJSON"]
            }
          ]
        },
        {
          "label": "Bind or ShouldBind",
          "hint": "ShouldBindJSON · BindJSON",
          "q": "Who writes the response on failure?",
          "options": [
            {
              "label": "Me (422, my own messages)",
              "hint": "ShouldBindJSON",
              "cards": ["Bind or ShouldBind / ShouldBindJSON ★"]
            },
            {
              "label": "Gin answers 400 right away",
              "hint": "BindJSON",
              "cards": ["Bind or ShouldBind / BindJSON"]
            }
          ]
        }
      ]
    },
    {
      "label": "Writing rules in the binding tag",
      "hint": "required · min · email · oneof",
      "q": "What kind of rule?",
      "options": [
        {
          "label": "Combining rules",
          "hint": ", · | · omitempty · -",
          "q": "How to combine?",
          "options": [
            {
              "label": "Every rule must pass",
              "hint": "required,min=3,max=10",
              "cards": ["binding tag syntax / Comma = AND ★"]
            },
            {
              "label": "One rule is enough",
              "hint": "email|e164",
              "cards": ["binding tag syntax / Pipe = OR"]
            },
            {
              "label": "May be empty, checked when filled",
              "hint": "omitempty",
              "cards": ["binding tag syntax / omitempty: may be empty ★"]
            },
            {
              "label": "Don't check this field",
              "hint": "binding:\"-\"",
              "cards": ["binding tag syntax / Dash: skip the field"]
            }
          ]
        },
        {
          "label": "Length, number limits, choices",
          "hint": "min · max · len · gte · lte · oneof",
          "q": "What is limited?",
          "options": [
            {
              "label": "Text length",
              "hint": "min · max",
              "cards": ["Length and value limits / Text length: min/max ★"]
            },
            {
              "label": "Exact length (zip code, OTP)",
              "hint": "len + numeric",
              "cards": ["Length and value limits / Exact length: len"]
            },
            {
              "label": "Number value",
              "hint": "gte · lte",
              "cards": ["Length and value limits / Number limits: gte/lte ★"]
            },
            {
              "label": "Slice item count",
              "hint": "required,min=1,max=3",
              "cards": ["Length and value limits / Slice item count"]
            },
            {
              "label": "Only certain values",
              "hint": "oneof",
              "cards": ["Length and value limits / Fixed choices: oneof ★"]
            }
          ]
        },
        {
          "label": "Text formats",
          "hint": "email · url · uuid · e164 · datetime",
          "q": "Which format?",
          "options": [
            {
              "label": "Email",
              "hint": "email",
              "cards": ["Formats / Email ★"]
            },
            {
              "label": "URL",
              "hint": "url · http_url",
              "cards": ["Formats / URL: url and http_url"]
            },
            {
              "label": "UUID",
              "hint": "uuid · uuid4",
              "cards": ["Formats / UUID"]
            },
            {
              "label": "Phone number",
              "hint": "e164",
              "cards": ["Formats / Phone number: e164"]
            },
            {
              "label": "Date as text",
              "hint": "datetime=2006-01-02",
              "cards": ["Formats / Date: datetime"]
            },
            {
              "label": "Only digits or letters",
              "hint": "numeric · number · alphanum",
              "cards": ["Formats / Digits and letters: numeric, number, alphanum"]
            },
            {
              "label": "Prefix, forbidden words, unique items",
              "hint": "startswith · excludes · unique",
              "cards": ["Formats / Text and slice contents: startswith, excludes, unique"]
            }
          ]
        },
        {
          "label": "Comparing with another field",
          "hint": "eqfield · gtfield · nefield",
          "q": "Which comparison?",
          "options": [
            {
              "label": "Must be equal (password confirmation)",
              "hint": "eqfield",
              "cards": ["Comparing fields / Equal: eqfield ★"]
            },
            {
              "label": "Must be greater (end date)",
              "hint": "gtfield",
              "cards": ["Comparing fields / Greater: gtfield"]
            },
            {
              "label": "Must differ (new password)",
              "hint": "nefield",
              "cards": ["Comparing fields / Different: nefield"]
            }
          ]
        },
        {
          "label": "Required only in some conditions",
          "hint": "required_if · required_with · without",
          "q": "Which condition?",
          "options": [
            {
              "label": "When another field has a certain value",
              "hint": "required_if",
              "cards": ["Conditionally required / required_if ★"]
            },
            {
              "label": "When another field is filled",
              "hint": "required_with",
              "cards": ["Conditionally required / required_with"]
            },
            {
              "label": "At least one is filled",
              "hint": "required_without",
              "cards": ["Conditionally required / required_without ★"]
            },
            {
              "label": "Forbidden in some conditions",
              "hint": "excluded_if",
              "cards": ["Conditionally required / excluded_if"]
            }
          ]
        }
      ]
    },
    {
      "label": "Nested structs, slices, and maps",
      "hint": "dive · keys · endkeys · *Address",
      "q": "What shape is the data?",
      "options": [
        {
          "label": "A struct inside a struct",
          "hint": "Address / *Address + required",
          "q": "Must the object be sent?",
          "options": [
            {
              "label": "No, just check its content",
              "hint": "Address Address",
              "cards": ["Nested, slices, and maps / Nested struct ★"]
            },
            {
              "label": "Yes, the object is required",
              "hint": "*Address + required",
              "cards": ["Nested, slices, and maps / Pointer struct + required ★"]
            },
            {
              "label": "Why doesn't required on a struct work?",
              "hint": "Address + required",
              "cards": ["Nested, slices, and maps / required on a plain struct"]
            }
          ]
        },
        {
          "label": "Lists and maps",
          "hint": "dive · keys,endkeys · []Item",
          "q": "What does it hold?",
          "options": [
            {
              "label": "A list of structs (order items)",
              "hint": "[]Item + dive",
              "cards": ["Nested, slices, and maps / Slice of struct: dive ★"]
            },
            {
              "label": "A list of strings or numbers",
              "hint": "max=3,dive,min=2",
              "cards": ["Nested, slices, and maps / Plain slice items: dive"]
            },
            {
              "label": "Map (keys and values)",
              "hint": "dive,keys,...,endkeys",
              "cards": ["Nested, slices, and maps / Map: keys and endkeys"]
            },
            {
              "label": "A JSON body that is an array",
              "hint": "[]Item · SliceValidationError",
              "cards": ["Nested, slices, and maps / Top-level array"]
            }
          ]
        }
      ]
    },
    {
      "label": "Errors and status codes",
      "hint": "errors.As · 400 · 413 · 422",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Choosing the status code",
          "hint": "ValidationErrors · MaxBytesError",
          "q": "Which case?",
          "options": [
            {
              "label": "Telling broken JSON from wrong values",
              "hint": "errors.As(err, &verrs)",
              "cards": ["Errors and status codes / 400 or 422: errors.As"]
            },
            {
              "label": "One helper for every status",
              "hint": "BindError(c, err)",
              "cards": ["Errors and status codes / BindError ★"]
            },
            {
              "label": "Kinds of 400 errors",
              "hint": "io.EOF · SyntaxError · UnmarshalTypeError",
              "cards": ["Errors and status codes / Kinds of 400 errors"]
            },
            {
              "label": "Rejecting unknown JSON fields",
              "hint": "EnableDecoderDisallowUnknownFields",
              "cards": ["Errors and status codes / Unknown fields"]
            },
            {
              "label": "Limiting the body size",
              "hint": "MaxBodyBytes · http.MaxBytesReader",
              "cards": ["Errors and status codes / Body too large: 413"]
            }
          ]
        },
        {
          "label": "Reading the error",
          "hint": "FieldErrors · fe.Field · fe.Tag",
          "q": "Which shape do you want?",
          "options": [
            {
              "label": "A field-to-message map for the response",
              "hint": "FieldErrors(err)",
              "cards": ["Errors and status codes / FieldErrors ★"]
            },
            {
              "label": "Reading each error yourself",
              "hint": "fe.Field · fe.Tag · fe.Param",
              "cards": ["Errors and status codes / Reading a FieldError"]
            }
          ]
        }
      ]
    },
    {
      "label": "Writing custom rules",
      "hint": "RegisterValidation · RegisterAlias",
      "q": "What is the rule like?",
      "options": [
        {
          "label": "For one field",
          "hint": "RegisterValidation · RegisterAlias",
          "q": "What form?",
          "options": [
            {
              "label": "A new tag (your own format)",
              "hint": "RegisterValidation",
              "cards": ["Custom rules / New tag: RegisterValidation ★"]
            },
            {
              "label": "A new tag that takes a parameter",
              "hint": "RegisterValidation + fl.Param()",
              "cards": ["Custom rules / Tag with a parameter"]
            },
            {
              "label": "A short name for a tag combination",
              "hint": "RegisterAlias",
              "cards": ["Custom rules / Alias: RegisterAlias"]
            }
          ]
        },
        {
          "label": "For several fields or special types",
          "hint": "RegisterStructValidation · CustomType",
          "q": "Which case?",
          "options": [
            {
              "label": "A rule that involves several fields",
              "hint": "RegisterStructValidation",
              "cards": ["Custom rules / Whole struct: RegisterStructValidation ★"]
            },
            {
              "label": "Fields of type sql.NullString and the like",
              "hint": "RegisterCustomTypeFunc",
              "cards": ["Custom rules / Wrapper types: RegisterCustomTypeFunc"]
            }
          ]
        }
      ]
    },
    {
      "label": "Error messages and translation",
      "hint": "ut.New · RegisterTranslation",
      "q": "What do you want to do?",
      "options": [
        {
          "label": "Setting up languages",
          "hint": "RegisterDefaultTranslations · FindTranslator",
          "q": "Which part?",
          "options": [
            {
              "label": "English and Indonesian messages",
              "hint": "ut.New + RegisterDefaultTranslations",
              "cards": ["Error messages and translation / Setup en + id ★"]
            },
            {
              "label": "Choosing the language from the header",
              "hint": "Accept-Language + FindTranslator",
              "cards": ["Error messages and translation / Choose from Accept-Language ★"]
            }
          ]
        },
        {
          "label": "Writing your own sentences",
          "hint": "RegisterTranslation",
          "q": "For which tag?",
          "options": [
            {
              "label": "Custom rules",
              "hint": "RegisterTranslation(\"username\")",
              "cards": ["Error messages and translation / Custom rule messages"]
            },
            {
              "label": "Replacing a built-in tag's sentence",
              "hint": "RegisterTranslation(\"required\")",
              "cards": ["Error messages and translation / Replace a built-in sentence"]
            }
          ]
        }
      ]
    },
    {
      "label": "Optional fields and PATCH",
      "hint": "omitempty · omitnil · omitzero · *string",
      "q": "Which case?",
      "options": [
        {
          "label": "The field may be left out",
          "hint": "omitempty · omitzero",
          "q": "What counts as empty?",
          "options": [
            {
              "label": "Plain empty values (\"\", 0)",
              "hint": "omitempty",
              "cards": ["Optional, pointers, and PATCH / omitempty ★"]
            },
            {
              "label": "An empty slice [] counts as empty too",
              "hint": "omitzero",
              "cards": ["Optional, pointers, and PATCH / omitzero"]
            }
          ]
        },
        {
          "label": "Telling not sent from sent empty",
          "hint": "*string · omitnil · *int + required",
          "q": "What for?",
          "options": [
            {
              "label": "Validating PATCH fields",
              "hint": "*string + omitnil",
              "cards": ["Optional, pointers, and PATCH / omitnil + pointer ★"]
            },
            {
              "label": "Required, but 0 and false are valid",
              "hint": "*int · *bool + required",
              "cards": ["Optional, pointers, and PATCH / Pointer + required: 0 and false are valid"]
            },
            {
              "label": "Changing only the fields that were sent",
              "hint": "if req.Name != nil",
              "cards": ["Optional, pointers, and PATCH / PATCH: change only what was sent ★"]
            }
          ]
        }
      ]
    },
    {
      "label": "Using your own validator",
      "hint": "binding.StructValidator · SetTagName",
      "q": "Which option?",
      "options": [
        {
          "label": "Keep using Gin's validator",
          "hint": "Engine() + tag binding",
          "q": "Is that enough?",
          "options": [
            {
              "label": "Yes, registering on Gin's engine is enough",
              "hint": "Engine().(*validator.Validate)",
              "cards": ["Replacing Gin's validator / Keep the built-in validator ★"]
            },
            {
              "label": "I only want the validate tag",
              "hint": "SetTagName(\"validate\")",
              "cards": ["Replacing Gin's validator / SetTagName(\"validate\")"]
            }
          ]
        },
        {
          "label": "Replace it with the app's validator",
          "hint": "binding.Validator = adapter",
          "q": "What form?",
          "options": [
            {
              "label": "One validator for handlers and services",
              "hint": "ValidateStruct · Engine",
              "cards": ["Replacing Gin's validator / StructValidator adapter"]
            },
            {
              "label": "Compare with the built-in validator first",
              "hint": "Engine() + tag binding",
              "cards": ["Replacing Gin's validator / Keep the built-in validator ★"]
            }
          ]
        }
      ]
    }
  ]
}
```

## Structs used

```go
type RegisterRequest struct {
	Name     string `json:"name" binding:"required,min=3"`
	Email    string `json:"email" binding:"required,email"`
	Age      int    `json:"age" binding:"gte=17,lte=120"`
	Password string `json:"password" binding:"required,min=8"`
}

type Address struct {
	City    string `json:"city" binding:"required"`
	ZipCode string `json:"zip_code" binding:"required,numeric,len=5"`
}

type Item struct {
	ProductID string `json:"product_id" binding:"required"`
	Qty       int    `json:"qty" binding:"gte=1,lte=100"`
}

type CreateOrderRequest struct {
	Items []Item `json:"items" binding:"required,min=1,max=50,dive"`
}
```

Unless stated otherwise:

- the card code sits **inside a handler**: `c` is the `*gin.Context`;
- `v` is Gin's validator: `v := binding.Validator.Engine().(*validator.Validate)`;
- the `RegisterTagNameFunc` from the "Field names follow JSON" card is installed, so field names in errors use the `json`/`form`/`uri`/`header` name;
- results are written as `field failed on 'tag'`, meaning the field path (without the struct name) and the `fe.Tag()` of each error;
- `SetupValidator()`, `fieldName`, `FieldErrors(err)`, `BindError(c, err)`, `MaxBodyBytes(limit)`, and `customMessages` are helpers from [Error Handling](#gin-validation--error-handling) and [Custom Rules](#gin-validation--custom). `FieldErrors` turns a validation error into a `field → message` map (or `nil` when it is not a validation error), and `BindError` answers 422, 400, 413, or 500.

## Setting up Gin's validator

**What it is for:** one-time settings in `main`, before the routes are built: getting Gin's validator, making field names in errors match the JSON, and getting the order right.

**Input:** none.

<div class="versions">

#### Get Gin's engine ★

Gin keeps its validator in the `binding.Validator` variable. `Engine()` returns the validator v10 object behind it.

- `.(*validator.Validate)` is a type assertion: `Engine()` returns `any`, so it has to be turned into its real type.
- `ok` is `false` when `binding.Validator` has been replaced with another validator.
- Gin creates this validator with `validator.New()` and then `SetTagName("binding")`, on first use.

**Use when:** registering anything on Gin's validator: field names, custom rules, translations.

**Watch out:** Gin does **not** set `WithRequiredStructEnabled`, and that option cannot be added after the validator is created. As a result, `required` on a struct-typed field (not a pointer) has no effect.

```go
eng := binding.Validator.Engine()
v, ok := eng.(*validator.Validate)
if !ok {
	log.Fatal("not validator v10")
}
// v = Gin's validator:
// tag "binding",
// no WithRequiredStructEnabled
```

#### Field names follow JSON ★

`RegisterTagNameFunc(fieldName)` decides the field name used in errors. `fieldName` (from the Error Handling chapter) tries the `json`, `form`, `uri`, then `header` tag.

- `strings.SplitN(..., ",", 2)[0]` drops parts like `,omitempty` or `,default=1`.
- A `-` name or no tag at all: the result is `""` and the validator uses the Go name.
- It is registered inside `SetupValidator()`.

**Use when:** building an API. The frontend knows `email`, not `Email`, and `per_page`, not `PerPage`.

**Watch out:** tag parameters like `eqfield=Password` still use the **Go name**, and that name shows up in translated messages.

```go
func fieldName(
	f reflect.StructField,
) string {
	for _, k := range []string{
		"json", "form", "uri", "header",
	} {
		name := strings.SplitN(
			f.Tag.Get(k), ",", 2,
		)[0]
		if name == "-" {
			return ""
		}
		if name != "" {
			return name
		}
	}
	return ""
}

// in SetupValidator():
// v.RegisterTagNameFunc(fieldName)
// before: Email failed on 'required'
// after:  email failed on 'required'
```

#### Register before the first request

The validator caches each struct the first time that struct is validated. Every registration has to happen before that.

- `SetupValidator()` gets the engine and registers everything.
- Only after that is the router built and the server started.

**Use when:** always. Put the validator setup on the first line of `main` (and in `TestMain` for tests).

**Watch out:** if the order is reversed, there is no error. A struct that was already validated silently keeps the old settings (tested: still `Email`, not `email`).

```go
func SetupValidator() {
	eng := binding.Validator.Engine()
	v := eng.(*validator.Validate)
	v.RegisterTagNameFunc(fieldName)
}

func main() {
	SetupValidator() // 1. register
	r := gin.New()   // 2. then router
	r.POST("/users", register)
	r.Run(":8080")
}

// reversed: a struct that was already
// validated keeps the Go name
```

</div>

**Recommendation:** one `SetupValidator()` that gets Gin's engine and installs `RegisterTagNameFunc`, called first thing in `main`. Details in [Introduction & Setup](#gin-validation--pengantar) and [Error Handling](#gin-validation--error-handling).

## Reading input

**What it is for:** reading a JSON body, query string, path parameter, header, form, or file into a struct, and validating it in the same step.

**Input:** the request the client sends is written in the comments of each card.

<div class="versions">

#### JSON body: ShouldBindJSON ★

`c.ShouldBindJSON(&req)` reads the body as JSON into `req`, then runs the rules in the `binding` tags right away.

- JSON field names come from the `json` tag.
- Every failing field is collected at once, one error per field.
- `Content-Type` is ignored: the body is always read as JSON.

**Use when:** `POST`, `PUT`, `PATCH` with a JSON body. This is the most common case.

**Watch out:** always pass a pointer (`&req`). Without `&`, the result is a JSON error, not a validation error.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
// body {"name":"Jo","email":"jo@",
// "age":15,"password":"123"}
// name failed on 'min'
// email failed on 'email'
// age failed on 'gte'
// password failed on 'min'
```

#### Query string: ShouldBindQuery ★

`c.ShouldBindQuery(&q)` reads `?page=2&sort=price` into a struct, then validates it.

- The `form` tag sets the parameter name. `default=1` is used when the parameter is missing or empty.
- The default value is validated too.
- Text that cannot become a number fails **before** validation with `*strconv.NumError`.

**Use when:** list pages with filters, sorting, and paging.

**Watch out:** `default=` does not apply to `?page=0`. A `0` that was sent is still checked and fails on `min`.

```go
type ListQuery struct {
	Page int    `form:"page,default=1" binding:"min=1"`
	Sort string `form:"sort" binding:"omitempty,oneof=name price"`
}

var q ListQuery
err := c.ShouldBindQuery(&q)
// /products → Page 1, <nil>
// ?page=0&sort=stok
//   page failed on 'min'
//   sort failed on 'oneof'
// ?page=abc → *strconv.NumError
```

#### Path parameter: ShouldBindUri

`c.ShouldBindUri(&u)` reads route parameters like `:id` into a struct.

- The `uri:"id"` tag must match the name in the route (`/users/:id`).
- The `int` type makes `abc` fail with `*strconv.NumError` (usually answered with 400).

**Use when:** detail, update, or delete endpoints with an id in the URL.

**Watch out:** use `gt=0`, not `required`, if you want the message "must be greater than 0". With `required`, id `0` is reported as "required".

```go
type UserURI struct {
	ID int `uri:"id" binding:"gt=0"`
}

// r.GET("/users/:id", getUser)
var u UserURI
err := c.ShouldBindUri(&u)
// /users/7   → ID 7, <nil>
// /users/0   → id failed on 'gt'
// /users/abc → *strconv.NumError
```

#### Header: ShouldBindHeader

`c.ShouldBindHeader(&h)` reads HTTP headers into a struct.

- The `header` tag holds the header name. Letter case does not matter.
- Because `RegisterTagNameFunc` reads the `header` tag, the field name in errors is `X-Api-Key`.

**Use when:** an API key, app version, or request id from a header.

**Watch out:** checking a header's shape is not authentication. Compare the value with the database or a secret in middleware.

```go
type AuthHeader struct {
	Token string `header:"X-Api-Key" binding:"required,len=8"`
}

var h AuthHeader
err := c.ShouldBindHeader(&h)
// no header
//   X-Api-Key failed on 'required'
// X-Api-Key: abc
//   X-Api-Key failed on 'len'
// x-api-key: abcd1234 → <nil>
```

#### Form or JSON: ShouldBind

`c.ShouldBind(&f)` picks how to read based on the method and `Content-Type`.

- `application/json` is read as JSON (`json` tag).
- `application/x-www-form-urlencoded` and `multipart/form-data` are read as a form (`form` tag).
- `GET` is read from the query string.

**Use when:** one endpoint must accept both an HTML form and JSON.

**Watch out:** a `POST` without `Content-Type` is read as a **form**. Its JSON body is ignored, and every field fails on `required`.

```go
type LoginForm struct {
	Email    string `form:"email" json:"email" binding:"required,email"`
	Password string `form:"password" json:"password" binding:"required"`
}

var f LoginForm
err := c.ShouldBind(&f)
// JSON {"email":"jo@"}
//   email failed on 'email'
//   password failed on 'required'
// form email=jo@&password=x
//   email failed on 'email'
// POST without Content-Type + JSON
//   email failed on 'required'
//   password failed on 'required'
```

#### File upload: multipart

A field of type `*multipart.FileHeader` is filled from a file in a `multipart/form-data` request.

- `binding:"required"` on the file field means the file must be sent.
- Plain text fields in the same form are read with the `form` tag.

**Use when:** uploading a profile photo, document, or product image.

**Watch out:** the validator does not check file size or type. Check `f.Avatar.Size` and the file content yourself after binding.

```go
type AvatarForm struct {
	Name   string                `form:"name" binding:"required"`
	Avatar *multipart.FileHeader `form:"avatar" binding:"required"`
}

var f AvatarForm
err := c.ShouldBind(&f)
// name=Andi + file andi.png
//   → <nil>, f.Avatar.Filename
//     = "andi.png"
// no file
//   avatar failed on 'required'
```

#### Body twice: ShouldBindBodyWithJSON

`ShouldBindBodyWithJSON` stores the body in the context after the first read, so it can be bound again to another struct.

- The first call reads the body and stores it.
- Later calls use the stored copy.

**Use when:** the body content decides which struct to use, for example `type` decides the payment rules.

**Watch out:** calling `ShouldBindJSON` twice does **not** work. The body has already been read, so the second call returns `EOF`.

```go
type PayType struct {
	Type string `json:"type" binding:"required,oneof=card bank"`
}
type CardPay struct {
	Card string `json:"card" binding:"required,len=16"`
}

var a PayType
var b CardPay
err1 := c.ShouldBindBodyWithJSON(&a)
err2 := c.ShouldBindBodyWithJSON(&b)
// body {"type":"card","card":"123"}
// err1 → <nil>
// err2 → card failed on 'len'
// with ShouldBindJSON: err2 → EOF
```

</div>

**Recommendation:** `ShouldBindJSON` for bodies, `ShouldBindQuery` for filters, `ShouldBindUri` for ids in the URL. Details in [The binding Tag & Data Sources](#gin-validation--binding-sumber).

## Bind or ShouldBind

**What it is for:** choosing who writes the response when binding fails: you, or Gin.

**Input:** the body `{}` sent to a `RegisterRequest` handler.

<div class="versions">

#### ShouldBindJSON ★

`ShouldBind...` only returns an error. The response is entirely up to the handler.

- You are free to choose the status (400, 413, 422) and the body shape.

**Use when:** always, especially when the API uses 422 for validation errors.

**Watch out:** after sending the error response, still `return`. Otherwise the code below keeps running.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
// body {} → status 422
```

#### BindJSON

`Bind...` (without "Should") calls `c.AbortWithError(400, err)` itself when it fails.

- Status 400 is written right away and locked.
- The error is still returned, but the status can no longer change.

**Use when:** a quick prototype that only needs a 400 without a custom body.

**Watch out:** a later `c.JSON(422, ...)` is still sent with status **400**, and Gin prints a warning in the debug log.

```go
var req RegisterRequest
err := c.BindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
// body {} → status stays 400
// [WARNING] Headers were already
// written. Wanted to override
// status code 400 with 422
```

</div>

**Recommendation:** always `ShouldBind...`. Details in [The binding Tag & Data Sources](#gin-validation--binding-sumber).

## binding tag syntax

**What it is for:** combining several rules on one field: required plus a minimum length, email or phone number, optional, or skipped.

**Input:** the JSON body is written in the comments of each card.

<div class="versions">

#### Comma = AND ★

Rules are separated by commas and checked left to right. All of them must pass.

- Checking stops at the first failing rule, so one field has at most one error.

**Use when:** almost every field: `required`, then shape and length rules.

**Watch out:** no space after the comma. `required, min=3` makes the validator panic the first time the struct is checked: `Undefined validation function ' min' on field 'Name'`.

```go
type Profile struct {
	Name string `json:"name" binding:"required,min=3,max=10"`
}
// {}
//   name failed on 'required'
// {"name":"Jo"}
//   name failed on 'min'
// {"name":"Jonathan Santoso"}
//   name failed on 'max'
// {"name":"Jason"} → <nil>
```

#### Pipe = OR

`|` between two tags means one of them passing is enough.

- The error's `fe.Tag()` is the whole combination: `email|e164`.

**Use when:** one field accepts two formats, for example a contact that is an email or a phone number.

**Watch out:** the built-in translations have no sentence for `email|e164`, so the message is technical. Register your own sentence.

```go
type Contact struct {
	Contact string `json:"contact" binding:"required,email|e164"`
}
// "jo@mail.com"   → <nil>
// "+628123456789" → <nil>
// "0812"
//   contact failed on 'email|e164'
// {}
//   contact failed on 'required'
```

#### omitempty: may be empty ★

A leading `omitempty` skips the field when it is empty. When it is filled, the rules after it are still checked.

- "Empty" means the zero value: `""`, `0`, `false`, or `nil`.

**Use when:** optional fields like a nickname or a second phone number.

**Watch out:** "not sent" and `""` are both skipped, because both become `""`. To tell them apart, use a pointer (the Optional, pointers, and PATCH section).

```go
type Nick struct {
	Nick string `json:"nick" binding:"omitempty,min=3"`
}
// {}            → <nil>
// {"nick":""}   → <nil>
// {"nick":"ab"}
//   nick failed on 'min'
// {"nick":"abc"} → <nil>
```

#### Dash: skip the field

`binding:"-"` makes the validator ignore the field entirely, including the struct inside it.

**Use when:** fields the server fills, not the client, such as lookup results or metadata.

**Watch out:** the field is still filled from JSON. If the client must not send it, add `json:"-"` too.

```go
type Note struct {
	Name string  `json:"name" binding:"required"`
	Meta Address `json:"meta" binding:"-"`
}
// {"name":"x"} → <nil>
// (Meta.City, which is required,
// is not checked)
```

</div>

**Recommendation:** commas to combine, a leading `omitempty` for optional fields. Details in [The binding Tag & Data Sources](#gin-validation--binding-sumber).

## Length and value limits

**What it is for:** name and password length, age limits, number of tags, a status that only allows certain values.

**Input:** the JSON body is written in the comments of each card.

<div class="versions">

#### Text length: min/max ★

On a `string`, `min` and `max` count **characters**.

- A letter like `Á` counts as one character, not by bytes.

**Use when:** names, usernames, passwords, titles.

**Watch out:** the meaning of `min`/`max` depends on the type: on numbers it is the value, on slices it is the item count.

```go
type Str struct {
	Name string `json:"name" binding:"min=3,max=20"`
}
// "Jo" → name failed on 'min'
// "Jonathan Santoso Wijaya"
//   name failed on 'max'
// "Jason" → <nil>
// "Ádi"   → <nil> (3 characters)
```

#### Exact length: len

`len=5` requires exactly 5 characters. `numeric` makes sure the content is a number.

**Use when:** zip codes, OTPs, national id numbers, country codes.

**Watch out:** `len` alone accepts `"abcde"`. Add `numeric` if it must be a number. Store zip codes as a `string` so a leading 0 is not lost.

```go
type Zip struct {
	Zip string `json:"zip" binding:"len=5,numeric"`
}
// "1234"  → zip failed on 'len'
// "abcde" → zip failed on 'numeric'
// "12345" → <nil>
```

#### Number limits: gte/lte ★

`gte` (greater than or equal) and `lte` (less than or equal) compare numeric values.

- There are also `gt` and `lt` for exclusive limits.

**Use when:** age, quantity, price, page number.

**Watch out:** a field that is not sent is `0`, so `{}` fails on `gte`. On a `string`, `lte=5` compares the **length**: `"100"` passes because its length is 3.

```go
type Num struct {
	Age int `json:"age" binding:"gte=17,lte=120"`
}
// {"age":15}  → age failed on 'gte'
// {"age":17}  → <nil>
// {"age":121} → age failed on 'lte'
// {}          → age failed on 'gte'
```

#### Slice item count

On a slice, `min` and `max` count the items.

- `required` on a slice only rejects `nil` (field not sent).

**Use when:** at least one item in the cart, at most 3 tags.

**Watch out:** `[]` passes `required`. For "at least one item", add `min=1`.

```go
type Tags struct {
	Tags []string `json:"tags" binding:"required,min=1,max=3"`
}
// {}           → tags failed on 'required'
// {"tags":[]}  → tags failed on 'min'
// ["a"]        → <nil>
// ["a","b","c","d"]
//   tags failed on 'max'
```

#### Fixed choices: oneof ★

`oneof` only accepts values in the list, separated by spaces.

**Use when:** status, role, payment method, sort order.

**Watch out:** letter case matters (`"PAID"` fails). Use `oneofci` if case may differ. Values with spaces can be written in single quotes: `oneof='a b' c`.

```go
type Order struct {
	Status string `json:"status" binding:"required,oneof=pending paid shipped"`
}
// "paid" → <nil>
// "PAID" → status failed on 'oneof'
// "done" → status failed on 'oneof'
// {}     → status failed on 'required'
```

</div>

**Recommendation:** `min`/`max` for text, `gte`/`lte` for numbers, `oneof` for fixed choices. Full list in [Built-in Rules](#gin-validation--tag-bawaan).

## Formats

**What it is for:** making sure text is an email, URL, UUID, phone number, date, or number before it is stored.

**Input:** the JSON body is written in the comments of each card.

<div class="versions">

#### Email ★

`email` checks the shape of an email address.

**Use when:** sign-up, login, contact forms.

**Watch out:** the validator does not trim spaces. `" jo@mail.com"` fails. `""` fails too, so an optional field needs `omitempty,email`.

```go
type Email struct {
	Email string `json:"email" binding:"required,email"`
}
// "jo@mail.com"  → <nil>
// "jo@"          → email failed on 'email'
// " jo@mail.com" → email failed on 'email'
```

#### URL: url and http_url

`url` accepts a URL with any scheme. `http_url` only accepts `http://` and `https://`.

**Use when:** `url` for general links, `http_url` for webhooks or URLs the server will call.

**Watch out:** `url` accepts `ftp://`. A URL without a scheme (`x.com`) is rejected by both.

```go
type Links struct {
	Site string `json:"site" binding:"omitempty,url"`
	Hook string `json:"hook" binding:"omitempty,http_url"`
}
// site, hook = "ftp://x.com"
//   hook failed on 'http_url'
// site = "x.com"
//   site failed on 'url'
// both "https://x.com" → <nil>
```

#### UUID

`uuid` accepts every UUID version. `uuid4` only accepts version 4.

**Use when:** ids from the URL or body when the app uses UUIDs.

**Watch out:** if new ids are made with UUID v7, `uuid4` rejects them. Use `uuid` if the version can vary.

```go
type Ref struct {
	ID string `json:"id" binding:"required,uuid"`
}
// "0f8fad5b-d9cb-469f-a165-70867728950e"
//   → <nil> (v4)
// "019414d4-7c2a-7b3e-9f4a-2b1c3d4e5f60"
//   → <nil> (v7); uuid4 → fails
// "123" → id failed on 'uuid'
```

#### Phone number: e164

`e164` requires the international format: `+`, the country code, then the number.

**Use when:** phone numbers for OTP or WhatsApp.

**Watch out:** `08123456789` fails. Convert it to `+628123456789` before binding, or write a custom rule for the local format.

```go
type Phone struct {
	Phone string `json:"phone" binding:"required,e164"`
}
// "+628123456789" → <nil>
// "08123456789"
//   phone failed on 'e164'
```

#### Date: datetime

`datetime=2006-01-02` checks text against a Go date layout.

- Dates that do not exist on the calendar (February 30) are rejected too.

**Use when:** dates from the query or body that are still text.

**Watch out:** the layout uses Go's reference date (`2006-01-02`), not `YYYY-MM-DD`. The validator only checks; you still need `time.Parse` for the value.

```go
type Day struct {
	Date string `json:"date" binding:"required,datetime=2006-01-02"`
}
// "2026-12-17" → <nil>
// "17-12-2026"
//   date failed on 'datetime'
// "2026-02-30"
//   date failed on 'datetime'
```

#### Digits and letters: numeric, number, alphanum

- `numeric`: a number, a minus sign and a decimal point allowed.
- `number`: only the digits 0-9.
- `alphanum`: only letters and digits, no `_` or spaces.

**Use when:** codes, account numbers, or ids that arrive as text.

**Watch out:** `numeric` accepts `"-12.5"`. For numbers that may only contain digits, use `number`.

```go
type Codes struct {
	Code  string `json:"code" binding:"numeric"`
	Num   string `json:"num" binding:"number"`
	Alnum string `json:"alnum" binding:"alphanum"`
}
// code, num = "-12.5", alnum = "abc_1"
//   num failed on 'number'
//   alnum failed on 'alphanum'
// "0812", "0812", "abc1" → <nil>
```

#### Text and slice contents: startswith, excludes, unique

- `startswith=SKU-`: the text must start with `SKU-`.
- `excludes=<script`: the text must not contain `<script`.
- `unique`: the slice must not contain duplicates.

**Use when:** product codes with a fixed prefix, tag lists without duplicates.

**Watch out:** `excludes` is not XSS protection. Still escape output in the frontend.

```go
type Product struct {
	SKU  string   `json:"sku" binding:"startswith=SKU-"`
	Note string   `json:"note" binding:"excludes=<script"`
	Tags []string `json:"tags" binding:"unique"`
}
// sku "PRD-1", note "hi <script>",
// tags ["a","a"]
//   sku failed on 'startswith'
//   note failed on 'excludes'
//   tags failed on 'unique'
```

</div>

**Recommendation:** clean the input first (trim, phone number format), then validate with format tags. Full list in [Built-in Rules](#gin-validation--tag-bawaan).

## Comparing fields

**What it is for:** password confirmation, checkout date after check-in, a new password different from the old one.

**Input:** the JSON body is written in the comments of each card.

<div class="versions">

#### Equal: eqfield ★

`eqfield=Password` requires this field to equal the `Password` field in the same struct.

**Use when:** password or email confirmation.

**Watch out:** the parameter is the **Go name** (`Password`), not the JSON name. The translated message becomes mixed: `confirm_password harus sama dengan Password`.

```go
type Signup struct {
	Password string `json:"password" binding:"required,min=8"`
	Confirm  string `json:"confirm_password" binding:"required,eqfield=Password"`
}
// "rahasia123" vs "rahasia12"
//   confirm_password failed on
//   'eqfield'
// "rahasia123" vs "rahasia123"
//   → <nil>
```

#### Greater: gtfield

`gtfield=CheckIn` requires a value greater than the `CheckIn` field. It works for numbers and `time.Time`.

**Use when:** an end date after a start date, a regular price above a promo price.

**Watch out:** the same date fails. Use `gtefield` if the same day is allowed.

```go
type Stay struct {
	CheckIn  time.Time `json:"check_in" binding:"required"`
	CheckOut time.Time `json:"check_out" binding:"required,gtfield=CheckIn"`
}
// check_in = check_out =
// "2026-12-20T00:00:00Z"
//   check_out failed on 'gtfield'
// check_out "2026-12-22T00:00:00Z"
//   → <nil>
```

#### Different: nefield

`nefield=Old` requires a value different from the `Old` field.

**Use when:** a new password must differ from the old one, a target account must differ from the source account.

**Watch out:** this only compares two fields in the request. Checking that the old password is correct still belongs in the service.

```go
type ChangePw struct {
	Old string `json:"old_password" binding:"required"`
	New string `json:"new_password" binding:"required,min=8,nefield=Old"`
}
// both "rahasia123"
//   new_password failed on 'nefield'
// "rahasia123" → "rahasia456"
//   → <nil>
```

</div>

**Recommendation:** the `...field` tags for two fields in the same struct. More complex rules use struct level (the Custom rules section). Details in [Built-in Rules](#gin-validation--tag-bawaan).

## Conditionally required

**What it is for:** a card number required only when paying by card, a city required when the street is filled, at least one contact filled.

**Input:** the JSON body is written in the comments of each card.

<div class="versions">

#### required_if ★

`required_if=Method card` makes the field required when the `Method` field is `card`.

- The `omitempty` after it makes `len=16` checked only when the field is filled.

**Use when:** fields that depend on the user's choice, such as the payment method.

**Watch out:** the parameter is the Go name (`Method`) and the value is compared exactly, letter case included.

```go
type Pay struct {
	Method string `json:"method" binding:"required,oneof=card bank"`
	Card   string `json:"card" binding:"required_if=Method card,omitempty,len=16"`
}
// {"method":"card"}
//   card failed on 'required_if'
// {"method":"bank"} → <nil>
// card "123" → card failed on 'len'
```

#### required_with

`required_with=Street` makes the field required when the `Street` field is filled.

**Use when:** data that comes in pairs, such as street and city.

**Watch out:** when `Street` is empty, `City` may be empty too. For "both required", use plain `required`.

```go
type Ship struct {
	Street string `json:"street"`
	City   string `json:"city" binding:"required_with=Street"`
}
// {"street":"Jl. Merdeka 1"}
//   city failed on 'required_with'
// {} → <nil>
```

#### required_without ★

`required_without=Email` makes the field required when `Email` is empty. Put on both fields, it means at least one must be filled.

**Use when:** the contact can be a phone number or an email, but not both empty.

**Watch out:** when both are empty, **both** fields are reported. Show only one message in the frontend so it is not confusing.

```go
type Reach struct {
	Phone string `json:"phone" binding:"required_without=Email"`
	Email string `json:"email" binding:"required_without=Phone,omitempty,email"`
}
// {}
//   phone failed on 'required_without'
//   email failed on 'required_without'
// {"phone":"0812"} → <nil>
// {"email":"jo@"}
//   email failed on 'email'
```

#### excluded_if

`excluded_if=Method cash` forbids filling the field when `Method` is `cash`.

**Use when:** preventing data that makes no sense, such as a card number sent for a cash payment.

**Watch out:** the built-in translated message mentions the Go name and the raw value: `card tidak boleh diisi jika Method cash` (id), `card is an excluded field` (en). Register your own sentence if users will see it.

```go
type Cashier struct {
	Method string `json:"method" binding:"required,oneof=card cash"`
	Card   string `json:"card" binding:"excluded_if=Method cash"`
}
// {"method":"cash","card":"4111"}
//   card failed on 'excluded_if'
// {"method":"cash"} → <nil>
```

</div>

**Recommendation:** `required_if` for choices, `required_without` on two fields for "at least one". Details in [Built-in Rules](#gin-validation--tag-bawaan).

## Nested, slices, and maps

**What it is for:** an address inside user data, the items of an order, stock per product code.

**Input:** the JSON body is written in the comments of each card. `Address`, `Item`, and `CreateOrderRequest` are in the Structs used section.

<div class="versions">

#### Nested struct ★

A struct-typed field is checked automatically: the rules inside `Address` run without an extra tag.

- The name in errors uses the full path: `address.city`.

**Use when:** an object inside an object whose content must be valid.

**Watch out:** when `address` is not sent, the fields inside are still checked and fail on `required`, because a plain struct cannot be `nil`.

```go
type User struct {
	Name    string  `json:"name" binding:"required"`
	Address Address `json:"address"`
}
// address {"city":"","zip_code":"123"}
//   address.city failed on 'required'
//   address.zip_code failed on 'len'
// {"name":"Andi"}
//   address.city failed on 'required'
//   address.zip_code failed on 'required'
```

#### Pointer struct + required ★

With `*Address`, a field that is not sent is `nil`, so `required` can report the object.

- When the object is sent, its content is checked as usual.
- Without `required`, `nil` is skipped: the object becomes optional.

**Use when:** the whole object must be sent (`required`), or the whole object is optional (no tag).

**Watch out:** read `req.Address.City` only after making sure `req.Address != nil`.

```go
type UserP struct {
	Address *Address `json:"address" binding:"required"`
}
// {}
//   address failed on 'required'
// {"address":{"city":"Bandung"}}
//   address.zip_code failed on
//   'required'
```

#### required on a plain struct

Gin's validator is created **without** `WithRequiredStructEnabled`. As a result, `required` on a struct-typed field (not a pointer) has no effect.

**Use when:** not needed. This card explains why the tag seems not to work.

**Watch out:** the errors come from the fields inside (`address.city`), not `address`. Use a pointer if the object is required.

```go
type UserR struct {
	Address Address `json:"address" binding:"required"`
}
// {}
//   address.city failed on 'required'
//   address.zip_code failed on 'required'
// (no error for address)
```

#### Slice of struct: dive ★

`dive` goes into each item of a slice. For a slice of structs, each `Item` is checked with its own tags.

- Rules before `dive` (`required,min=1`) apply to the slice itself.
- Item numbers in errors start at 0: `items[1]` is the second item.

**Use when:** order items, a list of addresses, a list of participants.

**Watch out:** without `dive`, the items inside the slice are **not checked** at all (tested: an item with `product_id: ""` and `qty: 0` passes).

```go
var req CreateOrderRequest
err := c.ShouldBindJSON(&req)
// items [{"product_id":"P-1","qty":2},
// {"product_id":"","qty":0}]
//   items[1].product_id failed on
//   'required'
//   items[1].qty failed on 'gte'
// {"items":[]} → items failed on 'min'
// {}  → items failed on 'required'
```

#### Plain slice items: dive

For a slice of strings or numbers, the rules after `dive` apply to each item.

- `max=3` before `dive`: at most 3 items.
- `min=2,max=10` after `dive`: each item 2-10 characters.

**Use when:** tag lists, invitation email lists.

**Watch out:** order matters. Count rules go **before** `dive`, item rules **after**.

```go
type Tagged struct {
	Tags []string `json:"tags" binding:"max=3,dive,min=2,max=10"`
}
// ["go","a","backend"]
//   tags[1] failed on 'min'
// ["go","a","b","c"]
//   tags failed on 'max'
```

#### Map: keys and endkeys

`dive` on a map checks each value. The rules between `keys` and `endkeys` check each key.

**Use when:** stock per product code, settings per name.

**Watch out:** the name in errors uses the key: `stock[PRD-2]`. An empty map `{}` passes `required`, because only `nil` is rejected.

```go
type StockReq struct {
	Stock map[string]int `json:"stock" binding:"required,dive,keys,startswith=SKU-,endkeys,gte=0"`
}
// {"SKU-1":5,"PRD-2":3,"SKU-3":-1}
//   stock[PRD-2] failed on
//   'startswith'
//   stock[SKU-3] failed on 'gte'
```

#### Top-level array

When the body is an array bound to `[]Item`, Gin checks each item and returns a `binding.SliceValidationError`, not `ValidationErrors`.

**Use when:** better not. Wrap the array in a struct like `CreateOrderRequest`.

**Watch out:** `errors.As(err, &verrs)` is `false`, so a handler using the 400/422 pattern answers 400. The `[0]` in the message is the error order, not the item position: in this example the second item is wrong.

```go
var items []Item
err := c.ShouldBindJSON(&items)
// [{"product_id":"P-1","qty":1},
// {"product_id":"P-2","qty":0}]
// err is a SliceValidationError:
// [0]: Key: 'Item.qty' Error:Field
// validation for 'qty' failed on
// the 'gte' tag
```

</div>

**Recommendation:** a plain struct for objects whose content is checked, pointer + `required` for required objects, `dive` for every slice. Details in [Slices, Maps & Nested Structs](#gin-validation--nested).

## Errors and status codes

**What it is for:** answering 400 for requests that cannot be read, 413 for bodies that are too large, and 422 with a per-field error list for wrong values.

**Input:** `req` = `RegisterRequest`, the body is written in the comments of each card.

<div class="versions">

#### 400 or 422: errors.As

An error from `ShouldBindJSON` is one of two kinds: a JSON reading error, or `validator.ValidationErrors`. `errors.As` tells them apart.

- `ValidationErrors` means the JSON is fine but the values are wrong: 422.
- Any other error means the body cannot be read: 400.

**Use when:** understanding how it works, or a handler that needs a special reply. For normal handlers, use `BindError`.

**Watch out:** check `ValidationErrors` **first**. If `err != nil` is checked first, every error becomes 400.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
var verrs validator.ValidationErrors
if errors.As(err, &verrs) {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
if err != nil {
	c.JSON(400, gin.H{
		"message": "invalid JSON body",
	})
	return
}
// {"name":"Jo"} → 422
// {"name":      → 400
```

#### BindError ★

`BindError(c, err)` from the Error Handling chapter picks the status and body for every kind of error from `ShouldBind...`.

- `FieldErrors` is not `nil`: 422 `{"errors": {...}}`.
- Otherwise `{"message": "..."}`: 413 for `*http.MaxBytesError`, 500 for a bug in the code (missing `&`), 400 for the rest.

**Use when:** every handler. Errors look the same across the whole API.

**Watch out:** still `return` after `BindError`, because that function only writes the response.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if err != nil {
	BindError(c, err)
	return
}
// {"name":"Jo"} → 422 {"errors":…}
// no body       → 400 body is empty
// body > limit  → 413
// missing &     → 500
```

#### Kinds of 400 errors

400 errors can be told apart for clearer messages:

- `io.EOF`: empty body.
- `io.ErrUnexpectedEOF`: truncated JSON.
- `*json.SyntaxError`: a wrong character, such as a trailing comma.
- `*json.UnmarshalTypeError`: wrong type. `typ.Field` holds the field path.

**Use when:** the frontend needs helpful messages, such as "age must be a number".

**Watch out:** an array body `[1]` sent to a struct is also an `UnmarshalTypeError`, with an empty `typ.Field`.

```go
var syn *json.SyntaxError
var typ *json.UnmarshalTypeError
switch {
case errors.Is(err, io.EOF):
	// "" → empty body
case errors.Is(err, io.ErrUnexpectedEOF):
	// {"name": → truncated
case errors.As(err, &syn):
	// {"name":"Jo",} → broken
case errors.As(err, &typ):
	// {"age":"tujuh belas"}
	// typ.Field "age", typ.Type int,
	// typ.Value "string"
}
```

#### Unknown fields

By default Gin accepts any JSON field and ignores the ones not in the struct. This global variable makes them rejected.

- It applies to every `ShouldBindJSON` in the app.
- The error is plain text (`*errors.errorString`), so it is checked with `strings.HasPrefix`.

**Use when:** stopping clients from slipping in fields like `role` or `is_admin`, or catching field name typos.

**Watch out:** set it once in `main`, before the server runs. Changing it while requests are running is not safe.

```go
binding.
	EnableDecoderDisallowUnknownFields =
	true

err := c.ShouldBindJSON(&req)
// {"name":"Jason","role":"admin"}
// err: json: unknown field "role"
// (default: role is ignored)
```

#### Body too large: 413

Gin does not limit the body size. The `MaxBodyBytes` middleware (Error Handling chapter) wraps the body with `http.MaxBytesReader`.

- A body over the limit makes `ShouldBindJSON` fail with `*http.MaxBytesError`.
- It is added per group, so the limit can differ, for example larger for upload routes.

**Use when:** every endpoint that accepts a body from outside.

**Watch out:** the handler still has to recognize `*http.MaxBytesError` (`BindError` already does). Without that, this error falls into the 400 branch.

```go
func MaxBodyBytes(
	limit int64,
) gin.HandlerFunc {
	return func(c *gin.Context) {
		r := c.Request
		r.Body = http.MaxBytesReader(
			c.Writer, r.Body, limit,
		)
		c.Next()
	}
}

// api := router.Group("/api",
//     MaxBodyBytes(1<<20))
// body > 1 MB → *http.MaxBytesError
// BindError → 413 {"message":
// "body maksimal 1048576 byte"}
```

#### FieldErrors ★

`FieldErrors(err)` from the Error Handling chapter turns a validation error into a `field → message` map. It returns `nil` when `err` is not a validation error.

- The keys are field paths without the struct name: `email`, `address.city`, `items[1].qty`.

**Use when:** building the 422 body `{"errors": {...}}`.

**Watch out:** `nil` also comes back for JSON errors. Still handle `err != nil` afterwards with 400.

```go
var req RegisterRequest
err := c.ShouldBindJSON(&req)
if errs := FieldErrors(err); errs != nil {
	c.JSON(422, gin.H{"errors": errs})
	return
}
// {"name":"Jo"} → 422, keys:
// name, email, age, password
```

#### Reading a FieldError

Each item of `ValidationErrors` is a `validator.FieldError` with methods to read its details.

- `Field()` is the name from `RegisterTagNameFunc`, `StructField()` the Go name.
- `Tag()` is the failing rule, `Param()` its parameter, `Value()` the value that was sent.

**Use when:** building your own error format, for example `{"field","rule","param"}`.

**Watch out:** `fe.Error()` is a technical message (`Key: 'RegisterRequest.name' Error:...`). Do not send it to users.

```go
var verrs validator.ValidationErrors
errors.As(err, &verrs)
for _, fe := range verrs {
	fe.Field()       // "name"
	fe.StructField() // "Name"
	fe.Tag()         // "min"
	fe.Param()       // "3"
	fe.Value()       // "Jo"
	fe.Namespace()
	// "RegisterRequest.name"
}
```

</div>

**Recommendation:** `MaxBodyBytes` on the group, `EnableDecoderDisallowUnknownFields` in `main`, then `BindError(c, err)` in every handler. Details in [Error Handling](#gin-validation--error-handling).

## Custom rules

**What it is for:** formats the built-in tags don't have (username, voucher code), tag combinations you repeat often, or rules that involve several fields.

**Input:** `v` = Gin's engine. The JSON body is written in the comments of each card.

<div class="versions">

#### New tag: RegisterValidation ★

`RegisterValidation("username", fn)` creates a new tag. `fn` receives a `validator.FieldLevel` and returns `true` when the value passes.

- `fl.Field()` is the field value as a `reflect.Value`. `.String()` gets its content.
- `customMessages` (Error Handling chapter) holds the message for `FieldErrors`. `{field}` becomes the field name.

**Use when:** app-specific formats: username, voucher code, local phone number.

**Watch out:** register before the first request. A struct using a tag that is not registered yet makes the validator **panic** (`Undefined validation function`). Also give it a message in `customMessages`, otherwise `FieldErrors` only answers `username is invalid`.

```go
var usernameRe = regexp.MustCompile(
	`^[a-z0-9_]{3,20}$`,
)

v.RegisterValidation("username", func(
	fl validator.FieldLevel,
) bool {
	return usernameRe.MatchString(
		fl.Field().String(),
	)
})
customMessages["username"] = "{field}" +
	" may only contain lowercase" +
	" letters, numbers and _"
// binding:"required,username"
// "Budi!"  → username failed on
//   'username'
// "budi_s" → <nil>
```

#### Tag with a parameter

`fl.Param()` holds the text after `=` in the tag, for example `3` from `maxwords=3`.

- The parameter is always a `string`, so convert it to a number yourself.

**Use when:** one rule used with different limits on different fields.

**Watch out:** a mistyped parameter (`maxwords=tiga`) does not error at registration. In this example the result is `false`, so the field always fails.

```go
v.RegisterValidation("maxwords", func(
	fl validator.FieldLevel,
) bool {
	n, err := strconv.Atoi(fl.Param())
	if err != nil {
		return false
	}
	words := strings.Fields(
		fl.Field().String(),
	)
	return len(words) <= n
})
// binding:"maxwords=3"
// "suka kopi dan kode"
//   bio failed on 'maxwords'
// "suka kopi" → <nil>
```

#### Alias: RegisterAlias

`RegisterAlias("password", "required,min=8,max=72")` gives one name to a combination of tags.

- `fe.Tag()` is the alias name, `fe.ActualTag()` the real tag that failed.

**Use when:** the same tag combination is repeated in many structs.

**Watch out:** translations use the sentence of the real tag when the alias has no sentence of its own. If you want one sentence for the alias, register `RegisterTranslation("password", ...)`.

```go
v.RegisterAlias(
	"password",
	"required,min=8,max=72",
)
// binding:"password"
// {}         → password failed on
//   'password' (ActualTag required)
// "abc"      → password failed on
//   'password' (ActualTag min)
// "rahasia123" → <nil>
```

#### Whole struct: RegisterStructValidation ★

A struct-level function is called for the whole struct, so it can compare several fields with any logic.

- `sl.Current().Interface().(Booking)` gets the struct.
- `sl.ReportError(value, "end", "End", "after_start", "")` adds an error: field name, Go name, tag, parameter.

**Use when:** rules the `...field` tags cannot express, for example dates stored as text.

**Watch out:** this function still runs when the field has already failed a tag. Without `b.End != ""`, an empty `end` is reported twice, and the error map keeps only the last one.

```go
type Booking struct {
	Start string `json:"start" binding:"required,datetime=2006-01-02"`
	End   string `json:"end" binding:"required,datetime=2006-01-02"`
}

v.RegisterStructValidation(func(
	sl validator.StructLevel,
) {
	b := sl.Current().Interface().(Booking)
	if b.End != "" && b.End < b.Start {
		sl.ReportError(
			b.End, "end", "End",
			"after_start", "",
		)
	}
}, Booking{})
// start "2026-12-20", end "2026-12-18"
//   end failed on 'after_start'
```

#### Wrapper types: RegisterCustomTypeFunc

`RegisterCustomTypeFunc` tells the validator which value to check for a given type, for example `sql.NullString`.

- The function returns the value inside, or `nil` when it is empty.

**Use when:** request structs use wrapper types from `database/sql` or your own types.

**Watch out:** without this function, `min=3` on a `sql.NullString` makes the validator panic: `Bad field type sql.NullString`.

```go
v.RegisterCustomTypeFunc(func(
	f reflect.Value,
) any {
	vl, ok := f.Interface().(driver.Valuer)
	if !ok {
		return nil
	}
	val, err := vl.Value()
	if err != nil {
		return nil
	}
	return val
}, sql.NullString{})
// Nick sql.NullString
// `binding:"required,min=3"`
// {"ab", true} → nick failed on 'min'
// {"", false}  → nick failed on
//   'required'
```

</div>

**Recommendation:** `RegisterValidation` for single-field formats, struct level for rules across fields. Register everything on Gin's engine before the first request. Details in [Custom Rules](#gin-validation--custom).

## Error messages and translation

**What it is for:** turning technical errors into ready-to-show sentences in the language the user asks for.

**Input:** `v` = Gin's engine, `err` = the error from `ShouldBindJSON` for the body `{"name":"Jo","email":"jo@","age":15}`. Imports: `en`/`id` from `github.com/go-playground/locales/...`, `ut` = `universal-translator`, `en_tr`/`id_tr` = `github.com/go-playground/validator/v10/translations/en` and `/id`.

<div class="versions">

#### Setup en + id ★

`ut.New(fallback, languages...)` collects translators. `RegisterDefaultTranslations` registers sentences for every built-in tag on Gin's engine.

- `en.New()` is written twice: as the fallback **and** as a supported language.
- `fe.Translate(trans)` produces the sentence in that translator's language.

**Use when:** error messages are shown to users.

**Watch out:** register the sentences on the engine that `ShouldBind...` **uses** (`v` from `binding.Validator.Engine()`). Sentences on another validator are not used.

```go
uni := ut.New(en.New(), en.New(), id.New())
enT, _ := uni.GetTranslator("en")
idT, _ := uni.GetTranslator("id")
en_tr.RegisterDefaultTranslations(v, enT)
id_tr.RegisterDefaultTranslations(v, idT)

var verrs validator.ValidationErrors
errors.As(err, &verrs)
msg := verrs[0].Translate(idT)
// id: panjang minimal name adalah
//     3 karakter
// en: name must be at least 3
//     characters in length
```

#### Choose from Accept-Language ★

`uni.FindTranslator(...)` takes the **first** supported language from the list. When nothing matches, the result is the fallback.

- The header is split on commas, `;q=...` is dropped, and `id-ID` is also tried as `id`.

**Use when:** the app serves users with different languages.

**Watch out:** `q` values are not weighed, only the order counts. Browsers put the main language first, so this is safe for normal use.

```go
var langs []string
h := c.GetHeader("Accept-Language")
for _, part := range strings.Split(h, ",") {
	l := strings.TrimSpace(
		strings.SplitN(part, ";", 2)[0],
	)
	langs = append(langs, l,
		strings.SplitN(l, "-", 2)[0])
}
trans, _ := uni.FindTranslator(langs...)
// "fr-FR,id-ID;q=0.8" → id
// "ja" → en (fallback)
```

#### Custom rule messages

Custom tags have no built-in sentence. `RegisterTranslation` registers their sentence per translator.

- The first function registers the text (`{0}` = field name).
- The second function builds the message when the error happens.

**Use when:** every custom rule and every alias.

**Watch out:** register for **every** language. A missed language shows the technical message (tested: `en` stays `Key: 'U.username' Error:...`).

```go
v.RegisterTranslation("username", idT,
	func(t ut.Translator) error {
		return t.Add("username",
			"{0} hanya boleh huruf kecil,"+
				" angka, dan _", true)
	},
	func(
		t ut.Translator,
		fe validator.FieldError,
	) string {
		m, _ := t.T("username", fe.Field())
		return m
	},
)
// id: username hanya boleh huruf
//     kecil, angka, dan _
```

#### Replace a built-in sentence

`RegisterTranslation` with a built-in tag name (`required`) and `override = true` replaces its built-in sentence.

- Register it **after** `RegisterDefaultTranslations`, so it is not overwritten again.

**Use when:** the built-in sentence is too stiff or does not match the app's tone.

**Watch out:** only the registered translator changes. In this example `en` stays `password is a required field`.

```go
v.RegisterTranslation("required", idT,
	func(t ut.Translator) error {
		return t.Add("required",
			"{0} tidak boleh kosong", true)
	},
	func(
		t ut.Translator,
		fe validator.FieldError,
	) string {
		m, _ := t.T("required", fe.Field())
		return m
	},
)
// before: password wajib diisi
// after:  password tidak boleh kosong
```

</div>

**Recommendation:** one `ut.UniversalTranslator` with an English fallback, sentences registered on Gin's engine for every language, the language chosen from `Accept-Language`. Details in [Error Messages & Translation](#gin-validation--terjemahan).

## Optional, pointers, and PATCH

**What it is for:** optional fields, PATCH endpoints that only change the fields that were sent, and required fields that may be `0` or `false`.

**Input:** the JSON body is written in the comments of each card. The PATCH card uses the old data `user` from the database:

`user`

| Name | Email |
| --- | --- |
| Andi | andi@mail.com |

<div class="versions">

#### omitempty ★

`omitempty` skips a field that holds an empty (zero) value.

- On pointers and slices, "empty" only means `nil`.

**Use when:** normal optional fields.

**Watch out:** a pointer to `""` and a slice `[]` are **still checked**, because they are not `nil`.

```go
type Opt struct {
	Nick  string   `json:"nick" binding:"omitempty,min=3"`
	Tags  []string `json:"tags" binding:"omitempty,min=1"`
	PNick *string  `json:"pnick" binding:"omitempty,min=3"`
}
// {} → <nil>
// nick "", tags [], pnick ""
//   tags failed on 'min'
//   pnick failed on 'min'
```

#### omitnil + pointer ★

`omitnil` only skips `nil`. With a pointer, `nil` means the field was not sent (or was sent as `null`).

- A field that was sent, `""` included, is still checked.

**Use when:** PATCH endpoints: "not sent" means leave it alone, "sent empty" must be rejected.

**Watch out:** on a plain `string`, `omitnil` skips nothing: `{}` fails on `min`.

```go
type Patch struct {
	Name *string `json:"name" binding:"omitnil,min=3"`
}
// {}            → <nil>
// {"name":null} → <nil>
// {"name":""}   → name failed on 'min'
// {"name":"Jo"} → name failed on 'min'
// {"name":"Budi"} → <nil>
```

#### omitzero

`omitzero` skips values that are `IsZero`. For slices, an empty `[]` also counts as empty.

**Use when:** the frontend sometimes sends `[]` and sometimes leaves the field out, and both mean "not filled".

**Watch out:** unlike `omitempty`, which still checks `[]` (see `tags2` in the example).

```go
type Zero struct {
	Tags  []string `json:"tags" binding:"omitzero,min=2"`
	Tags2 []string `json:"tags2" binding:"omitempty,min=2"`
}
// {} → <nil>
// tags [], tags2 []
//   tags2 failed on 'min'
// tags ["a"], tags2 ["a"]
//   tags failed on 'min'
//   tags2 failed on 'min'
```

#### Pointer + required: 0 and false are valid

`required` on an `int` rejects `0`, and on a `bool` rejects `false`. With a pointer, only `nil` (not sent) is rejected.

**Use when:** stock that may be 0, an active flag that may be `false`, a 0 discount.

**Watch out:** don't read `*req.Stock` before validation passes. If it is `nil`, the program panics.

```go
type StockReq struct {
	Stock  *int  `json:"stock" binding:"required,gte=0"`
	Active *bool `json:"active" binding:"required"`
}
// {}
//   stock failed on 'required'
//   active failed on 'required'
// {"stock":0,"active":false} → <nil>
// with plain int/bool: both
// fail on 'required'
```

#### PATCH: change only what was sent ★

After binding passes, copy only the fields that are not `nil` onto the old data.

- A `nil` field (not sent) keeps the old value.

**Use when:** every PATCH endpoint.

**Watch out:** load the old data from the database **after** validation passes, so a bad request doesn't waste a query.

```go
type UpdateUser struct {
	Name  *string `json:"name" binding:"omitnil,min=3"`
	Email *string `json:"email" binding:"omitnil,email"`
}

var req UpdateUser
err := c.ShouldBindJSON(&req)
if err != nil {
	c.JSON(422, gin.H{
		"errors": FieldErrors(err),
	})
	return
}
if req.Name != nil {
	user.Name = *req.Name
}
if req.Email != nil {
	user.Email = *req.Email
}
// {"email":"budi@mail.com"}
//   → {Andi budi@mail.com}
// {} → {Andi andi@mail.com}
// {"name":""} → name failed on 'min'
```

</div>

**Recommendation:** `omitempty` for normal optional fields, pointer + `omitnil` for PATCH, pointer + `required` for valid 0/false values. Details in [Optional, Pointers & PATCH](#gin-validation--opsional-patch).

## Replacing Gin's validator

**What it is for:** choosing between keeping Gin's built-in validator and using one app-wide validator for handlers and services.

**Input:** the body `{}` sent to a struct with one required `Name` field.

<div class="versions">

#### Keep the built-in validator ★

Register everything on Gin's engine and write the rules in `binding` tags.

- No extra code is needed to connect a validator.

**Use when:** validation only happens in handlers. This is enough for most APIs.

**Watch out:** options like `WithRequiredStructEnabled` cannot be set. If you need them, replace the validator.

```go
eng := binding.Validator.Engine()
v := eng.(*validator.Validate)
v.RegisterTagNameFunc(fieldName)

type BReq struct {
	Name string `json:"name" binding:"required"`
}
// {} → name failed on 'required'
```

#### StructValidator adapter

Gin calls the validator through the `binding.StructValidator` interface: `ValidateStruct(any) error` and `Engine() any`. A small adapter forwards them to the app's validator.

- Not a struct (for example a map): return `nil`, as Gin's interface requires.
- Once installed, Gin reads that validator's tag (`validate`).

**Use when:** services validate the same structs too, or you need options like `WithRequiredStructEnabled`.

**Watch out:** after the switch, `binding` tags are **ignored** (tested: `binding:"required"` lets `{}` through).

```go
type ginV struct{ v *validator.Validate }

func (g ginV) ValidateStruct(o any) error {
	rv := reflect.Indirect(
		reflect.ValueOf(o),
	)
	if rv.Kind() != reflect.Struct {
		return nil
	}
	return g.v.Struct(o)
}

func (g ginV) Engine() any { return g.v }

// in main, before the router:
// binding.Validator = ginV{
//     validator.New(validator.
//         WithRequiredStructEnabled()),
// }
// validate:"required" → name fails
// binding:"required"  → <nil>
```

#### SetTagName("validate")

`SetTagName` changes the tag name Gin's validator reads, without replacing the validator.

**Use when:** you only want to write `validate:"..."` and need no other option.

**Watch out:** a struct that was already validated keeps the old tag (cache). With `SetTagName` halfway through, old structs use `binding` and new structs use `validate`.

```go
eng := binding.Validator.Engine()
v := eng.(*validator.Validate)
v.SetTagName("validate")

// validate:"required" → name fails
// binding:"required" (new struct)
//   → <nil>
// binding:"required" (validated
// before) → still fails
```

</div>

**Recommendation:** keep the built-in validator with `binding` tags. Switch to an adapter only when the same validator is used outside handlers. Details in [Replacing Gin's Validator](#gin-validation--validator-sendiri).
