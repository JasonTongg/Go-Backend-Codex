'use client';
/* "Tanya dokumentasi": questions are answered from the docs by lib/ask.ts, in the reader's browser. */
import { useEffect, useRef, useState, type MouseEvent, type ReactNode } from 'react';
import { A, type Lang } from '@/lib/i18n';
import { colTitle, href, pgTitle, type Col, type Page } from '@/lib/docs';
import { clip, others, qterms, retrieve, secTitle, type Hit } from '@/lib/ask';
import { renderAnswer } from '@/lib/markdown';
import { snip } from '@/lib/search';
import { CloseIcon, PlusIcon } from './icons';

type Entry = {
  id: number;
  q: string;
  ts: string[];
  state: 'loading' | 'none' | 'hit';
  best?: Hit;
  html?: string;
  cut?: boolean;
  more?: Hit[];
};

type Props = {
  lang: Lang;
  open: boolean;
  ready: boolean;
  pages: Page[];
  cols: Col[];
  here: { c: string | null; p: string | null };
  onClose: () => void;
  onGo: (target: string, heading: string | null) => void;
};

function SecLink({ r, cls, children }: { r: Hit; cls: string; children: ReactNode }) {
  return (
    <a className={cls} href={href(r.p.col.id, r.p.id)} data-h={r.s.h || undefined} style={r.p.col.style}>
      {children}
    </a>
  );
}

export default function AskPanel({ lang, open, ready, pages, cols, here, onClose, onGo }: Props) {
  const a = A[lang];
  const [log, setLog] = useState<Entry[]>([]);
  const [q, setQ] = useState('');
  const box = useRef<HTMLTextAreaElement>(null);
  const last = useRef<HTMLDivElement>(null);
  const nextId = useRef(1);

  useEffect(() => {
    if (open) setTimeout(() => box.current?.focus(), 0);
  }, [open]);

  useEffect(() => {
    last.current?.scrollIntoView({ block: 'start' });
  }, [log]);

  const ask = (text: string) => {
    const question = text.trim();
    if (!question) return;
    setQ('');
    const e: Entry = { id: nextId.current++, q: question, ts: qterms(question, lang), state: 'loading' };
    if (ready) {
      const all = retrieve(question, { lang, pages, cols }, here);
      if (!all.length) e.state = 'none';
      else {
        const best = all[0];
        const { md, cut } = clip(best.s.body, 1800);
        Object.assign(e, { state: 'hit', best, html: renderAnswer(md), cut, more: others(all) });
      }
    }
    setLog((l) => [...l, e]);
  };

  /* Links in answers jump to the chapter, scrolled to the matching heading */
  const onLink = (ev: MouseEvent) => {
    const link = (ev.target as HTMLElement).closest('a[href^="#"]') as HTMLAnchorElement | null;
    if (!link) return;
    ev.preventDefault();
    onGo(link.getAttribute('href')!, link.dataset.h || null);
  };

  return (
    <aside className="ask" hidden={!open}>
      <div className="ah">
        <b>{a.title}</b>
        <button type="button" title={a.newc} aria-label={a.newc} onClick={() => { setLog([]); box.current?.focus(); }}>
          <PlusIcon />
        </button>
        <button type="button" title={a.close} aria-label={a.close} onClick={onClose}>
          <CloseIcon />
        </button>
      </div>
      <div className="log" onClick={onLink}>
        {!log.length && (
          <>
            <p className="hint">{a.hint}</p>
            {a.ex.map((x) => (
              <button key={x} type="button" className="ex" onClick={() => ask(x)}>
                {x}
              </button>
            ))}
          </>
        )}
        {log.map((e, i) => (
          <div key={e.id}>
            <div className="q" ref={i === log.length - 1 ? last : undefined}>
              {e.q}
            </div>
            <div>
              {e.state === 'loading' && <p className="none">{a.loading}</p>}
              {e.state === 'none' && <p className="none">{a.none}</p>}
              {e.state === 'hit' && e.best && (
                <>
                  <div className="card2" style={e.best.p.col.style}>
                    <p className={'lab' + (e.best.strong ? '' : ' weak')}>{e.best.strong ? a.best : a.maybe}</p>
                    {!e.best.strong && (
                      <p className="hint" style={{ margin: '0 0 8px' }}>
                        {a.weak}
                      </p>
                    )}
                    <div className="src" style={e.best.p.col.style}>
                      <i />
                      <b>{colTitle(e.best.p.col, lang)}</b>
                      <span>› {pgTitle(e.best.p, lang)}</span>
                    </div>
                    <h4>{secTitle(e.best, lang)}</h4>
                    <div className="a md" dangerouslySetInnerHTML={{ __html: e.html || '' }} />
                    {e.cut && (
                      <p className="hint" style={{ margin: '8px 0 0' }}>
                        {a.cut}
                      </p>
                    )}
                    <SecLink r={e.best} cls="go">
                      {a.open2} →
                    </SecLink>
                  </div>
                  {!!e.more?.length && (
                    <div className="others">
                      <p>{a.others}</p>
                      {e.more.map((r, k) => (
                        <SecLink key={k} r={r} cls="hit">
                          <small className="c">
                            {colTitle(r.p.col, lang)} › {pgTitle(r.p, lang)}
                          </small>
                          <b>{secTitle(r, lang)}</b>
                          <small>{snip(r.s.body, e.ts)}</small>
                        </SecLink>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>
          </div>
        ))}
      </div>
      <form
        onSubmit={(ev) => {
          ev.preventDefault();
          ask(q);
        }}
      >
        <textarea
          ref={box}
          rows={2}
          placeholder={a.ph}
          value={q}
          onChange={(ev) => setQ(ev.target.value)}
          onKeyDown={(ev) => {
            if (ev.key === 'Enter' && !ev.shiftKey && !ev.nativeEvent.isComposing) {
              ev.preventDefault();
              ask(q);
            }
          }}
        />
        <button className="send" type="submit">
          {a.send}
        </button>
      </form>
      <p className="foot">{a.foot}</p>
    </aside>
  );
}
