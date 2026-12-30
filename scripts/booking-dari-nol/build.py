#!/usr/bin/env python3
"""Builds the "API Booking Tiket: Dari Nol sampai API Proper" slides from templates plus the tested code.

    python3 scripts/booking-dari-nol/build.py            build both pages
    python3 scripts/booking-dari-nol/build.py --missing  list comments in examples/ that have no English yet

Templates: scripts/booking-dari-nol/slides.id.md and slides.en.md. A line that is only a directive is replaced:

    @@code step03/cmd/api/main.go@@          the whole file, as a fenced block
    @@code step03/cmd/api/main.go 1-31@@     only lines 1..31
    @@diff step01/main.go step02/main.go@@  unified diff between two files
    @@diff step05/a.go step06/a.go n=3@@    with 3 lines of context (default 2)
    @@diff step03/a.go step04/a.go hunks=1-4@@   only hunks 1..4 (split a long diff over slides)

Paths are relative to examples/booking-dari-nol (the code every step was run and tested with).
The English page gets the same code with its comments (Go //, YAML #, SQL --) translated through
comments.en.json; a comment without a translation stops the build, so the two pages can't drift apart.
"""
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'examples', 'booking-dari-nol')
sys.path.insert(0, HERE)
from codecomments import MARKERS, split_comment  # noqa: E402

EN = json.load(open(os.path.join(HERE, 'comments.en.json'), encoding='utf-8'))
KEEP = ('go:', '+build', 'Code generated', 'Injectors from', '+goose')
used = set()


def lang_of(path):
    return {'go': 'go', 'yaml': 'yaml', 'sql': 'sql'}.get(path.rsplit('.', 1)[-1], 'text')


def comment_of(line, lang):
    """(code, marker, text) of a line's comment that needs a translation, or None"""
    if lang not in MARKERS:
        return None
    code, com = split_comment(line, lang)
    mark = MARKERS[lang]
    text = com[len(mark):].strip()
    if not text or text.startswith(KEEP):
        return None
    return code, mark, text


def translate(line, lang):
    c = comment_of(line, lang)
    if not c:
        return line
    code, mark, text = c
    if text not in EN:
        sys.exit(f'no English for comment: {text!r}')
    used.add(text)
    return code + mark + ' ' + EN[text]


def read(path, en):
    full = os.path.join(SRC, path)
    if not os.path.exists(full):
        sys.exit(f'missing file: {path}')
    lines = open(full, encoding='utf-8').read().rstrip('\n').split('\n')
    if en:
        lines = [translate(x, lang_of(path)) for x in lines]
    return lines


def code_block(args, en):
    path = args[0]
    lines = read(path, en)
    if len(args) > 1:
        a, b = map(int, args[1].split('-'))
        if not (1 <= a <= b <= len(lines)):
            sys.exit(f'bad range {args[1]} for {path} ({len(lines)} lines)')
        lines = lines[a - 1:b]
    return ['```' + lang_of(path)] + lines + ['```']


def diff_block(args, en):
    old, new = args[0], args[1]
    n, pick = 2, None
    for extra in args[2:]:
        if extra.startswith('n='):
            n = int(extra[2:])
        elif extra.startswith('hunks='):
            pick = tuple(map(int, extra[6:].split('-')))
    a, b = read(old, en), read(new, en)
    hunks = []
    for line in difflib.unified_diff(a, b, n=n, lineterm=''):
        if line.startswith('---') or line.startswith('+++'):
            continue
        if line.startswith('@@'):
            hunks.append([])
            continue
        hunks[-1].append(line)
    if not hunks:
        sys.exit(f'no difference between {old} and {new}')
    if pick:
        lo, hi = pick if len(pick) == 2 else (pick[0], pick[0])
        if not (1 <= lo <= hi <= len(hunks)):
            sys.exit(f'bad hunks {lo}-{hi} for {old} -> {new} ({len(hunks)} hunks)')
        hunks = hunks[lo - 1:hi]
    out = []
    for i, h in enumerate(hunks):
        if i:
            out.append('@@ ... @@')
        out.extend(h)
    return ['```diff'] + out + ['```']


def build(lang):
    src = os.path.join(HERE, f'slides.{lang}.md')
    out = []
    for line in open(src, encoding='utf-8').read().split('\n'):
        m = re.fullmatch(r'@@(code|diff) (.+?)@@', line.strip())
        if not m:
            out.append(line)
            continue
        args = m.group(2).split()
        fn = code_block if m.group(1) == 'code' else diff_block
        out.extend(fn(args, lang == 'en'))
    dest = os.path.join(ROOT, 'public', 'content', *(['en'] if lang == 'en' else []), 'booking', '01-slides.md')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    text = '\n'.join(out).rstrip('\n') + '\n'
    open(dest, 'w', encoding='utf-8').write(text)
    slides = sum(1 for x in text.split('\n') if x.startswith('## '))
    print(f'{os.path.relpath(dest, ROOT)}: {slides + 1} slides')


def missing():
    """every comment in examples/booking-dari-nol without a translation, once, in file order"""
    seen = {}
    for dp, dns, fns in sorted(os.walk(SRC)):
        dns.sort()
        for f in sorted(fns):
            lang = lang_of(f)
            for line in open(os.path.join(dp, f), encoding='utf-8').read().split('\n'):
                c = comment_of(line, lang)
                if c and c[2] not in EN:
                    seen.setdefault(c[2], os.path.relpath(os.path.join(dp, f), SRC))
    for text, where in seen.items():
        print(f'{where}\t{text}')
    print(f'{len(seen)} comment(s) without English', file=sys.stderr)


if '--missing' in sys.argv:
    missing()
    sys.exit(0)
build('id')
build('en')
unused = set(EN) - used
if unused:
    print('translations no slide uses (fine: the finished project may show them):', len(unused))
