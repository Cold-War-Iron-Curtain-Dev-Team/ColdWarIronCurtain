"""Preview of the Markets tab of the Finance window (parent and child windows together).

usage: render_finance_markets.py [output folder] [--stress]
       (set HOI4_DIR; run build_baselines.py first so the generated Finance_Tab_Markets files exist)

Draws countryfinanceview (Finance_Tab.gui / Finance_Tab.txt) in the Markets state, then the two
child windows of interface/Finance_Tab_Markets.gui on top at their offsets, for sample data from
the reference engine (_tools/stock_market/engine_reference.py, seed 12345, to 30 June 1950):
quotes and the chart are the engine's; the holdings, commissions and cash are made up.
The tab's own numbers are worked out here as cwic_markets_refresh and cwic_markets_build_chart
work them out (common/scripted_effects/CWIC_Stock_Market_GUI_Effects.txt).

Writes
  finance_markets_tab.png         the whole window, Markets tab open
  finance_markets_tab_bar_2x.png  the tab strip at twice the size: the parent's five buttons as
                                  they are today (above) and the six-button strip of the preview (below)
--stress puts extreme values into every field, writes nothing and reports what does not fit.

The chart's line segments use a shader in game (gfx/FX/line_graph.shader); here the line is drawn
straight from the same offsets, a point sitting 100 - y px below the top of the segment grid."""
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'stock_market'))
import guirender as G  # noqa: E402

OUT = r'C:\Users\New\Pictures\cwic work\stock market 2026-12-09'
FIVE = ('show_current_overview', 'show_current_borrowing', 'show_current_loans', 'show_current_fiscal', 'show_current_policy')
HEIGHT = 960      # the window is screen height - 78 in game; this is enough for the tab
MARGIN = 10
UNIT = 100000.0   # the engine's values are whole counts of 0.00001
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December')


def long_date(d):
    # The engine's own format for GetDateStringNoHourLong was not checked; this is close enough to size text.
    return '%d %s, %d' % (d.day, MONTHS[d.month - 1], d.year) if d else '?'


def game_date(day):
    """The market's day number (Gregorian ordinal, zero on Monday 1 January of year 1) as a date."""
    return date.fromordinal(int(day) + 1)


class Ev(G.Eval):
    def var(self, name, ctx):
        name = str(name)
        if name.upper().startswith(('ROOT.', 'THIS.')):
            name = name[5:]
        return G.Eval.var(self, name, ctx)

    def text(self, key, ctx, literal=False):
        s = key if literal else self.data.loc.get(key)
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
        if name and name.startswith('GFX_Line_Segment'):
            return (10, 200)  # drawn afterwards as a line (see draw_chart)
        if name:
            sp = self.data.sprite(name)
            if sp and sp['kind'] == 'corneredtilespritetype' and not (w and h):
                tex = self.data.texture(sp.get('texturefile', ''))
                size = sp.get('size', [])
                w = int(G.num(G.get(size, 'x'))) or (tex[0] if tex else 0)
                h = int(G.num(G.get(size, 'y'))) or (tex[1] if tex else 0)
        return G.Renderer.sprite(self, cv, name, x, y, w, h, clip, scale, elname, ctx)

    def window_block(self, name, height=None):
        win = self.window(name)
        if height is None:
            return win
        return [it for it in win if not (it[0] and it[0].lower() == 'size')] + \
               [('size', '=', [('width', '=', G.get(G.get(win, 'size'), 'width')), ('height', '=', str(height))])]


# --------------------------------------------------------------------------- sample data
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


