"""Static preview renderer for HOI4 scripted-GUI windows (no third-party modules).

It reads the real .gui layout, the sprite and font definitions, the textures, the
English text and the scripted-localisation selectors, evaluates them against a
made-up game state, and writes a PNG. It is a preview, not the game: effects
files, tooltips, hover states and the engine's exact text metrics are not
reproduced. Unknown triggers evaluate false and are listed in the report."""
import os
import re
import struct
import zlib

# The mod folder is found from this file's place in the repository; the game folder
# comes from the HOI4_DIR environment variable (needed for vanilla sprites and fonts).
MOD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Cold War Iron Curtain'))
GAME = os.environ.get('HOI4_DIR', r'C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV')

# --------------------------------------------------------------------------- script parser
TOKEN = re.compile(r'#[^\n]*|"([^"]*)"|([{}=<>])|([^\s{}=<>"#]+)')


def parse(text):
    toks = []
    for m in TOKEN.finditer(text):
        if m.group(0).startswith('#'):
            continue
        if m.group(1) is not None:
            toks.append(('s', m.group(1)))
        elif m.group(2):
            toks.append(('p', m.group(2)))
        else:
            toks.append(('s', m.group(3)))
    pos = [0]

    def block():
        items = []
        while pos[0] < len(toks):
            kind, val = toks[pos[0]]
            if kind == 'p' and val == '}':
                pos[0] += 1
                return items
            if kind == 's':
                pos[0] += 1
                if pos[0] < len(toks) and toks[pos[0]][0] == 'p' and toks[pos[0]][1] in '=<>':
                    op = toks[pos[0]][1]
                    pos[0] += 1
                    if pos[0] < len(toks) and toks[pos[0]] == ('p', '{'):
                        pos[0] += 1
                        items.append((val, op, block()))
                    elif pos[0] < len(toks):
                        items.append((val, op, toks[pos[0]][1]))
                        pos[0] += 1
                else:
                    items.append((val, None, None))
            elif kind == 'p' and val == '{':
                pos[0] += 1
                items.append((None, None, block()))
            else:
                pos[0] += 1
        return items
    return block()


def read(path):
    raw = open(path, 'rb').read()
    if raw[:3] == b'\xef\xbb\xbf':
        raw = raw[3:]
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return raw.decode('latin-1')


def get(items, key, default=None):
    kl = key.lower()
    for k, _, v in items:
        if k is not None and k.lower() == kl:
            return v
    return default


def getall(items, key):
    kl = key.lower()
    return [v for k, _, v in items if k is not None and k.lower() == kl]


def num(v, default=0.0):
    try:
        return float(str(v).rstrip('%'))
    except (TypeError, ValueError):
        return default


def walk_files(root, sub, ext):
    # callers write sub with Windows separators; split on both so it also works elsewhere
    base = os.path.join(root, *re.split(r'[\\/]', sub))
    for d, _, fs in os.walk(base):
        for f in sorted(fs):
            if f.lower().endswith(ext):
                yield os.path.join(d, f)


