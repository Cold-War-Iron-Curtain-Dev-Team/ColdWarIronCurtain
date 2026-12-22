"""Preview renders of Private Military Affairs: the two decision-category headers, the company
register (staff list and contract reports) and its folder tab for the Black Operations panel.
usage: render_mercenaries.py outdir [name ...]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
t0 = time.time()
data = G.Data()
print('indexes built in %.1fs: %d text keys, %d selectors, %d triggers, %d sprite names' % (
    time.time() - t0, len(data.loc), len(data.sloc_file), len(data.trig_file), len(data.sprite_file)))
GUI, SGUI = 'CWIC_Mercenaries_register.gui', 'Mercenaries_register.txt'
NAMES = {1: 'the United States', 2: 'the Congo', 3: 'Katanga', 4: 'Saudi Arabia', 77: 'Virginia'}

# Eight people on the books, as the company's arrays hold them (one array for each column).
STAFF = dict(
    cm_status=[0, 0, 1, 0, 2, 0, 3, 6],
    cm_origin_id=[2, 1, 6, 5, 3, 2, 7, 4],
    cm_first=[3, 1, 2, 5, 4, 9, 6, 2],
    cm_last=[2, 4, 1, 3, 6, 8, 5, 7],
    cm_age=[41, 36, 29, 44, 33, 38, 27, 31],
    cm_background=[1, 2, 1, 3, 5, 1, 4, 6],
    cm_trait=[1, 5, 3, 2, 4, 6, 1, 3],
    cm_task=[1, 5, 1, 3, 4, 6, 2, 3],
    cm_duty=[4, 1, 2, 0, 3, 1, 0, 0],
    cm_trust=[72, 60, 55, 38, 64, 70, 50, 45],
    cm_spirit=[80, 74, 62, 55, 41, 77, 58, 66],
    cm_face=[9, 12, 42, 34, 18, 14, 50, 27],
    cm_grade1=[5, 2, 4, 3, 2, 1, 3, 2], cm_grade2=[2, 3, 1, 2, 2, 1, 5, 2], cm_grade3=[3, 2, 2, 5, 1, 2, 2, 4],
    cm_grade4=[1, 2, 1, 1, 5, 1, 2, 1], cm_grade5=[2, 5, 2, 2, 3, 3, 2, 2], cm_grade6=[5, 3, 2, 3, 2, 4, 1, 2],
)
LOG = dict(cm_log_job=[1, 3, 10, 5], cm_log_result=[1, 2, 3, 0], cm_log_paid=[8, 6, 21, 2], cm_log_cost=[3, 3, 0, 6],
           cm_log_loss=[0, 0, 2, 0], cm_log_country=[2, 4, 1, 3], cm_log_wia=[0, 2, 0, 0], cm_log_kit=[0, 1, 0, 0],
           cm_log_leak=[0, 0, 0, 1], cm_log_s=[1, 0, -1, 1])


def state(page=1, phase=0, arrears=0, **more):
    v = dict(cm_reg_open=1, cm_reg_page=page, cm_name=3, cm_charter=2, cm_director=4, cm_emblem=2, cm_base=77,
             cm_level=2, cm_staff=7, cm_staff_cap=10, cm_ready_staff=4, cm_funds=31.5, cm_payroll=2.4, cm_arrears=arrears,
             cm_rep=34, cm_loyalty=71, cm_morale=66, cm_exposure=25, cm_slots=2,
             cm_bar_rep=34, cm_bar_loyalty=71, cm_bar_morale=66, cm_bar_exposure=25,
             cm_phase=phase, cm_job=8, cm_discretion=1, cm_days=0, cm_term=60, cm_escrow=0, cm_paid=0, cm_firms_free=3)
    v.update(more)
    arrays = dict(STAFF)
    arrays.update(LOG)
    arrays.update(cm_reg_staff=[i for i, s in enumerate(STAFF['cm_status']) if s not in (4, 5, 8)],
                  cm_reg_reports=[3, 2, 1, 0], cm_clients=[2], cm_board=[2, 4],
                  cm_founder=[0] * 9)
    st = G.State(tag='USA', date=(1964, 11, 1), flags=['cm_company'], vars=v, arrays=arrays,
                 rules={'CWIC_MERCENARIES_MODE': 'DEFAULT'})
    st.names = NAMES
    return st


def register(name, page):
    """The register with the window of one page laid over it, as the game stacks a child on its parent."""
    st = state(page)
    r = G.Renderer(data, st, GUI, SGUI)
    cv = r.render('cm_register_window', os.path.join(out, name + '.png'))
    child = 'cm_register_staff_window' if page == 1 else 'cm_register_reports_window'
    r.ctx_sgui = r.sgui.get(child, [])
    win = r.window(child)
    pos = G.get(win, 'position', [])
    r.container(cv, win, 24 + int(G.num(G.get(pos, 'x'))), 24 + int(G.num(G.get(pos, 'y'))), (0, 0, cv.w, cv.h), st)
    G.save_png(os.path.join(out, name + '.png'), cv.w, cv.h, cv.d)
    return r


def plain(name, window, st):
    r = G.Renderer(data, st, GUI, SGUI)
    r.render(window, os.path.join(out, name + '.png'))
    return r


jobs = [
    ('merc_register_staff', lambda n: register(n, 1)),
    ('merc_register_reports', lambda n: register(n, 2)),
    ('merc_header_affairs_idle', lambda n: plain(n, 'cm_affairs_header_window', state())),
    ('merc_header_affairs_tender', lambda n: plain(n, 'cm_affairs_header_window', state(
        phase=1, cm_days=19, cm_bar_days=63, cm_escrow=15))),
    ('merc_header_affairs_service', lambda n: plain(n, 'cm_affairs_header_window', state(
        phase=2, cm_days=22, cm_bar_days=37, cm_escrow=11, cm_paid=4, cm_vendor=3))),
    ('merc_header_company', lambda n: plain(n, 'cm_company_header_window', state())),
    ('merc_header_company_arrears', lambda n: plain(n, 'cm_company_header_window', state(
        arrears=2, cm_funds=0.4, cm_loyalty=22, cm_bar_loyalty=22, cm_exposure=63, cm_bar_exposure=63))),
    ('merc_blackops_tab', lambda n: plain(n, 'cm_blackops_tab_window', state())),
]
only = sys.argv[2:]
for name, fn in jobs:
    if only and name not in only:
        continue
    t1 = time.time()
    r = fn(name)
    print('%s: %.1fs' % (name, time.time() - t1))
    for line in r.report:
        print('   ' + line)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
