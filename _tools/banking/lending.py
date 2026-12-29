"""Generate the two domestic lending choices from data/banking.json."""
from datetime import date
import re

SIDES = ("a", "b")
FIELDS = ("Title", "Brief", "Terms", "Return")


def validate(pack):
    offers = pack["lending"]["offers"]
    slots = {r["slot"]: r for r in pack["institutions"] if r["kind"] == 3}
    seen = set()
    if "default" not in offers:
        raise ValueError("Missing domestic lending fallback")
    for tag, rows in offers.items():
        if (tag != "default" and not re.fullmatch("[A-Z]{3}", tag)) or len(rows) != 2:
            raise ValueError(f"Expected two programmes for {tag}")
        for r in rows:
            if r["id"] in seen or type(r["id"]) is not int or r["id"] <= 0:
                raise ValueError(f"Invalid or repeated lending id for {tag}")
            seen.add(r["id"])
            if "institution_slot" in r and slots.get(r["institution_slot"], {}).get("host_tag") != tag:
                raise ValueError(f"Commercial partner mismatch for {tag}")
            if "opens" in r:
                date.fromisoformat(r["opens"])
            if any(type(r[k]) is not int or not 0 < r[k] <= 1000 for k in ("treasury_m", "bank_m", "months")):
                raise ValueError(f"Invalid loan size or duration for {tag}")
            if not 0 < r["apr"] <= 25 or not all(0 <= r[k] <= 5 for k in ("construction_pct", "output_pct")):
                raise ValueError(f"Invalid loan rate or benefit for {tag}")
            for text in [r["bank"], r["project"], r["brief"], *r.get("names_from_year", {}).values()]:
                if not text.strip() or re.search(r'["\n\\\[\]$]', text):
                    raise ValueError(f"Invalid programme text for {tag}")


def choices(pack, side):
    offers = pack["lending"]["offers"]
    for tag in [key for key in offers if key != "default"] + ["default"]:
        yield tag, offers[tag][SIDES.index(side)]


def starts(row):
    if "opens" not in row:
        return ""
    d = date.fromisoformat(row["opens"])
    return f"date > {d.year}.{d.month}.{d.day}"


def triggers(pack):
    out = []
    for side in SIDES:
        out += [f"cwic_bl_can_fund_{side} = {{", "\tcwic_bl_open = yes", "\tOR = {"]
        for tag, r in choices(pack, side):
            places = [f"tag = {tag}"] if tag != "default" else [
                f"NOT = {{ tag = {key} }}" for key in pack["lending"]["offers"] if key != "default"]
            out += ["\t\tAND = {", *(f"\t\t\t{item}" for item in places),
                    *([f"\t\t\t{starts(r)}"] if starts(r) else []),
                    f"\t\t\tcheck_variable = {{ currentMoney > {r['treasury_m']/1000:g} }}",
                    f"\t\t\tNOT = {{ check_variable = {{ available_liquidity < {r['bank_m']/1000:g} }} }}",
                    "\t\t}"]
        out += ["\t}", "}", ""]
    return "\n".join(out)


def terms(pack):
    out = []
    for side in SIDES:
        out.append(f"cwic_bl_terms_{side} = {{")
        for i, (tag, r) in enumerate(choices(pack, side)):
            if tag == "default":
                out.append("\telse = {")
            else:
                out += ["\t" + ("if" if i == 0 else "else_if") + " = {", f"\t\tlimit = {{ tag = {tag} }}"]
            for key, value in (("case", r["id"]), ("public", r["treasury_m"]), ("private", r["bank_m"]),
                               ("term", r["months"]), ("apr", r["apr"]), ("build", r["construction_pct"]/100),
                               ("output", r["output_pct"]/100)):
                out.append(f"\t\tset_temp_variable = {{ cwic_bl_q_{key} = {value:g} }}")
            out.append("\t}")
        out += ["}", "", f"cwic_bl_fund_{side} = {{", "\tif = {",
                f"\t\tlimit = {{ cwic_bl_can_fund_{side} = yes }}",
                f"\t\tcwic_bl_terms_{side} = yes", "\t\tcwic_bl_sign = yes", "\t}", "}", ""]
    return "\n".join(out)


