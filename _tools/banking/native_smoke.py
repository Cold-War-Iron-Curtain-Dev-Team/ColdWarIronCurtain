"""Build an isolated hands-off test directory for one CWIC bookmark.

Run with --year 1949 or 1980 and a fresh --userdir. The test mod overrides
bookmark selection and game speed, then runs a scripted sequence in the real
game. Check the game log and the resulting monthly text autosave together.
"""
import argparse
from collections import Counter
from decimal import Decimal
import json
import mmap
from pathlib import Path
import re

from commercial import BANK, DATA, LOAN, LATE, SOV

MOD = Path(__file__).resolve().parents[2] / "Cold War Iron Curtain"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.strip() + "\n").replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


def probe(name, conditions):
    return f"""if = {{
            limit = {{ {conditions} }}
            log = "CB_NATIVE|{name}|PASS"
        }}
        else = {{ log = "CB_NATIVE|{name}|FAIL" }}"""


def sequence(year):
    roster = 2 if year == 1949 else 35
    due = "1949.6.3" if year == 1949 else "1980.2.3"
    return f"""on_actions = {{
    on_daily_USA = {{
        effect = {{
            if = {{
                limit = {{ NOT = {{ has_country_flag = cb_test_started }} }}
                set_country_flag = cb_test_started
                log = "CB_NATIVE|opening|{year}|[GetDateText]|banks=[?cb_name^num]|slot1=[?cb_name^1]|cash=[?currentMoney|5]|room=[?available_liquidity|5]|policy=[?cwic_bank_policy_rate]|loans=[?cb_l_id^num]"
                {probe("bookmark",f"cwic_started_from_{year}_bookmark = yes")}
                {probe("roster","has_country_flag = cwic_cb_active check_variable = { cb_name^num = 5 } check_variable = { cb_name^0 = 1 } check_variable = { cb_name^1 = %s }" % roster)}
                {probe("world","ENG = { check_variable = { cb_name^num = 4 } } SWI = { check_variable = { cb_name^num = 3 } } JAP = { check_variable = { cb_name^num = %s } }" % (3 if year==1949 else 4))}
                log = "CB_NATIVE|inherited|debt=[?currentDebt|5]|rows=[?debtTotalsArray^num]|firstBank=[?cb_govt^0|5]|capital=[?cwic_bank_capital|5]|gdp=[?grossdomesticproduct|5]|pool=[?cwic_bank_base_pool|5]"
                {probe("inherited_debt","check_variable = { debtTotalsArray^num > 0 } check_variable = { currentDebt > 0 } check_variable = { cb_govt^0 = 0 } NOT = { check_variable = { available_liquidity < 0 } } NOT = { has_country_flag = cwic_cb_seeding_debt }")}
                # Standardize the project fixture after observing the unmodified start.
                set_variable = {{ cwic_bl_ai_year = global.year }}
                set_temp_variable = {{ cb_stage = 8 }}
                cb_observe = yes
                set_variable = {{ cwic_bank_base_pool = 10 }}
                set_variable = {{ available_liquidity = 10 }}
                set_variable = {{ cwic_bank_policy_rate = 4 }}
                set_variable = {{ cwic_bank_npl_pct = 3 }}
                set_variable = {{ cwic_bank_liquidity_pct = 20 }}
                set_variable = {{ currentMoney = 100 }}
                set_variable = {{ cb_pick = 0 }}
                cwic_bank_click_open = yes
                cwic_bank_click_lending = yes
                cb_btn_a_action = yes
                log = "CB_NATIVE|offer|page=[?cwic_bank_page]|draw=[?cb_draw]|free=[?cb_free]|floor=[?cb_floor]|apr=[?cb_rate]|equity=[?cb_equity^0]|stress=[?cwic_bank_stress_tier]"
                set_temp_variable = {{ cb_stage = 9 }}
                cb_observe = yes
                log = "CB_NATIVE|detail|slot=[?cb_pick]|pool=[?cwic_bank_base_pool]|wt=[?cb_weight^0]|total=[?cb_weight_sum]|govt=[?cb_govt^0]|fx=[?cb_foreign^0]|limit=[?cb_limit^cb_pick]|room=[?cb_room^0]|liquid=[?available_liquidity]|need=[?cb_needed]|site=[?cb_site_ok]|free=[?cb_free]"
                {probe("desk","check_variable = { cwic_bank_page = 5 } check_variable = { cb_draw = 96 } check_variable = { cb_public = 24 } cb_fundable = yes cb_willing = yes")}
                set_variable = {{ available_liquidity = 0.08 }}
                cb_preview = yes
                cb_btn_gap0_action = yes
                {probe("top_up","check_variable = { cb_public = 40 } check_variable = { cb_draw = 80 } check_variable = { cb_gap = 0 }")}
                cb_btn_a_action = yes
                cb_btn_gap1_action = yes
                {probe("reduce","check_variable = { cb_amount = 104 } check_variable = { cb_draw = 80 } check_variable = { cb_gap = 0 }")}
                set_variable = {{ available_liquidity = 10 }}
                cb_btn_a_action = yes
                cb_btn_hold_action = yes
                {probe("hold","check_variable = { cb_held^0 = 96 } check_variable = { currentMoney = 100 }")}
                cb_btn_next_action = yes
                {probe("switch","check_variable = { cb_held^0 = 0 } check_variable = { cb_pick = 1 } NOT = { has_country_flag = cb_talks }")}
                set_variable = {{ cb_pick = 0 }}
                cb_btn_a_action = yes
                cb_btn_hold_action = yes
                cb_btn_sign_action = yes
                cb_btn_sign_action = yes
                log = "CB_NATIVE|signed|cash=[?currentMoney|5]|commit=[?cb_committed|5]|loans=[?cb_l_id^num]|private=[?cb_l_principal^0|5]|public=[?cb_l_public^0|5]|output=[?cb_output|5]"
                {probe("book_once","check_variable = { currentMoney = 99.976 } check_variable = { cb_l_id^num = 1 } check_variable = { cb_l_principal^0 = 96 } check_variable = { cb_l_public^0 = 24 } check_variable = { cb_committed = 96 }")}
                set_variable = {{ cb_test_output = cb_output }}
                cb_btn_next_action = yes
                set_variable = {{ cwic_bank_npl_pct = 18 }}
                set_variable = {{ cb_share^1 = 50 }}
                cb_btn_hold_action = yes
                cb_btn_order_action = yes
                {probe("fifty_blocked","cwic_bank_in_crunch = yes has_country_flag = cb_talks check_variable = { cb_l_id^num = 1 }")}
                set_variable = {{ cb_share^1 = 51 }}
                cb_btn_order_action = yes
                set_variable = {{ cb_test_half = cb_test_output }}
                multiply_variable = {{ cb_test_half = 0.5 }}
                {probe("majority_order","check_variable = { cb_l_id^num = 2 } check_variable = { cb_l_bank^1 = 1 } check_variable = { cb_l_force^1 = 1 } check_variable = { cb_committed = 192 } check_variable = { cb_output = cb_test_half }")}
                log = "CB_NATIVE|crunch|stake=[?cb_share^1]|loans=[?cb_l_id^num]|force=[?cb_l_force^1]|output=[?cb_output|5]|expected=[?cb_test_half|5]"
                set_variable = {{ cb_test_day = global.num_days }}
                set_variable = {{ cwic_bank_page = 0 }}
                clr_country_flag = cwic_bank_screen_open
            }}
            else_if = {{
                limit = {{ NOT = {{ has_country_flag = cb_test_serviced }} check_variable = {{ global.num_days > cb_test_day }} }}
                set_country_flag = cb_test_serviced
                set_variable = {{ CWIC_gdp_growth_mom_annualized = 0 }}
                set_variable = {{ CWIC_real_gdp_growth_yoy = 0 }}
                # Exercise one controlled settlement and repeat it on the same day.
                cwic_bl_close_month = yes
                cwic_bl_close_month = yes
                set_temp_variable = {{ cb_stage = 10 }}
                cb_observe = yes
                log = "CB_NATIVE|close|private=[?cb_l_principal^0|5]|bad=[?cb_bad^0|5]|commit=[?cb_committed|5]|term=[?cb_l_term^0]|claims=[?cb_a_due^num]"
                {probe("missed_once","check_variable = { cb_l_principal^0 = 92 } check_variable = { cb_l_term^0 = 23 } check_variable = { cb_bad^0 = 0.8 } check_variable = { cb_a_due^num = 2 } check_variable = { cb_committed = 185.6 }")}
                set_variable = {{ cwic_bank_npl_pct = 3 }}
                cb_rollup = yes
                multiply_variable = {{ cb_test_output = 2 }}
                {probe("recovery_bonuses","check_variable = { cb_output = cb_test_output }")}
                set_variable = {{ cb_test_closed = cb_last }}
            }}
            else_if = {{
                limit = {{ NOT = {{ has_country_flag = cb_test_complete }} date > {due} }}
                set_country_flag = cb_test_complete
                log = "CB_NATIVE|month|[GetDateText]|private=[?cb_l_principal^0|5]|term=[?cb_l_term^0]|bad=[?cb_bad^0|5]|recovered=[?cb_recovered|5]|day=[?cb_last]"
                {probe("natural_close","check_variable = { cb_last > cb_test_closed } check_variable = { cb_l_term^0 = 22 } check_variable = { cb_l_principal^0 = 88 } check_variable = { cb_recovered > 0 }")}
                log = "CB_NATIVE|end|{year}"
            }}
        }}
    }}
}}"""


