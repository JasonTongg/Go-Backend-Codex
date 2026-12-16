/* The "what are you looking for?" guide at the top of a cheat sheet.
   A cheat sheet's markdown holds one ```guide block (JSON) before its first ## heading:
     { "q": "Mau cari kode untuk apa?", "options": [ Option, ... ] }
   Option = { "label": "...", "hint"?: "...", then either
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
export function checkGuide(g: unknown, cards: string[]): { errors: string[]; shape: string; used: Set<number> } {
  const errors: string[] = [],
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
    if (o.hint !== undefined && typeof o.hint !== 'string') errors.push(`${where(p)}: "hint" must be text`);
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
  return { errors, shape, used };
}

/* ---------- browser part: the interactive guide ---------- */

export type GuideText = {
  back: string;
  reset: string;
  found: string;
  again: string;
  step: string;
  pick: string;
  open: string;
  close: string;
  styleLabel: string;
  styles: Record<GuideStyle, string>;
};

/* Look of the guide. Several are offered for now so the reader can try them on the real page and pick one;
   the choice is kept in localStorage and applies to every guide on screen. */
export const GUIDE_STYLES = ['cards', 'chips', 'menu', 'dropdown', 'float'] as const;
export type GuideStyle = (typeof GUIDE_STYLES)[number];
const STYLE_KEY = 'guideStyle';
const getStyle = (): GuideStyle => {
  try {
    const v = localStorage.getItem(STYLE_KEY) as GuideStyle | null;
    return v && GUIDE_STYLES.includes(v) ? v : 'cards';
  } catch {
    return 'cards';
  }
};
const setStyle = (v: GuideStyle) => {
  try {
    localStorage.setItem(STYLE_KEY, v);
  } catch {
    /* ignore */
  }
  dispatchEvent(new Event('guide-style'));
};

