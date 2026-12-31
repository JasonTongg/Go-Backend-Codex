'use client';
/* The three main views: home (all collections), a collection's chapter list, and a chapter. */
import { createContext, Fragment, useContext, useEffect, useMemo, useRef, useState, type CSSProperties, type KeyboardEvent, type MouseEvent, type RefObject } from 'react';
import { createPortal } from 'react-dom';
import { A, T, type Lang } from '@/lib/i18n';
import { colShort, colTitle, groups, hasGin, href, initial, kids, navTitle, norm, pageText, pgTitle, topLevel, type Col, type Fw, type Page } from '@/lib/docs';
import { renderDoc, renderInline } from '@/lib/markdown';
import { mountGuide } from '@/lib/guide';
import { mountAnim } from '@/lib/anim';
import SearchBox from './SearchBox';
import { colShare, markRead, pageKey, resetProgress, setLast, useProgress, type Progress } from '@/lib/progress';
import { ArrowLeft, ArrowRight, Check, ChevronRight, ListTree, MessageCircleQuestionMark, RotateCw, X } from 'lucide-react';
import { cx } from './cx';
import { SlideDeck } from './SlideDeck';

const num = (n: number) => String(n).padStart(2, '0');

/* Where a view is shown: the whole window, or one panel of the split view. A panel scrolls on its own,
   so "go to the top" scrolls that panel, and a chapter drops its side table of contents to save room. */
/* `active`: the panel that has focus in split view (keys such as a slide deck's ← → act there only) */
export type PaneInfo = { split: boolean; toTop: () => void; side: 'L' | 'R'; active?: boolean };
/* Effects must return nothing or a cleanup function: React calls whatever comes back when the component
   unmounts. Inside the claude.ai artifact frame window.scrollTo is wrapped and returns a value, so an
   effect written as `() => toTop()` crashed with "h is not a function" on leaving the page. Keep effect
   bodies in braces. */
export const PaneCtx = createContext<PaneInfo>({
  split: false,
  toTop: () => {
    window.scrollTo(0, 0);
  },
  side: 'L',
});

/* The reading position carried across a layout switch (split view on or off), so the chapter you were
   reading reopens where you were instead of at the top: the block at the top of the screen and how far
   it had scrolled past. Saved just before the switch, used once by the chapter that opens in that panel. */
type Spot = { key: string; side: 'L' | 'R'; i: number; dy: number };
let spot: Spot | null = null;
/* The top edge of the visible text and how to scroll: a panel that scrolls on its own (below its bar),
   otherwise the window (below the sticky site header) */
function viewTop(md: HTMLElement) {
  const pane = md.closest<HTMLElement>('[data-pane]');
  if (pane && pane.scrollHeight > pane.clientHeight) {
    const bar = pane.firstElementChild as HTMLElement | null;
    return { top: (bar ?? pane).getBoundingClientRect().bottom, by: (d: number) => (pane.scrollTop += d) };
  }
  const h = document.querySelector('header');
  return { top: Math.max(0, h?.getBoundingClientRect().bottom ?? 0), by: (d: number) => scrollBy(0, d) };
}
export function saveSpot(md: Element | null, key: string, side: 'L' | 'R') {
  spot = null;
  if (!(md instanceof HTMLElement)) return;
  const { top } = viewTop(md);
  const kids = [...md.children];
  const i = kids.findIndex((k) => k.getBoundingClientRect().bottom > top + 1);
  if (i > 0 || (i === 0 && kids[0].getBoundingClientRect().top < top)) spot = { key, side, i, dy: kids[i].getBoundingClientRect().top - top };
}
function takeSpot(md: HTMLElement, key: string, side: 'L' | 'R') {
  const s = spot;
  if (!s || s.key !== key || s.side !== side) return false;
  spot = null;
  const el = md.children[s.i];
  if (!el) return false;
  const v = viewTop(md);
  v.by(el.getBoundingClientRect().top - v.top - s.dy);
  return true;
}