def sample_state(stress=False):
    import engine_reference as er
    from market_data import MarketData

    market = MarketData()
    engine = er.replay(market, fixed_seed=12345, end=date(1950, 6, 30))
    by_slot = {}
    for rec in engine.records:
        by_slot.setdefault(rec.slot, []).append(rec)
    count = len(market.assets)
    last_day = max(rec.day for rec in engine.records)
    session = game_date(last_day)

    # Made-up holdings: lots of three assets bought about twenty weeks earlier, 0.5% commission.
    held = {0: 12, 2: 4, 3: 6}
    quotes, priors, lots, cost = [], [], [], []
    fees = 0.0
    for slot in range(count):
        recs = by_slot.get(slot, [])
        quotes.append(recs[-1].close / UNIT if recs else 0.0)
        priors.append(recs[-2].close / UNIT if len(recs) > 1 else 0.0)
        n = held.get(slot, 0)
        paid = n * (recs[-21].close / UNIT if len(recs) > 21 else 0.0)
        lots.append(n)
        cost.append(paid * 1.005)
        fees += paid * 0.005
    realised, cash = 4.215, 12.45

    # cwic_markets_refresh
    change = [((q - p) * 100 / p if q > 0 and p > 0 else 0.0) for q, p in zip(quotes, priors)]
    value = sum(n * q for n, q in zip(lots, quotes))
    v = {
        'show_finance': 1, 'show_current_markets': 1, 'cwic_markets_selected': 0, 'cwic_markets_ready': 1,
        'cwic_markets_week': engine.records[-1].week, 'cwic_markets_weekday': session.weekday(),
        'cwic_markets_value': value, 'cwic_markets_cost': sum(cost), 'cwic_markets_unrealised': value - sum(cost),
        'cwic_markets_realised': realised, 'cwic_markets_fees': fees + 0.37, 'cwic_markets_cash': cash,
        'cwic_markets_lots_total': sum(lots), 'cwic_markets_listed': sum(1 for q in quotes if q > 0),
        'cwic_markets_count': count, 'currentMoney': cash,
    }
    for name in FIVE:
        v[name] = 0
    arrays = {'cwic_markets_rows': list(range(count)), 'cwic_markets_quote': quotes,
              'cwic_markets_change': change, 'cwic_markets_lots': lots}

    # cwic_markets_build_chart for the selected asset: up to 52 weekly closes
    recs = by_slot.get(0, [])[-52:]
    closes = [rec.close / UNIT for rec in recs if rec.close > 0]
    offsets, slopes, ys, bottom, top = build_segments(closes)
    arrays['cwic_markets_chart_offsets'] = offsets
    arrays['cwic_markets_chart_slopes'] = slopes
    v.update({'cwic_markets_chart_points': len(closes), 'cwic_markets_axis_top': top, 'cwic_markets_axis_bottom': bottom})
    dates = {'cwic_markets_session': session, 'cwic_markets_chart_from': game_date(recs[0].day),
             'cwic_markets_chart_to': game_date(recs[-1].day)}

    if stress:
        arrays['cwic_markets_quote'] = [599999.999, 0.001, 0.0, 123456.789, 99999.999, 0.5, 45678.123][:count]
        arrays['cwic_markets_change'] = [-99.99, 999.99, 0.0, -12.34, 12.34, 0.0, -0.01][:count]
        arrays['cwic_markets_lots'] = [99999, 1000, 0, 123, 0, 1, 0][:count]
        v.update({'cwic_markets_value': -9999999.999, 'cwic_markets_cost': 9999999.999,
                  'cwic_markets_unrealised': -9999999.999, 'cwic_markets_realised': 9999999.999,
                  'cwic_markets_fees': 999999.999, 'cwic_markets_cash': -9999.99, 'cwic_markets_lots_total': 999999,
                  'cwic_markets_week': 9999, 'cwic_markets_axis_top': 599999.99, 'cwic_markets_axis_bottom': -0.01})
        dates = {k: date(1990, 9, 30) for k in dates}

    st = G.State(tag='USA', date=(session.year, session.month, session.day), vars=v,
                 flags={'cwic_stock_portfolio_ready'}, gflags={'cwic_stock_markets_preview', 'cwic_stock_ready'},
                 arrays=arrays)
    st.dates = dates
    note = ['sample: %s, market week %d, %s; chart of slot 0, %d weekly closes, %s to %s' % (
        session.isoformat(), v['cwic_markets_week'], 'weekend' if session.weekday() > 4 else 'session open',
        len(closes), dates['cwic_markets_chart_from'], dates['cwic_markets_chart_to'])]
    for slot in range(count):
        note.append('  slot %d  quote %10.3f  prior %10.3f  change %+7.2f%%  lots %d' % (
            slot, quotes[slot], priors[slot], change[slot], lots[slot]))
    return st, ys, note


# --------------------------------------------------------------------------- drawing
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


