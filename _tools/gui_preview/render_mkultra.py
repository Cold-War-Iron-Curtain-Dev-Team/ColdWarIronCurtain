"""Preview renders of the MKUltra records room. usage: render_mk.py outdir"""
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


def state(selected=0):
    return G.State(
        tag='USA', date=(1989, 3, 1),
        flags=['USA_mkultra_initialized', 'USA_mkultra_charter_signed', 'USA_mkultra_litigation_docket_opened',
               'USA_mkultra_tripartite_file_opened', 'USA_mkultra_careers_630_fired', 'USA_mkultra_gottlieb_served',
               'USA_mkultra_helms_served', 'USA_mkultra_helms_ddp_served', 'USA_mkultra_paper_trail',
               'USA_mkultra_olson_incident_recorded', 'USA_mkultra_olson_compensated', 'USA_mkultra_rockefeller_olson_fired',
               'USA_mkultra_orlikow_contested', 'USA_mkultra_orlikow_settled', 'USA_mkultra_notification_limited',
               'USA_mkultra_stanley_no_remedy', 'USA_mkultra_sims_withheld', 'USA_mkultra_tripartite_porton_supplied',
               'USA_mkultra_tripartite_718_fired', 'USA_mkultra_subproject68_paid', 'USA_mkultra_lumumba_kit_sent',
               'USA_mkultra_records_destroyed', 'USA_mkultra_senate_hearing_resolved'],
        gflags=['cwic_tripartite_porton_trials_run', 'cwic_tripartite_cooper_accepted', 'CWIC_interplay_file_opened',
                'CWIC_interplay_dia_report_fired'],
        vars={'USA_mkultra_progress': 62, 'USA_mkultra_exposure': 81, 'USA_mkultra_harm': 44,
              'USA_mkultra_dashboard_open': 1, 'USA_mkultra_record_file_open': 1 if selected else 0,
              'USA_mkultra_selected_record': selected,
              'USA_mkultra_litigation_contested': 3, 'USA_mkultra_litigation_settled': 2, 'USA_mkultra_foia_reach': 2,
              'USA_mkultra_tripartite_ties': 4, 'USA_mkultra_gottlieb_liability': 7, 'USA_mkultra_helms_liability': 5,
              'USA_mkultra_gottlieb_months': 242, 'USA_mkultra_inquiry_state': 0,
              'USA_mkultra_slot_1_state': 0},
        gvars={'CWIC_interplay_mirror_race': 1, 'CWIC_interplay_west_holds': 1},
        arrays={'USA_mkultra_dossier_index_array': [1, 2, 3, 14, 16, 18, 19, 20, 21],
                'USA_mkultra_evidence_dimension_array': [1, 2, 3, 4]},
        countries={'SOV': G.State(tag='SOV'), 'CAN': G.State(tag='CAN'), 'ENG': G.State(tag='ENG')},
    )


jobs = [
    ('mkultra_dashboard_top', 'USA_MKUltra_dashboard_window', 0, {}),
    ('mkultra_dashboard_new_cards', 'USA_MKUltra_dashboard_window', 0, {'USA_mkultra_dossier_grid': 5}),
    ('mkultra_record_19_litigation', 'USA_MKUltra_record_file_window', 19, {}),
    ('mkultra_record_20_tripartite', 'USA_MKUltra_record_file_window', 20, {}),
    ('mkultra_record_21_personnel', 'USA_MKUltra_record_file_window', 21, {}),
]
only = sys.argv[2:]
for name, win, selected, scroll in jobs:
    if only and name not in only:
        continue
    t1 = time.time()
    r = G.Renderer(data, state(selected), 'USA_MKUltra_GUI.gui', 'USA_MKUltra_gui.txt')
    r.render(win, os.path.join(out, name + '.png'), scroll)
    print('%s: %.1fs' % (name, time.time() - t1))
    for line in r.report:
        print('   ' + line)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
