"""Render the stock-market views with shipped sprites, fonts, layouts and localisation.
Usage: py -3.9 _tools/gui_preview/render_stock_screen.py OUTPUT_DIRECTORY [--bookmark 1949|1980] [--style ledger|wb1|wb2|mf]
The example uses recorded weekly levels and an illustrative state fund. The texts of the State's ledger
(CWIC_st_*) need a running campaign, so SAMPLES stands in for them, at the greatest lengths their boxes allow.
"""
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'stock_market'))
import guirender as G  # noqa: E402

MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December')


def long_date(d):
    # The engine's own format for GetDateStringNoHourLong was not checked; this is close enough to size text.
    return '%d %s, %d' % (d.day, MONTHS[d.month - 1], d.year) if d else '?'


def game_date(day):
    """The market's day number (Gregorian ordinal, zero on Monday 1 January of year 1) as a date."""
    return date.fromordinal(int(day) + 1)


# The State's ledger writes these texts itself (common/scripted_effects/CWIC_State_Market.txt). A list gives one
# text for each entry value v of its rows. The first of each is as long as its box allows.
SAMPLES = {
    'CWIC_st_view_title': 'The State and the Market: the books of the country in 1980',
    'CWIC_st_view_line_1': 'Shares held through its agencies are worth 1,234.567 million dollars.',
    'CWIC_st_view_line_2': 'Guarantees in force: 3, for 402.500 million dollars in all.',
    'CWIC_st_view_line_3': 'Support bought: 88.250 million dollars, of which 12.500 is sold again.',
    'CWIC_st_view_line_4': 'The rules of the exchange were last changed in May 1975.',
    'CWIC_st_view_name': ['An aircraft maker, loan guaranteed', 'A railway, all its common shares',
                          'A bank, preferred shares', 'Margin rule on purchases', 'A car maker, asks for a guarantee'],
    'CWIC_st_view_status': ['In force to 1983, 250.000 million.', 'Held since 1976, worth 2.100', 'Sold in 1978',
                            '50 percent since 1974', '§HWaits for our answer§!'],
    'CWIC_st_view_note': ['A guarantee costs nothing until the company fails. Then the State pays',
                          'A share taken in a rescue may be sold when its price has recovered.',
                          'Two rules can be in force on one exchange at a time.',
                          'Sample text: the ledger writes its own.'],
    'CWIC_st_view_none': 'This country keeps no ledger of the State. It has no exchange of its own, and the record '
                         'names no share it held, no guarantee and no rule.',
    'CWIC_st_fund_line_1': 'The reserve fund of the State, set up in 1976. Its managers are abroad',
    'CWIC_st_fund_line_2': 'Mandate: exchange baskets of New York and London, half and half.',
    'CWIC_st_fund_line_3': 'The managers deal next at the close of the first week of April.',
    'CWIC_st_fund_none': 'This country keeps no state fund. Its government holds no shares.',
    'CWIC_st_market_line': 'The State has held 12.50 percent since 1976.',
}
# The full names of the exchanges' hosts, for the facts below the chart.
HOSTS = {'USA': 'United States of America', 'ENG': 'United Kingdom of Great Britain and Northern Ireland', 'JAP': 'Japan',
         'BRA': 'Republic of Brazil', 'RAJ': 'Republic of India', 'SAF': 'Republic of South Africa',
         'WGR': 'Federal Republic of Germany', 'FRA': 'French Republic', 'SWI': 'Swiss Confederation'}
# The two questions the screen asks of the State's ledger; a preview answers them itself.
KEEPS = ('cwic_st_keeps_ledger', 'cwic_st_keeps_fund')


