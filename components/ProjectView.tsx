'use client';
/* An example project: a folder-and-file sidebar on the left, the open file on the right (a code box with
   line numbers, then its explanation). Each page of a `kind: 'project'` collection is one file: its title is
   the path, its markdown holds the explanation and one code block (the file itself). Markdown files
   (README.md, docs/*.md) are shown rendered. Opening a file is a normal link (#collection--page), so it
   works with back/forward, search and split view. Up to 1180px wide (where the site sidebar takes
   room) and in split view, the file list folds into a button. */
import { useContext, useEffect, useMemo, useState, type MouseEvent } from 'react';
import { Check, ChevronDown, ChevronRight, Copy, FileCode, FileText, Folder, FolderOpen, Settings } from 'lucide-react';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, href, pageText, type Col, type Fw, type Page } from '@/lib/docs';
import { highlightCode, renderDoc } from '@/lib/markdown';
import { folders, splitFile, tree, type Node as TreeNode } from '@/lib/project';
import { PaneCtx } from './Views';
import { cx } from './cx';

function FileIcon({ name }: { name: string }) {
  if (/\.go$/.test(name)) return <FileCode className="h-4 w-4 flex-none text-[color:var(--pj-go)]" aria-hidden />;
  if (/\.md$/.test(name)) return <FileText className="h-4 w-4 flex-none text-[color:var(--pj-md)]" aria-hidden />;
  if (/\.(ya?ml|mod)$/.test(name)) return <Settings className="h-4 w-4 flex-none text-[color:var(--pj-cfg)]" aria-hidden />;
  return <FileText className="h-4 w-4 flex-none text-mute" aria-hidden />;
}

const BOX = 'rounded-xl border border-line bg-bg';

