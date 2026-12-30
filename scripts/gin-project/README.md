# API Toko Online: Project Jadi (collection `gin-project`)

The project collection is the **final code of the slides** "API Toko Online: Dari Nol" (collection
`dari-nol`, code in `examples/gin-dari-nol/stepNN`), shown file by file in the read-only code viewer
(`components/ProjectView.tsx`). It is the same code, not a second app: `examples/gin-project/id` is a byte
copy of the last step, and `examples/gin-project/en` is the same code with only the comments in English.
`examples/gin-project/SOURCE` names the step it was copied from.

Each file has one page per language (`public/content/gin-project/<slug>.md` and
`public/content/en/gin-project/<slug>.md`, slug = the path in lower case with every other character as
`-`): a hand-written explanation plus exactly one code block, the file itself. `README.md` and `docs/curl.md`
are hand-written pages with no file behind them.

## After the slides get a new last step

```sh
python3 scripts/gin-project/sync.py                 # the highest examples/gin-dari-nol/stepNN
python3 scripts/gin-project/sync.py step34          # or a given step folder
```

`sync.py`:

1. copies the step's sources (`.go`, `.yaml`, the `.sql` migrations, `go.mod`, `go.sum`; never `uploads/` or binaries) to
   `examples/gin-project/id`, and to `/en` with the comments translated through
   `scripts/dari-nol/comments.en.json` (the slides' translations) plus the small `EXTRA` table in the
   script. A comment with no translation stops it before anything is written;
2. updates only the `gin-project` collection in `public/manifest.json`: pages of deleted files are removed
   (their `.md` files too), new files get a page (before the `_test.go` pages), `en.titles` follow;
3. replaces the code block of every file page and keeps the explanation around it. A new file's page gets a
   `TODO` explanation, which `tests/project.test.ts` rejects (an explanation needs more than 40 characters);
4. prints what is left: pages removed, pages whose code changed (check their explanation), pages that need
   an explanation, and, when the source step changed, a reminder to review `README.md`, `docs/curl.md`, the
   "**Di slide:** / **In the slides:**" lines, and the diagrams.

Then write the explanations it listed, in simple Indonesian and the English mirror (same structure, same
`anim` diagrams), starting with "**Kegunaan:**" / "**What it is for:**", and:

```sh
python3 scripts/symbols/gen.py     # hover popups; lists every new name that still needs words in text.py
node scripts/bundle.mjs
npm test
```

`docs/curl.md` holds only real outputs. To refresh it, run the project from a copy outside `examples/`
(uploads are written to `uploads/` in the working folder) against a PostgreSQL and Redis of your own, and
override their addresses with `APP_DATABASE_DSN` and `APP_REDIS_ADDR`.
