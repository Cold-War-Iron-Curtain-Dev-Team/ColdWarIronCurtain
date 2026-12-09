"""The running bibliography: built from the '# Sources:' comments above the events.

Every event file in the mod that carries such comments is read. Each distinct
source is listed once per file with the events that cite it; comments written as
free prose are listed by event. The comments are the record; this file only
gathers them, so it is rebuilt, never edited by hand.

usage, from the repository root:
    python -I -B _tools/intelligence/sources_index.py           rebuild the document
    python -I -B _tools/intelligence/sources_index.py --check   exit 1 if the document is out of date
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOD = os.path.join(ROOT, 'Cold War Iron Curtain')
OUT = os.path.join(ROOT, 'CWIC Backup', 'documentation', 'Bibliography.md')

SECTIONS = (  # heading, file-name prefixes
    ('The Cultural and Technological Museum', ('CWIC_Museum',)),
    ('MKUltra', ('USA_MKUltra',)),
    ('Warsaw Pact and Soviet psychotronics', ('WP_Psychotronics', 'SOV_Psychotronics')),
    ('East-West interplay and the allied programs', ('CWIC_psych_interplay', 'CWIC_tripartite')),
)


def evsort(e):
    ns, n = e.rsplit('.', 1)
    return (ns, int(n))


def read_file(path):
    """-> (number of events with a comment, {key: [head, set(events)]}, [(event, prose)], [inventions])"""
    lines = io.open(path, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
    items, prose, inventions, count = {}, [], [], 0
    for i, ln in enumerate(lines):
        if not re.match(r'(country_event|news_event)\s*=\s*\{', ln):
            continue
        ident = re.search(r'\bid\s*=\s*([A-Za-z_][A-Za-z_0-9]*\.\d+)', '\n'.join(lines[i:i + 12]))
        k = i - 1
        com = []
        while k >= 0 and lines[k].lstrip().startswith('#'):
            com.insert(0, lines[k])
            k -= 1
        start = [j for j, c in enumerate(com) if c.lstrip().startswith('# Sources')]
        if not ident or not start:
            continue
        count += 1
        ev = ident.group(1)
        block = com[start[0]:]
        first = block[0].split('Sources', 1)[1].lstrip(':').strip()
        if first.lower().startswith('none'):
            inventions.append(ev)
            continue
        body = block[1:]
        itemised = not first and any(b.startswith('#     ') for b in body)
        if itemised:
            entries, cur = [], None
            for b in body:
                text = b[1:]
                if text.startswith('     '):
                    if cur is not None:
                        cur.append(text.strip())
                elif text.strip().startswith('(') or text.strip().lower().startswith(('hidden:', 'prices are')):
                    cur = None
                else:
                    cur = [text.strip()]
                    entries.append(cur)
            for e in entries:
                full = ' '.join(e)
                head = re.split(r'\s+Supports:', full)[0].strip().rstrip('.').rstrip()  # "URL . Supports:" leaves a space
                key = re.sub(r'[^a-z0-9]+', ' ', re.split(r'https?://', head)[0].lower()).strip()[:90]
                if key:
                    items.setdefault(key, [head, set()])[1].add(ev)
        else:
            text = ' '.join(([first] if first else []) + [b.lstrip('#').strip() for b in body])
            prose.append((ev, text))
    return count, items, prose, inventions


def build():
    files = sorted(glob.glob(os.path.join(MOD, 'events', '*.txt')))
    claimed = set()
    out = ['# Bibliography', '',
           'The sources behind the mod\'s researched events, gathered from the `# Sources:` comments above',
           'the events in `Cold War Iron Curtain/events/`. The comments are the record. This document is',
           'rebuilt from them and is never edited by hand:', '',
           '    python -I -B _tools/intelligence/sources_index.py', '',
           'The release test fails when this file no longer matches the comments.', '']
    totals = [0, 0, 0, 0]
    groups = list(SECTIONS) + [('Other researched events', None)]
    for heading, prefixes in groups:
        mine = []
        for f in files:
            name = os.path.basename(f)
            if f in claimed:
                continue
            if prefixes is None or name.startswith(prefixes):
                mine.append(f)
        body = []
        for f in mine:
            count, items, prose, inventions = read_file(f)
            if not count:
                continue
            claimed.add(f)
            totals[0] += count
            totals[1] += len(items)
            totals[2] += len(prose)
            totals[3] += len(inventions)
            body += ['### `%s`' % os.path.basename(f), '',
                     'Events with a sources comment: %d.' % count, '']
            for key in sorted(items):
                head, evs = items[key]
                body.append('- %s' % head)
                body.append('  - cited by: %s' % ', '.join(sorted(evs, key=evsort)))
            if prose:
                body += ['', 'Source notes written as prose:', '']
                body += ['- `%s`: %s' % (ev, text) for ev, text in prose]
            if inventions:
                body += ['', 'Marked as invention (no real person, body or date attached): ' +
                         ', '.join('`%s`' % e for e in sorted(inventions, key=evsort)) + '.']
            body.append('')
        if body:
            out += ['## ' + heading, ''] + body
    out.insert(10, 'Events with a sources comment: %d. Source entries: %d. Prose notes: %d. Marked as invention: %d.'
               % tuple(totals))
    out.insert(11, '')
    return '\n'.join(out).encode('ascii', 'replace').decode('ascii').rstrip('\n') + '\n', totals


if __name__ == '__main__':
    text, totals = build()
    if '--check' in sys.argv:
        current = io.open(OUT, encoding='utf-8').read().replace('\r\n', '\n') if os.path.isfile(OUT) else ''
        if current != text:
            print('Bibliography.md is out of date; run: python -I -B _tools/intelligence/sources_index.py')
            sys.exit(1)
        print('Bibliography.md is current')
    else:
        io.open(OUT, 'w', encoding='utf-8', newline='\n').write(text)
        print('events %d, source entries %d, prose notes %d, inventions %d, bytes %d' % (tuple(totals) + (len(text),)))
