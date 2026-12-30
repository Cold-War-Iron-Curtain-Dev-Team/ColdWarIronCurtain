"""Generate mod files from campaign content. Run with Python 3.10 or later."""

import re
import struct

from engine import DEC, ENTRY, EV, FX, LOC, NAMES, ROOT, loc, write, write_all

# Registration order determines the order of decisions and on-actions in the generated files.
# isort: off
import regional  # noqa: F401
import presidency  # noqa: F401
import trees  # noqa: F401
import institutions  # noqa: F401
import postwar  # noqa: F401
# isort: on


def flag_file(t, palette, vertical=False):
    # Small, deliberately simplified map flags. BGRA pixels in bottom-up order.
    for folder, w, h in (("", 82, 52), ("medium/", 41, 26), ("small/", 10, 7)):
        buf = bytearray(struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8))
        for y in reversed(range(h)):
            for x in range(w):
                idx = x * 3 // w if vertical else y * 3 // h
                c = palette[idx]
                if t == "HRB" and 0.39 < x / w < 0.61 and 0.28 < y / h < 0.73:
                    c = ("bc253b", "ffffff")[(int((x / w - 0.39) * 22) + int((y / h - 0.28) * 11)) % 2]
                if t == "WBH" and 0.4 < x / w < 0.6 and 0.31 < y / h < 0.68:
                    c = "285894" if 0.45 < x / w < 0.55 else "d4b452"
                buf.extend(bytes.fromhex(c)[::-1] + b"\xff")
        (ROOT / f"gfx/flags/{folder}{t}.tga").write_bytes(buf)


countries = {
    "RSK": ("Krajina", "Krajina", "109 104 155", "be293c 294880 ffffff"),
    "HRB": ("Herzeg Bosnia", "Herzeg-Bosnian", "148 97 75", "cf2c37 ffffff 234d88"),
    "WBH": ("Western Bosnia", "Western Bosnian", "89 141 129", "ffffff ffffff ffffff"),
    "FBH": ("Bosnian Federation", "Federation", "69 139 99", "bf2233 ffffff 168451"),
}
for t, (f, adj, color, palette) in countries.items():
    write(
        "common/countries/" + f + ".txt",
        "graphical_culture = eastern_european_gfx\ngraphical_culture_2d = eastern_european_2d\ncolor = { "
        + color
        + " }",
    )
    write(
        "history/countries/" + t + " - " + f + ".txt",
        f"capital = {ENTRY[t][0]}\nset_country_flag = tech_gfx_eastern\nset_country_flag = tech_alignment_eastern\nset_technology = {{ infantry_equip_1 = 1 }}\nset_stability = 0.4\nset_war_support = 0.35\nset_politics = {{ ruling_party = conservative elections_allowed = no }}\nset_popularities = {{ conservative = 60 liberal = 20 Social_Democratic = 20 }}",
    )
    flag_file(t, palette.split(), t == "FBH")
    loc(t, NAMES[t])
    loc(t + "_DEF", "the " + NAMES[t] if t in ("RSK", "FBH") else NAMES[t])
    loc(t + "_ADJ", adj)
# Retain local name pools for new officers and advisors in the breakaway governments.
pools = (ROOT / "common/names/00_names.txt").read_text(encoding="utf-8-sig")


def name_pool(t, src):
    chunk = re.search(rf"(?ms)^{src} = \{{.*?^\}}", pools)[0]
    assert "surnames" in chunk and chunk.count("{") == chunk.count("}")
    return t + chunk[3:]


write(
    "common/names/YU_campaign.txt",
    "\n".join(
        name_pool(t, src) for t, src in (("FBH", "BOS"), ("RSK", "SER"), ("HRB", "CRO"), ("WBH", "BOS"))
    ),
)
write(
    "common/country_tags/99_YU_administrations.txt",
    "\n".join(f'{t} = "countries/{v[0]}.txt"' for t, v in countries.items()),
)
for i, label in [(2114, "Bihać"), (2115, "Velika Kladuša"), (2116, "Upper Drina")]:
    loc("STATE_" + str(i), label)
loc("VICTORY_POINTS_18045", "Velika Kladuša")
naval = (ROOT / "history/units/YUG_1980_naval_mtg.txt").read_text(encoding="utf-8-sig")
write(
    "history/units/YUG_1980_naval_legacy.txt",
    re.sub(
        'sub_hull_large_single_([0-3]) = .*?version_name = "[^"]+"',
        r"attack_submarine_\1 = { amount = 1 owner = YUG creator = YUG",
        naval,
    ),
)
write_all()
print(len(EV), "events,", len(DEC), "decisions,", len(FX), "effects,", len(LOC), "localization entries")
