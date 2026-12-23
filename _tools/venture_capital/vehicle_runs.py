"""Reference runs for the sponsor's vehicles: who picks, and inside which mandate, against the same deal flow.

A comparison, not an engine replay (like vc_reference.simulate_campaign, whose schedule, offers and quarter step
it reuses). Each quarter one vehicle's managers make up to picks_per_quarter picks from the open offers, ranked as
the script ranks them (vehicles.json design.score: home and the visible signal; never the hidden quality), inside
the mandate: stage (any, early, expansion) and home only or abroad. Cash is not limited, so the measure is the
quality of the picks: nominal proceeds plus the carrying value, over cost.

    py -3.9 vehicle_runs.py            # 500 seeds, both bookmarks, USA and the UK
    py -3.9 vehicle_runs.py --seeds 50
"""
import argparse
import json
import statistics
from pathlib import Path

import vc_reference as vr

HERE = Path(__file__).resolve().parent
VEHICLES = HERE / "data" / "vehicles.json"
STAGES = {"any": (1, 4), "first": (1, 1), "second": (2, 2)}     # offers enter at stage 1 or 2


def run(seed, cfg, timeline, host_hub, score, picks, stage="any", abroad=False, market=None):
    rng = max(1, (seed * 1009 + 77) % 1999993)

    def draw():
        nonlocal rng
        rng = vr.step_lehmer(rng)
        return rng % 1000

    eras = [(vr.date_to_week(e["start"]), e) for e in cfg["eras"]]
    unlocks = [vr.date_to_week(h["unlock"]) for h in cfg["hubs"]]
    types = {p["id"]: p for p in cfg["procedural_archetypes"]}
    opens = {k: vr.date_to_week(max(d.get("unlock", "1949-01-01"), cfg["sectors"][d["sector"]]["unlock"]))
             for k, d in types.items()}
    low, high = STAGES[stage]
    positions, held = [], set()
    cost_total = proceeds = 0.0
    quality = []
    exits = dict(wo=0, ipo=0, ma=0, named=0, projects=0)
    for w, board, _new in timeline:
        era = next(e for ew, e in reversed(eras) if ew <= w)
        climate, heat = vr.climate_for(era, w, draw() % 15 - 7)
        crash = 2859 <= w < 2994
        survivors = []
        for pos in positions:
            d = pos["deal"]
            pos["age"] += 1
            level = 1 if era["id"] == 1 else min(3, 1 + (w - unlocks[d["hub"]]) // 520)
            outcome, pos["stage"], pos["mark"], _, cash = vr.resolve_quarter_step(
                draw(), pos["stage"], d["quality"], d["tag"], d["bubble"], era["id"], climate, heat, level,
                pos["age"], pos["cost"], pos["mark"], crash, 0, tail=era["tail"],
                **(market(w, d, w - 13 * pos["age"]) if market else {}))
            if outcome in ("wo", "ipo", "ma"):
                proceeds += cash
                exits[outcome] += 1
                if outcome == "ipo" and isinstance(d["uid"], int):
                    exits["named"] += 1
                if outcome == "ma" and market and market(w, d, w - 13 * pos["age"]).get("project"):
                    exits["projects"] += 1
                    exits["ma"] -= 1
            else:
                survivors.append(pos)
        positions = survivors
        hubs = [i for i, first in enumerate(unlocks) if first <= w]
        offers = [dict(d, uid=d["id"]) for d in board]
        for n in range(4):
            hub = hubs[draw() % len(hubs)]
            r = draw()
            k = 101 + r % 24
            if w < opens[k] or (k == 112 and w >= 1549):
                k = 113
            p = types[k]
            st = 2 if draw() > 650 else 1
            r = draw()
            q = 1 + sum(r > t for t in (320, 660, 880))
            bubble = int(era["id"] == 6 and p["sector"] == 4)
            signal = min(q, 3) + int(bubble and min(q, 3) < 3 and draw() < 500)
            offers.append(dict(uid=(w, n), hub=0 if p["tag"] == 2 else hub, tag=p["tag"], stage=st, quality=q,
                               signal=signal, bubble=bubble, sector=p["sector"],
                               usd_m=vr.generated_ticket(p["base_usd_m"], era)))
        for _ in range(picks):
            best, choice = score["bar"], None      # as the script: a pick must score above the managers' bar
            for d in offers:
                mine = d["hub"] == host_hub
                if d["tag"] > 1 or d["uid"] in held or not low <= d["stage"] <= high or not (mine or abroad):
                    continue
                value = score["home"] * mine + score["signal"] * d["signal"]
                if value > best:
                    best, choice = value, d
            if choice is None:
                break
            held.add(choice["uid"])
            cost_total += choice["usd_m"]
            quality.append(choice["quality"])
            positions.append(dict(deal=choice, stage=choice["stage"], cost=choice["usd_m"], age=0, mark=choice["usd_m"]))
    total = max(cost_total, 1e-9)
    return dict(moic=(proceeds + sum(p["mark"] for p in positions)) / total, realised=proceeds / total,
                picks=len(quality), **exits, quality=statistics.mean(quality) if quality else 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seeds", type=int, default=500)
    args = parser.parse_args()
    cfg = json.loads(vr.DATA.read_text(encoding="utf-8"))
    design = json.loads(VEHICLES.read_text(encoding="utf-8"))["design"]
    picks = design["picks_per_quarter"]["value"]
    scorers = {k: design["score"][k] for k in ("private", "state_body")}
    print(f"{args.seeds} seeds per row; {picks} picks a quarter; cash not limited. "
          "MOIC = (proceeds + carrying value) / cost; quality = mean hidden quality picked (1 to 4).")
    for start in ("1949-05-23", "1980-01-01"):
        timeline = list(vr.schedule(cfg, start))
        for host, hub in (("USA", 0), ("ENG", 1)):
            print(f"\n{start} {host}")
            print(f"{'managers':<11}{'stage':<10}{'where':<8}{'MOIC':>8}{'realised':>10}{'picks':>8}{'quality':>9}")
            for who, score in scorers.items():
                for stage in STAGES:
                    for abroad in (False, True):
                        runs = [run(s, cfg, timeline, hub, score, picks, stage, abroad) for s in range(1, args.seeds + 1)]
                        mean = {k: statistics.mean(r[k] for r in runs) for k in runs[0]}
                        print(f"{who:<11}{stage:<10}{'abroad' if abroad else 'home':<8}{mean['moic']:>8.3f}"
                              f"{mean['realised']:>10.3f}{mean['picks']:>8.1f}{mean['quality']:>9.2f}")


if __name__ == "__main__":
    main()
