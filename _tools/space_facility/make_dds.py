"""PNG atlases from build_space_facility.py -> DDS (DXT5 with a full mip chain, like vanilla) plus flat normal / specular.
Run: python _tools/space_facility/make_dds.py
"""
import io, os, struct
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(HERE, "..", "..", "Cold War Iron Curtain", "gfx", "models", "buildings")
NAMES = ("cwic_space_facility", "cwic_space_pad_usa", "cwic_space_pad_sov")
# flat values sampled from vanilla gfx/models/buildings/facility_normal.dds and facility_specular.dds (averages)
FLAT_NORMAL, FLAT_SPEC = (128, 128, 0, 128), (0, 27, 6, 74)


def save_dds(im, path):
    """DXT5 with mipmaps down to 1x1. The map samples small mips at normal zoom: without them the model draws untextured."""
    levels, cur = [], im
    while True:
        b = io.BytesIO(); cur.save(b, "DDS", pixel_format="DXT5"); levels.append(b.getvalue())
        if cur.size == (1, 1): break
        cur = cur.resize((max(1, cur.width // 2), max(1, cur.height // 2)), Image.LANCZOS)
    head = bytearray(levels[0][:128])
    flags = struct.unpack_from("<I", head, 8)[0] | 0x20000                 # DDSD_MIPMAPCOUNT
    struct.pack_into("<I", head, 8, flags)
    struct.pack_into("<I", head, 28, len(levels))
    struct.pack_into("<I", head, 108, 0x401008)                            # COMPLEX | MIPMAP | TEXTURE
    with open(path, "wb") as f:
        f.write(bytes(head) + b"".join(l[128:] for l in levels))


def check(path, w):
    b = open(path, "rb").read()
    mips = struct.unpack_from("<I", b, 28)[0]
    expect = 128 + sum(max(1, (w >> i) // 4) ** 2 * 16 for i in range(mips))
    assert len(b) == expect, (path, len(b), expect)


for n in NAMES:
    src = os.path.join(HERE, "out", n + "_diffuse.png")
    if not os.path.exists(src):
        print("skip (not built):", n); continue
    im = Image.open(src).convert("RGBA"); im.putalpha(255)
    save_dds(im, os.path.join(DEST, n + "_diffuse.dds")); check(os.path.join(DEST, n + "_diffuse.dds"), im.width)
    for suffix, rgba in (("_normal", FLAT_NORMAL), ("_specular", FLAT_SPEC)):
        p = os.path.join(DEST, n + suffix + ".dds")
        save_dds(Image.new("RGBA", (64, 64), rgba), p); check(p, 64)
    print("wrote", n)
