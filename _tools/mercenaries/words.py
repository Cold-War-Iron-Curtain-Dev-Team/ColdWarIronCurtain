"""The words for what the ledgers hold: the scripted texts that turn a number into a name.

A paper, a decision, a header and a row of the register all print the same word for the same
number, so every such text is defined once, here. They were first written with the ten-tab desk
(Codex, fe25ab8d95); the desk is gone and they stayed. A text that reads the file picked in a list
row or by the staff is a copy made by register.mirror() or texts.copied(): some of the texts here
are printed only through such copies.
"""
from catalogue import *
from common import *

STATUS = ["Ready", "Deployed", "Wounded", "Missing", "KIA", "Retired", "Screening", "Captured", "Departed"]
SOURCE = ["Veterans", "Volunteers", "Defectors", "Extracted Tech", "Army Transfer", "Intel Referral", "Displaced Vets"]
POLICY = ["Balanced", "Combat Priority", "Engineering Priority", "Admin Priority"]
VEHICLE_NAMES = ["Kestrel", "Harrier", "Hawk", "Lark", "Condor", "Shrike", "Eagle", "Osprey", "Raven", "Petrel", "Heron",
                 "Ibis"]
CONDITION = ["In Depot", "Issued", "Damaged", "Written Off"]


def words():
    jobs = [x[0] for x in JOBS]
    items = [k for k, _ in KIT]
    programs = [a[0] for a in PROGRAMS]

    # The company.
    choices("company", "cm_name", NAMES)
    choices("charter", "cm_charter", CHARTERS)
    selector("director", [(check(f"cm_home = {pool}") + " " + check(f"cm_director = {i}"), name)
                          for pool in sorted(set(HOME.values())) for i, name in seq(director_names(pool))]
             + [(check(f"cm_director = {i}"), name) for i, name in seq(DIRECTORS)])
    choices("policy", "cm_policy", POLICY)

    # The staff. cm_p is the file in hand.
    first, last, origin = [], [], []
    for i, (country, given, family) in seq(POOLS):
        pool = check(f"cm_origin_id^cm_p = {i}")
        origin.append((pool, "[" + country + ".GetName]"))
        first.extend((pool + " " + check(f"cm_first^cm_p = {j}"), name) for j, name in seq(given))
        last.extend((pool + " " + check(f"cm_last^cm_p = {j}"), name) for j, name in seq(family))
    selector("first", first)
    selector("last", last)
    # Korean and Chinese names are written family name first.
    selector("person", [("OR = { " + " ".join(check(f"cm_origin_id^cm_p = {i}") for i, (c, *_) in seq(POOLS)
                                               if c in FAMILY_FIRST) + " }", "[CM_last] [CM_first]")],
             "[CM_first] [CM_last]")
    selector("place", origin)
    choices("status", "cm_status^cm_p", STATUS, start=0)
    choices("source", "cm_background^cm_p", SOURCE)
    choices("trait", "cm_trait^cm_p", TRAITS)
    choices("task", "cm_task^cm_p", DEPTS)
    for i in range(1, 7):
        choices(f"grade{i}", f"cm_grade{i}^cm_p", list("EDCBAS"))

    # The squads. cm_s is the squad in hand.
    choices("squad_name", "cm_s", CALLSIGNS, start=0)
    choices("team", "cm_srole^cm_s", SQUADS)
    choices("away", "cm_out^cm_s", ["At Compound", "Deployed"], start=0)

    # Stores. cm_vehicle is the vehicle in hand.
    choices("kit", "cm_kit", items)
    choices("load", "cm_load", items)
    choices("callsign", "cm_nickname^cm_vehicle", VEHICLE_NAMES)
    choices("hull", "cm_machine^cm_vehicle", items)
    choices("condition", "cm_condition^cm_vehicle", CONDITION, start=0)

    # Programmes.
    choices("project", "cm_project", programs, "None")
    choices("trial", "cm_trial", jobs, "None")

    # Orders and tenders.
    choices("job", "cm_job", jobs)
    choices("brief", "cm_brief", jobs)
    choices("package", "cm_grade", GRADES)
    selector("privacy", [(check("cm_job = 12"), "Covert"), (check("cm_discretion = 2"), "Discreet")], "Public")

    # Closed contracts. cm_log is the report in hand.
    choices("logjob", "cm_log_job^cm_log", jobs)
    choices("outcome", "cm_log_result^cm_log", ["Recalled", "Completed", "Partial Success", "Failed"], start=0)
    choices("injury", "cm_log_wia^cm_log", ["Fit", "On Duty", "Wounded", "Missing", "KIA", "Retired", "Screening",
                                            "Captured"], start=0)
    choices("damage", "cm_log_kit^cm_log", ["Serviceable", "Damaged", "Written Off"], start=0)
    choices("disclosed", "cm_log_leak^cm_log", ["Sponsor Undisclosed", "Sponsor Exposed"], start=0)
    choices("log_squad", "cm_log_s^cm_log", ["Squad " + s for s in CALLSIGNS], "Independent Contractor", start=0)
