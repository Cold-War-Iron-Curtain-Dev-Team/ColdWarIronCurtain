"""Run with Python 3, NumPy and Pillow from any working directory."""
import csv
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / 'Cold War Iron Curtain'
REL = 'gfx/Scripted_GUI_Special/PRC/PRC_CCW_GUI/State_Map'
ART = MOD / REL
SIZE = (482, 402)


def read_map():
    names, provinces = {}, {}
    for path in sorted((MOD / 'history/states').glob('*.txt')):
        data = re.sub(r'#.*', '', path.read_text(errors='replace'))
        if not re.search(r'\b(?:owner|add_core_of)\s*=\s*PRC\b', data):
            continue
        sid = int(re.search(r'\bid\s*=\s*(\d+)', data)[1])
        names[sid] = path.stem.split('-', 1)[-1].strip()
        block = re.search(r'\bprovinces\s*=\s*\{([^}]+)', data)[1]
        for pid in map(int, block.split()):
            if pid in provinces:
                raise ValueError(f'Duplicate province {pid}')
            provinces[pid] = sid

    lut = np.zeros(1 << 24, dtype=np.uint16)
    for line in (MOD / 'map/definition.csv').read_text(errors='replace').splitlines():
        if line.split(';')[0].isdigit():
            pid, r, g, b = map(int, line.split(';')[:4])
            if pid in provinces:
                lut[(r << 16) + (g << 8) + b] = provinces[pid]
    rgb = np.asarray(Image.open(MOD / 'map/provinces.bmp'))
    ids = lut[rgb @ np.array([65536, 256, 1], dtype=np.uint32)]
    y, x = np.nonzero(ids)
    crop = np.s_[y.min():y.max()+1, x.min():x.max()+1]
    height = np.asarray(Image.open(MOD / 'map/heightmap.bmp'))[crop]
    return Image.fromarray(ids[crop]), height, names


def main():
    source, height, names = read_map()
    ART.mkdir(parents=True, exist_ok=True)
    sprites = ['spriteTypes = {']

    def save(key, image):
        image.save(ART / f'{key}.png')
        sprites.extend(['    spriteType = {', f'        name = "GFX_PRC_state_map_{key}"',
                        f'        texturefile = "{REL}/{key}.png"',
                        '        transparencecheck = yes', '    }'])

    # Supersample to preserve small coastal states and thin shared boundaries.
    scale = 4
    canvas = tuple(d * scale for d in SIZE)
    ratio = min((d - 8 * scale) / s for d, s in zip(canvas, source.size))
    size = tuple(round(s * ratio) for s in source.size)
    pos = tuple((d - s) // 2 for d, s in zip(canvas, size))
    field = Image.new(source.mode, canvas)
    field.paste(source.resize(size, Image.Resampling.NEAREST), pos)
    ids = np.asarray(field)
    land = Image.fromarray((ids != 0).astype('uint8') * 255)
    edges = np.zeros(ids.shape, bool)
    for axis in (0, 1):
        other = np.roll(ids, 1, axis)
        edges |= (ids != other) & (other != 0) & (ids != 0)
    lines = Image.fromarray(edges.astype('uint8') * 255).filter(ImageFilter.MaxFilter(3))
    rim = land.filter(ImageFilter.MaxFilter(7))
    borders = Image.new('RGBA', canvas, '#efc982')
    borders.putalpha(rim)
    borders.paste((0, 0, 0, 0), mask=land)
    borders.paste('#482121', mask=lines)

    dy, dx = np.gradient(height.astype(float))
    shade = Image.fromarray(np.clip((dx + dy) * 2, -22, 22).astype('float32'))
    relief = Image.new('F', canvas)
    relief.paste(shade.resize(size, Image.Resampling.BILINEAR), pos)
    tone = np.asarray(relief) + ((ids.astype(int) * 37) % 29 - 14)
    rgb = np.clip(tone[..., None] + [167, 59, 46], 0, 255).astype('uint8')
    base = Image.fromarray(rgb)
    base.putalpha(land)
    full = Image.alpha_composite(base, borders)
    full.resize(tuple(d * 2 for d in SIZE), Image.Resampling.LANCZOS).save(HERE / 'preview.png')
    save('base', full.resize(SIZE, Image.Resampling.LANCZOS))
    save('borders', borders.resize(SIZE, Image.Resampling.LANCZOS))

    # Anchor the 45-degree pattern to the whole map before cropping each state.
    y, x = np.ogrid[:canvas[1], :canvas[0]]
    # Offset by three pixels so even the small islands intersect a stripe.
    stripe = (x + y + 3 * scale) % (9 * scale) < 3 * scale
    striped_ids = np.where(stripe, ids, 0)

    def stripes(selection, target=SIZE, box=None):
        alpha = Image.fromarray(selection.astype('uint8') * 255)
        alpha = alpha.resize(target, Image.Resampling.BOX)
        if box:
            alpha = alpha.crop(box)
        if not alpha.getbbox():
            raise ValueError(f'No visible stripes in {box}')
        image = Image.new('RGBA', alpha.size, '#ff892e')
        image.putalpha(alpha)
        return image

    stripes(striped_ids != 0, tuple(d * 2 for d in SIZE)).save(HERE / 'preview_striped.png')
    save('striped_base', stripes(striped_ids != 0))

    with (HERE / 'states.csv').open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['id', 'name', 'sprite', 'x', 'y', 'width', 'height'])
        for sid, name in sorted(names.items()):
            mask = Image.fromarray((ids == sid).astype('uint8') * 255)
            mask = mask.resize(SIZE, Image.Resampling.BOX)
            box = mask.getbbox()
            if not box:
                raise ValueError(f'Missing state {sid}')
            mask = mask.crop(box)
            highlight = Image.new('RGBA', mask.size, '#ffcf68')
            highlight.putalpha(mask)
            save(str(sid), highlight)
            save(f'striped_{sid}', stripes(striped_ids == sid, box=box))
            writer.writerow([sid, name, f'GFX_PRC_state_map_{sid}', *box[:2], *mask.size])
    (MOD / 'interface/PRC/PRC_state_map.gfx').write_text('\n'.join(sprites + ['}', '']))


if __name__ == '__main__':
    main()
