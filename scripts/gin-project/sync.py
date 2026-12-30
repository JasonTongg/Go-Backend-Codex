#!/usr/bin/env python3
"""Keeps "API Toko Online: Project Jadi" (collection gin-project) equal to the last step of the slides.

    python3 scripts/gin-project/sync.py [STEPDIR]

STEPDIR is a step folder such as examples/gin-dari-nol/step34 (or just step34). Without it, the highest
stepNN in examples/gin-dari-nol is used. See README.md next to this file. The script:

1. copies the step's source files (.go, .yaml, .sql migrations, go.mod, go.sum; never uploads/ or binaries) to
   examples/gin-project/id, and the same files with only the comments translated to examples/gin-project/en
   (translations from scripts/dari-nol/comments.en.json, the slides' own, plus EXTRA below; a comment
   without a translation stops the script before anything is written);
2. updates the gin-project collection in public/manifest.json: one page per file (go.sum excepted), the
   pages of files that are gone removed (their .md files deleted), new files added (before the tests);
3. replaces the code block of every file page (ID and EN) with the file, keeping the explanation around
   it; a new file gets a page with a TODO explanation, which tests/project.test.ts rejects until written;
4. writes the step's name to examples/gin-project/SOURCE and prints which pages need a new or updated
   explanation.
"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
STEPS = os.path.join(ROOT, 'examples', 'gin-dari-nol')
DST = os.path.join(ROOT, 'examples', 'gin-project')
MANIFEST = os.path.join(ROOT, 'public', 'manifest.json')
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'dari-nol'))
from codecomments import split_comment  # noqa: E402

EN = json.load(open(os.path.join(ROOT, 'scripts', 'dari-nol', 'comments.en.json'), encoding='utf-8'))
# comments in the last step that no slide shows, so comments.en.json does not have them
EXTRA = {
    'sama seperti aplikasi: kalimat en + id': 'same as the app: sentences en + id',
    'client menyimpan token ini': 'the client keeps this token',
}
KEEP = ('go:', '+build', 'Code generated', 'Injectors from')
TODO = ('TODO: tulis penjelasan file ini.', 'TODO: write the explanation of this file.')
FENCE = re.compile(r'^```(\w*)\n([\s\S]*?)^```[ \t]*$', re.M)


def step_dir():
    if len(sys.argv) > 1:
        arg = sys.argv[1].rstrip('/')
        for cand in (arg, os.path.join(ROOT, arg), os.path.join(STEPS, arg)):
            if os.path.isdir(cand):
                return os.path.abspath(cand)
        sys.exit(f'no such step folder: {arg}')
    steps = sorted(d for d in os.listdir(STEPS) if re.fullmatch(r'step\d+', d))
    return os.path.join(STEPS, steps[-1])


def lang_of(path):
    if path.endswith('.sql'):
        return 'sql'
    return 'go' if path.endswith('.go') else 'yaml' if path.endswith('.yaml') else 'text'


def translate(line, lang, missing):
    if lang in ('text', 'sql'):  # migration files have no comments
        return line
    code, com = split_comment(line, lang)
    if not com:
        return line
    mark = '//' if lang == 'go' else '#'
    text = com[len(mark):].strip()
    if text.startswith(KEEP):
        return line
    en = EN.get(text, EXTRA.get(text))
    if en is None:
        missing.append(text)
        return line
    return code + mark + ' ' + en


def sources(src):
    for dp, dns, fns in os.walk(src):
        dns[:] = sorted(d for d in dns if d != 'uploads')
        for f in sorted(fns):
            if f.endswith(('.go', '.yaml', '.sql')) or f in ('go.mod', 'go.sum'):
                yield os.path.relpath(os.path.join(dp, f), src).replace(os.sep, '/')


def slug(title):
    return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')


def code_block(md):
    return next((f for f in FENCE.finditer(md) if f.group(1) != 'anim'), None)


src = step_dir()
step = os.path.basename(src)
files = list(sources(src))
texts = {'id': {}, 'en': {}}
missing = []
for rel in files:
    text = open(os.path.join(src, rel), encoding='utf-8').read()
    texts['id'][rel] = text
    texts['en'][rel] = '\n'.join(translate(x, lang_of(rel), missing) for x in text.split('\n'))
if missing:
    sys.exit('no English for these comments (add them to comments.en.json or EXTRA):\n  ' + '\n  '.join(sorted(set(missing))))

# 1. the code
for lang in ('id', 'en'):
    out = os.path.join(DST, lang)
    if os.path.isdir(out):
        shutil.rmtree(out)
    for rel, text in texts[lang].items():
        os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
        open(os.path.join(out, rel), 'w', encoding='utf-8').write(text)
old_source = open(os.path.join(DST, 'SOURCE')).read().strip() if os.path.exists(os.path.join(DST, 'SOURCE')) else ''
open(os.path.join(DST, 'SOURCE'), 'w').write(step + '\n')
print(f'{step}: {len(files)} files in examples/gin-project/id and /en')

# 2. the manifest: README.md and docs/*.md stay, file pages follow the step's files
man = json.load(open(MANIFEST, encoding='utf-8'))
col = next(c for c in man['collections'] if c['id'] == 'gin-project')
shown = [f for f in files if f != 'go.sum']
kept, removed = [], []
for p in col['pages']:
    if p['title'].endswith('.md') or p['title'] in shown:
        kept.append(p)
    else:
        removed.append(p)
have = {p['title'] for p in kept}
added = [t for t in shown if t not in have]
page = lambda t: {'id': slug(t), 'title': t, 'file': f'content/gin-project/{slug(t)}.md', 'file_en': f'content/en/gin-project/{slug(t)}.md'}
for t in added:
    at = len(kept)
    if not t.endswith('_test.go'):  # new code files go before the tests
        at = next((i for i, p in enumerate(kept) if p['title'].endswith('_test.go')), len(kept))
    kept.insert(at, page(t))
col['pages'] = kept
col.setdefault('en', {})['titles'] = {p['id']: p['title'] for p in kept}
open(MANIFEST, 'w', encoding='utf-8').write(json.dumps(man, indent=2, ensure_ascii=False) + '\n')
for p in removed:
    for key in ('file', 'file_en'):
        f = os.path.join(ROOT, 'public', p[key])
        if os.path.exists(f):
            os.remove(f)

# 3. the code block of every file page
changed = []
for p in kept:
    if p['title'].endswith('.md'):
        continue
    for i, (lang, key) in enumerate((('id', 'file'), ('en', 'file_en'))):
        path = os.path.join(ROOT, 'public', p[key])
        code = texts[lang][p['title']]
        if not code.endswith('\n'):
            code += '\n'
        if not os.path.exists(path):
            md = f'{TODO[i]}\n\n```{lang_of(p["title"]).replace("text", "go")}\n{code}```\n'
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(md)
            continue
        md = open(path, encoding='utf-8').read()
        m = code_block(md)
        if not m:
            sys.exit(f'{p[key]}: no code block')
        if m.group(2) != code:
            open(path, 'w', encoding='utf-8').write(md[:m.start(2)] + code + md[m.end(2):])
            if lang == 'id':
                changed.append(p['title'])

# 4. what is left for a person to write
todo = [p['title'] for p in kept if not p['title'].endswith('.md')
        and TODO[0] in open(os.path.join(ROOT, 'public', p['file']), encoding='utf-8').read()]
print(f'pages: {len(kept)} ({len(added)} added, {len(removed)} removed, {len(changed)} with new code)')
for title, what in [(t, 'removed') for t in (p['title'] for p in removed)] + [(t, 'code changed: check the explanation') for t in changed] + [(t, 'needs an explanation (ID and EN)') for t in todo]:
    print(f'  {title}: {what}')
if old_source and old_source != step:
    print(f'source moved from {old_source} to {step}: review README.md and docs/curl.md (step number, endpoints,')
    print('  folder tree, real curl outputs), the "Di slide / In the slides" lines, and the diagrams.')
print('next: python3 scripts/symbols/gen.py && node scripts/bundle.mjs && npm test')
