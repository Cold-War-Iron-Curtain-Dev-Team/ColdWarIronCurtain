"""Verification suite for Alternate-History Apple/Microsoft Exhibits and Sweden SAAB History.

Run from the repository root:
    python -I -B "_tools/intelligence/check_tech_alt_and_saab.py"
"""
from __future__ import annotations

import os
import pathlib
import re
import struct
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pdx_parse import MOD, VANILLA, build_sprite_index, parse, strip_comments  # noqa: E402

SCRIPT_FILES = [
    MOD / 'common/scripted_effects/CWIC_Tech_Alt_History_effects.txt',
    MOD / 'common/ideas/CWIC_Tech_Alt_History_ideas.txt',
    MOD / 'events/CWIC_Tech_Alt_History_events.txt',
    MOD / 'common/on_actions/CWIC_Sweden_SAAB_on_actions.txt',
    MOD / 'common/scripted_effects/CWIC_Sweden_SAAB_effects.txt',
    MOD / 'common/ideas/CWIC_Sweden_SAAB_ideas.txt',
    MOD / 'events/Sweden_SAAB_Events.txt',
    MOD / 'interface/CWIC_Sweden_SAAB_news.gfx',
    MOD / 'common/on_actions/CWIC_Sweden_History_on_actions.txt',
    MOD / 'common/scripted_effects/CWIC_Sweden_History_effects.txt',
    MOD / 'common/ideas/CWIC_Sweden_History_ideas.txt',
    MOD / 'events/Sweden_History_Events.txt',
    MOD / 'interface/CWIC_Sweden_History_news.gfx',
]

LOC_FILES = [
    MOD / 'localisation/english/CWIC_Tech_Alt_History_l_english.yml',
    MOD / 'localisation/english/CWIC_Sweden_SAAB_l_english.yml',
    MOD / 'localisation/english/CWIC_Sweden_History_l_english.yml',
]

GAMEPLAY_EFFECT_KEYS = {
    'add_ideas', 'add_timed_idea', 'remove_ideas', 'swap_ideas',
    'add_political_power', 'add_stability', 'add_war_support',
    'add_manpower', 'add_tech_bonus', 'add_research_slot',
    'add_offsite_building', 'add_building_construction', 'add_equipment_to_stockpile',
    'add_command_power', 'army_experience', 'navy_experience', 'air_experience',
}


def walk_nodes(nodes):
    for key, op, val in nodes:
        yield key, op, val
        if isinstance(val, list):
            yield from walk_nodes(val)


def find_first(nodes, target_key):
    for key, _op, val in nodes:
        if key == target_key:
            return val
    return None


def find_all(nodes, target_key):
    return [val for key, _op, val in nodes if key == target_key]


class TechAltAndSaabVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sprites = build_sprite_index()
        cls.textures = {}
        pat = re.compile(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)"?\s*texturefile\s*=\s*"?([^"\s]+)"?', re.I)
        for root in (VANILLA / 'interface', MOD / 'interface'):
            if root.is_dir():
                for gfx in sorted(root.rglob('*.gfx')):
                    for name, tex in pat.findall(strip_comments(gfx.read_text(encoding='utf-8-sig', errors='replace'))):
                        cls.textures[name] = tex

        cls.loc_entries = {}
        cls.loc_by_file = {}
        for lf in LOC_FILES:
            raw = lf.read_bytes()
            txt = raw.decode('utf-8-sig')
            entries = {}
            for m in re.finditer(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"((?:\\.|[^"\\])*)"', txt, re.M):
                entries[m.group(1)] = m.group(2)
                cls.loc_entries[m.group(1)] = m.group(2)
            cls.loc_by_file[lf] = entries

        cls.alt_ast = parse((MOD / 'events/CWIC_Tech_Alt_History_events.txt').read_text(encoding='utf-8'))
        cls.saab_ast = parse((MOD / 'events/Sweden_SAAB_Events.txt').read_text(encoding='utf-8'))
        cls.hist_ast = parse((MOD / 'events/Sweden_History_Events.txt').read_text(encoding='utf-8'))
        cls.alt_fx_ast = parse((MOD / 'common/scripted_effects/CWIC_Tech_Alt_History_effects.txt').read_text(encoding='utf-8'))
        cls.saab_fx_ast = parse((MOD / 'common/scripted_effects/CWIC_Sweden_SAAB_effects.txt').read_text(encoding='utf-8'))
        cls.hist_fx_ast = parse((MOD / 'common/scripted_effects/CWIC_Sweden_History_effects.txt').read_text(encoding='utf-8'))
        cls.tech_rev_ast = parse((MOD / 'common/scripted_effects/CWIC_Tech_Revolution_effects.txt').read_text(encoding='utf-8'))
        cls.alt_ideas_ast = parse((MOD / 'common/ideas/CWIC_Tech_Alt_History_ideas.txt').read_text(encoding='utf-8'))
        cls.saab_ideas_ast = parse((MOD / 'common/ideas/CWIC_Sweden_SAAB_ideas.txt').read_text(encoding='utf-8'))
        cls.hist_ideas_ast = parse((MOD / 'common/ideas/CWIC_Sweden_History_ideas.txt').read_text(encoding='utf-8'))

        cls.all_news = {}
        cls.all_waiters = {}
        for ast in (cls.alt_ast, cls.saab_ast, cls.hist_ast):
            for k, _op, val in ast:
                if k == 'news_event' and isinstance(val, list):
                    cls.all_news[find_first(val, 'id')] = val
                elif k == 'country_event' and isinstance(val, list):
                    cls.all_waiters[find_first(val, 'id')] = val

    def _picture_size(self, tex):
        for base in (MOD, VANILLA):
            path = base / tex
            if path.is_file():
                head = path.read_bytes()[:32]
                if head.startswith(b'\x89PNG'):
                    return struct.unpack('>II', head[16:24])
                if head.startswith(b'DDS '):
                    height, width = struct.unpack('<II', head[12:20])
                    return (width, height)
                return None
        return None

    def test_01_encoding_bom_and_syntax(self):
        for path in SCRIPT_FILES:
            self.assertTrue(path.is_file(), f'Missing file: {path}')
            raw = path.read_bytes()
            self.assertNotIn(b'\0', raw, path.name)
            self.assertFalse(raw.startswith(b'\xef\xbb\xbf'), f'Unexpected BOM in {path.name}')
            self.assertTrue(len(parse(raw.decode('utf-8'))) > 0, path.name)
        for lf in LOC_FILES:
            self.assertTrue(lf.is_file(), f'Missing loc file: {lf}')
            raw = lf.read_bytes()
            self.assertTrue(raw.startswith(b'\xef\xbb\xbf'), f'{lf.name} must have UTF-8 BOM')
            self.assertIn(b'\r\n', raw, f'{lf.name} must use CRLF')
            self.assertTrue(raw.decode('utf-8-sig').lstrip().startswith('l_english:'), lf.name)

    def test_02_pc_timeline_hardware_xi_precedence(self):
        # hardware_XI MUST be evaluated before hardware_IX in cwic_resolve_pc_timeline.
        text = strip_comments((MOD / 'common/scripted_effects/CWIC_Tech_Alt_History_effects.txt').read_text(encoding='utf-8'))
        pos_xi = text.find('has_tech = hardware_XI')
        pos_ix = text.find('has_tech = hardware_IX')
        self.assertGreater(pos_xi, 0)
        self.assertGreater(pos_ix, pos_xi, 'hardware_XI must be checked before hardware_IX')

    def test_03_waiter_date_bijection_and_world_report_guards(self):
        for label, fx_path, ev_path, ns in (
            ('tech_alt', MOD / 'common/scripted_effects/CWIC_Tech_Alt_History_effects.txt', MOD / 'events/CWIC_Tech_Alt_History_events.txt', 'cwic_tech_alt'),
            ('swe_saab', MOD / 'common/scripted_effects/CWIC_Sweden_SAAB_effects.txt', MOD / 'events/Sweden_SAAB_Events.txt', 'swe_saab'),
            ('swe_hist', MOD / 'common/scripted_effects/CWIC_Sweden_History_effects.txt', MOD / 'events/Sweden_History_Events.txt', 'swe_hist'),
        ):
            fx = strip_comments(fx_path.read_text(encoding='utf-8'))
            ev = strip_comments(ev_path.read_text(encoding='utf-8'))
            pulse = {
                int(m.group(2)): m.group(1)
                for m in re.finditer(
                    rf'limit\s*=\s*\{{\s*date\s*<\s*([\d.]+)\s*\}}\s*country_event\s*=\s*\{{\s*id\s*=\s*{ns}\.(\d+)\s+days\s*=\s*1\s*\}}',
                    fx,
                )
            }
            waiter = {
                int(m.group(1)): m.group(2)
                for m in re.finditer(
                    rf'id\s*=\s*{ns}\.(1\d\d\d)\b(?:(?!\bid\s*=).)*?limit\s*=\s*\{{\s*date\s*>\s*([\d.]+)\s*\}}',
                    ev, re.S,
                )
            }
            self.assertEqual(set(pulse), set(waiter), f'{label}: pulse/waiter mismatch')
            diff = {k: (waiter[k], pulse[k]) for k in sorted(pulse) if waiter[k] != pulse[k]}
            self.assertEqual(diff, {}, f'{label}: date mismatch {diff}')

        # World reports must be major, must not set fire_only_once, and must carry no gameplay effects.
        for eid, body in self.all_news.items():
            if find_first(body, 'major') == 'yes':
                self.assertIsNone(find_first(body, 'fire_only_once'), f'{eid} must not set fire_only_once')
                fx = [k for k, _op, _v in walk_nodes(body) if k in GAMEPLAY_EFFECT_KEYS]
                self.assertEqual(fx, [], f'World report {eid} has gameplay effects: {fx}')
            else:
                for opt in find_all(body, 'option'):
                    fx = [k for k, _op, _v in walk_nodes(opt) if k in GAMEPLAY_EFFECT_KEYS]
                    self.assertTrue(fx, f'Host exhibit {eid} option has no gameplay effect')

    def test_04_sprites_and_185x460_dimensions(self):
        wrong = []
        for eid, body in self.all_news.items():
            pic = find_first(body, 'picture')
            self.assertIn(pic, self.sprites, f'{eid} missing sprite {pic}')
            size = self._picture_size(self.textures.get(pic, ''))
            if size is None or abs(size[0] - 185) > 2 or abs(size[1] - 460) > 6:
                wrong.append((eid, pic, size))
        self.assertEqual(wrong, [], f'News events with non-185x460 pictures: {wrong}')

        # Also verify usa_flavor.5-83 no longer use GFX_83senatebombing.
        usa_txt = (MOD / 'events/USA.txt').read_text(encoding='utf-8-sig', errors='replace')
        for eid in ('usa_flavor.5', 'usa_flavor.52', 'usa_flavor.53',
                    'usa_flavor.6', 'usa_flavor.62', 'usa_flavor.63',
                    'usa_flavor.7', 'usa_flavor.72', 'usa_flavor.73',
                    'usa_flavor.8', 'usa_flavor.82', 'usa_flavor.83'):
            m = re.search(rf'id\s*=\s*{re.escape(eid)}\b(.*?)\n\}}', usa_txt, re.S)
            self.assertIsNotNone(m, eid)
            self.assertNotIn('GFX_83senatebombing', m.group(1), f'{eid} still uses GFX_83senatebombing')

    def test_05_headers_loc_completeness_ascii_and_no_dollars(self):
        # Collect required keys per file
        for ev_ast, ideas_ast, loc_file in (
            (self.alt_ast, self.alt_ideas_ast, LOC_FILES[0]),
            (self.saab_ast, self.saab_ideas_ast, LOC_FILES[1]),
            (self.hist_ast, self.hist_ideas_ast, LOC_FILES[2]),
        ):
            required = set()
            defined_ideas = set()
            for k, _op, v in ideas_ast:
                if k == 'ideas' and isinstance(v, list):
                    c = find_first(v, 'country') or []
                    for ik, _iop, iv in c:
                        if isinstance(iv, list):
                            defined_ideas.add(ik)
                            required.add(ik)
                            required.add(f'{ik}_desc')
            used_ideas = set()
            for k, _op, v in ev_ast:
                if k != 'news_event' or not isinstance(v, list):
                    continue
                tkey = find_first(v, 'title')
                dkey = find_first(v, 'desc')
                required.update((tkey, dkey))
                for opt in find_all(v, 'option'):
                    required.add(find_first(opt, 'name'))
                    for nk, _nop, nv in walk_nodes(opt):
                        if nk == 'add_tech_bonus' and isinstance(nv, list):
                            required.add(find_first(nv, 'name'))
                        elif nk == 'add_timed_idea' and isinstance(nv, list):
                            iid = find_first(nv, 'idea')
                            self.assertIn(iid, defined_ideas, f'Unknown idea {iid}')
                            used_ideas.add(iid)
            self.assertEqual(used_ideas, defined_ideas, f'Unused ideas in {loc_file.name}: {defined_ideas - used_ideas}')
            entries = self.loc_by_file[loc_file]
            self.assertEqual(sorted(required - set(entries)), [], f'Missing loc in {loc_file.name}')
            self.assertEqual(sorted(set(entries) - required), [], f'Unused loc in {loc_file.name}')

            for k, val in entries.items():
                odd = sorted({c for c in val if ord(c) > 127 and c not in {'§', '£'}})
                self.assertEqual(odd, [], f'Non-ASCII in {k}: {odd}')
                rest = re.sub(r'\$[A-Za-z_][A-Za-z0-9_.|%^+-]*\$', '', val)
                self.assertNotIn('$', rest, f'Literal dollar sign in {k}')
                if k.endswith('.t'):
                    self.assertTrue(val.startswith('[GetNewspaperHeader]'), f'{k} missing [GetNewspaperHeader]')

        # Check no duplicate loc keys across all English loc files
        own_keys = set(self.loc_entries)
        own_resolved = {p.resolve() for p in LOC_FILES}
        key_pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"', re.M)
        dups = []
        for yml in (MOD / 'localisation').rglob('*l_english.yml'):
            if yml.resolve() in own_resolved:
                continue
            overlap = own_keys.intersection(key_pat.findall(yml.read_text(encoding='utf-8-sig', errors='replace')))
            if overlap:
                dups.append((yml.name, sorted(overlap)))
        self.assertEqual(dups, [], f'Duplicate loc keys: {dups}')

    def test_06_headlines_and_body_columns_fit_gui(self):
        sys.path.insert(0, str(HERE.parent / 'gui_preview'))
        os.environ.setdefault('HOI4_DIR', str(VANILLA))
        try:
            import guirender
            data = guirender.Data()
            font20 = data.font('cwic_event_poynter_20')
            font14 = data.font('cwic_event_poynter_14')
        except Exception as exc:
            self.skipTest(f'fonts unavailable: {exc}')
        if not (font20 and font20.glyphs and font14 and font14.glyphs):
            self.skipTest('font glyph metrics unavailable')

        header = '[GetNewspaperHeader]'
        too_wide = []
        too_long = []
        for eid, body in self.all_news.items():
            t = self.loc_entries[find_first(body, 'title')]
            headline = t[len(header):] if t.startswith(header) else t
            w = font20.width(headline)
            if w > 560:
                too_wide.append((eid, w, headline))

            d = self.loc_entries[find_first(body, 'desc')]
            lines = 0
            for para in d.split('\\n'):
                if not para.strip():
                    lines += 1
                    continue
                cur, cnt = '', 1
                for word in para.split(' '):
                    trial = f'{cur} {word}' if cur else word
                    if font14.width(trial) <= 365 or not cur:
                        cur = trial
                    else:
                        cnt += 1
                        cur = word
                lines += cnt
            if lines > 23:
                too_long.append((eid, lines))
        self.assertEqual(too_wide, [], f'Headlines too wide: {too_wide}')
        self.assertEqual(too_long, [], f'Bodies exceed 23 lines: {too_long}')

    def test_07_tech_categories_and_sources_present(self):
        used_cats = set()
        for ast in (self.alt_ast, self.saab_ast, self.hist_ast):
            for k, _op, v in walk_nodes(ast):
                if k == 'category' and isinstance(v, str):
                    used_cats.add(v)
        named = set()
        for folder in (MOD / 'localisation/english', pathlib.Path(VANILLA) / 'localisation/english'):
            if not folder.is_dir():
                continue
            for p in folder.rglob('*.yml'):
                t = p.read_text(encoding='utf-8-sig', errors='replace')
                named.update(c for c in used_cats if re.search(r'(?m)^\s*%s:\d*\s+"' % re.escape(c), t))
        self.assertEqual(sorted(used_cats - named), [], 'Unnamed tech bonus categories')

        for path in (MOD / 'events/CWIC_Tech_Alt_History_events.txt', MOD / 'events/Sweden_SAAB_Events.txt', MOD / 'events/Sweden_History_Events.txt'):
            lines = path.read_text(encoding='utf-8-sig', errors='replace').splitlines()
            missing = []
            for i, line in enumerate(lines):
                if not re.match(r'news_event\s*=\s*\{', line):
                    continue
                ident = re.search(r'\bid\s*=\s*([A-Za-z_]+\.\d+)', '\n'.join(lines[i:i + 10]))
                k, comment = i - 1, []
                while k >= 0 and lines[k].lstrip().startswith('#'):
                    comment.append(lines[k])
                    k -= 1
                if not any(c.lstrip().startswith('# Sources') for c in comment):
                    missing.append(ident.group(1) if ident else f'line {i + 1}')
            self.assertEqual(missing, [], f'Missing # Sources in {path.name}: {missing}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
