"""Bounded read-only lookup in locally installed Workbench API documentation."""
from html.parser import HTMLParser
import os
from pathlib import Path


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {'script', 'style'} and self.hidden:
            self.hidden -= 1

    def handle_data(self, value):
        if not self.hidden:
            self.parts.append(value)


def search(root, query, max_files=20000, max_reads=250):
    if not isinstance(query, str) or not 2 <= len(query.strip()) <= 128:
        raise ValueError('API query must contain 2 to 128 characters')
    if root is None or not Path(root).is_dir():
        return {'available': False, 'matches': [], 'note': 'Supply --api-root pointing to the installed, unpacked Workbench/docs directory.'}
    root = Path(root).resolve()
    candidates, truncated = [], False
    for parent, directories, files in os.walk(root, followlinks=False):
        directories[:] = sorted(d for d in directories if not (Path(parent)/d).is_symlink())
        for name in sorted(files):
            path = Path(parent)/name
            if path.suffix.lower() not in {'.html', '.htm', '.md', '.txt'} or path.is_symlink():
                continue
            if len(candidates) >= max_files:
                truncated = True
                break
            candidates.append(path)
        if truncated:
            break
    needle = query.strip().casefold()
    # Doxygen filename matching makes class lookups useful without loading an index.
    filename_term = needle.replace('_', '__')
    candidates.sort(key=lambda p: (needle not in p.name.casefold() and filename_term not in p.name.casefold(), str(p)))
    matches, reads = [], 0
    for path in candidates:
        if reads >= max_reads:
            truncated = True
            break
        if path.stat().st_size > 256_000:
            truncated = True
            continue
        reads += 1
        value = path.read_text(encoding='utf-8', errors='replace')
        if path.suffix.lower() in {'.html', '.htm'}:
            text = Text()
            text.feed(value)
            value = ' '.join(text.parts)
        value = ' '.join(value.split())
        offset = value.casefold().find(needle)
        if offset >= 0:
            matches.append({'path': str(path.relative_to(root)), 'excerpt': value[max(0, offset-100):offset+400]})
        if len(matches) >= 5:
            truncated = reads < len(candidates) or truncated
            break
    return {'available': True, 'matches': matches, 'files_read': reads, 'truncated_scan': truncated,
            'note': 'Local documentation excerpts only; not a script compiler or a guarantee of matching game versions.'}
