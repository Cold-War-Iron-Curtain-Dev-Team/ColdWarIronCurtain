"""Offline model of the American technology base's monthly formulas.

    python -B _tools/silicon_valley/board_model.py            courses and what each lands or loses
    python -B _tools/silicon_valley/board_model.py --bars     each card's bar beside its site's Momentum

A re-implementation in Python of common/scripted_effects/USA_Silicon_Valley_Board_effects.txt and the record's
answers of USA_Silicon_Valley_Board_showdowns.txt, for balancing the bars in breakthroughs.json. It does not
read or run the game script: change both together. Capital follows the record's law dates, as it does on a
line without the Sponsor's Ledger.
"""
import json
import sys
from pathlib import Path

CARDS = json.loads((Path(__file__).resolve().parent / "breakthroughs.json").read_text(encoding="utf-8"))["cards"]
TRUST_DRAG = 5


def month(text):
    year, mon, _ = (int(part) for part in text.split("."))
    return year * 12 + mon - 1


def step(cur, target, size):
    target = max(0, min(100, target))
    return max(0, min(100, cur + max(-size, min(size, target - cur))))


def run(levers=None, answers=None, watch=None):
    lv = dict(proc=1, univ=1, immig=1, trust=1, export=1, japan=1)
    lv.update(levers or {})
    answers = answers or {}
    off = dict(talent=0, capital=0, demand=0, openness=0, bell=0, valley=0, ms=0)
    meter = dict(talent=40, capital=20, demand=40, openness=35)
    site = dict(bell=60, valley=0, ms=0)
    dom, status, breakup = 0, 0, False
    state = {c["id"]: dict(done=None, slips=0, wait=0, at=None) for c in CARDS}
    for t in range(1949 * 12 + 5, 2005 * 12):
        year = t // 12
        valley_open, ms_open = t > month("1956.2.13"), t > month("1975.4.4")
        if t == month("1956.2.13") + 1 and site["valley"] < 1:
            site["valley"] = 20
        if t == month("1975.4.4") + 1 and site["ms"] < 1:
            site["ms"] = 10
        meter["talent"] = step(meter["talent"], 30 + 15 * lv["univ"] + 10 * lv["immig"] + off["talent"], 2)
        meter["demand"] = step(meter["demand"], 30 + 20 * lv["proc"] + (5 * (lv["japan"] - 1) if year >= 1978 else 0) + off["demand"], 2)
        meter["openness"] = step(meter["openness"], 35 + 15 * lv["trust"] - 10 * lv["export"] + 10 * status + off["openness"], 2)
        capital = 20 + (10 if year >= 1972 else 0)
        for date, value in (("1958.8.21", 10), ("1978.11.6", 15), ("1979.7.23", 15), ("1980.10.21", 5)):
            if t > month(date):
                capital += value
        if month("2000.3.10") < t < month("2002.10.9"):
            capital -= 25
        meter["capital"] = step(meter["capital"], capital + off["capital"], 2)
        drag = TRUST_DRAG if lv["trust"] == 2 else 0
        site["bell"] = step(site["bell"], 10 + .5 * meter["talent"] + .5 * meter["demand"] - drag - (20 if status == 2 else 0) + off["bell"], 1)
        if valley_open:
            w = (.25, .35, .15, .25) if year >= 1972 else (.3, .1, .4, .2)
            site["valley"] = step(site["valley"], 10 + w[0] * meter["talent"] + w[1] * meter["capital"] + w[2] * meter["demand"] + w[3] * meter["openness"] + off["valley"], 1)
        if ms_open:
            site["ms"] = step(site["ms"], 10 + .4 * meter["talent"] + .3 * meter["demand"] + .3 * (100 - meter["openness"]) - drag + off["ms"], 1)
            if t > month("1981.8.12"):
                dom += .5 if site["ms"] > 50 else -.25
                dom -= .25 if lv["trust"] == 2 else 0
                dom = max(0, min(100, dom))
        # The showdowns, with the record's answer unless another is given by page number.
        if t == month("1952.4.1") + 1:
            off["openness"] += 5; off["bell"] -= 3
        if t == month("1956.1.24"):
            answer = answers.get(2, "a")
            if answer == "a":
                status = 1; off["bell"] -= 3
            elif answer == "b":
                status = 2
            else:
                off["openness"] -= 5; off["bell"] += 5
        if t == month("1962.6.1") + 1:
            off["valley"] += 8; off["demand"] += 5
        if t == month("1969.1.17"):
            off["openness"] += 5
        if t == month("1982.1.8"):
            off["openness"] -= 2
            answer = answers.get(7, "a")
            if status < 2 and answer == "a":
                breakup = True
            elif status < 2 and answer == "b":
                off["openness"] += 5; off["bell"] -= 3
            elif status < 2:
                off["openness"] -= 5; off["bell"] += 5
        if t == month("1984.1.1") and breakup:
            status = 2
        if t == month("1986.7.31"):
            off["demand"] += 3
        if t == month("1994.7.15") and dom > 29:
            dom -= 10
        if t == month("1998.5.18") and dom > 49:
            off["ms"] -= 3
        if t == month("2001.11.2"):
            answer = answers.get(12, "a")
            if answer == "a":
                dom = max(0, dom - 15)
            elif answer == "b":
                dom = max(0, dom - 40); off["ms"] -= 20; off["openness"] += 10; off["valley"] += 5
        for card in CARDS:
            s = state[card["id"]]
            if s["done"] or t <= month(card["date"]):
                continue
            if (card["site"] == "valley" and not valley_open) or (card["site"] == "ms" and not ms_open):
                continue
            if s["at"] is None:
                s["at"] = site[card["site"]]
            if s["wait"] > 0:
                s["wait"] -= 1
            elif site[card["site"]] >= card["bar"]:
                s["done"] = "landed"; site[card["site"]] = min(100, site[card["site"]] + 5)
            elif s["slips"] > 1:
                s["done"] = "lost"; site[card["site"]] = max(0, site[card["site"]] - 3)
            else:
                s["slips"] += 1; s["wait"] = 12
        if watch and t % 12 == 0 and year in watch:
            print(f"   {year}: talent {meter['talent']:.0f} capital {meter['capital']:.0f} demand {meter['demand']:.0f} openness {meter['openness']:.0f}"
                  f" | bell {site['bell']:.0f} valley {site['valley']:.0f} microsoft {site['ms']:.0f} hold {dom:.0f}")
    return state


