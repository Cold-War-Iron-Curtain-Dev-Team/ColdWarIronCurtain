"""Generate the tech tree item frame textures in the mod's grey 'computer' style.

Flat uniform grey bezel around a
black CRT screen with scanlines; state-coloured corner brackets in the nameplate, and
researched techs get a green-glowing nameplate so finished techs read at a glance.

3px uniform bezel on every side.
Wide tiles (186x88): tech photo sits at (3,3) and covers 180x64(65); nameplate is rows 68-84,
clear of the photo, with Name at y=68.
Square tiles (76x76, the tech_doctrine_* textures every *_small / doctrine / industry folder
sprite points at): icon sits at (6,6) and covers 64x64; brackets sit in the 3px ring around it.
countrytechtreeview.gui item sizes/positions must match these numbers.
Usage:  python -I tech_frames.py      (run from the mod root; writes uncompressed .dds)
"""
import numpy as np
from PIL import Image

W, H = 186, 88
OUT = 'gfx/interface/techtree/technology_{}_item_bg.dds'
SQ_OUT = {'available': 'gfx/interface/techtree/tech_doctrine_available_item_bg.dds',
          'researched': 'gfx/interface/techtree/tech_landdoctrine_researched_item_bg.dds',
          'unavailable': 'gfx/interface/techtree/tech_doctrine_unavailable_item_bg.dds'}
ACC = {'available': (99, 199, 206), 'researched': (150, 245, 200), 'unavailable': (215, 105, 105)}

def bezel(a):
    """Flat, uniform grey bezel: same tone on every side (directional 'lighting' reads
    as lopsided at this size)."""
    h, w = a.shape[:2]
    for i, col in enumerate(((128, 130, 128), (100, 103, 100), (66, 69, 66))):   # outer -> inner
        a[i, i:w - i] = a[h - 1 - i, i:w - i] = a[i:h - i, i] = a[i:h - i, w - 1 - i] = col
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)): a[y, x] = (60, 62, 60)   # softened corners

def square(state, S=76, arm=13):
    a = np.zeros((S, S, 3), float)
    a[:] = (14, 15, 14); a[::2] = (8, 10, 8)
    bezel(a)
    c = np.array(ACC[state], float)
    if state == 'researched':                                       # glowing ring, like the wide nameplate
        a[3:-3, 3:-3] = c * 0.22; a[4:-3:2, 3:-3] = c * 0.16
    # identical L-brackets in all four corners of the screen ring (rows/cols 3-4; icon from 6)
    for ys, xs in ((slice(3, 5), slice(3, 3 + arm)), (slice(3, 3 + arm), slice(3, 5))):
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
        a[68:85, 3:-3] = c * 0.22; a[69:85:2, 3:-3] = c * 0.16
    # corner brackets in the nameplate (photo ends by row 67)
    top, bot, inset, n = 69, 83, 5, 5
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
