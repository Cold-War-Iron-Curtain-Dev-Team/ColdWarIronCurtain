"""Tech-tree tab bar art in the CWIC top bar style.

Builds the parts that are not icons, so an artist only has to add glyphs:
  cwic_tab_panel_<group>.dds  group panel sized to its tiles, top bar colour (an icon: not clickable)
  cwic_tab_group_<group>.dds  group header tile: emblem on the bare panel, not a slot (not clickable)
  cwic_tab_<name>.dds         blank tab per folder, 2 frames of TAB_W x TAB_H:
                              frame 1 = selected (teal hover fill, like the top bar buttons)
                              frame 2 = idle (plain recessed slot)
  template/                   the blank tab, and a 4x copy with the icon safe area marked

Icons go on top of both frames (mint line art, see gfx/interface/topbar/toolbar/*.dds).
Tabs listed in ICONS reuse line icons that already exist in the mod; the rest stay blank.
Running this again overwrites cwic_tab_*.dds, so once hand-made icons are in, take those
tabs out of TABS.

Run from the repo root: python _tools/techtree_tabs/make_tab_group_art.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "Cold War Iron Curtain/gfx/interface/techtree"
TAB_W, TAB_H = 73, 49
SS = 4

# top bar colour (gfx/interface/topbar/background.dds)
BAR = (24, 28, 24)

GROUPS = {"army": 5, "navy": 2, "air": 3, "civilian": 2, "special": 2}  # group -> tabs after the header
STEP, PAD = 76, 5  # keep in step with the folder_tabs layout in countrytechtreeview.gui

TABS = ["infantry", "support", "artillery", "armour", "armour_modules", "naval", "naval_modules",
        "light_air", "heavy_air", "helicopter", "industry", "electronics", "rocket", "wmd"]


TOPBAR = HERE.parents[1] / "Cold War Iron Curtain/gfx/interface/topbar"
SLOT_BOX = (101, 31, 160, 80)   # one button slot in topbar/background.dds, incl. its shadow
SLOT_EDGE = 12                  # 9-slice border: bevel and corners stay pixel-exact
WELL_INSET = (6, 5, 6, 6)       # left, top, right, bottom: inside the bevel, in the tab


def topbar_slot():
    """The real top bar slot, stretched to the tab size through its flat middle."""
    src = Image.open(TOPBAR / "background.dds").convert("RGBA").crop(SLOT_BOX)
    sw, sh = src.size
    e = SLOT_EDGE
    out = Image.new("RGBA", (TAB_W, TAB_H))
    xs = [(0, e, 0, e), (e, sw - e, e, TAB_W - e), (sw - e, sw, TAB_W - e, TAB_W)]
    ys = [(0, e, 0, e), (e, sh - e, e, TAB_H - e), (sh - e, sh, TAB_H - e, TAB_H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            out.paste(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.BILINEAR), (dx0, dy0))
    return out


def hover_fill(w, h):
    """The teal hover fill of the top bar buttons (science_button frame 2, fill area x 6-49,
    y 3-37) without the icon: the icon only adds opacity, so per row the least opaque pixels
    are clean fill."""
    a = np.asarray(Image.open(TOPBAR / "toolbar/science_button.dds").convert("RGBA")).astype(float)
    f = a[3:38, a.shape[1] // 2 + 6:a.shape[1] // 2 + 50]
    low = [r[r[:, 3] <= np.percentile(r[:, 3], 25)] for r in f]
    alpha = np.array([np.median(l[:, 3]) for l in low])
    y = np.arange(len(alpha))
    ok = np.ones(len(alpha), bool)
    for _ in range(3):  # fit the linear ramp, dropping rows where the icon spans the full width
        k, c = np.polyfit(y[ok], alpha[ok], 1)
        ok = np.abs(alpha - (k * y + c)) < 8
    rgb = np.median(np.concatenate([l[:, :3] for l, g in zip(low, ok) if g]), axis=0)
    col = np.zeros((len(alpha), 4, 4))
    col[..., :3] = rgb
    col[..., 3] = np.clip(k * y + c, 0, 255)[:, None]
    col = col.astype("uint8")
    return Image.fromarray(col, "RGBA").resize((w, h), Image.BILINEAR)


SCANLINE_DIM = 0.2  # odd rows of the selected fill keep this much of their alpha


def slot(selected, colour=None):
    im = topbar_slot()
    l, t, r, b = WELL_INSET
    box = (l, t, TAB_W - r, TAB_H - b)
    w, h = box[2] - box[0], box[3] - box[1]
    if selected:
        fill = hover_fill(w, h)
        # the selected tab marks which tree is open: a bit stronger than the top bar's hover,
        # in the group colour, as scanlines
        a = np.minimum(255, np.asarray(fill.getchannel("A")).astype(float) * 1.2)
        a[1::2] *= SCANLINE_DIM
        rgb = np.broadcast_to(np.array(colour or (66, 138, 115), float), (h, w, 3))
        fill = Image.fromarray(np.dstack([rgb, a]).astype("uint8"), "RGBA")
    else:
        return im
    well = im.crop(box)
    well.alpha_composite(fill)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=2, fill=255)
    im.paste(well, box[:2], mask)
    return im


GFX = HERE.parents[1] / "Cold War Iron Curtain/gfx/interface"
# icon colour per group: the peak colours the mod's own line icons already use
# (building strip green/blue/yellow/purple, diplomacy request red)
GROUP_COLOUR = {
    "army": (140, 255, 198),
    "navy": (140, 182, 255),
    "air": (255, 138, 140),
    "civilian": (198, 166, 33),
    "special": (189, 164, 255),
}
TAB_GROUP = {
    "infantry": "army", "support": "army", "artillery": "army", "armour": "army", "armour_modules": "army",
    "naval": "navy", "naval_modules": "navy",
    "light_air": "air", "heavy_air": "air", "helicopter": "air",
    "industry": "civilian", "electronics": "civilian",
    "rocket": "special", "wmd": "special",
}

# icons already in the mod in the top bar line style: (file, frame, frame count, crop inside the frame)
ICONS = {
    "infantry": ("endgame_army_button.dds", 0, 1, None),
    "support": ("endgame_manpower_button.dds", 0, 1, None),
    "artillery": ("buildings/building_icon_strip.dds", 12, 35, None),      # anti-air gun
    "armour": ("alerts/global_diplorequest_icons.dds", 8, 19, (0, 20, 47, 42)),  # the tank half
    "armour_modules": ("equipmentdesigner/tanks/Modules/Tank Guns/Heavy tank gun 1944.dds", 0, 1, (0, 0, 56, 29)),
    "naval": ("endgame_navy_button.dds", 0, 1, None),
    "naval_modules": ("buildings/building_icon_strip.dds", 13, 35, None),   # radar
    "light_air": ("endgame_air_button.dds", 0, 1, None),
    "heavy_air": ("buildings/building_icon_strip.dds", 11, 35, None),       # air base
    "industry": ("endgame_industry_button.dds", 0, 1, None),
    "electronics": ("topbar/toolbar/science_button.dds", 0, 2, None),
    "rocket": ("buildings/building_icon_strip.dds", 14, 35, None),          # rocket site
    "wmd": ("buildings/building_icon_strip.dds", 6, 35, None),              # radiation symbol
    "helicopter": ("equipmentdesigner/naval/Modules/Aviation/Helicopter 1985 (SH-60B).dds", 0, 1, (0, 0, 76, 29)),
}
# group header emblems, each different from every tab icon
HEADER_ICONS = {
    "army": ("factions/faction_tabs_icon_armed_forces.dds", 0, 2, None),
    "navy": ("buildings/building_icon_strip.dds", 21, 35, None),            # ship on water
    "air": ("alerts/global_diplorequest_icons.dds", 0, 19, None),            # eagle
    "civilian": ("topbar/toolbar/production_button.dds", 0, 2, None),
    "special": ("deploy_raids_icon.dds", 0, 1, None),
}
ICON_FIT = (54, 30)       # every icon's solid lines are scaled to fit this box, so all read the same size
ICON_SCALE = (0.6, 1.5)   # but never shrunk or enlarged past this
TAME_GLOW = {"factions/faction_tabs_icon_armed_forces.dds"}  # source with a much heavier glow than the rest
IDLE_BRIGHTNESS = 0.75    # idle tabs' icons are dimmer than the selected tab's


def existing_icon(colour, file, frame, frames, crop):
    """Cut a line icon off its own background and recolour it to its group colour.
    Icons on a slot keep only coloured pixels (grey bevels and dark wells have no colour);
    icons with a transparent background (equipment designer) keep their own alpha.
    The crop box also drops the designer icons' text labels."""
    im = Image.open(GFX / file).convert("RGBA")
    w = im.size[0] // frames
    im = im.crop((frame * w, 0, (frame + 1) * w, im.size[1]))
    if crop:
        im = im.crop(crop)
    a = np.asarray(im).astype(float)
    m = 3 if not crop else 0  # skip the source slot's own border
    if m:
        a[:m], a[-m:], a[:, :m], a[:, -m:] = 0, 0, 0, 0
    if file.startswith("equipmentdesigner/"):  # drawn on transparency, no slot behind
        alpha = a[..., 3] / 255
    else:
        chroma = a[..., :3].max(2) - a[..., :3].min(2)
        alpha = np.clip((chroma - 18) / 90, 0, 1) * (a[..., 3] / 255)
    bright = np.clip(a[..., :3].max(2) / 255, 0, 1)
    if file in TAME_GLOW:  # keep the lines, drop most of the halo (dim pixels)
        rel = bright / max(bright.max(), 1e-3)
        alpha = alpha * np.clip((rel - 0.45) / 0.3, 0, 1)
    out = np.zeros(a.shape)
    out[..., :3] = np.array(colour) * bright[..., None] / max(bright[alpha > 0.5].max(initial=1e-3), 1e-3)
    out[..., 3] = alpha * 255
    icon = Image.fromarray(np.clip(out, 0, 255).astype("uint8"), "RGBA")
    icon = icon.crop(icon.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox())
    core = icon.getchannel("A").point(lambda v: 255 if v > 110 else 0).getbbox()  # lines without the glow
    cw, ch = core[2] - core[0], core[3] - core[1]
    k = min(ICON_FIT[0] / cw, ICON_FIT[1] / ch)
    k = max(ICON_SCALE[0], min(ICON_SCALE[1], k))
    if abs(k - 1) > 0.03:
        icon = icon.resize((round(icon.size[0] * k), round(icon.size[1] * k)), Image.LANCZOS)
    return icon


