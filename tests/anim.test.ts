/* Animated diagrams (```anim blocks, lib/anim.ts): every block in the content is valid, the Indonesian
   and English versions of a chapter have the same diagrams (only labels and captions differ), every block
   lays out inside its picture at desktop and phone widths, and the layout and step logic behave. */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { animSources, animToText, checkAnim, codeText, layout, partial, pointAt, stepState, wrap, type Anim, type Scene } from '../lib/anim.ts';
import { plain } from '../lib/docs.ts';

const content = fileURLToPath(new URL('../public/content/', import.meta.url));
const walk = (dir: string): string[] =>
  readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : f.endsWith('.md') ? [p] : [];
  });
const files = walk(content).map((p) => relative(content, p).split('\\').join('/'));
const idFiles = files.filter((f) => !f.startsWith('en/'));
const read = (f: string) => readFileSync(join(content, f), 'utf8');

/* the picture's edges, with a pixel of slack for rounding */
const inside = (sc: Scene, x: number, y: number) => x >= -1 && y >= -1 && x <= sc.w + 1 && y <= sc.h + 1;
function sane(sc: Scene, where: string) {
  for (const b of sc.boxes) {
    assert.ok(inside(sc, b.x, b.y) && inside(sc, b.x + b.w, b.y + b.h), `${where}: box ${b.id} is outside the picture`);
    /* the label fits its box (13px semibold is about 7.6px a character, code type about 7.9px) */
    for (const l of b.label) assert.ok(l.length * (b.mono ? 7.9 : 7.6) <= b.w + 1, `${where}: label "${l}" is wider than box ${b.id}`);
  }
  for (let i = 0; i < sc.boxes.length; i++)
    for (let j = i + 1; j < sc.boxes.length; j++) {
      const [p, q] = [sc.boxes[i], sc.boxes[j]];
      const apart = p.x + p.w <= q.x || q.x + q.w <= p.x || p.y + p.h <= q.y || q.y + q.h <= p.y;
      assert.ok(apart, `${where}: boxes ${p.id} and ${q.id} overlap`);
    }
  for (const r of sc.arrows) {
    for (const [x, y] of r.pts) assert.ok(inside(sc, x, y), `${where}: arrow ${r.id} leaves the picture`);
    if (!r.label.length) continue;
    const wide = Math.max(...r.label.map((l) => l.length)) * (r.mono ? 6.95 : 6.6);
    const [x0, x1] = r.anchor === 'start' ? [r.lx, r.lx + wide] : r.anchor === 'end' ? [r.lx - wide, r.lx] : [r.lx - wide / 2, r.lx + wide / 2];
    assert.ok(inside(sc, x0, r.ly - 10) && inside(sc, x1, r.ly + (r.label.length - 1) * 15), `${where}: the label of ${r.id} is cut off`);
  }
  if (sc.frame) {
    const f = sc.frame;
    assert.ok(inside(sc, f.x, f.y) && inside(sc, f.x + f.w, f.y + f.h), `${where}: the frame is outside the picture`);
  }
}

/* A graph is checked harder: no label sits on a box, another label or another edge, no edge runs through
   a box it does not join, and a decision's text stays clear of its slanted sides */
