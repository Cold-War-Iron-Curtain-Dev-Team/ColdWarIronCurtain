"""Phase 2 Trade census: signed deliveries, closed native access and allocated-quantity settlement.

The approved T4 cutover allocates seller surplus to gated requests, delivers with signed resource
modifiers and bills the allocated quantity once at close. A country that ceases to exist hands its unbilled
allocations and receivables to its annexer (on_annex) or writes them off (monthly UNS sweep). Approved T4
file fingerprints are checked before restoring the T1-T3 and embargo baseline 2001cf47ce for the earlier
oracle comparisons.

  python _tools/economy_check/trade_finance_census.py             # request sites and readers
  python _tools/economy_check/trade_finance_census.py --compare   # check the approved T4 contract
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ordinary_finance_census as ordinary  # noqa: E402

ORACLE = '5b0869521d'
T4_ORACLE = '2001cf47ce'
TRADE = 'common/scripted_effects/IC_Trade_Scripted_Effects.txt'
BUDGET = 'common/scripted_effects/IncomeGenerator.txt'
GOODS = 'common/scripted_effects/IC_Consumer_Goods.txt'
PULSE = 'common/scripted_effects/IC_scripted_effects.txt'
TRIGGERS = 'common/scripted_triggers/IC_Economic_System_Triggers.txt'
PRC = 'common/national_focus/Trees for 0.35/PRC_50s_New.txt'
FILES = (TRADE, BUDGET, GOODS, PULSE, TRIGGERS, PRC)
ACTIONS = 'common/on_actions/00_on_actions.txt'

ITEMS = ('oil', 'aluminium', 'rubber', 'tungsten', 'steel', 'chromium',
         'cg_basic', 'cg_durable', 'cg_vehicles', 'cg_electronics')
CODE = {item: n for n, item in enumerate(ITEMS, 1)}
BUILDER = {'rubber': 'food', 'tungsten': 'rareEarth'}
RAW_BUDGET = ('oil', 'steel', 'aluminium', 'tungsten', 'chromium', 'rubber')
CG = ITEMS[6:]
SOURCES = {1: 'raw auto-buyer', 2: 'CG auto-buyer', 3: 'content vehicles', 4: 'PRC aid focus'}
MARKER = '# Trade requests (Phase 2 T1-T4).'
OLD_MARKER = '# Trade requests (Phase 2 T1-T3).'
TRIGGER_MARKER = '# Seller scope, PREV = buyer. Shared access gate for every scripted import request.'
GATE = 'cwic_trade_route_allowed = yes'
RECORD = 'cwic_trade_record_request = yes'
EFFECTS = ('cwic_trade_record_request', 'cwic_trade_held', 'cwic_trade_log_balance', 'cwic_trade_log_rejection',
           'cwic_trade_item_price', 'cwic_trade_item_td_add',
           'cwic_trade_item_free_read', 'cwic_trade_item_free_take', 'cwic_trade_item_trm_add',
           'cwic_trade_item_post_cost', 'cwic_trade_item_post_income', 'cwic_trade_cg_free',
           'cwic_trade_item_add_promise', 'cwic_trade_item_release_promise',
           'cwic_trade_open_allocation', 'cwic_trade_reset_item_legs', 'cwic_trade_deliver_world',
           'cwic_trade_close_row', 'cwic_trade_manual_add', 'cwic_trade_manual_sub',
           'cwic_trade_collect_receipts', 'cwic_trade_settle_buyer', 'cwic_trade_succession',
           'cwic_trade_succession_sold', 'cwic_trade_succession_bought', 'cwic_trade_succession_row',
           'cwic_trade_row_stop', 'cwic_trade_succession_sweep', 'cwic_trade_page_orders', 'cwic_trade_history_add',
           'cwic_trade_history_age', 'cwic_trade_rights_register',
           'cwic_trade_rights_unregister', 'cwic_trade_rights_row', 'cwic_trade_rights_state_read', 'cwic_trade_rights_world')
FORBIDDEN = ('cwic_change_money', 'create_import', 'resource_imported@', 'cwic_tn_',
             'add_offsite_building', 'add_money_with_tooltip_effect', 'IncomeTotal')
T4_SHA256 = {'common/autonomous_states/China.txt': 'de727263103b60cbf533898723792f7d95b20b8873a45cd258da1ce782f913d2',
 'common/autonomous_states/Crown_Domain.txt': '06004f7f9a3f0439997325b4ff6afa18f3421ae18fff6bd3f85c1e00ea27b39d',
 'common/autonomous_states/Expeditionary_Force.txt': 'f92d84cb207c2984e0fd3d56288691de1f1daec5d8924eea158a8b684f5d15e0',
 'common/autonomous_states/Indon_Union.txt': '110ae084e4c8b3b9a4c33e5577dea59f5d65e18fd02f4c4a081157c29889c340',
 'common/autonomous_states/Protectorate.txt': '8c83a074ebd2dc4ca6ac9cf37aafacf4d5f5cd32377cbb4739555e6673628694',
 'common/autonomous_states/UN_Trust_Territory.txt': 'a36eb00dfee56cf8c23238ea706055e591c7310e875c767cd6148060e31571ae',
 'common/autonomous_states/associated_state.txt': '661ce236d2d719d2b08d45f756de4512990218cfb76901366dd073046c29671b',
 'common/autonomous_states/colony.txt': '9198b9df81f4152eb2e3b8fa16092fbd6dd1455ee193d7ca1d5ed308b99acc8d',
 'common/autonomous_states/dominion.txt': '4a042e5b98e480b98b211ead1e47821d01c8f9e423deab57657c44e63913b982',
 'common/autonomous_states/indonesia_autonomy.txt': 'b47bf15bf7cf410225b9f4ddc0b07ba4ae5dff1dff71f61e5bb9250ddbeb2213',
 'common/autonomous_states/integrated_puppet.txt': 'be327123e4a9557075cc2ceca03f9b400a99ec823970ee3c2218af21de2c612b',
 'common/autonomous_states/lar_collaboration_government.txt': 'd7ba6ba6fe62894eb66fc68e1b15b28875af9f2a647e0a1091b785cc1d94e8de',
 'common/autonomous_states/nsb_personal_union.txt': 'b26dd10c861954eebfd6b31ef1df3fd1dcb0ddb73d39106f03ccb091b731f83c',
 'common/autonomous_states/puppet.txt': '4713ad76b737b951c6676d31f8b30625bc16c8bc7e164be92a342af1809caf87',
 'common/autonomous_states/supervised_state.txt': '016c3845f64b2e388d192a3755c7ec4899d52e2991ea2db7c607b1ab4bf54217',
 'common/autonomous_states/usa_major_non_nato_ally.txt': '1cac73729b2765bef483a35ec289abc75fe239f1f3d5ea1801494cfdb15fc6da',
 'common/country_leader/cold_war_traits.txt': '7b511aa0187058a9d7fff3492e925e09a68477dd2fd54922080f9dcc037d12b0',
 'common/decisions/IC_Financial_Decisions.txt': '9e0f8bc30411b946e10cd0c0f4675d4beaa3c0cbcee2d657902c16375361901f',
 'common/decisions/KOR_National_Assembly.txt': '0ddc7b5f42668a0032e63eef887f1c5707410a94c15f6b520ec440cac8d56724',
 'common/dynamic_modifiers/0_dynamic_modifiers.txt': 'aa09edff9ce8de3b3129e0f516234ee4313a1d0e42e048edd652e79977f9e643',
 'common/dynamic_modifiers/CWIC_PRC_Generic_dynamic_modifiers.txt': '7f673a1fbbfe37b47770bd0e4aacab9c3c209c710cbf4fddb320cf7a1b7905d3',
 'common/dynamic_modifiers/FRE_special_dynamic_modifiers.txt': '3ab4ea6ede5188b8bd68f357bad59539ec25cceda34d25f73d7e15763c92f096',
 'common/dynamic_modifiers/IC_dynamic_modifiers.txt': '57eb7d6e3a8631a65c6bab2defa58499d21877b84c169980c977e52a663af500',
 'common/ideas/BRU.txt': '16b7885d2eb734a6c01049628c88669c31d401f8eba6747b0f10819dff97f1d6',
 'common/ideas/French_Colonial_Ideas.txt': '1eaecf09f40995703ca6156b242b52039aedc23c90a601d581be0677bf4f53a0',
 'common/ideas/KOR_bills.txt': 'b9782a640ba2b142311da0a185b872c366c8f465bc96f3709f9fd0798e52c78a',
 'common/ideas/MAL_ideas.txt': '30b70c670522a9c8385662a0c787af76e19e14e20b55e9531839449b7d6fedd7',
 'common/ideas/New_Ideologies_Ideas.txt': '380362f2cc52b661e12e7347e4bc683571c908f8586b99e656cfdcbe93284676',
 'common/ideas/VIE_ideas.txt': '75fafc6147a04f9357a18dc30ef752a605bd970bcd623ac0f4c8cf43cf5cc8bb',
 'common/ideas/Various_Scripted_GUI_Hidden_Ideas.txt': '6478bdcd34e111e934591047f86e2fa0a499da4e7a3180333236f682b8f87028',
 'common/ideas/_economic.txt': 'fd5ae7da527d8ab43dd46e2a1b5b541585c11dcd4a54277f47778f5c6d5cd63d',
 'common/ideas/brazil.txt': 'e2a7a9dccaded0c94af116c0f9b5fc81cdee531c69f2406beb25c3163b6680f5',
 'common/ideas/nicaragua.txt': '60b527d13e83d9e025dafe22df330a25717945984931e18ab5b38a4c291a15cf',
 'common/ideas/thephilippines.txt': 'c584b6c8e7270d6bbe0d796c965b3f04e3f75a404c6fbad434f76cff0019ec6e',
 'common/national_focus/50s_NIC.txt': '0cb4c29d91999b7f01292146fc6e9c85cb83a3ae4a39abfcc1732eb7b87978b7',
 'common/national_focus/60s_NIC_COM.txt': '3264e7bc47d71b211e6387544d8d24f9005f4ccf63ceb2d6d794e927543c65da',
 'common/national_focus/PHI_1950s.txt': 'e5d841aeb0715bbb2e686b724dc23e0892e69d5fc2eba2beba1d4ed98e0257e9',
 'common/national_focus/SOV_Stalin_tree.txt': 'b56c7100ee8ef15ca3ee1921037272c8276760080747e8ee328610f3599f07a7',
 'common/national_focus/Trees for 0.35/PRC_50s_New.txt': '303b7125a50430effd6c415ed95d08420d752e4a641f1e408384319c4859b23b',
 'common/national_focus/USA_CIA_Shared_60s.txt': '0534a85084e22d610daaa5680d9855d6c0b97871d5692bd0b0a25da8ab7c6d3b',
 'common/national_focus/VIE_50s_Diplo.txt': '07397f5c2bee212dea028aeea52e6756ea1cc7d2b7f146a5657f96c6720c0083',
 'common/on_actions/00_on_actions.txt': '02a97ca9c8eeaa1faa645dc374bce3febf426488352503cd82bc30112f4db80a',
 'common/on_actions/on_startup_defines.txt': '50bcf6da4554e537c8916734cafb948aac22554c1b636a4d760da3bb2f5dc30d',
 'common/scripted_effects/CWIC_game_rule_effects.txt': '084489c102475e9350d855e00516a1fc487b15a9d6ea5f785a3c13ca123393a8',
 'common/scripted_effects/Colonial_Meta_Effect.txt': '64c3a7e6e1c5d6be417d75ca952265bc42bbf717f422eaa6312ffe448124757d',
 'common/scripted_effects/IC_Consumer_Goods.txt': '3629b83bb8a682c276f75484daa84f6adc3373fbaa47e57dad0558b9ff9225ad',
 'common/scripted_effects/IC_Trade_Scripted_Effects.txt': 'b8b22e1e6d4dc5fb0c9536152ce9d1d29ea883843fddd28716fbf5ece5d52d8b',
 'common/scripted_effects/IC_scripted_effects.txt': 'd636953bd405ab57e4bb54dadd0c77f4255e8426a8d4590e6a2bda354ad2e408',
 'common/scripted_effects/IncomeGenerator.txt': '5b098757f75a8b905193a7052e78ee98d70e914accc7a62298099ff9ebf9d1cc',
 'common/scripted_guis/Finance_Tab.txt': '81b3f847442e7b65aef4f840e030e70cf4cb1ef58d60eb44f266811e04f732ff',
 'common/scripted_guis/Trade_Tab.txt': '58126c557ccaa0a03296ceb4ef600e416c06f4b927aac2486a00565a67664839',
 'common/scripted_localisation/IC_localisation.txt': 'a41a33bbfd2262e45e00872ad2c87da83e254bf5670ca9c2d792b53df5fa5851',
 'events/IC_Influence_events.txt': '9501ec83775e7ce34cc59b0dd477cc96442aec79663baae30b7a2f12b314d0c4',
 'events/_Decolonization.txt': 'bdc4c88e716e4157b5f8fe27140737fddc8a5ddccd2c8689201d4c25e7094276',
 'events/_Decolonization_Debug.txt': '6cc7f87ba915fd60659657e3ab85f7b0c3eba190cda26698736bc4a2a0c0ca0a',
 'localisation/english/CWIC_modifiers_l_english.yml': '54696137e8fc17c91397f97ee5a939e24348e20c438bf88a6f027a835759c2a1',
 'localisation/english/Financial_Tab_l_english.yml': '779bb44f66cf1054a26edc882af39d34c76afc9a92649b5ddb49e44ba295ca3a',
 'localisation/english/custom_trade_stuff_l_english.yml': 'f890d0fb3431a1d19f8f347128ef4bf7213032f26c30709aeae01e58eabab259'}

TRIGGER = '''
cwic_trade_route_allowed = {
	exists = yes
	NOT = { has_war_with = PREV }
	NOT = { is_in_array = { array = PREV.cwic_embargoes value = THIS.id } }
	NOT = { is_in_array = { array = cwic_embargoes value = PREV.id } }
}
'''


def _record(item, src, seller='currentPurchaser', qty='purchase_amount', indent='\t\t\t\t', prom=None):
    lines = [f'set_temp_variable = {{ cwic_trq_in_seller = {seller} }}', f'set_temp_variable = {{ cwic_trq_in_item = {item} }}',
             f'set_temp_variable = {{ cwic_trq_in_qty = {qty} }}', f'set_temp_variable = {{ cwic_trq_in_src = {src} }}']
    if prom:
        lines.append(f'set_temp_variable = {{ cwic_trq_in_prom = {prom} }}')
    lines.append(RECORD)
    return ''.join(f'{indent}{line}\n' for line in lines)


def substitutions():
    """(path, oracle text, approved text, count). Applied in order; reversing restores the oracle."""
    subs = [
        (TRADE, '\t\t\tNOT = { has_war_with = ROOT }\n\t\t\tcheck_variable = { ROOT.trade_embargo_check^THIS = 0 }\n',
         f'\t\t\t{GATE}\n', 6),
        (TRADE, '\t\t\t\t\tNOT = { has_war_with = ROOT }\n\t\t\t\t\tcheck_variable = { ROOT.trade_embargo_check^THIS = 0 }\n',
         f'\t\t\t\t\t{GATE}\n', 4),
    ]
    for item in ITEMS:
        cg = item in CG
        head = f'\t\t\t\tmeta_effect = {{\n\t\t\t\t\ttext = {{\n\t\t\t\t\t\tcreate_import = {{ resource = {item} amount = [AMT]'
        subs.append((TRADE, head, _record(CODE[item], 2 if cg else 1, prom='purchase_amount' if cg else None) + head, 1))
    subs += [
        (GOODS, '''		hidden_effect = {
			var:ci_import_from = {
				if = {
					limit = {
						check_variable = { cg_vehicles_offered > 3 }
						NOT = { check_variable = { ROOT.trade_embargo_check^THIS = 1 } }
						NOT = { check_variable = { trade_embargo_check^ROOT = 1 } }
					}
					save_event_target_as = ci_vehicle_exporter
				}
			}
			if = {
				limit = { has_event_target = ci_vehicle_exporter }
				meta_effect = {
					text = {
						create_import = { resource = cg_vehicles amount = 4 exporter = [TAG] }
					}
					TAG = "[?event_target:ci_vehicle_exporter.GetTag]"
				}
			}
		}
''', '''		hidden_effect = {
			if = {
				limit = {
					var:ci_import_from = {
						check_variable = { cg_vehicles_offered > 3 }
						cwic_trade_route_allowed = yes
					}
				}
''' + _record(9, 3, 'ci_import_from', '4') + '''				meta_effect = {
					text = {
						create_import = { resource = cg_vehicles amount = 4 exporter = [TAG] }
					}
					TAG = "[?var:ci_import_from.GetTag]"
				}
			}
		}
''', 1),
        (PRC, '''				create_import = {
					resource = rubber
					amount = 30
					exporter = PRC
				}
''', '''				if = {
					limit = { PRC = { cwic_trade_route_allowed = yes } }
''' + _record(3, 4, 'PRC.id', '30', '\t\t\t\t\t') + '''					create_import = {
						resource = rubber
						amount = 30
						exporter = PRC
					}
				}
''', 1),
        (PULSE, '\t\t\tcwic_ft_obs_begin = yes\n\t\t}\n\t\tincome_effect = yes\n',
         '\t\t\tcwic_ft_obs_begin = yes\n\t\t}\n\t\tset_temp_variable = { cwic_trade_settle_armed = 1 }\n\t\tincome_effect = yes\n', 1),
        (BUDGET, '\tadd_to_variable = {\n\t\tIncomeTotal = consumer_goods_export_income\n\t}\n',
         '\tadd_to_variable = {\n\t\tIncomeTotal = consumer_goods_export_income\n\t}\n'
         '\tadd_to_variable = { IncomeTotal = cwic_trade_settled_income }\n', 1),
        (BUDGET, '\tadd_to_variable = { totalexp = resource_cost }\n\tsubtract_from_variable = {\n\t\tIncomeTotal = resource_cost\n\t}\n',
         '\tadd_to_variable = { totalexp = resource_cost }\n\tsubtract_from_variable = {\n\t\tIncomeTotal = resource_cost\n\t}\n'
         '\tadd_to_variable = { totalexp = cwic_trade_settled_cost }\n'
         '\tsubtract_from_variable = { IncomeTotal = cwic_trade_settled_cost }\n', 1),
        (BUDGET, '\tadd_to_variable = {\n\t\tdomestic_cost = resource_cost\n\t}\n',
         '\tadd_to_variable = {\n\t\tdomestic_cost = resource_cost\n\t}\n'
         '\tadd_to_variable = { domestic_cost = cwic_trade_settled_cost }\n', 1),
        (BUDGET, 'set_temp_variable = { cwic_ft_obs_expense = { value = resource_cost add = custom_expenses',
         'set_temp_variable = { cwic_ft_obs_expense = { value = resource_cost add = cwic_trade_settled_cost '
         'add = custom_expenses', 1),
        (BUDGET, '\tset_variable = { cwic_nt_rubber_exported = resource_exported@rubber }\n',
         '\tset_variable = { cwic_nt_rubber_exported = resource_exported@rubber }\n'
         '\tset_variable = { cwic_trade_settled_cost = 0 }\n\tset_variable = { cwic_trade_settled_income = 0 }\n'
         '\tcwic_trade_open_legacy_bases = yes\n\tif = {\n\t\tlimit = { check_variable = { cwic_trade_settle_armed = 1 } }\n'
         '\t\tcwic_trade_settle_buyer = yes\n\t\tcwic_trade_collect_receipts = yes\n\t}\n', 1),
    ]
    for item in RAW_BUDGET:
        subs += [(BUDGET, f'value = cwic_nt_{item}_exported multiply', f'value = cwic_lb_{item}_exp multiply', 1),
                 (BUDGET, f'value = cwic_nt_{item}_imported multiply', f'value = cwic_lb_{item}_imp multiply', 1),
                 (BUDGET, f'[?cwic_nt_{item}_imported|.5];[?cwic_nt_{item}_exported|.5]',
                  f'[?cwic_lb_{item}_imp|.5];[?cwic_lb_{item}_exp|.5]', 1)]
    for item in CG:
        subs += [(BUDGET, f'value = resource_exported@{item} multiply', f'value = cwic_lb_{item}_exp multiply', 1),
                 (BUDGET, f'value = resource_imported@{item} multiply', f'value = cwic_lb_{item}_imp multiply', 1),
                 (BUDGET, f'[?resource_imported@{item}|.5];[?resource_exported@{item}|.5]',
                  f'[?cwic_lb_{item}_imp|.5];[?cwic_lb_{item}_exp|.5]', 1)]
    trade_row = '[?trade_income|.5];[?cwic_ft_obs_net|.5]"\n'
    subs.append((BUDGET, trade_row, trade_row + '\t\tlog = "CWIC_FT1;[THIS.GetTag];[GetYear];[GetMonth];'
                 '[?cwic_ft_obs_epoch|.0];settle;[?cwic_trade_settled_cost|.5];[?cwic_trade_settled_income|.5];'
                 '[?cwic_trq_id^num|.0]"\n', 1))
    subs += [(TRADE, 'check_variable = { PREV.trade_embargo_check^THIS = 1 }',
              'is_in_array = { array = PREV.cwic_embargoes value = THIS.id }', 2),
             (TRADE, 'check_variable = { trade_embargo_check^PREV = 1 }',
              'is_in_array = { array = cwic_embargoes value = PREV.id }', 4)]
    return subs


def block(text, name):
    match = re.search(rf'^{name} = \{{\n(.*?)^\}}\n', text, re.S | re.M)
    return match.group(1) if match else None


def appended(text, marker):
    """(text before the appended block, the block) or (text, None)."""
    at = text.find('\n' + marker)
    return (text, None) if at < 0 else (text[:at], text[at + 1:])


def strip(texts):
    """Reverse the approved changes. Returns (oracle-shaped texts, failures, appended settlement block)."""
    out, failures = dict(texts), []
    out[TRIGGERS], tail = appended(out.get(TRIGGERS, ''), TRIGGER_MARKER)
    if tail is None or tail.split('\n', 1)[1] != TRIGGER.lstrip('\n'):
        failures.append(f'{TRIGGERS}: shared access gate is missing or differs from the approved trigger')
    out[TRADE], settle = appended(out.get(TRADE, ''), OLD_MARKER)
    if settle is None:
        failures.append(f'{TRADE}: request and settlement block is missing')
    for path, old, new, count in reversed(substitutions()):
        found = out[path].count(new)
        if found != count:
            failures.append(f'{path}: approved change {new.strip()[:70]!r} found {found} times, expected {count}')
            continue
        out[path] = out[path].replace(new, old)
    return out, failures, settle or ''


def check_settlement(settle):
    failures = []
    found = re.findall(r'^(\w+) = \{$', settle, re.M)
    if tuple(found) != EFFECTS:
        failures.append(f'settlement block defines {found}, expected {list(EFFECTS)}')
    code = re.sub(r'#[^\n]*', '', settle)
    for token in FORBIDDEN:
        if token in code:
            failures.append(f'settlement block must not touch {token}')
    for stock in ('currentMoney', 'CWIC_fx_reserves'):
        if (re.search(rf'\b{stock}\s*=', code)
                or re.search(rf'(?:set|add_to|subtract_from|multiply|divide|clamp|round)_(?:temp_)?variable\s*=\s*\{{\s*var\s*=\s*{stock}\b', code)):
            failures.append(f'settlement block must not write {stock}')
    buyer = block(code, 'cwic_trade_settle_buyer') or ''
    legs = (('buyer debit', r'add_to_variable = \{ cwic_trade_settled_cost = cwic_trq_post \}'),
            ('seller receivable', r'add_to_variable = \{ cwic_trade_receivable = cwic_trq_post \}'))
    for role, pattern in legs:
        if len(re.findall(pattern, code)) != 1 or not re.search(pattern, buyer):
            failures.append(f'{role} must be posted exactly once, in cwic_trade_settle_buyer, from cwic_trq_post')
    loop = buyer.find('while_loop_effect')
    for guard, role in (('check_variable = { cwic_trade_settle_armed = 1 }', 'armed-close'),
                        ('NOT = { has_country_flag = { flag = cwic_trade_settled days < 20 } }', 'per-close duplicate')):
        if guard not in buyer or buyer.find(guard) > loop:
            failures.append(f'cwic_trade_settle_buyer lacks the {role} guard before its loop')
    quantity = 'set_temp_variable = { cwic_trq_got = cwic_trq_due^cwic_trq_i }'
    billed = 'set_variable = { cwic_trq_due^cwic_trq_i = 0 }'
    debit = 'add_to_variable = { cwic_trade_settled_cost = cwic_trq_post }'
    if not 0 <= buyer.find(GATE) < buyer.find(quantity) < buyer.find(billed) < buyer.find(debit):
        failures.append('settlement must recheck the access gate, bill the unbilled allocation and clear it before posting')
    for reason in (4, 5):
        if f'set_temp_variable = {{ cwic_trq_reason = {reason} }}' not in buyer:
            failures.append(f'settlement must close rows with reason {reason}')
    deliver = block(code, 'cwic_trade_deliver_world') or ''
    if 'clamp_temp_variable = { var = cwic_trq_got max = cwic_trq_free }' not in deliver:
        failures.append('delivery must be capped by seller free surplus')
    if ('add_to_variable = { cwic_trq_due^cwic_trq_i = cwic_trq_arr }' not in deliver
            or 'add_to_variable = { cwic_trq_dsp^cwic_trq_i = cwic_trq_got }' not in deliver):
        failures.append('each allocation must add what arrived and what was dispatched to the unbilled quantities')
    if 'remove_from_array = { array = cwic_trq_due index = cwic_trq_i }' not in (block(code, 'cwic_trade_close_row') or ''):
        failures.append('closing a request must remove its unbilled quantity')
    failures += check_succession(code)
    collect = block(code, 'cwic_trade_collect_receipts') or ''
    first, second = (collect.find('set_variable = { cwic_trade_settled_income = cwic_trade_receivable }'),
                     collect.find('set_variable = { cwic_trade_receivable = 0 }'))
    if not 0 <= first < second:
        failures.append('seller receipts must be booked before the receivable is cleared')
    record = block(code, 'cwic_trade_record_request') or ''
    if 'add_to_array = { cwic_trq_age = -1 }' not in record or 'cwic_trade_settle_armed = 1' not in record:
        failures.append('requests submitted inside a close must wait for the next close')
    if 'add_to_array = { cwic_trq_dlv = -1 }' not in record or 'add_to_array = { cwic_trq_due = 0 }' not in record:
        failures.append('requests must start with unallocated delivery and nothing unbilled')
    if not 0 <= record.find('cwic_trade_held = yes') < record.find('NOT = { check_variable = { cwic_trq_avail > cwic_trq_bill } }') \
            or 'check_variable = { cwic_trq_in_src = 5 }' not in record:
        failures.append('automatic and manual requests must fit the cash not held for other bills')
    if ('NOT = { check_variable = { CWIC_reserve_currency > 0 } }' not in record
            or 'NOT = { check_variable = { cwic_trq_avail_x > cwic_trq_bill } }' not in record):
        failures.append('requests must fit the reserves not held for other bills unless the buyer issues a reserve currency')
    reduce = block(code, 'cwic_trade_manual_sub') or ''
    if not 0 <= reduce.find('check_variable = { cwic_trq_dsp^cwic_trq_i > 0 }') < reduce.find('cwic_trade_row_stop = yes') \
            < reduce.find('cwic_trade_close_row = yes'):
        failures.append('cancelling a delivered manual order must leave its unbilled quantity to bill')
    return failures


def check_succession(code):
    """Succession moves unbilled quantity and receivables without posting or charging anything itself."""
    failures = []
    succession = ''.join(block(code, name) or '' for name in EFFECTS[EFFECTS.index('cwic_trade_succession'):])
    for token in ('cwic_trade_settled_cost', 'cwic_trade_settled_income', 'cwic_trq_post', 'cwic_trs_'):
        if token in succession:
            failures.append(f'succession must not post {token}')
    main = block(code, 'cwic_trade_succession') or ''
    for line in ('add_to_variable = { cwic_trade_receivable = PREV.cwic_trade_receivable }',
                 'set_variable = { cwic_trade_receivable = 0 }', 'clear_variable = cwic_tsc_heir'):
        if line not in main:
            failures.append(f'succession lacks {line!r}')
    bought = block(code, 'cwic_trade_succession_bought') or ''
    if ('add_to_array = { cwic_trq_due = cwic_tsc_v_due }' not in bought
            or 'add_to_array = { cwic_trq_qty = 0 }' not in bought or 'add_to_array = { cwic_trq_id = cwic_tsc_v_id }' not in bought):
        failures.append('an inherited request must keep its ID and unbilled quantity and carry no standing order')
    return failures


def sites(texts):
    """Request sites outside the ledger, with their item, source and seller gate."""
    rows = []
    for path in (TRADE, GOODS, PRC):
        text = texts.get(path, '')
        if path == TRADE:
            text = appended(text, MARKER)[0]
        text = re.sub(r'#[^\n]*', '', text)
        for match in re.finditer(r'\bcwic_trade_record_request\s*=\s*yes', text):
            before = text[max(0, match.start() - 6000):match.start()]
            items = list(re.finditer(r'cwic_trq_in_item = (\d+)', before))
            sources = list(re.finditer(r'cwic_trq_in_src = (\d+)', before))
            quantities = list(re.finditer(r'cwic_trq_in_qty = (\S+)', before))
            item = int(items[-1].group(1)) if items else None
            source = int(sources[-1].group(1)) if sources else None
            resource = ITEMS[item - 1] if item and 1 <= item <= len(ITEMS) else None
            if path == TRADE and source == 1 and resource:
                scope = block(text, f'cwic_build_native_seller_list_{BUILDER.get(resource, resource)}') or ''
            elif path == TRADE and source == 2:
                scope = before[before.rfind('clear_array = cg_seller_list'):]
            else:
                scope = before[-1500:]
            rows.append(dict(file=path, line=text.count('\n', 0, match.start()) + 1,
                             resource=resource, item=item, qty=quantities[-1].group(1) if quantities else None,
                             source=SOURCES.get(source), recorded=True, gated=GATE in scope))
    return rows


def check_sites(texts):
    failures, rows = [], sites(texts)
    expected = [(i, SOURCES[1 if i <= 6 else 2]) for i in range(1, 11)]
    expected += [(9, SOURCES[3]), (3, SOURCES[4])]
    actual = [(r['item'], r['source']) for r in rows]
    if sorted(actual, key=str) != sorted(expected, key=str):
        failures.append(f'expected 12 recorded requests with their item and source, found {actual}')
    for path, text in texts.items():
        if re.search(r'\bcreate_import\s*=', re.sub(r'#[^\n]*', '', text)):
            failures.append(f'{path}: native create_import remains')
    for row in rows:
        if not row['gated']:
            failures.append(f'{row["file"]}:{row["line"]}: request is not behind {GATE}')
    return failures, rows


def reverse_t4(texts):
    """Validate approved T4 file contents, then restore the pre-T4 texts."""
    out, failures = dict(texts), []
    paths = sorted(out.keys() & T4_SHA256.keys())
    for path in paths:
        digest = hashlib.sha256(out[path].encode('utf-8')).hexdigest()
        if digest != T4_SHA256[path]:
            failures.append(f'{path}: differs from approved T4 contents')
    out.update(ordinary.read_many(T4_ORACLE, paths))
    return out, failures


def without_project_reserve(text):
    """Drop the AI project reserve (approved 2026-12-25); its contents are checked by loan_finance_census."""
    return re.sub(r'\n(?:#[^\n]*\n)*cwic_ai_keeps_project_reserve = \{\n.*?^\}\n', '', text, count=1, flags=re.S | re.M)


def compare(oracle, worktree):
    _, settle = appended(worktree.get(TRADE, ''), MARKER)
    before_t4, failures = reverse_t4(worktree)
    stripped, earlier_failures, _ = strip(before_t4)
    failures += earlier_failures
    stripped[TRIGGERS] = without_project_reserve(stripped[TRIGGERS])
    for path in FILES:
        if stripped.get(path) != oracle.get(path):
            failures.append(f'{path}: changes outside the approved Trade contract')
    failures += check_settlement(settle or '')
    failures += check_sites(worktree)[0]
    failures += check_purchasing(worktree)
    return failures


def check_purchasing(texts):
    """Raw purchasing: one UNS monthly owner before allocation, re-matching rationed orders against the seller ledger."""
    failures = []
    actions = texts.get(ACTIONS, '')
    call, deliver = actions.find('cwic_trade_purchase_world = yes'), actions.find('cwic_trade_deliver_world = yes')
    if actions.count('cwic_trade_purchase_world = yes') != 1 or not 0 <= call < deliver:
        failures.append('raw purchasing must run once a month in the UNS block, before the world allocation')
    if re.search(r'cwic_auto_import_native|cwic_trade_purchase_world', texts.get(BUDGET, '')):
        failures.append('buyer closes must not place automatic raw orders')
    sweep = actions.find('cwic_trade_succession_sweep = yes')
    if actions.count('cwic_trade_succession_sweep = yes') != 1 or not 0 <= sweep < call:
        failures.append('the succession sweep must run once a month in the UNS block, before purchasing')
    annex = re.search(r'^\ton_annex = \{\n(.*?)^\t\}\n', actions, re.S | re.M)
    if (actions.count('cwic_trade_succession = yes') != 1 or not annex
            or not re.search(r'cwic_economy_enabled = yes.*FROM = \{.*cwic_tsc_heir = ROOT\.id.*cwic_trade_succession = yes',
                             annex.group(1), re.S)):
        failures.append('on_annex must pass FROM\'s trade positions to ROOT once, in Full only')
    code = texts.get(TRADE, '')
    owner = block(code, 'cwic_trade_purchase_world') or ''
    if 'cwic_trade_purchase_ledger = yes' not in owner or 'set_temp_variable = { cwic_trade_settle_armed = 0 }' not in owner:
        failures.append('raw purchasing must build the ledger and record new rows outside the close')
    ledger = block(code, 'cwic_trade_purchase_ledger') or ''
    if 'set_variable = { cwic_trq_qty^cwic_tp_j = 0 }' not in ledger:
        failures.append('automatic raw rows must be re-matched monthly')
    buyer = block(code, 'cwic_trade_purchase_buyer') or ''
    if 'cwic_trade_held = yes' not in buyer or 'set_temp_variable = { cwic_tp_free = cwic_tp_free_x }' not in buyer:
        failures.append('raw purchases must use the cash and reserves not held for other bills')
    record = block(code, 'cwic_trade_record_request') or ''
    if ('var:cwic_trq_cur_seller = { cwic_trade_item_add_promise = yes }' not in record
            or 'set_temp_variable = { cwic_trq_in_prom = cwic_trq_in_qty }' not in record
            or code.count('cwic_trade_item_add_promise = yes') != 1 or '_promised = PREV.purchase_amount' in code):
        failures.append('every accepted consumer-goods request must hold its quantity at the seller, once')
    if code.count('cwic_trade_cg_free = yes') != 8 or '_offer_applied }' in re.sub(r'cwic_trade_cg_free = \{.*?\n\}', '', code, flags=re.S):
        failures.append('consumer-goods sellers must be chosen by cwic_trade_cg_free alone')
    deliver = block(code, 'cwic_trade_deliver_world') or ''
    if ('add_to_temp_variable = { cwic_trq_g = 3 }' not in deliver or 'divide_temp_variable = { cwic_trq_r = cwic_tpd^cwic_trq_k }' not in deliver
            or deliver.count('cwic_trade_item_free_take = yes') != 2):
        failures.append('allocation must serve firm rows first and share each group pro rata')
    item = block(code, 'cwic_trade_purchase_item') or ''
    if ('cwic_trade_purchase_commit = yes' not in item or 'cwic_trade_route_allowed = yes' not in item
            or 'global.cwic_tp_cap^cwic_tp_k' not in item):
        failures.append('raw purchases must be rationed and reserve ledger capacity at allowed sellers')
    return failures


def strip_mod(mod):
    """Replace a worktree Mod's trade files with their oracle shape for the ordinary --compare."""
    restored, failures = reverse_t4(mod.texts)
    mod.texts.update(restored)
    for path in T4_SHA256.keys() & mod.texts.keys():
        mod._parsed.pop(path, None)
    stripped, earlier_failures, _ = strip({p: mod.texts.get(p, '') for p in FILES})
    failures += earlier_failures
    for path in FILES:
        mod.texts[path] = stripped[path]
        mod._parsed.pop(path, None)
    # A file added after the oracle has nothing to migrate.
    migrated = set(ordinary.listing(ORACLE)) - set(FILES)
    others = [p for p, t in mod.texts.items() if p in migrated and 'cwic_embargoes' in t]
    for path, text in ordinary.read_many(ORACLE, others).items():
        for old, new in embargo_hunks(text):
            if new not in mod.texts[path]:
                failures.append(f'{path}: embargo migration {new.strip()[:70]!r} missing')
                continue
            mod.texts[path] = mod.texts[path].replace(new, old, 1)
        mod._parsed.pop(path, None)
    return failures


