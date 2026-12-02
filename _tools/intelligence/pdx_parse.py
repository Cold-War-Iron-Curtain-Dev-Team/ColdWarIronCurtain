"""Shared Clausewitz parsing helpers for the _tools/intelligence checkers.

Split out of check_merge.py so that check_museum.py can run on a branch that
does not carry the espionage files check_merge.py reads at import time.
strip_comments and build_sprite_index come from check_release_hygiene.py, which
imports check_merge.py.
"""
from __future__ import annotations

from pathlib import Path
import re

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
VANILLA = Path('G:/steamlbirary/steamapps/common/Hearts of Iron IV')
TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|>=|<=|!=|[{}=<>]|[^\s{}=<>!#]+')


def parse(text):
    tokens = [m[0] for m in TOKEN.finditer(text) if not m[0].startswith('#')]
    pos = 0

    def block(nested=False):
        nonlocal pos
        result = []
        while pos < len(tokens) and tokens[pos] != '}':
            key = tokens[pos].strip('"')
            pos += 1
            if pos >= len(tokens) or tokens[pos] not in ('=', '>', '<', '>=', '<=', '!='):
                # Clausewitz also permits bare lists (traits, filters, mouse
                # buttons). Variable/effect blocks are checked separately.
                result.append(('__value__', '=', key))
                continue
            op = tokens[pos]
            pos += 1
            if tokens[pos] == '{':
                pos += 1
                value = block(True)
            elif (
                tokens[pos].strip('"').lower() in ('rgb', 'hsv')
                and pos + 1 < len(tokens)
                and tokens[pos + 1] == '{'
            ):
                pos += 2
                value = block(True)
            else:
                value = tokens[pos].strip('"')
                pos += 1
            result.append((key, op, value))
        if nested:
            if pos >= len(tokens):
                raise ValueError('Unclosed block')
            pos += 1
        return result

    result = block()
    if pos != len(tokens):
        raise ValueError(f'Unexpected closing brace at token {pos}')
    return result


def strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        in_str = False
        buf = []
        for ch in line:
            if ch == '"':
                in_str = not in_str
            elif ch == '#' and not in_str:
                break
            buf.append(ch)
        out.append(''.join(buf))
    return '\n'.join(out)


def build_sprite_index() -> set[str]:
    sprites: set[str] = set()
    roots = [MOD / 'interface']
    if (VANILLA / 'interface').is_dir():
        roots.append(VANILLA / 'interface')
    pat = re.compile(r'\bname\s*=\s*"?(GFX_[A-Za-z0-9_]+)"?')
    for root in roots:
        for gfx in root.rglob('*.gfx'):
            text = strip_comments(gfx.read_text(encoding='utf-8-sig', errors='replace'))
            sprites.update(pat.findall(text))
    return sprites