/* shared class lists */
export const MSG = 'mx-auto my-[60px] max-w-[760px] text-mute';
/* A load that failed even after retrying: the message and a button that tries again in place */
export function Retry({ text, label, onRetry }: { text: string; label: string; onRetry: () => void }) {
  return (
    <div className={MSG}>
      <p className="m-0 mb-3">{text}</p>
      <button
        type="button"
        className="inline-flex h-10 cursor-pointer items-center gap-[6px] rounded-[9px] border border-line bg-bg px-4 font-sans text-[14px] leading-[normal] font-semibold text-ink hover:border-brand hover:text-brand"
        onClick={onRetry}
      >
        <RotateCw className="h-4 w-4" aria-hidden />
        {label}
      </button>
    </div>
  );
}

const H1 = 'mt-0 mb-6 font-display text-[clamp(30px,4vw,42px)] leading-[1.08] font-semibold tracking-[-0.02em]';
const DOC = 'mx-auto grid max-w-[1040px] grid-cols-[minmax(0,760px)_220px] gap-14 max-wide:grid-cols-[minmax(0,760px)]';
const DOC_PANE = 'mx-auto grid max-w-[760px] grid-cols-[minmax(0,1fr)]';
const CRUMB = 'mb-2 flex items-center gap-2 text-[14px] text-mute';
const GROUP = 'mx-auto mb-[14px] max-w-[1040px] font-sans text-[13px] leading-[1.2] font-semibold tracking-[.08em] text-mute uppercase';

/* The home page's backdrop: bits of Go floating at different depths. Nearer ones (larger d) move more
   when the page scrolls (a scroll-driven animation, .px-t in globals.css) and when the mouse moves over
   the top section (--px/--py, set here). Decoration only; none of it moves for less motion. */
const BITS: { t: string; x: number; y: number; d: number }[] = [
  { t: 'func', x: 62, y: 6, d: 3 },
  { t: ':=', x: 84, y: 18, d: 5 },
  { t: '{ }', x: 74, y: 52, d: 2 },
  { t: 'go', x: 93, y: 62, d: 4 },
  { t: '<-ch', x: 58, y: 78, d: 2 },
  { t: 'err != nil', x: 70, y: 30, d: 1 },
  { t: 'GET /products', x: 80, y: 86, d: 3 },
  { t: 'ctx', x: 96, y: 36, d: 2 },
  { t: '[]byte', x: 52, y: 44, d: 1 },
  { t: 'SELECT *', x: 88, y: 4, d: 1 },
];
function Parallax({ box }: { box: RefObject<HTMLElement | null> }) {
  useEffect(() => {
    const el = box.current;
    if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    let raf = 0;
    const onMove = (e: PointerEvent) => {
      if (e.pointerType !== 'mouse') return;
      const r = el.getBoundingClientRect();
      const x = ((e.clientX - r.left) / r.width) * 2 - 1,
        y = ((e.clientY - r.top) / r.height) * 2 - 1;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        el.style.setProperty('--px', x.toFixed(3));
        el.style.setProperty('--py', y.toFixed(3));
      });
    };
    const onLeave = () => {
      el.style.setProperty('--px', '0');
      el.style.setProperty('--py', '0');
    };
    el.addEventListener('pointermove', onMove);
    el.addEventListener('pointerleave', onLeave);
    return () => {
      cancelAnimationFrame(raf);
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerleave', onLeave);
    };
  }, [box]);
  return (
    <div className="px-layer pointer-events-none absolute inset-0 -z-10 overflow-hidden max-phone:hidden" aria-hidden>
      <span className="px-blob" />
      {BITS.map((b) => (
        <span
          key={b.t}
          className="px-bit"
          style={{ left: b.x + '%', top: b.y + '%', '--d': b.d, fontSize: 12 + b.d * 3 + 'px', opacity: 0.12 + b.d * 0.05 } as CSSProperties}
        >
          <span className="px-t">{b.t}</span>
        </span>
      ))}
    </div>
  );
}

