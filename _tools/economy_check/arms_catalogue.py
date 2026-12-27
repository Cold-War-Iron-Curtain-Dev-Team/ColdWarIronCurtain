"""Generate the arms contract catalogue from the equipment files.

One model per sellable equipment type: tank chassis that a scripted design uses, and every other land or air type.
Price in millions = production cost x 0.01 x an age factor. Tank chassis are priced with the modules of their scripted designs.

  python _tools/economy_check/arms_catalogue.py [--check | --list]
"""
import argparse
import collections
import glob
import os
import re
import statistics
import sys
from pathlib import Path

MOD = Path(__file__).resolve().parents[2] / 'Cold War Iron Curtain'
EFFECTS = MOD / 'common/scripted_effects/IC_Arms_Catalogue.txt'
TRIGGERS = MOD / 'common/scripted_triggers/IC_Arms_Catalogue_Triggers.txt'
NAMES = MOD / 'common/scripted_localisation/IC_Arms_Names_scripted_loc.txt'
GROUND = {1950: 1, 1955: 1.5, 1960: 2, 1965: 3, 1970: 4.5, 1975: 8, 1980: 15}
COMBAT_AIR = {1950: 1, 1955: 4, 1960: 10, 1965: 15, 1970: 25, 1975: 45, 1980: 100}
LAST_YEAR = 1995
# group: (lot, families). Aircraft are the last families; their age factor is steeper except for transports.
GROUPS = [
    (50, ['infantry_equipment', 'support_equipment']),
    (10, ['light_artillery_equipment', 'artillery_equipment', 'heavy_artillery_equipment', 'rocket_artillery_equipment',
          'motorized_rocket_equipment', 'direct_fire_gun_equipment', 'atgm_equipment', 'auto_cannon_equipment',
          'sam_carrier_equipment']),
    (10, ['motorized_equipment', 'light_tank_apc_chassis', 'light_tank_ifv_chassis', 'medium_tank_apc_chassis']),
    (5, ['light_tank_chassis', 'medium_tank_chassis', 'heavy_tank_chassis', 'light_tank_destroyer_chassis',
         'medium_tank_destroyer_chassis', 'heavy_tank_destroyer_chassis', 'light_tank_artillery_chassis',
         'medium_tank_artillery_chassis', 'heavy_tank_artillery_chassis', 'light_tank_aa_chassis']),
    (2, ['fighter_equipment', 'jet_light_equipment', 'heavy_fighter_equipment', 'CAS_equipment', 'tac_bomber_equipment',
         'nav_bomber_equipment', 'strat_bomber_equipment', 'transport_plane_equipment']),
    (2, ['utility_helicopter_equipment', 'cargo_helicopter_equipment', 'scout_helicopter_equipment',
         'attack_helicopter_equipment']),
]
AIR = 5
LICENCE_UNITS = {1: 1000, 2: 100, 3: 100, 4: 100, 5: 40, 6: 40}  # group: units whose price makes the licence fee
LICENCE = 1000                                                      # added to the model number of a licence contract, twice for joint production
LEGACY = (('medium_tank_chassis', 'mbt_equipment'), ('light_tank_chassis', 'lt_equipment'), ('heavy_tank_chassis', 'ht_equipment'))


def read(path):
    return re.sub(r'#[^\n]*', '', Path(path).read_text(encoding='utf-8-sig', errors='replace'))


def block(text, start):
    depth, i = 1, start
    while depth and i < len(text):
        depth += (text[i] == '{') - (text[i] == '}')
        i += 1
    return text[start:i]


def equipment():
    types = {}
    for path in sorted(glob.glob(str(MOD / 'common/units/equipment/*.txt'))):
        depth, name = 0, None
        for line in read(path).split('\n'):
            opened = re.match(r'\s*(\w+)\s*=\s*\{', line)
            if depth == 1 and opened:
                name = opened[1]
                types[name] = {}
            field = depth == 2 and name and re.match(r'\s*(archetype|parent|year|build_cost_ic|is_archetype)\s*=\s*([\w.]+)', line)
            if field:
                types[name][field[1]] = field[2]
            depth += line.count('{') - line.count('}')
    return types


def cost(types, name):
    while name in types:
        entry = types[name]
        if 'build_cost_ic' in entry:
            return float(entry['build_cost_ic'])
        name = entry.get('parent') or entry.get('archetype')
    raise ValueError(f'no production cost for {name}')


