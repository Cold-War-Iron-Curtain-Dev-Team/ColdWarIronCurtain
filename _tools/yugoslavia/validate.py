"""Offline integrity checks. The native scenario tests runtime behaviour separately."""

import collections
import re
import struct
import sys
from pathlib import Path

from engine import NAMES, ROOT, STATES

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug_crawl"))
from xref_check import parse, read_text


def parsed(path):
    root, errors = parse(read_text(ROOT / path))
    assert not errors, (path, errors[:3])
    return root


def keys(nodes, key):
    return [x.scalar(key) for x in nodes]


def unique(ids):
    assert len(ids) == len(set(ids)), [k for k, v in collections.Counter(ids).items() if v > 1]


def check_drone_roles():
    # The AI must be able to find a matching air sub-unit when it fields a
    # new variant. A mismatched default role can crash the entire campaign.
    equipment = parsed("common/units/equipment/uav.txt").get("equipments")
    units = parsed("common/units/air.txt").get("sub_units")
    for name in ("naval_uav", "cas_uav"):
        wing = units.get(name)
        archetype = name + "_equipment"
        assert wing.get("need").scalar(archetype) == "1", name
        drone = equipment.get(archetype)
        defaults, allowed, supported = (
            {child.value.lower() for child in node.children}
            for node in (drone.get("type"), drone.get("allowed_types"), wing.get("type"))
        )
        assert defaults & allowed & supported, (name, defaults, allowed, supported)
        for generation in range(1, 4):
            model = equipment.get(f"{archetype}_{generation}")
            assert model.scalar("archetype") == archetype, (name, generation)


