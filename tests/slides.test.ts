/* Slide pages (manifest `"slides": true`) are cut into slides at each `## ` heading outside code. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { findSlide, resumeAt, splitSlides } from '../lib/slides.ts';

const deck = [
  'Kita mulai dari server paling kecil.',
  '',
  '## Langkah 1: `main.go` paling simple',
  '',
  'Tulis ini:',
  '',
  '```go',
  '## ini komentar markdown di dalam kode, bukan slide baru',
  'func main() {}',
  '```',
  '',
  '### Jalankan',
  '',
  '````md',
  '```go',
  '## masih di dalam fence luar',
  '```',
  '````',
  '',
  '## Langkah 2: tambah Redis ##',
  '',
  '~~~',
  '## tilde fence juga kode',
  '~~~',
  '',
  'Selesai.',
].join('\n');

test('slides: cut at ## outside code, cover first, titles as written', () => {
  const s = splitSlides(deck, 'Dari Nol');
  assert.deepEqual(
    s.map((x) => [x.title, x.cover]),
    [
      ['Dari Nol', true],
      ['Langkah 1: `main.go` paling simple', false],
      ['Langkah 2: tambah Redis', false],
    ],
  );
  assert.equal(s[0].md, 'Kita mulai dari server paling kecil.');
  assert.ok(s[1].md.startsWith('Tulis ini:'), 'the ## line itself is not in the body');
  assert.ok(s[1].md.includes('## ini komentar markdown'), 'a ## inside ``` stays in the slide');
  assert.ok(s[1].md.includes('## masih di dalam fence luar'), 'a ``` inside a ```` fence does not close it');
  assert.ok(s[2].md.includes('## tilde fence juga kode'));
  assert.ok(s[2].md.endsWith('Selesai.'));
  assert.deepEqual(s[1].heads, ['Langkah 1: `main.go` paling simple', 'Jalankan']);
});

test('slides: an empty cover is left out, CRLF works', () => {
  const s = splitSlides('\n\n## Satu\r\nisi\r\n## Dua\r\nisi dua', 'Judul');
  assert.deepEqual(
    s.map((x) => x.title),
    ['Satu', 'Dua'],
  );
  assert.equal(s[0].md, 'isi');
  assert.deepEqual(splitSlides('', 'Judul'), []);
  assert.deepEqual(
    splitSlides('hanya sampul', 'Judul').map((x) => [x.title, x.md]),
    [['Judul', 'hanya sampul']],
  );
});

test('slides: findSlide opens the slide that holds a heading (## or ###)', () => {
  const s = splitSlides(deck, 'Dari Nol');
  /* search and ask name headings through norm(): lower case, no backticks */
  assert.equal(findSlide(s, 'langkah 1: main.go paling simple'), 1);
  assert.equal(findSlide(s, 'Langkah 1: `main.go` paling simple'), 1);
  assert.equal(findSlide(s, 'jalankan'), 1);
  assert.equal(findSlide(s, 'langkah 2: tambah redis'), 2);
  assert.equal(findSlide(s, 'tidak ada'), -1);
});

test('slides: every slide page in the manifest has a file in both languages', () => {
  const m = JSON.parse(readFileSync(new URL('../public/manifest.json', import.meta.url), 'utf8'));
  for (const c of m.collections)
    for (const p of c.pages.filter((x: { slides?: boolean }) => x.slides)) {
      for (const f of [p.file, p.file_en].filter(Boolean)) {
        const md = readFileSync(new URL('../public/' + f, import.meta.url), 'utf8');
        const s = splitSlides(md, p.title);
        assert.ok(s.length > 1, `${c.id}--${p.id} (${f}) has more than one slide`);
        assert.ok(
          s.every((x) => x.cover || x.title.trim()),
          `${c.id}--${p.id} (${f}): every slide has a title`,
        );
      }
    }
});

test('slides: resumeAt reopens the saved slide, even after the deck grew or the language changed', () => {
  const deck = (titles: string[]) => titles.map((title) => ({ title, md: '', cover: false, heads: [] }));
  const old = deck(['Cover', 'Langkah 1: kode', 'Langkah 1: jalankan', 'Langkah 2: Gin', 'Langkah 2: jalankan']);
  const grown = deck(['Cover', 'Cara memakai', 'Langkah 1: kode', 'Langkah 1: jalankan', 'Langkah 2: Gin', 'Langkah 2: jalankan']);
  const en = deck(['Cover', 'Step 1: code', 'Step 1: run', 'Step 2: Gin', 'Step 2: run']);
  assert.equal(resumeAt(old, null), 0);
  assert.equal(resumeAt(old, { i: 3, title: 'Langkah 2: Gin' }), 3); // same slide, same place
  assert.equal(resumeAt(grown, { i: 3, title: 'Langkah 2: Gin' }), 4); // a slide was added before it
  assert.equal(resumeAt(grown, { i: 4, title: 'Langkah 2: dulu namanya lain' }), 4); // renamed: start of step 2
  assert.equal(resumeAt(en, { i: 4, title: 'Langkah 2: jalankan' }), 3); // other language: start of step 2
  assert.equal(resumeAt(old, { i: 99, title: 'Penutup' }), 4); // unknown: kept inside the deck
  assert.equal(resumeAt(old, { i: -2, title: 'x' }), 0);
});
