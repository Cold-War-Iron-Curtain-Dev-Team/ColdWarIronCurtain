"""Census of Finance outcomes in ordinary focus, event and decision spending.

Reads the mod at a git revision (default: the pre-migration oracle) and accounts for every literal
`cwic_change_money = yes` under common/ and events/, assigning each to a queue. Rows of the ordinary
queue are posting sites in national focuses, events and decisions, and in the scripted effects they
reach: a literal call, or a call of a pass-through wrapper (`add_money_with_tooltip_effect`,
`PRC_50s_spend_money_tt`, `PRC_50s_gain_money_tt`, `cwic_space_pay_launch`). Each row lists its
container, block, payer scope, amount and formula, gates and their cash relation, preview, AI weight,
repeatability, alternatives, rewards, flags, proposed class and migration batch.

  python _tools/economy_check/ordinary_finance_census.py                 # queues, classes, batches
  python _tools/economy_check/ordinary_finance_census.py --rows          # one TSV row per posting site
  python _tools/economy_check/ordinary_finance_census.py --sites         # every literal call and its queue
  python _tools/economy_check/ordinary_finance_census.py --rows --batch space --rev worktree
  python _tools/economy_check/ordinary_finance_census.py --rows --batch 2a  # one batch 2 sub-batch
  python _tools/economy_check/ordinary_finance_census.py --rgo           # batch 2a RGO development detail
  python _tools/economy_check/ordinary_finance_census.py --vie           # batch 2b VIE purchase detail
  python _tools/economy_check/ordinary_finance_census.py --jap           # batch 2c JAP purchase detail
  python _tools/economy_check/ordinary_finance_census.py --influence     # batch 2d MAL and investment detail
  python _tools/economy_check/ordinary_finance_census.py --countries     # batch 2e country decision detail
  python _tools/economy_check/ordinary_finance_census.py --events        # batch 3 event options and alternatives
  python _tools/economy_check/ordinary_finance_census.py --compare       # worktree against the approved batches 1, 2a, 2b, 2c, 2d (MAL), 2e, 3, 4, 5, 6 and 7
"""
import argparse
import collections
import hashlib
import re
import subprocess
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from special_project_census import MOD, first, parse, render, values  # noqa: E402
import arms_gifts
import loan_finance_census as loans  # noqa: E402
import retired_rule  # noqa: E402

ORACLE = '64710ea523'
REPO = Path(__file__).resolve().parents[2]
SCOPE_DIRS = ('common/national_focus/', 'common/decisions/', 'events/')
EFFECTS_DIR = 'common/scripted_effects/'
OTHER_ENTRIES = ('common/scripted_guis/', 'common/on_actions/')
TRIGGERS_DIR = 'common/scripted_triggers/'
LITERAL = 'cwic_change_money'
CALL = re.compile(r'\bcwic_change_money\s*=\s*yes')
# Pass-through wrappers: amount variable and sign applied before cwic_change_money.
WRAPPERS = {'add_money_with_tooltip_effect': ('money_to_gain', 1), 'PRC_50s_spend_money_tt': ('temp_x', -1),
            'PRC_50s_gain_money_tt': ('temp_x', 1), 'cwic_space_pay_launch': ('cwic_space_launch_cost', -1),
            'd_add_money': ('args^0', 1)}
POSTING = {LITERAL: ('money_change_temp', 1), **WRAPPERS}
HIDDEN_WRAPPERS = {'cwic_space_pay_launch'}
# Literal calls outside the ordinary queue, by file prefix: queue name.
SEPARATE = (
    ('common/scripted_effects/IncomeGenerator.txt', 'budget operating post and subsidy legs'),
    ('common/scripted_effects/IC_Economic_Scripted_Effects.txt', 'Finance API'),
    ('common/scripted_effects/IC_Loans_and_Interest_Rate_Effects.txt', 'loans and restructuring'),
    ('common/scripted_effects/IC_Financial_Scripted_Effects_for_Content.txt', 'loans and restructuring'),
    ('common/scripted_effects/CWIC_MNC_Generated_Effects.txt', 'MNC corporate books and seizures'),
    ('common/scripted_effects/CWIC_MNC_Effects.txt', 'MNC corporate books and seizures'),
    ('common/scripted_effects/IMF_effects.txt', 'IMF programme grants'),
    ('common/scripted_effects/COMECON_Effects.txt', 'COMECON bloc upkeep'),
    ('common/scripted_guis/COMECON.txt', 'COMECON bloc upkeep'),
    ('common/scripted_guis/Finance_Tab.txt', 'Finance tab payoff and loans'),
    ('common/scripted_guis/Arab_League_gui.txt', 'scripted GUI spending'),
    ('common/scripted_effects/IC_Malaya_Effects.txt', 'MLA/VIE conflict (migrated)'),
    ('common/special_projects/', 'special projects (N1 test stand compulsory)'),
)
EXCLUDED = {('common/decisions/Religious_Decisions.txt', 'Sunni_Missionaries'): 'Sunni missionaries grant (keep)',
            ('common/scripted_effects/VIE_Effects.txt', 'TRP_pay_commissariat_remittance'): 'paired transfer (TRP)'}
EVENT_TYPES = ('country_event', 'news_event', 'state_event', 'unit_leader_event', 'operative_leader_event')
CONTROL = {'if', 'else_if', 'else', 'hidden_effect', 'random_list', 'random', 'while_loop_effect',
           'for_loop_effect', 'for_each_loop', 'for_each_scope_loop', 'custom_effect_tooltip'}
GATE_KEYS = {'focus': ('prerequisite', 'mutually_exclusive', 'available', 'bypass', 'allow_branch'),
             'decision': ('visible', 'available', 'allowed', 'custom_cost_trigger', 'cancel_trigger',
                          'remove_trigger', 'target_trigger'),
             'event': ('trigger',), 'effect': ()}
COLUMNS = ('id', 'batch', 'subbatch', 'class', 'flags', 'file', 'line', 'kind', 'container', 'block', 'option', 'timing',
           'scope', 'payer', 'recipient', 'posting', 'amount', 'formula', 'direction', 'hidden', 'conditional',
           'preview', 'tooltips', 'tooltip_d', 'gates', 'cash_gate', 'cash_relation', 'pp_cost', 'ai', 'repeat',
           'alternatives', 'rewards', 'entries')
TIMING = {'completion_reward': 'focus completion', 'select_effect': 'focus selection',
          'bypass_effect': 'focus bypass', 'complete_effect': 'decision click or mission completion',
          'remove_effect': 'decision expiry (days_remove)', 'timeout_effect': 'mission timeout',
          'cancel_effect': 'decision cancel', 'option': 'event option choice', 'immediate': 'event fires'}
NEAR = Decimal('0.011')
D = Decimal


# ---------------------------------------------------------------------------- sources

def _git(*args):
    return subprocess.run(['git', *args], cwd=REPO, capture_output=True, check=True).stdout


def listing(rev, prefixes=('common/', 'events/')):
    """Relative paths of every .txt file below the prefixes at rev (None = worktree)."""
    if rev is None:
        base = REPO / MOD
        return sorted({*(str(p.relative_to(base)) for prefix in prefixes for p in (base / prefix).rglob('*.txt')),
                       *(p for p in retired_rule.REMOVED if p.startswith(prefixes))})
    out = _git('ls-tree', '-r', '-z', '--name-only', rev, '--', *(f'{MOD}/{p}' for p in prefixes)).decode()
    return sorted(line[len(MOD) + 1:] for line in out.split('\0') if line.endswith('.txt'))


# Resource-rights registration and the dropped no-op removals (2026-12-23), and the 1980 gate on the first Singapore and
# Hong Kong industry decisions (2026-12-24): a worktree file with exactly these contents
# reads as its RIGHTS_ORACLE text, so the ordinary migrations keep comparing against the contents they approved.
RIGHTS_ORACLE = '3180bee5c1'
# Reviewed balancing of 2026-12-26: files with these contents are compared as they were before it.
BALANCE_ORACLE = 'a4e28fa467'
BALANCE_SHA256 = {
    'common/on_actions/on_startup_defines.txt': '3fc9e6a5b2b72009013907b5cf9ac4560f34b37542e24259c3e4fd89c9ab494f',
    'common/ideas/CWIC_crisis_ideas.txt': '4efc83ab7272193831a080410c7256c283c1a74c4450b6d0de4f637ecfc99814',
    'common/on_actions/CWIC_Economy_Log_on_actions.txt': '9bc747d14d60843d2d1d3ccd1aada190f3ec5e7c0d67e712965ea291797955e1',
    'common/scripted_effects/IC_Economy_Effects.txt': '10c94c2e7d88dd9ae859a915a1a502850dcd5b36d953695511044d12a48e6bbe',
    'common/scripted_effects/IC_FX_Effects.txt': '31da8bc7a1c07029993b70f2538926366828cff927e213784e789ec85632c688',
    'common/scripted_guis/CWIC_crisis_alert_gui.txt': '2e3489bbd631be8296f6be1a5d0c549b51bc59c073f4b9ca10b110697825f944',
    'interface/Finance_Tab.gui': '18eeac9055dfcf7c7a5f2c279a85f18b617f574d663497b98048c144606d996a',
    'common/decisions/arab_league_decisions.txt': '4755b030360629163fbcda831aafbd212ec6672a74624bb256be1e25a99a4a08',
    'common/national_focus/50s_FIN.txt': '97b0d375ec84cbf9fde7552b3e282d794ad4df558d08a789e1e1bd0adfd32481',
    'common/national_focus/50s_JOR.txt': '06c88a943674982f429fe13ae850561d0ee2eabaf7698edbe973d99abaed199b',
    'common/national_focus/CAM_50s.txt': '184a6566c48e2d050f4687136079f80b300eee47f4e5db048cc0dcffc21075e1',
    'common/national_focus/GPLA_1950s.txt': '017b8d59028f74650ebb7d1397b82a97818ead4d126f71b8f5161b1a87929944',
    'common/national_focus/KMT_Burma_50s.txt': 'c36192f756f4e719327a8b7251b03c29c17d474b20fcfe6ce3025ef101e96256',
    'common/national_focus/LIB_50s.txt': 'afe100b9530d94307fc7d441166b48eb0795f138920d4183c8be09c9c339642b',
    'common/national_focus/Lebanon_1950s.txt': '236bd4670be5485f41fcb5947715c1aaacb2ba39dde87d65da3b5f9605e4b13c',
    'common/national_focus/QAT_1950s.txt': '3e71268c582e7461a96acac40b5799500498189b003aa258d93fa5fa8a2e568b',
    'common/national_focus/SOV_Stalin_tree.txt': 'aa04ef332d9cf645a5b2924321f8198ea76fd21f2cb5d988abc0126b1b720057',
    'common/national_focus/SWE_50s.txt': '3bdf7eb3ee6f9cffe1fd9a2f6ac3ef38a1f17449c824a7f37c46b2e09289053a',
    'common/national_focus/Saudi_60s.txt': 'c746c9f3c4e472cfc70fe242145a256f6a3e9970e4d00e4b86e71a43dce5666c',
    'common/national_focus/TIB_KMT_50s.txt': 'bb625e9d57a6f62135e3eaff204f63d6924f7fdedf8c020137ac16da053de0dd',
    'common/national_focus/USA_70s_Diplomacy.txt': 'e3c4169b2c370990866cd16f29e96eacacd9fa5732f75a1ff6cb7baaf85ee701',
    'common/national_focus/WGR_Franke_53.txt': 'b4050b3b18caf0342ee12e0b6d820298bf9241b4448f2c0e006bc52fad0ced59',
    'common/national_focus/WGR_Ollenhauer_53.txt': 'e6873b902c7decb4700714483ab94949e9d5bb60ea03c5856b90d74724ce02d2',
    'common/national_focus/YAN_50s_Victory.txt': 'c0bb8a2d1ff364e207f568c30196e5741e561cc7def7a2ecfd4866eb5a1df04d',
    'common/on_actions/00_on_actions.txt': 'a09e199823f1fcd0dba2be01c203cf00bea7fed50d5e17a64fe42aad6dd3ba2e',
    'common/scripted_effects/IC_Consumer_Goods.txt': '26239b708dcaa19e478670d71728324f11c94c292ecf2fda9f1b4aa5e8016765',
    'common/scripted_effects/IC_Econ_2024.txt': '68a802b105d7452b6465f040fbfabc3723561cd082ebe6b4946e77f0698f7b91',
    'common/scripted_effects/IC_Economic_Scripted_Effects.txt': '3a78472b7d6bcaf744d7590661f3a7b475a8f0111fab9b9dd9b96b7c0c4c556a',
    'common/scripted_effects/IC_Industrial_Pulse.txt': '0dd767116fada3bbac3b632fd4237f8c7fdf41b6f90bbb8d74ed3876e450f955',
    'common/scripted_effects/IC_Inflation_Effect.txt': '668231984ccf738331611afd986b7ccfb1437a24d1c960d253b2d628a6fc8a41',
    'common/scripted_effects/IC_Trade_Scripted_Effects.txt': '0d2a89f3f6f09c7eaca986e8374c4f095c5d644ee9f197253e72ffdd5dceb650',
    'common/scripted_guis/CWIC_Arms_Market.txt': '52d16b5c26b73f87a33e624dd40b66ceb1ec1f28ee457f2d406a406effd6bc50',
    'common/scripted_guis/Finance_Tab.txt': 'af1015890c5d81fabd5bb0d79aaa8d194178e95b7d0b25273225986083459c81',
    'common/scripted_guis/Trade_Finance_Pages.txt': 'a236b3ab5e96fe546fabf9ca8335b15312bbbbc96561893cff4c60b3e043aab3',
    'common/scripted_guis/Trade_Tab.txt': '1dcca2ddb4b3dabeae9639c1c71a7078eef9097b84b1a79fc90b6ce4f3fbfe3e',
    'common/scripted_localisation/Trade_Finance_Pages_scripted_loc.txt': 'aead7385d0e8e1c59a2571cf05a44ae744d180accea990645265efa836fa7908',
    'events/Austrian_Democratic_Republic.txt': '98df250ae20d750629e717a8b64c5c9963aaa828c9008b1bd733b4e453c4e3ff',
    'events/SOV_Stalin.txt': 'f2f76b518058ed3f84d71db178c55c7fc119a26bbe47ca254cd26adec540a99e',
    'events/SovietUnion_Focus_Events.txt': '0e13330f6e7840a2004c19bbf173fc473f7939452887a03abc717500659de077',
    'interface/Trade_Finance_Pages.gui': 'e83af06324305164b72c04e6654c0c1fffc22ec196bf756c12afb60776181e49',
    'interface/Trade_Tab.gui': '6041c26e881d5073b20b3c8c839f70ec534847f5ce7d823b7b52f1301ec79a34',
    'localisation/english/CWIC_MNC_l_english.yml': '47ccb33842fca815b4ec7300731a792b790fc781bcb586247662835dc00a58ee',
    'localisation/english/CWIC_core_l_english.yml': 'be431fedaef1c93c4330939f4e9631505acd7181fda66bbb22e5f270ddba17d0',
    'localisation/english/CWIC_misc_l_english.yml': '4927baec577443c265decf7426f4ac2079bc7174c976eb7800922f5e546671a9',
    'localisation/english/custom_trade_stuff_l_english.yml': '25ff5f7a2f0a68c395fb241126cf61eaf1624dbf7fb1aec62f284abe48ee2655',
    'localisation/english/trade_finance_pages_l_english.yml': '2c4012f1409abbd070a70bc010697dc5170f4deb353b86399899e154cd2f8de4',
    'common/decisions/CWIC_MNC_Targeted_Nationalization.txt': '71a3f3a6fbd68ef6cbae8c1dd36e18514559cdbbe1bdb2c386b34c200ce3f221',
    'common/national_focus/50s_PER.txt': '3ceb093f8e683f88331b73c39aff91e3de997b2ffe0700344efa18c99ef0fc8f',
    'common/national_focus/60s_GHA.txt': '23ba30a5e18cffc6ccaccf955c1cd70808c354e9848c370f447e31cb58e2431a',
    'common/national_focus/60s_LBA.txt': '99999f4dcab4c75e3913cd261df9ef98c893552ceaa71a2ab1a4a96509973b6c',
    'common/national_focus/BAH_1950s.txt': 'd67d00d3d17dcd40cd0ed06460890eac46e51a5a282a092639e6821eba47a6bb',
    'common/national_focus/BFR_60s.txt': 'ed2a470aac000e53f7db832221a02afd4040f83ab38ca1571a3f0ac9639ceb34',
    'common/national_focus/COG_60s.txt': '717b4915f3d97d980646331dedeacc68c5f8572b30c0fc4770e255a7f9d17a69',
    'common/national_focus/COG_70s_Communism.txt': 'c10e1594e65f1e88e01fdc5456410a9943d74cb3ea930210fced8e632013cef9',
    'common/national_focus/Cuba_60s.txt': 'bbfcc677cf344ea639b021a27a8af44065f91175a03d18c1754480355ce1dd69',
    'common/national_focus/EGY_50s.txt': '17c4d2805984ce38af44ddbf63284f5feac69b019913d6f8d933319b7561f7cd',
    'common/national_focus/HUK_50s.txt': 'f8b100a9eae821b46c20b240cfde2943a728ff4c8fba5d7494be5869cda275c7',
    'common/national_focus/IRQ_Qasim.txt': 'cc676c494d1cfdd23d858dae46d8df97e71f64d937bc285dda49393b5bd69e81',
    'common/national_focus/MYR_50s.txt': 'ed36a36556a8cc448f2318e7379d6115b49ee1f8aa6300018e10802294349099',
    'common/national_focus/MZB_60s.txt': 'a2823eb180c89bb16f5e2389730cf408a44898daa12e70a6a4972cf2aa86d2ba',
    'common/national_focus/Need Finished/EGY_1950s_1957_Elections.txt': '8fac0f391cb55c48be6480e72087709625f4d71960f0d3b10550fcf5bcc09e1d',
    'common/national_focus/Need Finished/EGY_1950s_RCC.txt': '2d076e42c7b7c04f9d04c180b6e4a5079e15e23b80b3c7c03f119a3ef1679b78',
    'common/national_focus/SAU_1950s.txt': '869f9ff40703cd100c37c00a7a76f60a4779f57cb8a2f5277f4df9a40bdca1fb',
    'common/national_focus/Trees for 0.35/Costa Rica/COS_1950s.txt': 'ca35daebfebfae5aacbf8c123c7af623d3b0b23dafcee8e87e9c12ff3f19294c',
    'common/on_actions/on_startup.txt': 'f95d4170f87c6c1a1637c9e4328245eb24cb7b8565a6f2bf6a29b36d04d4a06f',
    'common/scripted_effects/CWIC_MNC_Effects.txt': '5d7aa8a15b3d7b8bff0fed2cf1c61af04fca39feef8e6d9c85dbfe1de3a1fa56',
    'common/scripted_effects/CWIC_MNC_Generated_Effects.txt': 'e3736e22ab0a8d513ac97bc6e0f0d476fb8245f83ddd8937b6daf9c921707e5f',
    'common/scripted_effects/IC_scripted_effects.txt': '78a2fc53fb58fe6da47cdf31b2c7a994c79a5dcf03133873aec7f78537d64b5b',
    'common/scripted_effects/IncomeGenerator.txt': 'dfa7408e614cfe587256fa78f8bb4ebefefa62846bd8cb7822897209ebc2fff7',
    'common/scripted_triggers/cwic_mnc_triggers.txt': '3fd252f682395cf98ca316c0eed2b6612a72874ffcddd2f153869b399884b9a0',
    'common/scripted_triggers/cwic_mnc_triggers_generated.txt': 'c6946ddc050e6356c5db0fea888b1582ba46330be39fa527202bb5c3e2d9476a',
    'events/MNC_Events.txt': 'fb67d3f6719e870e8b91913516eae33780c805d8d75563080c08be799204fbfe',
    'interface/Sector_Pages.gui': 'e409e7f8611209f5c9acb4bf783f6c8378a785a353c116a8b2b55a96d49b3301',
}

RIGHTS_SHA256 = {'common/decisions/HOK.txt': '8c8801988dfe96c3623c702e9c142f12587728a57f1075d3ef6e805b9fc5527d',
                 'common/decisions/SGP.txt': '224a3e5046cb751971fd94159d15f047334f638f7b1a9c219502706844985c7f',
                 'common/decisions/SOV.txt': 'a9731a4810bce00372cef63c05f5719e6ee5666682ccc56b73ef2082e3210bb9',
                 'common/national_focus/50s_NGA.txt': '382918eaa1ad09cb29ae3d541d79bdff037df84535f616b9cb21861663781d4c',
                 'common/national_focus/50s_PER.txt': 'ad6e21c0de536c3bfab21fac90732d655380a6c47d962ac634f205b60ff3d239',
                 'common/national_focus/60s_LBA.txt': 'eb93855ea65b976e217de6455d8409de630592a0656adf8983d4c31e91e9f01c',
                 'common/national_focus/COG_60s.txt': 'f9f2878c6b87a49db36226ae3bbfa071a15c9cc2d2e12c8777a6ab0bdd743c76',
                 'common/national_focus/IRQ_Qasim.txt': '25857283455d512516367dabe5b86e708adec3339ef1ace2a14acc8c6add5d98',
                 'common/national_focus/SOV_Stalin_tree.txt': 'aa6d6b7c294f009bd4465a94aa45256248fef710af02c0305916f49dbdc22994',
                 'common/national_focus/SOV_Ustinov.txt': '0c5eb3d9bad4a1a3f6623e024701bef8e52f9b186c0301e4f772dc896600d7c9',
                 'common/scripted_effects/WAR_on_actions_scripted_effects.txt': '30099385ba54ac7bc7ad071e347324f67303c662ca5e2d3abd95f361140c2a92',
                 'events/KMT_China_Events.txt': '3155e8a2b15e051ab28498512cb43dbcbc826968a1a8d0c20b4657537f202645',
                 'events/SWK_events.txt': '65065fd896b43454c3a995c8fed49bd0b56c23821675ff12251975433bc1626f'}

# Reviewed files the oracle lacks (2026-12-25): 1980 starting technologies, no money effect.
ADDED_SHA256 = {
    'common/scripted_effects/CWIC_Education_1980_Generated.txt': '932b5edb366f18a22e471c4b80e15253cb1c705822c9e73908def84d5cb695ef',
    'common/scripted_effects/IC_Steel_Effects.txt': '5827a6851735aa674e11ef94f9252f28e6c4faffcf02719a45f0cf7276138d36',
    'common/buildings/03_extraction_sites.txt': 'de0df21b91598b3c2233ed9fcee429d230868aaa6694ec032b205368c9d2d01d',
    'common/scripted_effects/IC_Extraction_Effects.txt': 'c5af5b64d03f150dd8a77c06f75dfb990a7cc46a15e1790ff7bda53e4c0827f7',
    'common/scripted_effects/IC_Public_Works.txt': '0973bb5a618ea20797198e021ca9ee0f0cef9e7f4ea649c7f58cb64a531d0a5d',
    'common/on_actions/CWIC_industrial_capacity_on_actions.txt': '7934b7ee351f5f15db0cf409bbc850e885e705ea343061d207bd953c1642966c',
    'common/buildings/02_industrial_capacity.txt': '2aa2f769cba2fc29a06686827876211ce611cfc20482637cd659dd1aad5dd196',
    'common/scripted_localisation/Industry_Panel_Scripted_Loc.txt': '87736c9dd7a18eae0612ecfcaef138171fcdc39f5e409ab17da1b2fafd16e8b7',
    'common/scripted_guis/Industry_Panel.txt': '14f1df5393a25c2f058e48084cf66039c85da1053acedb9cbc60a14c51fce484',
    'common/scripted_effects/IC_Industrial_Capacity.txt': 'efa72442fc512b11d34d59add376e68494a5051c0e9d397aca5b9a8aa9ba1b2f',
    'interface/World_Report.gui': 'ee6e4a829f10f6f6b5e8b3a42b6b42df4778fa7161996b6a4aff75b01abe1817',
    'common/scripted_localisation/Sector_Branches_scripted_loc.txt': '99bf159dd83c9f5f681e9c2406492f454f813ef8f1651382b9b082fd199721c5',
    'common/scripted_guis/World_Report.txt': '30c6ac521c09e407db2838879a25455fa5ebdede59d8979945567d33c0d97351',
    'common/scripted_effects/IC_World_Report_Effects.txt': 'c069bd7326831e7f52e1455b69067d568c81f611ded49524ebd59b8e6f1164c2',
    'common/opinion_modifiers/CWIC_ownership_opinion_modifiers.txt': 'e08f962307ab57ff23591bd65f21444361c37df1cf76008c4af80114976e5edc',
    'common/scripted_effects/CWIC_MNC_Seed_1980_Presence.txt': '944cd05462c84d1441450813c1552584fa281b002732baf5c4be28e0311e6a76',
    'common/scripted_effects/IC_Ownership_Effects.txt': 'd02980421323fd20dbe5ad17e801b62b5e3f908cd480a36edb939aa35423704c',
    'events/CWIC_Export_Crops.txt': 'e09800f5ee45f6f1df38c3a5c9def1bc9564c5d597b643d2d352dad374860bfb',
    'common/scripted_triggers/IC_Farming_Triggers.txt': '92a575af2e83a7086b2b23ab60b890b7eccd7fa4c236e6e829c12d177eb8ea0b',
    'common/scripted_effects/IC_Farming_Effects.txt': 'b7f71849e4154c667e2b2fd6a3e726f8c0155b56367eec81d41578c043ca83f6',
    'events/CWIC_Economic_Eras.txt': '540c9147d22bd81d0731d5dd50abd71206b44d8d2f990b9375c66dbc0f875fba',
    'common/scripted_effects/IC_Eras_Effects.txt': 'a2a0e4a427ee2fe7e7be251207dde73206b982c51178ac10ef6e0568686e1f54',
    'common/scripted_triggers/IC_Eras_Triggers.txt': '10604bec3e1c4772b029a6549a4c14fc4237a3b8c30ac59403ee031fc5d2d88d',
    'common/scripted_effects/IC_Projects_Effects.txt': '7a21a2f9dc559fbef18764f436e6f75141f60aef9b3f90695e4a15601fa08fa3',
    'common/scripted_triggers/IC_Econ_Triggers.txt': '335143a294004c86cbb09a652b1b7a072147a69b5939d4d6237887757d6db58a',
    'common/scripted_guis/Sector_Pages.txt': '4c6a4ad5f7559da917c904ad3556de3d2d43af45833c4b43747a56f8d0d64702',
    'common/scripted_localisation/Sector_Pages_scripted_loc.txt': '746ad530e94b083f168796b0c3e0640b329ef24a77fe8ff5a54c72d666d6a8f4',
    'common/scripted_effects/IC_Arms_Gift_Models.txt': '5dfe95e647ba2358cce4e29575282992a597844acf4e4a4c934516eda5fb7a59',
    'common/scripted_effects/IC_Econ_2024.txt': '20b61ba0a919b7b27cabc60d42988fd2934b1e90c9b23e6c49e00f8b505a455a',
    'common/opinion_modifiers/CWIC_arms_opinion_modifiers.txt': 'c3626d1c49f56a192c78fbd16c6a7e84c6a36c771c610291631cecd3e8ae6294',
    'common/ai_strategy/CWIC_arms_market.txt': '36fa54c7727a649b3b1032bc5e40251735a2b7cb510aa4cd20a93f8bce742918',
    'common/scripted_effects/IC_Arms_Catalogue.txt': '0ebba4cbbb0c5dccd3664029571dc4f204af1ed497e4f11ed8c4c2c7e399894a',
    'common/scripted_triggers/IC_Arms_Catalogue_Triggers.txt': '98d7ad5af2150b159a7e634a80abe46a12695e71bea3fbef72246e166700d020',
    'common/scripted_triggers/diplomacy_scripted_triggers.txt': '5a68f515178647283245d2d356ce0bfd5220f3474564a12ec320bf96be53c3a7',
    'common/scripted_effects/IC_Arms_Effects.txt': 'aeba77134f40a346e1e32ca8f6ac70861dea6a422d0b8075d7509c79ec13c369',
    'common/scripted_guis/CWIC_Arms_Market.txt': '84c3e34e0b06adb733d27fa20aa47b391d4e9fbe7f52cae63cbf26c8254acddb',
    'common/scripted_localisation/CWIC_Arms_Market_scripted_loc.txt': '96d104e219219b438b564034f5c8761949fa905fc494260ce27718bc12ec565b',
    'common/scripted_localisation/IC_Arms_Names_scripted_loc.txt': '76e025df12e7d62a81401c8d080f9cb1daa8fb28be7046860db6c97ce2a9a32f',
    'common/scripted_effects/CWIC_civil_bookmark_research.txt': '2ecd7d0b2b22b5e1cadff573eee62ae5118eb5398246fc351c9058c9e577f77a'}


