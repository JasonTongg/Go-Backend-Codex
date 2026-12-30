/* The "API Booking Tiket: Dari Nol sampai API Proper" slides (public/content/{,en/}booking/01-slides.md, built
   by scripts/booking-dari-nol/build.py). Every code block must be code that was really run: a slice of a file
   in examples/booking-dari-nol. The English page must show the same code, only with translated comments. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import type { ManifestCol } from '../lib/docs.ts';

const pub = new URL('../public/', import.meta.url);
const read = (f: string) => readFileSync(new URL(f, pub), 'utf8');
const { collections }: { collections: ManifestCol[] } = JSON.parse(read('manifest.json'));
const deck = collections.find((c) => c.id === 'booking')!;
const page = deck.pages.find((p) => p.id === 'slides')!;
const id = read(page.file);
const en = read(page.file_en!);

type Block = { lang: string; code: string };
/* a Before/After block is fenced as ```go:add=2-4 or ```go:del=3 (scripts/booking-dari-nol/build.py); marks = that suffix */
type Marked = Block & { marks?: string };
const blocks = (md: string): Marked[] =>
  [...md.matchAll(/```(\w+)(?::((?:add|del)=[\d,-]+))?\n([\s\S]*?)\n```/g)].map((m) => ({ lang: m[1], marks: m[2], code: m[3] }));

/* Drop a comment that starts outside a string literal ("//" in Go, "#" in YAML and shell, "--" in SQL;
   SQL strings only use single quotes). */
function stripLine(line: string, markers: string[], sql: boolean) {
  let q = '';
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (q) {
      if (ch === '\\' && q !== '`' && !sql) i++;
      else if (ch === q) q = '';
    } else if (sql ? ch === "'" : ch === '"' || ch === "'" || ch === '`') q = ch;
    else if (markers.some((m) => line.startsWith(m, i))) return line.slice(0, i).trimEnd();
  }
  return line.trimEnd();
}
const MARKERS: Record<string, string[]> = { go: ['//'], yaml: ['#'], bash: ['#'], sql: ['--'], diff: ['//', '#', '--'] };
const strip = (b: Block) => b.code.split('\n').map((l) => stripLine(l, MARKERS[b.lang] ?? [], b.lang === 'sql')).join('\n');

/* every source file of every step (and the try-* folders the slides compare with), as arrays of lines */
const srcRoot = new URL('../examples/booking-dari-nol/', import.meta.url);
const files: string[][] = [];
(function walk(dir: URL) {
  for (const name of readdirSync(dir)) {
    const u = new URL(name, dir);
    if (statSync(u).isDirectory()) walk(new URL(name + '/', dir));
    else if (/\.(go|yaml|sql)$/.test(name)) files.push(readFileSync(u, 'utf8').split('\n'));
  }
})(srcRoot);
const inSomeFile = (lines: string[]) =>
  files.some((f) => {
    for (let i = 0; i + lines.length <= f.length; i++) if (lines.every((l, j) => f[i + j] === l)) return true;
    return false;
  });

test('booking: the slides are their own collection after the shop project, with the finished project inside', () => {
  const ids = collections.map((c) => c.id);
  assert.equal(ids[ids.indexOf('gin-project') + 1], 'booking');
  assert.equal(ids[ids.indexOf('booking') + 1], 'booking-project');
  assert.equal(deck.group, collections.find((c) => c.id === 'dari-nol')!.group);
  assert.equal((page as { slides?: boolean }).slides, true);
  assert.ok(deck.en?.titles?.['slides'], 'EN title missing');
  const project = collections.find((c) => c.id === 'booking-project')!;
  assert.equal(project.parent, 'booking');
  assert.equal(project.kind, 'project');
  assert.ok(project.navTitle && project.en?.navTitle, 'short sidebar name missing');
  assert.equal(project.fw, deck.fw, 'parent and child must show with the same framework');
  assert.equal(project.color, deck.color, 'the finished project takes its parent colour');
  const count = (md: string) => md.split('\n').filter((l) => l.startsWith('## ')).length;
  assert.ok(count(id) >= 28, 'too few slides');
  assert.equal(count(en), count(id), 'ID and EN have a different number of slides');
});

