'use client';
/* Hover docs for an example project's code, like an editor's hover: point at an underlined name
   (<span class="sym" data-k> from markSymbols in lib/project.ts) to see its signature, what it does, its
   parameters and what it returns. On a touch screen a tap opens it; a tap elsewhere or Esc closes it.
   A click also pins it on a desktop, so the text can be selected. The popup is placed under the name, or
   above it when there is no room below, and never past the window's edges. */
import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type MouseEvent as ReactMouseEvent } from 'react';
import { createPortal } from 'react-dom';
import { ArrowRight } from 'lucide-react';
import { T, type Lang } from '@/lib/i18n';
import { href, type Page } from '@/lib/docs';
import { highlightCode } from '@/lib/markdown';
import type { Sym, SymPart } from '@/lib/project';

type Tip = { k: string; r: DOMRect; pinned: boolean };

const symOf = (e: { target: EventTarget | null }) => (e.target instanceof Element ? (e.target.closest('.sym') as HTMLElement | null) : null);

export function useSymTip({
  symbols, lang, colId, pages, style,
}: {
  symbols: Record<string, Sym> | null; lang: Lang; colId: string; pages: Page[]; style?: CSSProperties;
}) {
  const [tip, setTip] = useState<Tip | null>(null);
  const timer = useRef(0);
  const later = (fn: () => void, ms: number) => {
    clearTimeout(timer.current);
    timer.current = window.setTimeout(fn, ms);
  };
  const hideSoon = () => {
    later(() => setTip((c) => (c?.pinned ? c : null)), 220);
  };

  /* handlers for the code box (event delegation: the spans come from HTML, not React) */
  const bind = {
    onMouseOver(e: ReactMouseEvent) {
      const s = symOf(e);
      if (!s?.dataset.k) return;
      const k = s.dataset.k;
      later(() => setTip((c) => (c && c.k === k ? c : { k, r: s.getBoundingClientRect(), pinned: false })), 140);
    },
    onMouseOut(e: ReactMouseEvent) {
      const s = symOf(e);
      if (!s || (e.relatedTarget instanceof Node && s.contains(e.relatedTarget))) return;
      hideSoon();
    },
    onClick(e: ReactMouseEvent) {
      const s = symOf(e);
      if (!s?.dataset.k) return;
      clearTimeout(timer.current);
      setTip({ k: s.dataset.k, r: s.getBoundingClientRect(), pinned: true });
    },
  };

  /* while open: a press outside it (and outside any name), Esc, a resize or a page scroll closes it */
  useEffect(() => {
    if (!tip) return;
    const down = (e: PointerEvent) => {
      const el = e.target instanceof Element ? e.target : null;
      if (el?.closest('.pj-tip') || el?.closest('.sym')) return;
      setTip(null);
    };
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setTip(null);
    };
    const close = () => {
      setTip(null);
    };
    /* the code box (or the page) scrolled: the name moved away. Scrolling inside the popup is fine. */
    const scroll = (e: Event) => {
      if (e.target instanceof Element && e.target.closest('.pj-tip')) return;
      setTip(null);
    };
    document.addEventListener('pointerdown', down);
    document.addEventListener('keydown', key);
    window.addEventListener('resize', close);
    window.addEventListener('scroll', scroll, true);
    return () => {
      document.removeEventListener('pointerdown', down);
      document.removeEventListener('keydown', key);
      window.removeEventListener('resize', close);
      window.removeEventListener('scroll', scroll, true);
    };
  }, [tip]);
  useEffect(() => {
    return () => {
      clearTimeout(timer.current);
    };
  }, []);

  const sym = tip && symbols?.[tip.k];
  const node =
    tip && sym
      ? createPortal(
          <TipBox
            key={tip.k}
            name={tip.k}
            sym={sym}
            at={tip.r}
            lang={lang}
            open={sym.decl ? { href: href(colId, sym.decl), title: pages.find((p) => p.id === sym.decl)?.title || sym.decl } : null}
            style={style}
            onEnter={() => {
              clearTimeout(timer.current);
            }}
            onLeave={hideSoon}
            onGo={() => {
              setTip(null);
            }}
          />,
          /* in full screen only the full-screen box is drawn, so the tip goes inside it */
          document.fullscreenElement || document.body,
        )
      : null;
  return { bind, node };
}

