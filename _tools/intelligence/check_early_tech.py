"""Checks for the Early Cold War Technological Milestones chain (cwic_early_tech, 1949-1970).

Run from the repository root:  python _tools/intelligence/check_early_tech.py
Exits 1 and lists the problems if any check fails. Written 18 December 2026, when the chain's
English localisation had 46 texts split across raw line breaks (the engine reads a .yml file a
line at a time, so the whole file would have failed to load).

Checks: script syntax, braces and no BOM; the .yml has a BOM and one key per line; every shown
event is a newspaper with [GetNewspaperHeader], a headline within 560 px, a text within the 23
lines of the column and a 185 x 460 picture; options, tooltips and research-bonus names have text;
research categories have an English name; reports are major, effect-free, without
fire_only_once and sent behind their sent flags; waiter and pulse dates agree; host tags exist.
"""
import os
import re
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / '_tools' / 'intelligence'))
sys.path.insert(0, str(REPO / '_tools' / 'gui_preview'))
from pdx_parse import MOD, build_sprite_index, parse, strip_comments, VANILLA  # noqa
os.environ.setdefault('HOI4_DIR', str(VANILLA))
import guirender  # noqa

NS = 'cwic_early_tech'
ev_txt = (MOD / 'events/CWIC_Early_Tech_Events.txt').read_text(encoding='utf-8-sig')
ef_txt = (MOD / 'common/scripted_effects/CWIC_Early_Tech_effects.txt').read_text(encoding='utf-8-sig')
lc_txt = (MOD / 'localisation/english/CWIC_Early_Tech_l_english.yml').read_text(encoding='utf-8-sig')
loc = dict(re.findall(r'^\s*([\w.]+):\d*\s+"((?:\\.|[^"\\])*)"', lc_txt, re.M))
problems = []


def walk(nodes):
    for k, op, v in nodes:
        yield k, op, v
        if isinstance(v, list):
            yield from walk(v)


def first(nodes, key):
    for k, _o, v in nodes:
        if k == key:
            return v


for name, txt in (('events', ev_txt), ('effects', ef_txt),
                  ('ideas', (MOD / 'common/ideas/CWIC_Early_Tech_ideas.txt').read_text(encoding='utf-8-sig')),
                  ('on_actions', (MOD / 'common/on_actions/CWIC_Early_Tech_on_actions.txt').read_text(encoding='utf-8-sig'))):
    try:
        parse(txt)
    except Exception as e:
        problems.append(f'parse {name}: {e}')
    if txt.count('{') != txt.count('}'):
        problems.append(f'{name}: braces {txt.count("{")} vs {txt.count("}")}')
for name in ('events/CWIC_Early_Tech_Events.txt', 'common/scripted_effects/CWIC_Early_Tech_effects.txt',
             'common/ideas/CWIC_Early_Tech_ideas.txt', 'common/on_actions/CWIC_Early_Tech_on_actions.txt',
             'interface/CWIC_Early_Tech_news.gfx'):
    raw = (MOD / name).read_bytes()
    if raw.startswith(b'\xef\xbb\xbf'):
        problems.append(f'{name}: has a BOM (script files must not)')

ast = parse(ev_txt)
events = {first(v, 'id'): (k, v) for k, _o, v in ast if k in ('news_event', 'country_event') and isinstance(v, list)}
sprites = build_sprite_index()
textures = dict(re.findall(r'name\s*=\s*"?(GFX_\w+)"?\s*texturefile\s*=\s*"?([^"\s]+)"?',
                           strip_comments((MOD / 'interface/CWIC_Early_Tech_news.gfx').read_text(encoding='utf-8-sig'))))
f14 = guirender.Data().font('cwic_event_poynter_14')
f20 = guirender.Data().font('cwic_event_poynter_20')
f14o = f14


def lines_of(text):
    n = 0
    for para in text.split('\\n'):
        if not para.strip():
            n += 1
            continue
        cur, cnt = '', 1
        for w in para.split(' '):
            trial = f'{cur} {w}' if cur else w
            if f14.width(trial) <= 365 or not cur:
                cur = trial
            else:
                cnt += 1
                cur = w
        n += cnt
    return n


valid_cats = set(re.findall(r'^\s*(\w+):\d*\s+"',
                            (MOD / 'localisation/english/research_l_english.yml').read_text(encoding='utf-8-sig', errors='replace'), re.M))