type R = { x0: number; y0: number; x1: number; y1: number };
const meets = (p: R, q: R) => p.x0 < q.x1 && q.x0 < p.x1 && p.y0 < q.y1 && q.y0 < p.y1;
const labelRect = (r: Scene['arrows'][number]): R => {
  const wide = Math.max(...r.label.map((l) => l.length)) * (r.mono ? 6.95 : 6.6);
  const x0 = r.anchor === 'start' ? r.lx : r.anchor === 'end' ? r.lx - wide : r.lx - wide / 2;
  return { x0, y0: r.ly - 10, x1: x0 + wide, y1: r.ly + (r.label.length - 1) * 13 + 3 };
};
const segRect = (p: [number, number], q: [number, number]): R => ({
  x0: Math.min(p[0], q[0]) - 0.5, y0: Math.min(p[1], q[1]) - 0.5, x1: Math.max(p[0], q[0]) + 0.5, y1: Math.max(p[1], q[1]) + 0.5,
});
function graphSane(sc: Scene, a: Anim, where: string) {
  sane(sc, where);
  const ends = new Map(a.edges.map((e) => [e.id || e.from + '>' + e.to, [e.from, e.to]]));
  const boxR = (b: Scene['boxes'][number], m: number): R => ({ x0: b.x + m, y0: b.y + m, x1: b.x + b.w - m, y1: b.y + b.h - m });
  for (const b of sc.boxes)
    if (b.kind === 'decision')
      for (const l of b.label) assert.ok(l.length * (b.mono ? 7.9 : 7.6) <= b.w - 24, `${where}: label "${l}" is too wide for decision ${b.id}`);
  const labs = sc.arrows.filter((r) => r.label.length).map((r) => ({ id: r.id, r: labelRect(r) }));
  for (const l of labs) {
    for (const b of sc.boxes) assert.ok(!meets(l.r, boxR(b, 0)), `${where}: the label of ${l.id} sits on box ${b.id}`);
    for (const o of labs) if (o !== l) assert.ok(!meets(l.r, o.r), `${where}: the labels of ${l.id} and ${o.id} overlap`);
  }
  for (const r of sc.arrows) {
    const [f, t] = ends.get(r.id)!;
    for (let k = 1; k < r.pts.length; k++) {
      const s = segRect(r.pts[k - 1], r.pts[k]);
      assert.ok(r.pts[k - 1][0] === r.pts[k][0] || r.pts[k - 1][1] === r.pts[k][1], `${where}: ${r.id} has a slanted segment`);
      for (const b of sc.boxes) if (b.id !== f && b.id !== t) assert.ok(!meets(s, boxR(b, 1)), `${where}: ${r.id} runs through box ${b.id}`);
      for (const l of labs) if (l.id !== r.id) assert.ok(!meets(s, l.r), `${where}: ${r.id} runs through the label of ${l.id}`);
    }
  }
}

test('anim: every ```anim block in the content is valid and fits at desktop and phone widths', () => {
  let n = 0;
  for (const f of files) {
    const md = read(f);
    const fences = md.split('\n').filter((l) => /^```anim/.test(l)).length;
    const srcs = animSources(md);
    assert.equal(srcs.length, fences, `${f}: a \`\`\`anim fence is not closed by a line that is only \`\`\` (or has trailing spaces)`);
    srcs.forEach((src, k) => {
      const where = `${f} (diagram ${k + 1})`;
      let spec: unknown;
      assert.doesNotThrow(() => (spec = JSON.parse(src)), `${where}: not valid JSON`);
      const r = checkAnim(spec);
      assert.deepEqual(r.errors, [], `${where}:\n  ${r.errors.join('\n  ')}`);
      for (const w of [760, 480, 320]) {
        const a = spec as Anim;
        if (a.layout === 'graph') graphSane(layout(a, w), a, `${where} at ${w}px`);
        else sane(layout(a, w), `${where} at ${w}px`);
      }
      n++;
    });
  }
  assert.ok(n > 0, 'no ```anim blocks found');
});

test('anim: the ID and EN versions of a chapter have the same diagrams', () => {
  for (const f of idFiles) {
    const en = 'en/' + f;
    if (!existsSync(join(content, en))) continue;
    const a = animSources(read(f)),
      b = animSources(read(en));
    assert.equal(b.length, a.length, `${f}: ${a.length} diagram(s) in ID, ${b.length} in EN`);
    a.forEach((src, k) => {
      const sa = checkAnim(JSON.parse(src)).shape,
        sb = checkAnim(JSON.parse(b[k])).shape;
      assert.equal(sb, sa, `${f} diagram ${k + 1}: ID and EN differ in nodes, edges or steps (only labels and captions may differ)`);
    });
  }
});

test('anim: search and Tanya see the captions, never the JSON', () => {
  for (const f of files) {
    const md = read(f);
    const srcs = animSources(md);
    if (!srcs.length) continue;
    const txt = plain(md);
    assert.ok(!/"steps"|"nodes"|"layout"/.test(txt), `${f}: diagram JSON leaks into the search text`);
    for (const src of srcs) {
      const a = JSON.parse(src) as Anim;
      assert.ok(txt.includes(plain(a.steps[0].text)), `${f}: the first caption of "${a.title}" is not searchable`);
    }
  }
});

