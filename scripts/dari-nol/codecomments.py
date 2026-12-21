"""Find comments in Go and YAML lines without being fooled by "//" or "#" inside strings."""


def split_comment(line: str, lang: str):
    """Return (code, comment) where comment includes its marker ("//" or "#"), or "" if none."""
    marker = '#' if lang == 'yaml' else '//'
    i, n, q = 0, len(line), None
    while i < n:
        ch = line[i]
        if q:
            if ch == '\\' and q != '`':
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in '"\'`':
            q = ch
        elif line.startswith(marker, i):
            return line[:i], line[i:]
        i += 1
    return line, ''


def strip_comments(code: str, lang: str) -> str:
    out = []
    for line in code.split('\n'):
        c, _ = split_comment(line, lang)
        out.append(c.rstrip())
    return '\n'.join(out)
