# Hover docs for the example project

The Shop API project page (collection `gin-project`) shows a popup for every name in its code:
signature, what it does, its parameters and what it returns. The data lives in
`public/content/gin-project.symbols.id.json` and `.en.json` and is built here.

- `symtool/`: a small Go program (standard library only) that type-checks a module with `go/types`
  and lists every identifier with what it refers to: Go builtins, packages, library and standard
  library names, the project's own declarations, parameters and local variables.
- `text.py`: the words for each symbol, in Indonesian and English. Struct fields of the project,
  parameters and local variables get generated words from their type and struct tag.
- `gen.py`: runs `symtool` on `examples/gin-project/id` and `/en` (once more with the `wireinject`
  tag, for `internal/di/wire.go`), joins the result with `text.py`, and writes the JSON files.

The project sources in `examples/gin-project/` are the tested code shown on the pages;
`tests/project.test.ts` checks they still match the pages.

## Rebuild

```sh
# needs Go and the project's modules (go mod download in examples/gin-project/id once)
python3 scripts/symbols/gen.py
npm test
```

`gen.py` stops and lists what is missing when a symbol has no words in `text.py`, or when the number of
parameter or result texts does not match the code. Add the words and run it again.
