/* Reading progress (lib/progress.ts): how a collection's share is counted. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { colShare, pageKey, type Progress } from '../lib/progress.ts';

const col = (id: string, n: number) => ({ id, pages: Array.from({ length: n }, (_, i) => ({ id: 'p' + (i + 1) })) });

test('progress: a collection counts its chapters, a slide chapter by its share, a child collection as one more unit', () => {
  const p: Progress = { read: { 'a--p1': 1, 'a--p2': 0.5, 'kid--p1': 1 }, last: null };
  assert.deepEqual(colShare(p, col('a', 4)), { done: 1.5, total: 4, pct: 38 });
  /* the child has 2 files, 1 opened: half a unit */
  assert.deepEqual(colShare(p, col('a', 4), [col('kid', 2)]), { done: 2, total: 5, pct: 40 });
  assert.deepEqual(colShare({ read: {}, last: null }, col('a', 3)), { done: 0, total: 3, pct: 0 });
  assert.deepEqual(colShare({ read: {}, last: null }, col('empty', 0)), { done: 0, total: 0, pct: 0 });
  assert.equal(pageKey({ col: { id: 'dari-nol' }, id: 'slides' }), 'dari-nol--slides');
});
