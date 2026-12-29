/* Animated diagrams: a step-by-step player that replaces a static ```text diagram.
   A chapter holds a ```anim block (JSON). lib/markdown.ts turns it into <div class="anim" data-anim="...">,
   and mountAnim (below) draws it in the browser: boxes and arrows in SVG, the active ones highlighted per
   step, an optional token (a small label such as "ctx" or "err") moving along an arrow, a caption, and
   Back / Play-Pause / Next / Restart buttons. No pixel coordinates are written by hand: the layout is
   computed from the order of the nodes and edges.

     {
       "title": "One request, one goroutine",      what the diagram shows (the SVG's title, read aloud)
       "layout": "flow",                            "flow": boxes in a line, left to right on a wide screen,
                                                    top to bottom on a narrow one; "sequence": one column per
                                                    node and the edges as messages from top to bottom;
                                                    "graph": branches, see below
       "dir": "auto",                               flow only: "auto" (default), "row" or "col"
       "frame": "goroutine #23",                    optional: a dashed frame around everything, with this label;
                                                    in a flow also { "label": "...", "from": "mw", "to": "repo" }:
                                                    a frame around the nodes from "from" to "to" (in node order)
       "nodes": [ { "id": "mw", "label": "middleware", "sub": "`c.Next()`" }, ... ],
       "edges": [ { "from": "mw", "to": "h", "label": "`c.Next()`", "dashed": true, "id": "..." }, ... ],
       "steps": [ { "nodes": ["mw"], "edges": ["mw>h"], "token": { "edge": "mw>h", "label": "ctx", "back": true },
                    "text": "One sentence; inline markdown such as `code` is allowed." }, ... ]
     }

   An edge's id is "from>to" unless it has its own "id" (needed only when two edges join the same pair).
   Two edges joining the same pair both ways (a>b and b>a) are drawn side by side: a call and its return.
   An edge between nodes that are not next to each other goes around the line of boxes.
   In a sequence, an edge from a node to itself is a note on that column ("check Redis"). A token moves
   from `from` to `to`, or back when "back" is true. A label or sub written entirely in backticks is shown
   in code type. tests/anim.test.ts checks every block and that the ID and EN blocks of a chapter have the
   same structure (only labels and captions differ).

   "layout": "graph" draws branches: decisions, trees and merges, in layers from top to bottom. Each node
   sits one layer below the lowest node that has an edge to it (an edge that skips layers passes beside the
   boxes in between). Inside a layer the node list gives the order, unless another order has fewer crossing
   edges, so list the nodes in the order you want them read. The edges must not go round in a loop.
     { "id": "nf", "label": "membungkus `ErrNotFound`?", "kind": "decision" }   a question: a hexagon
     { "id": "s404", "label": "404", "sub": "`not_found`", "kind": "end" }      an outcome: a pill
     { "from": "nf", "to": "s404", "label": "ya", "beside": true }     the target stands on the right of the
                                     node, on the same line, and this must be its only edge in (one per node)
     { "from": "nf", "to": "cf", "label": "tidak" }                    the usual edge: down to the next layer
   A chain of questions ("the first match wins") is written as decisions, each with its "yes" outcome
   beside it and its "no" going down to the next question. Without "beside", a node with several edges
   down stands over the middle of them, and a node with several edges in stands under the middle of its
   sources. A label sits just under the box the edge leaves, or, when several edges leave one box through
   one stem, just after the fork, beside its branch. "kind" and "beside" only exist in a graph; a graph
   frame is a string. On a narrow screen the boxes wrap their text sooner and the gaps narrow; a wide tree
   then shrinks a little and the stage scrolls sideways. */

export type AnimNode = { id: string; label: string; sub?: string; kind?: 'decision' | 'end' };
export type AnimEdge = { id?: string; from: string; to: string; label?: string; dashed?: boolean; beside?: boolean };
export type AnimToken = { edge: string; label: string; back?: boolean };
export type AnimStep = { nodes?: string[]; edges?: string[]; token?: AnimToken; text: string };
export type AnimFrame = string | { label: string; from: string; to: string };
export type Anim = {
  title: string;
  layout: 'flow' | 'sequence' | 'graph';
  dir?: 'auto' | 'row' | 'col';
  frame?: AnimFrame;
  nodes: AnimNode[];
  edges: AnimEdge[];
  steps: AnimStep[];
};

export const edgeId = (e: AnimEdge) => e.id || e.from + '>' + e.to;

/* ---------- source: finding blocks, text for search and Tanya ---------- */

const FENCE = /^```anim\n([\s\S]*?)\n```$/gm;

/* Every ```anim block of a page, as its JSON source */
export const animSources = (md: string) => [...md.matchAll(FENCE)].map((m) => m[1]);

/* A page's text with each ```anim block written as its title, its boxes, and its steps as a numbered list,
   for search and Tanya: they show the words of the diagram, never its JSON. A block that is not valid JSON
   is dropped. */
export const animToText = (md: string) =>
  md.replace(FENCE, (_, src: string) => {
    try {
      const a = JSON.parse(src) as Anim;
      const boxes = (a.nodes || []).map((n) => codeText(n.label).text).join(' → ');
      return [a.title, '', boxes, '', ...(a.steps || []).map((s, i) => `${i + 1}. ${s.text}`)].join('\n');
    } catch {
      return '';
    }
  });

/* ---------- validation ---------- */

const ID = /^[A-Za-z0-9_-]+$/;
const str = (v: unknown) => typeof v === 'string' && v.trim() !== '';
const keys = (o: Record<string, unknown>, ok: string[], where: string, errors: string[]) => {
  for (const k of Object.keys(o)) if (!ok.includes(k)) errors.push(`${where}: unknown key "${k}"`);
};

/* Problems in one anim spec, and its structure (ids, edges, what each step points at, without any text)
   so the ID and EN blocks can be compared */