def dimmed(icon, k):
    r, g, b, a = icon.split()
    return Image.merge("RGBA", [c.point(lambda v: int(v * k)) for c in (r, g, b)] + [a])


def tab(icon=None, colour=None):
    out = Image.new("RGBA", (TAB_W * 2, TAB_H), (0, 0, 0, 0))
    for f, sel in ((0, True), (1, False)):
        fr = slot(sel, colour=colour)
        if icon:
            ic = icon if sel else dimmed(icon, IDLE_BRIGHTNESS)
            fr.alpha_composite(ic, ((TAB_W - ic.size[0]) // 2, (TAB_H - ic.size[1]) // 2))
        out.paste(fr, (f * TAB_W, 0))
    return out


def header(colour, icon):
    """Group label, not a button: no slot or bevel, so it can't be taken for a tab.
    The emblem sits on the bare panel between a group-colour bar and a divider."""
    im = Image.new("RGBA", (TAB_W, TAB_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x, a in ((0, 255), (1, 255), (2, 110)):  # accent bar, soft inner edge like the icon glow
        d.line((x, 4, x, TAB_H - 5), fill=colour + (a,))
    d.line((TAB_W - 1, 8, TAB_W - 1, TAB_H - 9), fill=(70, 78, 70, 255))  # divider before the tabs
    im.alpha_composite(icon, ((TAB_W + 3 - icon.size[0]) // 2, (TAB_H - icon.size[1]) // 2))
    return im


def panel(tiles):
    w, h = tiles * STEP - (STEP - TAB_W) + 2 * PAD, TAB_H + 2 * PAD
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=4 * SS, fill=(8, 12, 8, 255))
    d.rounded_rectangle((SS, SS, w * SS - 1 - SS, h * SS - 1 - SS), radius=3 * SS, fill=BAR + (255,))
    return im.resize((w, h), Image.LANCZOS)


def template(img):
    big = img.resize((TAB_W * 2 * 4, TAB_H * 4), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for f in (0, 1):  # icon safe area: 8 px in from the tab edge
        x0 = f * TAB_W * 4
        d.rectangle((x0 + 8 * 4, 8 * 4, x0 + (TAB_W - 8) * 4 - 1, (TAB_H - 8) * 4 - 1), outline=(255, 0, 255, 255), width=2)
    return big


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for g, n in GROUPS.items():
        panel(n + 1).save(OUT / f"cwic_tab_panel_{g}.dds")
        header(GROUP_COLOUR[g], existing_icon(GROUP_COLOUR[g], *HEADER_ICONS[g])).save(OUT / f"cwic_tab_group_{g}.dds")
    img = tab()
    for name in TABS:
        (tab(existing_icon(GROUP_COLOUR[TAB_GROUP[name]], *ICONS[name]), GROUP_COLOUR[TAB_GROUP[name]]) if name in ICONS else img).save(OUT / f"cwic_tab_{name}.dds")
    (HERE / "template").mkdir(exist_ok=True)
    img.save(HERE / "template" / "cwic_tab_blank.png")
    template(img).save(HERE / "template" / "cwic_tab_template_4x.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
