"""What the player is shown: a header on each of the four decision categories, the company register
(six pages) and its folder tab on the Black Operations panel.

None of it changes the game. The only buttons open, close and turn the pages of the register;
every order is a decision (decisions.py). The pattern is the mod's own (USA_MKUltra_gui.txt):
one scripted window for each page, because a window nested in another ignores its visibility
trigger, and the child windows named after their parent so that the file order loads them later.
"""
import random
import re

from PIL import Image, ImageDraw

import art as artwork
from catalogue import *
import texts
from common import *

GUI = []          # the windows of interface/CWIC_Mercenaries_register.gui
WIDTH = 500       # a decision category's header is as wide as the decision list
ROW = 78          # one line of the register
LIST_W = 736


# --- pieces of a .gui file -------------------------------------------------------------------

def at(x, y):
    return f"position = {{ x = {x} y = {y} }}"


def text(name, x, y, w, h, value, font="hoi_16mbs", align="left", literal=False):
    name = "cm_reg_" + name
    shown = value if literal else loc(name, value)
    return block("instantTextBoxType", f'name = "{name}"', at(x, y), f'font = "{font}"', f'text = "{shown}"',
                 f"maxWidth = {w}", f"maxHeight = {h}", f"format = {align}", "alwaystransparent = yes")


def picture(name, x, y, sprite, tooltip="", scale=None):
    return block("iconType", f'name = "cm_reg_{name}"', f'spriteType = "GFX_cm_{sprite}"', at(x, y),
                 f"scale = {scale}" if scale else "",
                 f'pdx_tooltip = "{loc("cm_reg_" + name + "_tt", tooltip)}"' if tooltip else "alwaystransparent = yes")


def button(name, x, y, sprite, title="", tooltip="", shortcut="", sound="click_default"):
    name = "cm_reg_" + name
    return block("buttonType", f'name = "{name}"', at(x, y), f'spriteType = "{sprite}"',
                 f'buttonText = "{loc(name, title)}" buttonFont = "hoi_16mbs"' if title else "",
                 f'shortcut = "{shortcut}"' if shortcut else "",
                 f'pdx_tooltip = "{loc(name + "_tt", tooltip)}"' if tooltip else "", f"clicksound = {sound}")


def window(name, x, y, w, h, *body, extra="clipping = no"):
    GUI.append(block("containerWindowType", f'name = "{name}"', at(x, y), f"size = {{ width = {w} height = {h} }}",
                     extra, *body))


def scroll(name, x, y, w, h, slot):
    """A scrolling list: the house form (USA_MKUltra_GUI.gui). The grid is filled by a dynamic list."""
    return block("containerWindowType", f'name = "{name}_scroll"', at(x, y), f"size = {{ width = {w + 16} height = {h} }}",
                 "clipping = yes", 'verticalScrollbar = "right_vertical_slider"',
                 "# A background is required for the scrollbar to receive input.",
                 'background = { name = "Background" quadTextureSprite = "GFX_gui_arab_league_transparent_resolution_bg" }',
                 block("gridboxtype", f'name = "{name}_grid"', at(0, 0), f"size = {{ width = {w} height = 100% }}",
                       f"slotsize = {{ width = {w} height = {slot} }}", "max_slots_horizontal = 1", "add_horizontal = yes"))


def bar(name, row, label, value, tooltip):
    """One line of a header: a label, a bar and the figure. The measures are the house's (MKULTRA)."""
    y = 10 + 24 * row
    return join(text(name + "_label", 14, y, 132, 18, label),
                picture(name + "_bar", 148, y + 2, "bar", tooltip),
                text(name + "_value", 326, y, 170, 18, value))


# --- scripted text that reads the row of a list -----------------------------------------------

