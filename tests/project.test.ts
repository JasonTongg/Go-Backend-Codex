/* Example projects (collections with kind: 'project') are shown as a read-only code editor
   (components/ProjectView.tsx). Each page is one file: its title is the path, its markdown holds the
   explanation and exactly one code block, the file itself. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { plain, type ManifestCol } from '../lib/docs.ts';
import { animSources, type Anim } from '../lib/anim.ts';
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

/* An animated diagram (```anim, lib/anim.ts) belongs to the explanation: before or after the code, it is
   never taken as the file's code */
test('project: splitFile skips ```anim blocks, before or after the code', () => {
  const anim = '```anim\n{"title": "t"}\n```';
  const code = '```go\npackage main\n```';
  for (const md of [`Note.\n\n${anim}\n\n${code}\n\nMore.`, `Note.\n\n${code}\n\n${anim}\n\nMore.`]) {
    const f = splitFile(md);
    assert.equal(f.lang, 'go');
    assert.equal(f.code, 'package main\n');
    assert.ok(f.note.includes(anim), 'the diagram stays in the explanation');
    assert.ok(f.note.startsWith('Note.') && f.note.endsWith('More.'));
  }
  assert.deepEqual(splitFile(`Only a diagram.\n\n${anim}`), { lang: '', code: '', note: `Only a diagram.\n\n${anim}` });
});