def campaign_profile(root, year):
    """Shared isolated profile for a fresh bookmark or a saved campaign."""
    root.mkdir(parents=True, exist_ok=False)
    overlay = root / "mod/cb_probe"
    descriptor = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig")
    descriptor = re.sub(r"(?m)^path\s*=.*$",f'path="{MOD.as_posix()}"',descriptor)
    write(root / "mod/cwic.mod",descriptor)
    write(root / "mod/cb_probe.mod",f'''name="Commercial banking native checks"
path="{overlay.as_posix()}"
dependencies={{ "Cold War Iron Curtain Dev Build" }}
replace_path="common/bookmarks"
replace_path="tests"''')
    write(root / "dlc_load.json",json.dumps(dict(disabled_dlcs=[],enabled_mods=["mod/cwic.mod","mod/cb_probe.mod"])))
    write(root / "settings.txt",'''graphics={
    size={ x=1280 y=720 }
    min_gui={ x=1280 y=720 }
    gui_scale=1.000000
    fullScreen=no
    borderless=no
    vsync=no
    shadows=no
}
mapRenderingOptions={
    draw_trees=no
    draw_postfx=no
    draw_hires_terrain=no
    draw_shadows=no
    draw_weather_effects=no
    draw_water_reflections=no
    draw_units=no
    draw_buildings=no
    high_gfx_shaders=no
    texture_quality=2
}
autosave="MONTHLY"
autosave_tocloud=no
save_as_binary=no
save_career_to_cloud=no
master_volume=0.000000
music_volume=0.000000
graceful_exit=yes''')
    early = year == 1949
    start = "1949.5.23.1" if early else "1980.1.1.12"
    source = "the_gathering_storm.txt" if early else "1980.txt"
    bookmark = (MOD / "common/bookmarks" / source).read_text(encoding="utf-8-sig")
    if not re.search(r"\bdefault\s*=\s*yes", bookmark):
        bookmark = bookmark.replace('default_country = "USA"', 'default_country = "USA"\n\t\tdefault = yes',1)
    write(overlay / "common/bookmarks" / source,bookmark)
    write(overlay / "common/defines/zz_cb_probe.lua",f'NDefines.NGame.START_DATE = "{start}"\nNDefines.NGame.GAME_SPEED_SECONDS = {{ 0.0, 0.0, 0.0, 0.0, 0.0 }}')
    return overlay


