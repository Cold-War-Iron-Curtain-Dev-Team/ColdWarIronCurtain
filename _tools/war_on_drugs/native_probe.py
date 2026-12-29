"""Create a disposable HOI4 profile for an accelerated policy smoke test.
This does not launch the game, edit launcher settings or touch a normal campaign.
"""
from pathlib import Path
import argparse
import json
import re

MOD=Path(__file__).resolve().parents[2]/'Cold War Iron Curtain'

def probe(year):
    body=[]
    def check(label,condition):
        body.append('if = { limit = { '+condition+' } log = "CWIC_WOD|PASS|'+label+'" }'
                    ' else = { log = "CWIC_WOD|FAIL|'+label+'" }')
    def run(n):
        body.extend(['wod_daily_congress = yes']*n)
    check('startup','has_country_flag = wod_initialized check_variable = { wod_market^num = 23 }')
    if year==1980:
        check('history','has_country_flag = wod_act has_country_flag = wod_dea check_variable = { wod_cap = 10 } check_variable = { wod_schedule^0 = 1 }')
    else:
        check('history','NOT = { has_country_flag = wod_act } check_variable = { wod_cap = 0 }')
    body.append('set_variable = { wod_cap = 8 } wod_ensure_country = yes')
    check('idempotent','check_variable = { wod_cap = 8 }')
    initial_checks=body[:2]
    del body[:2]
    # Run the accelerated fixture at teardown. Leave the ordinary congressional
    # queue and the budget alone until the opening story has been recorded.
    body.append('''set_country_flag = ak_hi_state
        set_variable = { US_HOUSE_SIZE = 435 }
        set_variable = { dem_house_caucus = 225 }
        set_variable = { moderate_dem = 24 }
        set_variable = { moderate_gop = 16 }
        wod_open_draft = yes
        set_variable = { wod_offer = 12 }
        wod_committee_cap = yes
        set_variable = { wod_phase = 3 } wod_request_floor = yes''')
    run(16)
    check('house','check_variable = { wod_phase = 5 } NOT = { has_country_flag = law_passing }')
    body.append('set_country_flag = law_passing')
    run(4)
    check('blocked','check_variable = { wod_phase = 5 } check_variable = { wod_offer = 10 }')
    body.append('clr_country_flag = law_passing')
    run(1)
    check('senate','check_variable = { wod_days = 15 } has_country_flag = wod_floor')
    run(15)
    check('enacted','has_country_flag = wod_act check_variable = { wod_cap = 10 } NOT = { has_country_flag = wod_pending }')
    body.append('''set_variable = { healthcare_expenditure = 0.020 }
        set_variable = { wod_health_cost = 0 }
        set_variable = { wod_prevent = 0 }
        set_variable = { wod_research = 0 }
        set_variable = { wod_funded = 10 }
        set_variable = { wod_transfer = 6 }
        set_variable = { wod_miami = 6 }
        set_variable = { wod_clinics = 8 }
        set_variable = { wod_staff = 8 }
        wod_rebalance = yes
        wod_rebalance = yes
        wod_update_services = yes
        wod_florida_month = yes''')
    check('net','check_variable = { wod_added = 4 } check_variable = { wod_health_cost = 0.004 } check_variable = { wod_rest = 4 }')
    check('clinics','check_variable = { wod_admit_south = 48 } check_variable = { wod_admit_north = 32 }')
    body.append('''set_variable = { wod_staff = 1 }
        wod_update_services = yes
        wod_market_month = yes
        set_variable = { wod_coverage = 8 }
        wod_place_month = yes''')
    check('capacity','check_variable = { wod_served = 2 }')
    check('district','check_variable = { wod_beds > 0 } 1638 = { has_state_flag = wod_place }')
    # Miami occupies slot 15. Its report adds one index point to the
    # district sample before outreach. Read the sample in state scope.
    body.append('''1638 = { set_temp_variable = { wod_probe_sample = wod_local_report } }
        add_to_temp_variable = { wod_probe_sample = 1 }
        log = "CWIC_WOD|METRO|[?wod_probe_sample]|[?wod_reported^15]|[?wod_residents^15]|[?wod_national_pop]"''')
    check('metro','check_variable = { wod_probe_sample > 1 } check_variable = { wod_reported^15 = wod_probe_sample } check_variable = { wod_residents^15 > 0 } check_variable = { wod_national_pop > wod_urban_pop }')
    body.append('log = "CWIC_WOD|END"')
    # Wait for the ordinary monthly dispatcher and a real choice before teardown.
    expected=209 if year==1980 else 200
    cutoff='1980.3.15' if year==1980 else '1949.7.15'
    watch=f'''if = {{
                limit = {{ NOT = {{ has_country_flag = wod_probe_observed }} }}
                if = {{
                    limit = {{
                        has_country_flag = wod_chapter_{expected}
                        check_variable = {{ wod_months > 0 }}
                        OR = {{ check_variable = {{ wod_file = {expected}0 }} check_variable = {{ wod_file = {expected}1 }} }}
                        check_variable = {{ wod_archive^num = 1 }}
                    }}
                    set_country_flag = wod_probe_observed
                    log = "CWIC_WOD|MONTH|PASS|{year}|[?wod_file]"
                }}
                else_if = {{
                    limit = {{ date > {cutoff} }}
                    set_country_flag = wod_probe_observed
                    log = "CWIC_WOD|MONTH|FAIL|{year}|[?wod_months]|[?wod_file]"
                }}
            }}'''
    return '''on_actions = {
    on_daily_USA = {
        effect = {
            if = {
                limit = { NOT = { has_country_flag = wod_probe_started } }
                set_country_flag = wod_probe_started
                log = "CWIC_WOD|START|[GetDateText]|[?wod_phase]|[?wod_cap]|[?wod_market^num]"
                '''+'\n                '.join(initial_checks)+'''
            }
            if = {
                limit = { NOT = { has_country_flag = wod_probe_observed } }
                log = "CWIC_WOD|DAY|[GetDateText]|[?wod_months]|[?wod_file]"
            }
            '''+watch+'''
            if = {
                limit = { has_country_flag = wod_probe_observed NOT = { has_country_flag = wod_probe_finished } }
                set_country_flag = wod_probe_finished
                if = {
                    limit = { has_country_flag = law_passing }
                    log = "CWIC_WOD|FLOOR|[?usa_vote_deadline]"
                    USA_finish_congress_vote = yes
                }
                '''+'\n                '.join(body)+'''
                log = "CWIC_WOD|STATE|[?wod_phase]|[?wod_cap]|[?wod_house]|[?wod_senate]|[?wod_beds]|[?wod_health_cost]|[?wod_transfer]|[?wod_admit_south]|[?wod_admit_north]"
            }
        }
    }
}
'''

