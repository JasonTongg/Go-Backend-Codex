/* The search box: ranks whole chapters by title, headings, and how often each word appears. */
import type { Lang } from './i18n.ts';
import { pgTitle, plain, type Page } from './docs.ts';

export const esc = (s: unknown) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

export const terms = (q: string) => q.toLowerCase().split(/\s+/).filter(Boolean);

export function search(q: string, pages: Page[], lang: Lang) {
  const ws = terms(q);
  if (!ws.length) return [];
  return pages
    .map((p) => {
      const ti = pgTitle(p, lang).toLowerCase(),
        txt = (p.text || '').toLowerCase(),
        hs = (p.heads || []).join(' ').toLowerCase();
      let s = 0;
      for (const w of ws) {
        const n = txt.split(w).length - 1;
        if (!n && !ti.includes(w) && !hs.includes(w)) return null;
        if (ti.includes(w)) s += 10;
        if (hs.includes(w)) s += 4;
        s += Math.min(n, 6);
      }
      return { p, s };
    })
    .filter((x): x is { p: Page; s: number } => x !== null)
    .sort((a, b) => b.s - a.s)
    .slice(0, 12);
}

/* About 150 characters around the first match, escaped, with every word wrapped in <mark>. */
export function snippetHtml(p: Page, ws: string[]) {
  const txt = p.text || '',
    lo = txt.toLowerCase();
  let at = -1;
  for (const w of ws) {
    at = lo.indexOf(w);
    if (at >= 0) break;
  }
  const st = Math.max(0, at - 50);
  let out = esc((st ? '…' : '') + txt.slice(st, st + 150) + (st + 150 < txt.length ? '…' : ''));
  ws.forEach((w) => {
    const r = new RegExp('(' + esc(w).replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
    out = out.replace(r, '<mark>$1</mark>');
  });
  return out;
}

/* Plain-text preview of a section for the ask panel (escaped by React). */
export function snip(body: string, ws: string[]) {
  const txt = plain(body),
    lo = txt.toLowerCase();
  let at = -1;
  for (const w of ws) {
    at = lo.indexOf(w);
    if (at >= 0) break;
  }
  const st = Math.max(0, at - 40);
  return (st ? '…' : '') + txt.slice(st, st + 120) + (st + 120 < txt.length ? '…' : '');
}