/* Builds the guide inside `box` (a div.guide with the JSON in data-guide). Picking an answer scrolls to
   its card(s) inside `page` and highlights them (.vcard.hit, keyed by data-key from lib/markdown.ts).
   Returns a cleanup function. */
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
  let open = false; /* the floating panel */
  const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls: string, text?: string) => {
    const e = doc.createElement(tag);
    e.className = cls;
    if (text != null) e.textContent = text;
    return e;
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
  const reset = () => {
    answer = null;
    path.length = 0;
    page.querySelectorAll('.vcard.hit').forEach((c) => c.classList.remove('hit'));
    draw();
  };
  const choose = (o: GuideOpt) => {
    if (o.cards) {
      answer = o;
      if (getStyle() === 'float') open = false;
      draw();
      show(o);
    } else {
      path.push(o);
      draw();
      box.querySelector<HTMLElement>('.g-opt, select:last-of-type')?.focus({ preventScroll: true });
    }
  };
  const node = (): Guide | GuideOpt => (path.length ? path[path.length - 1] : tree);
  const titles = (o: GuideOpt) => targets(o).map((c) => c.querySelector('.vhead span')?.textContent || '');

  /* the trial row: which look to use */
  const switcher = () => {
    const row = el('div', 'g-switch');
    row.append(el('span', 'g-switch-label', t.styleLabel));
    const cur = getStyle();
    GUIDE_STYLES.forEach((v) => {
      const b = btn('g-switch-btn' + (v === cur ? ' on' : ''), t.styles[v], () => setStyle(v));
      b.setAttribute('aria-pressed', String(v === cur));
      row.append(b);
    });
    return row;
  };

  /* question, trail, options or the answer, and the buttons: cards / chips / menu / float */
  const steps = (wrap: HTMLElement, style: GuideStyle) => {
    const cur = node();
    const list = style === 'menu' || style === 'float';
    if (list && path.length && !answer) {
      wrap.append(
        btn('g-up', '‹ ' + path[path.length - 1].label, () => {
          path.pop();
          draw();
        }),
      );
    }
    const head = el('div', 'g-head');
    if (!answer && !list) head.append(el('span', 'g-step', t.step + ' ' + (path.length + 1)));
    head.append(el('span', 'g-q', answer ? t.found : cur.q || ''));
    wrap.append(head);
    if ((path.length || answer) && !list) {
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
      const opts = el('div', 'g-opts');
      (cur.options || []).forEach((o) => {
        const b = btn('g-opt', '', () => choose(o));
        const txt = el('span', 'g-txt');
        txt.append(el('span', 'g-label', o.label));
        if (o.hint) txt.append(el('span', 'g-hint', o.hint));
        b.append(txt);
        if (o.hint) b.title = o.hint;
        if (list) b.append(el('span', 'g-arrow', o.cards ? '↓' : '›'));
        opts.append(b);
      });
      wrap.append(opts);
      if (list) {
        const dots = el('div', 'g-dots');
        for (let i = 0; i <= path.length; i++) dots.append(el('span', i === path.length ? 'on' : ''));
        wrap.append(dots);
      }
    }
    if (path.length || answer) {
      const foot = el('div', 'g-foot');
      if (answer) foot.append(btn('g-btn', t.again, () => answer && show(answer)));
      if (answer || !list)
        foot.append(
          btn('g-btn', t.back, () => {
            if (answer) answer = null;
            else path.pop();
            draw();
          }),
        );
      foot.append(btn('g-btn', t.reset, reset));
      wrap.append(foot);
    }
  };

  /* one <select> per question; each choice opens the next */
  const selects = (wrap: HTMLElement) => {
    wrap.append(el('div', 'g-q', tree.q));
    const row = el('div', 'g-selects');
    const chain: (Guide | GuideOpt)[] = [tree, ...path];
    chain.forEach((n, level) => {
      if (level) row.append(el('span', 'g-sep', '›'));
      const sel = el('select', 'g-select');
      sel.setAttribute('aria-label', n.q || '');
      const first = el('option', '', level ? n.q || t.pick : t.pick);
      first.value = '';
      sel.append(first);
      (n.options || []).forEach((o, i) => {
        const op = el('option', '', o.label);
        op.value = String(i);
        sel.append(op);
      });
      const chosen = level < path.length ? path[level] : answer && level === path.length ? answer : null;
      sel.value = chosen ? String((n.options || []).indexOf(chosen)) : '';
      sel.addEventListener('change', () => {
        const o = (n.options || [])[Number(sel.value)];
        path.length = level;
        answer = null;
        if (!o) return draw();
        choose(o);
      });
      row.append(sel);
    });
    wrap.append(row);
    if (answer) {
      const res = el('div', 'g-result');
      res.append(el('span', 'g-found', t.found));
      titles(answer).forEach((x) => res.append(el('span', 'g-card', x)));
      res.append(btn('g-btn', t.again, () => answer && show(answer)));
      res.append(btn('g-btn', t.reset, reset));
      wrap.append(res);
    }
  };

  const draw = () => {
    const style = getStyle();
    box.dataset.v = style;
    box.replaceChildren(switcher());
    if (style === 'dropdown') {
      const wrap = el('div', 'g-body');
      selects(wrap);
      box.append(wrap);
      return;
    }
    if (style === 'float') {
      /* a button that stays in the corner; the panel opens above it. In split view the left panel's
         button sits in the left half. */
      box.classList.toggle('in-left', !!box.closest('[data-pane="L"]'));
      const fab = btn('g-fab', open ? t.close : t.open, () => {
        open = !open;
        draw();
      });
      fab.setAttribute('aria-expanded', String(open));
      box.append(fab);
      if (!open) return;
      const panel = el('div', 'g-panel');
      steps(panel, style);
      box.append(panel);
      return;
    }
    const wrap = el('div', 'g-body');
    steps(wrap, style);
    box.append(wrap);
  };
  draw();
  addEventListener('guide-style', draw);
  return () => removeEventListener('guide-style', draw);
}
