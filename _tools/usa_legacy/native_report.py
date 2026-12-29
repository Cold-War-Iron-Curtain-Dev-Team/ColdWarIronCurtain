"""Require complete game-log evidence from a native_cycles.py test profile."""
import argparse
import collections
import mmap
from pathlib import Path
import re

YEARS = range(1980,2001,4)
def read(path):
    return path.read_text(encoding='utf-8-sig',errors='replace')

def civic_fields(f):
    with f.open('rb') as stream,mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as save:
        if not save[:7]==b'HOI4txt':
            raise ValueError('Use -force_text_save for the test profile')
        # usl_* belongs to the USA only. Each flag and variable appears once.
        entries=dict(re.findall(rb'\n[ \t]+(usl_[a-zA-Z0-9_^]+)=([0-9.-]+|\{)',save))
        return {k.decode():val.decode() for k,val in entries.items()}

def saved_state(root, year):
    """Check the engine's real text save without reading the full world into memory."""
    saves=list((root/'save games').glob('TEST_FAIL_usl_capture_save_only_*.hoi4'))
    if len(saves)!=1:return [],[f'Expected one final test snapshot, found {len(saves)}']
    f=saves[0]
    v=civic_fields(f)
    issues=[]
    def require(test,message):
        if not test:issues.append(message)
    for flag in ('usl_qa_done','usl_inaugurated','usl_certified'):
        require(v.get(flag)=='{',f'save missing {flag}')
    require('usl_deadline' not in v and 'usl_awaiting_handover' not in v,'stale or defaulted transition')
    winners=[]
    for y in YEARS:
        require(v.get(f'usl_final_{y}')=='{',f'save missing election result {y}')
        w=[key for key in v if key.startswith('usl_winner_') and key.endswith(str(y)[-2:])]
        require(len(w)==1,f'expected one saved winner for {y}: {w}')
        winners.extend(k.removeprefix('usl_winner_') for k in w)
    require(sum(k.startswith('usl_vp_') for k in v)==1,'expected one active VP')
    for name,count in [('editions',42),('organizers',8),('passed',2),('failed',2)]:
        require(v.get('usl_'+name)==str(count),f'unexpected count for {name}')
    movements=('labor','clinics','farms','parents','access','justice','libraries','privacy')
    for name in movements:
        require(f'usl_seen_{name}_report' in v and f'usl_{name}_organizing' not in v,
                f'missing final report or unexpired intervention for {name}')
    for y in range(1982,2000,4):
        require(f'usl_house_{y}' in v,f'missing midterm record for {y}')
    require(0<=int(v.get('usl_trust','-1'))<=100,'invalid final public trust')
    arrays={}
    for key in ['bills','sponsors','executives','results','house','senate','vote_dates']:
        require(v.get('usl_'+key+'^num')=='4',f'wrong ledger length for {key}')
        arrays[key]=[int(v.get(f'usl_{key}^{i}','0')) for i in range(4)]
    outcomes=[1,2,1,2] if year==1949 else [2,1,2,1]
    require(arrays['results']==outcomes,'incorrect saved vote results')
    dates=arrays['vote_dates']
    require(min(dates)>0 and dates==sorted(dates),'lost or out-of-order vote dates')
    require(arrays['sponsors']==arrays['executives'],'unexpected change of executive within vote')
    for key in ['bills','sponsors']:
        require(len(set(arrays[key]))==4 and min(arrays[key])>0,f'undefined or duplicate {key} in ledger')
    require(int(v.get('usl_outgoing','0'))==arrays['executives'][-1],'lost incumbent on handover')
    require(int(v.get('usl_president','0'))>0 and v.get('usl_president')!=v.get('usl_outgoing'),'missing incoming term')
    bills=['farm_subsidy_elimination','farmer_relief_act','crime_control_act','gambling_and_telecommunication_deregulation_act']
    for i,b in enumerate(bills):
        state='passed' if outcomes[i]==1 else 'failed'
        require(f'usl_law_{b}_{state}' in v,f'missing {b} {state}')
        require((arrays['house'][i]>=217 and arrays['senate'][i]>=49)==(outcomes[i]==1),f'incorrect totals for {b}')
    resumed=root/'save games/USL_transition.hoi4'
    if resumed.is_file():
        prior=civic_fields(resumed)
        require('usl_awaiting_handover' in prior and 'usl_certified' in prior and 'usl_inaugurated' not in prior,'input save outside transition')
        require(prior.get('usl_president')==v.get('usl_outgoing'),'wrong outgoing term on reload')
        require(all(v.get(k)==val for k,val in prior.items() if k.startswith('usl_winner_')),'lost earlier elections on reload')
        require(all(v.get(k)==val for k,val in prior.items() if '^' in k),'vote ledger changed on reload')
        elected=[k.removeprefix('usl_elect_') for k in prior if k.startswith('usl_elect_')]
        require(len(elected)==1 and 'usl_winner_'+elected[0]+'_00' in v,'president-elect changed on reload')
    lines=[f"save {f.name} | {' '.join(winners)}",f"votes {arrays['results']} | sponsors {arrays['sponsors']} | incoming {v.get('usl_president')}"]
    reports=sum(f'usl_seen_{k}_report' in v for k in movements)
    midterms=sum(f'usl_house_{y}' in v for y in range(1982,2000,4))
    lines.append(f"movement reports {reports} | midterms {midterms} | editions {v.get('usl_editions')} | final trust {v.get('usl_trust')}")
    return lines,issues

