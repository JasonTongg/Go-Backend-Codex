/* Helpers for the example project viewer (components/ProjectView.tsx), kept here so tests can use them. */
export type Node<P extends { title: string } = { title: string }> = { name: string; path: string; kids: Node<P>[]; pg?: P };

/* folders first, then files, each sorted by name (as editors do) */
export function tree<P extends { title: string }>(pages: P[]): Node<P>[] {
  const root: Node<P> = { name: '', path: '', kids: [] };
  for (const pg of pages) {
    const parts = pg.title.split('/');
    let at = root;
    parts.forEach((name, i) => {
      const path = parts.slice(0, i + 1).join('/');
      let n: Node<P> | undefined = at.kids.find((k) => k.name === name && !k.pg === (i < parts.length - 1));
      if (!n) {
        n = { name, path, kids: [] };
        if (i === parts.length - 1) n.pg = pg;
        at.kids.push(n);
      }
      at = n;
    });
  }
  const sort = (ns: Node<P>[]) => {
    ns.sort((a, b) => Number(!!a.pg) - Number(!!b.pg) || a.name.localeCompare(b.name, 'en', { sensitivity: 'base' }));
    ns.forEach((n) => sort(n.kids));
  };
  sort(root.kids);
  return root.kids;
}

export const folders = <P extends { title: string }>(ns: Node<P>[]): string[] => ns.flatMap((n) => (n.pg ? [] : [n.path, ...folders(n.kids)]));

/* the file's code: the first fenced block; the rest of the markdown is its explanation */
export function splitFile(md: string) {
  const m = md.match(/^```(\w*)\n([\s\S]*?)^```[ \t]*$/m);
  if (!m) return { lang: '', code: '', note: md };
  return { lang: m[1], code: m[2], note: (md.slice(0, m.index) + md.slice(m.index! + m[0].length)).trim() };
}


/* Hover docs for a project's code (content/<collection>.symbols.<lang>.json, built by scripts/symbols from
   the real Go type checker): every name in the code with its signature, parameters and results, explained
   in that language, and per page the places each is used: [line (1-based), column (0-based, UTF-16),
   length, symbol key]. `cat` says where a name comes from: Go builtin, a library, the project itself,
   an imported package, or a parameter / local variable. */
export type SymPart = { name: string; type: string; d: string };
export type Sym = {
  name: string;
  pkg: string;
  kind: 'func' | 'method' | 'type' | 'const' | 'var' | 'field' | 'pkg' | 'param' | 'local';
  cat: 'builtin' | 'lib' | 'own' | 'pkg' | 'param' | 'local';
  sig: string;
  d: string;
  params: SymPart[];
  returns: SymPart[];
  /* for the project's own symbols: the page (file) that declares it */
  decl?: string;
};
export type SymRef = [line: number, col: number, len: number, key: string];
export type Symbols = { symbols: Record<string, Sym>; refs: Record<string, SymRef[]> };

/* Wraps each referenced name in highlighted code (highlight.js HTML) in <span class="sym" data-k="key">.
   Positions count characters of the code text: tags are skipped and an entity such as &lt; is one
   character. A name never crosses a highlight.js tag, so the span sits inside one text run. */
export function markSymbols(html: string, refs: SymRef[]): string {
  if (!refs.length) return html;
  const starts = new Map<string, SymRef>();
  for (const r of refs) starts.set(r[0] + ':' + r[1], r);
  let out = '',
    line = 1,
    col = 0,
    left = 0; // characters still inside the open span
  for (let i = 0; i < html.length; ) {
    const ch = html[i];
    if (ch === '<') {
      const end = html.indexOf('>', i);
      out += html.slice(i, end + 1);
      i = end + 1;
      continue;
    }
    if (!left) {
      const r = starts.get(line + ':' + col);
      if (r) {
        out += '<span class="sym" data-k="' + r[3].replace(/[^\w.\-/:#]/g, '') + '">';
        left = r[2];
      }
    }
    let unit = ch;
    if (ch === '&') {
      const end = html.indexOf(';', i);
      unit = html.slice(i, end + 1);
    }
    out += unit;
    i += unit.length;
    if (ch === '\n') {
      line++;
      col = 0;
    } else col++;
    if (left && !--left) out += '</span>';
  }
  return out;
}