# Timed flags in these files lacked `value = 1`, so the engine never set them. The added value is approved and removed before comparing.
TIMED_FLAG_FILES = {
    'common/decisions/CENTO_decisions.txt',
    'common/decisions/IC_Influence.txt',
    'common/decisions/Malayan_Emergency.txt',
    'common/decisions/SEATO_decisions.txt',
    'common/decisions/UNCOM_decisions.txt',
    'common/decisions/VIE.txt',
    'common/national_focus/50s_PER.txt',
    'common/national_focus/INO_50s.txt',
    'common/national_focus/PRC_60s_Shared_Focuses.txt',
    'common/national_focus/ROC_50s.txt',
    'common/national_focus/VIE_50s_Economy_CD.txt',
    'common/on_actions/00_on_actions.txt',
    'common/scripted_effects/Burma_Effects.txt',
    'common/scripted_effects/COMECON_Effects.txt',
    'common/scripted_effects/CWIC_company_compatibility.txt',
    'common/scripted_effects/IC_Inflation_Effect.txt',
    'common/scripted_effects/IC_Malaya_Effects.txt',
    'common/scripted_effects/Indochina_Test_Effects.txt',
    'common/scripted_effects/Indochina_Theater_Effects.txt',
    'common/scripted_effects/NATO_scripted_effects.txt',
    'common/scripted_effects/PRC_60s_rework_effects.txt',
    'events/FIN_1990s.txt',
    'events/SOV_BERMAL_Accords.txt',
    'events/Summer_Olympics.txt',
    'events/Winter_Olympics.txt',
    'events/prc.txt',
}
TIMED_FLAG = re.compile(r'(\bset_\w+_flag\s*=\s*\{(?! flag = Recent_MLA_State_Decision )[^{}]*?\bdays\s*=\s*[^\s#}]+) value = 1')


def read_many(rev, paths):
    """{path: text} with the BOM and the scripted gift charges removed, read in one git cat-file batch."""
    if rev is None:
        texts = {p: arms_gifts.strip(retired_rule.read(p).decode('utf-8', errors='replace').removeprefix('\ufeff')
                                     .replace('\r\n', '\n')) for p in paths}
        texts.update({p: TIMED_FLAG.sub(r'\1', texts[p]) for p in TIMED_FLAG_FILES & texts.keys()})
        balanced = [p for p in paths if BALANCE_SHA256.get(p) == hashlib.sha256(texts[p].encode()).hexdigest()]
        if balanced:
            texts.update({p: arms_gifts.strip(t) for p, t in read_many(BALANCE_ORACLE, balanced).items()})
        approved = [p for p in paths if RIGHTS_SHA256.get(p) == hashlib.sha256(texts[p].encode()).hexdigest()]
        if approved:
            texts.update(read_many(RIGHTS_ORACLE, approved))
        return texts
    request = ''.join(f'{rev}:{MOD}/{p}\n' for p in paths).encode()
    raw = subprocess.run(['git', 'cat-file', '--batch'], cwd=REPO, input=request, capture_output=True,
                         check=True).stdout
    texts, position = {}, 0
    for path in paths:
        end = raw.index(b'\n', position)
        size = int(raw[position:end].split()[2])
        body = raw[end + 1:end + 1 + size]
        position = end + 2 + size
        texts[path] = body.decode('utf-8', errors='replace').removeprefix('\ufeff').replace('\r\n', '\n')
    return texts


class Mod:
    """Parsed files at one revision, loaded on demand."""

    def __init__(self, rev):
        self.rev = rev
        self.paths = listing(rev)
        self.texts = read_many(rev, self.paths)
        self._parsed = {}

    def parse(self, path):
        if path not in self._parsed:
            self._parsed[path] = parse(self.texts[path])
        return self._parsed[path]

    def line(self, path, offset):
        return self.texts[path].count('\n', 0, offset) + 1


def literal_lines(text):
    """Line numbers of literal calls, comments removed."""
    text = re.sub(r'#[^\n]*', '', text)
    return [text.count('\n', 0, m.start()) + 1 for m in CALL.finditer(text)]


# ---------------------------------------------------------------------------- tree helpers

def walk(items, path=()):
    for item in items:
        yield item, path
        if isinstance(item[2], list):
            yield from walk(item[2], path + (item,))


def number(token):
    try:
        return D(token)
    except (InvalidOperation, TypeError):
        return None


def assignment(item):
    """(variable, value) of a set/add/multiply... block in either short or var/value form."""
    body = item[2]
    if not isinstance(body, list):
        return None, None
    var = first(body, 'var')
    if var is not None:
        return var, first(body, 'value')
    plain = [(k, v) for k, _, v, _ in body if not isinstance(v, list)]
    return plain[0] if len(plain) == 1 else (None, None)


OPS = {'set_temp_variable': '=', 'set_variable': '=', 'add_to_temp_variable': '+', 'add_to_variable': '+',
       'subtract_from_temp_variable': '-', 'subtract_from_variable': '-', 'multiply_temp_variable': '*',
       'multiply_variable': '*', 'divide_temp_variable': '/', 'divide_variable': '/',
       'clamp_temp_variable': 'clamp', 'round_temp_variable': 'round'}


def amount_ops(path, item, variable):
    """Operations on the amount variable that precede the call, innermost block outwards.

    Stops at the first assignment; returns (ops oldest first, found_assignment)."""
    ops = []
    chain = list(path) + [item]
    for depth in range(len(chain) - 1, -1, -1):
        node = chain[depth]
        siblings = chain[depth - 1][2] if depth else None
        if siblings is None:
            break
        index = next(i for i, s in enumerate(siblings) if s is node)
        for sibling in reversed(siblings[:index]):
            op = OPS.get(sibling[0])
            if op is None:
                continue
            var, value = assignment(sibling)
            if var != variable and not (op == 'clamp' and first(sibling[2], 'var') == variable):
                continue
            ops.append((op, value))
            if op == '=':
                return list(reversed(ops)), True
    return list(reversed(ops)), False


def evaluate(ops, sign):
    """Numeric D amount (signed, receipt positive) or None, and a readable formula."""
    formula = ' '.join(f'{op}{value}' for op, value in ops) or 'set by caller'
    if not ops or ops[0][0] != '=':
        return None, formula
    total = number(ops[0][1])
    for op, value in ops[1:]:
        n = number(value)
        if total is None or n is None or op not in '+-*/':
            return None, formula
        total = {'+': total + n, '-': total - n, '*': total * n, '/': total / n if n else None}[op]
    return (None if total is None else total * sign), formula


def direction(amount, ops, sign):
    if amount is not None:
        return 'debit' if amount < 0 else 'receipt' if amount > 0 else 'zero'
    negative = sum(1 for op, value in ops if op == '*' and value in ('-1', '-1.0'))
    if ops and ops[0][0] == '=' and str(ops[0][1]).startswith('-'):
        negative += 1
    effective = (negative % 2 == 1) != (sign < 0)
    return 'debit' if effective else 'receipt?'


# ---------------------------------------------------------------------------- gates

def money_relations(items, triggers, negated=False, seen=()):
    """Every currentMoney comparison under a trigger block: (operator, value, negated, via)."""
    found = []
    for key, operator, value, _ in items:
        if key in ('NOT', 'NOR') and isinstance(value, list):
            found += money_relations(value, triggers, not negated, seen)
        elif key == 'check_variable' and isinstance(value, list):
            var = first(value, 'var')
            if var is not None:
                if 'currentMoney' in var:
                    compare = first(value, 'compare', 'greater_than_or_equals')
                    found.append((compare, first(value, 'value'), negated, var))
            else:
                for k, op, v, _ in value:
                    if k and 'currentMoney' in k:
                        found.append((op, v, negated, k))
        elif key in triggers and value == 'yes' and key not in seen:
            found += [(op, v, negated ^ n, f'{key}') for op, v, n, _ in
                      money_relations(triggers[key], triggers, False, seen + (key,))]
        elif isinstance(value, list) and key not in ('ai_will_do', 'ai_chance'):
            found += money_relations(value, triggers, negated, seen)
    return found


def relation(relations, debit):
    """Strongest cash relation of a gate set to a positive debit."""
    if not relations:
        return 'missing'
    labels = []
    for op, value, negated, _ in relations:
        threshold = number(value)
        positive = {('>', False), ('<', True), ('greater_than', False), ('less_than', True),
                    ('greater_than_or_equals', False), ('>=', False)}
        if (op, negated) not in positive and not (op == '=' and not negated):
            labels.append('negative-test')
            continue
        strict = (op, negated) in {('>', False), ('greater_than', False)}
        kind = 'strict' if strict else 'inclusive'
        if threshold is None:
            labels.append(f'{kind}-variable:{value}')
        elif debit is None:
            labels.append(f'{kind}-unpriced:{threshold}')
        elif threshold == debit:
            labels.append(f'{kind}-equal')
        elif threshold > debit:
            labels.append(f'{kind}-above:{threshold}')
        elif debit - threshold <= NEAR:
            labels.append(f'{kind}-near-below:{threshold}')
        else:
            labels.append(f'{kind}-below:{threshold}')
    return ';'.join(sorted(set(labels)))


# ---------------------------------------------------------------------------- localisation

PRICE = re.compile(r'\$?\s*(\d+(?:[.,]\d+)?)\s*(billion|million|bil|mil|B|M|bn)\b', re.I)


def english(rev):
    """Key -> text for every English localisation line (first definition wins)."""
    if rev is None:
        base = REPO / MOD / 'localisation/english'
        paths = sorted(str(p.relative_to(REPO / MOD)) for p in base.rglob('*.yml'))
    else:
        out = _git('ls-tree', '-r', '--name-only', rev, '--', f'{MOD}/localisation/english').decode()
        paths = [line[len(MOD) + 1:] for line in out.splitlines() if line.endswith('.yml')]
    texts = read_many(rev, paths)
    table = {}
    for text in texts.values():
        for m in re.finditer(r'^\s*([\w.\-]+):\d*\s*"(.*)"', text, re.M):
            table.setdefault(m.group(1), m.group(2))
    return table


def tooltip_prices(keys, loc):
    found = set()
    for key in keys:
        for m in PRICE.finditer(loc.get(key, '')):
            value = D(m.group(1).replace(',', '.'))
            found.add(value / 1000 if m.group(2).lower().startswith('m') else value)
    return sorted(found)


# ---------------------------------------------------------------------------- containers

def scripted_triggers(mod):
    table = {}
    for path in mod.paths:
        if path.startswith(TRIGGERS_DIR):
            for key, _, value, _ in mod.parse(path):
                if isinstance(value, list):
                    table.setdefault(key, value)
    return table


def scripted_effects(mod):
    table = {}
    for path in mod.paths:
        if path.startswith(EFFECTS_DIR):
            for key, _, value, offset in mod.parse(path):
                if isinstance(value, list):
                    table.setdefault(key, (path, value, offset))
    return table


def container(path, chain):
    """(kind, container item, block item, option item or None) for a posting site path."""
    if path.startswith('common/national_focus/'):
        focus = next((n for n in chain if n[0] in ('focus', 'shared_focus')), None)
        if focus is None:
            return 'focus', chain[0], chain[1] if len(chain) > 1 else chain[0], None
        block = chain[chain.index(focus) + 1] if chain.index(focus) + 1 < len(chain) else focus
        return 'focus', focus, block, None
    if path.startswith('common/decisions/'):
        return 'decision', chain[1], chain[2] if len(chain) > 2 else chain[1], None
    if path.startswith('events/'):
        event = chain[0]
        block = chain[1] if len(chain) > 1 else event
        return 'event', event, block, block if block[0] == 'option' else None
    return 'effect', chain[0], chain[0], None


def container_id(kind, node):
    if kind in ('focus', 'event'):
        return first(node[2], 'id', node[0])
    return node[0]


def ai_weight(kind, node, option):
    if kind == 'event':
        block = first(option[2], 'ai_chance') if option else None
    else:
        block = first(node[2], 'ai_will_do')
    if block is None:
        return 'none'
    if not isinstance(block, list):
        return f'base {block}'
    base = first(block, 'base', first(block, 'factor', '?'))
    zeros = sum(1 for k, _ in walk(block) if k[0] == 'factor' and number(k[2]) == 0)
    upkeep = any(k[0] == 'cwic_can_afford_upkeep' for k, _ in walk(block))
    cash = any('currentMoney' in render([k]) for k, _ in walk(block) if k[0] == 'check_variable')
    return (f'base {base}' + (f' zero-factors {zeros}' if zeros else '') + (' upkeep' if upkeep else '')
            + (' cash' if cash else ''))


def repeat(kind, node, event_info):
    body = node[2]
    if kind == 'decision':
        parts = [f'{k} {first(body, k)}' for k in ('fire_only_once', 'days_re_enable', 'days_remove')
                 if first(body, k) is not None]
        return ' '.join(parts) or 'fire_only_once no(default)'
    if kind == 'event':
        return ' '.join(f'{k} {first(body, k)}' for k in ('is_triggered_only', 'fire_only_once')
                        if first(body, k) is not None) or 'mtth'
    if kind == 'focus':
        return 'once per tree'
    return ''


def rewards(block_items, skip):
    keys = []
    for key, _, value, _ in block_items:
        if key in skip or key in OPS or key in ('custom_effect_tooltip', 'hidden_effect', 'name', 'trigger',
                                                'ai_chance', 'ai_will_do', 'log'):
            continue
        if key and key not in keys:
            keys.append(key)
    return keys


def gates(kind, node, option, triggers, chain):
    blocks = []
    keys = GATE_KEYS[kind]
    for key in keys:
        block = first(node[2], key)
        if isinstance(block, list):
            blocks.append((key, block))
    if kind == 'event':
        trigger = first(node[2], 'trigger')
        if option is not None and isinstance(first(option[2], 'trigger'), list):
            blocks.append(('option.trigger', first(option[2], 'trigger')))
        if not isinstance(trigger, list):
            blocks = [b for b in blocks if b[0] != 'trigger']
    for item in chain:
        if item[0] in ('if', 'else_if') and isinstance(first(item[2], 'limit'), list):
            blocks.append((f'{item[0]}.limit', first(item[2], 'limit')))
    relations = []
    for _, block in blocks:
        relations += money_relations(block, triggers)
    return [name for name, _ in blocks], relations


# ---------------------------------------------------------------------------- census

def assign_queue(path, definition):
    if (path, definition) in EXCLUDED:
        return EXCLUDED[(path, definition)]
    for prefix, queue in SEPARATE:
        if path.startswith(prefix):
            return queue
    return None


def reachable_effects(mod, effects):
    """Scripted effects reached from focuses, events or decisions, with their entry files and names."""
    calls = collections.defaultdict(set)
    for path in mod.paths:
        if not (path.startswith(SCOPE_DIRS) or path.startswith(EFFECTS_DIR) or path.startswith(OTHER_ENTRIES)):
            continue
        if path.startswith(OTHER_ENTRIES):
            for (name, _, v, offset), chain in walk(mod.parse(path)):
                if name in effects and v == 'yes':
                    label = 'gui' if 'scripted_guis' in path else 'on_action'
                    calls[name].add(('entry', f'{label}:{Path(path).stem}:{chain[-1][0] if chain else ""}'))
            continue
        if path.startswith(EFFECTS_DIR):
            for key, _, value, _ in mod.parse(path):
                if isinstance(value, list):
                    for (name, _, v, _), _ in walk(value):
                        if name in effects and v == 'yes':
                            calls[name].add(('effect', key))
            continue
        for (name, _, v, offset), chain in walk(mod.parse(path)):
            if name in effects and v == 'yes':
                kind, node, _, _ = container(path, list(chain) + [(name, '=', v, offset)])
                calls[name].add(('entry', f'{kind}:{container_id(kind, node)}'))
    entries = {}

    def resolve(name, seen):
        if name in seen:
            return set()
        found = set()
        for kind, ref in calls.get(name, ()):
            found |= {ref} if kind == 'entry' else resolve(ref, seen | {name})
        return found

    for name in effects:
        reached = resolve(name, frozenset())
        if reached:
            entries[name] = sorted(reached)
    return entries


def event_references(mod):
    """Event IDs referenced by any script (caller check for triggered-only events)."""
    refs = collections.Counter()
    pattern = re.compile(r'\b(?:country_event|news_event|state_event)\s*=\s*(?:\{[^{}]*?\bid\s*=\s*)?([\w.]+)')
    for path, text in mod.texts.items():
        for m in pattern.finditer(re.sub(r'#[^\n]*', '', text)):
            refs[m.group(1)] += 1
    return refs


def focus_trees(mod):
    """Focus file -> (tree id, assignment) where assignment is load_focus_tree references or country factor."""
    loaded = set()
    pattern = re.compile(r'load_focus_tree\s*=\s*(?:\{[^{}]*?\btree\s*=\s*)?(\w+)')
    for text in mod.texts.values():
        loaded.update(pattern.findall(re.sub(r'#[^\n]*', '', text)))
    trees = {}
    for path in mod.paths:
        if path.startswith('common/national_focus/'):
            for key, _, value, _ in mod.parse(path):
                if key == 'focus_tree' and isinstance(value, list):
                    country = first(value, 'country')
                    factor = first(country, 'factor') if isinstance(country, list) else None
                    tid = first(value, 'id')
                    status = ('loaded' if tid in loaded else
                              'country-factor' if number(factor) not in (None, D(0)) or
                              (isinstance(country, list) and values(country, 'modifier')) else 'unassigned')
                    trees[path] = (tid, status)
    return trees


def sites(mod, rows):
    """Every literal call of cwic_change_money or a pass-through wrapper, with its queue."""
    ordinary = {(r['file'], r['offset']) for r in rows}
    found = []
    for path in mod.paths:
        if not any(name in mod.texts[path] for name in POSTING):
            continue
        for (name, _, value, offset), chain in walk(mod.parse(path)):
            if name not in POSTING or value != 'yes':
                continue
            line = mod.line(path, offset)
            definition = chain[0][0] if chain else ''
            if path.startswith('common/decisions/') and len(chain) > 1:
                definition = chain[1][0]
            if (path, offset) in ordinary:
                queue = 'ordinary'
            elif path.startswith(EFFECTS_DIR) and definition in WRAPPERS:
                queue = 'pass-through wrapper definition'
            else:
                queue = assign_queue(path, definition) or ('scripted effect without caller'
                                                           if path.startswith(EFFECTS_DIR) else 'unclassified')
            found.append({'file': path, 'line': line, 'definition': definition, 'posting': name, 'queue': queue})
    return found


def census(rev=ORACLE, mod=None, loc=None):
    mod = mod or Mod(rev)
    if loc is None:
        loc = english(rev)
    triggers = scripted_triggers(mod)
    effects = scripted_effects(mod)
    reached = reachable_effects(mod, effects)
    events = event_references(mod)
    trees = focus_trees(mod)
    rows = []
    for path in mod.paths:
        text = mod.texts[path]
        in_scope = path.startswith(SCOPE_DIRS)
        if not in_scope and not path.startswith(EFFECTS_DIR):
            continue
        if not any(name in text for name in POSTING):
            continue
        parsed = mod.parse(path)
        for item, chain in walk(parsed):
            name, _, value, offset = item
            if name not in POSTING or value != 'yes' or not chain:
                continue
            chain = list(chain)
            kind, node, block, option = container(path, chain)
            ident = container_id(kind, node)
            if kind == 'effect':
                if ident in WRAPPERS or ident not in reached or assign_queue(path, ident):
                    continue
            if (path, ident) in EXCLUDED or (in_scope and assign_queue(path, ident)):
                continue
            variable, sign = POSTING[name]
            ops, assigned = amount_ops(chain, item, variable)
            amount, formula = evaluate(ops, sign)
            direct = direction(amount, ops, sign)
            inner = chain[chain.index(block) + 1:] if block in chain else chain[1:]
            scope = [n[0] for n in inner if n[0] not in CONTROL and not number(n[0]) and n[0] != 'limit']
            hidden = any(n[0] == 'hidden_effect' for n in chain) or name in HIDDEN_WRAPPERS
            preview_only = any(n[0] == 'effect_tooltip' for n in chain)
            conditional = [n[0] for n in inner if n[0] in ('if', 'else_if', 'else', 'random_list') or number(n[0])]
            parent = chain[-1][2]
            tips = [v for k, _, v, _ in parent if k == 'custom_effect_tooltip' and not isinstance(v, list)]
            tips += [v for k, _, v, _ in (option or block)[2] if k == 'custom_effect_tooltip'
                     and not isinstance(v, list) and v not in tips]
            gate_names, relations = gates(kind, node, option, triggers, chain)
            debit = -amount if amount is not None and amount < 0 else None
            cash = relation(relations, debit) if direct == 'debit' else ''
            pp = first(node[2], 'cost') if kind in ('decision', 'focus') else None
            alternatives = ''
            if kind == 'event':
                options = values(node[2], 'option')
                paying = [i for i, o in enumerate(options) if any(k[0] in POSTING for k, _ in walk(o))]
                index = next((i for i, o in enumerate(options) if o is option[2]), None) if option else None
                alternatives = f'{len(options)} options, paying {paying}, this {index}'
            flags = []
            if preview_only:
                flags.append('preview-only')
            if not assigned:
                flags.append('amount-from-caller')
            if amount is None and assigned:
                flags.append('variable-amount')
            if hidden and not tips:
                flags.append('hidden-no-price')
            if conditional:
                flags.append('conditional')
            prices = tooltip_prices(tips, loc)
            if prices and amount is not None and abs(amount) not in prices:
                flags.append('price-text-mismatch')
            ai = ai_weight(kind, node, option)
            if kind == 'event' and first(node[2], 'is_triggered_only') == 'yes' and not events.get(ident):
                flags.append('no-caller')
            if kind == 'focus':
                tree = trees.get(path, (None, 'no-tree'))
                if tree[1] == 'unassigned':
                    flags.append('tree-unassigned')
            if direct == 'debit' and cash == 'missing':
                flags.append('no-cash-gate')
            labels = cash.split(';')
            if any(re.match(r'(strict|inclusive)-below', label) for label in labels):
                flags.append('gate-below-debit')
            if any('near-below' in label for label in labels):
                flags.append('gate-near-below-debit')
            if 'inclusive' in cash:
                flags.append('gate-inclusive')
            if re.search(r'debug', path + ident, re.I):
                flags.append('debug')
            scope_text = '/'.join(scope) or 'ROOT'
            preview = ('tooltip-only' if preview_only else 'hidden' + (':custom' if tips else ':none') if hidden
                       else 'helper line' + (' + custom' if tips else ''))
            row = {'file': path, 'line': mod.line(path, offset), 'offset': offset, 'kind': kind, 'container': ident,
                   'block': block[0], 'option': first(option[2], 'name', '') if option else '',
                   'timing': TIMING.get(block[0], block[0] if kind != 'effect' else 'via entries'),
                   'scope': scope_text, 'payer': scope_text if direct == 'debit' else '',
                   'recipient': scope_text if direct.startswith('receipt') else '', 'preview': preview,
                   'posting': name, 'amount': amount, 'formula': formula,
                   'direction': direct, 'hidden': hidden, 'conditional': '/'.join(conditional),
                   'tooltips': tips, 'tooltip_d': prices, 'gates': gate_names, 'cash_gate': relations,
                   'cash_relation': cash, 'pp_cost': pp, 'ai': ai, 'repeat': repeat(kind, node, events),
                   'alternatives': alternatives, 'rewards': rewards(block[2] if block is not node else [], ()),
                   'entries': reached.get(ident, []) if kind == 'effect' else [], 'flags': flags,
                   'source': render([node])}
            rows.append(row)
    pair_transfers(rows)
    for number_, row in enumerate(sorted(rows, key=lambda r: (r['file'], r['line'])), 1):
        row['id'] = number_
        row['class'] = classify(row)
        row['batch'] = batch(row)
        row['subbatch'] = subbatch(row)
    return sorted(rows, key=lambda r: r['id'])


