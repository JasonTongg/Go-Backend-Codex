/* Before/After code blocks in the slides: lib/markdown.ts marks lines of highlighted code (markHtml) */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import hljs from 'highlight.js/lib/common';
import { markHtml } from '../lib/markdown.ts';

const spans = (html: string) => [...html.matchAll(/<span class="ln( ln-(add|del))?">/g)].map((m) => m[2] || '');

test('marks: every line gets its own span, marked lines get ln-add or ln-del', () => {
  const html = markHtml('a\nb\nc\n', 'add', new Set([2]));
  assert.deepEqual(spans(html), ['', 'add', '']);
  assert.equal(html.replace(/<[^>]+>/g, ''), 'a\nb\nc', 'text unchanged, final newline dropped');
});

test('marks: a highlighter span across lines is closed and reopened, so tags stay balanced per line', () => {
  const code = 'x := `one\ntwo`\ny := 1\n';
  const hl = hljs.highlight(code, { language: 'go' }).value;
  const html = markHtml(hl, 'del', new Set([1, 2]));
  assert.deepEqual(spans(html), ['del', 'del', '']);
  for (const line of html.split('\n')) {
    const opens = (line.match(/<span/g) || []).length;
    const closes = (line.match(/<\/span>/g) || []).length;
    assert.equal(opens, closes, `unbalanced line: ${line}`);
  }
  assert.equal(html.replace(/<[^>]+>/g, '').replace(/&#x60;|&lt;|&gt;|&amp;/g, (e) => ({ '&#x60;': '`', '&lt;': '<', '&gt;': '>', '&amp;': '&' })[e]!), code.replace(/\n$/, ''));
});
