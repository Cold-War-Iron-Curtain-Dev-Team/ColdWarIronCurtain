"""Richer game content for the drafts: icons that match the focus, national spirits that grow along a branch,
decisions for one-off actions and dated events for history.

  icons     pick_icon(name, text, used) scores the mod's 16,890 focus icons whose texture exists (icon_index.json,
            985 of them Soviet) against the focus name and card, prefers Soviet icons and never repeats one in a tree.
  spirits   Spirit(id, picture, tiers=[{modifiers}...]): T1 at the branch root, swap_ideas to T2/T3 further down.
  decisions decisions_text(category, items): one-off actions with a political power cost and their own effects.
  events    dated(ns, i, flag, date, title, desc, options): a hidden poll that fires a real event on its historical date.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
_IDX = json.load(open(os.path.join(HERE, 'icon_index.json')))
STOP = {'gfx', 'focus', 'goal', 'goals', 'generic', 'the', 'of', 'and', 'a', 'to', 'in', 'on', 'for', 'icon', 'tt', 'new', 'with', 'by', 'from', 'at', 'is', 'up', 'down', 'before', 'after', 'first', 'kept', 'over', 'into', 'only', 'more', 'less', 'old', 'our', 'its', 'his', 'all', 'one', 'two', 'three', 'make', 'take', 'last', 'great', 'big'}
SYN = {'party': ['party', 'congress', 'presidium', 'kremlin', 'politburo', 'communist'], 'congress': ['congress', 'party', 'kremlin'],
       'army': ['army', 'soldier', 'military', 'tank', 'troops'], 'marshal': ['marshal', 'general', 'military', 'army'], 'defence': ['defense', 'military', 'army'],
       'kgb': ['kgb', 'nkvd', 'secret', 'police', 'spy', 'intelligence'], 'organs': ['nkvd', 'kgb', 'secret', 'police'], 'mvd': ['nkvd', 'police', 'kgb'],
       'purge': ['purge', 'trial', 'arrest', 'repression'], 'trial': ['trial', 'court', 'purge'], 'plan': ['plan', 'industry', 'factory', 'five'],
       'economy': ['economy', 'industry', 'factory'], 'industry': ['industry', 'factory', 'industrial'], 'farm': ['farm', 'agriculture', 'grain', 'tractor', 'kolkhoz'],
       'grain': ['grain', 'wheat', 'agriculture', 'farm'], 'land': ['farm', 'agriculture', 'land'], 'river': ['river', 'dam', 'canal', 'water'], 'canal': ['canal', 'river', 'water'],
       'railway': ['railway', 'rail', 'train'], 'gulag': ['gulag', 'camp', 'prison', 'labor'], 'nationalities': ['ethnic', 'nation', 'people', 'deport'],
       'deport': ['deport', 'train', 'exile'], 'germany': ['german', 'germany', 'berlin'], 'berlin': ['berlin', 'german'], 'korea': ['korea', 'korean'],
       'china': ['china', 'chinese', 'mao'], 'egypt': ['egypt', 'arab'], 'bomb': ['nuclear', 'bomb', 'atom'], 'hydrogen': ['nuclear', 'bomb', 'atom'],
       'stalin': ['stalin'], 'port': ['naval', 'port', 'navy', 'harbor'], 'arthur': ['naval', 'port'], 'missiles': ['missile', 'rocket'], 'bombers': ['bomber'], 'doctors': ['doctor', 'medical', 'hospital'], 'russian': ['russian', 'russia'], 'tito': ['tito', 'yugoslavia', 'yugoslav'], 'succession': ['succession', 'leader', 'kremlin'], 'testament': ['letter', 'document', 'decree'], 'tito': ['tito', 'yugoslav'],
       'warsaw': ['warsaw', 'pact', 'alliance'], 'doctrine': ['diplomacy', 'foreign', 'treaty'], 'treaty': ['treaty', 'pact', 'agreement'], 'fisheries': ['fish', 'sea'],
       'irrigation': ['irrigation', 'water', 'farm'], 'heavy': ['heavy', 'industry', 'steel'], 'steel': ['steel', 'industry'], 'space': ['space', 'rocket', 'satellite'],
       'computer': ['computer', 'cybernetic', 'electronics'], 'reform': ['reform', 'economy'], 'constitution': ['constitution', 'law', 'decree']}

def _tok(s):
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    return [w for w in re.split(r'[^a-z0-9]+', s.lower()) if w and w not in STOP and not w.isdigit()]
FOREIGN = re.compile(r'^GFX_(?!SOV|USSR|ussr)([A-Z]{2,3}|usa\d*|us)_', re.I)
_ITOK = [(k, sov, set(w[:5] for w in _tok(k[4:]))) for k, sov in _IDX if 'shine' not in k.lower()]
import collections, math
_DF = collections.Counter(w for _, _, ts in _ITOK for w in ts)
_W = lambda w: 1 / math.log(2 + _DF.get(w, 0))   # rare words count more

def pick_icon(name, text, used, fallback='GFX_generic_focus_ussr_the_kremlin', override=None):
    if override:
        used.add(override); return override
    ws = {}
    for w in _tok(name):
        ws[w[:5]] = max(ws.get(w[:5], 0), 2.0)
        for s in SYN.get(w, []): ws.setdefault(s[:5], 0.6)
    for w in _tok(text):
        ws.setdefault(w[:5], 0.5)
    best, bs = None, 0
    for k, sov, toks in _ITOK:
        if k in used: continue
        s = sum(v * _W(w) for w, v in ws.items() if w in toks)
        if not s: continue
        s = s / (1 + 0.1 * len(toks)) + (0.15 if sov else 0) - (0.4 if FOREIGN.match(k) else 0)
        if s > bs: best, bs = k, s
    if best is None:
        pool = [k for k, sov, _ in _ITOK if sov and k not in used]
        best = pool[len(used) % len(pool)] if pool else fallback
    used.add(best)
    return best

class Spirit:
    """A national spirit with tiers; tiers is a list of modifier dicts (cumulative values, not increments)."""
    def __init__(self, sid, name, picture, tiers, desc=''):
        self.id, self.name, self.picture, self.tiers, self.desc = sid, name, picture, tiers, desc
    def key(self, t): return self.id if t == 0 else f'{self.id}_{t + 1}'
    def add(self): return f'add_ideas = {self.key(0)}'
    def up(self, t):   # move to tier t (0-based) from whatever tier is held
        held = ' '.join(f'remove_ideas = {self.key(i)}' for i in range(len(self.tiers)) if i != t)
        return f'hidden_effect = {{ {held} }} add_ideas = {self.key(t)}'
    def ideas(self):
        out = []
        for t, mods in enumerate(self.tiers):
            m = ' '.join(f'{k} = {v}' for k, v in mods.items())
            out.append(f'\t\t{self.key(t)} = {{\n\t\t\tremoval_cost = -1\n\t\t\tpicture = {self.picture}\n\t\t\tallowed = {{ always = no }}\n\t\t\tmodifier = {{ {m} }}\n\t\t}}')
        return '\n'.join(out)
    def loc(self):
        L = []
        for t in range(len(self.tiers)):
            nm = self.name + ('' if t == 0 else f' ({["", "II", "III", "IV"][t]})')
            L += [f' {self.key(t)}:0 "{nm}"', f' {self.key(t)}_desc:0 "{self.desc}"']
        return L

def ideas_file(spirits, header):
    return header + '\nideas = {\n\tcountry = {\n' + '\n'.join(s.ideas() for s in spirits) + '\n\t}\n}\n'

def decisions_text(cat, title, icon, visible, items, picture='GFX_decision_generic_political_discourse'):
    """items: (id, name, desc, cost, visible trigger or None, available trigger or None, effect, ai factor). Returns (category, decisions, loc)."""
    c = (f'{cat} = {{\n\ticon = {icon}\n\tallowed = {{ original_tag = SOV }}\n\tvisible = {{ {visible} }}\n\tvisible_when_empty = no\n'
         '\tpriority = { base = 10 }\n}\n')
    D, L = [f'{cat} = {{'], [f' {cat}:0 "{title}"']
    for i, name, desc, cost, vis, av, eff, ai in items:
        D += [f'\t{i} = {{', '\t\ticon = generic_civil_support', f'\t\tcost = {cost}', '\t\tfire_only_once = yes']
        if vis: D.append(f'\t\tvisible = {{ {vis} }}')
        if av: D.append(f'\t\tavailable = {{ {av} }}')
        D += [f'\t\tcomplete_effect = {{ {eff} }}', f'\t\tai_will_do = {{ factor = {ai} }}', '\t}']
        L += [f' {i}:0 "{name}"', f' {i}_desc:0 "{desc}"']
    D.append('}')
    return c, '\n'.join(D) + '\n', L

def dated(ns, i, flag, date, title, desc, options, pic='GFX_report_event_generic_communist_congress', news=False):
    """A visible event on a real date for the route that holds flag, plus the hidden poll that fires it. options: (text, effect)."""
    kind = 'news_event' if news else 'country_event'
    E = [f'{kind} = {{', f'\tid = {ns}.{i}', f'\ttitle = {ns}.{i}.t', f'\tdesc = {ns}.{i}.d', f'\tpicture = {pic}', '\tis_triggered_only = yes']
    if news: E += ['\tmajor = yes']
    L = [f' {ns}.{i}.t:0 "{title}"', f' {ns}.{i}.d:0 "{desc}"']
    for j, (txt, eff) in enumerate(options):
        trig = ' trigger = { tag = SOV }' if news and j == 0 else (' trigger = { NOT = { tag = SOV } }' if news and j == 1 else '')
        E += [f'\toption = {{ name = {ns}.{i}.o{j}{trig} {eff} ai_chance = {{ base = {10 if j == 0 else 5} }} }}']
        L.append(f' {ns}.{i}.o{j}:0 "{txt}"')
    E.append('}')
    poll = (f'country_event = {{\n\tid = {ns}.{i + 100}\n\thidden = yes\n\ttrigger = {{ original_tag = SOV has_country_flag = {flag} date > {date} }}\n'
            f'\tmean_time_to_happen = {{ days = 1 }}\n\tfire_only_once = yes\n\timmediate = {{ {"news_event" if news else "country_event"} = {{ id = {ns}.{i} }} }}\n}}')
    return '\n'.join(E) + '\n' + poll + '\n', L
