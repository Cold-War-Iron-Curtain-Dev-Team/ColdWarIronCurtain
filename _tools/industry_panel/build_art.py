#!/usr/bin/env python3
"""Draw the Industry panel textures (gfx/interface/industry). Needs chromium and magick."""
import base64, os, re, subprocess, sys, tempfile
from pathlib import Path

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
GAME = Path(os.environ.get("HOI4", Path.home() / ".local/share/Steam/steamapps/common/Hearts of Iron IV"))
OUT = MOD / "gfx/interface/industry"
W, H = 400, 610
CX, TOP, SIDE = 200, 98, 290          # triangle; common/scripted_effects/IC_Industrial_Capacity.txt places the dots with these
HT = round(SIDE * .866)
TRI = f"M{CX} {TOP}L{CX-SIDE/2} {TOP+HT}L{CX+SIDE/2} {TOP+HT}Z"
RED, BLUE, GOLD, YELLOW = "#e0645a", "#6f9be8", "#d9b45a", "#ffbd00"


def rect(x, y, w, h, fill, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'


def line(a, b, c, d, col, w=1, extra=""):
    return f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="{col}" stroke-width="{w}" {extra}/>'


def icon(path, frame, frames, x, y, w, h, tint):
    src = next(p for p in (MOD / path, GAME / path) if p.exists())
    fw = int(subprocess.check_output(["magick", f"{src}[0]", "-format", "%w", "info:"])) // frames
    png = subprocess.check_output(["magick", f"{src}[0]", "-crop", f"{fw}x+{fw*(frame-1)}+0", "+repage", "png:-"])
    return (f'<image href="data:image/png;base64,{base64.b64encode(png).decode()}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="none" style="filter:{tint}"/>')


def draw(name, w, h, body):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "a.html"
        page.write_text(f'<style>body{{margin:0}}svg{{display:block}}</style><svg width="{w}" height="{h}">{body}</svg>')
        subprocess.run(["chromium", "--headless=new", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={max(w, 500)},{h}", f"--screenshot={tmp}/a.png", page.as_uri()], check=True, capture_output=True)
        subprocess.run(["magick", f"{tmp}/a.png", "-crop", f"{w}x{h}+0+0", "+repage", "-strip", f"PNG32:{OUT/name}.png"], check=True)


def frame(boxes, hole=""):
    shape = f"M0 0H{W}V{H}H0Z"
    body = f'<path d="{shape}{hole}" fill="#111315" fill-rule="evenodd"/>' + rect(3.5, 3.5, W-7, H-7, "none", "#3c4642")
    body += rect(6.5, 6.5, W-13, 39, "#1a1f1d", "#2c3431")
    for y, h, col in boxes:
        body += rect(12.5, y+.5, W-25, h-1, "#0b0c0e", "#3c4642") + (rect(12, y, 4, h, col) if col else "")
    return body


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    corners = ((CX, TOP, "d8453a"), (CX-SIDE/2, TOP+HT, "d9a83e"), (CX+SIDE/2, TOP+HT, "3f7be0"))
    body = f'<g transform="translate({SIDE//2-CX} {-TOP})">' + rect(0, TOP, W, HT, "#0b0c0e")
    for i, (x, y, col) in enumerate(corners):
        body += (f'<radialGradient id="g{i}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{SIDE*.8}"><stop offset="0" stop-color="#{col}" '
                 f'stop-opacity=".95"/><stop offset="1" stop-color="#{col}" stop-opacity="0"/></radialGradient>' + rect(0, TOP, W, HT, f"url(#g{i})"))
    for i in range(1, 10):
        q = i / 10
        y = TOP + HT*q
        body += line(CX-SIDE/2*q, y, CX+SIDE/2*q, y, "#fff", .7, 'opacity=".18"')
        x = CX-SIDE/2+SIDE*q
        body += line(x, TOP+HT, x+SIDE/2*(1-q), TOP+HT*q, "#fff", .7, 'opacity=".18"')
        body += line(x, TOP+HT, x-SIDE/2*q, TOP+HT*(1-q), "#fff", .7, 'opacity=".18"')
    draw("triangle", SIDE, HT, body + "</g>")

    slab = f"M4 0L{SIDE/2+4} {HT}H{SIDE*1.5+8}V0Z"
    body = f'<clipPath id="k"><path d="{slab}"/></clipPath><path d="{slab}" fill="#07080a" opacity=".52"/><g clip-path="url(#k)">'
    body += "".join(line(i*12, 0, i*12-SIDE*.5, HT, RED, .8, 'opacity=".32"') for i in range(60)) + "</g>"
    body += line(4, 0, SIDE/2+4, HT, "#000", 6, 'opacity=".55"') + line(4, 0, SIDE/2+4, HT, YELLOW, 2.6)
    draw("line", int(SIDE*1.5+8), HT, body)

    strip = "gfx/interface/buildings/building_icon_strip.dds"
    body = frame([(392, 48, RED), (444, 48, BLUE), (496, 48, GOLD), (548, 50, "")], TRI)
    body += f'<path d="{TRI}" fill="none" stroke="#a29f92" stroke-width="1.8"/>'
    body += icon(strip, 9, 35, 178, 52, 44, 44, "hue-rotate(205deg) saturate(1.6) brightness(1.05)")
    body += icon(strip, 8, 35, 346, 306, 44, 44, "none")
    goods = next(m for m in re.finditer(r'"GFX_consumer_goods_icon"\s*texturefile\s*=\s*"([^"]+)"', "".join(
        p.read_text(errors="ignore") for r in (GAME, MOD) for p in sorted((r/"interface").glob("country*.gfx"))), re.I))[1]
    body += icon(goods.replace("//", "/"), 1, 1, 10, 312, 42, 34, "hue-rotate(255deg) saturate(1.5) brightness(1.1)")
    draw("panel", W, H, body)
    draw("details", W, H, frame([(52, 304, ""), (362, 236, "")]))
    draw("works", W, H, frame([(52, 100, GOLD), (158, 46, "")] + [(212+55*i, 50, "") for i in range(4)] + [(434, 52, BLUE), (490, 52, BLUE), (546, 52, "")])
         + rect(27.5, 104.5, 345, 11, "#000", "#3c4642"))
    draw("bar", 344, 10, rect(0, 0, 344, 10, GOLD))
    draw("now", 22, 22, '<circle cx="11" cy="11" r="8" fill="#fff" stroke="#111" stroke-width="2.4"/>')
    draw("target", 26, 26, '<circle cx="13" cy="13" r="10" fill="none" stroke="#111" stroke-width="5"/>'
         '<circle cx="13" cy="13" r="10" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="13" cy="13" r="4" fill="#fff" stroke="#111"/>')
    draw("past", 8, 8, '<circle cx="4" cy="4" r="2.9" fill="#fff" stroke="#111" opacity=".85"/>')
    draw("button_on", 86, 24, rect(1, 1, 84, 22, "none", YELLOW))


if __name__ == "__main__":
    sys.exit(main())
