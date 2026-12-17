/* Every cheat sheet has a "what are you looking for?" guide (lib/guide.ts) that reaches every card,
   and the Indonesian and English guides have the same tree. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { checkGuide, guideSource, mdCards } from '../lib/guide.ts';

const pub = new URL('../public/', import.meta.url);
const manifest = JSON.parse(readFileSync(new URL('manifest.json', pub), 'utf8'));
const sheets: { col: string; file: string; file_en: string }[] = [];
for (const c of manifest.collections)
  for (const p of c.pages)
    if (p.id === 'cheat-sheet') {
      sheets.push({ col: c.id, file: p.file, file_en: p.file_en });
      /* the Gin copy (Fiber/Gin switch) is a cheat sheet of its own */
      if (p.file_gin) sheets.push({ col: c.id + ' (gin)', file: p.file_gin, file_en: p.file_en_gin });
    }

for (const s of sheets) {
  test(`guide: ${s.col} cheat sheet`, () => {
    const shapes: string[] = [],
      hints: string[][] = [];
    for (const f of [s.file, s.file_en]) {
      const md = readFileSync(new URL(f, pub), 'utf8');
      const src = guideSource(md);
      assert.ok(src, `${f}: no \`\`\`guide block`);
      assert.ok(md.indexOf('```guide') < md.indexOf('\n## '), `${f}: the guide must come before the first ## heading`);
      let tree: unknown;
      assert.doesNotThrow(() => (tree = JSON.parse(src!)), `${f}: the guide is not valid JSON`);
      const cards = mdCards(md);
      assert.equal(new Set(cards).size, cards.length, `${f}: two cards share a heading + title`);
      const r = checkGuide(tree, cards);
      assert.deepEqual(r.errors, [], `${f}:\n  ${r.errors.join('\n  ')}`);
      shapes.push(r.shape);
      hints.push(r.hints);
    }
    assert.equal(shapes[1], shapes[0], `${s.col}: the ID and EN guides differ in shape or cards`);
    assert.deepEqual(hints[1], hints[0], `${s.col}: the syntax keywords (hint) must be the same in ID and EN`);
  });
}

/* A chapter with a Gin copy has it in both languages, and the files exist */
test('gin copies: both languages present', () => {
  for (const c of manifest.collections)
    for (const p of c.pages) {
      if (!p.file_gin && !p.file_en_gin) continue;
      assert.ok(p.file_gin && p.file_en_gin, `${c.id}/${p.id}: file_gin and file_en_gin go together`);
      for (const f of [p.file_gin, p.file_en_gin]) assert.ok(existsSync(new URL(f, pub)), `${f} is missing`);
    }
});