def mirror(new, old, held):
    """A copy of the selector CM_<old> that reads the list row instead of the file in hand: its
    tests look at ^cm_rv where the original looks at ^<held>. The texts are shared."""
    head = "defined_text = {\n\tname = CM_" + old + "\n"
    found = [s for s in SELECTORS if s.startswith(head)]
    assert len(found) == 1, old
    body = re.sub(r"\^" + held + r"\b", "^cm_rv", found[0][len(head):])
    assert body != found[0][len(head):], old
    SELECTORS.append("defined_text = {\n\tname = CM_" + new + "\n" + body)
    return "[CM_" + new + "]"


# --- pictures ---------------------------------------------------------------------------------

def art():
    """Drawn in the colours of the desk Codex drew, so the feature keeps one look."""
    dice = random.Random(1702)
    sheet = Image.new("RGBA", (780, 600), "#141d21")
    d = ImageDraw.Draw(sheet)
    for inset, tone in [(0, "#080d10"), (2, "#9c916f"), (5, "#49504b"), (9, "#232d30")]:
        d.rectangle((inset, inset, 779 - inset, 599 - inset), outline=tone)
    d.rectangle((14, 13, 765, 77), "#273336")
    d.rectangle((14, 78, 765, 80), "#c29c5e")
    d.rectangle((14, 87, 765, 585), "#1b272a", outline="#475554")
    d.rectangle((16, 89, 763, 128), "#303f41")
    for _ in range(16000):
        x, y = dice.randrange(16, 764), dice.randrange(15, 584)
        p = sheet.getpixel((x, y))
        a = dice.randrange(-4, 5)
        d.point((x, y), tuple(c + a for c in p[:3]))
    for x in (11, 768):
        for y in (11, 588):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), "#525957", outline="#0c1111")
            d.line((x - 2, y + 2, x + 2, y - 2), "#131b1b")
    artwork.asset("register", sheet)

    # One line of the register: a recess for the photograph, a rule under the line.
    row = Image.new("RGBA", (LIST_W, ROW - 4), "#233034")
    d = ImageDraw.Draw(row)
    d.rectangle((0, 0, LIST_W - 1, ROW - 5), outline="#3d4b4a")
    d.rectangle((1, 1, 3, ROW - 6), "#c29c5e")
    d.rectangle((9, 3, 61, 71), "#141d21", outline="#56625f")
    d.line((470, 8, 470, ROW - 12), "#3d4b4a")
    artwork.asset("row", row)
    note = Image.new("RGBA", (LIST_W, ROW - 4), "#233034")
    d = ImageDraw.Draw(note)
    d.rectangle((0, 0, LIST_W - 1, ROW - 5), outline="#3d4b4a")
    d.rectangle((1, 1, 3, ROW - 6), "#c29c5e")
    artwork.asset("report", note)

    # The folder tab on the Black Operations panel: three frames for the button states.
    tab = Image.new("RGBA", (46 * 3, 150))
    d = ImageDraw.Draw(tab)
    for n, (fill, edge) in enumerate([("#273336", "#9c916f"), ("#35474a", "#dbbf79"), ("#1c2629", "#9c916f")]):
        x = 46 * n
        d.polygon([(x, 0), (x + 34, 0), (x + 45, 12), (x + 45, 137), (x + 34, 149), (x, 149)], fill, outline=edge)
        d.line((x, 0, x, 149), "#10191b")
        d.polygon([(x + 9, 54), (x + 22, 50), (x + 35, 54), (x + 33, 76), (x + 22, 88), (x + 11, 76)], "#465e53",
                  outline="#dbbf79")
        for t in range(2):
            d.line([(x + 14, 63 + t * 7), (x + 22, 59 + t * 7), (x + 30, 63 + t * 7)], "#e4ca91", 2)
        for yy in (22, 30, 110, 118, 126):
            d.line((x + 10, yy, x + 34, yy), edge)
    artwork.asset("folder", tab)
    # The tab needs its frames and the hover effect, which the plain sprites of art.py do not carry.
    artwork.SPRITES[-1] = block("spriteType", 'name = "GFX_cm_folder"',
                                f'texturefile = "{artwork.BASE}folder.dds"', "noOfFrames = 3",
                                'effectFile = "gfx/FX/buttonstate.lua"')
    # A progress bar takes its size from its own definition, so the headers have theirs.
    artwork.SPRITES.append(block("progressbartype", 'name = "GFX_cm_bar"',
                                 'textureFile1 = "gfx/GUI/arab league/progressbarfull.dds"',
                                 'textureFile2 = "gfx/GUI/arab league/progressbarempty.dds"',
                                 "size = { x = 170 y = 16 }", 'effectFile = "gfx/FX/progress.lua"', "horizontal = yes"))


