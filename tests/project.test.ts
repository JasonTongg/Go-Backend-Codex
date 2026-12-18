/* Example projects (collections with kind: 'project') are shown as a read-only code editor
   (components/ProjectView.tsx). Each page is one file: its title is the path, its markdown holds the
   explanation and exactly one code block, the file itself. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import type { ManifestCol } from '../lib/docs.ts';
import { folders, splitFile, tree } from '../lib/project.ts';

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
