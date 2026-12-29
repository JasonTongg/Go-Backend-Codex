# Hover docs for the example project

The page "API Toko Online: Project Jadi" (collection `gin-project`, module `toko`, the code of the last
step of the "API Toko Online: Dari Nol" slides) shows a popup for every name in its code: signature, what
it does, its parameters and what it returns, and for every piece of a struct tag (key, name, option) what
it means for that field. The data lives in `public/content/gin-project.symbols.id.json` and `.en.json`
and is built here.

- `symtool/`: a small Go program (standard library only) that type-checks a module with `go/types`
  and lists every identifier with what it refers to: Go builtins, packages, library and standard
  library names, the project's own declarations, parameters and local variables. It includes the test
  files (`_test.go`, also external test packages such as `server_test`), and it names structs declared
  inside a function after that function (`TestUpload.tests`, `TestUpload.got.Error`), so their fields
  and tags get popups too.
- `text.py`: the words for each symbol, in Indonesian and English. Struct fields of the project,
  parameters and local variables get generated words from their type and struct tag.
- `tags.py`: the words for struct tags (`json`, `binding`, `gorm`, `form`, `mapstructure`): the key,
  the name in its value, and each option with its value, worded for the field's type. Each behaviour was
  checked in the library source (see the file's header); an unknown key or option stops `gen.py`.
- `gen.py`: runs `symtool` on `examples/gin-project/id` and `/en` (once more with the `wireinject`
  tag, for `internal/di/wire.go`), joins the result with `text.py`, and writes the JSON files. An import
  alias (`en_translations "…/translations/en"`) becomes the name shown for that package.

The project sources in `examples/gin-project/` are the tested code shown on the pages;
`tests/project.test.ts` checks they still match the pages. They are copied from the slides' step folders
by `scripts/gin-project/sync.py` (see `scripts/gin-project/README.md`).

## Rebuild

```sh
# needs Go and the project's modules (go mod download in examples/gin-project/id once)
python3 scripts/symbols/gen.py
npm test
```

`gen.py` stops and lists what is missing when a symbol has no words in `text.py`, when `text.py` has
words for a symbol that is no longer in the code, or when the number of parameter or result texts does
not match the code. Add (or remove) the words and run it again. After a re-sync to a newer slide step,
this list is the to-do list for the popups.