/* a thin progress bar in the collection's colour */
export function Bar({ pct, className }: { pct: number; className?: string }) {
  return (
    <span className={cx('block h-[6px] overflow-hidden rounded-full bg-[color:color-mix(in_srgb,var(--acc)_18%,var(--bg))]', className)} aria-hidden>
      <span className="block h-full rounded-full bg-acc transition-[width] duration-500 motion-reduce:transition-none" style={{ width: pct + '%' }} />
    </span>
  );
}

/* "Continue learning": the chapter the reader had open last, with how far the collection has come */
function Continue({ lang, cols, pages, p }: { lang: Lang; cols: Col[]; pages: Page[]; p: Progress }) {
  const t = T[lang];
  const last = p.last ? pages.find((x) => pageKey(x) === p.last!.key) : undefined;
  if (!last) return null;
  const col = last.col;
  const cs = colShare(p, col, kids(cols, col.id));
  const parent = col.parent ? cols.find((c) => c.id === col.parent) : undefined;
  return (
    <div className="mx-auto mb-10 max-w-[1040px]" style={col.style}>
      <a
        href={href(col.id, last.id)}
        className="cont-card group flex items-center gap-5 rounded-[14px] border border-acc bg-[color:color-mix(in_srgb,var(--acc)_12%,var(--bg))] p-5 text-ink no-underline shadow-[0_10px_30px_-18px_var(--acc)] transition-[translate,box-shadow] duration-200 hover:-translate-y-[2px] hover:shadow-[0_16px_34px_-16px_var(--acc)] motion-reduce:transition-none max-phone:flex-col max-phone:items-stretch"
      >
        <span className="grid h-12 w-12 flex-none place-items-center rounded-[12px] bg-acc font-display text-[20px] font-bold text-tile-ink max-phone:hidden">
          {initial(parent || col, lang)}
        </span>
        <span className="min-w-0 flex-1">
          <small className="block text-[13px] font-semibold tracking-[.06em] text-acc-ink uppercase">{t.contLast}</small>
          <b className="mt-1 block truncate font-display text-[19px] font-semibold">
            {parent ? colTitle(parent, lang) + ' · ' + navTitle(col, lang) : colTitle(col, lang)}
          </b>
          <span className="block truncate text-[14px] text-mute">{pgTitle(last, lang)}</span>
          <span className="mt-3 flex items-center gap-3">
            <Bar pct={cs.pct} className="flex-1" />
            <span className="flex-none font-mono text-[12px] text-mute">{t.pct(cs.pct)}</span>
          </span>
        </span>
        <span className="inline-flex h-11 flex-none items-center justify-center gap-2 rounded-[10px] bg-acc px-5 text-[15px] font-semibold text-tile-ink">
          {t.cont}
          <ArrowRight className="h-4 w-4 transition-[translate] duration-150 group-hover:translate-x-[3px] motion-reduce:transition-none" aria-hidden />
        </span>
      </a>
      <p className="mt-2 mb-0 flex flex-wrap items-center justify-end gap-x-3 text-[13px] text-mute">
        <span>{t.progressNote}</span>
        <button
          type="button"
          className="cursor-pointer border-0 bg-transparent p-0 font-sans text-[13px] text-mute underline hover:text-ink"
          onClick={() => confirm(t.resetQ) && resetProgress()}
        >
          {t.resetP}
        </button>
      </p>
    </div>
  );
}

