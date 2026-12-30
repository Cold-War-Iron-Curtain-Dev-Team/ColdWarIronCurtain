"""Audit a full 1980 campaign without assuming who wins or how Congress votes."""
import argparse
import re
import mmap
import filecmp
from pathlib import Path

from native_report import YEARS, civic_fields, read


def timeline(profiles):
    """Keep only the played portion of each segment and verify every reload."""
    logs = []
    previous_stamp = ()
    for earlier, later in zip(profiles, profiles[1:]):
        start, = [p for p in (later/'save games').glob('*.hoi4')
                  if not p.name.startswith(('autosave','TEST_'))]
        with start.open('rb') as stream:
            stamp = tuple(map(int,re.search(rb'\ndate="([\d.]+)"',stream.read(512))[1].split(b'.')))
        assert stamp > previous_stamp, 'Provide earlier profiles in chronological order'
        archived = earlier/f'checkpoints/{stamp[0]}-{stamp[1]:02d}.hoi4'
        assert filecmp.cmp(start,archived,shallow=False),'Continuation save differs from checkpoint'
        assert 'Start-date: '+'.'.join(map(str,stamp)) in read(later/'logs/game.log'), 'Wrong reload date'
        for line in read(earlier/'logs/game.log').splitlines():
            when = re.search(r'\[(\d{4}\.\d\d\.\d\d\.\d\d)\]',line)
            if when and tuple(map(int,when[1].split('.'))) <= stamp:
                logs.append(line)
        previous_stamp = stamp
        print('Verified reload',archived.name)
    logs.append(read(profiles[-1]/'logs/game.log'))
    return '\n'.join(logs)


def check(profile, save, previous):
    profiles = [*previous,profile]
    game = timeline(profiles)
    errors = '\n'.join(read(p/'logs/error.log') for p in profiles)
    for p in profiles:
        for crash in (p/'crashes').glob('*/exception.txt'):
            print('Crash recorded in',crash)
    assert not re.search(r'(?i)usa_civic|uslife[._]|usl_|uslqa|usl_probe|USA_1990s_Administrations|USA_congress_vote_effects', errors), 'Check the profile error log'
    assert 'USLQA|FAIL' not in game, 'Failed native checkpoint'
    assert re.findall(r'USLQA\|PASS\|(\w+)\|', game) == [*map(str,YEARS), 'retrospective']
    months = re.findall(r'\[(\d{4})\.(\d\d)\.01\.\d\d\]: USLPLAY\|[^\n]+',game)
    # The engine can continue after the verification save is written.
    observed = [(int(y),int(m)) for y,m in months if (int(y),int(m)) <= (2001,2)]
    expected = [(i//12,i%12+1) for i in range(1980*12+1,2001*12+2)]
    assert observed == expected, f'Expected all 253 months through February 2001, saw {len(observed)}'
    print('Monthly records',len(observed))

    with save.open('rb') as stream:
        assert re.search(rb'\ndate="2001\.2\.1\.',stream.read(512)), 'Use the February 1 autosave'
        with mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ) as data:
            for flag, day in [(b'usl_ballot_2000',b'2000.11.7'),(b'usl_inaugurated',b'2001.1.20')]:
                matches = re.findall(rb'\s'+flag+rb'=\{[^{}]*?date="([\d.]+)"',data)
                assert len(matches)==1 and matches[0].startswith(day+b'.'),(flag,matches)
    v = civic_fields(save)
    installs = re.findall(r'\[(\d{4})\.01\.20\.\d\d\]: USL\|[^|\n]+\|(\d+)\|(\w+)\|installed',game)
    installed = re.findall(r'\[([0-9.]+)\]: USL\|[^\n]*\|installed',game)
    assert len(installed) == len(installs) == len(YEARS), f'Expected six January 20 handovers, saw {installed}'
    for year,(y,e,w) in zip(YEARS,installs):
        assert (int(y),int(e)) == (year+1,year)
        assert f'usl_final_{year}' in v
        winners = [k for k in v if k.startswith('usl_winner_') and k.endswith('_'+e[-2:])]
        assert winners == [f'usl_winner_{w}_{e[-2:]}'], (year,winners,w)
        print(f'{year} elected {w}, installed January 20, {y}')
    assert all(k in v for k in ('usl_certified','usl_inaugurated'))
    assert not any(k in v for k in ('usl_deadline','usl_awaiting_handover','usl_challenge'))
    assert sum(k.startswith('usl_vp_') for k in v)==1
    assert all(int(v['usl_'+k])>0 for k in ('president','outgoing'))
    assert all(f'usl_house_{y}' in v for y in range(1982,2000,4))
    assert 0<=int(v['usl_trust'])<=100
    assert v['usl_editions']=='42' and v['usl_organizers']=='8'
    assert all(f'usl_seen_{i}' in v for i in range(300,342)), 'Missing a newspaper edition'
    for name in ('labor','clinics','farms','parents','access','justice','libraries','privacy'):
        assert f'usl_seen_{name}_report' in v and f'usl_{name}_organizing' not in v,name
    print('5 midterms, 42 editions, 8 completed movements, public trust',v['usl_trust'])

    passed,failed = (int(v['usl_'+k]) for k in ('passed','failed'))
    total = passed+failed
    arrays = {}
    for k in ('bills','sponsors','executives','results','house','senate','vote_dates'):
        assert int(v[f'usl_{k}^num']) == total,k
        arrays[k] = [int(v[f'usl_{k}^{i}']) for i in range(total)]
    assert len(set(arrays['bills'])) == total
    for k in ('bills','sponsors','executives','vote_dates'):
        assert all(x>0 for x in arrays[k]),k
    assert arrays['vote_dates']==sorted(arrays['vote_dates'])
    assert arrays['results'].count(1)==passed and arrays['results'].count(2)==failed
    cross = sum(a!=b for a,b in zip(arrays['sponsors'],arrays['executives']))
    print(f'{total} votes, {passed} passed, {failed} defeated, {cross} cross-term')
    print('U.S. timeline verified. Review crashes and campaign settings separately.')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('profile',type=Path)
    cli.add_argument('--save',type=Path,help='Archived February 2001 autosave')
    cli.add_argument('--previous',type=Path,action='append',default=[],
                     help='Earlier profile with archived checkpoints. Repeat in chronological order.')
    args=cli.parse_args()
    check(args.profile,args.save or args.profile/'save games/autosave.hoi4',args.previous)
