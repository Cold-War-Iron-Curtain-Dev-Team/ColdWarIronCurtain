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
        still_present = [f for f in resurrected if (REPO / f).exists()]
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
        ev_text = (MOD / 'events/USA_Silicon_Valley_Events.txt').read_text('utf-8-sig')
        self.assertIn('scoped_sound_effect = cwic_windows_95_startup', ev_text)
        self.assertIn('GFX_report_event_windows_95', ev_text)
        self.assertIn('GFX_news_event_windows_95', ev_text)
        self.assertIn('GFX_report_event_windows_95', self.sprites)
        self.assertIn('GFX_news_event_windows_95', self.sprites)
        for key in ('USA_TECH.10.t', 'USA_TECH.10.d', 'USA_TECH.10.a',
                    'USA_TECH.110.t', 'USA_TECH.110.d', 'USA_TECH.110.a'):
            self.assertIn(key, self.loc_keys)


if __name__ == '__main__':
    unittest.main(verbosity=2)