test('project: a page with a diagram keeps its code, and search sees the captions, not the JSON', () => {
  let n = 0;
  for (const c of projects)
    for (const p of c.pages)
      for (const f of [p.file, p.file_en!]) {
        const md = read(f);
        if (!animSources(md).length) continue;
        n++;
        if (!/\.md$/i.test(p.title)) {
          const { lang, code, note } = splitFile(md);
          assert.notEqual(lang, 'anim', `${f}: the diagram was taken as the code`);
          assert.ok(!code.includes('"steps"'), `${f}: diagram JSON in the code`);
          assert.equal(animSources(note).length, animSources(md).length, `${f}: a diagram left the explanation`);
        }
        const text = plain(md);
        assert.ok(!/"steps"|"nodes"|"layout"/.test(text), `${f}: diagram JSON in the search text`);
        const first = JSON.parse(animSources(md)[0]) as Anim;
        assert.ok(text.includes(plain(first.steps[0].text)), `${f}: the first caption is not in the search text`);
      }
  assert.ok(n >= 8, `only ${n} project pages with a diagram`);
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

/* Hover docs (content/<project>.symbols.<lang>.json, built by scripts/symbols from the Go type checker):
   every position must still match the code shown, every symbol needs words, and every name in the code
   (outside comments and strings) must have a popup, except the blank identifier _. */
const withSyms = projects.filter((c) => c.symbols);
const langs = ['id', 'en'] as const;
const symsOf = (c: ManifestCol, lang: 'id' | 'en'): Symbols => JSON.parse(read(c.symbols!.replace('{lang}', lang)));
const codeOf = (c: ManifestCol, id: string, lang: 'id' | 'en') => {
  const p = c.pages.find((x) => x.id === id)!;
  return splitFile(read(lang === 'en' ? p.file_en! : p.file)).code.replace(/\n$/, '');
};
const GO_KEYWORDS = new Set(
  'break case chan const continue default defer else fallthrough for func go goto if import interface map package range return select struct switch type var'.split(' '),
);
/* every identifier outside comments, strings and runes: [line, col (UTF-16), name] */
function idents(code: string): [number, number, string][] {
  const out: [number, number, string][] = [];
  let line = 1,
    col = 0;
  for (let i = 0; i < code.length; ) {
    const rest = code.slice(i);
    const skip = rest.match(/^(\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\\n])*"|`[^`]*`|'(?:\\.|[^'\\\n])+')/);
    const id = !skip && rest.match(/^[A-Za-z_]\w*/);
    const num = !skip && !id && rest.match(/^\d[\w.]*/);
    const tok = skip ? skip[0] : id ? id[0] : num ? num[0] : code[i];
    if (id && !GO_KEYWORDS.has(tok) && tok !== '_') out.push([line, col, tok]);
    for (const ch of tok) {
      if (ch === '\n') {
        line++;
        col = 0;
      } else col += ch.length;
    }
    i += tok.length;
  }
  return out;
}

test('project symbols: every use points at a documented symbol, at the right place in the code', () => {
  assert.ok(withSyms.length > 0);
  for (const c of withSyms) {
    for (const lang of langs) {
      const d = symsOf(c, lang);
      for (const [k, s] of Object.entries(d.symbols)) {
        assert.ok(s.sig && s.d && s.name, `${lang} ${k}: signature, name or text missing`);
        /* markSymbols keeps only these characters in data-k, so any other one would break the popup */
        assert.match(k, /^[\w.\-/:#]+$/, `${lang} ${k}: a symbol key the page cannot look up`);
        for (const p of [...s.params, ...s.returns]) assert.ok(p.type && p.d, `${lang} ${k}: a parameter or result has no text`);
        if (s.decl) assert.ok(c.pages.some((p) => p.id === s.decl), `${k}: declared in unknown page ${s.decl}`);
      }
      for (const p of c.pages.filter((x) => x.title.endsWith('.go'))) {
        const refs = d.refs[p.id] ?? [];
        assert.ok(refs.length > 0, `${p.title} (${lang}): no symbols`);
        const lines = codeOf(c, p.id, lang).split('\n');
        for (const [line, col, len, key] of refs) {
          assert.ok(d.symbols[key], `${p.title}: unknown symbol ${key}`);
          const at = lines[line - 1]?.slice(col, col + len);
          const s = d.symbols[key];
          assert.ok(at === s.name || at === s.param, `${p.title} (${lang}) ${line}:${col} is "${at}", should be ${key}`);
        }
      }
    }
  }
});

test('project symbols: every name in the code has a popup (except _), counted by kind', () => {
  for (const c of withSyms) {
    for (const lang of langs) {
      const d = symsOf(c, lang);
      const byCat: Record<string, number> = {};
      let names = 0;
      for (const p of c.pages.filter((x) => x.title.endsWith('.go'))) {
        const at = new Map((d.refs[p.id] ?? []).map((r) => [r[0] + ':' + r[1], r]));
        for (const [line, col, name] of idents(codeOf(c, p.id, lang))) {
          names++;
          const r = at.get(line + ':' + col);
          assert.ok(r, `${p.title} (${lang}) ${line}:${col} "${name}" has no popup`);
          const cat = d.symbols[r[3]].cat;
          byCat[cat] = (byCat[cat] ?? 0) + 1;
        }
        assert.equal(at.size, (d.refs[p.id] ?? []).length, `${p.title}: two references at one place`);
      }
      const refs = Object.values(d.refs).reduce((n, r) => n + r.filter((x) => d.symbols[x[3]].cat !== 'tag').length, 0);
      assert.equal(names, refs, `${lang}: names in the code vs references`);
      for (const cat of ['builtin', 'lib', 'own', 'pkg', 'param', 'local']) assert.ok(byCat[cat] > 0, `${lang}: no ${cat} names`);
    }
  }
});

test('project symbols: markSymbols wraps exactly each name in the highlighted code', () => {
  assert.equal(
    markSymbols('a &amp; <span class="x">Foo</span>.Bar\nzz Baz', [[1, 4, 3, 'p.Foo'], [1, 8, 3, 'p.T.Bar'], [2, 3, 3, 'pkg:x/y']]),
    'a &amp; <span class="x"><span class="sym" data-k="p.Foo">Foo</span></span>.<span class="sym" data-k="p.T.Bar">Bar</span>\nzz <span class="sym" data-k="pkg:x/y">Baz</span>',
  );
  /* a name split by highlight.js tags is wrapped in pieces, each still a whole span */
  assert.equal(
    markSymbols('<span class="s">`json:&quot;pr</span><span class="t">ice&quot;`</span>', [[1, 7, 5, 'tag:m.P.Price.json']]),
    '<span class="s">`json:&quot;<span class="sym" data-k="tag:m.P.Price.json">pr</span></span><span class="t"><span class="sym" data-k="tag:m.P.Price.json">ice</span>&quot;`</span>',
  );
  const text = (h: string) => h.replace(/<[^>]*>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
  for (const c of withSyms) {
    for (const lang of langs) {
      const d = symsOf(c, lang);
      for (const [id, refs] of Object.entries(d.refs)) {
        const code = codeOf(c, id, lang);
        const out = markSymbols(hljs.highlight(code, { language: 'go', ignoreIllegals: true }).value, refs);
        assert.equal(text(out), code, `${id} (${lang}): code text changed`);
        const spans = [...out.matchAll(/<span class="sym" data-k="([^"]+)">((?:(?!<span class="sym").)*?)<\/span>/gs)];
        assert.equal(spans.length, refs.length, `${id} (${lang}): every reference becomes one span`);
        for (const m of spans) assert.ok([d.symbols[m[1]].name, d.symbols[m[1]].param].includes(text(m[2])), `${id} (${lang}): span text`);
      }
    }
  }
});

/* each project's sources live in examples/<collection id>/{id,en} (copied there by scripts/<project>/sync.py) */
test('project symbols: the sources in examples/ (used to rebuild the docs) match the code on every page', () => {
  assert.deepEqual(withSyms.map((c) => c.id).sort(), ['booking-project', 'gin-project']);
  for (const c of withSyms) {
    const src = new URL(`../examples/${c.id}/`, import.meta.url);
    for (const lang of langs) {
      for (const p of c.pages.filter((x) => !x.title.endsWith('.md'))) {
        const file = readFileSync(new URL(lang + '/' + p.title, src), 'utf8');
        assert.equal(codeOf(c, p.id, lang), file.replace(/\n$/, ''), `examples/${c.id}/${lang}/${p.title} differs from its page`);
      }
    }
  }
});

/* every one-line raw string literal (`...`) outside comments and other literals: [line index, col, text] */
function rawStrings(code: string): [number, number, string][] {
  const out: [number, number, string][] = [];
  let line = 0, col = 0;
  for (let i = 0; i < code.length; ) {
    const m = code.slice(i).match(/^(\/\/[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\\n])*"|`[^`]*`|'(?:\\.|[^'\\\n])+')/);
    const tok = m ? m[0] : code[i];
    if (tok.startsWith('`') && !tok.includes('\n')) out.push([line, col, tok]);
    for (const ch of tok) {
      if (ch === '\n') { line++; col = 0; } else col += ch.length;
    }
    i += tok.length;
  }
  return out;
}

/* Struct tags: parsed like reflect.StructTag. Every key, the name in each value and every option (with its
   value: min=8 -> "min" and "8") must have its own popup. */
function tagPieces(raw: string, key: string, value: string, voff: number): [string, number][] {
  const [sep, eq] = key === 'gorm' ? [';', ':'] : [',', '='];
  const out: [string, number][] = [];
  let at = voff;
  value.split(sep).forEach((p, n) => {
    if (p) {
      if (n === 0 && ['json', 'form', 'mapstructure'].includes(key)) out.push([p, at]);
      else {
        const i = p.indexOf(eq);
        if (i < 0) out.push([p, at]);
        else out.push([p.slice(0, i), at], [p.slice(i + 1), at + i + 1]);
      }
    }
    at += p.length + 1;
  });
  return out;
}

test('project symbols: every struct tag key, name and option has its own popup, with words', () => {
  for (const c of withSyms) {
    for (const lang of langs) {
      const d = symsOf(c, lang);
      let pieces = 0;
      const keys = new Set<string>(), opts = new Set<string>();
      for (const p of c.pages.filter((x) => x.title.endsWith('.go'))) {
        const at = new Map((d.refs[p.id] ?? []).map((r) => [r[0] + ':' + r[1], r]));
        const code = codeOf(c, p.id, lang), lines = code.split('\n');
        /* raw strings in the code only: a tag-like text inside a comment is not a tag */
        rawStrings(code).forEach(([li, base, raw]) => {
          const text = lines[li];
          for (const t of raw.matchAll(/(\w+):"([^"]*)"/g)) {
            const key = t[1], koff = t.index!, voff = koff + key.length + 2;
            keys.add(key);
            for (const [piece, off] of [[key, koff] as [string, number], ...tagPieces(raw, key, t[2], voff)]) {
              const r = at.get(li + 1 + ':' + (base + off));
              assert.ok(r, `${p.title} (${lang}) ${li + 1}: "${piece}" in ${raw} has no popup`);
              assert.equal(text.slice(r[1], r[1] + r[2]), piece);
              const s = d.symbols[r[3]];
              assert.equal(s.cat, 'tag');
              assert.ok(s.d.length > 20, `${r[3]}: no words`);
              if (s.kind === 'tagopt') opts.add(key + ' ' + s.name);
              pieces++;
            }
          }
        });
      }
      assert.equal(pieces, Object.values(d.refs).reduce((n, r) => n + r.filter((x) => d.symbols[x[3]].cat === 'tag').length, 0), `${lang}: tag pieces vs tag references`);
      /* json, binding, form, mapstructure and 9 options; gorm tags and their options left the model when migrations replaced AutoMigrate */
      assert.ok(keys.size >= 4 && opts.size >= 9, `${lang}: tags found ${[...keys]} ${[...opts]}`);
    }
  }
});
