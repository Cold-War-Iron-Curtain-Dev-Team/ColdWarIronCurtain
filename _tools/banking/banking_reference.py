"""Exact HOI4 fixed-point reference twin for CWIC_Banking_Engine.txt and CWIC_Banking_API.txt.

Every arithmetic operation mirrors the hand-written HOI4 script in fixed-point hundred-thousandths
(SCALE = 100000, truncation toward zero, 64-bit signed wrap) via _tools/stock_market/fixedpoint.py.
Keep this file and CWIC_Banking_Engine.txt in lockstep; test_banking.py asserts bit-for-bit parity.
"""
import json
import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stock_market"))
import fixedpoint as fp  # noqa: E402

DATA = HERE / "data" / "banking.json"
ONE = fp.SCALE


def load(path=DATA):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def literal(value):
    text = f"{float(value):.5f}".rstrip("0").rstrip(".")
    return text if text not in ("", "-0") else "0"


def raw(value):
    return fp.raw(literal(value))


def _by_code(pack):
    return {row["code"]: row for row in pack["regimes"]}


@dataclass
class BankState:
    initialized: bool = False
    regime: int = 0
    policy_rate: int = 0
    reserve_ratio: int = 0
    real_rate: int = 0
    stance: int = 0
    deposits: int = 0
    credit: int = 0
    capital: int = 0
    car_pct: int = 0
    npl_pct: int = 0
    liquidity_pct: int = 0
    credit_impulse: int = 0
    stress_tier: int = 0
    policy_cooldown_day: int = 0
    support_day: int = 0
    mod_build: int = 0
    mod_ic: int = 0
    mod_stab: int = 0
    mod_cg: int = 0
    money: int = 0
    economy_enabled: bool = True

    def as_vars(self):
        return {
            "cwic_bank_regime": self.regime,
            "cwic_bank_policy_rate": self.policy_rate,
            "cwic_bank_reserve_ratio": self.reserve_ratio,
            "cwic_bank_real_rate": self.real_rate,
            "cwic_bank_stance": self.stance,
            "cwic_bank_deposits": self.deposits,
            "cwic_bank_credit": self.credit,
            "cwic_bank_capital": self.capital,
            "cwic_bank_car_pct": self.car_pct,
            "cwic_bank_npl_pct": self.npl_pct,
            "cwic_bank_liquidity_pct": self.liquidity_pct,
            "cwic_bank_credit_impulse": self.credit_impulse,
            "cwic_bank_stress_tier": self.stress_tier,
            "cwic_bank_policy_cooldown_day": self.policy_cooldown_day,
            "cwic_bank_mod_build": self.mod_build,
            "cwic_bank_mod_ic": self.mod_ic,
            "cwic_bank_mod_stab": self.mod_stab,
            "cwic_bank_mod_cg": self.mod_cg,
            "currentMoney": self.money,
        }


def classify_regime(x_axis, y_axis, has_x=True):
    """Map CWIC economic_x_axis / economic_y_axis to banking regime 1..4 (raw counts)."""
    if not has_x:
        return 4 * ONE
    if x_axis < 7 * ONE:
        return 1 * ONE
    if x_axis < 13 * ONE:
        return 2 * ONE
    if x_axis < 19 * ONE:
        if y_axis < 7 * ONE:
            return 2 * ONE
        return 3 * ONE
    return 4 * ONE


def _regime_defaults(pack, regime_raw):
    code = regime_raw // ONE
    row = _by_code(pack).get(code, _by_code(pack)[4])
    return {
        "depth": raw(row["deposit_gdp_ratio"]["value"]),
        "car": raw(row["init_car_pct"]["value"]),
        "npl": raw(row["init_npl_pct"]["value"]),
        "liq": raw(row["init_liquidity_pct"]["value"]),
        "rate": raw(row["init_policy_rate_pct"]["value"]),
        "reserve": raw(row["init_reserve_ratio_pct"]["value"]),
        "trans": raw(row["rate_transmission"]["value"]),
        "npl_sens": raw(row["npl_sensitivity"]["value"]),
        "npl_base": raw(row["npl_baseline_pct"]["value"]),
    }