/* ---------- unit tests ---------- */

const flow = (extra: Partial<Anim> = {}): Anim => ({
  title: 't',
  layout: 'flow',
  nodes: [
    { id: 'a', label: 'client' },
    { id: 'b', label: 'handler', sub: '`c.Next()`' },
    { id: 'c', label: 'repository' },
  ],
  edges: [
    { from: 'a', to: 'b' },
    { from: 'b', to: 'c', label: '`Find(ctx)`' },
    { from: 'c', to: 'b', dashed: true, label: 'return' },
  ],
  steps: [
    { nodes: ['a'], edges: ['a>b'], token: { edge: 'a>b', label: 'request' }, text: 'one' },
    { nodes: ['b'], text: 'two' },
    { edges: ['c>b'], token: { edge: 'c>b', label: 'err' }, text: 'three' },
  ],
  ...extra,
});

test('anim: wrap and code text', () => {
  assert.deepEqual(wrap('a bb ccc dddd', 6), ['a bb', 'ccc', 'dddd']);
  assert.deepEqual(wrap('averyveryverylongword x', 5), ['averyveryverylongword', 'x']);
  assert.deepEqual(codeText('`c.Next()`'), { text: 'c.Next()', mono: true });
  assert.deepEqual(codeText('cek `Origin`'), { text: 'cek Origin', mono: false });
});

test('anim: the validator catches broken specs', () => {
  assert.deepEqual(checkAnim(flow()).errors, []);
  const bad = (extra: Partial<Anim>, has: RegExp) => {
    const e = checkAnim(flow(extra)).errors.join('\n');
    assert.match(e, has);
  };
  bad({ steps: [] }, /at least 1 step/);
  bad({ steps: [{ nodes: ['zz'], text: 'x' }] }, /no node "zz"/);
  bad({ steps: [{ token: { edge: 'a>c', label: 'x' }, text: 'x' }] }, /token edge "a>c" does not exist/);
  bad({ steps: [{ text: 'x' }] }, /highlights nothing/);
  bad({ edges: [{ from: 'a', to: 'a' }] }, /edge to itself only works in a sequence/);
  bad({ edges: [{ from: 'a', to: 'b' }, { from: 'a', to: 'b' }] }, /used twice/);
  bad({ frame: { label: 'g', from: 'c', to: 'a' } }, /"from" must come before "to"/);
  bad({ frame: { label: 'g', from: 'a', to: 'x' } }, /"to" is not a node id/);
  bad({ layout: 'sequence', frame: { label: 'g', from: 'a', to: 'b' } }, /only work in "layout": "flow"/);
  assert.deepEqual(checkAnim('nope').errors, ['not an object']);
});

test('anim: the shape ignores words but not structure', () => {
  const id = flow();
  const en = flow({ title: 'other', steps: id.steps.map((s) => ({ ...s, text: s.text + '!' })) });
  assert.equal(checkAnim(en).shape, checkAnim(id).shape);
  const moved = flow({ steps: [...id.steps.slice(1), id.steps[0]] });
  assert.notEqual(checkAnim(moved).shape, checkAnim(id).shape);
});

test('anim: a flow lies in a row when it fits, otherwise in a column', () => {
  const row = layout(flow(), 1000);
  assert.equal(row.kind, 'row');
  assert.ok(row.w <= 1000);
  assert.ok(row.boxes.every((b) => b.y === row.boxes[0].y));
  assert.ok(row.boxes[0].x < row.boxes[1].x && row.boxes[1].x < row.boxes[2].x);
  const col = layout(flow(), 200);
  assert.equal(col.kind, 'col');
  assert.ok(col.boxes.every((b) => b.x === col.boxes[0].x));
  assert.ok(col.boxes[0].y < col.boxes[1].y && col.boxes[1].y < col.boxes[2].y);
  assert.equal(layout(flow({ dir: 'col' }), 3000).kind, 'col');
  assert.equal(layout(flow({ dir: 'row' }), 100).kind, 'row');
  for (const sc of [row, col, layout(flow(), 320)]) sane(sc, sc.kind);
});

