#!/usr/bin/env python3
"""
CWIC companies (MNC): write a new electronics company into the files that are kept by hand.

build_companies.py generates three files. The other places a company stands in (the Finance tab's window and its
scripted GUI, its bonuses, the nationalization decision, its text) are kept by hand. This script copies the blocks of
one company that is already there (Toshiba) for each company of new_companies.json and changes the name, the date,
the place on the window and the size of the bonus. It touches nothing else, so after a merge it can be run again.

  python _tools/companies/attach_companies.py            write what is missing
  python _tools/companies/attach_companies.py --check    fail if anything is missing, or differs from what it would write

A company also needs its row in companies.csv. Run this script first, then build_companies.py.
"""
import json, os, re, sys

import build_companies

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = build_companies.MOD
MODEL, MODEL_NAME, SECTOR = "toshiba", "Toshiba", "electronics"
MODEL_DATE = "date > 1955.1.1"
MODEL_LINE = "Toshiba supplies Japanese electrical machinery and electronics."
MODEL_REQUIRES = "- Available after §Y1§! January §Y1955§!\\n"
MONTHS = "January February March April May June July August September October November December".split()
ROW, COLUMN = 52, 298       # pixels between cards
WINDOWS = (408, 460, 564, 668)      # heights the window's background is drawn in; 408 holds five rows
# A company gives its host a quarter of what the first ten give (research) or less than half (consumer goods).
# Eight more at the old rate would add 48% research speed.
SMALLER = [("research_speed_factor", {"0.02": "0.005", "0.04": "0.010", "0.06": "0.015"}),
           ("cg_electronics_output(?:_factor)?", {"0.02": "0.01", "0.04": "0.02", "0.06": "0.03"}),
           ("cg_rare_earth_relief", {"0.05": "0.02", "0.10": "0.04", "0.15": "0.06"})]
SMALLER_TEXT = [("Research (?:Speed )?§G\\+", {"2%": "0.5%", "4%": "1%", "6%": "1.5%"}),
                ("Consumer Electronics Output §G\\+", {"2%": "1%", "4%": "2%", "6%": "3%"}),
                ("Rare Earth Relief §G\\+", {"5%": "2%", "10%": "4%", "15%": "6%"})]
SCRIPT = ["common/scripted_guis/Finance_Tab.txt", "interface/Finance_Tab.gui", "common/scripted_effects/CWIC_MNC_Effects.txt",
          "common/decisions/CWIC_MNC_Targeted_Nationalization.txt", "common/dynamic_modifiers/CWIC_MNC_Signature_Modifiers.txt",
          "common/scripted_localisation/CWIC_MNC_invite_outcome_loc.txt"]
TEXT = ["localisation/english/CWIC_MNC_l_english.yml", "localisation/english/CWIC_core_l_english.yml"]
SEED = "common/scripted_effects/CWIC_MNC_Seed_1949_Presence.txt"
WINDOW = "interface/Finance_Tab.gui"


def load():
    rows, errors = build_companies.load()
    if errors:
        sys.exit("companies.csv: " + "; ".join(errors))
    order = [row["key"] for row in rows if row["sector"] == SECTOR]
    table = {row["key"]: (index, row) for index, row in enumerate(rows)}
    companies = json.load(open(os.path.join(HERE, "new_companies.json"), encoding="utf-8"))
    for company in companies:
        key = company["key"]
        if key not in table:
            sys.exit(f"{key}: no row in companies.csv")
        index, row = table[key]
        if int(row["invite_event"].split(".")[1]) != 1000 + index:
            sys.exit(f"{key}: its invite event must be CWIC_MNC.{1000 + index}, the number of its row")
        company.update(number=index, date=row["available_from"], slot=order.index(key), event=row["invite_event"])
    model = table[MODEL]
    return companies, dict(number=model[0], slot=order.index(MODEL), event=model[1]["invite_event"]), len(order)