# --------------------------------------------------------------------------- data indexes
class Data:
    def __init__(self):
        self.loc = {}
        for p in walk_files(MOD, r'localisation\english', '.yml'):
            for line in read(p).splitlines():
                m = re.match(r'\s*([\w.\-]+):\d*\s*"(.*)"\s*$', line)
                if m and m.group(1) not in self.loc:
                    self.loc[m.group(1)] = m.group(2).replace('\\n', '\n').replace('\\"', '"')
        self.sloc_file = {}
        for p in walk_files(MOD, r'common\scripted_localisation', '.txt'):
            for m in re.finditer(r'name\s*=\s*([\w.]+)', read(p)):
                self.sloc_file.setdefault(m.group(1), p)
        self.trig_file = {}
        for p in walk_files(MOD, r'common\scripted_triggers', '.txt'):
            for m in re.finditer(r'(?m)^([A-Za-z_][\w.]*)\s*=\s*\{', read(p)):
                self.trig_file.setdefault(m.group(1), p)
        self.sprite_file = {}
        for root in (MOD, GAME):
            for p in walk_files(root, 'interface', '.gfx'):
                for m in re.finditer(r'name\s*=\s*"?([\w.\-]+)"?', read(p)):
                    self.sprite_file.setdefault(m.group(1), p)
        self._parsed = {}
        self._sloc = {}
        self._trig = {}
        self._sprite = {}
        self._tex = {}
        self._font = {}
        self.unknown = {}
        self.missing = set()
        self.colors = {}
        core = self.parsed(os.path.join(MOD, 'interface', 'core.gfx'))
        for _, _, blk in core:
            if isinstance(blk, list):
                tc = get(blk, 'textcolors')
                if tc:
                    for k, _, v in tc:
                        if isinstance(v, list) and len(v) >= 3:
                            self.colors.setdefault(k, tuple(int(num(x[0])) for x in v[:3]))

    def parsed(self, path):
        if path not in self._parsed:
            self._parsed[path] = parse(read(path))
        return self._parsed[path]

    def sloc(self, name):
        if name not in self._sloc:
            entries = None
            p = self.sloc_file.get(name)
            if p:
                for k, _, blk in self.parsed(p):
                    if k == 'defined_text' and get(blk, 'name') == name:
                        entries = []
                        for t in getall(blk, 'text'):
                            entries.append((get(t, 'trigger', []), get(t, 'localization_key')))
                        break
            self._sloc[name] = entries
        return self._sloc[name]

    def trigger(self, name):
        if name not in self._trig:
            body = None
            p = self.trig_file.get(name)
            if p:
                body = get(self.parsed(p), name)
            self._trig[name] = body if isinstance(body, list) else None
        return self._trig[name]

    def sprite(self, name):
        if name not in self._sprite:
            rec = None
            p = self.sprite_file.get(name)
            if p:
                for _, _, top in self.parsed(p):
                    if not isinstance(top, list):
                        continue
                    for kind, _, blk in top:
                        if isinstance(blk, list) and get(blk, 'name') == name:
                            rec = {'kind': kind.lower()}
                            for k, _, v in blk:
                                if k:
                                    rec[k.lower()] = v
                            break
                    if rec:
                        break
            if rec is None:
                self.missing.add('sprite ' + name)
            self._sprite[name] = rec
        return self._sprite[name]

    def texture(self, rel):
        rel = rel.replace('//', '/').replace('\\', '/').strip().lstrip('/')
        if rel not in self._tex:
            img = None
            # the engine falls back to a .dds of the same name when a .tga is missing
            # (vanilla GFX_button_94x31 names a .tga; only the .dds ships)
            names = [rel] + ([rel[:-4] + '.dds'] if rel.lower().endswith('.tga') else [])
            found = False
            for name in names:
                for root in (MOD, GAME):
                    p = os.path.join(root, name)
                    if os.path.exists(p):
                        found = True
                        try:
                            img = load_image(p)
                        except Exception as e:  # noqa
                            self.missing.add('unreadable %s (%s)' % (name, e))
                        break
                if found:
                    break
            if not found:
                self.missing.add('texture ' + rel)
            self._tex[rel] = img
        return self._tex[rel]

    def font(self, name):
        if name not in self._font:
            rec = None
            p = self.sprite_file.get(name)
            if p:
                for _, _, top in self.parsed(p):
                    if not isinstance(top, list):
                        continue
                    for kind, _, blk in top:
                        if kind and kind.lower() == 'bitmapfont' and isinstance(blk, list) and get(blk, 'name') == name and not get(blk, 'languages'):
                            files = get(blk, 'fontfiles', [])
                            # a font is declared with "fontfiles = { ... }" or with "path = ..."
                            base = files[0][0] if files else get(blk, 'path')
                            if not base:
                                continue
                            base = str(base).strip().strip('"')
                            color = get(blk, 'color', '0xffffffff')
                            cols = {}
                            tc = get(blk, 'textcolors')
                            if tc:
                                for k, _, v in tc:
                                    if isinstance(v, list) and len(v) >= 3:
                                        cols[k] = tuple(int(num(x[0])) for x in v[:3])
                            rec = Font(self, base, color, cols)
                            break
                    if rec:
                        break
            if rec is None:
                self.missing.add('font ' + name)
            self._font[name] = rec
        return self._font[name]


# --------------------------------------------------------------------------- images
def load_image(path):
    ext = path.lower().rsplit('.', 1)[-1]
    if ext == 'dds':
        return load_dds(path)
    if ext == 'png':
        return load_png(path)
    if ext == 'tga':
        return load_tga(path)
    raise ValueError('unsupported image type')


def load_tga(path):
    b = open(path, 'rb').read()
    idlen, cmap, typ = b[0], b[1], b[2]
    w, h, bpp, desc = struct.unpack_from('<HHBB', b, 12)
    if typ not in (2, 10) or bpp not in (24, 32):
        raise ValueError('tga type %d/%d' % (typ, bpp))
    n = bpp // 8
    pos = 18 + idlen
    px = bytearray()
    if typ == 2:
        px = bytearray(b[pos:pos + w * h * n])
    else:
        total = w * h * n
        while len(px) < total:
            c = b[pos]
            pos += 1
            cnt = (c & 127) + 1
            if c & 128:
                px += b[pos:pos + n] * cnt
                pos += n
            else:
                px += b[pos:pos + n * cnt]
                pos += n * cnt
    out = bytearray(w * h * 4)
    out[0::4] = px[2::n]
    out[1::4] = px[1::n]
    out[2::4] = px[0::n]
    out[3::4] = px[3::n] if n == 4 else bytes([255]) * (w * h)
    if not desc & 0x20:  # bottom-up: flip
        rows = [out[y * w * 4:(y + 1) * w * 4] for y in range(h)]
        out = bytearray(b''.join(reversed(rows)))
    return (w, h, out)


