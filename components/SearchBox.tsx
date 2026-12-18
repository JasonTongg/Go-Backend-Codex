'use client';
/* Search box with a results dropdown: arrow keys move, Enter opens, Escape closes.
   In the top bar on phones (≤640px) it is a search icon; tapping it opens a full-width bar over the top bar. */
import { useEffect, useImperativeHandle, useRef, useState, type Ref } from 'react';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, href, navigate, pgTitle, type Page } from '@/lib/docs';
import { search, snippetHtml, terms } from '@/lib/search';
import { Search, X } from 'lucide-react';
import { cx } from './cx';

type Props = {
  lang: Lang;
  pages: Page[];
  ready: boolean;
  placeholder: string;
  /* top = the compact box in the top bar (with the "/" hint), home = the large box on the home page */
  where: 'top' | 'home';
  inputRef?: Ref<HTMLInputElement>;
};

export default function SearchBox({ lang, pages, ready, placeholder, where, inputRef }: Props) {
  const t = T[lang];
  const top = where === 'top';
  const [q, setQ] = useState('');
  const [open, setOpen] = useState(false);
  const [sel, setSel] = useState(0);
  /* phone top bar: whether the full-width search bar is open */
  const [wide, setWide] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  useImperativeHandle(inputRef, () => input.current as HTMLInputElement);
  const list = useRef<HTMLDivElement>(null);
  const query = q.trim();
  const hits = query && ready ? search(query, pages, lang) : [];
  const ws = terms(query);

  useEffect(() => {
    const away = (e: MouseEvent) => {
      if (box.current && !box.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('click', away);
    return () => document.removeEventListener('click', away);
  }, []);

  useEffect(() => {
    list.current?.children[sel]?.scrollIntoView({ block: 'nearest' });
  }, [sel]);

  const close = () => {
    setQ('');
    setOpen(false);
    setWide(false);
    input.current?.blur();
  };

  const openWide = () => {
    setWide(true);
    setTimeout(() => input.current?.focus(), 0);
  };

  return (
    <>
      {top && (
        <button
          type="button"
          className="ml-auto hidden h-10 w-10 flex-none cursor-pointer place-items-center rounded-[9px] border border-line bg-bg hover:border-brand hover:text-brand max-phone:grid max-narrow:h-9 max-narrow:w-9"
          aria-label={placeholder}
          title={placeholder}
          onClick={openWide}
        >
          <Search className="h-[18px] w-[18px]" aria-hidden />
        </button>
      )}
    <div
      className={cx(
        top
          ? cx(
              'ml-auto w-[min(400px,100%)]',
              wide
                ? 'max-phone:absolute max-phone:inset-0 max-phone:z-40 max-phone:m-0 max-phone:flex max-phone:w-auto max-phone:items-center max-phone:gap-2 max-phone:bg-bg max-phone:px-3'
                : 'max-phone:hidden',
            )
          : 'mt-7 w-[min(560px,100%)]',
      )}
      ref={box}
    >
      <div className="relative w-full">
      <Search className={cx('pointer-events-none absolute left-3 h-4 w-4 text-mute', top ? 'top-3' : 'top-4')} aria-hidden />
      <input
        ref={input}
        type="search"
        autoComplete="off"
        placeholder={placeholder}
        value={q}
        className={cx(
          'w-full rounded-[9px] border border-line bg-bg pr-11 pl-[38px] font-sans text-[16px] leading-[normal] text-ink',
          'focus:outline-2 focus:outline-offset-[-1px] focus:outline-brand',
          top ? 'h-10 max-tablet:pr-[10px]' : 'h-12',
        )}
        onChange={(e) => {
          setQ(e.target.value);
          setSel(0);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onKeyDown={(e) => {
          if (e.key === 'Escape') {
            setOpen(false);
            setWide(false);
            e.currentTarget.blur();
            return;
          }
          if (!hits.length) return;
          if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
            e.preventDefault();
            setSel((s) => (s + (e.key === 'ArrowDown' ? 1 : -1) + hits.length) % hits.length);
          }
          if (e.key === 'Enter') {
            e.preventDefault();
            const h = hits[sel] || hits[0];
            navigate(href(h.p.col.id, h.p.id));
            close();
          }
        }}
      />
      {top && (
        <kbd className="absolute top-[9px] right-[10px] rounded-[5px] border border-line px-[6px] py-[2px] font-mono text-[12px] leading-[normal] text-mute max-tablet:hidden">
          /
        </kbd>
      )}
      {open && query && (
        <div
          className="absolute top-[calc(100%_+_6px)] right-0 left-0 z-40 max-h-[min(70vh,520px)] overflow-auto rounded-xl border border-line bg-bg p-[6px] shadow-[0_12px_32px_var(--shadow)]"
          ref={list}
        >
          {!ready ? (
            <div className="p-[14px] text-[14px] text-mute">{t.loadingSearch}</div>
          ) : hits.length ? (
            hits.map((h, i) => (
              <a
                key={h.p.col.id + '/' + h.p.id}
                className={cx(
                  'block rounded-lg border-l-[3px] px-3 py-[10px] text-ink no-underline hover:border-l-acc hover:bg-hover',
                  i === sel ? 'border-l-acc bg-hover' : 'border-l-transparent',
                )}
                style={h.p.col.style}
                href={href(h.p.col.id, h.p.id)}
                onClick={() => setTimeout(() => close())}
              >
                <b className="block font-semibold">
                  <span className="mr-[6px] inline-block text-[12px] font-semibold text-acc-ink">{colTitle(h.p.col, lang)}</span>
                  {pgTitle(h.p, lang)}
                </b>
                <small
                  className="block text-[13px] leading-[1.45] text-mute [&_mark]:rounded-[2px] [&_mark]:bg-mark [&_mark]:text-inherit"
                  dangerouslySetInnerHTML={{ __html: snippetHtml(h.p, ws) }}
                />
              </a>
            ))
          ) : (
            <div className="p-[14px] text-[14px] text-mute">{t.none(query)}</div>
          )}
        </div>
      )}
      </div>
      {top && wide && (
        <button
          type="button"
          className="hidden h-10 w-10 flex-none cursor-pointer place-items-center rounded-[9px] border border-line bg-bg hover:border-brand hover:text-brand max-phone:grid"
          aria-label={t.closeSearch}
          title={t.closeSearch}
          onClick={close}
        >
          <X className="h-[18px] w-[18px]" aria-hidden />
        </button>
      )}
    </div>
    </>
  );
}
