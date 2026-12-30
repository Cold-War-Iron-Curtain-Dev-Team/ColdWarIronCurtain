#!/usr/bin/env python3
"""Charges scripted weapon gifts to the country that gives them.

    python arms_gifts.py            write the charges into focuses, events, decisions and effects
    python arms_gifts.py --check    fail when a gift lacks its charge or a charge is out of date
    python arms_gifts.py --list     print every gift from the five donors and how it is treated

A gift stays as written: the recipient always gets the full amount. Next to it goes a hidden charge,
    hidden_effect = { set_temp_variable = { cwic_gft_q = 500 } cwic_gft_<type> = yes cwic_gift_from_USA = yes }
which IC_Arms_Effects.txt turns into units leaving the donor's stockpile and a bill for those it lacked.
cwic_sale_from_* takes the units but never bills. The same run frees scripted licences from civilian factories and starts
technical help next to technical advisor spirits.

strip() removes everything this tool writes; the censuses compare the rest with their oracles.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

import arms_catalogue

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
FOLDERS = ('common/national_focus', 'common/decisions', 'common/scripted_effects', 'events')
DONORS = ('USA', 'SOV', 'FRA', 'ENG', 'PRC')

CHARGE = re.compile(r' hidden_effect = \{ set_temp_variable = \{ cwic_gft_q = \S+ \} cwic_gft_\w+ = yes cwic_(?:gift|sale)_from_[A-Z]{3} = yes \}')
HELP = re.compile(r' cwic_scripted_help_[A-Z]{3} = yes')
# How licences were freed while the Economy Simulation rule existed; strip() still meets it in old revisions.
LICENCE = 'if = { limit = { cwic_economy_disabled = yes } '

# Files that are not gifts at all: captured weapons, test helpers and operations that already debit France.
SKIP_FILES = {'FRE_Indochina_Effects.txt', 'Indochina_Test_Effects.txt', 'Indochina_Theater_Effects.txt', 'MLA_scripted_effects.txt',
              'VIE_Effects.txt', 'EBM_1950s.txt', 'KRD_60s.txt', 'Malayan_Emergency.txt', 'Liberia_Hist_80s.txt', 'LIB_50s.txt',
              'RUS_90s_Yeltsin_1991.txt', 'FUL_50s.txt', 'UGA_50s.txt', 'TTM_70s.txt'}
# Captured, found, home-made or already debited weapons, and gifts from a country other than the five donors.
SKIP = set('''
SOV_Redirect_Agricultural_Machinery_for_Virgin_Lands_Development SOV_Redirect_Agricultural_Machinery_for_Non_Black_Soil_Regions_Development
Blue_Streak_Success PHI_Build_Manila_Bay_Central_Airport SIA_Modernize_the_Aeronautical_Workshops Buy_Blackmarket_Guns VIE_Bainier_Auto_Workshop
NGA_1950_rehabilitate_old_artillery_equipment NGA_1950_address_direct_fire_gun_shortage NGA_1950_rehabilitate_auto_cannons NGA_1950_a_frontier_air_force
QAT_Czechoslovakian_Weapons_Sale SAU_Acquire_Czechoslovakian_Equipment IRQ_Acquire_Polish_IL_12s BAN_Egyptian_Tanks BAN_Restore_PAF_Sabres
BCP_60s_Establish_Hidden_Weapons_Caches BHU_Purchase_FN_FALs BRU_Sieze_British BRU_Raiding_British CAM_EnforceKhett_Level_Pacification
DRC_70s_Drastically_Increase_Support_to_FREMLO DRC_70s_Buy_East_German_AK-47s DRC_70s_Convert_Agricultural_Crop_Dusters
DOM_Purchase_Sweedish_Vampires DOM_Solicit_Canadian_Aircraft FRA_Dassault_Ouragan FRA_New_Transport_Planes FRA_60s_Crush_the_FLN
FRE_Streamline_Colonial_Logistics FRE_Arm_the_National_Army FRE_ECO_Import_Military_Trucks FRE_ECO_Vientiane_Tonkin_Railway FRE_Allies.1
PDG_Just_Keep_Pushing PDG_Send_Guns PDG_Utilize_Captured_Fascist_Equipment PDG_Compensate_Bulgaria_and_Albania
INO_Start_Limited_Agricultural_Automization INO_Utilize_M3_Stuart INO_Utilize_Dutch_M4 INO_Modernize_Fisher_M4 INO_Improvised_Tank_Design
IRQ_Support_the_Immamate_of_Oman YAN_Friends_in_the_Thai_Police YAN_Trade_Opium_for_Weaponry YAN_Additional_Infantry_Weapons
YAN_The_Twenty_Sixth_Army YAN_SS_Haitien_Gamble YAN_Seize_PLA_Weapon_Caches MAL_Support_South_Vietnam MEO_import_modern_machines MEO_dig_out_gun_caches
MLA_Import_North_Korean_Migs MLA_Begin_Arming_Ethnic_Minorities MLA_Take_Stock MLA_Maintain_Marxist_Purity MLA_Tolerate_non_Marxist_Views
MLA_Lessons_From_Comrade_Mao_Zedong MLA_Request_Eastern_Bloc_Equipment MLA_Intercept_British_Convoys MLA_Mobilize_Min_Yuen MLA_Repair_Captured_Weapons
MON_Complete_the_Motorization_Modernization MON_Lessons_from_the_Battle_of_Khalkhin_Gol MOR_Utilize_French_Weapon_Caches MOR_Acquire_Old_Foriegn_Surplus
MOR_Invest_in_Transporation_Aircraft MYR_Support_South_Korea PHI_Found_Constabulary_Anticorruption_Unit PHI_The_Jeepey_Phenonmenon
PRC_50s_Receive_War_Army_Surplus_Aircraft PRC_60s_Steal_Weapons_from_Soviet_Deliveries CHI_Support_Anti_Communist_Insurgents
SIA_Airdrop_Supplies_to_YANSA SIA_Contact_British_Military_Remnants SIA_Equip_APCs_and_Tanks_to_Police_Units SWK_Accept_Chinese_Refugees
SWK_Korea_Send_Advisory_Mission SWK_VIE_Send_Advisory_Mission SWK_Incorporate_Constabulary SAU_support_the_yemeni_royalists SAU_khartoum_conference
USA_FP84_Authorze_Dual_Use_Exports VIE_Korea_Send_Advisory_Mission VIE_Modernize_Tribal_Arsenals VIE_Section_Air_Irregular
VIN_Begin_Domestic_Arms_Productions VIN_Rebuild_Hai_Phong_Shipyard VIN_Research_Foreign_Designs VIN_Mimic_French YEM_Expand_Weapon_Depots
YEM_The_Artillery_Training_Center fre_dbp_deploy_gono ENG_event.24 ENG_event.26 ENG_event.29 ENG_event.31 ENG_event.32 indonesia.14 indonesia.40
VIE_KOR.1 FUL_Armed_Forces.3 THIRD_BALKAN_WAR.55 THIRD_BALKAN_WAR.58
'''.split())
# The maker of the weapons is not the country that gives them.
GIVER = {'MZB_Soviet_Arms': 'SOV', 'PAK_Chinese_Jets': 'PRC', 'BAN_FOR.3': 'PRC', 'THIRD_BALKAN_WAR.181': 'SOV', 'CIA_CYCLONE.10': 'USA',
         'CIA_CYCLONE.13': 'USA', 'PRC_60s_Subsidize_the_Vietcong': 'PRC', 'PRC_60s_Fund_the_Communist_Party_of_Kampuchea': 'PRC',
         'PRC_60s_Infilitrate_Indochina': 'PRC'}
SOLD = set('''
SAF_event.12 SAF_event.13 VIE_USA_Long_Weapon_Shipment VIE_Huu_Weapon_Shipment_USA VIE_Huu_Weapon_Shipment_FRA VIE_Huu_Weapon_Shipment_ENG
Huu_French_Military_Cooperation WGR_Request_American_Armor WGR_Junta_Speidel_Receive_American_Anti_Tank_Weapons_and_TDs
WGR_Junta_Speidel_Receive_American_Tanks_and_Armored_Vehicles Ollenhauer57.4 BEL_Increase_Spending_on_NATO
'''.split())
SALE = re.compile(r'purchase|(?<![a-z])buy|import|acqui|aqcui|aqui|(?<![a-z])sales?(?![a-z])|(?<![a-z])sell|(?<![a-z])deal(?![a-z])', re.I)

HELPERS = {'soviet_technical_advisors_PRC': 'SOV', 'timed_soviet_technical_advisors_PRC': 'SOV', 'soviet_technical_advisors': 'SOV',
           'huk_soviet_experts': 'SOV', 'American_Technical_Advisors': 'USA', 'british_technical_advisors': 'ENG',
           'french_technical_advisors': 'FRA', 'PRC_technical_advisors': 'PRC', 'huk_chinese_experts': 'PRC',
           'egyptian_technical_advisors_': 'EGY', 'South_African_Technical_Advisors': 'SAF'}

TOKEN = re.compile(r'([\w.:@\-^"]+)\s*=\s*\{|\{|\}')
BOXES = ('focus', 'shared_focus', 'joint_focus', 'country_event', 'news_event', 'state_event')


def read(path):
    data = path.read_bytes()
    return data.decode('utf-8', 'surrogateescape')


def blank(text):
    return re.sub(r'#[^\r\n]*', lambda m: ' ' * len(m[0]), text)


def close(text, i):
    depth = 1
    while depth:
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        i += 1
    return i


def strip(text):
    text = CHARGE.sub('', HELP.sub('', text))
    while (at := text.find(LICENCE + 'create_production_license')) >= 0:
        start = at + len(LICENCE)
        end = close(text, text.index('{', start) + 1)
        text = text[:at] + text[start:end] + text[close(text, text.index('else = {', end) + 8):]
    return text


def models():
    found, _ = arms_catalogue.catalogue()
    out = {}
    for i, model in enumerate(found, 1):
        out.setdefault(model['type'], i)
    for i, model in enumerate(found, 1):
        out.setdefault(re.sub(r'_\d+$', '', model['type']), i)
    return out


def blocks(text):
    """Every opened block as (name, start of name, first character inside, stack of enclosing (name, inside))."""
    stack = []
    for m in TOKEN.finditer(text):
        if m[0] == '}':
            if stack:
                stack.pop()
            continue
        yield m[1] or '', m.start(), m.end(), list(stack)
        stack.append((m[1] or '', m.end()))


def container(path, text, stack):
    for name, inside in stack:
        if name in BOXES:
            m = re.search(r'\bid\s*=\s*([^\s}]+)', text[inside:])
            return m[1]
    depth = 1 if path.parent.name == 'decisions' and len(stack) > 1 else 0
    return stack[depth][0] if stack else ''


def field(body, name):
    m = re.search(r'\b' + name + r'\s*=\s*("[^"]*"|[^\s}]+)', body)
    return m[1] if m else None


def treatment(path, box, maker):
    """(kind, donor) of a gift made in one of the five donors, or (reason, None)."""
    if path.name in SKIP_FILES or box in SKIP:
        return 'not a gift', None
    donor = GIVER.get(box) or ('USA' if path.name.startswith('USA_') else maker)
    # In a donor's own focus the weapons are its own or meant for another country; the effect skips the first at runtime.
    return ('sale' if box in SOLD or SALE.search(box) else 'gift'), donor


def rewrite(path, text, known, report=None):
    plain = blank(text)
    edits = []
    for name, start, inside, stack in blocks(plain):
        names = [n for n, _ in stack]
        if 'effect_tooltip' in names:
            continue
        if name == 'add_equipment_to_stockpile':
            end = close(plain, inside)
            body = plain[inside:end - 1]
            maker, amount, kind = field(body, 'producer'), field(body, 'amount'), field(body, 'type')
            if maker not in DONORS or not amount or amount.startswith('-'):
                continue
            box = container(path, plain, stack)
            what, donor = treatment(path, box, maker)
            if donor and kind not in known:
                what, donor = 'not in the catalogue', None
            if report is not None:
                report.append((path.name, box, what, donor or maker, kind, amount))
            if donor:
                edits.append((end, end, f' hidden_effect = {{ set_temp_variable = {{ cwic_gft_q = {amount} }} cwic_gft_{kind} = yes cwic_{what}_from_{donor} = yes }}'))
        elif name == 'create_production_license':
            end = close(plain, inside)
            old = text[start:end]
            if re.search(r'cost_factor\s*=\s*0', old):
                continue
            free = re.sub(r'cost_factor\s*=\s*\d+', 'cost_factor = 0', old)
            if free == old:
                free = old.replace('{', '{ cost_factor = 0', 1)
            edits.append((start, end, free))
        elif name == 'add_timed_idea':
            end = close(plain, inside)
            donor = HELPERS.get(field(plain[inside:end - 1], 'idea'))
            if donor:
                edits.append((end, end, f' cwic_scripted_help_{donor} = yes'))
    for m in re.finditer(r'\badd_ideas\s*=\s*(\w+)', plain):
        if m[1] in HELPERS:
            edits.append((m.end(), m.end(), f' cwic_scripted_help_{HELPERS[m[1]]} = yes'))
    for start, end, new in sorted(edits, reverse=True):
        text = text[:start] + new + text[end:]
    return text


def wrappers(known):
    """Effects naming the catalogue model of each equipment type that a gift uses."""
    used = set()
    for path in files():
        used |= set(re.findall(r'cwic_gft_(\w+) = yes', read(path)))
    return sorted(used & set(known), key=lambda k: (known[k], k))


def files():
    for folder in FOLDERS:
        for path in sorted((MOD / folder).glob('*.txt')):
            if not path.name.startswith(('IC_', 'CWIC_')):
                yield path


OUT = MOD / 'common/scripted_effects/IC_Arms_Gift_Models.txt'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    known, report, stale = models(), [], []
    for path in files():
        old = read(path)
        if not any(k in old for k in ('add_equipment_to_stockpile', 'create_production_license', *HELPERS)):
            continue
        new = rewrite(path, strip(old), known, report)
        if strip(new) != strip(old):
            raise ValueError(f'{path.name}: strip does not undo the charges')
        if new != old:
            stale.append(path.name)
            if not args.check and not args.list:
                path.write_bytes(new.encode('utf-8', 'surrogateescape'))
    if args.list:
        for row in report:
            print('\t'.join(row))
    text = '# Generated by _tools/economy_check/arms_gifts.py. Do not edit.\n\n# Any scope: the catalogue model of a scripted gift.\n'
    text += ''.join(f'cwic_gft_{k} = {{ set_temp_variable = {{ cwic_gft_m = {known[k]} }} }}\n' for k in wrappers(known))
    if not args.list and (not OUT.exists() or read(OUT).replace('\r\n', '\n') != text):
        stale.append(OUT.name)
        if not args.check:
            OUT.write_bytes(text.replace('\n', '\r\n').encode())
    print(dict(collections.Counter(row[2] for row in report)), 'files changed' if not args.check else 'files out of date', len(stale))
    return 1 if args.check and stale else 0


if __name__ == '__main__':
    sys.exit(main())
