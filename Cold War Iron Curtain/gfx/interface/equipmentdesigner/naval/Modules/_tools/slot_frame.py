"""Designer module slot frame (76x47) in the NSB schematic icon style.

Run from the mod root:  python "gfx/interface/equipmentdesigner/naval/Modules/_tools/slot_frame.py"
Writes gfx/interface/equipmentdesigner/cwic_module_slot_bg.png (GFX_equipment_module_bg in
interface/equipmentdesignerview.gfx) plus the subtle grey empty "+" and locked padlock slot icons
(GFX_EMSI_empty / GFX_EMSI_locked in interface/equipmentdesignermoduleicons.gfx).
Icons are centred on the frame at (0,2); keep their content inside x 3..72.
"""
import os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import Canvas, ellipse_pts

OUT = 'gfx/interface/equipmentdesigner/cwic_module_slot_bg.png'
W, H = 76, 47
FILL = (12, 20, 17, 235)          # near-black green panel
LINE = (46, 92, 73, 255)          # dim green border (same hue as the icon shadow green)
BRIGHT = (140, 255, 197)          # icon green, for the corner brackets
TICK = 5                          # bracket arm length


def frame():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); P = im.load()
    x0, y0, x1, y1 = 1, 1, W - 2, H - 2
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1): P[x, y] = FILL
    border = set()
    for x in range(x0, x1 + 1): border |= {(x, y0), (x, y1)}
    for y in range(y0, y1 + 1): border |= {(x0, y), (x1, y)}
    for p in border: P[p] = LINE
    # bright corner brackets with the icon glow (alpha 51 orthogonal / 30 diagonal) on the outer ring
    br = set()
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for i in range(TICK): br |= {(cx + dx * i, cy), (cx, cy + dy * i)}
    for p in br: P[p] = BRIGHT + (255,)
    for (x, y) in br:
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                q = (x + ddx, y + ddy)
                if not (0 <= q[0] < W and 0 <= q[1] < H) or q in br: continue
                if P[q][3] == 0:
                    P[q] = BRIGHT + (51 if (ddx == 0 or ddy == 0) else 30,)
    # faint outer glow of the dim border line
    for (x, y) in border:
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < W and 0 <= q[1] < H and P[q][3] == 0: P[q] = LINE[:3] + (40,)
    return im


def plus():                       # hollow neon plus, grey
    c = Canvas(76, 42)
    pts = [(36, 10), (40, 10), (40, 18), (48, 18), (48, 22), (40, 22), (40, 30), (36, 30), (36, 22), (28, 22), (28, 18), (36, 18)]
    for i in range(len(pts)): c.line(*pts[i], *pts[(i + 1) % len(pts)], 'A')
    return c.render()

def lock():                       # hollow neon padlock, grey
    c = Canvas(76, 42)
    for x, y in ellipse_pts(5, 5):
        if y <= 0: c.p(38 + x, 15 + y, 'A')
    c.vl(33, 15, 18, 'A'); c.vl(43, 15, 18, 'A')                 # shackle
    c.rect(29, 19, 47, 32, 'A')                                   # body
    c.rect(37, 23, 39, 25, 'A'); c.vl(38, 26, 28, 'A')           # keyhole
    return c.render()

D = 'gfx/interface/equipmentdesigner/'
if __name__ == '__main__':
    frame().save(OUT); plus().save(D + 'cwic_module_slot_empty.png'); lock().save(D + 'cwic_module_slot_locked.png')
    print('wrote', OUT, 'and the empty/locked slot icons')