export function Home({
  lang, cols, pages, ready, onAsk, searchRef,
}: {
  lang: Lang; cols: Col[]; pages: Page[]; ready: boolean; onAsk: () => void; searchRef?: RefObject<HTMLInputElement | null>;
}) {
  const t = T[lang];
  const { toTop } = useContext(PaneCtx);
  const prog = useProgress();
  const hero = useRef<HTMLElement>(null);
  useEffect(() => {
    toTop();
  }, [toTop]);
  return (
    <>
      <section ref={hero} className="hero relative isolate mx-auto mt-6 mb-12 max-w-[1040px]">
        <Parallax box={hero} />
        <h1
          className="mt-0 mb-3 font-display text-[clamp(34px,5vw,48px)] leading-[1.08] font-bold tracking-[-0.02em] [&_em]:bg-[linear-gradient(transparent_58%,var(--brand-p)_58%_92%,transparent_92%)] [&_em]:px-[.08em] [&_em]:not-italic"
          dangerouslySetInnerHTML={{ __html: t.siteHtml }}
        />
        <p className="m-0 max-w-[56ch] text-[18px] text-mute">{t.tag}</p>
        <SearchBox lang={lang} pages={pages} ready={ready} placeholder={t.phHome} where="home" inputRef={searchRef} />
        <button
          className="mt-3 inline-flex h-11 cursor-pointer items-center gap-[6px] rounded-[9px] border border-[color:color-mix(in_srgb,var(--brand)_45%,var(--line))] bg-brand-bg px-4 font-sans text-[15px] leading-[normal] font-semibold text-brand hover:border-brand"
          type="button"
          onClick={onAsk}
        >
          <MessageCircleQuestionMark className="h-[18px] w-[18px]" aria-hidden />
          <span>{A[lang].open}</span>
        </button>
      </section>
      <Continue lang={lang} cols={cols} pages={pages} p={prog} />
      {groups(topLevel(cols), lang).map((g, gi) => (
        <Fragment key={g.key}>
          <h2 className={cx(GROUP, gi === 0 ? 'mt-0' : 'mt-9')}>{g.name}</h2>
          <div className="mx-auto grid max-w-[1040px] grid-cols-[repeat(auto-fill,minmax(min(100%,300px),1fr))] gap-4">
            {g.cols.map((col, ci) => {
              const cs = colShare(prog, col, kids(cols, col.id));
              return (
              <a
                key={col.id}
                className="col-card group relative flex min-h-[190px] flex-col overflow-hidden rounded-[14px] border border-[color:color-mix(in_srgb,var(--acc)_45%,var(--line))] bg-[color:color-mix(in_srgb,var(--acc)_9%,var(--bg))] p-6 text-ink no-underline transition-[border-color,translate] duration-150 before:absolute before:inset-x-0 before:top-0 before:h-[6px] before:bg-acc hover:-translate-y-[2px] hover:border-acc hover:shadow-[0_8px_24px_color-mix(in_srgb,var(--acc)_35%,transparent)] motion-reduce:transition-none"
                style={{ ...col.style, '--i': ci } as CSSProperties}
                href={col.kind !== 'project' && col.pages.length === 1 && !kids(cols, col.id).length ? href(col.id, col.pages[0].id) : href(col.id)}
              >
                <span className="col-tile mb-4 grid h-11 w-11 place-items-center rounded-[11px] bg-acc font-display text-[18px] leading-none font-bold text-tile-ink">
                  {initial(col, lang)}
                </span>
                <h2 className="mt-0 mb-[6px] font-display text-[22px] leading-[1.2] font-semibold">{colTitle(col, lang)}</h2>
                <p className="m-0 text-[15px] leading-[1.5] text-mute">{colShort(col, lang)}</p>
                {cs.done > 0 && (
                  <span className="mt-4 flex items-center gap-3" title={t.pct(cs.pct)}>
                    <Bar pct={cs.pct} className="flex-1" />
                    <span className="flex-none font-mono text-[12px] text-mute">{cs.pct}%</span>
                  </span>
                )}
                <span className={cx('mt-auto flex items-center gap-1 text-[14px] font-semibold text-acc-ink', cs.done > 0 ? 'pt-3' : 'pt-5')}>
                  {col.kind === 'project' ? t.files(col.pages.length) : t.ch(col.pages.length + kids(cols, col.id).length)}
                  <ArrowRight className="h-4 w-4 transition-[translate] duration-150 group-hover:translate-x-[3px] motion-reduce:transition-none" aria-hidden />
                </span>
              </a>
              );
            })}
          </div>
        </Fragment>
      ))}
    </>
  );
}

