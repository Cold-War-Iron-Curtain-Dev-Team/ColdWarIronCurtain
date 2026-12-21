"""Preview renders of the MKUltra interface: the case-file folder (register and a
file sheet), the folder tab for the WMD window, and the header of the decision
category. usage: render_mkultra.py outdir [name ...]"""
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
GUI, SGUI = 'USA_MKUltra_GUI.gui', 'USA_MKUltra_gui.txt'


def state(selected=0, progress=62, exposure=58, harm=44, inquiry=0):
    return G.State(
        tag='USA', date=(1989, 3, 1),
        flags=['USA_mkultra_initialized', 'USA_mkultra_charter_signed', 'USA_mkultra_litigation_docket_opened',
               'USA_mkultra_tripartite_file_opened', 'USA_mkultra_careers_630_fired', 'USA_mkultra_gottlieb_served',
               'USA_mkultra_helms_served', 'USA_mkultra_helms_ddp_served', 'USA_mkultra_paper_trail',
               'USA_mkultra_olson_incident_recorded', 'USA_mkultra_olson_compensated', 'USA_mkultra_rockefeller_olson_fired',
               'USA_mkultra_orlikow_contested', 'USA_mkultra_orlikow_settled', 'USA_mkultra_notification_limited',
               'USA_mkultra_stanley_no_remedy', 'USA_mkultra_sims_withheld', 'USA_mkultra_tripartite_porton_supplied',
               'USA_mkultra_tripartite_718_fired', 'USA_mkultra_subproject68_paid', 'USA_mkultra_lumumba_kit_sent',
               'USA_mkultra_records_destroyed', 'USA_mkultra_senate_hearing_resolved',
               'USA_mkultra_edgewood_file_opened', 'USA_mkultra_edgewood_900_fired', 'USA_mkultra_edgewood_905_fired',
               'USA_mkultra_edgewood_910_fired', 'USA_mkultra_edgewood_915_fired', 'USA_mkultra_edgewood_liaison',
               'USA_mkultra_edgewood_field_trials', 'USA_mkultra_edgewood_records_to_hand',
               'USA_mkultra_thirdchance_920_fired', 'USA_mkultra_thirdchance_925_fired',
               'USA_mkultra_thirdchance_928_fired', 'USA_mkultra_thirdchance_929_fired',
               'USA_mkultra_thirdchance_approved', 'USA_mkultra_thirdchance_derby_hat',
               'USA_mkultra_thirdchance_ban', 'USA_mkultra_thirdchance_bill_backed',
               'USA_mkultra_ecology_940_fired', 'USA_mkultra_ecology_944_fired', 'USA_mkultra_ecology_948_fired',
               'USA_mkultra_ecology_front', 'USA_mkultra_ecology_wound_down', 'USA_mkultra_ecology_universities',
               'USA_mkultra_lexington_950_fired', 'USA_mkultra_lexington_953_fired', 'USA_mkultra_lexington_957_fired',
               'USA_mkultra_lexington_funded', 'USA_mkultra_lexington_reward', 'USA_mkultra_lexington_privacy',
               'USA_mkultra_willowbrook_960_fired', 'USA_mkultra_willowbrook_963_fired',
               'USA_mkultra_willowbrook_967_fired', 'USA_mkultra_willowbrook_funded',
               'USA_mkultra_willowbrook_kept', 'USA_mkultra_willowbrook_stood_by',
               'USA_mkultra_tuskegee_970_fired', 'USA_mkultra_tuskegee_973_fired', 'USA_mkultra_tuskegee_977_fired',
               'USA_mkultra_tuskegee_waited', 'USA_mkultra_tuskegee_settled', 'USA_mkultra_tuskegee_apology',
               'USA_mkultra_radiation_980_fired', 'USA_mkultra_radiation_shelved', 'USA_mkultra_radiation_982_fired',
               'USA_mkultra_radiation_committee', 'USA_mkultra_radiation_984_fired', 'USA_mkultra_radiation_settled',
               'USA_mkultra_gulf_986_fired', 'USA_mkultra_gulf_waiver', 'USA_mkultra_gulf_988_fired',
               'USA_mkultra_gulf_told', 'USA_mkultra_gulf_990_fired', 'USA_mkultra_gulf_academy',
               'USA_mkultra_sverdlovsk_930_fired', 'USA_mkultra_sverdlovsk_quiet', 'USA_mkultra_sverdlovsk_933_fired',
               'USA_mkultra_sverdlovsk_private', 'USA_mkultra_sverdlovsk_937_fired', 'USA_mkultra_sverdlovsk_signed',
               'USA_mkultra_menlo_992_fired', 'USA_mkultra_menlo_terms', 'USA_mkultra_menlo_994_fired',
               'USA_mkultra_menlo_classified', 'USA_mkultra_menlo_996_fired', 'USA_mkultra_menlo_silent',
               'USA_mkultra_byberry_981_fired', 'USA_mkultra_byberry_deadline', 'USA_mkultra_byberry_983_fired',
               'USA_mkultra_byberry_patience', 'USA_mkultra_byberry_985_fired', 'USA_mkultra_byberry_funded',
               'USA_mkultra_holmesburg_987_fired', 'USA_mkultra_holmesburg_continued', 'USA_mkultra_holmesburg_989_fired',
               'USA_mkultra_holmesburg_dropped', 'USA_mkultra_holmesburg_991_fired', 'USA_mkultra_holmesburg_courts',
               'USA_mkultra_pennhurst_993_fired', 'USA_mkultra_pennhurst_left', 'USA_mkultra_pennhurst_995_fired',
               'USA_mkultra_pennhurst_joined', 'USA_mkultra_pennhurst_997_fired', 'USA_mkultra_pennhurst_homes',
               'USA_mkultra_ancora_931_fired', 'USA_mkultra_ancora_court', 'USA_mkultra_ancora_932_fired',
               'USA_mkultra_ancora_silent', 'USA_mkultra_ancora_934_fired', 'USA_mkultra_ancora_doctors',
               'USA_mkultra_easternstate_935_fired', 'USA_mkultra_easternstate_state_matter', 'USA_mkultra_easternstate_936_fired',
               'USA_mkultra_easternstate_landmark', 'USA_mkultra_easternstate_938_fired', 'USA_mkultra_easternstate_preserved',
               'USA_mkultra_headroom_1001_fired', 'USA_mkultra_headroom_investigated', 'USA_mkultra_headroom_1003_fired',
               'USA_mkultra_headroom_closed', 'USA_mkultra_lopez_1011_fired', 'USA_mkultra_lopez_quiet',
               'USA_mkultra_lopez_1013_fired', 'USA_mkultra_lopez_sealed'],
        gflags=['cwic_tripartite_porton_trials_run', 'cwic_tripartite_cooper_accepted', 'CWIC_interplay_file_opened',
                'CWIC_interplay_dia_report_fired'],
        vars={'USA_mkultra_progress': progress, 'USA_mkultra_exposure': exposure, 'USA_mkultra_harm': harm,
              'USA_mkultra_dashboard_open': 1, 'USA_mkultra_record_file_open': 1 if selected else 0,
              'USA_mkultra_selected_record': selected, 'USA_mkultra_charter_state': 1,
              'USA_mkultra_litigation_contested': 3, 'USA_mkultra_litigation_settled': 2, 'USA_mkultra_foia_reach': 2,
              'USA_mkultra_tripartite_ties': 4, 'USA_mkultra_gottlieb_liability': 7, 'USA_mkultra_helms_liability': 5,
              'USA_mkultra_gottlieb_months': 242, 'USA_mkultra_inquiry_state': inquiry,
              'USA_mkultra_slot_1_state': 0, 'USA_mkultra_edgewood_liability': 4,
              'USA_mkultra_thirdchance_liability': 1, 'USA_mkultra_ecology_liability': 2,
              'USA_mkultra_lexington_liability': 3, 'USA_mkultra_willowbrook_liability': 3,
              'USA_mkultra_tuskegee_liability': 0},
        gvars={'CWIC_interplay_mirror_race': 1, 'CWIC_interplay_west_holds': 1},
        arrays={'USA_mkultra_dossier_index_array': [1, 2, 3, 14, 16, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38],
                'USA_mkultra_evidence_dimension_array': [1, 2, 3, 4]},
        countries={'SOV': G.State(tag='SOV'), 'CAN': G.State(tag='CAN'), 'ENG': G.State(tag='ENG')},
    )


