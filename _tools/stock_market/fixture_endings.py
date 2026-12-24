"""Part L of the disposable native market fixture: lots and options held into the end of a listing.

United Fruit's holders are paid at the last price, Pan Am's get nothing. Each time another share, held with an
option of its own, must stay as it is.
"""
from datetime import date, timedelta

import engine_reference as er
import fixedpoint as fp
from fixture_content import sample

ONE = fp.SCALE
SEED = 970
CASH = "50"
# (label, first Monday, last trading day, the ending slot, lots, the lasting slot, lots,
#  options: (slot, type, strike, weeks to expiry, contracts))
CASES = [
    ("fruit", date(1970, 6, 22), date(1970, 6, 30), 136, 3, 133, 2,
     [(136, 1, "30", 12, 2), (136, -1, "60", 12, 1), (136, 1, "90", 4, 1), (133, 1, "300", 12, 1)]),
    ("pan_am", date(1991, 9, 16), date(1991, 9, 24), 135, 4, 132, 1,
     [(135, -1, "40", 12, 2), (135, 1, "30", 26, 3), (132, -1, "300", 12, 1)]),
]
OPTION_ARRAYS = ("asset", "type", "strike", "expiry", "contracts", "cost", "mark")
BOOKS = ("cwic_stock_carry", "cwic_stock_cost_total", "cwic_stock_realised", "cwic_stock_fees_paid",
         "cwic_opt_cost_total", "cwic_opt_realised", "cwic_opt_fees_paid", "cwic_stock_ended_slot",
         "cwic_stock_ended_lots", "cwic_stock_ended_price", "cwic_stock_ended_cash")


def books(label, slot, other):
    """What the exchange says of the share after a step, then the books."""
    copies = [f"set_variable = {{ global.cwic_fx_b{i} = {name} }}" for i, name in enumerate(BOOKS)]
    return [*copies, *sample(label, *(f"global.cwic_stock_{cell}^{slot}" for cell in ("quote", "target_close", "prior_close", "lots_out")),
                             f"global.cwic_stock_quote^{other}", "global.cwic_stock_listed_slots^num"),
            f"set_variable = {{ global.cwic_fx_h0 = cwic_stock_lots^{slot} }}",
            f"set_variable = {{ global.cwic_fx_h1 = cwic_stock_cost^{slot} }}",
            f"set_variable = {{ global.cwic_fx_h2 = cwic_stock_lots^{other} }}",
            "set_variable = { global.cwic_fx_h3 = cwic_opt_asset^num }",
            "set_variable = { global.cwic_fx_h4 = cwic_stock_screen_slot }",
            *sample(label + "_held", *(f"global.cwic_fx_h{i}" for i in range(5)), "currentMoney"),
            *sample(label + "_books", *(f"global.cwic_fx_b{i}" for i in range(len(BOOKS))))]


def cases(year_loops):
    lines = ['log = "CWIC_FX;begin;L"']
    for label, monday, last, slot, lots, other, other_lots, options in CASES:
        saturday = last + timedelta(days=5 - last.weekday())
        lines += [
            "cwic_fx_reset = yes",
            f"set_variable = {{ global.cwic_stock_fixed_seed = {SEED} }}",
            f"set_variable = {{ currentMoney = {CASH} }}",
            "for_loop_effect = { end = cwic_stock_lots^num value = cwic_fx_s",
            "    set_variable = { cwic_stock_lots^cwic_fx_s = 0 }",
            "    set_variable = { cwic_stock_cost^cwic_fx_s = 0 }",
            "}",
            "clr_country_flag = cwic_opt_has_positions",
            *("clear_array = cwic_opt_" + key for key in OPTION_ARRAYS),
            *("set_variable = { " + key + " = 0 }" for key in BOOKS),
            *year_loops(monday, monday + timedelta(days=2)),
            "cwic_stock_open_screen = yes",
            f"set_variable = {{ cwic_stock_screen_slot = {slot} }}",
        ]
        for bought, count in ((slot, lots), (other, other_lots)):
            lines += [f"set_temp_variable = {{ cwic_stock_asset = {bought} }}",
                      f"set_temp_variable = {{ cwic_stock_order = {count} }}", "cwic_stock_execute_order = yes"]
        for bought, opt_type, strike, weeks, count in options:
            lines += [f"set_temp_variable = {{ cwic_stock_asset = {bought} }}",
                      f"set_temp_variable = {{ cwic_opt_type_in = {opt_type} }}",
                      f"set_temp_variable = {{ cwic_opt_strike_in = {strike} }}",
                      f"set_temp_variable = {{ cwic_opt_expiry_in = {{ value = global.cwic_stock_week add = {weeks} }} }}",
                      f"set_temp_variable = {{ cwic_opt_qty = {count} }}", "cwic_opt_buy_contract = yes"]
        lines += [*books(label + "_bought", slot, other),
                  *year_loops(monday + timedelta(days=3), saturday - timedelta(days=1)), *books(label + "_friday", slot, other),
                  *year_loops(saturday, saturday), *books(label + "_ended", slot, other),
                  *year_loops(saturday + timedelta(days=1), saturday + timedelta(days=9)), *books(label + "_after", slot, other)]
    lines += ["clr_country_flag = cwic_stock_screen_open", 'log = "CWIC_FX;end;L"']
    return [line.replace("CWIC_FX;api;", "CWIC_FX;ending;") for line in lines]