def pair_transfers(rows):
    """Mark debit/receipt legs in the same container block paid by different scopes."""
    groups = collections.defaultdict(list)
    for row in rows:
        groups[(row['file'], row['container'], row['block'], row['option'])].append(row)
    for group in groups.values():
        scopes = {(r['scope'], r['direction']) for r in group}
        debits = {s for s, d in scopes if d == 'debit'}
        receipts = {s for s, d in scopes if d.startswith('receipt')}
        if debits and receipts and debits != receipts:
            for row in group:
                row['flags'].append('paired-legs')


def classify(row):
    flags, kind, block, direct = row['flags'], row['kind'], row['block'], row['direction']
    if 'preview-only' in flags:
        return 'preview only'
    if 'debug' in flags:
        return 'debug grant' if direct.startswith('receipt') else 'debug'
    if 'paired-legs' in flags:
        return 'paired transfer'
    if direct.startswith('receipt'):
        return 'grant/receipt'
    if direct == 'zero':
        return 'zero'
    own_tag = re.fullmatch(r'[A-Z]{3}', row['scope']) and row['container'].startswith(row['scope'])
    other_payer = row['scope'] != 'ROOT' and not row['scope'].startswith('ROOT') and not own_tag
    if kind == 'effect':
        return 'effect debit (by entry)'
    if other_payer:
        return 'imposed debit (other payer)'
    if kind == 'decision':
        if block in ('complete_effect', 'select_effect'):
            return 'elective decision purchase'
        return 'decision obligation (' + block + ')'
    if kind == 'focus':
        if block == 'completion_reward':
            return 'focus completion cost'
        return 'focus obligation (' + block + ')'
    if kind == 'event':
        if row['container'] in PAYER_ONLY_NEWS:
            return 'compulsory event (payer sees only this option)'
        if row['option']:
            info = re.match(r'(\d+) options, paying \[(.*)\]', row['alternatives'])
            count, paying = int(info.group(1)), [p for p in info.group(2).split(', ') if p]
            if count == 1:
                return 'compulsory event (single option)'
            if len(paying) == count:
                return 'compulsory event (every option pays)'
            return 'elective event option (free alternative)'
        return 'compulsory event (' + row['block'] + ')'
    return 'special'


SPACE = {'cwic_space_launch_satellite', 'cwic_space_launch_crewed', 'cwic_space_launch_probe',
         'cwic_space_joint.1'}
# News the payer sends itself; its free options are triggered for other viewers only (batch 3 review, 2026-12-18).
PAYER_ONLY_NEWS = {'flavor80.8', 'flavorjap.2', 'flavorjap.5', 'flavorjap.11'}
RELIGION = ('common/national_focus/SWK_RAJ_50s.txt', 'common/national_focus/GPLA_1950s.txt')


def batch(row):
    cls = row['class']
    if row['container'] in SPACE:
        return '1 space'
    if cls in ('grant/receipt', 'debug grant', 'debug', 'preview only', 'zero'):
        return 'keep'
    if cls == 'paired transfer' or cls.startswith('imposed'):
        return 'separate transfers'
    if cls == 'elective decision purchase':
        return '2 decisions'
    if cls == 'elective event option (free alternative)':
        return '3 event options'
    if cls.startswith('compulsory event'):
        return '5 compulsory events'
    if cls.startswith('focus'):
        return '4 focuses'
    if cls.startswith('decision obligation'):
        return '6 decision obligations'
    return '7 effects and special'


# Batch 2 split by file group: (sub-batch, file test), first match wins.
SUBBATCHES = (('2a rgo development', lambda f: f.startswith('common/decisions/rgo_development_')),
              ('2b vie', lambda f: f == 'common/decisions/VIE.txt'),
              ('2c jap', lambda f: f == 'common/decisions/JAP_decisions.txt'),
              ('2d generic and influence', lambda f: f in ('common/decisions/_generic_decisions.txt',
                                                           'common/decisions/IC_Influence.txt')),
              ('2e country decisions', lambda f: True))


def subbatch(row):
    if row['batch'] != '2 decisions':
        return ''
    return next(name for name, test in SUBBATCHES if test(row['file']))


# ---------------------------------------------------------------------------- batch 1: space

SPACE_DECISIONS = 'common/decisions/space_race_decisions.txt'
SPACE_EFFECTS = 'common/scripted_effects/CWIC_space_race_effects.txt'
SPACE_PROJECTS = 'common/special_projects/projects/cwic_space_special_projects.txt'
JOINT_EVENTS = 'events/CWIC_space_joint_events.txt'


def space(mod):
    """Launch prices, writers, gates, preview and AI weights, and the joint-mission options."""
    prices = collections.defaultdict(list)
    for (key, _, value, offset), chain in walk(mod.parse(SPACE_PROJECTS)):
        if key in ('set_variable', 'multiply_variable') and isinstance(value, list):
            var, amount = assignment((key, '=', value, offset))
            if var and var.startswith('cwic_space_cost_'):
                project = chain[0][0] if chain else ''
                prices[var].append((key, amount, project, mod.line(SPACE_PROJECTS, offset)))
    effects = dict((k, v) for k, _, v, _ in mod.parse(SPACE_EFFECTS) if isinstance(v, list))
    halving = sorted(var for (k, _, v, o), _ in walk(effects['cwic_space_reusable_launches'])
                     if k == 'multiply_variable' for var, amount in [assignment((k, '=', v, o))] if amount == '0.5')
    reusable_callers = [mod.line(SPACE_PROJECTS, o) for (k, _, v, o), _ in walk(mod.parse(SPACE_PROJECTS))
                        if k == 'cwic_space_reusable_launches' and v == 'yes']
    launches = {}
    category = first(mod.parse(SPACE_DECISIONS), 'space_missions')
    for name in ('cwic_space_launch_satellite', 'cwic_space_launch_crewed', 'cwic_space_launch_probe'):
        body = first(category, name)
        launches[name] = {'allowed': render(first(body, 'allowed')), 'visible': render(first(body, 'visible')),
                          'cost_trigger': render(first(body, 'custom_cost_trigger')),
                          'cost_text': first(body, 'custom_cost_text'), 'cost': first(body, 'cost'),
                          'repeat': (first(body, 'fire_only_once'), first(body, 'days_re_enable')),
                          'complete': render(first(body, 'complete_effect')),
                          'ai': render(first(body, 'ai_will_do'))}
    event = next(v for k, _, v, _ in mod.parse(JOINT_EVENTS) if k == 'country_event'
                 and first(v, 'id') == 'cwic_space_joint.1')
    options = [{'name': first(o, 'name'), 'trigger': render(first(o, 'trigger') or []),
                'body': render([i for i in o if i[0] not in ('name', 'ai_chance')]),
                'ai': render(first(o, 'ai_chance') or [])} for o in values(event, 'option')]
    senders = joint_senders(mod)
    pay = render(effects['cwic_space_pay_launch'])
    return {'prices': {k: sorted(v) for k, v in prices.items()}, 'halving': halving,
            'reusable_callers': reusable_callers, 'launches': launches, 'pay_launch': pay,
            'joint': {'header': render([i for i in event if i[0] != 'option']), 'options': options,
                      'senders': senders}}


def joint_senders(mod):
    pattern = re.compile(r'country_event[ \t]*=[ \t]*\{[ \t]*id[ \t]*=[ \t]*cwic_space_joint\.1\b')
    found = []
    for path in mod.paths:
        text = re.sub(r'#[^\n]*', '', mod.texts[path])
        if 'cwic_space_joint.1' in text:
            found += [f'{path}:{text.count(chr(10), 0, m.start()) + 1}' for m in pattern.finditer(text)]
    return sorted(found)


# ---------------------------------------------------------------------------- batch 1 compare

BATCH_ONE_FILES = (SPACE_DECISIONS, SPACE_EFFECTS, JOINT_EVENTS)
SPACE_LOCALISATION = 'localisation/english/CWIC_space_race_l_english.yml'
UNFUNDED_JOINT = ('cwic_space_unfunded_joint_tt',
                  'If we cannot pay when we answer, we stay out of the programme.')
PAID = 'check_variable = { cwic_elective_paid = 1 }'
APPROVED_PAY_LAUNCH = 'set_temp_variable = { cwic_elective_cost = cwic_space_launch_cost } cwic_try_elective_spend = yes'
JOINT_AI_FACTOR = 'modifier = { factor = 0 NOT = { check_variable = { currentMoney > 0.5 } } }'


def expected_launch(old):
    """Approved launch decision fields built from the oracle (approved 2026-12-17)."""
    head, rewards = old['complete'].split(' cwic_space_pay_launch = yes ')
    variable = head.split('cwic_space_launch_cost = ')[1].split(' ')[0]
    return {**old, 'cost_trigger': f'check_variable = {{ currentMoney > {variable} }}',
            'complete': f'{head} effect_tooltip = {{ {rewards} }} hidden_effect = {{ cwic_space_pay_launch = yes '
                        f'if = {{ limit = {{ {PAID} }} {rewards} }} }}'}


def expected_joint_option(old):
    price, legacy = old['body'].split(' hidden_effect = { set_temp_variable = { money_change_temp = -0.5 } '
                                      'cwic_change_money = yes } ')
    return {**old, 'body': f'{price} effect_tooltip = {{ {legacy} }} custom_effect_tooltip = {UNFUNDED_JOINT[0]} '
                           f'hidden_effect = {{ set_temp_variable = {{ cwic_elective_cost = 0.5 }} '
                           f'cwic_try_elective_spend = yes if = {{ limit = {{ {PAID} }} {legacy} }} }}',
            'ai': f'{old["ai"]} {JOINT_AI_FACTOR}'}


def english_file(rev):
    return read_many(rev, [SPACE_LOCALISATION])[SPACE_LOCALISATION]


def compare(old, new, old_loc=None, new_loc=None):
    """Check the worktree against the approved ordinary spending migrations."""
    import trade_finance_census as trade
    failures = trade.strip_mod(new)
    owned = BATCH_ONE_FILES + RGO_FILES + (VIE_FILE, JAP_FILE, MAL_FILE, *COUNTRY_OWNERS, KMT_MODIFIERS, SOV_MODIFIERS,
                                           *EVENT_FILES, *EVENT_FILES_5, *OBLIGATION_FILES, *SECT_FILES, *FOCUS_FILES,
                                           INVEST_FILE, INVEST_GUI, *TRANSFER_FILES, *loans.FILES)
    def trade_read_many(rev, paths):
        texts = read_many(rev, paths)
        if rev is None:
            texts, errors = trade.reverse_t4(texts)
            failures.extend(errors)
        return texts

    failures += loans.compare(old, new, trade_read_many)
    for path in sorted(set(old.paths) | set(new.paths)):
        if path in ADDED_SHA256 and hashlib.sha256(new.texts.get(path, '').encode()).hexdigest() == ADDED_SHA256[path]:
            continue
        if path not in owned and old.texts.get(path) != new.texts.get(path):
            failures.append(f'{path} changed outside ordinary spending, investments and transfers')
    before, after = space(old), space(new)
    for key in ('prices', 'halving', 'reusable_callers'):
        if before[key] != after[key]:
            failures.append(f'space {key} changed')
    if after['pay_launch'] != APPROVED_PAY_LAUNCH:
        failures.append(f'cwic_space_pay_launch is not the approved elective charge: {after["pay_launch"]}')
    for name, launch in before['launches'].items():
        want, got = expected_launch(launch), after['launches'].get(name, {})
        for field in want:
            if want[field] != got.get(field):
                failures.append(f'{name} {field}: {got.get(field)!r} != approved {want[field]!r}')
    if before['joint']['header'] != after['joint']['header'] or before['joint']['senders'] != after['joint']['senders']:
        failures.append('cwic_space_joint.1 header or senders changed')
    want = [expected_joint_option(before['joint']['options'][0]), before['joint']['options'][1]]
    if after['joint']['options'] != want:
        failures.append(f'cwic_space_joint.1 options differ from the approved form: {after["joint"]["options"]}')
    for path in BATCH_ONE_FILES:
        if LITERAL in re.sub(r'#[^\n]*', '', new.texts[path]):
            failures.append(f'{path} still calls {LITERAL}')
    old_rows, new_rows = census(old.rev, old), census(new.rev, new)
    migrated = {(r['file'], r['container']) for r in old_rows if r['subbatch'] == '2e country decisions'
                or (r['container'] in EVENT_PURCHASES and r['option'] == EVENT_PURCHASES[r['container']][0])
                or r['container'] in EVENT_PURCHASES_5}

    paired = [r for r in old_rows if r['batch'] == 'separate transfers']
    if len(paired) != 56:
        raise ValueError('expected 56 paired or imposed oracle legs')
    migrated.update((r['file'], r['container']) for r in paired)
    failures += compare_transfers(old, new, paired)

    def keep(rows):
        kept = [r for r in rows if r['container'] not in SPACE and (r['file'], r['container']) not in migrated
                and r['file'] not in RGO_FILES + (VIE_FILE, JAP_FILE, MAL_FILE, INVEST_FILE) + OBLIGATION_FILES
                and not (r['file'] == SECT_EFFECTS and r['direction'] == 'debit')
                and not (r['block'] == 'select_effect' and r['container'] in FOCUS_PAID)]
        return [(key[:4] + ((None,) if key[0] in COUNTRY_OWNERS or key[0] in EVENT_FILES + EVENT_FILES_5
                                  or key[0] in (SECT_EFFECTS, *FOCUS_FILES, *TRANSFER_FILES) else key[4:]), value)
                for r in kept for key, value in invariants([r]).items()]
    if keep(old_rows) != keep(new_rows):
        failures.append('ordinary rows outside approved spending, investments and transfers changed')
    if old_loc is not None:
        expected_loc = old_loc.replace(' cwic_space_unfunded_apollo13_tt:0', '\0', 1)
        line_end = expected_loc.index('\n', expected_loc.index('\0')) + 1
        expected_loc = (expected_loc[:line_end] + f' {UNFUNDED_JOINT[0]}:0 "{UNFUNDED_JOINT[1]}"\n'
                        + expected_loc[line_end:]).replace('\0', ' cwic_space_unfunded_apollo13_tt:0')
        variants = ''.join(
            f' cwic_space_cost_{kind}_text_blocked:0 "£dollarsmall  §R[?cwic_space_cost_{kind}|1]B§!"\n'
            f' cwic_space_cost_{kind}_text_tooltip:0 "It costs £dollarsmall  §Y[?cwic_space_cost_{kind}|1]B§! '
            f'to launch a {mission}."\n'
            for kind, mission in (('sat', 'satellite'), ('crew', 'crewed mission'), ('probe', 'probe')))
        anchor = expected_loc.index(' cwic_space_goal_satellite:0')
        if new_loc != expected_loc[:anchor] + variants + expected_loc[anchor:]:
            failures.append(f'{SPACE_LOCALISATION} differs from the approved launch and joint mission text')
    failures += compare_rgo(old, new)
    failures += compare_vie(old, new, old_rows)
    failures += compare_jap(old, new, old_rows)
    failures += compare_mal(old, new, old_rows)
    failures += compare_countries(old, new, old_rows)
    failures += compare_events(old, new, old_rows)
    failures += compare_obligations(old, new, old_rows)
    failures += compare_sects(old, new, old_rows, new_rows)
    failures += compare_focuses(old, new, old_rows, new_rows)
    failures += compare_investments(old, new)
    return failures


# ---------------------------------------------------------------------------- batch 2a: RGO development

RGO_FILES = ('common/decisions/rgo_development_northamerica.txt', 'common/decisions/rgo_development_eastern_bloc.txt',
             'common/decisions/rgo_development_indevalpha.txt')
RGO_DEFINES = 'common/on_actions/on_startup_defines.txt'
TITLE_PRICE = re.compile(r'\$(\d+)')


def rgo_tiers(mod):
    """Global RGO tier prices and construction length set at startup: {variable: (value, line)}."""
    found = {}
    for (key, _, value, offset), _ in walk(mod.parse(RGO_DEFINES)):
        if key == 'set_variable' and isinstance(value, list):
            var, amount = assignment((key, '=', value, offset))
            if var and (var.startswith('RGOTier') or var == 'RGOConstructionLength'):
                found['global.' + var] = (D(amount), mod.line(RGO_DEFINES, offset))
    return found


def rgo(mod, loc=None):
    """Every RGO development decision: price, gate, preview, timing, AI and content anomalies."""
    loc = loc if loc is not None else english(mod.rev)
    tiers = rgo_tiers(mod)
    text = '\n'.join(re.sub(r'#[^\n]*', '', mod.texts[p]) for p in mod.paths)
    set_flags = set(re.findall(r'set_state_flag\s*=\s*(?:\{\s*flag\s*=\s*)?(\w+)', text))
    set_flags_country = set(re.findall(r'set_country_flag\s*=\s*(?:\{\s*flag\s*=\s*)?(\w+)', text))
    out = []
    for path in RGO_FILES:
        for category, _, body, _ in mod.parse(path):
            for name, _, node, offset in body:
                if not isinstance(node, list):
                    continue
                part = lambda key: render(first(node, key)) if isinstance(first(node, key), list) else first(node, key)
                visible, available, complete, remove = (part(k) or '' for k in
                                                        ('visible', 'available', 'complete_effect', 'remove_effect'))
                price_term = re.search(r'(?:money_change_temp|cwic_elective_cost) = (global\.RGOTier\w+|-?[\d.]+)',
                                       complete).group(1)
                price = tiers[price_term][0] if price_term in tiers else abs(D(price_term))
                price_term = price_term.lstrip('-')
                gate = re.findall(r'check_variable = \{ currentMoney ([<>]) ([\w.]+) \}',
                                  available + ' ' + (part('custom_cost_trigger') or ''))
                title = loc.get(name, '')
                title_price = TITLE_PRICE.search(title)
                title_price = D(title_price.group(1)) if title_price else None
                ai = part('ai_will_do') or ''
                ai_base = D(re.match(r'factor = ([\d.]+)', ai).group(1))
                duration_var = first(node, 'days_remove')
                duration = re.search(rf'(?:set_variable = \{{ var = )?{re.escape(duration_var)}(?: = | value = )'
                                     r'([\w.]+)', complete)
                states = sorted(set(re.findall(r'(?:owns_state|state) = (\d+)', visible + available
                                               + render(first(node, 'highlight_states')))), key=int)
                reward_states = sorted(set(re.findall(r'(\d+) = \{', remove)), key=int)
                resources = re.findall(r'add_resource = \{ type = (\w+) amount = (\d+) \}', remove)
                prereq = sorted(set(re.findall(r'(?<!NOT = \{ )has_state_flag = (\w+)', visible + ' ' + available)))
                own = re.search(r'set_state_flag = (?:\{ flag = )?(\w+)', remove).group(1)
                prereq = [f for f in prereq if f != own]
                desire = re.findall(r'has_country_flag = (AI_desire_\w+)', ai)
                flags = []
                if not gate:
                    flags.append('no-cash-gate')
                if not gate and ai_base > 0:
                    flags.append('ai-borrows')
                if title_price is None:
                    flags.append('no-title-price')
                elif title_price != price:
                    flags.append('title-price-mismatch')
                if not price_term.startswith('global.'):
                    flags.append('literal-price')
                if first(node, 'fire_only_once') != 'yes':
                    flags.append('repeatable')
                if duration_var != name + '_duration':
                    flags.append('days-remove-variable-name')
                if duration and not duration.group(1).startswith('global.'):
                    flags.append('literal-duration')
                if first(node, 'fire_only_once') == 'yes' and 'modify_state_flag' in remove:
                    flags.append('dead-repeat-logic')
                if 'sphere_tag_list' in available and 'owns_state' in visible:
                    flags.append('sphere-available-moot')
                if set(reward_states) - set(states):
                    flags.append('reward-outside-target-states')
                if any(f not in set_flags_country for f in desire):
                    flags.append('ai-desire-flag-never-set')
                if any(f not in set_flags for f in prereq):
                    flags.append('prerequisite-never-set')
                out.append({'file': path, 'line': mod.line(path, offset), 'category': category, 'decision': name,
                            'allowed': part('allowed') or '', 'states': states, 'price_term': price_term,
                            'price': price, 'title_price': title_price,
                            'gate': ';'.join(f'{op} {value}' for op, value in gate) or 'missing',
                            'pp_cost': first(node, 'cost'), 'fire_only_once': first(node, 'fire_only_once') or '',
                            'days_remove': duration_var, 'duration': duration.group(1) if duration else '',
                            'cancel_trigger': part('cancel_trigger') or '', 'prerequisites': prereq,
                            'rewards': [f'{state}:{kind}+{amount}' for state, (kind, amount) in
                                        zip(reward_states[-len(resources):] if resources else [], resources)]
                            or resources, 'ai': ai, 'flags': flags, 'source': render([(name, '=', node, offset)])})
    return out


RGO_COLUMNS = ('file', 'line', 'decision', 'allowed', 'states', 'price_term', 'price', 'title_price', 'gate',
               'pp_cost', 'fire_only_once', 'days_remove', 'duration', 'cancel_trigger', 'prerequisites', 'rewards',
               'ai', 'flags')
RGO_LOCALISATION = 'localisation/english/wtt_decisions_l_english.yml'
RGO_COST_TEXT = {'global.RGOTierOne': 'cwic_rgo_cost_tier_one_text', 'global.RGOTierTwo': 'cwic_rgo_cost_tier_two_text',
                 'global.RGOTierThree': 'cwic_rgo_cost_tier_three_text', '360': 'cwic_rgo_cost_360_text'}
RGO_COST_LINES = ''.join(
    f' {key}: "\u00a3dollarsmall  \u00a7Y{value}B\u00a7!"\n'
    f' {key}_blocked: "\u00a3dollarsmall  \u00a7R{value}B\u00a7!"\n'
    f' {key}_tooltip: "It costs \u00a3dollarsmall  \u00a7Y{value}B\u00a7! to take the decision"\n' for key, value in (
        ('cwic_rgo_cost_tier_one_text', '[?global.RGOTierOne|0]'), ('cwic_rgo_cost_tier_two_text', '[?global.RGOTierTwo|0]'),
        ('cwic_rgo_cost_tier_three_text', '[?global.RGOTierThree|0]'), ('cwic_rgo_cost_360_text', '360')))
RGO_LEGACY = re.compile(r'^set_temp_variable = \{ money_change_temp = (-?[\w.]+) \}'
                        r'(?: multiply_temp_variable = \{ money_change_temp = -1 \})? cwic_change_money = yes (.+)$')


def rgo_fields(mod):
    """{(file, decision): [(key, rendered value)]} for every RGO development decision, in source order."""
    return {(path, name): [(key, render(value) if isinstance(value, list) else value) for key, _, value, _ in node]
            for path in RGO_FILES for _, _, body, _ in mod.parse(path)
            for name, _, node, _ in body if isinstance(node, list)}


def rgo_reserve(term):
    """Approved 2026-12-25: the AI keeps cash of 5% of GDP after paying for a project."""
    return f'set_temp_variable = {{ cwic_project_cost = {term} }} cwic_ai_keeps_project_reserve = yes'


def expected_rgo(fields):
    """Approved batch 2a decision (2026-12-17) built from the oracle fields."""
    get = dict(fields)
    term, rest = RGO_LEGACY.match(get['complete_effect']).groups()
    term = term.lstrip('-')
    out = []
    for key, value in fields:
        if key == 'available':
            out.append((key, value.replace(f' check_variable = {{ currentMoney > {term} }}', '')))
            out += [('custom_cost_trigger', f'check_variable = {{ currentMoney > {term} }} {rgo_reserve(term)}'),
                    ('custom_cost_text', RGO_COST_TEXT[term])]
        elif key == 'complete_effect':
            out.append((key, f'set_temp_variable = {{ cwic_elective_cost = {term} }} cwic_try_elective_spend = yes '
                             f'if = {{ limit = {{ {PAID} }} {rest} }}'))
        elif key == 'remove_effect':
            out.append((key, f'if = {{ limit = {{ check_variable = {{ {get["days_remove"]} > 0 }} }} {value} }}'))
        else:
            out.append((key, value))
    return out


def expected_rgo_localisation(old):
    anchor = old.index('\n', old.index(' prospect_for_resources_desc:')) + 1
    new = old[:anchor] + RGO_COST_LINES + old[anchor:]
    return new.replace('tungsten_arizona_I_develop: "(RARE EARTHS)(\u00a7C$360\u00a7!)',
                       'tungsten_arizona_I_develop: "(RARE EARTHS)(\u00a7C$240\u00a7!)', 1)