def sync_stress_and_modifiers(pack, state):
    """Recompute CAR, stress tier, monetary stance, and dynamic modifier outputs."""
    credit_floor = fp.at_least(state.credit, raw("0.04"))
    car_num = fp.multiply(state.capital, 100 * ONE)
    state.car_pct = fp.clamp(fp.divide(car_num, credit_floor), 0, 50 * ONE)

    tiers = {row["tier"]: row for row in pack["stress_tiers"]}
    t3, t2, t1 = tiers[3], tiers[2], tiers[1]
    if (state.car_pct < raw(t3["car_below"])
            or not (state.npl_pct < raw(t3["npl_at_least"]))
            or state.liquidity_pct < raw(t3["liquidity_below"])):
        tier = 3
    elif (state.car_pct < raw(t2["car_below"])
          or not (state.npl_pct < raw(t2["npl_at_least"]))
          or state.liquidity_pct < raw(t2["liquidity_below"])):
        tier = 2
    elif (state.car_pct < raw(t1["car_below"])
          or not (state.npl_pct < raw(t1["npl_at_least"]))
          or state.liquidity_pct < raw(t1["liquidity_below"])):
        tier = 1
    else:
        tier = 0
    state.stress_tier = tier * ONE

    if tier >= 3 or not (state.policy_rate < 15 * ONE):
        state.stance = 4 * ONE
    elif not (state.real_rate < 4 * ONE):
        state.stance = 3 * ONE
    elif not (state.real_rate > 0):
        state.stance = 1 * ONE
    else:
        state.stance = 2 * ONE

    mods = tiers[tier]["modifiers"]
    impulse_adj = fp.multiply(state.credit_impulse, raw("0.002"))
    impulse_adj = fp.clamp(impulse_adj, raw("-0.02"), raw("0.02"))
    state.mod_build = fp.add(raw(mods["build"]), impulse_adj)
    state.mod_ic = raw(mods["ic"])
    state.mod_stab = raw(mods["stab"])
    state.mod_cg = raw(mods["cg"])


def init_country(pack, state, gdp, office_parks, x_axis, y_axis, inflation_mom, has_x=True):
    if state.initialized:
        return
    state.regime = classify_regime(x_axis, y_axis, has_x=has_x)
    d = _regime_defaults(pack, state.regime)

    gdp_safe = fp.clamp(gdp, raw("0.1"), raw("100000"))
    office_clamped = fp.clamp(office_parks, 0, 50 * ONE)
    office_bonus = fp.add(ONE, fp.multiply(office_clamped, raw("0.01")))

    dep = fp.multiply(gdp_safe, d["depth"])
    dep = fp.multiply(dep, office_bonus)
    state.deposits = fp.clamp(dep, raw("0.05"), raw("100000"))

    state.policy_rate = d["rate"]
    state.reserve_ratio = d["reserve"]
    state.liquidity_pct = d["liq"]
    state.npl_pct = d["npl"]
    state.car_pct = d["car"]

    lendable_frac = fp.divide(fp.subtract(100 * ONE, state.reserve_ratio), 100 * ONE)
    lendable_frac = fp.clamp(lendable_frac, raw("0.2"), raw("0.98"))
    credit = fp.multiply(state.deposits, lendable_frac)
    credit = fp.multiply(credit, raw("0.85"))
    state.credit = fp.clamp(credit, raw("0.04"), raw("100000"))

    cap = fp.multiply(state.credit, state.car_pct)
    cap = fp.divide(cap, 100 * ONE)
    state.capital = fp.clamp(cap, raw("0.005"), raw("50000"))

    infl_yoy = fp.clamp(fp.multiply(inflation_mom, 1200 * ONE), -20 * ONE, 200 * ONE)
    state.real_rate = fp.subtract(state.policy_rate, infl_yoy)
    state.credit_impulse = 0
    state.policy_cooldown_day = 0

    sync_stress_and_modifiers(pack, state)
    state.initialized = True