def mentions(line, key):
    """A company is named by its key and its sector: "intel" alone also stands in names of espionage bonuses."""
    return re.search(rf"(?<![a-z]){re.escape(key)}(?:_presence)?_{SECTOR}", line)


def statements(lines, first, last):
    """(first line, last line) of each statement between two lines."""
    at = first
    while at <= last:
        code = lines[at].split("#")[0]
        if not code.strip():
            at += 1
            continue
        end, depth = at, code.count("{") - code.count("}")
        while depth > 0:
            end += 1
            code = lines[end].split("#")[0]
            depth += code.count("{") - code.count("}")
        yield at, end
        at = end + 1


def groups(lines, key, others):
    """Runs of statements that are about one company and no other."""
    found = []

    def visit(first, last):
        for start, end in statements(lines, first, last):
            part = lines[start:end + 1]
            if not any(mentions(line, key) for line in part):
                continue
            if not any(mentions(line, other) for line in part for other in others):
                if found and start == found[-1][1] + 1 or found and not "".join(lines[found[-1][1] + 1:start]).strip():
                    found[-1][1] = end
                else:
                    found.append([start, end])
            elif end > start:
                visit(start + 1, end - 1)

    visit(0, len(lines) - 1)
    for run in found:       # its own comment line above belongs to it
        if run[0] and lines[run[0] - 1].strip().startswith("#") and mentions(lines[run[0] - 1], key):
            run[0] -= 1
    return found


def words(day):
    year, month, day = day.split(".")
    return f"- Available after §Y{day}§! {MONTHS[int(month) - 1]} §Y{year}§!\\n"


def adapt(block, company, model):
    """The model company's lines, rewritten for another."""
    text = "\n".join(block)
    if company["date"]:
        text = text.replace(MODEL_DATE, "date > " + company["date"])
        text = text.replace(MODEL_REQUIRES, words(company["date"]))
    else:
        text = text.replace("{ " + MODEL_DATE + " }", "{ always = yes }").replace(MODEL_DATE + " ", "").replace(MODEL_REQUIRES, "")
    text = text.replace(MODEL_LINE, company["line"])
    for name, sizes in SMALLER:
        text = re.sub(rf"({name} = )([\d.]+)", lambda m: m[1] + sizes[m[2]], text)
    for name, sizes in SMALLER_TEXT:
        text = re.sub(rf"({name})(\d+%)", lambda m: m[1] + sizes[m[2]], text)
    text = re.sub(r"(at 1-2 presence\), |\(3-4\), )§G\+(\d%)", lambda m: m[1] + "§G+" + SMALLER_TEXT[0][1][m[2]], text)
    text = text.replace(f"cwic_mnc_last_corp = {model['number']} ", f"cwic_mnc_last_corp = {company['number']} ")
    text = text.replace(model["event"], company["event"])
    text = text.replace("[JAP.GetFlag]", f"[{company['flag']}.GetFlag]")
    owner = company["label"] + ("'" if company["label"].endswith("s") else "'s")
    return text.replace(MODEL, company["key"]).replace(MODEL_NAME + "'s", owner).replace(MODEL_NAME, company["label"]).split("\n")