# --- the two headers ---------------------------------------------------------------------------

def headers():
    selector("hdr_order", [
        (check("cm_phase = 1") + " has_variable = cm_invite",
         "Open tender (reserved for [?cm_invite.GetNameDef]): §Y[CM_job]§! ([CM_privacy])"),
        (check("cm_phase = 1"), "Open tender: §Y[CM_job]§! ([CM_privacy])"),
        (check("cm_phase = 2") + " " + check("cm_vendor > 0"), "Active: §Y[CM_job]§! - [CM_hdr_firm]"),
        (check("cm_phase = 2") + " has_variable = cm_provider",
         "Active: §Y[CM_job]§! - [?cm_provider.GetNameDef] contractor"),
        (check("cm_phase = 2"), "Active: §Y[CM_job]§!")], "No active contract or open tender.")
    choices("hdr_firm", "cm_vendor", FIRMS, "[?global.cm_founder^cm_vendor.GetAdjective] Veterans")
    selector("hdr_days", [(check("cm_phase = 1"), "[?cm_days|0] days left on board"),
                          (check("cm_phase = 2"), "[?cm_days|0] / [?cm_term|0] days left")], "-")
    selector("hdr_policy", [("has_country_flag = cm_quiet", "Policy: §YDiscreet§!")],
             "Policy: §YPublic§!")
    window("cm_affairs_header_window", 0, 0, WIDTH, 102,
           text("order", 14, 10, 482, 18, "[CM_hdr_order]"),
           bar("days", 1, "Time Left", "[CM_hdr_days]",
               texts.TIPS["days_bar"]),
           text("money", 14, 58, 482, 18, "Set aside: §Y$[?cm_escrow|0]M§!   Paid: §Y$[?cm_paid|0]M§!   "
                "[CM_hdr_policy]"),
           text("world", 14, 78, 482, 18, "Open Tenders: §Y[?global.cm_board^num|0]§!     "
                "Available Firms: §Y[?cm_firms_free|0]§!"),
           extra="moveable = no\nclipping = no")

    selector("hdr_payroll", [(check("cm_arrears > 0"), "§RArrears: [?cm_arrears|0] mo§!")],
             "Payroll: $[?cm_payroll|1]M/mo")
    window("cm_company_header_window", 0, 0, WIDTH, 176,
           text("name", 14, 10, 482, 18, "§Y[CM_company]§!  |  [CM_charter] (Lv. [?cm_level|0])"),
           bar("rep", 1, "Standing", "[?cm_rep|0]  (20+ discreet)",
               texts.TIPS["rep_bar"]),
           bar("loyalty", 2, "Loyalty", "[?cm_loyalty|0]  (20+ to bid)",
               texts.TIPS["loyalty_bar"]),
           bar("morale", 3, "Morale", "[?cm_morale|0]",
               texts.TIPS["morale_bar"]),
           bar("exposure", 4, "Exposure", "[?cm_exposure|0]  (60+ scandal)",
               texts.TIPS["exposure_bar"]),
           text("funds", 14, 132, 300, 18, "Funds: §Y$[?cm_funds|1]M§!   [CM_hdr_payroll]"),
           text("work", 14, 152, 300, 18, "Contracts: §Y[?cm_clients^num|0]§!/[?cm_slots|0]   "
                "Ready: §Y[?cm_ready_staff|0]§!/[?cm_staff|0]"),
           button("open", 312, 134, "GFX_cm_action", "Company Register",
                  "Toggle the Company Register to inspect the active personnel roster and archived contract dossiers."),
           extra="moveable = no\nclipping = no")


    # The compound: where it is, what the crews are building, how full the establishment is.
    selector("hdr_work0", [(check("cm_queue^0 > 0"), "§Y[CM_work0]§! ([?cm_left^0|0] mo)")], "first crew free")
    selector("hdr_work1", [(check("cm_queue^1 > 0"), ", §Y[CM_work1]§! ([?cm_left^1|0] mo)"),
                           (check("cm_building^1 > 2"), ", second crew free")], "")
    selector("hdr_site", [("cwic_merc_based = yes", "§Y[?cm_base.GetName]§!"),
                          ("has_country_flag = cm_moving", "§Y[?cm_base.GetName]§! (§Rmoving in§!)")],
             "§RHeadquarters lost§!")
    window("cm_compound_header_window", 0, 0, WIDTH, 78,
           text("hdr_site", 14, 10, 482, 18, "[CM_hdr_site]   |   Class [?cm_level|0]   |   Funds: §Y$[?cm_funds|1]M§!"),
           text("hdr_works", 14, 30, 482, 18, "Works: [CM_hdr_work0][CM_hdr_work1]"),
           text("hdr_strength", 14, 50, 482, 18, "Squads: §Y[?cm_srole^num|0]§!/[?cm_squad_cap|0]     "
                "Staff: §Y[?cm_staff|0]§!/[?cm_staff_cap|0]     Ready: §Y[?cm_ready_staff|0]§!"),
           extra="moveable = no\nclipping = no")
    selector("hdr_project", [
        (check("cm_result = 1"), "§Y[CM_project]§! has passed its trial"),
        (check("cm_trial > 0"), "§Y[CM_project]§!, to be proved on [CM_trial]"),
        (check("cm_project > 0"), "§Y[CM_project]§!, work left [?cm_work|0]")], "none in hand")
    window("cm_stores_header_window", 0, 0, WIDTH, 58,
           text("hdr_stock", 14, 10, 482, 18, "Funds: §Y$[?cm_funds|1]M§!     Vehicles on the books: §Y[?cm_machine^num|0]§!"),
           text("hdr_project", 14, 30, 482, 18, "Programme: [CM_hdr_project]"),
           extra="moveable = no\nclipping = no")


