"""Verification suite for the Cultural and Technological Museum (1980-2003).

Run from the repository root:
    python "_tools/intelligence/check_museum.py"

Validates encoding/BOM, Paradox syntax, localization completeness & uniqueness,
sprite existence, waiter/exhibit schedule bijections, presentation-only balance
invariants, Dragon Quest III 7-day Japan-only scoping, audio file headers &
asset wiring, and George Harrison's strict silence rule.
"""
from __future__ import annotations

import pathlib
import re
import struct
import sys
import unittest
import wave

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_merge import MOD, parse  # noqa: E402
from check_release_hygiene import build_sprite_index, strip_comments  # noqa: E402

MUSEUM_SCRIPT_FILES = [
    MOD / 'common/on_actions/CWIC_Museum_on_actions.txt',
    MOD / 'common/scripted_effects/CWIC_Museum_effects.txt',
    MOD / 'common/ideas/CWIC_Museum_ideas.txt',
    MOD / 'events/CWIC_Museum_events.txt',
    MOD / 'music/cwic_museum_music.asset',
    MOD / 'music/cwic_museum_songs.txt',
    MOD / 'sound/cwic_museum_sounds.asset',
]
MUSEUM_LOC = MOD / 'localisation/english/CWIC_Museum_l_english.yml'
MUSEUM_EVENTS = MOD / 'events/CWIC_Museum_events.txt'
MUSEUM_EFFECTS = MOD / 'common/scripted_effects/CWIC_Museum_effects.txt'
MUSEUM_IDEAS = MOD / 'common/ideas/CWIC_Museum_ideas.txt'
MUSEUM_MUSIC_ASSET = MOD / 'music/cwic_museum_music.asset'
MUSEUM_SONGS = MOD / 'music/cwic_museum_songs.txt'
MUSEUM_SOUNDS_ASSET = MOD / 'sound/cwic_museum_sounds.asset'

EXPECTED_EXHIBITS = [
    1, 2, 3, 4, 5, 6,
    10, 11, 12, 13, 14, 15, 16,
    20, 21, 22, 23, 24,
    30, 31, 32, 33, 34, 35,
    40, 41, 42, 43, 44, 45, 46, 47, 48,
]
EXPECTED_NEWS = [103, 104, 111, 115, 124, 141, 145]

