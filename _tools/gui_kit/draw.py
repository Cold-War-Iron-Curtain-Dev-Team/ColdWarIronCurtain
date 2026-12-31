"""Draw window art in code: a small pixel canvas that writes PNG. Standard library only.

The window generators (_tools/silicon_valley/build_screen.py, _tools/war_on_drugs/build.py) draw every texture
with this file, so a window's look is one palette and a few calls, and the art cannot drift from the layout.
Colours are (red, green, blue, alpha) tuples of 0 to 255. Coordinates are pixels from the top left corner.

The house look is that of the Geneva Conference window (_tools/geneva_gui/build_geneva_gui.py): a flat dark
shell, darker panels, light ink, grey art, and colour only where it says something. Its numbers are the
constants below; shell(), chip(), button() and stamp() draw its pieces.
"""
import struct
import zlib


def png(width, height, row):
    """A PNG from row(y) -> bytes of width RGBA pixels."""
    raw = b"".join(b"\x00" + row(y) for y in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- the house look
SHELL = (34, 34, 34, 255)           # the window
PANEL = (24, 24, 24, 255)           # a panel on it
CARD = (29, 29, 29, 255)            # a card inside a panel
TRACK = (12, 12, 12, 255)           # the empty part of a bar
CHIP = (38, 38, 38, 255)
RIM = (10, 10, 10, 255)             # the window's outer edge
SEAM = (64, 64, 64, 255)            # the thin line inside it
EDGE = (72, 72, 72, 255)            # panel edges
EDGE_LIGHT = (90, 90, 90, 255)      # chip edges
MUTE = (120, 120, 118, 255)
DIM = (170, 170, 170, 255)          # small labels, wires
INK = (214, 214, 210, 255)          # text, rules
AMBER = (201, 169, 78, 255)         # ours, selected, current
ORANGE = (201, 122, 42, 255)
RED = (168, 50, 42, 255)
RED_LIGHT = (224, 98, 79, 255)
GREEN = (120, 176, 90, 255)
BLUE = (110, 150, 190, 255)

# A 5 by 7 dot letter for words drawn into the art itself (stamps, pin names). Seven rows of five bits.
GLYPHS = {
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "P": "11110 10001 10001 11110 10000 10000 10000", "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
}


class Canvas:
    def __init__(self, width, height, fill=(0, 0, 0, 0)):
        self.width, self.height = width, height
        self.pixels = bytearray(bytes(fill) * (width * height))

    # ------------------------------------------------------------ single pixels
    def dot(self, x, y, colour):
        """One pixel, blended over what is there when the colour is not opaque."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        at = (y * self.width + x) * 4
        alpha = colour[3]
        if alpha == 255 or self.pixels[at + 3] == 0:
            self.pixels[at:at + 4] = bytes(colour)
            return
        for channel in range(3):
            self.pixels[at + channel] = (colour[channel] * alpha + self.pixels[at + channel] * (255 - alpha)) // 255
        self.pixels[at + 3] = max(self.pixels[at + 3], alpha)

    # ------------------------------------------------------------ boxes and straight lines
    def rect(self, x, y, width, height, colour):
        """A filled box. Opaque colours replace; others are blended."""
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.width, x + width), min(self.height, y + height)
        if x1 <= x0 or y1 <= y0:
            return
        if colour[3] == 255:
            run = bytes(colour) * (x1 - x0)
            for row in range(y0, y1):
                at = (row * self.width + x0) * 4
                self.pixels[at:at + len(run)] = run
        else:
            for row in range(y0, y1):
                for column in range(x0, x1):
                    self.dot(column, row, colour)

    def frame(self, x, y, width, height, colour, thick=1):
        self.rect(x, y, width, thick, colour)
        self.rect(x, y + height - thick, width, thick, colour)
        self.rect(x, y + thick, thick, height - 2 * thick, colour)
        self.rect(x + width - thick, y + thick, thick, height - 2 * thick, colour)

    def hline(self, x, y, length, colour, thick=1, dash=0):
        """A horizontal line to the right of (x, y). dash: the length of each stroke and of each gap."""
        if not dash:
            return self.rect(x, y, length, thick, colour)
        for start in range(0, length, 2 * dash):
            self.rect(x + start, y, min(dash, length - start), thick, colour)

    def vline(self, x, y, length, colour, thick=1, dash=0):
        if not dash:
            return self.rect(x, y, thick, length, colour)
        for start in range(0, length, 2 * dash):
            self.rect(x, y + start, thick, min(dash, length - start), colour)

    def line(self, x0, y0, x1, y1, colour):
        """Any line, one pixel wide."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        error = dx + dy
        while True:
            self.dot(x0, y0, colour)
            if (x0, y0) == (x1, y1):
                return
            twice = 2 * error
            if twice >= dy:
                error += dy
                x0 += sx
            if twice <= dx:
                error += dx
                y0 += sy

    # ------------------------------------------------------------ drafting marks
    def grid(self, x, y, width, height, step, colour, every=0, heavy=None):
        """Grid lines every `step` pixels inside a box; each `every`-th line in the `heavy` colour."""
        for index, column in enumerate(range(x, x + width, step)):
            self.vline(column, y, height, heavy if every and heavy and index % every == 0 else colour)
        for index, row in enumerate(range(y, y + height, step)):
            self.hline(x, row, width, heavy if every and heavy and index % every == 0 else colour)

    def corners(self, x, y, width, height, colour, size=8, thick=2):
        """Corner marks of a box: an L at each corner."""
        for cx, sx in ((x, 1), (x + width - thick, -1)):
            for cy, sy in ((y, 1), (y + height - thick, -1)):
                self.rect(cx if sx > 0 else cx - size + thick, cy, size, thick, colour)
                self.rect(cx, cy if sy > 0 else cy - size + thick, thick, size, colour)

    def hatch(self, x, y, width, height, colour, step=6):
        """Diagonal strokes across a box."""
        for row in range(height):
            for column in range(width):
                if (column + row) % step == 0:
                    self.dot(x + column, y + row, colour)

    def disc(self, cx, cy, radius, colour):
        for row in range(-radius, radius + 1):
            for column in range(-radius, radius + 1):
                if column * column + row * row <= radius * radius + radius // 2:
                    self.dot(cx + column, cy + row, colour)

    def ring(self, cx, cy, radius, colour, thick=1):
        outer, inner = radius * radius + radius // 2, (radius - thick) * (radius - thick) + (radius - thick) // 2
        for row in range(-radius, radius + 1):
            for column in range(-radius, radius + 1):
                if inner < column * column + row * row <= outer:
                    self.dot(cx + column, cy + row, colour)

    def arrow(self, x, y, colour, size=4, way="right"):
        """A filled arrowhead whose point is at (x, y)."""
        for step in range(size + 1):
            for across in range(-step, step + 1):
                if way == "right":
                    self.dot(x - step, y + across, colour)
                elif way == "left":
                    self.dot(x + step, y + across, colour)
                elif way == "down":
                    self.dot(x + across, y - step, colour)
                else:
                    self.dot(x + across, y + step, colour)

    def letters(self, x, y, text, colour, scale=1):
        """Dot letters from GLYPHS, six pixels apart at scale 1. Characters without a glyph leave a gap."""
        for index, character in enumerate(text):
            rows = GLYPHS.get(character.upper())
            if not rows:
                continue
            for row, bits in enumerate(rows.split()):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(x + (index * 6 + column) * scale, y + row * scale, scale, scale, colour)

    def shade(self, x, y, width, height, top, bottom):
        """A box filled from one colour at the top to another at the bottom."""
        for row in range(height):
            mix = row / max(1, height - 1)
            self.rect(x, y + row, width, 1, tuple(round(top[c] + (bottom[c] - top[c]) * mix) for c in range(4)))

    def cross(self, x, y, size, colour, thick=2):
        """An X in a square of `size` whose corner is at (x, y)."""
        for step in range(size):
            for across in range(thick):
                self.dot(x + step + across, y + step, colour)
                self.dot(x + size - 1 - step + across, y + step, colour)

    def paste(self, other, x, y):
        """Another canvas laid over this one."""
        for row in range(other.height):
            for column in range(other.width):
                at = (row * other.width + column) * 4
                if other.pixels[at + 3]:
                    self.dot(x + column, y + row, tuple(other.pixels[at:at + 4]))

    # ------------------------------------------------------------ output
    def png(self):
        span = self.width * 4
        return png(self.width, self.height, lambda y: bytes(self.pixels[y * span:(y + 1) * span]))


def strip(frames):
    """Canvases of one size side by side: the frames of a sprite with noOfFrames."""
    width, height = frames[0].width, frames[0].height
    sheet = Canvas(width * len(frames), height)
    for index, frame in enumerate(frames):
        assert (frame.width, frame.height) == (width, height)
        sheet.paste(frame, index * width, 0)
    return sheet


# ---------------------------------------------------------------- pieces of the house look
def shell(width, height, header):
    """The window: a flat field, a dark rim, a thin seam inside it and a line under the header."""
    art = Canvas(width, height, SHELL)
    art.frame(0, 0, width, height, RIM, 2)
    art.frame(2, 2, width - 4, height - 4, SEAM)
    art.rect(14, header, width - 28, 2, (18, 18, 18, 255))
    return art


def chip(width, height, colour=None, lit=False):
    """A small box for a choice or a state. colour: its edge and a block on the left. lit: the selected one."""
    art = Canvas(width, height, CHIP)
    art.frame(0, 0, width, height, colour or EDGE_LIGHT)
    if colour:
        art.rect(0, 0, 5, height, colour)
    if lit:
        art.rect(1, 1, width - 2, height - 2, (96, 76, 30, 255))
        art.frame(0, 0, width, height, AMBER, 2)
        art.rect(width - 9, 3, 6, 6, AMBER)
    return art


def button(width, height, accent=MUTE):
    """A button: its accent colour, dark at the top and darker at the bottom, edged in the accent."""
    art = Canvas(width, height)
    art.shade(0, 0, width, height, tuple(int(v * 0.42) for v in accent[:3]) + (255,), tuple(int(v * 0.2) for v in accent[:3]) + (255,))
    art.frame(0, 0, width, height, accent)
    return art


def noise(seed):
    """The same run of numbers from 0 to 255 on every machine, so that rebuilt art is byte for byte the same."""
    state = (seed * 2654435761 + 1) & 0xFFFFFFFF or 1
    while True:
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        yield state & 0xFF


def stamp(text, width, height, colour, degrees=0, double=False, scale=2):
    """A rubber stamp: a frame and a word in one ink, worn in places, turned a little when `degrees` is given.

    The word is set in the dot letters of GLYPHS, drawn twice a pixel apart so that it reads as heavy type."""
    pad = 16 if degrees else 0
    full_w, full_h = width + 2 * pad, height + 2 * pad
    mask = [0] * (full_w * full_h)

    def box(x, y, w, h, value):
        for row in range(y, y + h):
            for column in range(x, x + w):
                mask[row * full_w + column] = value

    def outline(x, y, w, h, thick, value):
        box(x, y, w, thick, value)
        box(x, y + h - thick, w, thick, value)
        box(x, y, thick, h, value)
        box(x + w - thick, y, thick, h, value)

    outline(pad, pad, width, height, 2, 230)
    if double:
        outline(pad + 4, pad + 4, width - 8, height - 8, 1, 200)
    span = len(text) * 6 * scale - scale
    left, top = pad + (width - span) // 2, pad + (height - 7 * scale) // 2
    for index, character in enumerate(text):
        rows = GLYPHS.get(character.upper())
        for row, bits in enumerate(rows.split() if rows else ()):
            for column, bit in enumerate(bits):
                if bit == "1":
                    box(left + (index * 6 + column) * scale, top + row * scale, scale + 1, scale, 235)
    if degrees:
        import math
        cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        cx, cy, turned = (full_w - 1) / 2, (full_h - 1) / 2, [0] * (full_w * full_h)
        for row in range(full_h):
            for column in range(full_w):
                sx = cx + (column - cx) * cos - (row - cy) * sin
                sy = cy + (column - cx) * sin + (row - cy) * cos
                x0, y0 = int(sx // 1), int(sy // 1)
                if 0 <= x0 < full_w - 1 and 0 <= y0 < full_h - 1:
                    fx, fy, at = sx - x0, sy - y0, y0 * full_w + x0
                    turned[row * full_w + column] = int(
                        mask[at] * (1 - fx) * (1 - fy) + mask[at + 1] * fx * (1 - fy)
                        + mask[at + full_w] * (1 - fx) * fy + mask[at + full_w + 1] * fx * fy)
        mask = turned
    wear = noise(sum((index + 1) * ord(character) for index, character in enumerate(text)))
    art = Canvas(full_w, full_h)
    for at, value in enumerate(mask):
        worn = next(wear) <= 50
        if value:
            art.pixels[at * 4:at * 4 + 4] = bytes(colour[:3]) + bytes([value * 110 // 255 if worn else value])
    return art
