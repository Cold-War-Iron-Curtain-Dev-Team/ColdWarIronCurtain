"""World map regressions. Run python -m unittest discover -s _tools/heightmap."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import re
import unittest

import numpy as np
from PIL import Image
from scipy import ndimage

from mapfix import centre_crashes, crossing_links
from positions import PER_COAST, naval_rebuild

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"
MAP = MOD / "map"


def script(path):
    return re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig", errors="replace"))


def membership(folder):
    groups, owner = {}, {}
    for path in sorted(folder.glob("*.txt")):
        text = script(path)
        group = int(re.search(r"\bid\s*=\s*(\d+)", text)[1])
        if group in groups:
            raise AssertionError(f"{path.name} repeats ID {group}")
        values = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", text)[1]
        groups[group] = set()
        for p in map(int, values.split()):
            if p in owner:
                raise AssertionError(f"{path.name} repeats province {p} from {owner[p]}")
            owner[p] = group
            groups[group].add(p)
        if not groups[group]:
            raise AssertionError(f"{path.name} has no provinces")
    return groups, owner


def connected(provinces, edges):
    if not provinces:
        return True
    todo = [next(iter(provinces))]
    seen = set(todo)
    while todo:
        new = (edges[todo.pop()] & provinces) - seen
        seen.update(new)
        todo.extend(new)
    return seen == provinces


class WorldMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kind, cls.flagged = {}, set()
        palette = np.zeros(1 << 24, np.uint16)
        for line in script(MAP / "definition.csv").splitlines():
            pid, r, g, b, kind, flag, *_ = line.split(";")
            pid = int(pid)
            if not pid:
                continue
            color = int(r) << 16 | int(g) << 8 | int(b)
            if pid in cls.kind or palette[color]:
                raise AssertionError(f"Duplicate province ID or colour at {pid}")
            palette[color] = pid
            cls.kind[pid] = kind
            if flag == "true":
                cls.flagged.add(pid)
        with Image.open(MAP / "provinces.bmp") as image:
            r, g, b = np.asarray(image).transpose(2, 0, 1)
            ids = cls.ids = palette[(r.astype(np.uint32) << 16) | (g.astype(np.uint32) << 8) | b]
        cls.land = {p for p, t in cls.kind.items() if t == "land"}
        cls.sea = {p for p, t in cls.kind.items() if t == "sea"}
        cls.neighbours = defaultdict(set)
        # Longitude wraps, latitude does not. Only shared edges allow ships to dock.
        for a, b in ((ids[:, :-1], ids[:, 1:]), (ids[:, -1:], ids[:, :1]), (ids[:-1], ids[1:])):
            mask = a != b
            for p, q in set(zip(a[mask].tolist(), b[mask].tolist())):
                cls.neighbours[p].add(q)
                cls.neighbours[q].add(p)
        cls.coast = {p for p in cls.land if cls.neighbours[p] & cls.sea}
        cls.states, cls.state = membership(MOD / "history/states")
        cls.regions, cls.region = membership(MAP / "strategicregions")
        cls.crossings = script(MAP / "adjacencies.csv").splitlines()[1:]
        cls.edges = defaultdict(set, {p: s.copy() for p, s in cls.neighbours.items()})
        # Block bitmap contacts first. A named conditional route can still
        # provide a crossing between the same two provinces.
        for line in cls.crossings:
            row = line.split(";")
            if len(row) >= 3 and row[2] == "impassable":
                p, q = map(int, row[:2])
                cls.edges[p].discard(q)
                cls.edges[q].discard(p)
        for p, links in crossing_links(cls.crossings).items():
            cls.edges[p].update(links)

    def test_province_coverage_and_region_centres(self):
        self.assertEqual(set(np.unique(self.ids)), set(self.kind))
        self.assertEqual(set(self.region), set(self.kind))
        self.assertEqual(set(self.state) & self.land, self.land)
        self.assertFalse(set(self.state) - self.kind.keys())
        self.assertFalse(set(self.state) & self.sea)
        for state, provinces in self.states.items():
            self.assertEqual(len({self.region[p] for p in provinces}), 1, f"Split state {state}")
        boxes = ndimage.find_objects(self.ids)
        for region, provinces in self.regions.items():
            self.assertFalse(centre_crashes(provinces, boxes, *self.ids.shape), f"Region {region}")

    def test_naval_routes(self):
        self.assertTrue(connected(self.sea, self.edges), "Disconnected sea province or basin")
        for region, provinces in self.regions.items():
            self.assertTrue(connected(provinces & self.sea, self.edges), f"Split sea region {region}")
        rules = script(MAP / "adjacency_rules.txt")
        names = set(re.findall(r'\bname\s*=\s*"([^"]+)"', rules))
        for required in re.findall(r"\brequired_provinces\s*=\s*\{([^}]+)\}", rules):
            self.assertFalse(set(map(int, required.split())) - self.land, required)
        seen = set()
        for line in self.crossings:
            row = line.split(";")
            if not row[0].isdigit():
                continue
            with self.subTest(crossing=line):
                self.assertNotIn(line, seen)
                seen.add(line)
                p, q, through = int(row[0]), int(row[1]), int(row[3] or -1)
                self.assertNotEqual(p, q)
                self.assertEqual(self.kind[p], self.kind[q])
                self.assertIn(self.kind[p], ("land", "sea"))
                if row[8]:
                    self.assertIn(row[8], names)
                if through != -1:
                    self.assertIn(through, self.land if p in self.sea else self.sea)
                if row[2] == "sea" and p in self.land:
                    self.assertIn(through, self.sea)
                    self.assertFalse({p, q} - self.coast)
                    # Long island crossings may span more than one sea tile.
                    shared = self.neighbours[p] & self.neighbours[q] & self.sea
                    if shared:
                        self.assertIn(through, shared)

    def test_coastal_flags_and_corners(self):
        shore = {p for p in self.sea if self.neighbours[p] & self.land}
        self.assertEqual(self.flagged, self.coast | shore)
        water = np.isin(self.ids, list(self.sea))
        inland = np.isin(self.ids, list(self.land - self.coast))
        for dy in (-1, 1):
            for dx in (-1, 1):
                bad = inland & np.roll(water, (dy, dx), (0, 1))
                bad[0 if dy == 1 else -1] = False
                self.assertFalse(bad.any(), f"Corner-only coasts {np.unique(self.ids[bad])}")

    def test_shore_positions(self):
        ids = self.ids
        h, w = ids.shape
        by_type = {t: Counter() for t in PER_COAST + ("floating_harbor",)}
        for line in script(MAP / "buildings.txt").splitlines():
            row = line.split(";")
            if len(row) < 2 or row[1] not in by_type:
                continue
            owner, typ, x, _, z, _, link = row
            x, y = int(float(x)), h - 1 - int(float(z))
            self.assertTrue(0 <= x < w and 0 <= y < h, line)
            at = int(ids[y, x])
            if typ == "floating_harbor":
                p = int(link)
                self.assertIn(at, self.neighbours[p] & self.sea, line)
            else:
                p = at
                sea = {int(ids[v, u % w]) for u, v in
                       ((x-1, y), (x+1, y), (x, y-1), (x, y+1)) if 0 <= v < h} & self.sea
                self.assertTrue(sea, line)
                if typ == "naval_base_spawn":
                    self.assertIn(int(link), sea, line)
            self.assertEqual(self.state[p], int(owner), line)
            by_type[typ][p] += 1
        expected = Counter(self.coast)
        for typ, counts in by_type.items():
            self.assertFalse(expected - counts, f"Missing {typ}: {expected - counts}")
            self.assertFalse(counts - expected, f"Extra {typ}: {counts - expected}")

    def test_dornod_front_follows_the_gobi_border(self):
        # The Gobi strip is across the border in 1949 and on Mongolia's
        # side in 1980. A one-pixel shortcut bypassed it in the 1949 front.
        self.assertNotIn(10638, self.edges[1743])
        chain = (17204, 12690, 4745, 17203, 16621, 1811, 1871)
        self.assertTrue(set(chain) <= self.neighbours[1743])
        for p, q in zip(chain, chain[1:]):
            self.assertIn(q, self.neighbours[p])
        self.assertTrue({4745, 10638, 16621} <= self.neighbours[17203])

    def test_lake_erie_islands_do_not_bridge_the_border(self):
        # Keep Detroit-Windsor open. The Ohio and Ontario islands should
        # touch only their own lake province, not the opposite shore.
        self.assertIn(6710, self.neighbours[9667])
        self.assertFalse(self.edges[3685] & {9667, 18012})
        self.assertNotIn(13154, self.edges[9667])
        self.assertIn(13154, self.neighbours[3685])
        self.assertIn(18012, self.neighbours[9667])

        h = self.ids.shape[0]
        islands = np.s_[h-1847:h-1842, 1165:1169]
        pixels = self.ids[islands]
        self.assertEqual(set(np.unique(pixels)), {3685, 9667, 13154, 18012})
        land = np.isin(pixels, [3685, 9667])
        with Image.open(MAP / "heightmap.bmp") as heights, Image.open(MAP / "rivers.bmp") as rivers:
            np.testing.assert_array_equal(np.asarray(heights)[islands] > 95, land)
            np.testing.assert_array_equal(np.asarray(rivers)[islands], np.where(land, 255, 254))

    def test_riau_islands_have_no_land_bridge_to_sumatra(self):
        # When Djambi changes hands, the Batam front should still have
        # the same controlled crossing to Singapore, independent of Sumatra.
        self.assertNotIn(1345, self.edges[12113])
        self.assertIn(12299, self.edges[12113])
        self.assertTrue(any(row[8] == "MALACCA_STRAIT"
                            for row in (line.split(";") for line in self.crossings)
                            if len(row) > 8 and set(row[:2]) == {"12113", "12299"}))

    def test_vietnam_laos_front_keeps_the_border_crossings(self):
        # The link from coastal 1302 straight to Khammouane skipped
        # Savannakhet and made the 1980 front double back into Salavan.
        self.assertNotIn(10195, self.edges[1302])
        self.assertIn(10195, self.neighbours[10238])
        routes = set()
        for line in self.crossings:
            row = line.split(";")
            if len(row) > 8 and row[8] == "INDOCHINESE_WAR_LAOS" and row[2] != "impassable":
                routes.add(frozenset(map(int, row[:2])))
        for pair in ((7280, 10195), (1302, 10238), (1302, 12210), (4379, 12210)):
            self.assertIn(frozenset(pair), routes)

    def test_railways_and_supply_nodes(self):
        for line in script(MAP / "railways.txt").splitlines():
            if not line.strip():
                continue
            _, count, *ps = map(int, line.split())
            with self.subTest(railway=line):
                self.assertEqual(count, len(ps))
                self.assertFalse(set(ps) - self.land)
                for p, q in zip(ps, ps[1:]):
                    self.assertIn(q, self.edges[p], f"Gap {p} to {q}")
        for line in script(MAP / "supply_nodes.txt").splitlines():
            if line.strip():
                self.assertIn(int(line.split()[1]), self.land, line)

    def test_naval_deployments(self):
        checked = Counter()
        for path in (MOD / "history/units").glob("*.txt"):
            text = script(path)
            if not re.search(r"\b(?:fleet|navy|task_force|naval_base)\s*=", text):
                continue
            # Mixed orders of battle also include divisions and air wings.
            # Check only locations directly inside a navy, fleet or task force.
            scope = []
            for match in re.finditer(r'"[^"]*"|(\w+)\s*=\s*(\{|\d+)|[{}]', text):
                key, value = match.groups()
                if value == "{" or match[0] == "{":
                    scope.append(key)
                elif match[0] == "}" and scope:
                    scope.pop()
                elif key == "naval_base":
                    self.assertIn(int(value), self.coast, f"{path.name} base {value}")
                    for year in ("1949", "1980"):
                        if year in path.name:
                            checked[year] += 1
                elif key == "location" and scope and scope[-1] in ("fleet", "navy", "task_force"):
                    self.assertTrue(int(value) in self.coast or int(value) in self.sea,
                                    f"{path.name} naval location {value}")
        self.assertEqual(set(checked), {"1949", "1980"})
        for path in (MOD / "history/states").glob("*.txt"):
            text = script(path)
            for match in re.finditer(r"\b(\d+)\s*=\s*\{([^{}]*)\}", text):
                if re.search(r"\bnaval_base\s*=\s*[1-9]", match[2]):
                    p = int(match[1])
                    self.assertIn(p, self.coast, f"{path.name} inland naval base {p}")
                    self.assertEqual(self.state[p], int(re.search(r"\bid\s*=\s*(\d+)", text)[1]),
                                     f"{path.name} foreign naval base {p}")

    def test_no_invalid_pixel_junctions(self):
        ids = np.concatenate([self.ids, self.ids[:, :1]], axis=1)
        a, b = ids[:-1, :-1], ids[:-1, 1:]
        c, d = ids[1:, :-1], ids[1:, 1:]
        four = (a != b) & (a != c) & (a != d) & (b != c) & (b != d) & (c != d)
        crossed = (a == d) & (b == c) & (a != b)
        self.assertFalse(four.any(), f"Four provinces meet at {np.argwhere(four)[:5]}")
        self.assertFalse(crossed.any(), f"Diagonal crossing at {np.argwhere(crossed)[:5]}")


class MarkerTests(unittest.TestCase):
    def test_rebuild_keeps_port_province_and_exit(self):
        # Both land provinces belong to state 1. The nearest shore to the
        # displaced port in 2 is in 3, but 2 still has an exit to sea 4.
        ids = np.array([[4, 2, 2, 2, 3, 5], [4, 2, 2, 2, 3, 5]])
        kinds = {2: "land", 3: "land", 4: "sea", 5: "sea"}
        st = [0, 0, 1, 1, 0, 0]
        lines = ["1;naval_base_spawn;3.50;9.60;0.50;0;4",
                 "1;floating_harbor;2.50;9.50;0.50;0;2"]
        with redirect_stdout(StringIO()):
            fixed = naval_rebuild(lines, ids, kinds, st, lambda x, z: 9.6)
            self.assertEqual(fixed, naval_rebuild(fixed, ids, kinds, st, lambda x, z: 9.6))
        self.assertIn("1;naval_base_spawn;1.50;9.60;0.50;0;4", fixed)
        self.assertEqual(len(fixed), 10)


if __name__ == "__main__":
    unittest.main()