def profile(root,year):
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=False)
    overlay=root/'mod/policy_probe'
    def put(path,data):
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(data,encoding='utf8')
    cwic=(MOD/'descriptor.mod').read_text(encoding='utf-8-sig')
    put(root/'mod/cwic.mod',re.sub('(?m)^path=.*$',f'path="{MOD.as_posix()}"',cwic))
    put(root/'mod/probe.mod','name="Drug Policy Smoke Test"\ndependencies={ "Cold War Iron Curtain Dev Build" }\n'
        'replace_path="common/bookmarks"\nreplace_path="tests"\npath="'+overlay.as_posix()+'"\n')
    (overlay/'tests').mkdir(parents=True)
    bookmark='1980.txt' if year==1980 else 'the_gathering_storm.txt'
    text=(MOD/'common/bookmarks'/bookmark).read_text(encoding='utf-8-sig')
    if year==1980:
        text=text.replace('default_country = "USA"','default_country = "USA"\n\t\tdefault = yes',1)
        put(overlay/'common/defines/zzzz_probe.lua','NDefines.NGame.START_DATE = "1980.1.1.12"\n')
    put(overlay/'common/bookmarks'/bookmark,text)
    put(overlay/'common/on_actions/zz_wod_probe.txt',probe(year))
    # Apply only to this new observer profile. Reduce GPU/commit pressure when
    # other CWIC instances are running, and keep probe saves off the cloud.
    put(root/'settings.txt',"""graphics={
    size={ x=1280 y=720 }
    fullScreen=no
    borderless=no
    max_refresh_rate=30
    multi_sampling=0
    shadows=no
    disable_3d_model_viewer=yes
}
mapRenderingOptions={
    texture_quality=2
    draw_hires_terrain=no
    draw_map_full_res=no
    draw_trees=no
    draw_citysprawl=no
    draw_water_reflections=no
    draw_units=no
    draw_buildings=no
    draw_postfx=no
}
autosave="NEVER"
autosave_tocloud=no
save_career_to_cloud=no
""")
    put(root/'dlc_load.json',json.dumps(dict(disabled_dlcs=[],enabled_mods=['mod/cwic.mod','mod/probe.mod'])))
    print(f'"-userdir={root.as_posix()}" -hands_off -start_tag=USA -start_speed=5 -noaudio -skipintro -windowed')
    return root

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path,help='new profile directory that does not exist')
    parser.add_argument('year',type=int,choices=[1949,1980])
    args=parser.parse_args()
    profile(args.directory,args.year)