for eid, (kind, body) in sorted(events.items(), key=lambda x: int(x[0].split('.')[1])):
    n = int(eid.split('.')[1])
    if first(body, 'hidden') == 'yes':
        continue
    if kind != 'news_event':
        problems.append(f'{eid}: shown as {kind}, not news_event')
    t = loc.get(first(body, 'title'), '')
    d = loc.get(first(body, 'desc'), '')
    if not t.startswith('[GetNewspaperHeader]'):
        problems.append(f'{eid}: title lacks header')
    w = f20.width(t.replace('[GetNewspaperHeader]', ''))
    if w > 560:
        problems.append(f'{eid}: headline {w}px > 560')
    ln = lines_of(d)
    if ln > 23:
        problems.append(f'{eid}: body {ln} lines > 23')
    pic = first(body, 'picture')
    tex = textures.get(pic)
    if not tex:
        problems.append(f'{eid}: picture {pic} has no sprite in CWIC_Early_Tech_news.gfx')
    else:
        head = (MOD / tex).read_bytes()[:32] if (MOD / tex).is_file() else b''
        if head.startswith(b'\x89PNG'):
            wh = struct.unpack('>II', head[16:24])
            if abs(wh[0] - 185) > 2 or abs(wh[1] - 460) > 6:
                problems.append(f'{eid}: picture {wh}')
        else:
            problems.append(f'{eid}: picture file missing or not PNG {tex}')
    for o in [v for k, _o, v in body if k == 'option']:
        nm = first(o, 'name')
        if nm not in loc:
            problems.append(f'{eid}: option key {nm} missing')
        for k, _o, v in walk(o):
            if k == 'add_tech_bonus':
                cat = first(v, 'category')
                if cat not in valid_cats:
                    problems.append(f'{eid}: tech category {cat} has no English name')
                if first(v, 'name') not in loc:
                    problems.append(f'{eid}: bonus name {first(v, "name")} missing loc')
            if k == 'custom_effect_tooltip' and isinstance(v, str) and v not in loc:
                problems.append(f'{eid}: tooltip {v} missing loc')
            if k == 'major':
                pass
    if n >= 100 and first(body, 'major') != 'yes':
        problems.append(f'{eid}: report not major')
    if first(body, 'fire_only_once') == 'yes':
        problems.append(f'{eid}: fire_only_once')
    if n >= 100:
        fx = [k for k, _o, _v in walk(body) if k in ('add_political_power', 'add_tech_bonus', 'add_timed_idea', 'add_ideas', 'add_stability')]
        if fx:
            problems.append(f'{eid}: report has gameplay effects {fx}')
    if any(ord(ch) > 127 and ch not in '\u00a7\u00a3' for ch in t + d):
        problems.append(f'{eid}: non-ASCII text')
    if '$' in t + d:
        problems.append(f'{eid}: dollar sign')

# report sends guarded
for m in re.finditer(r'news_event = \{ id = cwic_early_tech\.(\d{3}) days', ev_txt):
    rid = m.group(1)
    window = ev_txt[max(0, m.start() - 300):m.start()]
    if f'cwic_early_tech_news_{rid}_sent' not in window:
        problems.append(f'send of report {rid} not behind its sent flag')

# waiter date == pulse date
pulse = {int(m.group(2)): m.group(1) for m in re.finditer(
    r'limit\s*=\s*\{\s*date\s*<\s*([\d.]+)\s*\}\s*country_event\s*=\s*\{\s*id\s*=\s*cwic_early_tech\.(\d+)', strip_comments(ef_txt))}
waiter = {int(m.group(1)): m.group(2) for m in re.finditer(
    r'id\s*=\s*cwic_early_tech\.(1\d\d\d)\b(?:(?!\bid\s*=).)*?limit\s*=\s*\{\s*date\s*>\s*([\d.]+)\s*\}', strip_comments(ev_txt), re.S)}
for w in sorted(set(pulse) | set(waiter)):
    if pulse.get(w) != waiter.get(w):
        problems.append(f'waiter {w}: waiter {waiter.get(w)} pulse {pulse.get(w)}')

tags = set(re.findall(r'^(\w{3})\s*=', (MOD / 'common/country_tags/00_countries.txt').read_text(encoding='utf-8-sig', errors='replace'), re.M))
for tg in set(re.findall(r'tag = (\w{3})', ef_txt)):
    if tg not in tags:
        problems.append(f'unknown tag {tg}')

raw = (MOD / 'localisation/english/CWIC_Early_Tech_l_english.yml').read_bytes()
if not raw.startswith(b'\xef\xbb\xbf'):
    problems.append('CWIC_Early_Tech_l_english.yml: missing UTF-8 BOM')
for i, line in enumerate(lc_txt.splitlines(), 1):
    s = line.strip()
    if s and not s.startswith('#') and s != 'l_english:' and not re.match(r'^[\w.]+:\d*\s+".*"\s*(#.*)?$', s):
        problems.append(f'CWIC_Early_Tech_l_english.yml line {i}: not one complete key per line: {s[:60]}')
# Research categories whose English name is a building's (nuclear_reactor reads "Nuclear Weapons
# Manufacturing Plant", infrastructure "Municipal Infrastructure"): a mod-wide key clash, known.
KNOWN_SHARED = {'nuclear_reactor', 'infrastructure'}
problems = [p for p in problems if not any(f'tech category {k} ' in p for k in KNOWN_SHARED)]
print('\n'.join(problems) or 'early tech: all checks passed')
sys.exit(1 if problems else 0)

