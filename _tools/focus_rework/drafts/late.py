"""Builder for the late leader trees (successors after 1977, to 1991).

Every late tree has the same frame so twenty of them stay consistent:
  - the shared Five-Year Plans it lives through (kit.PLANS, 10th to 12th);
  - two to four domestic branches and one foreign-policy branch of ten focuses each, laid out on one template that passes
    shape.py (wide rows, an exclusive pair, merges);
  - the shared branch The World in the Eighties (SOV_World80.txt), the same real events for every late leader.
A draft's data.py holds SPEC and calls tree(SPEC); late_game.py writes the game files from the same SPEC.

Branch items: ten (name, card text, date floor or None). Slot 0 is the branch root; slots 4 and 5 are an exclusive pair
(4 historical, 5 alternative). Card text uses the kit's phrases ('stability up', 'TAG opinion up' ...) and '<Meter word> +N'.
"""
import kit

# (dx, y, prerequisite groups) for the ten slots of a branch; 'R' is the tree's start event
SLOTS = [(1.5, 1, ['R']), (0, 2, [0]), (1.5, 2, [0]), (3, 2, [0]), (0.25, 3, [1, 2]), (1.25, 3, [1, 2]), (2.75, 3, [3]),
         (0.75, 4, ['4|5']), (2.25, 4, ['4|5', 6]), (1.5, 5, [7, 8])]
WX = 40   # draft x of the shared world branch

# The World in the Eighties: (id, name, x, y, cost, pre, ex, date, hist, alt, fx)
WORLD = [
    ('W0', 'The World in the Eighties', 46, 0, 35, [], [], None, 0, 0, 'The last decade of the Cold War: political power up'),
    ('W1', 'The Olympic Boycott', 41.5, 1, 35, ['W0'], [], '1980.07.19', 0, 0, 'Moscow holds its Games: people content'),
    ('W2', 'Solidarity', 43, 1, 35, ['W0'], [], '1980.08.31', 0, 0, 'The Gdansk agreement: POL opinion up'),
    ('W3', 'The Iran-Iraq War', 44.5, 1, 35, ['W0'], [], '1980.09.22', 0, 0, 'Arms for Baghdad: IRQ opinion up'),
    ('W4', 'Reagan', 47.5, 1, 35, ['W0'], [], '1981.01.20', 0, 0, 'The evil empire speech: war support up'),
    ('W5', 'Chernobyl', 49, 1, 35, ['W0'], [], '1986.04.26', 0, 0, 'Reactor No. 4 explodes: stability down'),
    ('W6a', 'Martial Law in Poland', 42, 2, 35, ['W2'], ['W6b'], '1981.12.13', 1, 0, 'Jaruzelski acts: POL opinion up'),
    ('W6b', 'Let Solidarity Stand', 43, 2, 35, ['W2'], ['W6a'], '1981.12.13', 0, 1, 'POL opinion up, Party irritated'),
    ('W7', 'The Euromissiles', 44.5, 2, 35, ['W3', 'W4'], [], '1983.11.23', 0, 0, 'Pershings in Europe; Geneva walked out of: war support up'),
    ('W8', 'KAL 007', 46, 2, 35, ['W4'], [], '1983.09.01', 0, 0, 'The airliner shot down: USA opinion down'),
    ('W9', 'Able Archer', 47.5, 2, 35, ['W4'], [], '1983.11.07', 0, 0, 'The war scare passes: stability up'),
    ('W10', 'Chernobyl: Glasnost or Silence', 49, 2, 35, ['W5'], [], '1986.05.14', 0, 0, 'Tell the world: political power up'),
    ('W11a', 'Stay in Afghanistan', 42.5, 3, 35, ['W6a|W6b', 'W7'], ['W11b'], '1985.03.01', 0, 1, 'War support up, stability down'),
    ('W11b', 'Leave Afghanistan', 43.5, 3, 35, ['W6a|W6b', 'W7'], ['W11a'], '1988.04.14', 1, 0, 'The Geneva Accords: stability up'),
    ('W12', 'Reykjavik', 45.25, 3, 35, ['W8', 'W9'], [], '1986.10.11', 0, 0, 'The summit nearly ends nuclear weapons: USA opinion up'),
    ('W13', 'The INF Treaty', 47, 3, 35, ['W9', 'W12'], [], '1987.12.08', 0, 0, 'Intermediate missiles abolished: USA opinion up, stability up'),
    ('W14', 'Spitak', 48.75, 3, 35, ['W10'], [], '1988.12.07', 0, 0, 'The Armenian earthquake: armenian_opinion up'),
    ('W15', 'The Autumn of Nations', 44, 4, 35, ['W11a|W11b', 'W12'], [], '1989.06.04', 0, 0, 'Poland votes, Berlin opens: decide what the bloc may do'),
    ('W16a', 'Let the Bloc Go', 45, 5, 35, ['W15'], ['W16b'], '1989.11.09', 1, 0, 'The Sinatra doctrine: stability down, USA opinion up'),
    ('W16b', 'Hold the Bloc', 46, 5, 35, ['W15'], ['W16a'], '1989.11.09', 0, 1, 'Tanks if needed: war support up, stability down'),
    ('W17', 'The Gulf Crisis', 47.75, 4, 35, ['W13', 'W14'], [], '1990.08.02', 0, 0, 'Iraq invades Kuwait: vote with the UN or veto'),
    ('W18', 'The Paris Charter', 47.25, 5, 35, ['W16a|W16b', 'W17'], [], '1990.11.21', 0, 0, 'The end of the Cold War signed: stability up'),
]