def monthly_pulse(pack, state, gdp, office_parks, x_axis, y_axis, inflation_mom,
                  has_x=True, at_war=False, in_default=False):
    if not state.economy_enabled:
        return
    if not state.initialized:
        init_country(pack, state, gdp, office_parks, x_axis, y_axis, inflation_mom, has_x=has_x)
        return

    state.regime = classify_regime(x_axis, y_axis, has_x=has_x)
    d = _regime_defaults(pack, state.regime)

    gdp_safe = fp.clamp(gdp, raw("0.1"), raw("100000"))
    office_clamped = fp.clamp(office_parks, 0, 50 * ONE)
    office_bonus = fp.add(ONE, fp.multiply(office_clamped, raw("0.01")))
    target_dep = fp.multiply(fp.multiply(gdp_safe, d["depth"]), office_bonus)
    target_dep = fp.clamp(target_dep, raw("0.05"), raw("100000"))
    dep_step = fp.multiply(fp.subtract(target_dep, state.deposits), raw("0.1"))
    state.deposits = fp.clamp(fp.add(state.deposits, dep_step), raw("0.05"), raw("100000"))

    infl_yoy = fp.clamp(fp.multiply(inflation_mom, 1200 * ONE), -20 * ONE, 200 * ONE)
    state.real_rate = fp.subtract(state.policy_rate, infl_yoy)

    rate_term = fp.multiply(fp.subtract(2 * ONE, state.real_rate), d["trans"])
    res_term = fp.multiply(fp.subtract(10 * ONE, state.reserve_ratio), raw("0.15"))
    target_imp = fp.clamp(fp.add(rate_term, res_term), -10 * ONE, 10 * ONE)
    imp_step = fp.multiply(fp.subtract(target_imp, state.credit_impulse), raw("0.25"))
    state.credit_impulse = fp.clamp(fp.add(state.credit_impulse, imp_step), -10 * ONE, 10 * ONE)

    cap_frac = fp.clamp(fp.divide(fp.subtract(100 * ONE, state.reserve_ratio), 100 * ONE), raw("0.2"), raw("0.98"))
    util = fp.clamp(fp.add(raw("0.85"), fp.multiply(state.credit_impulse, raw("0.015"))), raw("0.45"), raw("0.98"))
    target_credit = fp.clamp(fp.multiply(fp.multiply(state.deposits, cap_frac), util), raw("0.04"), raw("100000"))
    credit_step = fp.multiply(fp.subtract(target_credit, state.credit), raw("0.1"))
    state.credit = fp.clamp(fp.add(state.credit, credit_step), raw("0.04"), raw("100000"))

    npl_delta = fp.multiply(fp.subtract(d["npl_base"], state.npl_pct), raw("0.08"))
    if state.real_rate > 6 * ONE:
        rr_stress = fp.multiply(fp.multiply(fp.subtract(state.real_rate, 6 * ONE), raw("0.06")), d["npl_sens"])
        npl_delta = fp.add(npl_delta, rr_stress)
    if infl_yoy > 12 * ONE:
        inf_stress = fp.multiply(fp.multiply(fp.subtract(infl_yoy, 12 * ONE), raw("0.02")), d["npl_sens"])
        npl_delta = fp.add(npl_delta, inf_stress)
    if at_war:
        npl_delta = fp.add(npl_delta, fp.multiply(raw("0.15"), d["npl_sens"]))
    if in_default:
        npl_delta = fp.add(npl_delta, fp.multiply(raw("0.6"), d["npl_sens"]))
    state.npl_pct = fp.clamp(fp.add(state.npl_pct, npl_delta), 0, 60 * ONE)

    nim_gain = fp.multiply(state.credit, raw("0.0015"))
    npl_loss = fp.multiply(fp.multiply(state.credit, fp.divide(state.npl_pct, 100 * ONE)), raw("0.025"))
    state.capital = fp.clamp(fp.subtract(fp.add(state.capital, nim_gain), npl_loss), raw("0.001"), raw("50000"))

    target_liq = fp.subtract(fp.add(state.reserve_ratio, 6 * ONE), fp.multiply(state.npl_pct, raw("0.25")))
    target_liq = fp.clamp(target_liq, ONE, 50 * ONE)
    liq_step = fp.multiply(fp.subtract(target_liq, state.liquidity_pct), raw("0.2"))
    state.liquidity_pct = fp.clamp(fp.add(state.liquidity_pct, liq_step), raw("0.5"), 60 * ONE)

    sync_stress_and_modifiers(pack, state)


