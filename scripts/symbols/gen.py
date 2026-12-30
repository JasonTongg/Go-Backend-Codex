#!/usr/bin/env python3
"""Builds the hover docs of an example project (a collection with kind: project and symbols in the manifest).

  gin-project      "API Toko Online: Project Jadi" (examples/gin-project, module toko), words in text.py
  booking-project  "API Booking Tiket: Project Jadi" (examples/booking-project, module booking), words in text_booking.py

Runs symtool (the Go type checker, see symtool/main.go) on examples/<project>/id and /en, joins the
result with the words in the project's text file, and writes public/content/<collection>.symbols.<lang>.json:
  {"symbols": {key: {name, pkg, kind, cat, sig, d, params: [{name, type, d}], returns: [...], decl?}},
   "refs": {page id: [[line, col, len, key], ...]}}
line is 1-based, col is 0-based in UTF-16 units (JavaScript string positions) inside the page's code.

Test files (_test.go, also external test packages such as server_test) and the wireinject file internal/di/wire.go
are included. Every identifier in the code gets a popup except the blank identifier _. The script stops with a list
when a symbol has no words, or when the number of parameter/result texts does not match the code.
Usage (from the repo root, with a Go toolchain and the modules in the module cache):
  python3 scripts/symbols/gen.py                    # gin-project, as before
  python3 scripts/symbols/gen.py booking-project
"""
import collections, json, os, re, subprocess, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
# collection id -> (sources in examples/, words file next to this script)
PROJECTS = {'gin-project': ('gin-project', 'text.py'), 'booking-project': ('booking-project', 'text_booking.py')}
COL = sys.argv[1] if len(sys.argv) > 1 else 'gin-project'
if COL not in PROJECTS:
    sys.exit(f'unknown project {COL!r}; one of: ' + ', '.join(PROJECTS))
SRC, TEXT = PROJECTS[COL]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


tx = load('text', TEXT)
# the Go builtin signatures are the same for every project: text.py has them, a project file may add more
T, BUILTIN_SIG = tx.T, {**(tx.BUILTIN_SIG if TEXT == 'text.py' else load('text_base', 'text.py').BUILTIN_SIG), **getattr(tx, 'BUILTIN_SIG', {})}
tg = load('tags', 'tags.py')
# a project's words file may word struct tags for its own code: TAG_KEY {key: (id, en)} and
# tag_opt(key, opt, param, t, name) -> (id, en) or None; anything it leaves out falls back to tags.py
TAG_KEY = getattr(tx, 'TAG_KEY', {}) if TEXT != 'text.py' else {}
tag_opt = getattr(tx, 'tag_opt', None) if TEXT != 'text.py' else None

man = json.load(open(os.path.join(REPO, 'public/manifest.json')))
col = [c for c in man['collections'] if c['id'] == COL][0]
page_of = {p['title']: p['id'] for p in col['pages']}


def run(src, tags=None):
    cmd = ['go', 'run', '.', src] + ([tags] if tags else [])
    return json.loads(subprocess.run(cmd, cwd=os.path.join(HERE, 'symtool'), check=True, capture_output=True, text=True).stdout)


def disp(k, s, mains=1):
    if s['kind'] == 'pkg' or s['cat'] == 'builtin':
        return k
    name = s['pkgName']
    if name == 'main' and mains > 1:  # two programs (cmd/api, cmd/fakepay): name them by folder, api.main
        name = s['pkg'].split('/')[-1]
    return name + '.' + k.split(s['pkg'] + '.', 1)[1]


def tag_words(tag, lang):
    """what a struct tag says, in words: json name, config key, validation, gorm rules"""
    import re
    parts = dict(re.findall(r'(\w+):"([^"]*)"', tag or ''))
    w = []
    L = {
        'json': ('nama di JSON: {}', 'JSON name: {}'), 'mapstructure': ('dibaca dari config key {}', 'read from config key {}'),
        'binding': ('aturan validasi: {}', 'validation: {}'), 'gorm': ('aturan GORM: {}', 'GORM rules: {}'),
        'form': ('diambil dari query ?{}=', 'taken from query ?{}='),
    }
    for k, (i, e) in L.items():
        if k in parts:
            v = parts[k] if k in ('binding', 'gorm') else parts[k].split(',')[0]  # name only, without ",default=10"
            if k == 'json' and v == '-':
                w.append(('tidak ikut JSON (json:"-")', 'left out of JSON (json:"-")')[lang != 'id'])
            else:
                w.append((i if lang == 'id' else e).format(v))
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
        o = s['owner']
        if '.' in o:  # a struct declared inside a function: Func.struct (symtool's localStructs)
            fn, st = o.split('.', 1)
            o = (f'{st} (di dalam fungsi {fn})', f'{st} (inside func {fn})')[i]
        base = ('Field {n} di struct {o}, bertipe {t}.', 'Field {n} of struct {o}, of type {t}.')[i].format(n=s['name'], o=o, t=s['type'])
        extra = tag_words(s.get('tag'), lang)
        joined = '; '.join(extra)
        return base + (' ' + joined[0].upper() + joined[1:] + '.' if extra else ''), [], []
    if t is None:
        return None
    return t[lang], [p[i] for p in t['p']], [r[i] for r in t['r']]


