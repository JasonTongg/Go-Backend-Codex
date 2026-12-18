/* React calls whatever an effect returns as its cleanup when the component unmounts. An effect written
   as `useEffect(() => someCall())` returns that call's value; inside the claude.ai artifact frame
   window.scrollTo returns a value, and leaving the page crashed with "h is not a function".
   Every effect body must be a block `() => { ... }`. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';

const dirs = ['components', 'app', 'lib'];

test('effects: every useEffect/useLayoutEffect body is a block', () => {
  const bad: string[] = [];
  for (const d of dirs) {
    const dir = new URL('../' + d + '/', import.meta.url);
    for (const f of readdirSync(dir).filter((x) => /\.tsx?$/.test(x))) {
      const s = readFileSync(new URL(f, dir), 'utf8');
      for (const m of s.matchAll(/use(?:Layout)?Effect\(\s*(?:async\s*)?\(\)\s*=>(?!\s*\{)/g)) {
        bad.push(`${d}/${f}:${s.slice(0, m.index).split('\n').length}`);
      }
    }
  }
  assert.deepEqual(bad, []);
});