def build(root, year):
    overlay = campaign_profile(root, year)
    end = "1949.6.15" if year == 1949 else "1980.2.15"
    write(overlay / "tests/test_AI.txt",f'last_date = {end}\ntests = {{ cb_native_end = {{ success = {{ USA = {{ has_country_flag = cb_test_complete }} }} fail = {{ date > {end} }} }} }}')
    write(overlay / "common/on_actions/cb_probe.txt",sequence(year))



COUNTRY = re.compile(rb"\n\t([A-Z0-9]{3})=\{\r?\n\t\tinstances_counter=")
VARIABLE = re.compile(
    rb"\n\t\t\t(cb_\w+(?:\^\w+)?|cwic_bank_deposits)=(-?[\d.]+)"
)


def saved_banks(data):
    """Read only the country variable blocks from a native 1.20 text save."""
    start = data.find(b"\ncountries={")
    if start < 0:
        raise ValueError("No country records in save")
    starts = list(COUNTRY.finditer(data, start))
    for index, match in enumerate(starts):
        end = starts[index+1].start() if index+1 < len(starts) else len(data)
        pos = data.find(b"\n\t\tvariables={", match.end(), end)
        if pos < 0 or data.find(b"cwic_cb_active=", match.end(), pos) < 0:
            continue
        stop = data.find(b"\n\t\t}", pos, end)
        if stop < 0:
            raise ValueError(f"Missing variables for {match[1]!r}")
        values = Counter({key.decode(): Decimal(value.decode())
                          for key, value in VARIABLE.findall(data, pos, stop)})
        yield match[1].decode(), values


