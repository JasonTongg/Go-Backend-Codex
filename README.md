# Go Backend Codex

Bilingual (Indonesian / English) reference for building Go backends: Redis, GORM, Validation, Viper, Wire, Pointer, Caching, Rate Limiting, JWT, MySQL and PostgreSQL.

Built with Next.js (App Router, TypeScript) as a static export, styled with Tailwind CSS v4.

## Run

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # static site in out/
npm test         # checks that "Tanya dokumentasi" still finds the right chapters
npm run build:artifact  # out-artifact/: same build with _next/ renamed to assets/, for hosts that reserve "_" paths
```

## Where things are

| Path | What |
| --- | --- |
| `public/manifest.json` | Collections, chapter order, titles (ID + EN), colours |
| `public/content/<collection>/NN-name.md` | Indonesian chapters |
| `public/content/en/<collection>/NN-name.md` | English chapters (falls back to Indonesian if missing) |
| `components/` | UI: `Codex` (app shell, routing, sidebar), `Views` (home, chapter list, chapter), `SearchBox`, `AskPanel`, `Logo`. Styled with Tailwind utility classes; icons from `lucide-react` |
| `app/icon.svg` | Favicon (the logo mark with fixed colours; `components/Logo.tsx` draws the same mark for the top bar) |
| `app/globals.css` | Tailwind setup: colour/font tokens (`@theme`), base styles, and styles for HTML rendered from markdown (`.md`), which can't carry utility classes |
| `lib/ask.ts` | "Tanya dokumentasi": a local keyword search over every section. No AI, no network calls |
| `scripts/bundle.mjs` | Runs before build/dev: writes `public/content/all.id.json` and `all.en.json` (every chapter in one file, for search and ask). Generated, not committed |
| `lib/markdown.ts` | Markdown → sanitized HTML, code highlighting, Copy buttons, table of contents |
| `tests/ask-cases.json` | Real questions and the chapter each should land on |

To add a chapter: put the `.md` files in `public/content/...` and add an entry to the collection's `pages` in `public/manifest.json`.

## Routing

Pages live in the URL hash (`#caching--masalah-klasik`), and asset paths are relative, so `out/` works from any static host or sub-folder.

## Author

Made by Jason: [LinkedIn](https://www.linkedin.com/in/jason-tong-42600319a/) · [GitHub](https://github.com/JasonTongg)
