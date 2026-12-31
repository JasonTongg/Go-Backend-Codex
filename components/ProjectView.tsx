'use client';
/* An example project, sized to the screen: a folder-and-file list on the left, the open file on the right
   (a code box with line numbers; its explanation opens from a button). Each page of a `kind: 'project'` collection is one file: its title is
   the path, its markdown holds the explanation and one code block (the file itself). Markdown files
   (README.md, docs/*.md) are shown rendered. Opening a file is a normal link (#collection--page), so it
   works with back/forward, search and split view. Up to 1180px wide (where the site sidebar takes
   room) and in split view, the file list folds into a button. */
import { useContext, useEffect, useMemo, useRef, useState, type MouseEvent } from 'react';
import { BookOpen, Check, ChevronDown, ChevronRight, Copy, FileCode, FileText, Folder, FolderOpen, Maximize2, Minimize2, Settings, X } from 'lucide-react';
import { T, type Lang } from '@/lib/i18n';
import { href, loadJson, pageText, type Col, type Fw, type Page } from '@/lib/docs';
import { highlightCode, renderDoc, renderInline } from '@/lib/markdown';
import { mountAnim } from '@/lib/anim';
import { folders, markSymbols, splitFile, tree, type Node as TreeNode, type Symbols } from '@/lib/project';
import { useSymTip } from './SymTip';
import { PaneCtx } from './Views';
import { cx } from './cx';
import { FULL, useFullscreen } from './useFullscreen';
import { markRead, pageKey, setLast } from '@/lib/progress';

function FileIcon({ name }: { name: string }) {
  if (/\.go$/.test(name)) return <FileCode className="h-4 w-4 flex-none text-[color:var(--pj-go)]" aria-hidden />;
  if (/\.md$/.test(name)) return <FileText className="h-4 w-4 flex-none text-[color:var(--pj-md)]" aria-hidden />;
  if (/\.(ya?ml|mod)$/.test(name)) return <Settings className="h-4 w-4 flex-none text-[color:var(--pj-cfg)]" aria-hidden />;
  return <FileText className="h-4 w-4 flex-none text-mute" aria-hidden />;
}

const BOX = 'rounded-xl border border-line bg-bg';