export function checkAnim(spec: unknown): { errors: string[]; shape: string } {
  const errors: string[] = [];
  const a = spec as Record<string, unknown>;
  if (!a || typeof a !== 'object' || Array.isArray(a)) return { errors: ['not an object'], shape: '?' };
  keys(a, ['title', 'layout', 'dir', 'frame', 'nodes', 'edges', 'steps'], '(top)', errors);
  if (!str(a.title)) errors.push('missing "title"');
  if (a.layout !== 'flow' && a.layout !== 'sequence' && a.layout !== 'graph') errors.push('"layout" must be "flow", "sequence" or "graph"');
  if (a.dir !== undefined && (a.layout !== 'flow' || !['auto', 'row', 'col'].includes(a.dir as string)))
    errors.push('"dir" is "auto", "row" or "col", and only for "layout": "flow"');

  const nodes = Array.isArray(a.nodes) ? (a.nodes as Record<string, unknown>[]) : [];
  if (!Array.isArray(a.nodes) || nodes.length < 2) errors.push('"nodes" needs at least 2 nodes');
  const ids = new Set<string>();
  nodes.forEach((n, i) => {
    const w = `node ${i + 1}`;
    if (!n || typeof n !== 'object') return void errors.push(`${w}: not an object`);
    keys(n, ['id', 'label', 'sub', 'kind'], w, errors);
    if (typeof n.id !== 'string' || !ID.test(n.id)) errors.push(`${w}: "id" must be letters, digits, _ or -`);
    else if (ids.has(n.id)) errors.push(`${w}: id "${n.id}" is used twice`);
    else ids.add(n.id);
    if (!str(n.label)) errors.push(`${w}: missing "label"`);
    if (n.sub !== undefined && !str(n.sub)) errors.push(`${w}: "sub" must be a non-empty string`);
    if (n.kind !== undefined && (a.layout !== 'graph' || (n.kind !== 'decision' && n.kind !== 'end')))
      errors.push(`${w}: "kind" is "decision" or "end", and only for "layout": "graph"`);
  });

  let frameShape: unknown = false;
  if (a.frame !== undefined) {
    if (typeof a.frame === 'string') {
      if (!str(a.frame)) errors.push('"frame" must be a non-empty string');
      frameShape = 'all';
    } else if (a.frame && typeof a.frame === 'object' && !Array.isArray(a.frame)) {
      const f = a.frame as Record<string, unknown>;
      keys(f, ['label', 'from', 'to'], 'frame', errors);
      if (!str(f.label)) errors.push('frame: missing "label"');
      if (a.layout !== 'flow') errors.push('frame: "from" and "to" only work in "layout": "flow" (a sequence frame is a string)');
      for (const k of ['from', 'to'] as const)
        if (typeof f[k] !== 'string' || !ids.has(f[k] as string)) errors.push(`frame: "${k}" is not a node id: ${String(f[k])}`);
      const order = nodes.map((n) => n?.id);
      if (order.indexOf(f.from) > order.indexOf(f.to)) errors.push('frame: "from" must come before "to" in the node list');
      frameShape = [f.from, f.to];
    } else errors.push('"frame" is a string or { "label", "from", "to" }');
  }

  const edges = Array.isArray(a.edges) ? (a.edges as Record<string, unknown>[]) : [];
  if (!Array.isArray(a.edges)) errors.push('missing "edges" (may be an empty list)');
  const eids = new Map<string, { from: string; to: string }>();
  edges.forEach((e, i) => {
    const w = `edge ${i + 1}`;
    if (!e || typeof e !== 'object') return void errors.push(`${w}: not an object`);
    keys(e, ['id', 'from', 'to', 'label', 'dashed', 'beside'], w, errors);
    for (const k of ['from', 'to'] as const)
      if (typeof e[k] !== 'string' || !ids.has(e[k] as string)) errors.push(`${w}: "${k}" is not a node id: ${String(e[k])}`);
    if (e.from === e.to && a.layout !== 'sequence') errors.push(`${w}: an edge to itself only works in a sequence`);
    if (e.id !== undefined && (typeof e.id !== 'string' || !ID.test(e.id.replace(/>/g, ''))))
      errors.push(`${w}: "id" must be letters, digits, _, - or >`);
    if (e.label !== undefined && !str(e.label)) errors.push(`${w}: "label" must be a non-empty string`);
    if (e.dashed !== undefined && typeof e.dashed !== 'boolean') errors.push(`${w}: "dashed" is true or false`);
    if (e.beside !== undefined && (a.layout !== 'graph' || typeof e.beside !== 'boolean'))
      errors.push(`${w}: "beside" is true or false, and only for "layout": "graph"`);
    const id = edgeId(e as AnimEdge);
    if (eids.has(id)) errors.push(`${w}: edge id "${id}" is used twice (give one of them its own "id")`);
    else eids.set(id, { from: e.from as string, to: e.to as string });
  });
  if (a.layout === 'graph') checkGraph(edges as AnimEdge[], ids, errors);

  const steps = Array.isArray(a.steps) ? (a.steps as Record<string, unknown>[]) : [];
  if (!steps.length) errors.push('"steps" needs at least 1 step');
  const shapeSteps = steps.map((s, i) => {
    const w = `step ${i + 1}`;
    if (!s || typeof s !== 'object') return (errors.push(`${w}: not an object`), null);
    keys(s, ['nodes', 'edges', 'token', 'text'], w, errors);
    if (!str(s.text)) errors.push(`${w}: missing "text"`);
    else if ((s.text as string).length > 220) errors.push(`${w}: "text" is longer than 220 characters (keep it to one sentence)`);
    const list = (k: 'nodes' | 'edges', known: { has: (x: string) => boolean }) => {
      if (s[k] === undefined) return [];
      if (!Array.isArray(s[k])) return (errors.push(`${w}: "${k}" must be a list`), []);
      for (const x of s[k] as unknown[]) if (typeof x !== 'string' || !known.has(x)) errors.push(`${w}: no ${k.slice(0, -1)} "${String(x)}"`);
      return [...(s[k] as string[])].sort();
    };
    const sn = list('nodes', ids),
      se = list('edges', eids);
    let tok: [string, boolean] | null = null;
    if (s.token !== undefined) {
      const t = s.token as Record<string, unknown>;
      if (!t || typeof t !== 'object') errors.push(`${w}: "token" must be an object`);
      else {
        keys(t, ['edge', 'label', 'back'], w + ' token', errors);
        const e = eids.get(t.edge as string);
        if (!e) errors.push(`${w}: token edge "${String(t.edge)}" does not exist`);
        else if (e.from === e.to) errors.push(`${w}: a token cannot move along a note (an edge to itself)`);
        if (!str(t.label)) errors.push(`${w}: token needs a "label"`);
        else if ((t.label as string).length > 16) errors.push(`${w}: token label longer than 16 characters`);
        if (t.back !== undefined && typeof t.back !== 'boolean') errors.push(`${w}: token "back" is true or false`);
        tok = [String(t.edge), t.back === true];
      }
    }
    if (!sn.length && !se.length && !tok) errors.push(`${w}: highlights nothing (give it "nodes", "edges" or a "token")`);
    return { n: sn, e: se, t: tok };
  });

  const shape = JSON.stringify({
    layout: a.layout,
    dir: a.dir ?? 'auto',
    frame: frameShape,
    nodes: nodes.map((n) => (n?.kind ? [n.id, n.sub !== undefined, n.kind] : [n?.id, n?.sub !== undefined])),
    edges: edges.map((e) => {
      const r = [e && edgeId(e as AnimEdge), e?.from, e?.to, e?.dashed === true, e?.label !== undefined];
      return e?.beside ? [...r, 'beside'] : r;
    }),
    steps: shapeSteps,
  });
  return { errors, shape };
}

/* A graph's edges never go round back to a node (the layers run one way: down), two nodes are joined
   once, and a node drawn beside another has that edge as its only way in */
function checkGraph(edges: AnimEdge[], ids: Set<string>, errors: string[]) {
  const ok = edges.filter((e) => e && ids.has(e.from) && ids.has(e.to) && e.from !== e.to);
  const pairs = new Set<string>();
  for (const e of ok) {
    const p = [e.from, e.to].sort().join(' ');
    if (pairs.has(p)) errors.push(`graph: "${e.from}" and "${e.to}" are joined twice (a graph joins two nodes once)`);
    pairs.add(p);
  }
  for (const id of ids) {
    const ins = ok.filter((e) => e.to === id);
    if (ins.some((e) => e.beside) && ins.length > 1) errors.push(`graph: "${id}" is drawn beside its source, so that edge must be its only way in`);
    if (ok.filter((e) => e.from === id && e.beside).length > 1) errors.push(`graph: "${id}" has more than one edge with "beside"`);
  }
  /* remove nodes without a way in until none are left; what stays is a loop */
  const left = new Set(ids);
  for (let again = true; again; ) {
    again = false;
    for (const id of left)
      if (!ok.some((e) => e.to === id && left.has(e.from))) {
        left.delete(id);
        again = true;
      }
  }
  if (left.size) errors.push(`graph: the edges go round in a loop through ${[...left].join(', ')} (a graph only goes down)`);
}

/* ---------- layout (pure: positions only, tested in tests/anim.test.ts) ---------- */

export type Pt = [number, number];
export type Box = {
  id: string; x: number; y: number; w: number; h: number; label: string[]; mono: boolean; sub: string[]; subMono: boolean;
  /* graph only: drawn as a hexagon (a question) or a pill (an outcome) */
  kind?: 'decision' | 'end';
};
export type Arrow = {
  id: string;
  pts: Pt[];
  label: string[];
  mono: boolean;
  /* where the label's first line sits, and how it is anchored */
  lx: number;
  ly: number;
  anchor: 'middle' | 'start' | 'end';
  dashed: boolean;
  /* a note on a sequence column (an edge from a node to itself) */
  note?: { x: number; y: number; w: number; h: number };
};
export type Frame = { x: number; y: number; w: number; h: number; label: string[]; lx: number; ly: number };
export type Scene = {
  w: number;
  h: number;
  kind: 'row' | 'col' | 'seq' | 'graph';
  boxes: Box[];
  arrows: Arrow[];
  lifelines: { x: number; y1: number; y2: number }[];
  frame?: Frame;
};

/* Text is measured by character count (the layout runs without a browser, and the fonts are known):
   13px Inter semibold for box labels, 11.5px for subs and arrow labels (JetBrains Mono when in backticks),
   12px semibold for a frame's label. */
const CH = 7.6,
  CH_SM = 6.6,
  CH_MONO = 6.95,
  CH_FR = 6.9,
  LH = 17,
  LH_SM = 15,
  LH_FR = 15,
  PAD = 14,
  /* a frame: the space between it and the boxes inside, and the band above them that holds its label */
  FP = 12,
  FRAME_TOP = 30;

/* "`c.Next()`" → code type without the backticks; other backticks are just dropped */
export function codeText(s: string | undefined): { text: string; mono: boolean } {
  if (!s) return { text: '', mono: false };
  const m = /^`([^`]+)`$/.exec(s.trim());
  return m ? { text: m[1], mono: true } : { text: s.replace(/`/g, ''), mono: false };
}