def compare_rgo(old, new):
    failures = []
    before, after = rgo_fields(old), rgo_fields(new)
    if list(before) != list(after):
        failures.append('RGO decisions added, removed or reordered')
    for key, fields in before.items():
        want, got = expected_rgo(fields), after.get(key)
        if want != got:
            diff = [f'{k}: {g!r} != approved {w!r}' for (k, w), (_, g) in zip(want, got or [])
                    if w != g] or [f'fields {[k for k, _ in got or []]}']
            failures.append(f'{key[1]} ' + '; '.join(diff))
    for path in RGO_FILES:
        if LITERAL in re.sub(r'#[^\n]*', '', new.texts[path]):
            failures.append(f'{path} still calls {LITERAL}')
    loc_old, loc_new = (read_many(rev, [RGO_LOCALISATION])[RGO_LOCALISATION] for rev in (old.rev, new.rev))
    if loc_new != expected_rgo_localisation(loc_old):
        failures.append(f'{RGO_LOCALISATION} differs from the oracle plus the RGO cost texts and Arizona price')
    return failures


# ---------------------------------------------------------------------------- batch 2b: VIE

VIE_FILE = 'common/decisions/VIE.txt'
VIE_CATEGORIES = 'common/decisions/categories/VIE_decision_categories.txt'
VIE_FIELDS = ('allowed', 'visible', 'available', 'custom_cost_trigger', 'custom_cost_text', 'cost',
              'ai_will_do', 'fire_only_once', 'days_re_enable', 'days_remove', 'selectable_mission',
              'state_target', 'target_array', 'target_trigger', 'complete_effect', 'remove_trigger',
              'remove_effect', 'cancel_trigger', 'cancel_effect', 'timeout_effect')
VIE_COLUMNS = ('file', 'line', 'container', 'category', 'class', 'scope', 'payer', 'recipient', 'posting',
               'amount', 'formula', 'engine_price', 'cash_relation', 'engine_relation', 'preview',
               'label', 'blocked', 'tooltip',
               'manual_pp', 'ai_shortfall', 'flags', 'category_allowed', 'category_visible', *VIE_FIELDS)


def vie(mod, rows=None, loc=None):
    """Join ordinary debit sites to decision and category fields; keep receipts inside the original body."""
    if loc is None:
        loc = english(mod.rev)
    if rows is None:
        rows = census(mod.rev, mod, loc)
    categories = mod.parse(VIE_CATEGORIES)
    decisions = {name: (category, body) for category, _, group, _ in mod.parse(VIE_FILE)
                 for name, _, body, _ in group if isinstance(body, list)}

    def field(body, key):
        value = first(body, key, '')
        return render(value) if isinstance(value, list) else value

    out = []
    for row in rows:
        if row['subbatch'] != '2b vie':
            continue
        category, body = decisions[row['container']]
        group = first(categories, category)
        fields = {key: field(body, key) for key in VIE_FIELDS}
        key = fields['custom_cost_text']
        complete = first(body, 'complete_effect')
        manual = -sum(D(item[2]) for item, _ in walk(complete) if item[0] == 'add_political_power')
        pp = manual + D(fields['cost'] or 0)
        price = -row['amount'] if row['amount'] is not None else None
        flags = list(row['flags'])
        if 'hidden-no-price' in flags and loc.get(key):
            flags.remove('hidden-no-price')
            flags.append('hidden-effect-price')
        # Full engine probes of both signs: the six-place VIE literal is read at ten times face value.
        if row['formula'] == '=-0.499999':
            price = D('4.99999')
            flags.append('precision-mismatch')
        engine_relation = relation(row['cash_gate'], price)
        texts = {}
        for suffix, label in (('', 'label'), ('_blocked', 'blocked'), ('_tooltip', 'tooltip')):
            text = texts[label] = loc.get(key + suffix, '')
            if not text:
                flags.append('missing-' + label)
                continue
            plain = re.sub('§.', '', text)
            if tooltip_prices([key], {key: plain}) != [price]:
                flags.append(label + '-money-mismatch')
            shown = re.search(r'£pol_power\s*(\d+)|(\d+) Political Power', plain)
            if D((shown[1] or shown[2]) if shown else 0) != pp:
                flags.append(label + '-pp-mismatch')
        ai = fields['ai_will_do']
        # Only the OR vetoes here force zero on low cash alone; AND permits high-PP buyers.
        veto = re.search(r'factor = 0 OR = \{ (?:has_political_power < \d+ )?check_variable = \{ currentMoney < ([\d.]+)', ai)
        if not price:
            risk = 'unpriced'
        elif engine_relation == 'strict-equal' or (veto and D(veto[1]) >= price):
            risk = 'blocked'
        elif not ai:
            risk = 'no-explicit-weight'
        else:
            risk = 'possible'
            flags.append('ai-can-borrow')
        out.append({**row, **fields, **texts, 'category': category, 'category_source': render(group),
                    'category_allowed': field(group, 'allowed'), 'category_visible': field(group, 'visible'),
                    'manual_pp': manual, 'engine_price': price, 'engine_relation': engine_relation,
                    'ai_shortfall': risk, 'flags': flags})
    return out


# ---------------------------------------------------------------------------- batch 2b compare

VIE_LOCALISATION = 'localisation/english/VIE_misc_l_english.yml'
VIE_COST_KEYS = {
    'Huu_USA_Diplomatic_Mission': 'VIE_has_200_mil_25pp',
    'Huu_French_Cultural_Exchange': 'VIE_has_150_mil_20pp',
    'Huu_USA_Economic_Agreement': 'VIE_has_250_mil_30pp',
    'Huu_French_Military_Cooperation': 'VIE_has_200_mil_25pp',
    'VIE_Hinh_Buy_the_Officer_Corps': 'VIE_has_100_mil_25pp',
}
VIE_LOC_COSTS = {
    'VIE_has_200_mil_25pp': (D('0.2'), 25),
    'VIE_has_150_mil_20pp': (D('0.15'), 20),
    'VIE_has_250_mil_30pp': (D('0.25'), 30),
    'VIE_has_100_mil_25pp': (D('0.1'), 25),
    'VIE_has_400_mil': (D('0.4'), 40),
}


def expected_vie(name, body, row):
    """Rebuild one approved purchase from its complete oracle decision."""
    fields = [(key, render(value) if isinstance(value, list) else value) for key, _, value, _ in body]
    get = dict(fields)
    price = '0.5' if row['posting'] == LITERAL else str(-row['amount'])
    target = get.get('state_target') == 'yes'
    timer = 'days_remove' in get
    flag = 'cwic_paid_' + name
    set_flag = f'FROM = {{ set_state_flag = {flag} }}' if target else f'set_country_flag = {flag}'
    check = f'FROM = {{ has_state_flag = {flag} }}' if target else f'has_country_flag = {flag}'
    clear = f'FROM = {{ clr_state_flag = {flag} }}' if target else f'clr_country_flag = {flag}'

    legacy = get['complete_effect']
    if row['posting'] == LITERAL:
        legacy = legacy.replace('set_temp_variable = { money_change_temp = -0.499999 } cwic_change_money = yes', '', 1)
        legacy = re.sub(r'\s+', ' ', legacy).strip()
    else:
        debit = f'set_temp_variable = {{ money_to_gain = -{price} }} add_money_with_tooltip_effect = yes'
        if debit not in legacy:
            raise ValueError(f'{name}: oracle debit not found: {debit}')
        legacy = legacy.replace(debit + ' ', '', 1).removesuffix(debit).strip()
    prefix = (set_flag + ' ') if timer else ''
    if get.get('cost'):
        prefix += f'add_political_power = -{get["cost"]} '
    complete = (f'set_temp_variable = {{ cwic_elective_cost = {price} }} cwic_try_elective_spend = yes '
                f'if = {{ limit = {{ {PAID} }} {prefix}{legacy} }}')

    out = []
    for key, value in fields:
        if key == 'cost':
            continue
        if key == 'custom_cost_trigger':
            value, count = re.subn(r'check_variable = \{ currentMoney > [\d.]+ \}',
                                   f'check_variable = {{ currentMoney > {price} }}', value)
            if count != 1:
                raise ValueError(f'{name}: expected one oracle cash gate')
        elif key == 'custom_cost_text':
            value = VIE_COST_KEYS.get(name, value)
        elif key == 'complete_effect':
            value = complete
        elif key in ('remove_effect', 'cancel_effect') and timer:
            value = f'if = {{ limit = {{ {check} }} {clear} {value} }}'
        elif key == 'cancel_effect' and name == 'VIE_Landlord_Possessions':
            continue
        out.append((key, value))
    if timer and 'cancel_effect' not in get:
        out.append(('cancel_effect', f'if = {{ limit = {{ {check} }} {clear} }}'))
    return ' '.join(f'{key} = {{ {value} }}' if isinstance(first(body, key), list) or key == 'cancel_effect'
                    else f'{key} = {value}' for key, value in out)


def compare_vie_localisation(old, new, paid_flags):
    allowed = {key + suffix for key in VIE_LOC_COSTS for suffix in ('', '_blocked', '_tooltip')}
    allowed |= paid_flags | {'VIE_Hinh_Buy_the_Officer_Corps_cost'}
    line = re.compile(r'^\s*([\w.]+):(?:\d+)?\s*"([^"]*)"\s*$')
    def retained(text):
        return [s for s in text.splitlines() if not ((m := line.match(s)) and m[1] in allowed)]
    failures = []
    if retained(expected_sect_localisation(old)) != retained(new):
        failures.append(f'{VIE_LOCALISATION} changed outside approved cost variants')
    entries = collections.defaultdict(list)
    for text in new.splitlines():
        if m := line.match(text):
            entries[m[1]].append(m[2])
    if entries['VIE_Hinh_Buy_the_Officer_Corps_cost']:
        failures.append('obsolete Hinh cost text remains')
    for flag in paid_flags:
        texts = entries[flag]
        if len(texts) != 1 or not texts[0].strip() or not texts[0].isascii():
            failures.append(f'{flag} must have exactly one nonempty ASCII English title')
    old_entries = {}
    for text in old.splitlines():
        if m := line.match(text):
            old_entries[m[1]] = m[2]
    for key in ('VIE_has_100_mil_25pp', 'VIE_has_400_mil', 'VIE_has_400_mil_blocked'):
        if entries[key] != [old_entries[key]]:
            failures.append(f'{key} changed from the oracle')
    for key, (price, pp) in VIE_LOC_COSTS.items():
        for suffix in ('', '_blocked', '_tooltip'):
            name = key + suffix
            texts = entries[name]
            if len(texts) != 1:
                failures.append(f'{name} must have exactly one English text')
                continue
            plain = re.sub('§.', '', texts[0])
            shown = re.search(r'£pol_power\s*(\d+)|(\d+)\s+Political Power', plain, re.I)
            if tooltip_prices([name], {name: plain}) != [price] or not shown or int(shown[1] or shown[2]) != pp:
                failures.append(f'{name} must show {price} D and {pp} PP')
            color = '§R' if suffix == '_blocked' else '§Y'
            if color not in texts[0]:
                failures.append(f'{name} missing expected cost colour')
    return failures


def compare_vie(old, new, rows=None, old_loc=None, new_loc=None):
    rows = rows if rows is not None else census(old.rev, old)
    purchases = {r['container']: r for r in rows if r['subbatch'] == '2b vie'}
    failures = []
    if len(purchases) != 50:
        return [f'VIE oracle contains {len(purchases)} purchases, expected 50']
    expected = render(old.parse(VIE_FILE))
    actual = {(category, name): render([(name, '=', body, offset)])
              for category, _, group, _ in new.parse(VIE_FILE) if isinstance(group, list)
              for name, _, body, offset in group if isinstance(body, list)}
    paid_flags = set()
    for category, _, group, _ in old.parse(VIE_FILE):
        if not isinstance(group, list):
            continue
        for name, _, body, offset in group:
            if name not in purchases or not isinstance(body, list):
                continue
            if first(body, 'days_remove') is not None:
                paid_flags.add('cwic_paid_' + name)
            original = render([(name, '=', body, offset)])
            replacement = f'{name} = {{ {expected_vie(name, body, purchases[name])} }}'
            if actual.get((category, name)) != replacement:
                failures.append(f'{category}/{name} differs from the approved purchase')
            if expected.count(original) != 1:
                raise ValueError(f'{name}: ambiguous oracle decision')
            expected = expected.replace(original, replacement, 1)
    if expected != render(new.parse(VIE_FILE)):
        failures.append(f'{VIE_FILE} differs from the approved VIE decisions or preserved content')
    if old_loc is None:
        old_loc = read_many(old.rev, [VIE_LOCALISATION])[VIE_LOCALISATION]
    if new_loc is None:
        new_loc = read_many(new.rev, [VIE_LOCALISATION])[VIE_LOCALISATION]
    return failures + compare_vie_localisation(old_loc, new_loc, paid_flags)


# ---------------------------------------------------------------------------- batch 2c: JAP

JAP_FILE = 'common/decisions/JAP_decisions.txt'
JAP_CATEGORIES = 'common/decisions/categories/JAP_decision_categories.txt'
JAP_EFFECTS = 'common/scripted_effects/JAP_scripted_effects.txt'
JAP_GROUPS = {'JAP_National_Projects_Category': 'national projects', 'JAP_Keiretsu_Category': 'keiretsu',
              'JAP_The_Income_Doubling_Plan_Category': 'income doubling'}
DECISION_FIELDS = ('allowed', 'visible', 'available', 'custom_cost_trigger', 'custom_cost_text', 'cost', 'ai_will_do',
                   'fire_only_once', 'days_re_enable', 'days_remove', 'complete_effect', 'remove_effect',
                   'cancel_trigger', 'cancel_effect', 'timeout_effect')
JAP_COLUMNS = ('file', 'line', 'container', 'group', 'category', 'class', 'scope', 'payer', 'recipient', 'posting',
               'amount', 'formula', 'engine_price', 'cash_relation', 'gate_field', 'gate_scope', 'price_key',
               'shown_price', 'label', 'blocked', 'tooltip', 'ai', 'ai_shortfall', 'lifecycle', 'development',
               'flags', 'category_allowed', 'category_visible', 'category_available', *DECISION_FIELDS)
SHOWN = re.compile(r'(\d+(?:\.\d+)?)\s*(B|M)?\b')


def shown_price(text):
    """Money in D shown by a cost or effect string; a bare number is read as D (B), M as thousandths."""
    found = SHOWN.search(re.sub(r'§.|£\w+', '', text))
    if not found:
        return None
    return D(found[1]) / (1000 if found[2] == 'M' else 1)


def development_receipts(effects, rows):
    """Add_JAP_*_Development effect -> receipts (container, D) reachable through the scripted effects it calls."""
    receipts = collections.defaultdict(list)
    for r in rows:
        if r['file'] == JAP_EFFECTS and r['direction'] == 'receipt':
            receipts[r['container']].append(r['amount'])

    def reached(name, seen):
        if name in seen or name not in effects:
            return
        seen.append(name)
        for item, _ in walk(effects[name][1]):
            reached(item[0], seen)

    out = {}
    for name in effects:
        if name.startswith('Add_JAP_') and name.endswith('_Development'):
            seen = []
            reached(name, seen)
            out[name] = [(n, min(receipts[n]), max(receipts[n])) for n in seen if receipts[n]]
    return out


def jap(mod, rows=None, loc=None):
    """Join the 2c debit sites to decision, category, preview, lifecycle and the development receipts they reach."""
    if loc is None:
        loc = english(mod.rev)
    if rows is None:
        rows = census(mod.rev, mod, loc)
    triggers, effects = scripted_triggers(mod), scripted_effects(mod)
    legs = development_receipts(effects, rows)
    categories = {name: body for name, _, body, _ in mod.parse(JAP_CATEGORIES) if isinstance(body, list)}
    decisions = {}
    for category, _, group, _ in mod.parse(JAP_FILE):
        for name, _, body, _ in group if isinstance(group, list) else ():
            if isinstance(body, list):
                decisions.setdefault(name, []).append((category, body))

    def field(body, key):
        value = first(body, key, '')
        return render(value) if isinstance(value, list) else value

    out = []
    for row in rows:
        if row['subbatch'] != '2c jap':
            continue
        (category, body), *duplicates = decisions[row['container']]
        group = categories[category]
        fields = {key: field(body, key) for key in DECISION_FIELDS}
        price = -row['amount']
        flags = list(row['flags']) + (['duplicate-definition'] if duplicates else [])
        gate_fields = [key for key in ('visible', 'available', 'custom_cost_trigger')
                       if isinstance(first(body, key), list) and money_relations(first(body, key), triggers)]
        gate_scope = ','.join(sorted({(m[1] or 'ROOT.')[:-1] for key in gate_fields
                                      for m in re.finditer(r'(\w+\.)?currentMoney', fields[key])}))
        if gate_scope not in ('', 'ROOT'):
            flags.append('gate-scope-' + gate_scope)
        if 'available' in gate_fields:
            flags.append('gate-in-available')
        cash = row['cash_relation']
        if cash.startswith('strict-below:'):
            flags.append(f'gate-1/{(price / D(cash.split(":")[1])).normalize():f}-of-price')
        texts = {'label': '', 'blocked': '', 'tooltip': ''}
        key = fields['custom_cost_text'].strip()
        if key:
            for suffix, label in (('', 'label'), ('_blocked', 'blocked'), ('_tooltip', 'tooltip')):
                text = texts[label] = loc.get(key + suffix, '')
                if not text:
                    flags.append('missing-' + label)
                elif shown_price(text) != price:
                    flags.append(label + '-money-mismatch')
            shown = shown_price(texts['label']) if texts['label'] else None
        else:
            key = ','.join(row['tooltips'])
            shown = row['tooltip_d'][0] if len(row['tooltip_d']) == 1 else None
            texts['label'] = ' '.join(loc.get(k, '') for k in row['tooltips'])
            if shown != price:
                flags.append('effect-text-money-mismatch')
        ai = row['ai']
        if ai == 'none':
            risk = 'no-weight'
        elif cash == 'strict-equal':
            risk = 'blocked'
        else:
            risk = 'borrows'
            flags.append('ai-can-borrow')
        once = fields['fire_only_once'] == 'yes'
        lifecycle = ('once' if once else f're-enable {fields["days_re_enable"]}' if fields['days_re_enable']
                     else 'repeat on removal')
        if lifecycle == 'repeat on removal':
            flags.append('repeat-no-cooldown')
        calls = [(block, item[0]) for block in ('complete_effect', 'remove_effect')
                 for item, _ in walk(first(body, block) or []) if item[0] in legs]
        development = [f'{block}:{name}(' + ';'.join(f'{n} +{lo:f}' + (f'..{hi:f}' if hi != lo else '')
                                                    for n, lo, hi in legs[name]) + ')' for block, name in calls]
        if any(legs[name] for _, name in calls):
            flags.append('development-receipt')
        out.append({**row, **fields, **texts, 'group': JAP_GROUPS[category], 'category': category,
                    'category_source': render(group), 'category_allowed': field(group, 'allowed'),
                    'category_visible': field(group, 'visible'), 'category_available': field(group, 'available'),
                    'engine_price': price, 'gate_field': ','.join(gate_fields) or 'none', 'gate_scope': gate_scope,
                    'price_key': key, 'shown_price': shown, 'ai_shortfall': risk, 'lifecycle': lifecycle,
                    'development': development, 'decision_source': render([(row['container'], '=', body, 0)]),
                    'flags': flags})
    return out


# ---------------------------------------------------------------------------- batch 2c compare

JAP_LOCALISATION = 'localisation/english/JAP_misc_l_english.yml'
JAP_PRICES = ('5', '10', '25', '30', '50', '100')


def jap_cost_key(price):
    return f'cwic_jap_cost_{price}_text'


def expected_jap(name, body, row):
    """Approved batch 2c decision (2026-12-17) rebuilt from its oracle body, in normalised render form."""
    price = f'{-row["amount"]:f}'
    gate = f'check_variable = {{ currentMoney > {price} }}'
    flag = 'cwic_paid_' + name
    timer = first(body, 'days_remove') is not None
    complete = render(first(body, 'complete_effect'))
    legacy = (f'custom_effect_tooltip = JAP_{price}_minus_money_tt hidden_effect = {{ set_temp_variable = '
              f'{{ money_change_temp = -{price} }} cwic_change_money = yes }}' if row['posting'] == LITERAL
              else f'set_temp_variable = {{ money_to_gain = -{price} }} add_money_with_tooltip_effect = yes')
    if complete.count(legacy) != 1:
        raise ValueError(f'{name}: oracle debit not found: {legacy}')
    paid = ' '.join(p for p in ((f'set_country_flag = {flag}' if timer else ''),
                                complete.replace(legacy, '', 1).strip()) if p)
    blocks = {'complete_effect': f'set_temp_variable = {{ cwic_elective_cost = {price} }} '
                                 f'cwic_try_elective_spend = yes if = {{ limit = {{ {PAID} }} {paid} }}'}
    out = []
    for key, op, value, _ in body:
        text = render(value) if isinstance(value, list) else value
        if key == 'available' and 'JAP.currentMoney' in text:
            text, count = re.subn(rf'check_variable = \{{ JAP\.currentMoney > {price} \}} ?', '', text)
            if count != 1:
                raise ValueError(f'{name}: expected one JAP cash line at the price')
            if not text.strip():
                continue
        elif key == 'custom_cost_trigger':
            text, count = re.subn(r'check_variable = \{ currentMoney > [\d.]+ \}', gate, text)
            if count != 1:
                raise ValueError(f'{name}: expected one oracle cash gate')
        elif key == 'custom_cost_text':
            text = jap_cost_key(price)
        elif key == 'complete_effect':
            if first(body, 'custom_cost_trigger') is None:
                out += [f'custom_cost_trigger = {{ {gate} }}', f'custom_cost_text = {jap_cost_key(price)}']
            text = blocks[key]
        elif key == 'remove_effect' and timer:
            text = f'if = {{ limit = {{ has_country_flag = {flag} }} clr_country_flag = {flag} {text} }}'
        out.append(f'{key} = {{ {text} }}' if isinstance(value, list) else f'{key} {op} {text}')
    return render(parse(f'{name} = {{ {" ".join(out)} }}'))


def compare_jap_localisation(old, new, titles):
    """The English JAP file is the oracle plus the cost strings and one title per payment flag."""
    allowed = {jap_cost_key(p) + s for p in JAP_PRICES for s in ('', '_blocked', '_tooltip')} | set(titles)
    line = re.compile(r'^\s*([\w.]+):(?:\d+)?\s*"([^"]*)"\s*$')
    failures = []
    if [s for s in old.splitlines() if not ((m := line.match(s)) and m[1] in allowed)] != \
            [s for s in new.splitlines() if not ((m := line.match(s)) and m[1] in allowed)]:
        failures.append(f'{JAP_LOCALISATION} changed outside the approved cost strings and flag titles')
    entries = collections.defaultdict(list)
    for text in new.splitlines():
        if m := line.match(text):
            entries[m[1]].append(m[2])
    for price in JAP_PRICES:
        for suffix in ('', '_blocked', '_tooltip'):
            key = jap_cost_key(price) + suffix
            texts = entries[key]
            if len(texts) != 1:
                failures.append(f'{key} must have exactly one English text')
                continue
            plain = re.sub('§.', '', texts[0])
            if shown_price(plain) != D(price) or ('§R' if suffix == '_blocked' else '§Y') not in texts[0]:
                failures.append(f'{key} must show {price} D in the expected colour')
    for flag, title in titles.items():
        if entries[flag] != [f'Paid: {title}']:
            failures.append(f'{flag} must read "Paid: {title}"')
    if not all(re.sub('§.|£', '', t).isascii() for k in allowed for t in entries[k]):
        failures.append('JAP cost strings or flag titles are not ASCII')
    return failures


def compare_jap(old, new, rows=None, old_loc=None, new_loc=None, english_table=None):
    rows = rows if rows is not None else census(old.rev, old)
    purchases = {r['container']: r for r in rows if r['subbatch'] == '2c jap'}
    if len(purchases) != 39:
        return [f'JAP oracle contains {len(purchases)} purchases, expected 39']
    failures = []
    expected = render(old.parse(JAP_FILE))
    actual = {(category, name): render([(name, '=', body, offset)])
              for category, _, group, _ in new.parse(JAP_FILE) if isinstance(group, list)
              for name, _, body, offset in group if isinstance(body, list)}
    english_table = english_table if english_table is not None else english(old.rev)
    titles = {}
    for category, _, group, _ in old.parse(JAP_FILE):
        for name, _, body, offset in group if isinstance(group, list) else ():
            if name not in purchases or not isinstance(body, list):
                continue
            if first(body, 'days_remove') is not None:
                titles['cwic_paid_' + name] = re.sub(r'^§Y\$\d+B§!\s*', '', english_table[name])
            original = render([(name, '=', body, offset)])
            replacement = expected_jap(name, body, purchases[name])
            if actual.get((category, name)) != replacement:
                failures.append(f'{category}/{name} differs from the approved purchase')
            if expected.count(original) != 1:
                raise ValueError(f'{name}: ambiguous oracle decision')
            expected = expected.replace(original, replacement, 1)
    if expected != render(new.parse(JAP_FILE)):
        failures.append(f'{JAP_FILE} differs from the approved JAP decisions or preserved content')
    if LITERAL in new.texts[JAP_FILE] or 'add_money_with_tooltip_effect' in new.texts[JAP_FILE]:
        failures.append(f'{JAP_FILE} still posts through the legacy path')
    if old_loc is None:
        old_loc = read_many(old.rev, [JAP_LOCALISATION])[JAP_LOCALISATION]
    if new_loc is None:
        new_loc = read_many(new.rev, [JAP_LOCALISATION])[JAP_LOCALISATION]
    return failures + compare_jap_localisation(old_loc, new_loc, titles)


