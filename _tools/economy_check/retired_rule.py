"""Files whose only changes since RULE_ORACLE were reviewed and leave the money rules alone: the retirement of the Economy Simulation rule
and its Disabled option (2026-12-29), and the move of factory grants to the Industrial Capacity pool (2026-12-30, ic_grants.py),
households set aside by script instead of the game (2026-12-30),
the monthly call of public works (2026-12-30) and the performance of each state (2026-12-30), and one rule for mines and wells
(2026-12-31): the old development decisions are gone and other resource decisions draw on the deposit. Coal as a traded good and the coal use of
steelworks (2026-12-31), lower political power costs of economic policies (2026-12-31); what an AI country builds, minerals of content counted
against the deposit (site_grants.py), and bonuses that now act on freight and on arms speed (2027-01-01).
Education weights and paces, rules on the older HDI scale, the education of 1980 and the growth tuning (2027-01-02).

    python retired_rule.py FILE...   pin the current contents of these files (paths below the mod folder) after a review

A worktree file with exactly the pinned contents reads as its RULE_ORACLE text, so the migration censuses keep comparing
against the contents they approved. The rule was removed by folding cwic_economy_enabled to yes and cwic_economy_disabled
to no; each folded file was checked to mean the same as before.
"""
import functools
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MOD = 'Cold War Iron Curtain'
RULE_ORACLE = '52b2359102'
PINS = Path(__file__).with_name('retired_rule.json')
REMOVED = ('common/dynamic_modifiers/CWIC_game_rule_modifiers.txt', 'common/scripted_localisation/CWIC_economy_rule_loc.txt',
           'common/decisions/rgo_development_northamerica.txt', 'common/decisions/rgo_development_eastern_bloc.txt',
           'common/decisions/rgo_development_indevalpha.txt', 'localisation/english/rgo_eastern_bloc_l_english.yml',
           'common/ai_strategy/CWIC_dynamic_building_targets.txt')


def digest(raw):
    return hashlib.sha256(raw.replace(b'\r\n', b'\n')).hexdigest()


@functools.cache
def pins():
    return json.loads(PINS.read_text())


@functools.cache
def before(path):
    return subprocess.run(['git', 'show', f'{RULE_ORACLE}:{MOD}/{path}'], cwd=REPO, capture_output=True, check=True).stdout


def read(path):
    """Worktree bytes, or the bytes at RULE_ORACLE when only reviewed changes were made since."""
    file = REPO / MOD / path
    if path in REMOVED and not file.exists():
        return before(path)
    raw = file.read_bytes()
    if pins().get(path) != digest(raw):
        return raw
    text = before(path).replace(b'\r\n', b'\n')
    return text.replace(b'\n', b'\r\n') if b'\r\n' in raw else text


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    kept = json.loads(PINS.read_text()) if PINS.exists() else {}
    kept.update({p: digest((REPO / MOD / p).read_bytes()) for p in sys.argv[1:]})
    PINS.write_text(json.dumps(dict(sorted(kept.items())), indent=1) + '\n')
    print(len(kept), 'files pinned')