test('anim: a call and its return are drawn side by side', () => {
  for (const w of [1000, 200]) {
    const sc = layout(flow(), w);
    const go = sc.arrows.find((r) => r.id === 'b>c')!,
      back = sc.arrows.find((r) => r.id === 'c>b')!;
    const k = sc.kind === 'row' ? 1 : 0;
    assert.notEqual(go.pts[0][k], back.pts[0][k], `${sc.kind}: the two arrows lie on top of each other`);
    /* each points its own way */
    const along = 1 - k;
    assert.ok(go.pts[1][along] > go.pts[0][along] && back.pts[1][along] < back.pts[0][along]);
  }
});

test('anim: an edge that skips a box goes around the line of boxes', () => {
  const a = flow({ edges: [...flow().edges, { from: 'c', to: 'a', label: 'JSON' }] });
  const row = layout(a, 1000),
    r = row.arrows.find((x) => x.id === 'c>a')!;
  assert.ok(Math.min(...r.pts.map((p) => p[1])) < row.boxes[0].y, 'row: not above the boxes');
  const col = layout(a, 200),
    c = col.arrows.find((x) => x.id === 'c>a')!;
  const right = Math.max(...col.boxes.map((b) => b.x + b.w));
  assert.ok(Math.max(...c.pts.map((p) => p[0])) > right, 'column: not right of the boxes');
  /* and right of the other arrows' labels, so it never crosses them */
  const labRight = Math.max(...col.arrows.filter((x) => x.anchor === 'start' && x.id !== 'c>a').map((x) => x.lx));
  assert.ok(Math.max(...c.pts.map((p) => p[0])) > labRight);
  sane(row, 'row');
  sane(col, 'col');
});

test('anim: a frame holds exactly its nodes', () => {
  const a = flow({ frame: { label: 'goroutine #23 (User A, GET /products/1)', from: 'b', to: 'c' } });
  for (const w of [1000, 200]) {
    const sc = layout(a, w);
    const f = sc.frame!;
    const holds = (id: string) => {
      const b = sc.boxes.find((x) => x.id === id)!;
      return b.x >= f.x && b.y >= f.y && b.x + b.w <= f.x + f.w && b.y + b.h <= f.y + f.h;
    };
    assert.ok(holds('b') && holds('c'), `${sc.kind}: a framed box is outside the frame`);
    assert.ok(!holds('a'), `${sc.kind}: an unframed box is inside the frame`);
    assert.ok(f.label.length >= 1);
    sane(sc, sc.kind + ' framed');
  }
  /* a frame written as a string holds everything */
  const all = layout(flow({ frame: 'goroutine #23' }), 1000);
  assert.ok(all.boxes.every((b) => b.x >= all.frame!.x && b.x + b.w <= all.frame!.x + all.frame!.w));
});

test('anim: a sequence has one column per node and messages going down', () => {
  const a: Anim = {
    title: 's',
    layout: 'sequence',
    nodes: [
      { id: 'c', label: 'client' },
      { id: 's', label: 'server' },
      { id: 'r', label: 'Redis' },
    ],
    edges: [
      { from: 'c', to: 's', label: 'GET /x' },
      { from: 's', to: 's', label: 'cek cache' },
      { from: 's', to: 'r', label: 'GET key' },
      { from: 's', to: 'c', label: '200', dashed: true },
    ],
    steps: [{ edges: ['c>s'], token: { edge: 'c>s', label: 'req' }, text: 'x' }],
  };
  assert.deepEqual(checkAnim(a).errors, []);
  const sc = layout(a, 760);
  assert.equal(sc.kind, 'seq');
  assert.equal(sc.lifelines.length, 3);
  const ys = sc.arrows.map((r) => r.pts[0][1]);
  assert.deepEqual([...ys].sort((p, q) => p - q), ys, 'messages are not top to bottom');
  assert.ok(sc.arrows[1].note, 'an edge to itself is a note');
  sane(sc, 'sequence');
  sane(layout(a, 260), 'narrow sequence');
});