/* Greedy word wrap to at most `max` characters a line (a single longer word keeps its own line) */
export function wrap(s: string, max: number): string[] {
  const out: string[] = [];
  let cur = '';
  for (const w of s.split(/\s+/).filter(Boolean)) {
    if (cur && (cur + ' ' + w).length > max) {
      out.push(cur);
      cur = w;
    } else cur = cur ? cur + ' ' + w : w;
  }
  if (cur) out.push(cur);
  return out.length ? out : [''];
}
const widest = (lines: string[], ch: number) => Math.max(0, ...lines.map((l) => l.length * ch));
const smCh = (mono: boolean) => (mono ? CH_MONO : CH_SM);
const sum = (xs: number[]) => xs.reduce((s, x) => s + x, 0);

function boxText(n: AnimNode, labelChars: number, subChars: number) {
  const l = codeText(n.label),
    s = codeText(n.sub);
  const label = wrap(l.text, labelChars),
    sub = n.sub ? wrap(s.text, subChars) : [];
  const w = Math.max(widest(label, l.mono ? CH_MONO * 1.13 : CH), widest(sub, smCh(s.mono)));
  return { label, mono: l.mono, sub, subMono: s.mono, w, h: 22 + label.length * LH + sub.length * LH_SM };
}

/* the point at a share `f` (0..1) of a polyline's length: where a token waits when motion is reduced */
export function pointAt(pts: Pt[], f: number): Pt {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  let left = sum(seg) * f;
  for (let i = 0; i < seg.length; i++) {
    if (left <= seg[i] || i === seg.length - 1) {
      const k = seg[i] ? Math.min(1, left / seg[i]) : 0;
      return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k];
    }
    left -= seg[i];
  }
  return pts[0];
}

/* the first share `f` of a polyline: a moving token stops a little before the arrow head */
export function partial(pts: Pt[], f: number): Pt[] {
  const end = pointAt(pts, f);
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = sum(seg);
  const out: Pt[] = [pts[0]];
  let run = 0;
  for (let i = 0; i < seg.length && run + seg[i] < total * f; i++) {
    run += seg[i];
    out.push(pts[i + 1]);
  }
  out.push(end);
  return out;
}

/* `avail`: the width the diagram may use, in px. A flow with "dir": "auto" lies in a row when the row fits,
   otherwise in a column. A sequence narrows its columns to fit, down to a minimum (then the SVG scales
   a little, then scrolls sideways). A graph wraps its boxes sooner and narrows its gaps to fit, also down
   to a minimum. */
export function layout(a: Anim, avail: number): Scene {
  return a.layout === 'sequence' ? layoutSequence(a, avail) : a.layout === 'graph' ? layoutGraph(a, avail) : layoutFlow(a, avail);
}

/* the framed nodes of a flow, as positions in the node list */
function frameOf(a: Anim): { s: number; e: number; label: string } | null {
  if (!a.frame) return null;
  if (typeof a.frame === 'string') return { s: 0, e: a.nodes.length - 1, label: a.frame };
  const f = a.frame;
  return { s: a.nodes.findIndex((x) => x.id === f.from), e: a.nodes.findIndex((x) => x.id === f.to), label: f.label };
}

function layoutFlow(a: Anim, avail: number): Scene {
  const n = a.nodes.length;
  const idx = new Map(a.nodes.map((x, i) => [x.id, i]));
  const ids = new Set(a.edges.map(edgeId));
  const fr = frameOf(a);
  /* edges that skip over a box go around the line of boxes: above a row, right of a column */
  const far = a.edges.filter((e) => Math.abs(idx.get(e.from)! - idx.get(e.to)!) > 1);
  const level = new Map(far.map((e, i) => [edgeId(e), i + 1]));
  const ends = (e: AnimEdge) => [idx.get(e.from)!, idx.get(e.to)!];

  /* the row version first: boxes side by side, each as wide as its text, the gap between two boxes
     wide enough for the labels of the arrows in it */
  const texts = a.nodes.map((x) => boxText(x, 18, 20));
  const ws = texts.map((t) => Math.min(200, Math.max(84, t.w + 24)));
  const bh = Math.max(48, ...texts.map((t) => t.h));
  const gapsFor = (base: number) => Array.from({ length: Math.max(0, n - 1) }, (_, i) => {
    let g = base;
    for (const e of a.edges) {
      const [p, q] = ends(e);
      if (Math.min(p, q) === i && Math.abs(p - q) === 1 && e.label) {
        const c = codeText(e.label);
        g = Math.max(g, Math.min(150, c.text.length * smCh(c.mono) + 16));
      }
    }
    /* a side of the frame runs through this gap */
    if (fr && (i === fr.s - 1 || i === fr.e)) g += FP * 2;
    return g;
  });
  const lead = fr && fr.s === 0 ? FP : 0,
    trail = fr && fr.e === n - 1 ? FP : 0;
  /* when the row is a little too wide, the gaps without labels narrow before it turns into a column */
  let gaps = gapsFor(44);
  let rowW = PAD * 2 + lead + trail + sum(ws) + sum(gaps);
  if (rowW > avail && a.dir !== 'row') {
    const tight = gapsFor(30),
      tightW = PAD * 2 + lead + trail + sum(ws) + sum(tight);
    if (tightW <= avail) (gaps = tight), (rowW = tightW);
  }
  const dir = a.dir === 'row' || a.dir === 'col' ? a.dir : rowW <= avail ? 'row' : 'col';

  const boxes: Box[] = [];
  const arrows: Arrow[] = [];

  if (dir === 'row') {
    let frameLines: string[] = [];
    if (fr) {
      const span = sum(ws.slice(fr.s, fr.e + 1)) + sum(gaps.slice(fr.s, fr.e)) + FP * 2;
      frameLines = wrap(fr.label, Math.max(12, Math.floor((span - 24) / CH_FR)));
    }
    const head = fr ? FRAME_TOP + (frameLines.length - 1) * LH_FR : 0;
    const farTop = far.length * 18 + (far.some((e) => e.label) ? 14 : 0);
    const top = PAD + farTop + head;
    let x = PAD + lead;
    texts.forEach((t, i) => {
      boxes.push({ id: a.nodes[i].id, x, y: top, w: ws[i], h: bh, label: t.label, mono: t.mono, sub: t.sub, subMono: t.subMono });
      x += ws[i] + (gaps[i] ?? 0);
    });
    const midY = top + bh / 2;
    for (const e of a.edges) {
      const [p, q] = ends(e),
        A = boxes[p],
        B = boxes[q],
        id = edgeId(e),
        c = codeText(e.label);
      if (p === q) continue;
      if (Math.abs(p - q) === 1) {
        /* a pair joined both ways: each arrow keeps to its own side of the middle */
        const off = ids.has(e.to + '>' + e.from) ? (p < q ? -6 : 6) : 0;
        const x1 = p < q ? A.x + A.w + 3 : A.x - 3,
          x2 = p < q ? B.x - 3 : B.x + B.w + 3;
        const gap = Math.abs(x2 - x1);
        const label = e.label ? wrap(c.text, Math.max(4, Math.floor((gap + 10) / smCh(c.mono)))) : [];
        const up = off <= 0;
        arrows.push({
          id, pts: [[x1, midY + off], [x2, midY + off]], label, mono: c.mono,
          lx: (x1 + x2) / 2, ly: up ? midY + off - 8 - (label.length - 1) * 13 : midY + off + 18,
          anchor: 'middle', dashed: !!e.dashed,
        });
      } else {
        const yy = top - head - 10 - (level.get(id)! - 1) * 18;
        const ax = A.x + A.w / 2 + (p < q ? 8 : -8),
          bx = B.x + B.w / 2 + (p < q ? -8 : 8);
        arrows.push({
          id, pts: [[ax, top - 3], [ax, yy], [bx, yy], [bx, top - 3]], label: e.label ? [c.text] : [], mono: c.mono,
          lx: (ax + bx) / 2, ly: yy - 5, anchor: 'middle', dashed: !!e.dashed,
        });
      }
    }
    let w = rowW;
    const h = top + bh + PAD + 14 + (fr ? FP : 0);
    let frame: Frame | undefined;
    if (fr) {
      const x0 = boxes[fr.s].x - FP,
        x1 = Math.max(boxes[fr.e].x + boxes[fr.e].w + FP, x0 + widest(frameLines, CH_FR) + 24);
      frame = { x: x0, y: top - head, w: x1 - x0, h: head + bh + FP, label: frameLines, lx: x0 + 12, ly: top - head + 18 };
      w = Math.max(w, x1 + PAD);
    }
    return { w, h, kind: 'row', boxes, arrows, lifelines: [], frame };
  }

  /* column: boxes stacked, arrow labels beside the arrows. On a narrow screen everything wraps sooner. */
  const narrow = avail < 480;
  const ct = a.nodes.map((x) => boxText(x, narrow ? 18 : 22, narrow ? 20 : 26));
  const cbw = narrow ? Math.min(200, Math.max(120, ...ct.map((t) => t.w + 24))) : Math.min(260, Math.max(150, ...ct.map((t) => t.w + 28)));
  const bx = PAD + (fr ? FP : 0),
    cx = bx + cbw / 2;
  /* a pair joined both ways: the arrow going down keeps right of the middle with its label on the right,
     the one going up keeps left with its label on the left, inside the box column */
  const pairOff = (e: AnimEdge) => {
    const [p, q] = ends(e);
    return ids.has(e.to + '>' + e.from) ? (p < q ? 6 : -6) : 0;
  };
  const labels = a.edges.map((e) => {
    const c = codeText(e.label);
    if (!e.label) return [];
    if (pairOff(e) < 0) return wrap(c.text, Math.max(6, Math.floor((cbw / 2 - 20) / smCh(c.mono))));
    return wrap(c.text, narrow ? 16 : 24);
  });
  /* the frame's label sits right of the arrow that enters the frame from above, or top left when nothing does */
  const frX = fr ? (fr.s === 0 ? bx - FP + 12 : cx + 16) : 0;
  const frameLines = fr ? wrap(fr.label, Math.max(12, Math.floor((Math.max(bx + cbw + FP, avail - PAD) - frX - 10) / CH_FR))) : [];
  const head = fr ? FRAME_TOP + (frameLines.length - 1) * LH_FR : 0;

  /* where each gap's arrow labels are centred: the gap after box i, outside the frame band */
  const zone: number[] = [];
  let y = PAD,
    fTop = 0,
    fBot = 0;
  ct.forEach((t, i) => {
    if (fr && i === fr.s) {
      fTop = y;
      y += head;
    }
    const h = Math.max(46, t.h);
    boxes.push({ id: a.nodes[i].id, x: bx, y, w: cbw, h, label: t.label, mono: t.mono, sub: t.sub, subMono: t.subMono });
    y += h;
    if (fr && i === fr.e) {
      y += FP;
      fBot = y;
    }
    if (i < n - 1) {
      let g = 36;
      a.edges.forEach((e, k) => {
        const [p, q] = ends(e);
        if (Math.min(p, q) === i && Math.abs(p - q) === 1) g = Math.max(g, labels[k].length * 14 + 18);
      });
      zone[i] = y + g / 2;
      y += g;
    }
  });

  /* arrows between neighbours first: the arrows that go around need to know how far their labels reach */
  let reach = bx + cbw,
    reachIn = bx + cbw;
  a.edges.forEach((e, k) => {
    const [p, q] = ends(e);
    if (p === q || Math.abs(p - q) !== 1) return;
    const A = boxes[p],
      B = boxes[q],
      c = codeText(e.label),
      off = pairOff(e),
      label = labels[k];
    const y1 = p < q ? A.y + A.h + 3 : A.y - 3,
      y2 = p < q ? B.y - 3 : B.y + B.h + 3;
    const left = off < 0;
    const lx = left ? cx + off - 10 : cx + off + 10;
    arrows.push({
      id: edgeId(e), pts: [[cx + off, y1], [cx + off, y2]], label, mono: c.mono,
      lx, ly: zone[Math.min(p, q)] - ((label.length - 1) * 14) / 2 + 4, anchor: left ? 'end' : 'start', dashed: !!e.dashed,
    });
    if (!left && label.length) {
      const r = lx + widest(label, smCh(c.mono));
      reach = Math.max(reach, r);
      if (fr && Math.min(p, q) >= fr.s && Math.max(p, q) <= fr.e) reachIn = Math.max(reachIn, r);
    }
  });
  let frame: Frame | undefined;
  if (fr) {
    const x0 = bx - FP,
      x1 = Math.max(bx + cbw + FP, reachIn + 8, frX + widest(frameLines, CH_FR) + 10);
    frame = { x: x0, y: fTop, w: x1 - x0, h: fBot - fTop, label: frameLines, lx: frX, ly: fTop + 18 };
    reach = Math.max(reach, x1);
  }
  /* arrows that go around: right of the boxes, the labels and the frame */
  const farX = reach + 10;
  let farLab = 0;
  a.edges.forEach((e, k) => {
    const [p, q] = ends(e);
    if (Math.abs(p - q) <= 1) return;
    const A = boxes[p],
      B = boxes[q],
      c = codeText(e.label),
      xx = farX + (level.get(edgeId(e))! - 1) * 16;
    const ay = A.y + A.h / 2 + (p < q ? 6 : -6),
      by = B.y + B.h / 2 + (p < q ? -6 : 6);
    arrows.push({
      id: edgeId(e), pts: [[bx + cbw + 3, ay], [xx, ay], [xx, by], [bx + cbw + 3, by]], label: labels[k], mono: c.mono,
      lx: xx + 6, ly: (ay + by) / 2, anchor: 'start', dashed: !!e.dashed,
    });
    farLab = Math.max(farLab, xx + 6 + widest(labels[k], smCh(c.mono)));
  });
  const w = Math.max(reach, far.length ? farX + (far.length - 1) * 16 : 0, farLab) + PAD;
  return { w, h: y + PAD, kind: 'col', boxes, arrows, lifelines: [], frame };
}

