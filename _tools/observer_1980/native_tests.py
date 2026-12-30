"""Build the HOI4 hands-off test bundle from the same checkpoints used for save inspection."""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATES = (
    "1980-01-03","1981-01-24","1982-04-10","1982-07-01","1982-11-18",
    "1984-01-15","1984-02-20","1985-03-18","1986-04-24","1986-05-04","1989-01-25",
    "1989-09-15","1989-11-25","1990-01-05",
    "1990-09-20","1990-10-10","1990-11-20","1991-03-15","1991-04-05","1991-06-01","1991-07-10",
    "1991-09-15","1992-01-10","1993-06-10","1993-10-09","1994-08-01","1994-09-05",
    "1996-07-09","1996-09-02","1998-08-01","1998-09-01","1999-08-20","1999-12-29",
    "2000-01-02","2000-05-14","2004-05-09",
)


def stamp(day):
    return f"{day.year}.{day.month}.{day.day}"


def trigger(row):
    tag, kind, key, expected = (row[f] for f in ("tag","kind","key","expected"))
    if kind == "leader":
        names = " ".join('has_country_leader = { name = "'+name+'" ruling_only = yes }' for name in expected.split("|"))
        return f"{tag} = {{ OR = {{ {names} }} }}"
    if kind == "tree":
        return f"{tag} = {{ has_focus_tree = {expected} }}"
    if kind == "country_flag":
        return f"{tag} = {{ has_country_flag = {key} }}"
    if kind == "exists":
        return f"country_exists = {tag}" if expected=="yes" else f"NOT = {{ country_exists = {tag} }}"
    if kind in ("owner","controller"):
        test = "is_owned_by" if kind=="owner" else "is_fully_controlled_by"
        return f"{key} = {{ {test} = {expected} }}"
    raise ValueError(kind)


def render(end):
    with (HERE/"checkpoints.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    lines = ["last_date = "+stamp(end+timedelta(days=4)), "", "tests = {"]
    for key in DATES:
        day = date.fromisoformat(key)
        if day>end:
            continue
        checks = [trigger(row) for row in rows if row["from"]<=key<=row["through"]]
        checks += ["NOT = { any_country = { is_ai = no } }", "is_historical_focus_on = yes"]
        if key=="1981-01-24":
            checks += ["has_global_flag = CWIC_solidarity_born", "NOT = { has_global_flag = CWIC_collapse_halted }"]
        if key=="1982-04-10":
            checks += ["has_global_flag = Solidarity_Crackdown", "NOT = { has_global_flag = Solidarity_Crushed }"]
        if key=="1989-01-25":
            checks += ["has_global_flag = cwic_pol_contacts_open",
                       "NOT = { has_global_flag = cwic_pol_veto }",
                       "check_variable = { global.cwic_solidarity > 29 }"]
        if key=="1989-09-15":
            checks += ["has_global_flag = cwic89_transit", "has_global_flag = cwic89_bonn_housing",
                       "NOT = { has_global_flag = cwic89_wall_open }"]
        if key=="1989-11-25":
            checks += ["has_global_flag = cwic89_hungarian_republic", "has_global_flag = Berlin_Wall_Fell",
                       "country_exists = DDR", "NOT = { has_global_flag = CWIC_ceausescus_executed }"]
        if key=="1990-01-05":
            checks += ["has_global_flag = cwic89_civic_president", "has_global_flag = CWIC_ceausescus_executed",
                       "has_global_flag = CWIC_autumn_of_nations", "country_exists = DDR"]
        if key=="1990-09-20":
            checks += ["has_global_flag = cwic_eu_signed", "has_global_flag = cwic_eu_currency_union",
                       "NOT = { has_global_flag = cwic80_german_unity }", "country_exists = DDR"]
        if key=="1990-10-10":
            checks += ["has_global_flag = CWIC_poland_free", "has_global_flag = CWIC_round_table_signed",
                       "has_global_flag = cwic80_german_unity", "WGR = { is_nato_member = yes }"]
        if key=="1990-11-20":
            checks.append("has_global_flag = cwic_eu_border_confirmed")
        if key=="1991-03-15":
            checks += ["has_global_flag = cwic_eu_budapest", "NOT = { has_global_flag = cwic_eu_command_closed }"]
        if key=="1991-04-05":
            checks += ["has_global_flag = cwic_eu_command_closed", "NOT = { has_global_flag = cwic80_warsaw_protocol }"]
        if key=="1991-07-10":
            checks += ["has_global_flag = cwic80_warsaw_protocol",
                       "SOV = { NOT = { has_faction_template = faction_template_Warsaw_Treaty_Organization } }"]
        if key=="1994-09-05":
            checks.append("has_global_flag = cwic_eu_withdrawn")
        if key=="1986-04-24":
            checks.append("NOT = { has_global_flag = cwic80_chernobyl_occurred }")
        if key=="1986-05-04":
            checks += ["has_global_flag = cwic80_chernobyl_occurred","has_global_flag = Chernoybl_Crisis_Start","has_global_flag = cwic80_accident_acknowledged"]
        if key=="1992-01-10":
            checks += ["has_global_flag = cwic80_settled","has_global_flag = Soviet_Dissolution",
                       "has_global_flag = cwic80_alma_ata","RUS = { is_subject = no }","UKR = { is_subject = no }"]
        if key=="2000-01-02":
            checks += ['RUS = { has_country_leader = { name = "Vladimir Putin" ruling_only = yes } }',
                       "RUS = { has_country_flag = cwic80_acting_president }"]
        if key=="2004-05-09":
            checks.append('RUS = { has_country_leader = { name = "Vladimir Putin" ruling_only = yes } }')
        lines += ["\tcwic80_"+key.replace("-","_")+" = {","\t\tsuccess = {",
                  "\t\t\tNOT = { date < "+stamp(day)+" }"]
        lines += ["\t\t\t"+t for t in checks]
        lines += ["\t\t}","\t\tfail = { NOT = { date < "+stamp(day+timedelta(days=2))+" } }","\t}"]
    return "\n".join(lines+["}",""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--through",type=date.fromisoformat,default=date(2004,5,9))
    args = parser.parse_args()
    args.output.write_text(render(args.through),encoding="utf-8")