class Ev(G.Eval):
    def one(self, k, op, v, ctx):
        if k in KEEPS:
            return (k in self.st.keeps) == (v == 'yes')
        return G.Eval.one(self, k, op, v, ctx)

    def var(self, name, ctx):
        name = str(name)
        if name.upper().startswith(('ROOT.', 'THIS.')):
            name = name[5:]
        if name == 'v' and self.row_array:
            slots = ctx.arrays[self.row_array]
            return slots[int(ctx.vars.get('i', 0))] if slots else 0
        if name.endswith('^num'):
            return len(ctx.arrays.get(name[:-4], []))
        return G.Eval.var(self, name, ctx)

    def text(self, key, ctx, literal=False):
        if key in SAMPLES:
            words = SAMPLES[key]
            return words if isinstance(words, str) else words[int(ctx.vars.get('v', 0)) % len(words)]
        s = key if literal else self.data.loc.get(key)
        if s is not None and '.GetName]' in s:
            s = re.sub(r'\[\?([\w.]+)\.GetName\]', lambda m: getattr(self.st, 'names', {}).get(m.group(1), '?'), s)
            s = re.sub(r'\[([A-Z]{3})\.GetName\]', lambda m: HOSTS.get(m.group(1), m.group(1)), s)
            return G.Eval.text(self, s, ctx, literal=True)
        if s is not None and 'GetDateString' in s:
            s = re.sub(r'\[\?([\w.]+?)\.GetDateStringNoHourLong\]',
                       lambda m: long_date(getattr(self.st, 'dates', {}).get(m.group(1))), s)
            return G.Eval.text(self, s, ctx, literal=True)
        return G.Eval.text(self, key, ctx, literal)


class R(G.Renderer):
    def __init__(self, data, state, gui_file, sgui_file):
        G.Renderer.__init__(self, data, state, gui_file, sgui_file)
        self.ev = Ev(data, state)

    def sprite(self, cv, name, x, y, w, h, clip, scale, elname, ctx):
        if name and (name.startswith('GFX_Line_Segment') or re.match(r'GFX_cwic_wb\d_line$', name)):
            return (10, 200)  # drawn afterwards as a line (see draw_chart)
        if name:
            sp = self.data.sprite(name)
            if sp and sp['kind'] == 'corneredtilespritetype' and not (w and h):
                tex = self.data.texture(sp.get('texturefile', ''))
                size = sp.get('size', [])
                w = int(G.num(G.get(size, 'x'))) or (tex[0] if tex else 0)
                h = int(G.num(G.get(size, 'y'))) or (tex[1] if tex else 0)
        return G.Renderer.sprite(self, cv, name, x, y, w, h, clip, scale, elname, ctx)

def build_segments(values):
    """finance_graph_build_segments (common/scripted_effects/line_graph_scripted_effects.txt)."""
    top, low = max(values), min(values)
    span = top - low
    floor = max(abs(top), abs(low)) * 0.1 or 1.0
    base = low
    if span < floor:
        base -= (floor - span) / 2
        span = floor
    offsets, slopes, ys = [], [], []
    last = -1
    for v in values:
        y = int((v - base) / span * 80 + 10 + 0.5)
        if last == -1:
            last = y
        offsets.append(-last)
        slopes.append((y - last) / 2.0 + 50)
        ys.append(y)
        last = y
    return offsets, slopes, ys, base, base + span


