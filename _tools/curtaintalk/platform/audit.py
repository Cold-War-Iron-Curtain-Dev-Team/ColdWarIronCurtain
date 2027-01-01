"""Verify native traces and USA's serialized HC variables in a HOI4 text save."""
import argparse
import hashlib
import json
import mmap
import re
from pathlib import Path

COUNTRY = re.compile(rb"\n\t([A-Z0-9]{3})=\{\r?\n\t\tinstances_counter=")
VALUE = re.compile(rb"\n\t\t\t(hc_\w+)=(-?[\d.]+)")
WINDOWS = "desk calc note drive prefs book atlas media".split()
FRESH = """historical_lock created copy_independent move cycle_blocked deep_copy
atomic_full recursive_delete exploration profile_change profile_resume mac9
win95 mount_campaign seven_windows before_save""".split()
RELOAD = """restored independent_close book_resume atlas_to_factbook media_stop
replay resume_calculation edit_after_reload explore_restored campaign_restored""".split()


def inspect_save(file):
    with file.open("rb") as handle, mmap.mmap(handle.fileno(), 0, access=mmap.ACCESS_READ) as data:
        if data[:7] != b"HOI4txt":
            raise ValueError("Expected a text save")
        date = re.search(rb'date="([\d.]+)"', data[:512])[1].decode()
        start = data.find(b"\ncountries={")
        if start < 0:
            raise ValueError("No country section")
        usa = next(m for m in COUNTRY.finditer(data, start) if m[1] == b'USA')
        end = COUNTRY.search(data, usa.end()).start()
        var = data.find(b"\n\t\tvariables={", usa.end(), end)
        stop = data.find(b"\n\t\t}", var, end)
        if var < 0 or stop < 0:
            raise ValueError("Missing USA variables")
        values = {k.decode()[3:]:float(v) for k,v in VALUE.findall(data,var,stop)}
        flags = sorted(set(x.decode() for x in re.findall(rb"\n\s*hc_(\w+)=",data[usa.end():var])))
        digest = hashlib.sha256(data).hexdigest()
    return dict(date=date, sha256=digest, flags=flags, values=values)


def audit(root, reload=False):
    phase = 'reload' if reload else 'fresh'
    log = (root/'logs/game.log').read_text(errors='replace')
    errors = (root/'logs/error.log').read_text(errors='replace').splitlines()
    related = [line for line in errors if re.search(r'\bhc_|HCChar|HCPage|HCStatus|HCType',line,re.I)]
    ok = re.findall(r'HCQA\|PASS\|(\w+)',log)
    failed = re.findall(r'HCQA\|(?:FAIL|BLOCKED)\|[^\n]+',log)
    expected_cases = RELOAD if reload else FRESH
    if ok != expected_cases:
        failed.append(f"Unexpected test sequence. Expected {expected_cases}, got {ok}")
    if any(log.count('HCQA|'+event+'|'+phase+'|')!=1 for event in ('BEGIN','END')):
        failed.append("Incomplete or repeated test run")
    if related:
        failed.append('Native package errors in error.log')
    state = {}
    if not reload:
        state = inspect_save(root/'save games/autosave.hoi4')
        if not state['date'].startswith('1949.6.'):
            failed.append("Wrong autosave date")
        for flag in WINDOWS+['qa_complete']:
            if flag not in state['flags']:
                failed.append('Missing window or marker '+flag)
        layout = json.loads((Path(__file__).resolve().parents[1]/'factbook/layout.json').read_text(encoding='utf8'))
        expected = dict(os=4,entry=42,playing=2,film=3,year=1980,mute=1,color=3,
                        page=list(layout).index('country.USA')+1,
                        d1_type=2,d2_parent=1,d2_ch0=1,d2_ch10=2,d3_ch0=3,
                        d3_ch10=4,d3_parent=0,d4_type=0,d8_type=0,slot=2,
                        xd1_ch0=24,xd1_ch10=25,xcolor1=1)
        for key,value in expected.items():
            if state['values'].get(key,0)!=value:
                failed.append(f"{key}: expected {value}, read {state['values'].get(key)}")
    else:
        state = inspect_save(root/'save games/HC-June.hoi4')
        if not state['date'].startswith('1949.6.'):
            failed.append('Reload source was not a June autosave')
    trace = [line for line in log.splitlines() if 'HCQA|' in line]
    return dict(phase=phase, passed=ok, failures=failed, related_errors=related, trace=trace, save=state)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--reload',action='store_true')
    opts=parser.parse_args()
    result=audit(opts.root,opts.reload)
    (opts.root/'audit.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result['phase'],len(result['passed']),'checks passed',result['save']['date'],result['save']['sha256'])
    for failure in result['failures']:
        print(failure)
    raise SystemExit(int(bool(result['failures'])))