function addFrame(sc: Scene, label: string | undefined): Scene {
  if (!label) return sc;
  /* everything moves down and right to make room for the frame and its label */
  const dx = 8,
    dy = FRAME_TOP;
  const mv = (p: Pt): Pt => [p[0] + dx, p[1] + dy];
  sc.boxes.forEach((b) => ((b.x += dx), (b.y += dy)));
  sc.arrows.forEach((r) => {
    r.pts = r.pts.map(mv);
    r.lx += dx;
    r.ly += dy;
    if (r.note) (r.note.x += dx), (r.note.y += dy);
  });
  sc.lifelines.forEach((l) => ((l.x += dx), (l.y1 += dy), (l.y2 += dy)));
  const w = Math.max(sc.w + dx + 2, label.length * CH_FR + 40);
  const h = sc.h + dy + 2;
  sc.frame = { x: 6, y: 6, w: w - 12, h: h - 12, label: [label], lx: 20, ly: 25 };
  sc.w = w;
  sc.h = h;
  return sc;
}

function layoutSequence(a: Anim, avail: number): Scene {
  const n = a.nodes.length;
  const idx = new Map(a.nodes.map((x, i) => [x.id, i]));
  const room = avail - PAD * 2 - (a.frame ? 16 : 0);
  /* column width: what the widest header needs, narrowed (headers wrap more) when the screen is small */
  let texts = a.nodes.map((x) => boxText(x, 14, 16));
  let laneW = Math.min(160, Math.max(84, ...texts.map((t) => t.w + 20)));
  let S = laneW + 16;
  if (n * S > room) {
    S = Math.max(78, Math.floor(room / n));
    laneW = S - 8;
    const chars = Math.max(6, Math.floor((laneW - 14) / CH));
    texts = a.nodes.map((x) => boxText(x, chars, Math.floor((laneW - 12) / CH_SM)));
  }
  const w = PAD * 2 + n * S;
  const hh = Math.max(44, ...texts.map((t) => t.h));
  const cx = (i: number) => PAD + S * i + S / 2;
  const boxes: Box[] = texts.map((t, i) => ({
    id: a.nodes[i].id, x: cx(i) - laneW / 2, y: PAD, w: laneW, h: hh, label: t.label, mono: t.mono, sub: t.sub, subMono: t.subMono,
  }));
  const arrows: Arrow[] = [];
  let y = PAD + hh + 18;
  for (const e of a.edges) {
    const p = idx.get(e.from)!,
      q = idx.get(e.to)!,
      c = codeText(e.label),
      ch = smCh(c.mono);
    if (p === q) {
      /* a note on the column, a little wider than the column when its text needs it */
      const nw = Math.min(w - PAD * 2, Math.max(laneW, Math.min(S * 1.9, (c.text.length || 4) * ch + 20)));
      const label = wrap(c.text, Math.max(6, Math.floor((nw - 16) / ch)));
      const nh = label.length * LH_SM + 12;
      const nx = Math.min(Math.max(PAD, cx(p) - nw / 2), w - PAD - nw);
      arrows.push({
        id: edgeId(e), pts: [[cx(p), y], [cx(p), y + nh]], label, mono: c.mono,
        lx: nx + nw / 2, ly: y + 6 + 11, anchor: 'middle', dashed: !!e.dashed, note: { x: nx, y, w: nw, h: nh },
      });
      y += nh + 14;
    } else {
      const span = Math.abs(cx(q) - cx(p)) - 10;
      const label = e.label ? wrap(c.text, Math.max(5, Math.floor(span / ch))) : [];
      const ay = y + label.length * 13 + 6;
      const dirn = q > p ? 1 : -1;
      arrows.push({
        id: edgeId(e), pts: [[cx(p) + 4 * dirn, ay], [cx(q) - 4 * dirn, ay]], label, mono: c.mono,
        lx: (cx(p) + cx(q)) / 2, ly: y + 9, anchor: 'middle', dashed: !!e.dashed,
      });
      y = ay + 18;
    }
  }
  const lifelines = boxes.map((b) => ({ x: b.x + b.w / 2, y1: b.y + b.h, y2: y }));
  return addFrame({ w, h: y + PAD, kind: 'seq', boxes, arrows, lifelines }, typeof a.frame === 'string' ? a.frame : undefined);
}