# ---------------------------------------------------------------------------- batch 2d: MAL and foreign investment

INFLUENCE_CATEGORIES = ('common/decisions/categories/00_decision_categories.txt',
                        'common/decisions/categories/USA_decision_categories.txt')
INFLUENCE_COLUMNS = ('file', 'line', 'container', 'category', 'class', 'scope', 'payer', 'recipient', 'posting',
                     'amount', 'formula', 'base', 'multiplier', 'target', 'cash_relation', 'preview', 'label',
                     'blocked', 'tooltip', 'ai', 'repeat', 'flags', 'category_allowed', 'category_visible',
                     'category_available', 'balance', 'pp_rewards', 'missions', 'duration', 'building', 'slot_text',
                     *DECISION_FIELDS)


def influence(mod, rows=None, loc=None):
    """Join 2d debits to their category, price writes and ordered downstream mission definitions."""
    if loc is None:
        loc = english(mod.rev)
    if rows is None:
        rows = census(mod.rev, mod, loc)
    purchases = [r for r in rows if r['subbatch'] == '2d generic and influence']
    effects = scripted_effects(mod)
    categories = {k: v for path in INFLUENCE_CATEGORIES for k, _, v, _ in mod.parse(path)}
    decisions = {(path, name): (category, body) for path in {r['file'] for r in purchases}
                 for category, _, group, _ in mod.parse(path) if isinstance(group, list)
                 for name, _, body, _ in group if isinstance(body, list)}

    def field(body, key):
        value = first(body, key, '')
        return render(value) if isinstance(value, list) else value

    out = []
    for row in purchases:
        path, name = row['file'], row['container']
        category, body = decisions[path, name]
        group = categories[category]
        fields = {key: field(body, key) for key in DECISION_FIELDS}
        gates = {'category_' + k: field(group, k) for k in ('allowed', 'visible', 'available')}
        key = fields['custom_cost_text']
        texts = {label: loc.get(key + suffix, '') if key else ''
                 for label, suffix in (('label', ''), ('blocked', '_blocked'), ('tooltip', '_tooltip'))}
        complete = first(body, 'complete_effect')
        writes = {item[0]: assignment(item)[1] for item in complete
                  if item[0] in OPS and assignment(item)[0] == 'base_cost'}
        slots = [item[2] for item, _ in walk(complete) if item[0] == 'activate_mission']
        missions = {slot: decisions[path, slot][1] for slot in slots}
        buildings = sorted({item[2] for mission in missions.values()
                            for item, _ in walk(first(mission, 'timeout_effect', [])) if item[0] == 'type'})
        durations = set()
        pp_rewards = []
        for item, _ in walk(complete):
            if item[0] == 'set_variable':
                var, value = assignment(item)
                if var and var.endswith('_Duration'):
                    durations.add(value)
            if item[0] in effects and item[0] != LITERAL:
                pp_rewards.extend(f'{item[0]}:{op[2]}' for op, _ in walk(effects[item[0]][1])
                                  if op[0] == 'add_political_power')
        flags = list(row['flags'])
        if row['ai'] == 'none':
            flags.append('no-ai-weight')
        if gates['category_visible'] == 'always = no':
            flags.append('category-hidden')
        if 'current_investment_state_scope > 0' in fields['available']:
            flags.append('positive-state-id-test')
        if writes.get('multiply_variable', '').startswith('Investment_State.'):
            flags.append('global-price-target')
        slot_tip = first(first(first(body, 'available'), 'custom_trigger_tooltip', []), 'tooltip', '')
        out.append({**row, **fields, **gates, **texts, 'category': category, 'flags': flags,
                    'base': number(writes.get('set_variable', '')), 'multiplier': writes.get('multiply_variable', ''),
                    'balance': first(first(complete, 'add_power_balance_value', []), 'value', ''),
                    'target': 'ROOT.current_investment_state_scope' if slots else 'none',
                    'pp_rewards': pp_rewards, 'missions': slots, 'duration': sorted(durations),
                    'building': buildings, 'slot_text': loc.get(slot_tip, ''),
                    'category_source': render(group), 'decision_source': row['source'],
                    'mission_sources': {k: render(v) for k, v in missions.items()}})
    return out


COUNTRY_FIELDS = (*DECISION_FIELDS, 'ai_hint_pp_cost', 'activation', 'modifier', 'state_target', 'targets',
                  'target_array', 'target_root_trigger', 'target_trigger', 'on_map_mode', 'highlight_states')
COUNTRY_COLUMNS = ('id', 'file', 'line', 'container', 'conditional', 'class', 'scope', 'payer', 'recipient',
                   'posting', 'amount', 'formula', 'block', 'cash_relation', 'gate_field', 'preview', 'hidden',
                   'label', 'blocked', 'tooltip', 'effect_text', 'pp_mode', 'pp_changes', 'ai', 'shortfall', 'repeat',
                   'flags', 'helpers', 'category', 'category_file', 'category_source', *COUNTRY_FIELDS, 'source')


def countries(mod, rows=None, loc=None):
    """One record per posting, not per decision: the two armor branches share a caller."""
    if loc is None:
        loc = english(mod.rev)
    if rows is None:
        rows = census(mod.rev, mod, loc)
    purchases = [r for r in rows if r['subbatch'] == '2e country decisions']
    categories = {name: (path, body) for path in mod.paths if path.startswith('common/decisions/categories/')
                  for name, _, body, _ in mod.parse(path) if isinstance(body, list)}
    decisions = {(path, name): (category, body) for path in {r['file'] for r in purchases}
                 for category, _, group, _ in mod.parse(path) if isinstance(group, list)
                 for name, _, body, _ in group if isinstance(body, list)}
    effects = scripted_effects(mod)
    out = []
    for row in purchases:
        category, body = decisions[row['file'], row['container']]
        path, group = categories[category]
        fields = {}
        for key in COUNTRY_FIELDS:
            value = first(body, key, '')
            fields[key] = render(value) if isinstance(value, list) else value
        key = fields['custom_cost_text']
        texts = {label: loc.get(key + suffix, '') if key else ''
                 for label, suffix in (('label', ''), ('blocked', '_blocked'), ('tooltip', '_tooltip'))}
        flags = list(row['flags'])
        if key:
            for label, text in texts.items():
                if not text:
                    flags.append('missing-' + label)
            if re.search(r'§\d', texts['label']):
                flags.append('malformed-label')
            for label in ('label', 'blocked'):
                text = texts[label].split(', ')[-1].replace(' million', 'M')
                if text and shown_price(text) != -row['amount']:
                    flags.append(label + '-mismatch')
        tips, helpers, pp = {}, {}, []
        for item, _ in walk(body):
            name, _, value, _ = item
            if name == 'add_political_power':
                pp.append(value)
            if name in effects and name not in POSTING:
                helpers[name] = render(effects[name][1])
            if name in ('custom_effect_tooltip', 'tooltip') or name == 'PRC_50s_spend_money_tt':
                tip = name if name in POSTING else value
                tips[tip] = loc.get(tip, '')
        if not all(tips.values()):
            flags.append('missing-effect-text')
        pp_mode = 'manual' if any(number(v) < 0 for v in pp) else 'none'
        if fields['cost'] and fields['cost'] != '0':
            pp_mode = 'native'
            if key and fields['custom_cost_trigger']:
                pp_mode = 'custom overrides native'
                flags.append('shadowed-pp')
            if number(fields['cost']) is None:
                flags.append('variable-pp')
        relation = row['cash_relation']
        shortfall = 'blocked'
        if relation == 'missing' or relation.startswith('strict-near-below'):
            shortfall = ('AI unspecified' if not fields['ai_will_do'] else
                         'human only' if fields['ai_will_do'] == 'factor = 0' else 'human and AI')
        out.append({**row, **fields, **texts, 'category': category, 'category_file': path,
                    'category_source': render(group), 'flags': flags, 'shortfall': shortfall,
                    'gate_field': [k for k in ('available', 'custom_cost_trigger') if 'currentMoney' in fields[k]],
                    'pp_mode': pp_mode, 'pp_changes': pp, 'helpers': list(helpers), 'helper_sources': helpers,
                    'effect_text': list(tips.items()), 'title': loc.get(row['container'], ''),
                    'description': loc.get(row['container'] + '_desc', '')})
    return out


EVENT_COLUMNS = ('id', 'file', 'line', 'container', 'event_type', 'option', 'index', 'options', 'scope', 'payer',
                 'posting', 'amount', 'cash_relation', 'ai', 'option_ai', 'option_triggers', 'payer_alternative',
                 'header', 'callers', 'followups', 'followup_money', 'flags', 'option_text', 'cost_text', 'title',
                 'alternative_bodies', 'source')
EVENT_REF = re.compile(r'\b(?:country_event|news_event|state_event)\s*=\s*(?:\{[^{}]*?\bid\s*=\s*)?([\w.]+)')
EVENT_HEADER = ('is_triggered_only', 'fire_only_once', 'major', 'hidden', 'timeout_days', 'mean_time_to_happen',
                'trigger')


def event_callers(mod):
    """Event ID -> 'file:line' of every reference that is not the top-level definition."""
    callers = collections.defaultdict(list)
    for path, text in mod.texts.items():
        clean = re.sub(r'#[^\n]*', lambda m: ' ' * len(m.group()), text)
        depth, position = 0, 0
        for m in EVENT_REF.finditer(clean):
            depth += clean.count('{', position, m.start()) - clean.count('}', position, m.start())
            position = m.start()
            if depth:
                callers[m.group(1)].append(f'{path}:{mod.line(path, m.start())}')
    return callers


def event_money(node):
    """Signed literal postings in an event body: cwic_change_money and the pass-through wrappers."""
    found = []
    for item, chain in walk(node):
        if item[0] in POSTING and item[2] == 'yes':
            variable, sign = POSTING[item[0]]
            amount, _ = evaluate(amount_ops(list(chain), item, variable)[0], sign)
            found.append(amount)
    return found


def events(mod, rows=None, loc=None):
    """Join batch 3 options to their event header, sibling options, callers and follow-up events."""
    if loc is None:
        loc = english(mod.rev)
    if rows is None:
        rows = census(mod.rev, mod, loc)
    paying = [r for r in rows if r['batch'].startswith('3') or r['container'] in PAYER_ONLY_NEWS]
    defined = {first(body, 'id'): (path, kind, body) for path in mod.paths if path.startswith('events/')
               for kind, _, body, _ in mod.parse(path) if kind in EVENT_TYPES and isinstance(body, list)}
    callers = event_callers(mod)
    out = []
    for row in paying:
        path, kind, body = defined[row['container']]
        options = values(body, 'option')
        index = next(i for i, o in enumerate(options) if first(o, 'name') == row['option'])
        option = options[index]
        triggers = [render(first(o, 'trigger', [])) for o in options]
        weights = [render(first(o, 'ai_chance', [])) or 'none' for o in options]
        header = {k: render(v) if isinstance(v, list) else v for k in EVENT_HEADER
                  for v in [first(body, k)] if v is not None}
        followups, money, receipts = [], [], False
        for item, chain in walk(option):
            if item[0] not in ('country_event', 'news_event'):
                continue
            target = first(item[2], 'id') if isinstance(item[2], list) else item[2]
            delay = ' '.join(f'{k} {first(item[2], k)}' for k in ('days', 'hours')
                             if isinstance(item[2], list) and first(item[2], k))
            scope = '/'.join(n[0] for n in chain if n[0] not in CONTROL and n[0] != 'option') or 'ROOT'
            followups.append(f'{scope}:{target}' + (f' ({delay})' if delay else ''))
            if target in defined:
                amounts = event_money(defined[target][2])
                if amounts:
                    money.append(f'{target}:' + ','.join(cell(a) for a in amounts))
                    receipts |= any(a is not None and a > 0 for a in amounts)
        flags = list(row['flags'])
        others = [t for i, t in enumerate(triggers) if i != index]
        alternative = 'yes'
        if triggers[index] and all(others):
            alternative = 'tag-gated: check'
            flags.append('alternatives-trigger-gated')
        if not callers.get(row['container']):
            flags.append('no-caller')
        if index == 0:
            flags.append('paying-first')
        for tip in row['tooltips']:
            if tip not in loc:
                flags.append('undefined-cost-text')
        if receipts:
            flags.append('followup-receipt')
        if header.get('fire_only_once') != 'yes':
            flags.append('repeatable')
        alternatives = [render(o) for i, o in enumerate(options) if i != index]
        out.append({**row, 'event_type': kind, 'index': index, 'options': len(options), 'option_ai': weights,
                    'option_triggers': triggers, 'payer_alternative': alternative, 'header': list(header.items()),
                    'callers': callers.get(row['container'], []), 'followups': followups,
                    'followup_money': money, 'flags': flags, 'option_text': loc.get(row['option'], ''),
                    'cost_text': [(t, loc.get(t, '')) for t in row['tooltips']],
                    'title': loc.get(first(body, 'title', ''), ''), 'alternative_bodies': alternatives})
    return out


# Batch 3: event -> (paying option, English owner of its cost line). Flavour news and sell-tech events stay.
EVENT_PURCHASES = {
    'USA80.5': ('USA80.5.b', 'localisation/english/events_l_english.yml'),
    'BRU_Econ.11': ('BRU_Econ.11.a', 'localisation/english/BRU_events_l_english.yml'),
    'FIN90.2': ('FIN90.2.a', 'localisation/english/CWIC_1990s_l_english.yml'),
    'FIN90.60': ('FIN90.60.b', 'localisation/english/CWIC_1990s_l_english.yml'),
    'PRC_50s_Rework_event.94': ('PRC_50s_Rework_event.94.a', 'localisation/english/PRC_events_l_english.yml'),
    'CIA_ETH.18': ('CIA_ETH.18.a', 'localisation/english/USA_events_l_english.yml'),
    'Initial_CuongDe.0': ('Initial_CuongDe.0.a', 'localisation/english/VIE_events_l_english.yml'),
    'Initial_CuongDe.9': ('Initial_CuongDe.9.b', 'localisation/english/VIE_events_l_english.yml'),
    'CD_Nhiep.5': ('CD_Nhiep.5.a', 'localisation/english/VIE_events_l_english.yml'),
    'VIE_JAP.4': ('VIE_JAP.4.a', 'localisation/english/VIE_events_l_english.yml'),
    'MayDay_Parade.1': ('MayDay_Parade.1.b', 'localisation/english/VIE_events_l_english.yml'),
    'French_Econ_Aid.1': ('French_Econ_Aid.1.a', 'localisation/english/VIE_events_l_english.yml'),
    'Central_Highland_Railway.1': ('Central_Highland_Railway.1.a', 'localisation/english/VIE_events_l_english.yml'),
    'Speidel.24': ('Speidel.24.a', 'localisation/english/WGR_events_l_english.yml'),
}
EVENT_FILES = ('events/America_1980s_Events.txt', 'events/Brunei.txt', 'events/FIN_1990s.txt',
               'events/PRC_50s_Rework_Events.txt', 'events/USA_1980s_CIA.txt', 'events/VIE_Events.txt',
               'events/WGR_Events.txt')
EVENT_UNPAID = '. If we cannot pay when we answer, we take the other course.'
# Batch 5 (approved 2026-12-18): events the census classes "every option pays" whose other option receives money.
# event -> (paying options, receiving option taken when unpaid, English owner of the cost lines)
EVENT_PURCHASES_5 = {
    'KMT_50s_Mainland.25': (('KMT_50s_Mainland.25.a', 'KMT_50s_Mainland.25.b'), 'KMT_50s_Mainland.25.c',
                            'localisation/english/CHI_events_l_english.yml'),
    'sov_jvs.5': (('sov_jvs.5.a', 'sov_jvs.5.c'), 'sov_jvs.5.b', 'localisation/english/SOV_events_l_english.yml'),
    'Ollenhauer57.4': (('Ollenhauer57.4.b',), 'Ollenhauer57.4.a', 'localisation/english/WGR_events_l_english.yml'),
}
EVENT_FILES_5 = ('events/KMT_China_Events.txt', 'events/SOV_Stalin.txt')
# Batch 5 owner-local text: USA80.16.a loses its undefined cost key; CIA_SYRIA.11 names the amount charged.
EVENT_REMOVALS_5 = {'events/America_1980s_Events.txt': 'custom_effect_tooltip = minus_50_bil_tt '}
EVENT_TEXT_FIXES = {
    'localisation/english/BRU_events_l_english.yml': (
        (' BRU_Econ.11.a: "Oil is the artery of empire\u2014get us in."',
         ' BRU_Econ.11.a: "Oil is the artery of empire - get us in."'),),
    'localisation/english/USA_events_l_english.yml': (
        (' CIA_SYRIA.11.a2:0 "Lowball it at 3 Million"', ' CIA_SYRIA.11.a2:0 "Lowball it at 3 Billion"'),
        (' CIA_SYRIA.11.b2:0 "Raise it to 10 Million"', ' CIA_SYRIA.11.b2:0 "Raise it to 10 Billion"')),
}
POSTING_TEMPS = ('money_change_temp', 'money_to_gain', 'temp_x')

# The 12 IC_Influence investments (approved 2026-12-19): category stays hidden; payment path hardened, foreign
# targets only, per-buyer quote at state selection, delivery cancelled if the target changed owner.
INVEST_FILE = 'common/decisions/IC_Influence.txt'
INVEST_GUI = 'common/scripted_guis/influence_scripted_gui.txt'
INVEST_LOC = 'localisation/english/MD_influence_l_english.yml'
INVEST_LENGTHS = {'short_length_construction': 'cwic_inv_short', 'medium_length_construction': 'cwic_inv_medium',
                  'long_length_construction': 'cwic_inv_long'}
INVEST_COST_TEXT = ('Paid in full when ordered, never on credit; nothing is refunded, and the building is not '
                    'delivered if the state changes owner first. With the Economy Simulation rule Disabled, the cash '
                    'test still applies but nothing is spent.')
INVEST_LOC_ANCHOR = ' Available_Renewable_Investment_TT:0 "Has Available Mission Slots for Renewable Investments (Max 10 Concurrently)"\n'
INVEST_LOC_LINES = (
    ' cwic_investment_foreign_tt:0 "The selected state belongs to another country"',
    ' cwic_investment_quote_tt:0 "The selected state\'s development has not changed since it was selected"',
    *(f' cwic_investment_cost_{b}_tt:0 "Has more than $§Y[?cwic_inv_price_{b}|.2]B§!. {INVEST_COST_TEXT}"'
      for b in (5, 10, 15, 20)))


def expected_investment(decision):
    """Approved render of one Invest_in_ decision from its oracle render."""
    base = re.search(r'set_variable = \{ base_cost = (\d+) \}', decision).group(1)
    gate = ('NOT = { check_variable = { current_investment_state_scope = 0 } } check_variable = { cwic_inv_mult > 0 } '
            'custom_trigger_tooltip = { tooltip = cwic_investment_foreign_tt var:current_investment_state_scope = { '
            'NOT = { is_owned_by = ROOT } } } custom_trigger_tooltip = { tooltip = cwic_investment_quote_tt '
            'var:current_investment_state_scope = { check_variable = { state_development = ROOT.cwic_inv_dev } } } '
            f'custom_trigger_tooltip = {{ tooltip = cwic_investment_cost_{base}_tt check_variable = {{ '
            f'currentMoney > cwic_inv_price_{base} }} }}')
    old_gate = 'check_variable = { current_investment_state_scope > 0 }'
    legacy = (f'complete_effect = {{ set_variable = {{ base_cost = {base} }} multiply_variable = {{ base_cost = '
              'Investment_State.development_level_increase } set_temp_variable = { money_change_temp = base_cost } '
              'multiply_temp_variable = { money_change_temp = -1 } cwic_change_money = yes ')
    if decision.count(old_gate) != 1 or decision.count(legacy) != 1 or not decision.endswith(' } }'):
        raise ValueError('unexpected oracle investment decision')
    head, chain = decision.split(legacy)
    chain = chain[:-len(' } }')]
    chain = re.sub(r'Investment_State\.(\w+)', lambda m: INVEST_LENGTHS[m.group(1)], chain)
    chain = re.sub(r'set_variable = \{ (\w+_Investment_Slot_\d+)_Location = current_investment_state_scope \}',
                   r'\g<0> set_variable = { \1_Owner = cwic_inv_owner }', chain)
    return (head.replace(old_gate, gate) + 'complete_effect = { var:current_investment_state_scope = { OWNER = { '
            'set_variable = { ROOT.cwic_inv_owner = THIS } } } '
            f'set_temp_variable = {{ cwic_elective_cost = cwic_inv_price_{base} }} cwic_try_elective_spend = yes '
            f'effect_tooltip = {{ {chain} }} hidden_effect = {{ if = {{ limit = {{ check_variable = {{ '
            f'cwic_elective_paid = 1 }} }} {chain} }} }} }} }}')


def expected_investment_files(old):
    text = render(old.parse(INVEST_FILE))
    text, missions = re.subn(
        r'timeout_effect = \{ var:(\w+)_Location = \{ (add_building_construction = \{ [^{}]* \}) \} \}',
        r'timeout_effect = { var:\1_Location = { OWNER = { set_variable = { ROOT.cwic_inv_delivery_owner = THIS } } } '
        r'if = { limit = { check_variable = { cwic_inv_delivery_owner = \1_Owner } } var:\1_Location = { \2 } } }', text)
    decisions = [d for _, _, cat, _ in old.parse(INVEST_FILE) if isinstance(cat, list)
                 for d in cat if d[0].startswith('Invest_in_')]
    if missions != 120 or len(decisions) != 12:
        raise ValueError('investment oracle must hold 12 decisions and 120 slot missions')
    for decision in decisions:
        original = render([decision])
        if text.count(original) != 1:
            raise ValueError(f'{decision[0]}: ambiguous oracle decision')
        text = text.replace(original, expected_investment(original), 1)
    gui = render(old.parse(INVEST_GUI))
    quote = ' '.join(['set_variable = { ROOT.cwic_inv_dev = state_development }',
                      'set_variable = { ROOT.cwic_inv_mult = development_level_increase }',
                      *(f'set_variable = {{ ROOT.cwic_inv_{k} = {k}_length_construction }}'
                        for k in ('short', 'medium', 'long')),
                      *(f'set_variable = {{ ROOT.cwic_inv_price_{b} = development_level_increase }} '
                        f'multiply_variable = {{ ROOT.cwic_inv_price_{b} = {b} }}' for b in (5, 10, 15, 20))])
    last = 'if = { limit = { development_level_five_check = yes } set_variable = { development_level_increase = 2.25 } }'
    reset = 'set_variable = { root.current_investment_state_scope = 0 }'
    for before, after in ((' save_global_event_target_as = Investment_State', ''), (last, f'{last} {quote}'),
                          (reset, f'{reset} set_variable = {{ root.cwic_inv_mult = 0 }}')):
        if gui.count(before) != 1:
            raise ValueError(f'{INVEST_GUI}: expected one {before!r}')
        gui = gui.replace(before, after)
    return {INVEST_FILE: text, INVEST_GUI: gui}


def compare_investments(old, new, old_loc=None, new_loc=None):
    failures = [f'{path} differs from the approved investment hardening'
                for path, expected in expected_investment_files(old).items() if render(new.parse(path)) != expected]
    for path in INFLUENCE_CATEGORIES:
        if old.texts[path] != new.texts[path]:
            failures.append(f'{path}: the investment category must stay hidden and unchanged')
    old_loc = old_loc if old_loc is not None else read_many(old.rev, [INVEST_LOC])[INVEST_LOC]
    new_loc = new_loc if new_loc is not None else read_many(new.rev, [INVEST_LOC])[INVEST_LOC]
    if old_loc.count(INVEST_LOC_ANCHOR) != 1:
        raise ValueError(f'{INVEST_LOC}: expected one renewable slot line')
    if new_loc != old_loc.replace(INVEST_LOC_ANCHOR, INVEST_LOC_ANCHOR + ''.join(l + '\n' for l in INVEST_LOC_LINES)):
        failures.append(f'{INVEST_LOC} differs from the oracle plus the approved investment lines')
    return failures


def event_option_price(rows):
    """Option name -> posted price for the 14 live batch 3 purchases."""
    prices = {r['option']: -r['amount'] for r in rows if r['container'] in EVENT_PURCHASES
              and r['option'] == EVENT_PURCHASES[r['container']][0]}
    if len(prices) != len(EVENT_PURCHASES):
        raise ValueError('batch 3 oracle must hold 14 live paying options')
    paying = {name for names, _, _ in EVENT_PURCHASES_5.values() for name in names}
    fifth = {r['option']: -r['amount'] for r in rows if r['container'] in EVENT_PURCHASES_5
             and r['option'] in paying and r['direction'] == 'debit'}
    if len(fifth) != len(paying):
        raise ValueError('batch 5 oracle must hold five paying options')
    return {**prices, **fifth}


def event_paid_body(option):
    """Oracle option body without its name, weight and legacy posting (and the undefined USA80.5 cost text)."""
    def posting(item):
        if item[0] in POSTING:
            return True
        if item[0] == 'set_temp_variable' and isinstance(item[2], list):
            return item[2][0][0] in POSTING_TEMPS
        return item[0] == 'custom_effect_tooltip' and item[2] == 'decision_cost_money20'
    return [i for i in option if i[0] not in ('name', 'ai_chance') and not posting(i)]


