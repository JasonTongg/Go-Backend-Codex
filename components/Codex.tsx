'use client';
/* The whole docs app. Routing is on the URL hash (#caching--pengantar) so it works on any static host. */
import { Fragment, useCallback, useEffect, useRef, useState } from 'react';
import { A, T, type Lang } from '@/lib/i18n';
import {
  buildDocs, colTitle, groups, href, loadTexts, parseHash, pgTitle, store,
  type Col, type ManifestCol, type Page,
} from '@/lib/docs';
import SearchBox from './SearchBox';
import AskPanel from './AskPanel';
import { DocPage, Home, Overview } from './Views';
import { AskIcon, MenuIcon, MoonIcon, SunIcon } from './icons';

type Docs = { cols: Col[]; pages: Page[] };

const isDark = () =>
  document.documentElement.dataset.theme
    ? document.documentElement.dataset.theme === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches;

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

  /* Boot: saved preferences, then the manifest, then every chapter */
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
    (async () => {
      let man: { collections: ManifestCol[] };
      try {
        man = await (await fetch('manifest.json')).json();
      } catch {
        setFailed(true);
        return;
      }
      const d = buildDocs(man.collections);
      setDocs(d);
      await loadTexts(d.pages, l);
      setReady(true);
    })();
    return () => {
      removeEventListener('hashchange', readHash);
      mq.removeEventListener?.('change', onScheme);
    };
  }, []);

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

  useEffect(() => {
    document.body.classList.toggle('open', drawer);
  }, [drawer]);

  const route = parseHash(hash);
  const col = docs?.cols.find((x) => x.id === route.c) || null;
  const pg = (col && route.p && docs?.pages.find((x) => x.col === col && x.id === route.p)) || null;

  /* Every navigation closes the phone drawer */
  useEffect(() => setDrawer(false), [hash]);

  useEffect(() => {
    document.title = pg ? pgTitle(pg, lang) + ' · ' + colTitle(pg.col, lang) : col ? colTitle(col, lang) + ' · ' + t.site : t.site;
  }, [pg, col, lang, t.site]);

  const switchLang = async () => {
    const l: Lang = lang === 'en' ? 'id' : 'en';
    store.set('lang', l);
    setLang(l);
    if (!docs) return;
    setReady(false);
    await loadTexts(docs.pages, l);
    setReady(true);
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
  if (failed) main = <p className="msg">{t.err}</p>;
  else if (!docs) main = <p className="msg">{t.loading}</p>;
  else if (pg) main = <DocPage lang={lang} pg={pg} pages={docs.pages} ready={ready} pendingH={pendingH} jumpTick={jumpTick} />;
  else if (col) main = <Overview lang={lang} col={col} pages={docs.pages} />;
  else main = <Home lang={lang} cols={docs.cols} pages={docs.pages} ready={ready} onAsk={openAsk} searchRef={homeSearch} />;

  return (
    <>
      <header className="top">
        <button className="menu" type="button" aria-label={t.menu} onClick={() => setDrawer((d) => !d)}>
          <MenuIcon />
        </button>
        <a className="brand" href="#">
          <span className="logo">{'{}'}</span>
          <b>{t.site}</b>
        </a>
        <SearchBox lang={lang} pages={docs?.pages || []} ready={ready} placeholder={t.ph} kbd inputRef={topSearch} />
        <button className="askbtn askopen" type="button" title={a.open} aria-label={a.open} onClick={openAsk}>
          <AskIcon />
          <span>{a.btn}</span>
        </button>
        <button
          className={'sw lang' + (lang === 'en' ? ' on' : '')}
          type="button"
          role="switch"
          aria-checked={lang === 'en'}
          aria-label={t.langLabel}
          title={t.langLabel}
          onClick={switchLang}
        >
          <span className="k" />
          <b data-l="id" className={lang === 'id' ? 'on' : ''}>ID</b>
          <b data-l="en" className={lang === 'en' ? 'on' : ''}>EN</b>
        </button>
        <button
          className={'sw thm' + (dark ? ' on' : '')}
          type="button"
          role="switch"
          aria-checked={dark}
          aria-label={t.darkLabel}
          title={dark ? t.light : t.dark}
          onClick={switchTheme}
        >
          <span className="k">{dark ? <MoonIcon /> : <SunIcon />}</span>
        </button>
      </header>
      <div className="app">
        <nav className="side">
          {docs && (
            <>
              <a className={'home' + (route.c ? '' : ' cur')} href="#">
                {t.home}
              </a>
              {groups(docs.cols, lang).map((g) => (
                <Fragment key={g.key}>
                  <p className="grp">{g.name}</p>
                  {g.cols.map((c) => (
                    <details
                      key={c.id}
                      style={c.style}
                      open={openCols.has(c.id) || c.id === route.c}
                      onToggle={(e) => toggleCol(c.id, e.currentTarget.open)}
                    >
                      <summary>
                        <i />
                        {colTitle(c, lang)}
                        <span className="n">{c.pages.length}</span>
                      </summary>
                      <ol>
                        {docs.pages.filter((x) => x.col === c).map((x) => (
                          <li key={x.id}>
                            <a href={href(c.id, x.id)} className={c.id === route.c && x.id === route.p ? 'cur' : ''}>
                              <span>{String(x.n).padStart(2, '0')}</span>
                              {pgTitle(x, lang)}
                            </a>
                          </li>
                        ))}
                      </ol>
                    </details>
                  ))}
                </Fragment>
              ))}
            </>
          )}
        </nav>
        <div className="scrim" onClick={() => setDrawer(false)} />
        <main>{main}</main>
      </div>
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
