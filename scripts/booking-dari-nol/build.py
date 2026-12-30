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


DECL = re.compile(r'^(func|type|var|const|import)\b')
ROUTE = re.compile(r'\.(GET|POST|PUT|PATCH|DELETE)\("([^"]+)"')


def indent(line):
    return len(line) - len(line.lstrip('\t'))


def closes(line):
    """a top-level closing brace; not the '}{' between a struct type and its values (var x = []struct{...}{...})"""
    return line.startswith('}') and not line.rstrip().endswith('{')


def go_decl(lines, k):
    """the top-level Go declaration around line index k: (start, end) or None. A doc comment right above a
    declaration belongs to it."""
    j = k
    while j < len(lines) and lines[j].startswith('//'):
        j += 1
    if j < len(lines) and DECL.match(lines[j]) and (j == k or lines[k].startswith('//')):
        k = j
    for s in range(k, -1, -1):
        if DECL.match(lines[s]):
            # a func ends at its closing brace (its parameter list may span lines: ") *gin.Engine {");
            # import/var/const ( ... ) at the lone ")"; a struct or interface at "}"
            head = lines[s].rstrip()
            if head.startswith('func') or head.endswith('{'):
                e = next((x for x in range(s + 1, len(lines)) if closes(lines[x])), len(lines) - 1)
            elif head.endswith('('):
                e = next((x for x in range(s + 1, len(lines)) if lines[x].rstrip() == ')'), len(lines) - 1)
            else:
                e = s
            return (s, e) if k <= e else None
        if s < k and (closes(lines[s]) or lines[s].rstrip() == ')'):
            return None
    return None


def go_name(line, en):
    """'func (h *Handler) List(c *gin.Context) {' -> 'method `Handler.List`'"""
    m = re.match(r'func \(\w+ \*?(\w+)\) (\w+)', line)
    if m:
        return f'method `{m[1]}.{m[2]}`'
    m = re.match(r'func (\w+)', line)
    if m:
        return f'{"function" if en else "fungsi"} `{m[1]}`'
    m = re.match(r'type (\w+) (struct|interface)', line)
    if m:
        return f'{m[2]} `{m[1]}`'
    m = re.match(r'type (\w+)', line)
    if m:
        return f'{"type" if en else "tipe"} `{m[1]}`'
    m = re.match(r'(var|const) (\w+)', line)
    if m and m[2] != '(':
        return f'`{m[1]} {m[2]}`'
    word = line.split()[0]
    return f'the `{word}` block' if en else f'bagian `{word}`'


def go_where(lines, k, new_decl, en):
    """where line index k sits: 'function `main` → the `GET /products` handler', or None between declarations"""
    d = go_decl(lines, k)
    if not d:
        return None
    s, e = d
    name = go_name(lines[s], en)
    if new_decl(s, e):
        return (f'new {name}' if en else f'{name} baru') if not name.startswith('the ') else name
    # a route handler written inside the function (gofmt indents with tabs): the nearest opener above
    depth, route = indent(lines[k]), None
    for x in range(k - 1, s, -1):
        if lines[x].strip() and indent(lines[x]) < depth:
            depth = indent(lines[x])
            m = ROUTE.search(lines[x])
            if m and lines[x].rstrip().endswith('{'):
                route = f'{m[1]} {m[2]}'
                break
    if route:
        name += f' → the `{route}` handler' if en else f' → handler `{route}`'
    return name


def yaml_where(lines, k, en):
    for x in range(k, -1, -1):
        m = re.match(r'^([\w-]+):', lines[x])
        if m:
            return f'the `{m[1]}:` section' if en else f'bagian `{m[1]}:`'
    return None


def where(old_lines, new_lines, g, lang, en):
    """one line per hunk: which declaration it touches and which lines of the old file (as it is in the
    reader's editor before the change)"""
    names = []

    def add(n):
        if n and n not in names:
            names.append(n)

    for op, i1, i2, j1, j2 in g:
        if op == 'equal':
            continue
        for side, lo, hi, other in ((old_lines, i1, i2, 'del'), (new_lines, j1, j2, 'add')):
            for k in range(lo, hi):
                if not side[k].strip():
                    continue
                if lang == 'go':
                    whole = (lambda s, e, lo=lo, hi=hi: lo <= s and e < hi) if other == 'add' else (lambda s, e: False)
                    n = go_where(side, k, whole, en)
                    if n is None and other == 'del':
                        d = go_decl(side, k)
                        n = d and go_name(side[d[0]], en)
                    if other == 'del' and n:
                        d = go_decl(side, k)
                        if d and lo <= d[0] and d[1] < hi:
                            n = f'{n} (removed)' if en else f'{n} (dihapus)'
                    add(n)
                elif lang == 'yaml':
                    add(yaml_where(side, k, en))
    # "function `main`" already covers "function `main` → the `GET /ping` handler"
    names = [x for x in names if not any(x.startswith(y + ' → ') for y in names)]
    ops = [o for o in g if o[0] != 'equal']
    lo = min(o[1] + 1 for o in ops)
    hi = max(o[2] if o[0] != 'insert' else o[1] for o in ops)
    if hi < lo:
        at = (f'insert after line {hi}' if hi else 'insert at the very top') if en else (f'sisipkan setelah baris {hi}' if hi else 'sisipkan di baris paling atas')
    elif lo == hi:
        at = f'line {lo}' if en else f'baris {lo}'
    else:
        at = f'lines {lo}–{hi}' if en else f'baris {lo}–{hi}'
    if len(names) > 3:
        names = names[:3] + ['…']
    joined = (' and ' if en else ' dan ').join(names) if len(names) < 3 else ', '.join(names)
    label = '**Where:**' if en else '**Lokasi:**'
    return f'{label} {joined} · {at}' if names else f'{label} {at}'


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
        blocks += ['', where(a, b, g, lang, en)]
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
