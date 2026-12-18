/* Example projects (collections with kind: 'project') are shown as a read-only code editor
   (components/ProjectView.tsx). Each page is one file: its title is the path, its markdown holds the
   explanation and exactly one code block, the file itself. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import type { ManifestCol } from '../lib/docs.ts';
import hljs from 'highlight.js/lib/common';
import { folders, markSymbols, splitFile, tree, type Symbols } from '../lib/project.ts';

const root = new URL('../public/', import.meta.url);
const read = (f: string) => readFileSync(new URL(f, root), 'utf8');
const { collections }: { collections: ManifestCol[] } = JSON.parse(read('manifest.json'));
const projects = collections.filter((c) => c.kind === 'project');

test('project: every file page has a path title, code, and an explanation in both languages', () => {
  assert.ok(projects.length > 0);
  for (const c of projects) {
    const titles = c.pages.map((p) => p.title);
    assert.equal(new Set(titles).size, titles.length, `${c.id}: duplicate paths`);
    assert.ok(titles.some((x) => /^readme\.md$/i.test(x)), `${c.id}: README.md missing`);
    for (const p of c.pages) {
      assert.match(p.title, /^[\w.-]+(\/[\w.-]+)*$/, `${c.id}: ${p.title} is not a path`);
      assert.equal(c.en?.titles?.[p.id], p.title, `${c.id}: EN title of ${p.id} must be the same path`);
      if (/\.md$/i.test(p.title)) continue;
      for (const f of [p.file, p.file_en!]) {
        const { lang, code, note } = splitFile(read(f));
        assert.ok(lang && code.trim(), `${f}: no code block`);
        assert.ok(note.length > 40, `${f}: no explanation`);
      }
    }
  }
});

test('project: the explorer tree lists folders first, then files, each by name', () => {
  const t = tree([{ title: 'go.mod' }, { title: 'internal/b/x.go' }, { title: 'README.md' }, { title: 'internal/a.go' }, { title: 'cmd/api/main.go' }]);
  assert.deepEqual(
    t.map((n) => n.name),
    ['cmd', 'internal', 'go.mod', 'README.md'],
  );
  assert.deepEqual(
    t[1].kids.map((n) => n.name),
    ['b', 'a.go'],
  );
  assert.deepEqual(folders(t), ['cmd', 'cmd/api', 'internal', 'internal/b']);
});

/* Hover docs (content/<project>.symbols.json): built from the Go type checker, so every position must
   still match the code shown, and every symbol needs words in both languages. */
const withSyms = projects.filter((c) => c.symbols);
const langs = ['id', 'en'] as const;
const codeOf = (c: ManifestCol, id: string, lang: 'id' | 'en') => {
  const p = c.pages.find((x) => x.id === id)!;
  return splitFile(read(lang === 'en' ? p.file_en! : p.file)).code.replace(/\n$/, '');
};

test('project symbols: every use points at a documented symbol, at the right place in the code', () => {
  assert.ok(withSyms.length > 0);
  for (const c of withSyms) {
    const d: Symbols = JSON.parse(read(c.symbols!));
    for (const [k, s] of Object.entries(d.symbols)) {
      assert.ok(s.sig && s.id && s.en, `${k}: signature or text missing`);
      for (const p of [...s.params, ...s.returns]) assert.ok(p.type && p.id && p.en, `${k}: a parameter or result has no text`);
      if (s.decl) assert.ok(c.pages.some((p) => p.id === s.decl), `${k}: declared in unknown page ${s.decl}`);
    }
    for (const p of c.pages.filter((x) => x.title.endsWith('.go'))) {
      for (const lang of langs) {
        const refs = d.refs[p.id]?.[lang] ?? [];
        assert.ok(refs.length > 0, `${p.title} (${lang}): no symbols`);
        const lines = codeOf(c, p.id, lang).split('\n');
        for (const [line, col, len, key] of refs) {
          assert.ok(d.symbols[key], `${p.title}: unknown symbol ${key}`);
          assert.equal(lines[line - 1]?.slice(col, col + len), key.split('.').pop(), `${p.title} (${lang}) ${line}:${col} should be ${key}`);
        }
      }
    }
  }
});

test('project symbols: markSymbols wraps exactly each name in the highlighted code', () => {
  assert.equal(
    markSymbols('a &amp; <span class="x">Foo</span>.Bar\nzz Baz', [[1, 4, 3, 'p.Foo'], [1, 8, 3, 'p.T.Bar'], [2, 3, 3, 'p.Baz']]),
    'a &amp; <span class="x"><span class="sym" data-k="p.Foo">Foo</span></span>.<span class="sym" data-k="p.T.Bar">Bar</span>\nzz <span class="sym" data-k="p.Baz">Baz</span>',
  );
  const text = (h: string) => h.replace(/<[^>]*>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
  for (const c of withSyms) {
    const d: Symbols = JSON.parse(read(c.symbols!));
    for (const [id, byLang] of Object.entries(d.refs)) {
      for (const lang of langs) {
        const refs = byLang[lang] ?? [];
        const code = codeOf(c, id, lang);
        const html = hljs.highlight(code, { language: 'go', ignoreIllegals: true }).value;
        const out = markSymbols(html, refs);
        assert.equal(text(out), code, `${id} (${lang}): code text changed`);
        const spans = [...out.matchAll(/<span class="sym" data-k="([^"]+)">((?:(?!<span class="sym").)*?)<\/span>/gs)];
        assert.equal(spans.length, refs.length, `${id} (${lang}): every reference becomes one span`);
        for (const m of spans) assert.equal(text(m[2]), m[1].split('.').pop(), `${id} (${lang}): span text`);
      }
    }
  }
});
