'use client';
/* An example project shown like a code editor (read-only): an explorer tree on the left, the open file on
   the right with line numbers, and an explanation panel under the code. Each page of a `kind: 'project'`
   collection is one file: its title is the path, its markdown holds the explanation and one code block
   (the file itself). Markdown files (README.md, docs/*.md) are shown as a rendered preview.
   Opening a file is a normal link (#collection--page), so it works with back/forward, search and split view. */
import { useEffect, useMemo, useState, type MouseEvent } from 'react';
import { Check, ChevronDown, ChevronRight, Copy, FileCode, FileText, Files, Folder, FolderOpen, Lock, Settings } from 'lucide-react';
import { T, type Lang } from '@/lib/i18n';
import { colTitle, href, pageText, type Col, type Fw, type Page } from '@/lib/docs';
import { highlightCode, renderDoc } from '@/lib/markdown';
import { folders, splitFile, tree, type Node as TreeNode } from '@/lib/project';
import { cx } from './cx';

function FileIcon({ name }: { name: string }) {
  if (/\.go$/.test(name)) return <FileCode className="h-4 w-4 flex-none text-[color:var(--vs-go)]" aria-hidden />;
  if (/\.md$/.test(name)) return <FileText className="h-4 w-4 flex-none text-[color:var(--vs-md)]" aria-hidden />;
  if (/\.(ya?ml|mod)$/.test(name)) return <Settings className="h-4 w-4 flex-none text-[color:var(--vs-cfg)]" aria-hidden />;
  return <FileText className="h-4 w-4 flex-none text-[color:var(--vs-mute)]" aria-hidden />;
}

const LANG_NAME: Record<string, string> = { go: 'Go', yaml: 'YAML', md: 'Markdown', bash: 'Shell' };

