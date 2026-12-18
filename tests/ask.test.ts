/* Regression test for "Tanya dokumentasi": real questions must land on the right chapter.
   Run with `npm test`. Each case: [lang, question, expected "collection/page" (or a list, or just a collection), page being read?] */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildDocs, forFw, type ManifestCol } from '../lib/docs.ts';
import { retrieve } from '../lib/ask.ts';
import type { Lang } from '../lib/i18n.ts';

const root = new URL('../public/', import.meta.url);
const read = (f: string) => readFileSync(new URL(f, root), 'utf8');
const manifest: { collections: ManifestCol[] } = JSON.parse(read('manifest.json'));
const cases: [Lang, string, string | string[], string?][] = JSON.parse(readFileSync(new URL('./ask-cases.json', import.meta.url), 'utf8'));

function docsFor(lang: Lang) {
  const d = buildDocs(manifest.collections);
  for (const p of d.pages) p.md = read(lang === 'en' && p.file_en ? p.file_en : p.file);
  /* The panel only searches the framework being shown; these cases were written for Fiber. */
  return { lang, ...forFw(d.cols, d.pages, 'fiber') };
}
const ctx = { id: docsFor('id'), en: docsFor('en') };

/* A keyword search cannot get every phrasing right; fail only if accuracy drops. */
const MIN_PASS = 0.95;

test('ask finds the right chapter', () => {
  const misses: string[] = [];
  for (const [lang, q, want, here] of cases) {
    const [c, p] = (here || '').split('/');
    const top = retrieve(q, ctx[lang], here ? { c, p } : {})[0];
    const got = top ? top.p.col.id + '/' + top.p.id : '(none)';
    const ok = [want].flat().some((w) => got === w || (!w.includes('/') && got.split('/')[0] === w));
    if (!ok) misses.push(`${lang} "${q}": want ${want}, got ${got}`);
  }
  const rate = (cases.length - misses.length) / cases.length;
  if (misses.length) console.log('misses:\n  ' + misses.join('\n  '));
  assert.ok(rate >= MIN_PASS, `only ${(rate * 100).toFixed(1)}% correct`);
});
