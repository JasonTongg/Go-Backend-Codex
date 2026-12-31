'use client';
/* "Tanya dokumentasi": questions are answered from the docs by lib/ask.ts, in the reader's browser. */
import { useEffect, useRef, useState, type MouseEvent, type ReactNode } from 'react';
import { A, type Lang } from '@/lib/i18n';
import { colTitle, href, pgTitle, type Col, type Page } from '@/lib/docs';
import { clip, others, qterms, retrieve, secTitle, type Hit } from '@/lib/ask';
import { renderAnswer } from '@/lib/markdown';
import { snip } from '@/lib/search';
import { ArrowRight, ChevronRight, Plus, X } from 'lucide-react';
import { cx } from './cx';

/* shared class lists */
const HEAD_BTN = 'grid h-9 w-9 cursor-pointer place-items-center rounded-lg border border-line bg-bg hover:border-brand hover:text-brand';
const HINT = 'text-[14px] text-mute';
const GO = 'mt-[10px] inline-flex items-center gap-[6px] rounded-lg bg-brand px-3 py-[7px] text-[14px] font-semibold text-bg no-underline hover:brightness-[1.08]';
const HIT = 'mx-0 mt-0 mb-[6px] block rounded-lg border border-l-[3px] border-line border-l-acc px-[10px] py-[9px] text-ink no-underline hover:bg-hover';
const NONE = 'mx-0 mt-0 mb-[22px] rounded-[10px] bg-hover px-[14px] py-3 text-[14px]';

