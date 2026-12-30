"""Draw window art in code: a small pixel canvas that writes PNG. Standard library only.

The window generators (_tools/silicon_valley/build_screen.py, _tools/war_on_drugs/build.py) draw every texture
with this file, so a window's look is one palette and a few calls, and the art cannot drift from the layout.
Colours are (red, green, blue, alpha) tuples of 0 to 255. Coordinates are pixels from the top left corner.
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


# A 5 by 7 dot letter for marks drawn into the art itself (zone letters, pin names). Seven rows of five bits.
GLYPHS = {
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
