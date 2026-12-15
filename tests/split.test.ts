/* Split view keeps both pages in the hash as left|right. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { joinHash, parseHash, splitHash } from '../lib/docs.ts';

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
  assert.deepEqual(parseHash('#mysql--cheat-sheet'), { c: 'mysql', p: 'ringkasan-syntax' });
  assert.deepEqual(parseHash('#/redis/cheat-sheet'), { c: 'redis', p: 'ringkasan-perintah' });
  assert.deepEqual(parseHash('#gorm--cheat-sheet'), { c: 'gorm', p: 'cheat-sheet' });
});
