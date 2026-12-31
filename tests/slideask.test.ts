/* "Tanya tentang slide ini" (components/SlideAsk.tsx, slideTerms in lib/slides.ts): which code names on a slide become sample questions */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { about, slideTerms } from '../lib/slides.ts';

test('slide ask: code names outside code blocks, without paths, files, numbers, flags or JSON', () => {
  const md = [
    'Pakai `c.ShouldBindJSON(&p)` lalu `defer` dan `errors.As`.',
    'File `internal/model/product.go`, `main.go`, status `201`, flag `-race`, body `{"name":"Kopi"}`.',
    '```go',
    'x := `ignored inside code`',
    '```',
    'Lagi `defer` (sekali saja) dan `go run .`',
  ].join('\n');
  assert.deepEqual(slideTerms(md), ['c.ShouldBindJSON', 'defer', 'errors.As', 'go run .']);
  assert.equal(about('p.ID', 'anti-join', 'Relasi'), false); // no word long enough to judge
  assert.equal(about('GET', 'getter per tipe', 'Viper'), false); // whole words only
  assert.equal(about('errors.As', 'tipe error sendiri dan errors.As', 'Error'), true);
  assert.equal(about('c.JSON', 'main.go', 'Template'), false); // a file to copy, not an explanation
});
