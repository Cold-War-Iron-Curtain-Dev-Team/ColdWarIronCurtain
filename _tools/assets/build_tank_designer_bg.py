import io
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GFX = ROOT / "Cold War Iron Curtain/gfx/interface/equipmentdesigner"
SRC = GFX / "ship_designer_popup_bg.dds"
DST = GFX / "tanks/cwic/cwic_tank_designer_popup_bg.dds"
X0, X1 = 528, 1072


def main():
    if not SRC.is_file():
        sys.exit(f"missing source: {SRC}")
    png = subprocess.run(["magick", str(SRC), "png:-"], check=True, capture_output=True).stdout
    S = np.array(Image.open(io.BytesIO(png)).convert("RGBA"))
    if S.shape[:2] != (553, 1092):
        sys.exit(f"unexpected source size {S.shape[1]}x{S.shape[0]}")
    o = S.copy()
    o[228:240, X0:X1] = S[300:312, X0:X1]
    o[240:258, X0:X1] = S[315:316, X0:X1]
    edge = S[336:350, X0:X1].copy()
    edge[:, 540 - X0:1062 - X0] = S[336:350, 900:901]
    o[258:272, X0:X1] = edge
    o[272:350, X0:X1] = S[360:361, X0:X1]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_png = Path(tmp) / "bg.png"
        Image.fromarray(o).save(tmp_png)
        subprocess.run(["magick", str(tmp_png), "-define", "dds:compression=dxt5",
                        "-define", "dds:mipmaps=0", str(DST)], check=True)
    print(DST)


if __name__ == "__main__":
    main()
