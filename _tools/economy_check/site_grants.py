#!/usr/bin/env python3
"""Keeps minerals granted by content on the books of the deposits.

    python site_grants.py            add the missing entries
    python site_grants.py --check    fail when a grant has no entry or the wrong one

A focus, event, idea or decision may still open a mine with add_resource: the country gets what the text says, at once and
without paying. The entry behind it counts the units against the deposit, so Mines and Wells cannot sell the same ore again:
    add_resource = { type = steel amount = 8 }              add_to_variable = { cwic_dep_og_steel = 8 }
    add_resource = { type = oil amount = 8 state = 126 }    hidden_effect = { 126 = { add_to_variable = { cwic_dep_og_oil = 8 } } }
Food has no deposit. IC_scripted_effects.txt is left alone: there fallout destroys output, which frees no ore.
The game does not read subfolders of national_focus.
"""
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
MINERALS = ('oil', 'aluminium', 'tungsten', 'steel', 'chromium', 'coal')
SKIP = ('IC_scripted_effects.txt',)
GRANT = re.compile(r'\badd_resource\s*=\s*\{([^{}]*)\}')


def entry(kind, amount, state):
    add = f'add_to_variable = {{ cwic_dep_og_{kind} = {amount} }}'
    return f'hidden_effect = {{ {state} = {{ {add} }} }}' if state else add


def rewrite(text):
    """The text with an entry behind every mineral grant outside comments, and the number added."""
    code = re.sub(r'#[^\r\n]*', lambda m: ' ' * len(m[0]), text)
    out, at, found = [], 0, 0
    for m in GRANT.finditer(code):
        field = dict(re.findall(r'(\w+)\s*=\s*(\S+)', m[1]))
        if field.get('type') not in MINERALS:
            continue
        want = entry(field['type'], field['amount'], field.get('state'))
        if text[m.end():].lstrip().startswith(want):
            continue
        out += [text[at:m.end()], ' ' + want]
        at, found = m.end(), found + 1
    return ''.join(out) + text[at:], found


def main():
    check, files, total = '--check' in sys.argv, [], 0
    for folder in ('common', 'events'):
        for path in sorted((MOD / folder).rglob('*.txt')):
            if path.name in SKIP or 'national_focus' in path.parts[:-2]:
                continue
            text = path.read_bytes().decode('utf-8', 'surrogateescape')
            if 'add_resource' not in text:
                continue
            new, found = rewrite(text)
            if found:
                files.append(path.relative_to(MOD).as_posix())
                total += found
                if not check:
                    path.write_bytes(new.encode('utf-8', 'surrogateescape'))
    print('\n'.join(files))
    print(f'{total} mineral grants in {len(files)} files', 'without an entry' if check else 'entered')
    return bool(check and files)


if __name__ == '__main__':
    sys.exit(main())
