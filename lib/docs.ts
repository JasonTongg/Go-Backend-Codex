/* Docs data: the manifest, the chapters, and small helpers shared by every view. */
import type { CSSProperties } from 'react';
import { T, type Lang } from './i18n.ts';
import { dropGuide } from './guide.ts';
import { animToText } from './anim.ts';

/* file_gin / file_en_gin: the same chapter with Gin instead of Fiber, for pages with web code */
/* `slides`: shown one slide per `## ` heading (lib/slides.ts, components/SlideDeck.tsx) instead of one long page */
export type ManifestPage = { id: string; title: string; file: string; file_en?: string; file_gin?: string; file_en_gin?: string; slides?: boolean };

/* The web framework the examples use. Chapters without web code have one version for both. */
export type Fw = 'fiber' | 'gin';
export const hasGin = (p: ManifestPage) => !!p.file_gin;
/* The collections and pages listed for the chosen framework (home, menus, search, ask) */
export const forFw = (cols: Col[], pages: Page[], fw: Fw) => ({
  cols: cols.filter((c) => !c.fw || c.fw === fw),
  pages: pages.filter((p) => !p.col.fw || p.col.fw === fw),
});

export type ManifestCol = {
  id: string;
  title: string;
  lang?: string;
  color?: string;
  colorInk?: string;
  /* colorDk: text colour on a dark background when the fill is too dark for it (defaults to color) */
  colorDk?: string;
  /* the collection's colours in Gin mode: Gin has its own deeper palette (see paint) */
  colorGin?: string;
  colorInkGin?: string;
  colorDkGin?: string;
  icon?: string;
  /* 'project': an example project shown as a read-only code editor; each page is one file, its title the path */
  kind?: 'project';
  /* the project's folder name shown at the top of the file list */
  root?: string;
  /* project only: hover docs for its code, one file per language: {lang} is replaced (see Symbols in lib/project.ts) */
  symbols?: string;
  summary?: string;
  short?: string;
  en?: { title?: string; short?: string; summary?: string; titles?: Record<string, string>; navTitle?: string };
  /* shown inside another collection (its id) in the sidebar, the home page and its overview, after that
     collection's own chapters, instead of on its own; navTitle is its shorter name there */
  parent?: string;
  navTitle?: string;
  /* shown only with this web framework selected (Fiber/Gin switch); alt = the collection that takes its
     place with the other framework, opened instead when the reader switches */
  fw?: Fw;
  alt?: string;
  /* learning stage for the sidebar and home groups (s1, s2, …; labels in LANGS); falls back to lang */
  group?: string;
  pages: ManifestPage[];
};

/* tone = [fill, text on light, text on dark (defaults to the fill)] for the current framework;
   tones holds the Fiber and Gin ones, paint() switches */
export type Tone = [string, string, string?];
export type Col = ManifestCol & { style: CSSProperties; tone: Tone; tones: Record<Fw, Tone> };

export type Section = {
  h: string;
  hRaw?: string;
  lvl: number;
  lines: string[];
  body: string;
  lo: string;
  hl: string;
};

export type Page = ManifestPage & {
  col: Col;
  n: number;
  md: string | null;
  fallback: boolean;
  text: string;
  heads: string[];
  /* section cache for the ask engine */
  _secs?: Section[];
  _secLang?: Lang;
};

const PALETTE: [string, string][] = [
  ['#7fe0b5', '#138a5c'], ['#bfa2ff', '#7a4fd6'], ['#ffb877', '#c06a10'],
  ['#ffd966', '#a07800'], ['#ff9ccf', '#c2397f'], ['#7fd3ee', '#0b7f9e'],
];
const COLORS: Record<string, [string, string]> = { redis: ['#ff9b8f', '#d23c30'], gorm: ['#93b0ff', '#2f5fe0'] };

const toneStyle = ([pc, ink, dk]: Tone) =>
  ({ '--acc': pc, '--acc-ink': `light-dark(${ink},${dk || pc})` }) as CSSProperties;

/* Each collection keeps its own tab colour; --acc and --acc-ink drive the CSS.
   Fiber and Gin each have a palette: a collection without Gin colours keeps its Fiber ones. */
