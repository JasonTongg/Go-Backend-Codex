'use client';
/* The whole docs app. Routing is on the URL hash (#caching--pengantar) so it works on any static host. */
import { Fragment, useCallback, useEffect, useRef, useState } from 'react';
import { A, T, type Lang } from '@/lib/i18n';
import {
  buildDocs, colTitle, groups, href, loadManifest, loadTexts, pageText, parseHash, pgTitle, store,
  type Col, type Page,
} from '@/lib/docs';
import SearchBox from './SearchBox';
import AskPanel from './AskPanel';
import { DocPage, Home, MSG, Overview, Retry } from './Views';
import { House, Menu, MessageCircleQuestionMark, Moon, Sun } from 'lucide-react';
import { Logo } from './Logo';
import Credit from './Credit';
import { cx } from './cx';

type Docs = { cols: Col[]; pages: Page[] };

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

export default function Codex() {
  const [lang, setLang] = useState<Lang>('id');
  const [docs, setDocs] = useState<Docs | null>(null);
  const [failed, setFailed] = useState(false);
  const [ready, setReady] = useState(false);
  const [hash, setHash] = useState('');
  const [dark, setDark] = useState(false);
  const [drawer, setDrawer] = useState(false);
  const [askOpen, setAskOpen] = useState(false);
  const [openCols, setOpenCols] = useState<Set<string>>(new Set());
  const [jumpTick, setJumpTick] = useState(0);
  const pendingH = useRef<string | null>(null);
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
    const d = buildDocs(man.collections);
    setDocs(d);
    /* loaded fine: allow app/error.tsx one automatic reload again after a future update */
    try {
      sessionStorage.removeItem('chunk-reload');
    } catch {
      /* ignore */
    }
    /* fetch the chapter in the URL before the rest, so it is not queued behind them */
    const { c, p } = parseHash(location.hash);
    const open = d.pages.find((x) => x.col.id === c && x.id === p);
    if (open) await pageText(open, l).catch(() => {});
    if (await loadTexts(d.pages, l)) setReady(true);
  }, []);

  /* Boot: saved preferences, then start() */
  useEffect(() => {
    const l: Lang = store.get('lang') === 'en' ? 'en' : 'id';
    setLang(l);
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
      setHash(location.hash);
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

  const route = parseHash(hash);
  const col = docs?.cols.find((x) => x.id === route.c) || null;
  const pg = (col && route.p && docs?.pages.find((x) => x.col === col && x.id === route.p)) || null;

  /* The site colour follows the open collection: logo, switches, buttons, links and the main background
     glow all read --theme / --theme-ink (see globals.css). On the home page it goes back to the default sky. */
  useEffect(() => {
    const s = document.documentElement.style;
    if (col) {
      s.setProperty('--theme', col.tone[0]);
      s.setProperty('--theme-ink', col.tone[1]);
    } else {
      s.removeProperty('--theme');
      s.removeProperty('--theme-ink');
    }
  }, [col]);

  /* Every navigation closes the phone drawer */
  useEffect(() => setDrawer(false), [hash]);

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
    if (pg) await pageText(pg, l).catch(() => {});
    if (await loadTexts(docs.pages, l)) setReady(true);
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

  const goFromAsk = useCallback((target: string, heading: string | null) => {
    pendingH.current = heading;
    if (location.hash === target) setJumpTick((n) => n + 1);
    else location.hash = target;
    if (matchMedia('(max-width:900px)').matches) setAskOpen(false);
  }, []);

  let main;
  if (failed) main = <Retry text={t.err} label={t.retry} onRetry={() => start(lang)} />;
  else if (!docs) main = <p className={MSG}>{t.loading}</p>;
  else if (pg) main = <DocPage lang={lang} pg={pg} pages={docs.pages} pendingH={pendingH} jumpTick={jumpTick} />;
  else if (col) main = <Overview lang={lang} col={col} pages={docs.pages} />;
  else main = <Home lang={lang} cols={docs.cols} pages={docs.pages} ready={ready} onAsk={openAsk} searchRef={homeSearch} />;

  return (
    <>
      <header className="sticky top-[env(safe-area-inset-top,0px)] z-30 flex h-[60px] items-center gap-[10px] border-b border-line bg-bg/75 backdrop-blur-md pr-[max(16px,env(safe-area-inset-right,0px))] pl-[max(16px,env(safe-area-inset-left,0px))] after:absolute after:inset-x-0 after:-bottom-[2px] after:h-[3px] after:bg-[linear-gradient(90deg,#7fd3ee_0_20%,#ff9b8f_20%_36%,#93b0ff_36%_52%,#7fe0b5_52%_68%,#bfa2ff_68%_84%,#ffb877_84%_100%)] max-phone:gap-[6px] max-narrow:gap-1 max-narrow:pr-[max(10px,env(safe-area-inset-right,0px))] max-narrow:pl-[max(10px,env(safe-area-inset-left,0px))]">
        <button
          className="hidden h-10 w-10 flex-none cursor-pointer place-items-center rounded-[9px] border border-line bg-bg hover:border-brand hover:text-brand max-tablet:grid max-narrow:h-9 max-narrow:w-9"
          type="button"
          aria-label={t.menu}
          onClick={() => setDrawer((d) => !d)}
        >
          <Menu className="h-[18px] w-[18px]" aria-hidden />
        </button>
        <Logo />
        <SearchBox lang={lang} pages={docs?.pages || []} ready={ready} placeholder={t.ph} where="top" inputRef={topSearch} />
        <button
          className="inline-flex h-10 flex-none cursor-pointer items-center gap-[6px] rounded-[9px] border border-line bg-bg px-3 font-sans text-[14px] leading-[normal] font-semibold text-ink hover:border-brand hover:text-brand max-phone:px-[10px] max-narrow:h-9 max-narrow:px-2"
          type="button"
          title={a.open}
          aria-label={a.open}
          onClick={openAsk}
        >
          <MessageCircleQuestionMark className="h-[18px] w-[18px]" aria-hidden />
          <span className="max-phone:hidden">{a.btn}</span>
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
            'sticky top-[calc(60px_+_env(safe-area-inset-top,0px))] h-[calc(100vh_-_104px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))] overflow-auto border-r border-line bg-transparent pt-4 pr-3 pb-10 pl-[max(12px,env(safe-area-inset-left,0px))]',
            'max-tablet:fixed max-tablet:bottom-[calc(44px_+_env(safe-area-inset-bottom,0px))] max-tablet:bg-bg max-tablet:left-0 max-tablet:z-25 max-tablet:h-auto max-tablet:w-[min(330px,88vw)] max-tablet:transition-transform max-tablet:duration-200 motion-reduce:transition-none',
            drawer ? 'max-tablet:translate-x-0' : 'max-tablet:-translate-x-[105%]',
          )}
        >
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
              {groups(docs.cols, lang).map((g) => (
                <Fragment key={g.key}>
                  <p className="mx-2 mt-[18px] mb-[2px] font-sans text-[11px] leading-[1.2] font-semibold tracking-[.08em] text-mute uppercase">{g.name}</p>
                  {g.cols.map((c) => (
                    <details
                      key={c.id}
                      className="group mt-[6px]"
                      style={c.style}
                      open={openCols.has(c.id) || c.id === route.c}
                      onToggle={(e) => toggleCol(c.id, e.currentTarget.open)}
                    >
                      <summary className="flex cursor-pointer list-none items-center gap-[10px] rounded-lg p-2 font-sans text-[14px] leading-[1.3] font-semibold text-ink select-none hover:bg-hover [&::-webkit-details-marker]:hidden before:mr-[2px] before:ml-1 before:h-[6px] before:w-[6px] before:flex-none before:-rotate-45 before:border-r-[1.5px] before:border-b-[1.5px] before:border-mute before:transition-[rotate] before:duration-150 group-open:before:rotate-45 motion-reduce:before:transition-none">
                        <i className="h-[10px] w-[10px] flex-none rounded-[2px] bg-acc" />
                        {colTitle(c, lang)}
                        <span className="ml-auto font-mono text-[12px] leading-[normal] font-normal text-mute">{c.pages.length}</span>
                      </summary>
                      <ol className="m-0 list-none px-0 pt-[2px] pb-2">
                        {docs.pages.filter((x) => x.col === c).map((x) => {
                          const cur = c.id === route.c && x.id === route.p;
                          return (
                            <li key={x.id}>
                              <a
                                href={href(c.id, x.id)}
                                className={cx(
                                  'ml-3 grid grid-cols-[24px_1fr] gap-1 px-2 py-[6px] text-[14px] leading-[1.4] no-underline',
                                  cur
                                    ? 'border-l-[3px] border-acc-ink bg-acc/26 font-semibold text-acc-ink'
                                    : 'border-l border-line text-mute hover:bg-hover hover:text-ink',
                                )}
                              >
                                <span className="font-mono text-[12px] leading-[1.65] opacity-75">{String(x.n).padStart(2, '0')}</span>
                                {pgTitle(x, lang)}
                              </a>
                            </li>
                          );
                        })}
                      </ol>
                    </details>
                  ))}
                </Fragment>
              ))}
            </>
          )}
        </nav>
        <div
          className={drawer ? 'hidden max-tablet:fixed max-tablet:inset-0 max-tablet:z-24 max-tablet:block max-tablet:bg-black/35' : 'hidden'}
          onClick={() => setDrawer(false)}
        />
        <main className="pt-8 pr-[max(5vw,16px,env(safe-area-inset-right,0px))] pb-[calc(40px_+_44px_+_env(safe-area-inset-bottom,0px))] pl-[max(5vw,16px)]">
          {main}
        </main>
      </div>
      <Credit lang={lang} />
      {docs && (
        <AskPanel
          lang={lang}
          open={askOpen}
          ready={ready}
          pages={docs.pages}
          cols={docs.cols}
          here={route}
          onClose={() => setAskOpen(false)}
          onGo={goFromAsk}
        />
      )}
    </>
  );
}