EMB_SET = re.compile(r'set_variable\s*=\s*\{\s*(?:(\w+)\.)?trade_embargo_check\^(\w+)\s*=\s*([01])'
                     r'(?:\s*tooltip\s*=\s*(\w+))?\s*\}')
EMB_CHECK = re.compile(r'(NOT = \{ )?check_variable\s*=\s*\{\s*(?:(\w+)\.)?trade_embargo_check\^(\w+)\s*([=>])\s*([01])\s*\}( \})?')


def _emb_set(owner, target, value, tooltip):
    pre = f'custom_effect_tooltip = {tooltip} ' if tooltip else ''
    if owner in (None, 'THIS'):
        val, guard = f'{target}.id', ''
    else:
        val, guard = 'cwic_emb_t', f'set_temp_variable = {{ cwic_emb_t = {target}.id }} '
    effect = (f'if = {{ limit = {{ NOT = {{ is_in_array = {{ array = cwic_embargoes value = {val} }} }} }} '
              f'add_to_array = {{ cwic_embargoes = {val} }} }}' if value == '1'
              else f'remove_from_array = {{ cwic_embargoes = {val} }}')
    return pre + guard + (effect if owner in (None, 'THIS') else f'{owner} = {{ {effect} }}')


def _emb_check(m):
    negated, owner, target, op, value, close = m.groups()
    test = f'is_in_array = {{ array = {owner + "." if owner else ""}cwic_embargoes value = {target}.id }}'
    positive = value == '1' or op == '>'
    if negated and close:
        positive = not positive
    out = test if positive else f'NOT = {{ {test} }}'
    if bool(negated) != bool(close):
        out = (negated or '') + out + (close or '')
    return out