def expected_event_option(option, alternative, price):
    name, p = first(option, 'name'), cell(price)
    paid = render(event_paid_body(option))
    alt = render([i for i in alternative if i[0] not in ('name', 'ai_chance', 'trigger')])
    weight = first(option, 'ai_chance')
    text = (f'name = {name} trigger = {{ check_variable = {{ currentMoney > {p} }} }} '
            + (f'ai_chance = {{ {render(weight)} }} ' if weight is not None else '')
            + f'custom_effect_tooltip = {name}_cost_tt set_temp_variable = {{ cwic_elective_cost = {p} }} '
            f'cwic_try_elective_spend = yes effect_tooltip = {{ {paid} }} hidden_effect = {{ if = {{ limit = {{ '
            f'check_variable = {{ cwic_elective_paid = 1 }} }} {paid} }}' + (f' else = {{ {alt} }}' if alt else '') + ' }')
    return render(parse(text))


def money_label(price):
    return f'{cell(price * 1000)}M' if price < 1 else f'{cell(price)}B'


def expected_event_files(old, rows):
    """{event file: approved render}, {English owner: [added lines]}."""
    prices = event_option_price(rows)
    files, added = {}, collections.defaultdict(list)

    def migrate(expected, ident, paying, alternative, owner):
        name = first(paying, 'name')
        original = render([('option', '=', paying, 0)])
        approved = 'option = { ' + expected_event_option(paying, alternative, prices[name]) + ' }'
        if expected.count(original) != 1:
            raise ValueError(f'{ident}: ambiguous oracle option')
        added[owner].append(f' {name}_cost_tt: "Costs §Y{money_label(prices[name])}§!{EVENT_UNPAID}"')
        return expected.replace(original, approved, 1)

    for path in EVENT_FILES + EVENT_FILES_5:
        files[path] = render(old.parse(path))
    for batch in (EVENT_PURCHASES, EVENT_PURCHASES_5):
        for path in EVENT_FILES + EVENT_FILES_5:
            for kind, _, body, offset in old.parse(path):
                ident = first(body, 'id') if isinstance(body, list) else None
                if ident not in batch:
                    continue
                options = values(body, 'option')
                if batch is EVENT_PURCHASES:
                    name, owner = batch[ident]
                    if len(options) != 2:
                        raise ValueError(f'{ident}: batch 3 events have exactly one alternative')
                    paying = next(o for o in options if first(o, 'name') == name)
                    files[path] = migrate(files[path], ident, paying, next(o for o in options if o is not paying), owner)
                    continue
                names, free, owner = batch[ident]
                if sorted(first(o, 'name') for o in options) != sorted((*names, free)):
                    raise ValueError(f'{ident}: unexpected batch 5 options')
                alternative = next(o for o in options if first(o, 'name') == free)
                for option in options:
                    if first(option, 'name') in names:
                        files[path] = migrate(files[path], ident, option, alternative, owner)
    for path, removed in EVENT_REMOVALS_5.items():
        if files[path].count(removed) != 1:
            raise ValueError(f'{path}: expected one {removed!r}')
        files[path] = files[path].replace(removed, '', 1)
    for path in files.keys() & TRANSFER_FILES:
        files[path] = with_transfers(old, path, files[path])
    return files, added


def compare_events(old, new, rows, old_loc=None, new_loc=None):
    files, added = expected_event_files(old, rows)
    failures = [f'{path} differs from the approved batch 3 options or preserved content'
                for path, expected in files.items() if render(new.parse(path)) != expected]
    owners = sorted(o for o in added if not o.endswith('CWIC_1990s_l_english.yml'))
    old_loc = old_loc if old_loc is not None else read_many(old.rev, owners)
    new_loc = new_loc if new_loc is not None else read_many(new.rev, owners)
    for owner in owners:
        base = old_loc[owner]
        for before, after in EVENT_TEXT_FIXES.get(owner, ()):
            if base.count(before) != 1:
                raise ValueError(f'{owner}: expected one {before!r}')
            base = base.replace(before, after)
        if new_loc[owner] != base + ''.join(line + '\n' for line in added[owner]):
            failures.append(f'{owner} differs from the oracle plus the approved batch 3 and 5 cost lines')
    if not all(re.sub('§.', '', line).isascii() for lines in added.values() for line in lines):
        failures.append('batch 3 or 5 cost lines are not ASCII')
    return failures


# ---------------------------------------------------------------------------- batch 6: decision obligations

CAM_FILE = 'common/decisions/CAM.txt'
CAM_DECISION = 'CAM_Raise_Indigenous_Units'
CAM_FLAG = 'cwic_paid_CAM_Raise_Indigenous_Units'
CAM_COST = 'cwic_cam_cost_500M_text'
CAM_LOCALISATION = 'localisation/english/CAM_decisions_l_english.yml'
CAM_COST_LINES = (
    f' {CAM_COST}: "£dollarsmall  §Y500M§!"',
    f' {CAM_COST}_blocked: "£dollarsmall  §R500M§!"',
    f' {CAM_COST}_tooltip: "It costs £dollarsmall  §Y500M§! now. The unit arrives in the capital after 30 days. '
    'This decision can be taken 4 times."')
US_HOUSE = 'common/decisions/US_HOUSE.txt'
USA_LOCALISATION = 'localisation/english/USA_misc_l_english.yml'
US_PREVIEW_ADDED = 'Food_for_Peace_Act'
US_TREASURY = re.compile(r'^( USA_CONGRESS_EFFECTS_\w+:0 ".*Treasury: -[\d.]+ billion)\.', re.M)
US_TREASURY_NEW = r'\1 if passed; any shortfall is borrowed.'
OBLIGATION_FILES = (CAM_FILE, US_HOUSE)


def obligation_rows(rows):
    """{decision: price} of the nine batch 6 executable postings at the oracle."""
    found = {r['container']: -r['amount'] for r in rows if r['batch'].startswith('6') and r['file'] in OBLIGATION_FILES}
    us = {r['container'] for r in rows if r['file'] == US_HOUSE and r['batch'].startswith('6')}
    if len(found) != 9 or CAM_DECISION not in found or len(us) != 8:
        raise ValueError('batch 6 oracle must hold nine executable obligations (eight US bills and CAM)')
    return found


def is_posting(item, temp='money_change_temp'):
    if item[0] == LITERAL:
        return True
    return item[0] == 'set_temp_variable' and isinstance(item[2], list) and item[2][0][0] == temp


def expected_cam(old_decision, price):
    name, _, body, _ = old_decision
    removal = first(body, 'remove_effect')
    kept = [i for i in removal if not is_posting(i)]
    debit = [i for i in removal if is_posting(i)]
    if render(debit) != f'set_temp_variable = {{ money_change_temp = -{cell(price)} }} cwic_change_money = yes':
        raise ValueError(f'{name}: unexpected oracle debit')
    eligibility = render(first(body, 'visible'))
    head = render([i for i in body if i[0] not in ('custom_cost_text', 'days_remove', 'remove_effect')])
    return render(parse(
        f'{name} = {{ {head} custom_cost_text = {CAM_COST} days_remove = {first(body, "days_remove")} '
        f'complete_effect = {{ if = {{ limit = {{ {eligibility} }} '
        f'set_temp_variable = {{ cwic_elective_cost = {cell(price)} }} cwic_try_elective_spend = yes '
        f'if = {{ limit = {{ {PAID} }} set_country_flag = {CAM_FLAG} }} }} }} '
        f'remove_effect = {{ if = {{ limit = {{ has_country_flag = {CAM_FLAG} }} clr_country_flag = {CAM_FLAG} '
        f'{render(kept)} }} }} }}'))


def passage(decision):
    """(vote-result branch body, preview body or None) of a US Congress decision's remove_effect."""
    removal = first(decision[2], 'remove_effect')
    hidden = first(removal, 'hidden_effect')
    return first(hidden, 'if'), first(removal, 'effect_tooltip')


def expected_us_house(old):
    expected = render(old.parse(US_HOUSE))
    decision = first_item(old.parse(US_HOUSE), US_PREVIEW_ADDED)
    branch, preview = passage(decision)
    if preview is not None:
        raise ValueError(f'{US_PREVIEW_ADDED}: oracle already has a preview')
    body = render([i for i in branch if i[0] not in ('limit', 'country_event')])
    original = render([('remove_effect', '=', first(decision[2], 'remove_effect'), 0)])
    approved = original.replace('custom_effect_tooltip = USA_CONGRESS_DECISION_VOTE_TT ',
                                f'custom_effect_tooltip = USA_CONGRESS_DECISION_VOTE_TT effect_tooltip = {{ {body} }} ', 1)
    if expected.count(original) != 1:
        raise ValueError(f'{US_PREVIEW_ADDED}: ambiguous oracle remove_effect')
    return expected.replace(original, approved, 1)


def first_item(items, key):
    """First block named key at any depth (decisions sit inside their category)."""
    return next(i for i, _ in walk(items) if i[0] == key and isinstance(i[2], list))


def us_obligations(mod, prices):
    """Per US bill: executable postings in the passed branch, posting prices in the preview, other postings."""
    detail = {}
    for name in (n for n in prices if n != CAM_DECISION):
        decision = first_item(mod.parse(US_HOUSE), name)
        branch, preview = passage(decision)
        price = -prices[name]

        def debits(items):
            return [number(assignment(i)[1]) for i, _ in walk(items) if is_posting(i) and i[0] != LITERAL]
        executable = sum(1 for i, _ in walk(decision[2]) if i[0] == LITERAL)
        previewed = sum(1 for i, _ in walk(preview or []) if i[0] == LITERAL)
        detail[name] = {'branch': debits(branch or []), 'preview': debits(preview or []), 'calls': executable,
                        'preview_calls': previewed, 'price': price}
    return detail


def compare_obligations(old, new, rows, old_loc=None, new_loc=None):
    prices = obligation_rows(rows)
    failures = []
    expected = render(old.parse(CAM_FILE))
    decision = first_item(old.parse(CAM_FILE), CAM_DECISION)
    expected = expected.replace(render([decision]), expected_cam(decision, prices[CAM_DECISION]), 1)
    if render(new.parse(CAM_FILE)) != expected:
        failures.append(f'{CAM_FILE} differs from the approved paid-at-activation order or preserved content')
    if LITERAL in re.sub(r'#[^\n]*', '', new.texts[CAM_FILE]):
        failures.append(f'{CAM_FILE} still calls {LITERAL}')
    if render(new.parse(US_HOUSE)) != expected_us_house(old):
        failures.append(f'{US_HOUSE} differs from the oracle plus the {US_PREVIEW_ADDED} passage preview')
    for name, item in us_obligations(new, prices).items():
        # One executable debit on passage at the oracle price; the preview mirrors it and never runs.
        if item['branch'] != [item['price']] or item['preview'] != [item['price']] or item['calls'] != 2 \
                or item['preview_calls'] != 1:
            failures.append(f'{name}: passage must post {item["price"]} once and preview it once: {item}')
    paths = [CAM_LOCALISATION, USA_LOCALISATION]
    old_loc = old_loc if old_loc is not None else read_many(old.rev, paths)
    new_loc = new_loc if new_loc is not None else read_many(new.rev, paths)
    cam = old_loc[CAM_LOCALISATION]
    anchor = cam.index(f' {CAM_DECISION}_tt:')
    if new_loc[CAM_LOCALISATION] != cam[:anchor] + ''.join(line + '\n' for line in CAM_COST_LINES) + cam[anchor:]:
        failures.append(f'{CAM_LOCALISATION} differs from the oracle plus the approved CAM cost variants')
    usa, count = US_TREASURY.subn(US_TREASURY_NEW, old_loc[USA_LOCALISATION])
    if count != 8:
        raise ValueError(f'{USA_LOCALISATION}: expected eight Congress treasury summaries, found {count}')
    if new_loc[USA_LOCALISATION] != usa:
        failures.append(f'{USA_LOCALISATION} differs from the oracle plus the eight passage-only treasury lines')
    if not all(re.sub('[§£]', '', line).isascii() for line in CAM_COST_LINES):
        failures.append('batch 6 cost lines are not ASCII')
    return failures


MAL_FILE = 'common/decisions/_generic_decisions.txt'
MAL_LOCALISATION = 'localisation/english/MAL_decisions_l_english.yml'
MAL_CATEGORY = 'MAL_ethnic_influence_bop_category'


def compare_mal(old, new, rows, old_loc=None, new_loc=None):
    purchases = {r['container']: r for r in rows if r['subbatch'] == '2d generic and influence'
                 and r['file'] == MAL_FILE}
    group = first(old.parse(MAL_FILE), MAL_CATEGORY)
    if len(purchases) != 20 or len(group) != 20 or {item[0] for item in group} != purchases.keys():
        return ['MAL oracle must contain exactly the 20 balance purchases']
    failures = []
    expected = render(old.parse(MAL_FILE))
    labels = {}
    for decision in group:
        name, _, body, _ = decision
        price = str(-purchases[name]['amount'])
        pp = int(first(body, 'cost'))
        key = f'cwic_mal_cost_{price.replace(".", "_")}_{pp}_text'
        labels[key] = ('200M' if price == '0.2' else price + 'B', pp)
        gate = f'has_political_power > {pp - 1}'
        debit, *rewards = first(body, 'complete_effect')
        if render([debit]) != f'ROOT = {{ set_temp_variable = {{ money_change_temp = -{price} }} cwic_change_money = yes }}':
            raise ValueError(f'{name}: unexpected oracle debit')
        keep = render([item for item in body if item[0] not in ('available', 'complete_effect')])
        keep = keep.replace(f'cost = {pp} ', 'cost = 0 ', 1)
        approved = (f'{name} = {{ {keep} custom_cost_trigger = {{ {gate} check_variable = {{ currentMoney > {price} }} }} '
                    f'custom_cost_text = {key} complete_effect = {{ if = {{ limit = {{ {gate} }} '
                    f'set_temp_variable = {{ cwic_elective_cost = {price} }} cwic_try_elective_spend = yes '
                    f'if = {{ limit = {{ {PAID} }} add_political_power = -{pp} {render(rewards)} }} }} }} }}')
        expected = expected.replace(render([decision]), approved, 1)
    if render(new.parse(MAL_FILE)) != expected:
        failures.append(f'{MAL_FILE} differs from the approved MAL decisions or preserved content')
    if old_loc is None:
        old_loc = read_many(old.rev, [MAL_LOCALISATION])[MAL_LOCALISATION]
    if new_loc is None:
        new_loc = read_many(new.rev, [MAL_LOCALISATION])[MAL_LOCALISATION]
    variants = []
    for key, (money, pp) in labels.items():
        text = f'£dollarsmall  §Y{money}§!  £pol_power  §Y{pp}§!'
        variants.extend((f' {key}: "{text}"', f' {key}_blocked: "{text.replace("§Y", "§R")}"',
                         f' {key}_tooltip: "It costs {text} to take this decision"'))
    anchor = old_loc.index(f' {MAL_CATEGORY}:')
    if new_loc != old_loc[:anchor] + '\n'.join(variants) + '\n\n' + old_loc[anchor:]:
        failures.append(f'{MAL_LOCALISATION} differs from the approved MAL cash and PP labels')
    return failures


# ---------------------------------------------------------------------------- batch 2e: country decisions

COUNTRY_OWNERS = {  # decision file: (cost key prefix, English owner of its cost texts, flag titles and modifiers)
    'common/decisions/Beijing_pact_decisions.txt': ('prc', 'localisation/english/PRC_decisions_l_english.yml'),
    'common/decisions/CWIC_1980_recovery.txt': ('c80', 'localisation/english/CWIC_1980_campaign_l_english.yml'),
    'common/decisions/FIN_1990s.txt': ('fin', 'localisation/english/CWIC_1990s_l_english.yml'),
    'common/decisions/FRE.txt': ('fre', 'localisation/english/FRE_misc_l_english.yml'),
    'common/decisions/Huks_Insurgency.txt': ('huk', 'localisation/english/HUK_misc_l_english.yml'),
    'common/decisions/Indonesia.txt': ('ino', 'localisation/english/INO_decisions_l_english.yml'),
    'common/decisions/KMT_China_decisions.txt': ('chi', 'localisation/english/CHI_decisions_l_english.yml'),
    'common/decisions/PRC_50s.txt': ('prc', 'localisation/english/PRC_decisions_l_english.yml'),
    'common/decisions/Pakistan_Elections_GUI_decsions.txt': ('pak', 'localisation/english/PAK_decisions_l_english.yml'),
    'common/decisions/SOV.txt': ('sov', 'localisation/english/SOV_misc_l_english.yml'),
    'common/decisions/VIN.txt': ('vin', 'localisation/english/VIN_misc_l_english.yml'),
    'common/decisions/WGR.txt': ('wgr', 'localisation/english/WGR_decisions_l_english.yml'),
}
KMT_MODIFIERS = 'common/dynamic_modifiers/KMT_dynamic_modifiers.txt'
SOV_MODIFIERS = 'common/dynamic_modifiers/SOV_dynamic_modifiers.txt'
# Native decision modifiers replaced by a paid-only dynamic modifier held for the decision's timer.
COUNTRY_MODIFIERS = {
    'Subsidize_Urban_State_Enterprises': ('CHI_Subsidize_Urban_State_Enterprises_modifier', KMT_MODIFIERS,
                                          'GFX_modifiers_warlords'),
    'Compensation_Landlords_with_Japanese_Assets': ('CHI_Compensation_Landlords_with_Japanese_Assets_modifier',
                                                    KMT_MODIFIERS, 'GFX_modifiers_warlords'),
    'SOV_Capital_Investments_Into_Light_Industry': ('SOV_Capital_Investments_Into_Light_Industry_modifier',
                                                    SOV_MODIFIERS, 'GFX_idea_partial_economic_mobilisation'),
}
# Native PP declared behind a custom cost: the engine never charged it (approved: do not introduce it).
SHADOWED_PP = {*(f'Indonesia_{i}' for i in range(1, 7)), 'FRE_CEFEO_Land_Settlement',
               'SOV_Renounce_claims_on_Turkish_territory'}
REQUIRED_PP = {'FRE_CEFEO_Land_Settlement': 15}
PRC_PP = 'PRC_50s_socialist_transformation_mao_cost'
DEBIT_PAIRS = {'cwic_change_money': 'money_change_temp', 'add_money_with_tooltip_effect': 'money_to_gain',
               'PRC_50s_spend_money_tt': 'temp_x'}
DEBIT_TIPS = {'spend_200_billion_now_TT', 'spend_5_billion_now_TT'}
FIN_SPEND = re.compile(r'Spend §Y[\d.]+§! treasury units?(?: and §Y\d+ Political Power§!)?\. ')
FIN_TIPS = ('FIN90_recapitalize_the_banks_tt', 'FIN90_guarantee_deposits_tt', 'FIN90_defend_the_markka_tt',
            'FIN90_municipal_employment_program_tt', 'FIN90_protect_the_welfare_state_tt',
            'FIN90_industrial_export_credits_tt', 'FIN90_fund_nokia_and_gsm_tt', 'FIN90_rural_relief_tt')
LOC_LINE = re.compile(r'^\s*([\w.\-]+):\d*\s*"(.*)"\s*$')


def money_text(price):
    return f'{int(price * 1000)}M' if price < 1 else f'{price.normalize():f}B'


def country_cost(prefix, price, pp):
    """(key, label, blocked, tooltip) for a cash price and an int, 'variable' or ('needs', n) PP term."""
    money = f'£dollarsmall  §Y{money_text(price)}§!'
    token = money_text(price).replace('.', '_')
    if isinstance(pp, tuple):
        key = f'cwic_{prefix}_cost_{token}_needs_{pp[1]}pp_text'
        need = f'£pol_power  §Y{pp[1]}§!'
        label, tooltip = f'{money}, needs {need}', f'It costs {money} to take this decision and needs {need}'
    else:
        shown = {None: '', 'variable': f'  £pol_power  §Y[?{PRC_PP}|2]§!'}.get(pp, f'  £pol_power  §Y{pp}§!')
        key = f'cwic_{prefix}_cost_{token}' + {None: '', 'variable': '_mao_pp'}.get(pp, f'_{pp}pp') + '_text'
        label = money + shown
        tooltip = f'It costs {label} to take this decision'
    return key, label, label.replace('§Y', '§R'), tooltip


def is_cash(item):
    text = render([item])
    return (item[0] == 'check_variable' and 'currentMoney' in text) or text == 'custom_trigger_tooltip = { tooltip = has_money }'


def strip_debit(items):
    """Items without the legacy debit pairs and their purchase tips; returns (items, number of debits)."""
    out, count, skip = [], 0, False
    for index, item in enumerate(items):
        if skip:
            skip = False
            continue
        key, _, value, _ = item
        following = items[index + 1] if index + 1 < len(items) else None
        if (key == 'set_temp_variable' and isinstance(value, list) and following and following[0] in DEBIT_PAIRS
                and following[2] == 'yes' and [k for k, *_ in value] == [DEBIT_PAIRS[following[0]]]):
            count += 1
            skip = True
            continue
        if key == 'custom_effect_tooltip' and value in DEBIT_TIPS:
            continue
        if key == 'hidden_effect' and isinstance(value, list):
            inner, found = strip_debit(value)
            count += found
            item = (key, '=', inner, item[3])
        out.append(item)
    return out, count


def country_terms(name, body, rows):
    """Approved price, charged PP and PP gate of one decision (2026-12-17 batch 2e choices 1-4)."""
    prices = {-r['amount'] for r in rows}
    if len(prices) != 1:
        raise ValueError(f'{name}: more than one oracle price')
    price = prices.pop().normalize()
    cost = first(body, 'cost')
    manual = [v for item, _ in walk(first(body, 'complete_effect')) if item[0] == 'add_political_power'
              and (v := number(item[2])) is not None and v < 0]
    if name in REQUIRED_PP:
        return price, None, ('needs', REQUIRED_PP[name]), None
    if manual:
        return price, None, int(-manual[0]), None
    if name in SHADOWED_PP or cost in (None, '0'):
        return price, None, None, None
    if cost == PRC_PP:
        return price, 'variable', 'variable', parse(f'check_variable = {{ {PRC_PP} > 0 }} '
                                                    f'NOT = {{ check_variable = {{ political_power < {PRC_PP} }} }}')
    charge = int(cost)
    return price, charge, charge, parse(f'has_political_power > {charge - 1}')


def paid_spend(price, paid):
    return parse(f'set_temp_variable = {{ cwic_elective_cost = {price:f} }} cwic_try_elective_spend = yes '
                 f'if = {{ limit = {{ {PAID} }} {render(paid)} }}')


def expected_country(name, body, rows, prefix):
    """Approved batch 2e decision rebuilt from its oracle body; returns (items, cost key, flag, modifier)."""
    price, charge, shown, gate = country_terms(name, body, rows)
    cash = parse(f'check_variable = {{ currentMoney > {price:f} }}')
    key = country_cost(prefix, price, shown)[0]
    custom = first(body, 'custom_cost_trigger')
    if custom is not None:
        if gate or sum(map(is_cash, custom)) != 1:
            raise ValueError(f'{name}: unexpected oracle custom cost')
        custom = [cash[0] if is_cash(item) else item for item in custom]
    else:
        custom = (gate or []) + cash
    available = [item for item in first(body, 'available', []) if not is_cash(item)]
    revalidate = ([item for item in custom if not is_cash(item)] + available
                  + first(body, 'target_root_trigger', []) + first(body, 'target_trigger', []))
    modifier = COUNTRY_MODIFIERS.get(name, (None,))[0]
    remove = first(body, 'remove_effect')
    flag = 'cwic_paid_' + name if (remove or modifier) else None
    state = flag and first(body, 'target_array') is not None
    proof = parse(f'FROM = {{ set_state_flag = {flag} }}' if state else f'set_country_flag = {flag}') if flag else []
    pay = proof[:]
    if charge == 'variable':
        pay += parse(f'set_temp_variable = {{ cwic_prc_pp_payment = {{ value = {PRC_PP} multiply = -1 }} }} '
                     'add_political_power = cwic_prc_pp_payment')
    elif charge:
        pay += parse(f'add_political_power = -{charge}')
    if modifier:
        pay += parse(f'add_dynamic_modifier = {{ modifier = {modifier} }}')
    complete = first(body, 'complete_effect')
    if name == 'WGR_Request_American_Armor':
        branches = []
        for branch_key, _, branch, offset in complete:
            limit, *rest = branch
            stripped, count = strip_debit(rest)
            if limit[0] != 'limit' or count != 1:
                raise ValueError(f'{name}: unexpected armor branch')
            branches.append((branch_key, '=', [limit] + paid_spend(price, pay + stripped), offset))
        inner = branches
    else:
        stripped, count = strip_debit(complete)
        if count != 1:
            raise ValueError(f'{name}: expected one oracle debit, found {count}')
        inner = paid_spend(price, pay + stripped)
    complete = parse(f'if = {{ limit = {{ {render(revalidate)} }} {render(inner)} }}') if revalidate else inner
    if flag:
        test = f'FROM = {{ has_state_flag = {flag} }}' if state else f'has_country_flag = {flag}'
        clear = f'FROM = {{ clr_state_flag = {flag} }}' if state else f'clr_country_flag = {flag}'
        drop = f' remove_dynamic_modifier = {{ modifier = {modifier} }}' if modifier else ''
        guarded = parse(f'if = {{ limit = {{ {test} }} {clear}{drop} {render(remove or [])} }}')
    out = []
    for item in body:
        field = item[0]
        if field == 'available':
            if available or not any(map(is_cash, item[2])):
                out.append((field, '=', available, 0))
            continue
        if field == 'modifier' and modifier:
            continue
        if field == 'cost':
            out.append((field, '=', '0', 0))
            continue
        if field == 'custom_cost_trigger':
            out.append((field, '=', custom, 0))
            continue
        if field == 'custom_cost_text':
            out.append((field, '=', key, 0))
            continue
        if field == 'complete_effect':
            if first(body, 'custom_cost_trigger') is None:
                out += [('custom_cost_trigger', '=', custom, 0), ('custom_cost_text', '=', key, 0)]
            out.append((field, '=', complete, 0))
            if flag and remove is None:
                out.append(('remove_effect', '=', guarded, 0))
            continue
        if field == 'remove_effect' and flag:
            out.append((field, '=', guarded, 0))
            continue
        out.append(item)
        if field == 'cancel_trigger' and flag:
            out += parse(f'cancel_effect = {{ clr_country_flag = {flag} }}')
    return out, key, flag, modifier


