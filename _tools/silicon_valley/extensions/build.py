"""The People and Washington modules' part of the build. build_board.py writes what targets() returns.

The scripts it writes are generated. The lines that call them stand in five hand-kept files (the engine, the showdown
pages, US_HOUSE.txt, the bill queue and its tokens); hooks() names any that a merge or an edit has lost.
"""
import arcs
import companies
import industry
import washington
from script import BLOCS, MOD, bridge, engine_hooks, load


def compose():
    """({path under the mod: text}, [what is missing from the hand-kept files])"""
    files = {**bridge(), **industry.generate(), **arcs.generate(), **companies.generate()}
    generated, problems = washington.generate()
    return {**files, **generated}, engine_hooks() + problems


def hooks():
    return compose()[1]


def targets():
    """(path, text, encoding) of each generated file, as build_board.py wants them."""
    return [(MOD / name, text.removeprefix("\ufeff"), "utf-8-sig" if name.endswith(".yml") else "utf-8")
            for name, text in compose()[0].items()]


def bindings():
    """Names for build_screen.py: plain text keys, or [selectors] for defined_text."""
    ui = dict(people=[], decisions=[], docket=[], firms=[])
    for p in load("people"):
        base = "USA_sv_person_" + p["id"]
        ui["people"].append(dict(id=p["id"], name=base + "_name", agenda=f"[{base}_line]", effect=f"[{base}_effect_now]",
                                 employer=f"[{base}_employer]", status=f"[{base}_state]", portrait=f"[{base}_portrait]"))
    for f in load("forks"):
        ui["decisions"].append(dict(key=f["key"], bloc=f["bloc"], date=f["date"], title=f"USA_SVF.{f['id']}.t",
                                    result="[USA_sv_fork_" + f["key"] + "_result]"))
    for b in load("bills"):
        ui["docket"].append(dict(id=b["id"], token=b["token"], title="USA_CONGRESS_SHORT_" + b["token"],
                                 status="[USA_sv_ext_law_" + b["id"] + "_state]", stakes=b["blocs"], meter=b["meter"]))
    for bloc in BLOCS:
        ui["firms"].append(dict(bloc=bloc, tooltip=f"[USA_sv_favour_{bloc}]", click_enabled="USA_sv_can_call_" + bloc,
                                click="USA_sv_call_" + bloc))
    ui["crises"] = {row["key"]: "[USA_sv_ext_" + row["key"] + "_context]"
                    for row in load("presidents")["pages"] if not row["key"].startswith("sd")}
    return ui
