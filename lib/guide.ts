/* The "what are you looking for?" guide at the top of a cheat sheet.
   A cheat sheet's markdown holds one ```guide block (JSON) before its first ## heading:
     { "q": "Mau cari kode untuk apa?", "options": [ Option, ... ] }
   Option = { "label": "...", "hint": "syntax keywords, e.g. Pipelined · TxPipelined", then either
              "q": "next question", "options": [ Option, ... ]   (a sub-question), or
              "cards": ["<## heading> / <#### card title>", ...] }  (the answer: cards to show)
   Card names ignore ★, backticks, asterisks, extra spaces and letter case.
   tests/guide.test.ts checks every cheat sheet: valid tree, every card reachable, ID and EN trees alike. */

export type GuideOpt = { label: string; hint?: string; q?: string; options?: GuideOpt[]; cards?: string[] };
export type Guide = { q: string; options: GuideOpt[] };

const clean = (s: string) =>
  s
    .replace(/★/g, '')
    .replace(/[`*]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase();
export const cardKey = (h2: string, h4: string) => clean(h2) + ' / ' + clean(h4);

/* The ```guide block of a page, or null */
export function guideSource(md: string): string | null {
  const m = /^```guide\n([\s\S]*?)\n```$/m.exec(md);
  return m ? m[1] : null;
}
/* Page text without the guide block (for search and Tanya) */
export const dropGuide = (md: string) => md.replace(/^```guide\n[\s\S]*?\n```$/gm, '');

/* Every card of a cheat sheet in page order, as card keys: a #### inside a <div class="versions"> group,
   named with the ## heading above it */
export function mdCards(md: string): string[] {
  const out: string[] = [];
  let fence = false,
    inGroup = false,
    h2 = '';
  for (const line of md.split('\n')) {
    if (/^\s*```/.test(line)) fence = !fence;
    if (fence) continue;
    if (/^<div class="versions">\s*$/.test(line)) inGroup = true;
    else if (/^<\/div>\s*$/.test(line)) inGroup = false;
    else if (line.startsWith('## ')) h2 = line.slice(3);
    else if (inGroup && line.startsWith('#### ')) out.push(cardKey(h2, line.slice(5)));
  }
  return out;
}

/* Problems in a guide tree; also returns its shape (options per question, card positions per answer)
   so the ID and EN trees can be compared */
export function checkGuide(
  g: unknown,
  cards: string[],
): { errors: string[]; shape: string; used: Set<number>; hints: string[] } {
  const errors: string[] = [],
    hints: string[] = [],
    used = new Set<number>();
  const where = (path: string[]) => path.join(' > ') || '(top)';
  const node = (n: unknown, path: string[], depth: number): string => {
    const o = n as Record<string, unknown>;
    if (!o || typeof o !== 'object') return (errors.push(`${where(path)}: not an object`), '?');
    if (typeof o.q !== 'string' || !o.q.trim()) errors.push(`${where(path)}: missing question "q"`);
    const opts = o.options;
    if (!Array.isArray(opts)) return (errors.push(`${where(path)}: missing "options"`), '?');
    if (opts.length < 2 || opts.length > 9) errors.push(`${where(path)}: ${opts.length} options (need 2-9)`);
    return '(' + opts.map((x) => option(x, path, depth + 1)).join(',') + ')';
  };
  const option = (x: unknown, path: string[], depth: number): string => {
    const o = x as Record<string, unknown>;
    if (!o || typeof o !== 'object') return (errors.push(`${where(path)}: option is not an object`), '?');
    const label = typeof o.label === 'string' ? o.label : '';
    const p = [...path, label || '?'];
    if (!label.trim()) errors.push(`${where(p)}: missing "label"`);
    for (const k of Object.keys(o))
      if (!['label', 'hint', 'q', 'options', 'cards'].includes(k)) errors.push(`${where(p)}: unknown key "${k}"`);
    /* every answer names the syntax it leads to, in a few keywords (the same in ID and EN) */
    if (typeof o.hint !== 'string' || !o.hint.trim()) errors.push(`${where(p)}: missing "hint" (syntax keywords)`);
    else if (o.hint.length > 48) errors.push(`${where(p)}: "hint" longer than 48 characters`);
    hints.push(typeof o.hint === 'string' ? o.hint : '');
    const sub = o.options !== undefined || o.q !== undefined,
      leaf = o.cards !== undefined;
    if (sub === leaf) return (errors.push(`${where(p)}: needs either "q"+"options" or "cards"`), '?');
    if (sub) return node(o, p, depth);
    if (depth < 2) errors.push(`${where(p)}: answers on the first question; add a sub-question`);
    const list = o.cards;
    if (!Array.isArray(list) || !list.length) return (errors.push(`${where(p)}: "cards" must be a non-empty list`), '?');
    const idx = list.map((c) => {
      const i = typeof c === 'string' ? cards.indexOf(clean(c.split(' / ')[0] ?? '') + ' / ' + clean(c.split(' / ').slice(1).join(' / '))) : -1;
      if (i < 0) errors.push(`${where(p)}: no card "${String(c)}"`);
      else used.add(i);
      return i;
    });
    return '[' + idx.join(',') + ']';
  };
  const shape = node(g, [], 0);
  cards.forEach((c, i) => {
    if (!used.has(i)) errors.push(`card not reachable from the guide: "${c}"`);
  });
  return { errors, shape, used, hints };
}

/* ---------- browser part: the interactive guide ---------- */

export type GuideText = {
  back: string;
  reset: string;
  found: string;
  again: string;
  step: string;
  open: string;
  openSub: string;
  close: string;
};

/* Lucide icons, drawn the same way lucide-react does (this UI is built as plain DOM) */
const icon = (body: string) =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;
const I_COMPASS = icon(
  '<path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z"/><circle cx="12" cy="12" r="10"/>',
);
const I_X = icon('<path d="M18 6 6 18"/><path d="m6 6 12 12"/>');
const I_NEXT = icon('<path d="m9 18 6-6-6-6"/>');
const I_JUMP = icon('<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>');

/* Builds the guide from `box` (a div.guide with the JSON in data-guide): the guide in the page (answer
   cards) and a floating "find code" button with the same guide in a panel, sharing one state. Picking an
   answer scrolls to its card(s) inside `page` and highlights them (.vcard.hit, keyed by data-key from
   lib/markdown.ts). The floating button hides while the guide in the page is on screen. Returns a cleanup. */
export function mountGuide(box: HTMLElement, page: HTMLElement, t: GuideText): () => void {
  let tree: Guide;
  try {
    tree = JSON.parse(box.dataset.guide || '');
  } catch {
    box.remove();
    return () => {};
  }
  const doc = box.ownerDocument;
  const path: GuideOpt[] = [];
  let answer: GuideOpt | null = null;
  let open = false;
  const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, text?: string) => {
    const e = doc.createElement(tag);
    e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  const ico = (svg: string, cls: string) => {
    const s = el('span', cls);
    s.innerHTML = svg;
    return s;
  };
  const btn = (cls: string, text: string, on: () => void) => {
    const b = el('button', cls, text);
    b.type = 'button';
    b.addEventListener('click', on);
    return b;
  };
  const targets = (o: GuideOpt) =>
    (o.cards || [])
      .map((c) => {
        const [h2, ...rest] = c.split(' / ');
        return page.querySelector<HTMLElement>(`.vcard[data-key="${CSS.escape(cardKey(h2, rest.join(' / ')))}"]`);
      })
      .filter((x): x is HTMLElement => !!x);
  const show = (o: GuideOpt) => {
    page.querySelectorAll('.vcard.hit').forEach((c) => c.classList.remove('hit'));
    const found = targets(o);
    found.forEach((c) => {
      void c.offsetWidth; /* restart the pulse animation */
      c.classList.add('hit');
    });
    found[0]?.scrollIntoView({
      block: 'center',
      behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth',
    });
    found[0]?.focus({ preventScroll: true });
  };
  const titles = (o: GuideOpt) => targets(o).map((c) => c.querySelector('.vhead span')?.textContent || '');

  /* the floating button and its panel live at the end of the page, outside the guide box */
  const float = el('div', 'g-float');
  if (box.closest('[data-pane="L"]')) float.classList.add('in-left');
  box.after(float);

  const choose = (o: GuideOpt, from: HTMLElement) => {
    if (o.cards) {
      answer = o;
      open = false;
      draw();
      show(o);
    } else {
      path.push(o);
      draw();
      /* keyboard users continue from the first answer of the new question */
      from.querySelector<HTMLElement>('.g-opt')?.focus({ preventScroll: true });
    }
  };

  /* one copy of the guide: question, trail, answers (or the found cards), buttons */
  const steps = (wrap: HTMLElement, list: boolean) => {
    const cur: Guide | GuideOpt = path.length ? path[path.length - 1] : tree;
    const head = el('div', 'g-head');
    head.append(ico(I_COMPASS, 'g-icon'));
    const ht = el('div', 'g-htext');
    ht.append(el('span', 'g-step', answer ? '✓' : t.step + ' ' + (path.length + 1)));
    ht.append(el('span', 'g-q', answer ? t.found : cur.q || ''));
    head.append(ht);
    wrap.append(head);
    if (path.length || answer) {
      const crumbs = el('div', 'g-path');
      [...path, ...(answer ? [answer] : [])].forEach((o, i) => {
        if (i) crumbs.append(el('span', 'g-sep', '›'));
        crumbs.append(
          btn('g-crumb', o.label, () => {
            answer = null;
            path.length = i;
            draw();
          }),
        );
      });
      wrap.append(crumbs);
    }
    if (answer) {
      const res = el('div', 'g-result');
      titles(answer).forEach((x) => res.append(el('span', 'g-card', x)));
      wrap.append(res);
    } else {
      /* In the page, short answers fit three to a row on one line each. A long label or hint would wrap
         into a tall box at that width, so those questions get two wider answers per row. */
      const long = (cur.options || []).some((o) => o.label.length > 20 || (o.hint || '').length > 20);
      const opts = el('div', 'g-opts' + (list ? ' g-list' : long ? ' g-two' : ''));
      (cur.options || []).forEach((o, i) => {
        const b = btn('g-opt' + (o.cards ? ' leaf' : ''), '', () => choose(o, wrap));
        b.append(el('span', 'g-num', String(i + 1)));
        const txt = el('span', 'g-txt');
        txt.append(el('span', 'g-label', o.label));
        if (o.hint) txt.append(el('span', 'g-hint', o.hint));
        b.append(txt);
        b.append(ico(o.cards ? I_JUMP : I_NEXT, 'g-arrow'));
        opts.append(b);
      });
      wrap.append(opts);
    }
    if (path.length || answer) {
      const foot = el('div', 'g-foot');
      if (answer) foot.append(btn('g-btn primary', t.again, () => answer && show(answer)));
      foot.append(
        btn('g-btn', t.back, () => {
          if (answer) answer = null;
          else path.pop();
          draw();
        }),
      );
      foot.append(
        btn('g-btn', t.reset, () => {
          answer = null;
          path.length = 0;
          page.querySelectorAll('.vcard.hit').forEach((c) => c.classList.remove('hit'));
          draw();
        }),
      );
      wrap.append(foot);
    }
  };

  const draw = () => {
    const inPage = el('div', 'g-body');
    steps(inPage, false);
    box.replaceChildren(inPage);

    float.replaceChildren();
    float.classList.toggle('open', open);
    if (open) {
      const panel = el('div', 'g-panel');
      panel.setAttribute('role', 'dialog');
      panel.setAttribute('aria-label', t.open);
      steps(panel, true);
      float.append(panel);
    }
    const fab = btn('g-fab', '', () => {
      open = !open;
      draw();
      if (open) float.querySelector<HTMLElement>('.g-opt, .g-btn')?.focus({ preventScroll: true });
    });
    fab.setAttribute('aria-expanded', String(open));
    fab.append(ico(open ? I_X : I_COMPASS, 'g-fab-icon'));
    const ft = el('span', 'g-fab-text');
    ft.append(el('span', 'g-fab-title', open ? t.close : t.open));
    ft.append(el('span', 'g-fab-sub', answer ? '✓ ' + answer.label : path.length ? t.step + ' ' + (path.length + 1) : t.openSub));
    fab.append(ft);
    float.append(fab);
  };
  draw();

  /* hide the floating button while the guide in the page is visible (unless its panel is open) */
  const io = new IntersectionObserver(([e]) => float.classList.toggle('away', e.isIntersecting));
  io.observe(box);
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'Escape' && open) {
      open = false;
      draw();
    }
  };
  /* a press anywhere outside the floating panel and its button closes the panel; the press still
     reaches what was pressed (a link, a card, the page) */
  const onDown = (e: PointerEvent) => {
    if (open && !e.composedPath().includes(float)) {
      open = false;
      draw();
    }
  };
  addEventListener('keydown', onKey);
  doc.addEventListener('pointerdown', onDown, true);
  return () => {
    io.disconnect();
    removeEventListener('keydown', onKey);
    doc.removeEventListener('pointerdown', onDown, true);
    float.remove();
  };
}