def country_title(text):
    return re.sub(r'£\S+\s*', '', text).strip()


def expected_country_files(old, rows, english_table):
    """{decision file: approved render}, {English owner: [added lines]} and {modifier file: added definitions}."""
    purchases = collections.defaultdict(list)
    for r in rows:
        if r['subbatch'] == '2e country decisions':
            purchases[r['file'], r['container']].append(r)
    if len(purchases) != 70 or sum(map(len, purchases.values())) != 71:
        raise ValueError('batch 2e oracle must hold 71 sites in 70 decisions')
    files, added, modifiers, seen = {}, collections.defaultdict(list), collections.defaultdict(list), set()
    for path, (prefix, owner) in COUNTRY_OWNERS.items():
        expected = render(old.parse(path))
        for _, _, group, _ in old.parse(path):
            for name, _, body, offset in group if isinstance(group, list) else ():
                if (path, name) not in purchases:
                    continue
                approved, key, flag, modifier = expected_country(name, body, purchases[path, name], prefix)
                original = render([(name, '=', body, offset)])
                if expected.count(original) != 1:
                    raise ValueError(f'{name}: ambiguous oracle decision')
                expected = expected.replace(original, render([(name, '=', approved, 0)]), 1)
                price, _, shown, _ = country_terms(name, body, purchases[path, name])
                if key not in seen:
                    seen.add(key)
                    _, label, blocked, tooltip = country_cost(prefix, price, shown)
                    added[owner] += [f' {key}: "{label}"', f' {key}_blocked: "{blocked}"',
                                     f' {key}_tooltip: "{tooltip}"']
                title = country_title(english_table[name])
                if flag:
                    added[owner].append(f' {flag}: "Paid: {title}"')
                if modifier:
                    added[owner].append(f' {modifier}: "{title}"')
                    native = render(first(body, 'modifier'))
                    target, icon = COUNTRY_MODIFIERS[name][1:]
                    modifiers[target].append(f'{modifier} = {{ icon = {icon} {native} }}')
        files[path] = with_transfers(old, path, expected)
    for price, pp in (('0.3', 10), ('0.15', None)):
        key, label, blocked, tooltip = country_cost('sov', Decimal(price), pp)
        added[COUNTRY_OWNERS[SOV_AID][1]] += [
            f' {key}: "{label}"', f' {key}_blocked: "{blocked}"', f' {key}_tooltip: "{tooltip}"']
    return files, added, modifiers


def country_localisation(owner, old):
    if not owner.endswith('CWIC_1990s_l_english.yml'):
        return old
    lines = old.split('\n')
    for index, line in enumerate(lines):
        if (m := LOC_LINE.match(line)) and m[1] in FIN_TIPS:
            lines[index], count = FIN_SPEND.subn('', line)
            if count != 1:
                raise ValueError(f'{m[1]}: expected one purchase sentence')
    return '\n'.join(lines)


def compare_countries(old, new, rows, english_table=None, old_loc=None, new_loc=None):
    english_table = english_table if english_table is not None else english(old.rev)
    files, added, modifiers = expected_country_files(old, rows, english_table)
    failures = []
    for path, expected in files.items():
        if render(new.parse(path)) != expected:
            failures.append(f'{path} differs from the approved country decisions or preserved content')
    for path in (KMT_MODIFIERS, SOV_MODIFIERS):
        if render(new.parse(path)) != ' '.join([render(old.parse(path)), *modifiers[path]]):
            failures.append(f'{path} differs from the oracle plus the approved paid modifiers')
    owners = sorted({owner for _, owner in COUNTRY_OWNERS.values()})
    old_loc = old_loc if old_loc is not None else read_many(old.rev, owners)
    new_loc = new_loc if new_loc is not None else read_many(new.rev, owners)
    events_added = expected_event_files(old, rows)[1]
    for owner in owners:
        base = country_localisation(owner, old_loc[owner])
        expected = base + ('' if base.endswith('\n') else '\n') + ''.join(
            line + '\n' for line in added[owner] + events_added.get(owner, []))
        if new_loc[owner] != expected:
            failures.append(f'{owner} differs from the oracle plus the approved cost, flag and modifier strings')
        if not all(re.sub('§.|£', '', line).isascii() for line in added[owner]):
            failures.append(f'{owner}: added strings are not ASCII')
    return failures


# ---------------------------------------------------------------------------- batch 7: VIE faction GUI and FRA

SECT_EFFECTS = 'common/scripted_effects/VIE_Effects.txt'
SECT_TRIGGERS = 'common/scripted_triggers/VIE_Triggers.txt'
SECT_GUI = 'common/scripted_guis/South_Vietnam_gui.txt'
SECT_FILES = (SECT_EFFECTS, SECT_TRIGGERS, SECT_GUI)
SECT_DISPATCH = 'vietnam_faction_ui_decision_click'
SECT_ROW = 'vietnam_factionalism_decisions_list^i'
# Approved 2026-12-18: {row: (political power charged, actual cash price)}.
SECT_PAID = {102: (40, 5), 114: (25, 2), 202: (40, 5), 203: (40, 7), 214: (25, 2), 303: (40, 10), 314: (25, 2),
             402: (35, 5), 403: (40, 10), 414: (25, 2), 502: (40, 5), 503: (45, 15), 514: (25, 2), 602: (40, 5),
             603: (40, 7), 614: (25, 2)}
SECT_DEFAULT = (40, 5)
# FACTION_OVERVIEW_DISPLAY values that list each faction's rows: sect slot first, then warlord aliases.
SECT_DISPLAYS = {1: (1, 7), 2: (2, 6, 13), 3: (3,), 4: (4, 9, 10, 11, 12), 5: (5, 8), 6: (14,)}
SECT_RECEIPTS = 7
FRA_SITE = ('common/scripted_effects/building_scripted_effects.txt', 'add_three_owned_controlled_office_parks')


def sect_any(ids):
    checks = ' '.join(f'check_variable = {{ {SECT_ROW} = {i} }}' for i in ids)
    return checks if len(ids) == 1 else f'OR = {{ {checks} }}'


def sect_displays(displays):
    checks = ' '.join(f'check_variable = {{ FACTION_OVERVIEW_DISPLAY = {d} }}' for d in displays)
    return checks if len(displays) == 1 else f'OR = {{ {checks} }}'


def expected_sect_triggers():
    """The approved shared preview and execution eligibility, generated from the price table."""
    factions = ' '.join(
        f'{"if" if f == 1 else "else_if"} = {{ limit = {{ check_variable = {{ {SECT_ROW} < {(f + 1) * 100} }} }} '
        f'{sect_displays(d)} }}' for f, d in SECT_DISPLAYS.items() if f < 6)
    factions += f' else = {{ {sect_displays(SECT_DISPLAYS[6])} }}'
    groups = collections.defaultdict(list)
    for row, cost in SECT_PAID.items():
        groups[cost].append(row)
    priced = ' '.join(
        f'{"if" if n == 0 else "else_if"} = {{ limit = {{ {sect_any(groups[cost])} }} '
        f'NOT = {{ has_political_power < {cost[0]} }} set_temp_variable = {{ cwic_elective_cost = {cost[1]} }} }}'
        for n, cost in enumerate(sorted(c for c in groups if c != SECT_DEFAULT)))
    priced += (f' else = {{ NOT = {{ has_political_power < {SECT_DEFAULT[0]} }} '
               f'set_temp_variable = {{ cwic_elective_cost = {SECT_DEFAULT[1]} }} }}')
    return parse(
        f'vietnam_sect_paid_row = {{ check_variable = {{ i > -1 }} '
        f'check_variable = {{ i < vietnam_factionalism_decisions_list^num }} {sect_any(sorted(SECT_PAID))} }} '
        f'vietnam_sect_paid_decision_eligible = {{ set_temp_variable = {{ cwic_elective_cost = 0 }} tag = VIE '
        f'has_country_flag = activate_sect_menu OR = {{ is_ai = yes check_variable = {{ show_vie_sect_gui = 1 }} }} '
        f'vietnam_sect_paid_row = yes NOT = {{ has_country_flag = Recent_VIE_Sect_Decision }} '
        f'vietnam_sect_pseudo_decision_enabled = yes {factions} {priced} cwic_can_afford_elective = yes }}')


SECT_CLICK = (
    'vietnam_sect_paid_decision_click = { if = { limit = { vietnam_sect_paid_decision_eligible = yes } '
    f'cwic_try_elective_spend = yes if = {{ limit = {{ {PAID} }} '
    'set_country_flag = { flag = Recent_VIE_Sect_Decision days = 3 value = 1 } '
    f'{SECT_DISPATCH} = yes }} }} else = {{ effect_tooltip = {{ {SECT_DISPATCH} = yes }} }} '
    'set_temp_variable = { cwic_elective_cost = 0 } }')
SECT_GUI_EDITS = (
    ('decision_item_bg_click = { set_country_flag = { flag = Recent_VIE_Sect_Decision days = 3 value = 1 } '
     f'{SECT_DISPATCH} = yes }}',
     'decision_item_bg_click = { if = { limit = { vietnam_sect_paid_row = yes } vietnam_sect_paid_decision_click = yes } '
     'else = { set_country_flag = { flag = Recent_VIE_Sect_Decision days = 3 value = 1 } '
     f'{SECT_DISPATCH} = yes }} }}'),
    ('decision_item_bg_click_enabled = { NOT = { has_country_flag = Recent_VIE_Sect_Decision } '
     'has_political_power > 15 vietnam_sect_pseudo_decision_enabled = yes }',
     'decision_item_bg_click_enabled = { if = { limit = { vietnam_sect_paid_row = yes } '
     'vietnam_sect_paid_decision_eligible = yes } else = { NOT = { has_country_flag = Recent_VIE_Sect_Decision } '
     'has_political_power > 15 vietnam_sect_pseudo_decision_enabled = yes } }'),
    ('modifier = { factor = 0 NOT = { vietnam_sect_pseudo_decision_enabled = yes } }',
     'modifier = { factor = 0 NOT = { vietnam_sect_pseudo_decision_enabled = yes } } '
     'modifier = { factor = 0 vietnam_sect_paid_row = yes NOT = { vietnam_sect_paid_decision_eligible = yes } }'))
SECT_MONEY_GATE = re.compile(r'^(currentMoney > \d+|(Five|Ten|Fifteen)_Money_Requirement_NOT_MET)$')


def sect_branch_row(body):
    """Row ID selected by a dispatcher or pseudo-trigger branch, or None."""
    limit = first(body, 'limit') if first(body, 'limit') is not None else body
    for item in limit:
        if item[0] == 'check_variable' and isinstance(item[2], list) and item[2][0][0] == SECT_ROW:
            return int(item[2][0][2])
    return None


def expected_sect_effects(old):
    """Oracle VIE effects minus the 16 debits, plus the funded click ahead of the dispatcher."""
    items, found = [], set()
    for item in old.parse(SECT_EFFECTS):
        if item[0] != SECT_DISPATCH:
            items.append(item)
            continue
        body = []
        for branch in item[2]:
            row = sect_branch_row(branch[2]) if isinstance(branch[2], list) and branch[0] in ('if', 'else_if') else None
            if row in SECT_PAID:
                pp, price = SECT_PAID[row]
                inner = branch[2]
                debit = [n for n, i in enumerate(inner) if i[0] == 'set_temp_variable'
                         and render([i]) == f'set_temp_variable = {{ money_to_gain = -{price} }}']
                charges = [i for i in inner if i[0] == 'add_political_power']
                if len(debit) != 1 or inner[debit[0] + 1][0] != 'add_money_with_tooltip_effect' \
                        or [render([c]) for c in charges] != [f'add_political_power = -{pp}']:
                    raise ValueError(f'row {row}: oracle charge differs from {pp} PP / {price} D')
                branch = (branch[0], branch[1], inner[:debit[0]] + inner[debit[0] + 2:], branch[3])
                found.add(row)
            body.append(branch)
        items += parse(SECT_CLICK) + [(item[0], item[1], body, item[3])]
    if found != set(SECT_PAID):
        raise ValueError(f'batch 7 oracle rows missing: {sorted(set(SECT_PAID) - found)}')
    return render(items)


def expected_sect_trigger_file(old):
    items = []
    for item in old.parse(SECT_TRIGGERS):
        if item[0] == 'vietnam_sect_pseudo_decision_enabled':
            items += expected_sect_triggers()
            groups = []
            for group in item[2]:
                if group[0] != 'OR':
                    groups.append(group)
                    continue
                branches = []
                for branch in group[2]:
                    row = sect_branch_row(branch[2]) if branch[0] == 'AND' else None
                    if row in SECT_PAID:
                        kept = [i for i in branch[2] if not SECT_MONEY_GATE.match(
                            re.sub(r'^(check_variable|NOT) = \{ (has_country_flag = )?(.*) \}$', r'\3', render([i])))]
                        if len(branch[2]) - len(kept) not in (0, 2):
                            raise ValueError(f'row {row}: unexpected oracle money gate')
                        branch = (branch[0], branch[1], kept, branch[3])
                    branches.append(branch)
                groups.append((group[0], group[1], branches, group[3]))
            item = (item[0], item[1], groups, item[3])
        items.append(item)
    return render(items)


def expected_sect_gui(old):
    text = render(old.parse(SECT_GUI))
    for before, after in SECT_GUI_EDITS:
        if text.count(before) != 1:
            raise ValueError(f'{SECT_GUI}: oracle anchor not unique: {before[:60]}')
        text = text.replace(before, after, 1)
    return text


def expected_sect_localisation(loc):
    """VIE requirement text: strict cash above the actual price, inclusive PP at the actual debit."""
    for row, (pp, price) in SECT_PAID.items():
        line = re.search(rf'^ VIE_SECT_DECISION_REQ_{row}: "(.*)"\r?$', loc, re.M)
        old_text = line[1]
        power = f'Has at least §Y{pp} Political Power§!\\n'
        if not old_text.startswith(power):
            raise ValueError(f'row {row}: oracle requirement does not start with {pp} PP')
        rest = re.sub(r'^Has at least \$§G\d+B§!\\n', '', old_text[len(power):])
        new_text = f'{power}Has more than $§G{price}B§!\\n{rest}'
        loc = loc[:line.start(1)] + new_text + loc[line.end(1):]
    return loc


def compare_sects(old, new, old_rows, new_rows, old_loc=None, new_loc=None):
    failures = []
    if render(new.parse(SECT_EFFECTS)) != expected_sect_effects(old):
        failures.append(f'{SECT_EFFECTS} differs from the oracle minus 16 debits plus the funded faction click')
    if render(new.parse(SECT_TRIGGERS)) != expected_sect_trigger_file(old):
        failures.append(f'{SECT_TRIGGERS} differs from the approved shared eligibility or cash-gate removal')
    if render(new.parse(SECT_GUI)) != expected_sect_gui(old):
        failures.append(f'{SECT_GUI} differs from the approved paid-row routing, enabled trigger or AI zero')
    old_sect = [r for r in old_rows if r['batch'].startswith('7')]
    new_sect = [r for r in new_rows if r['batch'].startswith('7')]
    if len(old_sect) != 17 or sorted(-r['amount'] for r in old_sect if r['file'] == SECT_EFFECTS) != \
            sorted(price for _, price in SECT_PAID.values()):
        raise ValueError('batch 7 oracle must hold the 16 VIE faction debits and FRA')
    fra = [(r['file'], r['container'], r['posting'], r['amount'], r['class']) for r in old_sect
           if (r['file'], r['container']) == FRA_SITE]
    if [(r['file'], r['container'], r['posting'], r['amount'], r['class']) for r in new_sect] != fra or len(fra) != 1:
        failures.append(f'batch 7 must leave only the compulsory FRA payment: {[r["container"] for r in new_sect]}')
    receipts = [(r['amount'], r['class']) for r in new_rows if r['file'] == SECT_EFFECTS]
    if receipts != [(r['amount'], r['class']) for r in old_rows if r['file'] == SECT_EFFECTS
                    and r['direction'] != 'debit'] or len(receipts) != SECT_RECEIPTS:
        failures.append(f'VIE faction receipts changed: {receipts}')
    old_loc = old_loc if old_loc is not None else read_many(old.rev, [VIE_LOCALISATION])[VIE_LOCALISATION]
    new_loc = new_loc if new_loc is not None else read_many(new.rev, [VIE_LOCALISATION])[VIE_LOCALISATION]
    expected = expected_sect_localisation(old_loc)
    for row in SECT_PAID:
        key = re.compile(rf'^ VIE_SECT_DECISION_REQ_{row}: .*$', re.M)
        if key.findall(new_loc) != key.findall(expected):
            failures.append(f'VIE_SECT_DECISION_REQ_{row} differs from the approved requirement text')
    return failures


# ---------------------------------------------------------------------------- batch 4: focus costs

# Approved 2026-12-18: the 17 selection orders pay their actual price at selection with strict surplus;
# {focus: (file, price, English requirement key, English owner)}.
FOCUS_FILE_PAK = 'common/national_focus/60s_PAK_Ayub_Khan_1965.txt'
FOCUS_FILE_PDG = 'common/national_focus/GPLA_1950s.txt'
FOCUS_FILE_SWE = 'common/national_focus/SWE_50s.txt'
FOCUS_FILE_MLA = 'common/national_focus/Shared_MLA_MQJ.txt'
FOCUS_LOC = {'PAK': 'localisation/english/PAK_focus_l_english.yml', 'PDG': 'localisation/english/PDG_focus_l_english.yml',
             'KMT': 'localisation/english/ROC_2_l_english.yml', 'SWE': 'localisation/english/SWE_focus_l_english.yml',
             'SAU': 'localisation/english/SAU_focus_l_english.yml', 'MLA': 'localisation/english/MLA_focus_l_english.yml'}
FOCUS_PAID = {
    'PAK_Reduce_Restrictions_On_Frontier_Tribes': (FOCUS_FILE_PAK, 25, 'PAK'),
    'PDG_Construct_Hotels_in_Amaliado': (FOCUS_FILE_PDG, 50, 'PDG'),
    'PDG_Build_Beach_Resorts_on_Crete': (FOCUS_FILE_PDG, 50, 'PDG'),
    'PDG_Rehabilitate_Ancient_Greek_Architecture': (FOCUS_FILE_PDG, 50, 'PDG'),
    'PDG_Establish_Greece_as_the_Tourist_Hotspot_of_the_Eastern_Bloc': (FOCUS_FILE_PDG, 200, 'PDG'),
    'KMT_Crackdown_on_Organized_Crime': ('common/national_focus/KMT_1950s_Victory.txt', 50, 'KMT'),
    'SWE_Expand_Funding_for_AB_Atomenergi': (FOCUS_FILE_SWE, 50, 'SWE'),
    'SWE_Produce_Heavy_Water_in_Ljungaverk': (FOCUS_FILE_SWE, 25, 'SWE'),
    'SWE_Seek_Norwegian_Heavy_Water': (FOCUS_FILE_SWE, 50, 'SWE'),
    'SWE_Accomdate_the_S_Program': (FOCUS_FILE_SWE, 50, 'SWE'),
    'SWE_Fund_Atomic_and_Robotic_Research_Grants': (FOCUS_FILE_SWE, 50, 'SWE'),
    'SWE_Continue_the_Domestic_Program': (FOCUS_FILE_SWE, 50, 'SWE'),
    'SAU_expansion_of_the_great_mosque_of_mecca': ('common/national_focus/Saudi_60s.txt', 50, 'SAU'),
    'MLA_The_Laotian_Civil_War': (FOCUS_FILE_MLA, 25, 'MLA'),
    'MLA_The_Cambodian_Civil_War': (FOCUS_FILE_MLA, 25, 'MLA'),
    'MLA_The_Burmese_Civil_War': (FOCUS_FILE_MLA, 25, 'MLA'),
    'MLA_Malaysian_Boots_on_the_Ground': (FOCUS_FILE_MLA, 25, 'MLA'),
}
# Batch 4 rows that stay legacy: dormant or uncertain selection orders (approved hold).
FOCUS_HELD_STARTS = 6
# Obsolete completion price repeats removed from compulsory focuses (the Finance breakdown stays):
# {(file, focus): tooltip key}.
FOCUS_TIP_REMOVALS = {
    ('common/national_focus/MOR_1950s.txt', 'MOR_Enact_the_Reforms'): 'spend_250_TT',
    ('common/national_focus/Saudi_60s.txt', 'SAU_desalination_projects'): 'spend_500_billion_now_TT',
    **{('common/national_focus/MLA_60s.txt', f): 'sov_minus_100_bil_tooltip' for f in (
        'MLA_Continue_the_Mass_Literacy_Campaign', 'MLA_The_New_Life_Initiative', 'MLA_Provide_For_the_People',
        'MLA_Establish_the_Malaysian_Mining_Industry')},
}
FOCUS_START_TIPS = {'has_money', 'has_25_money', 'has_50_money', 'has_200_money'}
FOCUS_PRICE_TIPS = {'spend_50_billion_now_TT', 'spend_200_billion_now_TT'}
FOCUS_OVERRIDES = {'cancel_if_invalid': 'no', 'continue_if_invalid': 'yes'}
FOCUS_FILES = tuple(sorted({f for f, _, _ in FOCUS_PAID.values()} | {f for f, _ in FOCUS_TIP_REMOVALS}))
# Completion obligations whose hidden charge gets an owner-local English price: (file, key, old text, new text).
FOCUS_TEXT_FIXES = (
    ('localisation/english/FIN_misc_l_english.yml', 'fin_sov_aid_tt',
     '§YWe will ask the Soviets for some economic aid along with some industrial aid.',
     '§YWe will ask the Soviets for some economic aid along with some industrial aid.§!\\nCompleting this focus costs '
     '$§R5B§!; any shortfall is borrowed. With the Economy Simulation rule Disabled, nothing is spent.'),
    ('localisation/english/FIN_focus_l_english.yml', 'FIN_tyollisyystyot_desc',
     'Työllistymisohjelma (Employment program) is a proposed idea in which the government offers simple labour jobs '
     'to reduce unemployment.\\nThis will take 1 Billion from your budget.',
     'Tyollistymisohjelma (Employment program) is a proposed idea in which the government offers simple labour jobs '
     'to reduce unemployment.\\nCompleting this focus costs $1B; any shortfall is borrowed. With the Economy '
     'Simulation rule Disabled, nothing is spent.'),
)


# A refused start blocks its own cash clause until the engine cancels it (round 3 probes: an unpaid start
# whose cash recovered in the same tick otherwise continued to completion).
FOCUS_REFUSAL_DAYS = 7


def focus_flag(focus):
    return f'cwic_focus_paid_{focus}'


def focus_refused_flag(focus):
    return f'cwic_focus_refused_{focus}'


def focus_start_key(owner, price):
    return f'{owner}_focus_start_cost_{price}_tt'


def focus_start_text(price):
    return (f'Has more than $§G{price}B§!. Paid in full when the focus is selected, never on credit; if payment fails '
            f'then, the focus is dropped and can be selected again after {FOCUS_REFUSAL_DAYS} days. Once paid, a '
            'resumed focus is not charged again and nothing is refunded if it is cancelled. With the Economy '
            'Simulation rule Disabled, the cash test still applies but nothing is spent.')


def focus_start_lines():
    """Expected new English requirement lines by owner file."""
    lines = collections.defaultdict(set)
    for _, price, owner in FOCUS_PAID.values():
        lines[FOCUS_LOC[owner]].add(f' {focus_start_key(owner, price)}:0 "{focus_start_text(price)}"')
    return lines


def focus_paid_blocks(focus, price, owner):
    flag, refused = focus_flag(focus), focus_refused_flag(focus)
    tip = (f'custom_trigger_tooltip = {{ tooltip = {focus_start_key(owner, price)} OR = {{ has_country_flag = {flag} '
           f'AND = {{ NOT = {{ has_country_flag = {refused} }} check_variable = {{ currentMoney > {price} }} }} }} }}')
    select = (f'if = {{ limit = {{ NOT = {{ has_country_flag = {flag} }} }} set_temp_variable = {{ cwic_elective_cost = '
              f'{price} }} cwic_try_elective_spend = yes if = {{ limit = {{ {PAID} }} set_country_flag = {flag} }} '
              f'else = {{ set_country_flag = {{ flag = {refused} days = {FOCUS_REFUSAL_DAYS} value = 1 }} }} }}')
    return parse(tip), parse(select)


def focus_cash_gate(item, price):
    """True for an oracle start cash check at the price (plain or inside its tooltip); raises on a different price."""
    text = render([item])
    if item[0] == 'custom_trigger_tooltip' and isinstance(item[2], list) \
            and first(item[2], 'tooltip') in FOCUS_START_TIPS:
        found = re.findall(r'currentMoney > ([\d.]+)', text)
    elif item[0] == 'check_variable' and 'currentMoney' in text:
        found = re.findall(r'currentMoney > ([\d.]+)', text)
        if not found:
            raise ValueError(f'unexpected cash check {text}')
    else:
        return False
    if any(Decimal(p) != price for p in found):
        raise ValueError(f'oracle start gate {text} is not at {price}')
    return True