FORBIDDEN_GAMEPLAY_EFFECTS = {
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


class MuseumVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sprites = build_sprite_index()
        cls.events_ast = parse(MUSEUM_EVENTS.read_text(encoding='utf-8'))
        cls.effects_ast = parse(MUSEUM_EFFECTS.read_text(encoding='utf-8'))
        cls.ideas_ast = parse(MUSEUM_IDEAS.read_text(encoding='utf-8'))
        cls.music_asset_ast = parse(MUSEUM_MUSIC_ASSET.read_text(encoding='utf-8'))
        cls.songs_ast = parse(MUSEUM_SONGS.read_text(encoding='utf-8'))
        cls.sounds_asset_ast = parse(MUSEUM_SOUNDS_ASSET.read_text(encoding='utf-8'))

        cls.loc_bytes = MUSEUM_LOC.read_bytes()
        cls.loc_text = cls.loc_bytes.decode('utf-8-sig')
        cls.loc_entries = {}
        for m in re.finditer(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"((?:\\.|[^"\\])*)"', cls.loc_text, re.M):
            cls.loc_entries[m.group(1)] = m.group(2)

        cls.country_events = {}
        cls.news_events = {}
        for key, _op, val in cls.events_ast:
            if key == 'country_event' and isinstance(val, list):
                eid = find_first(val, 'id')
                cls.country_events[eid] = val
            elif key == 'news_event' and isinstance(val, list):
                eid = find_first(val, 'id')
                cls.news_events[eid] = val

    def test_01_file_encoding_bom_and_syntax(self):
        for path in MUSEUM_SCRIPT_FILES:
            self.assertTrue(path.is_file(), f'Missing file: {path}')
            raw = path.read_bytes()
            self.assertNotIn(b'\0', raw, f'NUL byte in {path.name}')
            self.assertFalse(raw.startswith(b'\xef\xbb\xbf'), f'Unexpected BOM in {path.name}')
            ast = parse(raw.decode('utf-8'))
            self.assertTrue(len(ast) > 0, f'Empty AST in {path.name}')

        self.assertTrue(self.loc_bytes.startswith(b'\xef\xbb\xbf'), 'CWIC_Museum_l_english.yml must have UTF-8 BOM')
        self.assertNotIn(b'\0', self.loc_bytes)
        self.assertTrue(self.loc_text.lstrip().startswith('l_english:'), 'Missing l_english: header')

    def test_02_event_inventory_and_waiter_bijection(self):
        expected_exhibit_ids = {f'cwic_museum.{n}' for n in EXPECTED_EXHIBITS}
        expected_waiter_ids = {f'cwic_museum.{1000 + n}' for n in EXPECTED_EXHIBITS}
        expected_news_ids = {f'cwic_museum.{n}' for n in EXPECTED_NEWS}

        self.assertEqual(set(self.country_events.keys()), expected_exhibit_ids | expected_waiter_ids)
        self.assertEqual(set(self.news_events.keys()), expected_news_ids)

        # Every waiter event must be hidden, triggered-only, and fire its matching exhibit
        for n in EXPECTED_EXHIBITS:
            wid = f'cwic_museum.{1000 + n}'
            eid = f'cwic_museum.{n}'
            wbody = self.country_events[wid]
            self.assertEqual(find_first(wbody, 'hidden'), 'yes', wid)
            self.assertEqual(find_first(wbody, 'is_triggered_only'), 'yes', wid)
            self.assertIsNone(find_first(wbody, 'fire_only_once'), f'Waiter {wid} must not set fire_only_once')
            fired = [val for k, _op, val in walk_nodes(wbody) if k == 'country_event']
            self.assertIn(eid, fired, f'Waiter {wid} does not fire {eid}')
            loop_ids = [find_first(v, 'id') for v in fired if isinstance(v, list)]
            self.assertIn(wid, loop_ids, f'Waiter {wid} does not reschedule itself')

        # Every exhibit must be triggered-only and NOT fire_only_once (per-country flags guard repeats)
        for n in EXPECTED_EXHIBITS:
            eid = f'cwic_museum.{n}'
            ebody = self.country_events[eid]
            self.assertEqual(find_first(ebody, 'is_triggered_only'), 'yes', eid)
            self.assertIsNone(find_first(ebody, 'fire_only_once'), f'{eid} should use per-country flags, not fire_only_once')

        # Every news event must be major, fire_only_once, triggered-only
        for n in EXPECTED_NEWS:
            nid = f'cwic_museum.{n}'
            nbody = self.news_events[nid]
            self.assertEqual(find_first(nbody, 'major'), 'yes', nid)
            self.assertEqual(find_first(nbody, 'fire_only_once'), 'yes', nid)
            self.assertEqual(find_first(nbody, 'is_triggered_only'), 'yes', nid)

        # Scheduled waiters in CWIC_Museum_effects.txt must match expected_waiter_ids 1:1
        scheduled = {
            find_first(val, 'id')
            for key, _op, val in walk_nodes(self.effects_ast)
            if key == 'country_event' and isinstance(val, list)
        }
        self.assertEqual(scheduled, expected_waiter_ids)

        # News events triggered from exhibits must match expected_news_ids 1:1
        triggered_news = {
            find_first(val, 'id')
            for eid in expected_exhibit_ids
            for key, _op, val in walk_nodes(self.country_events[eid])
            if key == 'news_event' and isinstance(val, list)
        }
        self.assertEqual(triggered_news, expected_news_ids)

    def test_03_sprites_and_idea_icon_exist(self):
        missing = []
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            pic = find_first(body, 'picture')
            if pic is not None and pic not in self.sprites:
                missing.append((eid, pic))
        for key, _op, val in walk_nodes(self.ideas_ast):
            if key == 'picture' and isinstance(val, str):
                gfx = val if val.startswith('GFX_') else f'GFX_idea_{val}'
                if gfx not in self.sprites:
                    missing.append(('idea', gfx))
        self.assertEqual(missing, [], f'Missing sprites: {missing}')

    def test_04_localization_completeness_color_balance_and_uniqueness(self):
        required_keys = {
            'cwic_ozar_midrashim',
            'JAP_dragon_quest_iii_mania',
            'JAP_dragon_quest_iii_mania_desc',
        }
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            if find_first(body, 'hidden') == 'yes':
                continue
            for field in ('title', 'desc'):
                val = find_first(body, field)
                self.assertIsNotNone(val, f'{eid} missing {field}')
                required_keys.add(val)
            options = find_all(body, 'option')
            self.assertTrue(len(options) >= 1, f'{eid} has no option')
            for opt in options:
                oname = find_first(opt, 'name')
                self.assertIsNotNone(oname, f'{eid} option missing name')
                required_keys.add(oname)
                for key, _op, val in walk_nodes(opt):
                    if key == 'custom_effect_tooltip' and isinstance(val, str):
                        required_keys.add(val)

        missing_keys = sorted(required_keys - set(self.loc_entries.keys()))
        self.assertEqual(missing_keys, [], f'Missing loc keys: {missing_keys}')

        extra_keys = sorted(set(self.loc_entries.keys()) - required_keys)
        self.assertEqual(extra_keys, [], f'Unused loc keys in CWIC_Museum_l_english.yml: {extra_keys}')

        # Verify balanced color tags (§X ... §!) and no raw unescaped double quotes
        unbalanced = []
        for k, v in self.loc_entries.items():
            opens = len(re.findall(r'§[A-Za-z0-9]', v))
            closes = len(re.findall(r'§!', v))
            if opens != closes:
                unbalanced.append((k, opens, closes))
        self.assertEqual(unbalanced, [], f'Unbalanced color codes: {unbalanced}')

        # Verify zero duplicate keys across the rest of localisation/english
        own_keys = set(self.loc_entries.keys())
        dups = []
        key_pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"', re.M)
        for yml in (MOD / 'localisation').rglob('*l_english.yml'):
            if yml.resolve() == MUSEUM_LOC.resolve():
                continue
            text = yml.read_text(encoding='utf-8-sig', errors='replace')
            overlap = own_keys.intersection(key_pat.findall(text))
            if overlap:
                dups.append((str(yml.relative_to(MOD)), sorted(overlap)))
        self.assertEqual(dups, [], f'Duplicate localization keys found: {dups}')

    def test_05_balance_invariants_and_dragon_quest_iii_scope(self):
        # All exhibits except cwic_museum.30 and all news events must be presentation-only
        violations = []
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            if eid == 'cwic_museum.30':
                continue
            for key, _op, _val in walk_nodes(body):
                if key in FORBIDDEN_GAMEPLAY_EFFECTS:
                    violations.append((eid, key))
        self.assertEqual(violations, [], f'Unexpected gameplay effects on presentation-only exhibits: {violations}')

        # Dragon Quest III must apply JAP_dragon_quest_iii_mania for exactly 7 days
        dq3 = self.country_events['cwic_museum.30']
        timed_ideas = [val for key, _op, val in walk_nodes(dq3) if key == 'add_timed_idea']
        self.assertEqual(len(timed_ideas), 1)
        self.assertEqual(find_first(timed_ideas[0], 'idea'), 'JAP_dragon_quest_iii_mania')
        self.assertEqual(find_first(timed_ideas[0], 'days'), '7')

        # Verify JAP_dragon_quest_iii_mania modifiers match the 35% satirical claim
        idea_block = None
        for key, _op, val in walk_nodes(self.ideas_ast):
            if key == 'JAP_dragon_quest_iii_mania' and isinstance(val, list):
                idea_block = val
                break
        self.assertIsNotNone(idea_block, 'JAP_dragon_quest_iii_mania not defined')
        mod_block = find_first(idea_block, 'modifier')
        self.assertEqual(find_first(mod_block, 'industrial_capacity_factory'), '-0.35')
        self.assertEqual(find_first(mod_block, 'production_speed_buildings_factor'), '-0.35')

        # Verify Dragon Quest III is only scheduled under tag = JAP
        effects_text = strip_comments(MUSEUM_EFFECTS.read_text(encoding='utf-8'))
        dq3_pos = effects_text.find('cwic_museum.1030')
        self.assertGreater(dq3_pos, 0)
        window = effects_text[max(0, dq3_pos - 300):dq3_pos + 120]
        self.assertIn('tag = JAP', window)

        # Verify satire, 35%, and 7 days appear clearly in player-facing loc
        for key in ('cwic_museum.30.d', 'JAP_dragon_quest_iii_mania_desc', 'cwic_museum_dq3_week_tt'):
            val = self.loc_entries[key]
            self.assertIn('35%', val, key)
            self.assertIn('7 days', val, key)
            self.assertIn('satir', val.lower(), key)

    def test_06_audio_music_assets_and_harrison_silence(self):
        # Music asset & song registration
        music_entries = {}
        for key, _op, val in self.music_asset_ast:
            if key == 'music' and isinstance(val, list):
                music_entries[find_first(val, 'name')] = find_first(val, 'file')
        self.assertIn('cwic_ozar_midrashim', music_entries)
        ogg_path = MOD / 'music' / music_entries['cwic_ozar_midrashim'].strip('"')
        self.assertTrue(ogg_path.is_file(), f'Missing OGG: {ogg_path}')
        self.assertTrue(ogg_path.read_bytes().startswith(b'OggS'), 'Invalid OGG header')
        self.assertGreater(ogg_path.stat().st_size, 1_000_000)

        song_names = {
            find_first(val, 'song').strip('"')
            for key, _op, val in walk_nodes(self.songs_ast)
            if key == 'music' and isinstance(val, list) and find_first(val, 'song')
        }
        self.assertIn('cwic_ozar_midrashim', song_names)

        # Sound effect asset & WAV header check
        sound_entries = {}
        for key, _op, val in self.sounds_asset_ast:
            if key == 'soundeffect' and isinstance(val, list):
                sname = find_first(val, 'name')
                sounds_block = find_first(val, 'sounds')
                files = [v.strip('"') for k, _op, v in walk_nodes(sounds_block) if k == 'file']
                sound_entries[sname] = files
        self.assertIn('cwic_soul_reaver_cue', sound_entries)
        for rel in sound_entries['cwic_soul_reaver_cue']:
            wav_path = MOD / 'sound' / rel
            self.assertTrue(wav_path.is_file(), f'Missing WAV: {wav_path}')
            with wave.open(str(wav_path), 'rb') as wf:
                self.assertEqual(wf.getnchannels(), 2, 'WAV must be stereo')
                self.assertEqual(wf.getsampwidth(), 2, 'WAV must be 16-bit PCM')
                self.assertEqual(wf.getframerate(), 44100, 'WAV must be 44.1 kHz')
                dur = wf.getnframes() / wf.getframerate()
                self.assertTrue(5.0 <= dur <= 15.0, f'Unexpected cue duration: {dur:.2f}s')

        # Every referenced sound effect and song in Museum events must be registered
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            for key, _op, val in walk_nodes(body):
                if key in ('scoped_sound_effect', 'sound_effect'):
                    self.assertIn(val.strip('"'), sound_entries, f'{eid} uses unregistered SFX {val}')
                elif key in ('scoped_play_song', 'play_song'):
                    self.assertIn(val.strip('"'), music_entries, f'{eid} uses unregistered song {val}')

        # George Harrison events (24 & 124) must remain strictly silent
        for hid in ('cwic_museum.24', 'cwic_museum.124'):
            body = self.country_events.get(hid) or self.news_events.get(hid)
            audio_calls = [
                key for key, _op, _val in walk_nodes(body)
                if key in ('scoped_sound_effect', 'sound_effect', 'scoped_play_song', 'play_song')
            ]
            self.assertEqual(audio_calls, [], f'George Harrison event {hid} must be strictly silent!')

    def test_07_namespace_and_idea_unique_across_mod(self):
        ns_pat = re.compile(r'^\s*add_namespace\s*=\s*cwic_museum\b', re.M)
        ns_files = [
            str(p.relative_to(MOD))
            for p in (MOD / 'events').rglob('*.txt')
            if ns_pat.search(p.read_text(encoding='utf-8-sig', errors='replace'))
        ]
        self.assertEqual(ns_files, ['events\\CWIC_Museum_events.txt'] if sys.platform == 'win32' else ['events/CWIC_Museum_events.txt'])

        idea_files = [
            str(p.relative_to(MOD))
            for p in (MOD / 'common/ideas').rglob('*.txt')
            if 'JAP_dragon_quest_iii_mania' in p.read_text(encoding='utf-8-sig', errors='replace')
        ]
        self.assertEqual(len(idea_files), 1, f'Duplicate idea definition files: {idea_files}')


if __name__ == '__main__':
    unittest.main(verbosity=2)
