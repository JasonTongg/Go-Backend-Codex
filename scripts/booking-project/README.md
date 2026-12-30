# API Booking Tiket: Project Jadi (collection `booking-project`)

The project collection is the **final code of the slides** "API Booking Tiket: Dari Nol" (collection
`booking`, code in `examples/booking-dari-nol/stepNN`), shown file by file in the read-only code viewer
(`components/ProjectView.tsx`). It works exactly like `gin-project` (see `scripts/gin-project/README.md`):
`examples/booking-project/id` is a byte copy of the last step, `examples/booking-project/en` the same code
with only the comments in English, and `examples/booking-project/SOURCE` names the step.

Each file has one page per language (`public/content/booking-project/<slug>.md` and
`public/content/en/booking-project/<slug>.md`): a hand-written explanation plus exactly one code block, the
file itself. The page takes the **first** fenced block that is not `anim` as the file, so an output block
(```text, ```bash) must never come before the code: put it after the code block or write it inline.
`README.md` and `docs/curl.md` are hand-written pages with no file behind them; `docs/curl.md` holds real
`curl` results against the last step.

## After the slides get a new last step

```sh
python3 scripts/booking-project/sync.py             # the highest examples/booking-dari-nol/stepNN
python3 scripts/booking-project/sync.py step37      # or a given step folder
```

`sync.py` copies the sources (comments translated through `scripts/booking-dari-nol/comments.en.json`
plus its `EXTRA` table; Go `//`, YAML `#` and SQL `--`; `+goose` annotations kept), updates only the
`booking-project` collection in `public/manifest.json`, replaces the code block of every file page, and
prints which explanations need a look. Then:

```sh
python3 scripts/symbols/gen.py booking-project      # hover popups; words in scripts/symbols/text_booking.py
node scripts/bundle.mjs
npm test
```
