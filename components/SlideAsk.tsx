'use client';
/* "Tanya tentang slide ini": a panel inside the slide deck (so it also works in full screen) that answers
   questions from the docs with the same engine as Tanya (lib/ask.ts, no AI). It offers questions about
   the code names on the current slide that the docs can answer well, and the reader can type their own.
   Answers from this deck itself are left out: the slide is already on screen. */
import { useContext, useEffect, useMemo, useRef, useState, type MouseEvent } from 'react';
import { X } from 'lucide-react';
import { A, type Lang } from '@/lib/i18n';
import type { Page } from '@/lib/docs';
import { slideTerms, type Slide } from '@/lib/slides';
import { Answer, askEntry, type Entry } from './AskPanel';
import { DocsCtx } from './DocsCtx';

export function SlideAsk({ lang, pg, slide, onClose }: { lang: Lang; pg: Page; slide: Slide | undefined; onClose: () => void }) {
  const a = A[lang];
  const docs = useContext(DocsCtx);
  const [log, setLog] = useState<Entry[]>([]);
  const [q, setQ] = useState('');
  const nextId = useRef(1);
  const box = useRef<HTMLTextAreaElement>(null);
  const last = useRef<HTMLDivElement>(null);
  const here = useMemo(() => ({ c: null, p: null }), []);
  const skip = useMemo(() => (h: { p: Page }) => h.p === pg, [pg]);

  useEffect(() => {
    setTimeout(() => box.current?.focus(), 0);
  }, []);
  useEffect(() => {
    last.current?.scrollIntoView({ block: 'start' });
  }, [log]);

  /* sample questions: the slide's code names the docs answer with a strong match, at most 6 */
  const samples = useMemo(() => {
    if (!docs?.ready || !slide) return [];
    const out: string[] = [];
    for (const term of slideTerms(slide.md)) {
      const question = a.sWhat(term);
      const e = askEntry(0, question, lang, docs, here, skip);
      if (e.state === 'hit' && e.best?.strong) out.push(question);
      if (out.length === 6) break;
    }
    return out;
  }, [docs, slide, lang, a, here, skip]);

  const ask = (text: string) => {
    const question = text.trim();
    if (!question || !docs) return;
    setQ('');
    setLog((l) => [...l, askEntry(nextId.current++, question, lang, docs, here, skip)]);
  };

  /* links in answers open the chapter at the matching heading (as in Tanya) */
  const onLink = (ev: MouseEvent) => {
    const link = (ev.target as HTMLElement).closest('a[href^="#"]') as HTMLAnchorElement | null;
    if (!link || !docs) return;
    ev.preventDefault();
    docs.go(link.getAttribute('href')!, link.dataset.h || null);
  };

  return (
    <div
      data-own-nav
      className="absolute inset-x-3 top-3 bottom-[68px] z-20 flex flex-col overflow-hidden rounded-xl border border-line bg-bg shadow-[0_18px_40px_-12px_var(--shadow)] min-[641px]:left-auto min-[641px]:w-[min(460px,calc(100%_-_24px))]"
      role="dialog"
      aria-label={a.sTitle}
    >
      <div className="flex flex-none items-center gap-2 border-b border-line py-2 pr-2 pl-4">
        <b className="flex-1 font-display text-[15px]">{a.sTitle}</b>
        <button
          type="button"
          aria-label={a.close}
          title={a.close}
          onClick={onClose}
          className="grid h-8 w-8 cursor-pointer place-items-center rounded-md border-0 bg-transparent text-mute hover:bg-hover hover:text-ink"
        >
          <X className="h-4 w-4" aria-hidden />
        </button>
      </div>
      <div className="min-h-0 flex-1 overflow-auto p-4" onClick={onLink}>
        {!log.length && (
          <>
            <p className="mx-0 mt-0 mb-3 text-[14px] text-mute">{a.sHint}</p>
            {!docs?.ready ? (
              <p className="m-0 text-[14px] text-mute">{a.loading}</p>
            ) : samples.length ? (
              <>
                <p className="mx-0 mt-0 mb-2 text-[13px] font-semibold text-mute">{a.sEx}</p>
                {samples.map((x) => (
                  <button
                    key={x}
                    type="button"
                    className="mx-0 mt-0 mb-2 block w-full cursor-pointer rounded-[10px] border border-line bg-bg px-3 py-[10px] text-left text-[14px] leading-[1.4] hover:border-acc hover:text-acc-ink"
                    onClick={() => ask(x)}
                  >
                    {x}
                  </button>
                ))}
              </>
            ) : (
              <p className="m-0 text-[14px] text-mute">{a.sNone}</p>
            )}
          </>
        )}
        {log.map((e, i) => (
          <div key={e.id}>
            <div
              className="mt-0 mr-0 mb-[10px] ml-auto w-fit max-w-[85%] rounded-[12px_12px_2px_12px] bg-brand-bg px-3 py-2 text-[15px] wrap-anywhere whitespace-pre-wrap"
              ref={i === log.length - 1 ? last : undefined}
            >
              {e.q}
            </div>
            <Answer lang={lang} e={e} />
          </div>
        ))}
      </div>
      <form
        className="m-0 flex flex-none items-end gap-2 border-t border-line p-3"
        onSubmit={(ev) => {
          ev.preventDefault();
          ask(q);
        }}
      >
        <textarea
          ref={box}
          className="h-14 min-w-0 flex-1 resize-none rounded-[10px] border border-line bg-bg px-3 py-2 font-sans text-[15px] leading-[1.4] text-ink focus:outline-2 focus:outline-offset-[-1px] focus:outline-acc"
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
        <button className="h-11 flex-none cursor-pointer rounded-[10px] border-0 bg-acc px-4 font-semibold text-tile-ink" type="submit">
          {a.send}
        </button>
      </form>
    </div>
  );
}
