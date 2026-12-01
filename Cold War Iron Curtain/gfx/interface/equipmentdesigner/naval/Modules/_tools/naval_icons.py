"""CWIC naval module + tech icon generator (NSB armour schematic style).

Every design draws its art ONCE in a local 60x26 box (x 0..59, y 0..25) and is
rendered twice:
  * module icon  76x42  -> art at (8,1),  label rows 31-39, x 5..70 (inside the designer slot frame)
  * tech icon    64x64  -> art at (2,12), label rows 42-50   (same layout as the
    NSB armour tech icons, which are the 56x42 module icon pasted at (4,11))

Run from the mod root:  python "gfx/interface/equipmentdesigner/naval/Modules/_tools/naval_icons.py"
  --sheet <png>   also writes a review contact sheet
It writes the PNGs and regenerates interface/cwic_naval_rework_icons.gfx.
See NAVAL_ICON_STYLE_PROMPT.md for the style rules.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import Canvas, label

MOD_DIR = 'gfx/interface/equipmentdesigner/naval/Modules'
TECH_DIR = 'gfx/interface/technologies/cwic_naval_rework'
GFX_FILE = 'interface/cwic_naval_rework_icons.gfx'

# ======================================================================
# drawing helpers (local coordinates)
# ======================================================================
def shifted(c, dx, dy, fn, *a, **k):
    c.ox += dx; c.oy += dy
    try: fn(c, *a, **k)
    finally: c.ox -= dx; c.oy -= dy

def fin(c, xr, y_root, h, sweep, chord, up, col='B'):
    """filled swept fin: trailing edge at xr, root row y_root, grows away from body"""
    d = -1 if up else 1
    for i in range(h):
        xl = xr - chord + 1 + sweep * (i + 1)
        c.hl(min(xl, xr), xr, y_root + d * i, col)

# ---- guns -------------------------------------------------------------
def barrel(c, x0, x1, cy, h):           # hollow green tube, outlines at cy-h / cy+h
    c.hl(x0, x1, cy - h, 'G'); c.hl(x0, x1, cy + h, 'G')

def muzzle_plain(c, x, cy, h):
    c.vl(x, cy - h, cy + h, 'Y')

def muzzle_brake(c, x0, cy, h, baffles=1, w=5):
    c.p(x0 - 1, cy - h, 'Y'); c.p(x0 - 1, cy + h, 'Y')
    c.rect(x0, cy - h - 1, x0 + w - 1, cy + h + 1, 'B')
    for i in range(baffles):
        c.vl(x0 + 2 + 2 * i, cy - h - 1, cy + h + 1, 'B')

def ring(c, x0, x1, cy, hh, inner=False):   # bore evacuator / fume extractor
    c.rect(x0, cy - hh, x1, cy + hh, 'B')
    if inner: c.vl(x0 + 2, cy - hh, cy + hh, 'B')

def jacket(c, x0, x1, cy, h):               # perforated cooling jacket
    c.hl(x0, x1, cy - h - 1, 'B'); c.hl(x0, x1, cy + h + 1, 'B')
    for x in range(x0, x1 + 1, 3): c.vl(x, cy - h - 1, cy + h + 1, 'B')

def slide(c, x0, x1, cy, hh):               # recoil sleeve / cradle, stepped wider
    c.hl(x0, x1, cy - hh, 'G'); c.hl(x0, x1, cy + hh, 'G')
    c.vl(x0, cy - hh + 1, cy - 2, 'G'); c.vl(x0, cy + 2, cy + hh - 1, 'G')
    c.vl(x1, cy - hh + 1, cy + hh - 1, 'G')

def house(c, x0, x1, cy, hh, diamond=True, inner=True):   # breech / mount block
    y0, y1 = cy - hh, cy + hh
    c.hl(x0 + 1, x1 - 3, y0, 'B'); c.hl(x0 + 1, x1 - 4, y1, 'B'); c.vl(x0, y0 + 1, y1 - 1, 'B')
    c.p(x1 - 2, y0 + 1, 'B'); c.vl(x1 - 1, y0 + 2, y1 - 3, 'B'); c.p(x1 - 2, y1 - 2, 'B'); c.p(x1 - 3, y1 - 1, 'B')
    if inner: c.vl(x0 + 2, y0 + 2, y1 - 2, 'B')
    if diamond:
        dx = x0 + 6
        c.p(dx, cy - 1, 'B'); c.p(dx - 1, cy, 'B'); c.p(dx + 1, cy, 'B'); c.p(dx, cy + 1, 'B')

def drum(c, x0, x1, y0, y1, step=3, col='R'):   # ribbed loading drum / magazine
    c.rect(x0, y0, x1, y1, col)
    for x in range(x0 + step, x1, step): c.vl(x, y0 + 1, y1 - 1, col)

def hoist(c, x0, x1, y0, y1):
    c.rect(x0, y0, x1, y1, 'R'); c.vl((x0 + x1) // 2, y0 + 1, y1 - 1, 'R')
    for y in range(y0 + 2, y1, 2):
        c.hl(x0 + 1, (x0 + x1) // 2 - 1, y, 'R'); c.hl((x0 + x1) // 2 + 1, x1 - 1, y, 'R')

def shell(c, x0, x1, cy):                       # white round, yellow fuze, blue band
    c.p(x0, cy, 'Y'); c.line(x0 + 1, cy - 1, x0 + 3, cy - 2, 'Y'); c.line(x0 + 1, cy + 1, x0 + 3, cy + 2, 'Y')
    c.hl(x0 + 4, x1, cy - 2, 'W'); c.hl(x0 + 4, x1, cy + 2, 'W'); c.vl(x1, cy - 1, cy + 1, 'W')
    c.vl(x1 - 4, cy - 2, cy + 2, 'B')

def simple_gun(c, cy, h, bx0, bx1, sx1, hx1, hh, sh=None, muzzle='plain'):
    """barrel bx0..bx1, slide bx1+1..sx1, housing sx1+2..hx1"""
    if muzzle == 'plain': muzzle_plain(c, bx0 - 1, cy, h)
    barrel(c, bx0, bx1, cy, h)
    slide(c, bx1 + 1, sx1, cy, sh or h + 2)
    house(c, sx1 + 2, hx1, cy, hh)

# ---- light guns ---------------------------------------------------------
def L_ww(c):    # twin 4"/45 QF Mk XVI
    def one(c): simple_gun(c, 5, 1, 2, 31, 38, 54, 3)
    one(c); shifted(c, 4, 12, one)
def L_0(c):     # 3"/50 Mk 22
    simple_gun(c, 12, 1, 6, 34, 41, 56, 4)
def L_1(c):     # twin 76 mm AK-726
    def one(c):
        simple_gun(c, 5, 1, 2, 33, 39, 55, 3); ring(c, 12, 16, 5, 2)
    one(c); shifted(c, 3, 12, one)
def L_2(c):     # OTO Melara 76/62 Compact
    cy = 11
    muzzle_brake(c, 2, cy, 1)
    barrel(c, 7, 31, cy, 1); ring(c, 15, 21, cy, 3)
    slide(c, 32, 40, cy, 3); house(c, 42, 59, cy, 5)
    drum(c, 45, 57, cy + 7, cy + 10)
def L_3(c):     # OTO Melara 76/62 Super Rapid
    cy = 11
    muzzle_brake(c, 1, cy, 1, baffles=2, w=7)
    barrel(c, 8, 31, cy, 1); ring(c, 15, 21, cy, 3); c.vl(25, cy - 2, cy + 2, 'B'); c.vl(27, cy - 2, cy + 2, 'B')
    slide(c, 32, 40, cy, 3); house(c, 42, 59, cy, 5)
    drum(c, 43, 58, cy + 7, cy + 10, step=2)
def L_4(c):     # Bofors 57 mm Mk 3
    cy = 13
    muzzle_brake(c, 3, cy, 1, baffles=1)
    barrel(c, 8, 34, cy, 1); jacket(c, 10, 28, cy, 1)
    slide(c, 35, 41, cy, 3); house(c, 43, 59, cy, 5)
    drum(c, 45, 57, cy - 10, cy - 7, step=2)

# ---- medium guns --------------------------------------------------------
def M_ww(c):    # 5"/38 Mk 12
    simple_gun(c, 12, 2, 11, 35, 42, 58, 5)
def M_0(c):     # twin 5.25" QF Mk I
    def one(c): simple_gun(c, 5, 2, 3, 32, 38, 55, 4)
    one(c); shifted(c, 4, 13, one)
def M_1(c):     # 5"/54 Mk 42 (twin loading drums)
    cy = 10
    simple_gun(c, cy, 2, 4, 33, 41, 59, 6)
    drum(c, 43, 50, cy + 8, cy + 12); drum(c, 52, 59, cy + 8, cy + 12)
def M_2(c):     # 5"/54 Mk 45 Mod 0
    cy = 10
    muzzle_plain(c, 2, cy, 2); barrel(c, 3, 33, cy, 2); ring(c, 12, 20, cy, 4, inner=True)
    slide(c, 34, 41, cy, 4); house(c, 43, 59, cy, 6)
    hoist(c, 48, 56, cy + 8, cy + 14)
def M_3(c):     # twin 130 mm AK-130
    def one(c):
        muzzle_plain(c, 1, 5, 2); barrel(c, 2, 32, 5, 2); ring(c, 10, 16, 5, 3, inner=True)
        slide(c, 33, 39, 5, 4); house(c, 41, 56, 5, 4)
    one(c); shifted(c, 3, 14, one)
def M_4(c):     # OTO Melara 127/64 LW (four revolving drums)
    cy = 10
    muzzle_brake(c, 2, cy, 2)
    barrel(c, 7, 33, cy, 2)
    slide(c, 34, 41, cy, 4); house(c, 43, 59, cy, 6)
    for i in range(4): drum(c, 42 + i * 5, 45 + i * 5, cy + 8, cy + 12, step=9)

# ---- heavy guns ---------------------------------------------------------
def H_ww(c):    # 6"/47 Mk 16
    cy = 11
    muzzle_plain(c, 4, cy, 2); barrel(c, 5, 20, cy, 2); barrel(c, 21, 34, cy, 3); c.vl(21, cy - 3, cy - 2, 'G'); c.vl(21, cy + 2, cy + 3, 'G')
    slide(c, 35, 41, cy, 5); house(c, 43, 59, cy, 7)
def H_0(c):     # 6"/47 DP Mk 16 (automatic, Worcester)
    H_ww(c); hoist(c, 47, 56, 20, 25)
def H_1(c):     # 8"/55 Mk 16 (automatic, Salem)
    cy = 10
    muzzle_plain(c, 1, cy, 2); barrel(c, 2, 17, cy, 2); barrel(c, 18, 33, cy, 3); c.vl(18, cy - 3, cy - 2, 'G'); c.vl(18, cy + 2, cy + 3, 'G')
    slide(c, 34, 40, cy, 6); house(c, 42, 59, cy, 8)
    hoist(c, 46, 56, cy + 10, cy + 15)
def H_2(c):     # 8"/55 Mk 71 MCLWG
    cy = 10
    muzzle_plain(c, 1, cy, 2); barrel(c, 2, 33, cy, 2); ring(c, 9, 18, cy, 4, inner=True)
    slide(c, 34, 41, cy, 5); house(c, 43, 59, cy, 7)
    hoist(c, 47, 57, cy + 9, cy + 15)
def H_3(c):     # 155 mm Advanced Gun System
    cy = 9
    muzzle_plain(c, 1, cy, 2); barrel(c, 2, 33, cy, 2); jacket(c, 6, 30, cy, 2)
    slide(c, 34, 41, cy, 5); house(c, 43, 59, cy, 7)
    drum(c, 41, 59, cy + 10, cy + 15, step=3)

# ---- super-heavy guns -----------------------------------------------------
def S_0(c):     # 16"/50 Mk 7 (stepped chase, huge breech)
    cy = 12
    muzzle_plain(c, 1, cy, 2)
    barrel(c, 2, 13, cy, 2)
    barrel(c, 14, 25, cy, 3); c.vl(14, cy - 3, cy - 2, 'G'); c.vl(14, cy + 2, cy + 3, 'G')
    barrel(c, 26, 34, cy, 4); c.vl(26, cy - 4, cy - 3, 'G'); c.vl(26, cy + 3, cy + 4, 'G')
    slide(c, 35, 41, cy, 6); house(c, 43, 59, cy, 9)
    c.rect(52, cy - 3, 56, cy + 3, 'B')                  # breech block
def S_1(c):     # 16"/50 Mk 7, 1980s reactivation (+ improved shells)
    S_0(c); shell(c, 5, 24, 3)

# ---- torpedoes ----------------------------------------------------------
def torp_body(c, x0, x1, cy, r, nose='round', ncol='Y'):
    t, b = cy - r, cy + r
    if nose == 'round':
        c.vl(x0, t + 2, b - 2, ncol); c.p(x0 + 1, t + 1, ncol); c.p(x0 + 1, b - 1, ncol)
        c.hl(x0 + 2, x0 + 4, t, ncol); c.hl(x0 + 2, x0 + 4, b, ncol); c.vl(x0 + 5, t + 1, b - 1, ncol)
        hx = x0 + 6
    elif nose == 'flat':
        c.vl(x0, t + 1, b - 1, ncol); c.hl(x0 + 1, x0 + 3, t, ncol); c.hl(x0 + 1, x0 + 3, b, ncol); c.vl(x0 + 3, t + 1, b - 1, ncol)
        hx = x0 + 4
    else:  # 'pointed'
        c.p(x0, cy, ncol); c.line(x0 + 1, cy - 1, x0 + r, t, ncol); c.line(x0 + 1, cy + 1, x0 + r, b, ncol)
        c.vl(x0 + r + 1, t + 1, b - 1, ncol); hx = x0 + r + 1
    c.hl(hx, x1, t, 'W'); c.hl(hx, x1, b, 'W')
    return t, b

def tail_cone(c, x, cy, r, n=3):
    t, b = cy - r, cy + r
    c.line(x, t, x + n, t + n, 'W'); c.line(x, b, x + n, b - n, 'W'); c.vl(x + n + 1, t + n, b - n, 'W')
    return x + n + 1

def props(c, x, cy, r):
    c.hl(x, x + 4, cy, 'B'); c.vl(x + 1, cy - r, cy + r, 'B'); c.vl(x + 3, cy - r + 1, cy + r - 1, 'B')

def duct(c, x0, x1, cy, r):     # pump-jet shroud
    c.rect(x0, cy - r, x1, cy + r, 'B'); c.vl(x0 + 2, cy - r + 1, cy + r - 1, 'B')

def wire(c, x, cy):             # guidance wire + dispenser
    c.rect(x, cy - 1, x + 2, cy + 1, 'R'); c.hl(x + 3, 59, cy + 3, 'R'); c.vl(x + 3, cy + 1, cy + 3, 'R')

def T_ww(c):    # Mk 15 21-inch destroyer torpedo
    cy, r = 12, 3
    t, b = torp_body(c, 2, 46, cy, r, 'round', 'W')
    for x in (13, 30): c.vl(x, t, b, 'B')
    e = tail_cone(c, 47, cy, r, 2)
    c.rect(43, t - 3, 49, t - 1, 'B'); c.rect(43, b + 1, 49, b + 3, 'B')      # box fins
    props(c, e + 1, cy, 3)
def T_0(c):     # Mk 24 "Fido" acoustic homing
    cy, r = 12, 5
    t, b = torp_body(c, 8, 42, cy, r, 'round')
    c.vl(24, t, b, 'B')
    e = tail_cone(c, 43, cy, r, 2)
    c.rect(43, cy - 7, 52, cy + 7, 'B')                                       # ring tail
    props(c, e + 1, cy, 3)
def T_1(c):     # Mk 44
    cy, r = 12, 4
    t, b = torp_body(c, 6, 44, cy, r, 'flat')
    for x in (18, 30): c.vl(x, t, b, 'B')
    e = tail_cone(c, 45, cy, r)
    fin(c, 47, t - 1, 3, 1, 5, True); fin(c, 47, b + 1, 3, 1, 5, False)
    props(c, e + 1, cy, 3)
def T_2(c):     # Mk 46
    cy, r = 12, 4
    t, b = torp_body(c, 4, 45, cy, r, 'round')
    for x in (19, 21, 33): c.vl(x, t, b, 'B')
    e = tail_cone(c, 46, cy, r)
    fin(c, 48, t - 1, 3, 1, 5, True); fin(c, 48, b + 1, 3, 1, 5, False)
    props(c, e + 1, cy, 4)
def T_3(c):     # Sting Ray (pump-jet)
    cy, r = 12, 4
    t, b = torp_body(c, 4, 44, cy, r, 'round')
    for x in (17, 31): c.vl(x, t, b, 'B')
    e = tail_cone(c, 45, cy, r, 2)
    fin(c, 47, t - 1, 2, 1, 4, True); fin(c, 47, b + 1, 2, 1, 4, False)
    duct(c, e, e + 6, cy, 4)
def T_4(c):     # MU90 Impact (pump-jet, long seeker)
    cy, r = 12, 4
    t, b = torp_body(c, 2, 46, cy, r, 'flat')
    c.vl(9, t, b, 'Y'); c.hl(4, 9, t, 'Y'); c.hl(4, 9, b, 'Y')
    for x in (20, 34): c.vl(x, t, b, 'B')
    e = tail_cone(c, 47, cy, r, 2)
    fin(c, 49, t - 1, 2, 1, 4, True); fin(c, 49, b + 1, 2, 1, 4, False)
    duct(c, e, e + 6, cy, 4)
def TL_0(c):    # Mk 37 Mod 1 wire-guided
    cy, r = 10, 5
    t, b = torp_body(c, 2, 44, cy, r, 'round')
    for x in (16, 30): c.vl(x, t, b, 'B')
    e = tail_cone(c, 45, cy, r, 3)
    fin(c, 47, t - 1, 3, 1, 5, True); fin(c, 47, b + 1, 3, 1, 5, False)
    props(c, e + 1, cy, 5); wire(c, 44, cy + 9)
def TL_1(c):    # Mk 48 (pump-jet, wire)
    cy, r = 10, 5
    t, b = torp_body(c, 1, 47, cy, r, 'round')
    for x in (14, 27, 38): c.vl(x, t, b, 'B')
    e = tail_cone(c, 48, cy, r, 2)
    duct(c, e, e + 6, cy, 5); wire(c, 44, cy + 9)
def TL_2(c):    # Spearfish (pointed seeker, pump-jet, wire)
    cy, r = 10, 5
    t, b = torp_body(c, 1, 48, cy, r, 'pointed')
    for x in (12, 24, 36): c.vl(x, t, b, 'B')
    e = tail_cone(c, 49, cy, r, 2)
    duct(c, e, e + 6, cy, 5); wire(c, 45, cy + 9)

# ---- anti-ship missiles (light line) ------------------------------------
def A_0(c):     # SS-N-1 Scrubber
    t, b = 10, 14
    c.vl(2, t, b, 'B'); c.vl(3, t + 1, b - 1, 'B')
    c.hl(3, 48, t, 'W'); c.hl(3, 48, b, 'W'); c.line(49, t + 1, 51, t + 2, 'W'); c.line(49, b - 1, 51, b - 2, 'W'); c.vl(52, t + 2, b - 2, 'Y')
    fin(c, 28, t - 1, 4, 2, 10, True); fin(c, 28, b + 1, 4, 2, 10, False)
    c.line(40, t - 1, 46, t - 7, 'B'); c.hl(46, 49, t - 7, 'B'); c.line(49, t - 7, 50, t - 1, 'B')
    c.rect(18, b + 3, 46, b + 6, 'Y'); c.hl(47, 49, b + 4, 'Y')
    fin(c, 48, b + 7, 3, 1, 5, False)
def A_1(c):     # P-15 Termit
    t, b = 9, 17
    c.vl(2, t + 3, b - 3, 'W'); c.p(3, t + 2, 'W'); c.p(3, b - 2, 'W'); c.p(4, t + 1, 'W'); c.p(4, b - 1, 'W')
    c.hl(5, 47, t, 'W'); c.hl(5, 47, b, 'W'); c.line(48, t + 1, 50, t + 3, 'W'); c.line(48, b - 1, 50, b - 3, 'W'); c.vl(51, t + 3, b - 3, 'Y')
    c.vl(12, t, b, 'B')
    fin(c, 28, t - 1, 5, 3, 14, True)
    c.line(38, t - 1, 43, t - 7, 'B'); c.hl(43, 48, t - 7, 'B'); c.vl(48, t - 6, t - 1, 'B')
    c.hl(42, 47, b + 1, 'B'); c.hl(44, 47, b + 2, 'B')
    c.p(28, b + 4, 'Y'); c.hl(29, 43, b + 3, 'Y'); c.hl(29, 43, b + 7, 'Y'); c.vl(28, b + 5, b + 6, 'Y')
    c.line(44, b + 3, 47, b + 5, 'Y'); c.line(44, b + 7, 47, b + 6, 'Y')
def A_2(c):     # MM38 Exocet
    t, b = 11, 15
    c.p(1, 13, 'Y'); c.line(2, 12, 6, t, 'W'); c.line(2, 14, 6, b, 'W')
    c.hl(7, 42, t, 'W'); c.hl(7, 42, b, 'W'); c.vl(14, t, b, 'B')
    c.hl(43, 56, t, 'Y'); c.hl(43, 56, b, 'Y'); c.vl(43, t, b, 'Y'); c.vl(57, t + 1, b - 1, 'Y')
    fin(c, 41, t - 1, 5, 3, 15, True); fin(c, 41, b + 1, 5, 3, 15, False)
    fin(c, 56, t - 1, 4, 1, 6, True); fin(c, 56, b + 1, 4, 1, 6, False)
def A_3(c):     # RGM-84 Harpoon (+ booster)
    t, b = 11, 15
    c.vl(1, t + 1, b - 1, 'Y'); c.p(2, t, 'Y'); c.p(2, b, 'Y'); c.vl(6, t + 1, b - 1, 'Y'); c.hl(3, 5, t, 'Y'); c.hl(3, 5, b, 'Y')
    c.hl(7, 40, t, 'W'); c.hl(7, 40, b, 'W'); c.vl(18, t, b, 'B'); c.vl(40, t, b, 'W')
    fin(c, 27, t - 1, 4, 2, 8, True); fin(c, 27, b + 1, 4, 2, 8, False)
    c.line(30, b + 1, 31, b + 2, 'B'); c.hl(32, 36, b + 2, 'B')
    fin(c, 39, t - 1, 4, 1, 6, True); fin(c, 39, b + 1, 3, 1, 6, False)
    c.hl(42, 57, t - 1, 'Y'); c.hl(42, 57, b + 1, 'Y'); c.vl(42, t, b, 'Y'); c.vl(58, t, b, 'Y')
    fin(c, 57, t - 2, 4, 1, 5, True); fin(c, 57, b + 2, 4, 1, 5, False)
def A_4(c):     # P-800 Oniks
    t, b = 10, 16
    c.hl(1, 5, 13, 'Y'); c.vl(5, 12, 14, 'Y')
    c.vl(6, t, b, 'B'); c.vl(7, t, b, 'B')
    c.hl(8, 54, t, 'W'); c.hl(8, 54, b, 'W'); c.vl(24, t, b, 'B')
    c.hl(55, 58, t + 1, 'Y'); c.hl(55, 58, b - 1, 'Y'); c.vl(58, t + 1, b - 1, 'Y')
    fin(c, 39, t - 1, 3, 1, 7, True); fin(c, 39, b + 1, 3, 1, 7, False)
    fin(c, 53, t - 1, 4, 1, 6, True); fin(c, 53, b + 1, 4, 1, 6, False)

# ---- anti-ship missiles (heavy line) ------------------------------------
def AH_0(c):    # P-35 / SS-N-3 Shaddock
    t, b = 9, 15
    c.p(1, 12, 'W'); c.line(2, 11, 5, t, 'W'); c.line(2, 13, 5, b, 'W')
    c.hl(6, 50, t, 'W'); c.hl(6, 50, b, 'W'); c.line(51, t + 1, 52, t + 2, 'W'); c.line(51, b - 1, 52, b - 2, 'W'); c.vl(53, t + 2, b - 2, 'Y')
    c.vl(12, t, b, 'B')
    fin(c, 30, t - 1, 4, 2, 9, True)                                   # folding wing
    c.line(23, b + 1, 24, b + 2, 'B'); c.hl(25, 32, b + 2, 'B'); c.vl(32, b + 1, b + 1, 'B')   # ventral intake
    fin(c, 50, t - 1, 5, 1, 7, True)                                   # dorsal fin
    c.hl(38, 51, b + 4, 'Y'); c.hl(38, 51, b + 8, 'Y'); c.vl(37, b + 5, b + 7, 'Y'); c.line(52, b + 4, 54, b + 5, 'Y'); c.line(52, b + 8, 54, b + 7, 'Y'); c.vl(55, b + 5, b + 7, 'Y')
    fin(c, 50, b + 9, 2, 1, 4, False)
def AH_1(c):    # P-120 Malakhit / SS-N-9 Siren
    t, b = 10, 16
    c.vl(1, t + 2, b - 2, 'Y'); c.p(2, t + 1, 'Y'); c.p(2, b - 1, 'Y'); c.vl(5, t + 1, b - 1, 'Y'); c.hl(3, 4, t, 'Y'); c.hl(3, 4, b, 'Y')
    c.hl(6, 42, t, 'W'); c.hl(6, 42, b, 'W'); c.vl(16, t, b, 'B')
    c.hl(43, 56, t, 'Y'); c.hl(43, 56, b, 'Y'); c.vl(43, t, b, 'Y'); c.vl(57, t + 1, b - 1, 'Y')
    fin(c, 34, t - 1, 6, 2, 13, True); fin(c, 34, b + 1, 6, 2, 13, False)
    fin(c, 56, t - 1, 4, 1, 6, True); fin(c, 56, b + 1, 4, 1, 6, False)
def AH_2(c):    # P-500 Bazalt / SS-N-12 Sandbox (chin intake)
    t, b = 9, 16
    c.p(1, 12, 'W'); c.line(2, 11, 4, t, 'W'); c.line(2, 13, 5, b - 1, 'W')
    c.hl(5, 49, t, 'W'); c.hl(6, 49, b, 'W')
    c.rect(5, b + 1, 17, b + 4, 'B'); c.vl(7, b + 2, b + 3, 'B')                             # chin intake
    c.vl(18, t, b, 'B')
    fin(c, 33, t - 1, 4, 2, 10, True); fin(c, 33, b + 1, 3, 2, 10, False)
    fin(c, 48, t - 1, 5, 1, 7, True); fin(c, 48, b + 1, 4, 1, 7, False)
    c.hl(50, 57, t + 1, 'Y'); c.hl(50, 57, b - 1, 'Y'); c.vl(57, t + 1, b - 1, 'Y')
def AH_3(c):    # P-700 Granit / SS-N-19 Shipwreck (annular intake, booster ring)
    t, b = 8, 16
    c.hl(1, 4, 12, 'Y'); c.vl(4, 11, 13, 'Y')
    c.vl(5, t, b, 'B'); c.vl(6, t, b, 'B')
    c.hl(7, 44, t, 'W'); c.hl(7, 44, b, 'W'); c.vl(20, t, b, 'B')
    fin(c, 33, t - 1, 3, 1, 8, True); fin(c, 33, b + 1, 3, 1, 8, False)
    fin(c, 44, t - 1, 4, 1, 6, True); fin(c, 44, b + 1, 4, 1, 6, False)
    c.rect(46, t - 1, 57, b + 1, 'Y'); c.vl(49, t - 1, b + 1, 'Y'); c.vl(54, t - 1, b + 1, 'Y')   # booster ring
def AH_4(c):    # P-270 Moskit / SS-N-22 Sunburn (ramjet pods)
    t, b = 10, 15
    c.p(1, 12, 'Y'); c.line(2, 11, 4, t, 'W'); c.line(2, 13, 5, b - 1, 'W'); c.p(5, b, 'W')
    c.hl(5, 52, t, 'W'); c.hl(6, 52, b, 'W'); c.vl(53, t + 1, b - 1, 'Y')
    fin(c, 16, t - 1, 3, 1, 6, True); fin(c, 16, b + 1, 3, 1, 6, False)        # fore wings
    c.rect(24, t - 4, 44, t - 1, 'B'); c.vl(24, t - 4, t - 1, 'B'); c.vl(26, t - 3, t - 2, 'B')   # ramjet pods
    c.rect(24, b + 1, 44, b + 4, 'B'); c.vl(26, b + 2, b + 3, 'B')
    fin(c, 52, t - 1, 4, 1, 6, True); fin(c, 52, b + 1, 4, 1, 6, False)

# ---- radar ---------------------------------------------------------------
# reflectors/arrays blue, masts/pedestals/directors green, feeds yellow, radomes red
def ellipse(c, cx, cy, rx, ry, col, part=None):
    """1-px midpoint ellipse outline (integer radii); part='top'/'bottom' draws one half"""
    pts = set()
    x, y = 0, ry
    rx2, ry2 = rx * rx, ry * ry
    d1 = ry2 - rx2 * ry + rx2 / 4
    dx, dy = 2 * ry2 * x, 2 * rx2 * y
    while dx < dy:
        pts.add((x, y)); x += 1; dx += 2 * ry2
        if d1 < 0: d1 += dx + ry2
        else: y -= 1; dy -= 2 * rx2; d1 += dx - dy + ry2
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        pts.add((x, y)); y -= 1; dy -= 2 * rx2
        if d2 > 0: d2 += rx2 - dy
        else: x += 1; dx += 2 * ry2; d2 += dx - dy + rx2
    for x, y in pts:
        for sx in (1, -1):
            for sy in (1, -1):
                if part == 'top' and sy > 0 and y: continue
                if part == 'bottom' and sy < 0 and y: continue
                if part == 'left' and sx > 0 and x: continue
                if part == 'right' and sx < 0 and x: continue
                c.p(cx + sx * x, cy + sy * y, col)

def pedestal(c, cx, y0, y1=25, w=4):          # trainable mount on a base plate
    c.vl(cx - 1, y0, y1 - 2, 'G'); c.vl(cx + 1, y0, y1 - 2, 'G')
    c.line(cx - 1, y1 - 1, cx - w, y1, 'G'); c.line(cx + 1, y1 - 1, cx + w, y1, 'G')
    c.hl(cx - w - 2, cx + w + 2, y1, 'G')

def grid(c, x0, y0, x1, y1, step, col='B', dots=False):
    for x in range(x0 + step, x1, step):
        if dots:
            for y in range(y0 + step, y1, step): c.p(x, y, col)
        else: c.vl(x, y0 + 1, y1 - 1, col)
    if not dots:
        for y in range(y0 + step, y1, step): c.hl(x0 + 1, x1 - 1, y, col)

def dish(c, cx, cy, r, spokes=True):            # front-on parabolic dish + feed
    ellipse(c, cx, cy, r, r, 'B')
    if spokes:
        c.line(cx - r + 2, cy - r + 2, cx - 1, cy - 1, 'B'); c.line(cx + r - 2, cy - r + 2, cx + 1, cy - 1, 'B')
        c.line(cx - r + 2, cy + r - 2, cx - 1, cy + 1, 'B'); c.line(cx + r - 2, cy + r - 2, cx + 1, cy + 1, 'B')
    c.p(cx, cy, 'Y'); c.p(cx - 1, cy, 'Y'); c.p(cx + 1, cy, 'Y'); c.p(cx, cy - 1, 'Y'); c.p(cx, cy + 1, 'Y')

def director(c, x0, x1, y0, y1):                # gun director house with rangefinder ears
    c.hl(x0 + 2, x1 - 2, y0, 'G'); c.line(x0 + 2, y0, x0, y0 + 2, 'G'); c.line(x1 - 2, y0, x1, y0 + 2, 'G')
    c.vl(x0, y0 + 2, y1, 'G'); c.vl(x1, y0 + 2, y1, 'G'); c.hl(x0, x1, y1, 'G')
    c.rect(x0 + 3, y0 + 3, x0 + 6, y0 + 5, 'G')                          # sight port

# air search ("AW") ------------------------------------------------------
def AW_ww(c):   # SK "bedspring"
    c.rect(17, 2, 43, 18, 'B'); grid(c, 17, 2, 43, 18, 4)
    c.hl(22, 38, 0, 'Y'); c.vl(22, 0, 1, 'Y'); c.vl(30, 0, 1, 'Y'); c.vl(38, 0, 1, 'Y')     # IFF rods
    pedestal(c, 30, 19)
def AW_0(c):    # AN/SPS-6 orange peel
    ellipse(c, 30, 9, 22, 8, 'B')
    for x in (16, 23, 30, 37, 44): c.vl(x, 2, 16, 'B')
    c.hl(10, 50, 9, 'B')
    c.rect(28, 7, 32, 11, 'Y')
    pedestal(c, 30, 18)
def AW_1(c):    # AN/SPS-43 long bedspring
    c.rect(2, 4, 57, 15, 'B')
    for x in range(5, 57, 3): c.vl(x, 5, 14, 'B')
    c.hl(3, 56, 9, 'B')
    for x in range(4, 56, 8): c.line(x, 3, x + 4, 0, 'G'); c.line(x + 4, 0, x + 8, 3, 'G')   # truss
    c.hl(2, 57, 3, 'G')
    pedestal(c, 30, 16)
def AW_2(c):    # AN/SPS-49 mesh dish, offset feed below
    ellipse(c, 30, 8, 18, 8, 'B'); grid(c, 12, 0, 48, 16, 4, dots=True)
    c.line(30, 17, 30, 21, 'G'); c.rect(28, 17, 32, 19, 'Y')            # feed horn on boom
    c.line(22, 15, 28, 18, 'B'); c.line(38, 15, 32, 18, 'B')
    pedestal(c, 30, 20)
def AW_3(c):    # AN/SPY-1 octagonal fixed array on deckhouse
    pts = [(24, 1), (36, 1), (41, 6), (41, 17), (36, 22), (24, 22), (19, 17), (19, 6)]
    for i in range(8): c.line(*pts[i], *pts[(i + 1) % 8], 'B')
    grid(c, 19, 1, 41, 22, 3, dots=True)
    c.line(9, 25, 14, 5, 'G'); c.hl(14, 18, 5, 'G'); c.line(51, 25, 46, 5, 'G'); c.hl(42, 46, 5, 'G')   # deckhouse
    c.hl(5, 55, 25, 'G')
def AW_4(c):    # SAMPSON spherical radome
    ellipse(c, 30, 10, 10, 10, 'R')
    c.rect(26, 3, 28, 17, 'B'); c.rect(32, 3, 34, 17, 'B')            # back-to-back faces
    pedestal(c, 30, 21)

# fire control ("FC") -----------------------------------------------------
def FC_0(c):    # Mk 37 director with Mk 12 / Mk 22
    c.rect(18, 1, 34, 9, 'B'); grid(c, 18, 1, 34, 9, 4)                  # Mk 12 array
    ellipse(c, 40, 5, 3, 5, 'B'); c.p(40, 5, 'Y')                          # Mk 22 orange peel
    c.vl(26, 10, 12, 'G')
    director(c, 14, 46, 13, 23)
    c.hl(4, 13, 17, 'G'); c.hl(47, 56, 17, 'G'); c.rect(2, 15, 4, 19, 'G'); c.rect(56, 15, 58, 19, 'G')   # rangefinder
    c.hl(10, 50, 25, 'G')
def FC_1(c):    # Mk 25 dish on Mk 56 director
    dish(c, 30, 8, 8)
    c.vl(29, 17, 18, 'G'); c.vl(31, 17, 18, 'G')
    director(c, 20, 40, 19, 25)
def FC_2(c):    # AN/SPG-51 tracker + illuminator
    dish(c, 23, 10, 9); dish(c, 44, 12, 6)
    c.hl(23, 44, 20, 'G'); c.vl(23, 19, 20, 'G'); c.vl(44, 18, 20, 'G')
    pedestal(c, 33, 21)
def FC_3(c):    # AN/SPG-60 STIR, Cassegrain
    ellipse(c, 30, 10, 10, 10, 'B')
    c.line(22, 4, 28, 9, 'B'); c.line(38, 4, 32, 9, 'B'); c.line(30, 20, 30, 12, 'B')    # struts
    c.rect(28, 8, 32, 12, 'Y')                                              # subreflector
    ellipse(c, 30, 10, 6, 6, 'B')
    pedestal(c, 30, 21)
def FC_4(c):    # Mk 92 CAS "egg"
    ellipse(c, 30, 12, 8, 11, 'R', 'top'); ellipse(c, 30, 12, 8, 6, 'R', 'bottom')   # egg radome
    c.hl(25, 35, 19, 'R')                                                  # base ring
    pedestal(c, 30, 21)
def FC_5(c):    # AN/SPQ-9B slab radome
    c.hl(10, 50, 6, 'R'); c.hl(10, 50, 15, 'R'); c.vl(8, 8, 13, 'R'); c.vl(52, 8, 13, 'R')
    c.p(9, 7, 'R'); c.p(9, 14, 'R'); c.p(51, 7, 'R'); c.p(51, 14, 'R')
    for x in range(14, 48, 3): c.vl(x, 8, 13, 'B')                         # slotted array
    pedestal(c, 30, 16)
def FC_6(c):    # APAR four-face array tower
    c.rect(16, 2, 34, 20, 'B'); grid(c, 16, 2, 34, 20, 3, dots=True)        # front face
    c.line(34, 2, 46, 8, 'B'); c.line(34, 20, 46, 14, 'B'); c.vl(46, 8, 14, 'B')   # side face (1:2)
    for x, y0, y1 in ((38, 6, 16), (42, 8, 14)):
        for y in range(y0, y1 + 1, 3): c.p(x, y, 'B')
    c.vl(18, 21, 25, 'G'); c.vl(44, 16, 25, 'G'); c.hl(10, 50, 25, 'G')       # mast block

# ---- air defence ----------------------------------------------------------
def flash_hider(c, x, cy, h):                   # conical Bofors flash hider, muzzle left
    c.vl(x, cy - h - 2, cy + h + 2, 'Y'); c.line(x + 1, cy - h - 2, x + 3, cy - h, 'Y'); c.line(x + 1, cy + h + 2, x + 3, cy + h, 'Y')

def bofors(c, cy, bx0, bx1, hx1, hh, coil=(20, 28)):
    flash_hider(c, bx0 - 4, cy, 1)
    barrel(c, bx0, bx1, cy, 1)
    for x in range(coil[0], coil[1] + 1, 2): c.vl(x, cy - 2, cy + 2, 'B')   # recoil spring
    house(c, bx1 + 1, hx1, cy, hh)

def AG_0(c):    # 40 mm Bofors quad Mk 2 (two pairs shown)
    def one(c):
        bofors(c, 5, 6, 32, 50, 3)
        c.rect(36, 0, 42, 1, 'R')                                           # clip guide
    one(c); shifted(c, 6, 12, one)
def AG_1(c):    # 40 mm Bofors L/70
    cy = 13
    bofors(c, cy, 6, 34, 56, 5, coil=(22, 32))
    c.rect(38, cy - 11, 50, cy - 6, 'R'); c.vl(44, cy - 10, cy - 7, 'R')    # top-feed magazine

def gatling(c, x0, x1, cy, clamps):
    for y in (cy - 2, cy, cy + 2): c.hl(x0, x1, y, 'G'); c.p(x0 - 2, y, 'Y'); c.p(x0 - 1, y, 'Y')
    for x in clamps: c.rect(x, cy - 4, x + 2, cy + 4, 'B')

def phalanx_dome(c, L, R):
    c.vl(L, 8, 15, 'R'); c.vl(R, 8, 15, 'R')
    c.p(L + 1, 7, 'R'); c.p(L + 1, 6, 'R'); c.p(L + 2, 5, 'R'); c.p(L + 3, 4, 'R'); c.hl(L + 4, L + 5, 3, 'R'); c.hl(L + 6, L + 8, 2, 'R')
    c.p(R - 1, 7, 'R'); c.p(R - 1, 6, 'R'); c.p(R - 2, 5, 'R'); c.p(R - 3, 4, 'R'); c.hl(R - 5, R - 4, 3, 'R'); c.hl(R - 8, R - 6, 2, 'R')
    c.hl(L + 9, R - 9, 1, 'R')
    c.hl(L + 3, R - 3, 6, 'R')                                              # search antenna band
    c.rect(L - 3, 9, L, 13, 'R')                                            # track antenna

def CW_0(c):    # AK-630 (gatling in compact turret)
    cy = 12
    gatling(c, 4, 30, cy, (6, 18))
    c.hl(33, 50, 4, 'B'); c.line(31, 6, 33, 4, 'B'); c.line(51, 5, 54, 8, 'B'); c.vl(55, 9, 18, 'B')   # rounded turret
    c.vl(31, 7, 20, 'B'); c.hl(31, 55, 20, 'B'); c.vl(33, 8, 18, 'B')
    c.p(40, cy - 1, 'B'); c.p(39, cy, 'B'); c.p(41, cy, 'B'); c.p(40, cy + 1, 'B')
    c.rect(42, 21, 50, 25, 'R'); c.vl(46, 22, 24, 'R')                       # ammunition feed
def CW_1(c):    # Mk 15 Phalanx
    phalanx_dome(c, 29, 53)
    gatling(c, 3, 28, 19, (5, 17))
    c.rect(29, 16, 39, 22, 'B'); c.p(34, 18, 'B'); c.p(33, 19, 'B'); c.p(35, 19, 'B'); c.p(34, 20, 'B')
    c.rect(40, 16, 55, 22, 'W')
    for x in range(43, 55, 3): c.vl(x, 17, 21, 'W')
    c.vl(56, 17, 21, 'W')
    c.hl(31, 55, 23, 'G'); c.line(31, 23, 28, 25, 'G'); c.line(55, 23, 58, 25, 'G'); c.hl(28, 58, 25, 'G')
def CW_2(c):    # Thales RapidFire (40 mm CTA cannon, faceted turret, roof optronic director)
    cy = 15
    muzzle_brake(c, 3, cy, 1)
    barrel(c, 8, 33, cy, 1); ring(c, 24, 28, cy, 2)                         # 40 CTA barrel + sleeve
    # faceted turret - only 1:2 and 45-degree edges so the outline never breaks
    c.line(30, 21, 36, 9, 'B'); c.line(36, 9, 39, 6, 'B'); c.hl(39, 54, 6, 'B')
    c.line(54, 6, 57, 9, 'B'); c.vl(57, 9, 21, 'B'); c.hl(30, 57, 21, 'B')
    c.hl(33, 57, 18, 'B')                                                   # belt line
    c.p(46, 12, 'B'); c.p(45, 13, 'B'); c.p(47, 13, 'B'); c.p(46, 14, 'B')
    c.rect(44, 1, 52, 4, 'R'); c.vl(43, 2, 3, 'Y'); c.vl(48, 5, 5, 'R')     # optronic director on a stem
    c.hl(33, 55, 23, 'G'); c.line(33, 23, 30, 25, 'G'); c.line(55, 23, 58, 25, 'G'); c.hl(30, 58, 25, 'G')

# SAM rounds: white airframe, blue fins, yellow seeker/motor/booster; launcher red
def SR_0(c):    # Sea Cat GWS-22 on 4-rail launcher
    cy = 5
    c.vl(8, cy - 1, cy + 1, 'Y'); c.hl(9, 36, cy - 1, 'W'); c.hl(9, 36, cy + 1, 'W'); c.vl(37, cy - 1, cy + 1, 'Y')
    fin(c, 15, cy - 2, 2, 1, 3, True); fin(c, 15, cy + 2, 2, 1, 3, False)  # canards
    fin(c, 34, cy - 2, 4, 1, 10, True); fin(c, 34, cy + 2, 4, 1, 10, False) # big cruciform wings
    c.rect(6, 12, 46, 15, 'R'); c.vl(10, 13, 14, 'R'); c.vl(42, 13, 14, 'R') # quad-rail beam
    c.vl(24, 16, 17, 'R'); c.vl(36, 16, 17, 'R'); c.rect(22, 18, 38, 20, 'R') # cradle
    pedestal(c, 30, 21)
def SR_1(c):    # RIM-7M Sea Sparrow on Mk 29 8-cell launcher
    by = 4; nx = 6; tail = 54
    c.p(nx, by + 1, 'W'); c.p(nx + 1, by + 1, 'W')
    c.hl(nx + 2, tail - 12, by, 'W'); c.hl(nx + 1, tail - 12, by + 2, 'W')
    c.rect(tail - 11, by, tail, by + 2, 'Y'); c.vl(tail - 9, by, by + 2, 'Y')
    for i in range(3):
        c.hl(26 - i, 28, by - 1 - i, 'B'); c.hl(26 - i, 28, by + 3 + i, 'B')
        c.hl(tail - 3 - i, tail - 1, by - 1 - i, 'B'); c.hl(tail - 3 - i, tail - 1, by + 3 + i, 'B')
    lx0, lx1, ly0, ly1 = 6, 54, 12, 19; mid = (ly0 + ly1) // 2
    c.rect(lx0, ly0, lx1, ly1, 'R'); c.hl(lx0, lx1, mid, 'R')
    for rx in (lx0 + 4, lx0 + 6, 29, 31, lx1 - 4): c.vl(rx, ly0, ly1, 'R')
    c.vl(lx0 - 2, ly0 + 1, mid - 1, 'B'); c.vl(lx0 - 2, mid + 1, ly1 - 1, 'B')
    pedestal(c, 30, 20)
def SR_2(c):    # RIM-116 RAM on Mk 49 21-cell launcher
    cy = 4
    c.vl(6, cy - 1, cy + 1, 'Y'); c.hl(7, 48, cy - 1, 'W'); c.hl(7, 48, cy + 1, 'W'); c.vl(49, cy - 1, cy + 1, 'Y')
    fin(c, 13, cy - 2, 2, 0, 3, True); fin(c, 13, cy + 2, 2, 0, 3, False)  # canards
    fin(c, 48, cy - 2, 3, 1, 5, True); fin(c, 48, cy + 2, 3, 1, 5, False)  # tail fins
    c.rect(10, 11, 50, 21, 'R'); c.vl(8, 12, 20, 'R')                      # launcher, cells end-on
    for y in (13, 16, 19):
        for x in range(13, 49, 5): c.rect(x, y - 1, x + 2, y + 1, 'R')
    pedestal(c, 30, 22)
def LR_0(c):    # RIM-2 Terrier (+ booster) on Mk 10 rail
    cy = 5
    c.p(1, cy, 'W'); c.line(2, cy - 1, 4, cy - 2, 'W'); c.line(2, cy + 1, 4, cy + 2, 'W')
    c.hl(5, 32, cy - 2, 'W'); c.hl(5, 32, cy + 2, 'W'); c.vl(33, cy - 2, cy + 2, 'W')
    fin(c, 22, cy - 3, 3, 2, 7, True); fin(c, 22, cy + 3, 3, 2, 7, False)
    fin(c, 33, cy - 3, 2, 1, 4, True); fin(c, 33, cy + 3, 2, 1, 4, False)
    c.rect(35, cy - 3, 54, cy + 3, 'Y'); c.vl(37, cy - 3, cy + 3, 'Y')      # booster
    fin(c, 54, cy - 4, 4, 1, 7, True); fin(c, 54, cy + 4, 4, 1, 7, False)
    c.hl(4, 56, 14, 'R'); c.hl(4, 56, 16, 'R'); c.vl(4, 14, 16, 'R'); c.vl(56, 14, 16, 'R')   # launcher arm
    for x in (10, 30, 50): c.vl(x, 12, 13, 'R')
    c.rect(40, 17, 50, 20, 'R'); pedestal(c, 45, 21)
def LR_1(c):    # RIM-8 Talos ramjet (+ booster)
    cy = 5
    c.hl(1, 4, cy, 'Y'); c.vl(4, cy - 1, cy + 1, 'Y'); c.vl(5, cy - 3, cy + 3, 'B'); c.vl(6, cy - 3, cy + 3, 'B')
    c.hl(7, 34, cy - 3, 'W'); c.hl(7, 34, cy + 3, 'W'); c.vl(35, cy - 2, cy + 2, 'W')
    fin(c, 24, cy - 4, 2, 1, 8, True); fin(c, 24, cy + 4, 2, 1, 8, False)
    fin(c, 34, cy - 4, 2, 1, 5, True); fin(c, 34, cy + 4, 2, 1, 5, False)
    c.rect(37, cy - 3, 54, cy + 3, 'Y'); c.vl(39, cy - 3, cy + 3, 'Y')
    fin(c, 54, cy - 4, 4, 1, 7, True); fin(c, 54, cy + 4, 4, 1, 7, False)
    c.hl(4, 56, 14, 'R'); c.hl(4, 56, 16, 'R'); c.vl(4, 14, 16, 'R'); c.vl(56, 14, 16, 'R')
    for x in (10, 30, 50): c.vl(x, 12, 13, 'R')
    c.rect(40, 17, 50, 20, 'R'); pedestal(c, 45, 21)
def LR_2(c):    # RIM-66 SM-1MR on Mk 13 single-arm launcher
    cy = 5
    c.vl(3, cy - 1, cy + 1, 'Y'); c.p(4, cy - 2, 'Y'); c.p(4, cy + 2, 'Y')
    c.hl(5, 52, cy - 2, 'W'); c.hl(5, 52, cy + 2, 'W'); c.vl(52, cy - 2, cy + 2, 'Y')
    c.hl(18, 44, cy - 3, 'B'); c.hl(18, 44, cy + 3, 'B'); c.p(17, cy - 3, 'B'); c.p(17, cy + 3, 'B')   # long strakes
    fin(c, 52, cy - 3, 3, 1, 6, True); fin(c, 52, cy + 3, 3, 1, 6, False)
    c.hl(8, 54, 12, 'R'); c.hl(8, 54, 14, 'R'); c.vl(8, 12, 14, 'R'); c.vl(54, 12, 14, 'R')   # single arm
    c.vl(26, 10, 11, 'R'); c.vl(46, 10, 11, 'R')
    c.rect(36, 15, 52, 21, 'R'); c.vl(44, 16, 20, 'R')                        # launcher drum housing
    pedestal(c, 44, 22, w=6)
def vls(c, x0, x1, y0, y1, cells):              # side view of a VLS module, hatches on top
    c.rect(x0, y0, x1, y1, 'R')
    w = (x1 - x0) // cells
    for i in range(1, cells): c.vl(x0 + i * w, y0, y1, 'R')
    for i in range(cells): c.hl(x0 + i * w + 1, x0 + i * w + w - 2, y0 - 2, 'R'); c.p(x0 + i * w + 1, y0 - 1, 'R')
def LR_3(c):    # RIM-66 SM-2MR over Mk 41 VLS
    cy = 4
    c.vl(3, cy - 1, cy + 1, 'Y'); c.p(4, cy - 2, 'Y'); c.p(4, cy + 2, 'Y')
    c.hl(5, 52, cy - 2, 'W'); c.hl(5, 52, cy + 2, 'W'); c.vl(52, cy - 2, cy + 2, 'Y')
    c.hl(18, 44, cy - 3, 'B'); c.hl(18, 44, cy + 3, 'B'); c.p(17, cy - 3, 'B'); c.p(17, cy + 3, 'B')
    fin(c, 52, cy - 3, 3, 1, 6, True); fin(c, 52, cy + 3, 3, 1, 6, False)
    vls(c, 6, 54, 14, 25, 8)
def LR_4(c):    # Aster 30 (dart + booster) over Sylver VLS
    cy = 5
    c.p(1, cy, 'Y'); c.line(2, cy - 1, 3, cy - 1, 'W'); c.line(2, cy + 1, 3, cy + 1, 'W')
    c.hl(4, 30, cy - 1, 'W'); c.hl(4, 30, cy + 1, 'W')
    c.hl(12, 26, cy - 2, 'B'); c.hl(12, 26, cy + 2, 'B')                      # long wings
    fin(c, 30, cy - 2, 2, 1, 4, True); fin(c, 30, cy + 2, 2, 1, 4, False)
    c.rect(32, cy - 3, 54, cy + 3, 'Y'); c.vl(34, cy - 3, cy + 3, 'Y')      # booster
    fin(c, 54, cy - 4, 4, 1, 6, True); fin(c, 54, cy + 4, 4, 1, 6, False)
    vls(c, 10, 50, 15, 25, 5)

# ---- sonar ----------------------------------------------------------------
# domes red (like radomes), transducer arrays blue, shafts/stands green, cables white, drogues yellow
def dome(c, x0, xt, cy, r, col='R'):
    """streamlined dome / towed body: round nose at x0, straight to xt, 1:2 taper to a point; returns tail x"""
    ellipse(c, x0 + r, cy, r, r, col, part='left')
    c.hl(x0 + r, xt, cy - r, col); c.hl(x0 + r, xt, cy + r, col)
    c.line(xt, cy - r, xt + 2 * r, cy, col); c.line(xt, cy + r, xt + 2 * r, cy, col)
    return xt + 2 * r

def staves(c, x0, x1, y0, y1, step=3):          # cylindrical transducer array, side-on
    c.rect(x0, y0, x1, y1, 'B')
    for x in range(x0 + step, x1, step): c.vl(x, y0 + 1, y1 - 1, 'B')

def reel(c, cx, cy, r, legs=True):              # cable drum, side-on, on an A-frame stand
    if legs:
        c.line(cx - 3, cy + r, cx - 6, cy + r + 8, 'G'); c.line(cx + 3, cy + r, cx + 6, cy + r + 8, 'G')
        c.hl(cx - 8, cx + 8, cy + r + 9, 'G')
    ellipse(c, cx, cy, r, r, 'R'); ellipse(c, cx, cy, r - 3, r - 3, 'R'); c.p(cx, cy, 'R')

def array(c, x0, x1, cy, step=7):               # towed hydrophone array + drogue
    c.hl(x0, x1, cy - 1, 'B'); c.hl(x0, x1, cy + 1, 'B')
    for x in range(x0 + step, x1, step): c.vl(x, cy - 1, cy + 1, 'B')
    c.hl(x1 + 1, x1 + 3, cy, 'Y')

def SN_ww(c):   # QC "searchlight" sonar in a retractable dome
    c.rect(23, 0, 37, 3, 'R'); c.vl(30, 1, 2, 'R')                 # hoist gear
    c.vl(28, 4, 12, 'G'); c.vl(32, 4, 12, 'G')                     # training shaft
    dome(c, 16, 34, 18, 5)
    c.rect(22, 15, 25, 21, 'B'); c.vl(27, 16, 20, 'B')             # flat transducer looking ahead
    c.hl(28, 32, 18, 'G')
def SN_0(c):    # QHB scanning sonar: cylindrical stave array in a hoisted dome
    c.rect(22, 0, 36, 3, 'R'); c.vl(29, 1, 2, 'R')
    c.vl(27, 4, 10, 'G'); c.vl(31, 4, 10, 'G')
    dome(c, 14, 34, 17, 6)
    staves(c, 20, 34, 13, 21)
def SN_1(c):    # AN/SQS-4: fixed keel dome on struts
    c.hl(8, 52, 2, 'G'); c.vl(18, 3, 6, 'G'); c.vl(34, 3, 6, 'G')
    dome(c, 6, 36, 14, 7)
    staves(c, 12, 33, 10, 18); c.hl(13, 32, 14, 'B')
def SN_2(c):    # AN/SQS-26 bow dome: huge bulb, large cylindrical array
    dome(c, 1, 33, 12, 10)
    staves(c, 7, 31, 5, 19); c.hl(8, 30, 12, 'B')
    c.line(45, 6, 50, 1, 'G'); c.hl(50, 58, 1, 'G')                 # stem fairing
def SN_3(c):    # AN/SQR-19 TACTAS towed array
    reel(c, 9, 8, 7)
    c.hl(10, 24, 15, 'W'); c.line(24, 15, 32, 19, 'W')              # tow cable
    array(c, 33, 54, 19)
def SN_4(c):    # CAPTAS-4 variable-depth sonar: winch, towed body, receive array
    reel(c, 8, 7, 6, legs=False)
    c.vl(14, 7, 13, 'W')                                            # tow cable
    e = dome(c, 8, 18, 18, 4)
    c.rect(11, 16, 15, 20, 'B')                                     # projector
    fin(c, 18, 13, 3, 1, 5, True); fin(c, 18, 23, 3, 1, 5, False)
    array(c, e + 1, 54, 18)

# ---- ASW weapons -------------------------------------------------------------
def depth_charge(c, x0, y0):                    # Mk 6 drum with a band
    c.rect(x0, y0, x0 + 5, y0 + 4, 'W'); c.vl(x0 + 3, y0 + 1, y0 + 3, 'B')

def SK_0(c):    # Mk 6 depth charges: K-gun projector + stern roll-off rack
    c.line(13, 20, 23, 10, 'G'); c.line(17, 20, 27, 10, 'G'); c.hl(23, 27, 9, 'Y')     # K-gun barrel
    c.rect(10, 21, 20, 25, 'G')
    c.line(25, 8, 27, 6, 'G'); depth_charge(c, 26, 1)                                 # arbor + charge
    c.line(38, 9, 58, 19, 'R'); c.vl(40, 10, 25, 'R'); c.vl(56, 18, 25, 'R'); c.hl(36, 58, 25, 'R')
    for x0, y0 in ((40, 4), (46, 7), (52, 10)): depth_charge(c, x0, y0)
def SK_1(c):    # Squid three-barrel ahead-throwing mortar
    for i in range(3):
        bx = 26 + 10 * i
        c.line(bx, 20, bx - 12, 8, 'G'); c.line(bx + 3, 20, bx - 9, 8, 'G'); c.hl(bx - 12, bx - 9, 7, 'Y')
        c.rect(bx - 1, 18, bx + 4, 20, 'B')                                            # trunnion band
    c.rect(26, 21, 56, 24, 'R')
    for x in (33, 41, 49): c.vl(x, 21, 24, 'R')
    c.vl(2, 2, 4, 'Y'); c.hl(3, 10, 1, 'W'); c.hl(3, 10, 5, 'W'); c.rect(11, 0, 13, 6, 'B')   # bomb in flight
def SK_2(c):    # RUR-5 ASROC (Mk 44 torpedo + solid motor) on the Mk 16 'pepperbox'
    cy = 4
    torp_body(c, 3, 25, cy, 2, 'flat'); c.vl(26, cy - 2, cy + 2, 'B')
    c.rect(27, cy - 2, 52, cy + 2, 'Y'); c.vl(29, cy - 2, cy + 2, 'Y')
    fin(c, 52, cy - 3, 2, 1, 5, True); fin(c, 52, cy + 3, 2, 1, 5, False)
    c.rect(4, 10, 54, 19, 'R'); c.hl(4, 54, 14, 'R'); c.hl(4, 54, 15, 'R')
    for x in (7, 19, 31, 43): c.vl(x, 10, 19, 'R')
    pedestal(c, 30, 20)
def SK_3(c):    # RBU-6000 Smerch-2: 12-barrel rocket launcher, elevated
    for o in (0, 3, 6, 9): c.line(42, 13 + o, 16, o, 'G')
    c.vl(15, 0, 9, 'Y')
    house(c, 42, 56, 18, 6)
    c.hl(38, 58, 25, 'G')
    c.hl(3, 9, 3, 'W'); c.vl(2, 3, 3, 'Y'); c.hl(10, 12, 3, 'Y')                          # RGB-60 rocket
def SK_4(c):    # Mk 32 SVTT triple tubes, Mk 46 in the middle tube
    for x0, y0 in ((8, 2), (4, 8), (8, 14)):
        c.rect(x0, y0, x0 + 38, y0 + 4, 'R'); c.rect(x0 + 39, y0 - 1, x0 + 41, y0 + 5, 'B')
    c.vl(1, 9, 11, 'Y'); c.hl(2, 3, 8, 'Y'); c.hl(2, 3, 12, 'Y')
    pedestal(c, 28, 20)
def SK_5(c):    # RUM-139 VL-ASROC: Mk 46 torpedo on a solid booster
    cy, r = 12, 3
    torp_body(c, 2, 24, cy, r, 'round')
    props(c, 25, cy, 3)
    c.rect(30, cy - 4, 54, cy + 4, 'Y'); c.vl(32, cy - 4, cy + 4, 'Y'); c.vl(55, cy - 2, cy + 2, 'Y')
    fin(c, 54, cy - 5, 3, 1, 5, True); fin(c, 54, cy + 5, 3, 1, 5, False)
def SK_6(c):    # MILAS: Otomat airframe carrying an MU90
    c.vl(1, 8, 9, 'Y'); c.line(2, 7, 5, 6, 'W'); c.line(2, 10, 5, 11, 'W')
    c.hl(6, 50, 6, 'W'); c.hl(6, 50, 11, 'W'); c.vl(51, 7, 10, 'Y')
    fin(c, 36, 5, 4, 2, 10, True); fin(c, 36, 12, 2, 2, 10, False)
    fin(c, 50, 5, 3, 1, 5, True)
    c.rect(38, 13, 54, 16, 'Y'); c.hl(55, 56, 14, 'Y')                                   # boosters
    c.vl(18, 12, 13, 'B')
    torp_body(c, 6, 27, 16, 2, 'flat'); duct(c, 28, 32, 16, 2)                           # MU90

# ---- countermeasures ----------------------------------------------------------
def CM_0(c):    # FXR "Foxer" towed noisemaker
    reel(c, 8, 7, 6)
    c.line(14, 7, 24, 12, 'W')
    c.hl(24, 54, 12, 'W'); c.hl(24, 54, 17, 'W')
    for x in (24, 39, 54): c.vl(x, 11, 18, 'B')
    for x in (31, 46): c.vl(x, 14, 15, 'Y')
def CM_1(c):    # Prairie / Masker air emitter belt + compressor
    c.rect(2, 12, 14, 23, 'R')
    for x in (5, 8, 11): c.vl(x, 13, 22, 'R')
    c.hl(15, 19, 16, 'W'); c.hl(15, 19, 19, 'W')
    c.rect(20, 15, 57, 20, 'B')
    for x in range(23, 56, 4): c.p(x, 17, 'Y')
    for x, y in ((24, 10), (31, 6), (36, 11), (43, 8), (49, 3), (53, 10), (28, 1), (40, 2)): c.rect(x, y, x + 2, y + 2, 'W')
def CM_2(c):    # AN/ULQ-6 deception jammer: antenna radomes on a yardarm
    c.vl(29, 5, 13, 'G'); c.vl(31, 5, 13, 'G'); c.vl(29, 21, 24, 'G'); c.vl(31, 21, 24, 'G'); c.hl(24, 36, 25, 'G')
    c.hl(4, 56, 4, 'G')
    for cx in (11, 49):
        c.vl(cx, 5, 6, 'G'); ellipse(c, cx, 11, 6, 4, 'R'); c.rect(cx - 2, 9, cx + 2, 13, 'B')
    c.rect(22, 14, 38, 20, 'R'); c.hl(24, 36, 17, 'R')
def CM_3(c):    # Mk 36 SRBOC: fixed chaff/IR mortar tubes at 45 and 60 degrees
    for o in (0, 4, 8, 12): c.line(6 + o, 23, 18 + o, 11, 'R')
    c.hl(18, 30, 11, 'R'); c.hl(6, 18, 23, 'R')
    for o in (0, 4, 8): c.p(19 + o, 12, 'Y'); c.p(20 + o, 12, 'Y')
    for o in (0, 4, 8, 12): c.line(34 + o, 23, 40 + o, 11, 'R')
    c.hl(40, 52, 11, 'R'); c.hl(34, 46, 23, 'R')
    for o in (0, 4, 8): c.p(41 + o, 12, 'Y'); c.p(42 + o, 12, 'Y')
    c.hl(2, 56, 25, 'G')
def CM_4(c):    # AN/SLQ-32(V)3: slab-sided ESM/ECM antenna housing
    c.line(13, 22, 22, 4, 'R'); c.hl(22, 50, 4, 'R'); c.vl(50, 4, 22, 'R'); c.hl(13, 50, 22, 'R')
    c.line(17, 21, 25, 5, 'B')
    c.rect(28, 7, 47, 19, 'B'); grid(c, 28, 7, 47, 19, 3, dots=True)
    c.vl(20, 23, 24, 'G'); c.vl(44, 23, 24, 'G'); c.hl(10, 54, 25, 'G')
def CM_5(c):    # AN/SLQ-25 Nixie towed torpedo decoy
    reel(c, 8, 7, 6)
    c.line(14, 7, 26, 13, 'W')
    torp_body(c, 27, 48, 16, 3, 'round', 'W')
    c.rect(36, 12, 39, 20, 'R')
    tail_cone(c, 49, 16, 3, 2)
    c.rect(45, 9, 51, 11, 'B'); c.rect(45, 21, 51, 23, 'B')
def CM_6(c):    # Mk 53 Nulka hovering decoy + Mk 137 launcher
    c.hl(12, 14, 1, 'W'); c.p(11, 2, 'W'); c.p(15, 2, 'W'); c.vl(10, 3, 16, 'W'); c.vl(16, 3, 16, 'W')
    c.hl(11, 15, 7, 'B'); c.hl(11, 15, 16, 'W')
    c.hl(7, 9, 16, 'B'); c.hl(8, 9, 15, 'B'); c.hl(17, 19, 16, 'B'); c.hl(17, 18, 15, 'B')
    c.vl(13, 18, 24, 'Y'); c.line(11, 18, 9, 22, 'Y'); c.line(15, 18, 17, 22, 'Y')
    c.rect(30, 11, 54, 23, 'R')
    for x in (36, 42, 48): c.vl(x, 11, 23, 'R')
    c.vl(30, 4, 9, 'R')
    for x0 in (36, 42, 48): c.hl(x0 + 1, x0 + 5, 9, 'R')
    c.hl(26, 58, 25, 'G')

# ---- ship's helicopters (airframe white, rotors blue, engines green, sensors red) ----------
def HE_1(c):    # Sikorsky S-55 / HO4S: nose engine, high cockpit, drooped tail boom
    c.hl(0, 40, 1, 'B'); c.rect(18, 1, 22, 2, 'B'); c.vl(20, 3, 6, 'G')
    c.vl(3, 13, 20, 'W'); c.p(4, 12, 'W'); c.p(4, 21, 'W'); c.vl(6, 15, 18, 'Y')
    c.hl(5, 9, 11, 'W'); c.line(9, 11, 13, 7, 'W'); c.hl(13, 26, 7, 'W')
    c.line(26, 7, 28, 9, 'W'); c.hl(28, 33, 9, 'W'); c.line(33, 9, 37, 11, 'W'); c.hl(37, 46, 11, 'W'); c.line(46, 11, 54, 15, 'W')
    c.hl(5, 31, 22, 'W'); c.line(31, 22, 37, 16, 'W'); c.hl(37, 48, 16, 'W'); c.line(48, 16, 54, 19, 'W'); c.vl(54, 15, 19, 'W')
    c.hl(55, 56, 17, 'G'); c.vl(57, 13, 21, 'B')
    c.rect(15, 9, 21, 11, 'B'); c.rect(16, 14, 23, 18, 'B')
    c.rect(6, 23, 8, 25, 'G'); c.rect(26, 23, 28, 25, 'G')
def HE_2(c):    # Kaman SH-2F Seasprite: nose radome, twin engine pods, MAD bird, Mk 46
    c.hl(0, 42, 1, 'B'); c.vl(20, 2, 4, 'G')
    c.rect(13, 5, 27, 8, 'G'); c.vl(28, 6, 7, 'Y')
    ellipse(c, 6, 14, 4, 5, 'R', 'left')
    c.hl(6, 33, 9, 'W'); c.line(33, 9, 37, 11, 'W'); c.hl(37, 48, 11, 'W')
    c.line(48, 11, 52, 3, 'W'); c.hl(52, 56, 3, 'W'); c.vl(56, 4, 16, 'W')
    c.hl(6, 30, 19, 'W'); c.line(30, 19, 36, 16, 'W'); c.hl(36, 56, 16, 'W')
    ellipse(c, 52, 8, 2, 2, 'B')
    c.rect(8, 11, 12, 13, 'B')
    c.vl(42, 17, 17, 'G'); c.rect(38, 18, 47, 20, 'R')
    c.p(16, 20, 'G'); torp_body(c, 10, 22, 22, 1, 'flat')
def HE_3(c):    # SH-60B Seahawk: chin radome, tall tail pylon, low stabilator
    c.hl(2, 46, 1, 'B'); c.vl(24, 2, 3, 'G')
    c.rect(16, 4, 30, 7, 'G'); c.vl(31, 5, 6, 'Y')
    c.vl(3, 12, 18, 'W'); c.line(4, 11, 10, 8, 'W'); c.hl(10, 34, 8, 'W')
    c.line(34, 8, 40, 11, 'W'); c.hl(40, 47, 11, 'W')
    c.line(47, 11, 51, 3, 'W'); c.hl(51, 55, 3, 'W'); c.vl(55, 4, 15, 'W')
    c.hl(4, 32, 19, 'W'); c.line(32, 19, 40, 15, 'W'); c.hl(40, 55, 15, 'W')
    ellipse(c, 51, 8, 2, 2, 'B'); c.hl(49, 58, 17, 'B')
    c.rect(7, 11, 11, 13, 'B'); c.rect(16, 11, 22, 15, 'B')
    c.rect(10, 20, 24, 22, 'R')
    c.vl(28, 20, 22, 'G'); c.rect(27, 23, 29, 25, 'G'); c.vl(41, 16, 21, 'G'); c.rect(40, 22, 42, 24, 'G')
def HE_4(c):    # AW101 Merlin: long cabin, three engines, chin radar, sponsons
    c.hl(0, 50, 1, 'B'); c.rect(22, 1, 28, 2, 'B'); c.vl(25, 3, 4, 'G')
    c.rect(12, 5, 38, 8, 'G'); c.vl(21, 6, 7, 'G'); c.vl(30, 6, 7, 'G'); c.vl(39, 6, 7, 'Y')
    c.vl(2, 13, 19, 'W'); c.line(3, 12, 9, 9, 'W'); c.hl(9, 40, 9, 'W')
    c.line(40, 9, 46, 12, 'W'); c.hl(46, 49, 12, 'W')
    c.line(49, 12, 53, 4, 'W'); c.hl(53, 57, 4, 'W'); c.vl(57, 5, 16, 'W')
    c.hl(3, 40, 20, 'W'); c.line(40, 20, 48, 16, 'W'); c.hl(48, 57, 16, 'W')
    ellipse(c, 53, 9, 2, 2, 'B')
    c.rect(5, 12, 9, 14, 'B')
    for x in (15, 21, 27, 33): c.rect(x, 12, x + 2, 14, 'B')
    ellipse(c, 10, 21, 5, 2, 'R', 'bottom')
    c.rect(28, 21, 38, 23, 'G')

# ---- carrier deck ----------------------------------------------------------------
def DK(c):      # steam catapult launch: jet on the shuttle, blast deflector raised
    c.hl(0, 59, 22, 'G'); c.hl(2, 46, 24, 'B'); c.rect(8, 23, 12, 25, 'B')
    c.p(3, 14, 'Y'); c.line(4, 13, 10, 10, 'W'); c.line(4, 15, 10, 17, 'W')
    c.line(11, 9, 13, 7, 'B'); c.hl(14, 21, 7, 'B'); c.line(22, 7, 24, 9, 'B')
    c.hl(11, 36, 10, 'W'); c.line(36, 10, 40, 2, 'W'); c.hl(40, 44, 2, 'W'); c.vl(45, 3, 10, 'W'); c.hl(46, 47, 11, 'W')
    c.hl(10, 46, 17, 'W'); c.vl(47, 12, 16, 'Y')
    c.rect(17, 12, 21, 15, 'B')
    c.line(38, 15, 46, 19, 'B')
    c.vl(10, 18, 21, 'G'); c.vl(30, 18, 21, 'G')
    c.line(50, 21, 54, 13, 'R'); c.line(53, 21, 57, 13, 'R'); c.hl(54, 57, 13, 'R')

# ---- launchers: VLS / twin arm ------------------------------------------------------
def vmissile(c, cx, ytop, ybot, r=1):           # missile emerging nose-up
    c.p(cx, ytop, 'Y'); c.hl(cx - r + 1, cx + r - 1, ytop + 1, 'Y') if r > 1 else c.p(cx, ytop + 1, 'Y')
    c.vl(cx - r, ytop + 2, ybot, 'W'); c.vl(cx + r, ytop + 2, ybot, 'W')
    c.hl(cx - r - 2, cx - r - 1, ybot - 2, 'B'); c.hl(cx + r + 1, cx + r + 2, ybot - 2, 'B')

def VL_DP(c):   # Mk 26 twin-arm launcher (SM-1MR above, ASROC below)
    cy = 4
    c.vl(3, cy - 1, cy + 1, 'Y'); c.p(4, cy - 2, 'Y'); c.p(4, cy + 2, 'Y')
    c.hl(5, 50, cy - 2, 'W'); c.hl(5, 50, cy + 2, 'W'); c.vl(50, cy - 2, cy + 2, 'Y')
    c.hl(18, 42, cy - 3, 'B'); fin(c, 50, cy - 3, 2, 1, 6, True)
    cy = 15
    torp_body(c, 5, 24, cy, 2, 'flat'); c.vl(25, cy - 2, cy + 2, 'B')
    c.rect(26, cy - 2, 48, cy + 2, 'Y'); fin(c, 48, cy + 3, 2, 1, 5, False)
    c.rect(6, 9, 54, 11, 'R'); c.p(20, 8, 'R'); c.p(40, 8, 'R'); c.p(20, 12, 'R'); c.p(40, 12, 'R')
    c.rect(36, 19, 54, 22, 'R'); c.vl(52, 12, 18, 'R'); c.vl(54, 12, 18, 'R')
    c.hl(34, 56, 25, 'G'); c.vl(44, 23, 24, 'G')
def VL_0(c):    # Mk 41 VLS: 8-cell module, one hatch open, missile leaving
    x0, x1, y0, y1, n = 4, 52, 14, 25, 8; w = (x1 - x0) // n
    c.rect(x0, y0, x1, y1, 'R')
    for i in range(1, n): c.vl(x0 + i * w, y0, y1, 'R')
    for i in range(n):
        a = x0 + i * w
        if i == 5: c.vl(a + w, y0 - 6, y0 - 1, 'R')
        else: c.hl(a + 1, a + w - 2, y0 - 2, 'R'); c.p(a + 1, y0 - 1, 'R')
    vmissile(c, x0 + 5 * w + 3, 0, 13)
def VL_1(c):    # Mk 57 peripheral VLS: big cells around a shared exhaust uptake
    c.rect(6, 13, 54, 25, 'R')
    for x in (17, 28, 32, 43): c.vl(x, 13, 25, 'R')
    c.vl(29, 7, 24, 'Y'); c.vl(31, 7, 24, 'Y'); c.hl(28, 32, 6, 'Y')
    for a, b in ((33, 42), (44, 53), (18, 27)): c.hl(a + 1, b - 1, 11, 'R'); c.p(a + 1, 12, 'R')
    c.vl(7, 6, 12, 'R')
    vmissile(c, 12, 0, 12, r=2)

def SB_tube(c, y0, y1): c.rect(1, y0, 57, y1, 'R'); c.vl(3, y0 + 1, y1 - 1, 'R')
def SB_1(c):    # UGM-27 Polaris A1 in its launch tube
    SB_tube(c, 4, 20)
    c.p(5, 12, 'Y'); c.line(6, 11, 12, 8, 'W'); c.line(6, 13, 12, 16, 'W')           # pointed nose cone
    c.hl(12, 50, 8, 'W'); c.hl(12, 50, 16, 'W'); c.vl(19, 8, 16, 'B'); c.vl(33, 8, 16, 'B')
    c.vl(51, 9, 15, 'Y'); c.hl(52, 54, 10, 'Y'); c.hl(52, 54, 14, 'Y')
def SB_2(c):    # UGM-73 Poseidon C3: fatter, blunter
    SB_tube(c, 3, 21)
    c.vl(5, 10, 14, 'W'); c.p(6, 9, 'W'); c.p(6, 15, 'W'); c.p(7, 8, 'W'); c.p(7, 16, 'W')
    c.hl(8, 51, 7, 'W'); c.hl(8, 51, 17, 'W'); c.vl(15, 7, 17, 'B'); c.vl(34, 7, 17, 'B')
    c.vl(52, 8, 16, 'Y'); c.hl(53, 55, 9, 'Y'); c.hl(53, 55, 15, 'Y')
def SB_3(c):    # UGM-96 Trident I C4: aerospike, three stages
    SB_tube(c, 3, 21)
    c.vl(5, 11, 13, 'B'); c.hl(6, 8, 12, 'B')
    c.vl(9, 10, 14, 'W'); c.p(10, 9, 'W'); c.p(10, 15, 'W'); c.p(11, 8, 'W'); c.p(11, 16, 'W')
    c.hl(12, 52, 7, 'W'); c.hl(12, 52, 17, 'W')
    for x in (20, 34, 45): c.vl(x, 7, 17, 'B')
    c.vl(53, 8, 16, 'Y'); c.hl(54, 55, 9, 'Y'); c.hl(54, 55, 15, 'Y')
def SB_4(c):    # UGM-133 Trident II D5: bigger, aerospike, three stages
    SB_tube(c, 2, 22)
    c.vl(5, 11, 13, 'B'); c.hl(6, 8, 12, 'B')
    c.vl(9, 9, 15, 'W'); c.p(10, 8, 'W'); c.p(10, 16, 'W'); c.p(11, 7, 'W'); c.p(11, 17, 'W')
    c.hl(12, 53, 6, 'W'); c.hl(12, 53, 18, 'W')
    for x in (22, 38, 47): c.vl(x, 6, 18, 'B')
    c.vl(54, 7, 17, 'Y'); c.hl(55, 56, 8, 'Y'); c.hl(55, 56, 16, 'Y')

# ---- machinery ---------------------------------------------------------------------
# casings/vessels green, shafts/screws/blading blue, fire/cores/exhaust/power yellow,
# gearboxes/generators/motors/batteries/steam generators red, steam/air ducting white.
# Bow left, screw on the right; shaft line at SH.
SH = 17

def shaft(c, x0, x1, cy=SH):
    c.hl(x0, x1, cy - 1, 'B'); c.hl(x0, x1, cy + 1, 'B')

def screw(c, x, cy=SH, r=6, style='std'):
    """propeller side-on (hub + blades), 'skew' = highly skewed blades, 'jet' = pump-jet shroud"""
    if style == 'jet':
        c.rect(x, cy - r, x + 5, cy + r, 'B'); c.vl(x + 2, cy - r + 1, cy + r - 1, 'B'); c.p(x + 6, cy, 'B'); return
    c.rect(x, cy - 2, x + 3, cy + 2, 'B'); c.p(x + 4, cy, 'B')
    for d in (-1, 1):
        y0, y1 = cy + 3 * d, cy + r * d
        if style == 'skew':
            c.line(x, y0, x + 2, y1, 'B'); c.line(x + 2, y0, x + 4, y1, 'B'); c.hl(x + 2, x + 4, y1, 'B')
        else:
            c.vl(x, y0, y1, 'B'); c.vl(x + 2, y0, y1, 'B'); c.hl(x, x + 2, y1, 'B')

def turbine(c, x0, s, x1, cy, h0, h1):          # stepped HP/LP casing with blading
    c.rect(x0, cy - h0, s, cy + h0, 'G'); c.rect(s, cy - h1, x1, cy + h1, 'G')
    for x in range(x0 + 2, s - 1, 3): c.vl(x, cy - h0 + 2, cy + h0 - 2, 'B')
    for x in range(s + 2, x1 - 1, 3): c.vl(x, cy - h1 + 2, cy + h1 - 2, 'B')

def gearbox(c, x0, x1, y0, y1, cy=SH):
    c.rect(x0, y0, x1, y1, 'R')
    r = min((x1 - x0) // 2 - 1, cy - y0 - 2, y1 - cy - 2)
    ellipse(c, (x0 + x1) // 2, cy, r, r, 'R')

def boiler(c, x0, x1, y0, y1=24):
    c.rect(x0, y0, x1, y1, 'Y')
    for x in range(x0 + 3, x1 - 1, 3): c.vl(x, y0 + 2, y1 - 2, 'Y')

def pipe(c, *pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): c.line(x0, y0, x1, y1, 'W')

def capsule(c, cx, y0, y1, r, col):
    ellipse(c, cx, y0 + r, r, r, col, 'top'); ellipse(c, cx, y1 - r, r, r, col, 'bottom')
    c.vl(cx - r, y0 + r, y1 - r, col); c.vl(cx + r, y0 + r, y1 - r, col)

def reactor(c, cx, y0, y1, r):                  # PWR vessel, core, control-rod drives
    capsule(c, cx, y0, y1, r, 'G')
    m = (y0 + y1) // 2
    c.rect(cx - r + 2, m, cx + r - 2, y1 - 3, 'Y'); c.vl(cx, m + 1, y1 - 4, 'Y')
    if y0 >= 2: c.vl(cx - 2, y0 - 2, y0 - 1, 'G'); c.vl(cx + 2, y0 - 2, y0 - 1, 'G')

def steam_gen(c, cx, y0, y1, r):                # U-tube steam generator
    capsule(c, cx, y0, y1, r, 'R')
    c.vl(cx - 1, y0 + r + 1, y1 - 3, 'R'); c.vl(cx + 1, y0 + r + 1, y1 - 3, 'R'); c.p(cx, y0 + r, 'R')

def gas_turbine(c, x0, x1, cy, r, ex_top=None):
    """bellmouth (white), compressor, combustor (yellow), power turbine, optional exhaust uptake"""
    c.vl(x0, cy - r - 2, cy + r + 2, 'W'); c.p(x0 + 1, cy - r - 1, 'W'); c.p(x0 + 1, cy + r + 1, 'W')
    xc = x0 + 2 + (x1 - x0) // 2; xb = xc + 4
    c.hl(x0 + 2, xc, cy - r, 'G'); c.hl(x0 + 2, xc, cy + r, 'G')
    for x in range(x0 + 4, xc, 3): c.vl(x, cy - r + 2, cy + r - 2, 'B')
    c.rect(xc + 1, cy - r - 1, xb, cy + r + 1, 'Y')
    c.hl(xb + 1, x1, cy - r - 1, 'G'); c.hl(xb + 1, x1, cy + r + 1, 'G'); c.vl(x1, cy - r - 1, cy + r + 1, 'G')
    for x in range(xb + 3, x1 - 1, 3): c.vl(x, cy - r + 1, cy + r - 1, 'B')
    if ex_top is not None: c.vl(x1 - 6, ex_top, cy - r - 2, 'W'); c.vl(x1 - 2, ex_top, cy - r - 2, 'W')

def emachine(c, x0, x1, cy, r):                 # generator / electric motor with windings
    c.rect(x0, cy - r, x1, cy + r, 'R')
    for x in range(x0 + 3, x1 - 1, 3): c.vl(x, cy - r + 2, cy + r - 2, 'R')

def diesel(c, x0, x1, y0, y1, n, vee=False):
    """engine block with n cylinder heads (two staggered banks if vee), exhaust manifold on top"""
    c.rect(x0, y0, x1, y1, 'G'); c.hl(x0 + 1, x1 - 1, y1 - 3, 'G')
    w = (x1 - x0 + 1) // n
    for i in range(n):
        a = x0 + i * w
        c.rect(a + 1, y0 - 3, a + w - 2, y0 - 1, 'G')
        if vee: c.rect(a + 1 + w // 2, y0 - 6, min(a + w - 2 + w // 2, x1 - 1), y0 - 4, 'G')
    top = y0 - (8 if vee else 5)
    c.hl(x0 + 1, x1 - 1, top, 'Y')

def battery(c, x0, x1, y0, y1, n):
    w = (x1 - x0 + 2) // n
    for i in range(n):
        a = x0 + i * w
        c.rect(a, y0, a + w - 2, y1, 'R'); c.vl(a + 1, y0 - 2, y0 - 1, 'Y'); c.vl(a + w - 3, y0 - 2, y0 - 1, 'Y')

def steam_header(c, xs, y, tx, ty):             # boiler outlets -> header -> turbine
    for x in xs: c.vl(x, y, y + 3, 'W')
    pipe(c, (xs[0], y), (tx, y), (tx, ty))

# capital / screen steam ---------------------------------------------------------
def EC_ww(c):   # 1935 capital ship: geared turbines, small-tube boilers
    for x0 in (1, 10): boiler(c, x0, x0 + 7, 9)
    steam_header(c, (4, 13), 5, 24, 13)
    turbine(c, 20, 27, 38, SH, 3, 5); gearbox(c, 40, 48, 9, 24)
    shaft(c, 49, 52); screw(c, 53)
def EC_0(c):    # 1940 600 psi plant (Iowa / Essex): three boilers, bigger LP turbine
    for x0 in (1, 8, 15): boiler(c, x0, x0 + 5, 9)
    steam_header(c, (4, 11, 18), 5, 26, 13)
    turbine(c, 23, 30, 40, SH, 3, 6); gearbox(c, 42, 49, 8, 24)
    shaft(c, 50, 52); screw(c, 53)
def EC_1(c):    # 1200 psi plant (Forrestal / Kitty Hawk): tall boilers, double reduction
    for x0 in (1, 11): boiler(c, x0, x0 + 8, 6)
    steam_header(c, (5, 15), 2, 25, 12)
    turbine(c, 21, 29, 40, SH, 4, 6); gearbox(c, 42, 49, 6, 24)
    shaft(c, 50, 52); screw(c, 53, r=7)
def EC_2(c):    # turbo-pressurised boilers (Kiev / Kuznetsov KVG): blowers on the boilers
    for x0 in (1, 11):
        boiler(c, x0, x0 + 8, 11); ellipse(c, x0 + 4, 6, 3, 3, 'R'); c.p(x0 + 4, 6, 'R')
    c.vl(18, 9, 10, 'W'); pipe(c, (18, 9), (26, 9), (26, 12))
    turbine(c, 22, 30, 40, SH, 4, 6); gearbox(c, 42, 49, 6, 24)
    shaft(c, 50, 52); screw(c, 53, r=7)
def EC_3(c):    # COGAG: two LM2500s into a combining gearbox, CPP
    gas_turbine(c, 2, 33, 6, 2); gas_turbine(c, 2, 33, SH, 2)
    shaft(c, 34, 36, 6); shaft(c, 34, 36)
    gearbox(c, 37, 47, 2, 24)
    shaft(c, 48, 52); screw(c, 53, r=7, style='skew')
def EC_4(c):    # integrated electric propulsion (MT30 + diesel gensets, QE class)
    gas_turbine(c, 2, 25, 5, 2); shaft(c, 26, 28, 5); emachine(c, 29, 38, 5, 4)
    c.vl(34, 10, 11, 'Y')
    diesel(c, 2, 17, 18, 24, 4); emachine(c, 19, 26, 21, 3); c.hl(27, 29, 21, 'Y')
    emachine(c, 30, 46, SH, 5)
    shaft(c, 47, 52); screw(c, 53, r=7, style='skew')

def ES_ww(c):   # 1935 destroyer: one boiler, geared turbine
    boiler(c, 2, 12, 9); steam_header(c, (7,), 5, 23, 13)
    turbine(c, 18, 25, 37, SH, 3, 5); gearbox(c, 39, 47, 10, 24)
    shaft(c, 48, 52); screw(c, 53)
def ES_0(c):    # 1945 600 psi cross-compound plant (Gearing): separate HP and LP casings
    for x0 in (1, 9): boiler(c, x0, x0 + 6, 9)
    steam_header(c, (4, 12), 5, 20, 7)
    turbine(c, 17, 23, 30, 10, 2, 2)
    pipe(c, (30, 7), (33, 7), (33, 12))
    turbine(c, 18, 25, 37, 19, 3, 5)
    gearbox(c, 40, 47, 7, 24)
    shaft(c, 48, 52); screw(c, 53)
def ES_1(c):    # 1200 psi plant (Charles F. Adams): taller boilers, bigger turbine
    for x0 in (1, 10): boiler(c, x0, x0 + 7, 6)
    steam_header(c, (4, 13), 2, 24, 12)
    turbine(c, 20, 28, 39, SH, 4, 6); gearbox(c, 41, 48, 7, 24)
    shaft(c, 49, 52); screw(c, 53)
def ES_2(c):    # LM2500 COGAG (Spruance): gas turbine, reduction gear, CPP
    gas_turbine(c, 2, 38, SH, 3, ex_top=1)
    shaft(c, 39, 40); gearbox(c, 41, 48, 8, 24)
    shaft(c, 49, 52); screw(c, 53, style='skew')
def ES_3(c):    # CODLAG: Spey gas turbine on the gearbox, diesel generators feed shaft motors
    gas_turbine(c, 2, 30, 5, 2); shaft(c, 31, 32, 5)
    gearbox(c, 33, 41, 1, 24, cy=5)
    diesel(c, 2, 17, 18, 24, 4); emachine(c, 19, 26, 21, 3)
    emachine(c, 43, 49, SH, 5); c.hl(27, 46, 25, 'Y'); c.vl(46, 23, 24, 'Y')
    shaft(c, 42, 42); shaft(c, 50, 52); screw(c, 53, style='skew')
def ES_4(c):    # WR-21 intercooled-recuperated GT + IEP (Type 45)
    c.rect(4, 1, 28, 6, 'R'); c.hl(6, 26, 3, 'R'); c.hl(6, 26, 4, 'R')
    c.vl(9, 7, 9, 'W'); c.vl(24, 7, 9, 'W')
    gas_turbine(c, 2, 30, 13, 2)
    shaft(c, 31, 32, 13); emachine(c, 33, 41, 13, 4)
    c.vl(37, 18, 20, 'Y'); c.hl(37, 43, 20, 'Y')
    emachine(c, 44, 50, SH, 6)
    shaft(c, 51, 52); screw(c, 53, r=7, style='skew')

# light screens -------------------------------------------------------------------
def EL_ww(c):   # vertical triple-expansion engine + Scotch boiler (Flower class)
    boiler(c, 1, 12, 8)
    pipe(c, (6, 7), (6, 1), (18, 1), (18, 3))
    for x0, x1, y0 in ((15, 21, 4), (23, 31, 3), (33, 43, 2)): c.rect(x0, y0, x1, 11, 'G')
    for x in (14, 22, 32, 44): c.vl(x, 12, 21, 'G')
    c.hl(13, 45, 22, 'G')
    for cx in (18, 27, 38): c.vl(cx, 12, 14, 'B'); ellipse(c, cx, SH, 2, 2, 'B')
    shaft(c, 46, 52); screw(c, 53)
def EL_0(c):    # Fairbanks-Morse 38D opposed-piston diesel (destroyer escort)
    c.rect(2, 4, 30, 24, 'G')
    c.hl(3, 29, 6, 'B'); c.hl(3, 29, 22, 'B')
    for x in range(6, 28, 4): c.vl(x, 8, 20, 'G')
    c.hl(4, 28, 1, 'Y'); c.vl(9, 2, 3, 'Y'); c.vl(23, 2, 3, 'Y')
    gearbox(c, 33, 41, 8, 24)
    shaft(c, 31, 32); shaft(c, 42, 52); screw(c, 53)
def EL_1(c):    # Napier Deltic (end-on triangle of three crankcases)
    c.line(13, 2, 2, 24, 'G'); c.line(13, 2, 24, 24, 'G'); c.hl(2, 24, 24, 'G')
    c.line(13, 10, 8, 20, 'G'); c.line(13, 10, 18, 20, 'G'); c.hl(8, 18, 20, 'G')
    for cx, cy in ((13, 6), (6, 21), (20, 21)): ellipse(c, cx, cy, 2, 2, 'B')
    c.vl(11, 0, 1, 'Y'); c.vl(15, 0, 1, 'Y')
    shaft(c, 26, 29); gearbox(c, 30, 38, 8, 24)
    shaft(c, 39, 52); screw(c, 53)
def EL_2(c):    # Rolls-Royce Olympus TM3 marine gas turbine
    gas_turbine(c, 2, 40, SH, 4, ex_top=1)
    gearbox(c, 43, 49, 8, 24); shaft(c, 41, 42)
    shaft(c, 50, 52); screw(c, 53, style='skew')
def EL_3(c):    # MTU 20V high-speed diesel (CODAD), turbochargers, CPP
    diesel(c, 2, 36, 13, 24, 5, vee=True)
    ellipse(c, 41, 6, 3, 3, 'R'); c.p(41, 6, 'R'); c.hl(37, 38, 6, 'W')
    gearbox(c, 39, 47, 11, 24)
    shaft(c, 48, 52); screw(c, 53, style='skew')
def EL_4(c):    # CODOG waterjet (Visby): gas turbine, gearbox, Kamewa waterjet
    gas_turbine(c, 2, 26, 6, 2); shaft(c, 27, 28, 6)
    gearbox(c, 29, 36, 2, 24, cy=6)
    shaft(c, 37, 43)
    c.rect(44, 11, 51, 23, 'G'); c.vl(47, 13, 21, 'B'); c.vl(49, 13, 21, 'B')
    c.line(52, 12, 54, 14, 'Y'); c.line(52, 22, 54, 20, 'Y'); c.vl(54, 15, 19, 'Y')
    c.vl(57, 12, 22, 'R'); c.p(56, 12, 'R'); c.p(56, 22, 'R')

# submarine diesel-electric / AIP ----------------------------------------------------
def SD_ww(c):   # 1935 fleet boat: diesel, generator, battery, motor
    diesel(c, 1, 16, 10, 24, 4); emachine(c, 18, 24, SH, 4)
    battery(c, 26, 34, 13, 23, 2)
    emachine(c, 36, 44, SH, 5)
    shaft(c, 45, 51); screw(c, 52, r=7)
def SD_0(c):    # 1944 Type XXI: snorkel, enlarged battery
    c.vl(3, 0, 4, 'W'); c.vl(6, 0, 4, 'W'); c.hl(2, 7, 0, 'R')
    diesel(c, 1, 16, 10, 24, 4); emachine(c, 18, 24, SH, 4)
    battery(c, 26, 40, 13, 23, 3)
    emachine(c, 42, 48, SH, 5)
    shaft(c, 49, 51); screw(c, 52, r=7)
def SD_1(c):    # 1955 diesel-electric (Tang / Whiskey): genset, big battery, slow motor
    diesel(c, 1, 12, 10, 24, 3); emachine(c, 14, 19, SH, 4)
    battery(c, 21, 39, 12, 23, 4)
    emachine(c, 41, 48, SH, 6)
    shaft(c, 49, 51); screw(c, 52, r=7)
def SD_2(c):    # 1965 (Oberon / Foxtrot): double-deck battery
    diesel(c, 1, 12, 10, 24, 3); emachine(c, 14, 19, SH, 4)
    battery(c, 21, 39, 4, 11, 4); battery(c, 21, 39, 16, 24, 4)
    emachine(c, 41, 48, SH, 6)
    shaft(c, 49, 51); screw(c, 52, r=7)
def SD_3(c):    # 1975 Kilo: quiet main motor, big skewed screw
    diesel(c, 1, 12, 10, 24, 3); emachine(c, 14, 19, SH, 4)
    battery(c, 21, 35, 12, 23, 3)
    emachine(c, 37, 48, SH, 7)
    shaft(c, 49, 51); screw(c, 52, r=7, style='skew')
def SD_4(c):    # Kockums Stirling AIP: LOX tank, Stirling engine, generator
    c.hl(4, 18, 2, 'W'); c.hl(4, 18, 8, 'W'); c.vl(2, 4, 6, 'W'); c.p(3, 3, 'W'); c.p(3, 7, 'W')
    c.vl(20, 4, 6, 'W'); c.p(19, 3, 'W'); c.p(19, 7, 'W')
    for x0 in (3, 11):
        c.rect(x0, 14, x0 + 5, 24, 'G'); c.rect(x0 + 1, 11, x0 + 4, 13, 'Y')
    c.vl(10, 9, 10, 'W')
    emachine(c, 19, 25, SH, 4)
    battery(c, 27, 35, 13, 23, 2)
    emachine(c, 37, 48, SH, 7)
    shaft(c, 49, 51); screw(c, 52, r=7, style='skew')
def SM_3(c):    # PEM fuel-cell AIP (Type 212): hydride cylinders, cell stack, Permasyn motor
    for y in (1, 5): c.hl(3, 22, y, 'W'); c.hl(3, 22, y + 2, 'W'); c.vl(2, y + 1, y + 1, 'W'); c.vl(23, y + 1, y + 1, 'W')
    c.rect(3, 12, 22, 24, 'R')
    for x in range(5, 21, 2): c.vl(x, 14, 22, 'R')
    c.vl(12, 9, 11, 'W')
    battery(c, 25, 33, 13, 23, 2)
    emachine(c, 35, 48, SH, 8)
    shaft(c, 49, 51); screw(c, 52, r=7, style='skew')
def SM_4(c):    # lithium-ion battery boat: cell modules + PM motor
    c.rect(2, 4, 33, 24, 'R')
    for y in range(6, 22, 4):
        for x in range(4, 31, 4): c.rect(x, y, x + 2, y + 2, 'R')
    c.hl(4, 31, 2, 'Y'); c.vl(17, 3, 3, 'Y')
    emachine(c, 36, 48, SH, 7)
    shaft(c, 49, 51); screw(c, 52, r=7, style='skew')

def BT_0(c):    # lead-acid cells
    for i in range(5):
        x0 = 2 + i * 11
        c.rect(x0, 8, x0 + 9, 24, 'R'); c.vl(x0 + 3, 10, 22, 'R'); c.vl(x0 + 6, 10, 22, 'R')
        c.vl(x0 + 2, 5, 7, 'Y'); c.vl(x0 + 7, 5, 7, 'Y')
    c.hl(4, 53, 4, 'Y')
def BT_1(c):    # high-capacity double-deck battery
    for y0, y1 in ((4, 12), (16, 24)):
        for i in range(7):
            x0 = 2 + i * 8
            c.rect(x0, y0, x0 + 6, y1, 'R'); c.vl(x0 + 3, y0 + 2, y1 - 2, 'R')
            c.p(x0 + 1, y0 - 1, 'Y'); c.p(x0 + 5, y0 - 1, 'Y')
    c.hl(3, 55, 1, 'Y')
def BT_2(c):    # lithium-ion modules with management electronics
    c.rect(2, 4, 44, 24, 'R')
    for y in range(6, 22, 4):
        for x in range(4, 42, 4): c.rect(x, y, x + 2, y + 2, 'R')
    c.rect(47, 8, 56, 20, 'G'); c.hl(49, 54, 11, 'Y'); c.hl(49, 54, 14, 'Y'); c.hl(49, 54, 17, 'Y')
    c.hl(45, 46, 14, 'Y')

# nuclear -------------------------------------------------------------------------
def NC_0(c):    # A2W-era twin-reactor plant (Enterprise / Long Beach)
    reactor(c, 5, 4, 24, 4); reactor(c, 14, 4, 24, 4)
    steam_gen(c, 23, 6, 24, 3)
    pipe(c, (23, 5), (23, 2), (31, 2), (31, 13))
    turbine(c, 27, 34, 42, SH, 3, 5); gearbox(c, 44, 50, 9, 24)
    shaft(c, 51, 52); screw(c, 53)
def NC_1(c):    # D2G (Bainbridge / Truxtun): single reactor, larger steam generator
    reactor(c, 7, 4, 24, 5)
    steam_gen(c, 18, 5, 24, 4)
    pipe(c, (18, 4), (18, 2), (28, 2), (28, 13))
    turbine(c, 24, 31, 40, SH, 3, 5); gearbox(c, 42, 49, 8, 24)
    shaft(c, 50, 52); screw(c, 53)
def NC_2(c):    # A4W (Nimitz): tall vessel, big steam generator, big turbine
    reactor(c, 8, 3, 25, 6)
    steam_gen(c, 21, 4, 25, 4)
    pipe(c, (21, 3), (21, 1), (31, 1), (31, 12))
    turbine(c, 27, 35, 43, SH, 4, 6); gearbox(c, 45, 51, 7, 24)
    shaft(c, 52, 52); screw(c, 53, r=7)
def NC_3(c):    # K15 compact PWR (Charles de Gaulle): short vessel, integrated SG
    reactor(c, 7, 9, 25, 5)
    steam_gen(c, 7, 0, 7, 3)
    steam_gen(c, 17, 8, 25, 3)
    pipe(c, (10, 3), (27, 3), (27, 13))
    turbine(c, 23, 30, 40, SH, 3, 5); gearbox(c, 42, 49, 9, 24)
    shaft(c, 50, 52); screw(c, 53, r=7, style='skew')
def NC_4(c):    # A1B (Ford): reactor, SG, turbine + large turbogenerator
    reactor(c, 7, 3, 25, 6)
    steam_gen(c, 19, 4, 25, 4)
    pipe(c, (19, 3), (19, 1), (29, 1), (29, 13))
    turbine(c, 25, 32, 41, SH, 3, 5)
    emachine(c, 25, 41, 5, 2); c.vl(30, 8, 9, 'Y')
    gearbox(c, 43, 49, 9, 24)
    shaft(c, 50, 52); screw(c, 53, r=7, style='skew')

def NS_0(c):    # S2W (Nautilus): reactor, steam generator, geared turbine, 5-blade screw
    reactor(c, 7, 4, 24, 4)
    steam_gen(c, 16, 6, 24, 3)
    pipe(c, (16, 5), (16, 2), (27, 2), (27, 13))
    turbine(c, 23, 30, 39, SH, 3, 5); gearbox(c, 41, 47, 10, 24)
    shaft(c, 48, 51); screw(c, 52, r=7)
def NS_1(c):    # S5W (Skipjack / Sturgeon): bigger vessel, single screw
    reactor(c, 7, 3, 25, 5)
    steam_gen(c, 18, 5, 25, 3)
    pipe(c, (18, 4), (18, 1), (28, 1), (28, 13))
    turbine(c, 24, 31, 40, SH, 3, 5); gearbox(c, 42, 48, 9, 24)
    shaft(c, 49, 51); screw(c, 52, r=7)
def NS_2(c):    # S6G (Los Angeles): skewed 7-blade screw
    reactor(c, 7, 3, 25, 5)
    steam_gen(c, 18, 4, 25, 4)
    pipe(c, (18, 3), (18, 1), (29, 1), (29, 12))
    turbine(c, 25, 32, 41, SH, 4, 6); gearbox(c, 43, 48, 8, 24)
    shaft(c, 49, 51); screw(c, 52, r=7, style='skew')
def NS_3(c):    # S6W (Seawolf): pump-jet
    reactor(c, 7, 3, 25, 5)
    steam_gen(c, 18, 4, 25, 4)
    pipe(c, (18, 3), (18, 1), (29, 1), (29, 12))
    turbine(c, 25, 32, 41, SH, 4, 6); gearbox(c, 43, 48, 8, 24)
    shaft(c, 49, 51); screw(c, 52, r=7, style='jet')
def NS_4(c):    # S9G (Virginia): high-power core, compact SG, pump-jet
    reactor(c, 8, 2, 25, 6)
    steam_gen(c, 20, 3, 25, 4)
    pipe(c, (20, 2), (20, 0), (30, 0), (30, 11))
    turbine(c, 26, 33, 42, SH, 5, 7); gearbox(c, 44, 48, 7, 24)
    shaft(c, 49, 51); screw(c, 52, r=7, style='jet')

# ======================================================================
# registry:  key, folder, file name, label, year, art, module sprites, techs
# ======================================================================
TORP = [
 ('T_ww', 'Torpedoes', 'Torpedo 1935 (Mk 15)',          'TORP',   "'35", T_ww, ['torpedo_ww', 'sub_torpedo_ww'], ['torpedo_ww']),
 ('T_0',  'Torpedoes', 'Torpedo 1945 (Mk 24 Fido)',     'TORP',   "'45", T_0,  ['torpedo_small_0', 'sub_torpedo_small_0'], ['torpedo_small_0']),
 ('T_1',  'Torpedoes', 'Torpedo 1960 (Mk 44)',          'TORP',   "'60", T_1,  ['torpedo_small_1', 'sub_torpedo_small_1'], ['torpedo_small_1']),
 ('T_2',  'Torpedoes', 'Torpedo 1975 (Mk 46)',          'TORP',   "'75", T_2,  ['torpedo_small_2', 'sub_torpedo_small_2'], ['torpedo_small_2']),
 ('T_3',  'Torpedoes', 'Torpedo 1990 (Sting Ray)',      'TORP',   "'90", T_3,  ['torpedo_small_3', 'sub_torpedo_small_3'], ['torpedo_small_3']),
 ('T_4',  'Torpedoes', 'Torpedo 2005 (MU90)',           'TORP',   "'05", T_4,  ['torpedo_small_4', 'sub_torpedo_small_4'], ['torpedo_small_4']),
 ('TL_0', 'Torpedoes', 'Heavy torpedo 1960 (Mk 37)',    'TORP-H', "'60", TL_0, ['torpedo_large_0', 'sub_torpedo_large_0'], ['torpedo_large_0']),
 ('TL_1', 'Torpedoes', 'Heavy torpedo 1975 (Mk 48)',    'TORP-H', "'75", TL_1, ['torpedo_large_1', 'sub_torpedo_large_1'], ['torpedo_large_1']),
 ('TL_2', 'Torpedoes', 'Heavy torpedo 1990 (Spearfish)','TORP-H', "'90", TL_2, ['torpedo_large_2', 'sub_torpedo_large_2'], ['torpedo_large_2']),
]
GUNS = [
 ('L_ww', 'Naval Guns', 'Light gun 1935 (4in QF Mk XVI twin)', '2x 102MM', "'35", L_ww, ['ship_armament_light_ww'], []),
 ('L_0',  'Naval Guns', 'Light gun 1940 (3in-50 Mk 22)',       '1x 76MM',  "'40", L_0,  ['ship_armament_light_0'], ['ship_armament_light_0']),
 ('L_1',  'Naval Guns', 'Light gun 1960 (AK-726 twin)',        '2x 76MM',  "'60", L_1,  ['ship_armament_light_1'], ['ship_armament_light_1']),
 ('L_2',  'Naval Guns', 'Light gun 1975 (OTO 76-62 Compact)',  '1x 76MM',  "'75", L_2,  ['ship_armament_light_2'], ['ship_armament_light_2']),
 ('L_3',  'Naval Guns', 'Light gun 1990 (OTO 76-62 SR)',       '1x 76MM',  "'90", L_3,  ['ship_armament_light_3'], ['ship_armament_light_3']),
 ('L_4',  'Naval Guns', 'Light gun 2005 (Bofors 57 Mk3)',      '1x 57MM',  "'05", L_4,  ['ship_armament_light_4', 'ship_armament_light_5', 'ship_armament_light_6'], ['ship_armament_light_4']),
 ('M_ww', 'Naval Guns', 'Medium gun 1935 (5in-38 Mk 12)',      '1x 127MM', "'35", M_ww, ['ship_armament_medium_ww'], ['ww_armaments']),
 ('M_0',  'Naval Guns', 'Medium gun 1940 (5.25in QF twin)',    '2x 133MM', "'40", M_0,  ['ship_armament_medium_0'], ['ship_armament_medium_0']),
 ('M_1',  'Naval Guns', 'Medium gun 1955 (5in-54 Mk 42)',      '1x 127MM', "'55", M_1,  ['ship_armament_medium_1'], ['ship_armament_medium_1']),
 ('M_2',  'Naval Guns', 'Medium gun 1970 (5in-54 Mk 45)',      '1x 127MM', "'70", M_2,  ['ship_armament_medium_2'], ['ship_armament_medium_2']),
 ('M_3',  'Naval Guns', 'Medium gun 1990 (AK-130 twin)',       '2x 130MM', "'90", M_3,  ['ship_armament_medium_3'], ['ship_armament_medium_3']),
 ('M_4',  'Naval Guns', 'Medium gun 2005 (OTO 127-64 LW)',     '1x 127MM', "'05", M_4,  ['ship_armament_medium_4', 'ship_armament_medium_5', 'ship_armament_medium_6'], ['ship_armament_medium_4']),
 ('H_ww', 'Naval Guns', 'Heavy gun 1935 (6in-47 Mk 16)',       '1x 152MM', "'35", H_ww, ['ship_armament_heavy_ww'], []),
 ('H_0',  'Naval Guns', 'Heavy gun 1950 (6in-47 DP Mk 16)',    '1x 152MM', "'50", H_0,  ['ship_armament_heavy_0'], ['ship_armament_heavy_0']),
 ('H_1',  'Naval Guns', 'Heavy gun 1965 (8in-55 Mk 16 auto)',  '1x 203MM', "'65", H_1,  ['ship_armament_heavy_1'], ['ship_armament_heavy_1']),
 ('H_2',  'Naval Guns', 'Heavy gun 1980 (8in-55 Mk 71)',       '1x 203MM', "'80", H_2,  ['ship_armament_heavy_2'], ['ship_armament_heavy_2']),
 ('H_3',  'Naval Guns', 'Heavy gun 1995 (155mm AGS)',          '1x 155MM', "'95", H_3,  ['ship_armament_heavy_3'], ['ship_armament_heavy_3']),
 ('S_0',  'Naval Guns', 'Super-heavy gun 1965 (16in-50 Mk 7)', '1x 406MM', "'65", S_0,  ['ship_armament_super_heavy_0'], ['ship_armament_super_heavy_0']),
 ('S_1',  'Naval Guns', 'Super-heavy gun 1980 (16in-50 Mk 7 refit)', '1x 406MM', "'80", S_1, ['ship_armament_super_heavy_1'], ['ship_armament_super_heavy_1']),
]
ASHM = [
 ('A_0',  'Anti-Ship Missiles', 'AShM 1955 (SS-N-1)',          'ASHM',   "'55", A_0,  ['ship_armament_asm_0'], ['ashm_0']),
 ('A_1',  'Anti-Ship Missiles', 'AShM 1965 (P-15 Termit)',     'ASHM',   "'65", A_1,  ['ship_armament_asm_1'], ['ashm_1']),
 ('A_2',  'Anti-Ship Missiles', 'AShM 1975 (MM38 Exocet)',     'ASHM',   "'75", A_2,  ['ship_armament_asm_2'], ['ashm_2']),
 ('A_3',  'Anti-Ship Missiles', 'AShM 1985 (Harpoon)',         'ASHM',   "'85", A_3,  ['ship_armament_asm_3'], ['ashm_3']),
 ('A_4',  'Anti-Ship Missiles', 'AShM 1995 (P-800 Oniks)',     'ASHM',   "'95", A_4,  ['ship_armament_asm_4'], ['ashm_4']),
 ('AH_0', 'Anti-Ship Missiles', 'Heavy AShM 1955 (P-35 Shaddock)', 'ASHM-H', "'55", AH_0, ['ship_armament_heavyasm_0'], []),
 ('AH_1', 'Anti-Ship Missiles', 'Heavy AShM 1965 (P-120 Malakhit)','ASHM-H', "'65", AH_1, ['ship_armament_heavyasm_1'], []),
 ('AH_2', 'Anti-Ship Missiles', 'Heavy AShM 1975 (P-500 Bazalt)',  'ASHM-H', "'75", AH_2, ['ship_armament_heavyasm_2'], []),
 ('AH_3', 'Anti-Ship Missiles', 'Heavy AShM 1985 (P-700 Granit)',  'ASHM-H', "'85", AH_3, ['ship_armament_heavyasm_3'], []),
 ('AH_4', 'Anti-Ship Missiles', 'Heavy AShM 1995 (P-270 Moskit)',  'ASHM-H', "'95", AH_4, ['ship_armament_heavyasm_4'], []),
]
RADAR = [
 ('AW_ww', 'Radar', 'Air search radar 1935 (SK)',           'AW RADAR', "'35", AW_ww, ['A2A_navalradar'],   ['detection_ww']),
 ('AW_0',  'Radar', 'Air search radar 1945 (SPS-6)',        'AW RADAR', "'45", AW_0,  ['A2A_navalradar_0'], ['radar_aa_0']),
 ('AW_1',  'Radar', 'Air search radar 1955 (SPS-43)',       'AW RADAR', "'55", AW_1,  ['A2A_navalradar_1'], ['radar_aa_1']),
 ('AW_2',  'Radar', 'Air search radar 1970 (SPS-49)',       'AW RADAR', "'70", AW_2,  ['A2A_navalradar_2'], ['radar_aa_2']),
 ('AW_3',  'Radar', 'Air search radar 1985 (SPY-1)',        'AW RADAR', "'85", AW_3,  ['A2A_navalradar_3'], ['radar_aa_3']),
 ('AW_4',  'Radar', 'Air search radar 2000 (SAMPSON)',      'AW RADAR', "'00", AW_4,  ['A2A_navalradar_4', 'A2A_navalradar_5', 'A2A_navalradar_6'], ['radar_aa_4']),
 ('FC_0',  'Radar', 'Fire control radar 1935 (Mk 37 + Mk 12)', 'FC RADAR', "'35", FC_0, ['maritime_ta_fcs_0'], []),
 ('FC_1',  'Radar', 'Fire control radar 1950 (Mk 25)',      'FC RADAR', "'50", FC_1,  ['maritime_ta_fcs_1'], ['radar_naval_0']),
 ('FC_2',  'Radar', 'Fire control radar 1960 (SPG-51)',     'FC RADAR', "'60", FC_2,  ['maritime_ta_fcs_2'], ['radar_naval_1']),
 ('FC_3',  'Radar', 'Fire control radar 1970 (SPG-60)',     'FC RADAR', "'70", FC_3,  ['maritime_ta_fcs_3'], ['radar_naval_2']),
 ('FC_4',  'Radar', 'Fire control radar 1980 (Mk 92 CAS)',  'FC RADAR', "'80", FC_4,  ['maritime_ta_fcs_4'], ['radar_naval_3']),
 ('FC_5',  'Radar', 'Fire control radar 1990 (SPQ-9B)',     'FC RADAR', "'90", FC_5,  ['maritime_ta_fcs_5'], ['radar_naval_4']),
 ('FC_6',  'Radar', 'Fire control radar 2000 (APAR)',       'FC RADAR', "'00", FC_6,  ['maritime_ta_fcs_6'], ['radar_naval_5']),
]
AIRDEF = [
 ('AG_0', 'Air Defence', 'AA gun 1935 (40mm Bofors quad)',  '4x 40MM',  "'35", AG_0, ['ship_AA_gun_1'], []),
 ('AG_1', 'Air Defence', 'AA gun 1950 (40mm Bofors L70)',   '1x 40MM',  "'50", AG_1, ['ship_AA_gun_2'], []),
 ('CW_0', 'Air Defence', 'CIWS 1970 (AK-630)',              '1x CIWS',  "'70", CW_0, ['ciws_0'], ['ship_armament_aa_2']),
 ('CW_1', 'Air Defence', 'CIWS 1985 (Phalanx)',             '1x CIWS',  "'85", CW_1, ['ciws_1'], ['ship_armament_aa_3']),
 ('CW_2', 'Air Defence', 'CIWS 2000 (Thales RapidFire)',              '1x CIWS',  "'00", CW_2, ['ciws_2'], ['ship_armament_aa_4']),
 ('SR_0', 'Air Defence', 'SR-SAM 1970 (Sea Cat)',           'SR-SAM',   "'70", SR_0, ['ship_SAM_mid_range_0'], ['light_sam_0']),
 ('SR_1', 'Air Defence', 'SR-SAM 1985 (Sea Sparrow Mk 29)', 'SR-SAM',   "'85", SR_1, ['ship_SAM_mid_range_1'], ['light_sam_1']),
 ('SR_2', 'Air Defence', 'SR-SAM 2000 (RAM Mk 49)',         'SR-SAM',   "'00", SR_2, ['ship_SAM_mid_range_2'], ['light_sam_2']),
 ('LR_0', 'Air Defence', 'LR-SAM 1955 (Terrier)',           'LR-SAM',   "'55", LR_0, ['ship_SAM_long_range_0'], ['heavy_sam_0']),
 ('LR_1', 'Air Defence', 'LR-SAM 1965 (Talos)',             'LR-SAM',   "'65", LR_1, ['ship_SAM_long_range_1'], ['heavy_sam_1']),
 ('LR_2', 'Air Defence', 'LR-SAM 1975 (SM-1MR Mk 13)',      'LR-SAM',   "'75", LR_2, ['ship_SAM_long_range_2'], ['heavy_sam_2']),
 ('LR_3', 'Air Defence', 'LR-SAM 1985 (SM-2MR Mk 41)',      'LR-SAM',   "'85", LR_3, ['ship_SAM_long_range_3'], ['heavy_sam_3']),
 ('LR_4', 'Air Defence', 'LR-SAM 1995 (Aster 30 Sylver)',   'LR-SAM',   "'95", LR_4, ['ship_SAM_long_range_4'], ['heavy_sam_4']),
]
SONAR = [
 ('SN_ww', 'Sonar', 'Sonar 1935 (QC searchlight)',      'SONAR', "'35", SN_ww, ['sonar_ww'], []),
 ('SN_0',  'Sonar', 'Sonar 1945 (QHB scanning)',        'SONAR', "'45", SN_0,  ['maritime_sonar_0'], ['maritime_sonar_0']),
 ('SN_1',  'Sonar', 'Sonar 1955 (SQS-4)',               'SONAR', "'55", SN_1,  ['maritime_sonar_1'], ['maritime_sonar_1']),
 ('SN_2',  'Sonar', 'Sonar 1970 (SQS-26 bow dome)',     'SONAR', "'70", SN_2,  ['maritime_sonar_2'], ['maritime_sonar_2']),
 ('SN_3',  'Sonar', 'Sonar 1985 (SQR-19 TACTAS)',       'SONAR', "'85", SN_3,  ['maritime_sonar_3'], ['maritime_sonar_3']),
 ('SN_4',  'Sonar', 'Sonar 2000 (CAPTAS-4 VDS)',        'SONAR', "'00", SN_4,  ['maritime_sonar_4'], ['maritime_sonar_4']),
]
ASW = [
 ('SK_0', 'ASW', 'ASW 1940 (depth charges, K-gun)',     'ASW', "'40", SK_0, ['ship_subkiller_0'], ['subkiller_0']),
 ('SK_1', 'ASW', 'ASW 1950 (Squid)',                    'ASW', "'50", SK_1, ['ship_subkiller_1'], ['subkiller_1']),
 ('SK_2', 'ASW', 'ASW 1960 (ASROC Mk 16)',              'ASW', "'60", SK_2, ['ship_subkiller_2'], ['subkiller_2']),
 ('SK_3', 'ASW', 'ASW 1970 (RBU-6000)',                 'ASW', "'70", SK_3, ['ship_subkiller_3'], ['subkiller_3']),
 ('SK_4', 'ASW', 'ASW 1980 (Mk 32 SVTT)',               'ASW', "'80", SK_4, ['ship_subkiller_4'], ['subkiller_4']),
 ('SK_5', 'ASW', 'ASW 1990 (VL-ASROC)',                 'ASW', "'90", SK_5, ['ship_subkiller_5'], ['subkiller_5']),
 ('SK_6', 'ASW', 'ASW 2000 (MILAS)',                    'ASW', "'00", SK_6, ['ship_subkiller_6'], ['subkiller_6']),
]
ECM = [
 ('CM_0', 'Countermeasures', 'Countermeasures 1945 (Foxer)',    'ECM', "'45", CM_0, ['countermeasures_0'], ['countermeasures_0']),
 ('CM_1', 'Countermeasures', 'Countermeasures 1955 (Masker)',   'ECM', "'55", CM_1, ['countermeasures_1'], ['countermeasures_1']),
 ('CM_2', 'Countermeasures', 'Countermeasures 1965 (ULQ-6)',    'ECM', "'65", CM_2, ['countermeasures_2'], ['countermeasures_2']),
 ('CM_3', 'Countermeasures', 'Countermeasures 1975 (SRBOC)',    'ECM', "'75", CM_3, ['countermeasures_3'], ['countermeasures_3']),
 ('CM_4', 'Countermeasures', 'Countermeasures 1985 (SLQ-32)',   'ECM', "'85", CM_4, ['countermeasures_4'], ['countermeasures_4']),
 ('CM_5', 'Countermeasures', 'Countermeasures 1995 (Nixie)',    'ECM', "'95", CM_5, ['countermeasures_5'], ['countermeasures_5']),
 ('CM_6', 'Countermeasures', 'Countermeasures 2005 (Nulka)',    'ECM', "'05", CM_6, ['countermeasures_6'], ['countermeasures_6']),
]
AVIATION = [
 ('HE_1', 'Aviation', 'Helicopter 1955 (S-55)',          'HELO', "'55", HE_1, ['ship_screen_aviation_1'], ['screen_aviation_1']),
 ('HE_2', 'Aviation', 'Helicopter 1970 (SH-2 Seasprite)','HELO', "'70", HE_2, ['ship_screen_aviation_2'], ['screen_aviation_2']),
 ('HE_3', 'Aviation', 'Helicopter 1985 (SH-60B)',        'HELO', "'85", HE_3, ['ship_screen_aviation_3'], ['screen_aviation_3']),
 ('HE_4', 'Aviation', 'Helicopter 2000 (Merlin)',        'HELO', "'00", HE_4, ['ship_screen_aviation_4'], ['screen_aviation_4']),
 ('DK',   'Aviation', 'Carrier deck (catapult)',         'DECK', "",    DK,   ['carrier_deck'], []),
]
LAUNCHERS = [
 ('VL_DP', 'VLS', 'Twin-arm launcher 1970 (Mk 26)',  '2x ARM', "'70", VL_DP, ['dual_purpose_arm_module_0'], ['dual_purpose_arm_0']),
 ('VL_0',  'VLS', 'VLS 1980 (Mk 41)',                'VLS',      "'80", VL_0,  ['VLS_module_0'], ['vls_0']),
 ('VL_1',  'VLS', 'VLS 2000 (Mk 57 PVLS)',           'VLS',      "'00", VL_1,  ['VLS_module_1', 'VLS_module_2'], ['vls_1']),
 ('SB_1',  'SLBM', 'SLBM tube 1960 (Polaris A1)',    'SLBM',     "'60", SB_1,  ['sub_slbm_tube_1'], []),
 ('SB_2',  'SLBM', 'SLBM tube 1970 (Poseidon C3)',   'SLBM',     "'70", SB_2,  ['sub_slbm_tube_2'], []),
 ('SB_3',  'SLBM', 'SLBM tube 1980 (Trident I C4)',  'SLBM',     "'80", SB_3,  ['sub_slbm_tube_3'], []),
 ('SB_4',  'SLBM', 'SLBM tube 2005 (Trident II D5)', 'SLBM',     "'05", SB_4,  ['sub_slbm_tube_4'], []),
]
E = 'Engines'
ENGINES = [
 ('EL_ww', E, 'Light screen engine 1935 (VTE)',          'STEAM',    "'35", EL_ww, ['screen_engine_light_ww'], []),
 ('EL_0',  E, 'Light screen engine 1940 (FM 38D diesel)','DIESEL',   "'40", EL_0,  ['screen_engine_light_0'], []),
 ('EL_1',  E, 'Light screen engine 1955 (Deltic)',       'DIESEL',   "'55", EL_1,  ['screen_engine_light_1'], []),
 ('EL_2',  E, 'Light screen engine 1970 (Olympus)',      'COGOG', "'70", EL_2,  ['screen_engine_light_2'], []),
 ('EL_3',  E, 'Light screen engine 1985 (MTU 20V)',      'DIESEL',   "'85", EL_3,  ['screen_engine_light_3'], []),
 ('EL_4',  E, 'Light screen engine 2000 (waterjet)',     'CODOG',    "'00", EL_4,  ['screen_engine_light_4'], []),
 ('ES_ww', E, 'Screen engine 1935 (geared steam)',       'STEAM',    "'35", ES_ww, ['screen_engine_ww'], []),
 ('ES_0',  E, 'Screen engine 1945 (600psi steam)',       'STEAM',    "'45", ES_0,  ['screen_engine_0'], []),
 ('ES_1',  E, 'Screen engine 1960 (1200psi steam)',      'STEAM',    "'60", ES_1,  ['screen_engine_1'], []),
 ('ES_2',  E, 'Screen engine 1975 (LM2500)',             'COGAG', "'75", ES_2,  ['screen_engine_2'], []),
 ('ES_3',  E, 'Screen engine 1990 (CODLAG)',             'CODLAG',   "'90", ES_3,  ['screen_engine_3'], []),
 ('ES_4',  E, 'Screen engine 2005 (WR-21 IEP)',          'IEP',      "'05", ES_4,  ['screen_engine_4'], []),
 ('EC_ww', E, 'Capital engine 1935 (geared steam)',      'STEAM',    "'35", EC_ww, ['capital_engine_ww'], []),
 ('EC_0',  E, 'Capital engine 1940 (600psi steam)',      'STEAM',    "'40", EC_0,  ['capital_engine_0'], []),
 ('EC_1',  E, 'Capital engine 1955 (1200psi steam)',     'STEAM',    "'55", EC_1,  ['capital_engine_1'], []),
 ('EC_2',  E, 'Capital engine 1970 (turbo-pressurised)', 'STEAM',    "'70", EC_2,  ['capital_engine_2'], []),
 ('EC_3',  E, 'Capital engine 1985 (COGAG)',             'COGAG', "'85", EC_3,  ['capital_engine_3'], []),
 ('EC_4',  E, 'Capital engine 2000 (IEP)',               'IEP',      "'00", EC_4,  ['capital_engine_4'], []),
 ('EH_0',  E, 'Supercarrier engine 1960 (1200psi steam)','STEAM',    "'60", EC_1,  ['superheavy_engine_0'], []),
 ('EH_1',  E, 'Supercarrier engine 1975 (steam)',        'STEAM',    "'75", EC_2,  ['superheavy_engine_1'], []),
 ('EH_2',  E, 'Supercarrier engine 1990 (steam)',        'STEAM',    "'90", EC_2,  ['superheavy_engine_2'], []),
 ('EH_3',  E, 'Supercarrier engine 2005 (IEP)',          'IEP',      "'05", EC_4,  ['superheavy_engine_3'], []),
 ('EH_4',  E, 'Supercarrier engine 2020 (IEP)',          'IEP',      "'20", EC_4,  ['superheavy_engine_4'], []),
 ('NC_0',  E, 'Nuclear plant 1950 (A2W)',                'NUCLEAR',  "'50", NC_0,  ['capital_nuclear_engine_0', 'superheavy_nuclear_engine_0'], []),
 ('NC_1',  E, 'Nuclear plant 1965 (D2G)',                'NUCLEAR',  "'65", NC_1,  ['capital_nuclear_engine_1', 'superheavy_nuclear_engine_1'], []),
 ('NC_2',  E, 'Nuclear plant 1980 (A4W)',                'NUCLEAR',  "'80", NC_2,  ['capital_nuclear_engine_2', 'superheavy_nuclear_engine_2'], []),
 ('NC_3',  E, 'Nuclear plant 1995 (K15)',                'NUCLEAR',  "'95", NC_3,  ['capital_nuclear_engine_3', 'superheavy_nuclear_engine_3'], []),
 ('NC_4',  E, 'Nuclear plant 2010 (A1B)',                'NUCLEAR',  "'10", NC_4,  ['capital_nuclear_engine_4', 'superheavy_nuclear_engine_4'], []),
 ('NS_0',  E, 'Sub reactor 1950 (S2W)',                  'NUCLEAR',  "'50", NS_0,  ['sub_engine_beta_0', 'sub_engine_mega_nuclear_0'], []),
 ('NS_1',  E, 'Sub reactor 1965 (S5W)',                  'NUCLEAR',  "'65", NS_1,  ['sub_engine_beta_1', 'sub_engine_mega_nuclear_1'], []),
 ('NS_2',  E, 'Sub reactor 1980 (S6G)',                  'NUCLEAR',  "'80", NS_2,  ['sub_engine_beta_2', 'sub_engine_mega_nuclear_2'], []),
 ('NS_3',  E, 'Sub reactor 1995 (S6W)',                  'NUCLEAR',  "'95", NS_3,  ['sub_engine_beta_3', 'sub_engine_mega_nuclear_3'], []),
 ('NS_4',  E, 'Sub reactor 2010 (S9G)',                  'NUCLEAR',  "'10", NS_4,  ['sub_engine_beta_4', 'sub_engine_mega_nuclear_4'], []),
 ('SD_ww', E, 'Sub engine 1935 (diesel-electric)',       'DIESEL',   "'35", SD_ww, ['sub_engine_ww'], []),
 ('SD_0',  E, 'Sub engine 1944 (snorkel)',               'DIESEL',   "'44", SD_0,  ['sub_engine_alpha_0'], []),
 ('SD_1',  E, 'Sub engine 1955 (diesel-electric)',       'DIESEL',   "'55", SD_1,  ['sub_engine_alpha_1'], []),
 ('SD_2',  E, 'Sub engine 1965 (double battery)',        'DIESEL',   "'65", SD_2,  ['sub_engine_alpha_2'], []),
 ('SD_3',  E, 'Sub engine 1975 (Kilo)',                  'DIESEL',   "'75", SD_3,  ['sub_engine_alpha_3'], []),
 ('SD_4',  E, 'Sub engine 1985 (Stirling AIP)',          'AIP',      "'85", SD_4,  ['sub_engine_alpha_4'], []),
 ('SM_0',  E, 'Large sub engine 1960 (diesel-electric)', 'DIESEL',   "'60", SD_1,  ['sub_engine_mega_0'], []),
 ('SM_1',  E, 'Large sub engine 1970 (double battery)',  'DIESEL',   "'70", SD_2,  ['sub_engine_mega_1'], []),
 ('SM_2',  E, 'Large sub engine 1980 (quiet motor)',     'DIESEL',   "'80", SD_3,  ['sub_engine_mega_2'], []),
 ('SM_3',  E, 'Large sub engine 2005 (fuel cell AIP)',   'AIP',      "'05", SM_3,  ['sub_engine_mega_3'], []),
 ('SM_4',  E, 'Large sub engine 2020 (lithium-ion)',     'LI-ION',   "'20", SM_4,  ['sub_engine_mega_4'], []),
 # tech-only (sub machinery techs)
 ('TC_0',  E, None, 'DIESEL',  "'40", SD_ww, [], ['conventional_sub_engines_0']),
 ('TC_1',  E, None, 'DIESEL',  "'55", SD_1,  [], ['conventional_sub_engines_1']),
 ('TC_2',  E, None, 'DIESEL',  "'70", SD_2,  [], ['conventional_sub_engines_2']),
 ('TC_3',  E, None, 'DIESEL',  "'85", SD_3,  [], ['conventional_sub_engines_3']),
 ('TC_4',  E, None, 'AIP',     "'00", SM_3,  [], ['conventional_sub_engines_4']),
 ('TN_0',  E, None, 'NUCLEAR', "'60", NS_0,  [], ['nuclear_sub_engines_0']),
 ('TN_1',  E, None, 'NUCLEAR', "'60", NS_1,  [], ['nuclear_sub_engines_1']),
 ('TN_2',  E, None, 'NUCLEAR', "'60", NS_2,  [], ['nuclear_sub_engines_2']),
 ('TB_0',  E, None, 'BATT',    "'60", BT_0,  [], ['sub_batteries_0']),
 ('TB_1',  E, None, 'BATT',    "'80", BT_1,  [], ['sub_batteries_1']),
 ('TB_2',  E, None, 'BATT',    "'00", BT_2,  [], ['sub_batteries_2']),
]
ICONS = TORP + GUNS + ASHM + RADAR + AIRDEF + SONAR + ASW + ECM + AVIATION + LAUNCHERS + ENGINES

# Modules that used to borrow a sprite we now redraw: keep their current art under their own name.
LEGACY = []

# Module category icons (GFX_SMI_<category>, the category list in the designer): the art of the
# category's newest design, no label. carrier_deck / A2A_navalradar are left out: a module has that same name.
CATEGORIES = {
    'countermeasures': 'CM_6', 'maritime_sonar': 'SN_4', 'maritime_ta_fcs': 'FC_6', 'ship_subkiller': 'SK_6',
    'ship_armament_light': 'L_4', 'ship_armament_medium': 'M_4', 'ship_armament_heavy': 'H_3', 'ship_armament_super_heavy': 'S_1',
    'ship_armament_asm': 'A_4', 'ship_armament_heavyasm': 'AH_4',
    'ship_AA_gun': 'AG_1', 'ciws': 'CW_2', 'ship_SAM_mid_range': 'SR_2', 'ship_SAM_long_range': 'LR_4',
    'VLS_module': 'VL_1', 'sub_slbm_tube': 'SB_4', 'ship_screen_aviation': 'HE_4',
    'ship_torpedo_small': 'T_4', 'sub_torpedo_small': 'T_4', 'ship_torpedo_large': 'TL_2', 'sub_torpedo_large': 'TL_2',
    'screen_engine_light': 'EL_4', 'screen_engine': 'ES_4', 'capital_engine': 'EC_4', 'superheavy_engine': 'EH_4',
    'capital_nuclear_engine': 'NC_4', 'superheavy_nuclear_engine': 'NC_4',
    'sub_engine_alpha': 'SD_4', 'sub_engine_beta': 'NS_4', 'sub_engine_mega': 'SM_4', 'sub_engine_mega_nuclear': 'NS_4',
}
CAT_DIR = MOD_DIR + '/Categories'

# ======================================================================
def label_at(c, x0, x1, y, left, year):
    x = x0
    for part in left.split(' '):
        x = c.text(x, y, part) + 2
    c.text(x1 - c.width(year), y, year)

def render_module(art, left, year):
    c = Canvas(76, 42); c.ox, c.oy = 8, 1; art(c); c.ox = c.oy = 0
    label_at(c, 5, 70, 31, left, year); return c.render()   # designer slot frame border sits at x=2 / x=73

def render_category(art):                                   # art centred vertically, no label
    c = Canvas(76, 42); c.ox, c.oy = 8, 8; art(c); return c.render()

def render_tech(art, left, year):
    c = Canvas(64, 64); c.ox, c.oy = 2, 12; art(c); c.ox = c.oy = 0
    label_at(c, 2, 61, 42, left, year); return c.render()

def sprite(name, path):
    return '\tspriteType = {\n\t\tname = "%s"\n\t\ttextureFile = "%s"\n\t}\n' % (name, path)

def build(sheet=None):
    os.makedirs(TECH_DIR, exist_ok=True)
    mods, techs, out = [], [], []
    for key, folder, fname, left, year, art, modules, tlist in ICONS:
        mi = render_module(art, left, year)
        if modules:
            os.makedirs(os.path.join(MOD_DIR, folder), exist_ok=True)
            mp = '%s/%s/%s.png' % (MOD_DIR, folder, fname); mi.save(mp)
        ti = render_tech(art, left, year)
        out.append((key, mi, ti))
        for m in modules: mods.append(sprite('GFX_SMI_' + m, mp))
        for t in tlist:
            tp = '%s/%s.png' % (TECH_DIR, t); ti.save(tp)
            techs.append(sprite('GFX_' + t, tp)); techs.append(sprite('GFX_' + t + '_medium', tp))
    with open(GFX_FILE, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# GENERATED by gfx/interface/equipmentdesigner/naval/Modules/_tools/naval_icons.py - edit the script, not this file\n')
        f.write('spriteTypes = {\n\n### CWIC Naval Rework Module Icons\n\n')
        f.writelines(mods)
        f.write('\n### Legacy art for modules that used to borrow a redrawn sprite\n\n')
        f.writelines(sprite(n, p) for n, p in LEGACY)
        f.write('\n### Module category icons (no label)\n\n')
        arts = {r[0]: r[5] for r in ICONS}
        os.makedirs(CAT_DIR, exist_ok=True)
        for cat, key in CATEGORIES.items():
            cp = '%s/%s.png' % (CAT_DIR, cat); ci = render_category(arts[key]); ci.save(cp)
            f.write(sprite('GFX_SMI_' + cat, cp)); out.append(('CAT_' + cat, ci, ci.crop((6, -11, 70, 53))))
        f.write('\n### CWIC Naval Rework Tech Icons\n\n')
        f.writelines(techs)
        f.write('}\n')
    if sheet:
        keys = sys.argv[sys.argv.index('--keys') + 1].split(',') if '--keys' in sys.argv else None
        contact_sheet([o for o in out if not keys or any(o[0].startswith(k) for k in keys)], sheet)
    print('icons:', len(ICONS), 'module sprites:', len(mods), 'tech sprites:', len(techs))

def contact_sheet(out, path, cols=4, sc=3):
    from PIL import Image
    cw, ch = 76 * sc + 64 * sc + 30, 64 * sc + 12
    rows = (len(out) + cols - 1) // cols
    sh = Image.new('RGBA', (cols * cw, rows * ch), (60, 60, 60, 255))
    for i, (key, mi, ti) in enumerate(out):
        x, y = (i % cols) * cw, (i // cols) * ch
        sh.alpha_composite(mi.resize((76 * sc, 42 * sc), Image.NEAREST), (x + 6, y + 6))
        sh.alpha_composite(ti.resize((64 * sc, 64 * sc), Image.NEAREST), (x + 76 * sc + 16, y + 6))
    sh.save(path)

if __name__ == '__main__':
    sheet = sys.argv[sys.argv.index('--sheet') + 1] if '--sheet' in sys.argv else None
    build(sheet)
