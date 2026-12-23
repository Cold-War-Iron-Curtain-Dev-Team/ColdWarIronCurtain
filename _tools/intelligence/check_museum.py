"""Verification suite for the Cultural and Technological Museum (1962-2003).

Run from the repository root:
    python "_tools/intelligence/check_museum.py"

Validates encoding/BOM, Paradox syntax, localization completeness & uniqueness,
sprite existence & aspect discipline, waiter/exhibit schedule bijections,
meaningful gameplay effects on every country exhibit, Dragon Quest III 7-day
Japan-only scoping, audio file headers & asset wiring, and George Harrison's
strict silence rule.
"""
from __future__ import annotations

import os
import pathlib
import re
import struct
import sys
import unittest
import wave

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pdx_parse import MOD, build_sprite_index, parse, strip_comments  # noqa: E402

MUSEUM_SCRIPT_FILES = [
    MOD / 'common/on_actions/CWIC_Museum_on_actions.txt',
    MOD / 'common/scripted_effects/CWIC_Museum_effects.txt',
    MOD / 'common/ideas/CWIC_Museum_ideas.txt',
    MOD / 'events/CWIC_Museum_events.txt',
    MOD / 'interface/music_station_cwic_museum.gfx',
    MOD / 'interface/music_station_cwic_museum.gui',
    MOD / 'interface/CWIC_Museum_news.gfx',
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
MUSEUM_STATION_GUI = MOD / 'interface/music_station_cwic_museum.gui'
MUSEUM_STATION_GFX = MOD / 'interface/music_station_cwic_museum.gfx'
MUSEUM_STATION_ART = MOD / 'gfx/interface/topbar/musicplayer/cwic_museum_radio_album_art.png'

EXPECTED_EXHIBITS = [
    1, 2, 3, 4, 5, 6, 7, 8, 9,
    10, 11, 12, 13, 14, 15, 16, 17, 18, 19,
    20, 21, 22, 23, 24, 25,
    30, 31, 32, 33, 34, 35, 36, 37, 38, 39,
    40, 41, 42, 43, 44, 45, 46, 47, 48,
    50, 51, 52, 53, 54, 55, 56, 57, 58, 59,
    60, 61, 62, 63, 64, 65, 66, 67, 68, 69,
    70, 71, 72, 73, 74, 75, 76, 77, 78, 79,
    80, 81, 82, 83, 84, 85, 86, 87, 88, 89,
    90, 91, 92, 93, 94, 95, 96, 97, 98, 99,
    200, 201, 202, 203, 204, 205, 206, 207, 208, 209,
    210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223,
    229, 230, 231, 232,
    224, 228, 233,
    225, 226, 227,
    240, 241, 242, 243, 244,
    234, 235, 236, 237, 238, 239,
    245,
    246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260,
]
EXPECTED_NEWS = [103, 104, 107, 109, 111, 114, 115, 117, 118, 119, 124, 125, 134, 136, 137, 138, 139, 141, 145, 150, 151, 152, 153, 154, 156, 160, 161, 162, 163, 164, 165, 166, 167, 169, 174, 175, 176, 179, 183, 184, 186, 187, 188, 190, 193, 196, 199, 300, 303, 309, 314, 322, 324, 325, 326, 327, 328, 329, 330, 331, 332, 333, 334, 335, 336, 337, 338, 339, 340, 341, 342, 343, 344, 346, 347, 348, 349, 350, 351, 352, 353, 354, 355, 356, 357, 358, 359, 360]

GAMEPLAY_EFFECT_KEYS = {
    'add_ideas', 'add_timed_idea', 'remove_ideas', 'swap_ideas',
    'add_political_power', 'add_stability', 'add_war_support',
    'add_manpower', 'add_tech_bonus', 'add_research_slot',
    'add_offsite_building', 'add_building_construction', 'add_equipment_to_stockpile',
    'add_command_power', 'army_experience', 'navy_experience', 'air_experience',
}

VALID_LATE_TECH_CATEGORIES = {
    'electronics', 'computing_tech', 'hardware_tech', 'software_tech',
    'interwebs_tech', 'transistor_tech', 'supercomputer_tech',
    'consumer_electronics_tech', 'coms_tech', 'encryption_tech', 'decryption_tech',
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
        for m in re.finditer(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"(.*)"\s*$', cls.loc_text, re.M):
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
        # Since 1 December 2026 every exhibit is shown in the newspaper window (the author, of the
        # telegram window: "do not use these types of events, they need to be the newspaper
        # thigs"). An exhibit (cwic_museum.N) is a news_event for its host alone and carries the
        # effects; a world report (N + 100) is major and carries none; the only country events
        # left are the hidden waiters.
        exhibit_ids = {f'cwic_museum.{n}' for n in EXPECTED_EXHIBITS}
        cls.exhibits = {eid: body for eid, body in cls.news_events.items() if eid in exhibit_ids}
        cls.world_news = {eid: body for eid, body in cls.news_events.items() if eid not in exhibit_ids}

        cls.defined_ideas = {}
        for key, _op, val in cls.ideas_ast:
            if key == 'ideas' and isinstance(val, list):
                country_blk = find_first(val, 'country')
                if isinstance(country_blk, list):
                    for ikey, _iop, ival in country_blk:
                        if isinstance(ival, list):
                            cls.defined_ideas[ikey] = ival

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

        self.assertEqual(set(self.country_events.keys()), expected_waiter_ids, 'the only country events are the hidden waiters')
        self.assertEqual(set(self.exhibits.keys()), expected_exhibit_ids)
        self.assertEqual(set(self.world_news.keys()), expected_news_ids)

        for n in EXPECTED_EXHIBITS:
            wid = f'cwic_museum.{1000 + n}'
            eid = f'cwic_museum.{n}'
            wbody = self.country_events[wid]
            self.assertEqual(find_first(wbody, 'hidden'), 'yes', wid)
            self.assertEqual(find_first(wbody, 'is_triggered_only'), 'yes', wid)
            self.assertIsNone(find_first(wbody, 'fire_only_once'), f'Waiter {wid} must not set fire_only_once')
            sent = [find_first(v, 'id') for k, _op, v in walk_nodes(wbody) if k == 'news_event' and isinstance(v, list)]
            self.assertIn(eid, sent, f'Waiter {wid} does not send {eid} as a news event')
            fired = [val for k, _op, val in walk_nodes(wbody) if k == 'country_event']
            loop_ids = [find_first(v, 'id') for v in fired if isinstance(v, list)]
            self.assertEqual([v for v in fired if not isinstance(v, list)], [], f'Waiter {wid} still fires a country event')
            self.assertIn(wid, loop_ids, f'Waiter {wid} does not reschedule itself')

        for n in EXPECTED_EXHIBITS:
            eid = f'cwic_museum.{n}'
            ebody = self.exhibits[eid]
            self.assertEqual(find_first(ebody, 'is_triggered_only'), 'yes', eid)
            self.assertIsNone(find_first(ebody, 'major'), f'{eid} is for its host alone and must not be major')
            self.assertIsNone(find_first(ebody, 'fire_only_once'), f'{eid} should use per-country flags, not fire_only_once')

        for n in EXPECTED_NEWS:
            nid = f'cwic_museum.{n}'
            nbody = self.world_news[nid]
            self.assertEqual(find_first(nbody, 'major'), 'yes', nid)
            # Shown in game on 1 December 2026: a major news event with fire_only_once = yes is
            # delivered to the country it was fired for and to nobody else, so the report never
            # reached the rest of the world. Sending it once is the sender's job (below).
            self.assertIsNone(find_first(nbody, 'fire_only_once'), f'{nid} is a broadcast and must not set fire_only_once')
            self.assertEqual(find_first(nbody, 'is_triggered_only'), 'yes', nid)

        # Every exhibit goes to each host in turn, and some reports have two exhibits behind them,
        # so each send sits behind the global flag cwic_museum_news_<id>_sent.
        for eid in expected_exhibit_ids:
            ebody = self.exhibits[eid]
            sends = [find_first(v, 'id') for k, _op, v in walk_nodes(ebody) if k == 'news_event' and isinstance(v, list)]
            guarded = []
            for key, _op, val in walk_nodes(ebody):
                if key != 'if' or not isinstance(val, list):
                    continue
                for nid in [find_first(v, 'id') for k, _o, v in val if k == 'news_event' and isinstance(v, list)]:
                    flag = 'cwic_museum_news_%s_sent' % nid.split('.')[1]
                    limit = find_first(val, 'limit') or []
                    refused = [v for k, _o, v in walk_nodes(limit) if k == 'NOT' and isinstance(v, list) and find_first(v, 'has_global_flag') == flag]
                    self.assertTrue(refused, f'{eid} sends {nid} without testing {flag}')
                    self.assertEqual(find_first(val, 'set_global_flag'), flag, f'{eid} sends {nid} without setting {flag}')
                    guarded.append(nid)
            self.assertEqual(sorted(sends), sorted(guarded), f'{eid} sends a world report outside its once-only guard')

        scheduled = {
            find_first(val, 'id')
            for key, _op, val in walk_nodes(self.effects_ast)
            if key == 'country_event' and isinstance(val, list)
        }
        self.assertEqual(scheduled, expected_waiter_ids)
        sent_late = {
            find_first(val, 'id')
            for key, _op, val in walk_nodes(self.effects_ast)
            if key == 'news_event' and isinstance(val, list)
        }
        self.assertEqual(sent_late, expected_exhibit_ids, 'the pulse sends each exhibit as a news event when its day has passed')

        triggered_news = {
            find_first(val, 'id')
            for eid in expected_exhibit_ids
            for key, _op, val in walk_nodes(self.exhibits[eid])
            if key == 'news_event' and isinstance(val, list)
        }
        self.assertEqual(triggered_news, expected_news_ids)

    def test_03_sprites_and_idea_icon_exist(self):
        missing = []
        wrong_aspect = []
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            pic = find_first(body, 'picture')
            if pic is not None and pic not in self.sprites:
                missing.append((eid, pic))
        for eid, body in self.country_events.items():
            if find_first(body, 'hidden') != 'yes' or find_first(body, 'picture') is not None:
                wrong_aspect.append((eid, find_first(body, 'picture')))
        for ikey, ibody in self.defined_ideas.items():
            pic = find_first(ibody, 'picture')
            self.assertIsNotNone(pic, f'Idea {ikey} missing picture')
            gfx = pic if pic.startswith('GFX_') else f'GFX_idea_{pic}'
            if gfx not in self.sprites:
                missing.append((ikey, gfx))
        self.assertEqual(missing, [], f'Missing sprites: {missing}')
        self.assertEqual(wrong_aspect, [], f'A Museum event shown in the telegram window instead of the newspaper: {wrong_aspect}')

    def test_04_localization_completeness_color_balance_and_uniqueness(self):
        required_keys = {
            'cwic_museum_radio_TITLE',
            'cwic_ozar_midrashim',
            'cwic_silent_hill_theme',
            'cwic_baldurs_gate_theme',
            'cwic_ocarina',
            'cwic_inner_city_life',
            'cwic_diesel_power',
        }
        for ikey in self.defined_ideas:
            required_keys.add(ikey)
            required_keys.add(f'{ikey}_desc')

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
                    elif key == 'add_tech_bonus' and isinstance(val, list):
                        tname = find_first(val, 'name')
                        self.assertIsNotNone(tname, f'{eid} add_tech_bonus missing name')
                        required_keys.add(tname)

        missing_keys = sorted(required_keys - set(self.loc_entries.keys()))
        self.assertEqual(missing_keys, [], f'Missing loc keys: {missing_keys}')

        extra_keys = sorted(set(self.loc_entries.keys()) - required_keys)
        self.assertEqual(extra_keys, [], f'Unused loc keys in CWIC_Museum_l_english.yml: {extra_keys}')

        unbalanced = []
        for k, v in self.loc_entries.items():
            opens = len(re.findall(r'§[A-Za-z0-9]', v))
            closes = len(re.findall(r'§!', v))
            if opens != closes:
                unbalanced.append((k, opens, closes))
        self.assertEqual(unbalanced, [], f'Unbalanced color codes: {unbalanced}')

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

    def test_05_gameplay_effects_ideas_techs_and_dragon_quest_iii(self):
        # Every country exhibit option must grant at least one real gameplay effect
        missing_effects = []
        bad_tech_cats = []
        unknown_ideas = []
        used_ideas = set()

        for n in EXPECTED_EXHIBITS:
            eid = f'cwic_museum.{n}'
            body = self.exhibits[eid]
            for opt in find_all(body, 'option'):
                found_fx = [k for k, _op, _v in walk_nodes(opt) if k in GAMEPLAY_EFFECT_KEYS]
                if not found_fx:
                    missing_effects.append((eid, find_first(opt, 'name')))
                for k, _op, v in walk_nodes(opt):
                    if k == 'add_tech_bonus' and isinstance(v, list):
                        cat = find_first(v, 'category')
                        if cat not in VALID_LATE_TECH_CATEGORIES:
                            bad_tech_cats.append((eid, cat))
                    elif k == 'add_timed_idea' and isinstance(v, list):
                        iid = find_first(v, 'idea')
                        if iid not in self.defined_ideas:
                            unknown_ideas.append((eid, iid))
                        else:
                            used_ideas.add(iid)

        self.assertEqual(missing_effects, [], f'Country exhibit options without gameplay effects: {missing_effects}')
        self.assertEqual(bad_tech_cats, [], f'Unpopulated/invalid tech categories: {bad_tech_cats}')
        self.assertEqual(unknown_ideas, [], f'Undefined Museum ideas referenced: {unknown_ideas}')
        self.assertEqual(used_ideas, set(self.defined_ideas.keys()), 'Unused ideas in CWIC_Museum_ideas.txt')

        # World news events stay acknowledgment-only so players are not double-rewarded
        news_fx = [
            (nid, k)
            for nid, body in self.world_news.items()
            for k, _op, _v in walk_nodes(body)
            if k in GAMEPLAY_EFFECT_KEYS
        ]
        self.assertEqual(news_fx, [], f'Unexpected gameplay effects on world news events: {news_fx}')

        # Dragon Quest III remains strictly Japan-scoped 7-day -35% satirical effect
        dq3 = self.exhibits['cwic_museum.30']
        timed_ideas = [val for key, _op, val in walk_nodes(dq3) if key == 'add_timed_idea']
        self.assertEqual(len(timed_ideas), 1)
        self.assertEqual(find_first(timed_ideas[0], 'idea'), 'JAP_dragon_quest_iii_mania')
        self.assertEqual(find_first(timed_ideas[0], 'days'), '7')

        dq3_mod = find_first(self.defined_ideas['JAP_dragon_quest_iii_mania'], 'modifier')
        self.assertEqual(find_first(dq3_mod, 'industrial_capacity_factory'), '-0.35')
        self.assertEqual(find_first(dq3_mod, 'production_speed_buildings_factor'), '-0.35')

        effects_text = strip_comments(MUSEUM_EFFECTS.read_text(encoding='utf-8'))
        dq3_pos = effects_text.find('cwic_museum.1030')
        self.assertGreater(dq3_pos, 0)
        window = effects_text[max(0, dq3_pos - 300):dq3_pos + 120]
        self.assertIn('tag = JAP', window)

        for key in ('cwic_museum.30.d', 'JAP_dragon_quest_iii_mania_desc', 'cwic_museum_dq3_week_tt'):
            val = self.loc_entries[key]
            self.assertIn('35%', val, key)
            self.assertIn('7 days', val, key)
            self.assertIn('satir', val.lower(), key)

    def test_06_audio_music_assets_and_harrison_silence(self):
        # Dedicated Museum Radio station (cwic_museum_radio) UI, album art, assets & tracks
        station_name = find_first(self.songs_ast, 'music_station')
        self.assertEqual(station_name.strip('"'), 'cwic_museum_radio')

        gui_ast = parse(MUSEUM_STATION_GUI.read_text(encoding='utf-8'))
        gui_containers = {
            find_first(val, 'name').strip('"')
            for k, _op, val in walk_nodes(gui_ast)
            if k == 'containerWindowType' and isinstance(val, list) and find_first(val, 'name')
        }
        self.assertIn('cwic_museum_radio_faceplate', gui_containers)
        self.assertIn('cwic_museum_radio_stations_entry', gui_containers)
        self.assertIn('GFX_cwic_museum_radio_album_art', self.sprites)
        self.assertTrue(MUSEUM_STATION_ART.is_file(), f'Missing station art: {MUSEUM_STATION_ART}')
        art_hdr = MUSEUM_STATION_ART.read_bytes()
        self.assertTrue(art_hdr.startswith(b'\x89PNG\r\n\x1a\n'), 'Station art must be valid PNG')
        self.assertEqual(art_hdr[24], 8, 'Station art PNG must be 8-bit depth')

        music_entries = {}
        for key, _op, val in self.music_asset_ast:
            if key == 'music' and isinstance(val, list):
                music_entries[find_first(val, 'name').strip('"')] = find_first(val, 'file').strip('"')

        song_entries = {
            find_first(val, 'song').strip('"'): val
            for key, _op, val in walk_nodes(self.songs_ast)
            if key == 'music' and isinstance(val, list) and find_first(val, 'song')
        }
        # Goldie's "Inner City Life" joined the station on 18 December 2026 (the lead: "only
        # inner city life is meant for the station"; the other supplied clips are event cues).
        # The Prodigy's "Diesel Power" followed the same day ("diesel power is also there to be
        # added to the station").
        for track in ('cwic_ozar_midrashim', 'cwic_silent_hill_theme', 'cwic_baldurs_gate_theme', 'cwic_inner_city_life', 'cwic_diesel_power'):
            self.assertIn(track, music_entries)
            self.assertIn(track, song_entries)
            ogg_path = MOD / 'music' / music_entries[track]
            self.assertTrue(ogg_path.is_file(), f'Missing OGG: {ogg_path}')
            self.assertTrue(ogg_path.read_bytes().startswith(b'OggS'), f'Invalid OGG header: {track}')
            self.assertGreater(ogg_path.stat().st_size, 500_000)

            chance = find_first(song_entries[track], 'chance')
            self.assertIsNotNone(chance, f'{track} missing radio chance block')
            self.assertGreater(float(find_first(chance, 'factor') or 0), 0.0, f'{track} radio factor must be > 0')
            mods = find_all(chance, 'modifier')
            self.assertGreaterEqual(len(mods), 3, f'{track} should have era/mood radio modifiers')
            for m in mods:
                self.assertIsNone(find_first(m, 'add'), f'{track}: HOI4 music chance uses multiplicative factor, not add')
                self.assertIsNotNone(find_first(m, 'factor'), f'{track}: music chance modifier missing factor')

        # Resolve sound = { name = ... file = ... } and soundeffect = { name = ... sounds = { sound = ... } }
        raw_sounds = {}
        sound_effects = {}
        # The Macintosh and Windows exhibits (50-53) keep their startup sounds in their own assets.
        startup_nodes = []
        for asset_name in ('cwic_startup_sounds.asset', 'cwic_windows_95.asset'):
            startup_nodes += list(parse((MOD / 'sound' / asset_name).read_text(encoding='utf-8')))
        for key, _op, val in list(self.sounds_asset_ast) + startup_nodes:
            if key == 'sound' and isinstance(val, list):
                raw_sounds[find_first(val, 'name').strip('"')] = find_first(val, 'file').strip('"')
            elif key == 'soundeffect' and isinstance(val, list):
                sname = find_first(val, 'name').strip('"')
                sounds_block = find_first(val, 'sounds')
                refs = [v.strip('"') for k, _op, v in walk_nodes(sounds_block) if k == 'sound']
                sound_effects[sname] = refs

        for expected_sfx in ('cwic_soul_reaver_cue', 'cwic_baldurs_gate_cue', 'cwic_myst_cue', 'cwic_silent_hill_cue', 'cwic_tetris_cue'):
            self.assertIn(expected_sfx, sound_effects)
            self.assertTrue(len(sound_effects[expected_sfx]) >= 1)
            for ref in sound_effects[expected_sfx]:
                self.assertIn(ref, raw_sounds, f'Missing sound definition for {ref}')
                wav_path = MOD / 'sound' / raw_sounds[ref]
                self.assertTrue(wav_path.is_file(), f'Missing WAV: {wav_path}')
                with wave.open(str(wav_path), 'rb') as wf:
                    self.assertEqual(wf.getnchannels(), 2, f'{wav_path.name} must be stereo')
                    self.assertEqual(wf.getsampwidth(), 2, f'{wav_path.name} must be 16-bit PCM')
                    self.assertEqual(wf.getframerate(), 44100, f'{wav_path.name} must be 44.1 kHz')
                    dur = wf.getnframes() / wf.getframerate()
                    self.assertTrue(5.0 <= dur <= 35.0, f'Unexpected cue duration for {wav_path.name}: {dur:.2f}s')

        # Startup sounds of the Macintosh and Windows exhibits: short, but the same format.
        startup_cues = {
            'cwic_museum.50': 'cwic_macintosh_startup', 'cwic_museum.150': 'cwic_macintosh_startup',
            'cwic_museum.51': 'cwic_macintosh_quadra_startup', 'cwic_museum.151': 'cwic_macintosh_quadra_startup',
            'cwic_museum.52': 'cwic_windows_95_startup', 'cwic_museum.152': 'cwic_windows_95_startup',
            'cwic_museum.53': 'cwic_windows_98_startup', 'cwic_museum.153': 'cwic_windows_98_startup',
        }
        for eid, cue in startup_cues.items():
            self.assertIn(cue, sound_effects, f'{cue} is not defined in a sound asset')
            for ref in sound_effects[cue]:
                self.assertIn(ref, raw_sounds, f'Missing sound definition for {ref}')
                wav_path = MOD / 'sound' / raw_sounds[ref]
                self.assertTrue(wav_path.is_file(), f'Missing WAV: {wav_path}')
                with wave.open(str(wav_path), 'rb') as wf:
                    self.assertEqual((wf.getnchannels(), wf.getsampwidth(), wf.getframerate()), (2, 2, 44100),
                                     f'{wav_path.name} must be 44.1 kHz 16-bit stereo PCM')
            body = self.country_events.get(eid) or self.news_events.get(eid)
            sfxs = [v.strip('"') for k, _op, v in walk_nodes(body) if k == 'scoped_sound_effect']
            self.assertIn(cue, sfxs, f'{eid} does not play {cue}')

        # Fallout (13, no world report): a spoken cue of a few seconds, in the same format.
        self.assertIn('cwic_fallout_intro_cue', sound_effects, 'cwic_fallout_intro_cue is not defined in a sound asset')
        for ref in sound_effects['cwic_fallout_intro_cue']:
            self.assertIn(ref, raw_sounds, f'Missing sound definition for {ref}')
            wav_path = MOD / 'sound' / raw_sounds[ref]
            self.assertTrue(wav_path.is_file(), f'Missing WAV: {wav_path}')
            with wave.open(str(wav_path), 'rb') as wf:
                self.assertEqual((wf.getnchannels(), wf.getsampwidth(), wf.getframerate()), (2, 2, 44100),
                                 f'{wav_path.name} must be 44.1 kHz 16-bit stereo PCM')
                dur = wf.getnframes() / wf.getframerate()
                self.assertTrue(2.0 <= dur <= 6.0, f'Unexpected cue duration for {wav_path.name}: {dur:.2f}s')
        fallout_sfx = [v.strip('"') for k, _op, v in walk_nodes(self.news_events['cwic_museum.13']) if k == 'scoped_sound_effect']
        self.assertEqual(fallout_sfx, ['cwic_fallout_intro_cue'], 'cwic_museum.13 must play its cue once')

        # Every referenced sound effect and song in Museum events must be registered
        for eid, body in list(self.country_events.items()) + list(self.news_events.items()):
            for key, _op, val in walk_nodes(body):
                if key in ('scoped_sound_effect', 'sound_effect'):
                    self.assertIn(val.strip('"'), sound_effects, f'{eid} uses unregistered SFX {val}')
                elif key in ('scoped_play_song', 'play_song'):
                    self.assertIn(val.strip('"'), music_entries, f'{eid} uses unregistered song {val}')

        # Baldur's Gate, Myst, and Silent Hill events must trigger their cues
        for bgid in ('cwic_museum.14', 'cwic_museum.114'):
            body = self.country_events.get(bgid) or self.news_events.get(bgid)
            sfxs = [v.strip('"') for k, _op, v in walk_nodes(body) if k == 'scoped_sound_effect']
            self.assertIn('cwic_baldurs_gate_cue', sfxs, f'{bgid} missing cwic_baldurs_gate_cue')

        for myid in ('cwic_museum.17', 'cwic_museum.117'):
            body = self.country_events.get(myid) or self.news_events.get(myid)
            sfxs = [v.strip('"') for k, _op, v in walk_nodes(body) if k == 'scoped_sound_effect']
            self.assertIn('cwic_myst_cue', sfxs, f'{myid} missing cwic_myst_cue')

        for shid in ('cwic_museum.34', 'cwic_museum.35', 'cwic_museum.134'):
            body = self.country_events.get(shid) or self.news_events.get(shid)
            sfxs = [v.strip('"') for k, _op, v in walk_nodes(body) if k == 'scoped_sound_effect']
            self.assertIn('cwic_silent_hill_cue', sfxs, f'{shid} missing cwic_silent_hill_cue')

        # Tetris (89) and the Elorg contract (90) play the Tetris recording; the world report (190)
        # plays it only to players who have not heard it.
        for tid in ('cwic_museum.89', 'cwic_museum.90', 'cwic_museum.190'):
            sfxs = [v.strip('"') for k, _op, v in walk_nodes(self.news_events[tid]) if k == 'scoped_sound_effect']
            self.assertEqual(sfxs, ['cwic_tetris_cue'], f'{tid} must play cwic_tetris_cue once')

        # Console start-up sounds (supplied 5 December 2026, wired 18 December 2026): the exhibit
        # plays its sound; the world report plays it only to players who have not heard it.
        for cue, ids in (('cwic_playstation_startup', ('cwic_museum.88', 'cwic_museum.188', 'cwic_museum.32', 'cwic_museum.33')),
                         ('cwic_playstation_2_startup', ('cwic_museum.74', 'cwic_museum.174')),
                         ('cwic_dreamcast_startup', ('cwic_museum.87', 'cwic_museum.187')),
                         ('cwic_ffx_cue', ('cwic_museum.224', 'cwic_museum.324'))):
            self.assertIn(cue, sound_effects, f'{cue} is not defined in a sound asset')
            for ref in sound_effects[cue]:
                wav_path = MOD / 'sound' / raw_sounds[ref]
                with wave.open(str(wav_path), 'rb') as wf:
                    self.assertEqual((wf.getnchannels(), wf.getsampwidth(), wf.getframerate()), (2, 2, 44100),
                                     f'{wav_path.name} must be 44.1 kHz 16-bit stereo PCM')
            for eid in ids:
                sfxs = [v.strip('"') for k, _op, v in walk_nodes(self.news_events[eid]) if k == 'scoped_sound_effect']
                self.assertEqual(sfxs, [cue], f'{eid} must play {cue} once')

        # George Harrison events (24 & 124) must remain strictly silent
        for hid in ('cwic_museum.24', 'cwic_museum.124'):
            body = self.country_events.get(hid) or self.news_events.get(hid)
            audio_calls = [
                key for key, _op, _val in walk_nodes(body)
                if key in ('scoped_sound_effect', 'sound_effect', 'scoped_play_song', 'play_song')
            ]
            self.assertEqual(audio_calls, [], f'George Harrison event {hid} must be strictly silent!')

    def test_07_namespace_and_ideas_unique_across_mod(self):
        ns_pat = re.compile(r'^\s*add_namespace\s*=\s*cwic_museum\b', re.M)
        ns_files = [
            str(p.relative_to(MOD))
            for p in (MOD / 'events').rglob('*.txt')
            if ns_pat.search(p.read_text(encoding='utf-8-sig', errors='replace'))
        ]
        self.assertEqual(ns_files, ['events\\CWIC_Museum_events.txt'] if sys.platform == 'win32' else ['events/CWIC_Museum_events.txt'])

        for ikey in self.defined_ideas:
            idea_files = [
                str(p.relative_to(MOD))
                for p in (MOD / 'common/ideas').rglob('*.txt')
                if re.search(rf'\b{re.escape(ikey)}\b', p.read_text(encoding='utf-8-sig', errors='replace'))
            ]
            self.assertEqual(len(idea_files), 1, f'Duplicate idea definition files for {ikey}: {idea_files}')

    def test_08_news_pictures_have_the_shape_of_the_news_window(self):
        # This mod's news window has a tall picture slot (185 x 460). The base game's
        # own news pictures are 397 x 153: in that slot they lie across the first
        # paragraph of the report (seen in game on 1.19.5, December 2026).
        from pdx_parse import VANILLA
        textures = {}
        pat = re.compile(r'name\s*=\s*"?(GFX_[A-Za-z0-9_]+)"?\s*texturefile\s*=\s*"?([^"\s]+)"?', re.I)
        for root in (VANILLA / 'interface', MOD / 'interface'):      # the mod's definition wins
            if root.is_dir():
                for gfx in sorted(root.rglob('*.gfx')):
                    for name, tex in pat.findall(strip_comments(gfx.read_text(encoding='utf-8-sig', errors='replace'))):
                        textures[name] = tex

        def picture_size(tex):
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

        wrong = []
        for eid, body in self.news_events.items():
            pic = find_first(body, 'picture')
            size = picture_size(textures.get(pic, '')) if pic in textures else None
            if size is None or abs(size[0] - 185) > 2 or abs(size[1] - 460) > 6:
                wrong.append((eid, pic, size))
        self.assertEqual(wrong, [], f'News events whose picture is not about 185 x 460: {wrong}')
        self.assertIn(MOD / 'interface/CWIC_Museum_news.gfx', MUSEUM_SCRIPT_FILES)

    def test_10_waiters_hold_until_the_day_itself(self):
        # In game (1.19.5) the Macintosh, due 24 January 1984, was delivered at 03:00 on
        # the 23rd while its waiter tested "date > 1984.01.23": the engine compares hours
        # and the waiter runs a few hours into the day. The waiter's date must therefore
        # be the exhibit's own day, which is the date the pulse tests with "date <".
        effects = strip_comments(MUSEUM_EFFECTS.read_text(encoding='utf-8'))
        events = strip_comments(MUSEUM_EVENTS.read_text(encoding='utf-8'))
        pulse = {
            int(m.group(2)): m.group(1)
            for m in re.finditer(
                r'limit\s*=\s*\{\s*date\s*<\s*([\d.]+)\s*\}\s*country_event\s*=\s*\{\s*id\s*=\s*cwic_museum\.(\d+)\s+days\s*=\s*1\s*\}',
                effects)
        }
        waiter = {
            int(m.group(1)): m.group(2)
            for m in re.finditer(
                r'id\s*=\s*cwic_museum\.(1\d\d\d)\b(?:(?!\bid\s*=).)*?limit\s*=\s*\{\s*date\s*>\s*([\d.]+)\s*\}', events, re.S)
        }
        expected = {1000 + n for n in EXPECTED_EXHIBITS}
        self.assertEqual(set(pulse), expected, 'every waiter is dispatched by the pulse with a "date <" test')
        self.assertEqual(set(waiter), expected, 'every waiter has a "date >" test')
        different = {wid: (waiter[wid], pulse[wid]) for wid in sorted(expected) if waiter[wid] != pulse[wid]}
        self.assertEqual(different, {}, f'waiter date and pulse date differ (waiter, pulse): {different}')

    def test_11_texts_fit_the_newspaper_column(self):
        # The news window's text column is 365 pixels wide and 420 high in
        # cwic_event_poynter_14, which is 23 lines; a 24th is cut off and its place is
        # the option button's. The blank line between paragraphs counts as a line.
        sys.path.insert(0, str(HERE.parent / 'gui_preview'))
        from pdx_parse import VANILLA
        os.environ.setdefault('HOI4_DIR', str(VANILLA))
        try:
            import guirender
            data = guirender.Data()
            font = data.font('cwic_event_poynter_14')
            ru_font = guirender.Font(data, 'gfx/fonts/PoynterText_Regular_14', '0xffffffff', {})
            ru_fallback = guirender.Font(data, 'gfx/fonts/hoi_16typewriter_cryllic_inverted', '0xffffffff', {})
            for cp, glyph in ru_fallback.glyphs.items():
                ru_font.glyphs.setdefault(cp, glyph)
        except Exception as exc:
            self.skipTest(f'the text font could not be loaded: {exc}')
        # A font whose .fnt file is missing loads with no glyphs and measures every string as
        # 0 pixels, which would let every text pass; skip instead.
        if font is None or not font.glyphs:
            self.skipTest('the text font has no glyph metrics (its .fnt file was not found)')

        def wrapped_lines(active_font, text):
            lines = 0
            for para in text.split('\\n'):
                if not para.strip():
                    lines += 1
                    continue
                current, count = '', 1
                for word in para.split(' '):
                    trial = f'{current} {word}' if current else word
                    if active_font.width(trial) <= 365 or not current:
                        current = trial
                    else:
                        count += 1
                        current = word
                lines += count
            return lines

        loc_pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"(.*)"\s*$', re.M)
        lang_sources = [('english', font, self.loc_entries)]
        for lang, active_font in (('french', font), ('russian', ru_font if ru_font.glyphs else None)):
            loc_path = MOD / f'localisation/{lang}/CWIC_Museum_l_{lang}.yml'
            if active_font is not None and loc_path.is_file():
                entries = dict(loc_pat.findall(loc_path.read_text(encoding='utf-8-sig', errors='replace')))
                lang_sources.append((lang, active_font, entries))

        too_long = []
        for lang, active_font, entries in lang_sources:
            for eid, body in self.news_events.items():
                text = entries.get(find_first(body, 'desc'), '')
                if not text:
                    continue
                lines = wrapped_lines(active_font, text)
                if lines > 23:
                    too_long.append((lang, eid, lines))
        self.assertEqual(too_long, [], f'Texts longer than the 23 lines the newspaper column holds: {too_long}')

    def test_09_headlines_have_newspaper_header_and_fit(self):
        # EventWindow_News places Title at y = 60 across maxWidth = 590 (cwic_event_poynter_20).
        # Every news_event title MUST start with [GetNewspaperHeader], which inserts the country's
        # masthead banner plus four newlines so the headline itself renders in the full-width
        # strip below the two masthead boxes (601 px of paper between the borders, 590 px box).
        header = '[GetNewspaperHeader]'
        missing_header = []
        for eid, body in list(self.exhibits.items()) + list(self.world_news.items()):
            key = find_first(body, 'title')
            if key is None:
                continue
            text = self.loc_entries.get(key, '')
            if not text.startswith(header):
                missing_header.append((eid, key, text[:40]))
        self.assertEqual(missing_header, [], f'News event titles missing {header}: {missing_header[:20]}')

        # Verify all sibling Museum translations and Silicon Valley / Commodore news titles too.
        title_pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"(.*)"\s*$', re.M)
        museum_title_keys = {
            find_first(body, 'title')
            for body in list(self.exhibits.values()) + list(self.world_news.values())
            if find_first(body, 'title')
        }
        missing_i18n = []
        for lang in ('french', 'japanese', 'russian'):
            loc_path = MOD / f'localisation/{lang}/CWIC_Museum_l_{lang}.yml'
            if not loc_path.is_file():
                continue
            entries = dict(title_pat.findall(loc_path.read_text(encoding='utf-8-sig', errors='replace')))
            for k in sorted(museum_title_keys):
                if k in entries and not entries[k].startswith(header):
                    missing_i18n.append((lang, k))
        self.assertEqual(missing_i18n, [], f'Non-English Museum titles missing {header}: {missing_i18n[:20]}')

        sv_news_keys = {
            'USA_TECH.101.t', 'USA_TECH.104.t', 'USA_TECH.106.t', 'USA_TECH.109.t',
            'EUR_COMMODORE.101.t', 'EUR_COMMODORE.102.t', 'EUR_COMMODORE.104.t',
            'EUR_COMMODORE.106.t', 'EUR_COMMODORE.107.t',
        }
        missing_sv = []
        for lang in ('english', 'french'):
            loc_path = MOD / f'localisation/{lang}/CWIC_Silicon_Valley_Commodore_l_{lang}.yml'
            if not loc_path.is_file():
                continue
            entries = dict(title_pat.findall(loc_path.read_text(encoding='utf-8-sig', errors='replace')))
            for k in sorted(sv_news_keys):
                if k in entries and not entries[k].startswith(header):
                    missing_sv.append((lang, k))
        self.assertEqual(missing_sv, [], f'Silicon Valley/Commodore news titles missing {header}: {missing_sv}')

        sys.path.insert(0, str(HERE.parent / 'gui_preview'))
        from pdx_parse import VANILLA
        os.environ.setdefault('HOI4_DIR', str(VANILLA))
        try:
            import guirender
            font = guirender.Data().font('cwic_event_poynter_20')
        except Exception as exc:  # the fonts are read from the mod and the game folders
            self.skipTest(f'the title font could not be loaded: {exc}')
        # A font whose .fnt file is missing loads with no glyphs and measures every string as
        # 0 pixels, which would let every text pass; skip instead.
        if font is None or not font.glyphs:
            self.skipTest('the title font has no glyph metrics (its .fnt file was not found)')
        too_wide = []
        for eid, body in list(self.exhibits.items()) + list(self.world_news.items()):
            key = find_first(body, 'title')
            if key is None:
                continue
            text = self.loc_entries.get(key, '')
            headline = text[len(header):] if text.startswith(header) else text
            width = font.width(headline)
            if width > 560:
                too_wide.append((eid, width, headline))
        self.assertEqual(too_wide, [], f'Headlines wider than the 560-pixel headline strip: {too_wide}')


    # ------------------------------------------------------------------
    # Checks that lived in mkultra-dev's check_release_hygiene.py until the museum moved to its
    # own branch (2 December 2026).
    def test_12_computer_exhibits_play_their_startup_sounds(self):
        # The Macintosh (50), the Quadra 840AV (51), Windows 95 (52) and Windows 98 (53) left the
        # Silicon Valley chain for the museum with their sounds; each exhibit and report is
        # defined once, plays its sound, and has its text.
        events = MUSEUM_EVENTS.read_text(encoding='utf-8-sig', errors='replace')
        for n in (50, 51, 52, 53):
            for ident in (f'cwic_museum.{n}', f'cwic_museum.{100 + n}', f'cwic_museum.{1000 + n}'):
                defined = re.findall(r'(?m)^(?:country_event|news_event)\s*=\s*\{\s*\n\s*id\s*=\s*%s\s*$' % re.escape(ident), events)
                self.assertEqual(len(defined), 1, ident)
            for key in (f'cwic_museum.{n}.t', f'cwic_museum.{n}.d', f'cwic_museum.{n}.a',
                        f'cwic_museum.{100 + n}.t', f'cwic_museum.{100 + n}.d', f'cwic_museum.{100 + n}.a'):
                self.assertIn(key, self.loc_entries)
        assets = (MOD / 'sound/cwic_startup_sounds.asset').read_text(encoding='utf-8-sig') + \
            (MOD / 'sound/cwic_windows_95.asset').read_text(encoding='utf-8-sig')
        self.assertFalse((MOD / 'sound/cwic_windows_95.asset').read_bytes().startswith(b'\xef\xbb\xbf'))
        for sound in ('cwic_macintosh_startup', 'cwic_macintosh_quadra_startup', 'cwic_windows_95_startup', 'cwic_windows_98_startup'):
            self.assertIn(f'scoped_sound_effect = {sound}', events)
            self.assertIn(sound, assets)
            wav = MOD / 'sound/events' / f'{sound}.wav'
            self.assertTrue(wav.is_file(), wav)
            header = wav.read_bytes()[:44]
            self.assertEqual(header[:4], b'RIFF')
            fmt = header.find(b'fmt ')
            audio, channels, rate, _, _, bits = struct.unpack_from('<HHIIHH', header, fmt + 8)
            self.assertEqual((audio, channels, rate, bits), (1, 2, 44100, 16), f'{sound}: 44.1 kHz 16-bit stereo PCM')
        # Both Windows 95 pages are newspapers and show the tall launch photograph.
        self.assertNotIn('GFX_report_event_windows_95', events)
        self.assertEqual(events.count('picture = GFX_news_event_windows_95'), 2)
        self.assertIn('GFX_news_event_windows_95', self.sprites)

    def test_13_every_shown_exhibit_and_report_carries_a_sources_comment(self):
        lines = MUSEUM_EVENTS.read_text(encoding='utf-8-sig', errors='replace').splitlines()
        missing = []
        for i, line in enumerate(lines):
            if not re.match(r'(country_event|news_event)\s*=\s*\{', line):
                continue
            head = '\n'.join(lines[i:i + 12])
            ident = re.search(r'\bid\s*=\s*([A-Za-z_]+\.\d+)', head)
            if not ident or re.search(r'\bhidden\s*=\s*yes', head):
                continue
            k, comment = i - 1, []
            while k >= 0 and lines[k].lstrip().startswith('#'):
                comment.append(lines[k])
                k -= 1
            if not any(c.lstrip().startswith('# Sources') for c in comment):
                missing.append(ident.group(1))
        self.assertEqual(missing, [], 'events with no "# Sources:" comment: ' + ', '.join(missing[:40]))

    def test_14_replaced_landscape_news_pictures_stay_replaced(self):
        # The base game's news pictures are 397 x 153; this mod's news window takes 185 x 460 and
        # its telegram window 210 x 176, so they lie across the text (seen in game, 1 December
        # 2026). These four were replaced wherever an event used them (the museum and twenty
        # events in the flavour, Commodore and Silicon Valley chains).
        replaced = ('GFX_news_event_generic_research_lab', 'GFX_news_event_generic_read_write',
                    'GFX_news_event_journalists_speech', 'GFX_news_event_generic_factory')
        users = []
        for path in sorted((MOD / 'events').glob('*.txt')):
            text = strip_comments(path.read_text(encoding='utf-8-sig', errors='replace'))
            for name in replaced:
                if re.search(r'\bpicture\s*=\s*"?%s\b' % name, text):
                    users.append((path.name, name))
        self.assertEqual(users, [], f'events showing a base-game landscape news picture again: {users}')

    def test_15_bibliography_matches_the_sources_comments(self):
        # CWIC Backup/documentation/Bibliography.md is built from the '# Sources:' comments by
        # sources_index.py and never edited by hand.
        import sources_index
        text, totals = sources_index.build()
        path = pathlib.Path(sources_index.OUT)
        self.assertTrue(path.is_file(), 'run: python -I -B _tools/intelligence/sources_index.py')
        current = path.read_text(encoding='utf-8').replace('\r\n', '\n')
        self.assertEqual(current, text, 'Bibliography.md is out of date; run: python -I -B _tools/intelligence/sources_index.py')

    def test_16_shown_text_is_ascii(self):
        # The mod keeps shown text to ASCII apart from the colour marker and the pound sign, since
        # many of its fonts lack accented letters: Kurfuerstendamm, not the German spelling.
        allowed = {'§', '£'}
        bad = []
        for key, value in sorted(self.loc_entries.items()):
            odd = sorted({c for c in value if ord(c) > 127 and c not in allowed})
            if odd:
                bad.append((key, ''.join(odd)))
        self.assertEqual(bad, [], f'text with characters outside ASCII: {bad[:20]}')

    def test_17_no_dollar_signs_in_shown_text(self):
        # The game reads $...$ in localisation as a reference to another key or a variable, so a
        # text with two dollar amounts loses everything between them: seen in game on 2 December
        # 2026, exhibit 56 said Apple would buy NeXT "for 50 million of NeXT debt". Amounts are
        # written in words ("400 million dollars"); a $KEY$ reference is still allowed.
        bad = []
        for key, value in sorted(self.loc_entries.items()):
            rest = re.sub(r'\$[A-Za-z_][A-Za-z0-9_.|%^+-]*\$', '', value)
            if '$' in rest:
                i = rest.index('$')
                bad.append((key, rest[max(0, i - 25):i + 25]))
        self.assertEqual(bad, [], f'texts with a literal dollar sign (write "dollars"): {bad[:20]}')

    def test_18_research_bonus_categories_have_names(self):
        # A research bonus whose category has no English name shows its raw key in the option's
        # tooltip ("consumer_electronics_tech", seen in game on 2 December 2026).
        from pdx_parse import VANILLA
        used = sorted({v for k, _op, v in walk_nodes(self.events_ast) if k == 'category' and isinstance(v, str)})
        self.assertTrue(used)
        named = set()
        for folder in (MOD / 'localisation/english', pathlib.Path(VANILLA) / 'localisation/english'):
            for path in folder.rglob('*.yml'):
                text = path.read_text(encoding='utf-8-sig', errors='replace')
                named.update(c for c in used if re.search(r'(?m)^\s*%s:\d*\s+"' % re.escape(c), text))
        self.assertEqual([c for c in used if c not in named], [], 'research categories with no English name')



    def test_19_expansion_hosts_reach_the_monthly_dispatch(self):
        hook = parse(MUSEUM_SCRIPT_FILES[0].read_text(encoding='utf-8'))
        monthly = find_first(find_first(hook, 'on_actions'), 'on_monthly')
        branches = find_first(monthly, 'effect')
        new_dates = find_first(branches, 'else_if')
        guard = find_first(new_dates, 'limit')
        self.assertIn(('date', '>', '1962.03.31'), guard)
        self.assertIn(('date', '<', '2003.08.01'), guard)
        self.assertEqual(find_first(new_dates, 'cwic_museum_monthly_pulse'), 'yes')
        self.assertIsNone(find_first(new_dates, 'cwic_tech_alt_monthly_pulse'))
        admitted = set(find_all(find_first(guard, 'OR'), 'tag'))
        exhibits = find_first(self.effects_ast, 'cwic_museum_monthly_pulse')
        hosts = {}
        for block in find_all(exhibits, 'if'):
            sends = [find_first(v, 'id') for k, _, v in walk_nodes(block) if k == 'country_event' and isinstance(v, list)]
            if len(sends) == 1:
                hosts[sends[0]] = find_first(find_first(block, 'limit'), 'tag')
        expected = ('USA', 'JAP', 'CZE', 'ARG', 'SEN', 'USA', 'JAP', 'ENG',
                    'PRC', 'RAJ', 'RAJ', 'RAJ', 'RAJ', 'USA')
        for n, tag in enumerate(expected, start=210):
            with self.subTest(exhibit=n):
                self.assertEqual(hosts[f'cwic_museum.{n + 1000}'], tag)
                self.assertIn(tag, admitted)

    def test_20_expansion_translations_and_doom_cue(self):
        fields = {f'cwic_museum.{n}.{suffix}' for n in (*range(210, 224), 314, 322)
                  for suffix in ('t', 'd', 'a')}
        for lang in ('english', 'french', 'japanese', 'russian'):
            path = MOD / f'localisation/{lang}/CWIC_Museum_l_{lang}.yml'
            keys = re.findall(r'(?m)^\s*(cwic_museum\.\d+\.[tda]):\d*\s+".*"\s*$', path.read_text(encoding='utf-8-sig'))
            self.assertEqual([k for k in sorted(fields) if keys.count(k) != 1], [], lang)
        cue = 'cwic_doom_e1m1_cue'
        effects = [v for k, _, v in self.sounds_asset_ast if k == 'soundeffect' and find_first(v, 'name') == cue]
        self.assertEqual([find_first(find_first(v, 'sounds'), 'sound') for v in effects], [cue])
        files = [find_first(v, 'file') for k, _, v in self.sounds_asset_ast if k == 'sound' and find_first(v, 'name') == cue]
        self.assertEqual(files, [f'events/{cue}.wav'])
        with wave.open(str(MOD / 'sound' / files[0]), 'rb') as wav:
            self.assertEqual((wav.getnchannels(), wav.getframerate(), wav.getsampwidth()), (2, 44100, 2))
            self.assertAlmostEqual(wav.getnframes() / wav.getframerate(), 22.258, places=2)
        for n in (11, 111, 223):
            body = self.news_events[f'cwic_museum.{n}']
            self.assertEqual([v for k, _, v in walk_nodes(body) if k == 'scoped_sound_effect'], [cue])
        broadcast = find_first(find_first(find_first(self.news_events['cwic_museum.111'], 'immediate'), 'hidden_effect'), 'every_country')
        exclusions = find_all(find_first(broadcast, 'limit'), 'NOT')
        self.assertIn('cwic_heard_doom_1993', [find_first(v, 'has_country_flag') for v in exclusions])
        self.assertEqual(find_first(broadcast, 'set_country_flag'), 'cwic_heard_doom_1993')

    def test_21_batch_224_translations(self):
        # Exhibits 224 to 260 and their reports 324 to 360: every title, text and option the
        # English file defines appears exactly once in each of the four museum files, with UTF-8
        # BOM and no literal dollar signs.
        pat = r'(?m)^\s*(cwic_museum\.\d+\.[tda]):\d*\s+".*"\s*$'
        entry_pat = re.compile(r'^\s*([A-Za-z0-9_.-]+):\d*\s+"(.*)"\s*$', re.M)
        english = re.findall(pat, (MOD / 'localisation/english/CWIC_Museum_l_english.yml').read_text(encoding='utf-8-sig'))
        fields = sorted({f'cwic_museum.{n}.{suffix}' for n in (*range(224, 261), *range(324, 361))
                         for suffix in ('t', 'd', 'a')} & set(english))
        self.assertTrue(fields)
        for lang in ('english', 'french', 'japanese', 'russian'):
            path = MOD / f'localisation/{lang}/CWIC_Museum_l_{lang}.yml'
            raw = path.read_bytes()
            self.assertTrue(raw.startswith(b'\xef\xbb\xbf'), f'{path.name} missing UTF-8 BOM')
            text = raw.decode('utf-8-sig')
            keys = re.findall(pat, text)
            self.assertEqual([k for k in fields if keys.count(k) != 1], [], lang)
            dollar_hits = []
            for key, value in entry_pat.findall(text):
                rest = re.sub(r'\$[A-Za-z_][A-Za-z0-9_.|%^+-]*\$', '', value)
                if '$' in rest:
                    dollar_hits.append(key)
            self.assertEqual(dollar_hits, [], f'{lang} texts with literal dollar signs: {dollar_hits}')

if __name__ == '__main__':
    unittest.main(verbosity=2)