test('anim: each step lights its parts and remembers the earlier ones', () => {
  const a = flow();
  const s0 = stepState(a, 0);
  assert.deepEqual([...s0.on].sort(), ['a', 'a>b']);
  assert.equal(s0.seen.size, 0);
  const s2 = stepState(a, 2);
  assert.ok(s2.on.has('c>b'), 'the token edge is active');
  assert.deepEqual([...s2.seen].sort(), ['a', 'a>b', 'b']);
  assert.equal(s2.token?.label, 'err');
});

test('anim: points along an arrow', () => {
  const pts: [number, number][] = [
    [0, 0],
    [10, 0],
    [10, 10],
  ];
  assert.deepEqual(pointAt(pts, 0), [0, 0]);
  assert.deepEqual(pointAt(pts, 0.5), [10, 0]);
  assert.deepEqual(pointAt(pts, 1), [10, 10]);
  assert.deepEqual(partial(pts, 0.75), [
    [0, 0],
    [10, 0],
    [10, 5],
  ]);
});

test('anim: a block becomes its title, boxes and numbered captions for search', () => {
  const md = ['Intro.', '', '```anim', JSON.stringify(flow({ title: 'Alur' })), '```', '', 'Outro.'].join('\n');
  assert.deepEqual(animSources(md).length, 1);
  const txt = animToText(md);
  assert.match(txt, /^Alur$/m);
  assert.match(txt, /^client → handler → repository$/m);
  assert.match(txt, /^1\. one$/m);
  assert.match(txt, /^3\. three$/m);
  assert.ok(!txt.includes('{'));
  assert.equal(animToText('```anim\nnot json\n```'), '');
});

/* ---------- graph ---------- */

/* the "first match wins" chain: each question has its "yes" beside it and its "no" below */
const chain = (extra: Partial<Anim> = {}): Anim => ({
  title: 'g',
  layout: 'graph',
  nodes: [
    { id: 'err', label: 'error' },
    { id: 'app', label: '`*AppError`?', kind: 'decision' },
    { id: 'appS', label: 'status dari AppError', kind: 'end' },
    { id: 'nf', label: '`ErrNotFound`?', kind: 'decision' },
    { id: 's404', label: '404', kind: 'end' },
    { id: 's500', label: '500', kind: 'end' },
  ],
  edges: [
    { from: 'err', to: 'app' },
    { from: 'app', to: 'appS', label: 'ya', beside: true },
    { from: 'app', to: 'nf', label: 'tidak' },
    { from: 'nf', to: 's404', label: 'ya', beside: true },
    { from: 'nf', to: 's500', label: 'tidak' },
  ],
  steps: [
    { nodes: ['app'], edges: ['err>app'], token: { edge: 'err>app', label: 'err' }, text: 'one' },
    { nodes: ['nf'], edges: ['app>nf'], token: { edge: 'app>nf', label: 'err' }, text: 'two' },
    { nodes: ['s404'], edges: ['nf>s404'], token: { edge: 'nf>s404', label: '404' }, text: 'three' },
  ],
  ...extra,
});
const box = (sc: Scene, id: string) => sc.boxes.find((b) => b.id === id)!;
const cy = (sc: Scene, id: string) => box(sc, id).y + box(sc, id).h / 2;
const cx = (sc: Scene, id: string) => box(sc, id).x + box(sc, id).w / 2;

