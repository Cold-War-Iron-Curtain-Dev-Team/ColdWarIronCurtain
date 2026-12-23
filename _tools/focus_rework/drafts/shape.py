"""Shape check for a draft's clicked tree: is it wide and parallel, or a string of single focuses?

Usage (from drafts/): python shape.py <draft> [<draft> ...]

Per branch (the META branches that are not objective plans) it reports:
  corridor  the longest run of focuses where each has one parent that has only that one child (a straight line)
  width     focuses per occupied row (how many things can be taken side by side)
  merges    focuses that need two or more parents (AND), where parallel lines join
Rules (Focus_Tree_Rework_Swarm_Prompt.md, "Wide, not long"): corridor <= 2, width >= 2, at least one merge per branch.
"""
import sys, os, collections

def load(d):
    ns = {}
    exec(compile(open(os.path.join(d, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
    return ns

def check(d):
    ns = load(d)
    N = [x for x in ns['N'] if x['k'] == 'focus']
    ids = {x['id'] for x in N}
    parents = {x['id']: [p for g in x['pre'] for p in g.split('|') if p in ids] for x in N}
    groups = {x['id']: [g for g in x['pre'] if any(p in ids for p in g.split('|'))] for x in N}
    kids = collections.defaultdict(list)
    for c, ps in parents.items():
        for p in ps: kids[p].append(c)
    def corridor(i):
        n = 0
        while True:
            ps = parents[i]
            if len(ps) != 1 or len(kids[ps[0]]) != 1: return n
            n += 1; i = ps[0]
    branches = [b for b in ns['META']['branches'] if len(b) < 4]
    bad = 0
    print(f'## {d}: {len(N)} clicked')
    for name, lo, hi in branches:
        B = [x for x in N if lo - 0.01 <= x['x'] <= hi + 0.01]
        if not B: continue
        rows = collections.Counter(round(x['y']) for x in B)
        width = len(B) / len(rows)
        cor = max(corridor(x['id']) for x in B)
        merges = sum(1 for x in B if len(groups[x['id']]) >= 2)
        ok = cor <= 2 and width >= 2 and merges >= 1
        bad += not ok
        print(f'  {"ok  " if ok else "FAIL"} {name[:34]:34} focuses {len(B):2}  corridor {cor}  width {width:.1f}  merges {merges}')
    return bad

if __name__ == '__main__':
    sys.exit(1 if sum(check(d) for d in sys.argv[1:]) else 0)
