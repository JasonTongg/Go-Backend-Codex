/* Writes public/content/all.id.json and all.en.json: every chapter of a language in one file,
   keyed by the same path the app would fetch it from. Search and the ask panel need every chapter;
   one request per language is much lighter on the host than 128, and less likely to fail.
   An English chapter that does not exist is stored under its Indonesian path (the app's fallback).
   Runs before `next build` and `next dev` (see package.json). The output is generated, not committed. */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const pub = 'public';
const { collections } = JSON.parse(readFileSync(join(pub, 'manifest.json'), 'utf8'));
const read = (f) => (existsSync(join(pub, f)) ? readFileSync(join(pub, f), 'utf8') : null);

for (const lang of ['id', 'en']) {
  const out = {};
  for (const c of collections)
    for (const p of c.pages) {
      const f = lang === 'en' && p.file_en ? p.file_en : p.file;
      const md = read(f);
      if (md != null) out[f] = md;
      else if (f !== p.file && read(p.file) != null) out[p.file] = read(p.file);
    }
  writeFileSync(join(pub, 'content', `all.${lang}.json`), JSON.stringify(out));
  console.log(`content/all.${lang}.json: ${Object.keys(out).length} chapters`);
}