/* sub: collections shown inside this one (manifest `parent`), listed after its own chapters */
/* how much of one chapter is done: a tick when finished, else a percentage once started */
export function Done({ lang, v }: { lang: Lang; v: number }) {
  const t = T[lang];
  if (v >= 0.999)
    return (
      <span className="grid h-5 w-5 place-items-center rounded-full bg-acc text-tile-ink" title={t.readDone}>
        <Check className="h-3 w-3" strokeWidth={3} aria-label={t.readDone} />
      </span>
    );
  if (v > 0) return <span className="font-mono text-[12px] text-mute" title={t.readPart(Math.round(v * 100))}>{Math.round(v * 100)}%</span>;
  return null;
}

export function Overview({ lang, col, pages, sub = [] }: { lang: Lang; col: Col; pages: Page[]; sub?: Col[] }) {
  const t = T[lang];
  const { split, toTop } = useContext(PaneCtx);
  const prog = useProgress();
  const own = pages.filter((x) => x.col === col);
  const cs = colShare(prog, col, sub);
  /* continue: the chapter of this collection (or one inside it) opened last, else the first one not finished */
  const lastPg = prog.last ? pages.find((x) => pageKey(x) === prog.last!.key && (x.col === col || sub.includes(x.col))) : undefined;
  const nextPg = lastPg || own.find((x) => (prog.read[pageKey(x)] ?? 0) < 0.999);
  useEffect(() => {
    toTop();
  }, [col.id, toTop]);
  return (
    <div className={split ? DOC_PANE : DOC} style={col.style}>
      <article>
        <div className={CRUMB}>
          <a className="font-semibold text-acc-ink no-underline" href="#">
            {t.home}
          </a>
        </div>
        <h1 className={H1}>{colTitle(col, lang)}</h1>
        <p>{colShort(col, lang)}</p>
        <div className="mt-5 flex flex-wrap items-center gap-x-5 gap-y-3 rounded-xl border border-line px-4 py-3">
          <span className="min-w-[200px] flex-1">
            <span className="mb-2 block text-[14px] text-mute">
              {t.chDone(Math.floor(cs.done + 1e-6), cs.total)} · {t.pct(cs.pct)}
            </span>
            <Bar pct={cs.pct} />
          </span>
          {nextPg && (
            <a
              className="group inline-flex h-10 items-center gap-2 rounded-[10px] bg-acc px-4 text-[14px] font-semibold text-tile-ink no-underline hover:brightness-110"
              href={href(nextPg.col.id, nextPg.id)}
            >
              {cs.done > 0 ? t.cont : t.startHere}
              <ArrowRight className="h-4 w-4 transition-[translate] duration-150 group-hover:translate-x-[3px] motion-reduce:transition-none" aria-hidden />
            </a>
          )}
        </div>
        <ol className="mx-0 mt-7 mb-0 list-none border-t border-line p-0">
          {own.map((x) => (
            <li key={x.id}>
              <a
                className="group grid grid-cols-[44px_1fr_auto] items-center border-b border-line px-1 py-[13px] font-medium text-ink no-underline hover:text-acc-ink"
                href={href(col.id, x.id)}
              >
                <span className="font-mono text-[13px] leading-[normal] font-semibold text-acc-ink">{num(x.n)}</span>
                {pgTitle(x, lang)}
                <span className="flex items-center gap-3">
                  <Done lang={lang} v={prog.read[pageKey(x)] ?? 0} />
                  <ChevronRight className="h-4 w-4 text-mute group-hover:text-acc-ink" aria-hidden />
                </span>
              </a>
            </li>
          ))}
          {sub.map((k, i) => (
            <li key={k.id}>
              <a
                className="group grid grid-cols-[44px_1fr_auto] items-center border-b border-line px-1 py-[13px] font-medium text-ink no-underline hover:text-acc-ink"
                href={href(k.id)}
              >
                <span className="font-mono text-[13px] leading-[normal] font-semibold text-acc-ink">{num(own.length + i + 1)}</span>
                {navTitle(k, lang)}
                <span className="flex items-center gap-3">
                  <Done lang={lang} v={colShare(prog, k).pct / 100} />
                  <ChevronRight className="h-4 w-4 text-mute group-hover:text-acc-ink" aria-hidden />
                </span>
              </a>
            </li>
          ))}
        </ol>
      </article>
    </div>
  );
}