export function ProjectView({ lang, fw, col, pages, pg }: { lang: Lang; fw: Fw; col: Col; pages: Page[]; pg: Page | null }) {
  const t = T[lang];
  const nodes = useMemo(() => tree(pages), [pages]);
  const cur = pg || pages.find((p) => /^readme\.md$/i.test(p.title)) || pages[0];
  const [open, setOpen] = useState<Set<string>>(() => new Set(folders(nodes)));
  /* the explorer: shown beside the code on wide screens, over it (closed by default) on phones */
  const [side, setSide] = useState(true);
  useEffect(() => {
    if (matchMedia('(max-width:640px)').matches) setSide(false);
  }, []);
  const [notes, setNotes] = useState(true);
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

  const md = src?.pg === cur ? src.md : null;
  const isMd = /\.md$/i.test(cur.title);
  const file = useMemo(() => {
    if (md == null) return null;
    if (isMd) return { preview: renderDoc(md, t.copy).html, html: '', lines: 0, note: '', lang: 'md', code: '' };
    const f = splitFile(md);
    const code = f.code.replace(/\n$/, '');
    return {
      preview: '',
      html: highlightCode(code, f.lang),
      lines: code.split('\n').length,
      note: f.note ? renderDoc(f.note, t.copy).html : '',
      lang: f.lang,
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

  const row = 'flex h-[22px] w-full cursor-pointer items-center gap-[5px] pr-2 text-left text-[13px] leading-none whitespace-nowrap no-underline';
  const renderNodes = (ns: TreeNode<Page>[], depth: number) =>
    ns.map((n) => {
      const pad = { paddingLeft: 8 + depth * 12 };
      if (n.pg) {
        const on = n.pg === cur;
        return (
          <a
            key={n.path}
            href={href(col.id, n.pg.id)}
            style={pad}
            aria-current={on ? 'page' : undefined}
            onClick={() => {
              if (matchMedia('(max-width:640px)').matches) setSide(false);
            }}
            className={cx(row, 'pl-[22px]', on ? 'bg-[color:var(--vs-sel)] text-[color:var(--vs-ink-hi)]' : 'text-[color:var(--vs-ink)] hover:bg-[color:var(--vs-hover)]')}
          >
            <span className="w-4 flex-none" />
            <FileIcon name={n.name} />
            <span className="truncate">{n.name}</span>
          </a>
        );
      }
      const isOpen = open.has(n.path);
      return (
        <div key={n.path}>
          <button type="button" style={pad} className={cx(row, 'text-[color:var(--vs-ink)] hover:bg-[color:var(--vs-hover)]')} aria-expanded={isOpen} onClick={() => toggle(n.path)}>
            {isOpen ? <ChevronDown className="h-4 w-4 flex-none" aria-hidden /> : <ChevronRight className="h-4 w-4 flex-none" aria-hidden />}
            {isOpen ? (
              <FolderOpen className="h-4 w-4 flex-none text-[color:var(--vs-folder)]" aria-hidden />
            ) : (
              <Folder className="h-4 w-4 flex-none text-[color:var(--vs-folder)]" aria-hidden />
            )}
            <span className="truncate">{n.name}</span>
          </button>
          {isOpen && renderNodes(n.kids, depth + 1)}
        </div>
      );
    });

  const crumbs = cur.title.split('/');
  const root = col.root || col.id;

  return (
    <div style={col.style}>
      <h1 className="mt-0 mb-2 font-display text-[clamp(26px,3.4vw,34px)] leading-[1.15] font-bold tracking-[-0.015em]">{colTitle(col, lang)}</h1>
      <p className="mt-0 mb-5 text-[15px] text-mute">{t.files(pages.length)}</p>
      <div className="vs relative flex h-[min(860px,calc(100dvh_-_220px))] min-h-[480px] flex-col overflow-hidden rounded-[10px] border border-[color:var(--vs-line)] bg-[color:var(--vs-bg)] text-[color:var(--vs-ink)] shadow-[0_18px_40px_-24px_rgb(0_0_0/0.45)]">
        {/* title bar */}
        <div className="relative flex h-[34px] flex-none items-center gap-[7px] border-b border-[color:var(--vs-line)] bg-[color:var(--vs-bar)] px-3">
          <span className="h-3 w-3 rounded-full bg-[#ff5f57]" />
          <span className="h-3 w-3 rounded-full bg-[#febc2e]" />
          <span className="h-3 w-3 rounded-full bg-[#28c840]" />
          <span className="pointer-events-none absolute inset-x-16 truncate text-center text-[12px] text-[color:var(--vs-mute)]">
            {crumbs[crumbs.length - 1]} — {root}
          </span>
        </div>
        <div className="relative flex min-h-0 flex-1">
          {/* activity bar */}
          <div className="flex w-11 flex-none flex-col items-center border-r border-[color:var(--vs-line)] bg-[color:var(--vs-act)] pt-1">
            <button
              type="button"
              title={t.openFiles}
              aria-label={t.openFiles}
              aria-pressed={side}
              onClick={() => setSide((s) => !s)}
              className={cx(
                'grid h-11 w-11 cursor-pointer place-items-center border-l-2',
                side ? 'border-acc text-[color:var(--vs-ink-hi)]' : 'border-transparent text-[color:var(--vs-mute)] hover:text-[color:var(--vs-ink-hi)]',
              )}
            >
              <Files className="h-[22px] w-[22px]" aria-hidden />
            </button>
          </div>
          {/* explorer */}
          {side && (
            <nav
              aria-label={t.explorer}
              className="flex w-[240px] flex-none flex-col border-r border-[color:var(--vs-line)] bg-[color:var(--vs-side)] max-tablet:w-[210px] max-phone:absolute max-phone:inset-y-0 max-phone:left-11 max-phone:z-20 max-phone:w-[min(260px,calc(100%_-_56px))] max-phone:shadow-[8px_0_24px_-8px_rgb(0_0_0/0.4)]"
            >
              <div className="flex h-[35px] flex-none items-center px-5 text-[11px] font-semibold tracking-[.08em] text-[color:var(--vs-mute)] uppercase">{t.explorer}</div>
              <div className="flex h-[22px] flex-none items-center gap-1 px-1 text-[11px] font-bold tracking-[.04em] uppercase">
                <ChevronDown className="h-4 w-4" aria-hidden />
                {root}
              </div>
              <div className="min-h-0 flex-1 overflow-auto pb-4">{renderNodes(nodes, 0)}</div>
            </nav>
          )}
          {/* editor */}
          <div className="flex min-w-0 flex-1 flex-col">
            <div className="flex h-[35px] flex-none items-end bg-[color:var(--vs-tabs)]">
              <div className="flex h-[35px] min-w-0 items-center gap-[6px] border-t-2 border-r border-t-acc border-r-[color:var(--vs-line)] bg-[color:var(--vs-bg)] px-3 text-[13px] text-[color:var(--vs-ink-hi)]">
                <FileIcon name={cur.title} />
                <span className="truncate">{crumbs[crumbs.length - 1]}</span>
              </div>
            </div>
            <div className="flex h-[26px] flex-none items-center gap-1 border-b border-[color:var(--vs-line)] px-3 text-[12px] text-[color:var(--vs-mute)]">
              <span className="min-w-0 flex-1 truncate">{[root, ...crumbs].join(' › ')}</span>
              {file?.code && (
                <button type="button" onClick={copyCode} className="flex flex-none cursor-pointer items-center gap-1 rounded px-[6px] py-[2px] hover:bg-[color:var(--vs-hover)] hover:text-[color:var(--vs-ink-hi)]">
                  {copied ? <Check className="h-[14px] w-[14px]" aria-hidden /> : <Copy className="h-[14px] w-[14px]" aria-hidden />}
                  {copied ? t.copied : t.copy}
                </button>
              )}
            </div>
            {!file ? (
              <p className="m-0 p-5 text-[14px] text-[color:var(--vs-mute)]">{failed ? t.pageErr : t.loadingPage}</p>
            ) : file.preview ? (
              <div key={cur.id} className="min-h-0 flex-1 overflow-auto px-[max(3vw,20px)] py-6">
                <div className="md mx-auto max-w-[760px]" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.preview }} />
              </div>
            ) : (
              <>
                <div key={cur.id} className="vs-code min-h-0 flex-1 overflow-auto font-mono text-[13px] leading-[20px]">
                  <div className="flex min-w-max py-2">
                    <pre aria-hidden className="sticky left-0 m-0 flex-none bg-[color:var(--vs-bg)] pr-4 pl-3 text-right text-[color:var(--vs-gutter)] select-none">
                      {Array.from({ length: file.lines }, (_, i) => i + 1).join('\n')}
                    </pre>
                    <pre className="m-0 pr-6">
                      <code className="hljs" dangerouslySetInnerHTML={{ __html: file.html }} />
                    </pre>
                  </div>
                </div>
                {file.note && (
                  <div className={cx('flex flex-none flex-col border-t border-[color:var(--vs-line)]', notes && 'h-[38%] min-h-[140px]')}>
                    <button
                      type="button"
                      aria-expanded={notes}
                      onClick={() => setNotes((n) => !n)}
                      className="flex h-[30px] flex-none cursor-pointer items-center gap-1 px-3 text-[11px] font-semibold tracking-[.08em] text-[color:var(--vs-ink-hi)] uppercase"
                    >
                      {notes ? <ChevronDown className="h-4 w-4" aria-hidden /> : <ChevronRight className="h-4 w-4" aria-hidden />}
                      <span className="border-b border-acc pb-[2px]">{t.explain}</span>
                    </button>
                    {notes && (
                      <div key={cur.id} className="min-h-0 flex-1 overflow-auto px-5 pt-1 pb-5">
                        <div className="md vs-note max-w-[820px]" onClick={onMdClick} dangerouslySetInnerHTML={{ __html: file.note }} />
                      </div>
                    )}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
        {/* status bar */}
        <div className="flex h-[22px] flex-none items-center gap-4 bg-acc px-3 text-[12px] text-white">
          <span className="flex items-center gap-1">
            <Lock className="h-3 w-3" aria-hidden />
            {t.readOnly}
          </span>
          <span className="ml-auto">{file?.lines ? file.lines + ' ln' : ''}</span>
          <span>{LANG_NAME[file?.lang || ''] || ''}</span>
          <span>UTF-8</span>
        </div>
      </div>
    </div>
  );
}
