/* "Ask the docs": a local keyword search over every section of every chapter. No AI, no network calls. */
import type { Lang } from './i18n.ts';
import { colTitle, norm, pgTitle, type Col, type Page, type Section } from './docs.ts';
import { dropGuide } from './guide.ts';
import { animToText } from './anim.ts';

export type AskCtx = { lang: Lang; pages: Page[]; cols: Col[] };
export type Hit = { p: Page; s: Section; sc: number; strong: boolean };

const STOP = new Set(
  'yang dan di ke dari untuk dengan apa apakah bagaimana gimana cara itu ini atau adalah juga bisa kalau jika saya aku kamu mau ingin tidak ga gak nggak harus perlu pakai buat sama ada beda bedanya perbedaan berbeda membedakan perbandingan bandingkan dibandingkan kapan kenapa mengapa sih dong ya tolong jelaskan maksud maksudnya contoh contohnya agar supaya kok nih deh dapat darimana mana sudah udah belum lagi aja saja langsung kita kami dia mereka sebenarnya biasanya enggak tak baik bagus benar lebih paling seperti begitu tersebut dalam pada oleh saat ketika sebuah suatu hal bikin dipakai digunakan menggunakan memakai versus vs kurang paham ngerti mengerti bingung tahu tau jelas the a an is are of to in on for with how what why when which do does can i my me use using should need difference between and or it this that explain example we you your was were be if from by at as about there would could whats'.split(
    ' ',
  ),
);
/* Indonesian -nya suffix: ttlnya -> ttl, librarynya -> library */
const NYA = (w: string) => (w.length > 5 && w.endsWith('nya') ? w.slice(0, -3) : w);
/* words joined by - or / stay together as a phrase: go-redis/cache, retry-after, allkeys-lru */
const qcomp = (q: string) =>
  [...new Set(q.toLowerCase().match(/[a-z0-9_]+(?:[-/][a-z0-9_]+)+/g) || [])].filter((c) => c.length > 4);
/* "with" is a stop word, except when it means the SQL keyword (WITH = CTE): in an Indonesian question
   ("perbedaan view dan with"), written in capitals or backticks, or as the last word ("view vs with") */
const sqlWith = (q: string, lang: Lang) =>
  lang === 'id' || /\bWITH\b|`with`/.test(q) || /\bwith\s*[?.!]*\s*$/i.test(q);
const SYMW = new Set('go golang simbol tanda arti artinya symbol symbols sign signs mean means meaning'.split(' '));

