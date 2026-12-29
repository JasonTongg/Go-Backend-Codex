/* The Gin "Dari Nol sampai API Proper" slides (public/content/{,en/}gin/14-dari-nol.md, built by
   scripts/dari-nol/build.py). Every code block must be code that was really run: a slice of a file in
   examples/gin-dari-nol. The English page must show the same code, only with translated comments. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import type { ManifestCol } from '../lib/docs.ts';

const pub = new URL('../public/', import.meta.url);
const read = (f: string) => readFileSync(new URL(f, pub), 'utf8');
const { collections }: { collections: ManifestCol[] } = JSON.parse(read('manifest.json'));
const gin = collections.find((c) => c.id === 'gin')!;
const page = gin.pages.find((p) => p.id === 'dari-nol')!;
const id = read(page.file);
const en = read(page.file_en!);

type Block = { lang: string; code: string };
const blocks = (md: string): Block[] => [...md.matchAll(/```(\w+)\n([\s\S]*?)\n```/g)].map((m) => ({ lang: m[1], code: m[2] }));

/* Drop a comment that starts outside a string literal ("//" in Go, "#" in YAML and shell). */
function stripLine(line: string, markers: string[]) {
  let q = '';
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (q) {
      if (ch === '\\' && q !== '`') i++;
      else if (ch === q) q = '';
    } else if (ch === '"' || ch === "'" || ch === '`') q = ch;
    else if (markers.some((m) => line.startsWith(m, i))) return line.slice(0, i).trimEnd();
  }
  return line.trimEnd();
}
const MARKERS: Record<string, string[]> = { go: ['//'], yaml: ['#'], bash: ['#'], diff: ['//', '#'] };
const strip = (b: Block) => b.code.split('\n').map((l) => stripLine(l, MARKERS[b.lang] ?? [])).join('\n');

/* every source file of every step, as arrays of lines */
const srcRoot = new URL('../examples/gin-dari-nol/', import.meta.url);
const files: string[][] = [];
(function walk(dir: URL) {
  for (const name of readdirSync(dir)) {
    const u = new URL(name, dir);
    if (statSync(u).isDirectory()) walk(new URL(name + '/', dir));
    else if (/\.(go|yaml)$/.test(name)) files.push(readFileSync(u, 'utf8').split('\n'));
  }
})(srcRoot);
const inSomeFile = (lines: string[]) =>
  files.some((f) => {
    for (let i = 0; i + lines.length <= f.length; i++) if (lines.every((l, j) => f[i + j] === l)) return true;
    return false;
  });

test('dari-nol: the slides page sits right after the cheat sheet, in both languages', () => {
  const ids = gin.pages.map((p) => p.id);
  assert.equal(ids[ids.indexOf('cheat-sheet') + 1], 'dari-nol');
  assert.equal((page as { slides?: boolean }).slides, true);
  assert.ok(gin.en?.titles?.['dari-nol'], 'EN title missing');
  const count = (md: string) => md.split('\n').filter((l) => l.startsWith('## ')).length;
  assert.ok(count(id) >= 20, 'too few slides');
  assert.equal(count(en), count(id), 'ID and EN have a different number of slides');
});

test('dari-nol: the English page shows exactly the same code, only the comments differ', () => {
  const a = blocks(id);
  const b = blocks(en);
  assert.equal(b.length, a.length, 'different number of code blocks');
  a.forEach((x, i) => {
    assert.equal(b[i].lang, x.lang, `block ${i}: language`);
    /* text blocks (folder trees with notes, logs) are prose and are translated on purpose */
    if (x.lang === 'text' || x.lang === 'anim') return; // anim: translated captions; structure checked in anim.test.ts
    assert.equal(strip(b[i]), strip(x), `block ${i} (${x.lang}) differs beyond comments`);
  });
});

test('dari-nol: every Go/YAML block and every diff is taken from the tested code in examples/', () => {
  let checked = 0;
  for (const b of blocks(id)) {
    if (b.lang === 'go' || b.lang === 'yaml') {
      assert.ok(inSomeFile(b.code.split('\n')), `not found in examples/gin-dari-nol:\n${b.code.slice(0, 200)}`);
      checked++;
    } else if (b.lang === 'diff') {
      /* the new side of each hunk (context and + lines) must be a run of lines in some step's file */
      for (const hunk of b.code.split('\n@@ ... @@\n')) {
        const after = hunk
          .split('\n')
          .filter((l) => !l.startsWith('-'))
          .map((l) => l.slice(1));
        assert.ok(inSomeFile(after), `diff hunk not found in examples/gin-dari-nol:\n${hunk.slice(0, 200)}`);
      }
      checked++;
    }
  }
  assert.ok(checked > 30, `only ${checked} blocks checked`);
});

test('dari-nol: every link to another page points at a page that exists', () => {
  const pages = new Set(collections.flatMap((c) => c.pages.map((p) => `${c.id}--${p.id}`)));
  for (const md of [id, en]) {
    for (const m of md.matchAll(/\]\(#([\w-]+--[\w-]+)\)/g)) assert.ok(pages.has(m[1]), `broken link #${m[1]}`);
  }
});
