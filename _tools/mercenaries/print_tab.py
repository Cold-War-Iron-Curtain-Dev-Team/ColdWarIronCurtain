"""Print the decisions tab as a country would read it, from the built files. No game launch.

python -B _tools/mercenaries/print_tab.py [us|gen] [new|grown|trouble]

The state comes from simulate.py: `new` is a firm on the day it is chartered, `grown` one of class 4 with
work in hand, `trouble` one with unpaid wages and a lost headquarters. Greyed lines carry a cross.
"""
import re
import sys
from simulate import Game, MOD, read

LOC = dict(re.findall(r'^ (\S+?):0 "(.*)"$', (MOD / "localisation/english/CWIC_Mercenaries_l_english.yml")
                      .read_text(encoding="utf-8-sig"), re.M))
TEXTS = {}
for _k, _o, _body in read(MOD / "common/scripted_localisation/CWIC_Mercenaries.txt"):
    _fields = [(k, v) for k, _, v in _body]
    TEXTS[dict((k, v) for k, v in _fields if k == "name")["name"]] = [
        (dict((a, b) for a, _, b in v).get("trigger"), dict((a, b) for a, _, b in v)["localization_key"])
        for k, v in _fields if k == "text"]
PLACES = {101: "Albany", 102: "Bristol", 103: "Leopoldville", 1: "the United States", 2: "the United Kingdom", 3: "the Congo"}


class Reader:
    """The words of a line, as country 1 of the simulated game sees them today."""

    def __init__(self, game, family="us", other=2):
        self.g, self.family, self.other = game, family, other

    def holds(self, trigger):
        rest = []
        for k, o, v in trigger or []:
            who = re.match(r"cwic_merc_fam_(\w+)$", k)
            if who and (who.group(1) == self.family) != (v == "yes"):
                return False
            if not who:
                rest.append((k, o, v))
        return self.g.truth(rest)

    def command(self, found):
        body = found.group(1)
        if body.startswith("?"):
            name, _, form = body[1:].partition("|")
            name = name.replace("From.", "FROM.")
            if ".Get" in name:
                return PLACES.get(self.g.val(name.split(".Get")[0]), "Somewhere")
            digits = re.search(r"\d", form)
            return f"{self.g.val(name):.{digits.group(0) if digits else 2}f}"
        name = body.split(".")[-1]
        if name in TEXTS:
            for trigger, key in TEXTS[name]:
                if self.holds(trigger):
                    return self.text(LOC[key])
            return ""
        if body.startswith("From."):
            return "British" if body.endswith("GetAdjective") else PLACES[self.other]
        return {"Root.Capital.GetCapitalVictoryPointName": "Washington"}.get(body, "[" + body + "]")

    def text(self, line):
        line = re.sub(r"\[([^\[\]]+)\]", self.command, line)
        return re.sub("§.", "", line.replace("$$", "$").replace("£dollarsmall  ", "$"))

    def key(self, key):
        return self.text(LOC[key])


def game(state="new"):
    g = Game()
    for _i in (1, 2, 3):
        g.db[_i]["no_tech"] = ()
    g.run(1, "establish_company")
    h = g.db[1]
    h.update(cm_name=9, cm_charter=2)
    g.run(1, "registry")
    if state == "grown":
        h["cm_building"][1:] = [4, 3, 4, 3, 2, 3, 2, 1, 1, 1, 0, 1]
        h.update(cm_funds=64, cm_project=2, cm_work=40)
        g.run(1, "recalculate")
        h["cm_queue"][0], h["cm_left"][0] = 8, 2
        h["cm_damage"][3] = 1
        h["cm_status"][3] = 3
    if state == "trouble":
        h.update(cm_funds=1, cm_arrears=2, cm_exposure=64)
        g.db[101]["controller"] = 2
    g.run(1, "d_bars")
    g.tmp.clear()
    g.stack, g.frm = [1], 2
    return g


def lines(g):
    """Each category with the decisions its country would see today: (category, [(key, open, price or None)])."""
    for category, _, group in read(MOD / "common/decisions/CWIC_Mercenaries.txt"):
        shown = []
        for key, _, body in group:
            fields = dict((k, v) for k, _, v in body)
            if "target_array" in fields or key == "CM_kahle":
                continue
            g.tmp.clear()
            if not g.truth(fields.get("visible", [])):
                continue
            g.tmp.clear()
            opened = g.truth(fields.get("available", [])) and g.truth(fields.get("custom_cost_trigger", []))
            shown.append((key, opened, fields.get("custom_cost_text")))
        yield category, shown


def main():
    family = "gen" if "gen" in sys.argv else "us"
    g = game(next((a for a in sys.argv[1:] if a in ("new", "grown", "trouble")), "new"))
    r = Reader(g, family)
    for category, shown in lines(g):
        print("\n" + "=" * 100 + "\n" + r.key(category).upper() + "\n" + r.key(category + "_desc"))
        for key, opened, price in shown:
            print(f"\n{' ' if opened else 'x'} {r.key(key):58s} {r.key(price) if price else ''}")
            for part in r.key(key + "_desc").split("\\n"):
                if part:
                    print("      " + part)


if __name__ == "__main__":
    main()