def design_costs(types):
    """Median production cost of the scripted designs of each tank chassis, modules included."""
    modules = {}
    for path in glob.glob(str(MOD / 'common/units/equipment/modules/*.txt')):
        text = read(path)
        for m in re.finditer(r'\n[ \t]{1,4}(\w+)\s*=\s*\{', text):
            body = block(text, m.end())
            if 'category' in body:
                modules[m[1]] = [sum(float(x) for part in re.findall(section + r'\s*=\s*\{([^}]*)\}', body)
                                     for x in re.findall(r'build_cost_ic\s*=\s*(-?[\d.]+)', part))
                                 for section in ('add_stats', 'multiply_stats')]
    found = collections.defaultdict(list)
    for folder in ('common/scripted_effects', 'history/countries', 'common/national_focus', 'events'):
        for path in glob.glob(str(MOD / folder / '*.txt')):
            text = read(path)
            for m in re.finditer(r'create_equipment_variant\s*=\s*\{', text):
                body = block(text, m.end())
                kind = re.search(r'\btype\s*=\s*(\w+_chassis_\d+)', body)
                if not kind:
                    continue
                kind = kind[1]
                hull = kind if kind in types else re.sub(r'_(apc|ifv|artillery|aa|destroyer)(_chassis)', r'\2', kind)
                fitted = re.search(r'modules\s*=\s*\{([^}]*)\}', body)
                parts = [modules[x] for x in re.findall(r'=\s*(\w+)', fitted[1] if fitted else '') if x in modules]
                found[kind].append((hull, (cost(types, hull) + sum(p[0] for p in parts)) * (1 + sum(p[1] for p in parts))))
    return {kind: (hulls[0][0], statistics.median(c for _, c in hulls)) for kind, hulls in found.items()}


def technologies():
    """{equipment type: the technology that enables it}"""
    found = {}
    for path in glob.glob(str(MOD / 'common/technologies/*.txt')):
        text = read(path)
        for m in re.finditer(r'(?m)^[ \t]{1,4}(\w+)\s*=\s*\{', text):
            for listed in re.findall(r'enable_equipments\s*=\s*\{([^}]*)\}', block(text, m.end())):
                found.update(dict.fromkeys(listed.split(), m[1]))
    return found


def factor(table, year):
    return table[max((y for y in table if y <= year), default=1950)]


def catalogue():
    types = equipment()
    designs = design_costs(types)
    models, families = [], []
    for group, (lot, names) in enumerate(GROUPS, 1):
        for family in names:
            rows = []
            for name, entry in types.items():
                if entry.get('is_archetype') == 'yes' or not re.search(r'_\d+$', name) or 'stealth' in name:
                    continue
                if entry.get('archetype') == family and not re.search(r'_chassis_\d+$', name):
                    rows.append((int(entry.get('year', 1942)), name, cost(types, name)))
            for name, (hull, value) in designs.items():
                if re.sub(r'_\d+$', '', name) == family:
                    rows.append((int(types[hull]['year']), name, value))
            rows = sorted(r for r in rows if r[0] <= LAST_YEAR)
            if not rows:
                raise ValueError(f'{family} has no models')
            first = len(models) + 1
            for year, name, value in rows:
                table = COMBAT_AIR if group == AIR and family != 'transport_plane_equipment' else GROUND
                models.append(dict(type=name, year=year, group=group, family=len(families) + 1, lot=lot,
                                   price=round(value * .01 * factor(table, year), 4)))
            families.append(dict(name=family, group=group, first=first, last=len(models)))
    return models, families


def dispatch(models, line, indent='\t'):
    """Nested limits of 16 models around one line per model."""
    out = []
    for start in range(0, len(models), 16):
        chunk = models[start:start + 16]
        out.append(f'{indent}if = {{\n{indent}\tlimit = {{\n{indent}\t\tcheck_variable = {{ cwic_arm_m > {start} }}\n'
                   f'{indent}\t\tcheck_variable = {{ cwic_arm_m < {start + len(chunk) + 1} }}\n{indent}\t}}\n')
        for i, model in enumerate(chunk, start + 1):
            out.append(f'{indent}\tif = {{ limit = {{ check_variable = {{ cwic_arm_m = {i} }} }} {line(model)} }}\n')
        out.append(f'{indent}}}\n')
    return ''.join(out)


