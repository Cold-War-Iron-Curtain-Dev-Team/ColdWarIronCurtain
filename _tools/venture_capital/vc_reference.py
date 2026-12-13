"""Fixed-point reference twin and 1949-2004 Monte Carlo simulator for CWIC Venture Capital.

Mirrors the exact quarterly resolution probabilities, stage progressions,
covert proprietary exposure dynamics, and Dot-Com crash shocks in
Cold War Iron Curtain/common/scripted_effects/CWIC_Venture_Capital_Engine.txt.
"""

import datetime as dt
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "_tools" / "stock_market"))
import fixedpoint as fp  # noqa: E402

DATA = Path(__file__).resolve().parent / "data" / "deals.json"
EPOCH_ORDINAL = dt.date(1945, 5, 21).toordinal()


def date_to_week(iso_date: str) -> int:
    y, m, d = (int(x) for x in iso_date.split("-"))
    return max(0, (dt.date(y, m, d).toordinal() - EPOCH_ORDINAL) // 7)


def step_lehmer(rng: int) -> int:
    """Exact Schrage-method step matching cwic_vc_step_rng (modulus 1999993, a=1412, q=1416, r=601)."""
    low = rng % 1416
    high = (rng // 1416) * 601
    nxt = low * 1412 - high
    if nxt < 0:
        nxt += 1999993
    return nxt


def resolve_quarter_step(
    roll: int,
    stage: int,
    quality: int,
    tag: int,
    bubble: int,
    era: int,
    climate: int,
    ipo_heat: float,
    hub_level: int,
    age_q: int,
    cost: float,
    mark: float,
    in_crash: bool,
):
    """Exact twin of cwic_vc_resolve_single_position in CWIC_Venture_Capital_Engine.txt.

    roll is in 0..999.
    Returns (outcome, new_stage, new_mark, followon_open, payout_cash).
    outcome: 'wo', 'down', 'flat', 'up', 'ma', 'ipo'
    """
    # Write-off probability in per-mille (0..1000) per quarter
    if stage == 1:
        wo_prob = 205 - quality * 24 - hub_level * 6
    elif stage == 2:
        wo_prob = 155 - quality * 18 - hub_level * 4
    elif stage == 3:
        wo_prob = 100 - quality * 12
    else:
        wo_prob = 55 - quality * 6

    if tag == 1:  # Dual-use defense contract floor
        wo_prob -= 25
    elif tag == 2:  # Covert proprietary state-backed floor
        wo_prob -= 55

    if in_crash and bubble == 1:
        wo_prob += 290
    elif in_crash:
        wo_prob += 65
    elif climate < 45:
        wo_prob += 30

    wo_prob = max(15, min(700, wo_prob))

    # IPO probability (only from stage 3 or 4, or stage 2 during Era 6 Mania with age >= 3)
    ipo_prob = 0
    if stage == 4:
        ipo_prob = 140 + quality * 30 + (85 if era == 6 else 0)
    elif stage == 3:
        ipo_prob = 45 + quality * 18 + (65 if era == 6 else 0)
    elif stage == 2 and era == 6 and age_q >= 3:
        ipo_prob = 45 + quality * 12
    if in_crash:
        ipo_prob = int(ipo_prob * 0.20)
    if tag == 2:
        ipo_prob = 0  # Covert proprietaries do not IPO publicly

    # M&A probability (from stage 2+, or stage 1 age >= 4)
    ma_prob = 0
    if stage >= 2:
        ma_prob = 75 + quality * 12 + (45 if tag == 2 else 0)
    elif age_q >= 4:
        ma_prob = 45 + quality * 8
    if in_crash and bubble == 1:
        ma_prob = int(ma_prob * 0.35)

    # Up-round probability (only stages 1..3)
    up_prob = 0
    if stage < 4:
        up_prob = 125 + quality * 30 + hub_level * 10 + (35 if climate > 65 else 0)
        if in_crash:
            up_prob = int(up_prob * 0.40)

    # Down-round probability
    down_prob = 85 + (130 if in_crash else 0) + (45 if climate < 45 else 0) - quality * 10
    down_prob = max(25, down_prob)

    # Force resolution after 24 quarters (6 years) so stakes don't linger forever
    if age_q >= 24:
        if quality >= 3 and not (in_crash and bubble == 1):
            if tag == 2:
                return ("ma", stage, mark, 0, round(mark * 1.25, 3))
            mult = (1.15 + quality * 0.25) * ipo_heat
            return ("ipo", 4, mark, 0, round(mark * mult, 3))
        elif quality == 2:
            return ("ma", stage, mark, 0, round(mark * 0.95, 3))
        else:
            return ("wo", stage, 0.0, 0, 0.0)

    c_wo = wo_prob
    c_ipo = c_wo + ipo_prob
    c_ma = c_ipo + ma_prob
    c_up = c_ma + up_prob
    c_down = c_up + down_prob

    if roll < c_wo:
        return ("wo", stage, 0.0, 0, 0.0)
    if roll < c_ipo:
        # Power-law IPO exit multiplier applied to current mark (compounded with earlier up-rounds)
        base_mult = 0.85 + quality * 0.25
        if quality == 4 and (roll % 6 == 0):
            base_mult *= 1.85  # Generational home-run unicorn tail
        payout = round(mark * base_mult * ipo_heat, 3)
        return ("ipo", 4, mark, 0, payout)
    if roll < c_ma:
        ma_mult = 0.90 + quality * 0.16
        if tag == 2:
            ma_mult = 1.15 + quality * 0.12
        payout = round(mark * ma_mult, 3)
        return ("ma", stage, mark, 0, payout)
    if roll < c_up:
        markup = 1.18 + quality * 0.12 + (0.15 if era == 6 else 0.0)
        new_mark = round(mark * markup, 3)
        return ("up", min(4, stage + 1), new_mark, 1, 0.0)
    if roll < c_down:
        haircut = 0.50 if (in_crash and bubble == 1) else 0.76
        new_mark = round(max(cost * 0.15, mark * haircut), 3)
        return ("down", stage, new_mark, 0, 0.0)
    return ("flat", stage, mark, 0, 0.0)


def simulate_campaign(seed: int, cfg: dict):
    """Run a 1949-2004 USA LP campaign investing steadily across eras."""
    rng = max(1, (seed * 1009 + 77) % 1999993)
    eras = [(date_to_week(e["start"]), e) for e in cfg["eras"]]
    deals = cfg["historical_deals"]
    deal_idx = 0
    positions = []

    total_cost = 0.0
    total_payout = 0.0
    cnt_ipo = 0
    cnt_ma = 0
    cnt_wo = 0
    crash_wo = 0

    w_start = date_to_week("1949-06-01")
    w_end = date_to_week("2004-12-31")
    w_crash_start = date_to_week("2000-03-10")
    w_crash_end = date_to_week("2002-10-09")

    for w in range(w_start, w_end + 1, 13):
        era_obj = eras[0][1]
        for ew, eo in eras:
            if w >= ew:
                era_obj = eo
        era = era_obj["id"]
        in_crash = w_crash_start <= w <= w_crash_end
        climate = 26 if in_crash else era_obj["base_climate"]
        ipo_heat = 0.50 if in_crash else era_obj["base_ipo_heat"]
        hub_level = 1 if era == 1 else (2 if era <= 3 else 3)

        # Invest in 1 due historical or procedural deal if room (< 12)
        while deal_idx < len(deals) and date_to_week(deals[deal_idx]["start"]) <= w:
            d = deals[deal_idx]
            deal_idx += 1
            if len(positions) < 12:
                ticket = round(d["usd_m"] * 0.005 * (0.65 if d["tag"] == 2 else 1.0), 3)
                positions.append({
                    "stage": d["stage"],
                    "quality": d["quality"],
                    "tag": d["tag"],
                    "bubble": d["bubble"],
                    "age": 0,
                    "cost": ticket,
                    "mark": ticket,
                })
                total_cost += ticket

        # Also add 1 procedural deal every other quarter if room
        if len(positions) < 10:
            rng = step_lehmer(rng)
            q = 1 + (rng % 4)
            bubble = 1 if (era == 6 and (rng % 3 != 0)) else 0
            ticket = 0.150
            positions.append({
                "stage": 1,
                "quality": q,
                "tag": 0,
                "bubble": bubble,
                "age": 0,
                "cost": ticket,
                "mark": ticket,
            })
            total_cost += ticket

        # Resolve active positions
        survivors = []
        for pos in positions:
            pos["age"] += 1
            rng = step_lehmer(rng)
            roll = rng % 1000
            out, stg, mk, fo, pay = resolve_quarter_step(
                roll, pos["stage"], pos["quality"], pos["tag"], pos["bubble"],
                era, climate, ipo_heat, hub_level, pos["age"], pos["cost"], pos["mark"], in_crash
            )
            if out == "wo":
                cnt_wo += 1
                if in_crash:
                    crash_wo += 1
            elif out == "ipo":
                cnt_ipo += 1
                total_payout += pay
            elif out == "ma":
                cnt_ma += 1
                total_payout += pay
            else:
                pos["stage"] = stg
                pos["mark"] = mk
                survivors.append(pos)
        positions = survivors

    # Mark remaining open stakes at end of 2004
    open_mark = sum(p["mark"] for p in positions)
    exits = max(1, cnt_ipo + cnt_ma + cnt_wo)
    return {
        "moic": (total_payout + open_mark) / max(0.001, total_cost),
        "realised_moic": total_payout / max(0.001, total_cost),
        "wo_rate": cnt_wo / exits,
        "ipo_rate": cnt_ipo / exits,
        "ma_rate": cnt_ma / exits,
        "crash_wo": crash_wo,
    }


def main():
    cfg = json.loads(DATA.read_text(encoding="utf-8"))
    results = [simulate_campaign(s, cfg) for s in range(1, 201)]
    print(f"200-seed 1949-2004 VC Monte Carlo:")
    print(f"  Total MOIC    : mean={statistics.mean(r['moic'] for r in results):.2f}x  median={statistics.median(r['moic'] for r in results):.2f}x")
    print(f"  Realised MOIC : mean={statistics.mean(r['realised_moic'] for r in results):.2f}x")
    print(f"  Write-Off Rate: {100 * statistics.mean(r['wo_rate'] for r in results):.1f}%")
    print(f"  M&A Rate      : {100 * statistics.mean(r['ma_rate'] for r in results):.1f}%")
    print(f"  IPO Rate      : {100 * statistics.mean(r['ipo_rate'] for r in results):.1f}%")
    print(f"  Crash W-O/run : {statistics.mean(r['crash_wo'] for r in results):.2f}")


if __name__ == "__main__":
    main()
