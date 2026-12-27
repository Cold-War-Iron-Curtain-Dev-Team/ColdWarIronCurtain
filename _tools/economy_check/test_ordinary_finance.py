"""Reconcile the ordinary focus, event and decision spending census with the oracle."""

import collections
import re
import unittest
from decimal import Decimal as D

import ordinary_finance_census as census


def literal_count(mod, name):
    pattern = re.compile(rf'\b{name}\s*=\s*yes')
    return sum(len(pattern.findall(re.sub(r'#[^\n]*', '', mod.texts[p]))) for p in mod.paths)


class OrdinaryFinanceCensusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = census.Mod(census.ORACLE)
        loc = census.english(census.ORACLE)
        cls.rows = census.census(census.ORACLE, cls.mod, loc)
        cls.vie = census.vie(cls.mod, cls.rows, loc)
        cls.jap = census.jap(cls.mod, cls.rows, loc)
        cls.influence = census.influence(cls.mod, cls.rows, loc)
        cls.countries = census.countries(cls.mod, cls.rows, loc)
        cls.events = census.events(cls.mod, cls.rows, loc)
        cls.sites = census.sites(cls.mod, cls.rows)
        cls.space = census.space(cls.mod)

    def test_every_literal_call_has_one_queue(self):
        for name in census.POSTING:
            found = [s for s in self.sites if s['posting'] == name]
            self.assertEqual(len(found), literal_count(self.mod, name), name)
        literal = collections.Counter(s['queue'] for s in self.sites if s['posting'] == census.LITERAL)
        self.assertEqual(sum(literal.values()), 586)
        self.assertEqual(literal['ordinary'], 496)
        self.assertEqual({q for s in self.sites for q in [s['queue']]} & {'unclassified', 'scripted effect without caller'},
                         set())
        wrappers = {s['queue'] for s in self.sites if s['posting'] != census.LITERAL}
        self.assertEqual(wrappers, {'ordinary'})

    def test_rows_are_the_ordinary_sites(self):
        self.assertEqual(len(self.rows), 908)
        ordinary = {(s['file'], s['line']) for s in self.sites if s['queue'] == 'ordinary'}
        self.assertEqual({(r['file'], r['line']) for r in self.rows}, ordinary)
        self.assertEqual(collections.Counter(r['posting'] for r in self.rows),
                         {census.LITERAL: 496, 'add_money_with_tooltip_effect': 404,
                          'PRC_50s_spend_money_tt': 5, 'cwic_space_pay_launch': 3})
        for row in self.rows:
            self.assertTrue(row['class'] and row['batch'], row)
            self.assertIn(row['direction'], ('debit', 'receipt', 'receipt?'), row)

    def test_out_of_scope_queues_are_kept(self):
        queues = collections.Counter(s['queue'] for s in self.sites if s['posting'] == census.LITERAL)
        self.assertEqual(queues['MNC corporate books and seizures'], 67)
        self.assertEqual(queues['Finance tab payoff and loans'], 2)
        self.assertEqual(queues['Sunni missionaries grant (keep)'], 1)
        self.assertEqual(queues['paired transfer (TRP)'], 2)
        self.assertEqual(queues['special projects (N1 test stand compulsory)'], 1)
        files = {r['file'] for r in self.rows}
        for path in ('common/scripted_effects/IncomeGenerator.txt', 'common/scripted_guis/Finance_Tab.txt',
                     'common/decisions/Religious_Decisions.txt', 'common/scripted_effects/CWIC_MNC_Generated_Effects.txt'):
            self.assertNotIn(path, files)

    def test_known_religion_co_located_spenders_are_rows(self):
        by_file = collections.Counter(r['file'] for r in self.rows)
        self.assertEqual(by_file['common/national_focus/SWK_RAJ_50s.txt'], 28)
        self.assertEqual(by_file['common/national_focus/GPLA_1950s.txt'], 5)
        self.assertEqual(by_file['common/scripted_effects/VIE_Effects.txt'], 23)
        vie = {r['container'] for r in self.rows if r['file'] == 'common/scripted_effects/VIE_Effects.txt'}
        self.assertEqual(vie, {'vietnam_faction_ui_decision_click'})

    def test_batch_one_is_the_space_family(self):
        batch = [r for r in self.rows if r['batch'] == '1 space']
        self.assertEqual([r['container'] for r in batch], ['cwic_space_launch_satellite', 'cwic_space_launch_crewed',
                                                           'cwic_space_launch_probe', 'cwic_space_joint.1'])
        for row, var in zip(batch, ('sat', 'crew', 'probe')):
            self.assertEqual(row['formula'], f'=cwic_space_cost_{var}')
            self.assertEqual(row['cash_relation'], f'strict-variable:cwic_space_cost_{var}')
            self.assertEqual(row['class'], 'elective decision purchase')
            self.assertTrue(row['hidden'])
            self.assertEqual(row['tooltips'], [f'cwic_space_cost_{var}_tt'])
        joint = batch[3]
        self.assertEqual((joint['amount'], joint['cash_relation'], joint['class']),
                         (D('-0.5'), 'missing', 'elective event option (free alternative)'))
        self.assertEqual(joint['tooltip_d'], [D('0.5')])
        self.assertEqual(joint['alternatives'], '2 options, paying [0], this 0')

    def test_space_prices_writers_and_gates(self):
        prices = {var: [(k, a) for k, a, _, _ in writes] for var, writes in self.space['prices'].items()}
        self.assertEqual(prices, {'cwic_space_cost_sat': [('set_variable', '2')],
                                  'cwic_space_cost_crew': [('set_variable', '5')],
                                  'cwic_space_cost_probe': [('set_variable', '3')]})
        self.assertEqual(self.space['halving'], ['cwic_space_cost_crew', 'cwic_space_cost_sat'])
        self.assertEqual(len(self.space['reusable_callers']), 2)
        for name, launch in self.space['launches'].items():
            self.assertIn('cwic_economy_disabled = yes', launch['cost_trigger'])
            self.assertEqual(launch['repeat'], ('no', '365'))
            self.assertIn('factor = 0 NOT = { cwic_can_afford_upkeep = yes }', launch['ai'])
            self.assertIsNone(launch['cost'])
        self.assertIn('hidden_effect = { cwic_change_money = yes }', self.space['pay_launch'])
        options = self.space['joint']['options']
        self.assertEqual([o['trigger'] for o in options], ['', ''])
        self.assertEqual(options[1]['body'], '')
        self.assertEqual(self.space['joint']['senders'],
                         ['common/decisions/cwic_space_debug_decisions.txt:388',
                          'common/special_projects/projects/cwic_space_special_projects.txt:245'])

    def test_batch_two_sub_batches(self):
        split = collections.Counter(r['subbatch'] for r in self.rows if r['batch'] == '2 decisions')
        self.assertEqual(split, {'2a rgo development': 74, '2b vie': 50, '2c jap': 39,
                                 '2d generic and influence': 32, '2e country decisions': 71})
        self.assertEqual({r['subbatch'] for r in self.rows if r['batch'] != '2 decisions'}, {''})
        cash = collections.Counter(r['cash_relation'].split(':')[0] for r in self.rows if r['batch'] == '2 decisions')
        self.assertEqual(cash['missing'], 101)
        self.assertEqual(cash['strict-equal'], 50)
        self.assertEqual(cash['inclusive-equal'], 19)
        self.assertEqual(cash['inclusive-above'], 3)

    def test_rgo_decisions_match_sub_batch_rows(self):
        rgo = census.rgo(self.mod)
        rows = [r for r in self.rows if r['subbatch'] == '2a rgo development']
        self.assertEqual(sorted((r['file'], r['container']) for r in rows),
                         sorted((d['file'], d['decision']) for d in rgo))
        self.assertEqual({k: v for k, (v, _) in census.rgo_tiers(self.mod).items() if k.endswith(('One', 'Two', 'Three'))},
                         {'global.RGOTierOne': D(120), 'global.RGOTierTwo': D(240), 'global.RGOTierThree': D(360)})
        prices = collections.Counter((d['file'].rsplit('_', 1)[1], d['price']) for d in rgo)
        self.assertEqual(prices, {('northamerica.txt', D(360)): 46, ('northamerica.txt', D(240)): 1,
                                  ('bloc.txt', D(120)): 7, ('bloc.txt', D(240)): 7, ('bloc.txt', D(360)): 7,
                                  ('indevalpha.txt', D(360)): 6})
        gated = [d for d in rgo if d['gate'] != 'missing']
        self.assertEqual(len(gated), 21)
        self.assertTrue(all(d['gate'] == f'> {d["price_term"]}' for d in gated))
        flags = collections.Counter(f for d in rgo for f in d['flags'])
        self.assertEqual(flags, {'no-cash-gate': 53, 'ai-borrows': 52, 'dead-repeat-logic': 52,
                                 'ai-desire-flag-never-set': 22, 'literal-duration': 9, 'literal-price': 6,
                                 'reward-outside-target-states': 5, 'title-price-mismatch': 1, 'repeatable': 1,
                                 'sphere-available-moot': 1, 'no-title-price': 1, 'days-remove-variable-name': 1})
        arizona = next(d for d in rgo if d['decision'] == 'tungsten_arizona_I_develop')
        self.assertEqual((arizona['price'], arizona['title_price']), (D(240), D(360)))
        self.assertTrue(all(d['source'] for d in rgo))

    def test_vie_debits_not_receipts_or_conflict_gui(self):
        rows = [r for r in self.rows if r['file'] == census.VIE_FILE and r['direction'] == 'debit']
        self.assertEqual([(d['line'], d['container']) for d in self.vie],
                         [(r['line'], r['container']) for r in rows])
        self.assertEqual(collections.Counter(d['posting'] for d in self.vie),
                         {'add_money_with_tooltip_effect': 48, census.LITERAL: 2})
        self.assertEqual({(d['payer'], d['recipient'], d['category_allowed']) for d in self.vie},
                         {('ROOT', '', 'original_tag = VIE')})
        agreement = next(d for d in self.vie if d['container'] == 'Huu_USA_Economic_Agreement')
        self.assertEqual(agreement['amount'], D('-.25'))
        self.assertIn('money_to_gain = 0.3 } add_money_with_tooltip_effect = yes', agreement['complete_effect'])
        self.assertEqual(agreement['manual_pp'], 30)
        self.assertEqual(collections.Counter(d['ai_shortfall'] for d in self.vie),
                         {'possible': 32, 'blocked': 14, 'no-explicit-weight': 4})

    def test_vie_price_and_preview_exceptions(self):
        def flagged(flag):
            return {d['container'] for d in self.vie if flag in d['flags']}

        exact = {d['container'] for d in self.vie if d['cash_relation'] == 'strict-equal'}
        self.assertEqual(exact, {'VIE_NamPhan_Delta_Rice', 'VIE_Bason_MilPort'})
        literals = [d for d in self.vie if d['posting'] == census.LITERAL]
        self.assertEqual([d['line'] for d in literals], [3072, 4026])
        for d in literals:
            self.assertEqual((d['amount'], d['engine_price'], d['cash_relation']),
                             (D('-.499999'), D('4.99999'), 'strict-near-below:0.49'))
            self.assertIn('500M', d['label'])
        self.assertEqual(flagged('hidden-effect-price'), {'State_Industrialization_Ready'})
        self.assertEqual(flagged('label-money-mismatch'), {'VIE_Hinh_Buy_the_Officer_Corps',
                                                          'State_Industrialization_Ready', 'Buy_Blackmarket_Guns'})
        self.assertIn('VIE_CanTho_Rice', flagged('tooltip-money-mismatch'))
        self.assertEqual(flagged('label-pp-mismatch'), {'Huu_USA_Diplomatic_Mission', 'Huu_French_Cultural_Exchange',
                                                       'Huu_USA_Economic_Agreement', 'Huu_French_Military_Cooperation'})
        for flag in ('missing-blocked', 'missing-tooltip'):
            self.assertEqual(flagged(flag), {'VIE_Hinh_Buy_the_Officer_Corps', 'VIE_Cadres_To_Barracks',
                                             'VIE_Cadres_To_Villages'})

    def test_vie_lifecycle(self):
        self.assertEqual(collections.Counter(d['days_remove'] for d in self.vie),
                         {'': 16, '120': 23, '90': 7, '60': 2, '45': 1, '7': 1})
        self.assertEqual({d['container'] for d in self.vie if d['cost']},
                         {'VIE_Land_Reform_Measures', 'VIE_Cadres_To_Barracks', 'VIE_Cadres_To_Villages'})
        self.assertEqual(sum(bool(d['cancel_effect']) for d in self.vie), 31)
        self.assertEqual(sum(bool(d['state_target']) for d in self.vie), 3)
        for d in self.vie:
            self.assertEqual(bool(d['remove_effect']), bool(d['days_remove']))
            self.assertFalse(d['timeout_effect'])
            if d['state_target']:
                self.assertEqual(d['target_array'], 'VIE.owned_controlled_states')
                self.assertIn('is_owned_and_controlled_by = VIE', d['cancel_trigger'])
                self.assertIn('FROM = {', d['remove_effect'])

    def test_jap_rows_are_the_sub_batch(self):
        rows = [r for r in self.rows if r['subbatch'] == '2c jap']
        self.assertEqual([d['line'] for d in self.jap], [r['line'] for r in rows])
        self.assertEqual(collections.Counter((d['group'], d['posting'], d['cash_relation']) for d in self.jap), {
            ('national projects', census.LITERAL, 'missing'): 11,
            ('keiretsu', census.LITERAL, 'strict-equal'): 9,
            ('income doubling', 'add_money_with_tooltip_effect', 'strict-equal'): 4,
            ('income doubling', 'add_money_with_tooltip_effect', 'strict-below:0.5'): 7,
            ('income doubling', 'add_money_with_tooltip_effect', 'strict-below:0.1'): 1,
            ('income doubling', 'add_money_with_tooltip_effect', 'strict-below:3'): 5,
            ('income doubling', 'add_money_with_tooltip_effect', 'strict-below:5'): 2})
        for d in self.jap:
            self.assertEqual((d['direction'], d['scope'], d['payer'], d['timing']),
                             ('debit', 'ROOT', 'ROOT', 'decision click or mission completion'), d['container'])
            self.assertEqual(d['engine_price'], -d['amount'])
            self.assertNotIn('duplicate-definition', d['flags'])
            self.assertEqual(d['category_allowed'], 'original_tag = JAP')

    def test_jap_gates_and_price_texts(self):
        def flagged(flag):
            return {d['container'] for d in self.jap if flag in d['flags']}

        tenth = {d['container'] for d in self.jap if d['group'] == 'income doubling'} - {
            'JAP_Medium_Investment_To_Infrastructure', 'JAP_Keihin_Industrial_Park', 'JAP_Chukyo_Industrial_Park',
            'JAP_Hanshin_Industrial_Park', 'JAP_Kitakyushu_Industrial_Park'}
        self.assertEqual(flagged('gate-1/10-of-price'), tenth)
        self.assertEqual(flagged('gate-1/100-of-price'), {'JAP_Medium_Investment_To_Infrastructure'})
        self.assertEqual(flagged('gate-scope-JAP'), flagged('gate-in-available'))
        self.assertEqual(flagged('gate-scope-JAP'), {d['container'] for d in self.jap if d['group'] == 'keiretsu'})
        self.assertEqual(flagged('missing-label'), {
            'JAP_Heavy_Industry_Investment', 'JAP_Keihin_Industrial_Park', 'JAP_Chukyo_Industrial_Park',
            'JAP_Hanshin_Industrial_Park', 'JAP_Kitakyushu_Industrial_Park', 'JAP_Expand_STEM_Students',
            'JAP_Boost_Nuclear_Technology'})
        self.assertEqual(flagged('missing-tooltip'), tenth | flagged('missing-label') | {
            'JAP_Medium_Investment_To_Infrastructure'})
        self.assertEqual({d['price_key'] for d in self.jap if 'blocked-money-mismatch' in d['flags']},
                         {'decision_cost_money30'})
        self.assertEqual(len(flagged('blocked-money-mismatch')), 5)
        self.assertEqual(next(d for d in self.jap if d['container'] == 'JAP_Expand_STEM_Students')['price_key'],
                         'decision_cost_money50')
        self.assertFalse(flagged('effect-text-money-mismatch') | flagged('label-money-mismatch'))
        self.assertEqual(census.shown_price('£dollar2  §R300§!'), D(300))
        self.assertEqual(census.shown_price('§R-$25B§!'), D(25))
        self.assertEqual(census.shown_price('£dollar2 500M'), D('.5'))

    def test_jap_ai_lifecycle_and_development_receipts(self):
        self.assertEqual(collections.Counter((d['group'], d['ai_shortfall']) for d in self.jap), {
            ('national projects', 'borrows'): 11, ('keiretsu', 'blocked'): 9, ('income doubling', 'no-weight'): 19})
        self.assertEqual({d['container'] for d in self.jap if 'repeat-no-cooldown' in d['flags']}, {
            'JAP_Fund_EPC_Projects_Decision', 'JAP_Helicopter_Industry_Investment', 'JAP_Keihin_Industrial_Park',
            'JAP_Chukyo_Industrial_Park', 'JAP_Hanshin_Industrial_Park', 'JAP_Kitakyushu_Industrial_Park',
            'JAP_Build_Technical_College', 'JAP_Boost_Nuclear_Technology'})
        self.assertEqual(collections.Counter(d['lifecycle'] for d in self.jap),
                         {'once': 18, 're-enable 100': 12, 'repeat on removal': 8, 're-enable 365': 1})
        receipts = {d['container']: d['development'] for d in self.jap if 'development-receipt' in d['flags']}
        self.assertEqual(set(receipts), {d['container'] for d in self.jap if d['group'] == 'income doubling'})
        for container, legs in receipts.items():
            self.assertTrue(all(leg.startswith('remove_effect:Add_JAP_') for leg in legs), container)
            self.assertTrue(all('JAP_Economic_Development +1..10' in leg for leg in legs), container)
        self.assertEqual(len(receipts['JAP_Import_US_Extra_Crops']), 2)

    def test_country_branches_and_exposure(self):
        sites = self.countries
        self.assertEqual([r['id'] for r in sites], [r['id'] for r in self.rows if r['subbatch'].startswith('2e')])
        self.assertEqual(len({r['container'] for r in sites}), 70)
        self.assertEqual({(r['payer'], r['recipient'], r['block']) for r in sites}, {('ROOT', '', 'complete_effect')})
        self.assertEqual(collections.Counter(r['shortfall'] for r in sites),
                         {'blocked': 37, 'human and AI': 17, 'human only': 5, 'AI unspecified': 12})
        armor = [r for r in sites if r['container'] == 'WGR_Request_American_Armor']
        self.assertEqual([(r['conditional'], r['amount'], r['cost']) for r in armor],
                         [('if', -10, '150'), ('else_if', -10, '150')])
        self.assertEqual(armor[0]['source'], armor[1]['source'])
        self.assertIn('tag = USA', armor[0]['target_trigger'])
        self.assertIn('has_dlc = "No Step Back"', armor[0]['complete_effect'])
        self.assertEqual(sum(bool(r['cancel_trigger']) for r in sites), 6)
        self.assertEqual(sum(r['state_target'] == 'yes' for r in sites), 11)
        self.assertEqual(sum(r['activation'] == 'always = yes' for r in sites), 10)
        self.assertEqual(collections.Counter(r['modifier'] for r in sites if r['modifier']),
                         {'civilian_factory_use = 2': 2, 'consumer_goods_factor = 0.05': 1})

    def test_country_cost_conflicts(self):
        by_name = {r['container']: r for r in self.countries}
        ino = by_name['Indonesia_1']
        self.assertEqual((ino['amount'], ino['cash_relation'], census.shown_price(ino['label'])),
                         (D('-0.1'), 'inclusive-above:10', 5))
        self.assertIn('label-mismatch', ino['flags'])
        self.assertEqual({r['container'] for r in self.countries if 'shadowed-pp' in r['flags']},
                         {f'Indonesia_{i}' for i in range(1, 7)} |
                         {'FRE_CEFEO_Land_Settlement', 'SOV_Renounce_claims_on_Turkish_territory'})
        self.assertIn('Credit_Progress', ino['helper_sources']['increase_credit_rating_progress'])
        self.assertIn('malformed-label', by_name['VIN_Build_Power_Plant']['flags'])
        self.assertIn('missing-blocked', by_name['FRE_CEFEO_Land_Settlement']['flags'])
        self.assertEqual([r['container'] for r in self.countries if 'blocked-mismatch' in r['flags']],
                         ['Indonesia_1', 'Indonesia_2', 'Indonesia_4', 'SOV_Decentralize_Kolkhoz_and_MTS_planning_of_the_field_sowing',
                          'WGR_Speidel_Reopen_Hamburg_Stock_Exchange'])
        self.assertEqual(by_name['cwic80_district_grants']['pp_changes'], ['15'])
        self.assertEqual(by_name['huks_recruit_government_troops']['pp_changes'], ['-200'])
        self.assertEqual(by_name['Reconstruction_of_Kiel']['pp_changes'], ['-200'])
        variable, = [r for r in self.countries if 'variable-pp' in r['flags']]
        self.assertEqual(variable['amount'], D('-1.5'))
        self.assertEqual(variable['cost'], 'PRC_50s_socialist_transformation_mao_cost')
        self.assertIn(('PRC_50s_spend_money_tt', 'Spend [?temp_x|-]B'), variable['effect_text'])
        self.assertIn('is_ai = yes', variable['visible'])

    def test_influence_scope_and_previews(self):
        self.assertEqual([r['id'] for r in self.influence],
                         [r['id'] for r in self.rows if r['subbatch'] == '2d generic and influence'])
        for r in self.influence:
            self.assertEqual((r['payer'], r['recipient'], r['block'], r['ai'], r['preview']),
                             ('ROOT', '', 'complete_effect', 'none', 'helper line'))
            self.assertFalse(any(r[k] for k in ('allowed', 'custom_cost_text', 'custom_cost_trigger', 'label',
                                                'blocked', 'tooltip', 'fire_only_once', 'cancel_effect',
                                                'remove_effect', 'timeout_effect', 'category_available')))
        mal = [r for r in self.influence if r['category'] == 'MAL_ethnic_influence_bop_category']
        self.assertEqual(len(mal), 20)
        self.assertEqual(collections.Counter(p for r in mal for p in r['pp_rewards']),
                         {'increase_education_rate:50': 2, 'increase_service_policy:50': 1})
        for r in mal:
            self.assertEqual({r[k] for k in ('visible', 'category_visible', 'category_allowed')}, {'tag = MAL'})
            self.assertEqual(r['cash_relation'], 'strict-equal')
            self.assertTrue(D(r['balance']) and int(r['cost']) and int(r['days_re_enable']))
            self.assertFalse(r['missions'] or r['days_remove'])
        relief = next(r for r in mal if 'tax_relief' in r['container'])
        self.assertEqual((relief['amount'], relief['cost'], relief['days_re_enable']), (D('-.2'), '15', '365'))

    def test_hidden_investment_price_and_mission_chain(self):
        investments = [r for r in self.influence if r['category'] == 'FORIEGN_INVESTMENT']
        self.assertEqual(collections.Counter(r['base'] for r in investments), {20: 3, 15: 3, 10: 1, 5: 5})
        self.assertEqual(len({m for r in investments for m in r['missions']}), 120)
        for r in investments:
            self.assertTrue({'category-hidden', 'positive-state-id-test', 'global-price-target',
                             'variable-amount', 'no-cash-gate'} <= set(r['flags']))
            self.assertEqual((r['cost'], r['days_remove'], r['days_re_enable']), ('0', '5', '0'))
            self.assertEqual(r['multiplier'], 'Investment_State.development_level_increase')
            self.assertIn('10', r['slot_text'])
            self.assertEqual(len(r['building']), 1)
            self.assertEqual(len(r['duration']), 1)
            for i, slot in enumerate(r['missions'], 1):
                self.assertTrue(slot.endswith(f'_Slot_{i}'))
                self.assertIn(f'{slot}_Location = current_investment_state_scope', r['complete_effect'])
                self.assertIn(f'{slot}_Duration = {r["duration"][0]}', r['complete_effect'])
                mission = r['mission_sources'][slot]
                self.assertIn(f'days_mission_timeout = {slot}_Duration', mission)
                self.assertIn('civilian_factory_use = 5', mission)
                self.assertIn(f'var:{slot}_Location', mission)
                self.assertIn(f'type = {r["building"][0]} level = 1 instant_build = yes', mission)

    def test_event_options_alternatives_and_links(self):
        self.assertEqual(len(self.events), 20)
        by = {e['container']: e for e in self.events}
        gated = {e['container'] for e in self.events if 'alternatives-trigger-gated' in e['flags']}
        self.assertEqual(gated, {'flavor80.8', 'flavorjap.2', 'flavorjap.5', 'flavorjap.11'})
        self.assertEqual({e['container'] for e in self.events if not e['callers']},
                         {'ADR_sell_tech.0', 'sov_sell_tech.0'})
        self.assertEqual({e['container'] for e in self.events if 'followup-receipt' in e['flags']},
                         {'ADR_sell_tech.0', 'sov_sell_tech.0', 'CIA_ETH.18', 'French_Econ_Aid.1'})
        self.assertEqual(by['CD_Nhiep.5']['followup_money'], ['CD_Nhiep.6:-5'])
        self.assertEqual({e['container'] for e in self.events if e['index']},
                         {'USA80.5', 'FIN90.60', 'Initial_CuongDe.9', 'MayDay_Parade.1'})
        self.assertEqual({e['container'] for e in self.events if 'undefined-cost-text' in e['flags']},
                         {'USA80.5', 'ADR_sell_tech.0'})
        self.assertTrue(all(e['cash_relation'] == 'missing' and 'trigger' not in dict(e['header'])
                            for e in self.events))

    def test_cash_relations(self):
        self.assertEqual(census.relation([('>', '0.5', False, 'currentMoney')], D('0.5')), 'strict-equal')
        self.assertEqual(census.relation([('<', '0.5', True, 'currentMoney')], D('0.5')), 'inclusive-equal')
        self.assertEqual(census.relation([('>', '0.49', False, 'currentMoney')], D('0.5')), 'strict-near-below:0.49')
        self.assertEqual(census.relation([('>', '0.1', False, 'currentMoney')], D('0.5')), 'strict-below:0.1')
        self.assertEqual(census.relation([('>', '10', False, 'currentMoney')], D('0.5')), 'strict-above:10')
        self.assertEqual(census.relation([], D('0.5')), 'missing')

    def mutated(self, path, old, new):
        mod = census.Mod.__new__(census.Mod)
        mod.rev, mod.paths, mod._parsed = None, self.work.paths, {}
        self.assertIn(old, self.work.texts[path])
        mod.texts = {**self.work.texts, path: self.work.texts[path].replace(old, new, 1)}
        return mod

    def test_worktree_matches_approved_batch_one(self):
        self.work = census.Mod(None)
        self.assertEqual(census.compare(self.mod, self.work, census.english_file(census.ORACLE),
                                        census.english_file(None)), [])
        for path in census.BATCH_ONE_FILES:
            self.assertNotRegex(self.work.texts[path], r'\bcwic_change_money\s*=\s*yes')
        literal = [s for s in census.sites(self.work, census.census(None, self.work)) if s['posting'] == census.LITERAL]
        self.assertEqual(len(literal), 386)
        self.assertEqual(literal_count(self.work, 'add_money_with_tooltip_effect'), 282)
        self.assertEqual(literal_count(self.work, 'PRC_50s_spend_money_tt'), 2)

    def test_worktree_rgo_is_gated_and_priced_as_approved(self):
        work = census.Mod(None)
        before = {d['decision']: d for d in census.rgo(self.mod)}
        after = census.rgo(work)
        self.assertEqual(len(after), 74)
        for d in after:
            with self.subTest(d['decision']):
                self.assertEqual(d['price'], before[d['decision']]['price'])
                self.assertEqual(d['gate'], f'> {d["price_term"]}')
                self.assertIn(f'custom_cost_trigger = {{ check_variable = {{ currentMoney > {d["price_term"]} }} '
                              f'{census.rgo_reserve(d["price_term"])} }}',
                              d['source'])
                self.assertNotIn('no-cash-gate', d['flags'])
                self.assertNotIn('title-price-mismatch', d['flags'])

    def test_compare_rejects_unsafe_batch_two_a(self):
        self.work = census.Mod(None)
        east, north, sov = census.RGO_FILES[1], census.RGO_FILES[0], census.RGO_FILES[2]
        paid = 'limit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'inclusive gate': (east, 'custom_cost_trigger = { check_variable = { currentMoney > global.RGOTierOne }',
                               'custom_cost_trigger = { NOT = { check_variable = { currentMoney < global.RGOTierOne } }'),
            'gate below price': (north, 'currentMoney > global.RGOTierThree }', 'currentMoney > global.RGOTierTwo }'),
            'gate removed': (sov, 'check_variable = { currentMoney > 360 }', ''),
            'AI reserve removed': (sov, 'cwic_ai_keeps_project_reserve = yes', ''),
            'legacy charge': (sov, 'set_temp_variable = { cwic_elective_cost = 360 } cwic_try_elective_spend = yes',
                              'set_temp_variable = { money_change_temp = -360 } cwic_change_money = yes'),
            'repriced': (east, 'cwic_elective_cost = global.RGOTierOne', 'cwic_elective_cost = global.RGOTierTwo'),
            'SOV tier term': (sov, 'cwic_elective_cost = 360', 'cwic_elective_cost = global.RGOTierThree'),
            'unpaid body runs': (east, paid, 'limit = { always = yes }'),
            'reward unguarded': (east, 'limit = { check_variable = { coal_pol_belchatow_I_develop_duration > 0 } }',
                                 'limit = { always = yes }'),
            'AI weight changed': (north, 'factor = 1', 'factor = 2'),
        }
        for label, (path, old, new) in cases.items():
            with self.subTest(label):
                self.assertTrue(census.compare_rgo(self.mod, self.mutated(path, old, new)))
        loc = census.read_many(census.ORACLE, [census.RGO_LOCALISATION])[census.RGO_LOCALISATION]
        self.assertIn('(\u00a7C$240\u00a7!) Mt Lemmon', census.expected_rgo_localisation(loc))
        self.assertEqual(census.expected_rgo_localisation(loc).count('cwic_rgo_cost_'), 12)

    def test_compare_rejects_unsafe_batch_two_b(self):
        self.work = census.Mod(None)
        path = census.VIE_FILE
        text = census.render(self.work.parse(path))
        old_loc, new_loc = (census.read_many(rev, [census.VIE_LOCALISATION])[census.VIE_LOCALISATION]
                            for rev in (census.ORACLE, None))
        decisions = {name: census.render([(name, '=', body, offset)])
                     for _, _, group, _ in self.work.parse(path) if isinstance(group, list)
                     for name, _, body, offset in group if isinstance(body, list)}
        def altered(name, before, after):
            decision = decisions[name]
            self.assertIn(before, decision)
            changed = decision.replace(before, after, 1)
            self.assertNotEqual(decision, changed)
            mod = census.Mod.__new__(census.Mod)
            mod.rev, mod.paths, mod._parsed = None, self.work.paths, {}
            mod.texts = {**self.work.texts, path: text.replace(decision, changed, 1)}
            return mod

        paid = 'check_variable = { cwic_elective_paid = 1 }'
        target = 'cwic_paid_State_Industrialization_Ready'
        cases = [
            ('inclusive', 'VIE_Land_Reform_Measures', 'currentMoney > 0.2', 'currentMoney < 0.2'),
            ('stale gate', 'VIE_Land_Reform_Measures', 'currentMoney > 0.2', 'currentMoney > 0.19'),
            ('precision', 'Buy_Blackmarket_Guns', 'cwic_elective_cost = 0.5', 'cwic_elective_cost = 0.499999'),
            ('duplicate payment', 'Buy_Blackmarket_Guns', 'cwic_try_elective_spend = yes',
             'cwic_try_elective_spend = yes cwic_try_elective_spend = yes'),
            ('direct post', 'Buy_Blackmarket_Guns', 'cwic_try_elective_spend = yes',
             'cwic_change_money = yes cwic_try_elective_spend = yes'),
            ('early effect', 'Buy_Blackmarket_Guns', 'cwic_try_elective_spend = yes',
             'add_war_support = -0.02 cwic_try_elective_spend = yes'),
            ('unpaid reward', 'VIE_Cadres_To_Barracks', paid, 'always = yes'),
            ('native PP', 'VIE_Land_Reform_Measures', 'add_political_power = -20', 'add_political_power = -19'),
            ('target flag', 'State_Industrialization_Ready', f'set_state_flag = {target}',
             f'set_country_flag = {target}'),
            ('unpaid expiry', 'State_Industrialization_Ready', f'has_state_flag = {target}', 'always = yes'),
            ('unpaid cancel', 'VIE_Expand_ThienLy_Highway',
             'cancel_effect = { if = { limit = { FROM = { has_state_flag = cwic_paid_VIE_Expand_ThienLy_Highway } }',
             'cancel_effect = { if = { limit = { always = yes }'),
            ('lost receipt', 'Huu_USA_Economic_Agreement',
             'money_to_gain = 0.3', 'money_to_gain = 0.2'),
            ('changed AI', 'Huu_USA_Economic_Agreement', 'base = 26', 'base = 27'),
            ('changed target', 'State_Industrialization_Ready', 'has_state_flag = Not_Industrialized',
             'has_state_flag = Wrong_Target'),
            ('changed PP gate', 'VIE_Land_Reform_Measures', 'has_political_power > 19', 'has_political_power > 18'),
            ('changed cooldown', 'VIE_Cadres_To_Barracks', 'days_remove = 60', 'days_remove = 59'),
            ('wrong label', 'Huu_USA_Economic_Agreement', 'custom_cost_text = VIE_has_250_mil_30pp',
             'custom_cost_text = VIE_has_250_mil'),
            ('landlord cleanup', 'VIE_Landlord_Possessions', 'complete_effect = {',
             'cancel_effect = { clr_country_flag = Development_Scheme_Cooldown } complete_effect = {'),
        ]
        for label, name, before, after in cases:
            with self.subTest(label=label):
                self.assertTrue(census.compare_vie(self.mod, altered(name, before, after), self.rows,
                                                   old_loc, new_loc))
        flags = {'cwic_paid_' + d['container'] for d in self.vie if d['days_remove']}
        self.assertEqual(len(flags), 34)
        self.assertEqual(census.compare_vie_localisation(old_loc, new_loc, flags), [])
        for before, after in [
            ('VIE_has_400_mil_tooltip:', 'VIE_has_400_mil_missing:'),
            ('VIE_has_100_mil_25pp_blocked:', 'VIE_has_100_mil_25pp_missing:'),
            ('VIE_has_250_mil_30pp_blocked:', 'VIE_has_250_mil_30pp_missing:'),
            ('cwic_paid_State_Industrialization_Ready:', 'cwic_paid_State_Industrialization_missing:'),
        ]:
            with self.subTest(localisation=before):
                self.assertIn(before, new_loc)
                self.assertTrue(census.compare_vie_localisation(old_loc, new_loc.replace(before, after, 1), flags))

    def test_compare_rejects_unsafe_batch_two_c(self):
        self.work = census.Mod(None)
        path = census.JAP_FILE
        text = census.render(self.work.parse(path))
        old_loc, new_loc = (census.read_many(rev, [census.JAP_LOCALISATION])[census.JAP_LOCALISATION]
                            for rev in (census.ORACLE, None))
        loc = census.english(census.ORACLE)
        decisions = {name: census.render([(name, '=', body, offset)])
                     for _, _, group, _ in self.work.parse(path) if isinstance(group, list)
                     for name, _, body, offset in group if isinstance(body, list)}

        def altered(name, before, after):
            decision = decisions[name]
            self.assertIn(before, decision)
            mod = census.Mod.__new__(census.Mod)
            mod.rev, mod.paths, mod._parsed = None, self.work.paths, {}
            mod.texts = {**self.work.texts, path: text.replace(decision, decision.replace(before, after, 1), 1)}
            return mod

        self.assertEqual(census.compare_jap(self.mod, self.work, self.rows, old_loc, new_loc, loc), [])
        paid = 'check_variable = { cwic_elective_paid = 1 }'
        mhi = 'cwic_paid_JAP_Reintegrate_MHI_Decision'
        cases = [
            ('inclusive', 'JAP_Fertilizer_Aid', 'currentMoney > 5', 'currentMoney < 5'),
            ('old tenth gate', 'JAP_Fertilizer_Aid', 'currentMoney > 5', 'currentMoney > 0.5'),
            ('JAP-scoped gate', 'JAP_Subsidise_Chiyoda_Bank_Decision', 'currentMoney > 10', 'JAP.currentMoney > 10'),
            ('gate in available', 'JAP_Revive_Mitsui_Group_Decision', 'available = {',
             'available = { check_variable = { currentMoney > 5 }'),
            ('missing gate', 'JAP_Kurobe_Dam_Decision', 'custom_cost_trigger = { check_variable = { currentMoney > 50 } }',
             ''),
            ('repriced', 'JAP_Keihin_Industrial_Park', 'cwic_elective_cost = 100', 'cwic_elective_cost = 10'),
            ('legacy post', 'JAP_Haneda_1955_Decision', 'cwic_try_elective_spend = yes',
             'set_temp_variable = { money_change_temp = -10 } cwic_change_money = yes'),
            ('duplicate payment', 'JAP_Haneda_1955_Decision', 'cwic_try_elective_spend = yes',
             'cwic_try_elective_spend = yes cwic_try_elective_spend = yes'),
            ('reward before payment', 'JAP_Fund_IBJ_Decision', 'set_temp_variable = { cwic_elective_cost = 25 }',
             'add_timed_idea = { idea = JAP_Industrial_Funding days = 365 } '
             'set_temp_variable = { cwic_elective_cost = 25 }'),
            ('unpaid reward', 'JAP_Fund_IBJ_Decision', paid, 'always = yes'),
            ('unguarded expiry', 'JAP_Reintegrate_MHI_Decision', f'has_country_flag = {mhi}', 'always = yes'),
            ('flag not cleared', 'JAP_Reintegrate_MHI_Decision', f'clr_country_flag = {mhi}', ''),
            ('lost development', 'JAP_Import_US_Extra_Crops', 'Add_JAP_Food_Development = yes', ''),
            ('changed AI', 'JAP_Kurobe_Dam_Decision', 'ai_will_do = { factor = 1 }', 'ai_will_do = { factor = 2 }'),
            ('old cost text', 'JAP_Expand_STEM_Students', 'custom_cost_text = cwic_jap_cost_5_text',
             'custom_cost_text = decision_cost_money50'),
            ('preview line kept', 'JAP_Tokyo_Metro_Marunouchi_Decision', 'cwic_try_elective_spend = yes',
             'cwic_try_elective_spend = yes custom_effect_tooltip = JAP_5_minus_money_tt'),
        ]
        for label, name, before, after in cases:
            with self.subTest(label=label):
                self.assertTrue(census.compare_jap(self.mod, altered(name, before, after), self.rows,
                                                   old_loc, new_loc, loc))
        flags = {'cwic_paid_' + d['container']: None for d in self.jap if d['days_remove']}
        self.assertEqual(len(flags), 38)
        self.assertEqual(sum(new_loc.count(f' {flag}:') for flag in flags), 38)
        for before, after in [
            ('cwic_jap_cost_50_text_blocked: "£dollarsmall  §R50B§!"', 'cwic_jap_cost_50_text_blocked: "£dollarsmall  §R500B§!"'),
            ('cwic_jap_cost_30_text_tooltip:', 'cwic_jap_cost_30_text_missing:'),
            (f'{mhi}: "Paid: Reintegrate', f'{mhi}: "Reintegrate'),
            ('JAP_50_minus_money_tt: "§R-$50B§!"', 'JAP_50_minus_money_tt: "§R-$5B§!"'),
        ]:
            with self.subTest(localisation=before):
                self.assertIn(before, new_loc)
                self.assertTrue(census.compare_jap(self.mod, self.work, self.rows, old_loc,
                                                   new_loc.replace(before, after, 1), loc))

    def test_compare_rejects_unsafe_mal_purchases(self):
        self.work = census.Mod(None)
        path = census.MAL_FILE
        for before, after in (
                ('check_variable = { currentMoney > 0.2 }', 'check_variable = { currentMoney > 0.19 }'),
                ('limit = { has_political_power > 29 }', 'limit = { always = yes }'),
                ('cwic_elective_cost = 3 }', 'cwic_elective_cost = 30 }'),
                ('cwic_elective_paid = 1', 'cwic_elective_paid = 0'),
                ('add_political_power = -30', 'add_political_power = -60'),
                ('cwic_mal_cost_3_30_text', 'cwic_mal_cost_2_20_text'),
                ('increase_service_policy = yes', 'increase_service_policy = no')):
            with self.subTest(before):
                altered = self.mutated(path, before, after)
                self.assertTrue(census.compare_mal(self.mod, altered, self.rows))
        loc = census.read_many(None, [census.MAL_LOCALISATION])[census.MAL_LOCALISATION]
        for before in ('§R200M§!', 'cwic_mal_cost_3_30_text_tooltip', '§Y100§!'):
            with self.subTest(before):
                self.assertTrue(census.compare_mal(self.mod, self.work, self.rows, new_loc=loc.replace(before, '', 1)))

    def test_compare_rejects_unsafe_event_options(self):
        self.work = census.Mod(None)
        vie, fin, cia = 'events/VIE_Events.txt', 'events/FIN_1990s.txt', 'events/USA_1980s_CIA.txt'
        usa, wgr = 'events/America_1980s_Events.txt', 'events/WGR_Events.txt'
        paid = 'limit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'missing trigger': (wgr, 'trigger = { check_variable = { currentMoney > 30 } }', ''),
            'inclusive gate': (fin, 'check_variable = { currentMoney > 2 }',
                               'NOT = { check_variable = { currentMoney < 2 } }'),
            'repriced': (cia, 'cwic_elective_cost = 50 }', 'cwic_elective_cost = 5 }'),
            'missing guard': (wgr, 'cwic_try_elective_spend = yes', ''),
            'double debit': (wgr, 'cwic_try_elective_spend = yes', 'cwic_try_elective_spend = yes cwic_try_elective_spend = yes'),
            'legacy debit kept': (wgr, 'cwic_try_elective_spend = yes',
                                  'set_temp_variable = { money_to_gain = -30 } add_money_with_tooltip_effect = yes'),
            'reward outside paid branch': (wgr, f'hidden_effect = {{\n\t\t\tif = {{\n\t\t\t\t{paid}\n\t\t\t\tadd_ideas',
                                           f'add_ideas = WGR_German_Expedition_Observers hidden_effect = {{\n\t\t\tif = {{\n\t\t\t\t{paid}\n\t\t\t\tadd_ideas'),
            'follow-up when unpaid': (cia, f'{paid}\n\t\t\t\tETH', 'always = yes }\n\t\t\t\tETH'),
            'wrong unpaid body': (usa, 'else = {\n\t\t\t\tadd_to_variable', 'else = {\n\t\t\t\tadd_stability = 0.05 add_to_variable'),
            'unpaid does nothing': (vie, 'else = {\n\t\t\t\tadd_political_power = 5', 'else = {\n\t\t\t\tadd_political_power = 0'),
            'flavour migrated': ('events/CWIC_Japan_Flavor.txt', 'set_temp_variable = { money_change_temp = -1.5 }',
                                 'set_temp_variable = { cwic_elective_cost = 1.5 }'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare(self.mod, self.mutated(path, before, after)))
        owner = 'localisation/english/WGR_events_l_english.yml'
        owners = [o for o in census.expected_event_files(self.mod, self.rows)[1] if 'CWIC_1990s' not in o]
        loc = census.read_many(None, owners)
        altered = {**loc, owner: loc[owner].replace('Costs §Y30B§!', 'Costs §Y3B§!')}
        self.assertTrue(census.compare_events(self.mod, self.work, self.rows, new_loc=altered))
        self.assertEqual(census.compare_events(self.mod, self.work, self.rows), [])

    def test_compare_rejects_unsafe_country_decisions(self):
        self.work = census.Mod(None)
        beijing, fre, ino = 'common/decisions/Beijing_pact_decisions.txt', 'common/decisions/FRE.txt', 'common/decisions/Indonesia.txt'
        kmt, prc, sov = 'common/decisions/KMT_China_decisions.txt', 'common/decisions/PRC_50s.txt', 'common/decisions/SOV.txt'
        wgr, vin, c80 = 'common/decisions/WGR.txt', 'common/decisions/VIN.txt', 'common/decisions/CWIC_1980_recovery.txt'
        cases = {
            'inclusive gate': (beijing, 'check_variable = { currentMoney > 200 }',
                               'NOT = { check_variable = { currentMoney < 200 } }'),
            'repriced': (ino, 'cwic_elective_cost = 0.15 }', 'cwic_elective_cost = 15 }'),
            'stale label price kept': (ino, 'check_variable = { currentMoney > 0.1 }', 'check_variable = { currentMoney > 10 }'),
            'double debit': (c80, 'cwic_try_elective_spend = yes', 'cwic_try_elective_spend = yes\n\t\t\t\tcwic_try_elective_spend = yes'),
            'legacy debit': (sov, 'set_temp_variable = { cwic_elective_cost = 0.3 }\r\n\t\t\t\tcwic_try_elective_spend = yes',
                             'set_temp_variable = { money_change_temp = -0.3 } cwic_change_money = yes'),
            'reward before payment': (c80, 'add_political_power = -20\r\n\t\t\t\t\tset_country_flag = cwic80_district_grants',
                                      'add_political_power = -20'),
            'netted grant': (c80, 'add_political_power = -20\r\n\t\t\t\t\tset_country_flag = cwic80_district_grants add_political_power = 15',
                             'add_political_power = -5\r\n\t\t\t\t\tset_country_flag = cwic80_district_grants'),
            'shadowed PP introduced': (ino, 'set_country_flag = cwic_paid_Indonesia_1',
                                       'set_country_flag = cwic_paid_Indonesia_1\n\t\t\t\tadd_political_power = -150'),
            'settlement charged': (fre, 'add_stability = -0.01', 'add_political_power = -15\r\n\t\t\t\t\tadd_stability = -0.01'),
            'free expiry': (kmt, 'limit = { has_country_flag = cwic_paid_buy_american_rifles1 }', 'limit = { always = yes }'),
            'uncleared proof': (kmt, 'clr_country_flag = cwic_paid_buy_american_trucks1', ''),
            'shared proof': (wgr, 'limit = { has_country_flag = cwic_paid_Reconstruction_of_Kiel }',
                             'limit = { has_country_flag = WGR_City_Currently_Being_Rebuilt }'),
            'wrong state proof': (vin, 'FROM = { set_state_flag = cwic_paid_VIN_Deforestation }',
                                  'set_country_flag = cwic_paid_VIN_Deforestation'),
            'cancel keeps proof': (ino, 'cancel_effect = {\n        \tclr_country_flag = cwic_paid_Indonesia_3\n        }', ''),
            'truncated variable PP': (prc, 'value = PRC_50s_socialist_transformation_mao_cost multiply = -1',
                                      'value = 3 multiply = -1'),
            'unpaid burden kept': (kmt, 'add_dynamic_modifier = { modifier = CHI_Subsidize_Urban_State_Enterprises_modifier }', ''),
            'armor delivered before payment': (wgr, 'cwic_try_elective_spend = yes\r\n\t\t\t\t\tif = {\r\n\t\t\t\t\t\tlimit = { check_variable = { cwic_elective_paid = 1 } }\r\n\t\t\t\t\t\tadd_political_power = -150',
                                               'add_political_power = -150\r\n\t\t\t\t\tcwic_try_elective_spend = yes\r\n\t\t\t\t\tif = {\r\n\t\t\t\t\t\tlimit = { always = yes }'),
            'unrevalidated target': (fre, 'limit = { has_completed_focus = FRE_ECO_River_Dikes FROM = { is_owned_by = ROOT } }',
                                     'limit = { has_completed_focus = FRE_ECO_River_Dikes }'),
            'shared cost key': (sov, 'custom_cost_text = cwic_sov_cost_10B_text', 'custom_cost_text = decision_cost_money10'),
        }
        for label, (path, before, after) in cases.items():
            with self.subTest(label):
                text = self.work.texts[path]
                before, after = (before.replace('\r\n', '\n'), after.replace('\r\n', '\n'))
                self.assertIn(before, text)
                self.assertTrue(census.compare_countries(self.mod, self.mutated(path, before, after), self.rows))
        owners = sorted({owner for _, owner in census.COUNTRY_OWNERS.values()})
        loc = census.read_many(None, owners)
        for owner, before in (('localisation/english/INO_decisions_l_english.yml', ' cwic_ino_cost_150M_text_tooltip:'),
                              ('localisation/english/PRC_decisions_l_english.yml', '[?PRC_50s_socialist_transformation_mao_cost|2]'),
                              ('localisation/english/CWIC_1990s_l_english.yml', 'Depression severity falls by §G12§!'),
                              ('localisation/english/VIN_misc_l_english.yml', '§R500M§!')):
            with self.subTest(before):
                self.assertIn(before, loc[owner])
                altered = {**loc, owner: loc[owner].replace(before, ' x', 1)}
                self.assertTrue(census.compare_countries(self.mod, self.work, self.rows, new_loc=altered))
        self.assertEqual(census.compare_countries(self.mod, self.work, self.rows), [])

    def test_compare_rejects_unsafe_obligations(self):
        self.work = census.Mod(None)
        cam, us = census.CAM_FILE, census.US_HOUSE
        flag = census.CAM_FLAG
        cases = {
            'CAM repriced': (cam, 'cwic_elective_cost = 0.5', 'cwic_elective_cost = 0.4'),
            'CAM inclusive gate': (cam, 'currentMoney > 0.5', 'currentMoney > 0.49'),
            'CAM free order': (cam, 'cwic_try_elective_spend = yes', ''),
            'CAM double debit': (cam, 'cwic_try_elective_spend = yes',
                                 'cwic_try_elective_spend = yes cwic_try_elective_spend = yes'),
            'CAM legacy expiry debit': (cam, f'clr_country_flag = {flag}',
                                        f'clr_country_flag = {flag} set_temp_variable = {{ money_change_temp = -0.5 }} '
                                        'cwic_change_money = yes'),
            'CAM flag when unpaid': (cam, 'limit = { check_variable = { cwic_elective_paid = 1 } }', 'limit = { always = yes }'),
            'CAM unpaid delivery': (cam, f'limit = {{ has_country_flag = {flag} }}', 'limit = { always = yes }'),
            'CAM flag not consumed': (cam, f'clr_country_flag = {flag}', ''),
            'CAM eligibility not rechecked': (cam, 'has_completed_focus = CAM_Expand_Indigenous_Units\n\t\t\t\t\tNOT', 'NOT'),
            'CAM counter dropped': (cam, 'value = 1', 'value = 0'),
            'CAM AI weight': (cam, 'days_remove = 30', 'days_remove = 30 ai_will_do = { factor = 1 }'),
            'CAM shared key': (cam, 'custom_cost_text = cwic_cam_cost_500M_text', 'custom_cost_text = VIN_has_500_mil'),
            'US preview executes': (us, 'effect_tooltip = {\n\t\t\t\tadd_ideas = usa_food_for_peace',
                                    'hidden_effect = {\n\t\t\t\tadd_ideas = usa_food_for_peace'),
            'US preview repriced': (us, 'add_ideas = usa_food_for_peace\n\t\t\t\tset_temp_variable = { money_change_temp = -1.5 }',
                                    'add_ideas = usa_food_for_peace\n\t\t\t\tset_temp_variable = { money_change_temp = -1 }'),
            'US repriced': (us, 'money_change_temp = -2.5 }', 'money_change_temp = -2 }'),
            'US funded passage': (us, 'limit = { check_variable = { usa_last_bill_result = 1 } }\n\t\t\t\t\tcountry_event = { id = us_congress.100 }\n\t\t\t\t\tadd_ideas = usa_disaster_relief',
                                  'limit = { check_variable = { usa_last_bill_result = 1 } check_variable = { currentMoney > 1.5 } }\n\t\t\t\t\tcountry_event = { id = us_congress.100 }\n\t\t\t\t\tadd_ideas = usa_disaster_relief'),
            'US failed vote charged': (us, 'country_event = { id = parliament.1 }\n\t\t\t\t}\n\t\t\t\tUSA_finish_congress_vote = yes\n\t\t\t}\n\t\t}\n\t}\n\tEndangered_Species_Act',
                                       'country_event = { id = parliament.1 } set_temp_variable = { money_change_temp = -1.5 } cwic_change_money = yes\n\t\t\t\t}\n\t\t\t\tUSA_finish_congress_vote = yes\n\t\t\t}\n\t\t}\n\t}\n\tEndangered_Species_Act'),
            'US threshold changed': (us, 'usa_vote_house_required = 218', 'usa_vote_house_required = 217'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare(self.mod, self.mutated(path, before, after)))
        paths = [census.CAM_LOCALISATION, census.USA_LOCALISATION]
        loc = census.read_many(None, paths)
        for name, (path, before, after) in {
                'CAM 00M badge': (census.CAM_LOCALISATION, '§Y500M§!"', '§500M"'),
                'CAM delivery text': (census.CAM_LOCALISATION, 'after 30 days', 'at once'),
                'US passage text': (census.USA_LOCALISATION, '-2.5 billion if passed; any shortfall is borrowed.',
                                    '-2.5 billion.')}.items():
            with self.subTest(name):
                self.assertIn(before, loc[path])
                altered = {**loc, path: loc[path].replace(before, after, 1)}
                self.assertTrue(census.compare_obligations(self.mod, self.work, self.rows, new_loc=altered))
        self.assertEqual(census.compare_obligations(self.mod, self.work, self.rows), [])

    def test_batch_seven_oracle_rows(self):
        sect = [r for r in self.rows if r['batch'].startswith('7')]
        self.assertEqual(len(sect), 17)
        vie = sorted((r['line'], -r['amount']) for r in sect if r['file'] == census.SECT_EFFECTS)
        self.assertEqual([price for _, price in vie],
                         [census.SECT_PAID[row][1] for row in (102, 202, 203, 602, 603, 614, 303, 402, 403, 502, 503,
                                                               114, 214, 314, 414, 514)])
        fra = [r for r in sect if (r['file'], r['container']) == census.FRA_SITE]
        self.assertEqual([(r['posting'], r['amount']) for r in fra], [(census.LITERAL, -100)])
        receipts = [r for r in self.rows if r['file'] == census.SECT_EFFECTS and r['direction'] != 'debit']
        self.assertEqual([r['amount'] for r in receipts], [5, 5, 5, 6, 6, 5, 5])

    def test_worktree_batch_seven(self):
        self.work = census.Mod(None)
        work_rows = census.census(None, self.work)
        self.assertEqual(census.compare_sects(self.mod, self.work, self.rows, work_rows), [])
        sect = [r for r in work_rows if r['batch'].startswith('7')]
        self.assertEqual([(r['file'], r['container']) for r in sect], [census.FRA_SITE])
        effects = self.work.texts[census.SECT_EFFECTS]
        self.assertNotRegex(effects, r'money_to_gain = -\d')
        self.assertEqual(effects.count('cwic_try_elective_spend = yes'),
                         self.mod.texts[census.SECT_EFFECTS].count('cwic_try_elective_spend = yes') + 1)
        self.assertNotIn('Money_Requirement_NOT_MET', self.work.texts[census.SECT_TRIGGERS])
        self.assertIn('set_country_flag = Five_Money_Requirement_NOT_MET', effects)

    def test_compare_rejects_unsafe_batch_seven(self):
        self.work = census.Mod(None)
        work_rows = census.census(None, self.work)
        e, t, g = census.SECT_EFFECTS, census.SECT_TRIGGERS, census.SECT_GUI
        click = 'limit = { vietnam_sect_paid_decision_eligible = yes }\n\t\tcwic_try_elective_spend = yes'
        paid = 'cwic_try_elective_spend = yes\n\t\tif = {\n\t\t\tlimit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'free purchase': (e, click, 'limit = { vietnam_sect_paid_decision_eligible = yes }'),
            'unpaid delivery': (e, paid, 'cwic_try_elective_spend = yes\n\t\tif = {\n\t\t\tlimit = { always = yes }'),
            'double posting': (e, click, click + '\n\t\tcwic_try_elective_spend = yes'),
            'legacy debit kept': (e, '\t\tset_temp_variable = { cao_dai_loyalty_change = -20 }',
                                  '\t\tset_temp_variable = { money_to_gain = -7 }\n\t\tadd_money_with_tooltip_effect = yes\n'
                                  '\t\tset_temp_variable = { cao_dai_loyalty_change = -20 }'),
            'preview executes': (e, 'effect_tooltip = { vietnam_faction_ui_decision_click = yes }',
                                 'vietnam_faction_ui_decision_click = yes'),
            'premature cooldown': (g, '\t\t\t\t\tvietnam_sect_paid_decision_click = yes',
                                   '\t\t\t\t\tset_country_flag = Recent_VIE_Sect_Decision\n'
                                   '\t\t\t\t\tvietnam_sect_paid_decision_click = yes'),
            'receipt changed': (e, 'set_temp_variable = { money_to_gain = 5 }', 'set_temp_variable = { money_to_gain = 6 }'),
            'nonpaid row changed': (e, 'add_political_power = -45', 'add_political_power = -44'),
            'inclusive cash': (t, '\tcwic_can_afford_elective = yes\n',
                               '\tNOT = { check_variable = { currentMoney < cwic_elective_cost } }\n'),
            'strict PP': (t, 'NOT = { has_political_power < 45 }', 'has_political_power > 45'),
            'repriced 203/603': (t, 'set_temp_variable = { cwic_elective_cost = 7 }',
                                 'set_temp_variable = { cwic_elective_cost = 10 }'),
            'stale cooldown accepted': (t, 'vietnam_sect_paid_row = yes\n\tNOT = { has_country_flag = Recent_VIE_Sect_Decision }',
                                        'vietnam_sect_paid_row = yes'),
            'unbounded index': (t, 'check_variable = { i < vietnam_factionalism_decisions_list^num }', ''),
            'wrong warlord alias': (t, 'check_variable = { FACTION_OVERVIEW_DISPLAY = 13 }',
                                    'check_variable = { FACTION_OVERVIEW_DISPLAY = 12 }'),
            'AI exception lost': (t, '\t\tis_ai = yes\n\t\tcheck_variable = { show_vie_sect_gui = 1 }',
                                  '\t\tcheck_variable = { show_vie_sect_gui = 1 }'),
            'money flag kept': (t, 'NOT = { has_country_flag = Decision_203_Completed }',
                                'NOT = { has_country_flag = Decision_203_Completed }\n\t\t\t'
                                'NOT = { has_country_flag = Ten_Money_Requirement_NOT_MET }'),
            'paid row unchecked': (t, '\t\tcheck_variable = { vietnam_factionalism_decisions_list^i = 102 }\n', ''),
            'enabled bypass': (g, 'limit = { vietnam_sect_paid_row = yes }\n\t\t\t\t\tvietnam_sect_paid_decision_eligible = yes',
                               'limit = { vietnam_sect_paid_row = yes }\n\t\t\t\t\tvietnam_sect_pseudo_decision_enabled = yes'),
            'AI zero dropped': (g, 'NOT = { vietnam_sect_paid_decision_eligible = yes }', ''),
            'AI interval changed': (g, 'ai_test_interval = 15', 'ai_test_interval = 16'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare_sects(self.mod, self.mutated(path, before, after), self.rows, work_rows))
        fra = census.FRA_SITE[0]
        migrated = self.mutated(fra, 'set_temp_variable = { money_change_temp = -100 } cwic_change_money = yes',
                                'set_temp_variable = { cwic_elective_cost = 100 } cwic_try_elective_spend = yes')
        self.assertTrue(census.compare_sects(self.mod, migrated, self.rows, census.census(None, migrated)))
        loc = census.read_many(None, [census.VIE_LOCALISATION])[census.VIE_LOCALISATION]
        for name, (before, after) in {
                '203 inclusive text': ('Has more than $§G7B§!\\nHas §RNot§! §Y\\"Subsidized the Cao-Dai',
                                       'Has at least $§G7B§!\\nHas §RNot§! §Y\\"Subsidized the Cao-Dai'),
                '603 old threshold': ('Has more than $§G7B§!\\nHas §RNot§! §Y\\"Subsidized the Black',
                                      'Has more than $§G10B§!\\nHas §RNot§! §Y\\"Subsidized the Black'),
                '102 cash missing': ('Has more than $§G5B§!\\nHas §RNot§! §Y\\"Permitted the Binh', 'Has §RNot§! §Y\\"Permitted the Binh'),
                '614 strict PP': ('§Y25 Political Power§!\\nHas more than $§G2B§!\\nHas §RNot§! §CCourted§! the §YLien',
                                  '§Y26 Political Power§!\\nHas more than $§G2B§!\\nHas §RNot§! §CCourted§! the §YLien')}.items():
            with self.subTest(name):
                self.assertIn(before, loc)
                altered = loc.replace(before, after, 1)
                self.assertTrue(census.compare_sects(self.mod, self.work, self.rows, work_rows, new_loc=altered))
                self.assertTrue(census.compare_vie(self.mod, self.work, self.rows, new_loc=altered))

    def test_batch_five_oracle_rows(self):
        rows = [r for r in self.rows if r['batch'].startswith('5')]
        self.assertEqual(len(rows), 30)
        prices = census.event_option_price(self.rows)
        self.assertEqual({n: prices[n] for names, _, _ in census.EVENT_PURCHASES_5.values() for n in names},
                         {'KMT_50s_Mainland.25.a': 190, 'KMT_50s_Mainland.25.b': 300, 'sov_jvs.5.a': 45,
                          'sov_jvs.5.c': 10, 'Ollenhauer57.4.b': 5})
        free = {r['option']: r['amount'] for r in self.rows if r['container'] in census.EVENT_PURCHASES_5
                and r['direction'] != 'debit'}
        self.assertEqual(free, {'KMT_50s_Mainland.25.c': 50, 'sov_jvs.5.b': 5, 'Ollenhauer57.4.a': 10})
        kept = [r for r in rows if r['container'] not in census.EVENT_PURCHASES_5]
        self.assertEqual(len(kept), 25)

    def test_compare_rejects_unsafe_batch_five(self):
        self.work = census.Mod(None)
        kmt, sov, wgr = 'events/KMT_China_Events.txt', 'events/SOV_Stalin.txt', 'events/WGR_Events.txt'
        cases = {
            'missing trigger': (sov, 'trigger = { check_variable = { currentMoney > 45 } }', ''),
            'inclusive gate': (kmt, 'check_variable = { currentMoney > 300 }',
                               'NOT = { check_variable = { currentMoney < 300 } }'),
            'repriced': (wgr, 'cwic_elective_cost = 5 }', 'cwic_elective_cost = 0.5 }'),
            'missing guard': (sov, 'set_temp_variable = { cwic_elective_cost = 10 }', ''),
            'legacy debit kept': (sov, 'set_temp_variable = { cwic_elective_cost = 10 }',
                                  'set_temp_variable = { money_to_gain = -10 } add_money_with_tooltip_effect = yes '
                                  'set_temp_variable = { cwic_elective_cost = 10 }'),
            'unpaid loses the grant': (kmt, 'set_temp_variable = { money_to_gain = 50 }',
                                       'set_temp_variable = { money_to_gain = 0 }'),
            'unpaid keeps Dalian': (sov, 'news_event = sov_jvs.6', 'set_country_flag = SOV_Dalian_Administered'),
            'undefined key restored': ('events/America_1980s_Events.txt', 'aam_long_range_3 = 1',
                                       'aam_long_range_3 = 1 } custom_effect_tooltip = minus_50_bil_tt set_technology = {'),
            'obligation migrated': (wgr, 'set_temp_variable = { money_to_gain = -30 }',
                                    'set_temp_variable = { money_to_gain = -3 }'),
            'flavour gated': ('events/CWIC_Japan_Flavor.txt', 'trigger = { original_tag = JAP }',
                              'trigger = { original_tag = JAP check_variable = { currentMoney > 1 } }'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare(self.mod, self.mutated(path, before, after)))
        owners = [o for o in census.expected_event_files(self.mod, self.rows)[1] if 'CWIC_1990s' not in o]
        loc = census.read_many(None, owners)
        usa, sov_loc = 'localisation/english/USA_events_l_english.yml', 'localisation/english/SOV_events_l_english.yml'
        for name, (owner, before, after) in {
                'Syria label kept': (usa, 'at 3 Billion', 'at 3 Million'),
                'cost line repriced': (sov_loc, 'Costs §Y45B§!', 'Costs §Y4.5B§!'),
                'cost line missing': (sov_loc, ' sov_jvs.5.c_cost_tt', ' sov_jvs.5.c_cost'),
        }.items():
            with self.subTest(name):
                self.assertIn(before, loc[owner])
                altered = {**loc, owner: loc[owner].replace(before, after, 1)}
                self.assertTrue(census.compare_events(self.mod, self.work, self.rows, new_loc=altered))

    def test_batch_four_oracle_rows(self):
        focus = [r for r in self.rows if r['batch'].startswith('4')]
        self.assertEqual(len(focus), 245)
        starts = {r['container']: -r['amount'] for r in focus if r['block'] == 'select_effect'}
        self.assertEqual(len(starts), 23)
        for name, (path, price, _) in census.FOCUS_PAID.items():
            self.assertEqual(starts[name], price, name)
        held = set(starts) - set(census.FOCUS_PAID)
        self.assertEqual(len(held), census.FOCUS_HELD_STARTS)
        self.assertTrue(all(h.startswith('EGY_') for h in held))
        bypass = [r for r in focus if r['block'] == 'bypass_effect']
        self.assertEqual(sorted(-r['amount'] for r in bypass), [10, 25])

    def test_worktree_batch_four(self):
        import trade_finance_census as trade
        self.work = census.Mod(None)
        self.assertEqual(trade.strip_mod(self.work), [])
        work_rows = census.census(None, self.work)
        self.assertEqual(census.compare_focuses(self.mod, self.work, self.rows, work_rows), [])
        self.assertEqual(len([r for r in work_rows if r['batch'].startswith('4')]), 228)
        literal = [s for s in census.sites(self.work, work_rows) if s['posting'] == census.LITERAL]
        self.assertEqual(len(literal), 386)
        self.assertEqual(literal_count(self.work, 'add_money_with_tooltip_effect'), 282)
        self.assertEqual(literal_count(self.work, 'PRC_50s_spend_money_tt'), 2)
        for name, (path, price, _) in census.FOCUS_PAID.items():
            body = dict(census.focus_definitions(self.work.parse(path)))[name][2]
            self.assertIsNone(census.first(body, 'continue_if_invalid'), name)
            self.assertIsNone(census.first(body, 'cancel_if_invalid'), name)
            self.assertEqual(census.render(body).count('cwic_try_elective_spend = yes'), 1, name)

    def test_compare_rejects_unsafe_batch_four(self):
        self.work = census.Mod(None)
        work_rows = census.census(None, self.work)
        pdg, swe, mla = census.FOCUS_FILE_PDG, census.FOCUS_FILE_SWE, census.FOCUS_FILE_MLA
        sau = 'common/national_focus/Saudi_60s.txt'
        hotels = 'cwic_focus_paid_PDG_Construct_Hotels_in_Amaliado'
        cases = {
            'missing payment': (swe, 'set_temp_variable = { cwic_elective_cost = 25 }\n\t\t\t\tcwic_try_elective_spend = yes',
                                'set_temp_variable = { cwic_elective_cost = 25 }'),
            'duplicate payment': (swe, 'cwic_try_elective_spend = yes', 'cwic_try_elective_spend = yes\n\t\t\t\tcwic_try_elective_spend = yes'),
            'legacy debit kept': (sau, 'set_temp_variable = { cwic_elective_cost = 50 }',
                                  'set_temp_variable = { money_change_temp = -50 } cwic_change_money = yes\n\t\t\t\t'
                                  'set_temp_variable = { cwic_elective_cost = 50 }'),
            'exact cash accepted': (mla, 'check_variable = { currentMoney > 25 }', 'NOT = { check_variable = { currentMoney < 25 } }'),
            'repriced start': (pdg, 'set_temp_variable = { cwic_elective_cost = 200 }', 'set_temp_variable = { cwic_elective_cost = 50 }'),
            'premature reward': (mla, 'set_country_flag = cwic_focus_paid_MLA_The_Burmese_Civil_War\n',
                                 'set_country_flag = cwic_focus_paid_MLA_The_Burmese_Civil_War\n\t\t\t\tadd_political_power = 25\n'),
            'unpaid flag': (mla, 'limit = { check_variable = { cwic_elective_paid = 1 } }\n\t\t\t\tset_country_flag = '
                                 'cwic_focus_paid_MLA_The_Burmese_Civil_War',
                            'limit = { always = yes }\n\t\t\t\tset_country_flag = cwic_focus_paid_MLA_The_Burmese_Civil_War'),
            'dropped completion block': (pdg, '\t\t\tcustom_effect_tooltip = Red_Tourism_Huge_TT\n\t\t\t186 = {\n'
                                              '\t\t\t\tset_temp_variable = { tourism_infrastructure_change = global.TIHistoricalSiteReligious }\n'
                                              '\t\t\t\tcwic_add_tourism_infrastructure = yes\n\t\t\t}\n',
                                         '\t\t\tcustom_effect_tooltip = Red_Tourism_Huge_TT\n'),
            'flag never consumed': (pdg, f'\t\t\tclr_country_flag = {hotels}\n', ''),
            'flag consumed in first block': (pdg, '\t\t\t\t\tinstant_build = yes\n\t\t\t\t}\n\t\t\t}\n\t\t}\n\t\tcompletion_reward = {\n'
                                                  '\t\t\tcustom_effect_tooltip = Red_Tourism_Huge_TT\n\t\t\t186',
                                             '\t\t\t\t\tinstant_build = yes\n\t\t\t\t}\n\t\t\t}\n\t\t\tclr_country_flag = '
                                             f'{hotels}\n\t\t}}\n\t\tcompletion_reward = {{\n'
                                             '\t\t\tcustom_effect_tooltip = Red_Tourism_Huge_TT\n\t\t\t186'),
            'lost target existence': (mla, '\t\tcountry_exists = NLF\n\t\tcustom_trigger_tooltip', '\t\tcustom_trigger_tooltip'),
            'lost PAK stance': (census.FOCUS_FILE_PAK, 'has_country_flag = Hardline_Afghanistan_Stance', 'always = no'),
            'lost exclusion': (swe, 'mutually_exclusive = {\n\t\t\tfocus = SWE_Join_NATO_for_American_Nukes\n\t\t}\n', ''),
            'retry recharges': (swe, 'limit = { NOT = { has_country_flag = cwic_focus_paid_SWE_Seek_Norwegian_Heavy_Water } }',
                                'limit = { always = yes }'),
            'paid order blocked by cash': (swe, '\t\t\t\t\thas_country_flag = cwic_focus_paid_SWE_Accomdate_the_S_Program\n', ''),
            'refusal lock dropped': (sau, 'AND = { NOT = { has_country_flag = cwic_focus_refused_SAU_expansion_of_the_great_mosque_of_mecca } '
                                          'check_variable = { currentMoney > 50 } }', 'check_variable = { currentMoney > 50 }'),
            'continuation kept': (swe, '\t\tselect_effect = {', '\t\tcontinue_if_invalid = yes\n\t\tselect_effect = {'),
            'obligation changed': ('common/national_focus/MOR_1950s.txt', 'money_change_temp = -250', 'money_change_temp = -25'),
            'obligation tip kept': ('common/national_focus/MLA_60s.txt', 'country_event = MLA.35\n',
                                    'country_event = MLA.35\n\t\t\tcustom_effect_tooltip = sov_minus_100_bil_tooltip\n'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare_focuses(self.mod, self.mutated(path, before, after), self.rows, work_rows))
        held = self.mutated('common/national_focus/Need Finished/EGY_1950s_1953_Elections.txt',
                            'set_temp_variable = { money_to_gain = -10 }', 'set_temp_variable = { money_to_gain = -9 }')
        self.assertTrue(census.compare(self.mod, held))
        paths = sorted(set(census.FOCUS_LOC.values()) | {p for p, *_ in census.FOCUS_TEXT_FIXES})
        loc = census.raw_texts(None, paths)
        pdg_loc, fin = census.FOCUS_LOC['PDG'], census.FOCUS_TEXT_FIXES[0][0]
        for name, (path, before, after) in {
                'inclusive text': (pdg_loc, 'Has more than $§G200B§!', 'Has at least $§G200B§!'),
                'wrong price': (pdg_loc, 'Has more than $§G200B§!', 'Has more than $§G50B§!'),
                'Disabled rule dropped': (census.FOCUS_LOC['SWE'], ' With the Economy Simulation rule Disabled, the cash '
                                          'test still applies but nothing is spent."', '"'),
                'hidden charge unexposed': (fin, 'Completing this focus costs $§R5B§!', 'Completing this focus costs'),
                'non-ASCII': (census.FOCUS_LOC['KMT'], 'never on credit', 'never on crédit'),
                'double BOM': (census.FOCUS_LOC['MLA'], '\ufeff', '\ufeff\ufeff'),
                'mixed endings': (pdg_loc, 'PDG_focus_start_cost_50_tt:0', 'PDG_focus_start_cost_50_tt:0\n x:0 ""\r\n'
                                  ' PDG_focus_start_cost_50_tt:0')}.items():
            with self.subTest(name):
                self.assertIn(before, loc[path])
                altered = {**loc, path: loc[path].replace(before, after, 1)}
                self.assertTrue(census.compare_focuses(self.mod, self.work, self.rows, work_rows, new_loc=altered))

    def test_compare_rejects_unfunded_or_unbalanced_transfers(self):
        import trade_finance_census as trade
        self.work = census.Mod(None)
        self.assertEqual(trade.strip_mod(self.work), [])
        paired = [r for r in self.rows if r['batch'] == 'separate transfers']
        self.assertEqual(len(paired), 56)
        self.assertEqual(census.compare_transfers(self.mod, self.work, paired), [])
        for path, before, after in (
            (census.LEAGUE_VOTE, 'cwic_split_left = 500', 'cwic_split_left = 501'),
            (census.LEAGUE_VOTE, 'cwic_split_share = cwic_split_count', 'cwic_split_share = UNS.member_count'),
            ('events/Arab_League.txt', 'cwic_split_count = 0 }', 'cwic_split_count = 1 }'),
            ('events/Arab_League.txt', 'currentMoney > 1000', 'currentMoney > 999'),
            ('events/Sweden_Events.txt', 'country_exists = SWE', 'always = yes'),
            ('common/national_focus/WGR_Franke_57.txt', 'money_to_gain = -3 }', 'money_to_gain = -2 }'),
            ('events/TIB_SIK_MEN_Events.txt', 'money_change_temp = -10 }', 'money_change_temp = 10 }'),
        ):
            with self.subTest(path=path, before=before):
                altered = self.mutated(path, before, after)
                self.assertTrue(census.compare_transfers(self.mod, altered, paired))
        for path, before, after, compare in (
            (census.SOV_AID, 'cwic_elective_cost = 0.300', 'cwic_elective_cost = 0.150', census.compare_countries),
            (census.SOV_AID, 'has_political_power < 10', 'has_political_power < 9', census.compare_countries),
            ('events/VIE_Events.txt', 'has_political_power < 75', 'has_political_power < 25', census.compare_events),
            ('events/VIE_Events.txt', 'CCC_VIE_Unification_Low', 'CCC_VIE_Unification_High', census.compare_events),
        ):
            with self.subTest(path=path, before=before):
                self.assertTrue(compare(self.mod, self.mutated(path, before, after), self.rows))
        path = 'common/national_focus/Saudi_60s.txt'
        altered = self.mutated(path, 'country_exists = KUW', 'always = yes')
        self.assertTrue(census.compare_focuses(self.mod, altered, self.rows, census.census(None, altered)))

    def test_credit_caller_classes(self):
        callers = list(census.loans.callers(self.mod, census.walk, census.render))
        self.assertEqual(collections.Counter(role for _, _, name, role, _ in callers if name == 'cwic_take_loan'),
                         {'standard payout': 18, 'standard book only': 30, 'bilateral payout': 28,
                          'conditional book only': 1})
        self.assertEqual(collections.Counter(role for _, _, name, role, _ in callers if name == 'cwic_forgive_debt'),
                         {'cashless relief': 6, 'sponsored': 1})

    def test_reject_unsafe_credit_and_intervention(self):
        import trade_finance_census as trade
        loans = census.loans
        work = census.Mod(None)
        self.assertEqual(trade.strip_mod(work), [])
        self.assertEqual(loans.compare(self.mod, work, census.read_many), [])
        effects = 'common/scripted_effects/'
        for path, before, after in (
            (loans.TAB, 'money_change_temp = cwic_quote_amount', 'money_change_temp = purchase_amount'),
            (loans.TAB, 'debtOwnerArray = cwic_quote_owner', 'debtOwnerArray = event_target:this_loan_country'),
            (loans.TAB, 'cwic_quote_limit = available_liquidity', 'cwic_quote_limit = CurrentIMFMaxBorrowable'),
            (loans.TAB, 'limit = { cwic_loan_can_draw = yes }', 'limit = { always = yes }'),
            (loans.TAB, 'limit = { cwic_loan_can_payoff = yes }', 'limit = { always = yes }'),
            ('common/scripted_triggers/IC_Economic_System_Triggers.txt',
             'debtPaymentArray^i = cwic_listed_instalment^i', 'debtPaymentArray^i > 0'),
            ('common/scripted_triggers/IC_Economic_System_Triggers.txt',
             'debtOwnerDomesticStatusArray^i = cwic_listed_status^i', 'debtOwnerDomesticStatusArray^i > 0'),
            (effects + 'IncomeGenerator.txt', 'cwic_bilateral_payment_temp = debtPaymentArray^i',
             'cwic_bilateral_payment_temp = debtTotalsArray^i'),
            (effects + 'IncomeGenerator.txt', 'country_exists = var:subsidy_payer', 'always = yes'),
            (effects + 'IncomeGenerator.txt', 'currentMoney = cwic_subsidy_due', 'currentMoney = subsidiy_base'),
            (effects + 'IC_Loans_and_Interest_Rate_Effects.txt',
             'currentDebtPayments = cwic_bilateral_payment_temp', 'currentDebtPayments = cwic_loan_payment_monthly'),
            ('common/scripted_diplomatic_actions/influence_scripted_diplomatic_actions.txt',
             'ROOT.currentMoney > tempDebt', 'ROOT.currentMoney > 0'),
            ('events/Economic_Penalties.txt', 'debtPaymentArray^i = 0.5', 'debtPaymentArray^i = 1'),
            (effects + 'IC_Economic_Scripted_Effects.txt',
             'min = CWIC_fx_reserves max = 0', 'max = CWIC_fx_reserves'),
            (effects + 'IC_Inflation_Effect.txt', 'CWIC_fx_reserves = 2', 'CWIC_fx_reserves = 4'),
        ):
            with self.subTest(path=path, before=before):
                self.assertIn(before, work.texts[path])
                altered = work.texts[path].replace(before, after, 1)
                self.assertTrue(loans.compare_file(path, self.mod.texts[path], altered))

    def test_compare_rejects_unsafe_investments(self):
        self.work = census.Mod(None)
        self.assertEqual(census.compare_investments(self.mod, self.work), [])
        inv, gui = census.INVEST_FILE, census.INVEST_GUI
        paid = 'limit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'positive id gate': (inv, 'NOT = { check_variable = { current_investment_state_scope = 0 } }',
                                 'check_variable = { current_investment_state_scope > 0 }'),
            'own states allowed': (inv, 'NOT = { is_owned_by = ROOT }', 'is_owned_by = ROOT'),
            'inclusive gate': (inv, 'currentMoney > cwic_inv_price_15', 'currentMoney > cwic_inv_price_5'),
            'global target price': (inv, 'cwic_elective_cost = cwic_inv_price_20 }',
                                    'cwic_elective_cost = Investment_State.base_cost }'),
            'slot outside paid branch': (inv, paid, 'limit = { always = yes }'),
            'legacy debit kept': (inv, 'cwic_try_elective_spend = yes',
                                  'set_temp_variable = { money_change_temp = -15 } cwic_change_money = yes'),
            'owner not checked': (inv, 'check_variable = { cwic_inv_delivery_owner = FACTORY_Investment_Slot_3_Owner }',
                                  'always = yes'),
            'global target kept': (gui, 'set_variable = { ROOT.cwic_inv_dev = state_development }',
                                   'save_global_event_target_as = Investment_State'),
            'quote not cleared': (gui, 'set_variable = { root.cwic_inv_mult = 0 }', ''),
            'category shown': ('common/decisions/categories/USA_decision_categories.txt', 'always = no', 'always = yes'),
        }
        for name, (path, before, after) in cases.items():
            with self.subTest(name):
                self.assertTrue(census.compare(self.mod, self.mutated(path, before, after)))
        loc = census.read_many(None, [census.INVEST_LOC])[census.INVEST_LOC]
        altered = loc.replace('[?cwic_inv_price_10|.2]', '[?cwic_inv_price_5|.2]', 1)
        self.assertNotEqual(altered, loc)
        self.assertTrue(census.compare_investments(self.mod, self.work, new_loc=altered))

    def test_compare_rejects_unsafe_batch_one(self):
        self.work = census.Mod(None)
        pay = census.SPACE_EFFECTS
        decisions, joint = census.SPACE_DECISIONS, census.JOINT_EVENTS
        paid = 'limit = { check_variable = { cwic_elective_paid = 1 } }'
        cases = {
            'free launch': (pay, 'cwic_try_elective_spend = yes', ''),
            'legacy launch': (pay, 'set_temp_variable = { cwic_elective_cost = cwic_space_launch_cost }\n\tcwic_try_elective_spend = yes',
                              'set_temp_variable = { money_change_temp = cwic_space_launch_cost }\n\t'
                              'multiply_temp_variable = { money_change_temp = -1 }\n\tcwic_change_money = yes'),
            'ungated launch reward': (decisions, paid, 'limit = { always = yes }'),
            'inclusive launch gate': (decisions, 'check_variable = { currentMoney > cwic_space_cost_sat }',
                                      'NOT = { check_variable = { currentMoney < cwic_space_cost_sat } }'),
            'disabled bypass kept': (decisions, 'check_variable = { currentMoney > cwic_space_cost_crew }',
                                     'OR = { cwic_economy_disabled = yes check_variable = { currentMoney > cwic_space_cost_crew } }'),
            'repriced joint': (joint, 'cwic_elective_cost = 0.5', 'cwic_elective_cost = 0.4'),
            'free joint': (joint, 'cwic_try_elective_spend = yes', ''),
            'joint reward first': (joint, paid, 'limit = { always = yes }'),
            'joint AI unchanged': (joint, 'modifier = { factor = 0 NOT = { check_variable = { currentMoney > 0.5 } } }', ''),
            'decline changed': (joint, 'name = cwic_space_joint.1.b', 'name = cwic_space_joint.1.b\n\t\tadd_political_power = 1'),
        }
        for label, (path, old, new) in cases.items():
            with self.subTest(label):
                self.assertTrue(census.compare(self.mod, self.mutated(path, old, new)))
        loc = census.english_file(None)
        self.assertTrue(census.compare(self.mod, self.work, census.english_file(census.ORACLE),
                                       loc.replace('stay out of the programme', 'decline')))

    def test_flags_reported(self):
        flags = collections.Counter(f for r in self.rows for f in r['flags'])
        self.assertEqual(flags['price-text-mismatch'], 17)
        self.assertEqual(flags['preview-only'], 9)
        mismatch = {r['container'] for r in self.rows if 'price-text-mismatch' in r['flags']}
        self.assertIn('PRC_Develope_the_DPRK', mismatch)


if __name__ == '__main__':
    unittest.main()
