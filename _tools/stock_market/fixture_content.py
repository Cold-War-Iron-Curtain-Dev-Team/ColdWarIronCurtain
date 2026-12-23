"""Part I of the disposable native market fixture. Compare public calls with the fixed-point twins."""
from datetime import date, timedelta

import engine_reference as er
import fixedpoint as fp

START = date(1949, 5, 23)
SEED = 931
ONE = fp.SCALE


def sample(label, *fields):
    # Copy temporary values before logging, as in the other native checks.
    lines, values = [], []
    for i, field in enumerate(fields):
        source = field if field.startswith(("global.", "currentMoney")) else "cwic_stock_api_" + field
        lines.append(f"set_variable = {{ global.cwic_fx_v{i} = {source} }}")
        values.append(f"[?global.cwic_fx_v{i}|5]")
    return lines + [f'log = "CWIC_FX;api;{label};' + ";".join(values) + '"']


def cases(year_loops):
    def days(first, last):
        return year_loops(START + timedelta(days=first), START + timedelta(days=last))

    lines = [
        'log = "CWIC_FX;begin;I"',
        "clr_country_flag = cwic_stock_screen_open",
        "cwic_fx_reset = yes",
        "set_variable = { global.cwic_ipo_cursor = 0 }",
        "set_global_flag = cwic_stock_historical_only",
        f"set_variable = {{ global.cwic_stock_fixed_seed = {SEED} }}",
        "set_variable = { currentMoney = 100 }",
        "cwic_stock_cancel_orders = yes",
        "for_loop_effect = { end = cwic_stock_lots^num value = cwic_fx_s",
        "    set_variable = { cwic_stock_lots^cwic_fx_s = 0 }",
        "    set_variable = { cwic_stock_cost^cwic_fx_s = 0 }",
        "}",
        "clr_country_flag = cwic_opt_has_positions",
        *["clear_array = cwic_opt_" + key for key in ["asset", "type", "strike", "expiry", "contracts", "cost", "mark"]],
        *["set_variable = { " + key + " = 0 }" for key in ("cwic_stock_carry", "cwic_stock_cost_total",
                                                            "cwic_opt_cost_total")],
        *days(0, 4),
        "set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }",
        "cwic_stock_api_read_asset = yes",
        *sample("friday", "result", "price", "week_change_pct"),
        "set_temp_variable = { cwic_stock_api_lots = 2 }",
        "cwic_stock_api_preview_order = yes",
        *sample("preview", "result", "cash_change", "commission", "executed", "currentMoney"),
        "cwic_stock_api_submit_order = yes",
        *sample("bought", "result", "cash_change", "commission", "executed", "currentMoney"),
        "cwic_stock_api_read_portfolio = yes",
        *sample("portfolio", "stock_lots", "total_cost", "total_value", "unrealised"),
        "set_temp_variable = { cwic_stock_api_temporary_change = -0.1 }",
        "set_temp_variable = { cwic_stock_api_lasting_change = 0.05 }",
        "cwic_stock_api_shock_host = yes",
        *sample("host", "result", "affected"),
        "set_temp_variable = { cwic_stock_api_temporary_change = 0.02 }",
        "set_temp_variable = { cwic_stock_api_lasting_change = -0.1 }",
        "cwic_stock_api_shock_asset = yes",
        *sample("asset", "result", "affected"),
        "set_temp_variable = { cwic_stock_api_temporary_change = -0.03 }",
        "set_temp_variable = { cwic_stock_api_lasting_change = 0 }",
        "cwic_stock_api_shock_global = yes",
        *sample("global", "result", "affected", "global.cwic_stock_quote^2"),
        *days(5, 6),
        "set_temp_variable = { cwic_stock_api_weeks_ago = 0 }",
        "cwic_stock_api_read_history = yes",
        *sample("archive", "observed", "close", "return_pct"),
        "set_temp_variable = { cwic_stock_api_lots = -1 }",
        "cwic_stock_api_submit_order = yes",
        *sample("sunday", "result", "pending", "executed", "currentMoney"),
        *days(7, 7),
        "cwic_stock_api_read_order = yes",
        *sample("settled", "result", "pending", "executed", "order_lots", "order_price", "cash_change", "currentMoney"),
        "cwic_stock_api_read_position = yes",
        *sample("position", "held", "position_value", "position_cost"),
        *sample("applied", "global.cwic_stock_alt_p^2", "global.cwic_stock_alt_t^2",
                "global.cwic_stock_next_mult^2", "global.cwic_stock_next_add^2"),
        *days(8, 14),
        *sample("decayed", "global.cwic_stock_alt_p^2", "global.cwic_stock_alt_t^2"),
        "clr_global_flag = cwic_stock_historical_only",
        'log = "CWIC_FX;end;I"',
    ]
    return lines