def main():
    check_drone_roles()
    files = [
        p
        for folder in ("common", "interface", "events", "history")
        for p in (ROOT / folder).rglob("YU_*")
        if p.is_file()
    ]
    files.extend(
        [
            ROOT / "common/country_tags/99_YU_administrations.txt",
            ROOT / "history/units/YUG_1980_naval_legacy.txt",
        ]
    )
    history = parsed("history/countries/YUG - Yugoslavia.txt")
    assert history.get("1980.1.1").scalar("recruit_character") == "YUG_yu_mladic"
    assert parsed("common/characters/YU_campaign.txt").get("characters").get("YUG_yu_mladic")
    countries = parsed("common/country_tags/99_YU_administrations.txt")
    names = parsed("common/names/YU_campaign.txt")
    for t in ("FBH", "RSK", "WBH", "HRB"):
        files.append(ROOT / "common" / countries.scalar(t).strip('"'))
        assert names.get(t).get("surnames").children
        files.append(next((ROOT / "history/countries").glob(t + " -*")))
        for size, dim in [("", (82, 52)), ("medium/", (41, 26)), ("small/", (10, 7))]:
            buf = (ROOT / ("gfx/flags/" + size + t + ".tga")).read_bytes()
            assert struct.unpack_from("<HH", buf, 12) == dim
            assert len(buf) == 18 + dim[0] * dim[1] * 4
    for file in files:
        parsed(file)
    script = "\n".join(read_text(f) for f in files)
    assert "recruit_character =" not in script
    assert "has_character_flag = yu_reserved_officer" in script
    assert "set_character_flag = yu_reserved_officer" in script
    for texture in re.findall(r'(?i)"(gfx/[^"]+\.dds)"', script):
        assert (ROOT / texture).is_file(), texture
    for t in ("FBH", "RSK", "WBH", "HRB", "SRP", "KOS"):
        spawn = parsed("common/scripted_effects/YU_campaign.txt").get("yu_form_" + t)
        children = list(spawn.iter())
        assert next(i for i, n in enumerate(children) if n.key == "inherit_technology") < next(
            i for i, n in enumerate(children) if n.key == "load_oob"
        )
    localization = ROOT / "localisation/english/YU_campaign_l_english.yml"
    assert localization.read_bytes().startswith(b"\xef\xbb\xbf")
    locs = re.findall(r'(?m)^\s*([a-zA-Z0-9_.]+):0 "', read_text(localization))
    unique(locs)

    def localized(*names):
        for k in names:
            assert k in locs, k

    events = parsed("events/YU_campaign.txt").getall("country_event")
    ids = keys(events, "id")
    unique(ids)
    for event in events:
        localized(event.scalar("title"), event.scalar("desc"), *keys(event.getall("option"), "name"))
        assert event.getall("option")
    for k in re.findall(r"\bcountry_event\s*=\s*(?:{\s*id\s*=\s*)?(yu\.\d+)", script):
        assert k in ids, k
    dec = parsed("common/decisions/YU_campaign.txt").get("yu_affairs").children
    unique([c.key for c in dec])
    for d in dec:
        localized(d.key, d.key + "_desc")
    for sub in ["scripted_effects", "scripted_triggers"]:
        assert parsed(f"common/{sub}/YU_campaign.txt").children
    handlers = {
        n.key
        for sub in ["scripted_effects", "scripted_triggers"]
        for n in parsed(f"common/{sub}/YU_campaign.txt").children
    }
    assert not set(re.findall(r"\b(yu_\w+) = (?:yes|no)\b", script)) - handlers
    actions = parsed("common/on_actions/YU_campaign.txt").get("on_actions")
    for action in actions.children:
        one_shots = [
            n.value
            for n in action.iter()
            if n.key == "set_country_flag" and (n.value or "").startswith("yu_seen_")
        ]
        unique(one_shots)
    gui = parsed("interface/YU_presidency.gui").get("guiTypes").get("containerWindowType")
    buttons = keys(gui.getall("buttonType"), "name")
    assert len(buttons) == 18
    for name in buttons:
        assert name + "_click = {" in script
    tree_ids = []
    for t in NAMES:
        tree = parsed(f"common/national_focus/YU_{t}_campaign.txt").get("focus_tree")
        assert tree.scalar("id") == "yu_" + t + "_tree"
        ids_t = keys(tree.getall("focus"), "id")
        tree_ids += ids_t
        for f in tree.getall("focus"):
            k = f.scalar("id")
            localized(k, k + "_desc")
            for group in f.getall("prerequisite") + f.getall("mutually_exclusive"):
                for n in group.getall("focus"):
                    assert n.value in ids_t
    unique(tree_ids)
    # Geography. Include every baseline year, not just the population in 1980.
    world = {}
    for f in (ROOT / "history/states").glob("*.txt"):
        s = read_text(f)
        match = re.search(r"(?m)^\s*provinces\s*=\s*{([^}]+)}", s)
        if match:
            for i in re.findall(r"\b\d+\b", re.sub(r"#.*", "", match[1])):
                world.setdefault(int(i), []).append(f.name)
    for sid in [104, 923, 2114, 2115, 2116]:
        root = parsed(next((ROOT / "history/states").glob(str(sid) + "-*"))).get("state")
        for province in root.get("provinces").children:
            assert len(world[int(province.value)]) == 1, province.value
    for sids, totals in [
        ([104, 2116], [700388, 276933, 329551, 138666, 92973]),
        ([923, 2114, 2115], [623921, 156980, 186806, 78603, 52701]),
    ]:
        actual = []
        for i in sids:
            text = read_text(next((ROOT / "history/states").glob(str(i) + "-*")))
            actual.append(
                [int(re.search(r"\bmanpower\s*=\s*(\d+)", text)[1])]
                + list(map(int, re.findall(r"\badd_manpower\s*=\s*(\d+)", text)))
            )
        assert list(map(sum, zip(*actual))) == totals, actual
    regions = [
        p for p in (ROOT / "map/strategicregions").glob("*.txt") if re.search(r"\b18045\b", read_text(p))
    ]
    assert len(regions) == 1 and regions[0].name.startswith("288-")
    bmp = (ROOT / "map/provinces.bmp").read_bytes()
    offset, width, height = struct.unpack_from("<I4xii", bmp, 10)
    assert (width, height) == (4864, 2560) and struct.unpack_from("<H", bmp, 28)[0] == 24
    assert bmp.count(bytes([237, 183, 67])) == 10
    definitions = read_text(ROOT / "map/definition.csv")
    assert "18045;67;183;237;land;false;hills;1" in definitions
    colors = {
        bytes(map(int, row[1:4]))[::-1]: int(row[0])
        for row in (line.split(";") for line in definitions.splitlines())
    }
    # Building positions are measured from the bottom edge, matching the BMP row order.
    expected = {104: 40, 923: 46, 2114: 46, 2115: 46, 2116: 40}
    counts = collections.Counter()
    for line in read_text(ROOT / "map/buildings.txt").splitlines():
        columns = line.split(";")
        if not columns[0].isdigit() or int(columns[0]) not in expected:
            continue
        sid = int(columns[0])
        x, y = int(float(columns[2])), int(float(columns[4]))
        pos = offset + 3 * (y * width + x)
        province = colors[bmp[pos : pos + 3]]
        assert len(world[province]) == 1 and world[province][0].startswith(str(sid) + "-"), (
            sid,
            province,
            x,
            y,
        )
        counts[sid] += 1
    assert counts == expected, counts
    assert "1 16644" in read_text(ROOT / "map/supply_nodes.txt")
    assert len({i for states in STATES.values() for i in states}) == 39
    assert sum(len(v) for v in STATES.values()) == 39
    for t in NAMES:
        assert "tree = yu_" + t + "_tree" in script
    print(
        f"PASS {len(files)} generated scripts and assets, {len(events)} events, {len(dec)} decisions, {len(tree_ids)} focuses, {len(locs)} strings, {len(buttons)} GUI buttons"
    )
    print(
        "PASS split-state population in five eras, 218 building positions, province ownership, strategic region, capital hub, flag sizes and 39 republican territories"
    )


if __name__ == "__main__":
    main()