def effects(models, families):
    out = ['# Generated by _tools/economy_check/arms_catalogue.py. Do not edit.\n\n'
           '# Any scope: model and family tables. _prc millions per unit, _lot smallest step, _fam family, _yr year,\n# _lun units whose price makes the licence fee;\n'
           '# _first and _last give the models of a family, oldest first, _gfirst and _glast those of a window page.\n'
           'cwic_arms_catalogue_load = {\n']
    arrays = ('prc', 'lot', 'fam', 'yr', 'lun', 'first', 'last', 'gfirst', 'glast')
    out += [f'\tclear_array = global.cwic_arm_{a}\n\tadd_to_array = {{ global.cwic_arm_{a} = 0 }}\n' for a in arrays]
    for m in models:
        out.append(f'\tadd_to_array = {{ global.cwic_arm_prc = {m["price"]:g} }} add_to_array = {{ global.cwic_arm_lot = {m["lot"]} }} '
                   f'add_to_array = {{ global.cwic_arm_fam = {m["family"]} }} add_to_array = {{ global.cwic_arm_yr = {m["year"]} }} '
                   f'add_to_array = {{ global.cwic_arm_lun = {LICENCE_UNITS[m["group"]]} }}'
                   f' # {m["type"]}\n')
    for f in families:
        out.append(f'\tadd_to_array = {{ global.cwic_arm_first = {f["first"]} }} add_to_array = {{ global.cwic_arm_last = {f["last"]} }}'
                   f' # {f["name"]}\n')
    for group in range(1, len(GROUPS) + 1):
        inside = [f for f in families if f['group'] == group]
        out.append(f'\tadd_to_array = {{ global.cwic_arm_gfirst = {inside[0]["first"]} }} add_to_array = {{ global.cwic_arm_glast = {inside[-1]["last"]} }}\n')
    out.append('}\n\n# Country scope, temps cwic_arm_m (model), cwic_arm_n (whole units, negative to take away) and cwic_arm_p (producer id).\n'
               '# Never takes more than the stockpile holds.\ncwic_arms_stock_add = {\n')
    out.append(dispatch(models, lambda m: f'add_equipment_to_stockpile = {{ type = {m["type"]} amount = cwic_arm_n producer = var:cwic_arm_p }}'))
    out.append('}\n\n# Country scope, temps cwic_arm_m and cwic_arm_n (negative): takes units of any make. Tanks built under licence answer to neither\n'
               '# the builder nor the licensor. May take the number from every maker, so count before and after.\ncwic_arms_stock_take = {\n')
    out.append(dispatch(models, lambda m: f'add_equipment_to_stockpile = {{ type = {m["type"]} amount = cwic_arm_n }}'))
    out.append('}\n\n# Country scope, temp cwic_arm_m: units of the model in the stockpile, of any producer, into temp cwic_arm_s.\n'
               'cwic_arms_stock_read = {\n\tset_temp_variable = { cwic_arm_s = 0 }\n')
    out.append(dispatch(models, lambda m: f'set_temp_variable = {{ cwic_arm_s = num_equipment@{m["type"]} }}'))
    out.append('}\n\n# Country scope, temp cwic_arm_keep (share of the army\'s full equipment kept back). Refills cwic_arm_off: units of its own\n'
               '# make on offer per model, out of what the stockpile holds beyond the army\'s shortfall and that share.\n'
               'cwic_arms_offers_read = {\n\tset_temp_variable = { cwic_arm_p = THIS.id }\n\tset_temp_variable = { cwic_arm_all = 0 }\n'
               '\tresize_array = { cwic_arm_off = 0 }\n'
               f'\tresize_array = {{ array = cwic_arm_off value = 0 size = {len(models) + 1} }}\n')
    for f in families:
        out.append('\tif = {\n\t\tlimit = { check_variable = { num_equipment@%s > 0 } }\n' % f['name'])
        if f['group'] == AIR:
            out.append(f'\t\tset_temp_variable = {{ cwic_arm_free = num_equipment@{f["name"]} }}\n')
        else:
            out.append(f'\t\tset_temp_variable = {{ cwic_arm_t = num_target_equipment_in_armies@{f["name"]} }}\n'
                       f'\t\tset_temp_variable = {{ cwic_arm_a = num_equipment_in_armies@{f["name"]} }}\n'
                       f'\t\tset_temp_variable = {{ cwic_arm_s = num_equipment@{f["name"]} }}\n\t\tcwic_arms_family_free = yes\n')
        out.append('\t\tif = {\n\t\t\tlimit = { check_variable = { cwic_arm_free > 0 } }\n')
        for i in range(f['first'], f['last'] + 1):
            out.append(f'\t\t\tif = {{ limit = {{ check_variable = {{ num_equipment@{models[i - 1]["type"]} > 0 }} }} '
                       f'set_temp_variable = {{ cwic_arm_m = {i} }} cwic_arms_offer_model = yes }}\n')
        out.append('\t\t}\n\t}\n')
    out.append('}\n\n# Country scope, temps cwic_arm_h (family) and cwic_arm_keep: units of the family in the stockpile beyond the army\'s shortfall and\n'
               '# that share, into temp cwic_arm_free.\ncwic_arms_spare_read = {\n\tset_temp_variable = { cwic_arm_free = 0 }\n')
    for i, f in enumerate(families, 1):
        name = f['name']
        read = (f'set_temp_variable = {{ cwic_arm_free = num_equipment@{name} }}' if f['group'] == AIR else
                f'set_temp_variable = {{ cwic_arm_t = num_target_equipment_in_armies@{name} }} set_temp_variable = {{ cwic_arm_a = num_equipment_in_armies@{name} }} '
                f'set_temp_variable = {{ cwic_arm_s = num_equipment@{name} }} cwic_arms_family_free = yes')
        out.append(f'\t{"if" if i == 1 else "else_if"} = {{ limit = {{ check_variable = {{ cwic_arm_h = {i} }} }} {read} }}\n')
    out.append('}\n\n# Country scope: units each family of the army is short of beyond the stockpile, into array cwic_arm_need.\n'
               'cwic_arms_need_read = {\n\tclear_array = cwic_arm_need\n\tadd_to_array = { cwic_arm_need = 0 }\n')
    for f in families:
        value = ('0' if f['group'] == AIR else
                 f'{{ value = num_target_equipment_in_armies@{f["name"]} subtract = num_equipment_in_armies@{f["name"]} '
                 f'subtract = num_equipment@{f["name"]} }}')
        out.append(f'\tset_temp_variable = {{ cwic_arm_t = {value} }}\n\tadd_to_array = {{ cwic_arm_need = cwic_arm_t }}\n')
    out.append('}\n\n# Country scope: the newest model of each family it can build, or 0, into array cwic_arm_new.\n'
               'cwic_arms_newest_read = {\n\tclear_array = cwic_arm_new\n\tadd_to_array = { cwic_arm_new = 0 }\n')
    known = technologies()
    for f in families:
        out.append('\tset_temp_variable = { cwic_arm_t = 0 }\n')
        word = 'if'
        for i in range(f['last'], f['first'] - 1, -1):
            if models[i - 1]['type'] in known:
                design = f' has_design_based_on = {models[i - 1]["type"]}' if '_chassis_' in models[i - 1]['type'] else ''
                out.append(f'\t{word} = {{ limit = {{ has_tech = {known[models[i - 1]["type"]]}{design} }} set_temp_variable = {{ cwic_arm_t = {i} }} }}\n')
                word = 'else_if'
        out.append('\tadd_to_array = { cwic_arm_new = cwic_arm_t }\n')
    out.append('}\n\n# Licensor scope, PREV = buyer, temp cwic_arm_m: grants the right to build the model. Costs no civilian factories.\n'
               'cwic_arms_licence_grant = {\n')
    out.append(dispatch(models, lambda m: f'create_production_license = {{ target = PREV cost_factor = 0 equipment = {{ type = {m["type"]} }} }}'))
    out.append('}\n')
    return ''.join(out).replace('\tresize_array = { cwic_arm_off = 0 }\n', '\tclear_array = cwic_arm_off\n')