def audit_save(path, year, phase=0):
    """Reconcile serialized values independently of in-game assertions."""
    with path.open("rb") as file, mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as data:
        month = f"{year}.{(6 if year == 1949 else 2) + phase}"
        if not data[:8].startswith(b"HOI4txt") or f'date="{month}.'.encode() not in data[:512]:
            raise ValueError(f"Expected a {month} text autosave")
        world = dict(saved_banks(data))
        if len(world) != len(re.findall(rb"cwic_cb_active=", data)):
            raise ValueError("Failed to read all active banking systems")
    errors = []
    markets = json.loads(DATA.read_text(encoding="utf-8"))["markets"]
    for tag, market in markets.items():
        if tag not in world:
            errors.append(f"{tag} roster missing")
            continue
        roster = market.get(str(year), market["1949"])
        saved = world[tag]
        if saved["cb_name^num"] != len(roster):
            errors.append(f"{tag} wrong roster size")
        for i, (name, share, role) in enumerate(roster):
            if tag == "USA" and i == 1:
                share = 51  # Changed by the emergency order test.
            actual = tuple(saved[f"cb_{key}^{i}"] for key in ("name", "share", "kind"))
            if actual != (name, share, role):
                errors.append(f"{tag} incorrect bank, ownership or role at slot {i}")
    count = contracts = 0
    for tag, values in world.items():
        size = int(values["cb_name^num"])
        count += size
        contracts += int(values["cb_l_id^num"])
        if size <= 0:
            errors.append(f"{tag} empty roster")
        for prefix, fields in (("", BANK), ("l_", LOAN), ("a_", LATE), ("s_", SOV)):
            rows = values[f"cb_{prefix}{fields[0]}^num"]
            for key in fields:
                if values[f"cb_{prefix}{key}^num"] != rows:
                    errors.append(f"{tag} invalid length for {prefix}{key}")

        # Reconstruct each exposure directly from the live records. Country
        # totals alone cannot detect a loan charged to the wrong bank.
        books = Counter()
        for i in range(int(values["cb_l_id^num"])):
            lender = values[f"cb_l_bank^{i}"]
            kind = "foreign" if values[f"cb_l_host^{i}"] else "outstanding"
            books[lender, kind] += values[f"cb_l_principal^{i}"] + values[f"cb_l_reserve^{i}"]
        for i in range(int(values["cb_a_due^num"])):
            books[values[f"cb_a_lender^{i}"], "bad"] += values[f"cb_a_due^{i}"]
        for i in range(int(values["cb_s_ref^num"])):
            lender = values[f"cb_s_slot^{i}"]
            if values[f"cb_s_home^{i}"]:
                books[lender, "govt"] += values[f"cb_s_face^{i}"]
            else:
                books[lender, "foreign"] += values[f"cb_s_face^{i}"] - values[f"cb_s_central^{i}"]
        if any(lender not in range(size) for lender, _ in books):
            errors.append(f"{tag} invalid lender reference")
        deposits = committed = 0
        for slot in range(size):
            def field(key):
                return values[f"cb_{key}^{slot}"]
            deposits += field("deposits")
            committed += field("outstanding") + field("bad")
            for key in ("outstanding", "bad", "govt", "foreign"):
                if field(key) != books[slot, key]:
                    errors.append(f"{tag} slot {slot} {key} does not match records")
            used = sum(field(k) for k in ("held", "outstanding", "bad", "govt", "foreign"))
            if max(0, field("limit") - used) != field("room"):
                errors.append(f"{tag} slot {slot} unbalanced credit")
            if not 0 <= field("share") <= 100:
                errors.append(f"{tag} slot {slot} invalid ownership")
        if deposits != values["cwic_bank_deposits"] * 1000:
            errors.append(f"{tag} deposits do not reconcile")
        if committed != values["cb_committed"]:
            errors.append(f"{tag} commitments do not reconcile")
    usa = world.get("USA", Counter())
    expected = 3 if phase == 2 else 2
    if (usa["cb_l_id^num"], usa["cb_l_bank^0"], usa["cb_l_bank^1"], usa["cb_l_force^1"]) != (expected, 0, 1, 1):
        errors.append("USA autosave missing signed contracts or unexpected duplicate")
    if phase:
        for i in (0, 1):
            if usa[f"cb_l_term^{i}"] != 22 - phase or usa[f"cb_l_principal^{i}"] != 88 - 4 * phase:
                errors.append(f"USA contract {i + 1} missed or repeated a monthly payment")
        held = [usa[f"cb_held^{i}"] for i in range(int(usa["cb_name^num"]))]
        if held != [0, 97 if phase == 1 else 0, 0, 0, 0]:
            errors.append("USA reservation does not match negotiation state")
        if phase == 1:
            quote = tuple(usa["cb_" + key] for key in ("partner", "amount", "draw", "public", "hold_rate"))
            if quote != (1, 121, 97, 24, Decimal("5.1")):
                errors.append("USA reservation lost the selected lender or financing terms")
        else:
            loan = tuple(usa[f"cb_l_{key}^2"] for key in ("bank", "term", "principal", "public", "rate"))
            if loan != (1, 23, Decimal("92.95834"), 23, Decimal("5.1")):
                errors.append("Signed loan differs from the quote after one installment")
    print(f"{month}  {len(world)} countries, {count} bank slots, {contracts} contracts, "
          f"{len(errors)} reconciliation errors")
    return errors


