"""Read-only, header-only audit of the textures the mod's sprites load.

Usage (from anywhere):
  python _tools/assets/dds_audit.py [--scope tech|all] [--out DIR] [--vanilla PATH]

--scope tech  textures of sprites used by technologies, equipment, the tech tree and
              equipment designer GUIs and tech scripted GUIs, plus every image under
              gfx/interface/technologies/, gfx/interface/equipmentdesigner/ and gfx/interface/tech*.
--scope all   every image under gfx/ and interface/.

Writes dds_audit.csv and dds_audit.md into --out (default _local/dds_audit) and nothing else.
DDS files are never decoded; PNG/TGA sizes come from the Pillow header. Always exits 0.
"""
import argparse, csv, hashlib, math, os, re, struct, sys
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from dds_manifest import header, blocks_bytes  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
MOD = REPO / 'Cold War Iron Curtain'
IMAGE_EXT = ('.dds', '.png', '.tga', '.jpg', '.jpeg', '.bmp')
SPRITE_TYPES = {'spritetype', 'frameanimatedspritetype', 'corneredtilespritetype', 'progressbartype',
                'maskedshieldtype'}
TEXTURE_KEY = re.compile(r'^(texturefile\d*|animationtexturefile|animationmaskfile|textureFile\d*)$', re.I)
DX9_DXGI = {71, 72, 77, 78, 87, 28}
BC8_DXGI = {70, 71, 72, 79, 80, 81}  # BC1, BC4
BC16_DXGI = {73, 74, 75, 76, 77, 78, 82, 83, 84, 94, 95, 96, 97, 98, 99}
RAW_BPP_DXGI = {28: 32, 29: 32, 87: 32, 88: 32, 91: 32, 24: 32, 10: 64, 2: 128, 85: 16, 86: 16, 61: 8, 49: 16}
TECH_DIRS = ('gfx/interface/technologies/', 'gfx/interface/equipmentdesigner/', 'gfx/interface/tech')
ISSUE_ORDER = ['not_dds', 'wrong_ext', 'unreadable', 'bad_header', 'truncated', 'bad_mips', 'missing', 'dx10_header', 'dx10_unsupported',
               'bc7', 'uncompressed', 'dxt3', 'png_texture', 'outlier', 'duplicate', 'non_pow2', 'trailing_bytes']
FULL_LIST = ('not_dds', 'wrong_ext', 'unreadable', 'truncated', 'bad_header', 'bad_mips', 'dx10_unsupported', 'missing')


# ---------------- Clausewitz tokenizer ----------------
TOKEN = re.compile(r'"([^"\n]*)"|([{}=])|([^\s{}="#]+)|(#[^\n]*)|(\n)')


def tokens(text):
    line = 1
    for m in TOKEN.finditer(text):
        if m.group(5):
            line += 1
        elif m.group(4) is None:
            yield (m.group(1) if m.group(1) is not None else m.group(2) or m.group(3)), line, m.group(1) is not None


def read_text(p):
    return p.read_text(encoding='utf-8-sig', errors='replace')


def walk_blocks(text):
    """Yield (path_of_keys, key, value, line) for every `key = value` assignment; path = enclosing keys."""
    toks = list(tokens(text))
    stack, i, n = [], 0, len(toks)
    while i < n:
        t, ln, q = toks[i]
        if t == '}' and not q:
            if stack:
                stack.pop()
            i += 1
            continue
        if i + 2 < n and toks[i + 1][0] == '=' and not toks[i + 1][2]:
            v, vl, vq = toks[i + 2]
            if v == '{' and not vq:
                stack.append((t, ln, i))
                i += 3
                continue
            yield tuple(stack), t, v, ln
            i += 3
            continue
        if t == '{' and not q:
            stack.append(('', ln, i))
        i += 1


# ---------------- file index ----------------
def index_files(root, subdirs):
    idx = {}
    for sd in subdirs:
        base = root / sd
        if not base.is_dir():
            continue
        for dp, _, fn in os.walk(base):
            for f in fn:
                p = Path(dp) / f
                idx[p.relative_to(root).as_posix().lower()] = p
    return idx