COURSES = (
    ("the record's course", {}, {}),
    ("procurement, grants and immigration low", dict(proc=0, univ=0, immig=0), {}),
    ("procurement, grants and immigration high", dict(proc=2, univ=2, immig=2), {}),
    ("procurement low only", dict(proc=0), {}),
    ("research grants low only", dict(univ=0), {}),
    ("aggressive antitrust", dict(trust=2), {}),
    ("lenient antitrust", dict(trust=0), {}),
    ("strict export controls", dict(export=2), {}),
    ("divestiture in 1956", {}, {2: "b"}),
    ("suit dropped in 1956 and case dropped in 1982", {}, {2: "c", 7: "c"}),
    ("Microsoft divided in 2001", {}, {12: "b"}),
)


def main():
    if "--bars" in sys.argv[1:]:
        record = run()
        low = run(dict(proc=0, univ=0, immig=0))
        print("card                              site    bar  record  all-low")
        for card in CARDS:
            print(f"{card['name'][:32]:33} {card['site']:6} {card['bar']:4} {record[card['id']]['at']:7.0f} {low[card['id']]['at']:8.0f}")
        return
    print("the record's course by year:")
    run(watch=(1960, 1975, 1985, 1995, 2004))
    for name, levers, answers in COURSES:
        state = run(levers, answers)
        landed = sum(1 for s in state.values() if s["done"] == "landed")
        late = [c["name"] for c in CARDS if state[c["id"]]["done"] == "landed" and state[c["id"]]["slips"]]
        lost = [c["name"] for c in CARDS if state[c["id"]]["done"] == "lost"]
        print(f"{name}: landed {landed}/{len(CARDS)}" + (f"; late: {', '.join(late)}" if late else "") + (f"; lost: {', '.join(lost)}" if lost else ""))


if __name__ == "__main__":
    main()
