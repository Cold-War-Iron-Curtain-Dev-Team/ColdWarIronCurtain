"""Regression checks for canals and enclosed water on the CWIC map."""
from pathlib import Path
import unittest

import numpy as np
from PIL import Image

from mapfix import crossing_links, enclosed_seas

MAP = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain/map"


class CanalTests(unittest.TestCase):
    def test_only_passable_links_to_sea_preserve_enclosed_water(self):
        kinds = {1: "sea", 2: "sea", 3: "sea", 4: "land", 5: "sea", 6: "sea"}
        borders = {1: {4: 8}, 2: {6: 1}, 5: {4: 1}, 6: {2: 1}}
        links = crossing_links(["2;1;sea;4", "3;2;impassable;-1", "5;4;sea;-1"])
        self.assertEqual(enclosed_seas(kinds, borders, links), {3, 5})

    def test_ladoga_coast_has_valid_naval_positions(self):
        # A corner-only contact makes the engine request a port where none fits.
        rows = (MAP / "definition.csv").read_text(encoding="latin-1").splitlines()
        colours = {tuple(map(int, r[1:4])): (int(r[0]), r[4], r[5])
                   for row in rows if (r := row.split(";"))[0].isdigit()}
        rgb = next(c for c, record in colours.items() if record[0] == 2332)
        with Image.open(MAP / "provinces.bmp") as image:
            pixels = image.load()
            mask = np.all(np.asarray(image) == np.array(rgb, dtype=np.uint8), axis=2)
            ys, xs = np.nonzero(mask)
            self.assertGreater(len(xs), 0)
            coast, corners = set(), set()
            for x, y in zip(xs.tolist(), ys.tolist()):
                for dx, dy in ((-1, 0), (0, 1), (1, 0), (0, -1),
                               (1, 1), (-1, 1), (1, -1), (-1, -1)):
                    pid, kind, flag = colours[pixels[x + dx, y + dy]]
                    if kind == "land":
                        self.assertEqual(flag, "true", f"Unmarked coastal province {pid}")
                        (corners if dx and dy else coast).add(pid)
            self.assertFalse(corners - coast)
            ports = set()
            for line in (MAP / "buildings.txt").read_text(encoding="utf-8").splitlines():
                fields = line.split(";")
                if len(fields) != 7 or fields[1] != "naval_base_spawn":
                    continue
                x, y = int(float(fields[2])), image.height - 1 - int(float(fields[4]))
                pid = colours[pixels[x, y]][0]
                if fields[-1] == "2332":
                    self.assertIn(pid, coast)
                    self.assertTrue(any(mask[y + dy, x + dx] for dx, dy in
                                        ((0, 1), (0, -1), (1, 0), (-1, 0))))
                ports.add(pid)
            self.assertFalse(coast - ports, "Each coastal province needs a naval position")

    def test_white_sea_canal_stays_navigable_after_map_rebuild(self):
        rows = (MAP / "definition.csv").read_text(encoding="latin-1").splitlines()
        kinds = {int(r[0]): r[4] for row in rows if (r := row.split(";"))[0].isdigit()}
        with (MAP / "adjacencies.csv").open(encoding="utf-8-sig") as crossings:
            links = crossing_links(crossings)
        # There are no ocean pixels touching Ladoga. Naval traffic enters
        # from either side through the canal links in adjacencies.csv.
        self.assertTrue({1434, 2356}.issubset(links[2332]))
        for p in (1434, 2332, 2356):
            self.assertEqual(kinds[p], "sea")
        self.assertNotIn(2332, enclosed_seas(kinds, {}, links))
        for p, neighbours in links.items():
            if kinds.get(p) == "sea":
                for q in neighbours:
                    self.assertNotEqual(kinds.get(q), "lake", f"Naval route {p} enters lake {q}")


if __name__ == "__main__":
    unittest.main()
