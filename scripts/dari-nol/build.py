#!/usr/bin/env python3
"""Builds the Gin "Dari Nol sampai API Proper" slides from templates plus the tested code.

    python3 scripts/dari-nol/build.py

Templates: scripts/dari-nol/slides.id.md and slides.en.md. A line that is only a directive is replaced:

    @@code step03/main.go@@            the whole file, as a fenced block
    @@code step03/main.go 1-31@@       only lines 1..31
    @@code step10/internal/migrations/00001_create_products.sql@@   SQL files are shown as is
    @@diff step01/main.go step02/main.go@@          the change between two files, as Before/After blocks
    @@diff step05/main.go step06/x.go n=3@@         with 3 lines of context (default 2)
    @@diff step03/main.go step04/main.go hunks=1-4@@   only hunks 1..4 (split a long diff over slides)

Paths are relative to examples/gin-dari-nol (the code every step was run and tested with).
The English page gets the same code with its comments translated through comments.en.json; a comment
without a translation stops the build, so the two pages can't drift apart.
"""
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'examples', 'gin-dari-nol')
sys.path.insert(0, HERE)
from codecomments import split_comment  # noqa: E402

EN = json.load(open(os.path.join(HERE, 'comments.en.json'), encoding='utf-8'))
KEEP = ('go:', '+build', 'Code generated', 'Injectors from')
used = set()


def lang_of(path):
    if path.endswith('.go'):
        return 'go'
    if path.endswith('.yaml'):
        return 'yaml'
    if path.endswith('.sql'):
        return 'sql'
    return 'text'


def translate(line, lang):
    if lang in ('text', 'sql'):  # migration files have no comments
        return line
    code, com = split_comment(line, lang)
    if not com:
        return line
    mark = '//' if lang == 'go' else '#'
    text = com[len(mark):].strip()
    if text.startswith(KEEP):
        return line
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


def ranges(nums):
    """[2, 3, 4, 7] -> '2-4,7' (1-based line numbers inside one code block)"""
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f'{nums[i]}-{nums[j]}')
        i = j + 1
    return ','.join(out)


def trim(lines, marks):
    """drop empty context lines at the start and end of a block, keeping the marks on the right lines"""
    lines, marks = list(lines), list(marks)
    while lines and lines[0] == '' and 1 not in marks:
        lines.pop(0)
        marks = [m - 1 for m in marks]
    while lines and lines[-1] == '' and len(lines) not in marks:
        lines.pop()
    return lines, marks


def diff_block(args, en):
    """A change between two files, shown as "Before" and "After" code blocks (no +/- lines).
    Lines that are removed or changed get a red background in Before (```go:del=2,3), lines that are
    added or changed get a green one in After (```go:add=2-4); lib/markdown.ts draws them. A hunk that
    only adds lines shows After alone. One sentence first says how many lines are added, changed, removed."""
    old, new = args[0], args[1]
    n, pick = 2, None
    for extra in args[2:]:
        if extra.startswith('n='):
            n = int(extra[2:])
        elif extra.startswith('hunks='):
            pick = tuple(map(int, extra[6:].split('-')))
    a, b = read(old, en), read(new, en)
    groups = list(difflib.SequenceMatcher(None, a, b).get_grouped_opcodes(n))  # same hunks as unified_diff
    if not groups or all(op == 'equal' for g in groups for op, *_ in g):
        sys.exit(f'no difference between {old} and {new}')
    if pick:
        lo, hi = pick if len(pick) == 2 else (pick[0], pick[0])
        if not (1 <= lo <= hi <= len(groups)):
            sys.exit(f'bad hunks {lo}-{hi} for {old} -> {new} ({len(groups)} hunks)')
        groups = groups[lo - 1:hi]
    lang = lang_of(new)
    added = changed = removed = 0
    blocks = []
    for g in groups:
        i0, j0 = g[0][1], g[0][3]
        i9, j9 = g[-1][2], g[-1][4]
        dels, adds = [], []
        for op, i1, i2, j1, j2 in g:
            if op in ('replace', 'delete'):
                dels += range(i1 - i0 + 1, i2 - i0 + 1)
            if op in ('replace', 'insert'):
                adds += range(j1 - j0 + 1, j2 - j0 + 1)
            if op == 'insert':
                added += j2 - j1
            elif op == 'delete':
                removed += i2 - i1
            elif op == 'replace':
                k = min(i2 - i1, j2 - j1)
                changed += k
                added += (j2 - j1) - k
                removed += (i2 - i1) - k
        if dels:
            lines, marks = trim(a[i0:i9], dels)
            blocks += ['', '**Before**' if en else '**Sebelum**', '', f'```{lang}:del={ranges(marks)}'] + lines + ['```']
        lines, marks = trim(b[j0:j9], adds)
        blocks += ['', '**After**' if en else '**Sesudah**', '']
        blocks += [f'```{lang}:add={ranges(marks)}' if marks else f'```{lang}'] + lines + ['```']
    path = re.sub(r'^[^/]+/', '', new)
    if en:
        words = [('add', added), ('change', changed), ('remove', removed)]
        parts = [f'{w} {c} line{"s" if c > 1 else ""}' for w, c in words if c]
        head = f'In `{path}`: ' + ', '.join(parts) + '.'
    else:
        words = [('tambah', added), ('ubah', changed), ('hapus', removed)]
        parts = [f'{w} {c} baris' for w, c in words if c]
        head = f'Di `{path}`: ' + ', '.join(parts) + '.'
    return [head] + blocks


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
    dest = os.path.join(ROOT, 'public', 'content', *(['en'] if lang == 'en' else []), 'dari-nol', '01-slides.md')
    text = '\n'.join(out).rstrip('\n') + '\n'
    open(dest, 'w', encoding='utf-8').write(text)
    slides = sum(1 for x in text.split('\n') if x.startswith('## '))
    print(f'{os.path.relpath(dest, ROOT)}: {slides + 1} slides')


build('id')
build('en')
unused = set(EN) - used
if unused:
    print('unused translations (fine if the code moved on):', *sorted(unused), sep='\n  ')