export function ProjectView({ lang, fw, col, pages, pg }: { lang: Lang; fw: Fw; col: Col; pages: Page[]; pg: Page | null }) {
  const t = T[lang];
  const { split, toTop } = useContext(PaneCtx);
  const nodes = useMemo(() => tree(pages), [pages]);
  const cur = pg || pages.find((p) => /^readme\.md$/i.test(p.title)) || pages[0];
  const [open, setOpen] = useState<Set<string>>(() => new Set(folders(nodes)));
  /* the file list when folded (up to 1180px, or split view); always shown otherwise.
     It stays open while you move between files: only its own button closes it. */
  const [list, setList] = useState(false);
  const [copied, setCopied] = useState(false);

  const [src, setSrc] = useState<{ pg: Page; md: string } | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let live = true;
    setFailed(false);
    setCopied(false);
    pageText(cur, lang, fw).then(
      (r) => {
        if (live) setSrc({ pg: cur, md: r.md });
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

  const md = src?.pg === cur ? src.md : null;
  const isMd = /\.md$/i.test(cur.title);
  const file = useMemo(() => {
    if (md == null) return null;
    if (isMd) return { preview: renderDoc(md, t.copy).html, html: '', lines: 0, note: '', code: '' };
    const f = splitFile(md);
    const code = f.code.replace(/\n$/, '');
    return {
      preview: '',
      html: highlightCode(code, f.lang),
      lines: code.split('\n').length,
      note: f.note ? renderDoc(f.note, t.copy).html : '',
      code,
    };
  }, [md, isMd, t.copy]);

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
  /* in split view each panel is narrow, so the file list always folds into its button there */
  const fold = split ? '' : 'min-[1181px]:';

  return (
    <div className="pj mx-auto max-w-[1180px]" style={col.style}>
      <div className="mb-2 flex items-center gap-2 text-[14px] text-mute">
        <a className="font-semibold text-acc-ink no-underline" href="#">
          {t.home}
        </a>
      </div>
      <h1 className="mt-0 mb-2 font-display text-[clamp(28px,3.6vw,38px)] leading-[1.1] font-semibold tracking-[-0.02em]">{colTitle(col, lang)}</h1>
      <p className="mt-0 mb-6 text-[15px] text-mute">{t.files(pages.length)}</p>

      <div className={cx('grid gap-5', split ? 'grid-cols-[minmax(0,1fr)]' : 'grid-cols-[260px_minmax(0,1fr)] max-wide:grid-cols-[minmax(0,1fr)]')}>
        {/* folders and files */}
        <aside className={cx(BOX, 'self-start overflow-hidden', !split && 'min-[1181px]:sticky min-[1181px]:top-[76px]')}>
          <button
            type="button"
            aria-expanded={list}
            onClick={() => setList((v) => !v)}
            className={cx('flex w-full cursor-pointer items-center gap-2 border-0 bg-transparent px-4 py-3 text-left font-sans text-[14px] font-semibold text-ink hover:bg-hover', fold + 'hidden')}
          >
            <Folder className="h-4 w-4 flex-none text-[color:var(--pj-folder)]" aria-hidden />
            <span className="flex-none">{t.fileList}</span>
            {/* while folded, say which file is open */}
            <span className="min-w-0 flex-1 truncate font-mono text-[12px] font-normal text-mute">{list ? '' : cur.title}</span>
            <span className="rounded-full bg-[color:color-mix(in_srgb,var(--acc)_14%,var(--bg))] px-2 py-[2px] font-mono text-[11px] font-semibold text-acc-ink">{pages.length}</span>
            <ChevronDown className={cx('h-4 w-4 flex-none text-mute transition-transform duration-150 motion-reduce:transition-none', !list && '-rotate-90')} aria-hidden />
          </button>
          <div className={cx(!list && 'hidden', fold + 'block')}>
            <div className={cx('flex items-center gap-2 border-b border-line px-4 py-[10px] text-[11px] font-semibold tracking-[.08em] text-mute uppercase', split ? 'border-t' : 'max-wide:border-t')}>
              <FolderOpen className="h-[14px] w-[14px] flex-none text-[color:var(--pj-folder)]" aria-hidden />
              <span className="min-w-0 flex-1 truncate">{root}</span>
              <span className="font-mono tracking-normal normal-case">{t.files(pages.length)}</span>
            </div>
            <nav aria-label={t.fileList} className="max-h-[calc(100vh_-_200px)] overflow-auto p-[6px]">
              {renderNodes(nodes)}
            </nav>
          </div>
        </aside>

        {/* the open file */}
        <section className="min-w-0">
          {!file ? (
            <p className="m-0 p-5 text-[14px] text-mute">{failed ? t.pageErr : t.loadingPage}</p>
          ) : file.preview ? (
            <div className={cx(BOX, 'px-[clamp(18px,3vw,32px)] py-5')}>
              <div className="mb-4 flex items-center gap-2 border-b border-line pb-3 font-mono text-[13px] text-mute">
                <FileIcon name={cur.title} />
                {cur.title}
              </div>
              <div className="md" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.preview }} />
            </div>
          ) : (
            <>
              <div className={cx(BOX, 'overflow-hidden border-t-[3px] border-t-acc')}>
                <div className="flex items-center gap-2 border-b border-line px-4 py-[9px]">
                  <FileIcon name={cur.title} />
                  <span className="min-w-0 flex-1 truncate font-mono text-[13px] text-ink">{cur.title}</span>
                  <button
                    type="button"
                    onClick={copyCode}
                    className="inline-flex h-7 flex-none cursor-pointer items-center gap-[5px] rounded-[7px] border border-line bg-bg px-[9px] text-[12px] leading-none hover:border-acc hover:text-acc-ink"
                  >
                    {copied ? <Check className="h-[13px] w-[13px] text-acc-ink" aria-hidden /> : <Copy className="h-[13px] w-[13px]" aria-hidden />}
                    {copied ? t.copied : t.copy}
                  </button>
                </div>
                <div key={cur.id} className="pj-code max-h-[75vh] overflow-auto bg-code font-mono text-[13.5px] leading-[1.6]">
                  <div className="flex min-w-max py-3">
                    <pre aria-hidden className="sticky left-0 m-0 flex-none border-r border-line bg-code pr-3 pl-4 text-right text-mute/70 select-none">
                      {Array.from({ length: file.lines }, (_, i) => i + 1).join('\n')}
                    </pre>
                    <pre className="m-0 pr-6 pl-4">
                      <code className="hljs" dangerouslySetInnerHTML={{ __html: file.html }} />
                    </pre>
                  </div>
                </div>
              </div>
              {file.note && (
                <div className="mt-6">
                  <h2 className="mt-0 mb-2 font-display text-[20px] font-semibold">{t.explain}</h2>
                  <div className="md" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.note }} />
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  );
}