export function ProjectView({ lang, fw, col, pages, pg }: { lang: Lang; fw: Fw; col: Col; pages: Page[]; pg: Page | null }) {
  const t = T[lang];
  const { split, toTop, active = true } = useContext(PaneCtx);
  /* full screen: the toolbar button, or F (in split view only in the active panel) */
  const box = useRef<HTMLDivElement>(null);
  const full = useFullscreen(box, !split || active);
  const nodes = useMemo(() => tree(pages), [pages]);
  const cur = pg || pages.find((p) => /^readme\.md$/i.test(p.title)) || pages[0];
  /* progress: a file counts as read once opened; the project is where "continue learning" goes */
  useEffect(() => {
    if (!cur) return;
    setLast(pageKey(cur));
    markRead(pageKey(cur));
  }, [cur]);
  const [open, setOpen] = useState<Set<string>>(() => new Set(folders(nodes)));
  /* the file list when folded (up to 1180px, or split view); always shown otherwise.
     It stays open while you move between files: only its own button closes it. */
  const [list, setList] = useState(false);
  /* the explanation panel: closed until asked for; stays as chosen while moving between files */
  const [notes, setNotes] = useState(false);
  const [copied, setCopied] = useState(false);

  /* `fb`: the English file was missing and the Indonesian one is shown, so use its symbol positions */
  const [src, setSrc] = useState<{ pg: Page; md: string; fb: boolean } | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let live = true;
    setFailed(false);
    setCopied(false);
    pageText(cur, lang, fw).then(
      (r) => {
        if (live) setSrc({ pg: cur, md: r.md, fb: r.fallback });
      },
      () => {
        if (live) setFailed(true);
      },
    );
    return () => {
      live = false;
    };
  }, [cur, lang, fw]);
  useEffect(() => {
    toTop();
  }, [cur, toTop]);

  /* hover docs for the code, in the language of the code shown: loaded when the project is opened */
  const symLang: Lang = src?.fb ? 'id' : lang;
  const [syms, setSyms] = useState<{ lang: Lang; d: Symbols } | null>(null);
  useEffect(() => {
    if (!col.symbols) return;
    let live = true;
    loadJson<Symbols>(col.symbols.replace('{lang}', symLang)).then(
      (d) => {
        if (live) setSyms({ lang: symLang, d });
      },
      () => {
        /* no hover docs: the code still shows */
      },
    );
    return () => {
      live = false;
    };
  }, [col.symbols, symLang]);
  const symData = syms?.lang === symLang ? syms.d : null;
  const tip = useSymTip({ symbols: symData?.symbols ?? null, lang, colId: col.id, pages, style: col.style });

  const md = src?.pg === cur ? src.md : null;
  const refs = (src?.pg === cur && symData?.refs[cur.id]) || null;
  const isMd = /\.md$/i.test(cur.title);
  const file = useMemo(() => {
    if (md == null) return null;
    if (isMd) return { preview: renderDoc(md, t.copy).html, html: '', lines: 0, note: '', code: '' };
    const f = splitFile(md);
    const code = f.code.replace(/\n$/, '');
    return {
      preview: '',
      html: refs ? markSymbols(highlightCode(code, f.lang), refs) : highlightCode(code, f.lang),
      lines: code.split('\n').length,
      note: f.note ? renderDoc(f.note, t.copy).html : '',
      code,
    };
  }, [md, isMd, t.copy, refs]);

  /* animated diagrams (```anim) in the rendered markdown (README, explanation): a step-by-step player for
     each, as in a chapter (components/Views.tsx). The explanation is only in the page while it is open. */
  const mdBox = useRef<HTMLDivElement>(null);
  const noteBox = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const boxes = [mdBox.current, noteBox.current].filter((b): b is HTMLDivElement => !!b);
    if (!file || !boxes.length) return;
    const text = { prev: t.aPrev, next: t.aNext, play: t.aPlay, pause: t.aPause, restart: t.aRestart, all: t.aAll, step: t.aStep };
    const stops = boxes.flatMap((b) => [...b.querySelectorAll<HTMLElement>('.anim')].map((a) => mountAnim(a, text, renderInline)));
    return () => stops.forEach((s) => s());
  }, [file, notes, t]);

  const toggle = (path: string) =>
    setOpen((s) => {
      const n = new Set(s);
      if (n.has(path)) n.delete(path);
      else n.add(path);
      return n;
    });

  const copyCode = async () => {
    if (!file?.code) return;
    try {
      await navigator.clipboard.writeText(file.code + '\n');
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard blocked: nothing to do */
    }
  };

  /* Copy buttons inside rendered markdown (README, explanation) */
  const onMdClick = async (e: MouseEvent) => {
    const b = (e.target as HTMLElement).closest('button.copy');
    const code = b?.parentElement?.querySelector('code');
    const label = b?.querySelector('span');
    if (!b || !code || !label) return;
    try {
      await navigator.clipboard.writeText(code.innerText);
      label.textContent = t.copied;
    } catch {
      label.textContent = t.fail;
    }
    setTimeout(() => {
      label.textContent = t.copy;
    }, 1500);
  };

  /* buttons carry no browser look here: the site leaves Tailwind's preflight out, so reset them inline */
  const row =
    'flex h-[30px] w-full cursor-pointer items-center gap-2 rounded-md border-0 bg-transparent px-2 text-left font-sans text-[14px] leading-none whitespace-nowrap no-underline transition-colors duration-100 motion-reduce:transition-none';
  const renderNodes = (ns: TreeNode<Page>[]) =>
    ns.map((n) => {
      if (n.pg) {
        const on = n.pg === cur;
        return (
          <a
            key={n.path}
            href={href(col.id, n.pg.id)}
            aria-current={on ? 'page' : undefined}
            className={cx(
              row,
              'relative pl-[26px]',
              on
                ? 'bg-acc/22 font-semibold text-acc-ink before:absolute before:inset-y-[6px] before:left-[6px] before:w-[3px] before:rounded-full before:bg-acc'
                : 'text-ink/85 hover:bg-hover hover:text-ink',
            )}
          >
            <FileIcon name={n.name} />
            <span className="truncate">{n.name}</span>
          </a>
        );
      }
      const isOpen = open.has(n.path);
      return (
        <div key={n.path}>
          <button type="button" className={cx(row, 'font-medium text-ink hover:bg-hover')} aria-expanded={isOpen} onClick={() => toggle(n.path)}>
            <ChevronRight
              className={cx('h-[14px] w-[14px] flex-none text-mute transition-transform duration-150 motion-reduce:transition-none', isOpen && 'rotate-90')}
              aria-hidden
            />
            {isOpen ? (
              <FolderOpen className="h-4 w-4 flex-none text-[color:var(--pj-folder)]" aria-hidden />
            ) : (
              <Folder className="h-4 w-4 flex-none text-[color:var(--pj-folder)]" aria-hidden />
            )}
            <span className="truncate">{n.name}</span>
          </button>
          {/* children hang off a thin guide line, like an editor's indent guides */}
          {isOpen && <div className="ml-[14px] border-l border-line pl-[6px]">{renderNodes(n.kids)}</div>}
        </div>
      );
    });

  const root = col.root || col.id;
  /* Wide screens (over 1180px, one panel) keep the file list beside the code; narrower ones and split
     view fold it into the toolbar button, opening as a panel over the code. */
  const folded = split && !full.on; /* full screen has the whole window, even from split view */
  const wideOnly = folded ? 'hidden' : 'hidden min-[1181px]:flex';
  const narrowOnly = folded ? 'flex' : 'flex min-[1181px]:hidden';
  /* Fill the screen exactly, so only the code (or the file list) scrolls, never the page.
     One panel: window minus top bar 60, main padding 16+16, footer 44. Split: the panel minus its bar 50
     and padding 24+40 (and the 52px tabs up to 1180px). */
  const height = split
    ? 'h-[calc(100dvh_-_220px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))] max-wide:h-[calc(100dvh_-_272px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))]'
    : 'h-[calc(100dvh_-_136px_-_env(safe-area-inset-top,0px)_-_env(safe-area-inset-bottom,0px))]';

  const treeBox = (
    <>
      <div className="flex flex-none items-center gap-2 border-b border-line px-4 py-[10px] text-[11px] font-semibold tracking-[.08em] text-mute uppercase">
        <FolderOpen className="h-[14px] w-[14px] flex-none text-[color:var(--pj-folder)]" aria-hidden />
        <span className="min-w-0 flex-1 truncate">{root}</span>
        <span className="font-mono tracking-normal normal-case">{t.files(pages.length)}</span>
      </div>
      <nav aria-label={t.fileList} className="min-h-0 flex-1 overflow-auto p-[6px]">
        {renderNodes(nodes)}
      </nav>
    </>
  );
  const tool = 'inline-flex h-8 flex-none cursor-pointer items-center gap-[6px] rounded-[7px] border px-[10px] font-sans text-[13px] leading-none';

  return (
    /* full screen: the README and the explanation use the whole width too (normally 820px, paragraphs 70ch) */
    <div
      ref={box}
      className={cx(
        'pj mx-auto flex min-h-[360px] gap-4',
        full.on ? cx(FULL, '[&_.md]:max-w-none [&_.md_li]:max-w-none [&_.md_p]:max-w-none') : cx('max-w-[1400px]', height),
      )}
      style={col.style}
    >
      {/* folders and files, beside the code on wide screens */}
      <aside className={cx(BOX, wideOnly, 'w-[260px] flex-none flex-col overflow-hidden')}>{treeBox}</aside>

      {/* the open file */}
      <section className={cx(BOX, 'relative flex min-w-0 flex-1 flex-col overflow-hidden border-t-[3px] border-t-acc')}>
        <div className="flex flex-none items-center gap-2 border-b border-line px-3 py-2">
          {/* narrow: the path is also the button that opens the file list */}
          <button
            type="button"
            aria-expanded={list}
            title={t.fileList}
            onClick={() => setList((v) => !v)}
            className={cx(
              narrowOnly,
              'h-8 min-w-0 flex-1 cursor-pointer items-center gap-2 rounded-[7px] border border-line px-[10px] text-left font-sans',
              list ? 'bg-acc/22 text-acc-ink' : 'bg-transparent text-ink hover:bg-hover',
            )}
          >
            <Folder className="h-4 w-4 flex-none text-[color:var(--pj-folder)]" aria-hidden />
            <span className="min-w-0 flex-1 truncate font-mono text-[13px]">{cur.title}</span>
            <ChevronDown className={cx('h-4 w-4 flex-none text-mute transition-transform duration-150 motion-reduce:transition-none', list && 'rotate-180')} aria-hidden />
          </button>
          <span className={cx(wideOnly, 'min-w-0 flex-1 items-center gap-2')}>
            <FileIcon name={cur.title} />
            <span className="truncate font-mono text-[13px] text-ink">{cur.title}</span>
          </span>
          {file?.note && (
            <button
              type="button"
              aria-pressed={notes}
              title={t.explain}
              onClick={() => setNotes((v) => !v)}
              className={cx(tool, notes ? 'border-acc bg-acc text-white' : 'border-line bg-bg text-ink hover:border-acc hover:text-acc-ink')}
            >
              <BookOpen className="h-[14px] w-[14px]" aria-hidden />
              <span className="max-phone:hidden">{t.explain}</span>
            </button>
          )}
          {file?.code && (
            <button type="button" title={t.copy} onClick={copyCode} className={cx(tool, 'border-line bg-bg text-ink hover:border-acc hover:text-acc-ink')}>
              {copied ? <Check className="h-[14px] w-[14px] text-acc-ink" aria-hidden /> : <Copy className="h-[14px] w-[14px]" aria-hidden />}
              <span className="max-phone:hidden">{copied ? t.copied : t.copy}</span>
            </button>
          )}
          <button
            type="button"
            aria-pressed={full.on}
            aria-label={full.on ? t.unfull : t.full}
            title={full.on ? t.unfull : t.full}
            onClick={full.toggle}
            className={cx(tool, 'px-2 border-line bg-bg text-ink hover:border-acc hover:text-acc-ink')}
          >
            {full.on ? <Minimize2 className="h-[14px] w-[14px]" aria-hidden /> : <Maximize2 className="h-[14px] w-[14px]" aria-hidden />}
          </button>
        </div>

        <div className="relative flex min-h-0 flex-1 flex-col">
          {/* narrow: the file list opens over the code and stays open until its button closes it */}
          {list && (
            <div className={cx(narrowOnly, 'absolute inset-y-0 left-0 z-10 w-[min(300px,88%)] flex-col border-r border-line bg-bg shadow-[8px_0_24px_-10px_rgb(0_0_0/0.35)]')}>
              {treeBox}
            </div>
          )}

          {!file ? (
            <p className="m-0 p-5 text-[14px] text-mute">{failed ? t.pageErr : t.loadingPage}</p>
          ) : file.preview ? (
            <div key={cur.id} className="fade-in min-h-0 flex-1 overflow-auto px-[clamp(16px,3vw,32px)] py-5">
              <div ref={mdBox} className="md mx-auto max-w-[820px]" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.preview }} />
            </div>
          ) : (
            <>
              <div
                key={cur.id}
                {...tip.bind}
                className={cx('pj-code fade-in min-h-0 flex-1 overflow-auto bg-code font-mono text-[13.5px] leading-[1.6]', notes && 'max-phone:hidden')}
              >
                <div className="flex min-w-max py-3">
                  <pre aria-hidden className="sticky left-0 m-0 flex-none border-r border-line bg-code pr-3 pl-4 text-right text-mute/70 select-none">
                    {Array.from({ length: file.lines }, (_, i) => i + 1).join('\n')}
                  </pre>
                  <pre className="m-0 pr-6 pl-4">
                    <code className="hljs" dangerouslySetInnerHTML={{ __html: file.html }} />
                  </pre>
                </div>
              </div>
              {refs && refs.length > 0 && (
                <p className={cx('m-0 flex-none truncate border-t border-line px-4 py-[5px] font-sans text-[12px] text-mute', notes && 'max-phone:hidden')}>
                  {t.symHint}
                </p>
              )}
              {/* the explanation: only after a click on its button; under the code, or in its place on phones */}
              {notes && file.note && (
                <div className="flex h-[48%] min-h-[160px] flex-none flex-col border-t-2 border-acc max-phone:h-auto max-phone:flex-1 max-phone:border-t-0">
                  <div className="flex flex-none items-center gap-2 px-4 pt-3 pb-1">
                    <BookOpen className="h-4 w-4 flex-none text-acc-ink" aria-hidden />
                    <b className="flex-1 font-display text-[15px]">{t.explain}</b>
                    <button
                      type="button"
                      aria-label={t.gClose}
                      title={t.gClose}
                      onClick={() => setNotes(false)}
                      className="grid h-7 w-7 cursor-pointer place-items-center rounded-md border-0 bg-transparent text-mute hover:bg-hover hover:text-ink"
                    >
                      <X className="h-4 w-4" aria-hidden />
                    </button>
                  </div>
                  <div key={cur.id} className="min-h-0 flex-1 overflow-auto px-4 pb-4">
                    <div ref={noteBox} className="md text-[15px]" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.note }} />
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </section>
      {tip.node}
    </div>
  );
}