def folder(name, selected):
    """The folder window with, if a file is out, its sheet laid over the right half."""
    st = state(selected)
    r = G.Renderer(data, st, GUI, SGUI)
    cv = r.render('USA_MKUltra_dashboard_window', os.path.join(out, name + '.png'))
    if selected:
        r.ctx_sgui = r.sgui.get('USA_MKUltra_record_file_window', [])
        win = r.window('USA_MKUltra_record_file_window')
        pos = G.get(win, 'position', [])
        ox, oy = 24 + int(G.num(G.get(pos, 'x'))), 24 + int(G.num(G.get(pos, 'y')))
        r.container(cv, win, ox, oy, (0, 0, cv.w, cv.h), st)
        G.save_png(os.path.join(out, name + '.png'), cv.w, cv.h, cv.d)
    return r


jobs = [
    ('mkultra_folder_register', lambda n: folder(n, 0)),
    ('mkultra_folder_file_14_subproject_68', lambda n: folder(n, 14)),
    ('mkultra_folder_file_19_litigation', lambda n: folder(n, 19)),
    ('mkultra_folder_file_21_personnel', lambda n: folder(n, 21)),
    ('mkultra_folder_file_22_edgewood', lambda n: folder(n, 22)),
    ('mkultra_folder_file_23_third_chance', lambda n: folder(n, 23)),
    ('mkultra_folder_file_24_human_ecology', lambda n: folder(n, 24)),
    ('mkultra_folder_file_25_lexington', lambda n: folder(n, 25)),
    ('mkultra_folder_file_26_willowbrook', lambda n: folder(n, 26)),
    ('mkultra_folder_file_27_tuskegee', lambda n: folder(n, 27)),
    ('mkultra_folder_file_28_radiation', lambda n: folder(n, 28)),
    ('mkultra_folder_file_29_gulf', lambda n: folder(n, 29)),
    ('mkultra_folder_file_30_sverdlovsk', lambda n: folder(n, 30)),
    ('mkultra_folder_file_31_menlo', lambda n: folder(n, 31)),
    ('mkultra_folder_file_32_byberry', lambda n: folder(n, 32)),
    ('mkultra_folder_file_33_holmesburg', lambda n: folder(n, 33)),
    ('mkultra_folder_file_34_pennhurst', lambda n: folder(n, 34)),
    ('mkultra_folder_file_35_ancora', lambda n: folder(n, 35)),
    ('mkultra_folder_file_36_easternstate', lambda n: folder(n, 36)),
    ('mkultra_folder_file_37_headroom', lambda n: folder(n, 37)),
    ('mkultra_folder_file_38_lopez', lambda n: folder(n, 38)),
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
for name, win, st in (('mkultra_wmd_tab', 'USA_MKUltra_wmd_tab_window', state()),
                      ('mkultra_decision_header', 'USA_MKUltra_header_window', state()),
                      ('mkultra_decision_header_crisis', 'USA_MKUltra_header_window', state(0, 71, 81, 66, 1))):
    if only and name not in only:
        continue
    r = G.Renderer(data, st, GUI, SGUI)
    r.render(win, os.path.join(out, name + '.png'))
    print(name)
    for line in r.report:
        print('   ' + line)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