def line_colour(data, sprite):
    sp = data.sprite(sprite)
    tex = data.texture(sp.get('texturefile1', '')) if sp else None
    if not tex:
        return (120, 200, 120)
    w, h, px = tex
    acc, n = [0, 0, 0], 0
    for i in range(0, len(px), 4):
        if px[i + 3] > 128:
            acc[0] += px[i]
            acc[1] += px[i + 1]
            acc[2] += px[i + 2]
            n += 1
    return tuple(c // max(1, n) for c in acc)


def plot(cv, x, y, col):
    for dx in (0, 1):
        for dy in (0, 1):
            px, py = int(x) + dx, int(y) + dy
            if 0 <= px < cv.w and 0 <= py < cv.h:
                j = (py * cv.w + px) * 4
                cv.d[j:j + 3] = bytes(col)


def draw_chart(cv, child, ys, ox, oy, window='cwic_stock_screen_trading', chart='stock_chart',
               segment='cwic_stock_chart_segment'):
    """The line the segments draw: point k at the right end of segment k, 100 - y px below the grid's top."""
    if not ys:
        return
    win = child.window(window)
    grid = next(el for kind, _, el in win if kind and kind.lower() == 'gridboxtype' and G.get(el, 'name') == chart)
    pos = G.get(grid, 'position')
    gx, gy = ox + int(G.num(G.get(pos, 'x'))), oy + int(G.num(G.get(pos, 'y')))
    entry = child.window(segment)
    seg = next(el for kind, _, el in entry if kind and kind.lower() == 'icontype')
    col = line_colour(child.data, G.get(seg, 'spriteType'))
    pts = [(gx, gy + 100 - ys[0])] + [(gx + 10 * (k + 1), gy + 100 - y) for k, y in enumerate(ys)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / float(steps)
            plot(cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, col)



LISTED = "global.cwic_stock_listed_slots"


def venture_state(year, scenario="managed", host="USA"):
    """An illustrative venture capital desk: the deals of the year from the module's data, three stakes."""
    import json
    here = os.path.join(HERE, '..', 'venture_capital', 'data', 'deals.json')
    with open(here, encoding='utf-8') as handle:
        cfg = json.load(handle)
    day = '%d-06-30' % year
    board = [d for d in cfg['historical_deals'] if d['start'] <= day <= d['end']]
    board += [dict(d, hub=0, stage=1, usd_m=d["base_usd_m"], signal=2) for d in cfg["procedural_archetypes"] if d["id"] in (101, 102, 107, 108, 111, 113, 117, 123)]
    board = sorted(board[:8], key=lambda d: -len(d["name"]))
    chosen = 2
    variables = {
        'cwic_vc_screen_top': 1, 'cwic_vc_rows_below': 2, 'cwic_vc_screen_slot': chosen, 'cwic_vc_ticket_tier': 1,
        'cwic_vc_sel_deal_id': board[chosen]['id'], 'cwic_vc_sel_signal': board[chosen]['signal'],
        'cwic_vc_sel_tag': board[chosen]['tag'], 'cwic_vc_sel_audited': 1, 'cwic_vc_sel_true_q': 1,
        'cwic_vc_sel_true_bub': 1, 'cwic_vc_sel_is_home': 1, 'cwic_vc_preview_usd': board[chosen]['usd_m'],
        'cwic_vc_preview_cash': 1.234, 'cwic_vc_preview_fee': 0.019, 'cwic_vc_cap_room': 41.5,
        'cwic_vc_last_result': 8, 'cwic_vc_last_cash': 1.234, 'cwic_vc_last_fee': 0.019, 'cwic_vc_sum_cost': 3.71,
        'cwic_vc_sum_mark': 5.48, 'cwic_vc_sum_moic': 1.48, 'cwic_vc_sum_realised': 2.2, 'cwic_vc_cnt_ipo': 1,
        'cwic_vc_cnt_ma': 2, 'cwic_vc_cnt_wo': 3, 'cwic_vc_ui_k': 4.1, 'cwic_vc_last_exit_id': board[0]['id'],
        'cwic_vc_last_exit_mult': 6.4, 'cwic_vc_covert_exposure': 31}
    held = board[:3]
    arrays = {
        'cwic_vc_deal_id': [d['id'] for d in board], 'cwic_vc_deal_hub': [d['hub'] for d in board],
        'cwic_vc_deal_sector': [d['sector'] for d in board], 'cwic_vc_deal_stage': [d['stage'] for d in board],
        'cwic_vc_deal_tag': [d['tag'] for d in board], 'cwic_vc_deal_usd': [d['usd_m'] for d in board],
        'cwic_vc_ui_deal_slots': [1, 2, 3, 4, 5], 'cwic_vc_pos_deal_id': [d['id'] for d in held],
        'cwic_vc_pos_stage': [2, 3, 4], 'cwic_vc_pos_tag': [0, 2, 1], 'cwic_vc_ui_pos_cost': [1.2, 0.86, 1.65],
        'cwic_vc_ui_pos_mark': [2.9, 0.43, 2.15], 'cwic_vc_ui_hubs': list(range(len(cfg['hubs']))),
        'cwic_vc_hub_level': [3, 2, 2, 1, 1, 0, 0, 1, 1, 0, 0][:len(cfg['hubs'])],
        'cwic_vc_hub_ipos': [14, 3, 2, 1, 0, 0, 0, 1, 0, 0, 0][:len(cfg['hubs'])]}
    gvars = {'cwic_vc_era': 4, 'cwic_vc_climate': 71, 'cwic_vc_ipo_heat': 1.35}
    ids = [d["id"] for d in held]
    variables.update(cwic_vc_last_result=14, cwic_vc_sel_tag=board[chosen]["tag"], cwic_vc_sel_true_bub=0, cwic_vc_sel_true_q=3)
    count = {"empty": 0, "full": 16}.get(scenario, 3)
    selected = 241 if year >= 2003 else 220 if year >= 1989 else ids[0]
    variables.update(cwic_vc_weeks_left=13, cwic_vc_pending_count=min(count, 2),
                     cwic_vc_managed_count=min(count, 3), cwic_vc_idx=0, cwic_vc_board_uid=selected,
                     cwic_vc_board_id=selected, cwic_vc_board_age=5, cwic_vc_deadline=11,
                     cwic_vc_board_issue=0 if scenario == "offer" else 2, cwic_vc_board_managed=1,
                     cwic_vc_board_state=2 if scenario == "offer" else 0, cwic_vc_board_offer=1.234,
                     cwic_vc_board_net=0.987, cwic_vc_board_round=0.162, cwic_vc_closed_count=count,
                     economic_x_axis=15, economic_y_axis=8)
    for key in ("cwic_vc_pos_stage", "cwic_vc_pos_tag", "cwic_vc_ui_pos_cost", "cwic_vc_ui_pos_mark"):
        arrays[key] = (arrays[key]*6)[:count]
    arrays.update(cwic_vc_pos_uid=[selected]*count, cwic_vc_pos_managed=[1]*count,
                  cwic_vc_pos_issue=[variables["cwic_vc_board_issue"]]*count,
                  cwic_vc_pos_pending=[variables["cwic_vc_board_state"]]*count,
                  cwic_vc_pos_deal_id=[d["id"] for d in cfg["historical_deals"][:count]],
                  cwic_vc_record_id=(ids*6)[:count], cwic_vc_record_year=[year]*count,
                  cwic_vc_record_mult=([1.25, 3.2, 0]*6)[:count], cwic_vc_record_gain=([0.32, 1.1, -0.23]*6)[:count],
                  cwic_vc_record_reason=([3, 2, 1]*6)[:count])
    if count:
        arrays["cwic_vc_pos_deal_id"] = ([selected] + [d["id"] for d in board if d["id"] != selected] + [d["id"] for d in cfg["historical_deals"] if d["start"] <= day])[0:count]
    arrays["cwic_vc_hub_open"] = [int(h["unlock"] <= day) for h in cfg["hubs"]]
    arrays["cwic_vc_hub_level"] += [2, 1, 1, 1]
    arrays["cwic_vc_hub_level"] = [max(a, b) for a, b in zip(arrays["cwic_vc_hub_level"], arrays["cwic_vc_hub_open"])]
    arrays["cwic_vc_hub_ipos"] += [1, 0, 0, 0]
    era = next(e for e in reversed(cfg["eras"]) if e["start"] <= day)
    gvars.update(cwic_vc_era=era["id"], cwic_vc_ipo_heat=era["base_ipo_heat"])
    fv_state(year, host, scenario, variables, arrays, gvars)
    return variables, arrays, gvars


VC_FLAGS = []


def fv_state(year, host, scenario, variables, arrays, gvars):
    """The sponsor's vehicles (illustrative sums, not a run): USA has the SBICs (slot 0), the UK the NEB (1) and
    the UKHTF (2). The stakes on the Companies page are split between the vehicles and the state's own."""
    listed = [0] if host == "USA" else [1, 2]
    state = [1 if year >= 1958 else 0, 0, 0]
    if host != "USA":
        state[1] = 2 if year >= 1980 else 1 if year >= 1976 else 0
        state[2] = 1 if year >= 2000 else 0
    count = len(arrays["cwic_vc_pos_deal_id"])
    fund = ([listed[0] + 1, listed[0] + 1, 0] * 6)[:count]
    marks = list(zip(arrays["cwic_vc_ui_pos_cost"], arrays["cwic_vc_ui_pos_mark"]))
    status = [1 if m > 1.1 * c else 3 if m < 0.7 * c else 2 for c, m in marks]
    if scenario == "offer" and count:
        status[0] = 5
    VC_FLAGS[:] = ["cwic_fv_has_book"] + (["cwic_fv_ask_open"] if scenario == "offer" else [])
    sel = listed[0]
    arrays.update(cwic_fv_ui_list=listed, cwic_fv_state=state, cwic_fv_since=[1958, 1976, 2000],
                  cwic_vc_pos_fund=fund, cwic_fv_ui_status=status,
                  cwic_fv_ui_m_paid=[412.3, 186.4, 0], cwic_fv_ui_m_cash=[23.5, 4.1, 0])
    variables.update(cwic_fv_sel=sel, cwic_fv_sel_state=state[sel], cwic_fv_sel_since=[1958, 1976, 2000][sel],
                     cwic_fv_sel_count=fund.count(sel + 1), cwic_fv_sel_paid=[412.3, 186.4, 0][sel],
                     cwic_fv_sel_raised=[227.9, 0, 0][sel], cwic_fv_sel_back=[268.9, 41.2, 0][sel],
                     cwic_fv_sel_share=[64.4, 100, 15.9][sel], cwic_fv_sel_work=[361.2, 151.0, 0][sel],
                     cwic_fv_sel_cash=[23.5, 4.1, 0][sel], cwic_fv_sel_fees=[61.0, 9.3, 0][sel],
                     cwic_fv_sel_level=1, cwic_fv_sel_set_year=0, cwic_fv_sel_next_set=year + 1,
                     cwic_fv_sel_unpaid=0, cwic_fv_draft_stage=1, cwic_fv_draft_abroad=0,
                     cwic_fv_draft_sec_a=1, cwic_fv_draft_sec_b=2,
                     cwic_fv_in_force=sum(1 for s in state if s == 1), cwic_fv_ui_next=year + 1,
                     cwic_fv_ui_n_fund=sum(1 for f in fund if f), cwic_fv_ui_n_own=fund.count(0),
                     cwic_fv_ask=1 if scenario == "offer" else 0, cwic_fv_ask_vehicle=sel,
                     cwic_fv_ask_offer_usd=3.42, cwic_fv_ask_price_usd=1.71,
                     cwic_vc_report_id=arrays["cwic_vc_pos_deal_id"][0] if count else 0)
    for n in range(3):
        variables.update({f"cwic_fv_ui_state_{n}": state[n], f"cwic_fv_ui_count_{n}": fund.count(n + 1),
                          f"cwic_fv_ui_cash_{n}": [23.5, 4.1, 0][n], f"cwic_fv_ui_unpaid_{n}": 0})
    gvars.setdefault("year", year)


def workbench(skin):
    """One Workbench skin: its windows are named cwic_stock_<skin> plus the suffixes below."""
    return dict(
        gui="CWIC_Stock_Market_Workbench.gui", sgui="CWIC_Stock_Market_Workbench.txt", root="cwic_stock_" + skin,
        prefix=skin + "_", rows=6, gflags=("cwic_vc_ui_mounted", "cwic_vc_ready"), knob=(38, 68),
        chart=("markets", "wb_chart", "cwic_stock_" + skin + "_chart_segment"),
        views={"markets": ("_quotes", (), "cwic_stock_screen_rows"),
               "record": ("_record", ("cwic_stock_screen_history",), LISTED),
               "state": ("_state", ("cwic_stock_screen_state",), None),
               "state_none": ("_state_none", ("cwic_stock_screen_state",), None),
               "fund": ("_portfolio", ("cwic_stock_screen_portfolio",), "cwic_stock_positions"),
               "fund_none": ("_portfolio_none", ("cwic_stock_screen_portfolio",), "cwic_stock_positions"),
               # the Venture view: its strip of tabs and one of its five pages, each a scripted window of its own
               # (the game does not hide a window nested in a scripted window); each of its lists gives v itself
               # since 2026-12-18 the pages are Funds, Companies, Decisions, Hubs and Record (old suffixes kept)
               "venture_funds": (("_venture", "_venture_deals"), ("cwic_stock_screen_venture",), None),
               "venture_companies": (("_venture", "_venture_port"),
                                     ("cwic_stock_screen_venture", "cwic_vc_sub_port"), None),
               "venture_decisions": (("_venture", "_venture_board"),
                                     ("cwic_stock_screen_venture", "cwic_vc_sub_board"), None),
               "venture_record": (("_venture", "_venture_record"),
                                  ("cwic_stock_screen_venture", "cwic_vc_sub_record"), None),
               "venture_hubs": (("_venture", "_venture_hubs"),
                                ("cwic_stock_screen_venture", "cwic_vc_sub_hubs"), None)})


STYLES = {
    "ledger": dict(
        gui="CWIC_Stock_Market_Screen.gui", sgui="CWIC_Stock_Market_Screen.txt", root="cwic_stock_screen",
        prefix="ledger_", rows=5, gflags=(), chart=("trading", "stock_chart", "cwic_stock_chart_segment"),
        views={"trading": ("_trading", (), "cwic_stock_screen_rows"),
               "portfolio": ("_portfolio", ("cwic_stock_screen_portfolio",), "cwic_stock_positions"),
               "portfolio_none": ("_portfolio", ("cwic_stock_screen_portfolio",), "cwic_stock_positions"),
               "history": ("_history", ("cwic_stock_screen_history",), LISTED)}),
    "wb1": workbench("wb1"),
    "wb2": workbench("wb2"),
    # the IBM 650 console: its paper shows the list, the record or the holdings
    "mf": dict(
        gui="CWIC_Stock_Market_Mainframe.gui", sgui="CWIC_Stock_Market_Mainframe.txt", root="cwic_stock_mf",
        prefix="mf_", rows=18, gflags=(), chart=(None, None, None),
        views={"list": ("_list", (), "cwic_stock_screen_rows"),
               "record": ("_record", ("cwic_stock_screen_history",), LISTED),
               "holdings": ("_holdings", ("cwic_stock_screen_portfolio",), "cwic_stock_positions"),
               "holdings_none": ("_holdings", ("cwic_stock_screen_portfolio",), "cwic_stock_positions")}),
}


def main():
    from argparse import ArgumentParser
    from datetime import timedelta
    from pathlib import Path
    import engine_reference as er
    import fixedpoint as fp
    from history_path import week_of
    from market_data import MarketData

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bookmark", type=int, choices=(1949, 1980), default=1980)
    parser.add_argument("--style", choices=tuple(STYLES), default="ledger")
    parser.add_argument("--top", type=int, default=1, help="first row of the asset list that is shown")
    parser.add_argument("--venture-only", action="store_true", help="Render just the venture pages")
    parser.add_argument("--vc-scenario", choices=("empty", "full", "managed", "offer", "ipo"), default="managed")
    parser.add_argument("--vc-year", type=int, help="Override the illustrative venture year only")
    parser.add_argument("--vc-host", choices=("USA", "ENG"), default="USA", help="Whose vehicles the Funds page shows")
    parser.add_argument("--select", type=int, default=0, help="slot of the selected listing")
    args = parser.parse_args()
    style = STYLES[args.style]
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    data, market = G.Data(), MarketData()
    start = date(1949, 5, 23) if args.bookmark == 1949 else date(1980, 1, 1)
    last_day = date(args.bookmark, 12, 31)
    end = last_day - timedelta(days=(last_day.weekday() - 5) % 7)
    from issuers import issuers, HUB_BASES
    engine = er.Engine(market, fixed_seed=args.bookmark, with_issuers=True)
    records = engine.run(start, end)
    quotes = [asset.quote / fp.SCALE for asset in engine.assets]
    shown = args.select
    chart = [r.close / fp.SCALE for r in records if r.slot == shown][-52:]
    offsets, slopes, ys, bottom, top = build_segments(chart)
    lots = [11, 0, 2, 0, 3, 0, 0] + [0] * (len(quotes) - 7)
    k = market.conversion().level(week_of(end))
    # Illustrative holdings of a fund, bought at a 10 percent lower quote.
    cost = [0.9 * q / 100 * k / fp.SCALE * n for q, n in zip(quotes, lots)]
    values = [q / 100 * k / fp.SCALE * n / 1000 for q, n in zip(quotes, lots)]
    changes = [0.0] * len(quotes)
    for record in records:
        if record.week == week_of(end):
            changes[record.slot] = record.change / fp.SCALE
    gvars = {"cwic_stock_k": k / fp.SCALE, "cwic_stock_weekday": 5, "cwic_stock_history_count": len(chart),
             "cwic_stock_week": week_of(end)}
    # the facts of the selected listing, as cwic_stock_screen_read_facts keeps them
    selected = engine.assets[shown]
    keys = {**{x["slot"]: key for key, x in market.assets.items()}, **{x["slot"]: x["key"] for x in issuers()}}
    charges = [100 * rate / fp.SCALE for rate in er.fee_rates(market, keys[shown], end.toordinal() - 1)]
    gap = 0 if shown in engine.issuer_slots else 100 * (selected.quote / selected.level - 1)
    # an exchange is shut on the Saturday of a preview; a price without an exchange is official or the market's
    standing = 2 if selected.host else 6 if selected.segment.sigma else 5
    variables = {"currentMoney": 123, "grossdomesticproduct": 1, "cwic_stock_fact_state": standing, "cwic_stock_fact_buy": charges[0],
                 "cwic_stock_fact_sell": charges[1], "cwic_stock_fact_gap": gap, "cwic_stock_fact_gap_size": abs(gap),
                 "cwic_stock_fact_recorded": int(shown not in engine.issuer_slots),
                 "cwic_st_fund_dealt_week": week_of(end),
                 "cwic_stock_screen_slot": shown, "cwic_stock_chart_points": len(chart), "cwic_stock_chart_span": 52,
                 "cwic_stock_axis_bottom": bottom, "cwic_stock_axis_top": top,
                 "cwic_stock_summary_value": sum(values), "cwic_stock_summary_cost": sum(cost)/1000,
                 "cwic_stock_summary_gain": sum(values)-sum(cost)/1000,
                 "cwic_stock_value_usd": sum(n*q/100 for n,q in zip(lots, quotes)),
                 "cwic_stock_gain_usd": (sum(values)-sum(cost)/1000)*1000/(k/fp.SCALE),
                 "cwic_stock_float_room": 2400, "cwic_stock_gdp_room": 650, "cwic_stock_screen_week": len(chart) - 1,
                 "cwic_stock_gdp_used": sum(cost) / 1000 / (sum(cost) / 1000 + 650) * 100}
    arrays = {"global.cwic_stock_listed_slots": [asset.slot for asset in engine.listing_order if asset.quote > 0], "cwic_stock_lots": lots, "cwic_stock_quote": quotes,
              "cwic_stock_positions": [i for i,n in enumerate(lots) if n], "cwic_stock_position_costs": [c/1000 for c in cost],
              "cwic_stock_position_values": values, "cwic_stock_position_gains": [v-c/1000 for v,c in zip(values,cost)],
              "cwic_stock_lots_out": [3 * n for n in lots], "cwic_st_view_rows": list(range(14)),
              "cwic_st_view_notes": list(range(4)), "cwic_stock_screen_closes": quotes, "cwic_stock_chart_samples": chart,
              "cwic_stock_chart_offsets": offsets, "cwic_stock_chart_slopes": slopes,
              "cwic_stock_screen_returns": changes}
    arrays["cwic_stock_position_gain_usd"] = [gain * 1000 / (k / fp.SCALE) for gain in arrays["cwic_stock_position_gains"]]
    arrays["cwic_stock_week_changes"] = arrays["cwic_stock_screen_returns"]
    vc_variables, vc_arrays, vc_gvars = venture_state(args.vc_year or args.bookmark, "offer" if args.vc_scenario == "ipo" else args.vc_scenario, args.vc_host)
    variables.update(vc_variables)
    arrays.update(vc_arrays)
    gvars.update(vc_gvars)
    # By default the list is shown one row down, so both of its arrows are drawn.
    listed = arrays["global.cwic_stock_listed_slots"]
    history = [s for s, q in enumerate(quotes) if s < 9 or q]
    by_id = {x["deal"]: x for x in issuers()}
    recent = sorted([s for s in listed if s in engine.issuer_slots and engine.assets[s].listed_from >= end.toordinal() - 91],
                    key=lambda s: engine.assets[s].listed_from, reverse=True)
    variables.update(cwic_ipo_recent=len(recent), cwic_stock_filter=0, cwic_ipo_notice_age=0 if recent else 99)
    if recent:
        gvars.update(cwic_ipo_count=1, cwic_ipo_last=recent[0])
    arrays.update(cwic_stock_screen_history_ids=history, cwic_stock_screen_closes=[quotes[s] for s in history],
                  cwic_stock_screen_returns=[changes[s] for s in history], cwic_stock_filtered=listed,
                  cwic_ip_window=[1, 2, 0] * 5, cwic_ip_firm=[0] * len(arrays["cwic_vc_pos_deal_id"]),
                  cwic_ip_venue=[by_id.get(n, {}).get("base", -1) for n in arrays["cwic_vc_pos_deal_id"]],
                  cwic_ip_record=[by_id[n]["slot"] if n in by_id and by_id[n]["slot"] in listed else -1
                                  for n in arrays.get("cwic_vc_record_id", [])])
    arrays["cwic_ipo_hub"] = list(HUB_BASES)
    if args.vc_scenario == "ipo":
        variables.update(cwic_fv_ask=2, cwic_vc_report_id=23, cwic_ip_ask_venue=0, cwic_ip_ask_window=1)
        if arrays.get("cwic_vc_record_id") and 25 in listed:
            arrays["cwic_vc_record_id"][0] = 23
            arrays["cwic_vc_record_reason"][0] = 2
            arrays["cwic_ip_record"][0] = 25
    page = style["rows"]
    top = max(0, min(args.top, len(listed) - page))
    arrays["cwic_stock_screen_rows"] = listed[top:top + page]
    variables.update({"cwic_stock_screen_top": top, "cwic_stock_screen_page": page,
                      "cwic_stock_screen_rows_below": max(0, len(listed) - page - top)})
    # the 650's lamps: the selected close as ten digits, the slot as four; a frame is the digit plus one
    word = min(round(quotes[shown] * 1000), 899999999)
    variables.update({f"cwic_stock_mf_d{n}": word // 10 ** n % 10 + 1 for n in range(10)})
    variables.update({f"cwic_stock_mf_a{n}": shown // 10 ** n % 10 + 1 for n in range(4)}, cwic_stock_mf_sign=1)
    if "knob" in style:
        base, travel = style["knob"]
        hidden = len(listed) - page
        variables["cwic_stock_wb_knob_y"] = base + (int(top * travel / hidden + 0.5) if hidden > 0 else 0)
    for view, (suffix, flags, row_array) in style["views"].items():
        if args.venture_only and not view.startswith("venture"):
            continue
        if view.startswith("venture"):
            flags = (*flags, *VC_FLAGS)
        # a country without a fund has no positions to list
        held = {"cwic_stock_positions": []} if view.endswith("_none") else {}
        state = G.State(vars=dict(variables), gvars=gvars, arrays={**arrays, **held}, flags=flags, gflags=style["gflags"])
        state.dates = {"cwic_stock_screen_date": end - timedelta(days=1)}
        state.names = {"cwic_stock_fact_host": HOSTS.get(selected.host, selected.host)}
        state.keeps = () if view.endswith("_none") else KEEPS
        renderer = R(data, state, style["gui"], style["sgui"])
        renderer.ev.row_array = row_array
        renderer.scroll = {}
        cv = G.Canvas(620, 630, (40,43,46,255))
        root = style["root"]
        parts = suffix if isinstance(suffix, tuple) else (suffix,)
        for window in (root, *(root + part for part in parts)):
            block = renderer.window(window)
            renderer.ctx_sgui = renderer.sgui[window]
            pos = G.get(block, "position")
            x, y = (int(G.num(G.get(pos, key))) for key in ("x", "y")) if window != root else (0, 0)
            renderer.container(cv, block, x, y, (0,0,cv.w,cv.h), state)
        if view == style["chart"][0]:
            draw_chart(cv, renderer, ys, x, y, root + suffix, style["chart"][1], style["chart"][2])
        G.save_png(str(output / (style["prefix"] + view + ".png")), cv.w, cv.h, cv.d)
        print(view, *renderer.report, sep="\n")
    for kind in sorted(data.missing):
        print("MISSING", kind)
    for name, count in sorted(data.unknown.items()):
        print("UNKNOWN TRIGGER", name, count)


if __name__ == "__main__":
    main()
