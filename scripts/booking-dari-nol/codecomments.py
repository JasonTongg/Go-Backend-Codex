"""Find comments in Go, YAML and SQL lines without being fooled by "//", "#" or "--" inside strings."""

MARKERS = {'go': '//', 'yaml': '#', 'sql': '--'}


def split_comment(line: str, lang: str):
    """Return (code, comment) where comment includes its marker ("//", "#" or "--"), or "" if none."""
    marker = MARKERS[lang]
    quotes = "'" if lang == 'sql' else '"\'`'
    i, n, q = 0, len(line), None
    while i < n:
        ch = line[i]
        if q:
            if ch == '\\' and q != '`' and lang != 'sql':
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in quotes:
            q = ch
        elif line.startswith(marker, i):
            return line[:i], line[i:]
        i += 1
    return line, ''
