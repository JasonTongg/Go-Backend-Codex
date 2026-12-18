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

