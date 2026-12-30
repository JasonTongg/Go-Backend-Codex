# Hover docs for the example projects

The two "Project Jadi" pages show a popup for every name in their code: signature, what it does, its
parameters and what it returns, and for every piece of a struct tag (key, name, option) what it means for
that field. The data lives in `public/content/<collection>.symbols.id.json` and `.en.json` and is built here:

| Collection | Sources | Words |
|---|---|---|
| `gin-project` ("API Toko Online: Project Jadi", module `toko`) | `examples/gin-project/{id,en}` | `text.py` |
| `booking-project` ("API Booking Tiket: Project Jadi", module `booking`) | `examples/booking-project/{id,en}` | `text_booking.py` |

- `symtool/`: a small Go program (standard library only) that type-checks a module with `go/types`
  and lists every identifier with what it refers to: Go builtins, packages, library and standard
  library names, the project's own declarations, parameters and local variables. It includes the test
  files (`_test.go`, also external test packages such as `server_test`), and it names structs declared
  inside a function after that function (`TestUpload.tests`, `TestUpload.got.Error`), and the fields of
  a package-level var of an unnamed struct type after the var (`known.err`), so their fields and tags get
  popups too.
- `text.py` (Toko) and `text_booking.py` (booking): the words for each symbol, in Indonesian and English.
  Struct fields of the project, parameters and local variables get generated words from their type and
  struct tag. Only Go's builtin signatures (`BUILTIN_SIG` in `text.py`) are shared. `text_booking.py` can
  also word struct tags for its own code (`TAG_KEY`, `tag_opt`): its tables come from migrations, not
  AutoMigrate, and its validation errors look different; what it leaves out falls back to `tags.py`.
- `tags.py`: the words for struct tags (`json`, `binding`, `gorm`, `form`, `mapstructure`): the key,
  the name in its value, and each option with its value, worded for the field's type. Each behaviour was
  checked in the library source (see the file's header); an unknown key or option stops `gen.py`.
- `gen.py [collection]`: runs `symtool` on `examples/<collection>/id` and `/en` (once more with the `wireinject`
  tag, for `internal/di/wire.go`), joins the result with the project's words file, and writes the JSON files. An import
  alias (`en_translations "…/translations/en"`) becomes the name shown for that package. With two
  `main` packages (`cmd/api`, `cmd/fakepay`), their symbols are named by folder: `api.main`, `fakepay.main`.

The project sources in `examples/<collection>/` are the tested code shown on the pages;
`tests/project.test.ts` checks they still match the pages. They are copied from the slides' step folders
by `scripts/gin-project/sync.py` and `scripts/booking-project/sync.py` (see the README next to each).

## Rebuild

```sh
# needs Go and the project's modules (go mod download in examples/<project>/id once)
python3 scripts/symbols/gen.py                    # gin-project (the default, as before)
python3 scripts/symbols/gen.py booking-project
npm test
```

`gen.py` stops and lists what is missing when a symbol has no words in the words file, when that file has
words for a symbol that is no longer in the code, or when the number of parameter or result texts does
not match the code. Add (or remove) the words and run it again. After a re-sync to a newer slide step,
this list is the to-do list for the popups.