problems, out, stats = [], {}, {}
for lang in ('id', 'en'):
    src = os.path.join(REPO, 'examples', SRC, lang)
    a, w = run(src), run(src, 'wireinject')
    syms = dict(w['symbols']); syms.update(a['symbols'])
    refs = a['refs'] + [r for r in w['refs'] if r['file'] == 'internal/di/wire.go']
    skipped = a['skipped'] + [r for r in w['skipped'] if r['file'] == 'internal/di/wire.go']
    mains = len({s['pkg'] for s in syms.values() if s.get('pkgName') == 'main' and s['kind'] != 'pkg'})
    names = {k: disp(k, s, mains) for k, s in syms.items()}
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
            if s['name'] not in BUILTIN_SIG:
                problems.append(f'{lang}: no BUILTIN_SIG for {k}')
                continue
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
    # an import alias (en_translations "…/translations/en") is the name the code shows for that package
    for r in refs:
        s = syms[r['key']]
        if s['kind'] == 'pkg' and names[r['key']] in symbols:
            line = open(os.path.join(src, r['file']), encoding='utf-8').read().split('\n')[r['line'] - 1]
            shown = line.encode('utf-8')[r['col'] - 1:r['col'] - 1 + r['len']].decode('utf-8')
            symbols[names[r['key']]].setdefault('shown', set()).add(shown)
    for e in symbols.values():
        shown = e.pop('shown', None)
        if shown:
            if len(shown) != 1:
                problems.append(f"{lang}: package {e['pkg']} is shown as {sorted(shown)}")
            e['name'] = shown.pop()
    byPage = {}
    for r in refs:
        line = open(os.path.join(src, r['file']), encoding='utf-8').read().split('\n')[r['line'] - 1]
        col16 = len(line.encode('utf-8')[:r['col'] - 1].decode('utf-8').encode('utf-16-le')) // 2
        byPage.setdefault(page_of[r['file']], []).append([r['line'], col16, r['len'], names[r['key']]])
    # struct tags: the key, the name in the value, every option and its parameter
    i = 0 if lang == 'id' else 1
    sections = {t['type'].split('.')[-1]: v for t in a['tags'] if t['owner'] == 'Config'
                for k, _, v, _ in tg.parse(t['raw']) if k == 'mapstructure'}
    tagRefs = 0
    for t in a['tags']:
        line = open(os.path.join(src, t['file']), encoding='utf-8').read().split('\n')[t['line'] - 1]
        base = len(line.encode('utf-8')[:t['col'] - 1].decode('utf-8').encode('utf-16-le')) // 2
        pkgName = t['pkg'].split('/')[-1]
        where = f"{pkgName}.{t['owner']}.{t['field']}"
        sig = f"{t['field']} {t['type']} {t['raw']}"
        try:
            for key, koff, value, voff in tg.parse(t['raw']):
                kk = 'tag:' + key
                if kk not in symbols:
                    symbols[kk] = {'name': key, 'pkg': tg.LIB[key], 'kind': 'tag', 'cat': 'tag', 'sig': tg.EXAMPLE[key],
                                   'd': (TAG_KEY.get(key) or tg.key_words(key))[i], 'params': [], 'returns': []}
                byPage.setdefault(page_of[t['file']], []).append([t['line'], base + koff, len(key), kk]); tagRefs += 1
                ps = tg.parts(key, value, voff)
                name = next((p[1] for p in ps if p[0] == 'name'), '')
                for role, text, off, opt, param in ps:
                    if role == 'name':
                        sk = f'tag:{where}.{key}'
                        symbols[sk] = {'name': text, 'pkg': tg.LIB[key], 'kind': 'tagname', 'cat': 'tag', 'sig': sig,
                                       'd': tg.name_words(key, t, text, sections)[i], 'params': [], 'returns': []}
                    else:
                        sk = f"tag:{where}.{key}.{re.sub(r'[^0-9A-Za-z]', '_', opt)}"
                        e = {'name': opt, 'pkg': tg.LIB[key], 'kind': 'tagopt', 'cat': 'tag', 'sig': sig,
                             'd': ((tag_opt and tag_opt(key, opt, param, t, name)) or tg.opt_words(key, opt, param, t, name))[i], 'params': [], 'returns': []}
                        if param:
                            e['param'] = param
                        symbols[sk] = e
                    byPage[page_of[t['file']]].append([t['line'], base + off, len(text), sk]); tagRefs += 1
        except KeyError as err:
            problems.append(f'{lang}: {err}')
    for v in byPage.values():
        v.sort()
    out[lang] = {'symbols': dict(sorted(symbols.items())), 'refs': byPage}
    stats[lang] = {
        'refs': dict(collections.Counter(syms[r['key']]['cat'] for r in refs)),
        'symbols': dict(collections.Counter(s['cat'] for s in symbols.values())),
        'skipped': dict(collections.Counter(r['why'] for r in skipped)),
        'tag refs': tagRefs,
    }
unused = sorted(set(T) - set().union(*(o['symbols'].keys() for o in out.values())))
if unused:
    problems.append('words for symbols not in the code: ' + ', '.join(unused))
if problems:
    print('\n'.join(problems)); sys.exit(1)
for lang, data in out.items():
    f = os.path.join(REPO, f'public/content/{COL}.symbols.{lang}.json')
    json.dump(data, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(lang, os.path.getsize(f), 'bytes', json.dumps(stats[lang]))