def triggers(models):
    out = ['# Generated by _tools/economy_check/arms_catalogue.py. Do not edit.\n\n'
           '# Country scope, temp cwic_arm_m: it holds a licence for the model from any country.\ncwic_arms_has_licence = {\n\tOR = {\n']
    for start in range(0, len(models), 16):
        chunk = models[start:start + 16]
        out.append(f'\t\tAND = {{\n\t\t\tcheck_variable = {{ cwic_arm_m > {start} }}\n'
                   f'\t\t\tcheck_variable = {{ cwic_arm_m < {start + len(chunk) + 1} }}\n\t\t\tOR = {{\n')
        for i, model in enumerate(chunk, start + 1):
            out.append(f'\t\t\t\tAND = {{ check_variable = {{ cwic_arm_m = {i} }} has_license = {{ equipment = {{ type = {model["type"]} }} }} }}\n')
        out.append('\t\t\t}\n\t\t}\n')
    out.append('\t}\n}\n')
    return ''.join(out)


def localisation():
    keys = {}
    for path in glob.glob(str(MOD / 'localisation/english/**/*.yml'), recursive=True):
        for m in re.finditer(r'^\s*([\w.]+):\d*\s*"(.*)"', Path(path).read_text(encoding='utf-8-sig', errors='replace'), re.M):
            keys.setdefault(m[1], m[2])
    return keys