def save_diagnostics(root,errors):
    """USL_transition is the file name for the entire world, including foreign data.

    Identify aircraft and AI errors by the actual save record, never by line
    number or by a fixed error allowance. Unknown records still fail the test.
    """
    path=root/'save games/USL_transition.hoi4'
    locations={}
    other=collections.Counter()
    for line in errors:
        found=re.search(r'in file: "save games/USL_transition\.hoi4" near line: (\d+)',line)
        if found and path.is_file():
            locations[int(found[1])]=line
    if not locations:return errors,other
    # Some HOI4 errors point to the last valid line before the offending row.
    wanted={n+i for n in locations for i in range(2)}
    last=max(wanted)
    rows={}
    with path.open('rb') as save:
        for n,row in enumerate(save,1):
            if n in wanted:rows[n]=row.strip()
            if n>=last:break
    unrelated=set()
    for n,line in locations.items():
        record=rows.get(n,b'')
        if b'usl_' in record or 'usl_' in line.split('in file:',1)[0].lower():continue
        if 'Invalid level ' in line and re.fullmatch(rb'\{\s*plane_\w+_upgrade \d+\s*}',record):
            other['aircraft upgrade']+=1
        elif ('Malformed token:' in line or 'Unexpected token:' in line) and record.startswith(b'ai_strategy=') and rows.get(n+1,b'').startswith(b'ai_strategy='):
            other['AI strategy']+=1
        else:continue
        unrelated.add(line)
    return [line for line in errors if line not in unrelated],other

