"""Print one draft's clicked branches row by row, with parents, to plan a reshape. Usage: python rows.py <draft> [branch substring]"""
import sys, os, collections
ns = {}; exec(open(os.path.join(sys.argv[1], 'data.py'), encoding='utf-8').read(), ns)
N = [x for x in ns['N'] if x['k'] in ('focus', 'event')]
for name, lo, hi, *r in ns['META']['branches']:
    if r or (len(sys.argv) > 2 and sys.argv[2].lower() not in name.lower()): continue
    B = sorted([x for x in N if lo - 0.01 <= x['x'] <= hi + 0.01], key=lambda x: (x['y'], x['x']))
    print(f'## {name} [{lo}-{hi}]')
    for y in sorted({x['y'] for x in B}):
        print(f'  y{y}: ' + ' | '.join(f"{x['id']}@{x['x']}{'*' if x['ex'] else ''}{'['+x['f']+']' if x['f'] else ''} <{';'.join(x['pre'])}> {x['n'][:22]}" for x in B if x['y'] == y))
