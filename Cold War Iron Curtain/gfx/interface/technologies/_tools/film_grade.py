"""Film-stock grade for tech tree images.

Normalises every image toward one shared "faded 60s/70s colour print" look:
  - luminance CDF matched to a common target curve (exposure + contrast)
  - two-band detail normalisation (local contrast + sharpness)
  - colour cast removal, chroma normalised + soft-capped, hues pulled to a period palette
  - same split-tone + grain on every image, so B&W originals sit with colour ones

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

# ---------- target "stock" ----------
# Target L distribution: quantile function (toe lifted, shoulder rolled) = consistent exposure + contrast
Q = np.linspace(0, 1, 257)
TARGET_LQ = 9 + 80 * (0.5 - 0.5 * np.cos(np.pi * Q)) * 0.55 + 80 * Q * 0.45   # L 9..89
TARGET_DETAIL = 3.4
TARGET_HF = 2.2        # std of fine detail (sharpness)
TARGET_C = 7.0         # mean chroma: muted so B&W sources can meet colour ones half-way
C_MAX = 16.0          # soft ceiling on peak chroma (tames saturated subjects)
MAX_SLOPE = 2.2       # max tone-curve steepness (contrast limit)
GRAIN = 0.9           # grain strength in L units (was 1.6; DXT compression exaggerates it)
HUE_ANCHORS = np.deg2rad([35, 85, 150, 225])   # brick red, ochre/khaki, olive, steel teal
HUE_PULL = 0.35
def tone(L):   # split-tone offsets applied to EVERY image, mono or colour -> shared "stock" tint
    s = np.clip(1 - L / 50, 0, 1) ** 1.5; h = np.clip((L - 50) / 50, 0, 1) ** 1.5
    a = s * -2.0 + h * 2.5 + 1.0
    b = s * -5.0 + h * 7.0 + 3.0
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
    g = np.clip(TARGET_DETAIL / (mid[m].std() + 1e-3), 0.8, 1.15)
    L = base + mid * g
    fine_base = blur(L, 1.0); hf = L - fine_base
    g = np.clip(TARGET_HF / (hf[m].std() + 1e-3), 0.45, 1.15)   # soften over-sharp / crisp up soft
    L = fine_base + hf * g

    # 3) colour: remove cast, normalise chroma, compress hues toward stock palette
    if not mono:
        w = m & (C < 25)          # cast estimate from near-neutral pixels
        if w.sum() > 50:
            a = a - 0.85 * a[w].mean(); b = b - 0.85 * b[w].mean()
        C = np.hypot(a, b); h = np.arctan2(b, a)
        C = C * np.clip(TARGET_C / (C[m].mean() + 1e-3), 0.3, 1.2)
        d = np.angle(np.exp(1j * (HUE_ANCHORS[None, None, :] - h[..., None])))
        k = np.argmin(np.abs(d), -1)
        h = h + HUE_PULL * np.take_along_axis(d, k[..., None], -1)[..., 0]
        C = C_MAX * np.tanh(C / C_MAX)
        a, b = C * np.cos(h), C * np.sin(h)
    else:
        a = np.zeros_like(L); b = np.zeros_like(L)
        a += 1.0; b += 4.0   # give mono a little "faded print" chroma so it sits with colour ones
    ta, tb = tone(L); a = a + ta; b = b + tb

    # 4) grain: fine, luminance-weighted, slightly clumped, same for all
    n = rng.normal(0, 1, L.shape).astype(np.float32)
    n = 0.7 * n + 0.6 * blur(n, 0.7)
    L = L + n * GRAIN * (0.3 + 0.7 * np.clip(4 * (L / 100) * (1 - L / 100), 0, 1))

    out = lab2rgb(np.clip(L, 0, 100), a, b)
    return Image.fromarray((np.dstack([out, al]) * 255 + 0.5).astype(np.uint8), 'RGBA'), mono

# ---------- batch ----------
FMT = {b'DXT1': 'DXT1', b'DXT3': 'DXT3', b'DXT5': 'DXT5'}

def process(path):
    try:
        im = Image.open(path)
        if im.width < 100 or im.height < 40:
            return 'skip_small'
        src_mode = im.mode
        rgba = im.convert('RGBA')
        if (np.asarray(rgba)[..., 3] > 127).mean() < 0.05:
            return 'skip_empty'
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
