"""Preview renders of the Warsaw Pact Psychotronics Directorate interface: the
board folder (register and a file sheet), the folder tab for the WMD window, and
the header of the decision category. usage: render_psychotronics.py outdir"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
data = G.Data()
GUI, SGUI = 'WP_Psychotronics_gui.gui', 'WP_Psychotronics_gui.txt'


def state(selected=0, project_x=False, extra_gflags=()):
    return G.State(
        tag='SOV', date=(1976, 5, 1),
        flags=['WP_psych_directorate_participant', 'WP_psych_archive_access', 'SOV_psych_directorate_formed', 'SOV_psych_initialized'],
        gflags=['WP_psych_CZE_record_imported', 'WP_psych_BUL_record_imported', 'WP_psych_any_member_dossier_archived',
                'WP_psych_second_dossier_wave_open'] + list(extra_gflags),
        vars={'WP_psych_dashboard_open': 1, 'WP_psych_record_file_open': 1 if selected else 0, 'WP_psych_selected_record': selected,
              'SOV_psych_integrated_stage': 2, 'SOV_psych_stage': 3},
        gvars={'WP_psych_record': 46, 'WP_psych_scrutiny': 22, 'WP_psych_coordination': 55, 'WP_psych_directorate_state': 2,
               'WP_psych_review_slot': 1, 'WP_psych_anomaly_record': 35},
        arrays={'WP_psych_dossier_index_array': [1, 2, 3, 4, 5, 6, 7, 8] + [k for k in (10, 11, 12, 13) if 'WP_psych_archive_%d_revealed' % k in extra_gflags]},
        rules={'SOV_PROJECT_X_MODE': 'SOV_PROJECT_X_ON'} if project_x else None,
        countries={t: G.State(tag=t, flags=['WP_psych_directorate_participant']) for t in ('CZE', 'BUL', 'POL', 'HUN', 'ROM', 'DDR', 'USA')},
    )


def folder(name, selected, extra_gflags=()):
    st = state(selected, extra_gflags=extra_gflags)
    r = G.Renderer(data, st, GUI, SGUI)
    cv = r.render('WP_Psychotronics_dashboard_window', os.path.join(out, name + '.png'))
    if selected:
        r.ctx_sgui = r.sgui.get('WP_Psychotronics_record_file_window', [])
        win = r.window('WP_Psychotronics_record_file_window')
        pos = G.get(win, 'position', [])
        ox, oy = 24 + int(G.num(G.get(pos, 'x'))), 24 + int(G.num(G.get(pos, 'y')))
        r.container(cv, win, ox, oy, (0, 0, cv.w, cv.h), st)
        G.save_png(os.path.join(out, name + '.png'), cv.w, cv.h, cv.d)
    return r


ARCH10 = ('WP_psych_archive_10_revealed', 'WP_psych_arch10_slander', 'WP_psych_arch10_resigned', 'WP_psych_arch10_admitted')
for name, selected, extra in (('wp_folder_register', 0, ()), ('wp_folder_file_2_czechoslovak', 2, ()), ('wp_folder_file_8_western', 8, ()),
                              ('wp_folder_file_1_soviet', 1, ()), ('wp_folder_file_10_punitive', 10, ARCH10),
                              ('wp_folder_file_11_zersetzung', 11, ARCH10 + ('WP_psych_archive_11_revealed', 'WP_psych_arch11_issued', 'WP_psych_arch11_deported', 'WP_psych_arch11_kept')),
                              ('wp_folder_file_12_moscow_signal', 12, ARCH10 + ('WP_psych_archive_12_revealed', 'WP_psych_arch12_kept_on', 'WP_psych_arch12_silent')),
                              ('wp_folder_file_13_duga', 13, ARCH10 + ('WP_psych_archive_13_revealed', 'WP_psych_arch13_denied', 'WP_psych_arch13_shut_down'))):
    t1 = time.time()
    r = folder(name, selected, extra)
    print('%s: %.1fs' % (name, time.time() - t1))
    for line in r.report:
        print('   ' + line)
for name, win, st in (('wp_wmd_tab', 'WP_Psychotronics_wmd_tab_window', state()),
                      ('wp_decision_header', 'WP_Psychotronics_header_window', state()),
                      ('wp_decision_header_project_x', 'WP_Psychotronics_header_window', state(project_x=True))):
    r = G.Renderer(data, st, GUI, SGUI)
    r.render(win, os.path.join(out, name + '.png'))
    print(name)
    for line in r.report:
        print('   ' + line)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
