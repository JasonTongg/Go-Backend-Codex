'use client';
/* Search box with a results dropdown: arrow keys move, Enter opens, Escape closes. */
import { useEffect, useRef, useState, type Ref } from 'react';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, href, pgTitle, type Page } from '@/lib/docs';
import { search, snippetHtml, terms } from '@/lib/search';
import { SearchIcon } from './icons';

type Props = {
  lang: Lang;
  pages: Page[];
  ready: boolean;
  placeholder: string;
  kbd?: boolean;
  inputRef?: Ref<HTMLInputElement>;
};

export default function SearchBox({ lang, pages, ready, placeholder, kbd, inputRef }: Props) {
  const t = T[lang];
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
    list.current?.querySelectorAll('.res')[sel]?.scrollIntoView({ block: 'nearest' });
  }, [sel]);

  const close = (input?: HTMLInputElement) => {
    setQ('');
    setOpen(false);
    input?.blur();
  };

  return (
    <div className="search" ref={box}>
      <SearchIcon />
      <input
        ref={inputRef}
        type="search"
        autoComplete="off"
        placeholder={placeholder}
        value={q}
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
      {kbd && <kbd>/</kbd>}
      {open && query && (
        <div className="results" ref={list}>
          {!ready ? (
            <div className="empty">{t.loadingSearch}</div>
          ) : hits.length ? (
            hits.map((h, i) => (
              <a
                key={h.p.col.id + '/' + h.p.id}
                className={'res' + (i === sel ? ' on' : '')}
                style={h.p.col.style}
                href={href(h.p.col.id, h.p.id)}
                onClick={() => setTimeout(() => close())}
              >
                <b>
                  <span className="col">{colTitle(h.p.col, lang)}</span>
                  {pgTitle(h.p, lang)}
                </b>
                <small dangerouslySetInnerHTML={{ __html: snippetHtml(h.p, ws) }} />
              </a>
            ))
          ) : (
            <div className="empty">{t.none(query)}</div>
          )}
        </div>
      )}
    </div>
  );
}
