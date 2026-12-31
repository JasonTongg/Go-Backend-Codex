'use client';
/* The whole docs app. Routing is on the URL hash (#caching--pengantar) so it works on any static host.
   Split view puts two pages side by side: the hash then holds both, left|right (#redis--pengantar|mysql--join). */
import { Fragment, useCallback, useEffect, useMemo, useRef, useState, type ReactNode, type RefObject } from 'react';
import { flushSync } from 'react-dom';
import { A, T, type Lang } from '@/lib/i18n';
import {
  buildDocs, colTitle, forFw, paint, groups, href, joinHash, kids, loadManifest, loadTexts, navTitle, pageText, parseHash, pgTitle, setNavigate, splitHash,
  topLevel,
  store, type Col, type Fw, type Page,
} from '@/lib/docs';
import SearchBox from './SearchBox';
import AskPanel from './AskPanel';
import { DocsCtx } from './DocsCtx';
import { DocPage, Done, Home, MSG, Overview, PaneCtx, Retry, saveSpot } from './Views';
import { colShare, pageKey, useProgress } from '@/lib/progress';
import { ArrowLeftRight, Columns2, House, Menu, MessageCircleQuestionMark, Moon, Sun, X } from 'lucide-react';
import { Logo } from './Logo';
import { FwSwitch } from './FwSwitch';
import { ProjectView } from './ProjectView';
import Credit from './Credit';
import { cx } from './cx';

type Docs = { cols: Col[]; pages: Page[] };
type Side = 'L' | 'R';
type Route = { c: string | null; p: string | null };

const PANE_BTN =
  'grid h-8 w-8 flex-none cursor-pointer place-items-center rounded-[7px] border border-line bg-bg text-mute hover:border-brand hover:text-brand';

/* One panel of the split view. It scrolls on its own; clicking or typing in it makes it the active panel,
   the one the sidebar, the top search and Tanya open pages in. On a tablet or phone only the active panel
   shows, with tabs above to switch; both stay mounted so each keeps its scroll position. */
function Pane({
  side, active, label, onActive, bar, children,
}: {
  side: Side; active: boolean; label: string; onActive: () => void; bar: ReactNode; children: ReactNode;
}) {
  const box = useRef<HTMLElement>(null);
  const toTop = useCallback(() => {
    const el = box.current;
    if (!el) return;
    el.scrollTop = 0;
    /* stacked panels scroll with the window: bring this panel's top back into view if it went above */
    if (el.scrollHeight <= el.clientHeight && el.getBoundingClientRect().top < 0) el.scrollIntoView();
  }, []);
  const ctx = useMemo(() => ({ split: true, toTop, side, active }), [toTop, side, active]);
  return (
    <section
      ref={box}
      data-pane={side}
      aria-label={label}
      onPointerDown={onActive}
      onFocusCapture={onActive}
      className={cx(
        'h-[calc(100vh_-_104px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))] min-w-0 scroll-mt-[60px] overflow-auto',
        side === 'L' && 'border-r border-line max-wide:border-r-0',
        /* up to 1180px two columns would be too narrow (the sidebar takes 320px): both panels share one cell
           under the tabs; the hidden one keeps its scroll position (visibility, not display) */
        'max-wide:col-start-1 max-wide:row-start-2 max-wide:h-[calc(100dvh_-_104px_-_52px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))]',
        !active && 'max-wide:invisible max-wide:pointer-events-none',
      )}
    >
      <div
        className={cx(
          'sticky top-0 z-10 flex items-center gap-2 border-b-2 bg-bg/85 px-3 py-2 backdrop-blur-md',
          active ? 'border-brand' : 'border-line',
        )}
      >
        {bar}
      </div>
      <div className="px-[max(3vw,16px)] pt-6 pb-10">
        <PaneCtx.Provider value={ctx}>{children}</PaneCtx.Provider>
      </div>
    </section>
  );
}

const isDark = () =>
  document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches;

/* the language and theme switches: a pill with a sliding knob */
const SWITCH =
  'relative flex h-[34px] flex-none cursor-pointer items-center rounded-full border border-line p-0 transition-[background,border-color] duration-200 hover:border-brand focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand motion-reduce:transition-none';
const KNOB =
  'absolute top-[3px] left-[3px] grid h-[26px] place-items-center rounded-full bg-bg text-brand shadow-[0_1px_3px_var(--shadow)] transition-[translate] duration-200 motion-reduce:transition-none';