def expected_case(market, case):
    """The samples of one case, and its reference engine."""
    label, monday, last, slot, lots, other, other_lots, options = case
    names = {asset["slot"]: key for key, asset in market.assets.items()}
    engine = er.Engine(market, fixed_seed=SEED)
    book = er.Portfolio(fp.raw(CASH), max(names) + 1)
    share, second = engine.by_slot[slot], engine.by_slot[other]
    samples = []

    def state(step, ended=(0, 0, 0, 0)):
        quoted = sum(asset.quote > 0 for asset in engine.assets)
        screen = 0 if any(ended) else slot  # an open screen moves to the first listing
        samples.extend([
            (f"{label}_{step}", [share.quote, share.target_close, share.prior_close, book.lots[slot] * ONE,
                                 second.quote, quoted * ONE]),
            (f"{label}_{step}_held", [book.lots[slot] * ONE, book.cost[slot], book.lots[other] * ONE,
                                      len(book.options) * ONE, screen * ONE, book.cash]),
            (f"{label}_{step}_books", [book.carry, book.cost_total, book.realised, book.fees,
                                       book.opt_cost_total, book.opt_realised, book.opt_fees, *ended])])

    engine.run(monday, monday + timedelta(days=2))
    for bought, count in ((slot, lots), (other, other_lots)):
        code, _ = book.order(bought, count, engine.by_slot[bought].quote,
                             er.fee_rate(market, names[bought], engine.day), engine.k)
        assert code == er.BOUGHT, (label, bought, code)
    for bought, opt_type, strike, weeks, count in options:
        asset = engine.by_slot[bought]
        code, _ = book.buy_option(bought, opt_type, fp.raw(strike), engine.week + weeks, count, asset.quote,
                                  asset.segment.sigma, er.fee_rate(market, names[bought], engine.day), engine.k,
                                  engine.week, engine.weekday, engine.option_tables)
        assert code == er.BOUGHT, (label, bought, code)
    state("bought")
    saturday = last + timedelta(days=5 - last.weekday())
    engine.run(monday + timedelta(days=3), saturday - timedelta(days=1))
    state("friday")
    engine.run_day(saturday)
    (week, gone, price, paid), = engine.endings
    assert gone == slot
    book.end_options(slot, week)
    quotes = {asset.slot: asset.quote for asset in engine.assets}
    book.settle_expired_options(week, {**quotes, slot: price}, engine.k)
    price = price if paid else 0
    whole = book.pay_out(slot, price, engine.k)
    ended = [slot * ONE, lots * ONE, price, fp.divide(whole, er.THOUSAND)]
    state("ended", ended)
    engine.run(saturday + timedelta(days=1), saturday + timedelta(days=9))
    state("after", ended)
    return samples, engine


def expected(market):
    """(label, values) for every sample, and the reference engines."""
    played = [expected_case(market, case) for case in CASES]
    return [sample for samples, _ in played for sample in samples], [engine for _, engine in played]


def check(market, lines, report):
    logged = [(row[2], [fp.raw(value) for value in row[3:]]) for row in lines if row[:2] == ["CWIC_FX", "ending"]]
    want, engines = expected(market)
    report.add("endings: all samples in order", [label for label, _ in logged] == [label for label, _ in want], f"{len(logged)} samples")
    wrong = [f"{label}: game {got}, reference {values}" for (label, got), (_, values) in zip(logged, want) if got != values]
    report.add("endings: holders paid or not, options settled, the other share untouched, no reopening",
               len(logged) == len(want) and not wrong, "; ".join(wrong[:2]))
    closed = [[fp.raw(value) for value in row[1:]] for row in lines if row[0] == "CWIC_MKT_END"]
    report.add("endings: one line each", closed == [[week * ONE, slot * ONE, price] for engine in engines
                                                   for week, slot, price, _paid in engine.endings], str(closed))