def embargo_hunks(text):
    """(oracle, migrated) pairs for each trade_embargo_check read or write in an oracle text."""
    hunks = [(m.start(), m.group(0), _emb_set(*m.groups())) for m in EMB_SET.finditer(text)]
    hunks += [(m.start(), m.group(0), _emb_check(m)) for m in EMB_CHECK.finditer(text)]
    return [(old, new) for _, old, new in sorted(hunks)]


READERS = {
    'cwic_td_': 'signed delivery', 'cwic_tfree_': 'seller free surplus', 'cwic_trq_dlv': 'allocated requests',
    'cwic_trq_due': 'unbilled allocations',
    'cwic_trs_': 'per-item settled legs', 'cwic_trade_settled_': 'settled income and cost',
    'cwic_trade_targeted': 'priority entitlements', 'trade_automation': 'human automation toggle',
    'cwic_true_': 'Trade tab factory display', 'cwic_tb_': 'Trade tab balance', '_promised': 'CG promises',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--compare', action='store_true', help='check the worktree against the approved T4 contract')
    args = parser.parse_args()
    if args.compare:
        oracle = ordinary.read_many(ORACLE, FILES)
        worktree = ordinary.read_many(None, FILES + (ACTIONS,))
        failures = compare(oracle, worktree)
        print('\n'.join(failures) or 'compare OK: 12 gated request sites, signed delivery capped by seller surplus, '
                                      'one buyer debit and seller receivable per allocated leg, succession on annexation; '
                                      'native calls removed')
        return bool(failures)
    mod = ordinary.Mod(None)
    print('file\tline\tresource\titem\tqty\tsource\trecorded\tgated')
    for row in sites(mod.texts):
        print('\t'.join(str(row[k]) for k in ('file', 'line', 'resource', 'item', 'qty', 'source', 'recorded', 'gated')))
    for token, role in READERS.items():
        hits = {p: len(re.findall(re.escape(token), re.sub(r'#[^\n]*', '', t))) for p, t in mod.texts.items()}
        hits = {p: n for p, n in hits.items() if n}
        print(f'# {token} ({role}): {sum(hits.values())} in {len(hits)} files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