def category():
    return """CWIC_bank_lending = {
\ticon = generic_political_actions
\tpriority = { base = 59 }
\tvisible = { cwic_bank_enabled = yes cwic_bank_ready = yes is_ai = no }
}
"""


def decisions():
    out = ["CWIC_bank_lending = {",
           "\tcb_browse = {",
           "\t\ticon = generic_economy",
           "\t\tai_will_do = { factor = 0 }",
           "\t\tcomplete_effect = {",
           "\t\t\tset_variable = { show_finance = 1 }",
           "\t\t\tcwic_bank_click_open = yes",
           "\t\t\tcb_open = yes",
           "\t\t}", "\t}"]
    for side in SIDES:
        out += [f"\tCWIC_bank_credit_{side} = {{", "\t\ticon = generic_economy",
                "\t\tvisible = { NOT = { has_country_flag = cwic_cb_active } NOT = { check_variable = { cwic_bl_left > 0 } } }",
                "\t\tavailable = {", "\t\t\tcustom_trigger_tooltip = {",
                "\t\t\t\ttooltip = CWIC_bank_bl_requirements", f"\t\t\t\tcwic_bl_can_fund_{side} = yes",
                "\t\t\t}", "\t\t}", "\t\tai_will_do = { factor = 0 }", "\t\tcomplete_effect = {",
                f"\t\t\tcustom_effect_tooltip = CWIC_bank_bl_offer_{side}",
                f"\t\t\thidden_effect = {{ cwic_bl_fund_{side} = yes }}", "\t\t}", "\t}"]
    return "\n".join(out + ["}", ""])


def scripted_loc(pack):
    out = []

    def selector(name, rows, fallback):
        out.extend(["defined_text = {", f"\tname = GetCWICBank{name}"])
        for condition, suffix in rows:
            out.append(f"\ttext = {{ trigger = {{ {condition} }} localization_key = CWIC_bank_bl_{suffix} }}")
        out.extend([f"\ttext = {{ localization_key = CWIC_bank_bl_{fallback} }}", "}", ""])

    for side in (*SIDES, "active"):
        for field in FIELDS:
            fallback = "none"
            rows = []
            if side == "active" and field == "Return":
                rows.append(("cwic_bl_impaired = yes", "suspended"))
            for group in (SIDES if side == "active" else [side]):
                for tag, r in choices(pack, group):
                    cond = f"check_variable = {{ cwic_bl_case = {r['id']} }}" if side == "active" else f"tag = {tag}"
                    ref = f"{r['id']}_{field}"
                    if side != "active" and tag == "default":
                        fallback = ref
                        break
                    if field == "Title":
                        for year in sorted(r.get("names_from_year", {}), reverse=True):
                            rows.append((f"{cond} check_variable = {{ global.year > {int(year)-1} }}", f"{ref}_{year}"))
                    if field == "Return" and starts(r) and side != "active":
                        rows.append((f"{cond} NOT = {{ {starts(r)} }}", f"{ref}_locked"))
                    rows.append((cond, ref))
            selector("Loan" + side.title() + field, rows, fallback)
    for side in SIDES:
        offers = list(choices(pack, side))
        for field in ("Cost", "Decision"):
            selector("Loan" + side.upper() + field,
                     [(f"tag = {tag}", f"{r['id']}_{field}") for tag, r in offers[:-1]],
                     f"{offers[-1][1]['id']}_{field}")
    selector("LoanStatus", [("cwic_bl_impaired = yes", "distress")], "current")
    return "\n".join(out)


