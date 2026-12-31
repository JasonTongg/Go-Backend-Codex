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

/* Where a deck reopens. The reader's place is saved as the slide's number and title, because a deck
   grows when it is rewritten: the same number can then hold another slide. Tried in order: the saved
   number if its title still matches; the same title elsewhere (the nearest one); the first slide of the
   same step ("Langkah 12" / "Step 12", so switching language keeps the step); else the saved number,
   kept inside the deck. */
export type Spot = { i: number; title: string };
const stepOf = (title: string) => /^(?:Langkah|Step) (\d+)\b/.exec(title)?.[1];
export function resumeAt(slides: Slide[], spot: Spot | null): number {
  const n = slides.length;
  if (!spot || !n || !(spot.i > 0)) return 0;
  if (slides[spot.i]?.title === spot.title) return spot.i;
  let best = -1;
  slides.forEach((s, k) => {
    if (s.title === spot.title && (best < 0 || Math.abs(k - spot.i) < Math.abs(best - spot.i))) best = k;
  });
  if (best >= 0) return best;
  const step = stepOf(spot.title);
  if (step) {
    const k = slides.findIndex((s) => stepOf(s.title) === step);
    if (k >= 0) return k;
  }
  return Math.min(spot.i, n - 1);
}

/* the inline `code` names on a slide (outside code blocks) that are worth asking about: no paths, file
   names, numbers, flags, JSON or long phrases */
const GO_WORDS = new Set('defer go chan range make append map struct interface func goroutine nil package import const var type panic recover'.split(' '));
export function slideTerms(md: string): string[] {
  /* drop code blocks, and spans written with double backticks (``json:"id"``), so pairs of single
     backticks line up */
  const text = md.replace(/^(`{3,}|~{3,})[^\n]*\n[\s\S]*?^\1[ \t]*$/gm, '').replace(/``[^`\n]+``/g, '');
  const out: string[] = [];
  for (const m of text.matchAll(/`([^`\n]{2,32})`/g)) {
    /* a call is asked about by its name: failBind(c, err) -> failBind */
    const x = m[1].trim().replace(/^([\w.*&]+)\(.*\)$/, '$1');
    /* must start like code; short ALL-CAPS words are log levels or HTTP methods, not things to look up */
    if (!/^[A-Za-z_*&<[]/.test(x) || /^[A-Z]{2,7}$/.test(x)) continue;
    /* and look like code: punctuation, a capital or a digit, or a Go keyword (not a plain word) */
    if (!/[._()=<>*&[\]A-Z0-9]/.test(x) && !GO_WORDS.has(x)) continue;
    if (/^\d/.test(x) || /^[\d\s.,:%-]+$/.test(x) || /^-/.test(x) || /[/\\{}"']/.test(x) || /\.(go|ya?ml|sql|md|json|mod)$/.test(x)) continue;
    if (x.split(/\s+/).length > 3) continue;
    if (!out.includes(x)) out.push(x);
  }
  return out;
}

/* Whether a search hit is about a term (all of the term's words in its section heading or chapter title), not
   just mentioning it: only those become sample questions. */
export function about(term: string, heading: string, title: string): boolean {
  /* whole words: "get" is not about "getter", "return" not about "RETURNING"; a file name ("main.go")
     is code to copy, not an explanation */
  if (/\.(go|ya?ml|sql|md)\b/i.test(heading + ' ' + title)) return false;
  const hay = new Set((heading + ' ' + title).toLowerCase().split(/[^a-z0-9]+/));
  const words = term
    .toLowerCase()
    .split(/[^a-z0-9]+/)
    .filter((w) => w.length >= 3);
  return words.length > 0 && words.every((w) => hay.has(w));
}
