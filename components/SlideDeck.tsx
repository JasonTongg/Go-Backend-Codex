'use client';
/* A chapter shown as slides (manifest `"slides": true`): one `## ` section at a time, sized to the screen
   so the page never scrolls, only a long slide scrolls inside its box. Top: the chapter, the slide title
   and a progress bar. Bottom: previous / next (on the first and last slide they lead to the neighbouring
   chapter), and "12 / 48", which opens the list of all slides.
   Keys: ← → and PageUp/PageDown change slide, Home/End jump to the first/last (not while typing, not while
   Tanya is open, and in split view only in the active panel). On touch screens, swipe left or right.
   The slide you were on is kept per chapter for the session; a search result or ask answer that points at
   a heading opens the slide holding it (DocPage's pendingH). */
import { useEffect, useMemo, useRef, useState, type MouseEvent, type RefObject, type TouchEvent } from 'react';
import { ArrowLeft, ArrowRight, ListOrdered, Maximize2, MessageCircleQuestionMark, Minimize2, X } from 'lucide-react';
import { A } from '@/lib/i18n';
import { SlideAsk } from './SlideAsk';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, hasGin, href, pgTitle, type Fw, type Page } from '@/lib/docs';
import { renderDoc, renderInline } from '@/lib/markdown';
import { mountAnim } from '@/lib/anim';
import { findSlide, resumeAt, splitSlides, type Spot } from '@/lib/slides';
import { markRead, pageKey, setLast } from '@/lib/progress';
import { cx } from './cx';
import { FULL, useFullscreen } from './useFullscreen';

/* The reader's place in each deck, kept in localStorage so the deck reopens there on another day
   (number + title, see resumeAt in lib/slides.ts). */
const spotKey = (pg: Page) => 'slide:' + pg.col.id + '--' + pg.id;
const readSpot = (pg: Page): Spot | null => {
  try {
    const v = JSON.parse(localStorage.getItem(spotKey(pg)) || 'null');
    return v && typeof v.i === 'number' && typeof v.title === 'string' ? v : null;
  } catch {
    return null;
  }
};
const saveSpot = (pg: Page, i: number, title: string) => {
  try {
    localStorage.setItem(spotKey(pg), JSON.stringify({ i, title }));
  } catch {
    /* storage blocked: the deck just opens at the start next time */
  }
};

/* keys are left alone while the reader types, or while Tanya (the ask panel) is open */
const busy = (e: KeyboardEvent) => {
  const el = e.target as HTMLElement | null;
  if (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName))) return true;
  return !!document.querySelector('aside[data-own-nav]:not([hidden])');
};