def place(block, company, model):
    """Move a card's parts to the company's place on the window."""
    right = COLUMN * (company["slot"] % 2 - model["slot"] % 2)
    down = ROW * (company["slot"] // 2 - model["slot"] // 2)
    return [re.sub(r"position = \{ x = (\d+) y = (\d+) \}",
                   lambda m: f"position = {{ x = {int(m[1]) + right} y = {int(m[2]) + down} }}", line) for line in block]


def attach_script(name, text, companies, model, every):
    lines = text.split("\n")
    drop = set()
    for company in companies:       # take out what an earlier run wrote, then write it again
        for start, end in groups(lines, company["key"], [key for key in every if key != company["key"]]):
            drop.update(range(start, end + 1))
    before = [line for number, line in enumerate(lines) if number not in drop]
    runs = groups(before, MODEL, [key for key in every if key != MODEL])
    if not runs:
        sys.exit(f"{name}: no block of {MODEL}")
    out, at = [], 0
    for start, end in runs:
        out += before[at:end + 1]
        for company in companies:
            block = adapt(before[start:end + 1], company, model)
            out += place(block, company, model) if name == WINDOW else block
        at = end + 1
    return "\n".join(out + before[at:])


def fit_window(text, count):
    """Height, background and buttons of the electronics window for its number of rows."""
    rows = (count + 1) // 2
    height = next(size for size in WINDOWS if size >= WINDOWS[0] + ROW * (rows - 5))
    start = text.index('name = "Foreign_Capital_Picker_electronics"')
    part = text[start:]
    for pattern, new in ((r"(size = \{ width = 620 height = )\d+", height), (r"(GFX_cwic_pol_picker_620x)\d+", height),
                         (r'(name = "Foreign_Capital_Any_electronics"\s+position = \{ x = 104 y = )\d+', height - 42),
                         (r'(name = "Foreign_Capital_Picker_Close_electronics"\s+position = \{ x = 406 y = )\d+', height - 41)):
        part, found = re.subn(pattern, lambda m: m[1] + str(new), part, count=1)
        if not found:
            sys.exit(f"{WINDOW}: {pattern} not found")
    return text[:start] + part


def attach_text(text, companies, model):
    lines = [line for line in text.split("\n") if not any(owns(line, company["key"], company["event"]) for company in companies)]
    out, run = [], []
    for line in lines + [""]:
        if owns(line, MODEL, model["event"]):
            run.append(line)
        elif run:
            for company in companies:
                out += adapt(run, company, model)
            run = []
        out.append(line)
    return "\n".join(out[:-1])


def owns(line, key, event):
    name = line.strip().split(":")[0]
    return name.startswith(event + ".") or bool(re.search(rf"_{re.escape(key)}_{SECTOR}(_|$)", name))


def attach_seed(text, companies):
    for company in companies:
        text = re.sub(rf"\n[^\n]*corp_{company['key']}_presence_{SECTOR}[^\n]*", "", text)
    for tag in sorted({tag for company in companies for tag in company["seed"]}):
        start = text.index(f"limit = {{ tag = {tag} }}")
        stop = text.index("\n        }", start)
        last = text.rindex(f"_presence_{SECTOR} = ", start, stop)
        last = text.index("\n", last)
        new = "".join(f"\n            set_variable = {{ corp_{company['key']}_presence_{SECTOR} = {company['seed'][tag]} }}"
                      for company in companies if tag in company["seed"])
        text = text[:last] + new + text[last:]
    return text


def results():
    """(path, text as it stands, text as it should stand)"""
    companies, model, count = load()
    every = {row["key"] for row in build_companies.load()[0] if row["sector"] == SECTOR}
    for name in SCRIPT + TEXT + [SEED]:
        path = os.path.join(MOD, name)
        with open(path, encoding="utf-8", newline="") as handle:
            raw = handle.read()
        text = raw.replace("\r\n", "\n")
        if name in TEXT:
            new = attach_text(text, companies, model)
        elif name == SEED:
            new = attach_seed(text, companies)
        else:
            new = attach_script(name, text, companies, model, every)
            if name == WINDOW:
                new = fit_window(new, count)
        yield path, raw, new.replace("\n", "\r\n") if "\r\n" in raw else new


def main():
    changed = []
    for path, old, new in list(results()):
        if old == new:
            continue
        changed.append(os.path.relpath(path, MOD))
        if "--check" not in sys.argv[1:]:
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(new)
    if "--check" in sys.argv[1:]:
        print("STALE: " + ", ".join(changed) + ". Run attach_companies.py." if changed else "OK: every company stands in the hand-kept files.")
        return 1 if changed else 0
    print("wrote " + (", ".join(changed) or "nothing"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