const LANG_LABEL = 'relative flex-1 text-center font-sans text-[12px] leading-none font-semibold transition-colors duration-200';

/* localStorage key of the Fiber/Gin choice; layout.tsx reads it too, before first paint */
export const FW_KEY = 'framework';

export default function Codex() {
  const [lang, setLang] = useState<Lang>('id');
  /* the web framework of the code examples (Gin by default, or Fiber); fwRef lets start() read the saved one */
  const [fw, setFw] = useState<Fw>('gin');
  const fwRef = useRef<Fw>('gin');
  const [docs, setDocs] = useState<Docs | null>(null);
  const [failed, setFailed] = useState(false);
  const [ready, setReady] = useState(false);
  const [hash, setHash] = useState('');
  const [dark, setDark] = useState(false);
  const [drawer, setDrawer] = useState(false);
  const [askOpen, setAskOpen] = useState(false);
  const [openCols, setOpenCols] = useState<Set<string>>(new Set());
  /* the hash on screen, for telling whether a hash change opens another chapter (null before the first) */
  const shownHash = useRef<string | null>(null);
  const prog = useProgress();
  const [jumpTick, setJumpTick] = useState({ L: 0, R: 0 });
  const [active, setActive] = useState<Side>('L');
  const activeRef = useRef<Side>('L');
  /* a heading to scroll to once a chapter opens, one per panel */
  const pendL = useRef<string | null>(null);
  const pendR = useRef<string | null>(null);
  const topSearch = useRef<HTMLInputElement>(null);
  const homeSearch = useRef<HTMLInputElement>(null);
  const t = T[lang],
    a = A[lang];

  /* Loads the collection list, then the open chapter, then every chapter (for search). Each request is
     retried a few times; if the list still fails, the page shows a "try again" button that calls this
     again, so a hiccup of the host never needs a page reload. */
  const start = useCallback(async (l: Lang) => {
    setFailed(false);
    let man;
    try {
      man = await loadManifest();
    } catch {
      setFailed(true);
      return;
    }
    const d = buildDocs(man.collections, fwRef.current);
    setDocs(d);
    /* loaded fine: allow app/error.tsx one automatic reload again after a future update */
    try {
      sessionStorage.removeItem('chunk-reload');
    } catch {
      /* ignore */
    }
    /* fetch the chapter in the URL before the rest, so it is not queued behind them */
    const { c, p } = parseHash('#' + splitHash(location.hash).l);
    const open = d.pages.find((x) => x.col.id === c && x.id === p);
    if (open) await pageText(open, l, fwRef.current).catch(() => {});
    if (await loadTexts(d.pages, l, fwRef.current)) setReady(true);
  }, []);

  /* Boot: saved preferences, then start() */
  useEffect(() => {
    const l: Lang = store.get('lang') === 'en' ? 'en' : 'id';
    setLang(l);
    /* key renamed from 'fw' when Gin became the default, so every reader starts on Gin once */
    const f: Fw = store.get(FW_KEY) === 'fiber' ? 'fiber' : 'gin';
    fwRef.current = f;
    setFw(f);
    setDark(isDark());
    try {
      setOpenCols(new Set(JSON.parse(store.get('openCols') || '[]')));
    } catch {
      /* ignore */
    }
    const readHash = () => {
      /* old #/collection/page links become #collection--page */
      if (location.hash.startsWith('#/')) {
        const { c, p } = parseHash(location.hash);
        if (c) {
          location.replace(href(c, p || undefined));
          return;
        }
      }
      const next = location.hash;
      /* Another chapter or collection animates in (the View Transitions API, see ::view-transition in
         globals.css). Not in split view, not between files of one project (its file list stays put),
         not for less motion, and not where the browser lacks it. */
      const a = splitHash(shownHash.current ?? ''),
        b = splitHash(next);
      const from = parseHash('#' + a.l),
        to = parseHash('#' + b.l);
      const animate =
        shownHash.current !== null &&
        typeof document.startViewTransition === 'function' &&
        a.r === null &&
        b.r === null &&
        (from.c !== to.c || from.p !== to.p) &&
        !(from.c === to.c && document.querySelector('.pj')) &&
        !matchMedia('(prefers-reduced-motion: reduce)').matches;
      shownHash.current = next;
      if (animate) {
        document.startViewTransition(() => {
          flushSync(() => setHash(next));
        });
      } else setHash(next);
    };
    readHash();
    addEventListener('hashchange', readHash);
    const mq = matchMedia('(prefers-color-scheme: dark)');
    const onScheme = () => setDark(isDark());
    mq.addEventListener?.('change', onScheme);
    start(l);
    return () => {
      removeEventListener('hashchange', readHash);
      mq.removeEventListener?.('change', onScheme);
    };
  }, []);

  /* When the collection list failed to load: try again by itself once the connection is back */
  useEffect(() => {
    if (!failed) return;
    const again = () => start(lang);
    addEventListener('online', again);
    return () => removeEventListener('online', again);
  }, [failed, lang, start]);

  /* Keyboard: / or Ctrl+K focuses search, Escape closes the ask panel */
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = /INPUT|TEXTAREA/.test(document.activeElement?.tagName || '');
      if ((e.key === '/' && !typing) || (e.key === 'k' && (e.metaKey || e.ctrlKey))) {
        e.preventDefault();
        const q = topSearch.current;
        (q?.offsetParent ? q : homeSearch.current)?.focus();
      }
      if (e.key === 'Escape') setAskOpen(false);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  const { l: hashL, r: hashR } = splitHash(hash);
  const split = hashR !== null;
  const act: Side = split ? active : 'L';
  const find = (rt: Route) => {
    const c = docs?.cols.find((x) => x.id === rt.c) || null;
    const p = (c && rt.p && docs?.pages.find((x) => x.col === c && x.id === rt.p)) || null;
    return { c, p };
  };
  const routeL = parseHash('#' + hashL);
  const routeR = split ? parseHash('#' + hashR) : routeL;
  /* the active panel drives the sidebar highlight, the site colour, the tab title and Tanya's "this page" */
  const route = act === 'R' ? routeR : routeL;
  const { c: col, p: pg } = find(route);
  /* what the home page, menus, search and ask list: collections tied to the other framework are left out */
  const shown = useMemo(() => (docs ? forFw(docs.cols, docs.pages, fw) : null), [docs, fw]);

  const pick = useCallback((p: Side) => {
    activeRef.current = p;
    setActive(p);
  }, []);

  /* Opens a page. In split view it replaces only one panel (the active one unless told) and keeps the other. */
  const go = useCallback(
    (target: string, pane?: Side) => {
      const { l, r } = splitHash(location.hash);
      if (r === null) {
        location.hash = target;
        return;
      }
      const side = pane || activeRef.current;
      const t = splitHash(target).l;
      pick(side);
      location.hash = joinHash(side === 'L' ? t : l, side === 'R' ? t : r);
    },
    [pick],
  );
  useEffect(() => {
    setNavigate(go);
  }, [go]);

  /* In split view every in-app link opens in the panel it sits in; links outside the panels (sidebar,
     logo, top search) open in the active panel. Links that handle themselves are marked and skipped. */
  useEffect(() => {
    if (!split) return;
    const onClick = (e: globalThis.MouseEvent) => {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const link = (e.target as Element | null)?.closest?.('a[href^="#"]') as HTMLAnchorElement | null;
      if (!link || link.target || link.hasAttribute('data-local') || link.closest('[data-own-nav]')) return;
      e.preventDefault();
      const box = link.closest('[data-pane]') as HTMLElement | null;
      go(link.getAttribute('href')!, (box?.dataset.pane as Side | undefined) || undefined);
    };
    document.addEventListener('click', onClick, true);
    return () => document.removeEventListener('click', onClick, true);
  }, [split, go]);

  /* The chapter that stays on screen keeps its reading position (see saveSpot in Views.tsx) */
  const keepSpot = (from: string, box: string) => {
    const { c, p } = parseHash('#' + from);
    if (c && p) saveSpot(document.querySelector(box + ' .md'), c + '--' + p, 'L');
  };
  const toggleSplit = () => {
    const { l, r } = splitHash(location.hash);
    if (r === null) {
      /* open the same page on the right; pick something else there from its menu */
      keepSpot(l, 'main');
      pick('R');
      location.hash = joinHash(l, l);
    } else {
      const keep = activeRef.current === 'R' ? r : l;
      keepSpot(keep, `[data-pane="${activeRef.current}"]`);
      pick('L');
      location.hash = '#' + keep;
    }
  };

  /* The site colour follows the open collection: logo, switches, buttons, links and the main background
     glow all read --theme / --theme-ink (see globals.css). On the home page it goes back to the default of
     the framework: data-fw picks it in globals.css (dark sky for Gin, sky for Fiber). col is painted in place
     by switchFw, so fw is a dependency too. */
  useEffect(() => {
    document.documentElement.dataset.fw = fw;
    const s = document.documentElement.style;
    if (col) {
      s.setProperty('--theme', col.tone[0]);
      s.setProperty('--theme-ink', col.tone[1]);
      s.setProperty('--theme-dk', col.tone[2] || col.tone[0]);
    } else {
      s.removeProperty('--theme');
      s.removeProperty('--theme-ink');
      s.removeProperty('--theme-dk');
    }
  }, [col, fw]);

  /* Every navigation closes the phone drawer */
  useEffect(() => {
    setDrawer(false);
  }, [hash]);

  /* while the phone drawer is open the page behind it does not scroll */
  useEffect(() => {
    document.documentElement.style.overflow = drawer ? 'hidden' : '';
  }, [drawer]);

  useEffect(() => {
    document.title = pg ? pgTitle(pg, lang) + ' · ' + colTitle(pg.col, lang) : col ? colTitle(col, lang) + ' · ' + t.site : t.site;
  }, [pg, col, lang, t.site]);

  const switchLang = async () => {
    const l: Lang = lang === 'en' ? 'id' : 'en';
    store.set('lang', l);
    setLang(l);
    if (!docs) return;
    /* the open chapter switches as soon as its own file arrives (DocPage loads it);
       search and ask wait for the full set in the new language */
    setReady(false);
    if (pg) await pageText(pg, l, fw).catch(() => {});
    if (await loadTexts(docs.pages, l, fw)) setReady(true);
  };

  /* Fiber or Gin: chapters with web code have a copy for each; the rest stay the same */
  const switchFw = async () => {
    const f: Fw = fw === 'gin' ? 'fiber' : 'gin';
    store.set(FW_KEY, f);
    fwRef.current = f;
    if (docs) paint(docs.cols, f);
    setFw(f);
    if (!docs) return;
    /* a panel showing a collection of the other framework moves to the collection that replaces it,
       on the page with the same id when there is one */
    /* null = the collection only exists for the other framework and has no counterpart */
    const swap = (h: string) => {
      const { c, p } = find(parseHash('#' + h));
      if (!c?.fw || c.fw === f) return h;
      if (!c.alt) return null;
      const to = docs.pages.find((x) => x.col.id === c.alt && x.id === p?.id);
      return href(c.alt, to?.id).slice(1);
    };
    const sl = swap(hashL),
      sr = hashR === null ? null : swap(hashR);
    /* left without a counterpart: the right pane moves over, or home; right without one: close it */
    const nl = sl ?? (hashR === null ? '' : sr ?? ''),
      nr = sl === null ? null : sr;
    if (nl !== hashL || nr !== hashR) location.hash = joinHash(nl, nr);
    setReady(false);
    if (pg) await pageText(pg, lang, f).catch(() => {});
    if (await loadTexts(docs.pages, lang, f)) setReady(true);
  };

  const switchTheme = () => {
    const n = isDark() ? 'light' : 'dark';
    document.documentElement.dataset.theme = n;
    store.set('theme', n);
    setDark(n === 'dark');
  };

  const toggleCol = (id: string, open: boolean) =>
    setOpenCols((s) => {
      if (s.has(id) === open) return s;
      const n = new Set(s);
      if (open) n.add(id);
      else n.delete(id);
      store.set('openCols', JSON.stringify([...n]));
      return n;
    });

  const openAsk = () => {
    setDrawer(false);
    setAskOpen(true);
  };

  /* for a slide's "Tanya" panel (components/DocsCtx.ts): the same pages Tanya searches */
  const docsInfo = useMemo(
    () => (shown ? { pages: shown.pages, cols: shown.cols, ready, go: (t: string, h: string | null) => goRef.current(t, h) } : null),
    [shown, ready],
  );
  const goFromAsk = useCallback(
    (target: string, heading: string | null) => {
      const side: Side = splitHash(location.hash).r === null ? 'L' : activeRef.current;
      (side === 'L' ? pendL : pendR).current = heading;
      const before = location.hash;
      go(target, side);
      /* same page already open: scroll to the heading without a navigation */
      if (location.hash === before) setJumpTick((j) => ({ ...j, [side]: j[side] + 1 }));
      if (matchMedia('(max-width:900px)').matches) setAskOpen(false);
    },
    [go],
  );
  const goRef = useRef(goFromAsk);
  goRef.current = goFromAsk;

  const view = (rt: Route, pend: RefObject<string | null>, tick: number, side: Side) => {
    const { c, p } = find(rt);
    if (failed) return <Retry text={t.err} label={t.retry} onRetry={() => start(lang)} />;
    if (!docs) return <p className={MSG}>{t.loading}</p>;
    if (c?.kind === 'project')
      return <ProjectView lang={lang} fw={fw} col={c} pages={docs.pages.filter((x) => x.col === c)} pg={p} />;
    if (p) return <DocPage lang={lang} fw={fw} pg={p} pages={docs.pages} pendingH={pend} jumpTick={tick} />;
    if (c) return <Overview lang={lang} col={c} pages={docs.pages} sub={kids(shown!.cols, c.id)} />;
    return (
      <Home lang={lang} cols={shown!.cols} pages={shown!.pages} ready={ready} onAsk={openAsk} searchRef={side === 'L' ? homeSearch : undefined} />
    );
  };

  /* the bar on top of a panel: which side, a page menu, swap sides, close */
  const paneBar = (side: Side, part: string) => (
    <>
      <b className={cx('font-sans text-[12px] font-semibold tracking-[.06em] uppercase', side === act ? 'text-brand' : 'text-mute')}>
        {side === 'L' ? t.paneL : t.paneR}
      </b>
      <select
        className="h-8 min-w-0 flex-1 cursor-pointer rounded-[7px] border border-line bg-bg px-2 font-sans text-[13px] text-ink hover:border-brand focus-visible:outline-2 focus-visible:outline-brand"
        aria-label={t.pick}
        title={t.pick}
        value={part}
        onChange={(e) => go('#' + e.target.value, side)}
      >
        <option value="">{t.home}</option>
        {shown?.cols.map((c) => (
          <optgroup key={c.id} label={colTitle(c, lang)}>
            <option value={c.id}>{t.chList}</option>
            {shown.pages.filter((x) => x.col === c).map((x) => (
              <option key={x.id} value={c.id + '--' + x.id}>
                {String(x.n).padStart(2, '0') + '. ' + pgTitle(x, lang)}
              </option>
            ))}
          </optgroup>
        ))}
      </select>
      <button
        className={PANE_BTN}
        type="button"
        title={t.swap}
        aria-label={t.swap}
        onClick={() => {
          pick(act === 'L' ? 'R' : 'L');
          location.hash = joinHash(hashR || '', hashL);
        }}
      >
        <ArrowLeftRight className="h-4 w-4" aria-hidden />
      </button>
      <button
        className={PANE_BTN}
        type="button"
        title={t.closePane}
        aria-label={t.closePane}
        onClick={() => {
          pick('L');
          location.hash = '#' + (side === 'L' ? hashR : hashL);
        }}
      >
        <X className="h-4 w-4" aria-hidden />
      </button>
    </>
  );

  /* a known page in the hash, or the closest menu entry for it */
  const menuValue = (rt: Route) => {
    const { c, p } = find(rt);
    return p ? p.col.id + '--' + p.id : c ? c.id : '';
  };
  /* the short name on a phone tab */
  const tabTitle = (rt: Route) => {
    const { c, p } = find(rt);
    return p ? pgTitle(p, lang) : c ? colTitle(c, lang) : t.home;
  };

  return (
    <DocsCtx.Provider value={docsInfo}>
      <header className="topbar sticky top-[env(safe-area-inset-top,0px)] z-30 flex h-[60px] items-center gap-[10px] border-b border-line bg-bg/75 backdrop-blur-md pr-[max(16px,env(safe-area-inset-right,0px))] pl-[max(16px,env(safe-area-inset-left,0px))] after:absolute after:inset-x-0 after:-bottom-[2px] after:h-[3px] after:bg-[linear-gradient(90deg,#7fd3ee_0_20%,#ff9b8f_20%_36%,#93b0ff_36%_52%,#7fe0b5_52%_68%,#bfa2ff_68%_84%,#ffb877_84%_100%)] max-phone:gap-[6px] max-narrow:gap-1 max-narrow:pr-[max(8px,env(safe-area-inset-right,0px))] max-narrow:pl-[max(8px,env(safe-area-inset-left,0px))]">
        <button
          className="hidden h-10 w-10 flex-none cursor-pointer place-items-center rounded-[9px] border border-line bg-bg hover:border-brand hover:text-brand max-tablet:grid max-narrow:h-9 max-narrow:w-9"
          type="button"
          aria-label={t.menu}
          onClick={() => setDrawer((d) => !d)}
        >
          <Menu className="h-[18px] w-[18px]" aria-hidden />
        </button>
        <Logo />
        <SearchBox lang={lang} pages={shown?.pages || []} ready={ready} placeholder={t.ph} where="top" inputRef={topSearch} />
        <button
          className="inline-flex h-10 flex-none cursor-pointer items-center gap-[6px] rounded-[9px] border border-line bg-bg px-3 font-sans text-[14px] leading-[normal] font-semibold text-ink hover:border-brand hover:text-brand max-phone:px-[10px] max-narrow:h-9 max-narrow:px-2"
          type="button"
          title={a.open}
          aria-label={a.open}
          onClick={openAsk}
        >
          <MessageCircleQuestionMark className="h-[18px] w-[18px]" aria-hidden />
          <span className="max-[760px]:hidden">{a.btn}</span>
        </button>
        <button
          className={cx(
            'inline-flex h-10 flex-none cursor-pointer items-center gap-[6px] rounded-[9px] border px-3 font-sans text-[14px] leading-[normal] font-semibold hover:border-brand hover:text-brand max-phone:px-[10px] max-narrow:h-9 max-narrow:px-2',
            split ? 'border-brand bg-brand-bg text-brand' : 'border-line bg-bg text-ink',
          )}
          type="button"
          aria-pressed={split}
          title={split ? t.unsplit : t.splitTitle}
          aria-label={split ? t.unsplit : t.splitTitle}
          onClick={toggleSplit}
        >
          <Columns2 className="h-[18px] w-[18px]" aria-hidden />
          <span className="max-wide:hidden">{t.split}</span>
        </button>
        <button
          className={cx(SWITCH, 'w-20', lang === 'en' ? 'bg-brand-bg' : 'bg-hover')}
          type="button"
          role="switch"
          aria-checked={lang === 'en'}
          aria-label={t.langLabel}
          title={t.langLabel}
          onClick={switchLang}
        >
          <span className={cx(KNOB, 'w-[38px]', lang === 'en' && 'translate-x-[36px]')} />
          <b data-l="id" className={cx(LANG_LABEL, lang === 'id' ? 'text-brand' : 'text-mute')}>
            ID
          </b>
          <b data-l="en" className={cx(LANG_LABEL, lang === 'en' ? 'text-brand' : 'text-mute')}>
            EN
          </b>
        </button>
        <button
          className={cx(SWITCH, 'w-[62px]', dark ? 'bg-brand-p' : 'bg-hover')}
          type="button"
          role="switch"
          aria-checked={dark}
          aria-label={t.darkLabel}
          title={dark ? t.light : t.dark}
          onClick={switchTheme}
        >
          <span className={cx(KNOB, 'w-[26px]', dark && 'translate-x-[28px]')}>
            {dark ? <Moon className="h-[15px] w-[15px]" aria-hidden /> : <Sun className="h-[15px] w-[15px]" aria-hidden />}
          </span>
        </button>
      </header>
      <div className="grid grid-cols-[320px_minmax(0,1fr)] max-tablet:grid-cols-[minmax(0,1fr)]">
        <nav
          className={cx(
            'side-nav sticky top-[calc(60px_+_env(safe-area-inset-top,0px))] h-[calc(100vh_-_104px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))] overflow-auto border-r border-line bg-transparent pt-4 pr-3 pb-10 pl-[max(12px,env(safe-area-inset-left,0px))]',
            'max-tablet:fixed max-tablet:bottom-[calc(44px_+_env(safe-area-inset-bottom,0px))] max-tablet:bg-bg max-tablet:left-0 max-tablet:z-25 max-tablet:h-auto max-tablet:w-[min(330px,88vw)] max-tablet:transition-transform max-tablet:duration-200 motion-reduce:transition-none',
            drawer ? 'max-tablet:translate-x-0' : 'max-tablet:-translate-x-[105%]',
          )}
        >
          {/* Fiber or Gin: first thing in the sidebar so the choice is easy to see */}
          <p className="mx-2 mt-0 mb-[6px] font-sans text-[11px] leading-[1.2] font-semibold tracking-[.08em] text-mute uppercase">{t.fwHead}</p>
          <div className="mb-4">
            <FwSwitch fw={fw} label={t.fwHead} onPick={(f) => f !== fw && switchFw()} />
          </div>
          {docs && (
            <>
              <a
                className={cx(
                  'flex items-center gap-2 rounded-lg p-2 text-[14px] font-semibold no-underline',
                  route.c ? 'text-ink hover:bg-hover' : 'bg-brand-bg text-brand',
                )}
                href="#"
              >
                <House className="h-4 w-4" aria-hidden />
                {t.home}
              </a>
              {groups(topLevel(shown!.cols), lang).map((g) => (
                <Fragment key={g.key}>
                  <p className="mx-2 mt-[18px] mb-[2px] font-sans text-[11px] leading-[1.2] font-semibold tracking-[.08em] text-mute uppercase">{g.name}</p>
                  {g.cols.map((c) => {
                    /* collections shown inside this one, after its own chapters (manifest `parent`) */
                    const sub = kids(shown!.cols, c.id);
                    return (c.kind === 'project' || c.pages.length === 1) && !sub.length ? (
                      /* A project opens straight into its editor view (files are picked there, not here);
                         a collection with one chapter opens straight into that chapter: no dropdown */
                      <a
                        key={c.id}
                        href={c.kind === 'project' ? href(c.id) : href(c.id, c.pages[0].id)}
                        style={c.style}
                        className={cx(
                          'mt-[6px] flex items-center gap-[10px] rounded-lg p-2 font-sans text-[14px] leading-[1.3] font-semibold no-underline',
                          c.id === route.c ? 'bg-acc/26 text-acc-ink' : 'text-ink hover:bg-hover',
                        )}
                      >
                        <i className="ml-[22px] h-[10px] w-[10px] flex-none rounded-[2px] bg-acc" />
                        {colTitle(c, lang)}
                        {c.kind === 'project' && (
                          <span className="ml-auto font-mono text-[12px] leading-[normal] font-normal text-mute">{c.pages.length}</span>
                        )}
                      </a>
                    ) : (
                    <details
                      key={c.id}
                      className="group mt-[6px]"
                      style={c.style}
                      open={openCols.has(c.id) || c.id === route.c || sub.some((k) => k.id === route.c)}
                      onToggle={(e) => toggleCol(c.id, e.currentTarget.open)}
                    >
                      <summary className="flex cursor-pointer list-none items-center gap-[10px] rounded-lg p-2 font-sans text-[14px] leading-[1.3] font-semibold text-ink select-none hover:bg-hover [&::-webkit-details-marker]:hidden before:mr-[2px] before:ml-1 before:h-[6px] before:w-[6px] before:flex-none before:-rotate-45 before:border-r-[1.5px] before:border-b-[1.5px] before:border-mute before:transition-[rotate] before:duration-150 group-open:before:rotate-45 motion-reduce:before:transition-none">
                        <i className="h-[10px] w-[10px] flex-none rounded-[2px] bg-acc" />
                        {colTitle(c, lang)}
                        <span className="ml-auto font-mono text-[12px] leading-[normal] font-normal text-mute">{c.pages.length + sub.length}</span>
                      </summary>
                      <ol className="m-0 list-none px-0 pt-[2px] pb-2">
                        {docs.pages.filter((x) => x.col === c).map((x) => {
                          const cur = c.id === route.c && x.id === route.p;
                          return (
                            <li key={x.id}>
                              <a
                                href={href(c.id, x.id)}
                                className={cx(
                                  'ml-3 grid grid-cols-[24px_1fr_auto] items-start gap-1 px-2 py-[6px] text-[14px] leading-[1.4] no-underline',
                                  cur
                                    ? 'border-l-[3px] border-acc-ink bg-acc/26 font-semibold text-acc-ink'
                                    : 'border-l border-line text-mute hover:bg-hover hover:text-ink',
                                )}
                              >
                                <span className="font-mono text-[12px] leading-[1.65] opacity-75">{String(x.n).padStart(2, '0')}</span>
                                {pgTitle(x, lang)}
                                <span className="pt-[1px] [&>span.grid]:h-4 [&>span.grid]:w-4">
                                  <Done lang={lang} v={prog.read[pageKey(x)] ?? 0} />
                                </span>
                              </a>
                            </li>
                          );
                        })}
                        {sub.map((k, i) => (
                          <li key={k.id}>
                            <a
                              href={href(k.id)}
                              className={cx(
                                'ml-3 grid grid-cols-[24px_1fr_auto] items-start gap-1 px-2 py-[6px] text-[14px] leading-[1.4] no-underline',
                                k.id === route.c
                                  ? 'border-l-[3px] border-acc-ink bg-acc/26 font-semibold text-acc-ink'
                                  : 'border-l border-line text-mute hover:bg-hover hover:text-ink',
                              )}
                            >
                              <span className="font-mono text-[12px] leading-[1.65] opacity-75">{String(c.pages.length + i + 1).padStart(2, '0')}</span>
                              {navTitle(k, lang)}
                              <span className="pt-[1px] [&>span.grid]:h-4 [&>span.grid]:w-4">
                                <Done lang={lang} v={colShare(prog, k).pct / 100} />
                              </span>
                            </a>
                          </li>
                        ))}
                      </ol>
                    </details>
                    );
                  })}
                </Fragment>
              ))}
            </>
          )}
        </nav>
        <div
          className={drawer ? 'hidden max-tablet:fixed max-tablet:inset-0 max-tablet:z-24 max-tablet:block max-tablet:bg-black/35' : 'hidden'}
          onClick={() => setDrawer(false)}
        />
        {split ? (
          <main className="grid min-w-0 grid-cols-2 pr-[env(safe-area-inset-right,0px)] pb-[calc(44px_+_env(safe-area-inset-bottom,0px))] max-wide:grid-cols-1">
            {/* up to 1180px: tabs to switch between the two panels */}
            <div className="col-span-2 hidden border-b border-line bg-bg max-wide:col-span-1 max-wide:block">
              <div className="grid h-[52px] grid-cols-2 gap-1.5 p-1.5" role="tablist">
                {(['L', 'R'] as const).map((s) => (
                  <button
                    key={s}
                    type="button"
                    role="tab"
                    aria-selected={act === s}
                    onClick={() => pick(s)}
                    className={cx(
                      'min-w-0 cursor-pointer rounded-[9px] border-2 px-2 text-left text-[13px] leading-tight',
                      act === s ? 'border-brand bg-brand-bg text-ink' : 'border-line bg-bg text-mute',
                    )}
                  >
                    <b className="block text-[10px] tracking-wide uppercase">{s === 'L' ? t.paneL : t.paneR}</b>
                    <span className="block truncate font-semibold">{tabTitle(s === 'L' ? routeL : routeR)}</span>
                  </button>
                ))}
              </div>
            </div>
            <Pane side="L" active={act === 'L'} label={t.paneL} onActive={() => pick('L')} bar={paneBar('L', menuValue(routeL))}>
              {view(routeL, pendL, jumpTick.L, 'L')}
            </Pane>
            <Pane side="R" active={act === 'R'} label={t.paneR} onActive={() => pick('R')} bar={paneBar('R', menuValue(routeR))}>
              {view(routeR, pendR, jumpTick.R, 'R')}
            </Pane>
          </main>
        ) : (
          <main
            className={cx(
              'vt-main pr-[max(5vw,16px,env(safe-area-inset-right,0px))] pl-[max(5vw,16px)]',
              /* an example project and a slide chapter fill the screen (ProjectView, SlideDeck): small padding */
              find(routeL).c?.kind === 'project' || find(routeL).p?.slides
                ? 'pt-4 pb-[calc(16px_+_44px_+_env(safe-area-inset-bottom,0px))] max-phone:pr-[max(8px,env(safe-area-inset-right,0px))] max-phone:pl-2'
                : 'pt-8 pb-[calc(40px_+_44px_+_env(safe-area-inset-bottom,0px))]',
            )}
          >
            {view(routeL, pendL, jumpTick.L, 'L')}
          </main>
        )}
      </div>
      <Credit lang={lang} />
      {docs && (
        <AskPanel
          lang={lang}
          open={askOpen}
          ready={ready}
          pages={shown!.pages}
          cols={shown!.cols}
          here={route}
          onClose={() => setAskOpen(false)}
          onGo={goFromAsk}
        />
      )}
    </DocsCtx.Provider>
  );
}
