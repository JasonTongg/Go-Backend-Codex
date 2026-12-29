import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildDocs, paint, type ManifestCol } from '../lib/docs.ts';

const manifest = JSON.parse(readFileSync(new URL('../public/manifest.json', import.meta.url), 'utf8')) as {
  collections: ManifestCol[];
};

test('palette: Fiber and Gin colour every shared collection differently', () => {
  const { cols } = buildDocs(manifest.collections);
  for (const c of cols) {
    if (c.fw) continue;
    assert.notEqual(c.tones.gin[0], c.tones.fiber[0], `${c.id}: same pastel in both modes`);
  }
  for (const fw of ['fiber', 'gin'] as const) {
    /* a collection shown inside another one (parent) takes its parent's colour on purpose */
    const shown = cols.filter((c) => (!c.fw || c.fw === fw) && !c.parent).map((c) => c.tones[fw][0]);
    assert.equal(new Set(shown).size, shown.length, `${fw}: two collections share a colour`);
  }
});

test('palette: paint switches tone and style in place', () => {
  const { cols } = buildDocs(manifest.collections, 'gin');
  const c = cols.find((x) => x.id === 'redis')!;
  assert.deepEqual(c.tone, c.tones.gin);
  paint(cols, 'fiber');
  assert.deepEqual(c.tone, c.tones.fiber);
  assert.equal((c.style as Record<string, string>)['--acc'], c.tones.fiber[0]);
});