def expected(market):
    engine = er.Engine(market, fixed_seed=SEED, wiggle=False, with_issuers=True)
    ibm = engine.assets[2]
    book = er.Portfolio(100 * ONE, len(engine.assets))

    def trade(lots):
        rate = er.fee_rate(market, "ibm-common", engine.day, lots > 0)
        return book.order(2, lots, ibm.quote, rate, engine.k)[1]

    def billions(amount):
        return fp.divide(amount, er.THOUSAND)

    engine.run(START, START + timedelta(days=4))
    change = fp.divide(fp.multiply(ibm.quote - ibm.prior_close, 100 * ONE), ibm.prior_close)
    yield "friday", [0, ibm.quote, change]
    bought = trade(2)
    costs = [ONE, billions(bought.whole), billions(bought.fee)]
    yield "preview", costs + [0, 100 * ONE]
    yield "bought", costs + [ONE, book.cash]
    value = book.value([a.quote for a in engine.assets], engine.k)[0]
    yield "portfolio", [2 * ONE, billions(book.cost_total), billions(value), billions(value - book.cost_total)]
    yield "host", [0, ONE * engine.queue_shock(fp.raw("-0.1"), fp.raw("0.05"), host="USA")]
    yield "asset", [0, ONE * engine.queue_shock(fp.raw("0.02"), fp.raw("-0.1"), slot=2)]
    yield "global", [0, ONE * engine.queue_shock(fp.raw("-0.03"), 0), ibm.quote]
    engine.run(START + timedelta(days=5), START + timedelta(days=6))
    yield "archive", [ONE, ibm.quote, change]
    yield "sunday", [19 * ONE, ONE, 0, book.cash]
    engine.run_day(START + timedelta(days=7))
    sold = trade(-1)
    yield "settled", [6 * ONE, 0, ONE, -ONE, ibm.quote, billions(sold.whole), book.cash]
    yield "position", [ONE, billions(er.unit_price(ibm.quote, engine.k)), billions(book.cost_total)]
    yield "applied", [ibm.persistent, ibm.transient, ONE, 0]
    engine.run(START + timedelta(days=8), START + timedelta(days=14))
    yield "decayed", [ibm.persistent, ibm.transient]


def check(market, lines, report):
    records = [line for line in lines if line[:2] == ["CWIC_FX", "api"]]
    reference = list(expected(market))
    report.add("content API: all samples in order", [row[2] for row in records] == [k for k, _ in reference])
    for label, values in reference:
        matches = [row for row in records if row[2] == label]
        actual = [fp.raw(v) for v in matches[0][3:]] if len(matches) == 1 else []
        report.add("content API: " + label, actual == values,
                   "" if actual == values else f"expected {values}, saw {actual}")


def disabled_case():
    # The ordinary fixture cannot start with the market off.
    return [
        "if = {",
        "    limit = { tag = USA NOT = { has_global_flag = cwic_fx_disabled_done } NOT = { cwic_stock_enabled = yes } }",
        "    set_global_flag = cwic_fx_disabled_done",
        '    log = "CWIC_FX;begin;disabled"',
        "    set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }",
        "    set_temp_variable = { cwic_stock_api_lots = 1 }",
        "    cwic_stock_api_submit_order = yes",
        *sample("disabled_order", "result", "ok", "executed", "pending"),
        "    set_temp_variable = { cwic_stock_api_temporary_change = -0.1 }",
        "    cwic_stock_api_shock_global = yes",
        *sample("disabled_shock", "result", "ok", "affected"),
        '    log = "CWIC_FX;end;disabled"',
        "}",
    ]