def grade(root,year):
    base=root/'logs'
    log=read(base/'game.log')
    markers=[line.split('USLQA|',1)[-1].split('|') for line in log.splitlines() if 'USLQA|' in line]
    installed=collections.Counter(int(y) for y in re.findall(r'USL\|[^|\n]*\|(\d{4})\|[^|\n]*\|installed',log))
    passed=collections.Counter(m[1] for m in markers if m[0]=='PASS')
    issues=[f'failed {m[1]}' for m in markers if m[0]=='FAIL']
    expected={f'origin-{year}','observer','opening-leader','fresh','2000-ballot','editions','expired-intervention',
              'certified-before-handover','2001-inauguration','2001-leader-vp','retrospective','vote-history'}
    for bill in ('Farm_Subsidy_Elimination','Farmer_Relief_Act','Crime_Control_Act','Gambling_and_Telecommunication_Deregulation_Act'):
        expected.update((bill+'-proposal',bill+'-outcome'))
    expected.update(f'{y}-sponsor-and-executive' for y in (1984,1988,1992,1996))
    expected.add('distinct-sponsors')
    resume=(root/'save games/USL_transition.hoi4').exists()
    start='1949.6.1.2' if resume else {1949:'1949.5.23.1',1980:'1980.1.1.12'}[year]
    if re.findall(r'Start-date:\s*([0-9.]+)',log)!=[start]:
        issues.append(f'expected one engine start at {start}')
    if resume:
        expected={'certified-before-handover','2001-inauguration','2001-leader-vp','retrospective','vote-history'}
        if installed!=collections.Counter({2000:1}):issues.append('incorrect installations on reload')
    elif sum(m[0]=='HISTORICAL' for m in markers)!=1:
        issues.append('historical rules not set in test profile')
    for y in (() if resume else YEARS):
        paths=[m[0] for m in markers if m[0] in ('REGULAR','GUIDED') and m[1]==str(y)]
        path='GUIDED' if year==1980 and y<2000 else 'REGULAR'
        if paths!=[path]:issues.append(f'{y} expected {path}, got {paths}')
        if y<2000:
            expected.update((f'{y}-winner',f'{y}-tree-term-vp'))
        if path=='REGULAR':expected.add(f'{y}-conventions')
        if installed[y]!=1:issues.append(f'{y} installations {installed[y]}')
    for key in sorted(expected):
        if passed[key]!=1:issues.append(f'{key} pass count {passed[key]}')
    for key in (('END',) if resume else ('OPEN','END')):
        if sum(m[0]==key and m[1]==str(year) for m in markers)!=1:issues.append(f'missing or repeated {key} for {year}')
    if sum(m[0] in ('CLEAR','DISPUTED') for m in markers)!=1:issues.append('missing or repeated 2000 result')
    if not re.search(r'\['+str(year)+r'\.\d+\.\d+\.\d+\]: USLQA\|'+('END' if resume else 'OPEN'),log):
        issues.append('game start year not found in engine timestamps')
    tests='\n'.join(read(p) for p in (base/'tests').glob('*.log'))
    if tests.count('OK - usl_complete ')!=1 or 'FAIL - usl_complete' in tests:
        issues.append('expected exactly one successful usl_complete in logs/tests')
    err=read(base/'error.log')
    # Broad enough to catch persistent triggered-effect and localisation errors
    # as well as parse failures in the temporary accelerated calendar.
    relevant=re.compile(r'\busl(?:qa|ife)?[_.]|USA_civic|usl_probe\.txt|USA_1990s_Administrations|USA_congress_vote_effects|(?:events[/\\])?USA\.txt(?::| line )\s*[45]\d{3}',re.I)
    errors,external=save_diagnostics(root,[line for line in err.splitlines() if relevant.search(line)])
    if errors:issues.append(f'{len(errors)} matching game error lines, inspect error.log')
    lines=['Engine start '+start]+['|'.join(m) for m in markers if m[0] not in ('PASS','FAIL')]
    state_lines,state_issues=saved_state(root,year)
    lines.extend(state_lines)
    for record,count in external.items():
        lines.append(f'Other save diagnostics | {record}: {count} (see error.log)')
    issues.extend(state_issues)
    lines.extend(f'ERROR {line}' for line in dict.fromkeys(errors[:15]))
    lines.extend('CHECK '+item for item in issues)
    lines.append(f'{year} | {sum(passed.values())} passes | {len(issues)} U.S. issues | installations {sum(installed.values())}')
    return '\n'.join(lines),issues

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin',type=int,choices=[1949,1980])
    parser.add_argument('profile',type=Path)
    args=parser.parse_args()
    message,issues=grade(args.profile,args.origin)
    print(message)
    raise SystemExit(bool(issues))
