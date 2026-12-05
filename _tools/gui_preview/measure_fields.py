"""How many lines can a text field need? For each selector (or text key) given,
lists every text it can resolve to in any state and reports the worst case when
wrapped at a width in a font. Used to size the boxes of a window before drawing it.

usage: measure_fields.py <font> <width> <selector-or-key> [<selector-or-key> ...]
       measure_fields.py --fonts            (metrics of the case-file fonts)
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

d = G.Data()


def strip_codes(s):
    return re.sub('§.', '', s)


def leaves(text, depth=0, seen=None):
    """Every plain text a string can become once its [selectors] are resolved."""
    seen = seen or set()
    m = re.search(r'\[([^\[\]]+)\]', text)
    if not m or depth > 14:
        return {text}
    body = m.group(1)
    head, tail = text[:m.start()], text[m.end():]
    out = set()
    if body.startswith('?'):
        subs = ['100']
    else:
        name = re.sub(r'^(Root|ROOT|This|THIS|From|FROM)\.', '', body)
        entries = d.sloc(name)
        if entries is None:
            subs = ['XXXXXXXXXX']
        else:
            subs = []
            for _, key in entries:
                val = d.loc.get(key)
                if val is None or (name, key) in seen:
                    continue
                for leaf in leaves(val, depth + 1, seen | {(name, key)}):
                    subs.append(leaf)
            subs = sorted(set(subs), key=len, reverse=True)[:60] or ['']
    tails = leaves(tail, depth + 1, seen)
    longest_tail = max(tails, key=len)
    for s in subs:
        out.add(head + s + longest_tail)
    return out


def wrap(font, s, width):
    lines = 0
    for para in s.split('\n'):
        words = para.split(' ')
        cur = ''
        n = 1
        for w in words:
            trial = (cur + ' ' + w) if cur else w
            if font.width(strip_codes(trial)) <= width or not cur:
                cur = trial
            else:
                n += 1
                cur = w
        lines += n
    return lines


if sys.argv[1] == '--fonts':
    for name in sys.argv[2:] or ['cwic_case_file_14', 'cwic_case_file_16', 'cwic_case_file_20', 'cwic_case_file_22',
                                 'hoi4_typewriter16', 'hoi4_typewriter22', 'hoi_16mbs']:
        f = d.font(name)
        if f is None:
            print('%-22s not found' % name)
            continue
        sample = 'The quick brown fox jumps over the lazy dog 0123456789'
        print('%-22s line height %s, %.1f px per character on a sample line' % (
            name, getattr(f, 'line', getattr(f, 'lh', '?')), f.width(sample) / float(len(sample))))
    sys.exit(0)

font = d.font(sys.argv[1])
width = int(sys.argv[2])
for item in sys.argv[3:]:
    text = d.loc.get(item, '[%s]' % item)
    all_texts = leaves(text)
    worst = max(all_texts, key=lambda s: (wrap(font, s, width), len(s)))
    widest = max(all_texts, key=lambda s: max(font.width(strip_codes(p)) for p in s.split('\n')))
    print('%-40s %4d texts, worst %d line(s): %s' % (item, len(all_texts), wrap(font, worst, width), strip_codes(worst)[:110]))
    if wrap(font, worst, width) == 1:
        print('%-40s      widest single line %d px' % ('', max(font.width(strip_codes(p)) for p in widest.split('\n'))))