def reload_files(descriptor):
    """Separate real-calendar fixture. Save on Saturday and reload before Sunday's tick."""
    def marker(label):
        variables = ["global.cwic_stock_week", "cwic_stock_api_result", "cwic_stock_api_pending",
                     "cwic_stock_api_executed", "cwic_fx_before", "cwic_fx_held", "cwic_fx_p", "cwic_fx_t",
                     "global.cwic_stock_alt_p^2", "global.cwic_stock_alt_t^2",
                     "global.cwic_stock_next_mult^2", "global.cwic_stock_next_add^2"]
        copies = [f"set_variable = {{ global.cwic_fx_v{i} = {name} }}" for i, name in enumerate(variables)]
        fields = ";".join(f"[?global.cwic_fx_v{i}|5]" for i in range(len(variables)))
        return "\n".join(copies + [f'log = "CWIC_API_RELOAD;{label};{fields}"'])

    body = """cwic_fx_reload_day = {
    set_temp_variable = { cwic_stock_api_asset = constant:cwic_stock_id.ibm }
    cwic_stock_api_read_position = yes
    set_variable = { cwic_fx_held = cwic_stock_api_held }
    if = {
        limit = {
            NOT = { has_country_flag = cwic_fx_started }
            check_variable = { global.cwic_stock_weekday = 5 }
            cwic_stock_api_is_listed = yes
            NOT = { cwic_stock_api_has_pending_order = yes }
            check_variable = { global.cwic_stock_next_add^2 = 0 }
            check_variable = { global.cwic_stock_next_mult^2 = 1 }
        }
        set_country_flag = cwic_fx_started
        set_variable = { cwic_fx_before = cwic_fx_held }
        set_variable = { cwic_fx_p = global.cwic_stock_alt_p^2 }
        set_variable = { cwic_fx_t = global.cwic_stock_alt_t^2 }
        set_temp_variable = { cwic_stock_api_temporary_change = -0.1 }
        set_temp_variable = { cwic_stock_api_lasting_change = 0.05 }
        cwic_stock_api_shock_asset = yes
        set_temp_variable = { cwic_stock_api_lots = 1 }
        cwic_stock_api_submit_order = yes
        @queued@
    }
    else_if = {
        limit = {
            has_country_flag = cwic_fx_started
            NOT = { has_country_flag = cwic_fx_checked }
            check_variable = { global.cwic_stock_weekday = 6 }
        }
        set_country_flag = cwic_fx_checked
        cwic_stock_api_read_order = yes
        @pending@
    }
    else_if = {
        limit = { has_country_flag = cwic_fx_checked check_variable = { global.cwic_stock_weekday = 0 } }
        cwic_stock_api_read_order = yes
        if = {
            limit = { NOT = { has_country_flag = cwic_fx_settled } }
            set_country_flag = cwic_fx_settled
            @settled@
        }
        else = {
            set_country_flag = cwic_fx_finished
            @following@
        }
    }
}
"""
    for name in ("queued", "pending", "settled", "following"):
        body = body.replace("@" + name + "@", marker(name))
    actions = """on_actions = {
    on_daily = {
        effect = {
            if = {
                limit = {
                    tag = USA
                    is_ai = no
                    NOT = { has_country_flag = cwic_fx_finished }
                    cwic_stock_api_ready = yes
                    check_variable = { global.cwic_stock_last_pulse = global.date }
                }
                cwic_fx_reload_day = yes
            }
        }
    }
}
"""
    return {
        "descriptor.mod": descriptor.replace("Market Fixture", "Market Reload Fixture"),
        "common/on_actions/zz_cwic_stock_reload.txt": actions,
        "common/scripted_effects/zz_cwic_stock_reload.txt": body,
    }


def check_reload(path, report, decay):
    rows = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "CWIC_API_RELOAD;" in line:
            _, name, *values = line[line.index("CWIC_API_RELOAD;"):].strip().split(";")
            rows.append((name, [fp.raw(v) for v in values]))
    labels = [key for key, _ in rows]
    valid = labels == ["pending", "settled", "following"] and all(len(row) == 12 for _, row in rows)
    report.add("post-load log contains Sunday and both Mondays only", valid, str(labels))
    if not valid:
        return
    week, _, _, _, lots, _, p, t, *_ = rows[0][1]
    for i, (name, values) in enumerate(rows):
        if i == 0:
            expected = [week, 19 * ONE, ONE, 0, lots, lots, p, t, p, t, fp.raw("1.05"), fp.raw("-0.1")]
        else:
            if i == 1:
                new_p = fp.clamp(fp.multiply(p, fp.raw("1.05")), *er.PERSISTENT_LIMITS)
                new_t = fp.clamp(fp.add(fp.multiply(t, decay), fp.raw("-0.1")), *er.DEVIATION_LIMITS)
            else:
                new_t = fp.multiply(new_t, decay)
            expected = [week + i * ONE, ONE, 0, ONE, lots, lots + ONE, p, t, new_p, new_t, ONE, 0]
        report.add("reload: " + name, values == expected, "" if values == expected else
                   f"expected {expected}, saw {values}")