def names(models):
    """GetCwicArmsModel<n>: the maker's own name of the model where one exists. Scope: the maker."""
    keys = localisation()
    out = ['# Generated by _tools/economy_check/arms_catalogue.py. Do not edit.\n']
    for i, model in enumerate(models, 1):
        legacy = model['type']
        for old, new in LEGACY:
            if re.fullmatch(old + r'_\d+', legacy):
                legacy = legacy.replace(old, new)
        out.append(f'defined_text = {{\n\tname = GetCwicArmsModel{i}\n')
        for key in sorted(keys):
            m = re.fullmatch(r'([A-Z][A-Z0-9]{2})_' + legacy + '_short', key)
            if m and keys[key].strip():
                out.append(f'\ttext = {{ trigger = {{ original_tag = {m[1]} }} localization_key = {key} }}\n')
        plain = next((k for k in (model['type'] + '_short', legacy + '_short', model['type'], legacy,
                                   model['type'].replace('chassis', 'equipment')) if k in keys), None)
        if plain is None:
            raise ValueError(f'{model["type"]} has no English name')
        out.append(f'\ttext = {{ localization_key = {plain} }}\n}}\n')
    for name, model in (('GetCwicArmsOfferName', 'cwic_aw_m^i'), ('GetCwicArmsDraftName', 'cwic_as_m'),
                        ('GetCwicArmsDealName', 'cwic_ad_m^i'), ('GetCwicArmsOrderName', 'cwic_tov_mdl^i')):
        out.append(f'defined_text = {{\n\tname = {name}\n')
        maker = {'cwic_aw_m^i': 'cwic_aw_s^i', 'cwic_as_m': 'cwic_as_s', 'cwic_ad_m^i': 'cwic_ad_s^i',
                 'cwic_tov_mdl^i': 'cwic_tov_seller^i'}[model]
        for i, key in ((-1, 'cwic_ind_mach'), (-2, 'cwic_ind_tech')):
            out.append(f'\ttext = {{ trigger = {{ check_variable = {{ ROOT.{model} = {i} }} }} localization_key = {key} }}\n')
        for i in range(1, len(models) + 1):
            out.append(f'\ttext = {{ trigger = {{ check_variable = {{ ROOT.{model} = {i} }} }} localization_key = "[?ROOT.{maker}.GetCwicArmsModel{i}]" }}\n')
        out.append('}\n')
    return ''.join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='fail when the generated files are out of date')
    parser.add_argument('--list', action='store_true', help='print the models and prices')
    args = parser.parse_args()
    models, families = catalogue()
    if args.list:
        for i, m in enumerate(models, 1):
            print(f'{i}\t{m["type"]}\t{m["year"]}\t{m["price"]:g}\t{m["lot"]}')
        return 0
    stale = []
    for path, text in ((EFFECTS, effects(models, families)), (TRIGGERS, triggers(models)), (NAMES, names(models))):
        data = text.replace('\n', '\r\n').encode('ascii')
        if not path.exists() or path.read_bytes() != data:
            stale.append(os.path.basename(path))
            if not args.check:
                path.write_bytes(data)
    if args.check and stale:
        print('out of date:', ', '.join(stale))
        return 1
    print(f'{len(models)} models in {len(families)} families')
    return 0


if __name__ == '__main__':
    sys.exit(main())
