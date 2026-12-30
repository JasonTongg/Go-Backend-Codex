/* Markdown to safe HTML for chapters and ask answers. Browser only (uses DOMParser). */
import { marked } from 'marked';
import DOMPurify from 'dompurify';
import hljs from 'highlight.js/lib/common';
import { slug } from './docs.ts';
import { cardKey } from './guide.ts';

export type TocItem = { id: string; text: string; sub: boolean };

/* Lucide "copy" and "check" icons for the code-block Copy button. This HTML is built as a string,
   so the icons are inlined here with the same drawing lucide-react uses. The check shows once copied. */
const svg = (cls: string, body: string) =>
  `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
const COPY_ICONS =
  svg('i-copy', '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>') +
  svg('i-done', '<path d="M20 6 9 17l-5-5"/>');
/* Lucide "info": marks a version card whose explanation shows on hover or tap */
const INFO_ICON = svg('i-info', '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>');

/* A <div class="versions"> in markdown holds "#### title, explanation, code block" groups.
   Each group becomes a card: the title and the code stay visible, the explanation is a tooltip
   shown on hover or keyboard/tap focus. A title with ★ marks the recommended version. */
function versionGrid(g: HTMLElement) {
  const doc = g.ownerDocument;
  /* the ## heading above this group names its cards for the guide (lib/guide.ts) */
  let h2 = g.previousElementSibling;
  while (h2 && h2.tagName !== 'H2') h2 = h2.previousElementSibling;
  const cards: HTMLElement[] = [];
  let card: HTMLElement | null = null,
    tip: HTMLElement | null = null,
    code: HTMLElement | null = null;
  const close = () => {
    if (!card || !tip) return;
    if (code) card.append(code);
    if (tip.childNodes.length) card.append(tip);
  };
  for (const el of [...g.children] as HTMLElement[]) {
    if (el.tagName === 'H4') {
      close();
      card = doc.createElement('div');
      card.className = 'vcard' + ((el.textContent || '').includes('★') ? ' rec' : '');
      card.tabIndex = 0;
      card.dataset.key = cardKey(h2?.textContent || '', el.textContent || '');
      const head = doc.createElement('div');
      head.className = 'vhead';
      head.innerHTML = `<span>${el.innerHTML}</span>${INFO_ICON}`;
      card.append(head);
      tip = doc.createElement('div');
      tip.className = 'vtip';
      tip.setAttribute('role', 'tooltip');
      code = null;
      cards.push(card);
    } else if (!card || !tip) {
      cards.push(el);
    } else if (el.classList.contains('pre') && !code) {
      code = el;
    } else {
      tip.append(el);
    }
  }
  close();
  g.replaceChildren(...cards);
}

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

/* A line of inline markdown (a slide title with `code`, say) as safe HTML */
export function renderInline(md: string): string {
  return DOMPurify.sanitize(marked.parseInline(md, { gfm: true, async: false }) as string);
}

/* One source file for the project viewer: highlighted HTML (escaped plain text if the language is unknown). */
export function highlightCode(code: string, lang: string): string {
  if (lang && hljs.getLanguage(lang)) {
    try {
      return hljs.highlight(code, { language: lang, ignoreIllegals: true }).value;
    } catch {
      /* fall through to plain text */
    }
  }
  return code.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]!);
}

/* A slide's Before/After code block (built by each deck's build.py) is fenced as ```go:del=3,5-7 or ```go:add=2-4:
   the lines to mark, 1-based. Returns those lines and puts the plain language back in the class. */
function takeMarks(code: HTMLElement): { kind: 'add' | 'del'; lines: Set<number> } | null {
  const m = code.className.match(/language-(\w+):(add|del)=([\d,-]+)/);
  if (!m) return null;
  code.className = 'language-' + m[1];
  const lines = new Set<number>();
  for (const part of m[3].split(',')) {
    const [a, b = a] = part.split('-').map(Number);
    for (let i = a; i <= b; i++) lines.add(i);
  }
  return { kind: m[2] as 'add' | 'del', lines };
}

/* Wraps every line of highlighted code in <span class="ln">, closing and reopening the highlighter's
   spans at each line break so no span crosses a line; marked lines also get ln-add or ln-del. The final
   newline is dropped, so no empty line is added at the end. Pure string work, tested in tests/marks.test.ts. */
export function markHtml(html: string, kind: 'add' | 'del', marked: Set<number>): string {
  const open: string[] = [];
  let line = 1;
  const start = () => `<span class="ln${marked.has(line) ? ' ln-' + kind : ''}">` + open.join('');
  const end = () => '</span>'.repeat(open.length) + '</span>';
  let out = start();
  for (const tok of html.replace(/\n$/, '').split(/(<[^>]+>|\n)/)) {
    if (!tok) continue;
    if (tok === '\n') {
      out += end() + '\n';
      line++;
      out += start();
    } else if (tok.startsWith('</')) {
      open.pop();
      out += tok;
    } else if (tok.startsWith('<')) {
      open.push(tok);
      out += tok;
    } else out += tok;
  }
  return out + end();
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
  /* a cheat sheet's ```guide block becomes the "what are you looking for?" guide, built in the browser
     by mountGuide (lib/guide.ts) from the JSON kept in data-guide */
  root.querySelectorAll<HTMLElement>('pre>code.language-guide').forEach((code) => {
    const g = doc.createElement('div');
    g.className = 'guide';
    g.dataset.guide = code.textContent || '';
    code.parentElement!.replaceWith(g);
  });
  /* an ```anim block becomes an animated diagram, built in the browser by mountAnim (lib/anim.ts) from
     the JSON kept in data-anim */
  root.querySelectorAll<HTMLElement>('pre>code.language-anim').forEach((code) => {
    const g = doc.createElement('div');
    g.className = 'anim';
    g.dataset.anim = code.textContent || '';
    code.parentElement!.replaceWith(g);
  });
  root.querySelectorAll<HTMLElement>('pre>code').forEach((code) => {
    const pre = code.parentElement!,
      w = doc.createElement('div');
    w.className = 'pre';
    pre.replaceWith(w);
    w.append(pre);
    const marks = takeMarks(code);
    const lang = highlight(code);
    if (marks) {
      code.innerHTML = markHtml(code.innerHTML, marks.kind, marks.lines);
      w.classList.add('pre-' + marks.kind);
    }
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
  root.querySelectorAll<HTMLElement>('div.versions').forEach(versionGrid);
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