const PN = 'block rounded-xl border border-line px-4 py-[14px] font-medium text-ink no-underline hover:border-acc hover:text-acc-ink';
const PN_SMALL = 'flex items-center gap-1 text-[13px] font-normal text-mute';

export function DocPage({
  lang, fw, pg, pages, pendingH, jumpTick,
}: {
  lang: Lang; fw: Fw; pg: Page; pages: Page[]; pendingH: RefObject<string | null>; jumpTick: number;
}) {
  const t = T[lang];
  const { split, toTop, side, active = true } = useContext(PaneCtx);
  const col = pg.col,
    list = pages.filter((x) => x.col === col),
    i = list.indexOf(pg),
    prev = list[i - 1],
    next = list[i + 1];
  /* This chapter's own file, loaded on its own: it does not wait for the rest of the docs.
     After a language switch the old text stays up until the new file arrives (same page). */
  const [src, setSrc] = useState<{ pg: Page; md: string; fallback: boolean } | null>(null);
  /* the chapter that failed to load (after retries), and a counter the retry button bumps */
  const [failed, setFailed] = useState<Page | null>(null);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let live = true;
    setFailed(null);
    pageText(pg, lang, fw).then(
      (r) => live && setSrc({ pg, ...r }),
      () => live && setFailed(pg),
    );
    return () => {
      live = false;
    };
  }, [pg, lang, fw, attempt]);
  const cur = src?.pg === pg ? src : null;
  const md = cur?.md ?? null;
  /* a slide chapter renders one slide at a time itself (SlideDeck), not the whole page here */
  const doc = useMemo(() => (md == null || pg.slides ? null : renderDoc(md, t.copy)), [md, t.copy, pg.slides]);
  const body = useRef<HTMLDivElement>(null);
  /* A cheat sheet card opened large: its title, code and explanation, copied from the rendered card */
  const [zoom, setZoom] = useState<{ head: string; code: string; tip: string } | null>(null);
  const zoomFrom = useRef<HTMLElement | null>(null);
  const closeBtn = useRef<HTMLButtonElement>(null);

  /* Open at the top, or at the heading an ask answer pointed to. The same page coming back in another
     language or framework (Fiber/Gin) keeps the reader where they were. */
  const shown = useRef<{ pg: Page; tick: number } | null>(null);
  useEffect(() => {
    const want = pendingH.current;
    const same = shown.current?.pg === pg && shown.current.tick === jumpTick;
    if (doc) shown.current = { pg, tick: jumpTick };
    if (same && doc && !want) return;
    if (want && doc) {
      pendingH.current = null;
      const h = [...(body.current?.querySelectorAll('h2,h3') || [])].find((x) => norm(x.textContent || '') === want);
      if (h) {
        h.scrollIntoView({ block: 'start' });
        return;
      }
    }
    /* back where the reader was before the split view was turned on or off */
    if (doc && body.current && takeSpot(body.current, col.id + '--' + pg.id, side)) return;
    toTop();
  }, [pg, doc, jumpTick, pendingH, toTop, col.id, side]);

  const openCard = (card: HTMLElement) => {
    zoomFrom.current = card;
    setZoom({
      head: card.querySelector('.vhead span')?.innerHTML ?? '',
      code: card.querySelector('.pre')?.outerHTML ?? '',
      tip: card.querySelector('.vtip')?.innerHTML ?? '',
    });
  };
  const closeCard = () => {
    setZoom(null);
    zoomFrom.current?.focus({ preventScroll: true });
  };
  useEffect(() => {
    setZoom(null);
  }, [pg]);
  /* the cheat sheet guide: questions that lead to a card, then scroll to it and highlight it */
  useEffect(() => {
    const page = body.current;
    if (!doc || !page) return;
    const text = {
      back: t.gBack,
      reset: t.gReset,
      found: t.gFound,
      again: t.gAgain,
      step: t.gStep,
      open: t.gOpen,
      openSub: t.gOpenSub,
      close: t.gClose,
    };
    const stops = [...page.querySelectorAll<HTMLElement>('.guide')].map((g) => mountGuide(g, page, text));
    return () => stops.forEach((s) => s());
  }, [doc, t]);
  /* animated diagrams (```anim): a step-by-step player for each */
  useEffect(() => {
    const page = body.current;
    if (!doc || !page) return;
    const text = { prev: t.aPrev, next: t.aNext, play: t.aPlay, pause: t.aPause, restart: t.aRestart, all: t.aAll, step: t.aStep };
    const stops = [...page.querySelectorAll<HTMLElement>('.anim')].map((a) => mountAnim(a, text, renderInline));
    return () => stops.forEach((s) => s());
  }, [doc, t]);
  /* While a card is open: Esc closes it, the page behind does not scroll, focus starts on Close */
  useEffect(() => {
    if (!zoom) return;
    const onKey = (e: globalThis.KeyboardEvent) => {
      if (e.key === 'Escape') closeCard();
    };
    const root = document.documentElement,
      was = root.style.overflow;
    root.style.overflow = 'hidden';
    addEventListener('keydown', onKey);
    closeBtn.current?.focus({ preventScroll: true });
    return () => {
      root.style.overflow = was;
      removeEventListener('keydown', onKey);
    };
  }, [zoom]);

  /* A click on Copy copies; a click anywhere else on a card opens it large (not while selecting text) */
  const onBody = (e: MouseEvent) => {
    const el = e.target as HTMLElement;
    if (el.closest('button.copy')) return void onCopy(e);
    const card = el.closest<HTMLElement>('.vcard');
    if (card && !getSelection()?.toString()) openCard(card);
  };
  const onBodyKey = (e: KeyboardEvent) => {
    const el = e.target as HTMLElement;
    if ((e.key === 'Enter' || e.key === ' ') && el.classList.contains('vcard')) {
      e.preventDefault();
      openCard(el);
    }
  };

  const onCopy = async (e: MouseEvent) => {
    const b = (e.target as HTMLElement).closest('button.copy');
    const code = b?.parentElement?.querySelector('code');
    const label = b?.querySelector('span');
    if (!b || !code || !label) return;
    try {
      await navigator.clipboard.writeText(code.innerText);
      label.textContent = t.copied;
      b.classList.add('done');
    } catch {
      label.textContent = t.fail;
    }
    setTimeout(() => {
      label.textContent = t.copy;
      b.classList.remove('done');
    }, 1500);
  };

  const toTarget = (e: MouseEvent, id: string) => {
    e.preventDefault();
    /* look inside this chapter only: in split view the same chapter can be open in both panels */
    body.current?.querySelector('#' + CSS.escape(id))?.scrollIntoView({
      behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth',
    });
  };

  /* progress: this chapter is where "continue learning" goes; it counts as read once its end (the
     previous/next links under the text) has been on screen. A slide chapter tracks this itself. */
  const end = useRef<HTMLElement>(null);
  useEffect(() => {
    if (pg.slides) return;
    setLast(pageKey(pg));
  }, [pg]);
  useEffect(() => {
    const el = end.current;
    if (!doc || pg.slides || !el) return;
    const io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting)) {
        markRead(pageKey(pg));
        io.disconnect();
      }
    });
    io.observe(el);
    return () => {
      io.disconnect();
    };
  }, [doc, pg]);

  /* a chapter marked "slides" in the manifest: one ## section at a time (components/SlideDeck.tsx) */
  if (pg.slides)
    return (
      <SlideDeck
        lang={lang}
        fw={fw}
        pg={pg}
        list={list}
        md={md}
        fallback={!!cur?.fallback}
        failed={failed === pg}
        onRetry={() => setAttempt((n) => n + 1)}
        pendingH={pendingH}
        jumpTick={jumpTick}
        split={split}
        active={active}
      />
    );

  return (
    <div className={split ? DOC_PANE : DOC} style={col.style}>
      <article>
        <div className={CRUMB}>
          <a
            className="inline-flex items-center gap-[6px] font-semibold text-acc-ink no-underline before:h-[10px] before:w-[10px] before:rounded-[2px] before:bg-acc"
            href={href(col.id)}
          >
            {colTitle(col, lang)}
          </a>
          <span>{t.of(pg.n, list.length)}</span>
        </div>
        <h1 className={H1}>{pgTitle(pg, lang)}</h1>
        {doc && cur?.fallback && <p className="mb-5 rounded-lg bg-brand-bg px-[14px] py-[10px] text-[14px] text-ink">{t.fallback}</p>}
        {doc && hasGin(pg) && (
          <p className="mb-5 rounded-lg border border-line px-[14px] py-[10px] text-[14px] text-mute">{t.fwNote(fw === 'gin' ? 'Gin' : 'Fiber')}</p>
        )}
        {doc ? (
          <div className="md" ref={body} onClick={onBody} onKeyDown={onBodyKey} dangerouslySetInnerHTML={{ __html: doc.html }} />
        ) : (
          <div className="md">
            {failed === pg ? (
              <Retry text={t.pageErr} label={t.retry} onRetry={() => setAttempt((n) => n + 1)} />
            ) : (
              <p className={MSG}>{t.loadingPage}</p>
            )}
          </div>
        )}
        <nav ref={end} className="mt-12 grid grid-cols-2 gap-3 max-phone:grid-cols-[minmax(0,1fr)]">
          {prev && (
            <a className={PN} href={href(col.id, prev.id)}>
              <small className={PN_SMALL}>
                <ArrowLeft className="h-[14px] w-[14px]" aria-hidden />
                {t.prev}
              </small>
              {pgTitle(prev, lang)}
            </a>
          )}
          {next && (
            <a className={cx(PN, 'col-start-2 text-right max-phone:col-start-1')} href={href(col.id, next.id)}>
              <small className={cx(PN_SMALL, 'justify-end')}>
                {t.next}
                <ArrowRight className="h-[14px] w-[14px]" aria-hidden />
              </small>
              {pgTitle(next, lang)}
            </a>
          )}
        </nav>
      </article>
      {zoom &&
        createPortal(
          <div
            className="vmodal"
            style={col.style}
            role="dialog"
            aria-modal="true"
            aria-labelledby="vmodal-title"
            onClick={(e) => e.target === e.currentTarget && closeCard()}
          >
            <div className="vbox md" onClick={onCopy}>
              <div className="vbox-head">
                <div id="vmodal-title" dangerouslySetInnerHTML={{ __html: zoom.head }} />
                <button type="button" ref={closeBtn} className="vclose" onClick={closeCard} aria-label={t.closeCard} title={t.closeCard}>
                  <X className="h-5 w-5" aria-hidden />
                </button>
              </div>
              <div className="vbox-body">
                <div className="vbox-code" dangerouslySetInnerHTML={{ __html: zoom.code }} />
                {zoom.tip && <div className="vbox-tip" dangerouslySetInnerHTML={{ __html: zoom.tip }} />}
              </div>
            </div>
          </div>,
          document.body,
        )}
      {/* capped at the viewport height: the title stays put and a long list scrolls on its own */}
      <aside
        className={cx(
          'sticky top-[92px] flex max-h-[calc(100vh_-_116px)] flex-col self-start text-[13px] max-wide:hidden',
          split && 'hidden',
        )}
      >
        {doc && doc.toc.length > 1 && (
          <>
            <b className="mb-2 flex shrink-0 items-center gap-[6px] text-[13px]">
              <ListTree className="h-[14px] w-[14px] text-mute" aria-hidden />
              {t.toc}
            </b>
            <div className="min-h-0 overflow-y-auto overscroll-contain pr-1">
              {doc.toc.map((h) => (
                <a
                  key={h.id}
                  href="#"
                  data-local
                  className={cx(
                    'block border-l-2 border-line py-1 leading-[1.4] text-mute no-underline hover:border-acc hover:text-acc-ink',
                    h.sub ? 'pl-6' : 'pl-3',
                  )}
                  onClick={(e) => toTarget(e, h.id)}
                >
                  {h.text}
                </a>
              ))}
            </div>
          </>
        )}
      </aside>
    </div>
  );
}