test('anim: the graph validator', () => {
  assert.deepEqual(checkAnim(chain()).errors, []);
  const bad = (a: Anim, has: RegExp) => assert.match(checkAnim(a).errors.join('\n'), has);
  const base = chain();
  bad(chain({ edges: [...base.edges, { from: 's500', to: 'err' }] }), /loop through/);
  bad(chain({ edges: [...base.edges, { from: 'err', to: 'appS' }] }), /drawn beside its source/);
  bad(chain({ edges: [...base.edges, { from: 'app', to: 's500', beside: true }] }), /more than one edge with "beside"/);
  bad(chain({ edges: [...base.edges, { id: 'again', from: 'app', to: 'nf' }] }), /joined twice/);
  bad(chain({ frame: { label: 'x', from: 'err', to: 'nf' } }), /only work in "layout": "flow"/);
  bad(flow({ nodes: [{ id: 'a', label: 'x', kind: 'decision' }, ...flow().nodes.slice(1)] }), /"kind" is "decision" or "end", and only for "layout": "graph"/);
  bad(flow({ edges: [{ from: 'a', to: 'b', beside: true }] }), /"beside" is true or false, and only for "layout": "graph"/);
  /* the kind and "beside" are structure: ID and EN must agree on them */
  const plainBox = chain({ nodes: base.nodes.map((n) => ({ id: n.id, label: n.label })) });
  assert.notEqual(checkAnim(plainBox).shape, checkAnim(base).shape);
  assert.notEqual(checkAnim(chain({ edges: base.edges.map((e) => ({ ...e, beside: undefined })) })).shape, checkAnim(base).shape);
});

test('anim: a graph puts each node one layer below the nodes it comes from', () => {
  const sc = layout(chain(), 760);
  assert.equal(sc.kind, 'graph');
  assert.ok(cy(sc, 'err') < cy(sc, 'app') && cy(sc, 'app') < cy(sc, 'nf') && cy(sc, 'nf') < cy(sc, 's500'));
  /* an edge that skips a layer passes beside the box in between, not through it */
  const skip = chain({ nodes: [...chain().nodes, { id: 'log', label: 'log' }], edges: [...chain().edges, { from: 'err', to: 'log' }, { from: 'log', to: 's500' }] });
  for (const w of [760, 320]) graphSane(layout(skip, w), skip, `skip at ${w}px`);
  const s2 = layout(skip, 760);
  assert.ok(cy(s2, 'log') < cy(s2, 's500') && cy(s2, 'log') > cy(s2, 'err'));
  graphSane(sc, chain(), 'chain');
  /* a frame written as a string holds the whole graph */
  const framed = layout(chain({ frame: 'ErrorHandler' }), 480);
  graphSane(framed, chain(), 'framed chain');
  assert.ok(framed.boxes.every((b) => b.x >= framed.frame!.x && b.y >= framed.frame!.y && b.x + b.w <= framed.frame!.x + framed.frame!.w));
});

test('anim: a decision has its "beside" exit on its right, on the same line, the label above the arrow', () => {
  for (const w of [760, 480, 320]) {
    const sc = layout(chain(), w);
    graphSane(sc, chain(), `chain at ${w}px`);
    assert.equal(box(sc, 'app').kind, 'decision');
    assert.equal(box(sc, 's404').kind, 'end');
    assert.equal(cy(sc, 'appS'), cy(sc, 'app'));
    assert.ok(box(sc, 'appS').x > box(sc, 'app').x + box(sc, 'app').w);
    const yes = sc.arrows.find((r) => r.id === 'app>appS')!;
    assert.equal(yes.pts.length, 2);
    assert.equal(yes.pts[0][1], yes.pts[1][1]);
    assert.ok(yes.ly < yes.pts[0][1] && yes.lx > yes.pts[0][0] && yes.lx < yes.pts[1][0]);
    /* "no" goes straight down to the next question, its label just under the box it leaves */
    const no = sc.arrows.find((r) => r.id === 'app>nf')!;
    assert.equal(no.pts.length, 2);
    assert.equal(cx(sc, 'app'), cx(sc, 'nf'));
    assert.ok(no.ly > box(sc, 'app').y + box(sc, 'app').h && no.ly < box(sc, 'nf').y);
  }
});

