/* Split view keeps both pages in the hash as left|right. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { RENAMED, joinHash, parseHash, splitHash } from '../lib/docs.ts';

test('split hash: one page, two pages, empty sides', () => {
  assert.deepEqual(splitHash('#redis--pengantar'), { l: 'redis--pengantar', r: null });
  assert.deepEqual(splitHash('#redis--pengantar|mysql--join'), { l: 'redis--pengantar', r: 'mysql--join' });
  assert.deepEqual(splitHash('#|mysql'), { l: '', r: 'mysql' });
  assert.deepEqual(splitHash('#redis%7Cmysql'), { l: 'redis', r: 'mysql' });
  assert.deepEqual(splitHash(''), { l: '', r: null });
  assert.equal(joinHash('a--b', null), '#a--b');
  assert.equal(joinHash('a--b', ''), '#a--b|');
  const { l, r } = splitHash(joinHash('tips-sql--kebiasaan', 'postgresql'));
  assert.deepEqual(parseHash('#' + l), { c: 'tips-sql', p: 'kebiasaan' });
  assert.deepEqual(parseHash('#' + r), { c: 'postgresql', p: null });
});

test('renamed pages: old links open the new page', () => {
  assert.deepEqual(parseHash('#mysql--cheat-sheet'), { c: 'mysql', p: 'cheat-sheet' });
  assert.deepEqual(parseHash('#/postgresql/mysql-vs-cheat-sheet'), { c: 'postgresql', p: 'mysql-vs-ringkasan' });
  assert.deepEqual(parseHash('#gin--dari-nol'), { c: 'dari-nol', p: 'slides' }); // moved to its own collection
  assert.deepEqual(parseHash('#gorm--cheat-sheet'), { c: 'gorm', p: 'cheat-sheet' });
  assert.deepEqual(parseHash('#redis--cheat-sheet'), { c: 'redis', p: 'cheat-sheet' });
  assert.deepEqual(parseHash('#validation--cheat-sheet'), { c: 'validation', p: 'cheat-sheet' });
});

test('renamed pages: an alias never hides a real page, and always points to one', () => {
  const m = JSON.parse(readFileSync(new URL('../public/manifest.json', import.meta.url), 'utf8'));
  const pages = new Set<string>();
  for (const c of m.collections) for (const p of c.pages) pages.add(c.id + '--' + p.id);
  for (const [from, to] of Object.entries(RENAMED)) {
    assert.ok(!pages.has(from), `alias ${from} hides a real page; remove it from RENAMED`);
    const target = to.includes('--') ? to : from.split('--')[0] + '--' + to;
    assert.ok(pages.has(target), `alias ${from} points to missing page ${target}`);
  }
});

test('child collections: shown inside their parent, never on their own', async () => {
  const { kids, topLevel } = await import('../lib/docs.ts');
  const m = JSON.parse(readFileSync(new URL('../public/manifest.json', import.meta.url), 'utf8'));
  const cols = m.collections;
  for (const c of cols.filter((x: { parent?: string }) => x.parent)) {
    assert.ok(cols.some((p: { id: string }) => p.id === c.parent), `${c.id}: parent ${c.parent} does not exist`);
    assert.ok(!topLevel(cols).some((x: { id: string }) => x.id === c.id), `${c.id} is listed on its own`);
    assert.ok(kids(cols, c.parent).some((x: { id: string }) => x.id === c.id), `${c.id} missing from ${c.parent}`);
  }
});
