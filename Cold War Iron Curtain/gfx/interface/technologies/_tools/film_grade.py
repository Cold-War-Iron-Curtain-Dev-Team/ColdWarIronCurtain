"""Film-stock grade for tech tree images.

Normalises every image toward one shared look: Fujifilm Natura 1600 (high-speed colour negative):
  - luminance CDF matched to a common target curve (exposure + contrast)
  - two-band detail normalisation (local contrast + sharpness)
  - colour cast removal, chroma normalised + soft-capped, hues pulled to a period palette
  - same split-tone + grain on every image, so B&W originals sit with colour ones
  - flat graphics (diagrams, neon schematic icons, logos) are detected and left alone

Usage:  python -I film_grade.py <folder>      (rewrites .dds/.png in place, keeps DXT format)
Running it twice grades twice - only run on ungraded originals.
"""
import sys, os, glob, zlib
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N_COL, N_MONO = 12, 4

# ---------- colour space (sRGB <-> Lab D65) ----------
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]], np.float32)
Mi = np.linalg.inv(M).astype(np.float32)
WP = np.array([0.95047, 1.0, 1.08883], np.float32)
def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def gam(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def f(t): return np.where(t > 0.008856, np.cbrt(t), 7.787 * t + 16 / 116)
def fi(t): return np.where(t > 0.206893, t ** 3, (t - 16 / 116) / 7.787)
def rgb2lab(rgb):
    xyz = lin(rgb) @ M.T / WP
    fx, fy, fz = f(xyz[..., 0]), f(xyz[..., 1]), f(xyz[..., 2])
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)
def lab2rgb(L, a, b):
    fy = (L + 16) / 116; fx = fy + a / 500; fz = fy - b / 200
    xyz = np.stack([fi(fx), fi(fy), fi(fz)], -1) * WP
    return gam(xyz @ Mi.T)

def blur(x, r):
    k = int(3 * r) + 1; t = np.arange(-k, k + 1, dtype=np.float32)
    w = np.exp(-t * t / (2 * r * r)); w /= w.sum()
    p = np.pad(x, k, mode='reflect')
    p = sum(w[i] * p[:, i:i + x.shape[1] + 0] for i in range(2 * k + 1)) if False else p
    y = np.zeros((p.shape[0], x.shape[1]), np.float32)
    for i in range(2 * k + 1): y += w[i] * p[:, i:i + x.shape[1]]
    z = np.zeros(x.shape, np.float32)
    for i in range(2 * k + 1): z += w[i] * y[i:i + x.shape[0], :]
    return z

# ---------- target "stock": Fujifilm Natura 1600 ----------
# Scanned high-speed colour negative: soft contrast, lifted green-cyan blacks, creamy highlights,
# natural-but-rich colour (deep reds, teal-leaning greens and blues), visible fine grain with a
# touch of colour grain.
Q = np.linspace(0, 1, 257)
TARGET_LQ = 8 + 85 * (0.5 - 0.5 * np.cos(np.pi * Q)) * 0.65 + 85 * Q * 0.35   # L 8..93
TARGET_DETAIL = 3.4
TARGET_HF = 2.2        # std of fine detail (sharpness)
TARGET_C = 12.0        # mean chroma: natural colour negative saturation
C_MAX = 26.0           # soft ceiling on peak chroma (tames saturated subjects)
MAX_SLOPE = 1.9        # max tone-curve steepness (contrast limit)
GRAIN = 0.8            # luminance grain, L units (DXT compression exaggerates it)
CHROMA_GRAIN = 0.4     # colour grain, a/b units, strongest in shadows
HUE_ANCHORS = np.deg2rad([25, 65, 160, 245])   # crimson red, warm skin/orange, teal-green, cyan-blue
HUE_PULL = 0.25
GRAPHIC_FLAT = 0.4     # share of pixels in the 6 commonest exact colours above which = artwork
def tone(L):   # split-tone offsets applied to EVERY image, mono or colour -> shared "stock" tint
    s = np.clip(1 - L / 50, 0, 1) ** 1.5; h = np.clip((L - 50) / 50, 0, 1) ** 1.5
    a = s * -3.0 + h * 1.5 - 0.5     # green shadows, faint magenta in highlights
    b = s * -1.5 + h * 3.0 + 0.5     # cyan shadows, creamy highlights
    return a, b

def stats(rgb, m):
    L, a, b = rgb2lab(rgb)
    C = np.hypot(a, b)
    hf = L - blur(L, 1.0)
    return dict(meanL=L[m].mean(), stdL=L[m].std(), C=C[m].mean(),
                a=a[m].mean(), b=b[m].mean(), sharp=hf[m].std())