def strip_tips(items, keys):
    out = []
    for item in items:
        if item[0] == 'custom_effect_tooltip' and item[2] in keys:
            continue
        if isinstance(item[2], list) and item[0] not in ('limit', 'available'):
            item = (item[0], item[1], strip_tips(item[2], keys), item[3])
        out.append(item)
    return out


def expected_paid_focus(focus, body, price, owner):
    """The oracle focus with its legacy start replaced by the approved funded start."""
    tip, select = focus_paid_blocks(focus, price, owner)
    old_select = render(first(body, 'select_effect'))
    if old_select not in (f'set_temp_variable = {{ money_change_temp = -{price} }} cwic_change_money = yes',
                          f'set_temp_variable = {{ money_to_gain = -{price} }} add_money_with_tooltip_effect = yes'):
        raise ValueError(f'{focus}: oracle select_effect is not a legacy {price} D debit: {old_select}')
    rewards = [n for n, item in enumerate(body) if item[0] == 'completion_reward']
    items = []
    for n, item in enumerate(body):
        if item[0] in FOCUS_OVERRIDES:
            if item[2] != FOCUS_OVERRIDES[item[0]]:
                raise ValueError(f'{focus}: unexpected {item[0]} = {item[2]}')
            continue
        if item[0] == 'available':
            kept = [i for i in item[2] if not focus_cash_gate(i, price)]
            item = (item[0], item[1], kept + tip, item[3])
        elif item[0] == 'select_effect':
            if first(body, 'available') is None:
                items.append(('available', '=', tip, None))
            item = (item[0], item[1], select, item[3])
        elif item[0] == 'completion_reward':
            inner = strip_tips(item[2], FOCUS_PRICE_TIPS)
            if n == rewards[-1]:
                inner = inner + [('clr_country_flag', '=', focus_flag(focus), None)]
            item = (item[0], item[1], inner, item[3])
        items.append(item)
    return items


def focus_definitions(items):
    for item, _ in walk(items):
        if item[0] in ('focus', 'shared_focus') and isinstance(item[2], list):
            yield first(item[2], 'id'), item


# Approved 2026-12-22: {(file, focus): (oracle amount, amount)} of content loans resized to their historical scale.
FOCUS_LOAN_AMOUNTS = {(FOCUS_FILE_SWE, 'SWE_Increased_Marshall_Plan_Aid'): ('250', '2.8')}


def resized_loan(items, before, after):
    """Return (items, replacements) with the loan amount changed at any depth."""
    out, count = [], 0
    for item in items:
        if isinstance(item[2], list):
            body, n = resized_loan(item[2], before, after)
            item, count = (item[0], item[1], body, item[3]), count + n
        elif item[0] == 'purchase_amount_temp' and item[2] == before:
            item, count = (item[0], item[1], after, item[3]), count + 1
        out.append(item)
    return out, count


def expected_focus_file(old, path):
    paid = {f: v for f, v in FOCUS_PAID.items() if v[0] == path}
    tips = {f: key for (p, f), key in FOCUS_TIP_REMOVALS.items() if p == path}
    found = set()

    def rebuild(items):
        out = []
        for item in items:
            if item[0] in ('focus', 'shared_focus') and isinstance(item[2], list):
                focus = first(item[2], 'id')
                if (path, focus) in FOCUS_LOAN_AMOUNTS:
                    body, count = resized_loan(item[2], *FOCUS_LOAN_AMOUNTS[path, focus])
                    if count != 1:
                        raise ValueError(f'{focus}: oracle loan amount not found once')
                    item = (item[0], item[1], body, item[3])
                if focus in paid:
                    item = (item[0], item[1], expected_paid_focus(focus, item[2], paid[focus][1], paid[focus][2]), item[3])
                    found.add(focus)
                elif focus in tips:
                    body, removed = [], 0
                    for i in item[2]:
                        if i[0] == 'completion_reward':
                            stripped = [x for x in i[2] if not (x[0] == 'custom_effect_tooltip' and x[2] == tips[focus])]
                            removed += len(i[2]) - len(stripped)
                            i = (i[0], i[1], stripped, i[3])
                        body.append(i)
                    if removed != 1:
                        raise ValueError(f'{focus}: oracle {tips[focus]} not found once')
                    item = (item[0], item[1], body, item[3])
                    found.add(focus)
            elif isinstance(item[2], list) and item[0] == 'focus_tree':
                item = (item[0], item[1], rebuild(item[2]), item[3])
            out.append(item)
        return out

    expected = rebuild(old.parse(path))
    if found != set(paid) | set(tips):
        raise ValueError(f'{path}: batch 4 oracle focuses missing: {sorted(set(paid) | set(tips) - found)}')
    return with_transfers(old, path, render(expected))


def raw_texts(rev, paths):
    """{path: text} exactly as stored (BOM and line endings kept)."""
    if rev is None:
        return {p: retired_rule.read(p).decode('utf-8', errors='replace') for p in paths}
    return {p: _git('show', f'{rev}:{MOD}/{p}').decode('utf-8', errors='replace') for p in paths}


def line_endings(text):
    crlf = text.count('\r\n')
    return 'crlf' if crlf and crlf == text.count('\n') else 'lf' if not crlf else 'mixed'


def focus_localisation_failures(old_texts, new_texts):
    failures = []
    added = focus_start_lines()
    changed = collections.defaultdict(dict)
    for path, key, before, after in FOCUS_TEXT_FIXES:
        changed[path][f' {key}:0 "{before}"'] = f' {key}:0 "{after}"'
    for path in sorted(set(added) | set(changed)):
        old_text, new_text = old_texts[path], new_texts[path]
        if new_text.count('\ufeff') != 1 or not new_text.startswith('\ufeff'):
            failures.append(f'{path}: not exactly one BOM')
        if line_endings(new_text) == 'mixed':
            failures.append(f'{path}: mixed line endings')
        old_lines = collections.Counter(old_text.replace('\r\n', '\n').split('\n'))
        new_lines = collections.Counter(new_text.replace('\r\n', '\n').split('\n'))
        want_removed = collections.Counter(changed[path].keys())
        want_added = collections.Counter(added.get(path, set())) + collections.Counter(changed[path].values())
        if old_lines - new_lines != want_removed or new_lines - old_lines != want_added:
            failures.append(f'{path}: English differs from the approved batch 4 text: '
                            f'-{sorted(old_lines - new_lines)} +{sorted(new_lines - old_lines)}')
        for line in (new_lines - old_lines):
            if re.search(r'[^\x00-\x7f§£]', line):
                failures.append(f'{path}: non-ASCII batch 4 text: {line[:60]}')
    return failures


def compare_focuses(old, new, old_rows, new_rows, old_loc=None, new_loc=None):
    failures = []
    old_raw, new_raw = raw_texts(old.rev, FOCUS_FILES), raw_texts(new.rev, FOCUS_FILES) if new.rev is None else {}
    for path in FOCUS_FILES:
        if render(new.parse(path)) != expected_focus_file(old, path):
            failures.append(f'{path} differs from the oracle plus the approved funded starts and text removals')
        # Blobs are LF (.gitattributes eol=crlf); a worktree file must not mix endings.
        if path in new_raw and (line_endings(new_raw[path]) == 'mixed'
                                or new_raw[path].startswith('\ufeff') != old_raw[path].startswith('\ufeff')):
            failures.append(f'{path}: mixed line endings or BOM state changed')
    old_b4 = [r for r in old_rows if r['batch'].startswith('4')]
    starts = [r for r in old_b4 if r['block'] == 'select_effect' and r['container'] in FOCUS_PAID]
    if len(old_b4) != 245 or len(starts) != len(FOCUS_PAID) or any(
            -r['amount'] != FOCUS_PAID[r['container']][1] or r['file'] != FOCUS_PAID[r['container']][0] for r in starts):
        raise ValueError('batch 4 oracle must hold 245 rows with the 17 approved starts at their prices')
    held = [r for r in old_b4 if r['block'] == 'select_effect' and r['container'] not in FOCUS_PAID]
    if len(held) != FOCUS_HELD_STARTS:
        raise ValueError(f'batch 4 oracle must hold {FOCUS_HELD_STARTS} dormant starts')

    def kept(rows):
        return [(r['file'], r['container'], r['block'], r['option'],
                 None if r['file'] in (*FOCUS_FILES, *TRANSFER_FILES) else r['line'], r['posting'], r['amount'], r['direction'],
                 r['scope'], r['payer'], r['timing'], r['conditional'], tuple(r['rewards']), tuple(r['gates']))
                for r in rows if r['batch'].startswith('4')]
    want = kept([r for r in old_b4 if r not in starts])
    if kept(new_rows) != want:
        failures.append('batch 4 rows other than the 17 funded starts changed (price, payer, timing, block, '
                        'rewards, gates or conditions)')
    if any(r['container'] in FOCUS_PAID for r in new_rows):
        failures.append('a funded start still posts through a legacy debit')
    paths = sorted({p for p in FOCUS_LOC.values()} | {p for p, *_ in FOCUS_TEXT_FIXES})
    old_loc = old_loc if old_loc is not None else raw_texts(old.rev, paths)
    new_loc = new_loc if new_loc is not None else raw_texts(new.rev, paths)
    failures += focus_localisation_failures(old_loc, new_loc)
    return failures


# ---------------------------------------------------------------------------- compare support

SOV_AID = 'common/decisions/SOV.txt'
LEAGUE_VOTE = 'common/decisions/arab_league_decisions.txt'
TRANSFER_FILES = {
    SOV_AID, LEAGUE_VOTE, 'events/Arab_League.txt', 'events/VIE_Events.txt', 'events/SOV_Stalin.txt',
    'events/Sweden_Events.txt', 'common/national_focus/SOV_Stalin_tree.txt', 'common/national_focus/Saudi_60s.txt',
    'common/national_focus/WGR_Franke_53.txt', 'common/national_focus/WGR_Ollenhauer_53.txt',
}
AID_TARGETS = {
    'SOV_Treaty_of_Friendship_with_China': 'PRC', 'SOV_156_projects': 'PRC',
    'SOV_Arms_the_Korean_Army': 'KPA', 'SOV_consolidate_Korea': 'KPA', 'SOV_consolidate_turkestan': 'SIK',
    'SOV_Arms_the_Greek_Army': 'PDG', 'SOV_Assist_Greek_Reconstruction': 'PDG',
}
FOCUS_PARTIES = {
    'SOV_Stalin_Soviet_Loan_to_China': 'SOV PRC', 'SOV_Stalin_Prepare_For_the_Korean_War': 'KPA',
    'SAU_buy_british_aircraft': 'SAU ENG', 'SAU_american_aircraft_deal': 'SAU USA',
    'SAU_cooperation_with_eastern_companies': 'SAU KOR', 'SAU_military_aid_to_egypt': 'SAU EGY',
    'SAU_military_aid_to_jordan': 'SAU JOR', 'SAU_military_aid_to_syria': 'SAU SYR',
    'SAU_khartoum_conference': 'KUW IRQ ALG SAU EGY',
    'WGR_Franke_53_Agree_on_Reparation_Payments_to_Jewish_Refugees': 'ISR',
    'WGR_Ollenhauer_53_Begin_Diplomatic_Relations_with_Israel': 'ISR',
}
MEMBER = 'has_country_flag = arab_league_member'
OTHER_MEMBER = MEMBER + ' NOT = { tag = ROOT }'
CONTRIBUTOR = MEMBER + ' NOT = { check_variable = { THIS.id = UNS.arab_league_nation_target } }'


def league_split(total, members, after=''):
    """One pass counts eligible parties; the last posting absorbs fixed-point division residue."""
    sign = 'multiply_temp_variable = { money_change_temp = -1 }' if total == 500 else ''
    return f'''
        set_temp_variable = {{ cwic_split_count = 0 }}
        every_country = {{ limit = {{ {members} }} add_to_temp_variable = {{ cwic_split_count = 1 }} }}
        set_temp_variable = {{ cwic_split_left = {total} }}
        set_temp_variable = {{ cwic_split_share = {total} }}
        divide_temp_variable = {{ cwic_split_share = cwic_split_count }}
        every_country = {{
            limit = {{ {members} }}
            subtract_from_temp_variable = {{ cwic_split_count = 1 }}
            set_temp_variable = {{ money_change_temp = cwic_split_share }}
            if = {{ limit = {{ check_variable = {{ cwic_split_count = 0 }} }}
                set_temp_variable = {{ money_change_temp = cwic_split_left }} }}
            subtract_from_temp_variable = {{ cwic_split_left = money_change_temp }}
            {sign} cwic_change_money = yes {after}
        }}'''


def aid_decision(name, body):
    target = AID_TARGETS[name]
    effects = first(body, 'complete_effect')
    price = -Decimal(first(effects[0][2], 'money_change_temp'))
    pp = int(first(body, 'cost', '0')) or None
    label = country_cost('sov', price, pp)[0]
    needs = f'NOT = {{ has_political_power < {pp} }}' if pp else ''
    visible = render(first(body, 'visible'))
    available = render(first(body, 'available'))
    if f'country_exists = {target}' not in available:
        available += f' country_exists = {target}'
    pay = parse(f'add_political_power = -{pp}') if pp else []
    paid = paid_spend(price, pay + effects[2:])
    replacements = {
        'available': parse(available), 'cost': '0', 'custom_cost_text': label,
        'custom_cost_trigger': parse(f'check_variable = {{ currentMoney > {price} }} {needs}'),
        'complete_effect': parse(f'if = {{ limit = {{ {visible} {available} {needs} }} {render(paid)} }}'),
    }
    return [(k, op, replacements.get(k, v), pos) for k, op, v, pos in body]


def transfer_option(option, fallback, price, parties, paid):
    alt = [i for i in fallback if i[0] not in ('name', 'ai_chance')]
    header = [i for i in option if i[0] in ('name', 'ai_chance')]
    return header + parse(f'''
        trigger = {{ check_variable = {{ currentMoney > {price} }} {parties} }}
        set_temp_variable = {{ cwic_elective_paid = 0 }}
        if = {{ limit = {{ {parties} }}
            set_temp_variable = {{ cwic_elective_cost = {price} }}
            cwic_try_elective_spend = yes }}
        if = {{ limit = {{ {PAID} }} {paid} }}
        else = {{ {render(alt)} }}''')


def transfer_changes(items, path):
    """Yield oracle subtrees and their approved replacements, leaving sibling effects intact."""
    if path == SOV_AID:
        for item, _ in walk(items):
            if item[0] in AID_TARGETS:
                yield item, aid_decision(item[0], item[2])
    elif path == LEAGUE_VOTE:
        for item, _ in walk(items):
            if item[0] != 'if' or render(first(item[2], 'limit', [])) != 'check_variable = { UNS.arab_league_action_set = 14 }':
                continue
            body = item[2]
            target, host = body[-2:]
            guard = f'country_exists = var:UNS.arab_league_nation_target any_country = {{ {CONTRIBUTOR} }}'
            yield item, parse(f'''limit = {{ {render(body[0][2])} {guard} }}
                {render([body[1]])} {league_split(500, CONTRIBUTOR)} {render([body[-3]])}
                {target[0]} = {{ set_temp_variable = {{ money_change_temp = 500 }} {render(target[2][1:])} }}
                {render([host])}''')
    elif path.startswith('common/national_focus/'):
        for name, focus in focus_definitions(items):
            if name not in FOCUS_PARTIES:
                continue
            guard = ' '.join(f'country_exists = {tag}' for tag in FOCUS_PARTIES[name].split())
            for item in focus[2]:
                if item[0] != 'completion_reward' or not item[2]:
                    continue
                body = item[2]
                start = int(body[0][0] == 'add_faction_power_projection')
                end = 4 if name.startswith('WGR_') else len(body)
                yield item, body[:start] + parse(f'if = {{ limit = {{ {guard} }} {render(body[start:end])} }}') + body[end:]
    else:
        for _, _, body, _ in items:
            if not isinstance(body, list):
                continue
            options = [i for i in body if i[0] == 'option']
            for item in options:
                option = item[2]
                name = first(option, 'name')
                if name in ('sov_jvs.4.a', 'SWE_USA_NUK.1.a2'):
                    tag = 'KPA' if name == 'sov_jvs.4.a' else 'SWE'
                    start = 1 if tag == 'KPA' else 2
                    yield item, option[:start] + parse(
                        f'if = {{ limit = {{ country_exists = {tag} }} {render(option[start:])} }}')
                elif name in ('CCC_Unification_Choices.1.a', 'CCC_Unification_Choices.1.b'):
                    price, pp = ('0.1', 75) if name.endswith('.a') else ('0.05', 25)
                    parties = f'country_exists = CCC NOT = {{ has_political_power < {pp} }}'
                    paid = render(strip_debit(option[1:-1])[0])
                    yield item, transfer_option(option, options[2][2], price, parties, paid)
                elif name == 'ARAB_LEAGUE_RESOLUTION.92.b':
                    split = league_split(1000, OTHER_MEMBER, 'news_event = ARAB_LEAGUE_RESOLUTION.91')
                    yield item, transfer_option(option, options[0][2], 1000, f'any_country = {{ {OTHER_MEMBER} }}',
                                                split + ' ' + render([option[-1]]))


def with_transfers(old, path, expected):
    if path in TRANSFER_FILES:
        for item, body in transfer_changes(old.parse(path), path):
            original = render([item])
            if expected.count(original) != 1:
                raise ValueError(f'{path}: ambiguous transfer block at {item[3]}')
            expected = expected.replace(original, render([(item[0], '=', body, 0)]), 1)
    return expected


def compare_transfers(old, new, paired):
    failures = []
    for path in {r['file'] for r in paired}:
        if path in COUNTRY_OWNERS or path in EVENT_FILES + EVENT_FILES_5 + FOCUS_FILES:
            continue  # Existing whole-file oracle comparisons compose these changes.
        expected = with_transfers(old, path, render(old.parse(path)))
        if render(new.parse(path)) != expected:
            failures.append(f'{path}: paired transfer or preserved content differs from oracle')
    return failures


def sources(rev, mod=None):
    """Container renders a later --compare needs, keyed by (file, container, block, option)."""
    return {(r['file'], r['container'], r['block'], r['option']): r['source'] for r in census(rev, mod)}


def invariants(rows):
    """Per-row fields a migration must keep: amount, direction, scope, rewards and gates other than cash."""
    return {(r['file'], r['container'], r['block'], r['option'], r['line']): (
        r['amount'], r['direction'], r['scope'], tuple(r['rewards']), tuple(r['gates'])) for r in rows}


# ---------------------------------------------------------------------------- output

def cell(value):
    if isinstance(value, Decimal):
        return f'{value.normalize():f}'
    if isinstance(value, (list, tuple)):
        return ','.join(cell(v) if not isinstance(v, tuple) else ':'.join(cell(x) for x in v) for v in value)
    return '' if value is None else str(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--rev', default=ORACLE, help=f'git revision (default {ORACLE}); "worktree" for files on disk')
    parser.add_argument('--rows', action='store_true', help='print one TSV row per ordinary posting site')
    parser.add_argument('--sites', action='store_true', help='print every literal call and its queue')
    parser.add_argument('--loans', action='store_true', help='print loan, relief and currency intervention callers (TSV)')
    parser.add_argument('--batch', help='restrict --rows to one batch prefix (e.g. 1, space, keep)')
    parser.add_argument('--space', action='store_true', help='print batch 1 launch and joint-mission detail')
    parser.add_argument('--rgo', action='store_true', help='print batch 2a RGO development decisions (TSV)')
    parser.add_argument('--vie', action='store_true', help='print batch 2b VIE decision purchases (TSV)')
    parser.add_argument('--jap', action='store_true', help='print batch 2c JAP decision purchases (TSV)')
    parser.add_argument('--influence', action='store_true', help='print batch 2d MAL and investments (TSV)')
    parser.add_argument('--countries', action='store_true', help='print batch 2e country decision sites (TSV)')
    parser.add_argument('--events', action='store_true', help='print batch 3 event options with their alternatives (TSV)')
    parser.add_argument('--compare', action='store_true',
                        help='check the worktree against the approved batches 1, 2a, 2b, 2c, 2d (MAL), 2e, 3, 4, 5, 6 and 7')
    args = parser.parse_args()
    if args.compare:
        failures = compare(Mod(ORACLE), Mod(None), english_file(ORACLE), english_file(None))
        print('\n'.join(failures) or 'compare OK: batches 1, 2a (74 RGO decisions), 2b (50 VIE decisions), '
                                      '2c (39 JAP decisions), 2d (20 MAL decisions), '
                                      '2e (70 country decisions), 3 (14 event options; sell-tech dormant), '
                                      '4 (17 focus starts funded at selection; 228 focus sites kept), '
                                      '5 (5 options funded in 3 events with a receiving choice; 25 obligations kept), '
                                      '6 (8 Congress bills compulsory on passage, CAM paid at activation), '
                                      '7 (16 VIE faction purchases funded; FRA office parks compulsory) and '
                                      'the 12 investments (still hidden), 56 paired/imposed legs, loans, relief and FX '
                                      'match the approved migrations')
        return bool(failures)
    rev = None if args.rev == 'worktree' else args.rev
    mod = Mod(rev)
    if args.loans:
        print('file\tline\tcall\tclass\tterms')
        for site in loans.callers(mod, walk, render):
            print(*site, sep='\t')
        return 0
    if args.events:
        print('\t'.join(EVENT_COLUMNS))
        for item in events(mod):
            print('\t'.join(cell(item[c]) for c in EVENT_COLUMNS))
        return 0
    if args.countries:
        print('\t'.join(COUNTRY_COLUMNS))
        for item in countries(mod):
            print('\t'.join(cell(item[c]) for c in COUNTRY_COLUMNS))
        return 0
    if args.influence:
        print('\t'.join(INFLUENCE_COLUMNS))
        for item in influence(mod):
            print('\t'.join(cell(item[c]) for c in INFLUENCE_COLUMNS))
        return 0
    if args.jap:
        print('\t'.join(JAP_COLUMNS))
        for item in jap(mod):
            print('\t'.join(cell(item[c]) for c in JAP_COLUMNS))
        return 0
    if args.vie:
        print('\t'.join(VIE_COLUMNS))
        for item in vie(mod):
            print('\t'.join(cell(item[c]) for c in VIE_COLUMNS))
        return 0
    if args.rgo:
        tiers = rgo_tiers(mod)
        print('# ' + ', '.join(f'{k} = {cell(v)} ({RGO_DEFINES}:{line})' for k, (v, line) in tiers.items()))
        print('\t'.join(RGO_COLUMNS))
        for item in rgo(mod):
            print('\t'.join(cell(item[c]) for c in RGO_COLUMNS))
        return 0
    if args.space:
        detail = space(mod)
        for var, writes in detail['prices'].items():
            print(f'{var}: ' + ', '.join(f'{k} {a} ({p}:{line})' for k, a, p, line in writes))
        print(f'reusable halves {detail["halving"]} at {SPACE_PROJECTS} lines {detail["reusable_callers"]}')
        print(f'pay_launch: {detail["pay_launch"]}')
        for name, launch in detail['launches'].items():
            print(f'{name}: ' + '; '.join(f'{k} [{v}]' for k, v in launch.items()))
        print(f'joint.1 header: {detail["joint"]["header"]}')
        for option in detail['joint']['options']:
            print(f'  option {option["name"]}: trigger [{option["trigger"]}] ai [{option["ai"]}] body [{option["body"]}]')
        print(f'joint.1 senders: {detail["joint"]["senders"]}')
        return 0
    rows = census(rev, mod)
    if args.sites:
        print('file\tline\tdefinition\tposting\tqueue')
        for s in sites(mod, rows):
            print(f'{s["file"]}\t{s["line"]}\t{s["definition"]}\t{s["posting"]}\t{s["queue"]}')
        return 0
    if args.rows:
        print('\t'.join(COLUMNS))
        for row in rows:
            if args.batch and not (row['batch'].startswith(args.batch) or args.batch in row['batch']
                                   or row['subbatch'].startswith(args.batch)):
                continue
            print('\t'.join(cell(row[c]) for c in COLUMNS))
        return 0
    accounted = sites(mod, rows)
    for posting in POSTING:
        subset = [s for s in accounted if s['posting'] == posting]
        if subset:
            print(f'literal {posting} calls: {len(subset)}: ' + ', '.join(
                f'{q} {c}' for q, c in collections.Counter(s['queue'] for s in subset).most_common()))
    print(f'ordinary posting sites: {len(rows)} (literal {sum(r["posting"] == LITERAL for r in rows)}, '
          + ', '.join(f'{k} {v}' for k, v in collections.Counter(
              r['posting'] for r in rows if r['posting'] != LITERAL).items()) + ')')
    for title, key in (('kinds', 'kind'), ('directions', 'direction'), ('classes', 'class'), ('batches', 'batch'),
                       ('batch 2 sub-batches', 'subbatch'), ('cash relations', 'cash_relation')):
        counter = collections.Counter(r[key] for r in rows)
        print(f'{title}: ' + ', '.join(f'{k or "-"} {v}' for k, v in sorted(counter.items(), key=lambda x: -x[1])))
    flags = collections.Counter(f for r in rows for f in r['flags'])
    print('flags: ' + ', '.join(f'{k} {v}' for k, v in flags.most_common()))
    debits = [-r['amount'] for r in rows if r['direction'] == 'debit' and r['amount'] is not None]
    receipts = [r['amount'] for r in rows if r['direction'] == 'receipt' and r['amount'] is not None]
    print(f'priced debits {len(debits)}: {min(debits)}..{max(debits)} D, total {sum(debits)}; '
          f'priced receipts {len(receipts)}: total {sum(receipts)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