test('anim: a graph keeps the author\'s order unless another order has fewer crossings', () => {
  const g = (edges: Anim['edges']): Anim => ({
    title: 'o',
    layout: 'graph',
    nodes: ['a', 'b', 'c', 'd'].map((id) => ({ id, label: id })),
    edges,
    steps: [{ nodes: ['a'], text: 'x' }],
  });
  /* a tie keeps the order of the node list (not of the edges) */
  const tie = layout(g([{ from: 'a', to: 'd' }, { from: 'a', to: 'c' }, { from: 'b', to: 'd' }, { from: 'b', to: 'c' }]), 760);
  assert.ok(cx(tie, 'a') < cx(tie, 'b') && cx(tie, 'c') < cx(tie, 'd'));
  /* a→d and b→c would cross in list order: the bottom layer turns round */
  const swap = layout(g([{ from: 'a', to: 'd' }, { from: 'b', to: 'c' }]), 760);
  assert.ok(cx(swap, 'd') < cx(swap, 'c'));
  /* two-way branch: the question sits in the middle above both outcomes */
  const two: Anim = {
    title: 't',
    layout: 'graph',
    nodes: [
      { id: 'v', label: 'valid?', kind: 'decision' },
      { id: 'bad', label: '422', kind: 'end' },
      { id: 'ok', label: 'service' },
    ],
    edges: [
      { from: 'v', to: 'bad', label: 'tidak' },
      { from: 'v', to: 'ok', label: 'ya' },
    ],
    steps: [{ nodes: ['v'], text: 'x' }],
  };
  const sc = layout(two, 760);
  graphSane(sc, two, 'two-way');
  assert.ok(cx(sc, 'bad') < cx(sc, 'ok'));
  assert.ok(Math.abs(cx(sc, 'v') - (cx(sc, 'bad') + cx(sc, 'ok')) / 2) < 1);
  /* the labels sit after the fork, one beside each branch */
  const [no, yes] = ['v>bad', 'v>ok'].map((id) => sc.arrows.find((r) => r.id === id)!);
  assert.ok(no.lx < yes.lx && no.ly === yes.ly);
});

test('anim: a wide tree narrows on a phone, then scrolls; a merge sits under its sources', () => {
  const tree: Anim = {
    title: 'tree',
    layout: 'graph',
    nodes: [
      { id: 'c', label: 'cluster' },
      ...['toko', 'blog', 'gudang'].map((d) => ({ id: d, label: 'database ' + d })),
      ...['a', 'b', 'c2', 'd', 'e'].map((s) => ({ id: 's' + s, label: 'schema ' + s })),
    ],
    edges: [
      { from: 'c', to: 'toko' },
      { from: 'c', to: 'blog' },
      { from: 'c', to: 'gudang' },
      { from: 'toko', to: 'sa' },
      { from: 'toko', to: 'sb' },
      { from: 'blog', to: 'sc2' },
      { from: 'gudang', to: 'sd' },
      { from: 'gudang', to: 'se' },
    ],
    steps: [{ nodes: ['c'], text: 'x' }],
  };
  const wide = layout(tree, 760),
    phone = layout(tree, 320);
  for (const [sc, w] of [[wide, 760], [phone, 320]] as const) graphSane(sc, tree, `tree at ${w}px`);
  assert.ok(phone.w < wide.w, 'the phone layout is narrower');
  assert.ok(Math.max(...phone.boxes.map((b) => b.w)) <= Math.max(...wide.boxes.map((b) => b.w)));
  /* the root is in the middle above its children */
  assert.ok(Math.abs(cx(wide, 'c') - (cx(wide, 'toko') + cx(wide, 'gudang')) / 2) < 1);

  const merge: Anim = {
    title: 'm',
    layout: 'graph',
    nodes: [
      { id: 'a', label: 'config.yaml' },
      { id: 'b', label: 'config.dev.yaml' },
      { id: 'e', label: '.env' },
      { id: 'v', label: '`v`' },
      { id: 'u', label: '`Unmarshal`' },
    ],
    edges: [
      { from: 'a', to: 'v' },
      { from: 'b', to: 'v' },
      { from: 'e', to: 'v' },
      { from: 'v', to: 'u' },
    ],
    steps: [{ nodes: ['v'], text: 'x' }],
  };
  const m = layout(merge, 760);
  graphSane(m, merge, 'merge');
  assert.ok(cx(m, 'v') > cx(m, 'a') && cx(m, 'v') < cx(m, 'e'));
  /* each source has its own arrow head on top of the merge box */
  const heads = ['a>v', 'b>v', 'e>v'].map((id) => m.arrows.find((r) => r.id === id)!.pts.at(-1)![0]);
  assert.equal(new Set(heads).size, 3);
});