def english(pack):
    lines = []

    def loc(key, value):
        lines.append(f' CWIC_bank_{key}:0 "{value}"')

    loc("btn_lending", "Lending")
    loc("btn_lending_tt", "Finance borrowers alongside a bank. Follow repayments, interest and losses through the last instalment.")
    loc("lending", "Domestic Lending")
    loc("lending_desc", "Choose one programme. The Treasury lends alongside a financial institution. Repayments arrive at each monthly close. Review the outstanding balance under Finance > Banking > Lending.")
    loc("bl_requirements", "One loan at a time. Keep more cash than the public share and enough domestic credit for the bank share. Default, civil war or a credit crunch blocks new loans.")
    loc("bl_none", "No loan")
    loc("bl_suspended", "§gConstruction and factory benefits suspended§!")
    loc("bl_current", "§GPerforming§!    Principal and interest due each month")
    loc("bl_distress", "§RImpaired§!    No interest this month")
    loc("bl_status", "[GetCWICBankLoanStatus]")
    loc("bl_wallet", "Treasury USD [?currentMoney|3]B     Domestic credit USD [?available_liquidity|3]B")
    loc("bl_rules", "A credit crunch costs 20% of each instalment. Crisis, civil war or default costs 50%. Interest stops until recovery.")
    loc("bl_last", "Last loan repaid USD [?cwic_bl_paid|2]M    Interest USD [?cwic_bl_earned|2]M    Loss USD [?cwic_bl_lost|2]M")
    loc("bl_balance", "Treasury principal left  §Y$[?cwic_bl_balance|2]M§!      Months left  §Y[?cwic_bl_left|0]§!")
    loc("bl_collected", "Principal repaid USD [?cwic_bl_paid|2]M      Interest received USD [?cwic_bl_earned|2]M")
    loc("bl_losses", "Principal lost USD [?cwic_bl_lost|2]M      Bank losses USD [?cwic_bl_bank_loss|2]M")
    loc("bl_last_payment", "Last Treasury receipt  $[?cwic_bl_receipt|2]M")
    loc("bl_repay", "The Treasury earns interest on its share. Each lender bears its own losses.")
    for group in (*SIDES, "active"):
        for field in FIELDS:
            loc("bl_" + group + "_" + field.lower(), f"[GetCWICBankLoan{group.title()}{field}]")
    for side in SIDES:
        prefix = f"GetCWICBankLoan{side.upper()}"
        loc("credit_" + side, f"[{prefix}Decision]")
        loc("credit_" + side + "_desc", f"[{prefix}Title]\\n\\n[{prefix}Brief]\\n\\n[{prefix}Terms]\\n[{prefix}Return]")
        loc("bl_offer_" + side, f"[{prefix}Terms]\\n[{prefix}Return]\\n$CWIC_bank_bl_rules$\\n$CWIC_bank_bl_requirements$")
        loc("bl_btn_" + side, f"[{prefix}Cost]")
        for _, r in choices(pack, side):
            base = f"bl_{r['id']}_"
            loc(base + "Title", f"§Y{r['bank']}§!  /  {r['project']}")
            for year, name in r.get("names_from_year", {}).items():
                loc(base + f"Title_{year}", f"§Y{name}§!  /  {r['project']}")
            loc(base + "Brief", r["brief"])
            loc(base + "Decision", "Finance " + r["project"].lower())
            public = str(r["treasury_m"]) + "M"
            private = str(r["bank_m"]) + "M"
            loc(base + "Cost", f"Lend ${public}")
            loc(base + "Terms", f"Treasury §YUSD {public}§!    Bank USD {private}    {r['months']} months    {r['apr']:g}% fixed APR")
            effects = [f"§G+{r[k]}%§! {desc}" for k, desc in (("construction_pct", "construction"), ("output_pct", "factory output")) if r[k]]
            loc(base + "Return", "    ".join(effects))
            if starts(r):
                d = date.fromisoformat(r["opens"])
                loc(base + "Return_locked", f"§gApplications open {d.day} {d:%B %Y}§!")
    return lines
