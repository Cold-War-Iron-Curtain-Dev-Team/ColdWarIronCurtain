"""Shared writer for draft -> game files (used by troika/ and malenkov/ to_game.py).

A generator builds a Cfg and calls write_tree / write_plans. Formatting (pretty, w) comes from zhukov/to_game.py.
"""
import os, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('zh_gen', os.path.join(HERE, 'zhukov', 'to_game.py'))
_zh = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_zh)   # writing is guarded by __main__
pretty, w = _zh.pretty, _zh.w

def load(draft):
    ns = {}
    exec(compile(open(os.path.join(HERE, draft, 'data.py'), encoding='utf-8').read(), 'data.py', 'exec'), ns)
    return ns

OP = lambda tag, m: f'if = {{ limit = {{ country_exists = {tag} }} {tag} = {{ add_opinion_modifier = {{ target = SOV modifier = {m} }} }} }}'

class Cfg:
    """N: focus/obj nodes; prefix: id prefix; tree_of(x) -> key; xoff: key -> draft x offset;
    words: [(text in fx, effect line)]; extra / obj_reward: id -> list; avail: id -> (tooltip text, trigger); cond: id -> [(tooltip, trigger)];
    icon(x, key) -> sprite."""
    def __init__(self, N, prefix, tree_of, xoff, words, extra, obj_reward, cond, icon, avail=None):
        self.N, self.tree_of, self.xoff, self.words = N, tree_of, xoff, words
        self.extra, self.obj_reward, self.cond, self.icon, self.avail = extra, obj_reward, cond, icon, avail or {}
        self.by = {x['id']: x for x in N}
        self.gid = {x['id']: prefix + x['id'].lower() for x in N}

    def word_effects(self, x):
        txt = ' '.join(x['fx'])
        return [e for w_, e in self.words if w_ in txt]

    def same(self, a, b):
        return self.tree_of(a) == self.tree_of(b) or self.tree_of(b).startswith('plan')

    def focus_block(self, x, shared=False):
        key, G = self.tree_of(x), self.gid
        L = [f'\t{"shared_focus" if shared else "focus"} = {{', f'\t\tid = {G[x["id"]]}', f'\t\ticon = {self.icon(x, key)}',
             '\t\ttext_icon = Soviet_focus_style', '\t\tsearch_filters = { IC_FILTER }', f'\t\tcost = {round((x["c"] or 35) / 5)}',
             f'\t\tx = {int(round((x["x"] + self.xoff[key]) * 2))}', f'\t\ty = {int(round(x["y"]))}']
        for g in x['pre']:
            ps = [p for p in g.split('|') if p in G and self.same(x, self.by[p])]
            if ps: L.append('\t\tprerequisite = { ' + ' '.join(f'focus = {G[p]}' for p in ps) + ' }')
        if x['ex']:
            L.append('\t\tmutually_exclusive = { ' + ' '.join(f'focus = {G[e]}' for e in x['ex'] if e in G) + ' }')
        if x['k'] == 'obj':
            conds = self.cond.get(x['id'], [])
            L.append('\t\tavailable = {')
            L += [f'\t\t\tcustom_trigger_tooltip = {{ tooltip = {G[x["id"]]}_c{i}_tt {trig} }}' for i, (_, trig) in enumerate(conds)]
            L += ['\t\t\thidden_trigger = { always = no }', '\t\t}']
            L.append('\t\tbypass = { ' + (' '.join(trig for _, trig in conds) if conds else 'always = yes') + ' }')
            rew = self.obj_reward.get(x['id']) or self.obj_reward.get(x['id'][:2]) or ['add_political_power = 10']
            L.append('\t\tbypass_effect = { ' + ' '.join(rew) + ' }')
            L.append('\t\tcompletion_reward = { effect_tooltip = { ' + ' '.join(rew) + ' } }')
            L.append('\t\tai_will_do = { factor = 0 }')
        else:
            av = ([f'date > {x["f"]}'] if x['f'] else []) + ([f'custom_trigger_tooltip = {{ tooltip = {G[x["id"]]}_av_tt {self.avail[x["id"]][1]} }}'] if x['id'] in self.avail else [])
            if av: L.append('\t\tavailable = { ' + ' '.join(av) + ' }')
            rew = self.word_effects(x) + self.extra.get(x['id'], []) or ['add_political_power = 25']
            L += ['\t\tcompletion_reward = {'] + [f'\t\t\t{r}' for r in rew] + ['\t\t}']
            L.append('\t\tai_will_do = { factor = %s }' % ('1' if x['alt'] else '10'))
        L.append('\t}')
        return '\n'.join(L)

    def tree_text(self, tree_id, key, roots):
        out = ['focus_tree = {', f'\tid = {tree_id}', '\tcountry = { factor = 0 }', '\tdefault = no', '\treset_on_civilwar = no',
               '\tinitial_show_position = { x = 0 y = 0 }']
        out += [f'\tshared_focus = {self.gid[r]}' for r in roots]
        out += [self.focus_block(x) for x in self.N if self.tree_of(x) == key]
        return '\n'.join(out + ['}']) + '\n'

    def plans_text(self, header):
        return '\n'.join([header] + [self.focus_block(x, shared=True) for x in self.N if self.tree_of(x).startswith('plan')]) + '\n'

    def loc_lines(self):
        q = lambda s: s.replace('"', "'")
        L = []
        for x in self.N:
            g = self.gid[x['id']]
            L += [f' {g}:0 "{q(x["n"])}"', f' {g}_desc:0 "{q(" ".join(x["fx"]) or x["n"])}"']
            if x['id'] in self.avail:
                L.append(f' {g}_av_tt:0 "{q(self.avail[x["id"]][0])}"')
            if x['k'] == 'obj':
                L += [f' {g}_c{i}_tt:0 "{q(t)}"' for i, (t, _) in enumerate(self.cond.get(x['id'], []))]
        return L

def choice_events(ns, choices, pic='GFX_report_event_soviet_purge_trial'):
    """choices: {i: (title, desc, [(option text, effects, trigger or None)])} -> event text and loc lines."""
    q = lambda s: s.replace('"', "'")
    L, loc = [f'add_namespace = {ns}', ''], []
    for i, (t, d, opts) in choices.items():
        L += ['country_event = {', f'\tid = {ns}.{i}', f'\ttitle = {ns}.{i}.t', f'\tdesc = {ns}.{i}.d', f'\tpicture = {pic}', '\tis_triggered_only = yes']
        for j, o in enumerate(opts):
            txt, eff = o[0], o[1]; trig = o[2] if len(o) > 2 else None
            L += ['\toption = {', f'\t\tname = {ns}.{i}.o{j}'] + ([f'\t\ttrigger = {{ {trig} }}'] if trig else []) + [f'\t\t{eff}', f'\t\tai_chance = {{ base = {10 if j == 0 else 5} }}', '\t}']
            loc.append(f' {ns}.{i}.o{j}:0 "{q(txt)}"')
        L += ['}', '']
        loc += [f' {ns}.{i}.t:0 "{q(t)}"', f' {ns}.{i}.d:0 "{q(d)}"']
    return '\n'.join(L), loc
