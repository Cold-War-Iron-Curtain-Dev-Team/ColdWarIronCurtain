"""Preview renders of the Black Operations case files: the folder with its
register, the Service Ledger and the Cuban sheet, in the manila (USA) and grey
(SOV) papers, and the folder tab. usage: render_blackops_files.py outdir"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guirender as G  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
data = G.Data()
GUI, SGUI = 'CWIC_Espionage_case_files.gui', 'IC_Espionage_Folder_case_files.txt'
HALF = ['Bay_of_Pigs_Project_Setup', 'Infilitrated_Cuba_Cuba_Project_Token', 'Contacted_Insurgents_Cuba_Project_Token',
        'Psychological_Warfare_Havana_Token', 'Recruited_Cuban_Pilots_Token', 'Acquired_Aircraft_for_Cuban_Project_Token', 'Brigade_2506_Token']
ALL = HALF + ['Pilots_Trained_Cuba_Project_Token', 'Cuban_Liberation_Air_Force_Token', 'Rayo_Base_Token', 'Operation_Puma_Token',
              'Diversionary_Strikes_Cuba_Project_Token', 'Bay_of_Pigs_Start_Token']


def state(tag='USA', selected=0, flags=(), outcome=0):
    cuba = 'Bay_of_Pigs_Project_Setup' in flags
    return G.State(
        tag=tag, date=(1961, 4, 20), flags=list(flags),
        vars={'CWIC_esp_cf_open': 1, 'CWIC_esp_cf_sheet_open': 1 if selected else 0, 'CWIC_esp_cf_selected': selected,
              'CWIC_esp_ledger_completed': 12, 'CWIC_esp_ledger_succeeded': 8, 'CWIC_esp_ledger_detected': 3,
              'CWIC_esp_ledger_failed': 4, 'CWIC_esp_ledger_unseen': 9,
              'CWIC_esp_bop_outcome': outcome, 'Bay_of_Pigs_Trained_Recruits': 400 if outcome else 0, 'Bay_of_Pigs_Ships': 4 if outcome else 0,
              'paramilitary_toggle': 2},
        arrays={'CWIC_esp_cf_index_array': [1, 2] if cuba else [1],
                'CWIC_esp_cf_row_array': {0: [], 1: [11, 12, 13, 14, 15], 2: [21, 22, 23, 24, 25]}[selected],
                'black_ops_project_list': [100, 1000]},
    )


def folder(name, st):
    r = G.Renderer(data, st, GUI, SGUI)
    cv = r.render('CWIC_esp_case_files_folder_window', os.path.join(out, name + '.png'))
    if st.vars['CWIC_esp_cf_selected']:
        r.ctx_sgui = r.sgui.get('CWIC_esp_case_files_sheet_window', [])
        win = r.window('CWIC_esp_case_files_sheet_window')
        pos = G.get(win, 'position', [])
        ox, oy = 24 + int(G.num(G.get(pos, 'x'))), 24 + int(G.num(G.get(pos, 'y')))
        r.container(cv, win, ox, oy, (0, 0, cv.w, cv.h), st)
        G.save_png(os.path.join(out, name + '.png'), cv.w, cv.h, cv.d)
    return r


for name, st in (('bo_folder_register_usa', state(flags=HALF)),
                 ('bo_folder_ledger_usa', state(selected=1, flags=HALF)),
                 ('bo_folder_cuba_half', state(selected=2, flags=HALF)),
                 ('bo_folder_cuba_failed', state(selected=2, flags=ALL, outcome=1)),
                 ('bo_folder_ledger_sov', state(tag='SOV', selected=1))):
    t1 = time.time()
    r = folder(name, st)
    print('%s: %.1fs' % (name, time.time() - t1))
    for line in r.report:
        print('   ' + line)
for name, st in (('bo_tab_usa', state()), ('bo_tab_sov', state(tag='SOV'))):
    r = G.Renderer(data, st, GUI, SGUI)
    r.render('CWIC_esp_case_files_tab_window', os.path.join(out, name + '.png'))
    print(name)
print('unknown triggers (evaluated false):', dict(sorted(data.unknown.items(), key=lambda kv: -kv[1])[:25]))
print('missing:', sorted(data.missing)[:40])