export function buildDocs(collections: ManifestCol[], fw: Fw = 'fiber'): { cols: Col[]; pages: Page[] } {
  let k = 0;
  const cols: Col[] = collections.map((c) => {
    const fiber: Tone = c.color
      ? [c.color, c.colorInk || c.color, c.colorDk]
      : COLORS[c.id] || PALETTE[k++ % PALETTE.length];
    const gin: Tone = c.colorGin ? [c.colorGin, c.colorInkGin || c.colorGin, c.colorDkGin] : fiber;
    const tones = { fiber, gin };
    return { ...c, tones, tone: tones[fw], style: toneStyle(tones[fw]) };
  });
  const pages: Page[] = [];
  cols.forEach((c) =>
    c.pages.forEach((p, i) =>
      pages.push({ ...p, col: c, n: i + 1, md: null, fallback: false, text: '', heads: [] }),
    ),
  );
  return { cols, pages };
}

/* Switches every collection to the framework's palette. In place, because pages point at their
   collection object; the caller re-renders (setFw). */
export function paint(cols: Col[], fw: Fw) {
  for (const c of cols) {
    c.tone = c.tones[fw];
    c.style = toneStyle(c.tone);
  }
}

export const colTitle = (c: Col, lang: Lang) => (lang === 'en' && c.en?.title) || c.title;
export const colShort = (c: Col, lang: Lang) =>
  (lang === 'en' && (c.en?.short || c.en?.summary)) || c.short || c.summary || '';
export const pgTitle = (p: Page, lang: Lang) => (lang === 'en' && p.col.en?.titles?.[p.id]) || p.title;
const pgFile = (p: Page, lang: Lang, fw: Fw = 'fiber') =>
  fw === 'gin' && p.file_gin
    ? lang === 'en' && p.file_en_gin
      ? p.file_en_gin
      : p.file_gin
    : lang === 'en' && p.file_en
      ? p.file_en
      : p.file;

/* Routes live in the hash as plain names: #caching, #caching--pengantar */
export const href = (c: string, p?: string) => '#' + c + (p ? '--' + p : '');
/* Pages that were renamed: old links and bookmarks still open the new page.
   The value is the new page id in the same collection, or `collection--page` for a page that moved.
   Remove an entry as soon as a real page takes the old id again (tests/split.test.ts checks this),
   otherwise the alias hides that page. */
