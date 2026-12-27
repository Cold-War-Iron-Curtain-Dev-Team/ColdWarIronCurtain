"""Text-fit lint for a scripted-GUI file: every text box, against every text the
selectors can put in it (all states), measured with the real fonts.
usage: lint_fit.py <gui file name> [name-filter-regex]"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

gui_file = sys.argv[1]
flt = re.compile(sys.argv[2]) if len(sys.argv) > 2 else None
d = G.Data()
WIDTHS = os.environ.get('WIDTHS') == '1'


def boxes(items, out):
    for kind, _, el in items:
        if not isinstance(el, list) or kind is None:
            continue
        kl = kind.lower()
        if kl == 'instanttextboxtype':
            out.append((G.get(el, 'name'), G.get(el, 'font', 'hoi_16mbs'), G.get(el, 'text', ''),
                        int(G.num(G.get(el, 'maxWidth'), 200)), int(G.num(G.get(el, 'maxHeight'), 20))))
        elif kl == 'buttontype' and G.get(el, 'buttonText'):
            sp = d.sprite(G.get(el, 'spriteType') or G.get(el, 'quadTextureSprite') or '')
            tex = d.texture(sp.get('texturefile', '')) if sp else None
            w = (tex[0] // max(1, int(G.num(sp.get('noofframes', 1), 1)))) if tex else 148
            out.append((G.get(el, 'name'), G.get(el, 'buttonFont', 'hoi_16mbs'), G.get(el, 'buttonText'), w - 8, 20))
        if kl in ('containerwindowtype', 'guitypes'):
            boxes(el, out)


def variants(text, seen, depth=0):
    """All texts a string can become: list of (resolved text, leaf key trail)."""
    m = re.search(r'\[([^\[\]]+)\]', text)
    if not m or depth > 12:
        return [(text, '')]
    body = m.group(1)
    head, tail = text[:m.start()], text[m.end():]
    if body.startswith('?'):
        fmt = body.partition('|')[2]
        sample = '100' if '%' not in fmt else '100%'
        return [(head + sample + t, k) for t, k in variants(tail, seen, depth + 1)]
    name = re.sub(r'^(Root|ROOT|This|THIS|From|FROM)\.', '', body)
    entries = d.sloc(name)
    if entries is None:
        return [(head + 'XXXXXXXXXXXX' + t, k) for t, k in variants(tail, seen, depth + 1)]
    out = []
    keys = []
    for _, key in entries:
        if key not in keys:
            keys.append(key)
    tails = variants(tail, seen, depth + 1)
    longest_tail = max(tails, key=lambda tk: len(tk[0]))
    for key in keys:
        if (name, key) in seen:
            continue
        val = d.loc.get(key)
        if val is None:
            continue
        for t, trail in variants(val, seen | {(name, key)}, depth + 1):
            out.append((head + t + longest_tail[0], key + (' > ' + trail if trail else '')))
    return out or [(head + tail, '')]


def wrap(font, text, mw):
    """Lines and widest line of a text in a box mw wide. A line must be narrower than the box:
    in the game a text exactly as wide as its box wraps (seen 2026-12-15, 1.20.1: "Portfolio",
    72 pixels in a 72 pixel box, lost its last letter to a second line)."""
    lines, cur = 0, 0
    widest = 0
    for para in text.split('\n'):
        lines += 1
        cur = 0
        for word in para.split(' '):
            w = font.width(word)
            if cur and cur + font.width(' ') + w >= mw:
                widest = max(widest, cur)
                lines += 1
                cur = w
            else:
                cur = cur + (font.width(' ') if cur else 0) + w
        widest = max(widest, cur)
    return lines, widest


top = d.parsed(os.path.join(G.MOD, 'interface', gui_file))
bx = []
boxes(top, bx)
bad = 0
checked = 0
for name, fontname, text, mw, mh in bx:
    if flt and not flt.search(name or ''):
        continue
    font = d.font(fontname)
    if font is None:
        print('NO FONT', fontname, name)
        continue
    start = d.loc.get(text, text)
    allowed = max(1, (mh + font.line // 3) // font.line)
    seen_txt = set()
    need = (0, '')
    for t, trail in variants(start, frozenset()):
        plain = re.sub('§.', '', t)
        if plain in seen_txt:
            continue
        seen_txt.add(plain)
        checked += 1
        full = max(font.width(x) for x in plain.split(chr(10)))
        if full > need[0]:
            need = (full, plain[:60])
        lines, widest = wrap(font, plain, mw)
        gone = sorted(set(ch for ch in plain if ch != chr(10) and ord(ch) not in font.glyphs))
        if gone:
            bad += 1
            print('GLYPH %-30s %s has no glyph for %s | %s | %s' % (name, fontname, ' '.join('U+%04X' % ord(c) for c in gone), trail or text, plain[:70]))
        if lines > allowed or widest >= mw:
            bad += 1
            print('%-36s %s %dx%d: %d lines (room for %d), widest %d | %s | %s' % (name, fontname, mw, mh, lines, allowed, widest, trail or text, plain.replace('\n', ' / ')[:90]))
    if WIDTHS:
        print('NEED %-38s %-12s box %4dx%-3d longest single line %4d px  %s' % (name, fontname, mw, mh, need[0], need[1]))
print('checked %d texts in %d boxes; %d do not fit' % (checked, len(bx), bad))
