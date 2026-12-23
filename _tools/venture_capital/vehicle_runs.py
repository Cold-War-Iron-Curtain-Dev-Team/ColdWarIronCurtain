"""Reference runs for the sponsor's vehicles: who picks, and inside which mandate, against the same deal flow.

A comparison, not an engine replay (like vc_reference.simulate_campaign, whose schedule, offers and quarter step
it reuses). Each quarter one vehicle's managers make up to picks_per_quarter picks from the open offers, ranked as
the script ranks them (vehicles.json design.score: home and the visible signal; never the hidden quality), inside
the mandate: stage (any, early, expansion) and home only or abroad. Cash is not limited, so the measure is the
quality of the picks: nominal proceeds plus the carrying value, over cost.

The second table (--courses) is each vehicle's own course on the record's dates: the money it really has, year by
year, the picks that money allows inside the mandate a vehicle starts with (home only, any stage), and what the
state pays and gets back. Million dollars of the day, in floating point; the game's own steps are
vehicle_reference.Fund, in fixed point.

    py -3.9 vehicle_runs.py            # 500 seeds, both bookmarks, every host with a hub of its own
    py -3.9 vehicle_runs.py --seeds 50 --hosts WGR ISR
    py -3.9 vehicle_runs.py --courses  # each vehicle's own course
"""
import argparse
import datetime as dt
import json
import statistics
from pathlib import Path

import vc_reference as vr
import vehicle_reference as fv

HERE = Path(__file__).resolve().parent
VEHICLES = HERE / "data" / "vehicles.json"
STAGES = {"any": (1, 4), "first": (1, 1), "second": (2, 2)}     # offers enter at stage 1 or 2


def run(seed, cfg, timeline, host_hub, score, picks, stage="any", abroad=False, market=None, exit_factor=1.0):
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
                proceeds += cash * exit_factor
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


def year_of(week):
    return dt.date.fromordinal(vr.EPOCH_ORDINAL + 7 * week).year