def step_policy_rate(pack, state, delta_raw, num_days):
    if not state.economy_enabled or not state.initialized:
        return False
    if state.policy_cooldown_day > num_days:
        return False
    pb = pack["policy_bounds"]
    new_rate = fp.clamp(fp.add(state.policy_rate, delta_raw), raw(pb["rate_min"]["value"]), raw(pb["rate_max"]["value"]))
    if new_rate == state.policy_rate:
        return False
    diff = fp.subtract(new_rate, state.policy_rate)
    state.policy_rate = new_rate
    state.real_rate = fp.add(state.real_rate, diff)
    state.policy_cooldown_day = fp.add(num_days, raw(pb["cooldown_days"]["value"]))
    sync_stress_and_modifiers(pack, state)
    return True


def step_reserve_ratio(pack, state, delta_raw, num_days):
    if not state.economy_enabled or not state.initialized:
        return False
    if state.policy_cooldown_day > num_days:
        return False
    pb = pack["policy_bounds"]
    new_res = fp.clamp(fp.add(state.reserve_ratio, delta_raw), raw(pb["reserve_min"]["value"]), raw(pb["reserve_max"]["value"]))
    if new_res == state.reserve_ratio:
        return False
    state.reserve_ratio = new_res
    state.policy_cooldown_day = fp.add(num_days, raw(pb["cooldown_days"]["value"]))
    sync_stress_and_modifiers(pack, state)
    return True


def recapitalize(pack, state, amount_b_raw, num_days=0):
    """Match the support gate, including the separate cooldown and strict cash surplus."""
    cap = min(fp.divide(state.deposits, 100 * ONE), 500 * ONE)
    cost = amount_b_raw
    if (not state.initialized or not state.economy_enabled or state.stress_tier == 0
            or state.support_day > num_days or not 0 < cost <= cap or state.money <= cost):
        return False
    state.money = fp.subtract(state.money, cost)
    state.support_day = num_days + raw(pack["policy_bounds"]["cooldown_days"]["value"])
    state.capital = fp.clamp(fp.add(state.capital, cost), raw("0.001"), raw("50000"))
    dep_floor = fp.at_least(state.deposits, raw("0.05"))
    liq_boost = fp.clamp(fp.divide(fp.multiply(cost, 100 * ONE), dep_floor), 0, 20 * ONE)
    state.liquidity_pct = fp.clamp(fp.add(state.liquidity_pct, liq_boost), raw("0.5"), 60 * ONE)
    state.npl_pct = fp.clamp(fp.subtract(state.npl_pct, fp.multiply(fp.divide(cost, cap), raw("1.5"))), 0, 60 * ONE)
    sync_stress_and_modifiers(pack, state)
    return True


def apply_shock(pack, state, npl_delta, liq_delta, cap_delta_pct):
    if not state.initialized:
        return False
    state.npl_pct = fp.clamp(fp.add(state.npl_pct, npl_delta), 0, 60 * ONE)
    state.liquidity_pct = fp.clamp(fp.add(state.liquidity_pct, liq_delta), raw("0.5"), 60 * ONE)
    if cap_delta_pct != 0:
        cap_mult = fp.clamp(fp.add(ONE, fp.divide(cap_delta_pct, 100 * ONE)), raw("0.1"), 3 * ONE)
        state.capital = fp.clamp(fp.multiply(state.capital, cap_mult), raw("0.001"), raw("50000"))
    sync_stress_and_modifiers(pack, state)
    return True