export function qterms(q: string, lang: Lang): string[] {
  const lo = q.toLowerCase();
  const ts = [...new Set((lo.match(/[a-z0-9_][a-z0-9_.]*/g) || []).map((w) => NYA(w.replace(/\.+$/, ''))))].filter(
    (w) => w.length > 1 && (!STOP.has(w) || (w === 'with' && sqlWith(q, lang)) || (w === 'on' && /\bdistinct\s+on\b/.test(lo))),
  );
  /* & and * are dropped by the tokenizer; read &x, *p, or a bare & / * with no other keywords as "pointer" */
  const ptr =
    /(^|[\s(,])[&*][a-z_]/.test(lo) ||
    (/(^|\s)[&*]+(\s|$|\?)/.test(lo) && !/\bselect\b|\bcount\b/.test(lo) && ts.every((w) => SYMW.has(w)));
  /* WITH as the SQL keyword is a CTE: search for that name too */
  if (ts.includes('with') && !ts.includes('cte')) ts.push('cte');
  if (!ptr) return ts;
  const rest = ts.filter((w) => !SYMW.has(w) && w !== 'pointer');
  if (/\b(arti|artinya|mean|means|meaning)\b/.test(lo)) rest.push(lang === 'en' ? 'mean' : 'arti');
  return [...rest, 'pointer'];
}

/* Splits a chapter at its ## and ### headings (code fences ignored). */
export function sections(p: Page, lang: Lang): Section[] {
  if (p._secLang === lang && p._secs) return p._secs;
  const out: Section[] = [];
  let cur: Section = { h: '', lvl: 1, lines: [], body: '', lo: '', hl: '' };
  let fence = false;
  /* an animated diagram counts as its title and steps, never its JSON */
  for (const line of animToText(dropGuide(p.md || '')).split('\n')) {
    if (/^\s*```/.test(line)) fence = !fence;
    /* the <div class="versions"> wrapper of cheat-sheet cards is layout, not text */
    if (!fence && /^<\/?div[^>]*>$/.test(line)) continue;
    const m = !fence && /^(#{2,3})\s+(.+)$/.exec(line);
    if (m) {
      if (cur.lines.join('').trim()) out.push(cur);
      cur = { h: norm(m[2]), hRaw: m[2], lvl: m[1].length, lines: [], body: '', lo: '', hl: '' };
      continue;
    }
    cur.lines.push(line);
  }
  if (cur.lines.join('').trim()) out.push(cur);
  out.forEach((s) => {
    s.body = s.lines.join('\n').trim();
    s.lo = s.body.toLowerCase();
    s.hl = s.h.toLowerCase();
  });
  p._secs = out;
  p._secLang = lang;
  return out;
}

type Index = { lang: Lang; pages: Page[]; n: number; secs: { p: Page; s: Section; len: number }[]; avg: number; df: Map<string, number> };
let IDX: Index | null = null;

function buildIdx({ lang, pages }: AskCtx): Index {
  if (IDX && IDX.lang === lang && IDX.pages === pages && IDX.n === pages.length) return IDX;
  const secs: Index['secs'] = [];
  for (const p of pages) {
    if (!p.md) continue;
    for (const s of sections(p, lang)) {
      /* a stub that only points to the same material in another chapter ("Sama dengan MySQL. Baca di ...") is not an answer */
      if (/^(sama dengan mysql|same as in mysql)\./.test(s.lo)) continue;
      secs.push({ p, s, len: s.lo.length + 1 });
    }
  }
  IDX = { lang, pages, n: pages.length, secs, avg: secs.reduce((a, x) => a + x.len, 0) / (secs.length || 1), df: new Map() };
  return IDX;
}

function idf(I: Index, w: string) {
  if (!I.df.has(w)) {
    let n = 0;
    for (const x of I.secs) if (x.s.lo.includes(w) || x.s.hl.includes(w)) n++;
    I.df.set(w, n);
  }
  const n = I.df.get(w)!,
    N = I.secs.length;
  return Math.log(1 + (N - n + 0.5) / (n + 0.5));
}

export function retrieve(q: string, ctx: AskCtx, here: { c?: string | null; p?: string | null } = {}): Hit[] {
  const { lang, cols } = ctx;
  const ts = qterms(q, lang);
  if (!ts.length) return [];
  const I = buildIdx(ctx);
  const colWords = (w: string) =>
    cols.filter((c) =>
      colTitle(c, lang)
        .toLowerCase()
        .replace(/^golang\s+/, '')
        .split(/[\s&]+/)
        .some((x) => x === w || (w.length >= 4 && x.startsWith(w))),
    );
  const colTs = ts.filter((w) => colWords(w).length),
    rest = ts.filter((w) => !colWords(w).length);
  const terms = rest.length ? rest : ts,
    boost = new Set(rest.length ? colTs.flatMap(colWords) : []);
  /* only a topic name was asked ("apa itu JWT", "rate limit"): answer from that topic, first chapter first */
  const intro = !rest.length && colTs.length ? new Set(colTs.flatMap(colWords)) : null;
  const raw = intro ? [...new Set(q.toLowerCase().match(/[a-z]{2,}/g) || [])].filter((w) => !colTs.includes(w)) : [];
  const comps = qcomp(q);
  const totW = terms.reduce((a, w) => a + idf(I, w), 0) || 1;
  const phr: [string, number][] = [];
  for (let i = 0; i + 1 < terms.length; i++)
    phr.push([terms[i] + ' ' + terms[i + 1], (idf(I, terms[i]) + idf(I, terms[i + 1])) / 2]);
  for (const c of comps) phr.push([c, c.split(/[-/]/).reduce((a, w) => a + (terms.includes(w) ? idf(I, w) : 0), 0) || 1]);
  const res: Hit[] = [];
  for (const x of I.secs) {
    const { p, s } = x;
    if (intro && !intro.has(p.col)) continue;
    const pt = (pgTitle(p, lang) + (intro ? ' ' + colTitle(p.col, lang) : '')).toLowerCase(),
      hl = s.hl || pt;
    let sc = 0,
      hit = 0,
      hitW = 0,
      inHead = false,
      rich = true;
    for (const w of terms) {
      const tf = s.lo.split(w).length - 1,
        inH = hl.includes(w),
        inP = pt.includes(w);
      if (tf < 2) rich = false;
      if (!tf && !inH && !inP) continue;
      const W = idf(I, w);
      hit++;
      hitW += W;
      if (inH) inHead = true;
      /* a heading that starts with the term ("RETURNING: ...") is about it, not just mentioning it */
      const lead = inH && hl.replace(/^\d+\.\s*/, '').startsWith(w);
      sc += W * ((tf * 2.2) / (tf + 1.2 * (0.25 + (0.75 * x.len) / I.avg))) + (inH ? W * 2 : 0) + (lead ? W : 0) + (inP ? W : 0);
    }
    if (!hit) continue;
    for (const [ph, W] of phr) {
      if (hl.includes(ph)) sc += W * 4;
      else if (pt.includes(ph)) sc += W * 2;
      sc += Math.min(s.lo.split(ph).length - 1, 3) * W * 0.6;
    }
    const covW = hitW / totW;
    sc *= covW * covW;
    if (boost.size) sc *= boost.has(p.col) ? 2 : 0.5;
    /* cheat sheets and syntax summaries only list syntax; the chapter that explains it is the better answer */
    if (/cheat-sheet|^ringkasan-|-ringkasan$/.test(p.id)) sc *= 0.7;
    /* tips pages pack MySQL + PostgreSQL + GORM into one section, so they match many words; the concept chapter wins ties */
    if (p.col.id === 'tips-sql') sc *= 0.85;
    if (intro) {
      /* "kapan pakai pointer" -> the chapter whose title has those words; otherwise the first chapter */
      const tw = pgTitle(p, lang).toLowerCase().split(/[^a-z0-9]+/),
        k = raw.filter((w) => tw.includes(w)).length;
      sc *= (p.n === 1 ? 3 : 1) * (1 + 1.5 * k);
    }
    /* an exact name like go-redis/cache or Retry-After in the title or heading */
    if (comps.some((c) => hl.includes(c) || pt.includes(c))) sc *= 1.8;
    /* a follow-up question is usually about the page being read */
    if (here.c === p.col.id) sc *= here.p === p.id ? 1.6 : 1.2;
    res.push({ p, s, sc, strong: hit === terms.length && (inHead || rich) });
  }
  return res.sort((a, b) => b.sc - a.sc);
}

/* Up to 4 more sections, at most 2 per chapter, that score within reach of the best one */
export function others(all: Hit[]): Hit[] {
  const best = all[0];
  const seen = new Map<Page, number>([[best.p, 1]]),
    more: Hit[] = [];
  for (const r of all.slice(1)) {
    if (more.length >= 4) break;
    if (r.sc < best.sc * 0.15) break;
    const k = seen.get(r.p) || 0;
    if (k >= 2) continue;
    seen.set(r.p, k + 1);
    more.push(r);
  }
  return more;
}

/* Cuts a long section at a paragraph break, closing an open code fence. */
export function clip(body: string, max: number) {
  if (body.length <= max) return { md: body, cut: false };
  const blocks = body.split(/\n{2,}/);
  let out = '',
    fence = 0;
  for (const b of blocks) {
    if (out && out.length + b.length > max && !(fence % 2)) break;
    out += (out ? '\n\n' : '') + b;
    fence += (b.match(/^\s*```/gm) || []).length;
  }
  if (fence % 2) out += '\n```';
  return { md: out, cut: out.length < body.length };
}

export const secTitle = (r: Hit, lang: Lang) => (r.s.h ? (r.s.hRaw || '').replace(/\*\*|`/g, '') : pgTitle(r.p, lang));
