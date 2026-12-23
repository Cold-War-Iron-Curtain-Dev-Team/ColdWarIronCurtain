"""Quarterly venture transitions, calendar and nominal portfolio comparisons."""

import datetime as dt
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "stock_market"))

import fixedpoint as fp  # noqa: E402
import vehicle_reference as vehicles  # noqa: E402

DATA = HERE / "data" / "deals.json"
EPOCH_ORDINAL = dt.date(1945, 5, 21).toordinal()


def date_to_week(iso_date: str) -> int:
    y, m, d = (int(x) for x in iso_date.split("-"))
    return max(0, (dt.date(y, m, d).toordinal() - EPOCH_ORDINAL) // 7)


def quarter_year(week: int) -> int:
    """Calendar year of a venture quarter.

    A stock week starts on Monday. The 1 January 1980 bookmark falls in the week whose Monday is
    31 December 1979, and the game's year that day is 1980. Thursday sits in the year the quarter is played.
    """
    return dt.date.fromordinal(EPOCH_ORDINAL + 7 * week + 4).year


def raise_player_fund(year, fund_year, extra, era_id):
    """The country's own fund after one quarter in this calendar year.

    Era 4 and later are the partnership instrument. A fund lasts ten years from its raise year, plus any
    extra years. The reference campaign takes none. Before that era the book has no fund.
    """
    if era_id < 4:
        return fund_year, extra
    if fund_year <= 0 or year >= fund_year + 10 + extra:
        return year, 0
    return fund_year, extra


def player_investing(year, fund_year):
    """New companies are open before any fund, and for five years counting the raise year."""
    if fund_year <= 0:
        return True
    return year < fund_year + 5


def player_exit_scale(raised):
    """Design factor, in the game's fixed point, for a player stake opened by the fund of this year.

    Zero when that year is not in the vintage table, and for a stake opened with no fund.
    """
    return vehicles.vintage_factors().get(int(raised), 0)


def scale_player_exit(cash, raised):
    """A finished exit of the player's stake. A write-off stays 0. Marks are not passed here."""
    scale = player_exit_scale(raised)
    if not scale or not cash:
        return cash
    return cash * (scale / fp.SCALE)


def step_lehmer(rng: int) -> int:
    """Exact Schrage-method step matching cwic_vc_step_rng (modulus 1999993, a=1412, q=1416, r=601)."""
    low = rng % 1416
    high = (rng // 1416) * 601
    nxt = low * 1412 - high
    if nxt < 0:
        nxt += 1999993
    return nxt


def generated_ticket(base_usd_m: float, era: dict) -> float:
    """Million-dollar cheque for a generated offer.

    cheque_scale and ticket_min are design knobs. They put an early generated
    cheque near the opened order of magnitude (tens to a few hundreds of
    thousands of dollars before 1958) and leave the 1995 mania scale alone.
    They are not a measured median round.
    """
    raw = base_usd_m * float(era["val_mult"]) * float(era["cheque_scale"])
    thousandths = int(raw * 1000 + (0.5 if raw >= 0 else -0.5))
    ticket = thousandths / 1000
    return min(350.0, max(float(era["ticket_min"]), ticket))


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
    vote: int = 0,
    tail: float = 1.85,
    signal: float = 0.0,
    venue_open: bool = True,
    project: bool = False,
):
    """Mirror cwic_vc_company_quarter and cwic_vc_apply_company.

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
        ipo_prob *= 0.20
    signal = min(2.0, max(-2.0, signal))
    ipo_prob = int(ipo_prob * (1 + 0.15 * signal) + 1e-8)
    if tag == 2 or not venue_open or project:
        ipo_prob = 0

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

    if vote > 0:
        wo_prob = max(10, wo_prob - 30)
        up_prob = int(up_prob * 0.75)
    elif vote < 0:
        wo_prob += 28
        up_prob = up_prob * 140 // 100
    # The six-year rule selects an outcome, then uses the ordinary payout formula.
    if age_q >= 24:
        if quality >= 3 and not (in_crash and bubble):
            forced = "ma" if tag == 2 or not venue_open or project else "ipo"
        elif quality == 2:
            forced = "ma"
        else:
            forced = "wo"
    else:
        forced = None

    c_wo = wo_prob
    c_ipo = c_wo + ipo_prob
    c_ma = c_ipo + ma_prob
    c_up = c_ma + up_prob
    c_down = c_up + down_prob

    if forced == "wo" or (forced is None and roll < c_wo):
        return ("wo", stage, 0.0, 0, 0.0)
    if forced == "ipo" or (forced is None and roll < c_ipo):
        # Power-law IPO exit multiplier applied to current mark (compounded with earlier up-rounds)
        base_mult = 0.85 + quality * 0.25
        if quality == 4 and (roll % 6 == 0):
            # Design tail, not a historical multiple. Early eras use 1 so one
            # named holding, not every quality-4 listing, carries the profit.
            base_mult *= tail
        payout = round(mark * base_mult * ipo_heat * (1 + 0.075 * signal), 3)
        return ("ipo", 4, mark, 0, payout)
    if forced == "ma" or (forced is None and roll < c_ma):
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


def schedule(cfg, start="1949-05-23", covert=True, iqt=True):
    """All hosts available. Named offers run at most four quarters, earliest deadline first."""
    windows = []
    for deal in cfg["historical_deals"]:
        if (deal["tag"] == 2 and not covert) or (deal["id"] == 50 and not iqt):
            continue
        first = max(date_to_week(deal["start"]), date_to_week(cfg["hubs"][deal["hub"]]["unlock"]))
        last = date_to_week(deal["end"])
        if deal["tag"] == 2:
            last = min(last, 1548)
        if deal["id"] == 50:
            first = max(first, 2805)
        windows.append((last, deal["id"], first, deal))
    windows.sort()
    active, seen = [], set()
    for w in range(date_to_week(start), date_to_week(cfg["coverage_end"])+1, 13):
        active = [(end, d) for end, d in active if w <= end]
        new = []
        for last, did, first, d in windows:
            if len(active) == 6 or len(new) == 2:
                break
            if first <= w <= last and did not in seen:
                active.append((min(last, w+51), d))
                seen.add(did)
                new.append(d)
        yield w, [d for _, d in active], new


def climate_for(era, week, jitter):
    base, heat = era["base_climate"], era["base_ipo_heat"]
    if 2036 <= week < 2115:
        base -= 22
        heat *= 0.72
    if 2859 <= week < 2994:
        base, heat = 24, 0.50
    elif week >= 2994:
        base, heat = 62, 1.15
    return max(10, min(98, base+jitter)), heat


def simulate_campaign(seed, cfg, strategy="automatic", start="1949-05-23", timeline=None):
    """Comparative sovereign fund, unconstrained cash, one investor. Not an engine replay.

    All hosts and historical channels open on schedule. Buy newly offered issues and
    one generated company each quarter, up to the position cap, while the country's own
    fund is in its five investing years. From the partnership era that fund lasts ten
    years and the next one is raised the year after. A finished exit of a stake whose
    fund was raised in a measured vintage is multiplied by that year's factor. Marks
    are not. Measure nominal ticket returns, excluding research rewards. Domestic
    concentrates on the USA. Diversified caps new commitments in any single hub at
    four simultaneous stakes. The campaign takes no extension.
    """
    rng = max(1, (seed * 1009 + 77) % 1999993)

    def draw():
        nonlocal rng
        rng = step_lehmer(rng)
        return rng % 1000

    eras = [(date_to_week(e["start"]), e) for e in cfg["eras"]]
    unlocks = [date_to_week(h["unlock"]) for h in cfg["hubs"]]
    types = {p["id"]: p for p in cfg["procedural_archetypes"]}
    opens = {k: date_to_week(max(d.get("unlock", "1949-01-01"), cfg["sectors"][d["sector"]]["unlock"]))
             for k, d in types.items()}
    positions = []
    counts = dict(ipo=0, ma=0, wo=0, crash=0)
    total_cost = proceeds = 0.0
    fund_year = extra = 0
    for w, board, new in (timeline if timeline is not None else schedule(cfg, start)):
        era = next(e for ew, e in reversed(eras) if ew <= w)
        year = quarter_year(w)
        fund_year, extra = raise_player_fund(year, fund_year, extra, era["id"])
        climate, heat = climate_for(era, w, draw() % 15 - 7)
        crash = 2859 <= w < 2994
        survivors = []
        for pos in positions:
            d = pos["deal"]
            if d["tag"] == 2 and w >= 1549:
                proceeds += pos["mark"] * 0.65
                continue
            pos["age"] += 1
            vote = 0
            if pos["managed"] and pos["age"] % 4 == 1:
                vote = 1 if climate < 55 else -1
                pos["mark"] *= 0.98 if vote > 0 else 1.04
            level = 1 if era["id"] == 1 else min(3, 1 + (w-unlocks[d["hub"]])//520)
            outcome, pos["stage"], pos["mark"], _, cash = resolve_quarter_step(
                draw(), pos["stage"], d["quality"], d["tag"], d["bubble"], era["id"],
                climate, heat, level, pos["age"], pos["cost"], pos["mark"], crash, vote,
                tail=era["tail"])
            if outcome in ("wo", "ipo", "ma"):
                counts[outcome] += 1
                counts["crash"] += int(crash and outcome == "wo")
                proceeds += scale_player_exit(cash, pos["raised"])
            else:
                survivors.append(pos)
        positions = survivors
        hubs = [i for i, first in enumerate(unlocks) if first <= w]
        random_offers = []
        for _ in range(max(2, 6-len(board))):
            hub = hubs[draw() % len(hubs)]
            r = draw()
            k = 101 + r % 24
            if w < opens[k] or (k == 112 and w >= 1549):
                k = 113
            if era["id"] == 6 and r < 350:
                k = 110 if r < 175 else 109
            p = types[k]
            stage = 2 if draw() > 650 else 1
            r = draw()
            q = 1 + sum(r > threshold for threshold in (320, 660, 880))
            random_offers.append(dict(hub=0 if p["tag"] == 2 else hub, tag=p["tag"], stage=stage, quality=q,
                                      bubble=int(era["id"] == 6 and p["sector"] == 4),
                                      usd_m=generated_ticket(p["base_usd_m"], era)))
        if strategy == "domestic":
            random_offers = [d for d in random_offers if d["hub"] == 0]
        # The offer rolls above still run in a harvest year. Only the purchase waits.
        if player_investing(year, fund_year):
            for d in new + random_offers[:1]:
                if len(positions) >= cfg["caps"]["max_positions"]:
                    break
                if strategy == "domestic" and d["hub"] != 0:
                    continue
                if strategy == "diversified" and sum(p["deal"]["hub"] == d["hub"] for p in positions) >= 4:
                    continue
                mark = d["usd_m"] * (0.65 if d["tag"] == 2 else 1)
                cost = mark * (1.015 if d["hub"] == 0 else 1.025)
                total_cost += cost
                managed = strategy == "managed" and sum(p["managed"] for p in positions) < 3
                positions.append(dict(deal=d, stage=d["stage"], cost=cost, age=0, mark=mark,
                                       managed=managed, raised=fund_year))
    exits = max(1, counts["wo"] + counts["ipo"] + counts["ma"])
    return dict(moic=(proceeds + sum(p["mark"] for p in positions))/total_cost,
                realised_moic=proceeds/total_cost, wo_rate=counts["wo"]/exits,
                ipo_rate=counts["ipo"]/exits, ma_rate=counts["ma"]/exits, crash_wo=counts["crash"])


def main():
    cfg = json.loads(DATA.read_text(encoding="utf-8"))
    print("500 seeds per strategy. Nominal proceeds plus carrying value, all eligible hosts.")
    for start in ("1949-05-23", "1980-01-01"):
        timeline = list(schedule(cfg, start))
        print(start, sum(len(new) for _, _, new in timeline), "historical offers")
        for strategy in ("automatic", "managed", "domestic", "diversified"):
            runs = [simulate_campaign(s, cfg, strategy, start, timeline) for s in range(1, 501)]
            print(strategy, *[f"{k}={statistics.mean(r[k] for r in runs):.4f}" for k in runs[0]])


if __name__ == "__main__":
    main()