export function SlideDeck({
  lang, fw, pg, list, md, fallback, failed, onRetry, pendingH, jumpTick, split, active,
}: {
  lang: Lang; fw: Fw; pg: Page; list: Page[]; md: string | null; fallback: boolean; failed: boolean; onRetry: () => void;
  pendingH: RefObject<string | null>; jumpTick: number;
  /* from DocPage's PaneCtx: inside a split-view panel, and whether that panel is the active one */
  split: boolean; active: boolean;
}) {
  const t = T[lang];
  const col = pg.col;
  const title = pgTitle(pg, lang);
  const slides = useMemo(() => (md == null ? [] : splitSlides(md, title)), [md, title]);
  const [idx, setIdx] = useState(0);
  const n = slides.length;
  const i = Math.max(0, Math.min(idx, n - 1));
  const slide = slides[i];
  const html = useMemo(() => (slide ? renderDoc(slide.md, t.copy).html : ''), [slide, t.copy]);
  const titleHtml = useMemo(() => (slide ? renderInline(slide.title) : ''), [slide]);
  const at = list.indexOf(pg),
    prevPg = list[at - 1],
    nextPg = list[at + 1];

  /* the slide the deck reopened at from an earlier visit (shows "continuing from…" until the reader moves) */
  const [resumed, setResumed] = useState<number | null>(null);
  const go = (to: number) => {
    const k = Math.max(0, Math.min(to, n - 1));
    setIdx(k);
    setResumed(null);
    if (slides[k]) saveSpot(pg, k, slides[k].title);
  };

  /* Where the deck opens: the slide a search result points at, else where the reader left it */
  const placed = useRef<string | null>(null);
  useEffect(() => {
    if (!n) return;
    const want = pendingH.current;
    if (want) {
      pendingH.current = null;
      const k = findSlide(slides, want);
      if (k >= 0) {
        placed.current = spotKey(pg);
        setIdx(k);
        setResumed(null);
        saveSpot(pg, k, slides[k].title);
        return;
      }
    }
    if (placed.current === spotKey(pg)) return;
    placed.current = spotKey(pg);
    const k = resumeAt(slides, readSpot(pg));
    setIdx(k);
    setResumed(k > 0 ? k : null);
  }, [slides, n, pg, jumpTick, pendingH]);

  /* progress: the share of slides reached, and this deck as the place to continue from */
  useEffect(() => {
    if (!n) return;
    setLast(pageKey(pg));
    markRead(pageKey(pg), (i + 1) / n);
  }, [i, n, pg]);

  /* which way the last move went, so the new slide slides in from that side (.slide-next / .slide-prev
     in globals.css); none for the first slide shown */
  const lastI = useRef<number | null>(null);
  const dir = lastI.current === null || lastI.current === i ? '' : i > lastI.current ? 'slide-next' : 'slide-prev';
  useEffect(() => {
    lastI.current = i;
  }, [i]);

  /* a new slide starts at its top */
  const body = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (body.current) body.current.scrollTop = 0;
  }, [slide]);
  /* animated diagrams (```anim) on the slide: a step-by-step player for each (its ← → keys step the
     diagram while focus is inside it, and the deck leaves them alone) */
  useEffect(() => {
    const page = body.current;
    if (!html || !page) return;
    const text = { prev: t.aPrev, next: t.aNext, play: t.aPlay, pause: t.aPause, restart: t.aRestart, all: t.aAll, step: t.aStep };
    const stops = [...page.querySelectorAll<HTMLElement>('.anim')].map((a) => mountAnim(a, text, renderInline));
    return () => stops.forEach((s) => s());
  }, [html, t]);

  /* the slide list */
  const [menu, setMenu] = useState(false);
  const menuBox = useRef<HTMLDivElement>(null);
  const menuBtn = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    setMenu(false);
  }, [pg]);
  useEffect(() => {
    if (!menu) return;
    menuBox.current?.querySelector('[aria-current]')?.scrollIntoView({ block: 'center' });
    const onDown = (e: PointerEvent) => {
      const el = e.target as Node;
      if (!menuBox.current?.contains(el) && !menuBtn.current?.contains(el)) setMenu(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        setMenu(false);
        menuBtn.current?.focus();
      }
    };
    addEventListener('pointerdown', onDown);
    /* capture: runs before the full-screen fallback's Esc, which then leaves it alone */
    addEventListener('keydown', onKey, true);
    return () => {
      removeEventListener('pointerdown', onDown);
      removeEventListener('keydown', onKey, true);
    };
  }, [menu]);

  /* "Tanya tentang slide ini" (components/SlideAsk.tsx): closes on Esc, and when another chapter opens */
  const [asking, setAsking] = useState(false);
  const askBtn = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    setAsking(false);
  }, [pg]);
  useEffect(() => {
    if (!asking) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      e.preventDefault();
      setAsking(false);
      askBtn.current?.focus();
    };
    addEventListener('keydown', onKey, true);
    return () => {
      removeEventListener('keydown', onKey, true);
    };
  }, [asking]);

  /* full screen: the button in the header, or F */
  const box = useRef<HTMLDivElement>(null);
  const full = useFullscreen(box, !split || active);

  /* keyboard: ← → PageUp PageDown Home End */
  const goRef = useRef(go);
  goRef.current = go;
  const iRef = useRef(i);
  iRef.current = i;
  useEffect(() => {
    if (!n || (split && !active)) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || busy(e)) return;
      const to =
        e.key === 'ArrowRight' || e.key === 'PageDown'
          ? iRef.current + 1
          : e.key === 'ArrowLeft' || e.key === 'PageUp'
            ? iRef.current - 1
            : e.key === 'Home'
              ? 0
              : e.key === 'End'
                ? n - 1
                : null;
      if (to === null) return;
      e.preventDefault();
      goRef.current(to);
    };
    addEventListener('keydown', onKey);
    return () => {
      removeEventListener('keydown', onKey);
    };
  }, [n, split, active]);

  /* swipe left / right; not when it starts on code or a table, which scroll sideways themselves */
  const touch = useRef<{ x: number; y: number } | null>(null);
  const onTouchStart = (e: TouchEvent) => {
    const el = e.target as HTMLElement;
    touch.current = e.touches.length === 1 && !el.closest('.pre, .tbl, pre, .a-stage') ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null;
  };
  const onTouchEnd = (e: TouchEvent) => {
    const s = touch.current;
    touch.current = null;
    if (!s) return;
    const dx = e.changedTouches[0].clientX - s.x,
      dy = e.changedTouches[0].clientY - s.y;
    if (Math.abs(dx) > 60 && Math.abs(dx) > 1.6 * Math.abs(dy)) go(i + (dx < 0 ? 1 : -1));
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

  /* Fill the screen exactly, like the example project viewer (components/ProjectView.tsx):
     one panel = window minus top bar 60, main padding 16+16, footer 44; split = the panel minus its bar 50
     and padding 24+40 (and the 52px tabs up to 1180px). */
  const height = split
    ? 'h-[calc(100dvh_-_220px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))] max-wide:h-[calc(100dvh_-_272px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))]'
    : 'h-[calc(100dvh_-_136px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))]';
  const NAV =
    'inline-flex h-11 min-w-11 flex-none cursor-pointer items-center justify-center gap-2 rounded-[10px] px-4 font-sans text-[14px] font-semibold no-underline transition-colors duration-100 motion-reduce:transition-none max-phone:px-3';
  const ghost = 'border border-line bg-bg text-ink hover:border-acc hover:text-acc-ink';
  const solid = 'border border-transparent bg-acc text-tile-ink hover:brightness-110';
  const off = 'pointer-events-none border border-line bg-bg text-mute opacity-45';

  const first = i === 0,
    last = i === n - 1;

  return (
    <div ref={box} className={cx('mx-auto flex min-h-[380px] flex-col', full.on ? FULL : cx('max-w-[1100px]', height))} style={col.style}>
      <div className="relative flex min-h-0 flex-1 flex-col overflow-hidden rounded-xl border border-line bg-bg shadow-[0_14px_34px_-22px_var(--shadow)]">
        {/* progress */}
        <div className="h-[4px] flex-none bg-[color:color-mix(in_srgb,var(--acc)_16%,var(--bg))]" aria-hidden>
          <div
            className="h-full rounded-r-full bg-acc transition-[width] duration-300 motion-reduce:transition-none"
            style={{ width: n ? ((i + 1) / n) * 100 + '%' : '0%' }}
          />
        </div>

        {/* chapter and slide title */}
        <header className="flex-none border-b border-line px-[clamp(16px,4vw,40px)] pt-3 pb-3">
          <div className="mb-1 flex min-w-0 items-center gap-2 text-[13px] text-mute">
            <a
              className="inline-flex flex-none items-center gap-[6px] font-semibold text-acc-ink no-underline before:h-[9px] before:w-[9px] before:rounded-[2px] before:bg-acc"
              href={href(col.id)}
            >
              {colTitle(col, lang)}
            </a>
            <span aria-hidden>·</span>
            <span className="min-w-0 flex-1 truncate">{title}</span>
            <button
              ref={askBtn}
              type="button"
              aria-expanded={asking}
              title={A[lang].sTitle}
              onClick={() => {
                setMenu(false);
                setAsking((v) => !v);
              }}
              className={cx(
                '-my-1 inline-flex h-8 flex-none cursor-pointer items-center gap-[6px] rounded-md border px-[10px] font-sans text-[13px] font-semibold transition-colors duration-100 motion-reduce:transition-none',
                asking ? 'border-acc bg-acc text-tile-ink' : 'border-line bg-bg text-ink hover:border-acc hover:text-acc-ink',
              )}
            >
              <MessageCircleQuestionMark className="h-4 w-4" aria-hidden />
              <span className="max-phone:hidden">{A[lang].sBtn}</span>
            </button>
            <button
              type="button"
              aria-pressed={full.on}
              aria-label={full.on ? t.unfull : t.full}
              title={full.on ? t.unfull : t.full}
              onClick={full.toggle}
              className="-my-1 grid h-8 w-8 flex-none cursor-pointer place-items-center rounded-md border border-line bg-bg text-mute transition-colors duration-100 hover:border-acc hover:text-acc-ink motion-reduce:transition-none"
            >
              {full.on ? <Minimize2 className="h-4 w-4" aria-hidden /> : <Maximize2 className="h-4 w-4" aria-hidden />}
            </button>
          </div>
          <h1
            className="m-0 font-display text-[clamp(20px,2.6vw,30px)] leading-[1.15] font-semibold tracking-[-0.015em] [&_code]:rounded-[6px] [&_code]:bg-[color:color-mix(in_srgb,var(--acc)_12%,var(--bg))] [&_code]:px-[.3em] [&_code]:font-mono [&_code]:text-[.85em] [&_code]:text-acc-ink"
            dangerouslySetInnerHTML={{ __html: slide ? titleHtml : title }}
          />
        </header>

        {/* the slide */}
        <div
          ref={body}
          className="min-h-0 flex-1 overflow-auto px-[clamp(16px,4vw,40px)] py-5 outline-none"
          tabIndex={-1}
          onTouchStart={onTouchStart}
          onTouchEnd={onTouchEnd}
        >
          {/* full screen: the slide uses the whole width (paragraphs too, which normally stop at 70ch) */}
          <div className={cx('mx-auto', full.on ? 'max-w-none [&_.md_li]:max-w-none [&_.md_p]:max-w-none' : 'max-w-[860px]')}>
            {i === 0 && fallback && <p className="mt-0 mb-5 rounded-lg bg-brand-bg px-[14px] py-[10px] text-[14px] text-ink">{t.fallback}</p>}
            {resumed === i && (
              <p className="mt-0 mb-5 flex flex-wrap items-center gap-x-3 gap-y-2 rounded-lg bg-brand-bg px-[14px] py-[10px] text-[14px] text-ink">
                <span className="min-w-0 flex-1">{t.resumed(i + 1, n)}</span>
                <button type="button" className="cursor-pointer rounded-md border border-line bg-bg px-3 py-1 font-sans text-[13px] font-semibold text-ink hover:border-acc hover:text-acc-ink" onClick={() => go(0)}>
                  {t.fromStart}
                </button>
              </p>
            )}
            {i === 0 && md != null && hasGin(pg) && (
              <p className="mt-0 mb-5 rounded-lg border border-line px-[14px] py-[10px] text-[14px] text-mute">{t.fwNote(fw === 'gin' ? 'Gin' : 'Fiber')}</p>
            )}
            {slide ? (
              <div key={i} className={cx('md', dir)} onClick={onCopy} dangerouslySetInnerHTML={{ __html: html }} />
            ) : failed ? (
              <div className="md">
                <p>{t.pageErr}</p>
                <button type="button" className={cx(NAV, ghost)} onClick={onRetry}>
                  {t.retry}
                </button>
              </div>
            ) : (
              <p className="m-0 text-[15px] text-mute">{t.loadingPage}</p>
            )}
            {i === 0 && n > 1 && <p className="mt-8 mb-0 text-[13px] text-mute max-phone:hidden">{t.slideKeys}</p>}
          </div>
        </div>

        {/* the list of slides, over the slide */}
        {menu && (
          <div
            ref={menuBox}
            className="absolute inset-x-3 bottom-[68px] z-10 flex max-h-[min(70%,520px)] flex-col overflow-hidden rounded-xl border border-line bg-bg shadow-[0_18px_40px_-12px_var(--shadow)] min-[641px]:right-auto min-[641px]:left-1/2 min-[641px]:w-[min(560px,calc(100%_-_24px))] min-[641px]:-translate-x-1/2"
          >
            <div className="flex flex-none items-center gap-2 border-b border-line py-2 pr-2 pl-4">
              <b className="flex-1 font-display text-[15px]">{t.slideList}</b>
              <span className="font-mono text-[12px] text-mute">{n}</span>
              <button
                type="button"
                aria-label={t.gClose}
                title={t.gClose}
                onClick={() => setMenu(false)}
                className="grid h-8 w-8 cursor-pointer place-items-center rounded-md border-0 bg-transparent text-mute hover:bg-hover hover:text-ink"
              >
                <X className="h-4 w-4" aria-hidden />
              </button>
            </div>
            <ol className="m-0 min-h-0 flex-1 list-none overflow-auto p-[6px]">
              {slides.map((s, k) => (
                <li key={k}>
                  <button
                    type="button"
                    aria-current={k === i ? 'true' : undefined}
                    onClick={() => {
                      go(k);
                      setMenu(false);
                    }}
                    className={cx(
                      'grid w-full cursor-pointer grid-cols-[34px_minmax(0,1fr)] items-baseline gap-1 rounded-lg border-0 px-2 py-[7px] text-left font-sans text-[14px] leading-[1.35]',
                      k === i ? 'bg-acc/22 font-semibold text-acc-ink' : 'bg-transparent text-ink hover:bg-hover',
                    )}
                  >
                    <span className="font-mono text-[12px] text-mute">{String(k + 1).padStart(2, '0')}</span>
                    <span className="[&_code]:font-mono [&_code]:text-[.9em]" dangerouslySetInnerHTML={{ __html: renderInline(s.title) }} />
                  </button>
                </li>
              ))}
            </ol>
          </div>
        )}

        {/* previous / list / next */}
        {asking && <SlideAsk lang={lang} pg={pg} slide={slide} onClose={() => setAsking(false)} />}

        <nav aria-label={t.slideNav} className="flex flex-none items-center gap-2 border-t border-line px-3 py-[10px]">
          {first ? (
            prevPg ? (
              <a className={cx(NAV, ghost)} href={href(col.id, prevPg.id)} title={pgTitle(prevPg, lang)}>
                <ArrowLeft className="h-4 w-4" aria-hidden />
                <span className="max-phone:hidden">{t.prev}</span>
              </a>
            ) : (
              <span className={cx(NAV, off)} aria-hidden>
                <ArrowLeft className="h-4 w-4" />
                <span className="max-phone:hidden">{t.prev}</span>
              </span>
            )
          ) : (
            <button type="button" className={cx(NAV, ghost)} onClick={() => go(i - 1)}>
              <ArrowLeft className="h-4 w-4" aria-hidden />
              <span className="max-phone:hidden">{t.prev}</span>
            </button>
          )}

          <button
            ref={menuBtn}
            type="button"
            aria-expanded={menu}
            aria-label={n ? t.slideOf(i + 1, n) + ' — ' + t.slideList : t.slideList}
            title={t.slideList}
            disabled={!n}
            onClick={() => {
              setAsking(false);
              setMenu((v) => !v);
            }}
            className={cx(NAV, 'mx-auto min-w-[112px] font-mono', menu ? 'border border-acc bg-acc/22 text-acc-ink' : ghost)}
          >
            <ListOrdered className="h-4 w-4" aria-hidden />
            {n ? (
              <span>
                {i + 1} <span className="text-mute">/ {n}</span>
              </span>
            ) : (
              '–'
            )}
          </button>

          {last ? (
            nextPg ? (
              <a className={cx(NAV, solid)} href={href(col.id, nextPg.id)} title={pgTitle(nextPg, lang)}>
                <span className="max-phone:hidden">{t.next}</span>
                <ArrowRight className="h-4 w-4" aria-hidden />
              </a>
            ) : (
              <span className={cx(NAV, off)} aria-hidden>
                <span className="max-phone:hidden">{t.next}</span>
                <ArrowRight className="h-4 w-4" />
              </span>
            )
          ) : (
            <button type="button" className={cx(NAV, solid)} onClick={() => go(i + 1)} disabled={!n}>
              <span className="max-phone:hidden">{t.next}</span>
              <ArrowRight className="h-4 w-4" aria-hidden />
            </button>
          )}
        </nav>
      </div>
    </div>
  );
}