def grade(img, rng):
    arr = np.asarray(img).astype(np.float32) / 255
    rgb, al = arr[..., :3], arr[..., 3]
    m = al > 0.5
    L, a, b = rgb2lab(rgb)
    C = np.hypot(a, b)
    mono = np.percentile(C[m], 98) < 8

    # 1) tonal: full CDF match of L onto target distribution (fixes exposure + global contrast)
    sq = np.quantile(L[m], Q)
    sq = np.maximum.accumulate(sq + np.arange(257) * 1e-4)
    # contrast-limited: cap the tone curve's slope so flat areas (skies, sea) don't get their
    # compression noise stretched into blotches; re-centre on the target median afterwards
    xs = np.linspace(0, 100, 401)
    ys = np.interp(xs, sq, TARGET_LQ)
    dy = np.clip(np.diff(ys), 0, MAX_SLOPE * (xs[1] - xs[0]))
    ys = np.concatenate([[0], np.cumsum(dy)])
    ys += TARGET_LQ[128] - np.interp(np.median(L[m]), xs, ys)
    Lm = np.interp(L, xs, ys)
    L = 0.75 * Lm + 0.25 * L

    # 2) two-band detail normalisation: local contrast (r=6) and sharpness (r=1)
    base = blur(L, 6); mid = L - base
    g = np.clip(TARGET_DETAIL / (mid[m].std() + 1e-3), 0.8, 1.1)
    L = base + mid * g
    fine_base = blur(L, 1.0); hf = L - fine_base
    soft_floor = 0.45 if L.shape[1] >= 100 else 0.9   # small square icons: barely soften
    g = np.clip(TARGET_HF / (hf[m].std() + 1e-3), soft_floor, 1.05)   # soften over-sharp / crisp up soft
    L = fine_base + hf * g

    # 3) colour: smooth source colour noise (JPEG/DXT blocks) first, so it isn't boosted into blotches
    a = blur(a, 1.0); b = blur(b, 1.0); C = np.hypot(a, b)
    # then remove cast, normalise chroma, compress hues toward stock palette
    if not mono:
        w = m & (C < 25)          # cast estimate from near-neutral pixels
        if w.sum() > 50:
            a = a - 0.85 * a[w].mean(); b = b - 0.85 * b[w].mean()
        C = np.hypot(a, b); h = np.arctan2(b, a)
        C = C * np.clip(TARGET_C / (C[m].mean() + 1e-3), 0.4, 1.2)
        d = np.angle(np.exp(1j * (HUE_ANCHORS[None, None, :] - h[..., None])))
        k = np.argmin(np.abs(d), -1)
        h = h + HUE_PULL * np.take_along_axis(d, k[..., None], -1)[..., 0]
        C = C_MAX * np.tanh(C / C_MAX)
        a, b = C * np.cos(h), C * np.sin(h)
    else:
        a = np.zeros_like(L); b = np.zeros_like(L)   # B&W originals take only the stock tint
    ta, tb = tone(L); a = a + ta; b = b + tb

    # 4) grain: fine, luminance-weighted, slightly clumped, same for all
    n = rng.normal(0, 1, L.shape).astype(np.float32)
    n = 0.7 * n + 0.6 * blur(n, 0.7)
    L = L + n * GRAIN * (0.3 + 0.7 * np.clip(4 * (L / 100) * (1 - L / 100), 0, 1))
    shadow = 0.4 + 0.6 * np.clip(1 - L / 60, 0, 1)
    a = a + blur(rng.normal(0, 1, L.shape).astype(np.float32), 0.8) * CHROMA_GRAIN * 2 * shadow
    b = b + blur(rng.normal(0, 1, L.shape).astype(np.float32), 0.8) * CHROMA_GRAIN * 2 * shadow

    out = lab2rgb(np.clip(L, 0, 100), a, b)
    return Image.fromarray((np.dstack([out, al]) * 255 + 0.5).astype(np.uint8), 'RGBA'), mono

# ---------- batch ----------
FMT = {b'DXT1': 'DXT1', b'DXT3': 'DXT3', b'DXT5': 'DXT5'}

def is_graphic(rgba):
    """Flat-colour artwork (flags, emblems, diagrams, neon schematic icons) rather than a photo.
    A photo has a real subject: hundreds of distinct colours outside its few commonest ones,
    even when it sits on a plain white/sky background."""
    arr = np.asarray(rgba); m = arr[..., 3] > 127
    cov = m.mean()
    if cov < 0.05:
        return True
    px = arr[..., :3][m].astype(np.int32)
    keys = (px[:, 0] << 16) | (px[:, 1] << 8) | px[:, 2]
    u, counts = np.unique(keys, return_counts=True)
    if cov < 0.6:                                  # cut-out / icon on transparency
        return len(u) < 200
    top = np.sort(counts)[::-1][:6].sum() / len(keys)
    if top <= GRAPHIC_FLAT:                        # no dominant flat colours: photo
        return False
    return (1 - top) < 0.3 or len(u) < 200        # flat background with little/no photographic subject

def process(path):
    try:
        im = Image.open(path)
        if im.width < 40 or im.height < 40:
            return 'skip_small'
        src_mode = im.mode
        rgba = im.convert('RGBA')
        if is_graphic(rgba):
            return 'skip_graphic'
        seed = zlib.crc32(os.path.basename(path).lower().encode())
        out, _ = grade(rgba, np.random.default_rng(seed))
        if path.lower().endswith('.dds'):
            fourcc = open(path, 'rb').read(128)[84:88]
            if fourcc in FMT:
                out.save(path, format='DDS', pixel_format=FMT[fourcc])
            elif src_mode == 'RGB':
                out.convert('RGB').save(path, format='DDS')
            else:
                out.save(path, format='DDS')
        else:
            (out if src_mode in ('RGBA', 'LA', 'P') else out.convert('RGB')).save(path, format='PNG')
        return 'ok'
    except Exception as e:
        return f'error {path}: {e}'

if __name__ == '__main__':
    root = sys.argv[1]
    files = [f for ext in ('dds', 'png') for f in glob.glob(f'{root}/**/*.{ext}', recursive=True)
             if '_tools' not in f]
    counts = {}
    with Pool(4) as p:   # more workers can exhaust the Windows page file
        for i, r in enumerate(p.imap_unordered(process, files, chunksize=16)):
            k = r if not r.startswith('error') else 'error'
            counts[k] = counts.get(k, 0) + 1
            if k == 'error': print(r)
            if i % 1000 == 0: print(i, '/', len(files), flush=True)
    print(counts)
