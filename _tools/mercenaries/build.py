"""Run python -B _tools/mercenaries/build.py [--check] from the checkout."""
import art
import tables
import words
import decisions
import register
import scenes
import texts
from common import *

RETIRED = ["interface/CWIC_Mercenaries.gui", "common/scripted_guis/CWIC_Mercenaries.txt",
           "gfx/interface/cwic_mercenaries/desk.dds", "gfx/interface/cwic_mercenaries/button.dds"]

def content():
    LOC.update(texts.RULES)
    # The decision categories, the decisions and the events they open are written by decisions.py.
    out = ["add_namespace = cwic_merc"]
    def event(n,title,description,*choices):
        k=f"cwic_merc.{n}"
        opts=[]
        for j,(text,reward,*extra) in enumerate(choices):
            # The fourth letter would be the key of the description: from the fourth option on, a number.
            option=loc(k+"."+(chr(97+j) if j<3 else f"o{j+1}"),texts.option(n,j+1,text))
            opts.append(block("option","name = "+option,*extra,reward))
        out.append(join(texts.sources(n),block("country_event","id = "+k,*texts.head(n,k,title,description),
                         "is_triggered_only = yes","trigger = { cwic_merc_enabled = yes }",texts.day_line(n),*opts)))
    # 1 to 10 and 26 are papers: their titles, texts and labels are in texts.py.
    event(1,"","",
          ("",join(put("cm_reg_page",2),call("d_open_register")),"trigger = { cwic_merc_has_company = yes }","ai_chance = { factor = 0 }"),("",""))
    event(2,"","",
          ("",join(tmp("cm_transfer",-10),call("national"),tmp("cm_delta",10),call("change_funds")),
           "trigger = { OR = { AND = { cwic_economy_enabled = yes check_variable = { currentMoney > 0.009 } } AND = { cwic_economy_disabled = yes has_political_power > 9 } } }"),
          ("",add("cm_loyalty",-3)))
    event(3,"","",
          ("",join("add_political_power = -30",tmp("cm_delta",25),call("change_loyalty")),"trigger = { has_political_power > 29 }"),
          ("",join("add_stability = -0.01",tmp("cm_delta",10),call("change_loyalty"))),
          ("",""))
    event(4,"","",
          ("",join(put("cm_site","capital"),call("move")),"trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } }"),
          ("",join(put("cm_site","capital"),call("move"),"set_country_flag = { flag = cm_moving days = 60 value = 1 }",add("cm_gear^2",1)),
           "trigger = { capital_scope = { is_owned_by = PREV is_controlled_by = PREV } check_variable = { cm_damage^2 > 0 } }","subtract_from_variable = { cm_damage^2 = 1 }"),
          ("",""))
    event(5,"","",
          ("","set_country_flag = cm_displaced_staff"))
    event(6,"","",
          ("",""))
    event(7,"","",
          ("",call("renew"),"trigger = { cwic_merc_can_afford_contract = yes check_variable = { cm_phase = 2 } check_variable = { cm_days < 31 } check_variable = { cm_signed_serial = cm_renewal_notice } }","ai_chance = { factor = 0 }"),("",""))
    event(8,"","",
          ("","set_country_flag = cm_rescue"),("","clr_country_flag = cm_rescue"))
    # The design board's three courses (cwic_merc_d_design). Filed, they stay open as decisions.
    board="trigger = { cwic_merc_based = yes check_variable = { cm_result = 1 } }"
    event(9,"","",
          *[("",join(decisions.tip(f"CM_design_{k}_tt"),decisions.pick(k,"d_design")),board,"ai_chance = { factor = 0 }") for k in (1,2,3)],
          ("",decisions.tip("CM_board_later_tt")))
    # The same answers whether the embassy reports it (10) or the press office at home does (26).
    for n in (10,26):
        event(n,"","",("",join("add_political_power = -10",put("cm_exposure",25))),("","add_stability = -0.01"))
    event(11,"","",
          ("",join(call("d_shortlist"),"country_event = { id = cwic_merc.20 }"),"trigger = { check_variable = { cm_case > 0 } check_variable = { cm_phase = 0 } }"),
          ("",call("offer_contract"),"trigger = { check_variable = { cm_case > 0 } cwic_merc_can_afford_contract = yes }"),
          ("",put("cm_case",0)))
    event(12,"","",
          ("","army_experience = 2 if = { limit = { check_variable = { cm_local_faculty > 1 } } add_dynamic_modifier = { modifier = cm_advisers days = 180 } }"),("","set_country_flag = cm_displaced_staff"))
    event(13,"","",
          ("","add_stability = 0.005"),
          ("", "if = { limit = { MAL_emergency_contest_active = yes } set_temp_variable = { emergency_momentum_shift = -2 } MLA_shift_emergency_momentum = yes }"))
    event(14,"","",
          ("","add_political_power = -10 add_stability = 0.005"),
          ("","add_to_variable = { badboy = 0.5 } cwic_merc_contacts = yes"))
    event(15,"","",
          ("","army_experience = 5"),
          ("","set_country_flag = cm_displaced_staff cwic_merc_contacts = yes"))
    event(16,"","",
          ("", "army_experience = 3 add_to_variable = { cm_local_faculty = 1 }"),
          ("","cwic_merc_contacts = yes add_dynamic_modifier = { modifier = cm_advisers days = 60 }"))
    write("events/CWIC_Mercenaries.txt",join(*out))

if __name__ == "__main__":
    tables.tables()
    tables.units()
    tables.firms()
    register.art()
    art.art()
    content()
    # The names for what the ledgers hold come first: the papers, the decisions and the register copy them.
    words.words()
    texts.people()
    texts.staff_names()
    decisions.build()
    register.build()
    scenes.build()
    write("common/scripted_localisation/CWIC_Mercenaries.txt",join(*SELECTORS))
    lines = ["l_english:"]
    for key,value in LOC.items():
        # Speech in a scene stands in plain quotation marks: the game reads a line to its last one.
        assert ('"' not in value or key in scenes.SPOKEN) and "\n" not in value, key
        # A single dollar sign opens a key reference in game text: the mod writes a literal one doubled.
        # The curly apostrophe is outside the game fonts' range.
        value = value.replace("$$", "$").replace("$", "$$").replace("\u2019", "'")
        lines.append(f' {key}:0 "{value}"')
    write("localisation/english/CWIC_Mercenaries_l_english.yml",join(*lines),True)
    # What the ten-tab desk left in the mod (Codex, fe25ab8d95): gone with it.
    for old in RETIRED:
        if (MOD/old).exists():
            if "--check" in sys.argv:
                DIFF.append(str(MOD/old)+" (retired)")
            else:
                (MOD/old).unlink()
    if DIFF:
        raise SystemExit("Generated output differs\n"+"\n".join(DIFF))
    print("Verified" if "--check" in sys.argv else "Built",len(LOC),"strings,",decisions.COUNT[0],"decisions and",len(art.SPRITES),"sprites.")
