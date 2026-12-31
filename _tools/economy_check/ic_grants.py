#!/usr/bin/env python3
"""Keeps granted factories in the Industrial Capacity pool.

    python ic_grants.py            rewrite offsite civilian and military factories into pool grants
    python ic_grants.py --check    fail when a script still grants them offsite

Factory buildings give no capacity themselves, so an offsite one does nothing. A grant is
    add_to_variable = { cwic_ic_gc = 2 tooltip = cwic_ic_gc_tt }
with cwic_ic_gm for military industry; IC_Industrial_Capacity.txt adds it to the pool. Other offsite buildings stay as they are.
"""
import re
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
GRANT = re.compile(r'\badd_offsite_building\s*=\s*\{([^{}]*)\}')
POOL = {'industrial_complex': 'cwic_ic_gc', 'arms_factory': 'cwic_ic_gm'}


def rewrite(text):
    """The text with every civilian or military offsite grant outside comments replaced, and their number."""
    code = re.sub(r'#[^\r\n]*', lambda m: ' ' * len(m[0]), text)
    out, at, found = [], 0, 0
    for m in GRANT.finditer(code):
        field = dict(re.findall(r'(\w+)\s*=\s*(\S+)', m[1]))
        pool = POOL.get(field.get('type'))
        if not pool:
            continue
        out += [text[at:m.start()], f"add_to_variable = {{ {pool} = {field['level']} tooltip = {pool}_tt }}"]
        at, found = m.end(), found + 1
    return ''.join(out) + text[at:], found


def main():
    check, files, total = '--check' in sys.argv, [], 0
    for folder in ('common', 'events', 'history'):
        for path in sorted((MOD / folder).rglob('*.txt')):
            text = path.read_bytes().decode('utf-8', 'surrogateescape')
            if 'add_offsite_building' not in text:
                continue
            new, found = rewrite(text)
            if found:
                files.append(path.relative_to(MOD).as_posix())
                total += found
                if not check:
                    path.write_bytes(new.encode('utf-8', 'surrogateescape'))
    print('\n'.join(files))
    print(f'{total} grants in {len(files)} files', 'left offsite' if check else 'moved to the pool')
    return bool(check and files)


if __name__ == '__main__':
    sys.exit(main())