/* ---------- graph: layers from top to bottom, for decisions, trees and merges ---------- */

/* A node of the drawing: a box, or a point that an edge crossing a layer passes through (id '') */
type GV = {
  k: number;
  id: string;
  n?: AnimNode;
  /* the author's order: the node's place in the list (a passing point takes its edge's source) */
  i: number;
  L: number;
  up: GV[];
  down: GV[];
  /* the node drawn on its right by a "beside" edge, and the other way round */
  next?: GV;
  prev?: GV;
  pos: number;
  w: number;
  h: number;
  /* x is the centre */
  x: number;
  y: number;
  /* how far right of its centre the labels of its edges reach, so the next box keeps clear of them */
  need: number;
  t?: ReturnType<typeof boxText>;
};
type GCfg = { lc: number; sc: number; gap: number };
/* the room a decision's slanted sides and an outcome's round ends take from the text */
const padFor = (n: AnimNode) => (n.kind === 'decision' ? 44 : n.kind === 'end' ? 32 : 24);

function layoutGraph(a: Anim, avail: number): Scene {
  const room = avail - (a.frame ? 16 : 0);
  /* wider boxes and gaps first; when that is too wide, text wraps sooner and the gaps narrow. The tightest
     version (more lines per box) only when the middle one does not fit even shrunk to 85% (the player's
     limit before the stage scrolls sideways) */
  let sc = graphScene(a, { lc: 18, sc: 22, gap: 36 });
  if (sc.w > room) sc = graphScene(a, { lc: 14, sc: 17, gap: 26 });
  if (sc.w * 0.85 > room) sc = graphScene(a, { lc: 11, sc: 13, gap: 18 });
  return addFrame(sc, typeof a.frame === 'string' ? a.frame : undefined);
}