export type Entry = {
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

function SecLink({ r, className, children }: { r: Hit; className: string; children: ReactNode }) {
  return (
    <a className={className} href={href(r.p.col.id, r.p.id)} data-h={r.s.h || undefined} style={r.p.col.style}>
      {children}
    </a>
  );
}

/* One question answered from the docs. `skip` leaves out hits that aren't worth showing (e.g. the
   slide the question was asked from). */
export function askEntry(
  id: number, question: string, lang: Lang, ctx: { pages: Page[]; cols: Col[]; ready: boolean },
  here: { c: string | null; p: string | null }, skip?: (h: Hit) => boolean,
): Entry {
  const e: Entry = { id, q: question, ts: qterms(question, lang), state: 'loading' };
  if (!ctx.ready) return e;
  const all = retrieve(question, { lang, pages: ctx.pages, cols: ctx.cols }, here).filter((h) => !skip?.(h));
  if (!all.length) e.state = 'none';
  else {
    const best = all[0];
    const { md, cut } = clip(best.s.body, 1800);
    Object.assign(e, { state: 'hit', best, html: renderAnswer(md), cut, more: others(all) });
  }
  return e;
}

/* The answer to one question: the best matching section (rendered), then a few more places to look */
export function Answer({ lang, e }: { lang: Lang; e: Entry }) {
  const a = A[lang];
  return (
    <div>
      {e.state === 'loading' && <p className={NONE}>{a.loading}</p>}
      {e.state === 'none' && <p className={NONE}>{a.none}</p>}
      {e.state === 'hit' && e.best && (
        <>
          <div
            className="mx-0 mt-0 mb-3 rounded-xl border border-t-[3px] border-[color:color-mix(in_srgb,var(--acc)_50%,var(--line))] border-t-acc bg-[color:color-mix(in_srgb,var(--acc)_6%,var(--bg))] p-[14px]"
            style={e.best.p.col.style}
          >
            <p
              className={cx(
                'mx-0 mt-0 mb-2 inline-block rounded-full px-2 py-[2px] text-[12px] font-semibold',
                e.best.strong ? 'bg-brand text-bg' : 'border border-line bg-hover text-mute',
              )}
            >
              {e.best.strong ? a.best : a.maybe}
            </p>
            {!e.best.strong && <p className={cx(HINT, 'mx-0 mt-0 mb-2')}>{a.weak}</p>}
            <div className="mx-0 mt-0 mb-2 flex flex-wrap items-center gap-x-[6px] gap-y-1 text-[13px] text-mute" style={e.best.p.col.style}>
              <i className="h-[9px] w-[9px] flex-none rounded-[2px] bg-acc" />
              <b className="font-semibold text-acc-ink">{colTitle(e.best.p.col, lang)}</b>
              <ChevronRight className="h-3 w-3" aria-hidden />
              <span>{pgTitle(e.best.p, lang)}</span>
            </div>
            <h4 className="mx-0 mt-0 mb-2 font-display text-[16px] leading-[1.3] font-semibold">{secTitle(e.best, lang)}</h4>
            <div className="md answer mx-0 mt-0 mb-2 text-[15px] wrap-anywhere" dangerouslySetInnerHTML={{ __html: e.html || '' }} />
            {e.cut && <p className={cx(HINT, 'mx-0 mt-2 mb-0')}>{a.cut}</p>}
            <SecLink r={e.best} className={GO}>
              {a.open2}
              <ArrowRight className="h-4 w-4" aria-hidden />
            </SecLink>
          </div>
          {!!e.more?.length && (
            <div className="mx-0 mt-0 mb-[22px]">
              <p className="mx-0 mt-0 mb-[6px] text-[13px] font-semibold text-mute">{a.others}</p>
              {e.more.map((r, k) => (
                <SecLink key={k} r={r} className={HIT}>
                  <small className="block text-[12px] leading-[1.45] font-semibold text-acc-ink">
                    {colTitle(r.p.col, lang)} › {pgTitle(r.p, lang)}
                  </small>
                  <b className="block text-[14px] font-semibold">{secTitle(r, lang)}</b>
                  <small className="block text-[12px] leading-[1.45] text-mute">{snip(r.s.body, e.ts)}</small>
                </SecLink>
              ))}
            </div>
          )}
        </>
      )}
    </div>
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
    const e = askEntry(nextId.current++, question, lang, { pages, cols, ready }, here);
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
    <aside
      data-own-nav
      className="fixed top-[calc(60px_+_env(safe-area-inset-top,0px))] right-0 bottom-0 z-35 flex w-[min(460px,100vw)] flex-col border-l border-line bg-bg/90 shadow-[-12px_0_32px_var(--shadow)] backdrop-blur-xl"
      hidden={!open}
    >
      <div className="flex items-center gap-2 border-b border-line py-3 pr-3 pl-4">
        <b className="flex-1 font-display text-[16px] leading-[1.2] font-semibold">{a.title}</b>
        <button className={HEAD_BTN} type="button" title={a.newc} aria-label={a.newc} onClick={() => { setLog([]); box.current?.focus(); }}>
          <Plus className="h-4 w-4" aria-hidden />
        </button>
        <button className={HEAD_BTN} type="button" title={a.close} aria-label={a.close} onClick={onClose}>
          <X className="h-4 w-4" aria-hidden />
        </button>
      </div>
      <div className="flex-1 overflow-auto p-4" onClick={onLink}>
        {!log.length && (
          <>
            <p className={cx(HINT, 'mx-0 mt-0 mb-3')}>{a.hint}</p>
            {a.ex.map((x) => (
              <button
                key={x}
                type="button"
                className="mx-0 mt-0 mb-2 block w-full cursor-pointer rounded-[10px] border border-line bg-bg px-3 py-[10px] text-left text-[14px] leading-[1.4] hover:border-brand hover:text-brand"
                onClick={() => ask(x)}
              >
                {x}
              </button>
            ))}
          </>
        )}
        {log.map((e, i) => (
          <div key={e.id}>
            <div
              className="mt-0 mr-0 mb-[10px] ml-auto w-fit max-w-[85%] rounded-[12px_12px_2px_12px] bg-brand-bg px-3 py-2 text-[15px] wrap-anywhere whitespace-pre-wrap"
              ref={i === log.length - 1 ? last : undefined}>
              {e.q}
            </div>
            <Answer lang={lang} e={e} />
          </div>
        ))}
      </div>
      <form
        className="m-0 flex items-end gap-2 border-t border-line px-4 pt-3 pb-[calc(12px_+_env(safe-area-inset-bottom,0px))]"
        onSubmit={(ev) => {
          ev.preventDefault();
          ask(q);
        }}
      >
        <textarea
          ref={box}
          className="h-16 min-w-0 flex-1 resize-none rounded-[10px] border border-line bg-bg px-3 py-[10px] font-sans text-[16px] leading-[1.4] text-ink focus:outline-2 focus:outline-offset-[-1px] focus:outline-brand"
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
        <button className="h-11 flex-none cursor-pointer rounded-[10px] border-0 bg-brand px-4 font-semibold text-bg" type="submit">
          {a.send}
        </button>
      </form>
      <p className="m-0 px-4 pb-[10px] text-[12px] text-mute">{a.foot}</p>
    </aside>
  );
}
