"""Matched VC manager runs and stock workload samples. Python reference timings only."""
import argparse
import json
import statistics
import sys
from datetime import date, timedelta
from pathlib import Path
from time import perf_counter

import engine_reference as er
from issuers import HUB_BASES, issuers, venture
from market_data import MarketData

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "venture_capital"))
import vc_reference as vr
import vehicle_runs as vehicles


def windows(market, start, seed):
    """One market scenario shared across VC seeds. Use only completed closes."""
    engine = er.Engine(market, fixed_seed=seed)
    scores, closes, sigmas = {}, {}, {}
    timeline = list(vr.schedule(venture(), start))
    for w, _, _ in timeline:
        for week in range(max(timeline[0][0], w - 13), w):
            monday = date(1945, 5, 21) + timedelta(weeks=week)
            records = engine.run_weeks(monday, monday)
            for r in records:
                closes[week, r.slot] = r.close
                sigmas[r.slot] = engine.assets[r.slot].segment.sigma / er.ONE
            engine.records.clear()
        for base in set(HUB_BASES):
            previous, current = closes.get((w-14, base)), closes.get((w-1, base))
            score = (current / previous - 1) / max(.05, 3.60555 * sigmas[base]) if previous and current else 0
            scores[w, base] = max(-2, min(2, score))
    assert any(s > 0 for s in scores.values()) and any(s < 0 for s in scores.values())
    by_deal = {x["deal"]: x for x in issuers()}

    def lookup(w, d, entry):
        x = by_deal.get(d["uid"])
        project = isinstance(d["uid"], int) and (not x or x["route"] == "project" or x["before_start"]
                                                 or bool(x["first"] and vr.date_to_week(x["first"]) <= entry))
        base = x["base"] if x else HUB_BASES[d["hub"]]
        return {"signal": scores[w, base], "project": project}

    return timeline, lookup


def stress(market):
    start = date(1980, 1, 7)
    for variant in ("original", "calendar", "all"):
        engine = er.Engine(market, fixed_seed=931, with_issuers=variant != "original")
        if variant == "all":
            for asset in map(engine.by_slot.get, engine.issuer_slots):
                asset.listed_from = 0
        clock = perf_counter()
        records = engine.run(start, start + timedelta(days=363))
        elapsed = perf_counter() - clock
        print(f"{variant:10} {len(records):5} active weekly records, {elapsed:.3f}s / 52 weeks", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=500)
    args = parser.parse_args()
    market = MarketData()
    stress(market)
    cfg = json.loads(vehicles.VEHICLES.read_text(encoding="utf-8"))["design"]
    fields = ("picks", "moic", "realised", "ipo", "named", "ma", "wo", "projects")
    print(args.seeds, "paired seeds, private managers, home mandate", *fields, flush=True)
    for start in ("1949-05-23", "1980-01-01"):
        timeline, scenario = windows(market, start, 931)
        for tag, hub in (("USA", 0), ("ENG", 1)):
            for model in (None, scenario):
                runs = [vehicles.run(s, venture(), timeline, hub, cfg["score"]["private"],
                                     cfg["picks_per_quarter"]["value"], market=model)
                        for s in range(1, args.seeds + 1)]
                print(start, tag, "bridge" if model else "old", *[round(statistics.mean(r[k] for r in runs), 3)
                      for k in fields], flush=True)


if __name__ == "__main__":
    main()