function graphScene(a: Anim, cfg: GCfg): Scene {
  const idx = new Map(a.nodes.map((x, i) => [x.id, i]));
  /* layers: the longest path from a node with no way in; a "beside" edge stays in its layer */
  const L = a.nodes.map(() => 0);
  const indeg = a.nodes.map(() => 0);
  for (const e of a.edges) indeg[idx.get(e.to)!]++;
  const ready = a.nodes.map((_, i) => i).filter((i) => !indeg[i]);
  while (ready.length) {
    const i = ready.shift()!;
    for (const e of a.edges)
      if (idx.get(e.from) === i) {
        const j = idx.get(e.to)!;
        L[j] = Math.max(L[j], L[i] + (e.beside ? 0 : 1));
        if (!--indeg[j]) ready.push(j);
      }
  }
  const all: GV[] = [];
  const mk = (id: string, i: number, lay: number, n?: AnimNode) => {
    const v: GV = { k: all.length, id, n, i, L: lay, up: [], down: [], pos: 0, w: 0, h: 0, x: 0, y: 0, need: 0 };
    all.push(v);
    return v;
  };
  const vs = a.nodes.map((n, i) => mk(n.id, i, L[i], n));
  /* each edge as the nodes it passes: an edge that skips layers gets a point in each layer between */
  const chains = new Map<string, GV[]>();
  for (const e of a.edges) {
    const s = vs[idx.get(e.from)!],
      t = vs[idx.get(e.to)!];
    if (e.beside) {
      s.next = t;
      t.prev = s;
      chains.set(edgeId(e), [s, t]);
      continue;
    }
    const path = [s];
    for (let k = s.L + 1; k < t.L; k++) path.push(mk('', s.i + 0.5, k));
    path.push(t);
    for (let k = 1; k < path.length; k++) path[k - 1].down.push(path[k]), path[k].up.push(path[k - 1]);
    chains.set(edgeId(e), path);
  }
  const depth = Math.max(...all.map((v) => v.L)) + 1;

  /* order inside each layer: boxes joined by "beside" move as one unit. Each layer starts sorted by where
     its edges come from, ties in the author's order; then a few sweeps down and up sort by the average
     place of the neighbours, kept only when there are fewer crossing edges */
  const U: GV[][][] = Array.from({ length: depth }, () => []);
  for (const v of [...all].sort((p, q) => p.i - q.i))
    if (!v.prev) {
      const unit = [v];
      for (let u = v; u.next; u = u.next) unit.push(u.next);
      U[v.L].push(unit);
    }
  const expand = (k: number) => {
    let p = 0;
    for (const u of U[k]) for (const v of u) v.pos = p++;
  };
  const meanPos = (u: GV[]) => sum(u.map((v) => v.pos)) / u.length;
  const bary = (u: GV[], dir: 'up' | 'down') => {
    const ps = u.flatMap((v) => v[dir].map((w) => w.pos));
    return ps.length ? sum(ps) / ps.length : null;
  };
  const minI = (u: GV[]) => Math.min(...u.map((v) => v.i));
  U[0].sort((p, q) => minI(p) - minI(q));
  expand(0);
  for (let k = 1; k < depth; k++) {
    U[k].sort((p, q) => (bary(p, 'up') ?? Infinity) - (bary(q, 'up') ?? Infinity) || minI(p) - minI(q));
    expand(k);
  }
  const crossings = () => {
    let c = 0;
    const es = all.flatMap((v) => v.down.map((w) => [v.L, v.pos, w.pos]));
    for (let i = 0; i < es.length; i++)
      for (let j = i + 1; j < es.length; j++)
        if (es[i][0] === es[j][0] && (es[i][1] - es[j][1]) * (es[i][2] - es[j][2]) < 0) c++;
    return c;
  };
  let best = crossings();
  for (let it = 0; it < 4 && best; it++) {
    const dir = it % 2 ? 'down' : 'up';
    const ks = Array.from({ length: depth - 1 }, (_, j) => (dir === 'up' ? j + 1 : depth - 2 - j));
    for (const k of ks) {
      const old = U[k];
      const cur = new Map(old.map((u) => [u, meanPos(u)]));
      const key = (u: GV[]) => bary(u, dir) ?? cur.get(u)!;
      U[k] = [...old].sort((p, q) => key(p) - key(q) || cur.get(p)! - cur.get(q)!);
      expand(k);
      const c = crossings();
      if (c < best) best = c;
      else (U[k] = old), expand(k);
    }
  }
  const layers = U.map((us) => us.flat());

  /* sizes, and the labels: beside a "beside" edge; under the box where an edge leaves ("start"); or,
     when several edges leave one box through one stem, just after the fork, beside each branch */
  for (const v of vs) {
    const t = boxText(v.n!, cfg.lc, cfg.sc);
    v.t = t;
    v.w = Math.max(84, t.w + padFor(v.n!));
    v.h = Math.max(46, t.h);
  }
  type Lab = { lines: string[]; mono: boolean; w: number; at: 'beside' | 'start' | 'fork' };
  const labs = new Map<string, Lab>();
  const besideGap = new Map<GV, number>();
  for (const e of a.edges) {
    const path = chains.get(edgeId(e))!;
    if (!e.label) continue;
    const c = codeText(e.label);
    const lines = wrap(c.text, e.beside ? 14 : 16);
    const lab: Lab = { lines, mono: c.mono, w: widest(lines, smCh(c.mono)), at: e.beside ? 'beside' : path[0].down.length > 1 ? 'fork' : 'start' };
    labs.set(edgeId(e), lab);
    if (lab.at === 'beside') besideGap.set(path[0], Math.max(cfg.gap, lab.w + 24));
    else if (lab.at === 'start') path[0].need = Math.max(path[0].need, lab.w + 14);
    else path[1].need = Math.max(path[1].need, lab.w + 13);
  }
  const sep = (l: GV, r: GV) => {
    const g = l.next === r ? (besideGap.get(l) ?? cfg.gap) : !l.n || !r.n ? 16 : cfg.gap;
    return Math.max(l.w / 2 + g + r.w / 2, l.need + 8 + Math.max(0, r.w / 2 - 12));
  };

  /* x: a box with one edge down to a box with one edge in stands straight above it (they form a block);
     blocks are pushed as far left as their neighbours allow ... */
  const above = new Map<GV, GV>();
  for (let k = 1; k < depth; k++) {
    let r = -1;
    for (const v of layers[k]) {
      const u = v.up[0];
      if (v.up.length !== 1 || u.down.length !== 1 || u.pos <= r) continue;
      above.set(v, u);
      r = u.pos;
    }
  }
  const root = (v: GV): GV => {
    while (above.has(v)) v = above.get(v)!;
    return v;
  };
  const members = new Map<GV, GV[]>();
  for (const v of all) members.set(root(v), [...(members.get(root(v)) || []), v]);
  const bx = new Map<GV, number>();
  const place = (r: GV): number => {
    if (bx.has(r)) return bx.get(r)!;
    let x = 0;
    for (const v of members.get(r)!) {
      x = Math.max(x, v.w / 2);
      const w = layers[v.L][v.pos - 1];
      if (w) x = Math.max(x, place(root(w)) + sep(w, v));
    }
    bx.set(r, x);
    return x;
  };
  for (const v of all) v.x = place(root(v));
  /* ... then a box with several edges down moves to the middle above them, and a box with several edges
     in to the middle below them, as far as its neighbours allow. Boxes joined by "beside" move together. */
  const gOf = new Map<GV, GV[]>();
  for (const r of members.keys()) gOf.set(r, members.get(r)!);
  for (const v of all)
    if (v.next) {
      const g1 = gOf.get(root(v))!,
        g2 = gOf.get(root(v.next))!;
      if (g1 !== g2) {
        const g = [...g1, ...g2];
        for (const r of gOf.keys()) if (gOf.get(r) === g1 || gOf.get(r) === g2) gOf.set(r, g);
      }
    }
  const groups = [...new Set(gOf.values())];
  const mid = (ws: GV[]) => (Math.min(...ws.map((w) => w.x)) + Math.max(...ws.map((w) => w.x))) / 2;
  const shift = (g: GV[]) => {
    const ds: number[] = [];
    for (const v of g)
      if (v.n) {
        if (v.down.length > 1) ds.push(mid(v.down) - v.x);
        if (v.up.length > 1) ds.push(mid(v.up) - v.x);
      }
    if (!ds.length) return;
    let d = sum(ds) / ds.length,
      lo = -Infinity,
      hi = Infinity;
    const inG = new Set(g);
    for (const v of g) {
      const l = layers[v.L][v.pos - 1],
        r = layers[v.L][v.pos + 1];
      if (l && !inG.has(l)) lo = Math.max(lo, l.x + sep(l, v) - v.x);
      if (r && !inG.has(r)) hi = Math.min(hi, r.x - sep(v, r) - v.x);
    }
    d = Math.max(Math.min(lo, 0), Math.min(Math.max(hi, 0), d));
    if (Math.abs(d) > 0.5) for (const v of g) v.x += d;
  };
  const lowest = (g: GV[]) => Math.max(...g.map((v) => v.L)),
    highest = (g: GV[]) => Math.min(...g.map((v) => v.L));
  const upward = [...groups].sort((p, q) => lowest(q) - lowest(p)),
    downward = [...groups].sort((p, q) => highest(p) - highest(q));
  for (let it = 0; it < 3; it++) {
    upward.forEach(shift);
    downward.forEach(shift);
  }
  const x0 = Math.min(...all.map((v) => v.x - v.w / 2));
  for (const v of all) v.x += PAD - x0;

  /* where each edge leaves and enters: several edges into one box spread over its top; several edges out
     of one box share one stem from its middle; a single edge goes straight down when the boxes overlap */
  const lo = (v: GV) => (v.n ? v.x - v.w / 2 + 12 : v.x),
    hi = (v: GV) => (v.n ? v.x + v.w / 2 - 12 : v.x);
  const within = (x: number, v: GV) => x >= lo(v) - 0.5 && x <= hi(v) + 0.5;
  type Sub = { u: GV; v: GV; sx: number; tx: number; track: number };
  const subs = new Map<string, Sub>();
  const sk = (u: GV, v: GV) => u.k + '>' + v.k;
  const inPort = new Map<string, number>();
  for (const v of all)
    if (v.n && v.up.length > 1)
      [...v.up].sort((p, q) => p.x - q.x).forEach((u, i, ups) => inPort.set(sk(u, v), v.x - v.w / 2 + (v.w * (i + 1)) / (ups.length + 1)));
  for (const u of all)
    for (const v of u.down) {
      let tx = inPort.get(sk(u, v)),
        sx: number;
      if (u.down.length > 1) (sx = u.x), (tx ??= within(u.x, v) ? u.x : v.x);
      else if (tx !== undefined) sx = within(tx, u) ? tx : u.x;
      else if (within(u.x, v)) sx = tx = u.x;
      else if (within(v.x, u)) sx = tx = v.x;
      else if (Math.max(lo(u), lo(v)) <= Math.min(hi(u), hi(v))) sx = tx = (Math.max(lo(u), lo(v)) + Math.min(hi(u), hi(v))) / 2;
      else (sx = u.x), (tx = v.x);
      subs.set(sk(u, v), { u, v, sx, tx, track: 0 });
    }
  /* an edge that bends runs sideways in the gap below its layer, on a track; edges from one stem share
     a track, others that would overlap get their own (the widest lowest) */
  const T: number[] = [];
  const stems = new Map<string, Sub[]>();
  for (const s of subs.values()) {
    const key = s.u.k + '@' + Math.round(s.sx);
    stems.set(key, [...(stems.get(key) || []), s]);
  }
  for (let k = 0; k < depth - 1; k++) {
    const gs = [...stems.values()]
      .filter((g) => g[0].u.L === k && g.some((s) => Math.abs(s.sx - s.tx) > 0.5))
      .map((g) => {
        const xs = g.flatMap((s) => [s.sx, s.tx]);
        return { g, a: Math.min(...xs), b: Math.max(...xs) };
      })
      .sort((p, q) => q.b - q.a - (p.b - p.a));
    const tracks: { a: number; b: number }[][] = [];
    for (const it of gs) {
      let t = tracks.findIndex((tr) => tr.every((o) => it.b + 8 < o.a || o.b + 8 < it.a));
      if (t < 0) t = tracks.push([]) - 1;
      tracks[t].push(it);
      for (const s of it.g) s.track = t;
    }
    T[k] = tracks.length;
  }
  /* y: each layer is a band as tall as its tallest box, boxes centred in it; each gap is tall enough for
     the labels under the boxes, the tracks, and the labels after the forks */
  const lines = (at: Lab['at'], k: number) =>
    Math.max(0, ...a.edges.map((e) => {
      const lab = labs.get(edgeId(e)),
        path = chains.get(edgeId(e))!;
      return lab && lab.at === at && path[0].L === k ? lab.lines.length : 0;
    }));
  const topZ: number[] = [],
    botZ: number[] = [],
    bandTop: number[] = [],
    bandH: number[] = [];
  let y = PAD;
  for (let k = 0; k < depth; k++) {
    bandTop[k] = y;
    bandH[k] = Math.max(...layers[k].filter((v) => v.n).map((v) => v.h));
    y += bandH[k];
    if (k < depth - 1) {
      topZ[k] = 12 + 13 * lines('start', k);
      botZ[k] = 12 + 13 * lines('fork', k);
      y += Math.max(36, topZ[k] + Math.max(0, T[k] - 1) * 12 + botZ[k]);
    }
  }
  const height = y + PAD;
  for (const v of all) {
    if (v.n) v.y = bandTop[v.L] + (bandH[v.L] - v.h) / 2;
    else (v.y = bandTop[v.L]), (v.h = bandH[v.L]);
  }
  const gapTop = (k: number) => bandTop[k] + bandH[k];
  const trackY = (s: Sub) => gapTop(s.u.L) + topZ[s.u.L] + (T[s.u.L] - 1 - s.track) * 12;

  const boxes: Box[] = vs.map((v) => ({
    id: v.id, x: v.x - v.w / 2, y: v.y, w: v.w, h: v.h, label: v.t!.label, mono: v.t!.mono, sub: v.t!.sub, subMono: v.t!.subMono,
    ...(v.n!.kind ? { kind: v.n!.kind } : {}),
  }));
  const arrows: Arrow[] = a.edges.map((e) => {
    const path = chains.get(edgeId(e))!,
      lab = labs.get(edgeId(e)),
      label = lab ? lab.lines : [],
      mono = !!lab?.mono,
      dashed = !!e.dashed;
    const [s, t] = path;
    if (e.beside) {
      const my = s.y + s.h / 2,
        x1 = s.x + s.w / 2 + 3,
        x2 = t.x - t.w / 2 - 3;
      return { id: edgeId(e), pts: [[x1, my], [x2, my]], label, mono, lx: (x1 + x2) / 2, ly: my - 7 - (label.length - 1) * 13, anchor: 'middle', dashed };
    }
    const pts: Pt[] = [];
    for (let k = 1; k < path.length; k++) {
      const u = path[k - 1],
        v = path[k],
        sb = subs.get(sk(u, v))!;
      pts.push([sb.sx, u.n ? u.y + u.h + 2 : u.y + u.h]);
      if (Math.abs(sb.sx - sb.tx) > 0.5) pts.push([sb.sx, trackY(sb)], [sb.tx, trackY(sb)]);
      if (v.n) pts.push([sb.tx, v.y - 3]);
      else pts.push([sb.tx, v.y]);
    }
    /* points in one straight line become one segment */
    const clean = pts.filter((p, k) => {
      const q = pts[k - 1],
        r = pts[k + 1];
      if (q && q[0] === p[0] && q[1] === p[1]) return false;
      return !(q && r && ((q[0] === p[0] && p[0] === r[0]) || (q[1] === p[1] && p[1] === r[1])));
    });
    const first = subs.get(sk(s, t))!;
    const fork = lab?.at === 'fork';
    return {
      id: edgeId(e), pts: clean, label, mono, dashed, anchor: 'start',
      lx: fork ? first.tx + 5 : first.sx + 6,
      ly: fork ? trackY(first) + 15 : gapTop(s.L) + 15,
    };
  });
  const right = Math.max(
    ...boxes.map((b) => b.x + b.w),
    ...arrows.map((r) => (r.anchor === 'start' ? r.lx + widest(r.label, smCh(r.mono)) : 0)),
  );
  return { w: right + PAD, h: height, kind: 'graph', boxes, arrows, lifelines: [] };
}