# --- the register ------------------------------------------------------------------------------

# The pages in the order of their tabs: (number kept in cm_reg_page, title).
PAGES = [(1, "Staff"), (3, "Squads"), (4, "Stores"), (5, "Compound"), (2, "Reports"), (6, "Memorial")]
TOP = 156         # the lists start under the line that counts them
TALL = 430


def register():
    marks = []
    for place, (n, title) in enumerate(PAGES):
        x = 20 + 123 * place
        marks.append(button(f"page{n}_on", x, 89, "GFX_cm_current", title))
        marks.append(button(f"page{n}_off", x, 89, "GFX_cm_tab", title))
    selector("reg_count", [
        (check("cm_reg_page = 1"), "Staff: [?cm_staff|0] of [?cm_staff_cap|0] ([?cm_ready_staff|0] ready)"),
        (check("cm_reg_page = 3"), "Squads: [?cm_srole^num|0] of [?cm_squad_cap|0]"),
        (check("cm_reg_page = 4"), "Vehicles on the books: [?cm_machine^num|0]"),
        (check("cm_reg_page = 5"), "Class [?cm_level|0] of 5"),
        (check("cm_reg_page = 6"), "Names on the roll: [?cm_reg_gone^num|0]"),
        (check("cm_log_job^num > 0"), "Closed contracts: [?cm_log_job^num|0] (newest first)")],
        "No closed contracts on record.")
    GUI.append(block(
        "containerWindowType", 'name = "cm_register_window"', at(0, 0), "size = { width = 780 height = 600 }",
        "orientation = center", "origo = center", "moveable = yes", "clipping = no", "click_to_front = yes",
        'background = { name = "Background" spriteType = "GFX_cm_register" }',
        button("close", 738, 20, "GFX_closebutton", tooltip="Close the Company Register.", shortcut="ESCAPE", sound="click_close"),
        *[picture(f"crest{i}", 24, 18, f"crest{i}") for i in (1, 2, 3)],
        text("title", 92, 20, 620, 24, "§Y[CM_company]§!", "hoi_24header"),
        text("subtitle", 92, 50, 620, 18, "[CM_charter]  |  Director: [CM_director]  |  HQ: [?cm_base.GetName]"),
        *marks,
        text("count", 28, 134, 720, 18, "[CM_reg_count]")))

    # One scripted window for each page. A child with a plain position sits at that offset from
    # the top left corner of its parent.
    def person(prefix, origin, first, last, blank=None):
        """The name in a row, from the row's own arrays."""
        texts.copied(prefix + "first", "first", [("cm_origin_id^cm_p", origin), ("cm_first^cm_p", first)])
        texts.copied(prefix + "last", "last", [("cm_origin_id^cm_p", origin), ("cm_last^cm_p", last)])
        family_first = "OR = { " + " ".join(check(f"{origin} = {i}") for i, (c, *_) in seq(POOLS)
                                            if c in FAMILY_FIRST) + " }"
        rows = [(check(f"{origin} = 0"), blank)] if blank else []
        return selector(prefix + "person", rows + [(family_first, f"[CM_{prefix}last] [CM_{prefix}first]")],
                        f"[CM_{prefix}first] [CM_{prefix}last]")

    window("cm_register_staff_window", 14, TOP, 752, TALL, scroll("cm_staff", 0, 0, LIST_W, TALL - 2, ROW))
    name = "§Y" + person("r", "cm_origin_id^cm_rv", "cm_first^cm_rv", "cm_last^cm_rv") + "§!"
    grades = [mirror(f"rgrade{i}", f"grade{i}", "cm_p") for i in range(1, 7)]
    choices("rface", "cm_face^cm_rv", [f"GFX_cm_face{i}" for i in range(1, len(POOLS) * 8 + 1)], "GFX_cm_face1")
    window("cm_staff_row", 0, 0, LIST_W, ROW - 2,
           picture("row_bg", 0, 0, "row"),
           picture("face", 10, 4, "face1", scale=0.32),
           text("who", 72, 5, 390, 18, name + "   |   " + mirror("rplace", "place", "cm_p") + ", Age [?cm_age^cm_rv|0]"),
           text("file", 72, 27, 390, 18, mirror("rstatus", "status", "cm_p") + "   |   " +
                mirror("rsource", "source", "cm_p") + "   |   " + mirror("rtrait", "trait", "cm_p")),
           text("duty", 72, 49, 390, 18, "Dept: " + mirror("rtask", "task", "cm_p") + "   Tours: [?cm_duty^cm_rv|0]"
                "   Trust: [?cm_trust^cm_rv|0]   Morale: [?cm_spirit^cm_rv|0]"),
           text("grades1", 480, 5, 250, 18, f"Combat §Y{grades[0]}§!     Engineering §Y{grades[1]}§!"),
           text("grades2", 480, 27, 250, 18, f"Intelligence §Y{grades[2]}§!     Medical §Y{grades[3]}§!"),
           text("grades3", 480, 49, 250, 18, f"Logistics §Y{grades[4]}§!     Leadership §Y{grades[5]}§!"))

    window("cm_register_reports_window", 14, TOP, 752, TALL, scroll("cm_report", 0, 0, LIST_W, TALL - 2, ROW))
    for old in ("injury", "damage", "disclosed"):
        mirror("r" + old, old, "cm_log")
    selector("rdetail", [(check("cm_log_s^cm_rv > -1"),
                         "Lead Officer: [CM_rinjury]   |   Equipment: [CM_rdamage]   |   [CM_rdisclosed]")],
             "Independent contractor or client-side record: personnel and stores are logged internally by the firm.")
    window("cm_report_row", 0, 0, LIST_W, ROW - 2,
           picture("report_bg", 0, 0, "report"),
           text("what", 14, 5, 708, 18, "§Y" + mirror("rjob", "logjob", "cm_log") + "§!   |   "
                "[?cm_log_country^cm_rv.GetNameDef]   |   " + mirror("routcome", "outcome", "cm_log")),
           text("sums", 14, 27, 708, 18, "Paid: $[?cm_log_paid^cm_rv|0]M   Op. Cost: $[?cm_log_cost^cm_rv|0]M   "
                "Battalions Lost: [?cm_log_loss^cm_rv|0]   |   " + mirror("rsquad", "log_squad", "cm_log")),
           text("detail", 14, 49, 708, 18, "[CM_rdetail]"))

    # The squads: the row's value is the squad's own number. Its leader's name is copied beside it
    # by cwic_merc_d_register_lists, because a row cannot look another file up.
    window("cm_register_squads_window", 14, TOP, 752, TALL, scroll("cm_squad", 0, 0, LIST_W, TALL - 2, ROW))
    texts.copied("rsquad_name", "squad_name", [("cm_s ", "cm_rv ")])
    leader = person("sql_", "cm_sql_origin^cm_rv", "cm_sql_first^cm_rv", "cm_sql_last^cm_rv", "none appointed")
    window("cm_squad_row", 0, 0, LIST_W, ROW - 2,
           picture("squad_bg", 0, 0, "report"),
           text("squad", 14, 5, 708, 18, "§YSquad [CM_rsquad_name]§!   |   " + mirror("rteam", "team", "cm_s") +
                "   |   " + mirror("raway", "away", "cm_s")),
           text("squad_state", 14, 27, 708, 18, "Strength: [?cm_strength^cm_rv|0]%   Fatigue: [?cm_fatigue^cm_rv|0]   "
                "Experience: [?cm_xp^cm_rv|0]   Citations: [?cm_decorations^cm_rv|0]"),
           text("squad_lead", 14, 49, 708, 18, "Leader: " + leader))

    # Stores: every class of lot on one sheet, and under it the vehicles the company keeps a file on.
    lots = []
    for i, (kit, _price) in seq(KIT):
        lots.append(text(f"lot{i}", 14 + 368 * ((i - 1) // 6), 6 + 21 * ((i - 1) % 6), 350, 18,
                         f"§Y{kit}§!: [?cm_gear^{i}|0] fit, [?cm_damage^{i}|0] damaged"))
    window("cm_register_stores_window", 14, TOP, 752, TALL, *lots,
           text("fleet_head", 14, 138, 708, 18, "Vehicles and aircraft on the books (a lot fit for issue goes out first):"),
           scroll("cm_fleet", 0, 162, LIST_W, TALL - 164, ROW))
    window("cm_fleet_row", 0, 0, LIST_W, ROW - 2,
           picture("fleet_bg", 0, 0, "report"),
           text("hull", 14, 5, 708, 18, "§Y" + mirror("rcallsign", "callsign", "cm_vehicle") + "-[?cm_rv|0]§!   |   " +
                mirror("rhull", "hull", "cm_vehicle") + "   |   " + mirror("rcondition", "condition", "cm_vehicle")),
           text("hull_file", 14, 27, 708, 18, "Tours: [?cm_tours^cm_rv|0]   Repairs: [?cm_repairs^cm_rv|0]"))

    # The compound: the twelve buildings as Codex drew them, each at its level.
    plan = [picture("plan", 0, 0, "map")]
    for i, (facility, _old) in seq(FACILITIES):
        x, y = 12 + 134 * ((i - 1) % 4), 3 + 95 * ((i - 1) // 4)
        plan.extend(picture(f"b{i}_{level}", x, y, f"b{i}_{level}") for level in range(1, 6))
        plan.append(text(f"fac{i}", x - 7, y + 74, 136, 18, f"{facility} [?cm_building^{i}|0]", align="center"))
    selector("reg_work0", [(check("cm_queue^0 > 0"), "[CM_work0]: [?cm_left^0|0] mo")], "First crew free")
    selector("reg_work1", [(check("cm_queue^1 > 0"), "[CM_work1]: [?cm_left^1|0] mo"),
                           (check("cm_building^1 > 2"), "Second crew free")], "Second crew: Command 3")
    selector("reg_project", [
        (check("cm_result = 1"), "[CM_project]\\nPassed its trial"),
        (check("cm_trial > 0"), "[CM_project]\\nTo be proved on:\\n[CM_trial]"),
        (check("cm_project > 0"), "[CM_project]\\nWork left: [?cm_work|0]")], "None in hand")
    selector("reg_site", [("cwic_merc_based = yes", "The compound is in our hands.")],
             "§RThe headquarters is lost or on the move: nothing can be built, bought or signed.§!")
    window("cm_register_compound_window", 14, TOP, 752, TALL, *plan,
           text("works", 558, 4, 186, 110, "§YWorks in hand§!\\n[CM_reg_work0]\\n[CM_reg_work1]"),
           text("project", 558, 120, 186, 150, "§YProgramme§!\\n[CM_reg_project]"),
           text("next", 8, 300, 736, 18, "Next class:   Standing [?cm_rep|0]/[?cm_need_rep|0]   Contracts won "
                "[?cm_wins|0]/[?cm_need_wins|0]   Combat [?cm_skill^1|0]/[?cm_need_skill|0]   Funds $10M   "
                "Command above the class"),
           text("strengths", 8, 324, 736, 18, "Departments:   Combat [?cm_skill^1|0]   Engineering [?cm_skill^2|0]   "
                "Intelligence [?cm_skill^3|0]   Medical [?cm_skill^4|0]   Logistics [?cm_skill^5|0]   "
                "Administration [?cm_skill^6|0]"),
           text("site", 8, 348, 736, 18, "[CM_reg_site]"))

    # Those who left the books: the dead, the retired and those who went to another company.
    window("cm_register_gone_window", 14, TOP, 752, TALL, scroll("cm_gone", 0, 0, LIST_W, TALL - 2, ROW))
    window("cm_gone_row", 0, 0, LIST_W, ROW - 2,
           picture("gone_bg", 0, 0, "report"),
           picture("gone_face", 10, 4, "face1", scale=0.32),
           text("gone_who", 72, 5, 650, 18, "§Y[CM_rperson]§!   |   [CM_rplace], Age [?cm_age^cm_rv|0]"),
           text("gone_file", 72, 27, 650, 18, "[CM_rstatus]   |   [CM_rsource]   |   [CM_rtrait]"),
           text("gone_duty", 72, 49, 650, 18, "Dept: [CM_rtask]   Tours: [?cm_duty^cm_rv|0]"))

    # The Black Operations panel is 550 wide; its folder tabs sit four pixels under the right edge.
    # A country's own tab (MKULTRA on the American panel) is at y 74 and 190 tall: ours goes below it.
    window("cm_blackops_tab_window", 546, 270, 46, 150,
           button("tab", 0, 0, "GFX_cm_folder",
                  tooltip="§YCompany Register§!\\nActive personnel roster and archived contract dossiers."))


def scripted():
    shown = "is_ai = no cwic_merc_has_company = yes " + check("cm_reg_open = 1")
    common = join("context_type = player_context", "dirty = cm_revision", "ai_enabled = { always = no }")
    numbers = [n for n, _title in PAGES]

    def gui(name, *body):
        return block(name, *body)

    def page(name, n, *body):
        return gui(f"cm_register_{name}_gui", common, f'window_name = "cm_register_{name}_window"',
                   'parent_scripted_gui = "cm_register_gui"',
                   "visible = { " + shown + " " + check(f"cm_reg_page = {n}") + " }", *body)

    def rows(grid, array, entry):
        return block("dynamic_lists", block(grid, "array = " + array, "change_scope = no", "entry_container = " + entry,
                                            "index = cm_ri", "value = cm_rv"))

    def header(name, *body):
        return gui(f"cm_{name}_header_gui", "context_type = decision_category",
                   f'window_name = "cm_{name}_header_window"', "ai_enabled = { always = no }", *body)
    out = [
        "# Written by _tools/mercenaries/register.py. These windows only show: every order is a decision.",
        "# The file name sorts after IC_Espionage_Expansion.txt, which defines the Black Operations panel.",
        gui("cm_blackops_tab_gui", "context_type = player_context", 'window_name = "cm_blackops_tab_window"',
            'parent_scripted_gui = "paramilitary_tab_menu_window"',
            "visible = { " + check("paramilitary_toggle = 2") + " is_ai = no cwic_merc_has_company = yes }",
            "ai_enabled = { always = no }",
            block("effects", block("cm_reg_tab_click", call("d_toggle_register")))),
        gui("cm_register_gui", common, 'window_name = "cm_register_window"', "visible = { " + shown + " }",
            block("triggers",
                  *[block(f"cm_reg_crest{i}_visible", check(f"cm_emblem = {i}")) for i in (1, 2, 3)],
                  *[block(f"cm_reg_page{n}_on_visible", check(f"cm_reg_page = {n}")) for n in numbers],
                  *[block(f"cm_reg_page{n}_off_visible", "NOT = { " + check(f"cm_reg_page = {n}") + " }") for n in numbers]),
            block("effects", block("cm_reg_close_click", call("d_close_register")),
                  *[block(f"cm_reg_page{n}_off_click", put("cm_pick", n), call("d_page")) for n in numbers])),
        page("staff", 1, rows("cm_staff_grid", "cm_reg_staff", "cm_staff_row"),
             block("properties", block("cm_reg_face", 'image = "[CM_rface]"'))),
        page("reports", 2, rows("cm_report_grid", "cm_reg_reports", "cm_report_row")),
        page("squads", 3, rows("cm_squad_grid", "cm_reg_squads", "cm_squad_row")),
        page("stores", 4, rows("cm_fleet_grid", "cm_reg_fleet", "cm_fleet_row")),
        page("compound", 5,
             block("triggers", *[block(f"cm_reg_b{i}_{level}_visible", check(f"cm_building^{i} = {level}"))
                                 for i in range(1, len(FACILITIES) + 1) for level in range(1, 6)])),
        page("gone", 6, rows("cm_gone_grid", "cm_reg_gone", "cm_gone_row"),
             block("properties", block("cm_reg_gone_face", 'image = "[CM_rface]"'))),
        "# The headers of the four decision categories (the same pattern as USA_MKUltra_header_gui).",
        header("affairs", block("properties", block("cm_reg_days_bar", "frame = ROOT.cm_bar_days"))),
        header("company",
               block("properties", *[block(f"cm_reg_{k}_bar", f"frame = ROOT.cm_bar_{k}")
                                     for k in ("rep", "loyalty", "morale", "exposure")]),
               block("effects", block("cm_reg_open_click", call("d_toggle_register")))),
        header("compound"),
        header("stores"),
    ]
    write("common/scripted_guis/Mercenaries_register.txt", block("scripted_gui", *out))


def build():
    headers()
    register()
    write("interface/CWIC_Mercenaries_register.gui", join(
        "# Written by _tools/mercenaries/register.py. Box sizes are checked by _tools/gui_preview/lint_fit.py.",
        block("guiTypes", *GUI)))
    scripted()