def check(root, year):
    """Require every checkpoint exactly once in the requested live campaign."""
    log = (root / "logs/game.log").read_text(encoding="utf-8-sig",errors="replace")
    errors = (root / "logs/error.log").read_text(encoding="utf-8-sig",errors="replace")
    expected = re.findall(r"CB_NATIVE\|(\w+)\|PASS",sequence(year))
    found = re.findall(r"CB_NATIVE\|(\w+)\|(PASS|FAIL)",log)
    failed = [key for key in expected if [state for k,state in found if k==key] != ["PASS"]]
    if len(found) != len(expected) or [key for key, _ in found] != expected:
        failed.append("missing, duplicate or out-of-order checkpoints")
    script_errors = [line for line in errors.splitlines() if re.search(
        r"cwic_commercial|cwic_banking_|cb_probe|\bcb_\w+|cwic_cb_\w+|"
        r"ic_loans_and_interest_rate_effects|ic_economy_effects|"
        r"ic_financial_scripted_effects_for_content|finance_tab\.txt", line, re.I)]
    if f"CB_NATIVE|opening|{year}|" not in log or f"CB_NATIVE|end|{year}" not in log:
        failed.append("incomplete or wrong bookmark")
    print(f"{year}  {len(expected)} expected, {len(found)} observed, {len(script_errors)} banking log errors")
    try:
        failed.extend(audit_save(root / "save games/autosave.hoi4", year))
    except (OSError, ValueError) as exc:
        failed.append(str(exc))
    for message in failed[:15] + script_errors[:10]:
        print(message)
    if failed or script_errors:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--userdir",type=Path,required=True)
    parser.add_argument("--year",type=int,choices=(1949,1980),required=True)
    parser.add_argument("--check",action="store_true",help="Inspect existing native logs instead of creating a directory.")
    args = parser.parse_args()
    if args.check:
        check(args.userdir.resolve(),args.year)
    else:
        build(args.userdir.resolve(),args.year)
