"""Preview renders of the Warsaw Pact psychotronics window. usage: render_wp.py outdir"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
data = G.Data()


def state(selected=0):
    return G.State(
        tag='SOV', date=(1976, 5, 1),
        flags=['WP_psych_directorate_participant', 'WP_psych_archive_access', 'SOV_psych_directorate_formed', 'SOV_psych_initialized'],
        gflags=['WP_psych_CZE_record_imported', 'WP_psych_BUL_record_imported', 'WP_psych_any_member_dossier_archived',
                'WP_psych_second_dossier_wave_open'],
        vars={'WP_psych_dashboard_open': 1, 'WP_psych_record_file_open': 1 if selected else 0, 'WP_psych_selected_record': selected,
              'WP_psych_gui_anomaly_display': 0, 'SOV_psych_integrated_stage': 2, 'SOV_psych_stage': 3},
        gvars={'WP_psych_record': 46, 'WP_psych_scrutiny': 22, 'WP_psych_coordination': 55, 'WP_psych_directorate_state': 2,
               'WP_psych_review_slot': 0},
        arrays={'WP_psych_dossier_index_array': [1, 2, 3, 4, 5, 6, 7, 8]},
        countries={t: G.State(tag=t, flags=['WP_psych_directorate_participant']) for t in ('CZE', 'BUL', 'POL', 'HUN', 'ROM', 'DDR', 'USA')},
    )


for name, win, selected in [('wp_dashboard', 'WP_Psychotronics_dashboard_window', 0),
                            ('wp_record_2_czechoslovak', 'WP_Psychotronics_record_file_window', 2),
                            ('wp_record_8_western', 'WP_Psychotronics_record_file_window', 8)]:
    t1 = time.time()
    r = G.Renderer(data, state(selected), 'WP_Psychotronics_gui.gui', 'WP_Psychotronics_gui.txt')
    r.render(win, os.path.join(out, name + '.png'))
    print('%s: %.1fs' % (name, time.time() - t1))
    for line in r.report:
        print('   ' + line)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
