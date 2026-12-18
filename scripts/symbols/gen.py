#!/usr/bin/env python3
"""Builds the hover docs for the Shop API example project.

Runs symtool (the Go type checker, see symtool/main.go) on examples/gin-project/id and /en, joins the
result with the words in text.py, and writes public/content/gin-project.symbols.<lang>.json:
  {"symbols": {key: {name, pkg, kind, cat, sig, d, params: [{name, type, d}], returns: [...], decl?}},
   "refs": {page id: [[line, col, len, key], ...]}}
line is 1-based, col is 0-based in UTF-16 units (JavaScript string positions) inside the page's code.

Every identifier in the code gets a popup except the blank identifier _. The script stops with a list
when a symbol has no words, or when the number of parameter/result texts does not match the code.
Usage (from the repo root, with a Go toolchain and the modules in the module cache):
  python3 scripts/symbols/gen.py
"""
import collections, json, os, subprocess, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location('text', os.path.join(HERE, 'text.py'))
tx = importlib.util.module_from_spec(spec); spec.loader.exec_module(tx)
T, BUILTIN_SIG = tx.T, tx.BUILTIN_SIG

man = json.load(open(os.path.join(REPO, 'public/manifest.json')))
col = [c for c in man['collections'] if c['id'] == 'gin-project'][0]
page_of = {p['title']: p['id'] for p in col['pages']}


def run(src, tags=None):
    cmd = ['go', 'run', '.', src] + ([tags] if tags else [])
    return json.loads(subprocess.run(cmd, cwd=os.path.join(HERE, 'symtool'), check=True, capture_output=True, text=True).stdout)


def disp(k, s):
    if s['kind'] == 'pkg' or s['cat'] == 'builtin':
        return k
    return s['pkgName'] + '.' + k.split(s['pkg'] + '.', 1)[1]


def tag_words(tag, lang):
    """what a struct tag says, in words: json name, config key, validation, gorm rules"""
    import re
    parts = dict(re.findall(r'(\w+):"([^"]*)"', tag or ''))
    w = []
    L = {
        'json': ('nama di JSON: {}', 'JSON name: {}'), 'mapstructure': ('dibaca dari config key {}', 'read from config key {}'),
        'binding': ('aturan validasi: {}', 'validation: {}'), 'gorm': ('aturan GORM: {}', 'GORM rules: {}'),
        'uri': ('diambil dari path parameter :{}', 'taken from path parameter :{}'), 'form': ('diambil dari query ?{}=', 'taken from query ?{}='),
    }
    for k, (i, e) in L.items():
        if k in parts:
            w.append((i if lang == 'id' else e).format(parts[k]))
    return w


def words(d, s, lang):
    """(text, [param texts], [result texts]) for one symbol in one language"""
    i = 0 if lang == 'id' else 1
    kind, cat = s['kind'], s['cat']
    if cat in ('local', 'param'):
        what = {'local': ('Variabel lokal di {o}, bertipe {t}.', 'Local variable in {o}, of type {t}.'),
                'param': ('Parameter {n} pada {o}, bertipe {t}.', 'Parameter {n} of {o}, of type {t}.')}[cat][i]
        return what.format(n=s['name'], o=s['owner'], t=s['type']), [], []
    t = T.get(d)
    if t is None and kind == 'field' and cat == 'own':
        base = ('Field {n} di struct {o}, bertipe {t}.', 'Field {n} of struct {o}, of type {t}.')[i].format(n=s['name'], o=s['owner'], t=s['type'])
        extra = tag_words(s.get('tag'), lang)
        return base + (' ' + ('; '.join(extra)).capitalize() + '.' if extra else ''), [], []
    if t is None:
        return None
    return t[lang], [p[i] for p in t['p']], [r[i] for r in t['r']]


problems, out, stats = [], {}, {}
for lang in ('id', 'en'):
    src = os.path.join(REPO, 'examples/gin-project', lang)
    a, w = run(src), run(src, 'wireinject')
    syms = dict(w['symbols']); syms.update(a['symbols'])
    refs = a['refs'] + [r for r in w['refs'] if r['file'] == 'internal/di/wire.go']
    skipped = a['skipped'] + [r for r in w['skipped'] if r['file'] == 'internal/di/wire.go']
    names = {k: disp(k, s) for k, s in syms.items()}
    if len(set(names.values())) != len(names):
        problems.append('two symbols share a key')
    used = set(r['key'] for r in refs)
    symbols = {}
    for k, s in syms.items():
        if k not in used:
            continue
        d = names[k]
        sig, params, results = s['sig'], s['params'], s['results']
        if s['cat'] == 'builtin':
            b = BUILTIN_SIG[s['name']]
            sig = b[0]
            if len(b) > 1:
                params = [{'name': n, 'type': ty} for n, ty in b[1]]
                results = [{'name': n, 'type': ty} for n, ty in b[2]]
        wd = words(d, s, lang)
        if wd is None:
            problems.append(f'{lang}: no words for {d}')
            continue
        text, pt, rt = wd
        if s['cat'] not in ('local', 'param') and s['kind'] in ('func', 'method'):
            if len(pt) != len(params): problems.append(f'{d}: {len(pt)} parameter texts for {len(params)} parameters')
            if len(rt) != len(results): problems.append(f'{d}: {len(rt)} result texts for {len(results)} results')
        e = {'name': s['name'], 'pkg': s['pkg'], 'kind': s['kind'], 'cat': s['cat'], 'sig': sig, 'd': text,
             'params': [{'name': p['name'], 'type': p['type'], 'd': x} for p, x in zip(params, pt)],
             'returns': [{'name': p['name'], 'type': p['type'], 'd': x} for p, x in zip(results, rt)]}
        if s.get('decl'):
            e['decl'] = page_of[s['decl']]
        symbols[d] = e
    byPage = {}
    for r in refs:
        line = open(os.path.join(src, r['file']), encoding='utf-8').read().split('\n')[r['line'] - 1]
        col16 = len(line.encode('utf-8')[:r['col'] - 1].decode('utf-8').encode('utf-16-le')) // 2
        byPage.setdefault(page_of[r['file']], []).append([r['line'], col16, r['len'], names[r['key']]])
    out[lang] = {'symbols': dict(sorted(symbols.items())), 'refs': byPage}
    stats[lang] = {
        'refs': dict(collections.Counter(syms[r['key']]['cat'] for r in refs)),
        'symbols': dict(collections.Counter(s['cat'] for s in symbols.values())),
        'skipped': dict(collections.Counter(r['why'] for r in skipped)),
    }
unused = sorted(set(T) - set().union(*(o['symbols'].keys() for o in out.values())))
if unused:
    problems.append('words for symbols not in the code: ' + ', '.join(unused))
if problems:
    print('\n'.join(problems)); sys.exit(1)
for lang, data in out.items():
    f = os.path.join(REPO, f'public/content/gin-project.symbols.{lang}.json')
    json.dump(data, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(lang, os.path.getsize(f), 'bytes', json.dumps(stats[lang]))
