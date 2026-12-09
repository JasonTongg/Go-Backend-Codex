'use client';
/* Search box with a results dropdown: arrow keys move, Enter opens, Escape closes. */
import { useEffect, useRef, useState, type Ref } from 'react';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, href, pgTitle, type Page } from '@/lib/docs';
import { search, snippetHtml, terms } from '@/lib/search';
import { Search } from 'lucide-react';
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
  const box = useRef<HTMLDivElement>(null);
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

  const close = (input?: HTMLInputElement) => {
    setQ('');
    setOpen(false);
    input?.blur();
  };

  return (
    <div
      className={cx(
        'relative',
        top ? 'ml-auto w-[min(400px,100%)] max-narrow:hidden' : 'mt-7 w-[min(560px,100%)]',
      )}
      ref={box}
    >
      <Search className={cx('pointer-events-none absolute left-3 h-4 w-4 text-mute', top ? 'top-3' : 'top-4')} aria-hidden />
      <input
        ref={inputRef}
        type="search"
        autoComplete="off"
        placeholder={placeholder}
        value={q}
        className={cx(
          'w-full rounded-[9px] border border-line bg-bg pr-11 pl-[38px] font-sans text-[16px] leading-[normal] text-ink',
          'focus:outline-2 focus:outline-offset-[-1px] focus:outline-brand',
          top ? 'h-10 max-phone:pr-[10px]' : 'h-12',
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
            location.hash = href(h.p.col.id, h.p.id);
            close(e.currentTarget);
          }
        }}
      />
      {top && (
        <kbd className="absolute top-[9px] right-[10px] rounded-[5px] border border-line px-[6px] py-[2px] font-mono text-[12px] leading-[normal] text-mute max-phone:hidden">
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
  );
}
