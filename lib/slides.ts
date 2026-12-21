/* A page marked `"slides": true` in the manifest is shown one slide at a time (components/SlideDeck.tsx).
   Its markdown is cut at each `## ` heading outside a fenced code block: that heading is the slide's
   title and starts it. Text before the first `## ` is the cover slide, titled with the page title;
   an empty cover is left out. `### ` stays inside its slide as a normal subheading. */
import { norm } from './docs.ts';

export type Slide = {
  /* the heading text as written (may hold inline markdown such as `code`) */
  title: string;
  /* the slide's body, without its own `## ` line */
  md: string;
  /* the cover slide (text before the first `## `) */
  cover: boolean;
  /* the ## and ### headings in this slide, as written: used to open the slide a search result points at */
  heads: string[];
};

const H2 = /^ {0,3}##[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/;
const H3 = /^ {0,3}###[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$/;
const FENCE = /^ {0,3}(`{3,}|~{3,})/;

export function splitSlides(md: string, coverTitle: string): Slide[] {
  const out: Slide[] = [];
  let cur: Slide = { title: coverTitle, md: '', cover: true, heads: [] };
  let lines: string[] = [];
  /* the open fence (its character and length), or null outside code */
  let fence: { ch: string; len: number } | null = null;
  const close = () => {
    cur.md = lines.join('\n').replace(/^\s*\n/, '').replace(/\s+$/, '');
    if (!cur.cover || cur.md) out.push(cur);
  };
  for (const line of md.replace(/\r\n?/g, '\n').split('\n')) {
    const f = line.match(FENCE);
    if (f) {
      const ch = f[1][0],
        len = f[1].length;
      if (!fence) fence = { ch, len };
      /* a closing fence: same character, at least as long, nothing after it */
      else if (ch === fence.ch && len >= fence.len && /^(`+|~+)$/.test(line.trim())) fence = null;
      lines.push(line);
      continue;
    }
    if (!fence) {
      const h2 = line.match(H2);
      if (h2) {
        close();
        cur = { title: h2[1], md: '', cover: false, heads: [h2[1]] };
        lines = [];
        continue;
      }
      const h3 = line.match(H3);
      if (h3) cur.heads.push(h3[1]);
    }
    lines.push(line);
  }
  close();
  return out;
}

/* The slide holding a heading. `want` is a heading run through norm() (that is how search results and
   ask answers name the heading to open, see DocPage's pendingH). -1 when no slide has it. */
export function findSlide(slides: Slide[], want: string): number {
  const w = norm(want);
  return slides.findIndex((s) => s.heads.some((h) => norm(h) === w));
}