function TipBox({
  name, sym, at, lang, open, style, onEnter, onLeave, onGo,
}: {
  name: string; sym: Sym; at: DOMRect; lang: Lang; open: { href: string; title: string } | null; style?: CSSProperties;
  onEnter: () => void; onLeave: () => void; onGo: () => void;
}) {
  const t = T[lang];
  const box = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState<{ top: number; left: number } | null>(null);
  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return;
    const w = el.offsetWidth,
      h = el.offsetHeight,
      vw = window.innerWidth,
      vh = window.innerHeight,
      gap = 6;
    const below = at.bottom + gap,
      above = at.top - gap - h;
    const top = below + h <= vh - 8 || above < 8 ? Math.min(below, Math.max(8, vh - 8 - h)) : above;
    setPos({ top, left: Math.max(8, Math.min(at.left, vw - 8 - w)) });
  }, [at]);
  const fn = sym.kind === 'func' || sym.kind === 'method';
  const part = (p: SymPart, i: number) => (
    <li key={i} className="mt-1 leading-[1.45]">
      {p.name && <code className="font-mono text-[12.5px] font-semibold text-ink">{p.name} </code>}
      <code className="font-mono text-[12.5px] text-acc-ink">{p.type}</code>
      <span className="text-mute"> — </span>
      {p.d}
    </li>
  );
  const head = 'mt-3 mb-0 font-sans text-[11px] font-semibold tracking-[.08em] text-mute uppercase';
  return (
    <div
      ref={box}
      role="tooltip"
      aria-label={name}
      onMouseEnter={onEnter}
      onMouseLeave={onLeave}
      className="pj pj-tip fixed z-[70] max-h-[min(60vh,460px)] w-[min(420px,calc(100vw_-_16px))] overflow-auto rounded-xl border border-line bg-bg text-[14px] text-ink shadow-[0_18px_40px_-12px_rgb(0_0_0/0.45)]"
      style={{ ...style, top: pos?.top ?? at.bottom + 6, left: pos?.left ?? at.left, visibility: pos ? 'visible' : 'hidden' }}
    >
      <div className="border-b border-line bg-[color:color-mix(in_srgb,var(--acc)_8%,var(--bg))] px-3 pt-2 pb-[10px]">
        <div className="mb-1 flex items-center gap-2 text-[11px] text-mute">
          <span className="flex-none rounded-[5px] bg-acc/22 px-[6px] py-[1px] font-semibold tracking-[.06em] text-acc-ink uppercase">{t.symKind[sym.kind]}</span>
          <span className="min-w-0 truncate font-mono">{sym.pkg}</span>
        </div>
        <pre className="m-0 font-mono text-[12.5px] leading-[1.5] break-words whitespace-pre-wrap">
          <code className="hljs" dangerouslySetInnerHTML={{ __html: highlightCode(sym.sig, 'go') }} />
        </pre>
      </div>
      <div className="px-3 pt-2 pb-3">
        <p className="m-0 leading-[1.5]">{sym.d}</p>
        {fn && (
          <>
            <p className={head}>{t.symParams}</p>
            {sym.params.length ? <ul className="m-0 list-none p-0">{sym.params.map(part)}</ul> : <p className="mt-1 mb-0 text-mute">{t.symNoParams}</p>}
            <p className={head}>{t.symReturns}</p>
            {sym.returns.length ? <ul className="m-0 list-none p-0">{sym.returns.map(part)}</ul> : <p className="mt-1 mb-0 text-mute">{t.symNoReturns}</p>}
          </>
        )}
        {open && (
          <a
            href={open.href}
            onClick={onGo}
            className="mt-3 inline-flex items-center gap-1 text-[13px] font-semibold text-acc-ink no-underline hover:underline"
          >
            {t.symOpen(open.title)}
            <ArrowRight className="h-[14px] w-[14px]" aria-hidden />
          </a>
        )}
      </div>
    </div>
  );
}