/* What step `i` shows: the active nodes and edges, those active in an earlier step ("seen", drawn a
   little stronger than the rest so the path so far stays visible), and the token */
export function stepState(a: Anim, i: number) {
  const s = a.steps[i];
  const on = new Set([...(s.nodes || []), ...(s.edges || [])]);
  if (s.token) on.add(s.token.edge);
  const seen = new Set<string>();
  a.steps.slice(0, i).forEach((p) => {
    [...(p.nodes || []), ...(p.edges || []), ...(p.token ? [p.token.edge] : [])].forEach((x) => seen.add(x));
  });
  return { on, seen, token: s.token || null };
}

/* ---------- browser part: the player ---------- */

export type AnimText = {
  prev: string;
  next: string;
  play: string;
  pause: string;
  restart: string;
  all: string;
  step: (a: number, b: number) => string;
};

const NS = 'http://www.w3.org/2000/svg';
const icon = (body: string) =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
/* Lucide rotate-ccw, chevron-left, chevron-right, play, pause */
const I_RESTART = icon('<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>');
const I_PREV = icon('<path d="m15 18-6-6 6-6"/>');
const I_NEXT = icon('<path d="m9 18 6-6-6-6"/>');
const I_PLAY = icon('<polygon points="6 3 20 12 6 21 6 3"/>');
const I_PAUSE = icon('<rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/>');

/* how long each step stays on screen while playing, and how long a token takes to cross its arrow */
const STEP_MS = 3800,
  TOKEN_MS = 950;
let uid = 0;

/* Builds the player inside `box` (a div.anim with the JSON in data-anim). `inline` renders a caption's
   inline markdown to safe HTML (lib/markdown.ts renderInline). Returns a cleanup. */