def norm(path):
    return re.sub(r'/+', '/', path.replace('\\', '/')).lstrip('./').lower()


# ---------------- sprite database ----------------
def parse_gfx(path, rel):
    blocks = {}
    for keys, k, v, ln in walk_blocks(read_text(path)):
        top = [x for x in keys if x[0].lower() in SPRITE_TYPES]
        if not top:
            continue
        b = blocks.setdefault(top[-1], dict(name=None, gfx=rel, line=top[-1][1], textures=[]))
        if k.lower() == 'name' and keys[-1] == top[-1]:
            b['name'], b['line'] = v, ln
        elif TEXTURE_KEY.match(k):
            b['textures'].append((v, ln))
    return [b for b in blocks.values() if b['name']]


def build_sprite_db(mod, vanilla):
    files = {}
    for root, src in ((vanilla, 'vanilla'), (mod, 'mod')):
        if root and (root / 'interface').is_dir():
            for p in (root / 'interface').rglob('*.gfx'):
                files[p.relative_to(root).as_posix().lower()] = (p, src)
    db, conflicts = {}, []
    for key in sorted(files):
        p, src = files[key]
        rel = p.relative_to(mod if src == 'mod' else vanilla).as_posix()
        for s in parse_gfx(p, f'{src}:{rel}'):
            prev = db.get(s['name'])
            if prev and prev['gfx'] != s['gfx']:
                conflicts.append((s['name'], f"{prev['gfx']}:{prev['line']}", f"{s['gfx']}:{s['line']}"))
            db[s['name']] = s
    return db, conflicts


# ---------------- tech scope sprite names ----------------
GFX_TOKEN = re.compile(r'\bGFX_[A-Za-z0-9_\-.]+')


def tech_sprite_names(mod, vanilla, db):
    """Sprite names the tech UI can load. Tech and equipment icons resolve as GFX_<id>_medium,
    GFX_<id> or a country variant GFX_<TAG>_<id>_medium."""
    names, ids = set(), set()
    for p in sorted((mod / 'common/technologies').glob('*.txt')):
        text = read_text(p)
        for keys, k, v, ln in walk_blocks(text):
            if len(keys) >= 2 and keys[0][0] == 'technologies':
                ids.add(keys[1][0])
                if len(keys) == 2 and k == 'icon':
                    ids.add(v)
        names.update(GFX_TOKEN.findall(text))
    for p in sorted((mod / 'common/units/equipment').rglob('*.txt')):
        for keys, k, v, ln in walk_blocks(read_text(p)):
            if len(keys) >= 2 and keys[0][0] == 'equipments':
                ids.add(keys[1][0])
                if k == 'picture':
                    ids.add(v)
    pat = re.compile(r'^GFX_(?:[A-Za-z0-9]{3}_)?(.+?)(?:_medium)?$')
    names.update(n for n in db if (m := pat.match(n)) and (m.group(1) in ids or m.group(0)[4:] in ids))
    for d in ('common/technology_tags',):
        for p in sorted((mod / d).glob('*.txt')):
            text = read_text(p)
            names.update(GFX_TOKEN.findall(text))
            for keys, k, v, ln in walk_blocks(text):
                if k == 'name':
                    names.update({f'GFX_{v}', f'GFX_{v}_tab'})
    guis = {}
    for root in (vanilla, mod):
        if root and (root / 'interface').is_dir():
            for p in (root / 'interface').rglob('*.gui'):
                guis[p.relative_to(root).as_posix().lower()] = p
    tech_windows = set()
    for p in sorted((mod / 'common/scripted_guis').glob('*.txt')):
        cur = {}
        for keys, k, v, ln in walk_blocks(read_text(p)):
            if len(keys) == 2 and k in ('context_type', 'parent_window_token', 'window_name'):
                cur.setdefault(keys[1], {})[k] = v
        for blk, kv in cur.items():
            ctx = (kv.get('context_type', '') + ' ' + kv.get('parent_window_token', '')).lower()
            if 'tech' in ctx and 'window_name' in kv:
                tech_windows.add(kv['window_name'])
    for key, p in guis.items():
        fname = key.rsplit('/', 1)[-1]
        text = None
        if 'tech' in fname or 'equipmentdesigner' in fname:
            text = read_text(p)
        elif tech_windows:
            t = read_text(p)
            if any(re.search(r'name\s*=\s*"?%s"?' % re.escape(w), t) for w in tech_windows):
                text = t
        if text:
            names.update(GFX_TOKEN.findall(text))
            for _, k, v, _ in walk_blocks(text):
                if k.lower() in ('spritetype', 'quadtexturesprite') and v:
                    names.add(v)
    return names


