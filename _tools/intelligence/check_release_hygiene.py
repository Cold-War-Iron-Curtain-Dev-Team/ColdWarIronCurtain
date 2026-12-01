"""Release-hygiene validator for the MKUltra / Psychotronics / Espionage branch.

Run from the repository root:
    python "_tools/intelligence/check_release_hygiene.py"

Checks encoding/BOM, syntax invariants, texture & sprite integrity, English
localisation coverage, PNG bit depth, multi-country event safety, LaR operation
invariants, and branch cleanliness against development-branch and 9afe0eae25.
"""
from __future__ import annotations

import pathlib
import re
import struct
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_merge import MOD, parse  # noqa: E402

REPO = MOD.parent
VANILLA = pathlib.Path('G:/steamlbirary/steamapps/common/Hearts of Iron IV')


def merge_base() -> str:
    base = 'origin/development-branch'
    try:
        subprocess.check_output(['git', 'rev-parse', '--verify', base], cwd=REPO, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        base = 'development-branch'
    return subprocess.check_output(['git', 'merge-base', base, 'HEAD'], cwd=REPO, text=True).strip()


def changed_files() -> list[pathlib.Path]:
    mb = merge_base()
    tracked = subprocess.check_output(
        ['git', '-c', 'core.safecrlf=false', 'diff', '--name-only', mb],
        cwd=REPO, text=True,
    ).splitlines()
    untracked = subprocess.check_output(
        ['git', 'ls-files', '--others', '--exclude-standard'],
        cwd=REPO, text=True,
    ).splitlines()
    return sorted({REPO / p for p in tracked + untracked if (REPO / p).is_file()})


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


def build_loc_index() -> set[str]:
    keys: set[str] = set()
    roots = [MOD / 'localisation']
    if (VANILLA / 'localisation' / 'english').is_dir():
        roots.append(VANILLA / 'localisation' / 'english')
    pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"', re.M)
    for root in roots:
        for yml in root.rglob('*l_english.yml'):
            text = yml.read_text(encoding='utf-8-sig', errors='replace')
            keys.update(pat.findall(text))
    return keys


class ReleaseHygieneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.changed = changed_files()
        cls.sprites = build_sprite_index()
        cls.loc_keys = build_loc_index()

    def test_bom_encoding_and_braces_on_changed_files(self):
        bad_bom_yml = []
        bad_bom_script = []
        parse_errors = []
        for path in self.changed:
            if MOD not in path.parents:
                continue
            suf = path.suffix.lower()
            if suf not in ('.yml', '.txt', '.gui', '.gfx'):
                continue
            data = path.read_bytes()
            self.assertNotIn(b'\0', data, f'NUL byte in {path}')
            if suf == '.yml':
                if not data.startswith(b'\xef\xbb\xbf'):
                    bad_bom_yml.append(str(path.relative_to(MOD)))
                text = data.decode('utf-8-sig')
                if path.name.endswith('l_english.yml'):
                    self.assertIn('l_english:', text, str(path.relative_to(MOD)))
            else:
                if data.startswith(b'\xef\xbb\xbf'):
                    bad_bom_script.append(str(path.relative_to(MOD)))
                try:
                    parse(data.decode('utf-8'))
                except Exception as exc:
                    parse_errors.append(f'{path.relative_to(MOD)}: {exc}')
        self.assertEqual(bad_bom_yml, [], 'YML files missing UTF-8 BOM')
        self.assertEqual(bad_bom_script, [], 'Non-YML script/GUI/GFX files carrying a UTF-8 BOM')
        self.assertEqual(parse_errors, [], 'Brace/parse errors in changed script files')

    def test_no_invalid_check_variable_operators_in_changed_scripts(self):
        offenders = []
        pat = re.compile(r'check_variable\s*=\s*\{[^{}]*(?:<=|>=)')
        for path in self.changed:
            if MOD not in path.parents or path.suffix.lower() not in ('.txt', '.gui'):
                continue
            text = strip_comments(path.read_text(encoding='utf-8-sig', errors='replace'))
            if pat.search(text):
                offenders.append(str(path.relative_to(MOD)))
        self.assertEqual(offenders, [], 'Invalid <= / >= inside shorthand check_variable')

    def test_no_16bit_pngs_in_espionage_or_changed_assets(self):
        pngs = {p for p in self.changed if MOD in p.parents and p.suffix.lower() == '.png'}
        ops_dir = MOD / 'gfx' / 'interface' / 'operations'
        if ops_dir.is_dir():
            pngs.update(ops_dir.rglob('*.png'))
        bad = []
        for png in sorted(pngs):
            header = png.read_bytes()[:26]
            if len(header) >= 26 and header[:8] == b'\x89PNG\r\n\x1a\n':
                bit_depth = header[24]
                if bit_depth > 8:
                    bad.append((str(png.relative_to(MOD)), bit_depth))
        self.assertEqual(bad, [], '16-bit PNGs found (HOI4 requires <= 8-bit/channel)')

    def test_zero_missing_textures_in_modified_gfx(self):
        # Full-file check on all feature-owned .gfx files.
        feature_gfx = {
            MOD / 'interface/countryintelligenceagencyview.gfx',
            MOD / 'interface/_espionage_portraits.gfx',
            MOD / 'interface/USA_MKUltra.gfx',
            MOD / 'interface/IC_countryintelligenceagencyview.gfx',
            MOD / 'interface/CWIC_windows_95.gfx',
        }
        missing = []
        tex_pat = re.compile(r'texture[Ff]ile\s*=\s*"([^"]+)"')
        for gfx in sorted(feature_gfx):
            if not gfx.is_file():
                continue
            text = strip_comments(gfx.read_text(encoding='utf-8-sig', errors='replace'))
            for tex in tex_pat.findall(text):
                rel = tex.replace('\\', '/').lstrip('/')
                if (MOD / rel).is_file():
                    continue
                if VANILLA.is_dir() and (VANILLA / rel).is_file():
                    continue
                missing.append(f'{gfx.name}: {tex}')
        # Also verify every texturefile line added in any other modified .gfx exists.
        mb = merge_base()
        for gfx in sorted(p for p in self.changed if MOD in p.parents and p.suffix.lower() == '.gfx' and p not in feature_gfx):
            diff = subprocess.check_output(
                ['git', '-c', 'core.safecrlf=false', 'diff', mb, '--', str(gfx.relative_to(REPO))],
                cwd=REPO, text=True,
            )
            for line in diff.splitlines():
                if not line.startswith('+') or line.startswith('+++'):
                    continue
                for tex in tex_pat.findall(line):
                    rel = tex.replace('\\', '/').lstrip('/')
                    if (MOD / rel).is_file():
                        continue
                    if VANILLA.is_dir() and (VANILLA / rel).is_file():
                        continue
                    missing.append(f'{gfx.name} (added): {tex}')
        self.assertEqual(missing, [], f'Missing texture files: {missing[:20]}')
        # Verify dead sprites and bogus entry were cleaned up.
        agency_gfx = (MOD / 'interface/countryintelligenceagencyview.gfx').read_text('utf-8-sig')
        self.assertNotIn('GFX_filenames.txt', agency_gfx)
        portraits_gfx = (MOD / 'interface/_espionage_portraits.gfx').read_text('utf-8-sig')
        for dead in ('GFX_Test_Portrait', 'GFX_Coup_Man'):
            self.assertNotIn(dead, portraits_gfx)

    def test_zero_undeclared_gfx_sprites_in_feature_files(self):
        feature_files = [
            MOD / 'interface/CWIC_Espionage.gui',
            MOD / 'common/operations/CWIC_cold_war_operations.txt',
            MOD / 'common/scripted_localisation/IC_espionage.txt',
            MOD / 'common/scripted_localisation/IC_operation_gladio.txt',
            MOD / 'events/CWIC_Espionage_completion_events.txt',
            *sorted((MOD / 'common/scripted_localisation').glob('CWIC_Espionage*.txt')),
            *sorted((MOD / 'common/scripted_localisation').glob('USA_MKUltra*.txt')),
            *sorted((MOD / 'common/scripted_localisation').glob('WP_Psychotronics*.txt')),
            *sorted((MOD / 'events').glob('USA_MKUltra*.txt')),
            *sorted((MOD / 'events').glob('WP_Psychotronics*.txt')),
        ]
        missing = []
        gfx_pat = re.compile(r'\b(GFX_[A-Za-z0-9_]+)\b')
        for path in feature_files:
            if not path.is_file():
                continue
            text = strip_comments(path.read_text(encoding='utf-8-sig', errors='replace'))
            for sprite in sorted(set(gfx_pat.findall(text))):
                if sprite not in self.sprites:
                    missing.append(f'{path.relative_to(MOD)}: {sprite}')
        # Also verify MKUltra idea pictures resolve to GFX_idea_<pic>.
        pic_pat = re.compile(r'\bpicture\s*=\s*"?([A-Za-z0-9_]+)"?')
        for idea_file in sorted((MOD / 'common/ideas').glob('USA_MKUltra*.txt')):
            text = strip_comments(idea_file.read_text(encoding='utf-8-sig', errors='replace'))
            for pic in sorted(set(pic_pat.findall(text))):
                sprite = pic if pic.startswith('GFX_') else f'GFX_idea_{pic}'
                if sprite not in self.sprites:
                    missing.append(f'{idea_file.relative_to(MOD)}: {sprite}')
        self.assertEqual(missing, [], f'Undeclared GFX sprites: {missing[:25]}')

    def test_zero_missing_loc_keys_and_no_placeholder_text(self):
        missing = []
        # 1. CWIC_Espionage.gui tooltips & hygiene
        gui_text = (MOD / 'interface/CWIC_Espionage.gui').read_text('utf-8-sig')
        self.assertNotIn('MY_TOOLTIP2', gui_text)
        self.assertNotIn('# TODO TEMP', gui_text)
        for tt in set(re.findall(r'pdx_tooltip(?:_delayed)?\s*=\s*"?([A-Za-z0-9_]+)"?', strip_comments(gui_text))):
            if tt not in self.loc_keys:
                missing.append(f'CWIC_Espionage.gui tooltip: {tt}')

        # 2. Events: title, desc, option name
        event_files = [
            MOD / 'events/CWIC_Espionage_completion_events.txt',
            *sorted((MOD / 'events').glob('USA_MKUltra*.txt')),
            *sorted((MOD / 'events').glob('WP_Psychotronics*.txt')),
        ]
        ev_key_pat = re.compile(r'\b(?:title|desc|name)\s*=\s*"?([A-Za-z0-9_.-]+)"?')
        for ef in event_files:
            if not ef.is_file():
                continue
            text = strip_comments(ef.read_text('utf-8-sig'))
            for key in sorted(set(ev_key_pat.findall(text))):
                # Skip namespaces or scripted trigger/effect names inside blocks; event keys contain '.' or uppercase.
                if '.' in key and key not in self.loc_keys:
                    # Exclude event IDs like id = cwic_esp.1 (our regex only matches title/desc/name).
                    missing.append(f'{ef.name}: {key}')

        # 3. Decisions: custom_effect_tooltip / tooltip
        dec_files = [
            MOD / 'common/decisions/CWIC_Espionage_completion_decisions.txt',
            *sorted((MOD / 'common/decisions').glob('USA_MKUltra*.txt')),
            *sorted((MOD / 'common/decisions').glob('WP_Psychotronics*.txt')),
        ]
        tt_pat = re.compile(r'\b(?:custom_effect_tooltip|tooltip)\s*=\s*"?([A-Za-z0-9_.-]+)"?')
        for df in dec_files:
            if not df.is_file():
                continue
            text = strip_comments(df.read_text('utf-8-sig'))
            for key in sorted(set(tt_pat.findall(text))):
                if key not in self.loc_keys:
                    missing.append(f'{df.name}: {key}')

        # 4. Scripted localisation keys in MKUltra, Psychotronics, and CWIC_Espionage_*
        sloc_files = [
            *sorted((MOD / 'common/scripted_localisation').glob('USA_MKUltra*.txt')),
            *sorted((MOD / 'common/scripted_localisation').glob('WP_Psychotronics*.txt')),
            *sorted((MOD / 'common/scripted_localisation').glob('CWIC_Espionage*.txt')),
        ]
        sloc_pat = re.compile(r'localization_key\s*=\s*([A-Za-z0-9_.-]+)\b')
        for sf in sloc_files:
            if 'polish_names' in sf.name:
                continue  # Uses quoted literal Polish names.
            text = strip_comments(sf.read_text('utf-8-sig'))
            for key in sorted(set(sloc_pat.findall(text))):
                if key.startswith('GFX_') or key.startswith('['):
                    continue
                if key not in self.loc_keys:
                    missing.append(f'{sf.name}: {key}')

        self.assertEqual(missing, [], f'Missing English loc keys: {missing[:30]}')

        # 5. Content hygiene checks on Rework & Psychotronics loc.
        rework_loc = (MOD / 'localisation/english/CWIC_Espionage_Rework_l_english.yml').read_text('utf-8-sig')
        self.assertNotIn('Insert Slogan Here', rework_loc)
        self.assertNotRegex(rework_loc, r'(?:TIBET|OP_VALUABLE)_REWARD_ENTRY_\w+:\d*\s+"Completion Reward\\n\s*"')
        for line in rework_loc.splitlines():
            if 'OP_VALUABLE_' in line:
                self.assertNotIn('PLA', line, f'Copy-paste PLA typo in Operation Valuable loc: {line}')
        # Check WP Psychotronics & MKUltra loc for unmatched § color opens/closes.
        unbalanced = []
        for yml in (
            *sorted((MOD / 'localisation/english').glob('WP_Psychotronics*.yml')),
            *sorted((MOD / 'localisation/english').glob('USA_MKUltra*.yml')),
        ):
            for lineno, line in enumerate(yml.read_text('utf-8-sig').splitlines(), 1):
                if ':' not in line or line.lstrip().startswith('#'):
                    continue
                opens = len(re.findall(r'§[A-Za-z0-9]', line))
                closes = line.count('§!')
                if opens != closes:
                    unbalanced.append(f'{yml.name}:{lineno} (opens={opens}, closes={closes})')
        self.assertEqual(unbalanced, [], f'Unbalanced § color tags: {unbalanced[:15]}')

    def test_psychotronics_lar_and_espionage_invariants(self):
        # 1. No global fire_only_once on multi-country WP Psychotronics events
        #    (all events in WP_Psychotronics_events.txt + cwic_wp_directorate.23).
        wp_ev = strip_comments((MOD / 'events/WP_Psychotronics_events.txt').read_text('utf-8-sig'))
        self.assertNotRegex(wp_ev, r'fire_only_once\s*=\s*yes', 'WP_Psychotronics_events.txt')
        wp_dir = strip_comments((MOD / 'events/WP_Psychotronics_directorate_events.txt').read_text('utf-8-sig'))
        m23 = re.search(r'id\s*=\s*cwic_wp_directorate\.23\b[^}]*option\s*=', wp_dir, re.S)
        self.assertIsNotNone(m23)
        self.assertNotIn('fire_only_once', m23.group(0))

        # 2. LaR cold war operations invariants.
        ops = strip_comments((MOD / 'common/operations/CWIC_cold_war_operations.txt').read_text('utf-8-sig'))
        self.assertNotIn('has_tech = nuclear_reactor', ops)
        self.assertIn('CWIC_interplay_defector_exfiltrated = yes', ops)
        self.assertGreaterEqual(ops.count('remove_operation_token'), 13)
        self.assertGreaterEqual(ops.count('has_government ='), 19)

        # 3. Rule gates on Gladio startup and WIA pulse, and no stray log in Expansion GUI.
        startup = (MOD / 'common/on_actions/on_startup_defines.txt').read_text('utf-8-sig')
        self.assertIn('CWIC_espionage_enabled_trigger = yes', startup)
        ic_fx = (MOD / 'common/scripted_effects/IC_scripted_effects.txt').read_text('utf-8-sig')
        self.assertRegex(ic_fx, r'CWIC_espionage_enabled_trigger\s*=\s*yes\s*\}\s*wia_recovery_effect\s*=\s*yes')
        exp_gui = strip_comments((MOD / 'common/scripted_guis/IC_Espionage_Expansion.txt').read_text('utf-8-sig'))
        self.assertNotRegex(exp_gui, r'\blog\s*=')

    def test_no_resurrected_9afe0eae25_files(self):
        try:
            resurrected = subprocess.check_output(
                ['git', 'diff-tree', '--no-commit-id', '--name-only', '--diff-filter=A', '-r', '9afe0eae25'],
                cwd=REPO, text=True, stderr=subprocess.DEVNULL,
            ).splitlines()
        except subprocess.CalledProcessError:
            self.skipTest('commit 9afe0eae25 not in local history')
        # A path the main branch has (again) is the main branch's file, not a resurrection:
        # after development-branch is merged in, four of these paths exist there in their own right.
        on_main = set()
        for base in ('origin/development-branch', 'development-branch'):
            try:
                on_main = set(subprocess.check_output(
                    ['git', '-c', 'core.quotepath=false', 'ls-tree', '-r', '--name-only', base],
                    cwd=REPO, text=True, encoding='utf-8', stderr=subprocess.DEVNULL,
                ).splitlines())
                break
            except subprocess.CalledProcessError:
                continue
        still_present = [f for f in resurrected if (REPO / f).exists() and f not in on_main]
        self.assertEqual(still_present, [], f'Resurrected 9afe0eae25 files still present: {still_present[:15]}')

    def test_windows_95_event_and_sound_asset(self):
        asset_path = MOD / 'sound/cwic_windows_95.asset'
        wav_path = MOD / 'sound/events/cwic_windows_95_startup.wav'
        self.assertTrue(asset_path.is_file())
        self.assertTrue(wav_path.is_file())
        asset_bytes = asset_path.read_bytes()
        self.assertFalse(asset_bytes.startswith(b'\xef\xbb\xbf'))
        parse(asset_bytes.decode('utf-8'))
        asset_text = asset_bytes.decode('utf-8')
        self.assertIn('cwic_windows_95_startup', asset_text)
        self.assertIn('events/cwic_windows_95_startup.wav', asset_text)
        # Validate WAV header: RIFF..WAVE PCM 16-bit 44100Hz stereo.
        hdr = wav_path.read_bytes()[:44]
        self.assertEqual(hdr[:4], b'RIFF')
        self.assertEqual(hdr[8:12], b'WAVE')
        fmt_idx = hdr.find(b'fmt ')
        self.assertGreater(fmt_idx, 0)
        audio_fmt, channels, sample_rate, _, _, bits_per_sample = struct.unpack_from('<HHIIHH', hdr, fmt_idx + 8)
        self.assertEqual((audio_fmt, channels, sample_rate, bits_per_sample), (1, 2, 44100, 16))
        # Event wiring and sprites.
        ev_text = (MOD / 'events/CWIC_Museum_events.txt').read_text('utf-8-sig')
        self.assertIn('scoped_sound_effect = cwic_windows_95_startup', ev_text)
        # Since 1 December 2026 the exhibit and its world report are both newspaper events
        # and both show the tall launch photograph; no Museum event uses the telegram window.
        self.assertNotIn('GFX_report_event_windows_95', ev_text)
        self.assertEqual(ev_text.count('picture = GFX_news_event_windows_95'), 2)
        self.assertIn('GFX_news_event_windows_95', self.sprites)
        for key in ('cwic_museum.52.t', 'cwic_museum.52.d', 'cwic_museum.52.a',
                    'cwic_museum.152.t', 'cwic_museum.152.d', 'cwic_museum.152.a'):
            self.assertIn(key, self.loc_keys)


    # ------------------------------------------------------------------
    # Operative names: every roll the generator makes must be able to print a name.
    def _name_lists(self) -> dict[str, list[tuple[str, str]]]:
        lists: dict[str, list[tuple[str, str]]] = {}
        entry = re.compile(r'check_variable\s*=\s*\{\s*([A-Za-z0-9_^]+)\s*=\s*(\d+)\s*\}')
        for fn in ('IC_Espionage_Name_Lists.txt', 'CWIC_Espionage_polish_names_scripted_localisation.txt'):
            text = (MOD / 'common/scripted_localisation' / fn).read_text(encoding='utf-8-sig', errors='replace')
            for block in re.split(r'defined_text\s*=\s*\{', strip_comments(text))[1:]:
                name = re.search(r'(?m)^\s*name\s*=\s*"?([A-Za-z0-9_]+)"?', block)
                if name:
                    lists[name.group(1)] = entry.findall(block)
        return lists

    def test_operative_name_lists_are_complete(self):
        lists = self._name_lists()
        effects = ''.join(p.read_text(encoding='utf-8-sig', errors='replace')
                          for p in (MOD / 'common/scripted_effects').glob('*.txt'))
        sizes = dict(re.findall(r'set_variable = \{ ([a-z_0-9]+_(?:first_name|surname)_number) = (\d+) \}', effects))
        generator = (MOD / 'common/scripted_effects/Espionage_Name_Generation.txt').read_text(encoding='utf-8-sig', errors='replace')
        rolled = sorted(set(re.findall(r'max = ([a-z_0-9]+_(?:first_name|surname)_number)', generator)))
        self.assertGreater(len(rolled), 600)
        slot_vars = {
            'first_name': ['first_name^i', 'paramilitary_operative_squad_leader_first_name^current_page']
            + [f'paramilitary_operative_squad_unit_{n}_first_name^current_page' for n in (2, 3, 4, 5)],
            'surname': ['surname^i', 'paramilitary_operative_squad_leader_surname^current_page']
            + [f'paramilitary_operative_squad_unit_{n}_surname^current_page' for n in (2, 3, 4, 5)],
        }
        problems = []
        for roll in rolled:
            base = roll[:-len('_number')]
            kind = 'first_name' if base.endswith('first_name') else 'surname'
            if roll not in sizes:
                problems.append(f'{roll} is rolled but never set')
                continue
            for suffix, var in zip(('', '_1', '_2', '_3', '_4', '_5'), slot_vars[kind]):
                rows = lists.get(base + suffix)
                if rows is None:
                    problems.append(f'list {base + suffix} is not defined')
                    continue
                if len(rows) != int(sizes[roll]):
                    problems.append(f'{base + suffix} has {len(rows)} names, {roll} = {sizes[roll]}')
                if [r[1] for r in rows] != [str(i) for i in range(1, len(rows) + 1)]:
                    problems.append(f'{base + suffix} is not numbered 1..{len(rows)}')
                if {r[0] for r in rows} != {var}:
                    problems.append(f'{base + suffix} does not read {var}')
        self.assertEqual(problems, [], '\n'.join(problems[:40]))

    def test_name_keys_and_shown_text_call_only_defined_functions(self):
        defined = set(self._name_lists())
        for p in (MOD / 'common/scripted_localisation').glob('*.txt'):
            if p.name in ('IC_Espionage_Name_Lists.txt', 'CWIC_Espionage_polish_names_scripted_localisation.txt'):
                continue
            defined |= set(re.findall(r'(?m)^\s*name\s*=\s*"?([A-Za-z0-9_]+)"?', p.read_text(encoding='utf-8-sig', errors='replace')))
        loc_text = (MOD / 'localisation/english/lar_operations_l_english.yml').read_text(encoding='utf-8-sig')
        values = dict(re.findall(r'(?m)^ ([A-Za-z0-9_.]+):\d* "(.*)"\s*$', loc_text))
        script = ''
        for top in ('common', 'events', 'interface'):
            for p in (MOD / top).rglob('*'):
                if p.suffix in ('.txt', '.gui') and re.search(r'spionage|IC_esp|black_ops|operation|Struggle|lar_', p.name, re.I):
                    script += p.read_text(encoding='utf-8-sig', errors='replace')
        used = set(re.findall(r'[A-Za-z_][A-Za-z0-9_.]*', script))
        selector_keys = set(re.findall(r'localization_key\s*=\s*"?([A-Za-z0-9_.]+)"?', script))
        problems = []
        for key in sorted(selector_keys):
            if re.fullmatch(r'[A-Z][A-Za-z_]*_NAME(?:_[1-5])?', key) and key not in values and key not in self.loc_keys:
                problems.append(f'name key {key} is not defined (keys are case-sensitive)')
        for key, value in values.items():
            if key not in used and key not in selector_keys:
                continue
            if '/n' in value:
                problems.append(f'{key}: "/n" where a line break was meant')
            for call in re.findall(r'\[([^\]\[]*)\]', value):
                if call.startswith(('?', '!')) or '.' in call:
                    if re.search(r'\.get[A-Z]', call):
                        problems.append(f'{key}: [{call}] (function names start with a capital)')
                    continue
                if call not in defined:
                    problems.append(f'{key}: [{call}] is defined nowhere')
        self.assertEqual(problems, [], '\n'.join(problems[:40]))

    # ------------------------------------------------------------------
    # Citations: a described event of the research layers says where its facts come from.
    def test_described_layer_events_carry_a_sources_comment(self):
        missing = []
        for p in sorted((MOD / 'events').glob('*.txt')):
            if not p.name.startswith(('USA_MKUltra', 'WP_Psychotronics', 'SOV_Psychotronics', 'CWIC_psych_interplay', 'CWIC_tripartite', 'CWIC_Museum')):
                continue
            lines = p.read_text(encoding='utf-8-sig', errors='replace').splitlines()
            for i, line in enumerate(lines):
                if not re.match(r'(country_event|news_event)\s*=\s*\{', line):
                    continue
                head = '\n'.join(lines[i:i + 12])
                ident = re.search(r'\bid\s*=\s*([A-Za-z_]+\.\d+)', head)
                if not ident or re.search(r'\bhidden\s*=\s*yes', head) or not re.search(r'(?m)^\s*desc\s*=', '\n'.join(lines[i:i + 40])):
                    continue
                k = i - 1
                comment = []
                while k >= 0 and lines[k].lstrip().startswith('#'):
                    comment.append(lines[k])
                    k -= 1
                if not any(c.lstrip().startswith('# Sources') for c in comment):
                    missing.append(f'{p.name}: {ident.group(1)}')
        self.assertEqual(missing, [], '\n'.join(missing[:60]))

    def test_macintosh_and_windows_98_events_and_sounds(self):
        events = (MOD / 'events/CWIC_Museum_events.txt').read_text(encoding='utf-8-sig', errors='replace')
        for ident in ('cwic_museum.50', 'cwic_museum.53', 'cwic_museum.51', 'cwic_museum.150', 'cwic_museum.153', 'cwic_museum.151',
                      'cwic_museum.1052', 'cwic_museum.1050', 'cwic_museum.1053', 'cwic_museum.1051'):
            defined = re.findall(r'(?m)^(?:country_event|news_event)\s*=\s*\{\s*\n\s*id\s*=\s*%s\s*$' % re.escape(ident), events)
            self.assertEqual(len(defined), 1, ident)
        asset = (MOD / 'sound/cwic_startup_sounds.asset').read_text(encoding='utf-8-sig')
        for sound in ('cwic_macintosh_startup', 'cwic_macintosh_quadra_startup', 'cwic_windows_98_startup'):
            self.assertIn(f'scoped_sound_effect = {sound}', events)
            self.assertIn(sound, asset)
            wav = MOD / 'sound/events' / f'{sound}.wav'
            self.assertTrue(wav.is_file(), wav)
            header = wav.read_bytes()[:36]
            self.assertEqual(header[:4], b'RIFF')
            self.assertEqual(struct.unpack('<H', header[34:36])[0], 16, 'the game plays 16-bit PCM')
        for key in ('cwic_museum.50.t', 'cwic_museum.50.d', 'cwic_museum.50.a', 'cwic_museum.53.t', 'cwic_museum.53.d', 'cwic_museum.53.a',
                    'cwic_museum.51.t', 'cwic_museum.51.d', 'cwic_museum.51.a',
                    'cwic_museum.150.t', 'cwic_museum.150.d', 'cwic_museum.153.t', 'cwic_museum.153.d', 'cwic_museum.151.t', 'cwic_museum.151.d'):
            self.assertIn(key, self.loc_keys)

    # ------------------------------------------------------------------
    # The running bibliography is rebuilt from the '# Sources:' comments, never edited by hand.
    def test_replaced_landscape_news_pictures_stay_replaced(self):
        # The base game's news pictures are 397 x 153; this mod's news window takes 185 x 460
        # and its telegram window 210 x 176, so they lie across the text (seen in game,
        # 1 December 2026). These four were replaced wherever an event used them (the Museum
        # and twenty events in the flavour, Commodore and Silicon Valley chains).
        replaced = ('GFX_news_event_generic_research_lab', 'GFX_news_event_generic_read_write',
                    'GFX_news_event_journalists_speech', 'GFX_news_event_generic_factory')
        users = []
        for path in sorted((MOD / 'events').glob('*.txt')):
            text = strip_comments(path.read_text(encoding='utf-8-sig', errors='replace'))
            for name in replaced:
                if re.search(r'\bpicture\s*=\s*"?%s\b' % name, text):
                    users.append((path.name, name))
        self.assertEqual(users, [], f'events showing a base-game landscape news picture again: {users}')

    def test_carrier_aircraft_can_board_submarine_carriers(self):
        # While any ship part has submarine_carrier_size, the AI offers its reserve carrier
        # aircraft to that ship. A unit with carrier_air_wing_size and no
        # submarine_carrier_air_wing_size makes the order invalid, and the AI repeats it
        # without end: error.log fills with "AI tried to post an invalid command:
        # deploy_air_wing_command" and the clock stops about 26 hours into a game
        # (seen on 1.19.5, 1 December 2026; the base game gives every carrier unit both).
        equipment = MOD / 'common/units/equipment'
        sub_carriers = [
            str(p.relative_to(MOD)) for p in equipment.rglob('*.txt')
            if re.search(r'\bsubmarine_carrier_size\s*=\s*[1-9]', strip_comments(p.read_text(encoding='utf-8-sig', errors='replace')))
        ]
        if not sub_carriers:
            self.skipTest('no ship part has submarine_carrier_size')
        text = strip_comments((MOD / 'common/units/air.txt').read_text(encoding='utf-8-sig', errors='replace'))
        missing = []
        for m in re.finditer(r'(?m)^\t([A-Za-z0-9_]+)\s*=\s*\{(.*?)^\t\}', text, re.S):
            body = m.group(2)
            if re.search(r'(?<![a-z_])carrier_air_wing_size\s*=\s*[1-9]', body) and not re.search(r'\bsubmarine_carrier_air_wing_size\s*=\s*[1-9]', body):
                missing.append(m.group(1))
        self.assertEqual(missing, [], f'carrier air units with no size on submarine carriers ({sub_carriers[0]} and others have them): {missing}')

    def test_loop_variables_are_lower_case(self):
        # Shown in game on 1 December 2026 (HOI4 1.19.5): a for_each_loop whose "index =" or
        # "value =" name has an upper-case letter reads that variable as 0 on every pass, while
        # a lower-case name and the defaults i and v work. Four espionage loops had such
        # names: every project row took the first row's status, the Gladio member was never
        # found, and the generic category toggles all tested row 0.
        head = re.compile(r'\bfor_each_loop\s*=\s*\{')
        named = re.compile(r'\b(index|value)\s*=\s*([A-Za-z_][A-Za-z0-9_.:@^]*)')
        bad = []
        for folder in ('common', 'events'):
            for path in sorted((MOD / folder).rglob('*.txt')):
                text = path.read_text(encoding='utf-8-sig', errors='replace')
                if 'for_each_loop' not in text:
                    continue
                clean = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group(0)), text)
                for m in head.finditer(clean):
                    depth, i, start, own = 1, m.end(), m.end(), []
                    while i < len(clean) and depth:
                        if clean[i] == '{':
                            if depth == 1:
                                own.append(clean[start:i])
                            depth += 1
                        elif clean[i] == '}':
                            depth -= 1
                            if depth == 1:
                                start = i + 1
                        i += 1
                    own.append(clean[start:i - 1])
                    for key, name in named.findall(' '.join(own)):
                        if any(ch.isupper() for ch in name):
                            line = clean.count('\n', 0, m.start()) + 1
                            bad.append(f'{path.relative_to(MOD).as_posix()}:{line} {key} = {name}')
        self.assertEqual(bad, [], 'for_each_loop names with an upper-case letter read as 0:\n' + '\n'.join(bad[:20]))

    def test_bibliography_matches_the_sources_comments(self):
        import sources_index
        text, totals = sources_index.build()
        path = pathlib.Path(sources_index.OUT)
        self.assertTrue(path.is_file(), 'run: python -I -B _tools/intelligence/sources_index.py')
        current = path.read_text(encoding='utf-8').replace('\r\n', '\n')
        self.assertEqual(current, text, 'Bibliography.md is out of date; run: python -I -B _tools/intelligence/sources_index.py')
        self.assertGreater(totals[0], 130)


if __name__ == '__main__':
    unittest.main(verbosity=2)