export function mountAnim(box: HTMLElement, t: AnimText, inline: (md: string) => string): () => void {
  let a: Anim;
  try {
    a = JSON.parse(box.dataset.anim || '');
    if (checkAnim(a).errors.length) throw new Error('bad anim');
  } catch {
    /* tests/anim.test.ts keeps broken blocks out of the content; if one slips through, show nothing */
    box.hidden = true;
    return () => {};
  }
  const doc = box.ownerDocument;
  const n = a.steps.length;
  const me = 'anim' + ++uid;
  const mq = matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => mq.matches;
  const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string) => {
    const e = doc.createElement(tag);
    if (cls) e.className = cls;
    return e;
  };
  const sv = (tag: string, attrs: Record<string, string | number>, parent?: Element) => {
    const e = doc.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
    parent?.append(e);
    return e;
  };
  /* `text`: a visible word beside the icon (hidden on a phone); the label is read aloud either way */
  const btn = (cls: string, svg: string, label: string, on: () => void, text?: string) => {
    const b = el('button', 'a-btn' + (cls ? ' ' + cls : ''));
    b.type = 'button';
    b.innerHTML = svg;
    if (text) {
      const s = el('span', 'a-word');
      s.textContent = text;
      s.setAttribute('aria-hidden', 'true');
      if (cls === 'a-next') b.prepend(s);
      else b.append(s);
    }
    b.setAttribute('aria-label', label);
    b.title = label;
    b.addEventListener('click', on);
    return b;
  };

  const fig = el('figure', 'a-fig');
  fig.setAttribute('aria-label', a.title);
  const stage = el('div', 'a-stage');
  const bar = el('div', 'a-bar');
  const cap = el('div', 'a-cap');
  cap.setAttribute('aria-live', 'polite');
  const num = el('span', 'a-num');
  num.setAttribute('aria-hidden', 'true');
  /* "Step 2 of 7." for screen readers, in front of the caption */
  const sr = el('span', 'a-sr');
  const capText = el('span', 'a-text');
  cap.append(num, sr, capText);
  const ctl = el('div', 'a-ctl');
  const restart = btn('', I_RESTART, t.restart, () => {
    go(0);
    if (!reduced()) play();
  });
  const prev = btn('a-prev', I_PREV, t.prev, () => {
    stop();
    go(i - 1);
  }, t.prev);
  const toggle = btn('a-play', I_PLAY, t.play, () => (timer ? stop() : play()));
  const next = btn('a-next', I_NEXT, t.next, () => {
    stop();
    go(i + 1);
  }, t.next);
  const count = el('span', 'a-count');
  count.setAttribute('aria-hidden', 'true');
  ctl.append(restart, prev, toggle, next, count);
  bar.append(cap, ctl);
  /* every step as a list: for screen readers and for reading them all at once */
  const all = el('details', 'a-all');
  const summary = el('summary', '');
  summary.textContent = t.all;
  const ol = el('ol', '');
  a.steps.forEach((s) => {
    const li = el('li', '');
    li.innerHTML = inline(s.text);
    ol.append(li);
  });
  all.append(summary, ol);
  fig.append(stage, bar, all);
  box.replaceChildren(fig);

  /* ----- drawing ----- */
  let svg: SVGSVGElement;
  let tok: SVGGElement;
  let scene: Scene;
  let drawnFor = -1;
  const draw = () => {
    const avail = Math.floor(stage.clientWidth || box.clientWidth || 720);
    if (Math.abs(avail - drawnFor) < 8) return false;
    drawnFor = avail;
    scene = layout(a, avail);
    const W = Math.ceil(scene.w),
      H = Math.ceil(scene.h);
    svg = sv('svg', {
      class: 'a-svg a-' + scene.kind,
      viewBox: `0 0 ${W} ${H}`,
      role: 'img',
      'aria-labelledby': me + 't',
      'aria-describedby': me + 'd',
    }) as SVGSVGElement;
    /* natural size when it fits; on a narrower screen it shrinks a little, then the stage scrolls sideways */
    svg.style.maxWidth = W + 'px';
    svg.style.minWidth = Math.min(W, Math.round(W * 0.85)) + 'px';
    sv('title', { id: me + 't' }, svg).textContent = a.title;
    sv('desc', { id: me + 'd' }, svg).textContent = a.nodes.map((x) => codeText(x.label).text).join(' → ');
    const defs = sv('defs', {}, svg);
    for (const k of ['', 'on']) {
      const m = sv('marker', { id: me + 'm' + k, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' }, defs);
      sv('path', { d: 'M0 0L10 5L0 10z', class: 'a-head' + (k ? ' on' : '') }, m);
    }
    const lines = (parent: Element, x: number, y: number, ls: string[], cls: string, anchor: string, lh: number) => {
      const tx = sv('text', { class: cls, x, y, 'text-anchor': anchor }, parent);
      ls.forEach((s, k) => {
        sv('tspan', { x, dy: k ? lh : 0 }, tx).textContent = s;
      });
    };
    if (scene.frame) {
      const f = scene.frame;
      sv('rect', { class: 'a-frame', x: f.x, y: f.y, width: f.w, height: f.h, rx: 14 }, svg);
      lines(svg, f.lx, f.ly, f.label, 'a-frame-label', 'start', LH_FR);
    }
    for (const l of scene.lifelines) sv('line', { class: 'a-life', x1: l.x, y1: l.y1, x2: l.x, y2: l.y2 }, svg);
    for (const r of scene.arrows) {
      const g = sv('g', { class: 'a-edge' + (r.dashed ? ' dashed' : '') + (r.note ? ' note' : ''), 'data-id': r.id }, svg);
      if (r.note) {
        sv('rect', { class: 'a-note', x: r.note.x, y: r.note.y, width: r.note.w, height: r.note.h, rx: 8 }, g);
        lines(g, r.lx, r.ly, r.label, 'a-elabel' + (r.mono ? ' a-mono' : ''), 'middle', LH_SM);
      } else {
        sv('path', { class: 'a-line', d: 'M' + r.pts.map((p) => p.join(' ')).join('L'), 'marker-end': `url(#${me}m)` }, g);
        if (r.label.length) lines(g, r.lx, r.ly, r.label, 'a-elabel' + (r.mono ? ' a-mono' : ''), r.anchor, 13);
      }
    }
    for (const b of scene.boxes) {
      const g = sv('g', { class: 'a-node', 'data-id': b.id }, svg);
      /* a question is a hexagon (its pointed ends leave room for the text, unlike a diamond); an outcome a pill */
      if (b.kind === 'decision') {
        const [x1, x2, y2] = [b.x + b.w, b.x + b.w - 12, b.y + b.h];
        sv('polygon', { points: `${b.x + 12},${b.y} ${x2},${b.y} ${x1},${b.y + b.h / 2} ${x2},${y2} ${b.x + 12},${y2} ${b.x},${b.y + b.h / 2}` }, g);
      } else sv('rect', { x: b.x, y: b.y, width: b.w, height: b.h, rx: b.kind === 'end' ? Math.min(b.h / 2, 22) : 10 }, g);
      const tl = b.label.length * LH + b.sub.length * LH_SM;
      let y = b.y + (b.h - tl) / 2 + 13;
      lines(g, b.x + b.w / 2, y, b.label, 'a-label' + (b.mono ? ' a-mono' : ''), 'middle', LH);
      y += b.label.length * LH + 1;
      if (b.sub.length) lines(g, b.x + b.w / 2, y, b.sub, 'a-sub' + (b.subMono ? ' a-mono' : ''), 'middle', LH_SM);
    }
    tok = sv('g', { class: 'a-tok', 'aria-hidden': 'true' }, svg) as SVGGElement;
    sv('rect', { y: -11, height: 22, rx: 11 }, tok);
    sv('text', { x: 0, y: 4, 'text-anchor': 'middle' }, tok);
    stage.replaceChildren(svg);
    return true;
  };

  /* ----- steps ----- */
  let i = 0;
  let timer: ReturnType<typeof setTimeout> | null = null;
  let moving: Animation | null = null;
  const show = (animate: boolean) => {
    const st = stepState(a, i);
    svg.querySelectorAll<SVGGElement>('.a-node, .a-edge').forEach((g) => {
      const id = g.dataset.id!;
      g.classList.toggle('on', st.on.has(id));
      g.classList.toggle('seen', !st.on.has(id) && st.seen.has(id));
      const line = g.querySelector('.a-line');
      if (!line) return;
      /* a token going back along its arrow turns the arrow head around for that step */
      const back = st.token?.edge === id && st.token.back === true;
      const head = `url(#${me}m${st.on.has(id) ? 'on' : ''})`;
      line.setAttribute(back ? 'marker-start' : 'marker-end', head);
      line.removeAttribute(back ? 'marker-end' : 'marker-start');
    });
    moving?.cancel();
    moving = null;
    const arrow = st.token && scene.arrows.find((r) => r.id === st.token!.edge);
    if (!st.token || !arrow) {
      tok.style.display = 'none';
    } else {
      tok.style.display = '';
      const label = tok.querySelector('text')!,
        pill = tok.querySelector('rect')!;
      label.textContent = st.token.label;
      const pw = st.token.label.length * CH_MONO + 18;
      pill.setAttribute('x', String(-pw / 2));
      pill.setAttribute('width', String(pw));
      const pts = partial(st.token.back ? [...arrow.pts].reverse() : arrow.pts, 0.8);
      const at = (p: Pt) => `translate(${p[0]}px, ${p[1]}px)`;
      if (!animate || reduced() || typeof tok.animate !== 'function') {
        /* no movement: the token waits in the middle of its arrow (at the end after a resize) */
        tok.style.transform = at(reduced() ? pointAt(pts, 0.6) : pts[pts.length - 1]);
      } else {
        const len = pts.slice(1).map((p, k) => Math.hypot(p[0] - pts[k][0], p[1] - pts[k][1]));
        const total = len.reduce((s, x) => s + x, 0) || 1;
        let run = 0;
        const frames = pts.map((p, k) => {
          if (k) run += len[k - 1];
          return { transform: at(p), offset: run / total };
        });
        tok.style.transform = at(pts[pts.length - 1]);
        moving = tok.animate(frames, { duration: TOKEN_MS, easing: 'ease-in-out' });
      }
    }
    num.textContent = String(i + 1);
    sr.textContent = t.step(i + 1, n) + '. ';
    capText.innerHTML = inline(a.steps[i].text);
    count.textContent = `${i + 1} / ${n}`;
    prev.disabled = i === 0;
    next.disabled = i === n - 1;
    ol.querySelectorAll('li').forEach((li, k) => li.classList.toggle('on', k === i));
    /* the first or last step disables a button; keyboard focus moves to the other one instead of getting lost */
    if (doc.activeElement === prev && prev.disabled) next.focus();
    if (doc.activeElement === next && next.disabled) prev.focus();
  };
  const go = (to: number) => {
    i = Math.max(0, Math.min(n - 1, to));
    show(true);
  };

  /* ----- playing ----- */
  const setToggle = () => {
    toggle.innerHTML = timer ? I_PAUSE : I_PLAY;
    toggle.setAttribute('aria-label', timer ? t.pause : t.play);
    toggle.title = timer ? t.pause : t.play;
    toggle.setAttribute('aria-pressed', String(!!timer));
    /* a caption that changes by itself is not read aloud on every change; the list has them all */
    cap.setAttribute('aria-live', timer ? 'off' : 'polite');
    /* no autoplay with reduced motion: the steps still work with the buttons */
    toggle.hidden = reduced() || n < 2;
  };
  const tick = () => {
    if (i >= n - 1) return stop();
    go(i + 1);
    timer = setTimeout(tick, STEP_MS);
  };
  const play = () => {
    if (reduced() || n < 2) return;
    if (timer) clearTimeout(timer);
    if (i >= n - 1) go(0);
    timer = setTimeout(tick, STEP_MS);
    setToggle();
  };
  const stop = () => {
    if (timer) clearTimeout(timer);
    timer = null;
    setToggle();
  };

  draw();
  show(false);
  setToggle();

  /* plays once by itself the first time it is well on screen (not with reduced motion), pauses when it
     scrolls away while playing, and goes on when it comes back */
  let started = false,
    awayPaused = false;
  const io = new IntersectionObserver(
    ([e]) => {
      if (e.isIntersecting) {
        if (!started) {
          started = true;
          show(true);
          play();
        } else if (awayPaused) {
          awayPaused = false;
          play();
        }
      } else if (timer) {
        stop();
        awayPaused = true;
      }
    },
    { threshold: 0.4 },
  );
  io.observe(stage);
  /* a manual step or Pause cancels the automatic start */
  ctl.addEventListener('click', () => {
    started = true;
    awayPaused = false;
  });

  /* keys while focus is inside: ← → step, Home/End first/last. preventDefault keeps a slide deck from
     also changing slide (it ignores keys that were already handled) */
  const onKey = (e: KeyboardEvent) => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    const to = e.key === 'ArrowLeft' ? i - 1 : e.key === 'ArrowRight' ? i + 1 : e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : null;
    if (to === null || (e.target as HTMLElement).closest('summary, ol')) return;
    e.preventDefault();
    started = true;
    awayPaused = false;
    stop();
    go(to);
  };
  fig.addEventListener('keydown', onKey);

  /* a wider or narrower page can change the layout (a row of boxes becomes a column) */
  let raf = 0;
  const ro = new ResizeObserver(() => {
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => {
      if (draw()) show(false);
    });
  });
  ro.observe(stage);
  const onMotion = () => {
    if (mq.matches) stop();
    setToggle();
    show(false);
  };
  mq.addEventListener('change', onMotion);

  return () => {
    stop();
    moving?.cancel();
    io.disconnect();
    ro.disconnect();
    cancelAnimationFrame(raf);
    mq.removeEventListener('change', onMotion);
    fig.removeEventListener('keydown', onKey);
  };
}
