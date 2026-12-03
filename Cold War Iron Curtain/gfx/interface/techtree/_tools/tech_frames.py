"""Generate the tech tree item frame textures in the mod's grey 'computer' style.

Grey bevelled bezel (lit top-left, shadowed bottom-right, rounded corners) around a
black CRT screen with scanlines; state-coloured corner brackets in the nameplate, and
researched techs get a green-glowing nameplate so finished techs read at a glance.

Wide tiles (182x84): tech photo sits at (1,1) and covers 180x65; nameplate is rows 66-81.
Square tiles (72x72, the tech_doctrine_* textures every *_small / doctrine / industry folder
sprite points at): icon sits at (4,4) and covers 64x64, leaving an even 4px ring.
Usage:  python -I tech_frames.py      (run from the mod root; writes uncompressed .dds)
"""
import numpy as np
from PIL import Image

W, H = 182, 84
OUT = 'gfx/interface/techtree/technology_{}_item_bg.dds'
SQ_OUT = {'available': 'gfx/interface/techtree/tech_doctrine_available_item_bg.dds',
          'researched': 'gfx/interface/techtree/tech_landdoctrine_researched_item_bg.dds',
          'unavailable': 'gfx/interface/techtree/tech_doctrine_unavailable_item_bg.dds'}
ACC = {'available': (99, 199, 206), 'researched': (150, 245, 200), 'unavailable': (215, 105, 105)}

def bezel(a):
    h, w = a.shape[:2]
    a[0, :] = a[:, 0] = (196, 198, 196)
    a[1, 1:-1] = a[1:-1, 1] = (92, 95, 92)
    a[-1, :] = a[:, -1] = (40, 42, 40)
    a[-2, 1:-1] = a[1:-1, -2] = (62, 65, 62)
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)): a[y, x] = (20, 20, 20)
    a[0, 1] = a[1, 0] = (120, 122, 120); a[0, -2] = a[1, -1] = (90, 92, 90)
    a[-1, 1] = a[-2, 0] = (60, 62, 60); a[-1, -2] = a[-2, -1] = (30, 32, 30)

def square(state, S=72, arm=12):
    a = np.zeros((S, S, 3), float)
    a[:] = (14, 15, 14); a[::2] = (8, 10, 8)
    bezel(a)
    c = np.array(ACC[state], float)
    if state == 'researched':                                       # glowing ring, like the wide nameplate
        a[2:-2, 2:-2] = c * 0.22; a[3:-2:2, 2:-2] = c * 0.16
    # identical L-brackets in all four corners of the 2px screen ring (rows/cols 2-3)
    for ys, xs in ((slice(2, 4), slice(2, 2 + arm)), (slice(2, 2 + arm), slice(2, 4))):
        for fy in (False, True):
            for fx in (False, True):
                yy = slice(S - ys.stop, S - ys.start) if fy else ys
                xx = slice(S - xs.stop, S - xs.start) if fx else xs
                a[yy, xx] = c
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def frame(state):
    a = np.zeros((H, W, 3), float)
    a[:] = (14, 15, 14); a[::2] = (8, 10, 8)                       # CRT scanlines
    bezel(a)
    c = np.array(ACC[state], float)
    if state == 'researched':                                       # phosphor-lit nameplate
        a[67:82, 2:-2] = c * 0.22; a[68:82:2, 2:-2] = c * 0.16
    # corner brackets in the nameplate
    top, bot, inset, n = 67, 80, 4, 4
    for x0, dx in ((inset, 1), (W - 1 - inset, -1)):
        xs = [x0 + dx * i for i in range(n)]
        a[top, xs] = c; a[top:top + n, x0] = c
        a[bot, xs] = c; a[bot - n + 1:bot + 1, x0] = c
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

if __name__ == '__main__':
    for st in ACC:
        frame(st).save(OUT.format(st), format='DDS')   # uncompressed: DXT1 bleeds the accents
        print('wrote', OUT.format(st))
        square(st).save(SQ_OUT[st], format='DDS')
        print('wrote', SQ_OUT[st])