export const RENAMED: Record<string, string> = {
  'postgresql--mysql-vs-cheat-sheet': 'mysql-vs-ringkasan',
  'gin--dari-nol': 'dari-nol--slides',
  'booking-project--internal-migrations-00012-add-user-role-sql': 'internal-migrations-00013-add-user-role-sql',
};
export function parseHash(hash: string): { c: string | null; p: string | null } {
  const h = decodeURIComponent(hash.replace(/^#/, ''));
  let c: string | null, p: string | null;
  if (h.startsWith('/')) {
    const [a, b] = h.slice(1).split('/');
    c = a || null;
    p = b || null;
  } else {
    const i = h.indexOf('--');
    c = i < 0 ? h || null : h.slice(0, i);
    p = i < 0 ? null : h.slice(i + 2);
  }
  const to = c && p ? RENAMED[c + '--' + p] : undefined;
  if (!to) return { c, p };
  const j = to.indexOf('--');
  return j < 0 ? { c, p: to } : { c: to.slice(0, j), p: to.slice(j + 2) };
}

/* Split view keeps two routes in the hash, left and right: #mysql--select|postgresql--select.
   Either side may be empty (= home). r is null when the view is not split. */
export function splitHash(hash: string): { l: string; r: string | null } {
  const h = decodeURIComponent(hash.replace(/^#/, ''));
  const i = h.indexOf('|');
  return i < 0 ? { l: h, r: null } : { l: h.slice(0, i), r: h.slice(i + 1) };
}
export const joinHash = (l: string, r: string | null) => '#' + l + (r === null ? '' : '|' + r);

/* Opens a route. Codex replaces this so that, in split view, it opens in the active panel. */
export let navigate = (target: string) => {
  location.hash = target;
};
export const setNavigate = (fn: (target: string) => void) => {
  navigate = fn;
};

const LANGS: Record<string, string | { id: string; en: string }> = {
  go: 'Go', golang: 'Go', js: 'JavaScript', javascript: 'JavaScript', ts: 'TypeScript', typescript: 'TypeScript',
  node: 'Node.js', nodejs: 'Node.js', py: 'Python', python: 'Python', java: 'Java', kotlin: 'Kotlin', rust: 'Rust',
  php: 'PHP', csharp: 'C#', dotnet: '.NET', ruby: 'Ruby', sql: 'SQL', db: 'Database', devops: 'DevOps', general: '',
  konsep: { id: 'Konsep Backend', en: 'Backend Concepts' },
  concept: { id: 'Konsep Backend', en: 'Backend Concepts' },
  project: { id: 'Contoh Project', en: 'Example Projects' },
  /* learning stages, in the order they should be studied */
  s1: { id: '1 · Dasar Go', en: '1 · Go Basics' },
  s2: { id: '2 · Membangun API', en: '2 · Building an API' },
  s3: { id: '3 · Database', en: '3 · Databases' },
  s4: { id: '4 · Config & Redis', en: '4 · Config & Redis' },
  s5: { id: '5 · Konsep Backend', en: '5 · Backend Concepts' },
  s6: { id: '6 · Dependency Injection', en: '6 · Dependency Injection' },
  s7: { id: '7 · Contoh Project', en: '7 · Example Project' },
};
function langName(l: string, lang: Lang) {
  const v = LANGS[l];
  if (v && typeof v === 'object') return v[lang] || v.id;
  return v || (l ? l.charAt(0).toUpperCase() + l.slice(1) : '') || T[lang].general;
}

/* Sidebar and home groups: the learning stages (group), or the kind (lang) for a collection without one */
/* collections listed inside another one (parent), and the ones listed on their own */
export const kids = (cols: Col[], id: string) => cols.filter((c) => c.parent === id);
export const topLevel = (cols: Col[]) => cols.filter((c) => !c.parent || !cols.some((p) => p.id === c.parent));
export const navTitle = (c: Col, lang: Lang) => (lang === 'en' ? c.en?.navTitle : c.navTitle) || colTitle(c, lang);

export function groups(cols: Col[], lang: Lang) {
  const m = new Map<string, Col[]>();
  cols.forEach((c) => {
    const k = (c.group || c.lang || 'general').toLowerCase();
    if (!m.has(k)) m.set(k, []);
    m.get(k)!.push(c);
  });
  return [...m].map(([k, cs]) => ({ key: k, name: langName(k, lang), cols: cs }));
}

export const initial = (c: Col, lang: Lang) =>
  (c.icon || colTitle(c, lang).replace(/^(golang|go|node\.?js|python|java|rust|php)\s+/i, '').slice(0, 1)).toUpperCase();

export const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export function plain(md: string) {
  return animToText(dropGuide(md))
    .replace(/```[a-z]*\n?/g, '')
    .replace(/^<\/?div[^>]*>$/gm, '')
    .replace(/[#*_`>|]/g, ' ')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/-{3,}/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export const norm = (s: string) =>
  String(s).toLowerCase().replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`]/g, '').replace(/\s+/g, ' ').trim();

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

/* fetch, retried with a growing pause (0.3 s, 0.9 s, 2.7 s) on network errors, 429 and 5xx, which are
   usually brief hiccups of the host. Other answers (200, 404, ...) come back as they are. */
async function fetchRetry(url: string, tries = 4): Promise<Response> {
  let last: unknown = new Error('no attempt');
  for (let i = 0; i < tries; i++) {
    if (i) await wait(300 * 3 ** (i - 1));
    try {
      const r = await fetch(url);
      if (r.ok || (r.status < 500 && r.status !== 429)) return r;
      last = new Error(url + ': ' + r.status);
    } catch (e) {
      last = e;
    }
  }
  throw last;
}

/* A JSON file under content/, loaded once and shared. Throws when it cannot be loaded. */
export async function loadJson<T>(f: string): Promise<T> {
  const t = await getText(f);
  if (t == null) throw new Error(f + ': 404');
  return JSON.parse(t) as T;
}

/* The collection list. Throws when it cannot be loaded even after retrying. */
export async function loadManifest(): Promise<{ collections: ManifestCol[] }> {
  const r = await fetchRetry('manifest.json');
  if (!r.ok) throw new Error('manifest.json: ' + r.status);
  return r.json();
}

/* A file's text, or null when the file does not exist (404). Throws when it could not be loaded. */
async function fetchText(f: string): Promise<string | null> {
  const r = await fetchRetry(f);
  if (r.ok) return r.text();
  if (r.status === 404) return null;
  throw new Error(f + ': ' + r.status);
}

/* One request per file, shared: the open chapter and the background load can ask for the same file
   at the same time without fetching it twice. A failed load is forgotten, so the next ask retries it. */
const texts = new Map<string, Promise<string | null>>();
function getText(f: string) {
  let t = texts.get(f);
  if (!t) {
    t = fetchText(f);
    t.catch(() => texts.delete(f));
    texts.set(f, t);
  }
  return t;
}

/* One chapter's markdown in a language and framework. A Gin copy that is missing falls back to the
   Fiber chapter; an English page that is missing falls back to Indonesian.
   Throws when the chapter could not be loaded (the caller offers a retry). */
export async function pageText(p: Page, lang: Lang, fw: Fw = 'fiber'): Promise<{ md: string; fallback: boolean }> {
  const f = pgFile(p, lang, fw);
  const md = await getText(f);
  if (md != null) return { md, fallback: false };
  if (fw === 'gin' && p.file_gin) return pageText(p, lang, 'fiber');
  if (f === p.file) return { md: '', fallback: false };
  return { md: (await getText(p.file)) ?? '', fallback: true };
}

/* content/all.<lang>.json (made by scripts/bundle.mjs) holds every chapter of a language in one file.
   Not used in development, where the chapter files can be newer than the bundle. */
async function loadBundle(lang: Lang) {
  if (process.env.NODE_ENV === 'development') return;
  try {
    const r = await fetchRetry(`content/all.${lang}.json`);
    if (!r.ok) return;
    const all: Record<string, string> = await r.json();
    for (const [f, md] of Object.entries(all)) if (!texts.has(f)) texts.set(f, Promise.resolve(md));
  } catch {
    /* fine: the chapters are then fetched one by one */
  }
}

/* runs fn over items with at most n at a time */
async function pool<T, R>(items: T[], n: number, fn: (x: T) => Promise<R>) {
  const out: R[] = new Array(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {
      const i = next++;
      out[i] = await fn(items[i]);
    }
  };
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, worker));
  return out;
}

/* Loads every chapter in the chosen language, for search and the ask panel; reading a chapter does not
   wait for it (see pageText). First the one-file bundle; whatever it did not cover is fetched per file,
   six at a time so the host is not flooded. A chapter that still fails is left out of search for now.
   Returns false when a newer call (another language) started meanwhile, so its result wins. */
let loadGen = 0;
export async function loadTexts(pages: Page[], lang: Lang, fw: Fw = 'fiber') {
  const gen = ++loadGen;
  await loadBundle(lang);
  const got = await pool(pages, 6, (p) => pageText(p, lang, fw).catch(() => ({ md: '', fallback: false })));
  if (gen !== loadGen) return false;
  pages.forEach((p, i) => {
    const { md, fallback } = got[i];
    p.md = md;
    p.fallback = fallback;
    p._secs = undefined; /* the ask engine's sections were cut from the old text */
    p.text = plain(md);
    p.heads = [...md.matchAll(/^#{2,3}\s+(.+)$/gm)].map((m) => m[1].replace(/[*`]/g, ''));
  });
  return true;
}

/* localStorage can be missing or throw inside a sandboxed frame */
export const store = {
  get(k: string) {
    try {
      return localStorage.getItem(k);
    } catch {
      return null;
    }
  },
  set(k: string, v: string) {
    try {
      localStorage.setItem(k, v);
    } catch {
      /* ignore */
    }
  },
};
