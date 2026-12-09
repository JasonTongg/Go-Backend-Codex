/* Markdown to safe HTML for chapters and ask answers. Browser only (uses DOMParser). */
import { marked } from 'marked';
import DOMPurify from 'dompurify';
import hljs from 'highlight.js/lib/common';
import { slug } from './docs.ts';

export type TocItem = { id: string; text: string; sub: boolean };

/* Lucide "copy" and "check" icons for the code-block Copy button. This HTML is built as a string,
   so the icons are inlined here with the same drawing lucide-react uses. The check shows once copied. */
const svg = (cls: string, body: string) =>
  `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
const COPY_ICONS =
  svg('i-copy', '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>') +
  svg('i-done', '<path d="M20 6 9 17l-5-5"/>');

function parse(md: string) {
  const html = DOMPurify.sanitize(marked.parse(md, { gfm: true, async: false }) as string);
  return new DOMParser().parseFromString(`<div>${html}</div>`, 'text/html').body.firstElementChild as HTMLElement;
}

function highlight(code: HTMLElement) {
  const m = code.className.match(/language-(\w+)/);
  if (m && hljs.getLanguage(m[1])) {
    try {
      hljs.highlightElement(code);
    } catch {
      /* leave it plain */
    }
  }
  return m?.[1];
}

/* A chapter: scrollable tables, highlighted code with a language tag and a Copy button, ids on headings. */
export function renderDoc(md: string, copyLabel: string): { html: string; toc: TocItem[] } {
  const root = parse(md);
  const doc = root.ownerDocument;
  root.querySelectorAll('table').forEach((tb) => {
    const w = doc.createElement('div');
    w.className = 'tbl';
    tb.replaceWith(w);
    w.append(tb);
  });
  root.querySelectorAll<HTMLElement>('pre>code').forEach((code) => {
    const pre = code.parentElement!,
      w = doc.createElement('div');
    w.className = 'pre';
    pre.replaceWith(w);
    w.append(pre);
    const lang = highlight(code);
    if (lang && lang !== 'text') {
      const l = doc.createElement('span');
      l.className = 'lang-tag';
      l.textContent = lang;
      w.append(l);
    }
    const b = doc.createElement('button');
    b.className = 'copy';
    b.type = 'button';
    b.innerHTML = COPY_ICONS;
    const label = doc.createElement('span');
    label.textContent = copyLabel;
    b.append(label);
    w.append(b);
  });
  const used: Record<string, number> = {},
    toc: TocItem[] = [];
  root.querySelectorAll('h2,h3').forEach((h) => {
    let id = slug(h.textContent || '') || 's';
    used[id] = (used[id] || 0) + 1;
    if (used[id] > 1) id += '-' + used[id];
    h.id = 'h-' + id;
    toc.push({ id: h.id, text: h.textContent || '', sub: h.tagName === 'H3' });
  });
  return { html: root.innerHTML, toc };
}

/* An ask answer: only in-page (#) and https links stay, images are dropped. */
export function renderAnswer(md: string): string {
  const root = parse(md);
  root.querySelectorAll('a').forEach((a) => {
    const v = a.getAttribute('href') || '';
    if (!/^#|^https:\/\//.test(v)) a.replaceWith(a.ownerDocument.createTextNode(a.textContent || ''));
    else if (v.startsWith('https://')) {
      a.target = '_blank';
      a.rel = 'noopener';
    }
  });
  root.querySelectorAll('img').forEach((i) => i.remove());
  root.querySelectorAll<HTMLElement>('pre>code').forEach(highlight);
  return root.innerHTML;
}
