/* Builds out-artifact/ from out/ for hosts that reserve paths starting with "_" (such as claude.ai artifacts).
   Next.js puts its files in _next/; this copies them to assets/ and rewrites the references.
   Only index.html, the favicon, the JS/CSS it loads and the self-hosted font files are copied; manifest.json and content/ are served as they are. */
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const src = 'out', dst = 'out-artifact';
if (!existsSync(join(src, 'index.html'))) throw new Error('run `next build` first');
rmSync(dst, { recursive: true, force: true });
mkdirSync(dst);

const rewrite = (s) => s.replaceAll('./_next/', './assets/');
/* the favicon (app/icon.svg) is linked from the site root; make it relative like the other assets */
const rewriteHtml = (s) => rewrite(s).replaceAll('href="/icon.svg', 'href="./icon.svg');
const walk = (d) => readdirSync(d).flatMap((f) => (statSync(join(d, f)).isDirectory() ? walk(join(d, f)) : [join(d, f)]));

writeFileSync(join(dst, 'index.html'), rewriteHtml(readFileSync(join(src, 'index.html'), 'utf8')));
cpSync(join(src, 'icon.svg'), join(dst, 'icon.svg'));
const files = ['index.html', 'icon.svg'];
for (const f of ['chunks', 'media'].flatMap((d) => (existsSync(join(src, '_next/static', d)) ? walk(join(src, '_next/static', d)) : []))) {
  const out = join(dst, 'assets', relative(join(src, '_next'), f));
  mkdirSync(join(out, '..'), { recursive: true });
  if (/\.(js|css)$/.test(f)) writeFileSync(out, rewrite(readFileSync(f, 'utf8')));
  else cpSync(f, out);
  files.push(relative(dst, out));
}
const left = files.filter((f) => f.split('/').some((p) => p.startsWith('_')) || readFileSync(join(dst, f), 'utf8').includes('_next/'));
if (left.length) throw new Error('still references _next or uses a _ path: ' + left.join(', '));
console.log(files.join('\n'));
