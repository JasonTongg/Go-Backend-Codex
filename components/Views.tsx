'use client';
/* The three main views: home (all collections), a collection's chapter list, and a chapter. */
import { Fragment, useEffect, useMemo, useRef, type MouseEvent, type RefObject } from 'react';
import { A, T, type Lang } from '@/lib/i18n';
import { colShort, colTitle, groups, href, initial, norm, pgTitle, type Col, type Page } from '@/lib/docs';
import { renderDoc } from '@/lib/markdown';
import SearchBox from './SearchBox';
import { AskIcon } from './icons';

const num = (n: number) => String(n).padStart(2, '0');

export function Home({
  lang, cols, pages, ready, onAsk, searchRef,
}: {
  lang: Lang; cols: Col[]; pages: Page[]; ready: boolean; onAsk: () => void; searchRef: RefObject<HTMLInputElement | null>;
}) {
  const t = T[lang];
  useEffect(() => window.scrollTo(0, 0), []);
  return (
    <>
      <section className="hh">
        <h1 dangerouslySetInnerHTML={{ __html: t.siteHtml }} />
        <p>{t.tag}</p>
        <SearchBox lang={lang} pages={pages} ready={ready} placeholder={t.phHome} inputRef={searchRef} />
        <button className="askbtn askopen" type="button" onClick={onAsk}>
          <AskIcon mark={false} />
          <span>{A[lang].open}</span>
        </button>
      </section>
      {groups(cols, lang).map((g) => (
        <Fragment key={g.key}>
          <h2 className="grp">{g.name}</h2>
          <div className="shelf">
            {g.cols.map((col) => (
              <a key={col.id} className="card" style={col.style} href={href(col.id)}>
                <span className="tile">{initial(col, lang)}</span>
                <h2>{colTitle(col, lang)}</h2>
                <p className="sum">{colShort(col, lang)}</p>
                <span className="cnt">{t.ch(col.pages.length)} →</span>
              </a>
            ))}
          </div>
        </Fragment>
      ))}
    </>
  );
}

export function Overview({ lang, col, pages }: { lang: Lang; col: Col; pages: Page[] }) {
  const t = T[lang];
  useEffect(() => window.scrollTo(0, 0), [col.id]);
  return (
    <div className="doc" style={col.style}>
      <article>
        <div className="crumb">
          <a href="#">{t.home}</a>
        </div>
        <h1>{colTitle(col, lang)}</h1>
        <p>{colShort(col, lang)}</p>
        <ol className="ov">
          {pages.filter((x) => x.col === col).map((x) => (
            <li key={x.id}>
              <a href={href(col.id, x.id)}>
                <span>{num(x.n)}</span>
                {pgTitle(x, lang)}
              </a>
            </li>
          ))}
        </ol>
      </article>
    </div>
  );
}

export function DocPage({
  lang, pg, pages, ready, pendingH, jumpTick,
}: {
  lang: Lang; pg: Page; pages: Page[]; ready: boolean; pendingH: RefObject<string | null>; jumpTick: number;
}) {
  const t = T[lang];
  const col = pg.col,
    list = pages.filter((x) => x.col === col),
    i = list.indexOf(pg),
    prev = list[i - 1],
    next = list[i + 1];
  const md = ready ? pg.md : null;
  const doc = useMemo(() => (md == null ? null : renderDoc(md, t.copy)), [md, t.copy]);
  const body = useRef<HTMLDivElement>(null);

  /* Open at the top, or at the heading an ask answer pointed to */
  useEffect(() => {
    const want = pendingH.current;
    if (want && doc) {
      pendingH.current = null;
      const h = [...(body.current?.querySelectorAll('h2,h3') || [])].find((x) => norm(x.textContent || '') === want);
      if (h) {
        h.scrollIntoView({ block: 'start' });
        return;
      }
    }
    window.scrollTo(0, 0);
  }, [pg, doc, jumpTick, pendingH]);

  const onCopy = async (e: MouseEvent) => {
    const b = (e.target as HTMLElement).closest('button.copy');
    const code = b?.parentElement?.querySelector('code');
    if (!b || !code) return;
    try {
      await navigator.clipboard.writeText(code.innerText);
      b.textContent = t.copied;
    } catch {
      b.textContent = t.fail;
    }
    setTimeout(() => (b.textContent = t.copy), 1500);
  };

  const toTarget = (e: MouseEvent, id: string) => {
    e.preventDefault();
    document.getElementById(id)?.scrollIntoView({
      behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth',
    });
  };

  return (
    <div className="doc" style={col.style}>
      <article>
        <div className="crumb">
          <a className="chip" href={href(col.id)}>
            {colTitle(col, lang)}
          </a>
          <span>{t.of(pg.n, list.length)}</span>
        </div>
        <h1>{pgTitle(pg, lang)}</h1>
        {doc && pg.fallback && <p className="note">{t.fallback}</p>}
        {doc ? (
          <div className="md" ref={body} onClick={onCopy} dangerouslySetInnerHTML={{ __html: doc.html }} />
        ) : (
          <div className="md">
            <p className="msg">{t.loadingPage}</p>
          </div>
        )}
        <nav className="pn">
          {prev && (
            <a href={href(col.id, prev.id)}>
              <small>{t.prev}</small>
              {pgTitle(prev, lang)}
            </a>
          )}
          {next && (
            <a className="nx" href={href(col.id, next.id)}>
              <small>{t.next}</small>
              {pgTitle(next, lang)}
            </a>
          )}
        </nav>
      </article>
      <aside className="toc">
        {doc && doc.toc.length > 1 && (
          <>
            <b>{t.toc}</b>
            {doc.toc.map((h) => (
              <a key={h.id} href="#" className={h.sub ? 'sub' : ''} onClick={(e) => toTarget(e, h.id)}>
                {h.text}
              </a>
            ))}
          </>
        )}
      </aside>
    </div>
  );
}