def course(seed, cfg, timeline, v, design, hub, lent=0.0):
    """One vehicle's own course against the deal flow: enacted and ended on the record's dates, settled each
    January for the year that has ended, as vehicle_reference.Fund.settle does it. lent: million dollars a year
    the sponsor's ledger lends a licensed vehicle that follows a measure."""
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
    weights = design["score"]["state_body" if v.code == fv.STATE_BODY else "private"]
    picks = design["picks_per_quarter"]["value"]
    interest = design["buyout"]["interest"]
    fee_rate, carry_rate = v.fee / fv.ONE, v.carry / fv.ONE
    exit_scale = 1.0
    # A partnership formed in a measured vintage: the exit cash is scaled and the fee and carry are not taken
    # again. The factor is the one vehicle_reference pays, in the same fixed-point literal.
    if v.code == fv.PARTNER and v.day.year in fv.vintage_factors():
        exit_scale = fv.vintage_factors()[v.day.year] / fv.ONE
        fee_rate, carry_rate = 0.0, 0.0
    share, match, cover = v.share / fv.ONE, v.match / fv.ONE, v.guarantee / fv.ONE
    born = vr.date_to_week(v.entry["enacted"]["date"])
    ended = vr.date_to_week(v.entry["end"]["record"]) if v.entry.get("end") else None
    since, settled = v.day.year, v.day.year - 1
    state = fv.NONE
    cash = work = paid = back = raised = fees = claims = 0.0
    positions, held = [], set()
    out = dict(picks=0, wo=0, ipo=0, ma=0, bought=0, first=0, last=0)
    for w, board, _new in timeline:
        era = next(e for ew, e in reversed(eras) if ew <= w)
        climate, heat = vr.climate_for(era, w, draw() % 15 - 7)
        crash = 2859 <= w < 2994
        if state == fv.NONE and w >= born and not out["first"]:
            state = fv.ACTIVE
        if state == fv.ACTIVE and ended is not None and w >= ended:
            state = fv.WINDING
            back += cash * share        # the unspent money goes back to those who put it in
            cash = 0.0
        while state != fv.NONE and settled < year_of(w) - 1:      # the settlements of the years that have ended
            settled += 1
            if v.option and state == fv.ACTIVE and settled - since >= v.option:
                price = max(0.0, paid - back) * (1 + interest * (settled - since))
                back += price
                share, state, out["bought"] = 0.0, fv.BOUGHT, settled
            if state == fv.ACTIVE and settled > since:
                due = v.flow(settled) / fv.ONE
                if v.commitment:                    # a part in each of its first years
                    due = v.part / fv.ONE if 0 < settled - since <= v.calls else 0.0
                if due > 0 and cash > 0:            # it calls only what it lacks, under its ceiling
                    whole = due * (1 + match)
                    room = max(whole, design["call"]["floor_usd_m"]) - cash
                    due = due * min(1.0, max(0.0, room) / whole)
                if v.sponsor:
                    due = lent
                if v.code == fv.GUARANTEE:
                    raised += due
                    cash += due
                elif due > 0:
                    paid += due
                    raised += due * match
                    cash += due * (1 + match)
            fee = min(cash, (cash + work) * fee_rate)
            cash -= fee
            fees += fee
        survivors = []
        for pos in positions:
            d = pos["deal"]
            pos["age"] += 1
            level = 1 if era["id"] == 1 else min(3, 1 + (w - unlocks[d["hub"]]) // 520)
            outcome, pos["stage"], pos["mark"], _, payout = vr.resolve_quarter_step(
                draw(), pos["stage"], d["quality"], d["tag"], d["bubble"], era["id"], climate, heat, level,
                pos["age"], pos["cost"], pos["mark"], crash, 0, tail=era["tail"])
            payout *= exit_scale
            if outcome not in ("wo", "ipo", "ma"):
                survivors.append(pos)
                continue
            out[outcome] += 1
            work -= pos["cost"]
            if v.code in (fv.PARTNER, fv.STATE_BODY):
                back += (payout - max(0.0, payout - pos["cost"]) * carry_rate) * share
            elif v.code == fv.GUARANTEE and payout < pos["cost"]:
                claims += (pos["cost"] - payout) * cover
        positions = survivors
        hubs = [i for i, first in enumerate(unlocks) if first <= w]
        offers = [dict(d, uid=d["id"]) for d in board]
        for n in range(4):
            where = hubs[draw() % len(hubs)]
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
            offers.append(dict(uid=(w, n), hub=0 if p["tag"] == 2 else where, tag=p["tag"], stage=st, quality=q,
                               signal=signal, bubble=bubble, sector=p["sector"],
                               usd_m=vr.generated_ticket(p["base_usd_m"], era)))
        if state not in (fv.ACTIVE, fv.BOUGHT):
            continue
        for _ in range(picks):
            best, choice = weights["bar"], None
            for d in offers:
                if d["tag"] > 1 or d["uid"] in held or d["hub"] != hub or not 0 < d["usd_m"] <= cash:
                    continue
                value = weights["home"] + weights["signal"] * d["signal"]
                if value > best:
                    best, choice = value, d
            if choice is None:
                break
            held.add(choice["uid"])
            cash -= choice["usd_m"]
            work += choice["usd_m"]
            out["picks"] += 1
            out["first"] = out["first"] or year_of(w)
            out["last"] = year_of(w)
            positions.append(dict(deal=choice, stage=choice["stage"], cost=choice["usd_m"], age=0, mark=choice["usd_m"]))
    held_value = (sum(p["mark"] for p in positions) + cash) * share      # its stakes at their marks, and its uninvested money
    return dict(out, paid=paid, claims=claims, raised=raised, fees=fees, back=back, held=held_value, idle=cash,
                open=len(positions), net=back + held_value - paid - claims)


def courses(cfg, pack, seeds, lent):
    design = pack["design"]
    timeline = list(vr.schedule(cfg, "1949-05-23"))
    hubs = {h["tag"]: h for h in cfg["hubs"]}
    print(f"\nEach vehicle's own course on the record's dates, {seeds} seeds, the mandate it starts with (home only, any stage). "
          "Million dollars of the day, means.")
    print("state in: the yearly sums paid; claims: losses a guarantee paid; private: other money in; back: paid to the "
          f"treasury (with a buy-out and the unspent money of a wind-down); held: the state's share of what the vehicle still holds on {cfg['coverage_end']} (its stakes at their marks and its uninvested money, the column idle); net = back + held - state in - claims.")
    print(f"A settlement calls only what the vehicle lacks, under a ceiling of the year's sum with its match or {design['call']['floor_usd_m']:g} million dollars, whichever is more; a commitment is called in {design['commitment']['years']} yearly parts.")
    print(f"{'vehicle':<8}{'host':<5}{'kind':<11}{'hub from':>9}{'picks in':>11}{'state in':>10}{'claims':>8}{'private':>9}"
          f"{'fees':>7}{'idle':>8}{'picks':>7}{'lost':>6}{'sold':>6}{'open':>6}{'back':>8}{'held':>8}{'net':>9}{'net 10%':>9}{'net 90%':>9}")
    for v in fv.vehicles(pack):
        hub = hubs.get(v.tag)
        if v.sponsor:
            print(f"{v.key:<8}{v.tag:<5}{v.kind:<11}  takes what the sponsor's ledger lends ({v.sponsor}): see sponsor_reference.py")
            continue
        if hub is None:
            print(f"{v.key:<8}{v.tag:<5}{v.kind:<11}{'no hub':>9}")
            continue
        runs = [course(s, cfg, timeline, v, design, hub["id"], lent if v.sponsor else 0.0) for s in range(1, seeds + 1)]
        mean = {k: statistics.mean(r[k] for r in runs) for k in runs[0]}
        nets = sorted(r["net"] for r in runs)
        firsts = [r["first"] for r in runs if r["first"]]
        span = f"{min(firsts)}-{max(r['last'] for r in runs)}" if firsts else "none"
        print(f"{v.key:<8}{v.tag:<5}{v.kind:<11}{hub['unlock'][:4]:>9}{span:>11}{mean['paid']:>10.2f}{mean['claims']:>8.2f}{mean['raised']:>9.2f}"
              f"{mean['fees']:>7.2f}{mean['idle']:>8.2f}{mean['picks']:>7.1f}{mean['wo']:>6.1f}{mean['ipo'] + mean['ma']:>6.1f}{mean['open']:>6.1f}"
              f"{mean['back']:>8.2f}{mean['held']:>8.2f}{mean['net']:>9.2f}{nets[len(nets) // 10]:>9.2f}{nets[len(nets) * 9 // 10]:>9.2f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seeds", type=int, default=500)
    parser.add_argument("--hosts", nargs="*", help="tags; default: every host of the pack with a hub of its own")
    parser.add_argument("--courses", action="store_true", help="print each vehicle's own course and stop")
    parser.add_argument("--lent", type=float, default=10.0,
                        help="million dollars a year the sponsor's ledger lends a licensed vehicle (a stand-in: the ledger decides it)")
    args = parser.parse_args()
    cfg = json.loads(vr.DATA.read_text(encoding="utf-8"))
    pack = json.loads(VEHICLES.read_text(encoding="utf-8"))
    if args.courses:
        courses(cfg, pack, args.seeds, args.lent)
        return
    design = pack["design"]
    own = {h["tag"]: h["id"] for h in cfg["hubs"]}
    tags = args.hosts or list(dict.fromkeys(e["tag"] for e in pack["vehicles"] if e["tag"] in own))
    picks = design["picks_per_quarter"]["value"]
    scorers = {k: design["score"][k] for k in ("private", "state_body")}
    print(f"{args.seeds} seeds per row; {picks} picks a quarter; cash not limited. "
          "MOIC = (proceeds + carrying value) / cost; quality = mean hidden quality picked (1 to 4).")
    for start in ("1949-05-23", "1980-01-01"):
        timeline = list(vr.schedule(cfg, start))
        for host in tags:
            hub = own[host]
            print(f"\n{start} {host} (its hub opens {cfg['hubs'][hub]['unlock']})")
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
