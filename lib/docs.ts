/* Docs data: the manifest, the chapters, and small helpers shared by every view. */
import type { CSSProperties } from 'react';
import { T, type Lang } from './i18n.ts';

export type ManifestPage = { id: string; title: string; file: string; file_en?: string };

export type ManifestCol = {
  id: string;
  title: string;
  lang?: string;
  color?: string;
  colorInk?: string;
  icon?: string;
  summary?: string;
  short?: string;
  en?: { title?: string; short?: string; summary?: string; titles?: Record<string, string> };
  pages: ManifestPage[];
};

/* tone = [pastel, ink]: the collection's fill colour and its darker text shade */
export type Col = ManifestCol & { style: CSSProperties; tone: [string, string] };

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
  cache: Record<string, string>;
  /* section cache for the ask engine */
  _secs?: Section[];
  _secLang?: Lang;
};

const PALETTE: [string, string][] = [
  ['#7fe0b5', '#138a5c'], ['#bfa2ff', '#7a4fd6'], ['#ffb877', '#c06a10'],
  ['#ffd966', '#a07800'], ['#ff9ccf', '#c2397f'], ['#7fd3ee', '#0b7f9e'],
];
const COLORS: Record<string, [string, string]> = { redis: ['#ff9b8f', '#d23c30'], gorm: ['#93b0ff', '#2f5fe0'] };

/* Each collection keeps its own tab colour; --acc and --acc-ink drive the CSS. */
export function buildDocs(collections: ManifestCol[]): { cols: Col[]; pages: Page[] } {
  let k = 0;
  const cols: Col[] = collections.map((c) => {
    const [pc, ink] = c.color ? [c.color, c.colorInk || c.color] : COLORS[c.id] || PALETTE[k++ % PALETTE.length];
    return { ...c, tone: [pc, ink], style: { '--acc': pc, '--acc-ink': `light-dark(${ink},${pc})` } as CSSProperties };
  });
  const pages: Page[] = [];
  cols.forEach((c) =>
    c.pages.forEach((p, i) =>
      pages.push({ ...p, col: c, n: i + 1, md: null, fallback: false, text: '', heads: [], cache: {} }),
    ),
  );
  return { cols, pages };
}

export const colTitle = (c: Col, lang: Lang) => (lang === 'en' && c.en?.title) || c.title;
export const colShort = (c: Col, lang: Lang) =>
  (lang === 'en' && (c.en?.short || c.en?.summary)) || c.short || c.summary || '';
export const pgTitle = (p: Page, lang: Lang) => (lang === 'en' && p.col.en?.titles?.[p.id]) || p.title;
const pgFile = (p: Page, lang: Lang) => (lang === 'en' && p.file_en ? p.file_en : p.file);

/* Routes live in the hash as plain names: #caching, #caching--pengantar */
export const href = (c: string, p?: string) => '#' + c + (p ? '--' + p : '');
export function parseHash(hash: string): { c: string | null; p: string | null } {
  const h = decodeURIComponent(hash.replace(/^#/, ''));
  if (h.startsWith('/')) {
    const [c, p] = h.slice(1).split('/');
    return { c: c || null, p: p || null };
  }
  const i = h.indexOf('--');
  return i < 0 ? { c: h || null, p: null } : { c: h.slice(0, i), p: h.slice(i + 2) };
}

const LANGS: Record<string, string | { id: string; en: string }> = {
  go: 'Go', golang: 'Go', js: 'JavaScript', javascript: 'JavaScript', ts: 'TypeScript', typescript: 'TypeScript',
  node: 'Node.js', nodejs: 'Node.js', py: 'Python', python: 'Python', java: 'Java', kotlin: 'Kotlin', rust: 'Rust',
  php: 'PHP', csharp: 'C#', dotnet: '.NET', ruby: 'Ruby', sql: 'SQL', db: 'Database', devops: 'DevOps', general: '',
  konsep: { id: 'Konsep Backend', en: 'Backend Concepts' },
  concept: { id: 'Konsep Backend', en: 'Backend Concepts' },
};
function langName(l: string, lang: Lang) {
  const v = LANGS[l];
  if (v && typeof v === 'object') return v[lang] || v.id;
  return v || (l ? l.charAt(0).toUpperCase() + l.slice(1) : '') || T[lang].general;
}

/* Sidebar and home groups: Go, Konsep Backend, Database */
export function groups(cols: Col[], lang: Lang) {
  const m = new Map<string, Col[]>();
  cols.forEach((c) => {
    const k = (c.lang || 'general').toLowerCase();
    if (!m.has(k)) m.set(k, []);
    m.get(k)!.push(c);
  });
  return [...m].map(([k, cs]) => ({ key: k, name: langName(k, lang), cols: cs }));
}

export const initial = (c: Col, lang: Lang) =>
  (c.icon || colTitle(c, lang).replace(/^(golang|go|node\.?js|python|java|rust|php)\s+/i, '').slice(0, 1)).toUpperCase();

export const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export function plain(md: string) {
  return md
    .replace(/```[a-z]*\n?/g, '')
    .replace(/[#*_`>|]/g, ' ')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/-{3,}/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export const norm = (s: string) =>
  String(s).toLowerCase().replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/[*_`]/g, '').replace(/\s+/g, ' ').trim();

async function getText(f: string) {
  try {
    const r = await fetch(f);
    if (!r.ok) throw new Error(String(r.status));
    return await r.text();
  } catch {
    return '';
  }
}

/* Loads every chapter in the chosen language; an English page that is missing falls back to Indonesian. */
export async function loadTexts(pages: Page[], lang: Lang) {
  await Promise.all(
    pages.map(async (p) => {
      const f = pgFile(p, lang);
      if (p.cache[f] == null) p.cache[f] = await getText(f);
      p.md = p.cache[f];
      p.fallback = false;
      if (!p.md && f !== p.file) {
        if (p.cache[p.file] == null) p.cache[p.file] = await getText(p.file);
        p.md = p.cache[p.file];
        p.fallback = true;
      }
      p.text = plain(p.md);
      p.heads = [...p.md.matchAll(/^#{2,3}\s+(.+)$/gm)].map((m) => m[1].replace(/[*`]/g, ''));
    }),
  );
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