# ---------------- per-file inspection ----------------
def sniff(data):
    if data[:4] == b'\x89PNG':
        return 'png'
    if data[:2] == b'\xff\xd8':
        return 'jpg'
    if data[:2] == b'BM':
        return 'bmp'
    return 'unknown'


def ceil_mip_blocks(w, h, mips):
    return sum(((-(-w // 2 ** i) + 3) // 4) * ((-(-h // 2 ** i) + 3) // 4) for i in range(mips))


def dds_info(data):
    """Return (row fields, issues) from the header only."""
    issues = []
    if len(data) < 128:
        return dict(format='short'), ['bad_header']
    hd = header(data)
    dw_size, flags = struct.unpack('<II', data[4:12])
    pf_size, = struct.unpack('<I', data[76:80])
    raw_mips, = struct.unpack('<I', data[28:32])
    if dw_size != 124 or pf_size != 32:
        issues.append('bad_header')
    w, h, mips, kind, off = hd['w'], hd['h'], hd['mips'], hd['kind'], hd['offset']
    dxgi = ''
    if data[84:88] == b'DX10' and hd['offset'] == 148:
        dxgi, = struct.unpack('<I', data[128:132])
        dim, _, arr = struct.unpack('<III', data[132:144])
        issues.append('dx10_header')
        if dxgi in (98, 99):
            issues.append('bc7')
        elif dxgi not in DX9_DXGI:
            issues.append('dx10_unsupported')
    elif data[84:88] == b'DX10':
        issues.append('bad_header')
    full = int(math.log2(max(w, h, 1))) + 1
    if (raw_mips > 1 and raw_mips != full) or (flags & 0x20000 and raw_mips == 0) or raw_mips > full:
        issues.append('bad_mips')
    faces = 6 if hd['cube'] else 1
    bpb = bpp = None
    if kind in ('DXT1', 'ATI1', 'BC4U', 'BC4S'):
        bpb = 8
    elif kind in ('DXT2', 'DXT3', 'DXT4', 'DXT5', 'ATI2', 'BC5U', 'BC5S', 'bc7'):
        bpb = 16
    elif isinstance(dxgi, int) and dxgi in BC8_DXGI:
        bpb = 8
    elif isinstance(dxgi, int) and dxgi in BC16_DXGI:
        bpb = 16
    elif isinstance(dxgi, int) and dxgi in RAW_BPP_DXGI:
        bpp = RAW_BPP_DXGI[dxgi]
    elif kind.startswith('raw'):
        bpp = int(kind[3:] or 0)
    if kind == 'DXT3':
        issues.append('dxt3')
    if bpp and not dxgi:
        issues.append('uncompressed')
    if bpb and mips > 1 and ceil_mip_blocks(w, h, mips) != blocks_bytes(w, h, mips, 1):
        issues.append('bad_mips')
    if bpb:
        payload = blocks_bytes(w, h, mips, bpb) * faces
        vram = blocks_bytes(w, h, mips, 8 if bpb == 8 else 16) * faces
    elif bpp:
        px = sum(max(1, w >> i) * max(1, h >> i) for i in range(mips))
        payload = px * bpp // 8 * faces
        vram = px * max(4, bpp // 8) * faces
    else:
        payload, vram = None, w * h * 4
    if payload is not None and 'bad_header' not in issues:
        if len(data) < off + payload:
            issues.append('truncated')
        elif len(data) > off + payload:
            issues.append('trailing_bytes')
    return dict(w=w, h=h, format=kind, dxgi=dxgi, mips=raw_mips, est_vram=vram), issues


def inspect(p):
    data = p.read_bytes()
    sha = hashlib.sha1(data).hexdigest()
    ext = {'jpeg': 'jpg'}.get(p.suffix.lower().lstrip('.'), p.suffix.lower().lstrip('.'))
    if data[:4] == b'DDS ':
        info, issues = dds_info(data)
        if ext != 'dds':
            issues.append('wrong_ext')
    else:
        real = sniff(data)
        issues = ['not_dds'] if ext == 'dds' else []
        if ext != 'dds' and real != ext and (real != 'unknown' or ext != 'tga'):
            issues.append('wrong_ext')
        info = dict(format=real if real != 'unknown' else ext, dxgi='', mips='')
        try:
            with Image.open(p) as im:
                info['w'], info['h'] = im.size
        except Exception:
            info['w'] = info['h'] = 0
            issues.append('unreadable')
        info['est_vram'] = info['w'] * info['h'] * 4
    w, h = info.get('w') or 0, info.get('h') or 0
    if w and h and (w & (w - 1) or h & (h - 1)):
        issues.append('non_pow2')
    return dict(bytes=len(data), **info), issues, sha


def area_of(p):
    try:
        with open(p, 'rb') as fh:
            d = fh.read(148)
        if d[:4] == b'DDS ':
            hd = header(d + b'\0' * max(0, 128 - len(d)))
            return hd['w'] * hd['h'] if hd else None
        with Image.open(p) as im:
            return im.size[0] * im.size[1]
    except Exception:
        return None


# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--scope', choices=('tech', 'all'), default='tech')
    ap.add_argument('--out', default=str(REPO / '_local/dds_audit'))
    ap.add_argument('--vanilla', default=str(Path.home() / '.steam/steam/steamapps/common/Hearts of Iron IV'))
    ap.add_argument('--mod', default=str(MOD), help=argparse.SUPPRESS)
    a = ap.parse_args()
    mod, vanilla = Path(a.mod).resolve(), Path(a.vanilla).expanduser()
    if not vanilla.is_dir():
        print(f'warning: vanilla not found at {vanilla}; references resolve against the mod only')
        vanilla = None
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    mod_idx = index_files(mod, ('gfx', 'interface'))
    van_idx = index_files(vanilla, ('gfx', 'interface')) if vanilla else {}
    db, conflicts = build_sprite_db(mod, vanilla)

    # texture -> referencing sprites
    tex_refs = defaultdict(lambda: dict(sprites=set(), refs=set(), spelling=''))
    for s in db.values():
        for t, ln in s['textures']:
            r = tex_refs[norm(t)]
            r['sprites'].add(s['name']); r['refs'].add(f"{s['gfx']}:{ln}")
            r['spelling'] = r['spelling'] or t.replace('\\', '/')

    if a.scope == 'tech':
        wanted = tech_sprite_names(mod, vanilla, db)
        scope_tex = {norm(t) for n in wanted if n in db for t, _ in db[n]['textures']}
        scope_tex |= {k for k in mod_idx if k.startswith(TECH_DIRS) and k.endswith(IMAGE_EXT)}
        print(f'tech scope: {len(wanted)} sprite names, {sum(n in db for n in wanted)} defined, {len(scope_tex)} textures')
    else:
        scope_tex = {k for k in mod_idx if k.endswith(IMAGE_EXT)}
        scope_tex |= {norm(t) for s in db.values() if s['gfx'].startswith('mod:') for t, _ in s['textures']}

    rows, shas = [], defaultdict(list)
    median_cache = {}
    for key in sorted(scope_tex):
        if key in mod_idx:
            p, src = mod_idx[key], 'mod'
        elif key in van_idx:
            p, src = van_idx[key], 'vanilla'
        else:
            p, src = None, 'missing'
        ref = tex_refs.get(key)
        row = dict(path=p.relative_to(mod if src == 'mod' else vanilla).as_posix() if p else ref['spelling'], source=src,
                   referenced='yes' if ref else 'no',
                   sprites='|'.join(sorted(ref['sprites'])) if ref else '',
                   gfx_refs='|'.join(sorted(ref['refs'])) if ref else '',
                   w='', h='', bytes='', format='', dxgi='', mips='', est_vram=0, dup_group='')
        issues = []
        if p is None:
            issues.append('missing')
        else:
            info, issues, sha = inspect(p)
            row.update(info)
            if src == 'mod':
                shas[sha].append(len(rows))
            if ref and row['format'] in ('png', 'tga') and p.suffix.lower() != '.dds':
                issues.append('png_texture')
            parts = key.split('/')
            if src == 'mod' and len(parts) > 3 and parts[:2] == ['gfx', 'interface'] and row['w']:
                sub = parts[2]
                if sub not in median_cache:
                    areas = sorted(x for x in (area_of(v) for k, v in van_idx.items()
                                               if k.startswith(f'gfx/interface/{sub}/') and k.endswith(IMAGE_EXT)) if x)
                    median_cache[sub] = areas[len(areas) // 2] if areas else None
                med = median_cache[sub]
                if (med and row['w'] * row['h'] > 4 * med) or (sub == 'technologies' and max(row['w'], row['h']) > 256):
                    issues.append('outlier')
        row['issues'] = ';'.join(i for i in ISSUE_ORDER if i in issues)
        rows.append(row)

    groups = []
    for sha, idxs in shas.items():
        if len(idxs) > 1:
            gid = f'd{len(groups) + 1}'
            groups.append((gid, idxs))
            for i in idxs:
                rows[i]['dup_group'] = gid
                rows[i]['issues'] = ';'.join(x for x in ISSUE_ORDER if x in rows[i]['issues'].split(';') + ['duplicate'])

    cols = ['path', 'source', 'referenced', 'sprites', 'gfx_refs', 'w', 'h', 'bytes', 'format', 'dxgi', 'mips',
            'est_vram', 'dup_group', 'issues']
    with open(out / 'dds_audit.csv', 'w', newline='', encoding='utf-8') as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        wr.writeheader(); wr.writerows(rows)

    counts = Counter(i for r in rows for i in r['issues'].split(';') if i)
    MB = 1048576
    md = [f'# DDS audit ({a.scope} scope)', '', f'{len(rows)} textures, '
          f"{sum(r['est_vram'] or 0 for r in rows) / MB:.1f} MB estimated VRAM, {len(conflicts)} sprite conflicts.", '',
          '## Issues', '', '| issue | files |', '|---|---|']
    md += [f'| {i} | {counts[i]} |' for i in ISSUE_ORDER if counts[i]]
    md += ['', '## Top 50 by estimated VRAM', '', '| path | source | size | format | mips | est_vram | issues |',
           '|---|---|---|---|---|---|---|']
    for r in sorted(rows, key=lambda r: -(r['est_vram'] or 0))[:50]:
        md.append(f"| {r['path']} | {r['source']} | {r['w']}x{r['h']} | {r['format']} | {r['mips']} | "
                  f"{(r['est_vram'] or 0) / 1024:.0f} KB | {r['issues']} |")
    for issue in FULL_LIST:
        hits = [r for r in rows if issue in r['issues'].split(';')]
        md += ['', f'## {issue} ({len(hits)})', '']
        md += [f"- `{r['path']}` {r['format']} {r['w']}x{r['h']} mips={r['mips']} refs={r['gfx_refs'] or '-'}"
               for r in hits]
    wasted = sum((len(idxs) - 1) * rows[idxs[0]]['bytes'] for _, idxs in groups)
    md += ['', f'## Duplicate groups ({len(groups)}, {wasted / MB:.1f} MB wasted)', '']
    for gid, idxs in sorted(groups, key=lambda g: -(len(g[1]) - 1) * rows[g[1][0]]['bytes']):
        md.append(f"- {gid} ({rows[idxs[0]]['bytes']} B x{len(idxs)}): " + ', '.join(f"`{rows[i]['path']}`" for i in idxs))
    md += ['', f'## Sprite conflicts ({len(conflicts)})', '', 'Later definition wins.', '']
    md += [f'- {n}: {a_} -> {b_}' for n, a_, b_ in conflicts]
    (out / 'dds_audit.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    for i in ISSUE_ORDER:
        if counts[i]:
            print(f'{i:18s} {counts[i]}')
    print('report:', out / 'dds_audit.md')


if __name__ == '__main__':
    main()