test('booking: the slides link back to the shop slides they follow', () => {
  for (const md of [id, en]) assert.ok(md.includes('](#dari-nol--slides)'), 'no link to the API Toko Online slides');
});

test('booking: the English page shows exactly the same code, only the comments differ', () => {
  const a = blocks(id);
  const b = blocks(en);
  assert.equal(b.length, a.length, 'different number of code blocks');
  a.forEach((x, i) => {
    assert.equal(b[i].lang, x.lang, `block ${i}: language`);
    assert.equal(b[i].marks, x.marks, `block ${i}: marked lines`);
    /* text blocks (folder trees with notes, logs) are prose and are translated on purpose */
    if (x.lang === 'text' || x.lang === 'anim') return; // anim: translated captions; structure checked in anim.test.ts
    assert.equal(strip(b[i]), strip(x), `block ${i} (${x.lang}) differs beyond comments`);
  });
});

test('booking: no +/- diff blocks: changes are shown as Before/After code', () => {
  for (const md of [id, en]) {
    assert.ok(!blocks(md).some((b) => b.lang === 'diff'), 'a ```diff block is left');
    for (const b of blocks(md)) {
      if (!b.marks) continue;
      const n = b.code.split('\n').length;
      for (const part of b.marks.split('=')[1].split(','))
        for (const x of part.split('-').map(Number)) assert.ok(x >= 1 && x <= n, `mark ${x} outside a ${n}-line block`);
    }
  }
});

test('booking: every changed hunk names where it is (Lokasi / Where), the same in both languages', () => {
  const count = (md: string, label: string) => md.split('\n').filter((l) => l.startsWith(label)).length;
  const n = count(id, '**Lokasi:** ');
  assert.ok(n > 0, 'no Lokasi lines');
  assert.equal(count(en, '**Where:** '), n, 'ID and EN have a different number of Lokasi/Where lines');
});

test('booking: every Go/YAML/SQL block and every Before/After block is taken from the tested code in examples/', () => {
  let checked = 0;
  for (const b of blocks(id)) {
    /* SQL: migration files (they start with -- +goose); other SQL blocks are queries typed into psql */
    if (b.lang === 'go' || b.lang === 'yaml' || (b.lang === 'sql' && b.code.startsWith('-- +goose'))) {
      assert.ok(inSomeFile(b.code.split('\n')), `not found in examples/booking-dari-nol:\n${b.code.slice(0, 200)}`);
      checked++;
    } else if (b.lang === 'diff') {
      /* the new side of each hunk (context and + lines) must be a run of lines in some step's file */
      for (const hunk of b.code.split('\n@@ ... @@\n')) {
        const after = hunk
          .split('\n')
          .filter((l) => !l.startsWith('-'))
          .map((l) => l.slice(1));
        assert.ok(inSomeFile(after), `diff hunk not found in examples/booking-dari-nol:\n${hunk.slice(0, 200)}`);
      }
      checked++;
    }
  }
  assert.ok(checked > 40, `only ${checked} blocks checked`);
});

test('booking: every link to another page points at a page that exists', () => {
  const pages = new Set(collections.flatMap((c) => c.pages.map((p) => `${c.id}--${p.id}`)));
  const project = collections.find((c) => c.id === 'booking-project')!;
  const mds = [id, en, ...project.pages.flatMap((p) => [read(p.file), read(p.file_en!)])];
  for (const md of mds) {
    for (const m of md.matchAll(/\]\(#([\w-]+--[\w-]+)\)/g)) assert.ok(pages.has(m[1]), `broken link #${m[1]}`);
  }
});