def draw_chart(cv, child, ys, ox, oy):
    """The line the segments draw: point k at the right end of segment k, 100 - y px below the grid's top."""
    if not ys:
        return
    win = child.window('cwic_markets_tab')
    grid = next(el for kind, _, el in win if kind and kind.lower() == 'gridboxtype' and G.get(el, 'name') == 'cwic_markets_chart_grid')
    pos = G.get(grid, 'position')
    gx, gy = ox + int(G.num(G.get(pos, 'x'))), oy + int(G.num(G.get(pos, 'y')))
    entry = child.window('cwic_markets_chart_segment')
    seg = next(el for kind, _, el in entry if kind and kind.lower() == 'icontype')
    col = line_colour(child.data, G.get(seg, 'spriteType'))
    pts = [(gx, gy + 100 - ys[0])] + [(gx + 10 * (k + 1), gy + 100 - y) for k, y in enumerate(ys)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / float(steps)
            plot(cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, col)


def render(data, st, markets_open, ys):
    parent = R(data, st, 'Finance_Tab.gui', 'Finance_Tab.txt')
    cv = G.Canvas(624 + 2 * MARGIN, HEIGHT + 2 * MARGIN, (38, 42, 46, 255))
    parent.ctx_sgui = parent.sgui.get('countryfinanceview', [])
    parent.scroll = {}
    parent.container(cv, parent.window_block('countryfinanceview', HEIGHT), MARGIN, MARGIN, (0, 0, cv.w, cv.h), st)
    report = list(parent.report)
    child = R(data, st, 'Finance_Tab_Markets.gui', 'Finance_Tab_Markets.txt')
    child.scroll = {}
    shown = []
    for name, sg in child.sgui.items():
        if G.get(sg, 'parent_scripted_gui') != 'Finance_tab_menu':
            continue
        if not child.ev.all(G.get(sg, 'visible', []), st):
            continue
        win = child.window(name)
        pos = G.get(win, 'position', [])
        ox, oy = MARGIN + int(G.num(G.get(pos, 'x'))), MARGIN + int(G.num(G.get(pos, 'y')))
        child.ctx_sgui = sg
        child.container(cv, win, ox, oy, (0, 0, cv.w, cv.h), st)
        if name == 'cwic_markets_tab' and markets_open:
            draw_chart(cv, child, ys, ox, oy)
        shown.append(name)
    report += child.report
    return cv, report, shown


def crop_scaled(cv, x, y, w, h, k):
    out = bytearray(w * k * h * k * 4)
    for yy in range(h * k):
        sy = y + yy // k
        for xx in range(w * k):
            sx = x + xx // k
            j = (sy * cv.w + sx) * 4
            o = (yy * w * k + xx) * 4
            out[o:o + 4] = cv.d[j:j + 4]
    return w * k, h * k, out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    stress = '--stress' in sys.argv
    out = args[0] if args else OUT
    data = G.Data()
    st, ys, note = sample_state(stress)
    print('\n'.join(note))
    cv, report, shown = render(data, st, True, ys)
    print('child windows drawn: %s' % ', '.join(shown))
    for line in report:
        print(line)
    if stress:
        print('stress run: nothing written')
    else:
        os.makedirs(out, exist_ok=True)
        G.save_png(os.path.join(out, 'finance_markets_tab.png'), cv.w, cv.h, cv.d)
        # the tab strip: today's five buttons (no preview flag, Overview tab) above the preview's six
        before = G.State(tag='USA', date=st.date, vars=dict(st.vars, show_current_markets=0, show_current_overview=1),
                         flags=st.flags, gflags=set(), arrays=st.arrays)
        before.dates = st.dates
        cv0, _, _ = render(data, before, False, ys)
        x, y, w, h, k = MARGIN + 4, MARGIN + 319, 604, 46, 2
        a = crop_scaled(cv0, x, y, w, h, k)
        b = crop_scaled(cv, x, y, w, h, k)
        gap = 12
        both = bytearray(bytes((38, 42, 46, 255)) * (a[0] * (a[1] * 2 + gap)))
        both[:len(a[2])] = a[2]
        both[len(a[2]) + a[0] * gap * 4:] = b[2]
        G.save_png(os.path.join(out, 'finance_markets_tab_bar_2x.png'), a[0], a[1] * 2 + gap, both)
        print('wrote %s' % out)
    unknown = sorted(data.unknown)
    if unknown:
        print('triggers the preview does not know (counted false): %s' % ', '.join(unknown))
    missing = sorted(m for m in data.missing if 'Markets' in m or 'markets' in m or 'stock' in m)
    if missing:
        print('missing: %s' % ', '.join(missing))


if __name__ == '__main__':
    main()