def assess_host(x_axis, y_axis, has_x=True, has_civil_war=False, in_default=False):
    """Generalized Taiga JRD host appraisal returning score in -15..+5 (raw counts)."""
    if not has_x:
        score = 0
    elif x_axis == 24 * ONE:
        score = 5 * ONE
    elif x_axis > 19 * ONE:
        score = -10 * ONE
    elif x_axis < 7 * ONE and y_axis < 7 * ONE:
        score = -5 * ONE
    elif x_axis > 12 * ONE:
        score = 5 * ONE
    else:
        score = 0
    if has_civil_war or in_default:
        score = fp.subtract(score, 10 * ONE)
    return fp.clamp(score, -15 * ONE, 5 * ONE)


def quote_syndicate(pack, budget_m, base_term, partner_count, host_score):
    """Generalized Taiga JRD co-financing quote (millions UI, billions currentMoney)."""
    sd = pack["syndicate_defaults"]
    partners = fp.clamp(fp.round_whole(partner_count), 0, raw(sd["max_partners"]["value"]))
    private_pct = fp.multiply(partners, raw(sd["partner_share_pct"]["value"]))
    public_pct = fp.subtract(100 * ONE, private_pct)
    private_m = fp.divide(fp.multiply(budget_m, private_pct), 100 * ONE)
    public_m = fp.subtract(budget_m, private_m)
    public_b = fp.divide(public_m, 1000 * ONE)
    days = fp.add(base_term, fp.multiply(partners, raw(sd["partner_term_days"]["value"])))
    chance = fp.add(raw(sd["base_chance_pct"]["value"]), fp.multiply(partners, raw(sd["partner_chance_bonus_pct"]["value"])))
    chance = fp.clamp(fp.add(chance, host_score), 5 * ONE, 95 * ONE)
    spread = fp.subtract(raw(sd["base_spread_pct"]["value"]), fp.multiply(partners, raw(sd["partner_spread_discount_pct"]["value"])))
    spread = fp.clamp(fp.subtract(spread, fp.multiply(host_score, raw("0.1"))), raw("0.5"), 10 * ONE)
    return {
        "cwic_bk_syn_partners": partners,
        "cwic_bk_syn_private_pct": private_pct,
        "cwic_bk_syn_public_pct": public_pct,
        "cwic_bk_syn_private_m": private_m,
        "cwic_bk_syn_public_m": public_m,
        "cwic_bk_syn_public_b": public_b,
        "cwic_bk_syn_days": days,
        "cwic_bk_syn_chance": chance,
        "cwic_bk_syn_spread_pct": spread,
    }


@dataclass(frozen=True)
class CommercialCapacity:
    """Independent single-bank check. Inputs and outputs use scaled millions."""
    ceiling: int
    business: int = 0
    held: int = 0
    arrears: int = 0
    government: int = 0
    foreign: int = 0

    def available(self, domestic_percent, protected_percent, solvent=True):
        allocated = self.business + self.held + self.arrears
        free = max(0, self.ceiling - allocated - self.government - self.foreign)
        domestic = fp.multiply(fp.multiply(self.ceiling, raw(.01)), domestic_percent)
        reserve = fp.multiply(fp.multiply(domestic, raw(.01)), protected_percent)
        foreign_limit = self.ceiling - domestic - self.foreign
        public = max(0, free - max(0, reserve - allocated))
        if not solvent:
            free = public = 0
        return free, public, min(free, max(0, foreign_limit)), max(0, -foreign_limit)


def commercial_collection(amount, monthly_growth):
    """Return cash recovered and the write-off after up to 24 months."""
    balance = amount
    for age, growth in enumerate(monthly_growth, 1):
        if age > 24:
            break
        rate = raw(.1 if age <= 3 else .05 if age <= 12 else .02)
        multiplier = raw(.5 if growth < 0 else 1.5 if growth >= raw(400) else 1)
        balance -= fp.multiply(balance, fp.multiply(rate, multiplier))
    return amount - balance, balance