WSHIFT = 8.5   # the world branch sits at draft x 50-57.5 in every late tree (room for six branches before it)
def world_nodes(n):
    for i, name, x, y, c, pre, ex, f, hist, alt, fx in WORLD:
        n(i, name, x + WSHIFT, y, c, pre, ex, f=f, tag='choice' if ex else 'lever', hist=hist, alt=alt, fx=[fx], was=['Shared: The World in the Eighties'])

def tree(S):
    n, N = kit.new()
    kit.fyp(n, S['plans'])
    n('R', S['intro'][0], 30, 0, 0, tag='event', kind='event', fx=[S['intro'][1]], was=[S['intro'][2]])
    branches = S['branches'] + [S['fp']]
    x0 = 22
    meta_b = []
    for b, (bname, items) in enumerate(branches):
        assert len(items) == 10, (bname, len(items))
        p = 'ABCDEF'[b]
        for k, ((dx, y, pre), it) in enumerate(zip(SLOTS, items)):
            name, fx, f = (it + (None,))[:3]
            pre2 = []
            for g in pre:
                pre2.append('R' if g == 'R' else '|'.join(f'{p}{q}' for q in str(g).split('|')))
            ex = [f'{p}5'] if k == 4 else [f'{p}4'] if k == 5 else []
            n(f'{p}{k}', name, x0 + dx, y, 35 if k in (0, 4, 5) else 50, pre2, ex, f=f,
              tag='unlock' if k == 0 else 'choice' if k in (4, 5) else 'lever', hist=int(k == 4), alt=int(k == 5), fx=[fx], was=[S.get('was', 'New')])
        meta_b.append([bname, x0, x0 + 3])
        x0 += 4.5 if b < len(branches) - 1 else 4.5
    world_nodes(n)
    for x in N:   # in the draft only: world events before the leader's start are simply available
        if x['id'].startswith('W') and x['f'] and tuple(map(int, x['f'].split('.'))) < tuple(map(int, S['start'].split('.'))):
            x['f'] = None
    meta_b.append(['The World in the Eighties', 41.5 + WSHIFT, 49 + WSHIFT])
    END = S['end']
    ORDER = kit.auto_order(N, S['start'], END)
    nav = [[b[0][:14], b[1]] for b in meta_b]
    META = kit.meta(f'{S["key"]}_tree_draft.html', S['title'] + ' Draft', S['hero_h'], S['hero_p'], S['sub'], nav, 'A0', S['end_label'],
                    meta_b, S['plans'], 59, rows=7, foreign=[[x0 - 4.5, x0 - 1], [41.5 + WSHIFT, 58]],
                    panel=f'<h3>{S["meter"][0]} (proposed mechanic)</h3><small>{S["meter"][1]}, 0 to 100, starts at {S["meter"][2]}</small><p>{S["meter"][3]}</p>')
    TABLES = dict(EV=S.get('ev', []), MV=S.get('mv', []), DF=S.get('df', []), INB=[], FLG=[[S['meter'][1], S['meter'][0], 'read by the succession']])
    return N, S['start'], END, ORDER, META, TABLES  # data.py also sets SLIP = 90