def load_dds(path):
    b = open(path, 'rb').read()
    h, w = struct.unpack_from('<II', b, 12)
    flags, fourcc, bits, rm, gm, bm, am = struct.unpack_from('<I4sIIIII', b, 80)
    data = b[128:]
    out = bytearray(w * h * 4)
    if fourcc in (b'DXT1', b'DXT3', b'DXT5'):
        off = 0
        for by in range(0, h, 4):
            for bx in range(0, w, 4):
                al = None
                if fourcc == b'DXT5':
                    a0, a1 = data[off], data[off + 1]
                    abits = int.from_bytes(data[off + 2:off + 8], 'little')
                    if a0 > a1:
                        tab = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
                    else:
                        tab = [a0, a1] + [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255]
                    al = [tab[(abits >> (3 * i)) & 7] for i in range(16)]
                    off += 8
                elif fourcc == b'DXT3':
                    abits = int.from_bytes(data[off:off + 8], 'little')
                    al = [((abits >> (4 * i)) & 15) * 17 for i in range(16)]
                    off += 8
                c0, c1, cbits = struct.unpack_from('<HHI', data, off)
                off += 8
                p0 = ((c0 >> 11 & 31) * 255 // 31, (c0 >> 5 & 63) * 255 // 63, (c0 & 31) * 255 // 31, 255)
                p1 = ((c1 >> 11 & 31) * 255 // 31, (c1 >> 5 & 63) * 255 // 63, (c1 & 31) * 255 // 31, 255)
                if c0 > c1 or fourcc != b'DXT1':
                    pal = [p0, p1, tuple((2 * p0[i] + p1[i]) // 3 for i in range(3)) + (255,), tuple((p0[i] + 2 * p1[i]) // 3 for i in range(3)) + (255,)]
                else:
                    pal = [p0, p1, tuple((p0[i] + p1[i]) // 2 for i in range(3)) + (255,), (0, 0, 0, 0)]
                for i in range(16):
                    x, y = bx + (i & 3), by + (i >> 2)
                    if x < w and y < h:
                        r, g, bl, a = pal[(cbits >> (2 * i)) & 3]
                        if al is not None:
                            a = al[i]
                        j = (y * w + x) * 4
                        out[j] = r
                        out[j + 1] = g
                        out[j + 2] = bl
                        out[j + 3] = a
    elif bits == 32:
        n = w * h * 4
        d = data[:n]

        def chan(mask):
            if mask == 0:
                return None
            shift = (mask & -mask).bit_length() - 1
            return shift // 8
        ri, gi, bi, ai = chan(rm), chan(gm), chan(bm), chan(am)
        out[0::4] = d[ri::4]
        out[1::4] = d[gi::4]
        out[2::4] = d[bi::4]
        out[3::4] = d[ai::4] if ai is not None else b'\xff' * (w * h)
    elif bits == 24:
        d = data[:w * h * 3]
        out[0::4] = d[2::3]
        out[1::4] = d[1::3]
        out[2::4] = d[0::3]
        out[3::4] = b'\xff' * (w * h)
    elif bits == 8:
        d = data[:w * h]
        out[0::4] = b'\xff' * (w * h)
        out[1::4] = b'\xff' * (w * h)
        out[2::4] = b'\xff' * (w * h)
        out[3::4] = d
    else:
        raise ValueError('dds format %r/%d' % (fourcc, bits))
    return (w, h, out)


def load_png(path):
    b = open(path, 'rb').read()
    pos = 8
    idat = b''
    plte = trns = None
    while pos < len(b):
        ln, typ = struct.unpack_from('>I4s', b, pos)
        body = b[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, depth, ctype, _, _, inter = struct.unpack('>IIBBBBB', body)
        elif typ == b'IDAT':
            idat += body
        elif typ == b'PLTE':
            plte = body
        elif typ == b'tRNS':
            trns = body
        pos += 12 + ln
    if depth != 8 or inter:
        raise ValueError('png depth/interlace')
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * ch
    rows = []
    prev = bytearray(stride)
    p = 0
    for _ in range(h):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if f == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i - ch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i - ch] if i >= ch else 0
                c = prev[i - ch] if i >= ch else 0
                bb = prev[i]
                pa, pb, pc = abs(bb - c), abs(a - c), abs(a + bb - 2 * c)
                pr = a if pa <= pb and pa <= pc else (bb if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        rows.append(line)
        prev = line
    flat = b''.join(rows)
    out = bytearray(w * h * 4)
    if ctype == 6:
        out[:] = flat
    elif ctype == 2:
        out[0::4] = flat[0::3]
        out[1::4] = flat[1::3]
        out[2::4] = flat[2::3]
        out[3::4] = b'\xff' * (w * h)
    elif ctype == 0:
        out[0::4] = flat
        out[1::4] = flat
        out[2::4] = flat
        out[3::4] = b'\xff' * (w * h)
    elif ctype == 4:
        out[0::4] = flat[0::2]
        out[1::4] = flat[0::2]
        out[2::4] = flat[0::2]
        out[3::4] = flat[1::2]
    else:
        for i, v in enumerate(flat):
            out[i * 4:i * 4 + 3] = plte[v * 3:v * 3 + 3]
            out[i * 4 + 3] = trns[v] if trns and v < len(trns) else 255
    return (w, h, out)


def save_png(path, w, h, rgba):
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += rgba[y * w * 4:(y + 1) * w * 4]
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
                           chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b''))


def crop(img, x, y, w, h):
    sw, sh, sd = img
    out = bytearray(w * h * 4)
    for r in range(h):
        if 0 <= y + r < sh:
            a = ((y + r) * sw + x) * 4
            out[r * w * 4:(r + 1) * w * 4] = sd[a:a + w * 4]
    return (w, h, out)


def resize(img, w, h):
    sw, sh, sd = img
    w, h = max(1, int(round(w))), max(1, int(round(h)))
    if (w, h) == (sw, sh):
        return img
    out = bytearray(w * h * 4)
    for y in range(h):
        fy = (y + 0.5) * sh / h - 0.5
        y0 = min(sh - 1, max(0, int(fy)))
        y1 = min(sh - 1, y0 + 1)
        wy = min(1.0, max(0.0, fy - y0))
        for x in range(w):
            fx = (x + 0.5) * sw / w - 0.5
            x0 = min(sw - 1, max(0, int(fx)))
            x1 = min(sw - 1, x0 + 1)
            wx = min(1.0, max(0.0, fx - x0))
            a, b, c, d = (y0 * sw + x0) * 4, (y0 * sw + x1) * 4, (y1 * sw + x0) * 4, (y1 * sw + x1) * 4
            j = (y * w + x) * 4
            for k in range(4):
                top = sd[a + k] * (1 - wx) + sd[b + k] * wx
                bot = sd[c + k] * (1 - wx) + sd[d + k] * wx
                out[j + k] = int(top * (1 - wy) + bot * wy + 0.5)
    return (w, h, out)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.d = bytearray(bytes(bg) * (w * h))

    def blit(self, img, dx, dy, clip=None, tint=None, part=0):
        if img is None:
            return
        sw, sh, sd = img
        cx0, cy0, cx1, cy1 = clip if clip else (0, 0, self.w, self.h)
        cx0, cy0, cx1, cy1 = max(cx0, 0), max(cy0, 0), min(cx1, self.w), min(cy1, self.h)
        d, W = self.d, self.w
        tr, tg, tb = tint if tint else (255, 255, 255)
        for y in range(max(0, cy0 - dy), min(sh, cy1 - dy)):
            row = (y * sw) * 4
            drow = ((dy + y) * W + dx) * 4
            for x in range(max(0, cx0 - dx), min(sw, cx1 - dx)):
                i = row + x * 4
                a = sd[i + 3]
                if a == 0:
                    continue
                r, g, b = sd[i], sd[i + 1], sd[i + 2]
                if part and (r >= 128) != (part == 2):
                    continue
                if tint:
                    r, g, b = r * tr // 255, g * tg // 255, b * tb // 255
                j = drow + x * 4
                if a == 255:
                    d[j] = r
                    d[j + 1] = g
                    d[j + 2] = b
                else:
                    ia = 255 - a
                    d[j] = (r * a + d[j] * ia) // 255
                    d[j + 1] = (g * a + d[j + 1] * ia) // 255
                    d[j + 2] = (b * a + d[j + 2] * ia) // 255

    def nine_slice(self, img, x, y, w, h, bx, by, clip=None):
        if img is None or w <= 0 or h <= 0:
            return
        tw, th, td = img
        out = bytearray(w * h * 4)
        mx, my = max(1, tw - 2 * bx), max(1, th - 2 * by)
        xs = []
        for i in range(w):
            if i < bx:
                xs.append(min(i, tw - 1))
            elif i >= w - bx:
                xs.append(max(0, tw - (w - i)))
            else:
                xs.append(bx + (i - bx) % mx)
        for j in range(h):
            if j < by:
                sy = min(j, th - 1)
            elif j >= h - by:
                sy = max(0, th - (h - j))
            else:
                sy = by + (j - by) % my
            base = sy * tw * 4
            o = j * w * 4
            for i in range(w):
                s = base + xs[i] * 4
                out[o + i * 4:o + i * 4 + 4] = td[s:s + 4]
        self.blit((w, h, out), x, y, clip)


# --------------------------------------------------------------------------- fonts
class Font:
    def __init__(self, data, base, color, cols):
        self.glyphs = {}
        self.line = 16
        self.atlas = None
        self.cols = cols
        try:
            c = int(str(color), 16)
        except ValueError:
            c = 0xffffffff
        self.color = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        for root in (MOD, GAME):
            p = os.path.join(root, base.replace('/', os.sep) + '.fnt')
            if os.path.exists(p):
                for line in read(p).splitlines():
                    if line.startswith('common'):
                        m = re.search(r'lineHeight=(\d+)', line)
                        self.line = int(m.group(1))
                    elif line.startswith('char '):
                        kv = dict(re.findall(r'(\w+)=(-?\d+)', line))
                        self.glyphs[int(kv['id'])] = tuple(int(kv[k]) for k in ('x', 'y', 'width', 'height', 'xoffset', 'yoffset', 'xadvance'))
                self.atlas = data.texture(base + '.dds')
                break

    def width(self, s):
        return sum(self.glyphs.get(ord(ch), self.glyphs.get(63, (0,) * 7))[6] for ch in s)


# --------------------------------------------------------------------------- game state and evaluation
class State:
    def __init__(self, tag='USA', date=(1977, 9, 1), flags=(), gflags=(), vars=None, gvars=None, ideas=(), arrays=None, countries=None, rules=None):
        self.tag = tag
        self.date = date
        self.flags = set(flags)
        self.gflags = set(gflags)
        self.vars = dict(vars or {})
        self.gvars = dict(gvars or {})
        self.ideas = set(ideas)
        self.arrays = dict(arrays or {})
        self.countries = countries or {}
        self.rules = rules or {}


class Eval:
    def __init__(self, data, state):
        self.data = data
        self.st = state
        self.depth = 0

    def var(self, name, ctx):
        name = str(name)
        try:
            return float(name)
        except ValueError:
            pass
        if '^' in name:
            arr, idx = name.split('^', 1)
            lst = ctx.arrays.get(arr.replace('global.', ''), [])
            if idx == 'num':
                return float(len(lst))
            i = int(self.var(idx, ctx))
            return float(lst[i]) if 0 <= i < len(lst) else 0.0
        if name.startswith('global.'):
            return float(self.st.gvars.get(name[7:], 0))
        if name.upper().startswith(('ROOT.', 'THIS.')):
            return self.var(name[5:], ctx)
        m = re.match(r'([A-Z]{3})\.(.+)$', name)
        if m:
            other = self.st.countries.get(m.group(1))
            return float(other.vars.get(m.group(2), 0)) if other else (float(ctx.vars.get(m.group(2), 0)) if m.group(1) == ctx.tag else 0.0)
        return float(ctx.vars.get(name, 0))

    def has_var(self, name, ctx):
        name = str(name)
        if name.startswith('global.'):
            return name[7:] in self.st.gvars
        return name in ctx.vars

    def all(self, items, ctx):
        return all(self.one(k, op, v, ctx) for k, op, v in items)

    def one(self, k, op, v, ctx):
        if k is None:
            return True
        kl = k.lower()
        if kl == 'always':
            return v == 'yes'
        if kl == 'and':
            return self.all(v, ctx)
        if kl == 'or':
            return any(self.one(a, b, c, ctx) for a, b, c in v)
        if kl == 'not':
            return not any(self.one(a, b, c, ctx) for a, b, c in v)
        if kl == 'if':
            lim = get(v, 'limit', [])
            rest = [it for it in v if it[0] != 'limit']
            return self.all(rest, ctx) if self.all(lim, ctx) else True
        if kl == 'check_variable':
            if get(v, 'var') is not None:
                a, b = self.var(get(v, 'var'), ctx), self.var(get(v, 'value'), ctx)
                cmp_ = get(v, 'compare', 'equals')
                return {'equals': a == b, 'greater_than': a > b, 'less_than': a < b, 'greater_than_or_equals': a >= b,
                        'less_than_or_equals': a <= b, 'not_equals': a != b}.get(cmp_, False)
            ok = True
            for a, o, b in v:
                x, y = self.var(a, ctx), self.var(b, ctx)
                ok = ok and ((x == y) if o == '=' else (x > y) if o == '>' else (x < y))
            return ok
        if kl == 'has_variable':
            return self.has_var(v, ctx)
        if kl == 'has_country_flag':
            return (get(v, 'flag') if isinstance(v, list) else v) in ctx.flags
        if kl == 'has_global_flag':
            return (get(v, 'flag') if isinstance(v, list) else v) in self.st.gflags
        if kl == 'has_idea':
            return v in ctx.ideas
        if kl in ('tag', 'original_tag'):
            return v == ctx.tag
        if kl == 'is_ai':
            return v == 'no'
        if kl == 'country_exists':
            return True
        if kl == 'date':
            d = tuple(int(x) for x in str(v).split('.')[:3])
            return ctx.date > d if op == '>' else ctx.date < d if op == '<' else ctx.date == d
        if kl == 'has_game_rule':
            return self.st.rules.get(get(v, 'rule')) == get(v, 'option')
        if re.match(r'^[A-Z]{3}$', k) and isinstance(v, list):
            other = ctx if k == ctx.tag else self.st.countries.get(k)
            return self.all(v, other) if other else False
        if kl in ('root', 'this') and isinstance(v, list):
            return self.all(v, ctx)
        body = self.data.trigger(k)
        if body is not None and v in ('yes', 'no'):
            self.depth += 1
            res = self.all(body, ctx) if self.depth < 40 else False
            self.depth -= 1
            return res if v == 'yes' else not res
        self.data.unknown[k] = self.data.unknown.get(k, 0) + 1
        return False

    def sloc(self, name, ctx):
        entries = self.data.sloc(name)
        if entries is None:
            self.data.missing.add('scripted text ' + name)
            return '[' + name + ']'
        for trig, key in entries:
            if self.all(trig, ctx):
                return self.text(key, ctx)
        return ''

    def text(self, key, ctx, literal=False):
        s = key if literal else self.data.loc.get(key)
        if s is None:
            if not literal and re.match(r'^[\w.\-]+$', key or ''):
                self.data.missing.add('text key ' + key)
            s = key or ''
        self.depth += 1
        if self.depth > 40:
            self.depth -= 1
            return s

        def cmd(m):
            body = m.group(1)
            if body.startswith('?'):
                name, _, fmt = body[1:].partition('|')
                named = re.match(r'(.+)\.Get(Name|NameDef|NameDefCap|Adjective)$', name)
                if named:
                    # a variable that holds a country or a state: the preview state may give it a name
                    held = int(self.var(named.group(1), ctx))
                    return getattr(self.st, 'names', {}).get(held, 'No. %d' % held)
                val = self.var(name, ctx)
                digits = re.search(r'\d', fmt)
                pct = '%' in fmt
                if pct:
                    val *= 100
                txt = ('%.' + (digits.group(0) if digits else '2') + 'f') % val
                return txt + ('%' if pct else '')
            body = re.sub(r'^(Root|ROOT|This|THIS|From|FROM)\.', '', body)
            if self.data.sloc(body) is not None:
                return self.sloc(body, ctx)
            if body == 'GetName' or body == 'GetNameDef':
                return ctx.tag
            if body in ('GetDateText', 'GetDateString'):
                return '%d.%d.%d' % ctx.date
            self.data.missing.add('command [' + body + ']')
            return '[' + body + ']'
        s = re.sub(r'\[([^\[\]]+)\]', cmd, s)
        s = re.sub(r'\$([\w.\-]+)\$', lambda m: self.text(m.group(1), ctx), s)
        self.depth -= 1
        return s


# --------------------------------------------------------------------------- renderer
class Renderer:
    def __init__(self, data, state, gui_file, sgui_file):
        self.data = data
        self.st = state
        self.ev = Eval(data, state)
        self.gui = None
        for _, _, top in data.parsed(os.path.join(MOD, 'interface', gui_file)):
            if isinstance(top, list):
                self.gui = top
        self.sgui = {}
        for _, _, top in data.parsed(os.path.join(MOD, 'common', 'scripted_guis', sgui_file)):
            if isinstance(top, list):
                for name, _, blk in top:
                    if isinstance(blk, list):
                        self.sgui[get(blk, 'window_name')] = blk
        self.report = []

    def window(self, name):
        for kind, _, blk in self.gui:
            if kind and kind.lower() == 'containerwindowtype' and get(blk, 'name') == name:
                return blk
        return None

    def render(self, name, out, scroll=None, margin=24):
        win = self.window(name)
        size = get(win, 'size')
        w, h = int(num(get(size, 'width'))), int(num(get(size, 'height')))
        cv = Canvas(w + 2 * margin, h + 2 * margin, (38, 42, 46, 255))
        sg = self.sgui.get(name, [])
        self.ctx_sgui = sg
        self.scroll = scroll or {}
        self.container(cv, win, margin, margin, (0, 0, cv.w, cv.h), self.st)
        save_png(out, cv.w, cv.h, cv.d)
        return cv

    def visible(self, elname, ctx):
        # a scripted GUI may have more than one triggers block (Finance_tab_menu has two)
        for trg in getall(self.ctx_sgui, 'triggers'):
            blk = get(trg, elname + '_visible')
            if blk is not None:
                return self.ev.all(blk, ctx)
        return True

    def container(self, cv, blk, ox, oy, clip, ctx):
        size = get(blk, 'size', [])
        w, h = num(get(size, 'width')), num(get(size, 'height'))
        if str(get(size, 'height', '')).endswith('%'):
            h = clip[3] - oy
        w, h = int(w), int(h)
        myclip = clip
        if get(blk, 'clipping') == 'yes':
            myclip = (max(clip[0], ox), max(clip[1], oy), min(clip[2], ox + w), min(clip[3], oy + h))
        for kind, _, el in blk:
            if not isinstance(el, list) or kind is None:
                continue
            kl = kind.lower()
            ename = get(el, 'name', '')
            if kl in ('position', 'size'):
                continue
            if ename and not self.visible(ename, ctx):
                continue
            pos = get(el, 'position', [])
            x, y = ox + int(num(get(pos, 'x'))), oy + int(num(get(pos, 'y')))
            # a scripted GUI may place an element from a variable (properties = { name = { x = .. y = .. } })
            prop = get(get(self.ctx_sgui, 'properties', []), ename) if ename else None
            if prop:
                if get(prop, 'x') is not None:
                    x = ox + int(self.ev.var(get(prop, 'x'), ctx))
                if get(prop, 'y') is not None:
                    y = oy + int(self.ev.var(get(prop, 'y'), ctx))
            if kl == 'background':
                self.sprite(cv, get(el, 'quadTextureSprite') or get(el, 'spriteType'), ox, oy, w, h, myclip, 1.0, ename, ctx)
            elif kl == 'icontype':
                self.sprite(cv, get(el, 'spriteType') or get(el, 'quadTextureSprite'), x, y, None, None, myclip, num(get(el, 'scale'), 1.0), ename, ctx)
            elif kl == 'buttontype':
                dim = self.sprite(cv, get(el, 'spriteType') or get(el, 'quadTextureSprite'), x, y, None, None, myclip, num(get(el, 'scale'), 1.0), ename, ctx)
                label = get(el, 'buttonText')
                if label and dim:
                    f = self.data.font(get(el, 'buttonFont', 'hoi_16mbs'))
                    txt = self.ev.text(label, ctx)
                    self.draw_text(cv, f, txt, x, y + max(0, (dim[1] - f.line) // 2), dim[0], dim[1], 'center', myclip, ename)
            elif kl == 'instanttextboxtype':
                f = self.data.font(get(el, 'font', 'hoi_16mbs'))
                raw = get(el, 'text', '')
                txt = self.ev.text(raw, ctx, literal=(raw not in self.data.loc))
                self.draw_text(cv, f, txt, x, y, int(num(get(el, 'maxWidth'), 200)), int(num(get(el, 'maxHeight'), 20)), get(el, 'format', 'left'), myclip, ename)
            elif kl == 'containerwindowtype':
                self.container(cv, el, x, y, myclip, ctx)
            elif kl == 'gridboxtype':
                dl = get(get(self.ctx_sgui, 'dynamic_lists', []), ename)
                if not dl:
                    continue
                arr = ctx.arrays.get(get(dl, 'array'), [])
                entry = self.window(get(dl, 'entry_container'))
                slot = get(el, 'slotsize', [])
                sh = int(num(get(slot, 'height'), 40))
                first = self.scroll.get(ename, 0)
                for i in range(len(arr)):
                    ey = y + (i - first) * sh
                    if ey + sh <= myclip[1] or ey >= myclip[3]:
                        continue
                    ctx.vars[get(dl, 'index') or 'i'] = i  # the engine's default index name is i
                    ctx.vars[get(dl, 'value') or 'v'] = arr[i]  # and the entry's own value is v
                    self.container(cv, entry, x, ey, myclip, ctx)

    def sprite(self, cv, name, x, y, w, h, clip, scale, elname, ctx):
        if not name:
            return None
        # properties = { element = { image = "[scripted text]" } } names the sprite to draw
        swap = get(get(get(self.ctx_sgui, 'properties', []), elname, []), 'image') if elname else None
        if swap:
            name = self.ev.text(swap, ctx, literal=True).strip() or name
        sp = self.data.sprite(name)
        if not sp:
            return None
        if sp['kind'] == 'progressbartype':
            size = sp.get('size', [])
            # checked in game (1.19.5): "scale" is ignored on a progress bar; it is drawn at its sprite size
            bw, bh = int(num(get(size, 'x'))), int(num(get(size, 'y')))
            empty = self.data.texture(sp.get('texturefile2', ''))
            full = self.data.texture(sp.get('texturefile1', ''))
            frac = 0.0
            prop = get(get(self.ctx_sgui, 'properties', []), elname)
            if prop:
                frac = max(0.0, min(1.0, self.ev.var(get(prop, 'frame', '0'), ctx) / 100.0))
            if empty:
                cv.blit(resize(empty, bw, bh), x, y, clip)
            if full and frac > 0:
                fclip = (clip[0], clip[1], min(clip[2], x + int(bw * frac)), clip[3])
                cv.blit(resize(full, bw, bh), x, y, fclip)
            return (bw, bh)
        tex = self.data.texture(sp.get('texturefile', ''))
        if tex is None:
            return None
        if sp['kind'] == 'corneredtilespritetype':
            b = sp.get('bordersize', [])
            cv.nine_slice(tex, x, y, w if w else tex[0], h if h else tex[1], int(num(get(b, 'x'))), int(num(get(b, 'y'))), clip)
            return (w, h)
        frames = max(1, int(num(sp.get('noofframes', 1), 1)))
        fw = tex[0] // frames
        # a frame set by the scripted GUI's properties (1 is the first), else the first
        frame = 1
        prop = get(get(self.ctx_sgui, 'properties', []), elname) if frames > 1 else None
        if prop and get(prop, 'frame') is not None:
            frame = min(frames, max(1, int(self.ev.var(get(prop, 'frame'), ctx))))
        img = crop(tex, (frame - 1) * fw, 0, fw, tex[1]) if frames > 1 else tex
        if w and h and sp['kind'] != 'spritetype':
            img = resize(img, w, h)
        elif scale != 1.0:
            img = resize(img, img[0] * scale, img[1] * scale)
        cv.blit(img, x, y, clip)
        return (img[0], img[1])

    def draw_text(self, cv, font, txt, x, y, mw, mh, fmt, clip, elname):
        if font is None or font.atlas is None or not txt:
            return
        # split into coloured runs, then wrap on spaces
        lines = [[]]
        width = [0]
        stack = [font.color]
        word, wordw = [], 0

        def flush():
            nonlocal word, wordw
            if not word:
                return
            if width[-1] + wordw > mw and lines[-1]:
                while lines[-1] and lines[-1][-1][0] == ' ':
                    width[-1] -= font.width(' ')
                    lines[-1].pop()
                lines.append([])
                width.append(0)
            lines[-1].extend(word)
            width[-1] += wordw
            word, wordw = [], 0
        i = 0
        while i < len(txt):
            ch = txt[i]
            if ch == '\u00a7' and i + 1 < len(txt):
                code = txt[i + 1]
                if code == '!':
                    if len(stack) > 1:
                        stack.pop()
                else:
                    stack.append(font.cols.get(code) or self.data.colors.get(code) or font.color)
                i += 2
                continue
            if ch == '\n':
                flush()
                lines.append([])
                width.append(0)
            elif ch == ' ':
                flush()
                if lines[-1]:
                    lines[-1].append((' ', stack[-1]))
                    width[-1] += font.width(' ')
            else:
                word.append((ch, stack[-1]))
                wordw += font.width(ch)
            i += 1
        flush()
        used_h = len(lines) * font.line
        if used_h > mh + font.line // 2 or max(width) > mw:
            self.report.append('OVERFLOW %-42s %d lines (%d px) in %d px high, widest %d of %d px: %s' % (elname, len(lines), used_h, mh, max(width), mw, txt.replace('\n', ' / ')[:70]))
        aw, ah, ad = font.atlas
        for li, line in enumerate(lines):
            lw = width[li]
            cx = x + ((mw - lw) // 2 if fmt in ('center', 'centre') else (mw - lw) if fmt == 'right' else 0)
            cy = y + li * font.line
            for part in (1, 2):
                px = cx
                for ch, col in line:
                    g = font.glyphs.get(ord(ch)) or font.glyphs.get(63)
                    if not g:
                        continue
                    gx, gy, gw, gh, xo, yo, adv = g
                    if gw and gh:
                        cv.blit(crop(font.atlas, gx, gy, gw, gh), px + xo, cy + yo, clip, tint=col, part=part)
                    px += adv
