"""Build the sources index for the MKUltra / psychotronics / interplay events from
the '# Sources:' comments above the events. Each distinct source is listed once
with the events that cite it; blocks written as free prose are listed by event.
usage, from the repository root: python -I -B _tools/intelligence/sources_index.py"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MOD = os.path.join(ROOT, 'Cold War Iron Curtain')
OUT = os.path.join(ROOT, 'CWIC Backup', 'documentation', 'MKUltra_Psychotronics_Sources.md')
PREFIX = ('USA_MKUltra', 'WP_Psychotronics', 'SOV_Psychotronics', 'CWIC_psych_interplay', 'CWIC_tripartite')
items = {}      # normalised head -> [head, set(events), url]
prose = []      # (file, event, text)
inventions = []
n_events = 0
for p in sorted(glob.glob(os.path.join(MOD, 'events', '*.txt'))):
    name = os.path.basename(p)
    if not name.startswith(PREFIX):
        continue
    lines = io.open(p, encoding='utf-8-sig', errors='replace').read().replace('\r\n', '\n').split('\n')
    for i, ln in enumerate(lines):
        if not re.match(r'(country_event|news_event)\s*=\s*\{', ln):
            continue
        ident = re.search(r'\bid\s*=\s*([A-Za-z_]+\.\d+)', '\n'.join(lines[i:i + 12]))
        k = i - 1
        com = []
        while k >= 0 and lines[k].lstrip().startswith('#'):
            com.insert(0, lines[k])
            k -= 1
        start = [j for j, c in enumerate(com) if c.lstrip().startswith('# Sources')]
        if not ident or not start:
            continue
        n_events += 1
        ev = ident.group(1)
        block = com[start[0]:]
        first = block[0].split('Sources', 1)[1].lstrip(':').strip()
        if first.lower().startswith('none'):
            inventions.append(ev)
            continue
        body = block[1:]
        new_style = any(b.startswith('#     ') for b in body) or all(len(b) < 100 for b in body) and any('Supports:' in b for b in body)
        if new_style and not first:
            cur = None
            entries = []
            for b in body:
                text = b[1:]
                if text.startswith('     '):
                    if cur is not None:
                        cur.append(text.strip())
                elif text.strip().startswith('('):
                    continue
                else:
                    cur = [text.strip()]
                    entries.append(cur)
            for e in entries:
                full = ' '.join(e)
                head = re.split(r'\s+Supports:', full)[0].strip().rstrip('.')
                url = re.search(r'https?://\S+', full)
                key = re.sub(r'[^a-z0-9]+', ' ', re.split(r'https?://', head)[0].lower()).strip()[:90]
                slot = items.setdefault(key, [head, set(), url.group(0).rstrip('.,);') if url else ''])
                slot[1].add(ev)
        else:
            text = ' '.join(([first] if first else []) + [b.lstrip('#').strip() for b in body])
            prose.append((name, ev, text))


def evsort(e):
    ns, n = e.rsplit('.', 1)
    return (ns, int(n))


out = ['# Sources index: MKUltra, psychotronics and interplay events', '',
       'Built from the `# Sources:` comments above the events in `Cold War Iron Curtain/events/`.',
       'The comments are the record; this index only gathers them. To rebuild it after an edit, run',
       '`python -I -B _tools/intelligence/sources_index.py` from the repository root.', '',
       'Events with a sources comment: %d. Distinct sources indexed below: %d. Events whose comment is free prose: %d.'
       % (n_events, len(items), len(prose)),
       'Events marked as invention (no real person, body or date attached): %d.' % len(inventions), '',
       '## Sources and the events that cite them', '']
for key in sorted(items):
    head, evs, url = items[key]
    out.append('- %s' % head)
    out.append('  - cited by: %s' % ', '.join(sorted(evs, key=evsort)))
out += ['', '## Events with free-prose source notes', '']
for name, ev, text in prose:
    out.append('- `%s` (%s): %s' % (ev, name, text))
out += ['', '## Events marked as invention', '', ', '.join('`%s`' % e for e in sorted(inventions, key=evsort)), '']
data = '\n'.join(out)
data = data.encode('ascii', 'replace').decode('ascii')
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(data)
print('events %d, sources %d, prose %d, inventions %d, bytes %d' % (n_events, len(items), len(prose), len(inventions), len(data)))
